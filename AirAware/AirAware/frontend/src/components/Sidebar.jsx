import React from "react";
import { NavLink } from "react-router-dom";
import {
  Activity,
  BarChart3,
  Bell,
  Compass,
  Globe2,
  HeartPulse,
  LayoutDashboard,
  LogOut,
  MapPin,
  Settings,
  ShieldCheck,
  TrendingUp,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useAqi } from "../context/AqiContext";

export default function Sidebar({ mobileOpen, onClose }) {
  const { user, isAdmin, logout } = useAuth();
  const { unreadAlerts } = useAqi();

  const navItems = [
    { to: "/", label: "Live Dashboard", icon: LayoutDashboard },
    { to: "/predictions", label: "24h AI Forecast", icon: TrendingUp },
    { to: "/analytics", label: "Historical Analytics", icon: BarChart3 },
    { to: "/compare", label: "Compare Cities", icon: Globe2 },
    { to: "/advisory", label: "Health Advisory", icon: HeartPulse },
    { to: "/locations", label: "Saved Locations", icon: MapPin },
    { to: "/notifications", label: "Alerts", icon: Bell, badge: unreadAlerts },
    { to: "/preferences", label: "Preferences", icon: Settings },
  ];

  if (isAdmin) {
    navItems.push({ to: "/admin", label: "Admin Console", icon: ShieldCheck });
  }

  return (
    <>
      <div className={`sidebar-backdrop ${mobileOpen ? "open" : ""}`} onClick={onClose} />
      <aside className={`sidebar ${mobileOpen ? "open" : ""}`}>
        <div className="sidebar-brand" style={{ justifyContent: "space-between" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
            <div className="brand-logo">
              <Compass size={20} />
            </div>
            <div>
              <div className="brand-title">AirAware</div>
              <div className="brand-subtitle">AI Air & Health Monitor</div>
            </div>
          </div>
          <button
            type="button"
            className="mobile-menu-btn"
            style={{ color: "#fff", borderColor: "rgba(255,255,255,0.2)" }}
            onClick={onClose}
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>

        <nav className="sidebar-nav">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                onClick={onClose}
                className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
              >
                <Icon size={18} />
                <span style={{ flex: 1 }}>{item.label}</span>
                {item.badge > 0 && (
                  <span
                    className="badge"
                    style={{ background: "#EF4444", color: "#fff", fontSize: "0.72rem" }}
                  >
                    {item.badge}
                  </span>
                )}
              </NavLink>
            );
          })}
        </nav>

        <div className="sidebar-footer">
          {user ? (
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: "0.5rem" }}>
              <div style={{ overflow: "hidden" }}>
                <div style={{ color: "#fff", fontWeight: 600, fontSize: "0.86rem", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                  {user.full_name}
                </div>
                <div style={{ fontSize: "0.74rem", color: "#94a3b8" }}>{user.role.toUpperCase()}</div>
              </div>
              <button
                type="button"
                className="btn btn-outline"
                style={{
                  padding: "0.4rem 0.65rem",
                  background: "rgba(255,255,255,0.08)",
                  borderColor: "rgba(255,255,255,0.16)",
                  color: "#fff",
                }}
                onClick={logout}
                title="Sign out"
              >
                <LogOut size={15} />
              </button>
            </div>
          ) : (
            <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
              <Activity size={16} color="#2DD4BF" />
              <span>Open-Meteo + ML Engine</span>
            </div>
          )}
        </div>
      </aside>
    </>
  );
}
