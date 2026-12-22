"""Báo cáo bán hàng (A5): /admin/reports/sales. Phụ trách: Lê Hoàng Việt."""

from datetime import date

from fastapi import APIRouter, Depends, Query
from pymysql.connections import Connection

from app.db import get_conn
from app.dependencies.auth import CurrentUser, require_role
from app.schemas.reports import GroupBy, ReportType, SalesReport
from app.services import report_service

router = APIRouter(tags=["Reports"])


@router.get("/admin/reports/sales", response_model=SalesReport)
def get_sales_report(
    report_type: ReportType = Query(alias="type"),
    start_date: date = Query(alias="startDate"),
    end_date: date = Query(alias="endDate"),
    group_by: GroupBy = Query(default="DAY", alias="groupBy"),
    limit: int = Query(default=10, ge=1, le=50),
    _user: CurrentUser = Depends(require_role("ADMIN")),
    conn: Connection = Depends(get_conn),
):
    """Chỉ tính đơn CONFIRMED, SHIPPING, DELIVERED; lọc theo ngày tạo đơn, múi giờ Asia/Ho_Chi_Minh,
    tính cả ngày endDate; tối đa 366 ngày. `groupBy` chỉ dùng cho REVENUE_SUMMARY, `limit` cho TOP_PRODUCTS."""
    return report_service.get_sales_report(conn, report_type, start_date, end_date, group_by, limit)
