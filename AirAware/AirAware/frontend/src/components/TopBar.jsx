import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Bell, LocateFixed, Menu, RefreshCw, Search } from "lucide-react";
import { api } from "../services/api";
import { useAqi } from "../context/AqiContext";
import { useAuth } from "../context/AuthContext";
import InstallPwaButton from "./InstallPwaButton";

export default function TopBar({ onMenuClick }) {
  const { isAuthenticated } = useAuth();
  const {
    activeLocation,
    unreadAlerts,
    loadingAqi,
    selectLocation,
    detectBrowserLocation,
    refreshAqi,
  } = useAqi();

  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    const trimmed = query.trim();
    if (trimmed.length < 2) {
      setResults([]);
      return;
    }
    const timer = setTimeout(async () => {
      setSearching(true);
      try {
        const res = await api.searchCity(trimmed);
        setResults(res.results || []);
      } catch {
        setResults([]);
      } finally {
        setSearching(false);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [query]);

  function handleSelectCity(city) {
    const displayName = city.country ? `${city.name}, ${city.country}` : city.name;
    selectLocation(displayName, city.latitude, city.longitude);
    setQuery("");
    setResults([]);
  }

  return (
    <header className="topbar">
      <div className="topbar-left" style={{ flex: 1 }}>
        <button
          type="button"
          className="mobile-menu-btn"
          onClick={onMenuClick}
          aria-label="Open menu"
        >
          <Menu size={20} />
        </button>

        <div className="search-box">
          <Search size={16} className="search-icon" />
          <input
            type="text"
            className="search-input"
            placeholder="Search any city (e.g. Mumbai, London)..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          {(results.length > 0 || searching) && (
            <div className="search-dropdown">
              {searching && (
                <div style={{ padding: "0.65rem 0.9rem", fontSize: "0.84rem", color: "#64748b" }}>
                  Searching cities...
                </div>
              )}
              {results.map((city, idx) => (
                <button
                  key={`${city.name}-${city.latitude}-${idx}`}
                  type="button"
                  className="search-item"
                  onClick={() => handleSelectCity(city)}
                >
                  <span>
                    <strong>{city.name}</strong>
                    {city.admin1 ? `, ${city.admin1}` : ""}
                    {city.country ? ` (${city.country})` : ""}
                  </span>
                  <span style={{ color: "#64748b", fontSize: "0.78rem" }}>
                    {city.latitude.toFixed(2)}, {city.longitude.toFixed(2)}
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="topbar-right">
        <button
          type="button"
          className="btn btn-outline"
          onClick={detectBrowserLocation}
          title={`Detect GPS location (Current: ${activeLocation.city_name})`}
        >
          <LocateFixed size={16} color="#0D9488" />
          <span className="hide-sm">Use GPS</span>
        </button>

        <button
          type="button"
          className="btn btn-outline"
          onClick={refreshAqi}
          disabled={loadingAqi}
          title="Refresh live air quality"
        >
          <RefreshCw size={16} className={loadingAqi ? "spin" : ""} />
        </button>

        <InstallPwaButton />

        {isAuthenticated ? (
          <Link to="/notifications" className="btn btn-outline" style={{ position: "relative" }}>
            <Bell size={16} />
            {unreadAlerts > 0 && (
              <span
                className="badge"
                style={{
                  background: "#EF4444",
                  color: "#fff",
                  padding: "0.1rem 0.42rem",
                  fontSize: "0.7rem",
                }}
              >
                {unreadAlerts}
              </span>
            )}
          </Link>
        ) : (
          <Link to="/login" className="btn btn-primary">
            Sign In
          </Link>
        )}
      </div>
    </header>
  );
}
