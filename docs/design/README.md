# Thiết kế chi tiết (CP1 · hạn 16/12/2026)

Thư mục này chứa sản phẩm của checkpoint CP1 (design freeze). Mỗi người điền phần của module mình vào các file dưới đây và mở PR riêng. Sau buổi họp CP1, mọi thay đổi API hoặc DB phải qua PR và được Trần Quốc Tuấn duyệt.

| File | Nội dung | Người phụ trách |
|---|---|---|
| [../api/openapi.yaml](../api/openapi.yaml) | Đặc tả API: mỗi phương thức public của Controller ứng với một endpoint, có role | Mỗi người điền endpoint của module mình |
| [erd.md](erd.md) | ERD tổng 17 bảng và khoá ngoại xuyên module | Trần Quốc Tuấn gộp; mỗi người kiểm tra bảng của mình |
| `../../backend/db/migrations/` | File SQL tạo bảng (`NNN_<module>_<mô-tả>.sql`) | Mỗi người viết cho bảng của mình |
| [auth-design.md](auth-design.md) | Thiết kế mật khẩu, session, middleware `requireAuth` / `requireRole` dùng chung (C1, đã chốt) | Trần Quốc Tuấn |
| [module-contracts.md](module-contracts.md) | Hàm gọi giữa các module: mã khuyến mãi, review, báo cáo, hoạt động khách hàng, công thức gợi ý (C3, C4, D, đã chốt) | Trần Quốc Tuấn |
| [rbac-matrix.md](rbac-matrix.md) | Ma trận phân quyền route và API theo role | Trần Quốc Tuấn; mỗi người điền API của mình |
| [component-tree.md](component-tree.md) | Cây component, state, API gọi tới cho 16 màn hình | Mỗi người điền màn hình của mình |
| [sequence-class-check.md](sequence-class-check.md) | Đối chiếu message trong sequence diagram với method của lớp | Mỗi người làm use case của mình |
| [test-cases.md](test-cases.md) | Test case cho 16 use case | Mỗi người viết; Phan Hoàng Quân gộp vào [Test Plan](../test-plan.md) |
| [design-changelog.md](design-changelog.md) | Các thay đổi so với báo cáo Part 1–4 | Ai thay đổi thì ghi |

## Phần việc của từng người

| Người phụ trách | Use case | Bảng | Màn hình |
|---|---|---|---|
| Trần Quốc Tuấn | U1–U4 | user, user_session | RegisterPage, LoginPage, ProfilePage, Logout modal, layout HomePage |
| Trần Ngọc Tuấn | U5, A1, A2 | category, product, product_variant, inventory | ProductCatalogPage, ProductPage, ProductManagementPage, InventoryManagementPage |
| Nguyễn Thế Châu | U6, U7, U8, A3 | shopping_cart, cart_item, orders, order_item, payment, shipment | ShoppingCartPage, CheckoutPage, OrderTrackingPage, OrderManagementPage |
| Lê Hoàng Việt | U9, A4, A5 | promotion, promotion_product, review | ProductReviewPage, PromotionManagementPage, SalesReportPage |
| Phan Hoàng Quân | U10, U11 | try_on_session, customer_activity | VisualTryOn và RecommendationSection (nhúng vào ProductPage, HomePage) |

## Tiêu chí đạt CP1

- [ ] `openapi.yaml` có đủ endpoint cho 13 Controller, mỗi endpoint có `x-roles`.
- [ ] Migration tạo đủ 17 bảng, chạy `docker compose down -v && docker compose up` không lỗi.
- [ ] `erd.md` khớp với migration; bảng khoá ngoại xuyên module đã được tích chốt hết.
- [ ] `sequence-class-check.md` không còn dòng ❌.
- [ ] `component-tree.md` đủ 16 màn hình.
- [ ] `test-cases.md`: mỗi use case có ít nhất 1 test case Chính và 1 test case Lỗi.
- [ ] Chữ ký hàm ở các điểm nối giữa module (mục 1 trong [plan.md](../../plan.md)) đã được hai bên đồng ý.
- [ ] Mọi thay đổi so với báo cáo đã ghi trong `design-changelog.md`.
