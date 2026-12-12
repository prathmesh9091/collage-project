import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { MapPin, Star, Trash2 } from "lucide-react";
import { useAqi } from "../context/AqiContext";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function LocationsPage() {
  const { isAuthenticated } = useAuth();
  const { selectLocation } = useAqi();
  const navigate = useNavigate();

  const [locations, setLocations] = useState([]);
  const [query, setQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadLocations() {
    setLoading(true);
    try {
      const res = await api.getLocations();
      setLocations(res.locations || []);
    } catch (err) {
      setError(err.message || "Failed to load saved locations.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (isAuthenticated) loadLocations();
    else setLoading(false);
  }, [isAuthenticated]);

  async function handleSearch(e) {
    e.preventDefault();
    if (query.trim().length < 2) return;
    setError("");
    try {
      const res = await api.searchCity(query.trim());
      setSearchResults(res.results || []);
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleSaveCity(city) {
    setError("");
    try {
      await api.addLocation({
        city_name: city.name,
        country: city.country,
        latitude: city.latitude,
        longitude: city.longitude,
      });
      setSearchResults([]);
      setQuery("");
      await loadLocations();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleSetPrimary(id) {
    await api.setPrimaryLocation(id);
    await loadLocations();
  }

  async function handleDelete(id) {
    await api.deleteLocation(id);
    await loadLocations();
  }

  if (!isAuthenticated) {
    return (
      <div className="card">
        <h2 className="card-title">Saved Locations</h2>
        <p style={{ color: "#475569" }}>Please sign in to save and manage favorite cities.</p>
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
          <h1 className="page-title">Saved Locations</h1>
          <p className="page-subtitle">Manage your monitored cities and primary default location</p>
        </div>

        <form onSubmit={handleSearch} style={{ display: "flex", gap: "0.5rem" }}>
          <input
            type="text"
            className="form-control"
            style={{ width: "240px" }}
            placeholder="Search city to save..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button type="submit" className="btn btn-primary">
            Search
          </button>
        </form>
      </div>

      {error && <div className="alert-banner alert-danger">{error}</div>}

      {searchResults.length > 0 && (
        <div className="card" style={{ marginBottom: "1.25rem" }}>
          <h3 className="card-title">Search Results</h3>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem" }}>
            {searchResults.map((c, idx) => (
              <button
                key={`${c.name}-${idx}`}
                type="button"
                className="btn btn-outline"
                onClick={() => handleSaveCity(c)}
              >
                + Save {c.name}, {c.country}
              </button>
            ))}
          </div>
        </div>
      )}

      {loading ? (
        <div className="card">Loading saved locations...</div>
      ) : (
        <div className="grid-3">
          {locations.map((loc) => (
            <div key={loc.id} className="card" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between", gap: "0.85rem" }}>
              <div>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: "0.45rem", fontWeight: 700, color: "#0A192F" }}>
                    <MapPin size={17} color="#0D9488" />
                    {loc.city_name}
                  </div>
                  {loc.is_primary && (
                    <span className="badge" style={{ background: "#ccfbf1", color: "#0f766e" }}>
                      Primary
                    </span>
                  )}
                </div>
                <div style={{ fontSize: "0.82rem", color: "#64748b", marginTop: "0.3rem" }}>
                  {loc.country || "Global"} • {loc.latitude.toFixed(4)}, {loc.longitude.toFixed(4)}
                </div>
              </div>

              <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
                <button
                  type="button"
                  className="btn btn-primary"
                  style={{ flex: 1 }}
                  onClick={() => {
                    selectLocation(loc.city_name, loc.latitude, loc.longitude);
                    navigate("/");
                  }}
                >
                  Open Dashboard
                </button>
                {!loc.is_primary && (
                  <button
                    type="button"
                    className="btn btn-outline"
                    onClick={() => handleSetPrimary(loc.id)}
                    title="Set as Primary"
                  >
                    <Star size={15} />
                  </button>
                )}
                <button
                  type="button"
                  className="btn btn-danger"
                  onClick={() => handleDelete(loc.id)}
                  title="Delete location"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
