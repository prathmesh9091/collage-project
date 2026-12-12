import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Compass, Lock, Mail } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(email.trim(), password);
      navigate("/");
    } catch (err) {
      setError(err.message || "Login failed. Please check your credentials.");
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
              AI-Based Real-Time Air Quality & Health Advisory
            </div>
          </div>
        </div>
        <h2 style={{ fontSize: "2.1rem", lineHeight: 1.2, marginBottom: "1rem" }}>
          Breathe smarter with live pollutant intelligence & 24-hour AI forecasts.
        </h2>
        <p style={{ color: "#cbd5e1", maxWidth: "480px", fontSize: "1rem" }}>
          Monitor PM2.5, PM10, O₃, NO₂, SO₂, and CO in real time, receive unhealthy-air alerts,
          and view personalized health guidance tailored to your sensitivity profile.
        </p>
      </div>

      <div className="auth-form-panel">
        <div className="auth-card">
          <h2 style={{ margin: "0 0 0.35rem", color: "#0A192F" }}>Welcome Back</h2>
          <p style={{ margin: "0 0 1.5rem", color: "#64748b", fontSize: "0.9rem" }}>
            Sign in to access saved locations, custom alerts, and personalized health advisories.
          </p>

          {error && <div className="alert-banner alert-danger">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="form-label">Email Address</label>
              <div style={{ position: "relative" }}>
                <Mail size={16} style={{ position: "absolute", left: "12px", top: "13px", color: "#64748b" }} />
                <input
                  type="email"
                  required
                  className="form-control"
                  style={{ paddingLeft: "2.35rem" }}
                  placeholder="student@university.edu"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Password</label>
              <div style={{ position: "relative" }}>
                <Lock size={16} style={{ position: "absolute", left: "12px", top: "13px", color: "#64748b" }} />
                <input
                  type="password"
                  required
                  className="form-control"
                  style={{ paddingLeft: "2.35rem" }}
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
            </div>

            <button
              type="submit"
              className="btn btn-primary"
              style={{ width: "100%", padding: "0.75rem" }}
              disabled={submitting}
            >
              {submitting ? "Signing in..." : "Sign In"}
            </button>
          </form>

          <div style={{ marginTop: "1.25rem", textAlign: "center", fontSize: "0.88rem", color: "#475569" }}>
            Don&apos;t have an account?{" "}
            <Link to="/register" style={{ color: "#0D9488", fontWeight: 600 }}>
              Create one
            </Link>
          </div>
          <div style={{ marginTop: "0.65rem", textAlign: "center", fontSize: "0.84rem" }}>
            <Link to="/" style={{ color: "#64748b" }}>
              Continue to live public dashboard →
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
