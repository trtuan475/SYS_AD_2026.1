-- Seed: 001_auth_seed.sql
-- Module: Auth & User (U1–U4)
-- Author: Trần Quốc Tuấn
--
-- Tài khoản mẫu cho môi trường dev và test (docs/design/auth-design.md, mục 6).
-- Mật khẩu của cả 4 tài khoản ghi ở SEED_ACCOUNT_PASSWORD trong backend/.env.example;
-- password_hash là bcrypt cost 10 của mật khẩu đó. Không dùng các tài khoản này khi deploy.
-- Chạy lại nhiều lần được: trùng username thì cập nhật lại về giá trị gốc.
INSERT INTO user (username, email, password_hash, full_name, phone_number, shipping_address, role, status)
VALUES
  ('customer1', 'customer1@test.vn', '$2b$10$bwgB0/4zF9RIS0T4Wxo3Rulazlxa3mhsvkd639vecSGwr2sQSadbS', 'Nguyễn Văn Khách', '0901000001', '1 Đại Cồ Việt, Hai Bà Trưng, Hà Nội', 'CUSTOMER', 'ACTIVE'),
  ('staff1', 'staff1@test.vn', '$2b$10$bwgB0/4zF9RIS0T4Wxo3Rulazlxa3mhsvkd639vecSGwr2sQSadbS', 'Trần Thị Nhân Viên', '0901000002', NULL, 'STAFF', 'ACTIVE'),
  ('admin1', 'admin1@test.vn', '$2b$10$bwgB0/4zF9RIS0T4Wxo3Rulazlxa3mhsvkd639vecSGwr2sQSadbS', 'Lê Quản Trị', '0901000003', NULL, 'ADMIN', 'ACTIVE'),
  ('customer2', 'customer2@test.vn', '$2b$10$bwgB0/4zF9RIS0T4Wxo3Rulazlxa3mhsvkd639vecSGwr2sQSadbS', 'Phạm Bị Khoá', '0901000004', NULL, 'CUSTOMER', 'INACTIVE')
AS new
ON DUPLICATE KEY UPDATE
  email = new.email,
  password_hash = new.password_hash,
  full_name = new.full_name,
  role = new.role,
  status = new.status;
