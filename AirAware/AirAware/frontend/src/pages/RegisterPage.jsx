import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Compass } from "lucide-react";
import { useAuth } from "../context/AuthContext";

const SENSITIVITY_OPTIONS = [
  { value: "general", label: "General Adult" },
  { value: "asthma_respiratory", label: "Asthma / Respiratory Condition" },
  { value: "cardiovascular", label: "Cardiovascular Condition" },
  { value: "elderly", label: "Older Adults (65+)" },
  { value: "children", label: "Children & Infants" },
  { value: "outdoor_athlete", label: "Outdoor Athlete / Runner" },
];

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    password: "",
    health_sensitivity: "general",
  });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    if (form.password.length < 8) {
      setError("Password must be at least 8 characters and include a letter and number.");
      return;
    }
    setSubmitting(true);
    try {
      await register(form);
      navigate("/");
    } catch (err) {
      setError(err.message || "Registration failed.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-hero">
        <div style={{ display: "flex", alignItems: "center", gap: "0.85rem", marginBottom: "1.5rem" }}>
          <div className="brand-logo" style={{ width: "48px", height: "48px" }}>
            <Compass size={26} />
          </div>
          <div>
            <h1 style={{ margin: 0, fontSize: "1.9rem" }}>AirAware</h1>
            <div style={{ color: "#99f6e4", fontSize: "0.95rem" }}>
              Personalized Environmental Health Protection
            </div>
          </div>
        </div>
        <h2 style={{ fontSize: "2rem", lineHeight: 1.25, marginBottom: "1rem" }}>
          Create your AirAware profile in under 30 seconds.
        </h2>
        <p style={{ color: "#cbd5e1", maxWidth: "460px" }}>
          Save multiple cities, set custom AQI warning thresholds, and receive actionable guidance
          based on your personal respiratory sensitivity.
        </p>
      </div>

      <div className="auth-form-panel">
        <div className="auth-card">
          <h2 style={{ margin: "0 0 0.35rem", color: "#0A192F" }}>Create Account</h2>
          <p style={{ margin: "0 0 1.4rem", color: "#64748b", fontSize: "0.9rem" }}>
            Register to unlock personalized alerts and location tracking.
          </p>

          {error && <div className="alert-banner alert-danger">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="form-label">Full Name</label>
              <input
                type="text"
                required
                minLength={2}
                className="form-control"
                placeholder="Aarav Sharma"
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Email Address</label>
              <input
                type="email"
                required
                className="form-control"
                placeholder="aarav@example.com"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Password (min 8 chars, letters + numbers)</label>
              <input
                type="password"
                required
                className="form-control"
                placeholder="Create a strong password"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Health Sensitivity Profile</label>
              <select
                className="form-control"
                value={form.health_sensitivity}
                onChange={(e) => setForm({ ...form, health_sensitivity: e.target.value })}
              >
                {SENSITIVITY_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>

            <button
              type="submit"
              className="btn btn-primary"
              style={{ width: "100%", padding: "0.75rem" }}
              disabled={submitting}
            >
              {submitting ? "Creating account..." : "Create Account"}
            </button>
          </form>

          <div style={{ marginTop: "1.25rem", textAlign: "center", fontSize: "0.88rem", color: "#475569" }}>
            Already registered?{" "}
            <Link to="/login" style={{ color: "#0D9488", fontWeight: 600 }}>
              Sign in
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
