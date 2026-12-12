import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { BellRing, CheckCheck, Trash2 } from "lucide-react";
import { useAqi } from "../context/AqiContext";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { formatDateTimeLabel } from "../utils/aqiHelpers";

export default function NotificationsPage() {
  const { isAuthenticated } = useAuth();
  const { refreshUnreadCount } = useAqi();
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [permission, setPermission] = useState(
    "Notification" in window ? Notification.permission : "unsupported"
  );

  async function load() {
    setLoading(true);
    try {
      const res = await api.getNotifications();
      setItems(res.notifications || []);
      await refreshUnreadCount();
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (isAuthenticated) load();
    else setLoading(false);
  }, [isAuthenticated]);

  async function requestBrowserPermission() {
    if (!("Notification" in window)) return;
    const perm = await Notification.requestPermission();
    setPermission(perm);
  }

  async function handleRead(id) {
    await api.markNotificationRead(id);
    await load();
  }

  async function handleReadAll() {
    await api.markAllNotificationsRead();
    await load();
  }

  async function handleDelete(id) {
    await api.deleteNotification(id);
    await load();
  }

  if (!isAuthenticated) {
    return (
      <div className="card">
        <h2 className="card-title">Unhealthy-Air Alerts</h2>
        <p style={{ color: "#475569" }}>Sign in to view automatic unhealthy-air alerts for your cities.</p>
        <Link to="/login" className="btn btn-primary">
          Sign In
        </Link>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Unhealthy-Air Alerts</h1>
          <p className="page-subtitle">Automatic alerts triggered when AQI crosses your threshold</p>
        </div>

        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
          {permission === "default" && (
            <button type="button" className="btn btn-outline" onClick={requestBrowserPermission}>
              <BellRing size={15} /> Enable Browser Alerts
            </button>
          )}
          {items.some((i) => !i.is_read) && (
            <button type="button" className="btn btn-primary" onClick={handleReadAll}>
              <CheckCheck size={15} /> Mark All Read
            </button>
          )}
        </div>
      </div>

      {loading ? (
        <div className="card">Loading notifications...</div>
      ) : items.length === 0 ? (
        <div className="card">
          <p style={{ margin: 0, color: "#64748b" }}>
            No unhealthy-air alerts recorded yet. Alerts trigger automatically whenever a monitored city exceeds your AQI threshold.
          </p>
        </div>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: "0.85rem" }}>
          {items.map((n) => (
            <div
              key={n.id}
              className="card"
              style={{
                borderLeft: `4px solid ${n.severity === "critical" || n.severity === "danger" ? "#EF4444" : "#F59E0B"}`,
                opacity: n.is_read ? 0.78 : 1,
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "1rem" }}>
                <div>
                  <div style={{ fontWeight: 700, color: "#0A192F" }}>{n.title}</div>
                  <div style={{ fontSize: "0.88rem", color: "#475569", margin: "0.35rem 0" }}>
                    {n.message}
                  </div>
                  <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
                    {formatDateTimeLabel(n.created_at)} • AQI: {n.aqi_value} (Threshold: {n.threshold_value})
                  </div>
                </div>

                <div style={{ display: "flex", gap: "0.4rem" }}>
                  {!n.is_read && (
                    <button type="button" className="btn btn-outline" onClick={() => handleRead(n.id)}>
                      Mark Read
                    </button>
                  )}
                  <button type="button" className="btn btn-danger" onClick={() => handleDelete(n.id)}>
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
