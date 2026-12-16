# ADR 001: Tech stack

- **Trạng thái:** Đã chốt (16/12/2026). Sửa ngày 17/12/2026: backend đổi từ Node.js sang Python (xem mục Lịch sử)
- **Người quyết định:** Leader + cả nhóm

## Bối cảnh

Báo cáo Part 1–4 (mục 2.3.1, 2.4.2) nêu các lựa chọn React/Vue, Node.js/Python/Spring Boot, MySQL/PostgreSQL và Docker nhưng chưa chốt. Hạn hoàn thiện là 22/12/2026, nên cần stack mà cả 5 người dùng được ngay, ít cấu hình.

## Quyết định

| Tầng | Lựa chọn | Lý do |
|---|---|---|
| Frontend (View) | React 19 + Vite | Phổ biến, khởi động nhanh, nhiều thư viện UI |
| Backend (Controller + Model) | Python 3.12 + FastAPI, chạy bằng Uvicorn | Nhóm quen Python. Kiểm tra dữ liệu bằng Pydantic, tự sinh trang `/api/v1/docs` để đối chiếu với `docs/api/openapi.yaml`, dependency thay cho middleware xác thực |
| Database | MySQL 8.4 | Khớp MySQL Workbench trong mục 2.4.2 và thiết kế bảng mục 4.3 |
| Truy cập DB | PyMySQL (SQL thuần) | Viết SQL trực tiếp theo DDL đã thiết kế, không phải học ORM. Hàm nhận `conn` để chạy chung transaction giữa các module (C2–C4) |
| Test | Backend: pytest + `TestClient` của FastAPI | Phổ biến, viết test API ngắn |
| Lint | Backend: Ruff. Frontend: ESLint 9 | Thống nhất code style |
| Hạ tầng | Docker Compose, GitHub Actions | Chạy giống nhau trên 5 máy; CI kiểm tra mọi PR |

## Hệ quả

- Kiến trúc MVC (mục 4.1) ánh xạ: `backend/app/routers` ↔ C_* (nhận request, gọi service), `backend/app/services` ↔ logic nghiệp vụ, `backend/app/models` ↔ M_* (câu SQL), `backend/app/schemas` ↔ dữ liệu vào/ra API, `frontend/src/pages` + `components` ↔ V_*.
- API giữ một chuẩn: `/api/v1`, JSON camelCase, format lỗi `{ error: { code, message, details } }`.
- **Tên hàm trong code Python dùng snake_case** (PEP 8): `validatePromotion` → `validate_promotion`, `reserveStock` → `reserve_stock`. Tên method trong báo cáo và sơ đồ (camelCase) giữ nguyên; bảng ánh xạ ở `docs/design/module-contracts.md`.
- **JSON vẫn camelCase:** schema Pydantic kế thừa `CamelModel` (`backend/app/schemas/base.py`), tự đổi `user_id` ↔ `userId`.
- **Endpoint viết bằng `def`, không dùng `async def`**, vì PyMySQL là thư viện chặn (blocking); FastAPI tự chạy `def` trong thread pool.
- Mỗi thành viên cài Python 3.12 và Node.js 22 (cho frontend), hoặc chỉ dùng Docker. Lệnh chạy ở README.

## Lịch sử

| Ngày | Thay đổi | Lý do |
|---|---|---|
| 16/12/2026 | Chốt stack ban đầu: backend Node.js 22 + Express 5, `mysql2`, `node:test` + `supertest`, ESLint 9 | Cùng ngôn ngữ JavaScript với frontend |
| 17/12/2026 | Backend đổi sang Python 3.12 + FastAPI, PyMySQL, pytest, Ruff. Frontend, Database, Hạ tầng, API, migration không đổi | Sau CP1, phần lớn thành viên quen Python hơn JavaScript. Backend mới có khung (health check, kết nối DB, xử lý lỗi), chưa có code nghiệp vụ, nên đổi trước CP2 (18/12) tốn ít nhất |
