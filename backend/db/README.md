# Database

- `migrations/`: SQL tạo/sửa bảng, đặt tên `NNN_<module>_<mô-tả>.sql` (ví dụ `001_auth_create_user.sql`). Không sửa migration đã merge; muốn đổi thì thêm file mới.
- `seeds/`: dữ liệu mẫu cho demo và test, đặt tên `NNN_<module>_seed.sql` (ví dụ `001_auth_seed.sql`). Số thứ tự theo migration của module để bảng cha có dữ liệu trước.

## Seed phải chạy lại được

Backend trong Docker tự chạy seed mỗi lần khởi động, CI cũng chạy seed trước khi test. Vì vậy mỗi câu `INSERT` phải chạy lại nhiều lần mà không lỗi:

```sql
INSERT INTO category (category_id, name) VALUES (1, 'Áo'), (2, 'Quần')
AS new ON DUPLICATE KEY UPDATE name = new.name;
```

Ghi id cố định (1, 2, 3...) cho dữ liệu mẫu để seed của module khác tham chiếu được, ví dụ đơn mẫu trỏ tới `user_id` của `customer1` và `variant_id` của sản phẩm mẫu.

## Lệnh

| Lệnh (trong `backend/`, hoặc thêm `docker compose exec backend` phía trước) | Tác dụng |
|---|---|
| `python -m app.dbtool seed` | Chạy lại các file seed |
| `python -m app.dbtool reset` | **Xoá mọi bảng**, chạy lại toàn bộ migration rồi seed. Dùng sau khi pull migration mới |

Tài khoản seed: `customer1`, `staff1`, `admin1`, `customer2` (bị khoá). Mật khẩu ở `SEED_ACCOUNT_PASSWORD` trong `backend/.env.example`.

Thiết kế bảng: xem [ERD](../../docs/design/erd.md) và mục 4.3 trong [báo cáo](../../docs/report/SYSAD_Report_Part1-4.md).
