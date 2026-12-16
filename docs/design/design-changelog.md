# Nhật ký thay đổi thiết kế so với báo cáo Part 1–4

> Mọi chỗ thiết kế chi tiết khác với [báo cáo Part 1–4](../report/SYSAD_Report_Part1-4.md) đều ghi vào đây, để cuối kỳ cập nhật lại báo cáo cho khớp với hệ thống thật.
>
> Thêm dòng mới lên đầu bảng. Trạng thái: `Đề xuất` → `Đã chốt` (sau khi người phụ trách liên quan đồng ý) → `Đã cập nhật báo cáo`.

| Ngày | Mục báo cáo | Thay đổi | Lý do | Người đề xuất | Trạng thái |
|---|---|---|---|---|---|
| 16/12/2026 | 4.2.1.5, 4.2.3.3 Session | Chốt C1: cookie `sid` (HttpOnly, SameSite=Lax), hết hạn sau 30 phút không hoạt động, middleware `loadSession` / `requireAuth` / `requireRole` gắn `req.currentUser`. `user_session.session_id` lưu SHA-256 của token. `M_UserSession.invalidateSession()` nhận `session_id` thay vì `user_id`, cho khớp `C_SessionController` và cho phép đăng nhập nhiều thiết bị | Báo cáo chưa nêu cơ chế session; hai lớp trong báo cáo ghi đầu vào `invalidateSession()` khác nhau | Trần Quốc Tuấn | Đã chốt (16/12, C1, xem auth-design.md) |
| 16/12/2026 | 4.3.2 Data Storage (bảng `user`, `user_session`) | `role`, `status` dùng `ENUM`; thêm `user.updated_at`; username và email so sánh không phân biệt hoa thường; đăng nhập bằng username hoặc email qua một trường `identifier` | Ràng buộc giá trị ngay trong DB; cần biết lần sửa hồ sơ cuối; tránh 2 tài khoản chỉ khác hoa thường | Trần Quốc Tuấn | Đã chốt (16/12) |
| 16/12/2026 | 4.3.2 Data Storage (bảng `payment`) | Tách `transaction_ref` thành `merchant_transaction_ref` (mã mình gửi đi, unique) và `provider_transaction_ref` (mã cổng thanh toán trả về, unique khi có); thêm `provider_request_id`, mã kết quả từ cổng, `updated_at`. Giữ tên cột `gateway` | Cần lưu mã giao dịch trước khi chuyển hướng và đối soát IPN (xem docs/payment-integration.md mục 5.2) | Nguyễn Thế Châu | Đề xuất |
| 16/12/2026 | 4.3.2 Data Storage | Quy định hành vi `ON DELETE` cho 21 khoá ngoại; không xoá cứng user, category, product, promotion (chỉ đổi trạng thái) | Báo cáo chưa nêu hành vi khi xoá; cần giữ lịch sử đơn hàng và xoá được dữ liệu cá nhân | Trần Quốc Tuấn | Đã chốt (F0–F8, xem erd.md) |
| 16/12/2026 | 4.4.3 Screen Flow | Staff, Admin không dùng các trang mua hàng; sai role hiện trang 403, Guest chuyển tới `/login` | Báo cáo chưa nêu cách xử lý khi vào trang sai quyền | Trần Quốc Tuấn | Đã chốt (Q2, Q3, xem rbac-matrix.md) |
| 15/12/2026 | 4.4.3 Screen Flow | Thêm route `/register` cho RegisterPage | Báo cáo chưa ghi route cho màn hình đăng ký | Trần Quốc Tuấn | Đã chốt (16/12, Q1) |
| 15/12/2026 | 4.3.2 Data Storage | Đổi kiểu dữ liệu sang MySQL: `DATETIME2` → `DATETIME`, `NVARCHAR(n)` → `VARCHAR(n)` (bảng mã utf8mb4) | Báo cáo dùng kiểu của SQL Server, nhóm dùng MySQL 8.4 (ADR 001) | Trần Quốc Tuấn | Đề xuất |
