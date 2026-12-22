"""Báo cáo bán hàng (A5). Module: Lê Hoàng Việt.

Ứng với C_ReportController.getReport() trong báo cáo. `getOrders()`, `getPayments()`,
`calculateMetrics()` là các bước nội bộ: báo cáo đọc thẳng bảng `orders`, `order_item` qua
report_model.py (C4), không gọi lớp của module Order.
"""

from datetime import UTC, date, datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

from pymysql.connections import Connection

from app.db import to_vnd
from app.errors import AppError
from app.models import report_model

MAX_RANGE_DAYS = 366
# Việt Nam là UTC+7 quanh năm (không có giờ mùa hè), nên không cần cơ sở dữ liệu múi giờ
VN_TZ = timezone(timedelta(hours=report_model.VN_UTC_OFFSET_HOURS))


def _utc_bounds(start_date: date, end_date: date) -> tuple[datetime, datetime]:
    """Ngày Asia/Ho_Chi_Minh [start_date 00:00, end_date + 1 ngày 00:00) đổi sang UTC không kèm múi giờ,
    để so với cột created_at. Tính cả ngày end_date."""
    start = datetime.combine(start_date, datetime.min.time(), tzinfo=VN_TZ)
    end = datetime.combine(end_date + timedelta(days=1), datetime.min.time(), tzinfo=VN_TZ)
    return start.astimezone(UTC).replace(tzinfo=None), end.astimezone(UTC).replace(tzinfo=None)


def _validate_range(start_date: date, end_date: date) -> None:
    if start_date > end_date:
        raise AppError(400, "VALIDATION_ERROR", "Ngày bắt đầu phải trước hoặc bằng ngày kết thúc")
    if (end_date - start_date).days + 1 > MAX_RANGE_DAYS:
        raise AppError(400, "VALIDATION_ERROR", f"Khoảng thời gian tối đa {MAX_RANGE_DAYS} ngày")


def _periods(start_date: date, end_date: date, group_by: str) -> list[str]:
    """Mọi kỳ trong khoảng, kể cả kỳ không có đơn (hiển thị số 0)."""
    if group_by == "DAY":
        return [(start_date + timedelta(days=n)).isoformat() for n in range((end_date - start_date).days + 1)]
    periods = []
    year, month = start_date.year, start_date.month
    while (year, month) <= (end_date.year, end_date.month):
        periods.append(f"{year:04d}-{month:02d}")
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return periods


def _percent(part: int, whole: int) -> float:
    return float((Decimal(part) * 100 / Decimal(whole)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def _revenue_summary(conn: Connection, start_date: date, end_date: date, group_by: str, bounds) -> dict:
    totals = report_model.revenue_totals(conn, *bounds)
    by_period = {row["period"]: row for row in report_model.revenue_series(conn, *bounds, group_by)}
    total_revenue = to_vnd(totals["total_revenue"])
    order_count = totals["order_count"]
    average = 0
    if order_count:
        average = int((Decimal(total_revenue) / order_count).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return {
        "total_revenue": total_revenue,
        "total_discount": to_vnd(totals["total_discount"]),
        "order_count": order_count,
        "average_order_value": average,
        "series": [
            {
                "period": period,
                "revenue": to_vnd(by_period[period]["revenue"]) if period in by_period else 0,
                "order_count": by_period[period]["order_count"] if period in by_period else 0,
            }
            for period in _periods(start_date, end_date, group_by)
        ],
    }


def get_sales_report(
    conn: Connection, report_type: str, start_date: date, end_date: date, group_by: str, limit: int
) -> dict:
    """`getReport()`: báo cáo theo loại trong khoảng ngày, chỉ tính đơn đã thanh toán."""
    _validate_range(start_date, end_date)
    bounds = _utc_bounds(start_date, end_date)

    if report_type == "REVENUE_SUMMARY":
        data = _revenue_summary(conn, start_date, end_date, group_by, bounds)
    elif report_type == "TOP_PRODUCTS":
        data = [
            {
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "quantity_sold": int(row["quantity_sold"]),
                "revenue": to_vnd(row["revenue"]),
            }
            for row in report_model.top_products(conn, *bounds, limit)
        ]
    else:  # CATEGORY_BREAKDOWN
        rows = report_model.category_revenue(conn, *bounds)
        total = sum(to_vnd(row["revenue"]) for row in rows)
        data = [
            {
                "category_id": row["category_id"],
                "category_name": row["category_name"],
                "quantity_sold": int(row["quantity_sold"]),
                "revenue": to_vnd(row["revenue"]),
                "share_percent": _percent(to_vnd(row["revenue"]), total) if total else 0.0,
            }
            for row in rows
        ]
    return {"type": report_type, "start_date": start_date, "end_date": end_date, "data": data}
