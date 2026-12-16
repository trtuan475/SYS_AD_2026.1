# Quy ước làm việc

## Git

- `main` luôn chạy được. Không push thẳng vào `main`; mọi thay đổi qua Pull Request. Ngoại lệ: Leader được commit thẳng các thay đổi hạ tầng và tài liệu chung, sau đó thông báo cho nhóm.
- Commit và mở PR bằng `git` (hoặc GitHub Desktop, VS Code), không dùng "Upload files" trên web, để commit có message đúng quy ước và giữ nguyên cấu trúc thư mục.
- Tên branch: `feature/<module>-<mô-tả>`, `fix/<module>-<mô-tả>`, `docs/<mô-tả>`. Ví dụ `feature/auth-login`, `fix/order-stock-reserve`.
- Module: `auth`, `catalog`, `inventory`, `cart`, `order`, `payment`, `promotion`, `review`, `report`, `tryon`, `recommendation`, `infra`.
- Commit message: `<type>(<module>): <mô tả>`; type là `feat`, `fix`, `docs`, `test`, `refactor`, `chore`. Ví dụ `feat(auth): add login API`.
- Mỗi PR cần **1 người review** và CI xanh trước khi merge. Sau design freeze (CP1), PR đổi API hoặc DB cần Leader duyệt.

## API

- Tiền tố: `/api/v1`. Tài nguyên dùng danh từ số nhiều, kebab-case: `/products`, `/orders/{id}`, `/try-on`.
- JSON dùng camelCase (schema kế thừa `CamelModel` trong `backend/app/schemas/base.py` tự đổi từ snake_case). Tiền tệ là số nguyên VND. Thời gian là chuỗi ISO 8601.
- Danh sách có phân trang: `?page=1&limit=20`, trả về `{ data: [...], page, limit, total }`.
- Lỗi luôn theo một format:

  ```json
  { "error": { "code": "OUT_OF_STOCK", "message": "Sản phẩm đã hết hàng", "details": {} } }
  ```

  Ở backend, ném `raise AppError(status, code, message, details)` (`backend/app/errors.py`). Dữ liệu sai kiểu hoặc thiếu trường tự trả 400 `VALIDATION_ERROR`.
- Mã HTTP: 200/201 thành công, 400 dữ liệu sai, 401 chưa đăng nhập, 403 sai quyền, 404 không tìm thấy, 409 xung đột (trùng email, hết hàng), 500 lỗi server.

## Cấu trúc code theo module

Backend: Python 3.12 + FastAPI ([ADR 001](adr/001-tech-stack.md)). Tên file, hàm, biến theo PEP 8 (snake_case); tên lớp PascalCase.

| Module (người phụ trách) | Backend (`backend/app/`) | Frontend |
|---|---|---|
| Auth & User (Trần Quốc Tuấn) | `routers/auth.py`, `routers/users.py`, `services/auth_service.py`, `models/user_model.py`, `models/user_session_model.py`, `dependencies/auth.py` | `pages/LoginPage.jsx`, `RegisterPage.jsx`, `ProfilePage.jsx` |
| Catalog & Inventory (Trần Ngọc Tuấn) | `routers/products.py`, `routers/categories.py`, `routers/inventory.py`, `services/product_service.py`, `services/inventory_service.py`, `models/product_model.py`, ... | `pages/ProductCatalogPage.jsx`, `ProductPage.jsx`, `manage/ProductManagementPage.jsx`, `manage/InventoryManagementPage.jsx` |
| Cart & Order (Nguyễn Thế Châu) | `cart`, `orders`, `payments`, `shipment` (mỗi phần có `routers/<tên>.py`, `services/<tên>_service.py`, `models/<tên>_model.py`) | `pages/ShoppingCartPage.jsx`, `CheckoutPage.jsx`, `OrderTrackingPage.jsx`, `manage/OrderManagementPage.jsx` |
| Promotion, Review, Report (Lê Hoàng Việt) | `promotions`, `reviews`, `reports` | `pages/ProductReviewPage.jsx`, `manage/PromotionManagementPage.jsx`, `manage/SalesReportPage.jsx` |
| Try-On & Recommendation (Phan Hoàng Quân) | `try_on`, `recommendations`, `activity` | `components/VisualTryOn.jsx`, `components/RecommendationSection.jsx` |

- Router (`routers/`) chỉ đọc request, gọi service và trả response; khai báo quyền bằng dependency (`require_auth`, `require_role`). Logic nghiệp vụ đặt ở `services/`, câu SQL đặt ở `models/`, dữ liệu vào/ra API khai báo ở `schemas/`.
- Endpoint viết bằng `def` (không `async def`) vì PyMySQL là thư viện chặn.
- Lấy DB connection bằng `conn: Connection = Depends(get_conn)`. Nhiều câu SQL cần cùng thành công thì bọc `with transaction(conn):`. Hàm service nhận `conn`, không tự commit (`backend/app/db.py`).
- Mỗi router mới thêm một dòng `include_router` trong `backend/app/routers/__init__.py`.
- Test đặt ở `backend/tests/test_<module>.py`, chạy bằng `pytest`. Fixture có sẵn trong `tests/conftest.py`: `client` (không cần DB), `db_conn` và `db_client` (cần MySQL, tự rollback sau mỗi test nên DB dev không bị bẩn). CI chạy MySQL thật, nạp migration và seed, rồi chạy toàn bộ test kèm coverage.
- Dữ liệu mẫu: mỗi module thêm `backend/db/seeds/NNN_<module>_seed.sql`, chạy lại được nhiều lần (xem `backend/db/README.md`).
- Ảnh upload (avatar, ảnh sản phẩm) lưu vào `settings.upload_dir/<loại>/<tên ngẫu nhiên>` và lưu DB đường dẫn `/uploads/<loại>/<tên>`; backend phục vụ thư mục này tại `/uploads`.
- Việc chạy định kỳ (huỷ đơn quá hạn) đăng ký trong `backend/app/jobs.py`, không tự tạo thread hay vòng lặp riêng.
- Migration: `backend/db/migrations/NNN_<module>_<mô-tả>.sql`.

## Bảo mật (theo NFR mục 3.5)

- Mật khẩu hash bằng bcrypt. Không log mật khẩu, token hay thông tin thanh toán.
- Mọi input được validate ở server (schema Pydantic). SQL luôn dùng tham số (`%s` của PyMySQL), không nối chuỗi hay f-string.
- Không commit `.env`. Thêm biến mới thì cập nhật `.env.example`.
