-- Migration: 004_cart_order_payment_shipment.sql
-- Module: Cart, Order, Payment (U6, U7, U8, A3) — phụ trách: Nguyễn Thế Châu
-- DBMS: MySQL 8.4 (utf8mb4, utf8mb4_0900_ai_ci)
-- Cần chạy sau 001 (user), 002 (product_variant, inventory), 003 (promotion).
-- Tiền: DB lưu DECIMAL(12,2), service dùng số nguyên VND (docs/design/module-contracts.md).
-- Khoá ngoại theo docs/design/erd.md (F2, F3, F4).

CREATE TABLE IF NOT EXISTS shopping_cart (
  cart_id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  subtotal DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (cart_id),
  UNIQUE KEY uq_shopping_cart_user (user_id),
  CONSTRAINT fk_cart_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT chk_cart_subtotal CHECK (subtotal >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS cart_item (
  cart_item_id BIGINT NOT NULL AUTO_INCREMENT,
  cart_id BIGINT NOT NULL,
  variant_id BIGINT NOT NULL,
  quantity INT NOT NULL,
  unit_price DECIMAL(12,2) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (cart_item_id),
  UNIQUE KEY uq_cart_item_variant (cart_id, variant_id),
  KEY idx_cart_item_variant (variant_id),
  CONSTRAINT fk_cart_item_cart FOREIGN KEY (cart_id) REFERENCES shopping_cart(cart_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_cart_item_variant FOREIGN KEY (variant_id) REFERENCES product_variant(variant_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT chk_cart_item_quantity CHECK (quantity > 0),
  CONSTRAINT chk_cart_item_price CHECK (unit_price >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS orders (
  order_id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  promotion_id BIGINT NULL,
  recipient_name VARCHAR(120) NOT NULL,
  shipping_address VARCHAR(500) NOT NULL,
  contact_phone VARCHAR(20) NOT NULL,
  delivery_note VARCHAR(500) NULL,
  subtotal DECIMAL(12,2) NOT NULL,
  discount_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  shipping_fee DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  total_amount DECIMAL(12,2) NOT NULL,
  order_status ENUM('PENDING','CONFIRMED','SHIPPING','DELIVERED','CANCELLED') NOT NULL DEFAULT 'PENDING',
  -- Hết hạn giữ hàng: created_at + ORDER_EXPIRE_MINUTES (15 phút), xem docs/order-state-machine.md
  expires_at DATETIME NULL,
  cancelled_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (order_id),
  KEY idx_orders_user_created (user_id, created_at),
  KEY idx_orders_status_created (order_status, created_at),
  KEY idx_orders_promotion (promotion_id),
  KEY idx_orders_status_expires (order_status, expires_at),
  CONSTRAINT fk_orders_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  -- F4: đơn đã lưu discount_amount; khuyến mãi chỉ bị tắt, không bị xoá
  CONSTRAINT fk_orders_promotion FOREIGN KEY (promotion_id) REFERENCES promotion(promotion_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_orders_amounts CHECK (
    subtotal >= 0 AND discount_amount >= 0 AND shipping_fee >= 0
    AND total_amount >= 0 AND discount_amount <= subtotal
  )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS order_item (
  order_item_id BIGINT NOT NULL AUTO_INCREMENT,
  order_id BIGINT NOT NULL,
  variant_id BIGINT NOT NULL,
  quantity INT NOT NULL,
  unit_price DECIMAL(12,2) NOT NULL,
  PRIMARY KEY (order_item_id),
  KEY idx_order_item_order (order_id),
  KEY idx_order_item_variant (variant_id),
  CONSTRAINT fk_order_item_order FOREIGN KEY (order_id) REFERENCES orders(order_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_order_item_variant FOREIGN KEY (variant_id) REFERENCES product_variant(variant_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_order_item_quantity CHECK (quantity > 0),
  CONSTRAINT chk_order_item_price CHECK (unit_price >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS payment (
  payment_id BIGINT NOT NULL AUTO_INCREMENT,
  order_id BIGINT NOT NULL,
  gateway ENUM('VNPAY','MOMO') NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  payment_status ENUM('PENDING','SUCCESS','FAILED') NOT NULL DEFAULT 'PENDING',
  merchant_transaction_ref VARCHAR(100) NOT NULL,
  provider_transaction_ref VARCHAR(150) NULL,
  provider_request_id VARCHAR(100) NULL,
  provider_response_code VARCHAR(50) NULL,
  provider_message VARCHAR(255) NULL,
  paid_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (payment_id),
  UNIQUE KEY uq_payment_merchant_ref (merchant_transaction_ref),
  UNIQUE KEY uq_payment_gateway_provider_ref (gateway, provider_transaction_ref),
  UNIQUE KEY uq_payment_gateway_request_id (gateway, provider_request_id),
  KEY idx_payment_order_status (order_id, payment_status),
  CONSTRAINT fk_payment_order FOREIGN KEY (order_id) REFERENCES orders(order_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_payment_amount CHECK (amount >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS shipment (
  shipment_id BIGINT NOT NULL AUTO_INCREMENT,
  order_id BIGINT NOT NULL,
  carrier VARCHAR(100) NULL,
  tracking_number VARCHAR(150) NULL,
  delivery_status ENUM('PREPARING','SHIPPED','IN_TRANSIT','DELIVERED','DELIVERY_FAILED') NOT NULL DEFAULT 'PREPARING',
  estimated_delivery DATETIME NULL,
  shipped_at DATETIME NULL,
  delivered_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (shipment_id),
  UNIQUE KEY uq_shipment_order (order_id),
  KEY idx_shipment_tracking (tracking_number),
  CONSTRAINT fk_shipment_order FOREIGN KEY (order_id) REFERENCES orders(order_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
