import React, { useEffect, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import CityComparisonChart from "../components/CityComparisonChart";
import { api } from "../services/api";
import { getAqiMeta } from "../utils/aqiHelpers";

const DEFAULT_CITIES = [
  { city_name: "New Delhi", latitude: 28.6139, longitude: 77.209 },
  { city_name: "Mumbai", latitude: 19.076, longitude: 72.8777 },
  { city_name: "Bengaluru", latitude: 12.9716, longitude: 77.5946 },
  { city_name: "London", latitude: 51.5074, longitude: -0.1278 },
  { city_name: "New York", latitude: 40.7128, longitude: -74.006 },
  { city_name: "Tokyo", latitude: 35.6762, longitude: 139.6503 },
];

export default function CompareCitiesPage() {
  const [targets, setTargets] = useState(DEFAULT_CITIES);
  const [comparison, setComparison] = useState([]);
  const [query, setQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    setError("");
    api
      .compareCities(targets)
      .then((res) => setComparison(res.cities || []))
      .catch((err) => setError(err.message || "Failed to compare cities."))
      .finally(() => setLoading(false));
  }, [targets]);

  async function handleSearch(e) {
    e.preventDefault();
    if (query.trim().length < 2) return;
    try {
      const res = await api.searchCity(query.trim());
      setSearchResults(res.results || []);
    } catch {
      setSearchResults([]);
    }
  }

  function addCity(city) {
    if (targets.some((t) => t.city_name === city.name)) return;
    setTargets([...targets, { city_name: city.name, latitude: city.latitude, longitude: city.longitude }]);
    setSearchResults([]);
    setQuery("");
  }

  function removeCity(cityName) {
    if (targets.length <= 2) return;
    setTargets(targets.filter((t) => t.city_name !== cityName));
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">City-Wise AQI Comparison</h1>
          <p className="page-subtitle">Compare real-time air quality and key pollutants across global cities</p>
        </div>

        <form onSubmit={handleSearch} style={{ display: "flex", gap: "0.5rem" }}>
          <input
            type="text"
            className="form-control"
            style={{ width: "220px" }}
            placeholder="Add city (e.g. Paris)..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button type="submit" className="btn btn-primary">
            <Plus size={16} /> Find
          </button>
        </form>
      </div>

      {searchResults.length > 0 && (
        <div className="card" style={{ marginBottom: "1rem" }}>
          <div style={{ fontWeight: 600, marginBottom: "0.5rem" }}>Select city to add:</div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem" }}>
            {searchResults.slice(0, 5).map((c, idx) => (
              <button
                key={`${c.name}-${idx}`}
                type="button"
                className="btn btn-outline"
                onClick={() => addCity(c)}
              >
                + {c.name}, {c.country}
              </button>
            ))}
          </div>
        </div>
      )}

      {error && <div className="alert-banner alert-danger">{error}</div>}

      {loading ? (
        <div className="card">Comparing live city AQI readings...</div>
      ) : (
        <>
          <div style={{ marginBottom: "1.25rem" }}>
            <CityComparisonChart cities={comparison} />
          </div>

          <div className="card">
            <h3 className="card-title">Ranked City Comparison</h3>
            <div className="table-wrapper">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>City</th>
                    <th>AQI</th>
                    <th>Category</th>
                    <th>PM2.5</th>
                    <th>PM10</th>
                    <th>NO₂</th>
                    <th>O₃</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {[...comparison]
                    .sort((a, b) => (b.aqi ?? -1) - (a.aqi ?? -1))
                    .map((row) => {
                      const meta = getAqiMeta(row.aqi ?? 0);
                      return (
                        <tr key={row.city_name}>
                          <td>
                            <strong>{row.city_name}</strong>
                          </td>
                          <td>
                            <strong>{row.aqi ?? "—"}</strong>
                          </td>
                          <td>
                            <span className="badge" style={{ background: meta.bg, color: meta.text }}>
                              {row.category}
                            </span>
                          </td>
                          <td>{row.pm25 ?? "—"}</td>
                          <td>{row.pm10 ?? "—"}</td>
                          <td>{row.no2 ?? "—"}</td>
                          <td>{row.o3 ?? "—"}</td>
                          <td>
                            <button
                              type="button"
                              className="btn btn-outline"
                              style={{ padding: "0.3rem 0.55rem" }}
                              onClick={() => removeCity(row.city_name)}
                              disabled={targets.length <= 2}
                              title="Remove city"
                            >
                              <Trash2 size={14} />
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
