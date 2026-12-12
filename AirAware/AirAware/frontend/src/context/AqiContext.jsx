import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api } from "../services/api";
import { useAuth } from "./AuthContext";

const AqiContext = createContext(null);

export function AqiProvider({ children }) {
  const { user, preferences } = useAuth();
  const [activeLocation, setActiveLocation] = useState({
    city_name: "New Delhi",
    latitude: 28.6139,
    longitude: 77.209,
  });
  const [currentAqi, setCurrentAqi] = useState(null);
  const [advisory, setAdvisory] = useState(null);
  const [unreadAlerts, setUnreadAlerts] = useState(0);
  const [loadingAqi, setLoadingAqi] = useState(false);
  const [aqiError, setAqiError] = useState("");
  const [isOffline, setIsOffline] = useState(!navigator.onLine);

  useEffect(() => {
    const onOnline = () => setIsOffline(false);
    const onOffline = () => setIsOffline(true);
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    return () => {
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
    };
  }, []);

  useEffect(() => {
    if (preferences?.default_city) {
      setActiveLocation({
        city_name: preferences.default_city,
        latitude: preferences.default_latitude,
        longitude: preferences.default_longitude,
      });
    }
  }, [preferences?.default_city, preferences?.default_latitude, preferences?.default_longitude]);

  const refreshUnreadCount = useCallback(async () => {
    if (!user) {
      setUnreadAlerts(0);
      return;
    }
    try {
      const res = await api.getNotifications();
      setUnreadAlerts(res.unread_count || 0);
    } catch {
      // Ignore transient errors
    }
  }, [user]);

  const loadLocationAqi = useCallback(
    async (loc = activeLocation) => {
      setLoadingAqi(true);
      setAqiError("");
      try {
        const snap = await api.getCurrentAqi(loc.latitude, loc.longitude, loc.city_name);
        setCurrentAqi(snap);

        const adv = await api.getAdvisory(
          snap.aqi,
          snap.dominant_pollutant,
          preferences?.health_sensitivity || "general"
        );
        setAdvisory(adv);

        if (snap.alert_triggered && "Notification" in window && Notification.permission === "granted") {
          new Notification(snap.alert_triggered.title, {
            body: snap.alert_triggered.message,
            icon: "/icons/icon-192.svg",
          });
        }
        await refreshUnreadCount();
      } catch (err) {
        setAqiError(err.message || "Could not load air quality data.");
      } finally {
        setLoadingAqi(false);
      }
    },
    [activeLocation, preferences?.health_sensitivity, refreshUnreadCount]
  );

  useEffect(() => {
    loadLocationAqi(activeLocation);
  }, [activeLocation, loadLocationAqi]);

  function selectLocation(city_name, latitude, longitude) {
    setActiveLocation({ city_name, latitude: Number(latitude), longitude: Number(longitude) });
  }

  function detectBrowserLocation() {
    if (!navigator.geolocation) {
      setAqiError("Browser Geolocation API is not supported by your device.");
      return;
    }
    setLoadingAqi(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const lat = Number(pos.coords.latitude.toFixed(4));
        const lon = Number(pos.coords.longitude.toFixed(4));
        selectLocation(`My Location (${lat}, ${lon})`, lat, lon);
      },
      (err) => {
        setLoadingAqi(false);
        setAqiError(`Location access denied or unavailable: ${err.message}`);
      },
      { enableHighAccuracy: true, timeout: 10000 }
    );
  }

  return (
    <AqiContext.Provider
      value={{
        activeLocation,
        currentAqi,
        advisory,
        unreadAlerts,
        loadingAqi,
        aqiError,
        isOffline,
        selectLocation,
        detectBrowserLocation,
        refreshAqi: () => loadLocationAqi(activeLocation),
        refreshUnreadCount,
      }}
    >
      {children}
    </AqiContext.Provider>
  );
}

export function useAqi() {
  return useContext(AqiContext);
}
