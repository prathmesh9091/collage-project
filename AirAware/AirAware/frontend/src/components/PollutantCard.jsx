import React from "react";
import { getAqiMeta, POLLUTANT_META } from "../utils/aqiHelpers";

export default function PollutantCard({ pollutantKey, value, subIndex }) {
  const meta = POLLUTANT_META[pollutantKey] || {
    label: pollutantKey.toUpperCase(),
    fullName: pollutantKey,
    unit: "µg/m³",
    guideline: 50,
  };
  const aqiMeta = getAqiMeta(subIndex ?? 0);
  const pct = subIndex != null ? Math.min(100, Math.round((subIndex / 250) * 100)) : 0;

  return (
    <div className="card" style={{ padding: "1rem 1.1rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.45rem" }}>
        <div>
          <div style={{ fontWeight: 700, fontSize: "1rem", color: "#0A192F" }}>{meta.label}</div>
          <div style={{ fontSize: "0.75rem", color: "#64748b" }}>{meta.fullName}</div>
        </div>
        {subIndex != null && (
          <span
            className="badge"
            style={{ background: aqiMeta.bg, color: aqiMeta.text, fontSize: "0.74rem" }}
          >
            Sub-AQI {subIndex}
          </span>
        )}
      </div>

      <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "#0F172A", margin: "0.35rem 0" }}>
        {value != null ? Number(value).toFixed(1) : "—"}
        <span style={{ fontSize: "0.78rem", fontWeight: 500, color: "#64748b", marginLeft: "0.3rem" }}>
          {meta.unit}
        </span>
      </div>

      <div style={{ height: "6px", background: "#e2e8f0", borderRadius: "999px", overflow: "hidden", marginTop: "0.4rem" }}>
        <div
          style={{
            width: `${pct}%`,
            height: "100%",
            background: aqiMeta.color,
            borderRadius: "999px",
          }}
        />
      </div>
    </div>
  );
}
