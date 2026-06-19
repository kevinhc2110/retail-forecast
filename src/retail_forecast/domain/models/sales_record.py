from datetime import date
from pydantic import BaseModel


class SalesRecord(BaseModel):
    id: int | None = None
    product_id: str
    sale_date: date
    quantity: int
    store_id: str | None = None
    price: float | None = None
    is_promo: bool = False
