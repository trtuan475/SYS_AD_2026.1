-- Migration: 005_tryon_activity_create_tables.sql
-- Module: Visual Try-On & Recommendation (U10, U11) — phụ trách: Phan Hoàng Quân
-- Bản nháp do leader soạn để hoàn thiện CP1; Phan Hoàng Quân kiểm tra và nhận lại.
-- DBMS: MySQL 8.4 (utf8mb4, utf8mb4_0900_ai_ci)
--
-- Bám báo cáo mục 4.3.2 (Try On Session, Customer Activity Table), hợp đồng C4/D
-- (docs/design/module-contracts.md) và khoá ngoại F8 (docs/design/erd.md).

-- Chỉ ghi lại yêu cầu thử đồ và kết quả. KHÔNG lưu ảnh người dùng hay ảnh preview
-- (NFR 3.5, quyền riêng tư).
CREATE TABLE IF NOT EXISTS try_on_session (
  session_id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NULL,
  product_id BIGINT NOT NULL,
  status ENUM('PROCESSING', 'COMPLETED', 'FAILED') NOT NULL DEFAULT 'PROCESSING',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (session_id),
  KEY idx_try_on_user_created (user_id, created_at),
  KEY idx_try_on_product_created (product_id, created_at),
  -- F8: dữ liệu cá nhân, xoá theo tài khoản; user_id NULL là Guest.
  CONSTRAINT fk_try_on_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_try_on_product FOREIGN KEY (product_id) REFERENCES product(product_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Mỗi dòng có user_id (Customer) hoặc visitor_id (Guest, cookie `vid`), hoặc cả hai.
-- Ràng buộc "ít nhất một trong hai" kiểm tra ở service: MySQL không cho CHECK trên
-- cột có ON DELETE CASCADE.
CREATE TABLE IF NOT EXISTS customer_activity (
  activity_id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NULL,
  visitor_id VARCHAR(64) NULL,
  product_id BIGINT NOT NULL,
  activity_type ENUM('VIEW', 'ADD_TO_CART', 'PURCHASE') NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (activity_id),
  -- Lịch sử 90 ngày của một người (công thức gợi ý D).
  KEY idx_activity_user_created (user_id, created_at),
  KEY idx_activity_visitor_created (visitor_id, created_at),
  -- Sản phẩm bán chạy 30 ngày (fallback khi chưa có lịch sử).
  KEY idx_activity_type_created_product (activity_type, created_at, product_id),
  CONSTRAINT fk_activity_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_activity_product FOREIGN KEY (product_id) REFERENCES product(product_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
