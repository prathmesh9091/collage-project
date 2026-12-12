import React from "react";
import { HeartPulse, Home, ShieldAlert, Wind } from "lucide-react";

export default function HealthAdvisoryCard({ advisory }) {
  if (!advisory) return null;

  return (
    <div className="card">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.75rem", marginBottom: "0.85rem" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
          <HeartPulse size={20} color="#0D9488" />
          <h3 className="card-title" style={{ margin: 0 }}>
            Personalized Health Advisory
          </h3>
        </div>
        <span className="badge" style={{ background: "#f0fdfa", color: "#0f766e" }}>
          Profile: {advisory.sensitivity_label}
        </span>
      </div>

      <div
        style={{
          padding: "0.85rem 1rem",
          borderRadius: "10px",
          background: "#f8fafc",
          borderLeft: `4px solid ${advisory.color || "#0D9488"}`,
          marginBottom: "1rem",
        }}
      >
        <div style={{ fontWeight: 700, fontSize: "0.95rem", color: "#0A192F", marginBottom: "0.25rem" }}>
          Risk Level: {advisory.risk_level} ({advisory.category})
        </div>
        <div style={{ fontSize: "0.9rem", color: "#334155" }}>{advisory.personalized_tip}</div>
      </div>

      <div className="grid-3" style={{ gap: "0.85rem" }}>
        <div style={{ background: "#f8fafc", padding: "0.8rem", borderRadius: "8px" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.4rem", fontWeight: 600, fontSize: "0.84rem", marginBottom: "0.3rem" }}>
            <Wind size={15} color="#0D9488" /> Outdoor Activity
          </div>
          <div style={{ fontSize: "0.83rem", color: "#475569" }}>{advisory.outdoor_activity}</div>
        </div>

        <div style={{ background: "#f8fafc", padding: "0.8rem", borderRadius: "8px" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.4rem", fontWeight: 600, fontSize: "0.84rem", marginBottom: "0.3rem" }}>
            <ShieldAlert size={15} color="#0D9488" /> Mask Guidance
          </div>
          <div style={{ fontSize: "0.83rem", color: "#475569" }}>{advisory.mask_guidance}</div>
        </div>

        <div style={{ background: "#f8fafc", padding: "0.8rem", borderRadius: "8px" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.4rem", fontWeight: 600, fontSize: "0.84rem", marginBottom: "0.3rem" }}>
            <Home size={15} color="#0D9488" /> Indoor Air
          </div>
          <div style={{ fontSize: "0.83rem", color: "#475569" }}>{advisory.indoor_guidance}</div>
        </div>
      </div>

      <p style={{ margin: "0.85rem 0 0", fontSize: "0.82rem", color: "#64748b" }}>
        <strong>Dominant Pollutant Note ({(advisory.dominant_pollutant || "").toUpperCase()}):</strong>{" "}
        {advisory.pollutant_note}
      </p>
    </div>
  );
}
