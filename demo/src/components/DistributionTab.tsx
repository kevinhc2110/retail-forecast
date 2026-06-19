import { useEffect, useState } from "react";
import { api } from "../api";
import type { DistributionPlan, Product } from "../types";

interface Props {
  run: (a: () => Promise<{ status: string }>) => Promise<void>;
}

export function DistributionTab({ run }: Props) {
  const [plans, setPlans] = useState<DistributionPlan[]>([]);
  const [products, setProducts] = useState<Product[]>([]);

  async function load() {
    const [p, pr] = await Promise.all([api.distribution.list(), api.products.list()]);
    setPlans(p);
    setProducts(pr);
  }

  useEffect(() => { load(); }, []);

  const productMap = Object.fromEntries(products.map((p) => [p.id, p]));

  return (
    <div>
      <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <button onClick={() => run(() => api.distribution.run())} style={btn}>Ejecutar Plan Distribución</button>
        <button onClick={load} style={{ ...btn, background: "#6c757d" }}>Actualizar</button>
      </div>

      {plans.length === 0 && <p style={{ color: "#666" }}>Sin planes de distribución aún.</p>}

      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
        <thead>
          <tr style={{ background: "#f8f9fa", textAlign: "left" }}>
            <th style={th}>Producto</th>
            <th style={th}>Tienda</th>
            <th style={th}>Semana</th>
            <th style={th}>Asignado</th>
            <th style={th}>Prioridad</th>
            <th style={th}>Estado</th>
          </tr>
        </thead>
        <tbody>
          {plans.map((p) => (
            <tr key={p.id} style={{ borderBottom: "1px solid #eee" }}>
              <td style={td}>{productMap[p.product_id]?.name ?? p.product_id.slice(0, 8)}</td>
              <td style={td}>{p.store_id}</td>
              <td style={td}>{p.week_start}</td>
              <td style={td}>{p.allocated_quantity}</td>
              <td style={td}>{p.priority}</td>
              <td style={td}>
                <span style={{
                  padding: "2px 8px",
                  borderRadius: 4,
                  fontSize: 12,
                  background: p.status === "completed" ? "#d1e7dd" : "#fff3cd",
                  color: p.status === "completed" ? "#0f5132" : "#664d03",
                }}>
                  {p.status === "completed" ? "Completado" : "Pendiente"}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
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
const th: React.CSSProperties = { padding: "8px 12px", borderBottom: "2px solid #dee2e6" };
const td: React.CSSProperties = { padding: "8px 12px" };
