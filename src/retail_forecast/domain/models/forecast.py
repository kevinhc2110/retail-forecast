from datetime import date, datetime
from pydantic import BaseModel


class ForecastResult(BaseModel):
    id: int | None = None
    product_id: str
    forecast_date: date
    predicted_quantity: float
    lower_bound: float | None = None
    upper_bound: float | None = None
    model_version: str | None = None
    generated_at: datetime | None = None
