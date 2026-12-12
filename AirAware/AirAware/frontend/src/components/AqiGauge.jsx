import React from "react";
import { MapPin } from "lucide-react";
import { formatDateTimeLabel, getAqiMeta } from "../utils/aqiHelpers";

export default function AqiGauge({ data }) {
  if (!data) return null;
  const aqi = Number(data.aqi ?? 0);
  const meta = getAqiMeta(aqi);
  const pct = Math.min(100, Math.max(4, Math.round((aqi / 350) * 100)));

  return (
    <div className="card card-navy" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "1rem" }}>
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: "0.4rem", color: "#94a3b8", fontSize: "0.86rem" }}>
            <MapPin size={15} color="#2DD4BF" />
            <span>{data.city_name}</span>
          </div>
          <div style={{ fontSize: "0.78rem", color: "#cbd5e1", marginTop: "0.2rem" }}>
            Updated: {formatDateTimeLabel(data.recorded_at)} ({data.source})
          </div>
        </div>
        <span
          className="badge"
          style={{
            background: meta.color,
            color: "#ffffff",
            fontSize: "0.8rem",
            padding: "0.3rem 0.75rem",
          }}
        >
          {meta.category}
        </span>
      </div>

      <div style={{ display: "flex", alignItems: "baseline", gap: "1rem", margin: "1.35rem 0 0.85rem" }}>
        <div style={{ fontSize: "3.75rem", fontWeight: 800, lineHeight: 1, color: meta.color }}>
          {aqi}
        </div>
        <div>
          <div style={{ fontSize: "0.85rem", fontWeight: 600, color: "#e2e8f0" }}>US AQI Index</div>
          <div style={{ fontSize: "0.8rem", color: "#94a3b8" }}>
            Dominant Pollutant: <strong style={{ color: "#2DD4BF" }}>{(data.dominant_pollutant || "pm25").toUpperCase()}</strong>
          </div>
        </div>
      </div>

      <div>
        <div
          style={{
            height: "10px",
            borderRadius: "999px",
            background: "linear-gradient(90deg, #10B981 0%, #F59E0B 25%, #F97316 45%, #EF4444 65%, #8B5CF6 85%, #991B1B 100%)",
            position: "relative",
            marginBottom: "0.65rem",
          }}
        >
          <div
            style={{
              position: "absolute",
              left: `calc(${pct}% - 7px)`,
              top: "-3px",
              width: "16px",
              height: "16px",
              borderRadius: "50%",
              background: "#fff",
              border: `3px solid ${meta.color}`,
              boxShadow: "0 0 0 2px rgba(10,25,47,0.6)",
            }}
          />
        </div>
        <p style={{ margin: 0, fontSize: "0.84rem", color: "#cbd5e1" }}>{data.description}</p>
      </div>
    </div>
  );
}
