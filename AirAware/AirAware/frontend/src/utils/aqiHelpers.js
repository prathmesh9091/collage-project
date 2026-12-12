export const POLLUTANT_META = {
  pm25: { label: "PM2.5", fullName: "Fine Particulate Matter", unit: "µg/m³", guideline: 15 },
  pm10: { label: "PM10", fullName: "Coarse Particulate Matter", unit: "µg/m³", guideline: 45 },
  o3: { label: "O₃", fullName: "Ground-Level Ozone", unit: "µg/m³", guideline: 100 },
  no2: { label: "NO₂", fullName: "Nitrogen Dioxide", unit: "µg/m³", guideline: 25 },
  so2: { label: "SO₂", fullName: "Sulfur Dioxide", unit: "µg/m³", guideline: 40 },
  co: { label: "CO", fullName: "Carbon Monoxide", unit: "µg/m³", guideline: 4000 },
};

export function getAqiMeta(aqi) {
  const val = Number(aqi ?? 0);
  if (val <= 50) return { category: "Good", color: "#10B981", bg: "#ECFDF5", text: "#065F46" };
  if (val <= 100) return { category: "Moderate", color: "#F59E0B", bg: "#FFFBEB", text: "#92400E" };
  if (val <= 150)
    return { category: "Unhealthy for Sensitive Groups", color: "#F97316", bg: "#FFF7ED", text: "#9A3412" };
  if (val <= 200) return { category: "Unhealthy", color: "#EF4444", bg: "#FEF2F2", text: "#991B1B" };
  if (val <= 300) return { category: "Very Unhealthy", color: "#8B5CF6", bg: "#F5F3FF", text: "#5B21B6" };
  return { category: "Hazardous", color: "#991B1B", bg: "#FEF2F2", text: "#7F1D1D" };
}

export function formatHourLabel(isoString) {
  if (!isoString) return "";
  const dt = new Date(isoString);
  if (Number.isNaN(dt.getTime())) return isoString;
  return dt.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export function formatDateTimeLabel(isoString) {
  if (!isoString) return "";
  const dt = new Date(isoString);
  if (Number.isNaN(dt.getTime())) return isoString;
  return dt.toLocaleString([], {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}
