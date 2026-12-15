# Ma trận phân quyền (RBAC)

> Phụ trách: Trần Quốc Tuấn · Hạn: CP1 (16/12/2026)
>
> Phần route màn hình lấy từ mục 4.4.3 (Screen Flow) của báo cáo. Phần API do từng người phụ trách điền theo endpoint trong [openapi.yaml](../api/openapi.yaml).

Ký hiệu: ✅ được phép · ❌ bị chặn · ↪ chuyển hướng.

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
| `/cart` | ShoppingCartPage | U6 | ↪ | ✅ | ❌ | ❌ | Guest về `/login` |
| `/checkout` | CheckoutPage | U7 | ↪ | ✅ | ❌ | ❌ | Guest về `/login` |
| `/orders` | OrderTrackingPage | U8 | ↪ | ✅ | ❌ | ❌ | Guest về `/login` |
| `/orders/:id/review` | ProductReviewPage | U9 | ↪ | ✅ | ❌ | ❌ | Guest về `/login` |
| `/manage/products` | ProductManagementPage | A1 | ↪ | ❌ | ✅ | ✅ | |
| `/manage/inventory` | InventoryManagementPage | A2 | ↪ | ❌ | ✅ | ✅ | |
| `/manage/orders` | OrderManagementPage | A3 | ↪ | ❌ | ✅ | ✅ | |
| `/manage/promotions` | PromotionManagementPage | A4 | ↪ | ❌ | ❌ | ✅ | |
| `/manage/reports` | SalesReportPage | A5 | ↪ | ❌ | ❌ | ✅ | |

**Cần chốt ở CP1:**
- [ ] Báo cáo chưa ghi route cho RegisterPage. Đang đề xuất `/register`.
- [ ] Staff và Admin có được vào `/cart`, `/checkout` để tự mua hàng không? Mục 4.4.3 chỉ ghi Staff được đưa vào Operations Portal. Đang đề xuất ❌.
- [ ] Customer vào `/manage/*` thì hiện trang 403 hay chuyển về trang chủ?

## 2. API (backend)

Mỗi người điền endpoint của module mình. Role phải khớp `x-roles` trong openapi.yaml.

| Endpoint | Người phụ trách | Guest | Customer | Staff | Admin | Ghi chú (ví dụ: chỉ được sửa dữ liệu của chính mình) |
|---|---|:--:|:--:|:--:|:--:|---|
| `GET /health` | Trần Quốc Tuấn | ✅ | ✅ | ✅ | ✅ | |
| | Trần Quốc Tuấn | | | | | |
| | Trần Ngọc Tuấn | | | | | |
| | Nguyễn Thế Châu | | | | | |
| | Lê Hoàng Việt | | | | | |
| | Phan Hoàng Quân | | | | | |
