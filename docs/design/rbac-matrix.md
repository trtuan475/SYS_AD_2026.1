# Ma trận phân quyền (RBAC)

> Phụ trách: Trần Quốc Tuấn · Hạn: CP1 (16/12/2026)
>
> Phần route màn hình lấy từ mục 4.4.3 (Screen Flow) của báo cáo. Phần API do từng người phụ trách điền theo endpoint trong [openapi.yaml](../api/openapi.yaml).

Ký hiệu: ✅ được phép · ❌ bị chặn (hiện trang 403 có nút về trang chủ) · ↪ chuyển hướng.

## 1. Route màn hình (frontend)

| Route | Màn hình | Use case | Guest | Customer | Staff | Admin | Khi bị chặn |
|---|---|---|:--:|:--:|:--:|:--:|---|
| `/` | HomePage | U5, U11 | ✅ | ✅ | ✅ | ✅ | |
| `/products` | ProductCatalogPage | U5 | ✅ | ✅ | ✅ | ✅ | |
| `/products/:id` | ProductPage | U5, U10 | ✅ | ✅ | ✅ | ✅ | |
| `/register` | RegisterPage | U1 | ✅ | ↪ | ↪ | ↪ | Đã đăng nhập thì về trang chủ hoặc portal |
| `/login` | LoginPage | U2 | ✅ | ↪ | ↪ | ↪ | Đã đăng nhập thì về trang chủ hoặc portal |
| `/profile` | ProfilePage | U4 | ↪ | ✅ | ✅ | ✅ | Guest về `/login`, đăng nhập xong quay lại |
| Logout modal | AccountPage modal | U3 | ❌ | ✅ | ✅ | ✅ | |
| `/cart` | ShoppingCartPage | U6 | ↪ | ✅ | ❌ | ❌ | Guest về `/login`; Staff, Admin hiện trang 403 |
| `/checkout` | CheckoutPage | U7 | ↪ | ✅ | ❌ | ❌ | Guest về `/login`; Staff, Admin hiện trang 403 |
| `/orders` | OrderTrackingPage | U8 | ↪ | ✅ | ❌ | ❌ | Guest về `/login`; Staff, Admin hiện trang 403 |
| `/orders/:id/review` | ProductReviewPage | U9 | ↪ | ✅ | ❌ | ❌ | Guest về `/login`; Staff, Admin hiện trang 403 |
| `/manage/products` | ProductManagementPage | A1 | ↪ | ❌ | ✅ | ✅ | Guest về `/login`; sai role hiện trang 403 |
| `/manage/inventory` | InventoryManagementPage | A2 | ↪ | ❌ | ✅ | ✅ | Guest về `/login`; sai role hiện trang 403 |
| `/manage/orders` | OrderManagementPage | A3 | ↪ | ❌ | ✅ | ✅ | Guest về `/login`; sai role hiện trang 403 |
| `/manage/promotions` | PromotionManagementPage | A4 | ↪ | ❌ | ❌ | ✅ | Guest về `/login`; sai role hiện trang 403 |
| `/manage/reports` | SalesReportPage | A5 | ↪ | ❌ | ❌ | ✅ | Guest về `/login`; sai role hiện trang 403 |

**Đã chốt (16/12/2026):**
- **Q1.** RegisterPage dùng route `/register`.
- **Q2.** Staff và Admin **không** dùng các trang mua hàng (`/cart`, `/checkout`, `/orders`, `/orders/:id/review`). Muốn mua thì dùng tài khoản Customer riêng. Lý do: báo cáo chỉ ghi Customer là người thực hiện U6–U9; tách vai trò để Staff không tự xử lý đơn của chính mình.
- **Q3.** Đã đăng nhập nhưng sai role thì hiện **trang 403** có nút về trang chủ; Guest vào trang cần đăng nhập thì chuyển tới `/login` và quay lại trang cũ sau khi đăng nhập.

## 2. API (backend)

Mỗi người điền endpoint của module mình. Role phải khớp `x-roles` trong openapi.yaml.

Quy tắc lỗi (theo Q3): chưa đăng nhập hoặc session hết hạn trả `401 UNAUTHENTICATED`; đã đăng nhập nhưng sai role trả `403 FORBIDDEN`.

