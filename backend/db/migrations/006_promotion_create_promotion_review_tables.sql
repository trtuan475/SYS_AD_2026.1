-- Migration: 006_promotion_create_promotion_review_tables.sql
-- Module: Promotion, Review & Report (U9, A4, A5)
-- Author: Lê Hoàng Việt
-- DBMS: MySQL 8.4 (utf8mb4, utf8mb4_0900_ai_ci)
--
-- Bám theo báo cáo mục 4.3.2 (Review Table, Promotion Table) và hợp đồng C3, C4
-- (docs/design/module-contracts.md). Phụ thuộc: bảng user (001) và product.
-- Khác báo cáo: xem docs/design/design-changelog.md.
 
-- Chiến dịch giảm giá, khách nhập mã `code` ở bước checkout (A4).
-- Collation *_ci nên mã so sánh không phân biệt hoa thường: "SALE10" và "sale10" là một mã.
-- Không xoá cứng khuyến mãi (F0): tắt bằng is_active = 0.
-- Tiền lưu DECIMAL(12,2); service đổi sang số nguyên VND bằng to_vnd().
-- discount_value là % (1-100) khi discount_type = 'PERCENTAGE', là số tiền VND khi 'FIXED_AMOUNT'.
-- Không giới hạn lượt dùng (C3); số đơn đã dùng mã đếm từ orders.promotion_id khi cần xem.
CREATE TABLE IF NOT EXISTS promotion (
  promotion_id BIGINT NOT NULL AUTO_INCREMENT,
  code VARCHAR(40) NOT NULL,
  name VARCHAR(150) NOT NULL,
  discount_type ENUM('PERCENTAGE', 'FIXED_AMOUNT') NOT NULL,
  discount_value DECIMAL(12,2) NOT NULL,
  min_order_value DECIMAL(12,2) NOT NULL DEFAULT 0,
  start_date DATETIME NOT NULL,
  end_date DATETIME NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (promotion_id),
  UNIQUE KEY uq_promotion_code (code),
  -- Lọc khuyến mãi theo trạng thái và thời hạn (trang quản lý, checkout).
  KEY idx_promotion_active_period (is_active, start_date, end_date),
  CONSTRAINT ck_promotion_value CHECK (discount_value > 0),
  CONSTRAINT ck_promotion_percentage CHECK (discount_type <> 'PERCENTAGE' OR discount_value <= 100),
  CONSTRAINT ck_promotion_min_order CHECK (min_order_value >= 0),
  CONSTRAINT ck_promotion_period CHECK (end_date > start_date),
  CONSTRAINT ck_promotion_active CHECK (is_active IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
 
-- Sản phẩm mà khuyến mãi áp dụng. Không có dòng nào nghĩa là áp dụng cho mọi sản phẩm (C3).
-- Sửa khuyến mãi thì thay toàn bộ danh sách; sản phẩm còn nằm trong một khuyến mãi thì không xoá được.
CREATE TABLE IF NOT EXISTS promotion_product (
  promotion_id BIGINT NOT NULL,
  product_id BIGINT NOT NULL,
  PRIMARY KEY (promotion_id, product_id),
  -- Tìm các khuyến mãi áp dụng cho một sản phẩm.
  KEY idx_promotion_product_product (product_id),
  CONSTRAINT fk_promotion_product_promotion FOREIGN KEY (promotion_id) REFERENCES promotion(promotion_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_promotion_product_product FOREIGN KEY (product_id) REFERENCES product(product_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
 
-- Đánh giá sản phẩm của khách (U9). Review tự duyệt: lưu APPROVED ngay khi qua kiểm tra
-- (đã có đơn DELIVERED chứa sản phẩm, 1-5 sao, bỏ thẻ HTML); giữ cột status để sau thêm duyệt tay.
-- Mỗi khách đánh giá mỗi sản phẩm một lần. Không xoá cứng tài khoản (F0) nên dùng ON DELETE RESTRICT.
CREATE TABLE IF NOT EXISTS review (
  review_id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  product_id BIGINT NOT NULL,
  rating TINYINT NOT NULL,
  comment VARCHAR(2000) NULL,
  status ENUM('PENDING', 'APPROVED', 'REJECTED') NOT NULL DEFAULT 'APPROVED',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (review_id),
  -- Mỗi khách một review cho mỗi sản phẩm; cũng phục vụ M_Review.findUserReview().
  UNIQUE KEY uq_review_user_product (user_id, product_id),
  -- Trang sản phẩm: review đã duyệt của một sản phẩm, mới nhất trước; đếm số sao theo mức.
  KEY idx_review_product_status_created (product_id, status, created_at),
  CONSTRAINT fk_review_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_review_product FOREIGN KEY (product_id) REFERENCES product(product_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_review_rating CHECK (rating BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;