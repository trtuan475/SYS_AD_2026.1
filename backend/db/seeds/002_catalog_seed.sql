-- Seed: 002_catalog_seed.sql
-- Module: Catalog & Inventory (U5, A1, A2)
-- Author: Tran Ngoc Tuan
-- Idempotent seed: 5 categories, 30 products, 61 variants, 61 inventory rows.

INSERT INTO category (category_id, name, description, status) VALUES
  (1, 'Áo thun', 'Áo thun nam nữ cotton thoáng mát', 'ACTIVE'),
  (2, 'Áo sơ mi', 'Áo sơ mi công sở và dạo phố', 'ACTIVE'),
  (3, 'Quần jean', 'Quần jean ống đứng, ống rộng, slim-fit', 'ACTIVE'),
  (4, 'Quần tây & Kaki', 'Quần dài lịch sự, dễ phối đồ', 'ACTIVE'),
  (5, 'Áo khoác', 'Áo khoác gió, denim, hoodie giữ ấm', 'ACTIVE')
AS new
ON DUPLICATE KEY UPDATE
  name = new.name,
  description = new.description,
  status = new.status;

INSERT INTO product (product_id, category_id, name, description, base_price, images, status) VALUES
  (1, 1, 'Áo thun cotton cơ bản', 'Chất liệu 100% cotton co giãn 4 chiều', 199000, '["/uploads/products/p01.webp"]', 'ACTIVE'),
  (2, 1, 'Áo thun form rộng streetwear', 'Áo thun oversize phong cách trẻ trung', 249000, '["/uploads/products/p02.webp"]', 'ACTIVE'),
  (3, 1, 'Áo thun polo cổ bẻ', 'Vải cá sấu thoáng khí, lịch sự', 320000, '["/uploads/products/p03.webp"]', 'ACTIVE'),
  (4, 1, 'Áo thun tay lỡ in hình', 'Họa tiết tối giản, không bong tróc', 259000, '["/uploads/products/p04.webp"]', 'ACTIVE'),
  (5, 1, 'Áo thun dài tay giữ nhiệt', 'Mềm mịn, phù hợp thời tiết thu đông', 279000, '["/uploads/products/p05.webp"]', 'ACTIVE'),
  (6, 1, 'Áo thun cổ tim basic', 'Thiết kế gọn gàng, dễ phối áo khoác', 189000, '["/uploads/products/p06.webp"]', 'ACTIVE'),
  (7, 2, 'Áo sơ mi trắng công sở', 'Vải bamboo ít nhăn, thấm hút mồ hôi', 399000, '["/uploads/products/p07.webp"]', 'ACTIVE'),
  (8, 2, 'Áo sơ mi oxford xanh nhạt', 'Form regular fit thanh lịch', 429000, '["/uploads/products/p08.webp"]', 'ACTIVE'),
  (9, 2, 'Áo sơ mi kẻ sọc dọc', 'Tạo cảm giác thon gọn, trẻ trung', 389000, '["/uploads/products/p09.webp"]', 'ACTIVE'),
  (10, 2, 'Áo sơ mi linen tay ngắn', 'Chất vải đũi mát mẻ cho mùa hè', 359000, '["/uploads/products/p10.webp"]', 'ACTIVE'),
  (11, 2, 'Áo sơ mi flannel caro', 'Vải dày dặn, mặc khoác ngoài hoặc cài nút', 449000, '["/uploads/products/p11.webp"]', 'ACTIVE'),
  (12, 2, 'Áo sơ mi denim cổ trụ', 'Phong cách bụi bặm, bền màu', 469000, '["/uploads/products/p12.webp"]', 'ACTIVE'),
  (13, 3, 'Quần jean slim-fit xanh đậm', 'Denim co giãn nhẹ, tôn dáng', 549000, '["/uploads/products/p13.webp"]', 'ACTIVE'),
  (14, 3, 'Quần jean ống rộng vintage', 'Màu xanh wash cổ điển, thoải mái', 589000, '["/uploads/products/p14.webp"]', 'ACTIVE'),
  (15, 3, 'Quần jean đen trơn cơ bản', 'Dễ phối mọi loại áo thun và sơ mi', 529000, '["/uploads/products/p15.webp"]', 'ACTIVE'),
  (16, 3, 'Quần jean rách gối cá tính', 'Thiết kế năng động cho dạo phố', 599000, '["/uploads/products/p16.webp"]', 'ACTIVE'),
  (17, 3, 'Quần jean ống đứng straight', 'Form chuẩn cổ điển, không kén dáng', 559000, '["/uploads/products/p17.webp"]', 'ACTIVE'),
  (18, 3, 'Quần short jean mùa hè', 'Chiều dài trên gối, thoáng mát', 349000, '["/uploads/products/p18.webp"]', 'ACTIVE'),
  (19, 4, 'Quần tây âu công sở đen', 'Vải tuyết mưa đứng form, ít nhăn', 499000, '["/uploads/products/p19.webp"]', 'ACTIVE'),
  (20, 4, 'Quần kaki ống suông màu be', 'Chất kaki mềm, mặc đi làm hay đi chơi', 459000, '["/uploads/products/p20.webp"]', 'ACTIVE'),
  (21, 4, 'Quần tây xám ghi slim', 'Lịch lãm, phù hợp sơ mi trắng', 519000, '["/uploads/products/p21.webp"]', 'ACTIVE'),
  (22, 4, 'Quần kaki túi hộp cargo', 'Nhiều túi tiện dụng, phong cách năng động', 489000, '["/uploads/products/p22.webp"]', 'ACTIVE'),
  (23, 4, 'Quần short kaki lưng thun', 'Thoải mái vận động hàng ngày', 299000, '["/uploads/products/p23.webp"]', 'ACTIVE'),
  (24, 4, 'Quần jogger nỉ thể thao', 'Bo gấu gọn gàng, co giãn tốt', 369000, '["/uploads/products/p24.webp"]', 'ACTIVE'),
  (25, 5, 'Áo khoác gió 2 lớp chống nước', 'Nhẹ, cản gió, tiện mang theo', 599000, '["/uploads/products/p25.webp"]', 'ACTIVE'),
  (26, 5, 'Áo khoác denim xanh wash', 'Form boxy dễ phối layer', 699000, '["/uploads/products/p26.webp"]', 'ACTIVE'),
  (27, 5, 'Áo khoác hoodie nỉ bông', 'Giữ ấm tốt, có mũ và túi trước', 549000, '["/uploads/products/p27.webp"]', 'ACTIVE'),
  (28, 5, 'Áo khoác bomber kaki', 'Thiết kế tối giản, bo tay chắc chắn', 649000, '["/uploads/products/p28.webp"]', 'ACTIVE'),
  (29, 5, 'Áo khoác cardigan len mỏng', 'Phù hợp thời tiết se lạnh', 479000, '["/uploads/products/p29.webp"]', 'ACTIVE'),
  (30, 5, 'Áo khoác blazer dáng suông', 'Thanh lịch, mặc đi làm hoặc dự tiệc', 899000, '["/uploads/products/p30.webp"]', 'ACTIVE')
