# Đối chiếu sequence diagram ↔ class

> Hạn: CP1 (16/12/2026). Mỗi người làm use case của mình.
>
> Mục tiêu: mọi message trong sequence diagram (mục 3.4) phải có method tương ứng trong lớp ở mục 4.2. Cột "Method trong 4.2.3" đã được điền sẵn từ báo cáo. Việc của bạn là mở sequence diagram của use case, ghi từng message vào bảng và đánh dấu khớp hay thiếu.

**Cách điền:**
1. Mở sequence diagram của use case trong [báo cáo](../report/SYSAD_Report_Part1-4.md), mục 3.4.
2. Với mỗi message gửi tới Controller hoặc Model, ghi lại tên message và method tương ứng.
3. Cột "Khớp": ✅ nếu khớp, ❌ nếu thiếu hoặc sai tên. Gặp ❌ thì sửa lớp hoặc sơ đồ, rồi ghi vào [design-changelog.md](design-changelog.md).
4. Method có trong lớp nhưng không xuất hiện trong sơ đồ nào: ghi ở dòng cuối bảng, cột "Message" để `—`.

## U1: Register

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_RegistrationController

Method trong 4.2.3: `validateInput()`, `checkEmailAvailability()`, `register()`

Lifeline trong sơ đồ ứng với lớp: `UserDatabase` = `M_User`, `UserSession` = `M_UserSession` (bảng ở mục 4.2.1). Message trả về (nét đứt) không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `register(data)` | RegisterPage → RegistrationController | `C_RegistrationController.register()` | ✅ |
| 2 | `validateInput(data)` | RegistrationController → chính nó | `C_RegistrationController.validateInput()` | ✅ |
| 3 | `findByEmail(email)` | RegistrationController → UserDatabase | `M_User.findByEmail()`, gọi qua `C_RegistrationController.checkEmailAvailability()` | ✅ |
| 4 | `createAccount(data)` | RegistrationController → UserDatabase | `M_User.createAccount()`; mật khẩu được hash bcrypt trong `register()` trước khi gọi | ✅ |
| 5 | (không có trong sơ đồ) kiểm tra trùng username | RegistrationController → UserDatabase | **Bổ sung** `C_RegistrationController.checkUsernameAvailability()` → `M_User.findUser(username)` | ✅ bổ sung |
| 6 | — | — | `C_RegistrationController.checkEmailAvailability()`: không vẽ riêng, là bước trung gian của message 3 | ✅ |

**Ghi chú:** báo cáo yêu cầu username là duy nhất (mục 4.3.2, 4.4.2.2) nhưng sơ đồ chỉ kiểm tra email, nên bổ sung message 5. Hai request đăng ký trùng gửi cùng lúc vẫn được chặn bởi `UNIQUE` trong DB (trả 409).

## U2: Log in

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_AuthenticationController

Method trong 4.2.3: `authenticate()`, `verifyPassword()`, `handleFailedLogin()`, `redirectToRoleDashboard()`

Lifeline trong sơ đồ ứng với lớp: `UserDatabase` = `M_User`, `UserSession` = `M_UserSession` (bảng ở mục 4.2.1). Message trả về (nét đứt) không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `authenticate(credentials)` | LoginPage → AuthenticationController | `C_AuthenticationController.authenticate()` | ✅ |
| 2 | `findUser(email)` | AuthenticationController → UserDatabase | `M_User.findUser()`. **Sửa đầu vào** thành "email, username hoặc user_id", vì U2 cho đăng nhập bằng username hoặc email | ✅ đã sửa |
| 3 | `verifyPassword()` | AuthenticationController → chính nó | `C_AuthenticationController.verifyPassword()` (bcrypt compare) | ✅ |
| 4 | `createSession(userId)` | AuthenticationController → UserSession | `M_UserSession.createSession()`: trả token cho cookie, lưu SHA-256 của token (C1) | ✅ |
| 5 | `authenticationFailed()` (trả về) | AuthenticationController → LoginPage | `C_AuthenticationController.handleFailedLogin()`: sai thông tin → 401 `INVALID_CREDENTIALS`, tài khoản khoá → 403 `ACCOUNT_INACTIVE` | ✅ |
| 6 | — | — | `C_AuthenticationController.redirectToRoleDashboard()`: gọi trong `authenticate()` để trả `redirectTo` kèm `authenticationSuccessful(role)` | ✅ |
| 7 | (không có trong sơ đồ) huỷ session cũ khi đăng nhập lại | AuthenticationController → UserSession | `M_UserSession.invalidateSession(session_id)` (C1) | ✅ bổ sung |

