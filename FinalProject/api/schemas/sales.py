from pydantic import BaseModel
from datetime import date

class SaleSummary(BaseModel):
    total_sales: int
    total_revenue: float
    average_order_value: float

class DailySales(BaseModel):
    sales_date: date
    total_sales: int
    total_revenue: float 