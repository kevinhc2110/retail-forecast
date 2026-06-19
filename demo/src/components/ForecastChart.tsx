import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import type { ForecastResult } from "../types";

interface Props {
  data: ForecastResult[];
  name: string;
}

export function ForecastChart({ data, name }: Props) {
  const chartData = [...data]
    .sort((a, b) => a.forecast_date.localeCompare(b.forecast_date))
    .map((d) => ({
      date: d.forecast_date.slice(5),
      predicted: +d.predicted_quantity.toFixed(1),
      lower: d.lower_bound ? +d.lower_bound.toFixed(1) : undefined,
      upper: d.upper_bound ? +d.upper_bound.toFixed(1) : undefined,
    }));

  return (
    <div style={{ background: "#fff", borderRadius: 8, padding: 16, border: "1px solid #e0e0e0" }}>
      <h3 style={{ margin: "0 0 12px", fontSize: 16 }}>{name} — Pronóstico</h3>
      <ResponsiveContainer width="100%" height={320}>
        <AreaChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
          <XAxis dataKey="date" fontSize={12} />
          <YAxis fontSize={12} />
          <Tooltip />
          {chartData[0]?.upper != null && (
            <Area
              type="monotone"
              dataKey="upper"
              stroke="transparent"
              fill="#0d6efd"
              fillOpacity={0.08}
            />
          )}
          {chartData[0]?.lower != null && (
            <Area
              type="monotone"
              dataKey="lower"
              stroke="transparent"
              fill="#0d6efd"
              fillOpacity={0.08}
            />
          )}
          <Area
            type="monotone"
            dataKey="predicted"
            stroke="#0d6efd"
            strokeWidth={2}
            fill="#0d6efd"
            fillOpacity={0.04}
            dot={false}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
