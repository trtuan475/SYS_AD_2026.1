-- Migration: 001_auth_create_user.sql
-- Module: Auth & User (U1–U4)
-- Author: Trần Quốc Tuấn
-- DBMS: MySQL 8.4 (utf8mb4, utf8mb4_0900_ai_ci)
--
-- Bám theo báo cáo mục 4.3.2 (User Table, User Session Table) và quyết định C1
-- (docs/design/auth-design.md). Khác báo cáo: xem docs/design/design-changelog.md.

-- Customer, Staff, Admin dùng chung một bảng, phân biệt bằng cột role (mục 4.2.1).
-- Không xoá cứng tài khoản (nguyên tắc F0): khoá tài khoản bằng status = 'INACTIVE'.
-- Collation *_ci nên username và email so sánh không phân biệt hoa thường:
-- "An@Mail.com" và "an@mail.com" bị coi là trùng.
CREATE TABLE IF NOT EXISTS user (
  user_id BIGINT NOT NULL AUTO_INCREMENT,
  username VARCHAR(50) NOT NULL,
  email VARCHAR(255) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(120) NULL,
  phone_number VARCHAR(20) NULL,
  shipping_address VARCHAR(500) NULL,
  avatar VARCHAR(500) NULL,
  role ENUM('CUSTOMER', 'STAFF', 'ADMIN') NOT NULL DEFAULT 'CUSTOMER',
  status ENUM('ACTIVE', 'INACTIVE') NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id),
  UNIQUE KEY uq_user_username (username),
  UNIQUE KEY uq_user_email (email),
  KEY idx_user_role_status (role, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- session_id lưu SHA-256 (64 ký tự hex) của token trong cookie `sid`, không lưu token gốc:
-- lộ bảng này cũng không dùng được để đăng nhập.
-- expiry_time = lần hoạt động gần nhất + 30 phút; mỗi request hợp lệ sẽ đẩy lùi mốc này.
CREATE TABLE IF NOT EXISTS user_session (
  session_id VARCHAR(64) NOT NULL,
  user_id BIGINT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  expiry_time DATETIME NOT NULL,
  status ENUM('ACTIVE', 'EXPIRED', 'INVALIDATED') NOT NULL DEFAULT 'ACTIVE',
  PRIMARY KEY (session_id),
  KEY idx_user_session_user_status (user_id, status),
  KEY idx_user_session_status_expiry (status, expiry_time),
  -- F1: session là dữ liệu tạm, xoá theo tài khoản.
  CONSTRAINT fk_user_session_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
