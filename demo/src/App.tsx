import { useState } from "react";
import { ForecastsTab } from "./components/ForecastsTab";
import { RisksTab } from "./components/RisksTab";
import { ProductionTab } from "./components/ProductionTab";
import { DistributionTab } from "./components/DistributionTab";

const TABS = ["Pronósticos", "Riesgos", "Plan Producción", "Plan Distribución"] as const;
type Tab = (typeof TABS)[number];

export default function App() {
  const [tab, setTab] = useState<Tab>("Pronósticos");
  const [msg, setMsg] = useState("");

  async function run(action: () => Promise<{ status: string }>) {
    setMsg("Ejecutando…");
    try {
      const r = await action();
      setMsg(r.status);
    } catch (e: unknown) {
      setMsg(e instanceof Error ? e.message : "error");
    }
    setTimeout(() => setMsg(""), 3000);
  }

  return (
    <div style={{ maxWidth: 1200, margin: "0 auto", padding: "0 16px", fontFamily: "system-ui, sans-serif" }}>
      <header style={{ display: "flex", alignItems: "center", gap: 16, padding: "16px 0", borderBottom: "1px solid #ddd" }}>
        <h1 style={{ margin: 0, fontSize: 22 }}>Retail Forecast</h1>
        <span style={{ fontSize: 13, color: "#666" }}>v0.1</span>
      </header>

      <nav style={{ display: "flex", gap: 4, marginTop: 16 }}>
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            style={{
              padding: "8px 20px",
              border: "1px solid #ccc",
              borderRadius: 6,
              background: tab === t ? "#0d6efd" : "#fff",
              color: tab === t ? "#fff" : "#333",
              cursor: "pointer",
              fontWeight: tab === t ? 600 : 400,
            }}
          >
            {t}
          </button>
        ))}
      </nav>

      {msg && (
        <div
          style={{
            marginTop: 12,
            padding: "8px 14px",
            borderRadius: 6,
            background: msg === "Ejecutando…" ? "#fff3cd" : "#d1e7dd",
            color: msg === "Ejecutando…" ? "#664d03" : "#0f5132",
            fontSize: 14,
          }}
        >
          {msg}
        </div>
      )}

      <div style={{ marginTop: 20 }}>
        {tab === "Pronósticos" && <ForecastsTab run={run} />}
        {tab === "Riesgos" && <RisksTab run={run} />}
        {tab === "Plan Producción" && <ProductionTab run={run} />}
        {tab === "Plan Distribución" && <DistributionTab run={run} />}
      </div>
    </div>
  );
}