## U3: Log out

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_SessionController

Method trong 4.2.3: `logout()`, `validateSession()`, `invalidateSession()`, `clearAuthenticationData()`

Lifeline trong sơ đồ ứng với lớp: `UserDatabase` = `M_User`, `UserSession` = `M_UserSession` (bảng ở mục 4.2.1). Message trả về (nét đứt) không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `logout(sessionId)` | AccountPage → SessionController | `C_SessionController.logout()` | ✅ |
| 2 | `invalidateSession(userId)` | SessionController → UserSession | `M_UserSession.invalidateSession()`. **Sửa đầu vào** từ `user_id` thành `session_id`, khớp `C_SessionController.invalidateSession(session_id)` và cho phép đăng nhập nhiều thiết bị (C1) | ✅ đã sửa |
| 3 | `clearAuthenticationData()` | SessionController → chính nó | `C_SessionController.clearAuthenticationData()`: trả `Set-Cookie: sid=; Max-Age=0` | ✅ |
| 4 | — | — | `C_SessionController.invalidateSession()`: bước trung gian của message 2; cũng dùng khi đăng nhập lại (U2 dòng 7) | ✅ |
| 5 | — | — | `C_SessionController.validateSession()` → `M_UserSession.validateSession()`: chạy ở dependency `load_session` cho mọi request, không thuộc riêng U3 | ✅ |
| 6 | (không có trong sơ đồ) gia hạn session khi còn hoạt động | middleware → UserSession | **Bổ sung** `M_UserSession.refreshExpiry(session_id)`: đẩy `expiry_time` thêm 30 phút; `validateSession()` đổi session quá hạn sang `EXPIRED` | ✅ bổ sung |
| 7 | (không có trong sơ đồ) huỷ mọi session của tài khoản | → UserSession | **Bổ sung** `M_UserSession.invalidateUserSessions(user_id)`: dùng khi tài khoản bị khoá (`M_User.updateStatus()`) | ✅ bổ sung |

**Ghi chú:** bước 5 của use case U3 "Update user status" được hiểu là cập nhật trạng thái **session** thành `INVALIDATED`. `user.status` (ACTIVE/INACTIVE) là trạng thái khoá tài khoản, không đổi khi đăng xuất.

## U4: Update profile

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_ProfileController

Method trong 4.2.3: `getProfile()`, `validateProfile()`, `updateProfile()`

