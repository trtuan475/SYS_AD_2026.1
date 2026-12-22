"""Báo cáo bán hàng (A5). Module: Lê Hoàng Việt.

Ứng với C_ReportController.getReport() trong báo cáo. `getOrders()`, `getPayments()`,
`calculateMetrics()` là các bước nội bộ: báo cáo đọc thẳng bảng `orders`, `order_item` qua
report_model.py (C4), không gọi lớp của module Order.
"""

from datetime import UTC, date, datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from itertools import groupby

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


def allocate_discount(discount: int, grosses: list[int]) -> list[int]:
    """Chia giảm giá của một đơn cho các dòng theo tỷ lệ giá trị gốc (`grosses` xếp theo order_item_id).

    Làm tròn xuống đến đồng, rồi chia số đồng còn dư theo phần lẻ giảm dần; phần lẻ bằng nhau thì dòng
    đứng trước (order_item_id nhỏ hơn) được trước. Đơn không lưu dòng nào được áp mã nên phân bổ trên
    toàn đơn (quy ước trong module-contracts.md, C4).
    """
    total = sum(grosses)
    discount = min(discount, total)
    if discount <= 0:
        return [0] * len(grosses)
    shares = [discount * gross // total for gross in grosses]
    order = sorted(range(len(grosses)), key=lambda i: (-(discount * grosses[i] % total), i))
    for i in order[: discount - sum(shares)]:
        shares[i] += 1
    return shares


def _net_lines(conn: Connection, bounds) -> list[dict]:
    """Dòng hàng kèm `net_revenue` = quantity x unit_price - phần giảm giá được phân bổ."""
    result = []
    for _, group in groupby(report_model.order_lines(conn, *bounds), key=lambda row: row["order_id"]):
        lines = list(group)
        grosses = [line["quantity"] * to_vnd(line["unit_price"]) for line in lines]
        shares = allocate_discount(to_vnd(lines[0]["discount_amount"]), grosses)
        result += [
            {**line, "net_revenue": gross - share} for line, gross, share in zip(lines, grosses, shares, strict=True)
        ]
    return result


def _sum_by(lines: list[dict], id_key: str, name_key: str) -> list[dict]:
    rows: dict[int, dict] = {}
    for line in lines:
        row = rows.setdefault(
            line[id_key], {id_key: line[id_key], name_key: line[name_key], "quantity_sold": 0, "net_revenue": 0}
        )
        row["quantity_sold"] += line["quantity"]
        row["net_revenue"] += line["net_revenue"]
    return list(rows.values())


def _money(row: dict | None) -> dict:
    return {key: to_vnd(row[key]) if row else 0 for key in ("net_revenue", "shipping_fee", "order_total")}


def _revenue_summary(conn: Connection, start_date: date, end_date: date, group_by: str, bounds) -> dict:
    totals = report_model.revenue_totals(conn, *bounds)
    by_period = {row["period"]: row for row in report_model.revenue_series(conn, *bounds, group_by)}
    money = _money(totals)
    order_count = totals["order_count"]
    average = 0
    if order_count:
        average = int((Decimal(money["net_revenue"]) / order_count).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return {
        **money,
        "total_discount": to_vnd(totals["total_discount"]),
        "order_count": order_count,
        "average_order_value": average,
        "series": [
            {
                "period": period,
                **_money(by_period.get(period)),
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
        rows = _sum_by(_net_lines(conn, bounds), "product_id", "product_name")
        rows.sort(key=lambda row: (-row["quantity_sold"], -row["net_revenue"], row["product_id"]))
        data = rows[:limit]
    else:  # CATEGORY_BREAKDOWN
        rows = _sum_by(_net_lines(conn, bounds), "category_id", "category_name")
        rows.sort(key=lambda row: (-row["net_revenue"], row["category_id"]))
        total = sum(row["net_revenue"] for row in rows)
        data = [{**row, "share_percent": _percent(row["net_revenue"], total) if total else 0.0} for row in rows]
    return {"type": report_type, "start_date": start_date, "end_date": end_date, "data": data}
