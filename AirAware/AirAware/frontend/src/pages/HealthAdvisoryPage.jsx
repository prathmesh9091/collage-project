import React, { useEffect, useState } from "react";
import HealthAdvisoryCard from "../components/HealthAdvisoryCard";
import { useAqi } from "../context/AqiContext";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

const PROFILES = [
  { value: "general", label: "General Adult" },
  { value: "asthma_respiratory", label: "Asthma / Respiratory Condition" },
  { value: "cardiovascular", label: "Cardiovascular Condition" },
  { value: "elderly", label: "Older Adults (65+)" },
  { value: "children", label: "Children & Infants" },
  { value: "outdoor_athlete", label: "Outdoor Athlete / Runner" },
];

export default function HealthAdvisoryPage() {
  const { currentAqi } = useAqi();
  const { preferences } = useAuth();
  const [aqiInput, setAqiInput] = useState(120);
  const [sensitivity, setSensitivity] = useState("general");
  const [dominant, setDominant] = useState("pm25");
  const [advisory, setAdvisory] = useState(null);

  useEffect(() => {
    if (currentAqi?.aqi != null) setAqiInput(currentAqi.aqi);
    if (currentAqi?.dominant_pollutant) setDominant(currentAqi.dominant_pollutant);
  }, [currentAqi]);

  useEffect(() => {
    if (preferences?.health_sensitivity) setSensitivity(preferences.health_sensitivity);
  }, [preferences?.health_sensitivity]);

  useEffect(() => {
    api
      .getAdvisory(aqiInput, dominant, sensitivity)
      .then((res) => setAdvisory(res))
      .catch(() => {});
  }, [aqiInput, dominant, sensitivity]);

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Personalized Health Advisory Engine</h1>
          <p className="page-subtitle">
            Tailored respiratory protection, outdoor activity limits, and indoor air guidance
          </p>
        </div>
      </div>

      <div className="card" style={{ marginBottom: "1.25rem" }}>
        <h3 className="card-title">Advisory Simulator & Profile Selector</h3>
        <div className="grid-3">
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Simulated / Current AQI ({aqiInput})</label>
            <input
              type="range"
              min="10"
              max="400"
              value={aqiInput}
              onChange={(e) => setAqiInput(Number(e.target.value))}
              style={{ width: "100%" }}
            />
          </div>

          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Health Sensitivity Group</label>
            <select
              className="form-control"
              value={sensitivity}
              onChange={(e) => setSensitivity(e.target.value)}
            >
              {PROFILES.map((p) => (
                <option key={p.value} value={p.value}>
                  {p.label}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Dominant Pollutant</label>
            <select
              className="form-control"
              value={dominant}
              onChange={(e) => setDominant(e.target.value)}
            >
              <option value="pm25">PM2.5 (Fine Particles)</option>
              <option value="pm10">PM10 (Coarse Dust)</option>
              <option value="o3">O₃ (Ozone)</option>
              <option value="no2">NO₂ (Nitrogen Dioxide)</option>
              <option value="so2">SO₂ (Sulfur Dioxide)</option>
              <option value="co">CO (Carbon Monoxide)</option>
            </select>
          </div>
        </div>
      </div>

      <HealthAdvisoryCard advisory={advisory} />
    </div>
  );
}
