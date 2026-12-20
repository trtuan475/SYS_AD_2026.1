-- Seed U6-U8/A3: cart demo và 5 đơn customer1 ở đủ 5 trạng thái.
-- Chạy lại an toàn; không tạo mã promotion riêng (dùng SALE15 từ seed 003).
INSERT INTO shopping_cart (user_id,subtotal)
SELECT user_id,0 FROM user WHERE username IN ('customer1','customer2')
ON DUPLICATE KEY UPDATE user_id=VALUES(user_id);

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

-- Các đơn demo dùng một variant ACTIVE hiện có. Không điều chỉnh inventory vì đây là lịch sử demo.
SET @seed_customer_id = (SELECT user_id FROM user WHERE username='customer1' LIMIT 1);
SET @seed_variant_id = (
  SELECT pv.variant_id FROM product_variant pv
  JOIN product p ON p.product_id=pv.product_id
  WHERE p.status='ACTIVE' ORDER BY pv.variant_id LIMIT 1
);
SET @seed_unit_price = (SELECT price FROM product_variant WHERE variant_id=@seed_variant_id);
SET @seed_subtotal = COALESCE(@seed_unit_price, 100000);
SET @seed_shipping = IF(@seed_subtotal >= 500000, 0, 30000);

INSERT INTO orders
  (order_id,user_id,recipient_name,shipping_address,contact_phone,delivery_note,
   subtotal,discount_amount,shipping_fee,total_amount,order_status,expires_at,created_at)
SELECT seed.order_id,@seed_customer_id,'Nguyễn Văn Khách','1 Đại Cồ Việt, Hai Bà Trưng, Hà Nội',
       '0901000001',NULL,@seed_subtotal,0,@seed_shipping,@seed_subtotal+@seed_shipping,
       seed.order_status,seed.expires_at,seed.created_at
FROM (
  SELECT 900001 AS order_id,'PENDING' AS order_status,
         UTC_TIMESTAMP()+INTERVAL 15 MINUTE AS expires_at,UTC_TIMESTAMP() AS created_at
  UNION ALL SELECT 900002,'CONFIRMED',NULL,UTC_TIMESTAMP()-INTERVAL 4 DAY
  UNION ALL SELECT 900003,'SHIPPING',NULL,UTC_TIMESTAMP()-INTERVAL 3 DAY
  UNION ALL SELECT 900004,'DELIVERED',NULL,UTC_TIMESTAMP()-INTERVAL 2 DAY
  UNION ALL SELECT 900005,'CANCELLED',NULL,UTC_TIMESTAMP()-INTERVAL 1 DAY
) AS seed
WHERE @seed_customer_id IS NOT NULL AND @seed_variant_id IS NOT NULL
ON DUPLICATE KEY UPDATE
  recipient_name=VALUES(recipient_name),shipping_address=VALUES(shipping_address),
  contact_phone=VALUES(contact_phone),subtotal=VALUES(subtotal),shipping_fee=VALUES(shipping_fee),
  total_amount=VALUES(total_amount),order_status=VALUES(order_status),expires_at=VALUES(expires_at);

DELETE FROM order_item WHERE order_id BETWEEN 900001 AND 900005;
INSERT INTO order_item(order_id,variant_id,quantity,unit_price)
SELECT o.order_id,@seed_variant_id,1,@seed_unit_price
FROM orders o WHERE o.order_id BETWEEN 900001 AND 900005 AND o.user_id=@seed_customer_id;

INSERT INTO payment(order_id,gateway,amount,payment_status,merchant_transaction_ref,provider_response_code,provider_message)
SELECT o.order_id,'VNPAY',o.total_amount,
       CASE o.order_status WHEN 'PENDING' THEN 'PENDING' WHEN 'CANCELLED' THEN 'FAILED' ELSE 'SUCCESS' END,
       CONCAT('SEED-ORDER-',o.order_id),
       CASE o.order_status WHEN 'CANCELLED' THEN 'SEED_CANCELLED' WHEN 'PENDING' THEN NULL ELSE '00' END,
       'Seed payment for order status demo'
FROM orders o WHERE o.order_id BETWEEN 900001 AND 900005 AND o.user_id=@seed_customer_id
ON DUPLICATE KEY UPDATE amount=VALUES(amount),payment_status=VALUES(payment_status),
  provider_response_code=VALUES(provider_response_code),provider_message=VALUES(provider_message);

INSERT INTO shipment(order_id,carrier,tracking_number,delivery_status,shipped_at,delivered_at)
SELECT o.order_id,'GHN',CONCAT('SEEDGHN',o.order_id),
       IF(o.order_status='DELIVERED','DELIVERED','SHIPPED'),
       UTC_TIMESTAMP()-INTERVAL 2 DAY,
       IF(o.order_status='DELIVERED',UTC_TIMESTAMP()-INTERVAL 1 DAY,NULL)
FROM orders o WHERE o.order_id IN (900003,900004) AND o.user_id=@seed_customer_id
ON DUPLICATE KEY UPDATE carrier=VALUES(carrier),tracking_number=VALUES(tracking_number),
  delivery_status=VALUES(delivery_status),shipped_at=VALUES(shipped_at),delivered_at=VALUES(delivered_at);
