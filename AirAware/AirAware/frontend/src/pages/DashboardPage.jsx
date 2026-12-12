import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AlertTriangle, ArrowRight } from "lucide-react";
import AqiGauge from "../components/AqiGauge";
import HealthAdvisoryCard from "../components/HealthAdvisoryCard";
import PollutantCard from "../components/PollutantCard";
import PollutantChart from "../components/PollutantChart";
import PredictionChart from "../components/PredictionChart";
import { useAqi } from "../context/AqiContext";
import { api } from "../services/api";

export default function DashboardPage() {
  const { activeLocation, currentAqi, advisory, loadingAqi, aqiError } = useAqi();
  const [forecastPreview, setForecastPreview] = useState(null);

  useEffect(() => {
    api
      .getPredictions(activeLocation.latitude, activeLocation.longitude, activeLocation.city_name)
      .then((res) => setForecastPreview(res))
      .catch(() => setForecastPreview(null));
  }, [activeLocation.latitude, activeLocation.longitude, activeLocation.city_name]);

  const pollutantKeys = ["pm25", "pm10", "o3", "no2", "so2", "co"];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Real-Time Air Quality Dashboard</h1>
          <p className="page-subtitle">
            Live pollutant telemetry, AI 24-hour forecast, and personalized health protection for{" "}
            <strong>{activeLocation.city_name}</strong>
          </p>
        </div>
        <Link to="/predictions" className="btn btn-primary">
          <span>Full 24h AI Forecast</span>
          <ArrowRight size={16} />
        </Link>
      </div>

      {aqiError && <div className="alert-banner alert-danger">{aqiError}</div>}

      {currentAqi && currentAqi.aqi >= 151 && (
        <div className="alert-banner alert-danger">
          <div style={{ display: "flex", alignItems: "center", gap: "0.65rem" }}>
            <AlertTriangle size={20} />
            <span>
              <strong>Unhealthy Air Warning:</strong> Current AQI in {currentAqi.city_name} is{" "}
              <strong>{currentAqi.aqi}</strong> ({currentAqi.category}). Limit outdoor exposure.
            </span>
          </div>
          <Link to="/advisory" className="btn btn-outline">
            View Advice
          </Link>
        </div>
      )}

      {loadingAqi && !currentAqi ? (
        <div className="card">Loading real-time air quality data...</div>
      ) : (
        <>
          <div className="grid-dashboard-top">
            <AqiGauge data={currentAqi} />
            <PollutantChart
              series={currentAqi?.hourly || []}
              title={`48-Hour AQI & PM2.5 Trend — ${activeLocation.city_name}`}
            />
          </div>

          <div className="grid-3" style={{ marginBottom: "1.25rem" }}>
            {pollutantKeys.map((key) => (
              <PollutantCard
                key={key}
                pollutantKey={key}
                value={currentAqi?.pollutants?.[key]}
                subIndex={currentAqi?.sub_indices?.[key]}
              />
            ))}
          </div>

          <div style={{ marginBottom: "1.25rem" }}>
            <HealthAdvisoryCard advisory={advisory} />
          </div>

          {forecastPreview?.model_trained ? (
            <PredictionChart
              predictions={forecastPreview.predictions}
              modelName={forecastPreview.model_name}
            />
          ) : (
            <div className="card">
              <h3 className="card-title">24-Hour AI Prediction Preview</h3>
              <p style={{ margin: 0, color: "#64748b" }}>
                {forecastPreview?.message ||
                  "ML models have not been trained yet. Run `python ml/collect_data.py` and `python ml/train_models.py` to activate 24-hour AI forecasts."}
              </p>
            </div>
          )}
        </>
      )}
    </div>
  );
}
