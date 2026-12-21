# Online Clothing Shop Management System

Hệ thống quản lý cửa hàng quần áo trực tuyến, đồ án môn System Analysis & Design (SYS AD 2026.1).

Hệ thống phục vụ 3 vai trò Customer, Staff và Admin, với các chức năng: quản lý sản phẩm và tồn kho, mua hàng trực tuyến, thanh toán, theo dõi đơn, đánh giá sản phẩm, khuyến mãi, báo cáo doanh thu, gợi ý sản phẩm và Visual Try-On.

## Tài liệu

| Tài liệu | Nội dung |
|---|---|
| [Báo cáo Part 1–4](docs/report/SYSAD_Report_Part1-4.md) | Giới thiệu, lập kế hoạch, phân tích (use case, activity, sequence, NFR), thiết kế (MVC, class, dữ liệu, giao diện) |
| [Kế hoạch & checkpoint](plan.md) | Phân công module, lộ trình CP0–CP5, tiêu chí đạt |
| [Thành viên](team.md) | Danh sách nhóm và công việc |
| [Tech stack (ADR 001)](docs/adr/001-tech-stack.md) | Lựa chọn công nghệ và lý do |
| [Quy ước](docs/conventions.md) | Git, API, cấu trúc code, bảo mật |
| [Thiết kế chi tiết](docs/design/README.md) | OpenAPI, ERD, RBAC, component tree, test case, hợp đồng giữa module |
| [Test Plan](docs/test-plan.md) | Cấp độ kiểm thử, công cụ, dữ liệu, NFR, tiêu chí đạt từng checkpoint |
| [Khảo sát Try-On & Recommendation](docs/advanced-features-research.md) | Phương án U10, U11 và lựa chọn |

## Tech stack

React 19 + Vite · Python 3.12 + FastAPI · MySQL 8.4 · Docker Compose · GitHub Actions

Backend đổi từ Node.js sang Python ngày 17/12/2026, xem [ADR 001](docs/adr/001-tech-stack.md).

## Cấu trúc thư mục

```
.
├── backend/              # API (Controller + Model trong MVC)
│   ├── app/
│   │   ├── main.py       # Tạo ứng dụng FastAPI, gắn router dưới /api/v1
│   │   ├── routers/      # C_* : khai báo endpoint, nhận request, trả response
│   │   ├── services/     # Logic nghiệp vụ, hàm giao tiếp giữa module
│   │   ├── models/       # M_* : câu SQL (PyMySQL)
│   │   ├── schemas/      # Dữ liệu vào/ra API (Pydantic, JSON camelCase)
│   │   ├── dependencies/ # Xác thực, phân quyền (require_auth, require_role)
│   │   ├── config.py     # Biến môi trường
│   │   ├── db.py         # Kết nối DB, transaction
│   │   └── errors.py     # AppError và format lỗi chung
│   ├── db/migrations/    # SQL tạo bảng (tự chạy khi DB khởi tạo lần đầu)
│   ├── db/seeds/         # Dữ liệu mẫu
│   └── tests/
├── frontend/             # Giao diện (View trong MVC)
│   └── src/
│       ├── pages/        # 16 màn hình theo mục 4.4
│       ├── components/   # Component dùng chung
│       ├── layouts/
│       ├── routes/       # Router và route guard
│       └── api/          # Gọi backend
├── docs/                 # Báo cáo, ADR, quy ước
├── docker-compose.yml
└── .github/              # CI và PR template
```

## Chạy dự án

### Cách 1: Docker (khuyên dùng)

Yêu cầu: Docker Desktop.

```bash
cp .env.example .env
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend: http://localhost:4000/api/v1/health
- MySQL: `localhost:3306` (user `shop`, mật khẩu `shop`, DB `clothing_shop`)
- Tài khoản mẫu: `customer1`, `staff1`, `admin1` (mật khẩu ở `SEED_ACCOUNT_PASSWORD` trong `backend/.env.example`)

Trang chủ hiển thị trạng thái Backend và Database. Cả hai báo **up** là môi trường đã chạy đúng.

Nếu máy đã có MySQL dùng cổng 3306, đổi `DB_HOST_PORT` trong `.env`.

Migration trong `backend/db/migrations/` chỉ tự chạy khi DB được tạo lần đầu; seed trong `backend/db/seeds/` chạy lại mỗi lần backend khởi động. Pull về có migration mới thì tạo lại bảng (xoá dữ liệu cũ, nạp lại seed):

```bash
docker compose exec backend python -m app.dbtool reset
```

Xem thêm [backend/db/README.md](backend/db/README.md).

### Cách 2: Chạy trực tiếp

Yêu cầu: Python 3.12, Node.js 22 (cho frontend) và một MySQL 8 đang chạy.

Trong `backend/.env`, sửa `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` theo MySQL của bạn (DB phải tạo sẵn, user có toàn quyền trên DB đó).

```bash
cd backend && cp .env.example .env && python3.12 -m venv .venv && source .venv/bin/activate && pip install -r requirements-dev.txt
```

```bash
python -m app.dbtool reset && uvicorn app.main:app --reload --port 4000
```

Trên Windows thay `source .venv/bin/activate` bằng `.venv\Scripts\activate`.

```bash
cd frontend && npm install && npm run dev
```

## Lệnh thường dùng

| Thư mục | Lệnh | Tác dụng |
|---|---|---|
| `backend/` | `uvicorn app.main:app --reload --port 4000` | Chạy API, tự reload khi sửa code. Tài liệu API tự sinh: http://localhost:4000/api/v1/docs |
| `backend/` | `pytest` | Chạy test. Test cần DB tự bỏ qua (skip) nếu chưa chạy MySQL; chạy `docker compose up -d db` để chạy đủ |
| `backend/` | `pytest --cov=app` | Chạy test và xem coverage (CP2 yêu cầu ≥ 60%) |
| `backend/` | `python -m app.dbtool reset` | Tạo lại bảng và nạp seed |
| `backend/` | `ruff check . && ruff format --check .` | Kiểm tra code style (`ruff format .` để tự sửa) |
| `frontend/` | `npm run dev` | Chạy giao diện |
| `frontend/` | `npm run build` | Build bản production |
| `frontend/` | `npm run lint` | Kiểm tra code style |

## Quy trình đóng góp

1. Tạo branch từ `main`: `feature/<module>-<mô-tả>`.
2. Code, viết test. Backend chạy `ruff check .`, `ruff format --check .`, `pytest`; frontend chạy `npm run lint`.
3. Mở Pull Request theo template, cần 1 người review và CI xanh.
4. Merge vào `main`.

Chi tiết xem [docs/conventions.md](docs/conventions.md).

## Thành viên

| STT | Họ tên | MSSV | Module |
|:---:|---|---|---|
| 1 | Trần Quốc Tuấn (Leader) | 20235569 | Auth & User, kiến trúc, tích hợp. Phụ trách thêm U10, U11, Activity, QA, E2E và NFR từ 21/12/2026 |
| 2 | Trần Ngọc Tuấn | 20235568 | Catalog & Inventory |
| 3 | Nguyễn Thế Châu | 202416782 | Cart, Order, Payment |
| 4 | Lê Hoàng Việt | 202416835 | Promotion, Review, Report |
| 5 | Phan Hoàng Quân | 20235617 | Đã bàn giao U10, U11 và QA cho Trần Quốc Tuấn từ 21/12/2026 |
