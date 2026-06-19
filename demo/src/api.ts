import type { ForecastResult, StockRisk, ProductionPlan, DistributionPlan, Product } from "./types";

const BASE = "/api";

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

async function post(path: string): Promise<{ status: string }> {
  const res = await fetch(`${BASE}${path}`, { method: "POST" });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

export const api = {
  products: {
    list: () => get<Product[]>("/products/"),
  },
  forecasts: {
    list: (product_id?: string) => get<ForecastResult[]>(`/forecasts/${product_id ? `?product_id=${product_id}` : ""}`),
    train: () => post("/forecasts/train"),
    generate: () => post("/forecasts/generate"),
  },
  risks: {
    list: () => get<StockRisk[]>("/plans/risks"),
    calculate: () => post("/plans/calculate-risk"),
  },
  production: {
    list: () => get<ProductionPlan[]>("/plans/production"),
    run: () => post("/plans/run-production"),
  },
  distribution: {
    list: () => get<DistributionPlan[]>("/plans/distribution"),
    run: () => post("/plans/run-distribution"),
  },
};
