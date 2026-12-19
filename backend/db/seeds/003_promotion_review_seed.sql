-- Seed: 003_promotion_review_seed.sql
-- Module: Promotion, Review (A4, U9)
--
-- Chạy lại được: id cố định; ON DUPLICATE KEY UPDATE làm mới giá trị và dời lại mốc thời gian.
-- Mốc thời gian tính từ lúc chạy seed (UTC) nên mã "đang chạy" luôn đang chạy.
-- Năm trường hợp của Test Plan mục 3. Dùng mã khác SALE10 để TC-A4-01 còn tạo được SALE10.
--   id 1  SALE15   đang chạy, 15%, đơn tối thiểu 300.000 ₫
--   id 2  OLD10    đã hết hạn (PROMO_EXPIRED)
--   id 3  NEW10    chưa bắt đầu (PROMO_NOT_STARTED)
--   id 4  OFF20    đã tắt (PROMO_INACTIVE)
--   id 5  JEAN50K  chỉ áp dụng cho một sản phẩm (PROMO_NOT_APPLICABLE với giỏ khác)
INSERT INTO promotion
  (promotion_id, name, code, discount_type, discount_value, min_order_value, start_date, end_date, is_active)
VALUES
  (1, 'Giảm 15% đơn từ 300.000 ₫', 'SALE15', 'PERCENTAGE', 15, 300000,
     UTC_TIMESTAMP() - INTERVAL 30 DAY, UTC_TIMESTAMP() + INTERVAL 365 DAY, 1),
  (2, 'Giảm 10% (đã hết hạn)', 'OLD10', 'PERCENTAGE', 10, 0,
     UTC_TIMESTAMP() - INTERVAL 60 DAY, UTC_TIMESTAMP() - INTERVAL 30 DAY, 1),
  (3, 'Giảm 10% (chưa bắt đầu)', 'NEW10', 'PERCENTAGE', 10, 0,
     UTC_TIMESTAMP() + INTERVAL 30 DAY, UTC_TIMESTAMP() + INTERVAL 60 DAY, 1),
  (4, 'Giảm 20.000 ₫ (đã tắt)', 'OFF20', 'FIXED_AMOUNT', 20000, 0,
     UTC_TIMESTAMP() - INTERVAL 30 DAY, UTC_TIMESTAMP() + INTERVAL 365 DAY, 0),
  (5, 'Giảm 50.000 ₫ cho quần jean', 'JEAN50K', 'FIXED_AMOUNT', 50000, 0,
     UTC_TIMESTAMP() - INTERVAL 30 DAY, UTC_TIMESTAMP() + INTERVAL 365 DAY, 1)
AS new_row
ON DUPLICATE KEY UPDATE
  name = new_row.name,
  code = new_row.code,
  discount_type = new_row.discount_type,
  discount_value = new_row.discount_value,
  min_order_value = new_row.min_order_value,
  start_date = new_row.start_date,
  end_date = new_row.end_date,
  is_active = new_row.is_active;
 
-- JEAN50K chỉ áp dụng cho một sản phẩm: lấy sản phẩm quần jean đầu tiên của seed Catalog.
-- Nếu seed Catalog chưa có sản phẩm nào tên chứa "jean" thì không có dòng nào được thêm
-- và JEAN50K áp dụng cho mọi sản phẩm; khi đó đổi điều kiện cho khớp seed Catalog.
DELETE FROM promotion_product WHERE promotion_id = 5;
INSERT INTO promotion_product (promotion_id, product_id)
SELECT 5, product_id FROM product WHERE name LIKE '%jean%' ORDER BY product_id LIMIT 1;