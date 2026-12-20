-- Châu CP2: seed idempotent. Tạo cart cho customer1 và 2, không seed đơn thanh toán giả.
INSERT INTO shopping_cart (user_id,subtotal)
SELECT user_id,0 FROM user WHERE username IN ('customer1','customer2')
ON DUPLICATE KEY UPDATE user_id=VALUES(user_id);

-- Khuyến mãi demo chỉ insert nếu bảng promotion đã được tạo bởi migration 003.
INSERT INTO promotion (promotion_id,name,code,discount_type,discount_value,min_order_value,start_date,end_date,is_active)
VALUES (401,'Giảm 10% đơn hàng demo','CHAUSEED10','PERCENTAGE',10,100000,'2026-01-01 00:00:00','2030-01-01 00:00:00',1)
AS new ON DUPLICATE KEY UPDATE name=new.name,discount_type=new.discount_type,discount_value=new.discount_value,min_order_value=new.min_order_value,start_date=new.start_date,end_date=new.end_date,is_active=new.is_active;

-- Hai mặt hàng mẫu trong giỏ customer1. Dùng giá hiện tại từ product_variant.
INSERT INTO cart_item (cart_id,variant_id,quantity,unit_price)
SELECT c.cart_id,pv.variant_id,1,pv.price
FROM shopping_cart c
JOIN user u ON u.user_id=c.user_id AND u.username='customer1'
JOIN product_variant pv ON pv.variant_id IN (1,3)
ON DUPLICATE KEY UPDATE quantity=VALUES(quantity),unit_price=VALUES(unit_price);

UPDATE shopping_cart c
SET subtotal=(SELECT COALESCE(SUM(ci.quantity*ci.unit_price),0) FROM cart_item ci WHERE ci.cart_id=c.cart_id)
WHERE c.user_id=(SELECT user_id FROM user WHERE username='customer1' LIMIT 1);
