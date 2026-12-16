-- Migration: 003_promotion_review_create_tables.sql
-- Module: Promotion & Review (U9, A4) — phụ trách: Lê Hoàng Việt
-- Bản nháp do leader soạn để hoàn thiện CP1; Lê Hoàng Việt kiểm tra và nhận lại.
-- DBMS: MySQL 8.4 (utf8mb4, utf8mb4_0900_ai_ci)
--
-- Bám báo cáo mục 4.3.2 (Promotion, Promotion Product, Review Table), hợp đồng C3
-- (docs/design/promotion-contract.md) và khoá ngoại F6, F7 (docs/design/erd.md).
-- Chạy trước migration đơn hàng của Nguyễn Thế Châu (004), vì orders.promotion_id
-- có khoá ngoại tới promotion (F4).

-- Không xoá cứng khuyến mãi (F0): tắt bằng is_active = 0.
CREATE TABLE IF NOT EXISTS promotion (
  promotion_id BIGINT NOT NULL AUTO_INCREMENT,
  name VARCHAR(150) NOT NULL,
  -- Mục 4.4.2.15: chữ in hoa và số, 4–20 ký tự. Backend chuyển mã khách nhập sang in hoa.
  code VARCHAR(20) NOT NULL,
  discount_type ENUM('PERCENTAGE', 'FIXED_AMOUNT') NOT NULL,
  discount_value DECIMAL(12, 2) NOT NULL,
  min_order_value DECIMAL(12, 2) NOT NULL DEFAULT 0,
  start_date DATETIME NOT NULL,
  end_date DATETIME NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (promotion_id),
  UNIQUE KEY uq_promotion_code (code),
  KEY idx_promotion_active_period (is_active, start_date, end_date),
  CONSTRAINT chk_promotion_code CHECK (REGEXP_LIKE(code, '^[A-Z0-9]{4,20}$', 'c')),
  CONSTRAINT chk_promotion_value CHECK (discount_value > 0),
  CONSTRAINT chk_promotion_percentage CHECK (discount_type <> 'PERCENTAGE' OR discount_value <= 100),
  CONSTRAINT chk_promotion_min_order CHECK (min_order_value >= 0),
  CONSTRAINT chk_promotion_period CHECK (end_date > start_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Không có dòng nào cho một khuyến mãi nghĩa là áp dụng cho mọi sản phẩm.
CREATE TABLE IF NOT EXISTS promotion_product (
  promotion_id BIGINT NOT NULL,
  product_id BIGINT NOT NULL,
  PRIMARY KEY (promotion_id, product_id),
  KEY idx_promotion_product_product (product_id),
  -- F6: bảng nối, xoá theo bảng cha.
  CONSTRAINT fk_promotion_product_promotion FOREIGN KEY (promotion_id) REFERENCES promotion(promotion_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_promotion_product_product FOREIGN KEY (product_id) REFERENCES product(product_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Review được tự duyệt khi lưu (status mặc định APPROVED, xem design-changelog.md).
-- Giữ cột status để sau này có thể thêm bước duyệt tay; chỉ review APPROVED được hiển thị.
-- Mỗi khách đánh giá mỗi sản phẩm một lần.
CREATE TABLE IF NOT EXISTS review (
  review_id BIGINT NOT NULL AUTO_INCREMENT,
  product_id BIGINT NOT NULL,
  user_id BIGINT NOT NULL,
  rating TINYINT NOT NULL,
  comment VARCHAR(1000) NULL,
  status ENUM('PENDING', 'APPROVED', 'REJECTED') NOT NULL DEFAULT 'APPROVED',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (review_id),
  UNIQUE KEY uq_review_user_product (user_id, product_id),
  KEY idx_review_product_status_created (product_id, status, created_at),
  -- F7: đánh giá là dữ liệu công khai, cần giữ.
  CONSTRAINT fk_review_product FOREIGN KEY (product_id) REFERENCES product(product_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_review_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_review_rating CHECK (rating BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