Lifeline trong sơ đồ ứng với lớp: `UserDatabase` = `M_User`, `UserSession` = `M_UserSession` (bảng ở mục 4.2.1). Message trả về (nét đứt) không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getProfile(userId)` | ProfilePage → ProfileController | `C_ProfileController.getProfile()`; `user_id` lấy từ `current_user` (dependency `require_auth`), không lấy từ request | ✅ |
| 2 | `findUser(userId)` | ProfileController → UserDatabase | `M_User.findUser()` | ✅ |
| 3 | `updateProfile(data)` | ProfilePage → ProfileController | `C_ProfileController.updateProfile(user_id, user_profile)`; `user_id` lấy từ session | ✅ |
| 4 | `validateProfile(data)` | ProfileController → chính nó | `C_ProfileController.validateProfile()` | ✅ |
| 5 | `updateUser(data)` | ProfileController → UserDatabase | `M_User.updateUser(user_id, data)`: chỉ ghi `full_name`, `phone_number`, `shipping_address`, `avatar` | ✅ |
| 6 | (không có trong sơ đồ) đổi ảnh đại diện | ProfilePage → ProfileController | **Bổ sung** `C_ProfileController.uploadAvatar(user_id, file)`: kiểm tra loại file, ≤ 2 MB, lưu file rồi gọi `M_User.updateUser()` | ✅ bổ sung |
| 7 | — | — | `M_User.updatePassword()`: không có use case nào dùng (báo cáo không có đổi/quên mật khẩu). Giữ trong lớp, không làm API ở bản này | ✅ |
| 8 | — | — | `M_User.updateStatus()`: không thuộc U1–U4; dùng để khoá tài khoản (seed, test TC-U2-04), kèm `invalidateUserSessions()` | ✅ |

**Ghi chú:** use case U4 và V_ProfileForm có avatar nhưng sơ đồ chỉ có một lần gửi form, nên bổ sung message 6 ứng với `POST /users/me/avatar`.

## U5: Browse and search product

**Người phụ trách:** Trần Ngọc Tuấn · **Controller:** C_ProductController

Method trong 4.2.3: `getProducts()`, `searchProducts()`, `getProductDetails()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getProducts()` | V_ProductCatalogView → C_ProductController | `C_ProductController.getProducts()` | ✅ |
| 2 | `retrieveProducts()` | C_ProductController → M_Product | `M_Product.retrieveProducts()` | ✅ |
| 3 | `searchProducts(keywords, filters)` | V_ProductCatalogView → C_ProductController | `C_ProductController.searchProducts()` | ✅ |
| 4 | `findMatchingProducts(keywords, filters)` | C_ProductController → M_Product | `M_Product.findMatchingProducts()` | ✅ |
| 5 | `getProductDetails(product_id)` | V_ProductDetailView → C_ProductController | `C_ProductController.getProductDetails()` | ✅ |
| 6 | `retrieveProductDetails(product_id)` | C_ProductController → M_Product | `M_Product.retrieveProductDetails()` | ✅ |

## U6: Manage shopping cart

**Người phụ trách:** Nguyễn Thế Châu · **Controller:** C_CartController

Method trong 4.2.3: `addToCart()`, `checkProductAvailability()`, `updateCart()`, `calculateCartTotal()`

Bản nháp do leader soạn ở CP1 để kịp design freeze; Nguyễn Thế Châu kiểm tra lại và sửa nếu sơ đồ của bạn khác.

Lifeline: `ProductDatabase` = `M_ProductVariant` (kiểm tra tồn kho theo biến thể), `CartDatabase` = `M_ShoppingCart`. Message trả về (nét đứt) và message tới View không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `addToCart(item)` | ShoppingCartPage → CartController | `C_CartController.addToCart()` | ✅ |
| 2 | `checkProductAvailability(item)` | CartController → ProductDatabase | `M_ProductVariant.checkProductAvailability()`, gọi qua `C_CartController.checkProductAvailability()`; so với số khả dụng `quantity - reserved_quantity` (C2) | ✅ |
| 3 | `saveCartItem(item)` | CartController → CartDatabase | `M_ShoppingCart.saveCartItem()`; biến thể đã có trong giỏ thì cộng dồn số lượng | ✅ |
| 4 | `calculateCartTotal(customerId)` | CartController → CartDatabase | `M_ShoppingCart.calculateCartTotal()`, gọi qua `C_CartController.calculateCartTotal()` | ✅ |
| 5 | `updateCart(item)` | ShoppingCartPage → CartController | `C_CartController.updateCart()` | ✅ |
| 6 | `validateQuantity(item)` | CartController → ProductDatabase | `M_ProductVariant.validateQuantity()` | ✅ |
| 7 | `saveCartChanges(item)` | CartController → CartDatabase | `M_ShoppingCart.saveCartChanges()`; số lượng 0 hoặc bấm Xoá thì xoá dòng | ✅ |
| 8 | (không có trong sơ đồ) ghi hoạt động thêm vào giỏ | CartController → CustomerActivity | **Bổ sung** `M_CustomerActivity.recordActivity(ADD_TO_CART)` sau khi lưu thành công (C4, cho U11) | ✅ bổ sung |
| 9 | (không có trong sơ đồ) cung cấp giỏ cho mã khuyến mãi | PromotionController → CartDatabase | **Bổ sung** `M_ShoppingCart.getCartItems(user_id)` cho `POST /promotions/validate` (C3) | ✅ bổ sung |
| 10 | — | — | `M_CartItem.updateItemQuantity()`, `M_CartItem.getLineTotal()`: bước bên trong `saveCartChanges()` và `calculateCartTotal()` | ✅ |

## U7: Place order and make payment

**Người phụ trách:** Nguyễn Thế Châu · **Controller:** C_OrderController

Method trong 4.2.3: `validateCart()`, `placeOrder()`, `processPayment()`

Bản nháp do leader soạn ở CP1 để kịp design freeze; Nguyễn Thế Châu kiểm tra lại và sửa nếu sơ đồ của bạn khác.

Lifeline: `CartDatabase` = `M_ShoppingCart`, `ProductDatabase` = `M_ProductVariant`, `OrderDatabase` = `M_Order`, `PaymentDatabase` = `M_Payment`, `PaymentGateway` là cổng thanh toán sandbox bên ngoài ([payment-integration.md](../payment-integration.md)). Message trả về (nét đứt) và message tới View không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `validateCart(customerId)` | CheckoutPage → OrderController | `C_OrderController.validateCart()` | ✅ |
| 2 | `getCart(customerId)` | OrderController → CartDatabase | `M_ShoppingCart.getCart()` | ✅ |
| 3 | `checkProductAvailability(items)` | OrderController → ProductDatabase | `M_ProductVariant.checkProductAvailability()` | ✅ |
| 4 | `placeOrder(details)` | CheckoutPage → OrderController | `C_OrderController.placeOrder()` | ✅ |
| 5 | (không có trong sơ đồ) áp mã khuyến mãi | OrderController → Promotion | **Bổ sung** `M_Promotion.validatePromotion(conn, { code, items, subtotal })` trước khi tạo đơn, cùng transaction (C3). Mã không hợp lệ: 400 `PROMO_*`, không tạo đơn | ✅ bổ sung |
| 6 | `createPendingOrder(details)` | OrderController → OrderDatabase | `M_Order.createPendingOrder()`; lưu `promotion_id`, `discount_amount` tại thời điểm đặt | ✅ |
| 7 | (không có trong sơ đồ) giữ hàng | OrderController → Inventory | **Bổ sung** `M_Inventory.reserveStock()` cùng transaction, theo thứ tự `variant_id` tăng dần (C2). Không đủ hàng: 409 `OUT_OF_STOCK`, rollback | ✅ bổ sung |
| 8 | `processPayment(orderId, amount)` | OrderController → PaymentGateway | `C_OrderController.processPayment()` gọi cổng thanh toán (không phải method của Model) | ✅ |
| 9 | `savePayment(orderId, result)` | OrderController → PaymentDatabase | `M_Payment.savePayment()` | ✅ |
| 10 | `confirmOrder(orderId)` | OrderController → OrderDatabase | `M_Order.confirmOrder()` | ✅ |
| 11 | (không có trong sơ đồ) trừ kho thật | OrderController → Inventory | **Bổ sung** `M_Inventory.commitStock()` khi thanh toán thành công (C2). Thanh toán lỗi thì giữ nguyên chỗ giữ để khách thử lại; huỷ hoặc hết hạn mới `releaseStock()` | ✅ bổ sung |
| 12 | `clearCart(customerId)` | OrderController → CartDatabase | **Đổi** thành `M_ShoppingCart.clearPurchasedItems(user_id, variantIds)`: chỉ xoá các món của đơn, món khách thêm trong lúc thanh toán vẫn giữ (chốt 17/12). Chạy trong transaction của IPN thành công | ✅ đổi |
| 13 | (không có trong sơ đồ) ghi lượt mua | OrderController → CustomerActivity | **Bổ sung** `M_CustomerActivity.recordActivity(PURCHASE)` cho từng sản phẩm của đơn đã xác nhận (C4) | ✅ bổ sung |
| 14 | — | — | `M_OrderItem.calculateSubtotal()`, `M_Promotion.applyDiscount()`: bước bên trong `createPendingOrder()` và `validatePromotion()` | ✅ |

## U8: Track order

**Người phụ trách:** Nguyễn Thế Châu · **Controller:** C_OrderController

Method trong 4.2.3: `getCustomerOrders()`, `trackOrder()`

Bản nháp do leader soạn ở CP1 để kịp design freeze; Nguyễn Thế Châu kiểm tra lại và sửa nếu sơ đồ của bạn khác.

Lifeline: `OrderDatabase` = `M_Order`, `ShipmentDatabase` = `M_Shipment`. Message trả về (nét đứt) và message tới View không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getCustomerOrders(customerId)` | OrderTrackingPage → OrderController | `C_OrderController.getCustomerOrders()` | ✅ |
| 2 | `retrieveOrders(customerId)` | OrderController → OrderDatabase | `M_Order.retrieveOrders()` | ✅ |
| 3 | `trackOrder(orderId)` | OrderTrackingPage → OrderController | `C_OrderController.trackOrder()` | ✅ |
| 4 | `getOrderStatus(orderId, customerId)` | OrderController → OrderDatabase | `M_Order.getOrderStatus()`; lọc theo cả `user_id`, đơn của người khác trả 404 (C1) | ✅ |
| 5 | `getTrackingDetails(orderId)` | OrderController → ShipmentDatabase | `M_Shipment.getTrackingDetails()`; đơn chưa giao cho vận chuyển thì trả rỗng | ✅ |

