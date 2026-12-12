import React, { useEffect, useState } from "react";
import PollutantChart from "../components/PollutantChart";
import { useAqi } from "../context/AqiContext";
import { api } from "../services/api";

export default function AnalyticsPage() {
  const { activeLocation } = useAqi();
  const [days, setDays] = useState(7);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    setError("");
    api
      .getHistoryAqi(activeLocation.latitude, activeLocation.longitude, activeLocation.city_name, days)
      .then((res) => setAnalytics(res))
      .catch((err) => setError(err.message || "Failed to load historical analytics."))
      .finally(() => setLoading(false));
  }, [activeLocation.latitude, activeLocation.longitude, activeLocation.city_name, days]);

  const summary = analytics?.summary || {};

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Historical Pollution Analytics</h1>
          <p className="page-subtitle">
            Multi-day AQI & pollutant distribution for <strong>{activeLocation.city_name}</strong>
          </p>
        </div>

        <div style={{ display: "flex", gap: "0.5rem" }}>
          {[3, 7, 14, 30].map((d) => (
            <button
              key={d}
              type="button"
              className={`btn ${days === d ? "btn-primary" : "btn-outline"}`}
              onClick={() => setDays(d)}
            >
              {d} Days
            </button>
          ))}
        </div>
      </div>

      {error && <div className="alert-banner alert-danger">{error}</div>}

      {loading ? (
        <div className="card">Loading historical analytics...</div>
      ) : (
        <>
          <div className="grid-4" style={{ marginBottom: "1.25rem" }}>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Average AQI</div>
              <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "#0A192F" }}>
                {summary.avg_aqi ?? "—"}
              </div>
            </div>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Peak AQI</div>
              <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "#EF4444" }}>
                {summary.max_aqi ?? "—"}
              </div>
            </div>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Lowest AQI</div>
              <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "#10B981" }}>
                {summary.min_aqi ?? "—"}
              </div>
            </div>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Mean PM2.5 (µg/m³)</div>
              <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "#0D9488" }}>
                {summary.avg_pm25 ?? "—"}
              </div>
            </div>
          </div>

          <PollutantChart
            series={analytics?.series || []}
            title={`${days}-Day Historical AQI & PM2.5 Timeline (${activeLocation.city_name})`}
          />
        </>
      )}
    </div>
  );
}
