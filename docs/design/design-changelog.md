# Nhật ký thay đổi thiết kế so với báo cáo Part 1–4

> Mọi chỗ thiết kế chi tiết khác với [báo cáo Part 1–4](../report/SYSAD_Report_Part1-4.md) đều ghi vào đây, để cuối kỳ cập nhật lại báo cáo cho khớp với hệ thống thật.
>
> Thêm dòng mới lên đầu bảng. Trạng thái: `Đề xuất` → `Đã chốt` (sau khi người phụ trách liên quan đồng ý) → `Đã cập nhật báo cáo`.

| Ngày | Mục báo cáo | Thay đổi | Lý do | Người đề xuất | Trạng thái |
|---|---|---|---|---|---|
| 16/12/2026 | 4.2.1 & 4.3.2 Inventory | Chốt **Cách B** cho tồn kho (`quantity` = tổng, còn bán được = `quantity - reserved_quantity`, thêm `CHECK (reserved_quantity <= quantity)`). Bổ sung `releaseStock(conn, items)` và `commitStock(conn, items)` chạy cùng transaction với `reserveStock`; `PATCH /inventory/:id` trả 409 nếu đặt `< reserved_quantity`. | Chống oversell khi đặt hàng đồng thời và giữ nhất quán dữ liệu với module Order (Nguyễn Thế Châu) | Trần Ngọc Tuấn | Đề xuất |
| 16/12/2026 | 4.2.3 & 4.3.2 Catalog | Dùng `ENUM`, `TIMESTAMP`, `JSON` cho MySQL 8.4; thêm `FULLTEXT INDEX ... WITH PARSER ngram` cho `product(name, description)`; bổ sung `C_ProductController.uploadProductImage()`. | Tương thích MySQL 8.4 (ADR 001), hỗ trợ tìm kiếm từ tiếng Việt 2 ký tự (như "áo") và nghiệp vụ upload ảnh sản phẩm | Trần Ngọc Tuấn | Đề xuất |
| 16/12/2026 | 4.3.2 Data Storage | Quy định hành vi `ON DELETE` cho 21 khoá ngoại; không xoá cứng user, category, product, promotion (chỉ đổi trạng thái) | Báo cáo chưa nêu hành vi khi xoá; cần giữ lịch sử đơn hàng và xoá được dữ liệu cá nhân | Trần Quốc Tuấn | Đã chốt (F0–F8, xem erd.md) |
| 16/12/2026 | 4.4.3 Screen Flow | Staff, Admin không dùng các trang mua hàng; sai role hiện trang 403, Guest chuyển tới `/login` | Báo cáo chưa nêu cách xử lý khi vào trang sai quyền | Trần Quốc Tuấn | Đã chốt (Q2, Q3, xem rbac-matrix.md) |
| 15/12/2026 | 4.4.3 Screen Flow | Thêm route `/register` cho RegisterPage | Báo cáo chưa ghi route cho màn hình đăng ký | Trần Quốc Tuấn | Đã chốt (16/12, Q1) |
| 15/12/2026 | 4.3.2 Data Storage | Đổi kiểu dữ liệu sang MySQL: `DATETIME2` → `DATETIME`, `NVARCHAR(n)` → `VARCHAR(n)` (bảng mã utf8mb4) | Báo cáo dùng kiểu của SQL Server, nhóm dùng MySQL 8.4 (ADR 001) | Trần Quốc Tuấn | Đề xuất |
