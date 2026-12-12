import React from "react";
import { WifiOff } from "lucide-react";

export default function OfflineBanner({ isOffline, isCachedSnapshot }) {
  if (!isOffline && !isCachedSnapshot) return null;

  return (
    <div className="alert-banner alert-warning" role="status">
      <div style={{ display: "flex", alignItems: "center", gap: "0.65rem" }}>
        <WifiOff size={18} />
        <span>
          {isOffline
            ? "Offline mode active: displaying last cached air quality data from local storage."
            : "Live Open-Meteo feed unavailable right now: displaying cached database/local measurements."}
        </span>
      </div>
    </div>
  );
}
