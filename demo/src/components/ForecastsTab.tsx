import { useEffect, useState } from "react";
import { api } from "../api";
import type { ForecastResult, Product } from "../types";
import { ForecastChart } from "./ForecastChart";

interface Props {
  run: (a: () => Promise<{ status: string }>) => Promise<void>;
}

export function ForecastsTab({ run }: Props) {
  const [overview, setOverview] = useState<ForecastResult[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [selectedPid, setSelectedPid] = useState("");
  const [series, setSeries] = useState<ForecastResult[]>([]);

  async function loadOverview() {
    const [f, p] = await Promise.all([api.forecasts.list(), api.products.list()]);
    setOverview(f);
    setProducts(p);
  }

  useEffect(() => { loadOverview(); }, []);

  useEffect(() => {
    if (!selectedPid) { setSeries([]); return; }
    api.forecasts.list(selectedPid).then(setSeries);
  }, [selectedPid]);

  const productMap = Object.fromEntries(products.map((p) => [p.id, p]));

  return (
    <div>
      <div style={{ display: "flex", gap: 8, marginBottom: 16, alignItems: "center" }}>
        <button onClick={() => run(() => api.forecasts.train())} style={btn}>Entrenar Modelo</button>
        <button onClick={() => run(() => api.forecasts.generate())} style={btn}>Generar Pronóstico</button>
        <button onClick={loadOverview} style={{ ...btn, background: "#6c757d" }}>Actualizar</button>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))", gap: 10, marginBottom: 24 }}>
        {overview.map((f) => {
          const p = productMap[f.product_id];
          return (
            <div
              key={f.id}
              onClick={() => setSelectedPid(f.product_id)}
              style={{
                padding: 14,
                borderRadius: 8,
                border: selectedPid === f.product_id ? "2px solid #0d6efd" : "1px solid #e0e0e0",
                background: selectedPid === f.product_id ? "#f0f7ff" : "#fff",
                cursor: "pointer",
              }}
            >
              <strong style={{ fontSize: 14 }}>{p?.name ?? f.product_id.slice(0, 8)}</strong>
              <div style={{ fontSize: 20, fontWeight: 700, color: "#0d6efd", marginTop: 4 }}>
                {f.predicted_quantity.toFixed(0)}
              </div>
              <div style={{ fontSize: 12, color: "#666" }}>
                {f.forecast_date}
              </div>
            </div>
          );
        })}
        {overview.length === 0 && (
          <p style={{ color: "#666", gridColumn: "1 / -1" }}>Sin pronósticos. Primero entrená y generá.</p>
        )}
      </div>

      {selectedPid && series.length > 0 && (
        <ForecastChart data={series} name={productMap[selectedPid]?.name ?? selectedPid} />
      )}
    </div>
  );
}

const btn: React.CSSProperties = {
  padding: "8px 16px",
  border: "none",
  borderRadius: 6,
  background: "#0d6efd",
  color: "#fff",
  cursor: "pointer",
  fontWeight: 600,
};
