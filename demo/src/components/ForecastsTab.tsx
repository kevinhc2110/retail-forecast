import { useEffect, useState } from "react";
import { api } from "../api";
import type { ForecastResult, Product } from "../types";
import { ForecastChart } from "./ForecastChart";

interface Props {
  run: (a: () => Promise<{ status: string }>) => Promise<void>;
}

export function ForecastsTab({ run }: Props) {
  const [forecasts, setForecasts] = useState<ForecastResult[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [pid, setPid] = useState("");

  async function load() {
    const [f, p] = await Promise.all([api.forecasts.list(), api.products.list()]);
    setForecasts(f);
    setProducts(p);
    if (!pid && p.length > 0) setPid(p[0].id);
  }

  useEffect(() => { load(); }, []);

  const productMap = Object.fromEntries(products.map((p) => [p.id, p]));
  const selected = forecasts.filter((f) => f.product_id === pid);

  return (
    <div>
      <div style={{ display: "flex", gap: 8, marginBottom: 16, alignItems: "center" }}>
        <button onClick={() => run(() => api.forecasts.train())} style={btn}>Entrenar Modelo</button>
        <button onClick={() => run(() => api.forecasts.generate())} style={btn}>Generar Pronóstico</button>
        <button onClick={load} style={{ ...btn, background: "#6c757d" }}>Actualizar</button>
        <select value={pid} onChange={(e) => setPid(e.target.value)} style={{ padding: "6px 10px", borderRadius: 6, border: "1px solid #ccc" }}>
          {products.map((p) => (
            <option key={p.id} value={p.id}>{p.name} ({p.sku})</option>
          ))}
        </select>
      </div>

      {pid && selected.length > 0 && (
        <ForecastChart data={selected} name={productMap[pid]?.name ?? pid} />
      )}

      {selected.length === 0 && <p style={{ color: "#666" }}">Sin pronósticos. Primero "Entrenar Modelo" y luego "Generar Pronóstico"..</p>}

      <details style={{ marginTop: 20 }}>
        <summary style={{ cursor: "pointer", fontWeight: 600 }}>Datos Crudos</summary>
        <pre style={{ fontSize: 12, maxHeight: 300, overflow: "auto", background: "#f5f5f5", padding: 12, borderRadius: 6 }}>
          {JSON.stringify(selected, null, 2)}
        </pre>
      </details>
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
