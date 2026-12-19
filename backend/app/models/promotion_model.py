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
 