"""Schema của báo cáo bán hàng (A5), theo SalesReport, RevenueSummary, TopProductRow, CategoryRevenueRow
trong openapi.yaml. Tiền là số nguyên VND."""

from datetime import date
from typing import Literal

from app.schemas.base import CamelModel

ReportType = Literal["REVENUE_SUMMARY", "TOP_PRODUCTS", "CATEGORY_BREAKDOWN"]
GroupBy = Literal["DAY", "MONTH"]


class RevenuePoint(CamelModel):
    period: str  # "2026-12-16" (DAY) hoặc "2026-12" (MONTH)
    net_revenue: int
    shipping_fee: int
    order_total: int
    order_count: int


class RevenueSummary(CamelModel):
    net_revenue: int
    shipping_fee: int
    order_total: int
    total_discount: int
    order_count: int
    average_order_value: int
    series: list[RevenuePoint]


class TopProductRow(CamelModel):
    product_id: int
    product_name: str
    quantity_sold: int
    net_revenue: int


class CategoryRevenueRow(CamelModel):
    category_id: int
    category_name: str
    quantity_sold: int
    net_revenue: int
    share_percent: float


class SalesReport(CamelModel):
    type: ReportType
    start_date: date
    end_date: date
    data: RevenueSummary | list[TopProductRow] | list[CategoryRevenueRow]