## U9: Submit product review

**Người phụ trách:** Lê Hoàng Việt · **Controller:** C_ReviewController

Method trong 4.2.3: `checkReviewEligibility()`, `validateReview()`, `submitReview()`

Bản nháp do leader soạn ở CP1 để kịp design freeze; Lê Hoàng Việt kiểm tra lại và sửa nếu sơ đồ của bạn khác.

Lifeline: `OrderDatabase` = `M_Order`, `ReviewDatabase` = `M_Review`. Message trả về (nét đứt) và message tới View không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `checkReviewEligibility(customerId, productId)` | ProductReviewPage → ReviewController | `C_ReviewController.checkReviewEligibility()` | ✅ |
| 2 | `checkCompletedPurchase()` | ReviewController → OrderDatabase | `M_Order.checkCompletedPurchase(user_id, product_id)`: có đơn `DELIVERED` chứa sản phẩm. Đây là hàm `hasDeliveredPurchase` Châu cung cấp (C4) | ✅ |
| 3 | (không có trong sơ đồ) kiểm tra đã đánh giá chưa | ReviewController → ReviewDatabase | **Bổ sung** `M_Review.findUserReview(user_id, product_id)`; mỗi khách một đánh giá cho mỗi sản phẩm (UNIQUE trong DB chặn trường hợp gửi trùng cùng lúc) | ✅ bổ sung |
| 4 | `submitReview(review)` | ProductReviewPage → ReviewController | `C_ReviewController.submitReview()`; kiểm tra lại quyền ở server | ✅ |
| 5 | `validateReview()` | ReviewController → chính nó | `C_ReviewController.validateReview()`: rating 1–5, comment ≤ 1.000 ký tự, bỏ thẻ HTML | ✅ |
| 6 | `saveReview(review)` | ReviewController → ReviewDatabase | `M_Review.saveReview()`. **Thay đổi:** lưu `APPROVED` thay vì `PENDING` (tự duyệt, xem changelog) | ✅ đổi |
| 7 | — | — | `M_Review.getProductReviews()`: không có trong sơ đồ U9, dùng cho danh sách đánh giá ở ProductPage (`GET /products/{id}/reviews`) | ✅ |

