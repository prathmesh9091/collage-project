import { loadCachedData, saveCachedData } from "./offlineCache";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

export function getStoredToken() {
  return localStorage.getItem("airaware_token");
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem("airaware_token", token);
  } else {
    localStorage.removeItem("airaware_token");
  }
}

async function request(path, options = {}, cacheKey = null) {
  const token = getStoredToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  try {
    const response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(payload.error || `Request failed (${response.status})`);
    }
    if (cacheKey && (!options.method || options.method === "GET")) {
      saveCachedData(cacheKey, payload);
    }
    return payload;
  } catch (err) {
    if (cacheKey && (!options.method || options.method === "GET")) {
      const cached = loadCachedData(cacheKey);
      if (cached?.data) {
        return {
          ...cached.data,
          _offlineCached: true,
          _cachedAt: cached.savedAt,
        };
      }
    }
    throw err;
  }
}

export const api = {
  // Auth & preferences
  register: (body) => request("/auth/register", { method: "POST", body: JSON.stringify(body) }),
  login: (body) => request("/auth/login", { method: "POST", body: JSON.stringify(body) }),
  getMe: () => request("/auth/me"),
  updatePreferences: (body) =>
    request("/auth/preferences", { method: "PUT", body: JSON.stringify(body) }),

  // AQI & Cities
  getCurrentAqi: (lat, lon, city) =>
    request(
      `/aqi/current?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}&city=${encodeURIComponent(city)}`,
      {},
      `current_${city}`
    ),
  getHistoryAqi: (lat, lon, city, days = 7) =>
    request(
      `/aqi/history?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}&city=${encodeURIComponent(city)}&days=${days}`,
      {},
      `history_${city}_${days}`
    ),
  searchCity: (q) => request(`/aqi/search-city?q=${encodeURIComponent(q)}`),
  compareCities: (cities = null) => {
    const query = cities ? `?cities=${encodeURIComponent(JSON.stringify(cities))}` : "";
    return request(`/aqi/compare${query}`, {}, "compare_cities");
  },

  // Predictions & ML metrics
  getPredictions: (lat, lon, city) =>
    request(
      `/predictions?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}&city=${encodeURIComponent(city)}`,
      {},
      `predictions_${city}`
    ),
  getModelMetrics: () => request("/predictions/metrics", {}, "model_metrics"),

  // Advisory
  getAdvisory: (aqi, dominant = "pm25", sensitivity = "") =>
    request(
      `/advisory?aqi=${encodeURIComponent(aqi)}&dominant=${encodeURIComponent(dominant)}&sensitivity=${encodeURIComponent(sensitivity)}`,
      {},
      `advisory_${Math.round(aqi)}_${sensitivity}`
    ),

  // Saved Locations
  getLocations: () => request("/locations"),
  addLocation: (body) => request("/locations", { method: "POST", body: JSON.stringify(body) }),
  setPrimaryLocation: (id) => request(`/locations/${id}/primary`, { method: "PUT" }),
  deleteLocation: (id) => request(`/locations/${id}`, { method: "DELETE" }),

  // Notifications
  getNotifications: () => request("/notifications"),
  markNotificationRead: (id) => request(`/notifications/${id}/read`, { method: "PUT" }),
  markAllNotificationsRead: () => request("/notifications/read-all", { method: "PUT" }),
  deleteNotification: (id) => request(`/notifications/${id}`, { method: "DELETE" }),

  // Admin
  getAdminOverview: () => request("/admin/overview"),
  getAdminUsers: () => request("/admin/users"),
  updateAdminUser: (id, body) =>
    request(`/admin/users/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  retrainMlModels: () => request("/admin/ml/retrain", { method: "POST" }),
};
