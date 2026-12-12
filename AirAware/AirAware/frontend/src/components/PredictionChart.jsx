import React from "react";
import { Line } from "react-chartjs-2";
import { formatHourLabel, getAqiMeta } from "../utils/aqiHelpers";

export default function PredictionChart({ predictions = [], modelName = "ML Model" }) {
  if (!predictions.length) return null;

  const data = {
    labels: predictions.map((p) => `+${p.horizon_hours}h (${formatHourLabel(p.predicted_for)})`),
    datasets: [
      {
        label: `Predicted AQI (${modelName})`,
        data: predictions.map((p) => p.predicted_aqi),
        borderColor: "#0D9488",
        backgroundColor: "rgba(13, 148, 136, 0.16)",
        fill: true,
        tension: 0.32,
        pointRadius: 4,
        pointBackgroundColor: predictions.map((p) => getAqiMeta(p.predicted_aqi).color),
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: { legend: { position: "top" } },
    scales: {
      y: {
        beginAtZero: true,
        title: { display: true, text: "Predicted US AQI" },
      },
    },
  };

  return (
    <div className="card">
      <h3 className="card-title">Next 24-Hour AI AQI Forecast</h3>
      <div style={{ height: "300px" }}>
        <Line data={data} options={options} />
      </div>
    </div>
  );
}
