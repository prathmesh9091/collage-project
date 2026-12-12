import React from "react";
import {
  CategoryScale,
  Chart as ChartJS,
  Filler,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Title,
  Tooltip,
} from "chart.js";
import { Line } from "react-chartjs-2";
import { formatHourLabel } from "../utils/aqiHelpers";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Filler,
  Legend
);

export default function PollutantChart({ series = [], title = "Hourly AQI & PM2.5 Trend" }) {
  if (!series.length) {
    return (
      <div className="card">
        <h3 className="card-title">{title}</h3>
        <p style={{ color: "#64748b", margin: 0 }}>No hourly series available for this range.</p>
      </div>
    );
  }

  const labels = series.map((pt) => formatHourLabel(pt.time));
  const data = {
    labels,
    datasets: [
      {
        label: "US AQI",
        data: series.map((pt) => pt.aqi ?? pt.us_aqi),
        borderColor: "#0A192F",
        backgroundColor: "rgba(10, 25, 47, 0.08)",
        fill: true,
        tension: 0.35,
        pointRadius: 2,
      },
      {
        label: "PM2.5 (µg/m³)",
        data: series.map((pt) => pt.pm25),
        borderColor: "#0D9488",
        backgroundColor: "rgba(13, 148, 136, 0.12)",
        fill: false,
        tension: 0.35,
        pointRadius: 2,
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
      <h3 className="card-title">{title}</h3>
      <div style={{ height: "280px" }}>
        <Line data={data} options={options} />
      </div>
    </div>
  );
}
