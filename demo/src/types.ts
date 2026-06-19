export interface Product {
  id: string;
  sku: string;
  name: string;
  category: string | null;
  unit_cost: number | null;
  unit_price: number | null;
  lead_time_days: number;
  safety_stock: number;
  created_at: string | null;
  updated_at: string | null;
}

export interface ForecastResult {
  id: number;
  product_id: string;
  forecast_date: string;
  predicted_quantity: number;
  lower_bound: number | null;
  upper_bound: number | null;
  model_version: string | null;
  generated_at: string | null;
}

export interface StockRisk {
  id: number;
  product_id: string;
  risk_level: string;
  suggested_reorder_qty: number | null;
  days_until_stockout: number | null;
  calculated_at: string | null;
}

export interface ProductionPlan {
  id: number;
  product_id: string;
  week_start: string;
  planned_quantity: number;
  priority: number;
  status: string;
  created_at: string | null;
}

export interface DistributionPlan {
  id: number;
  product_id: string;
  store_id: string;
  week_start: string;
  allocated_quantity: number;
  priority: number;
  status: string;
  created_at: string | null;
}
