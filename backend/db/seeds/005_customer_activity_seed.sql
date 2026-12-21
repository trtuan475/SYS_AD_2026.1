-- U11: lịch sử xem dùng để demo PERSONALIZED khi đăng nhập customer1.
-- ID cố định dành cho seed. Chạy seed lại không nhân đôi hoạt động.
INSERT INTO customer_activity (activity_id, user_id, product_id, activity_type)
SELECT demo.activity_id, u.user_id, p.product_id, 'VIEW'
FROM (
    SELECT 900501 AS activity_id, 1 AS product_id
    UNION ALL SELECT 900502, 2
    UNION ALL SELECT 900503, 7
) demo
JOIN user u ON u.username = 'customer1'
JOIN product p ON p.product_id = demo.product_id
ON DUPLICATE KEY UPDATE customer_activity.activity_id = customer_activity.activity_id;
