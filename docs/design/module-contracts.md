# Hợp đồng giữa các module (C3, C4, D)

> Đã chốt 16/12/2026 (leader duyệt). Đây là các hàm một module gọi sang module khác. Đổi chữ ký hay ý nghĩa phải báo người dùng hàm và ghi [design-changelog.md](design-changelog.md).
>
> Quy ước chung (như C2 trong [catalog-design.md](catalog-design.md)):
> - Hàm nhận `conn` là connection của mysql2 để chạy chung transaction với bên gọi. Hàm không tự `beginTransaction`, `commit` hay `release`.
> - Lỗi nghiệp vụ ném `AppError(status, code, message, details)`. Bên gọi không bắt lại, để error handler chung trả về client.
> - Tiền: DB lưu `DECIMAL(12,2)`, service và API dùng **số nguyên VND** (`Number`). Đổi bằng `Math.round(Number(value))` ngay khi đọc từ DB.
> - Thời gian: DB lưu `DATETIME` theo UTC (kết nối mysql2 đặt `timezone: 'Z'`), API trả ISO 8601. Lọc theo ngày ở báo cáo dùng múi giờ Asia/Ho_Chi_Minh.

## Tổng quan

| Mã | Hàm | Module cung cấp (người làm) | Module gọi | File |
|---|---|---|---|---|
| C3 | `validatePromotion(conn, input)` | Promotion (Lê Hoàng Việt) | Order (Nguyễn Thế Châu), `POST /promotions/validate` | `backend/src/services/promotion.service.js` |
| C3 | `getCartItems(conn, userId)` | Cart (Nguyễn Thế Châu) | Promotion (Lê Hoàng Việt) | `backend/src/services/cart.service.js` |
| C4 | `hasDeliveredPurchase(conn, userId, productId)` | Order (Nguyễn Thế Châu) | Review (Lê Hoàng Việt) | `backend/src/services/order.service.js` |
| C4 | Đọc bảng `orders`, `order_item`, `payment` | Order (Nguyễn Thế Châu) giữ schema | Report (Lê Hoàng Việt) | `backend/src/models/report.model.js` |
| C4 | `recordActivity(conn, input)` | Activity (Phan Hoàng Quân) | Cart, Order (Nguyễn Thế Châu), `POST /activities` | `backend/src/services/activity.service.js` |
| D | `getRecommendations({ userId, visitorId, limit, excludeProductId })` | Recommendation (Phan Hoàng Quân) | `GET /recommendations` | `backend/src/services/recommendation.service.js` |

Hạn: mỗi người cung cấp hàm có **bản stub** (đúng chữ ký, trả dữ liệu giả hợp lệ) trước CP2 (18/12) để bên gọi code song song.

## C3. Mã khuyến mãi

### `validatePromotion(conn, { code, items, subtotal })`

```js
// items: [{ productId, variantId, quantity, unitPrice }]  // unitPrice, subtotal: số nguyên VND
// Trả về:
{ promotionId: 3, code: 'SALE10', discountType: 'PERCENTAGE', discountAmount: 35000, eligibleSubtotal: 350000 }
```

Thứ tự kiểm tra, dừng ở lỗi đầu tiên (mọi lỗi là HTTP **400**):

| # | Điều kiện | Mã lỗi | `details` |
|:--:|---|---|---|
| 1 | Không có mã nào khớp `UPPER(TRIM(code))` | `PROMO_NOT_FOUND` | |
| 2 | `is_active = 0` | `PROMO_INACTIVE` | |
| 3 | `now < start_date` | `PROMO_NOT_STARTED` | `{ startDate }` |
| 4 | `now > end_date` | `PROMO_EXPIRED` | `{ endDate }` |
| 5 | `subtotal < min_order_value` (so với **cả giỏ**) | `PROMO_MIN_ORDER` | `{ minOrderValue, subtotal }` |
| 6 | Có `promotion_product` nhưng giỏ không có sản phẩm nào trong danh sách | `PROMO_NOT_APPLICABLE` | |

Cách tính:
- `eligibleSubtotal`: tổng `unitPrice × quantity` của các dòng được áp dụng. Không có dòng nào trong `promotion_product` thì mọi dòng đều được áp dụng.
- `PERCENTAGE`: `discountAmount = Math.floor(eligibleSubtotal × discount_value / 100)`.
- `FIXED_AMOUNT`: `discountAmount = Math.min(discount_value, eligibleSubtotal)`.
- Không giảm phí vận chuyển. Một đơn dùng tối đa một mã. Không giới hạn số lượt dùng.
- Hàm chỉ đọc, không khoá dòng `promotion`. Admin tắt mã sau khi khách đặt không ảnh hưởng đơn đã đặt.

### `getCartItems(conn, userId)`

Trả các dòng giỏ của user với giá hiện tại của biến thể: `[{ productId, variantId, quantity, unitPrice }]`. Giỏ trống trả `[]`; bên gọi tự ném 400 `CART_EMPTY`.

