from datetime import date, datetime
from pydantic import BaseModel


class DistributionPlan(BaseModel):
    id: int | None = None
    product_id: str
    store_id: str
    week_start: date
    allocated_quantity: int
    priority: int = 0
    status: str = "pending"
    created_at: datetime | None = None
