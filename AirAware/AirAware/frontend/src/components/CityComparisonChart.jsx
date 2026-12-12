import React from "react";
import { BarElement, CategoryScale, Chart as ChartJS, Legend, LinearScale, Tooltip } from "chart.js";
import { Bar } from "react-chartjs-2";
import { getAqiMeta } from "../utils/aqiHelpers";

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

export default function CityComparisonChart({ cities = [] }) {
  const valid = cities.filter((c) => c.aqi != null);
  if (!valid.length) return null;

  const data = {
    labels: valid.map((c) => c.city_name),
    datasets: [
      {
        label: "Current US AQI",
        data: valid.map((c) => c.aqi),
        backgroundColor: valid.map((c) => getAqiMeta(c.aqi).color),
        borderRadius: 8,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: { legend: { display: false } },
    scales: { y: { beginAtZero: true, title: { display: true, text: "US AQI" } } },
  };

  return (
    <div className="card">
      <h3 className="card-title">City-Wise AQI Comparison</h3>
      <div style={{ height: "300px" }}>
        <Bar data={data} options={options} />
      </div>
    </div>
  );
}
