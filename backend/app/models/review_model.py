"""M_Review: câu SQL của bảng `review` (migration 003), kèm các truy vấn đọc `orders`, `order_item`
để kiểm tra điều kiện đánh giá (U9).

Thời gian so sánh bằng NOW() của MySQL (kết nối đặt time_zone UTC), không dùng giờ máy chạy Python.
"""

import json

from pymysql.connections import Connection

# Tên hiển thị của người viết: họ tên, chưa có thì username. Không bao giờ trả email hay user_id.
_AUTHOR = "COALESCE(NULLIF(TRIM(u.full_name), ''), u.username) AS author_name"


def product_exists(conn: Connection, product_id: int) -> bool:
    with conn.cursor() as cur:
        cur.execute("SELECT 1 AS ok FROM product WHERE product_id = %s", (product_id,))
        return cur.fetchone() is not None


def find_user_review(conn: Connection, user_id: int, product_id: int) -> dict | None:
    """Review của khách cho một sản phẩm (mỗi khách một review), kèm tên người viết."""
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT r.review_id, r.product_id, r.rating, r.comment, r.created_at, {_AUTHOR} "
            "FROM review r JOIN user u ON u.user_id = r.user_id "
            "WHERE r.user_id = %s AND r.product_id = %s",
            (user_id, product_id),
        )
        return cur.fetchone()


def find_by_id(conn: Connection, review_id: int) -> dict | None:
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT r.review_id, r.product_id, r.rating, r.comment, r.created_at, {_AUTHOR} "
            "FROM review r JOIN user u ON u.user_id = r.user_id WHERE r.review_id = %s",
            (review_id,),
        )
        return cur.fetchone()


def insert(conn: Connection, user_id: int, product_id: int, rating: int, comment: str | None) -> int:
    """Lưu review với trạng thái APPROVED (tự duyệt, xem design-changelog.md). Trả review_id."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO review (user_id, product_id, rating, comment, status) VALUES (%s, %s, %s, %s, 'APPROVED')",
            (user_id, product_id, rating, comment),
        )
        return cur.lastrowid


def list_approved(conn: Connection, product_id: int, limit: int, offset: int) -> list[dict]:
    """Review APPROVED của một sản phẩm, mới nhất trước."""
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT r.review_id, r.product_id, r.rating, r.comment, r.created_at, {_AUTHOR} "
            "FROM review r JOIN user u ON u.user_id = r.user_id "
            "WHERE r.product_id = %s AND r.status = 'APPROVED' "
            "ORDER BY r.created_at DESC, r.review_id DESC LIMIT %s OFFSET %s",
            (product_id, limit, offset),
        )
        return list(cur.fetchall())


def rating_counts(conn: Connection, product_id: int) -> dict[int, int]:
    """Số review APPROVED theo từng mức sao: {1: n, ..., 5: n} (mức không có review thì 0)."""
    counts = {star: 0 for star in range(1, 6)}
    with conn.cursor() as cur:
        cur.execute(
            "SELECT rating, COUNT(*) AS total FROM review "
            "WHERE product_id = %s AND status = 'APPROVED' GROUP BY rating",
            (product_id,),
        )
        for row in cur.fetchall():
            counts[row["rating"]] = row["total"]
    return counts


# ---- Điều kiện được đánh giá (hợp đồng C4) ----


def has_delivered_purchase(conn: Connection, user_id: int, product_id: int) -> bool:
    """Khách có ít nhất một đơn DELIVERED chứa một biến thể của sản phẩm (C4: hasDeliveredPurchase).

    Tạm đặt ở đây. Hàm cùng tên thuộc Order (Nguyễn Thế Châu, order_service.py); khi file đó có
    trên main thì đổi review_service sang gọi hàm của Order và xoá bản này.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT 1 AS ok FROM orders o "
            "JOIN order_item oi ON oi.order_id = o.order_id "
            "JOIN product_variant pv ON pv.variant_id = oi.variant_id "
            "WHERE o.user_id = %s AND o.order_status = 'DELIVERED' AND pv.product_id = %s LIMIT 1",
            (user_id, product_id),
        )
        return cur.fetchone() is not None


def find_order(conn: Connection, order_id: int) -> dict | None:
    with conn.cursor() as cur:
        cur.execute("SELECT order_id, user_id, order_status FROM orders WHERE order_id = %s", (order_id,))
        return cur.fetchone()


def _first_image(images) -> str | None:
    """`product.images` là mảng URL (JSON). Lấy ảnh đầu tiên; kiểu dữ liệu có thể là chuỗi JSON hoặc list."""
    if isinstance(images, (str, bytes)):
        try:
            images = json.loads(images)
        except ValueError:
            return None
    return images[0] if isinstance(images, list) and images else None


def list_order_products(conn: Connection, order_id: int) -> list[dict]:
    """Sản phẩm của đơn, mỗi sản phẩm một dòng (lấy biến thể đầu tiên của đơn làm nhãn "size / màu")."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.product_id, p.name, p.images, pv.size, pv.color "
            "FROM order_item oi "
            "JOIN product_variant pv ON pv.variant_id = oi.variant_id "
            "JOIN product p ON p.product_id = pv.product_id "
            "WHERE oi.order_id = %s ORDER BY oi.order_item_id",
            (order_id,),
        )
        rows = cur.fetchall()
    products: dict[int, dict] = {}
    for row in rows:
        if row["product_id"] in products:
            continue
        label = " / ".join(part for part in (row["size"], row["color"]) if part)
        products[row["product_id"]] = {
            "product_id": row["product_id"],
            "product_name": row["name"],
            "image_url": _first_image(row["images"]),
            "variant_label": label or None,
        }
    return list(products.values())
