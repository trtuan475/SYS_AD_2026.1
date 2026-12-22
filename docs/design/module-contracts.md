# Hợp đồng giữa các module (C3, C4, D)

> Đã chốt 16/12/2026 (leader duyệt). Đây là các hàm một module gọi sang module khác. Đổi chữ ký hay ý nghĩa phải báo người dùng hàm và ghi [design-changelog.md](design-changelog.md).
>
> Quy ước chung (như C2 trong [catalog-design.md](catalog-design.md)):
> - Backend viết bằng Python + FastAPI ([ADR 001](../adr/001-tech-stack.md)). Tên hàm trong code là snake_case, cột "Hàm" ghi cả tên trong báo cáo (camelCase) để đối chiếu. Tham số và trường dict trong code cũng là snake_case; JSON của API vẫn camelCase.
> - Hàm nhận `conn` là connection PyMySQL (`app/db.py`) để chạy chung transaction với bên gọi. Hàm không tự `begin`, `commit`, `rollback` hay `close`; bên gọi bọc bằng `with transaction(conn):`.
> - Lỗi nghiệp vụ ném `AppError(status, code, message, details)`. Bên gọi không bắt lại, để error handler chung trả về client.
> - Tiền: DB lưu `DECIMAL(12,2)`, service và API dùng **số nguyên VND** (`int`). Đổi bằng `to_vnd(value)` (`app/db.py`) ngay khi đọc từ DB.
> - Thời gian: DB lưu `DATETIME` theo UTC (kết nối PyMySQL chạy `SET time_zone = '+00:00'`), API trả ISO 8601. Lọc theo ngày ở báo cáo dùng múi giờ Asia/Ho_Chi_Minh.

## Tổng quan

| Mã | Hàm | Module cung cấp (người làm) | Module gọi | File |
|---|---|---|---|---|
| C3 | `validate_promotion(conn, code, items, subtotal)` (`validatePromotion`) | Promotion (Lê Hoàng Việt) | Order (Nguyễn Thế Châu), `POST /promotions/validate` | `backend/app/services/promotion_service.py` |
| C3 | `get_cart_items(conn, user_id)` (`getCartItems`) | Cart (Nguyễn Thế Châu) | Promotion (Lê Hoàng Việt) | `backend/app/services/cart_service.py` |
| C4 | `has_delivered_purchase(conn, user_id, product_id)` (`hasDeliveredPurchase`) | Order (Nguyễn Thế Châu) | Review (Lê Hoàng Việt) | `backend/app/services/order_service.py` |
| C4 | Đọc bảng `orders`, `order_item`, `payment` | Order (Nguyễn Thế Châu) giữ schema | Report (Lê Hoàng Việt) | `backend/app/models/report_model.py` |
| C4 | `record_activity(conn, user_id, visitor_id, product_id, activity_type)` (`recordActivity`) | Activity (Trần Quốc Tuấn) | Cart, Order (Nguyễn Thế Châu), `POST /activities` | `backend/app/services/activity_service.py` |
| D | `get_recommendations(conn, user_id, visitor_id, limit, exclude_product_id)` (`getRecommendations`) | Recommendation (Trần Quốc Tuấn) | `GET /recommendations` | `backend/app/services/recommendation_service.py` |

Hạn: mỗi người cung cấp hàm có **bản stub** (đúng chữ ký, trả dữ liệu giả hợp lệ) trước CP2 (18/12) để bên gọi code song song.

## C3. Mã khuyến mãi

### `validate_promotion(conn, code, items, subtotal)` (`validatePromotion`)

```python
# items: list[dict], mỗi dòng {"product_id", "variant_id", "quantity", "unit_price"}
# unit_price, subtotal: số nguyên VND
# Trả về dict (API POST /promotions/validate đổi sang camelCase qua schema CamelModel):
{
    "promotion_id": 3,
    "code": "SALE10",
    "discount_type": "PERCENTAGE",
    "discount_amount": 35000,
    "eligible_subtotal": 350000,
}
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
- `PERCENTAGE`: `discount_amount = eligible_subtotal * discount_value // 100` (làm tròn xuống).
- `FIXED_AMOUNT`: `discount_amount = min(discount_value, eligible_subtotal)`.
- Không giảm phí vận chuyển. Một đơn dùng tối đa một mã. Không giới hạn số lượt dùng.
- Hàm chỉ đọc, không khoá dòng `promotion`. Admin tắt mã sau khi khách đặt không ảnh hưởng đơn đã đặt.

### `get_cart_items(conn, user_id)` (`getCartItems`)

Trả các dòng giỏ của user với giá hiện tại của biến thể: `[{"product_id", "variant_id", "quantity", "unit_price"}]`. Giỏ trống trả `[]`; bên gọi tự ném 400 `CART_EMPTY`.

### Thứ tự trong `POST /orders` (một transaction, Nguyễn Thế Châu)

1. `get_cart_items(conn, user_id)`, tính `subtotal`.
2. Có `promotionCode` thì `validate_promotion(conn, …)`.
3. Tạo `orders` (lưu `promotion_id`, `discount_amount`, `total_amount = subtotal − discountAmount + shippingFee`) và `order_item`.
4. `reserve_stock(conn, items)` (C2).
5. Commit. Lỗi ở bất kỳ bước nào thì rollback.

`POST /promotions/validate` chạy bước 1–2 không trong transaction, chỉ để hiển thị trước. Đặt hàng luôn kiểm tra lại.

## C4. Review, báo cáo, hoạt động khách hàng

### `has_delivered_purchase(conn, user_id, product_id)` → `bool` (`hasDeliveredPurchase`)

