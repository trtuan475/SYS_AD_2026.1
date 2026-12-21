# Rà soát CP0–CP2 ngày 21/12/2026

Đối chiếu [kế hoạch](../plan.md), [test plan](test-plan.md) và [OpenAPI](api/openapi.yaml) với main `eec827a`, [#16](https://github.com/trtuan475/SYS_AD_2026.1/pull/16) `02dd587` và [#17](https://github.com/trtuan475/SYS_AD_2026.1/pull/17) `72be9b6`. CI riêng của cả ba commit đều xanh.

## CP0 và CP1

- CP0 có ADR, Docker Compose, CI và ba tài liệu khảo sát. Cần xác nhận kết quả chạy Compose trên cả năm máy.
- CP1 có 17 bảng trong migration, ERD, 51 thao tác API có khai báo role, bảng 16 màn hình và danh sách test case. Checklist nghiệm thu trong plan còn mở. Cần xác nhận review chéo, các bên đồng ý hợp đồng và đối chiếu thay đổi với báo cáo.
- [Bảng đối chiếu](design/sequence-class-check.md) còn đánh dấu thiếu ở A1 (uploadProductImage) và A2 (releaseStock, commitStock). Đã ghi changelog. Ngọc Tuấn đối chiếu sơ đồ trước khi đánh dấu hoàn tất.
- Quốc Tuấn rà lại bản nháp U10/U11 và các ca kiểm thử, nhờ thành viên khác review độc lập. Châu và Việt đồng bộ đặc tả 4.4.2.9 và 4.4.2.11 về VNPay/MoMo và review tự duyệt.

## CP2 chưa đạt

Đếm theo phương thức HTTP và đường dẫn, gồm cả hai health check. Có route chưa chứng minh đúng schema hay đủ test. U10 nằm trong OpenAPI dưới dạng đặc tả tạm hoãn.

| Phạm vi | Số thao tác khớp OpenAPI | Trạng thái |
|---|---:|---|
| Health, Auth/User, Catalog/Inventory | 19 | Trên main |
| Cart, Order, Payment | 18 | #16 |
| Review | 3 | #17 |
| Shipment | 1 | Thiếu |
| Promotion và Sales Report | 7 | Thiếu |
| Activity và Recommendation | 2 | Đã triển khai trên nhánh bàn giao |
| Try-On | 1 | Tạm hoãn, xem xét khi các tính năng còn lại hoàn thành |

### Việc cần làm

1. **Trần Quốc Tuấn** đã triển khai `ensure_visitor_id`, C4 `record_activity`, `POST /activities` chỉ nhận VIEW, `GET /recommendations` theo hợp đồng D, seed activity và test API cho Guest, Customer, Staff, Admin. Trang chủ đọc dữ liệu gợi ý từ API mới.
2. **Nguyễn Thế Châu** bổ sung `PATCH /admin/orders/{id}/shipment`. Phối hợp với Quốc Tuấn ghi ADD_TO_CART và dùng C4 cho PURCHASE, tránh ghi hai lần. #16 có seed năm trạng thái. Commit 02dd587 đã sửa SQL giữ vận đơn khi DELIVERED, test mới chỉ kiểm tra SQL bằng mock. Cần xác minh lại dữ liệu thật và thanh toán sandbox.
3. **Lê Hoàng Việt** bổ sung `POST /promotions/validate`, GET và POST trên `/admin/promotions`, GET và PUT trên `/admin/promotions/{id}`, `PATCH /admin/promotions/{id}/status` và `GET /admin/reports/sales`. Hàm validate_promotion đã có. Bổ sung test DB cho promotion_model. Chuyển phần kiểm tra mua hàng sang hàm C4 của Order khi tích hợp.
4. **Trần Ngọc Tuấn** bổ sung variant còn đúng một sản phẩm vào seed 002 cho TC-A2-04. Kiểm tra xếp hạng tìm kiếm theo độ liên quan vì product_model đang sắp theo product_id giảm dần.
5. **Tích hợp** gộp cả hai nhóm import và include_router trong backend/app/routers/__init__.py. Lần chạy chung trước (#16 b84c14e và #17 72be9b6) đạt 136/137. Việt cần cô lập dữ liệu test_submit_review_requires_delivered_order vì seed 004 đã có đơn DELIVERED cho cùng khách và sản phẩm. Chưa chạy lại bản gộp mới.
6. **Nghiệm thu** chạy lại trên MySQL 8.4 với đủ seed, xác nhận mỗi thao tác có ít nhất một test API, schema và quyền khớp OpenAPI, coverage app/ ≥ 60% và CI xanh. CI hiện in coverage nhưng chưa đặt ngưỡng tự động.

## Kiểm thử nhánh bàn giao

MySQL 8.4 chạy đủ migration và seed. Chạy lại seed thành công. Backend đạt 89 test và 92,48% coverage app/. Ruff, frontend lint và Vite build đều đạt. Kết quả này đo trên nhánh bàn giao trước khi tích hợp #16 và #17.