AS new
ON DUPLICATE KEY UPDATE
  category_id = new.category_id,
  name = new.name,
  description = new.description,
  base_price = new.base_price,
  images = new.images,
  status = new.status;

INSERT INTO product_variant (variant_id, product_id, size, color, price) VALUES
  (1, 1, 'M', 'Trắng', 199000), (2, 1, 'L', 'Đen', 199000),
  (3, 2, 'M', 'Đen', 249000), (4, 2, 'XL', 'Xám', 249000),
  (5, 3, 'M', 'Xanh navy', 320000), (6, 3, 'L', 'Trắng', 320000),
  (7, 4, 'M', 'Trắng', 259000), (8, 4, 'L', 'Đen', 259000),
  (9, 5, 'M', 'Đen', 279000), (10, 5, 'L', 'Xám', 279000),
  (11, 6, 'S', 'Trắng', 189000), (12, 6, 'M', 'Đen', 189000),
  (13, 7, 'M', 'Trắng', 399000), (14, 7, 'L', 'Trắng', 399000),
  (15, 8, 'M', 'Xanh nhạt', 429000), (16, 8, 'L', 'Xanh nhạt', 429000),
  (17, 9, 'M', 'Xanh sọc', 389000), (18, 9, 'L', 'Đen sọc', 389000),
  (19, 10, 'M', 'Be', 359000), (20, 10, 'L', 'Trắng', 359000),
  (21, 11, 'L', 'Đỏ đen', 449000), (22, 11, 'XL', 'Xanh đen', 449000),
  (23, 12, 'M', 'Xanh denim', 469000), (24, 12, 'L', 'Xanh đậm', 469000),
  (25, 13, '30', 'Xanh đậm', 549000), (26, 13, '32', 'Xanh đậm', 549000),
  (27, 14, '30', 'Xanh nhạt', 589000), (28, 14, '32', 'Xanh nhạt', 589000),
  (29, 15, '30', 'Đen', 529000), (30, 15, '32', 'Đen', 529000),
  (31, 16, '30', 'Xanh wash', 599000), (32, 16, '32', 'Đen wash', 599000),
  (33, 17, '30', 'Xanh trung', 559000), (34, 17, '32', 'Xanh trung', 559000),
  (35, 18, '30', 'Xanh nhạt', 349000), (36, 18, '32', 'Đen', 349000),
  (37, 19, '30', 'Đen', 499000), (38, 19, '32', 'Đen', 499000),
  (39, 20, '30', 'Be', 459000), (40, 20, '32', 'Nâu nhạt', 459000),
  (41, 21, '30', 'Xám ghi', 519000), (42, 21, '32', 'Xám ghi', 519000),
  (43, 22, '30', 'Xanh rêu', 489000), (44, 22, '32', 'Đen', 489000),
  (45, 23, 'M', 'Be', 299000), (46, 23, 'L', 'Xanh navy', 299000),
  (47, 24, 'M', 'Xám', 369000), (48, 24, 'L', 'Đen', 369000),
  (49, 25, 'L', 'Đen', 599000), (50, 25, 'XL', 'Xanh navy', 599000),
  (51, 26, 'L', 'Xanh wash', 699000), (52, 26, 'XL', 'Đen', 699000),
  (53, 27, 'L', 'Xám tiêu', 549000), (54, 27, 'XL', 'Đen', 549000),
  (55, 28, 'L', 'Xanh rêu', 649000), (56, 28, 'XL', 'Đen', 649000),
  (57, 29, 'M', 'Nâu', 479000), (58, 29, 'L', 'Đen', 479000),
  (59, 30, 'M', 'Đen', 899000), (60, 30, 'L', 'Be', 899000)
