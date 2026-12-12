import React, { useEffect, useState } from "react";
import { Cpu } from "lucide-react";
import ActualVsPredictedChart from "../components/ActualVsPredictedChart";
import PredictionChart from "../components/PredictionChart";
import { useAqi } from "../context/AqiContext";
import { api } from "../services/api";
import { formatDateTimeLabel, getAqiMeta } from "../utils/aqiHelpers";

export default function PredictionsPage() {
  const { activeLocation } = useAqi();
  const [forecast, setForecast] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");

    Promise.all([
      api.getPredictions(activeLocation.latitude, activeLocation.longitude, activeLocation.city_name),
      api.getModelMetrics(),
    ])
      .then(([predRes, metRes]) => {
        if (!active) return;
        setForecast(predRes);
        setMetrics(metRes);
      })
      .catch((err) => {
        if (!active) return;
        setError(err.message || "Failed to load ML predictions.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [activeLocation.latitude, activeLocation.longitude, activeLocation.city_name]);

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">24-Hour AI AQI Prediction & Model Evaluation</h1>
          <p className="page-subtitle">
            Chronological leak-free ML forecasting for <strong>{activeLocation.city_name}</strong>
          </p>
        </div>
      </div>

      {error && <div className="alert-banner alert-danger">{error}</div>}

      {loading ? (
        <div className="card">Running 24-hour forecast & loading model evaluation metrics...</div>
      ) : !forecast?.model_trained ? (
        <div className="alert-banner alert-info">
          <div>
            <strong>ML Model Not Trained Yet:</strong> {forecast?.message || metrics?.message}
          </div>
        </div>
      ) : (
        <>
          <div className="grid-4" style={{ marginBottom: "1.25rem" }}>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Selected Best Model</div>
              <div style={{ fontSize: "1.2rem", fontWeight: 700, color: "#0A192F", display: "flex", alignItems: "center", gap: "0.4rem", marginTop: "0.25rem" }}>
                <Cpu size={18} color="#0D9488" />
                {metrics?.best_model}
              </div>
            </div>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Test MAE (Lower Better)</div>
              <div style={{ fontSize: "1.4rem", fontWeight: 800, color: "#0D9488", marginTop: "0.2rem" }}>
                {metrics?.best_model_metrics?.mae ?? "—"}
              </div>
            </div>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Test RMSE (Lower Better)</div>
              <div style={{ fontSize: "1.4rem", fontWeight: 800, color: "#0A192F", marginTop: "0.2rem" }}>
                {metrics?.best_model_metrics?.rmse ?? "—"}
              </div>
            </div>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Test R² Score</div>
              <div style={{ fontSize: "1.4rem", fontWeight: 800, color: "#10B981", marginTop: "0.2rem" }}>
                {metrics?.best_model_metrics?.r2 ?? "—"}
              </div>
            </div>
          </div>

          <div style={{ marginBottom: "1.25rem" }}>
            <PredictionChart predictions={forecast.predictions} modelName={forecast.model_name} />
          </div>

          <div className="grid-2" style={{ marginBottom: "1.25rem" }}>
            <ActualVsPredictedChart
              points={metrics?.actual_vs_predicted_test || []}
              city={metrics?.actual_vs_predicted_city}
              modelName={metrics?.best_model}
            />

            <div className="card">
              <h3 className="card-title">Model Benchmark Comparison (Chronological Split)</h3>
              <p style={{ fontSize: "0.82rem", color: "#64748b", marginTop: 0 }}>
                {metrics?.split_strategy} — Train: {metrics?.train_samples} rows, Test: {metrics?.test_samples} rows.
              </p>
              <div className="table-wrapper">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Model</th>
                      <th>MAE</th>
                      <th>RMSE</th>
                      <th>R²</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(metrics?.models || []).map((m) => (
                      <tr key={m.model}>
                        <td>
                          <strong>{m.model}</strong>{" "}
                          {m.model === metrics?.best_model && (
                            <span className="badge" style={{ background: "#ccfbf1", color: "#0f766e" }}>
                              Best
                            </span>
                          )}
                        </td>
                        <td>{m.mae}</td>
                        <td>{m.rmse}</td>
                        <td>{m.r2}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <div className="card">
            <h3 className="card-title">Hourly 24-Hour Forecast Breakdown</h3>
            <div className="table-wrapper">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Horizon</th>
                    <th>Timestamp</th>
                    <th>Predicted AQI</th>
                    <th>Category</th>
                  </tr>
                </thead>
                <tbody>
                  {forecast.predictions.map((row) => {
                    const meta = getAqiMeta(row.predicted_aqi);
                    return (
                      <tr key={row.horizon_hours}>
                        <td>+{row.horizon_hours}h</td>
                        <td>{formatDateTimeLabel(row.predicted_for)}</td>
                        <td>
                          <strong>{row.predicted_aqi}</strong>
                        </td>
                        <td>
                          <span className="badge" style={{ background: meta.bg, color: meta.text }}>
                            {row.category}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
