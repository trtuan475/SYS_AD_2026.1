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
    """Tiền hàng thuần (subtotal - discount), phí giao hàng, tổng giá trị đơn, tổng giảm giá và số đơn."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT COALESCE(SUM(o.subtotal - o.discount_amount), 0) AS net_revenue, "
            "COALESCE(SUM(o.shipping_fee), 0) AS shipping_fee, "
            "COALESCE(SUM(o.total_amount), 0) AS order_total, "
            "COALESCE(SUM(o.discount_amount), 0) AS total_discount, COUNT(*) AS order_count "
            f"FROM orders o WHERE {_PAID}",
            (start_utc, end_utc),
        )
        return cur.fetchone()


def revenue_series(conn: Connection, start_utc: datetime, end_utc: datetime, group_by: str) -> list[dict]:
    """Ba chỉ số theo ngày ("%Y-%m-%d") hoặc theo tháng ("%Y-%m"); chỉ có các kỳ phát sinh đơn."""
    period_format = "%Y-%m-%d" if group_by == "DAY" else "%Y-%m"
    with conn.cursor() as cur:
        cur.execute(
            "SELECT DATE_FORMAT(DATE_ADD(o.created_at, INTERVAL %s HOUR), %s) AS period, "
            "SUM(o.subtotal - o.discount_amount) AS net_revenue, SUM(o.shipping_fee) AS shipping_fee, "
            "SUM(o.total_amount) AS order_total, COUNT(*) AS order_count "
            f"FROM orders o WHERE {_PAID} GROUP BY period ORDER BY period",
            (VN_UTC_OFFSET_HOURS, period_format, start_utc, end_utc),
        )
        return list(cur.fetchall())


def order_lines(conn: Connection, start_utc: datetime, end_utc: datetime) -> list[dict]:
    """Mọi dòng hàng của các đơn được tính, kèm discount_amount của đơn để service phân bổ."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT o.order_id, o.discount_amount, oi.order_item_id, oi.quantity, oi.unit_price, "
            "p.product_id, p.name AS product_name, c.category_id, c.name AS category_name "
            "FROM orders o JOIN order_item oi ON oi.order_id = o.order_id "
            "JOIN product_variant pv ON pv.variant_id = oi.variant_id "
            "JOIN product p ON p.product_id = pv.product_id "
            "JOIN category c ON c.category_id = p.category_id "
            f"WHERE {_PAID} ORDER BY o.order_id, oi.order_item_id",
            (start_utc, end_utc),
        )
        return list(cur.fetchall())