## U10: Visual Try-On

**Người phụ trách:** Phan Hoàng Quân · **Controller:** C_TryOnController

Method trong 4.2.3: `validateImage()`, `startTryOn()`, `generateTryOnPreview()`

Bản nháp do leader soạn ở CP1 để kịp design freeze; Phan Hoàng Quân kiểm tra lại và sửa nếu sơ đồ của bạn khác.

Lifeline: `ProductDatabase` = `M_Product`, `TryOnSession` = `M_TryOnSession`, `TryOnService` là phần sinh ảnh (dịch vụ ngoài hoặc xử lý nội bộ, chốt khi làm U10 ở CP4). Message trả về (nét đứt) và message tới View không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `startTryOn(productId, image)` | ProductPage → TryOnController | `C_TryOnController.startTryOn()` | ✅ |
| 2 | `retrieveProductDetails(productId)` | TryOnController → ProductDatabase | `M_Product.retrieveProductDetails()` | ✅ |
| 3 | `validateImage(image)` | TryOnController → TryOnService | `C_TryOnController.validateImage()`; kiểm tra loại file và ≤ 5 MB ở server trước khi gửi đi | ✅ |
| 4 | `generateTryOnPreview(image, productDetails)` | TryOnController → TryOnService | `C_TryOnController.generateTryOnPreview()`; quá 10 giây thì huỷ (504) | ✅ |
| 5 | `saveSession(productId, status)` | TryOnController → TryOnSession | `M_TryOnSession.saveSession()`; chỉ lưu sản phẩm, trạng thái, user (nếu có), không lưu ảnh | ✅ |
| 6 | `clearSessionData(sessionId)` | TryOnController → TryOnSession | `M_TryOnSession.clearSessionData()`: xoá ảnh tạm trong bộ nhớ hoặc thư mục tạm (NFR 3.5) | ✅ |
| 7 | (không có trong sơ đồ) ghi lần thử lỗi | TryOnController → TryOnSession | **Bổ sung** ở nhánh [Image is invalid] và khi dịch vụ lỗi: `saveSession(productId, FAILED)` rồi `clearSessionData()`, để ảnh lỗi cũng bị xoá | ✅ bổ sung |

