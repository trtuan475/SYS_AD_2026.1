# Quy ước làm việc

## Git

- `main` luôn chạy được. Không push thẳng vào `main`; mọi thay đổi qua Pull Request.
- Tên branch: `feature/<module>-<mô-tả>`, `fix/<module>-<mô-tả>`, `docs/<mô-tả>`. Ví dụ `feature/auth-login`, `fix/order-stock-reserve`.
- Module: `auth`, `catalog`, `inventory`, `cart`, `order`, `payment`, `promotion`, `review`, `report`, `tryon`, `recommendation`, `infra`.
- Commit message: `<type>(<module>): <mô tả>`; type là `feat`, `fix`, `docs`, `test`, `refactor`, `chore`. Ví dụ `feat(auth): add login API`.
- Mỗi PR cần **1 người review** và CI xanh trước khi merge. Sau design freeze (CP1), PR đổi API hoặc DB cần Leader duyệt.

## API

- Tiền tố: `/api/v1`. Tài nguyên dùng danh từ số nhiều, kebab-case: `/products`, `/orders/:id`, `/try-on`.
- JSON dùng camelCase. Tiền tệ là số nguyên VND. Thời gian là chuỗi ISO 8601.
- Danh sách có phân trang: `?page=1&limit=20`, trả về `{ data: [...], page, limit, total }`.
- Lỗi luôn theo một format:

  ```json
  { "error": { "code": "OUT_OF_STOCK", "message": "Sản phẩm đã hết hàng", "details": {} } }
  ```

  Ở backend, ném `new AppError(status, code, message, details)` (`backend/src/utils/AppError.js`).
- Mã HTTP: 200/201 thành công, 400 dữ liệu sai, 401 chưa đăng nhập, 403 sai quyền, 404 không tìm thấy, 409 xung đột (trùng email, hết hàng), 500 lỗi server.

## Cấu trúc code theo module

| Module (người phụ trách) | Backend | Frontend |
|---|---|---|
| Auth & User (Trần Quốc Tuấn) | `routes/auth.routes.js`, `controllers/auth.controller.js`, `models/user.model.js`, `models/userSession.model.js` | `pages/LoginPage.jsx`, `RegisterPage.jsx`, `ProfilePage.jsx` |
| Catalog & Inventory (Trần Ngọc Tuấn) | `product.*`, `category.*`, `inventory.*` | `pages/ProductCatalogPage.jsx`, `ProductPage.jsx`, `manage/ProductManagementPage.jsx`, `manage/InventoryManagementPage.jsx` |
| Cart & Order (Nguyễn Thế Châu) | `cart.*`, `order.*`, `payment.*`, `shipment.*` | `pages/ShoppingCartPage.jsx`, `CheckoutPage.jsx`, `OrderTrackingPage.jsx`, `manage/OrderManagementPage.jsx` |
| Promotion, Review, Report (Lê Hoàng Việt) | `promotion.*`, `review.*`, `report.*` | `pages/ProductReviewPage.jsx`, `manage/PromotionManagementPage.jsx`, `manage/SalesReportPage.jsx` |
| Try-On & Recommendation (Phan Hoàng Quân) | `tryOn.*`, `recommendation.*`, `customerActivity.*` | `components/VisualTryOn.jsx`, `components/RecommendationSection.jsx` |

- Controller chỉ đọc request, gọi service/model và trả response. Logic nghiệp vụ đặt ở `services/`, câu SQL đặt ở `models/`.
- Migration: `backend/db/migrations/NNN_<module>_<mô-tả>.sql`.

## Bảo mật (theo NFR mục 3.5)

- Mật khẩu hash bằng bcrypt. Không log mật khẩu, token hay thông tin thanh toán.
- Mọi input được validate ở server. SQL luôn dùng tham số (`?`), không nối chuỗi.
- Không commit `.env`. Thêm biến mới thì cập nhật `.env.example`.
