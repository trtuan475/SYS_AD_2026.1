# ERD tổng (17 bảng)

> Phụ trách gộp: Trần Quốc Tuấn · Hạn: CP1 (16/12/2026)
>
> Sơ đồ dưới đây được sinh tự động từ mục 4.3.2 của [báo cáo](../report/SYSAD_Report_Part1-4.md). Kiểu dữ liệu đã đổi sang MySQL (xem [design-changelog.md](design-changelog.md)). Ai đổi bảng của module mình thì sửa cả sơ đồ này trong cùng PR.

## Bảng theo người phụ trách

| Người phụ trách | Bảng |
|---|---|
| Trần Quốc Tuấn | user, user_session |
| Trần Ngọc Tuấn | category, product, product_variant, inventory |
| Nguyễn Thế Châu | shopping_cart, cart_item, orders, order_item, payment, shipment |
| Lê Hoàng Việt | promotion, promotion_product, review |
| Phan Hoàng Quân | try_on_session, customer_activity |

## Sơ đồ

Ký hiệu: `||--o{` một-nhiều, `||--o|` một-một, `|o--o{` khoá ngoại có thể rỗng (ví dụ khách chưa đăng nhập).

```mermaid
erDiagram
    user ||--o{ user_session : "user_id"
    category ||--o{ product : "category_id"
    product ||--o{ product_variant : "product_id"
    product_variant ||--o| inventory : "variant_id"
    user ||--o| shopping_cart : "user_id"
    shopping_cart ||--o{ cart_item : "cart_id"
    product_variant ||--o{ cart_item : "variant_id"
    user ||--o{ orders : "user_id"
    promotion |o--o{ orders : "promotion_id"
    orders ||--o{ order_item : "order_id"
    product_variant ||--o{ order_item : "variant_id"
    orders ||--o{ payment : "order_id"
    orders ||--o| shipment : "order_id"
    promotion ||--o{ promotion_product : "promotion_id"
    product ||--o{ promotion_product : "product_id"
    product ||--o{ review : "product_id"
    user ||--o{ review : "user_id"
    user |o--o{ try_on_session : "user_id"
    product ||--o{ try_on_session : "product_id"
    user |o--o{ customer_activity : "user_id"
    product ||--o{ customer_activity : "product_id"
    user {
        BIGINT user_id PK
        VARCHAR username UK
        VARCHAR email UK
        VARCHAR password_hash
        VARCHAR full_name
        VARCHAR phone_number
        VARCHAR shipping_address
        VARCHAR avatar
        ENUM role
        ENUM status
        DATETIME created_at
        DATETIME updated_at
    }
    user_session {
        VARCHAR session_id PK
        BIGINT user_id FK
        DATETIME created_at
        DATETIME expiry_time
        ENUM status
    }
    category {
        BIGINT category_id PK
        VARCHAR name UK
        VARCHAR description
        VARCHAR status
    }
    product {
        BIGINT product_id PK
        BIGINT category_id FK
        VARCHAR name
        VARCHAR description
        DECIMAL base_price
        VARCHAR images
        VARCHAR status
        DATETIME created_at
    }
    product_variant {
        BIGINT variant_id PK
        BIGINT product_id FK
        VARCHAR size UK
        VARCHAR color
        DECIMAL price
    }
    inventory {
        BIGINT inventory_id PK
        BIGINT variant_id FK,UK
        INT quantity
        INT reserved_quantity
        DATETIME updated_at
    }
    shopping_cart {
        BIGINT cart_id PK
        BIGINT user_id FK,UK
        DECIMAL subtotal
        DATETIME updated_at
    }
    cart_item {
        BIGINT cart_item_id PK
        BIGINT cart_id FK
        BIGINT variant_id FK
        INT quantity
        DECIMAL unit_price
    }
    orders {
        BIGINT order_id PK
        BIGINT user_id FK
        BIGINT promotion_id FK
        VARCHAR recipient_name
        VARCHAR shipping_address
        VARCHAR contact_phone
        VARCHAR delivery_note
        DECIMAL discount_amount
        DECIMAL total_amount
        VARCHAR order_status
        DATETIME created_at
    }
    order_item {
        BIGINT order_item_id PK
        BIGINT order_id FK
        BIGINT variant_id FK
        INT quantity
        DECIMAL unit_price
    }
    payment {
        BIGINT payment_id PK
        BIGINT order_id FK
        VARCHAR gateway
        DECIMAL amount
        VARCHAR payment_status
        VARCHAR transaction_ref UK
        DATETIME paid_at
    }
    shipment {
        BIGINT shipment_id PK
        BIGINT order_id FK,UK
        VARCHAR carrier
        VARCHAR tracking_number
        VARCHAR delivery_status
        DATETIME estimated_delivery
    }
    promotion {
        BIGINT promotion_id PK
        VARCHAR name
        VARCHAR code UK
        ENUM discount_type
        DECIMAL discount_value
        DECIMAL min_order_value
        DATETIME start_date
        DATETIME end_date
        TINYINT is_active
        DATETIME created_at
        DATETIME updated_at
    }
    promotion_product {
        BIGINT promotion_id PK,FK
        BIGINT product_id PK,FK
    }
    review {
        BIGINT review_id PK
        BIGINT product_id FK
        BIGINT user_id FK
        TINYINT rating
        VARCHAR comment
        ENUM status
        DATETIME created_at
    }
    try_on_session {
        BIGINT session_id PK
        BIGINT user_id FK
        BIGINT product_id FK
        ENUM status
        DATETIME created_at
    }
    customer_activity {
        BIGINT activity_id PK
        BIGINT user_id FK
        VARCHAR visitor_id
        BIGINT product_id FK
        ENUM activity_type
        DATETIME created_at
    }
```

