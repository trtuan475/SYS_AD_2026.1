# ADR 001: Tech stack

- **Trạng thái:** Đề xuất (chờ chốt ở họp CP0, 15/12/2026)
- **Người quyết định:** Leader + cả nhóm

## Bối cảnh

Báo cáo Part 1–4 (mục 2.3.1, 2.4.2) nêu các lựa chọn React/Vue, Node.js/Python/Spring Boot, MySQL/PostgreSQL và Docker nhưng chưa chốt. Hạn hoàn thiện là 22/12/2026, nên cần stack mà cả 5 người dùng được ngay, ít cấu hình.

## Quyết định

| Tầng | Lựa chọn | Lý do |
|---|---|---|
| Frontend (View) | React 19 + Vite | Phổ biến, khởi động nhanh, nhiều thư viện UI |
| Backend (Controller + Model) | Node.js 22 + Express 5 | Cùng ngôn ngữ JavaScript với frontend, ít boilerplate |
| Database | MySQL 8.4 | Khớp MySQL Workbench trong mục 2.4.2 và thiết kế bảng mục 4.3 |
| Truy cập DB | `mysql2` (SQL thuần) | Viết SQL trực tiếp theo DDL đã thiết kế, không phải học ORM |
| Test | `node:test` + `supertest` | Có sẵn trong Node, không cần cấu hình thêm |
| Lint | ESLint 9 | Thống nhất code style |
| Hạ tầng | Docker Compose, GitHub Actions | Chạy giống nhau trên 4 máy; CI kiểm tra mọi PR |

## Hệ quả

- Kiến trúc MVC (mục 4.1) ánh xạ: `backend/src/models` ↔ M_*, `backend/src/controllers` ↔ C_*, `frontend/src/pages` + `components` ↔ V_*.
- Nếu nhóm đổi sang Spring Boot hoặc PostgreSQL thì cập nhật ADR này trước khi CP1 kết thúc (16/12).
