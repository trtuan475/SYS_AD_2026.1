# Payment sequence – Checkout, browser return và IPN

Sơ đồ mô tả riêng luồng tạo đơn/khởi tạo thanh toán, luồng trình duyệt quay về và luồng IPN server-to-server. IPN đã xác minh là nguồn duy nhất xác nhận thanh toán; các nhánh lỗi, callback trùng và callback đến muộn tuân theo `order-state-machine.md`.

```mermaid
sequenceDiagram
    autonumber
    actor Customer as Khách hàng
    participant FE as React CheckoutPage
    participant Router as Express Router
    participant Auth as Middleware auth (Trần Quốc Tuấn)
    participant OC as C_OrderController
    participant Cart as M_ShoppingCart / MySQL
    participant Variant as M_ProductVariant
    participant Promo as M_Promotion (Lê Hoàng Việt)
    participant Stock as M_Inventory (Trần Ngọc Tuấn)
    participant Order as M_Order / MySQL
    participant OrderItem as M_OrderItem
    participant Payment as M_Payment / MySQL
    participant Gateway as VNPay hoặc MoMo
    participant IPN as Payment IPN Controller
    participant Status as C_OrderController – payment status
    participant Worker as Order-expiry worker
    participant Activity as M_CustomerActivity (Phan Hoàng Quân)

    Customer->>FE: Nhập thông tin giao hàng, mã giảm giá và chọn gateway
    FE->>Router: POST /orders
    Router->>Auth: loadSession() + requireAuth() (C1)
    Auth-->>Router: req.currentUser.userId
    Router->>Router: requireRole(CUSTOMER)
    Router->>OC: placeOrder(details, gateway, idempotencyKey)

    Note over OC,Stock: checkProductAvailability() nếu được gọi ở bước preflight chỉ mang tính sơ bộ.<br/>Trong transaction, reserveStock() mới là bước kiểm tra cuối cùng và khóa dòng inventory.

    alt Giỏ rỗng hoặc dữ liệu checkout không hợp lệ
        OC-->>FE: Validation error
        FE-->>Customer: Hiển thị lỗi; chưa tạo đơn
    else Tiếp tục tạo đơn
        rect rgb(235, 245, 255)
            Note over OC,Payment: Transaction tạo đơn – dùng cùng connection/transaction
            OC->>OC: BEGIN
            OC->>Cart: getCartItems(conn, req.currentUser.userId)
            Cart-->>OC: Cart items mới nhất + subtotal
            opt Khách nhập mã khuyến mãi
                OC->>Promo: validatePromotion(conn, {code, items, subtotal})
                alt Mã khuyến mãi hợp lệ
                    Promo-->>OC: promotion_id + discount_amount
                else Mã không hợp lệ / hết hạn / không đạt điều kiện
                    Promo-->>OC: Throw PROMO_* error
                    OC->>OC: ROLLBACK
                    OC-->>FE: HTTP 400 + error.code = PROMO_*
                    FE-->>Customer: Hiển thị lỗi mã; không tạo order, không giữ stock
                    break Dừng request vì promotion không hợp lệ
                        Note over OC,Order: Không thực hiện các bước tạo order/payment phía dưới.
                    end
                end
            end
            OC->>Order: createPendingOrder(conn, details, totals)
            Note over OC,Order: expires_at = now + ORDER_EXPIRE_MINUTES (15 phút); details gồm delivery_note
            Order-->>OC: order_id, total_amount, PENDING
            OC->>OrderItem: createOrderItems(conn, order_id, items, priceSnapshot)
            OrderItem-->>OC: Order items saved
            Note over OC,Stock: reserveStock là kết quả kiểm tra tồn kho cuối cùng;<br/>hàm khóa các dòng inventory trong transaction. Nếu thiếu hàng: rollback.
            OC->>Stock: reserveStock(conn, items)
            Stock-->>OC: Reserved / OUT_OF_STOCK
            OC->>Payment: createPaymentAttempt(conn, order_id, gateway, merchant_transaction_ref)
            Payment-->>OC: payment_id, PENDING
            OC->>OC: COMMIT
        end

        OC->>Gateway: Tạo payment request có chữ ký
        alt Khởi tạo payment gateway thành công
            Gateway-->>OC: redirect_url / payUrl
            OC-->>FE: order + payment + redirect_url
            FE->>Gateway: Chuyển trình duyệt sang trang thanh toán
            Customer->>Gateway: Xác nhận hoặc hủy thanh toán
        else Khởi tạo payment gateway thất bại sau COMMIT
            Gateway-->>OC: Lỗi khởi tạo / timeout
            OC->>Payment: savePayment(FAILED, initialization_error)
            OC-->>FE: Trả lỗi khởi tạo + orderId/paymentId
            Note over FE,Order: Order vẫn PENDING và stock vẫn đang được giữ.<br/>Không rollback transaction đã COMMIT.
            FE-->>Customer: Hiển thị lỗi và nút Thanh toán lại
            Customer->>FE: Chọn Thanh toán lại
            FE->>Router: POST /orders/{id}/payment-retry
            Router->>Auth: loadSession() + requireAuth() (C1)
            Auth-->>Router: req.currentUser.userId
            Router->>Router: requireRole(CUSTOMER)
            Router->>OC: retryPayment(orderId)
            OC->>Order: Kiểm tra ownership, PENDING và chưa hết hạn
            OC->>Payment: createPaymentAttempt(order_id, gateway, new merchant_transaction_ref)
            OC->>Gateway: Tạo payment request mới
            Gateway-->>OC: redirect_url / lỗi khởi tạo
            OC-->>FE: redirect_url hoặc lỗi; order vẫn PENDING
            Note over Worker,Stock: Nếu khách không retry trước hạn, worker hủy đơn và releaseStock.
        end

        par Luồng trình duyệt – chỉ hiển thị trạng thái
            Gateway-->>FE: Browser Return URL → frontend /payment/result
            Note over FE,Status: Return URL không xác nhận thanh toán và không cập nhật order/payment.
            FE->>Router: GET /payments/{paymentId}/status
            Router->>Auth: loadSession() + requireAuth() (C1)
            Auth-->>Router: req.currentUser.userId
            Router->>Router: requireRole(CUSTOMER)
            Router->>Status: getPaymentStatus(paymentId, req.currentUser.userId)
            Status-->>FE: Trạng thái payment/order đã lưu (PENDING/SUCCESS/FAILED)
            FE-->>Customer: Hiển thị kết quả đã xác minh từ backend
        and Luồng server-to-server – IPN là nguồn xác nhận
            Gateway->>IPN: Gửi IPN có chữ ký (VNPay GET / MoMo POST)
            IPN->>IPN: Verify signature, gateway, merchant ref, amount và result
            alt IPN không hợp lệ
                IPN-->>Gateway: Từ chối / ACK lỗi theo chuẩn provider
            else IPN hợp lệ
                IPN->>IPN: BEGIN transaction
                IPN->>Payment: getPaymentByMerchantRef(merchant_transaction_ref)
                Payment-->>IPN: payment_id, order_id, user_id, order variant IDs
                IPN->>Order: lockOrderForUpdate(order_id, conn) – SELECT ... FOR UPDATE
                Order-->>IPN: Order status hiện tại
                IPN->>Payment: lockPaymentForUpdate(payment_id, conn) – SELECT ... FOR UPDATE
                Payment-->>IPN: Payment status hiện tại
                alt Cùng payment đã SUCCESS / callback lặp
                    IPN->>IPN: Không chạy side effect lần hai
                    IPN->>IPN: COMMIT
                    IPN-->>Gateway: ACK đã xử lý
                else Thanh toán SUCCESS và order còn PENDING
                    IPN->>Payment: savePayment(SUCCESS, provider refs)
                    IPN->>Order: confirmOrder(order_id)
                    IPN->>Stock: commitStock(conn, items)
                    IPN->>Cart: clearPurchasedItems(user_id, orderVariantIds)
                    Note over IPN,Cart: Chỉ xóa cart_item có variant_id thuộc đơn vừa thanh toán;<br/>không xóa các biến thể khách thêm trong lúc chờ thanh toán.
                    IPN->>Activity: recordActivity(conn, {userId, productId, activityType: PURCHASE}) cho từng sản phẩm
                    Note over IPN,Activity: C4 (docs/design/module-contracts.md): bọc try/catch, lỗi ghi hoạt động<br/>chỉ ghi log, không làm hỏng xác nhận thanh toán.
                    IPN->>IPN: COMMIT
                    IPN-->>Gateway: ACK thành công
                else Thanh toán FAILED
                    IPN->>Payment: savePayment(FAILED, provider refs)
                    Note over IPN,Order: Order vẫn PENDING; khách có thể retry cho đến timeout.
                    IPN->>IPN: COMMIT
                    IPN-->>Gateway: ACK thất bại
                else SUCCESS đến muộn nhưng order đã CANCELLED / hết hạn
                    IPN->>Payment: savePayment(SUCCESS, provider refs, reconciliation_required)
                    Note over IPN,Order: Ghi nhận để đối soát/hoàn tiền; không CONFIRMED lại,<br/>không commitStock và không xóa giỏ.
                    IPN->>IPN: COMMIT
                    IPN-->>Gateway: ACK; chuyển reconciliation
                else Order đã CONFIRMED bởi một payment attempt khác
                    IPN->>Payment: Ghi nhận attempt SUCCESS để đối soát/hoàn tiền
                    Note over IPN,Order: Không commit stock hoặc xác nhận order lần hai.
                    IPN->>IPN: COMMIT
                    IPN-->>Gateway: ACK; chuyển reconciliation
                end
            end
        end
    end

    opt Order PENDING đã hết hạn
        Note over Worker,Order: Chạy định kỳ (ví dụ mỗi phút), lấy đơn PENDING có expires_at < now (15 phút sau khi tạo).
        Worker->>Worker: BEGIN transaction + kiểm tra expires_at
        Worker->>Order: lockOrderForUpdate(order_id, conn)
        Worker->>Stock: releaseStock(conn, items)
        Worker->>Order: saveStatus(order_id, CANCELLED)
        Worker->>Worker: COMMIT
    end
```

**Quy tắc transaction:** mọi thao tác `reserveStock`, `commitStock` và `releaseStock` nhận cùng DB connection với transaction tương ứng; không cập nhật trực tiếp bảng inventory. `checkProductAvailability()` chỉ là kiểm tra sơ bộ, còn `reserveStock()` khóa dòng inventory và quyết định cuối cùng.
