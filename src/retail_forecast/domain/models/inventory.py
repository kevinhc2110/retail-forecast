from datetime import date
from pydantic import BaseModel


class InventoryRecord(BaseModel):
    id: int | None = None
    product_id: str
    store_id: str | None = None
    quantity_on_hand: int = 0
    quantity_committed: int = 0
    recorded_at: date | None = None