| Endpoint | Người phụ trách | Guest | Customer | Staff | Admin | Ghi chú (ví dụ: chỉ được sửa dữ liệu của chính mình) |
|---|---|:--:|:--:|:--:|:--:|---|
| `GET /health` | Trần Quốc Tuấn | ✅ | ✅ | ✅ | ✅ | |
| `GET /health/db` | Trần Quốc Tuấn | ✅ | ✅ | ✅ | ✅ | Kiểm tra kết nối DB cho trang chủ; DB lỗi trả 503 |
| `POST /auth/register` | Trần Quốc Tuấn | ✅ | ↪ | ↪ | ↪ | Đã đăng nhập thì frontend không hiện form; API không chặn |
| `POST /auth/login` | Trần Quốc Tuấn | ✅ | ✅ | ✅ | ✅ | Đăng nhập lại thì huỷ session cũ |
| `POST /auth/logout` | Trần Quốc Tuấn | ✅ | ✅ | ✅ | ✅ | Không có session vẫn trả 204 |
| `GET /users/me` | Trần Quốc Tuấn | ❌ 401 | ✅ | ✅ | ✅ | Chỉ hồ sơ của chính mình |
| `PUT /users/me` | Trần Quốc Tuấn | ❌ 401 | ✅ | ✅ | ✅ | Chỉ hồ sơ của chính mình; không đổi được username, email, role, status |
| `POST /users/me/avatar` | Trần Quốc Tuấn | ❌ 401 | ✅ | ✅ | ✅ | Chỉ ảnh của chính mình; JPG, PNG, WEBP ≤ 2 MB |
| `GET /categories` | Trần Ngọc Tuấn | ✅ | ✅ | ✅ | ✅ |  |
| `POST /categories` | Trần Ngọc Tuấn | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `GET /products` | Trần Ngọc Tuấn | ✅ | ✅ | ✅ | ✅ |  |
| `POST /products` | Trần Ngọc Tuấn | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `GET /products/{id}` | Trần Ngọc Tuấn | ✅ | ✅ | ✅ | ✅ |  |
| `PUT /products/{id}` | Trần Ngọc Tuấn | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `PATCH /products/{id}/deactivate` | Trần Ngọc Tuấn | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `POST /products/upload-image` | Trần Ngọc Tuấn | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `GET /inventory` | Trần Ngọc Tuấn | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `GET /inventory/{id}` | Trần Ngọc Tuấn | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `PATCH /inventory/{id}` | Trần Ngọc Tuấn | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `GET /cart` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 | Chỉ giỏ của chính mình |
| `DELETE /cart` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 |  |
| `POST /cart/items` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 |  |
| `PATCH /cart/items/{id}` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 |  |
| `DELETE /cart/items/{id}` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 |  |
| `POST /orders` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 | Bắt buộc header Idempotency-Key; server tự tính tiền và giảm giá |
| `GET /orders` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 |  |
| `GET /orders/{id}` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 | Đơn của người khác trả 404 |
| `PATCH /orders/{id}` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 | Chỉ đơn PENDING chưa hết hạn của chính mình |
| `POST /orders/{id}/payment-retry` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 | Chỉ đơn PENDING chưa hết hạn (15 phút) |
| `POST /orders/{id}/cancel` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 | Chỉ đơn PENDING của chính mình; trả hàng về kho |
| `GET /orders/{id}/tracking` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 |  |
| `GET /payments/{id}/status` | Nguyễn Thế Châu | ❌ 401 | ✅ | ❌ 403 | ❌ 403 |  |
| `GET /payments/vnpay/ipn` | Nguyễn Thế Châu | ✅ | ✅ | ✅ | ✅ | Không cần đăng nhập; bắt buộc kiểm tra chữ ký |
| `POST /payments/momo/ipn` | Nguyễn Thế Châu | ✅ | ✅ | ✅ | ✅ | Không cần đăng nhập; bắt buộc kiểm tra chữ ký |
| `GET /admin/orders` | Nguyễn Thế Châu | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `GET /admin/orders/{id}` | Nguyễn Thế Châu | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `PATCH /admin/orders/{id}/status` | Nguyễn Thế Châu | ❌ 401 | ❌ 403 | ✅ | ✅ | Chỉ CONFIRMED → SHIPPING → DELIVERED, huỷ đơn PENDING (order-state-machine.md) |
| `PATCH /admin/orders/{id}/shipment` | Nguyễn Thế Châu | ❌ 401 | ❌ 403 | ✅ | ✅ |  |
| `GET /products/{id}/reviews` | Lê Hoàng Việt | ✅ | ✅ | ✅ | ✅ | Chỉ review `APPROVED`; không trả email người viết |
| `GET /reviews/eligibility` | Lê Hoàng Việt | ❌ 401 | ✅ | ❌ 403 | ❌ 403 | Chỉ đơn của chính mình; đơn người khác trả 404 |
| `POST /reviews` | Lê Hoàng Việt | ❌ 401 | ✅ | ❌ 403 | ❌ 403 | Chỉ sản phẩm trong đơn `DELIVERED` của chính mình; mỗi sản phẩm một lần |
| `POST /promotions/validate` | Lê Hoàng Việt | ❌ 401 | ✅ | ❌ 403 | ❌ 403 | Server tự lấy giỏ của chính mình, không nhận số tiền từ client |
| `GET /admin/promotions` | Lê Hoàng Việt | ❌ 401 | ❌ 403 | ❌ 403 | ✅ |  |
| `POST /admin/promotions` | Lê Hoàng Việt | ❌ 401 | ❌ 403 | ❌ 403 | ✅ |  |
| `GET /admin/promotions/{id}` | Lê Hoàng Việt | ❌ 401 | ❌ 403 | ❌ 403 | ✅ |  |
| `PUT /admin/promotions/{id}` | Lê Hoàng Việt | ❌ 401 | ❌ 403 | ❌ 403 | ✅ |  |
| `PATCH /admin/promotions/{id}/status` | Lê Hoàng Việt | ❌ 401 | ❌ 403 | ❌ 403 | ✅ | Không xoá cứng (F0) |
| `GET /admin/reports/sales` | Lê Hoàng Việt | ❌ 401 | ❌ 403 | ❌ 403 | ✅ |  |
| `POST /try-on` | Phan Hoàng Quân | ✅ | ✅ | ✅ | ✅ | Không lưu ảnh; user_id NULL nếu là Guest |
| `GET /recommendations` | Phan Hoàng Quân | ✅ | ✅ | ✅ | ✅ | Guest nhận diện qua cookie `vid` |
| `POST /activities` | Phan Hoàng Quân | ✅ | ✅ | ✅ | ✅ | Chỉ nhận `VIEW`; ADD_TO_CART, PURCHASE do backend ghi |
