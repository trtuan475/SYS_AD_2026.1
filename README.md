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

## Tech stack

React 19 + Vite · Node.js 22 + Express 5 · MySQL 8.4 · Docker Compose · GitHub Actions

## Cấu trúc thư mục

```
.
├── backend/              # API (Controller + Model trong MVC)
│   ├── src/
│   │   ├── routes/       # Khai báo endpoint /api/v1/...
│   │   ├── controllers/  # C_* : nhận request, trả response
│   │   ├── services/     # Logic nghiệp vụ
│   │   ├── models/       # M_* : truy vấn DB
│   │   ├── middlewares/  # Auth, RBAC, xử lý lỗi
│   │   ├── config/       # Biến môi trường, kết nối DB
│   │   └── utils/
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

Trang chủ hiển thị trạng thái Backend và Database. Cả hai báo **up** là môi trường đã chạy đúng.

Nếu máy đã có MySQL dùng cổng 3306, đổi `DB_HOST_PORT` trong `.env`.

Migration trong `backend/db/migrations/` chỉ tự chạy khi DB được tạo lần đầu. Thêm migration mới thì reset DB:

```bash
docker compose down -v && docker compose up --build
```

### Cách 2: Chạy trực tiếp

Yêu cầu: Node.js 22 và một MySQL 8 đang chạy.

```bash
cd backend && cp .env.example .env && npm install && npm run dev
```

```bash
cd frontend && npm install && npm run dev
```

## Lệnh thường dùng

| Thư mục | Lệnh | Tác dụng |
|---|---|---|
| `backend/` | `npm run dev` | Chạy API, tự reload khi sửa code |
| `backend/` | `npm test` | Chạy test |
| `backend/` | `npm run lint` | Kiểm tra code style |
| `frontend/` | `npm run dev` | Chạy giao diện |
| `frontend/` | `npm run build` | Build bản production |
| `frontend/` | `npm run lint` | Kiểm tra code style |

## Quy trình đóng góp

1. Tạo branch từ `main`: `feature/<module>-<mô-tả>`.
2. Code, viết test, chạy `npm run lint` và `npm test`.
3. Mở Pull Request theo template, cần 1 người review và CI xanh.
4. Merge vào `main`.

Chi tiết xem [docs/conventions.md](docs/conventions.md).

## Thành viên

| STT | Họ tên | MSSV | Module |
|:---:|---|---|---|
| 1 | Trần Quốc Tuấn (Leader) | 20235569 | Auth & User, kiến trúc, tích hợp |
| 2 | Trần Ngọc Tuấn | 20235568 | Catalog & Inventory |
| 3 | Nguyễn Thế Châu | 202416782 | Cart, Order, Payment |
| 4 | Lê Hoàng Việt | 202416835 | Promotion, Review, Report |
| 5 | Phan Hoàng Quân | 20235617 | Try-On, Recommendation, QA |