`true` khi user có ít nhất một đơn `order_status = 'DELIVERED'` chứa một biến thể của sản phẩm. Ứng với `M_Order.checkCompletedPurchase()` trong báo cáo.

```sql
SELECT 1 FROM orders o
JOIN order_item oi ON oi.order_id = o.order_id
JOIN product_variant pv ON pv.variant_id = oi.variant_id
WHERE o.user_id = %s AND o.order_status = 'DELIVERED' AND pv.product_id = %s
LIMIT 1;
```

### Báo cáo đọc thẳng bảng đơn hàng

- Report (Lê Hoàng Việt) chỉ **đọc** `orders`, `order_item`, `payment`, `product`, `category`; không ghi.
- Đơn được tính doanh thu: `order_status IN ('CONFIRMED', 'SHIPPING', 'DELIVERED')`. Khoảng ngày theo Asia/Ho_Chi_Minh.
- Ba chỉ số (JSON):
  - `netRevenue`, **Doanh thu thuần hàng hóa** (chỉ số chính của cả ba báo cáo) = `SUM(subtotal - discount_amount)`.
  - `shippingFee`, **Phí giao hàng thu từ khách** = `SUM(shipping_fee)`.
  - `orderTotal`, **Tổng giá trị đơn** = `SUM(total_amount)`.
- `totalDiscount` = `SUM(discount_amount)`; `averageOrderValue` = `netRevenue / orderCount`, làm tròn đến đồng.
- Theo sản phẩm và danh mục, giảm giá của đơn được phân bổ cho các dòng:
  - Giá trị gốc mỗi dòng = `quantity × unit_price`. Đơn không lưu dòng nào được áp mã nên **phân bổ trên toàn đơn**; không tra cấu hình khuyến mãi hiện tại để tính lại đơn cũ.
  - Phần giảm của dòng tỷ lệ theo giá trị gốc, làm tròn xuống đến đồng; số đồng dư chia theo phần lẻ giảm dần, bằng nhau thì `order_item_id` nhỏ hơn trước. Tổng phân bổ bằng đúng `discount_amount`.
- `TOP_PRODUCTS` xếp theo số lượng bán. Tỷ trọng danh mục tính trên tổng `netRevenue`, bằng 0% khi tổng bằng 0.
- Nguyễn Thế Châu báo trước khi đổi tên cột hay giá trị trạng thái của các bảng này.

### `record_activity(conn, user_id, visitor_id, product_id, activity_type)` (`recordActivity`)

- `activity_type`: `VIEW`, `ADD_TO_CART`, `PURCHASE`. Phải có `user_id` hoặc `visitor_id`, thiếu cả hai thì bỏ qua (không ném lỗi).
- Ai ghi:
  - `VIEW`: frontend gọi `POST /activities` khi mở ProductPage.
  - `ADD_TO_CART`: Cart service sau khi thêm vào giỏ thành công.
  - `PURCHASE`: Order service khi đơn chuyển sang `CONFIRMED`, mỗi sản phẩm một dòng.
- Ghi hoạt động lỗi **không được** làm hỏng thao tác chính: bên gọi bọc `try/except Exception` và chỉ ghi log (`logger.exception`).

### Cookie `vid` (Guest)

- Dependency `ensure_visitor_id` (Trần Quốc Tuấn, `backend/app/dependencies/visitor.py`) đặt `vid = str(uuid.uuid4())` khi chưa có: `HttpOnly; SameSite=Lax; Path=/; Max-Age=31536000` (thêm `Secure` khi chạy HTTPS).
- Chỉ dùng cho gợi ý, không gắn với tài khoản; sau khi đăng nhập dùng `user_id`.

## D. Gợi ý sản phẩm (U11)

1. Lấy hoạt động 90 ngày gần nhất theo `user_id` (nếu đăng nhập) hoặc `visitor_id`.
2. Điểm mỗi danh mục = tổng trọng số của hoạt động trên sản phẩm thuộc danh mục: `VIEW` 1, `ADD_TO_CART` 3, `PURCHASE` 5.
3. Lấy sản phẩm `ACTIVE`, còn hàng (`quantity - reserved_quantity > 0` ở ít nhất một biến thể), bỏ sản phẩm đã mua và `excludeProductId`.
4. Xếp theo điểm danh mục giảm dần, rồi số lượt `PURCHASE` 30 ngày của sản phẩm giảm dần, rồi `product_id` giảm dần. Lấy `limit` sản phẩm, trả `source = 'PERSONALIZED'`.
5. Không có hoạt động nào, hoặc bước 4 không ra sản phẩm nào: trả sản phẩm có nhiều `PURCHASE` nhất 30 ngày (`source = 'BEST_SELLERS'`); chưa có lượt mua nào thì lấy sản phẩm mới nhất.

Yêu cầu: trả trong 2 giây (NFR 3.5). Dùng các index trong `005_tryon_activity_create_tables.sql`.

## U10. Visual Try-On

Cách sinh ảnh preview chốt khi bắt đầu U10 (làm cuối, CP4); đã chốt hướng B (ghép ảnh 2D theo dáng người, xử lý trong bộ nhớ) ở [advanced-features-research.md](../advanced-features-research.md); chi tiết T1–T4 chốt ở CP4. Những điểm đã cố định:
- API `POST /try-on` như trong openapi.yaml; frontend như VisualTryOnPanel trong component-tree.md.
- Không lưu ảnh người dùng hay ảnh preview ở DB, ổ đĩa hay log; chỉ ghi `try_on_session`.
- Quá 10 giây thì trả 504 `TRYON_TIMEOUT` và ghi `FAILED`.
