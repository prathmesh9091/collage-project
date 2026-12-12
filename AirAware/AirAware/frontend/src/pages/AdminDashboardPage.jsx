import React, { useEffect, useState } from "react";
import { RefreshCw, ShieldCheck } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { formatDateTimeLabel } from "../utils/aqiHelpers";

export default function AdminDashboardPage() {
  const { isAdmin } = useAuth();
  const [overview, setOverview] = useState(null);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [retraining, setRetraining] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function loadAdminData() {
    setLoading(true);
    setError("");
    try {
      const [ov, us] = await Promise.all([api.getAdminOverview(), api.getAdminUsers()]);
      setOverview(ov);
      setUsers(us.users || []);
    } catch (err) {
      setError(err.message || "Failed to load admin console.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (isAdmin) loadAdminData();
    else setLoading(false);
  }, [isAdmin]);

  async function toggleUserActive(user) {
    setError("");
    try {
      await api.updateAdminUser(user.id, { is_active: !user.is_active });
      await loadAdminData();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleRetrain() {
    setRetraining(true);
    setMessage("");
    setError("");
    try {
      const res = await api.retrainMlModels();
      setMessage(res.message);
      await loadAdminData();
    } catch (err) {
      setError(err.message);
    } finally {
      setRetraining(false);
    }
  }

  if (!isAdmin) {
    return (
      <div className="alert-banner alert-danger">
        Administrator privileges are required to access this page.
      </div>
    );
  }

  const stats = overview?.stats || {};
  const ml = overview?.ml_status || {};

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title" style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
            <ShieldCheck size={24} color="#0D9488" /> Admin System Console
          </h1>
          <p className="page-subtitle">Manage registered users, telemetry volume, and ML model lifecycle</p>
        </div>

        <button
          type="button"
          className="btn btn-navy"
          onClick={handleRetrain}
          disabled={retraining}
        >
          <RefreshCw size={15} />
          <span>{retraining ? "Retraining ML Models..." : "Retrain ML Models"}</span>
        </button>
      </div>

      {message && <div className="alert-banner alert-info">{message}</div>}
      {error && <div className="alert-banner alert-danger">{error}</div>}

      {loading ? (
        <div className="card">Loading admin analytics...</div>
      ) : (
        <>
          <div className="grid-4" style={{ marginBottom: "1.25rem" }}>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Registered Users</div>
              <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "#0A192F" }}>
                {stats.total_users ?? 0}
              </div>
              <div style={{ fontSize: "0.78rem", color: "#0D9488" }}>Active: {stats.active_users ?? 0}</div>
            </div>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Stored AQI Records</div>
              <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "#0A192F" }}>
                {stats.total_aqi_records ?? 0}
              </div>
              <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
                Mean AQI: {stats.avg_recorded_aqi ?? "—"}
              </div>
            </div>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>ML Forecasts Logged</div>
              <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "#0D9488" }}>
                {stats.total_predictions ?? 0}
              </div>
              <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
                Best Model: {ml.model_trained ? ml.best_model : "Not Trained"}
              </div>
            </div>
            <div className="card">
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Alerts Dispatched</div>
              <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "#EF4444" }}>
                {stats.total_alerts ?? 0}
              </div>
              <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
                Saved Locations: {stats.total_locations ?? 0}
              </div>
            </div>
          </div>

          <div className="card" style={{ marginBottom: "1.25rem" }}>
            <h3 className="card-title">User Accounts</h3>
            <div className="table-wrapper">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Status</th>
                    <th>Created</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => (
                    <tr key={u.id}>
                      <td>#{u.id}</td>
                      <td>{u.full_name}</td>
                      <td>{u.email}</td>
                      <td>
                        <span className="badge" style={{ background: "#e2e8f0", color: "#0f172a" }}>
                          {u.role}
                        </span>
                      </td>
                      <td>
                        <span
                          className="badge"
                          style={{
                            background: u.is_active ? "#ECFDF5" : "#FEF2F2",
                            color: u.is_active ? "#065F46" : "#991B1B",
                          }}
                        >
                          {u.is_active ? "Active" : "Suspended"}
                        </span>
                      </td>
                      <td>{formatDateTimeLabel(u.created_at)}</td>
                      <td>
                        <button
                          type="button"
                          className="btn btn-outline"
                          onClick={() => toggleUserActive(u)}
                        >
                          {u.is_active ? "Suspend" : "Activate"}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
