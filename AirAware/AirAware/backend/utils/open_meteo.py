"""Open-Meteo Air Quality & Geocoding API client."""

from datetime import datetime
from typing import Any, Optional

import requests
from flask import current_app


class OpenMeteoError(Exception):
    """Raised when Open-Meteo API requests fail or return malformed data."""


def search_cities(query: str, count: int = 8) -> list[dict[str, Any]]:
    """Search global cities using the Open-Meteo Geocoding API."""
    url = current_app.config["OPEN_METEO_GEOCODING_URL"]
    try:
        resp = requests.get(
            url,
            params={"name": query, "count": count, "language": "en", "format": "json"},
            timeout=10,
        )
        resp.raise_for_status()
        payload = resp.json()
    except requests.RequestException as exc:
        raise OpenMeteoError(f"City geocoding lookup failed: {exc}") from exc

    results = []
    for item in payload.get("results", []) or []:
        results.append(
            {
                "name": item.get("name"),
                "country": item.get("country", ""),
                "admin1": item.get("admin1", ""),
                "latitude": round(float(item["latitude"]), 6),
                "longitude": round(float(item["longitude"]), 6),
                "timezone": item.get("timezone", "auto"),
            }
        )
    return results


def fetch_air_quality(
    latitude: float,
    longitude: float,
    past_days: int = 2,
    forecast_days: int = 2,
) -> dict[str, Any]:
    """Fetch hourly pollutant concentrations and US AQI from Open-Meteo."""
    url = current_app.config["OPEN_METEO_AIR_QUALITY_URL"]
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone,us_aqi",
        "current": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone,us_aqi",
        "past_days": past_days,
        "forecast_days": forecast_days,
        "timezone": "auto",
    }
    try:
        resp = requests.get(url, params=params, timeout=12)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as exc:
        raise OpenMeteoError(f"Open-Meteo Air Quality request failed: {exc}") from exc

    if "hourly" not in data or "time" not in data["hourly"]:
        raise OpenMeteoError("Open-Meteo response missing hourly air quality data.")

    return data


def parse_current_snapshot(raw: dict[str, Any]) -> dict[str, Any]:
    """Extract current snapshot and aligned hourly series from Open-Meteo payload."""
    current = raw.get("current", {}) or {}
    hourly = raw.get("hourly", {}) or {}
    times = hourly.get("time", []) or []

    def _safe_float(val: Any) -> Optional[float]:
        if val is None:
            return None
        try:
            return round(float(val), 2)
        except (TypeError, ValueError):
            return None

    hourly_series = []
    pm25_list = hourly.get("pm2_5", [])
    pm10_list = hourly.get("pm10", [])
    co_list = hourly.get("carbon_monoxide", [])
    no2_list = hourly.get("nitrogen_dioxide", [])
    so2_list = hourly.get("sulphur_dioxide", [])
    o3_list = hourly.get("ozone", [])
    aqi_list = hourly.get("us_aqi", [])

    for idx, ts in enumerate(times):
        hourly_series.append(
            {
                "time": ts,
                "pm25": _safe_float(pm25_list[idx] if idx < len(pm25_list) else None),
                "pm10": _safe_float(pm10_list[idx] if idx < len(pm10_list) else None),
                "co": _safe_float(co_list[idx] if idx < len(co_list) else None),
                "no2": _safe_float(no2_list[idx] if idx < len(no2_list) else None),
                "so2": _safe_float(so2_list[idx] if idx < len(so2_list) else None),
                "o3": _safe_float(o3_list[idx] if idx < len(o3_list) else None),
                "us_aqi": _safe_float(aqi_list[idx] if idx < len(aqi_list) else None),
            }
        )

    current_time_str = current.get("time") or (times[-1] if times else datetime.utcnow().isoformat())
    pollutants = {
        "pm25": _safe_float(current.get("pm2_5")),
        "pm10": _safe_float(current.get("pm10")),
        "co": _safe_float(current.get("carbon_monoxide")),
        "no2": _safe_float(current.get("nitrogen_dioxide")),
        "so2": _safe_float(current.get("sulphur_dioxide")),
        "o3": _safe_float(current.get("ozone")),
    }

    return {
        "recorded_at": current_time_str,
        "timezone": raw.get("timezone", "UTC"),
        "reported_us_aqi": _safe_float(current.get("us_aqi")),
        "pollutants": pollutants,
        "hourly": hourly_series,
    }
