"""M_Promotion: câu SQL của bảng `promotion` và `promotion_product` (migration 003).

Thời gian so sánh bằng NOW() của MySQL (kết nối đặt time_zone UTC), không dùng giờ máy chạy Python.
"""

from pymysql.connections import Connection


def find_by_code(conn: Connection, code: str) -> dict | None:
    """Tìm khuyến mãi theo mã (cột `code` so sánh không phân biệt hoa thường).

    `not_started` và `expired` được MySQL tính bằng NOW(), dạng 0/1.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT promotion_id, code, discount_type, discount_value, min_order_value, "
            "start_date, end_date, is_active, "
            "start_date > NOW() AS not_started, end_date < NOW() AS expired "
            "FROM promotion WHERE code = %s",
            (code,),
        )
        return cur.fetchone()


def list_product_ids(conn: Connection, promotion_id: int) -> list[int]:
    """Sản phẩm mà khuyến mãi áp dụng. Danh sách rỗng nghĩa là áp dụng cho mọi sản phẩm."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT product_id FROM promotion_product WHERE promotion_id = %s ORDER BY product_id",
            (promotion_id,),
        )
        return [row["product_id"] for row in cur.fetchall()]


# ---- Quản lý khuyến mãi (A4) ----

# Trạng thái tính khi đọc, không lưu (openapi.yaml, PromotionState)
_STATE_SQL = (
    "CASE WHEN p.is_active = 0 THEN 'INACTIVE' WHEN p.start_date > NOW() THEN 'SCHEDULED' "
    "WHEN p.end_date < NOW() THEN 'EXPIRED' ELSE 'RUNNING' END"
)
_STATE_FILTER = {
    "INACTIVE": "p.is_active = 0",
    "SCHEDULED": "p.is_active = 1 AND p.start_date > NOW()",
    "RUNNING": "p.is_active = 1 AND p.start_date <= NOW() AND p.end_date >= NOW()",
    "EXPIRED": "p.is_active = 1 AND p.end_date < NOW()",
}
# Số đơn đã dùng mã (chỉ để xem): không tính đơn đã huỷ
_SELECT = (
    "SELECT p.promotion_id, p.name, p.code, p.discount_type, p.discount_value, p.min_order_value, "
    f"p.start_date, p.end_date, p.is_active, {_STATE_SQL} AS state, "
    "(SELECT COUNT(*) FROM orders o WHERE o.promotion_id = p.promotion_id AND o.order_status <> 'CANCELLED') "
    "AS used_count FROM promotion p"
)


def find_by_id(conn: Connection, promotion_id: int) -> dict | None:
    with conn.cursor() as cur:
        cur.execute(f"{_SELECT} WHERE p.promotion_id = %s", (promotion_id,))
        return cur.fetchone()


def _like(text: str) -> str:
    """Chuỗi cho LIKE '%...%', coi % và _ trong từ khoá là ký tự thường."""
    escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def search(conn: Connection, state: str | None, q: str | None, limit: int, offset: int) -> tuple[list[dict], int]:
    """Danh sách khuyến mãi, mới tạo trước. Lọc theo trạng thái tính lúc gọi và theo mã hoặc tên."""
    conditions: list[str] = []
    params: list = []
    if state:
        conditions.append(_STATE_FILTER[state])
    if q:
        conditions.append("(p.code LIKE %s OR p.name LIKE %s)")
        params += [_like(q), _like(q)]
    where = f" WHERE {' AND '.join(conditions)}" if conditions else ""
    with conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) AS total FROM promotion p{where}", params)
        total = cur.fetchone()["total"]
        cur.execute(f"{_SELECT}{where} ORDER BY p.promotion_id DESC LIMIT %s OFFSET %s", [*params, limit, offset])
        return list(cur.fetchall()), total