AS new
ON DUPLICATE KEY UPDATE
  product_id = new.product_id,
  size = new.size,
  color = new.color,
  price = new.price;

INSERT INTO inventory (inventory_id, variant_id, quantity, reserved_quantity) VALUES
  (1, 1, 30, 0), (2, 2, 25, 0), (3, 3, 20, 0), (4, 4, 15, 0), (5, 5, 18, 0), (6, 6, 12, 0),
  (7, 7, 22, 0), (8, 8, 16, 0), (9, 9, 14, 0), (10, 10, 10, 0), (11, 11, 28, 0), (12, 12, 19, 0),
  (13, 13, 25, 0), (14, 14, 20, 0), (15, 15, 15, 0), (16, 16, 12, 0), (17, 17, 10, 0), (18, 18, 8, 0),
  (19, 19, 14, 0), (20, 20, 11, 0), (21, 21, 9, 0), (22, 22, 7, 0), (23, 23, 13, 0), (24, 24, 6, 0),
  (25, 25, 20, 0), (26, 26, 18, 0), (27, 27, 16, 0), (28, 28, 14, 0), (29, 29, 22, 0), (30, 30, 17, 0),
  (31, 31, 12, 0), (32, 32, 10, 0), (33, 33, 15, 0), (34, 34, 13, 0), (35, 35, 19, 0), (36, 36, 11, 0),
  (37, 37, 24, 0), (38, 38, 20, 0), (39, 39, 18, 0), (40, 40, 16, 0), (41, 41, 14, 0), (42, 42, 12, 0),
  (43, 43, 10, 0), (44, 44, 8, 0), (45, 45, 21, 0), (46, 46, 17, 0), (47, 47, 15, 0), (48, 48, 13, 0),
  (49, 49, 11, 0), (50, 50, 9, 0), (51, 51, 8, 0), (52, 52, 6, 0), (53, 53, 14, 0), (54, 54, 12, 0),
  (55, 55, 7, 0), (56, 56, 5, 0), (57, 57, 4, 0), (58, 58, 3, 0), (59, 59, 2, 0), (60, 60, 0, 0)
AS new
ON DUPLICATE KEY UPDATE
  quantity = new.quantity,
  reserved_quantity = new.reserved_quantity;

-- TC-A2-04: Áo khoác blazer dáng suông, size S, màu Be chỉ còn 1 món khả dụng.
-- Dùng khóa (product_id, size, color) để chạy lại seed mà không đụng ID đã cấp.
INSERT INTO product_variant (product_id, size, color, price)
VALUES (30, 'S', 'Be', 899000)
AS new
ON DUPLICATE KEY UPDATE price = new.price;

INSERT INTO inventory (variant_id, quantity, reserved_quantity)
SELECT variant_id, 1, 0
FROM product_variant
WHERE product_id = 30 AND size = 'S' AND color = 'Be'
ON DUPLICATE KEY UPDATE quantity = 1, reserved_quantity = 0;
