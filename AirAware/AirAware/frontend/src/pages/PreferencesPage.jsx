import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Save } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function PreferencesPage() {
  const { isAuthenticated, preferences, savePreferences } = useAuth();
  const [form, setForm] = useState({
    aqi_alert_threshold: 150,
    health_sensitivity: "general",
    push_alerts_enabled: true,
    email_alerts_enabled: false,
    default_city: "New Delhi",
  });
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    if (preferences) {
      setForm({
        aqi_alert_threshold: preferences.aqi_alert_threshold,
        health_sensitivity: preferences.health_sensitivity,
        push_alerts_enabled: preferences.push_alerts_enabled,
        email_alerts_enabled: preferences.email_alerts_enabled,
        default_city: preferences.default_city,
      });
    }
  }, [preferences]);

  if (!isAuthenticated) {
    return (
      <div className="card">
        <h2 className="card-title">User Preferences</h2>
        <p style={{ color: "#475569" }}>Sign in to customize alert thresholds and health profiles.</p>
        <Link to="/login" className="btn btn-primary">
          Sign In
        </Link>
      </div>
    );
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setStatus("");
    setError("");
    try {
      await savePreferences(form);
      setStatus("Preferences saved successfully.");
    } catch (err) {
      setError(err.message || "Could not update preferences.");
    }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Preferences & Alert Settings</h1>
          <p className="page-subtitle">Configure your unhealthy-air threshold and health profile</p>
        </div>
      </div>

      {status && <div className="alert-banner alert-info">{status}</div>}
      {error && <div className="alert-banner alert-danger">{error}</div>}

      <div className="card" style={{ maxWidth: "640px" }}>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">
              Unhealthy AQI Alert Threshold ({form.aqi_alert_threshold})
            </label>
            <input
              type="range"
              min="25"
              max="350"
              step="5"
              value={form.aqi_alert_threshold}
              onChange={(e) => setForm({ ...form, aqi_alert_threshold: Number(e.target.value) })}
              style={{ width: "100%" }}
            />
            <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
              Alerts trigger when AQI reaches or exceeds {form.aqi_alert_threshold}.
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Health Sensitivity Profile</label>
            <select
              className="form-control"
              value={form.health_sensitivity}
              onChange={(e) => setForm({ ...form, health_sensitivity: e.target.value })}
            >
              <option value="general">General Adult</option>
              <option value="asthma_respiratory">Asthma / Respiratory Condition</option>
              <option value="cardiovascular">Cardiovascular Condition</option>
              <option value="elderly">Older Adults (65+)</option>
              <option value="children">Children & Infants</option>
              <option value="outdoor_athlete">Outdoor Athlete / Runner</option>
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">Default City Name</label>
            <input
              type="text"
              className="form-control"
              value={form.default_city}
              onChange={(e) => setForm({ ...form, default_city: e.target.value })}
            />
          </div>

          <div className="form-group" style={{ display: "flex", gap: "1.5rem", flexWrap: "wrap" }}>
            <label style={{ display: "flex", alignItems: "center", gap: "0.45rem", fontSize: "0.9rem" }}>
              <input
                type="checkbox"
                checked={form.push_alerts_enabled}
                onChange={(e) => setForm({ ...form, push_alerts_enabled: e.target.checked })}
              />
              Enable In-App & Browser AQI Alerts
            </label>

            <label style={{ display: "flex", alignItems: "center", gap: "0.45rem", fontSize: "0.9rem" }}>
              <input
                type="checkbox"
                checked={form.email_alerts_enabled}
                onChange={(e) => setForm({ ...form, email_alerts_enabled: e.target.checked })}
              />
              Enable Email Alert Digest Flag
            </label>
          </div>

          <button type="submit" className="btn btn-primary">
            <Save size={16} /> Save Preferences
          </button>
        </form>
      </div>
    </div>
  );
}
