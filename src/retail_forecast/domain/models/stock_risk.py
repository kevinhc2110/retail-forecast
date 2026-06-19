from datetime import datetime
from pydantic import BaseModel


class StockRisk(BaseModel):
    id: int | None = None
    product_id: str
    risk_level: str  # low, medium, high, critical
    suggested_reorder_qty: int | None = None
    days_until_stockout: int | None = None
    calculated_at: datetime | None = None
