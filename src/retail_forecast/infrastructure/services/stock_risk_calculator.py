from retail_forecast.domain.models.forecast import ForecastResult
from retail_forecast.domain.models.inventory import InventoryRecord
from retail_forecast.domain.models.stock_risk import StockRisk
from retail_forecast.domain.services.stock_risk_calculator import StockRiskCalculator


class DefaultStockRiskCalculator(StockRiskCalculator):

    async def calculate(
        self,
        forecast: ForecastResult,
        inventory: InventoryRecord | None,
        lead_time_days: int,
        safety_stock: int,
    ) -> StockRisk:
        on_hand = inventory.quantity_on_hand if inventory else 0
        daily_demand = forecast.predicted_quantity
        days_until_stockout = int(on_hand / daily_demand) if daily_demand > 0 else 999

        if days_until_stockout <= lead_time_days:
            risk_level = "critical"
        elif days_until_stockout <= lead_time_days * 2:
            risk_level = "high"
        elif days_until_stockout <= lead_time_days * 3:
            risk_level = "medium"
        else:
            risk_level = "low"

        suggested_reorder = max(0, int(daily_demand * lead_time_days * 1.5) - on_hand + safety_stock)

        return StockRisk(
            product_id=forecast.product_id,
            risk_level=risk_level,
            suggested_reorder_qty=suggested_reorder,
            days_until_stockout=days_until_stockout,
        )
