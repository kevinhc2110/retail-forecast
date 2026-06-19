import { useEffect, useState } from "react";
import { api } from "../api";
import type { StockRisk, Product } from "../types";

interface Props {
  run: (a: () => Promise<{ status: string }>) => Promise<void>;
}

const LEVEL_COLORS: Record<string, string> = {
  low: "#198754",
  medium: "#ffc107",
  high: "#fd7e14",
  critical: "#dc3545",
};

export function RisksTab({ run }: Props) {
  const [risks, setRisks] = useState<StockRisk[]>([]);
  const [products, setProducts] = useState<Product[]>([]);

  async function load() {
    const [r, p] = await Promise.all([api.risks.list(), api.products.list()]);
    setRisks(r);
    setProducts(p);
  }

  useEffect(() => { load(); }, []);

  const productMap = Object.fromEntries(products.map((p) => [p.id, p]));

  return (
    <div>
      <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <button onClick={() => run(() => api.risks.calculate())} style={btn}>Calcular Riesgo</button>
        <button onClick={load} style={{ ...btn, background: "#6c757d" }}>Actualizar</button>
      </div>

      {risks.length === 0 && <p style={{ color: "#666" }}>Sin riesgos calculados aún.</p>}

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))", gap: 12 }}>
        {risks.map((r) => (
          <div
            key={r.id}
            style={{
              padding: 16,
              borderRadius: 8,
              border: `1px solid ${LEVEL_COLORS[r.risk_level] ?? "#ccc"}`,
              borderLeft: `4px solid ${LEVEL_COLORS[r.risk_level] ?? "#ccc"}`,
              background: "#fff",
            }}
          >
            <strong>{productMap[r.product_id]?.name ?? r.product_id.slice(0, 8)}</strong>
            <div style={{ fontSize: 13, color: "#666", marginTop: 4 }}>
              Riesgo: <span style={{ fontWeight: 600, color: LEVEL_COLORS[r.risk_level] }}>{r.risk_level === "low" ? "Bajo" : r.risk_level === "medium" ? "Medio" : r.risk_level === "high" ? "Alto" : "Crítico"}</span>
            </div>
            {r.days_until_stockout != null && (
              <div style={{ fontSize: 13, color: "#666" }}>Stockout en: {r.days_until_stockout}d</div>
            )}
            {r.suggested_reorder_qty != null && (
              <div style={{ fontSize: 13, color: "#666" }}>Reorden: {r.suggested_reorder_qty} uds</div>
            )}
          </div>
        ))}
      </div>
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