## U11: Receive personalized product recommendation

**Người phụ trách:** Phan Hoàng Quân · **Controller:** C_RecommendationController

Method trong 4.2.3: `getCustomerActivity()`, `rankRecommendedProducts()`, `requestRecommendations()`, `getProductDetails()`

Bản nháp do leader soạn ở CP1 để kịp design freeze; Phan Hoàng Quân kiểm tra lại và sửa nếu sơ đồ của bạn khác.

Lifeline: `CustomerData` = `M_CustomerActivity`, `ProductDatabase` = `M_Product`. Message trả về (nét đứt) và message tới View không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `requestRecommendations()` | HomePage → RecommendationController | `C_RecommendationController.requestRecommendations()` | ✅ |
| 2 | `getCustomerActivityAndPurchaseHistory()` | RecommendationController → CustomerData | `M_CustomerActivity.getCustomerActivityAndPurchaseHistory(user_id hoặc visitor_id)`, gọi qua `C_RecommendationController.getCustomerActivity()`; lấy 90 ngày (D) | ✅ |
| 3 | `getAvailableProducts()` | RecommendationController → ProductDatabase | `M_Product.getAvailableProducts()`: sản phẩm ACTIVE còn hàng | ✅ |
| 4 | `rankRecommendedProducts()` | RecommendationController → chính nó | `C_RecommendationController.rankRecommendedProducts()`: điểm VIEW 1, ADD_TO_CART 3, PURCHASE 5 theo danh mục (D) | ✅ |
| 5 | (không có trong sơ đồ) khi chưa có lịch sử | RecommendationController → CustomerData | **Bổ sung** `M_CustomerActivity.getBestSellers(days = 30)` từ hoạt động `PURCHASE` (D) | ✅ bổ sung |
| 6 | `getProductDetails(productId)` | HomePage → RecommendationController | `C_RecommendationController.getProductDetails()`. Khi làm: frontend chuyển thẳng tới `/products/:id`, ProductPage gọi `GET /products/{id}` của Trần Ngọc Tuấn, không cần API riêng | ✅ |
| 7 | `retrieveProductDetails(productId)` | RecommendationController → ProductDatabase | `M_Product.retrieveProductDetails()` | ✅ |
| 8 | (không có trong sơ đồ) ghi lượt xem | ProductPage → CustomerActivity | **Bổ sung** `M_CustomerActivity.recordActivity(VIEW)` qua `POST /activities`; Guest dùng cookie `vid` (C4) | ✅ bổ sung |

## A1: Manage products

**Người phụ trách:** Trần Ngọc Tuấn · **Controller:** C_ProductController