## Khoá ngoại: hành vi khi xoá bảng cha (đã chốt 16/12/2026)

**Nguyên tắc F0 — không xoá cứng dữ liệu nghiệp vụ.** `user`, `category`, `product`, `promotion` chỉ đổi trạng thái (`status = 'INACTIVE'`, `is_active = 0`), đúng với `deactivateProduct()` và `setActiveStatus()` trong báo cáo. Chỉ dữ liệu tạm (session, giỏ hàng) và dữ liệu cá nhân (Try-On, hoạt động) mới xoá theo bảng cha.

Mọi khoá ngoại dùng `ON UPDATE CASCADE`. Cột `ON DELETE` dưới đây là bắt buộc khi viết migration.

| Mã | Bảng con (người phụ trách) | Cột | Bảng cha | ON DELETE | Lý do |
|:--:|---|---|---|:--:|---|
| F1 | user_session (Trần Quốc Tuấn) | user_id | user | CASCADE | Session là dữ liệu tạm |
| F2 | shopping_cart (Nguyễn Thế Châu) | user_id | user | CASCADE | Giỏ hàng là dữ liệu tạm |
| F2 | cart_item (Nguyễn Thế Châu) | cart_id | shopping_cart | CASCADE | |
| F2 | cart_item (Nguyễn Thế Châu) | variant_id | product_variant | CASCADE | |
| F3 | orders (Nguyễn Thế Châu) | user_id | user | RESTRICT | Giữ lịch sử đơn hàng, thanh toán để đối soát và báo cáo doanh thu |
| F3 | order_item (Nguyễn Thế Châu) | order_id | orders | RESTRICT | |
| F3 | order_item (Nguyễn Thế Châu) | variant_id | product_variant | RESTRICT | |
| F3 | payment (Nguyễn Thế Châu) | order_id | orders | RESTRICT | |
| F3 | shipment (Nguyễn Thế Châu) | order_id | orders | RESTRICT | |
| F4 | orders (Nguyễn Thế Châu) | promotion_id | promotion | RESTRICT | Đơn đã lưu `discount_amount`; khuyến mãi chỉ bị tắt, không bị xoá |
| F5 | product (Trần Ngọc Tuấn) | category_id | category | RESTRICT | Khớp PR #3 |
| F5 | product_variant (Trần Ngọc Tuấn) | product_id | product | CASCADE | Khớp PR #3; biến thể đã có trong đơn vẫn được F3 chặn xoá |
| F5 | inventory (Trần Ngọc Tuấn) | variant_id | product_variant | CASCADE | Khớp PR #3 |
| F6 | promotion_product (Lê Hoàng Việt) | promotion_id | promotion | CASCADE | Bảng nối |
| F6 | promotion_product (Lê Hoàng Việt) | product_id | product | CASCADE | Bảng nối |
| F7 | review (Lê Hoàng Việt) | product_id | product | RESTRICT | Đánh giá là dữ liệu công khai, cần giữ |
| F7 | review (Lê Hoàng Việt) | user_id | user | RESTRICT | |
| F8 | try_on_session (Phan Hoàng Quân) | user_id | user | CASCADE | Dữ liệu cá nhân, xoá theo tài khoản (NFR 3.5, Nghị định bảo vệ dữ liệu cá nhân) |
| F8 | try_on_session (Phan Hoàng Quân) | product_id | product | CASCADE | |
| F8 | customer_activity (Phan Hoàng Quân) | user_id | user | CASCADE | Dữ liệu cá nhân, xoá theo tài khoản |
| F8 | customer_activity (Phan Hoàng Quân) | product_id | product | CASCADE | |