def product_ids_by_promotion(conn: Connection, promotion_ids: list[int]) -> dict[int, list[int]]:
    """Sản phẩm áp dụng của nhiều khuyến mãi cùng lúc: {promotion_id: [product_id, ...]}."""
    result: dict[int, list[int]] = {promotion_id: [] for promotion_id in promotion_ids}
    if not promotion_ids:
        return result
    placeholders = ", ".join(["%s"] * len(promotion_ids))
    with conn.cursor() as cur:
        cur.execute(
            "SELECT promotion_id, product_id FROM promotion_product "
            f"WHERE promotion_id IN ({placeholders}) ORDER BY product_id",
            promotion_ids,
        )
        for row in cur.fetchall():
            result[row["promotion_id"]].append(row["product_id"])
    return result


def code_exists(conn: Connection, code: str, exclude_id: int | None = None) -> bool:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT 1 AS ok FROM promotion WHERE code = %s AND promotion_id <> %s",
            (code, exclude_id or 0),
        )
        return cur.fetchone() is not None


def missing_product_ids(conn: Connection, product_ids: list[int]) -> list[int]:
    """Các product_id không có trong bảng product."""
    if not product_ids:
        return []
    placeholders = ", ".join(["%s"] * len(product_ids))
    with conn.cursor() as cur:
        cur.execute(f"SELECT product_id FROM product WHERE product_id IN ({placeholders})", product_ids)
        found = {row["product_id"] for row in cur.fetchall()}
    return [product_id for product_id in product_ids if product_id not in found]


def insert(conn: Connection, data: dict) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO promotion (name, code, discount_type, discount_value, min_order_value, "
            "start_date, end_date, is_active) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (
                data["name"],
                data["code"],
                data["discount_type"],
                data["discount_value"],
                data["min_order_value"],
                data["start_date"],
                data["end_date"],
                data["is_active"],
            ),
        )
        return cur.lastrowid


def update(conn: Connection, promotion_id: int, data: dict) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE promotion SET name = %s, code = %s, discount_type = %s, discount_value = %s, "
            "min_order_value = %s, start_date = %s, end_date = %s, is_active = %s WHERE promotion_id = %s",
            (
                data["name"],
                data["code"],
                data["discount_type"],
                data["discount_value"],
                data["min_order_value"],
                data["start_date"],
                data["end_date"],
                data["is_active"],
                promotion_id,
            ),
        )


def replace_products(conn: Connection, promotion_id: int, product_ids: list[int]) -> None:
    """Thay toàn bộ danh sách sản phẩm áp dụng. Danh sách rỗng nghĩa là áp dụng cho mọi sản phẩm."""
    with conn.cursor() as cur:
        cur.execute("DELETE FROM promotion_product WHERE promotion_id = %s", (promotion_id,))
        if product_ids:
            cur.executemany(
                "INSERT INTO promotion_product (promotion_id, product_id) VALUES (%s, %s)",
                [(promotion_id, product_id) for product_id in product_ids],
            )


def set_active(conn: Connection, promotion_id: int, is_active: bool) -> None:
    with conn.cursor() as cur:
        cur.execute("UPDATE promotion SET is_active = %s WHERE promotion_id = %s", (int(is_active), promotion_id))


def get_cart_items(conn: Connection, user_id: int) -> list[dict]:
    """Dòng giỏ của khách với giá hiện tại của biến thể (C3: getCartItems); giỏ trống trả [].

    Tạm đặt ở đây vì cart_service.py của Order (Nguyễn Thế Châu) hiện không có trên main. Khi file đó
    có lại thì đổi promotion_service sang gọi hàm của Order và xoá bản tạm này.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT pv.product_id, ci.variant_id, ci.quantity, pv.price AS unit_price "
            "FROM shopping_cart sc "
            "JOIN cart_item ci ON ci.cart_id = sc.cart_id "
            "JOIN product_variant pv ON pv.variant_id = ci.variant_id "
            "WHERE sc.user_id = %s ORDER BY ci.cart_item_id",
            (user_id,),
        )
        return list(cur.fetchall())