Method trong 4.2.3: `getProductList()`, `getProduct()`, `validate()`, `saveProduct()`, `deactivateProduct()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getProductList()` | V_ProductManagementForm → C_ProductController | `C_ProductController.getProductList()` | ✅ |
| 2 | `findAllProducts()` | C_ProductController → M_Product | `M_Product.findAllProducts()` | ✅ |
| 3 | `getProduct(product_id)` | V_ProductManagementForm → C_ProductController | `C_ProductController.getProduct()` | ✅ |
| 4 | `saveProduct(product_data)` | V_ProductManagementForm → C_ProductController | `C_ProductController.saveProduct()` | ✅ |
| 5 | `validate(product_data)` | C_ProductController → C_ProductController | `C_ProductController.validate()` | ✅ |
| 6 | `saveProduct(product_data)` | C_ProductController → M_Product | `M_Product.saveProduct()` | ✅ |
| 7 | `deactivateProduct(product_id)` | V_ProductManagementForm → C_ProductController | `C_ProductController.deactivateProduct()` | ✅ |
| 8 | — (bổ sung ở CP1 cho upload ảnh) | V_ProductManagementForm → C_ProductController | `C_ProductController.uploadProductImage()` | ❌ (đã ghi changelog) |

## A2: Manage inventory

**Người phụ trách:** Trần Ngọc Tuấn · **Controller:** C_InventoryController

Method trong 4.2.3: `getStock()`, `validate()`, `updateStock()`, `updateAvailability()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getStock(variant_id)` | V_InventoryManagementView → C_InventoryController | `C_InventoryController.getStock()` | ✅ |
| 2 | `findStock(variant_id)` | C_InventoryController → M_Inventory | `M_Inventory.findStock()` | ✅ |
| 3 | `updateStock(variant_id, qty)` | V_InventoryManagementView → C_InventoryController | `C_InventoryController.updateStock()` | ✅ |
| 4 | `validate(qty)` | C_InventoryController → C_InventoryController | `C_InventoryController.validate()` | ✅ |
| 5 | `saveStock(variant_id, qty)` | C_InventoryController → M_Inventory | `M_Inventory.saveStock()` | ✅ |
| 6 | `updateAvailability(variant_id)` | C_InventoryController → M_Product | `M_Product.updateAvailability()` | ✅ |
| 7 | — (bổ sung ở CP1 giao tiếp với Order) | C_OrderController → M_Inventory | `M_Inventory.releaseStock()`, `M_Inventory.commitStock()` | ❌ (đã ghi changelog) |

## A3: Process orders

**Người phụ trách:** Nguyễn Thế Châu · **Controller:** C_OrderController

Method trong 4.2.3: `getOrderList()`, `getOrder()`, `updateStatus()`, `validateTransition()`

Bản nháp do leader soạn ở CP1 để kịp design freeze; Nguyễn Thế Châu kiểm tra lại và sửa nếu sơ đồ của bạn khác.