### Thứ tự trong `POST /orders` (một transaction, Nguyễn Thế Châu)

1. `getCartItems(conn, userId)`, tính `subtotal`.
2. Có `promotionCode` thì `validatePromotion(conn, …)`.
3. Tạo `orders` (lưu `promotion_id`, `discount_amount`, `total_amount = subtotal − discountAmount + shippingFee`) và `order_item`.
4. `reserveStock(conn, items)` (C2).
5. Commit. Lỗi ở bất kỳ bước nào thì rollback.

`POST /promotions/validate` chạy bước 1–2 không trong transaction, chỉ để hiển thị trước. Đặt hàng luôn kiểm tra lại.

## C4. Review, báo cáo, hoạt động khách hàng

### `hasDeliveredPurchase(conn, userId, productId)` → `boolean`

`true` khi user có ít nhất một đơn `order_status = 'DELIVERED'` chứa một biến thể của sản phẩm. Ứng với `M_Order.checkCompletedPurchase()` trong báo cáo.

```sql
SELECT 1 FROM orders o
JOIN order_item oi ON oi.order_id = o.order_id
JOIN product_variant pv ON pv.variant_id = oi.variant_id
WHERE o.user_id = ? AND o.order_status = 'DELIVERED' AND pv.product_id = ?
LIMIT 1;
```

### Báo cáo đọc thẳng bảng đơn hàng

- Report (Lê Hoàng Việt) chỉ **đọc** `orders`, `order_item`, `payment`, `product`, `category`; không ghi.
- Đơn được tính doanh thu: `order_status IN ('CONFIRMED', 'SHIPPING', 'DELIVERED')`. Doanh thu = `SUM(total_amount)`, tổng giảm giá = `SUM(discount_amount)`.
- Nguyễn Thế Châu báo trước khi đổi tên cột hay giá trị trạng thái của các bảng này.

### `recordActivity(conn, { userId, visitorId, productId, activityType })`

- `activityType`: `VIEW`, `ADD_TO_CART`, `PURCHASE`. Phải có `userId` hoặc `visitorId`, thiếu cả hai thì bỏ qua (không ném lỗi).
- Ai ghi:
  - `VIEW`: frontend gọi `POST /activities` khi mở ProductPage.
  - `ADD_TO_CART`: Cart service sau khi thêm vào giỏ thành công.
  - `PURCHASE`: Order service khi đơn chuyển sang `CONFIRMED`, mỗi sản phẩm một dòng.
- Ghi hoạt động lỗi **không được** làm hỏng thao tác chính: bên gọi bọc `try/catch` và chỉ ghi log.

### Cookie `vid` (Guest)

- Middleware `ensureVisitorId` (Phan Hoàng Quân) đặt `vid = crypto.randomUUID()` khi chưa có: `HttpOnly; SameSite=Lax; Path=/; Max-Age=31536000` (thêm `Secure` khi chạy HTTPS).
- Chỉ dùng cho gợi ý, không gắn với tài khoản; sau khi đăng nhập dùng `userId`.

## D. Gợi ý sản phẩm (U11)

1. Lấy hoạt động 90 ngày gần nhất theo `userId` (nếu đăng nhập) hoặc `visitorId`.
2. Điểm mỗi danh mục = tổng trọng số của hoạt động trên sản phẩm thuộc danh mục: `VIEW` 1, `ADD_TO_CART` 3, `PURCHASE` 5.
3. Lấy sản phẩm `ACTIVE`, còn hàng (`quantity - reserved_quantity > 0` ở ít nhất một biến thể), bỏ sản phẩm đã mua và `excludeProductId`.
4. Xếp theo điểm danh mục giảm dần, rồi số lượt `PURCHASE` 30 ngày của sản phẩm giảm dần, rồi `product_id` giảm dần. Lấy `limit` sản phẩm, trả `source = 'PERSONALIZED'`.
5. Không có hoạt động nào, hoặc bước 4 không ra sản phẩm nào: trả sản phẩm có nhiều `PURCHASE` nhất 30 ngày (`source = 'BEST_SELLERS'`); chưa có lượt mua nào thì lấy sản phẩm mới nhất.

Yêu cầu: trả trong 2 giây (NFR 3.5). Dùng các index trong `005_tryon_activity_create_tables.sql`.

## U10. Visual Try-On

Cách sinh ảnh preview chốt khi bắt đầu U10 (làm cuối, CP4). Những điểm đã cố định:
- API `POST /try-on` như trong openapi.yaml; frontend như VisualTryOnPanel trong component-tree.md.
- Không lưu ảnh người dùng hay ảnh preview ở DB, ổ đĩa hay log; chỉ ghi `try_on_session`.
- Quá 10 giây thì trả 504 `TRYON_TIMEOUT` và ghi `FAILED`.
