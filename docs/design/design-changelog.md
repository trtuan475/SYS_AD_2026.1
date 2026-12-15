# Nhật ký thay đổi thiết kế so với báo cáo Part 1–4

> Mọi chỗ thiết kế chi tiết khác với [báo cáo Part 1–4](../report/SYSAD_Report_Part1-4.md) đều ghi vào đây, để cuối kỳ cập nhật lại báo cáo cho khớp với hệ thống thật.
>
> Thêm dòng mới lên đầu bảng. Trạng thái: `Đề xuất` → `Đã chốt` (sau khi người phụ trách liên quan đồng ý) → `Đã cập nhật báo cáo`.

| Ngày | Mục báo cáo | Thay đổi | Lý do | Người đề xuất | Trạng thái |
|---|---|---|---|---|---|
| 15/12/2026 | 4.4.3 Screen Flow | Thêm route `/register` cho RegisterPage | Báo cáo chưa ghi route cho màn hình đăng ký | Trần Quốc Tuấn | Đề xuất |
| 15/12/2026 | 4.3.2 Data Storage | Đổi kiểu dữ liệu sang MySQL: `DATETIME2` → `DATETIME`, `NVARCHAR(n)` → `VARCHAR(n)` (bảng mã utf8mb4) | Báo cáo dùng kiểu của SQL Server, nhóm dùng MySQL 8.4 (ADR 001) | Trần Quốc Tuấn | Đề xuất |
