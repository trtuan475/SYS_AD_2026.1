# Database

- `migrations/`: SQL tạo/sửa bảng, đặt tên `NNN_<module>_<mô-tả>.sql` (ví dụ `001_auth_create_user.sql`). Không sửa migration đã merge; muốn đổi thì thêm file mới.
- `seeds/`: dữ liệu mẫu cho demo (tài khoản 3 role, sản phẩm, đơn hàng).

Thiết kế bảng: xem mục 4.3 trong [báo cáo](../../docs/report/SYSAD_Report_Part1-4.md).
