import React from "react";
import { Line } from "react-chartjs-2";
import { formatDateTimeLabel } from "../utils/aqiHelpers";

export default function ActualVsPredictedChart({ points = [], city = "", modelName = "" }) {
  if (!points.length) {
    return (
      <div className="card">
        <h3 className="card-title">Actual vs Predicted AQI (Test Set)</h3>
        <p style={{ color: "#64748b", margin: 0 }}>
          Train the ML models (`python ml/train_models.py`) to inspect actual vs predicted test evaluation curves.
        </p>
      </div>
    );
  }

  const data = {
    labels: points.map((p) => formatDateTimeLabel(p.timestamp)),
    datasets: [
      {
        label: "Actual AQI",
        data: points.map((p) => p.actual_aqi),
        borderColor: "#0A192F",
        backgroundColor: "rgba(10, 25, 47, 0.08)",
        tension: 0.25,
        pointRadius: 1.5,
      },
      {
        label: `Predicted AQI (${modelName})`,
        data: points.map((p) => p.predicted_aqi),
        borderColor: "#0D9488",
        borderDash: [6, 4],
        tension: 0.25,
        pointRadius: 1.5,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: "index", intersect: false },
    plugins: { legend: { position: "top" } },
    scales: { y: { beginAtZero: true } },
  };

  return (
    <div className="card">
      <h3 className="card-title">
        Actual vs Predicted AQI — Chronological Test Split {city ? `(${city})` : ""}
      </h3>
      <div style={{ height: "290px" }}>
        <Line data={data} options={options} />
      </div>
    </div>
  );
}
