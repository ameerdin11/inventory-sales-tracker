from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_revenue: Decimal
    total_profit: Decimal
    number_of_sales: int
    low_stock_products: int


class SalesOverTimePoint(BaseModel):
    date: date
    sales_count: int
    revenue: Decimal


class TopSellingProduct(BaseModel):
    product_id: int
    name: str
    sku: str
    quantity_sold: int
    revenue: Decimal


class DashboardResponse(BaseModel):
    summary: DashboardSummary
    sales_over_time: list[SalesOverTimePoint]
    top_selling_products: list[TopSellingProduct]