"""Truy vấn tổng hợp cho báo cáo bán hàng (A5, hợp đồng C4).

Chỉ đọc, không ghi. Chỉ tính đơn đã thanh toán: order_status thuộc CONFIRMED, SHIPPING, DELIVERED.
Khoảng thời gian là [start_utc, end_utc) theo UTC (DB lưu UTC); bên gọi đã đổi từ ngày Asia/Ho_Chi_Minh.
Gom theo ngày hoặc tháng thì cộng 7 giờ trước khi cắt (Việt Nam là UTC+7, không có giờ mùa hè).
"""

from datetime import datetime

from pymysql.connections import Connection

VN_UTC_OFFSET_HOURS = 7

_PAID = "o.order_status IN ('CONFIRMED', 'SHIPPING', 'DELIVERED') AND o.created_at >= %s AND o.created_at < %s"


def revenue_totals(conn: Connection, start_utc: datetime, end_utc: datetime) -> dict:
    """Doanh thu = SUM(total_amount), tổng giảm giá = SUM(discount_amount), số đơn."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT COALESCE(SUM(o.total_amount), 0) AS total_revenue, "
            "COALESCE(SUM(o.discount_amount), 0) AS total_discount, COUNT(*) AS order_count "
            f"FROM orders o WHERE {_PAID}",
            (start_utc, end_utc),
        )
        return cur.fetchone()


def revenue_series(conn: Connection, start_utc: datetime, end_utc: datetime, group_by: str) -> list[dict]:
    """Doanh thu theo ngày ("%Y-%m-%d") hoặc theo tháng ("%Y-%m"); chỉ có các kỳ phát sinh đơn."""
    period_format = "%Y-%m-%d" if group_by == "DAY" else "%Y-%m"
    with conn.cursor() as cur:
        cur.execute(
            "SELECT DATE_FORMAT(DATE_ADD(o.created_at, INTERVAL %s HOUR), %s) AS period, "
            "SUM(o.total_amount) AS revenue, COUNT(*) AS order_count "
            f"FROM orders o WHERE {_PAID} GROUP BY period ORDER BY period",
            (VN_UTC_OFFSET_HOURS, period_format, start_utc, end_utc),
        )
        return list(cur.fetchall())


def top_products(conn: Connection, start_utc: datetime, end_utc: datetime, limit: int) -> list[dict]:
    """Sản phẩm bán nhiều nhất: số lượng giảm dần, rồi doanh thu giảm dần, rồi product_id tăng dần.
    Doanh thu dòng hàng = số lượng x đơn giá (chưa trừ giảm giá, chưa tính phí vận chuyển)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.product_id, p.name AS product_name, SUM(oi.quantity) AS quantity_sold, "
            "SUM(oi.quantity * oi.unit_price) AS revenue "
            "FROM orders o JOIN order_item oi ON oi.order_id = o.order_id "
            "JOIN product_variant pv ON pv.variant_id = oi.variant_id "
            "JOIN product p ON p.product_id = pv.product_id "
            f"WHERE {_PAID} GROUP BY p.product_id, p.name "
            "ORDER BY quantity_sold DESC, revenue DESC, p.product_id LIMIT %s",
            (start_utc, end_utc, limit),
        )
        return list(cur.fetchall())


def category_revenue(conn: Connection, start_utc: datetime, end_utc: datetime) -> list[dict]:
    """Doanh thu dòng hàng theo danh mục, giảm dần."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT c.category_id, c.name AS category_name, SUM(oi.quantity) AS quantity_sold, "
            "SUM(oi.quantity * oi.unit_price) AS revenue "
            "FROM orders o JOIN order_item oi ON oi.order_id = o.order_id "
            "JOIN product_variant pv ON pv.variant_id = oi.variant_id "
            "JOIN product p ON p.product_id = pv.product_id "
            "JOIN category c ON c.category_id = p.category_id "
            f"WHERE {_PAID} GROUP BY c.category_id, c.name ORDER BY revenue DESC, c.category_id",
            (start_utc, end_utc),
        )
        return list(cur.fetchall())