Lifeline: `OrderDatabase` = `M_Order`, `NotificationService` là dịch vụ gửi thông báo bên ngoài. Message trả về (nét đứt) và message tới View không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getOrderList()` | OrderManagementPage → OrderController | `C_OrderController.getOrderList()` | ✅ |
| 2 | `findOrders()` | OrderController → OrderDatabase | `M_Order.findOrders()`; lọc theo trạng thái, phân trang | ✅ |
| 3 | `getOrder(id)` | OrderManagementPage → OrderController | `C_OrderController.getOrder()` | ✅ |
| 4 | `findOrder(id)` | OrderController → OrderDatabase | `M_Order.findOrder()` | ✅ |
| 5 | `updateStatus(id, status)` | OrderManagementPage → OrderController | `C_OrderController.updateStatus()` | ✅ |
| 6 | `validateTransition()` | OrderController → chính nó | `C_OrderController.validateTransition()`; sai luồng trạng thái: 409 | ✅ |
| 7 | `saveStatus(id, status)` | OrderController → OrderDatabase | `M_Order.saveStatus()` | ✅ |
| 8 | (không có trong sơ đồ) cập nhật vận chuyển | OrderController → Shipment | **Bổ sung** `M_Shipment.createShipment()` khi chuyển sang `SHIPPING`, `M_Shipment.updateTrackingInfo()` khi giao xong | ✅ bổ sung |
| 9 | (không có trong sơ đồ) trả hàng về kho khi huỷ | OrderController → Inventory | **Bổ sung** `M_Inventory.releaseStock()` khi huỷ đơn chưa thanh toán (C2) | ✅ bổ sung |
| 10 | `notifyCustomer(id)` | OrderController → NotificationService | Không có method trong lớp nào. Nằm trong khối `opt [Notification enabled]`: **bỏ khỏi phạm vi** (chốt 17/12); khách xem trạng thái ở OrderTrackingPage | ➖ bỏ |

## A4: Manage promotions

**Người phụ trách:** Lê Hoàng Việt · **Controller:** C_PromotionController

Method trong 4.2.3: `getPromotionList()`, `getPromotion()`, `validate()`, `savePromotion()`, `setActiveStatus()`

Bản nháp do leader soạn ở CP1 để kịp design freeze; Lê Hoàng Việt kiểm tra lại và sửa nếu sơ đồ của bạn khác.

Lifeline: `PromotionDatabase` = `M_Promotion`. Message trả về (nét đứt) và message tới View không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getPromotionList()` | PromotionManagementPage → PromotionController | `C_PromotionController.getPromotionList()` | ✅ |
| 2 | `findAllPromotions()` | PromotionController → PromotionDatabase | `M_Promotion.findAllPromotions()`; kèm `usedCount` đếm từ `orders` | ✅ |
| 3 | `getPromotion(id)` | PromotionManagementPage → PromotionController | `C_PromotionController.getPromotion()` | ✅ |
| 4 | `findPromotion(id)` | PromotionController → PromotionDatabase | `M_Promotion.findPromotion()`, kèm danh sách `promotion_product` | ✅ |
| 5 | `savePromotion(data)` | PromotionManagementPage → PromotionController | `C_PromotionController.savePromotion()` | ✅ |
| 6 | `validate(data)` | PromotionController → chính nó | `C_PromotionController.validate()`: mã 4–20 ký tự in hoa, % 1–100, số tiền > 0, endDate > startDate | ✅ |
| 7 | `savePromotion(data)` | PromotionController → PromotionDatabase | `M_Promotion.savePromotion()`; ghi `promotion` và `promotion_product` trong một transaction. Trùng mã: 409 | ✅ |
| 8 | `setActiveStatus()` | PromotionController → chính nó | `C_PromotionController.setActiveStatus()`. Cách hiểu: admin bật/tắt `is_active` (Switch, `PATCH /admin/promotions/{id}/status`); trạng thái theo thời hạn (`SCHEDULED`, `RUNNING`, `EXPIRED`) tính khi đọc, không lưu | ✅ |
| 9 | — | — | `M_Promotion.validatePromotion()`, `M_Promotion.applyDiscount()`: không có trong sơ đồ A4, dùng ở U7 và `POST /promotions/validate` (C3) | ✅ |

## A5: View sales reports

**Người phụ trách:** Lê Hoàng Việt · **Controller:** C_ReportController

Method trong 4.2.3: `getReport()`, `getOrders()`, `getPayments()`, `calculateMetrics()`

Bản nháp do leader soạn ở CP1 để kịp design freeze; Lê Hoàng Việt kiểm tra lại và sửa nếu sơ đồ của bạn khác.

Lifeline: `OrderDatabase` = `M_Order`, `PaymentDatabase` = `M_Payment`. Message trả về (nét đứt) và message tới View không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getReport(filters)` | SalesReportPage → ReportController | `C_ReportController.getReport()` | ✅ |
| 2 | `getOrders(period)` | ReportController → OrderDatabase | `M_Order.getOrders()`, gọi qua `C_ReportController.getOrders()`. Đọc thẳng bảng `orders`, `order_item` (C4); chỉ đơn CONFIRMED, SHIPPING, DELIVERED | ✅ |
| 3 | `getPayments(period)` | ReportController → PaymentDatabase | `M_Payment.getPayments()`, gọi qua `C_ReportController.getPayments()`; chỉ payment thành công, dùng đối chiếu tổng tiền | ✅ |
| 4 | `calculateMetrics()` | ReportController → chính nó | `C_ReportController.calculateMetrics()`; tổng hợp bằng SQL `SUM`, `GROUP BY` thay vì tính trong JS | ✅ |
