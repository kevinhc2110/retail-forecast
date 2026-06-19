from datetime import date, datetime
from pydantic import BaseModel


class ProductionPlan(BaseModel):
    id: int | None = None
    product_id: str
    week_start: date
    planned_quantity: int
    priority: int = 0
    status: str = "pending"
    created_at: datetime | None = None
