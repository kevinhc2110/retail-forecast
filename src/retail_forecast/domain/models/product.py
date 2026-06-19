from datetime import datetime
from pydantic import BaseModel


class Product(BaseModel):
    id: str | None = None
    sku: str
    name: str
    category: str | None = None
    unit_cost: float | None = None
    unit_price: float | None = None
    lead_time_days: int = 7
    safety_stock: int = 0
    created_at: datetime | None = None
    updated_at: datetime | None = None
