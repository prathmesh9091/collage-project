"""AQI fetching, persistence, alert generation, analytics, and city comparison services."""

from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from extensions import db
from models import AqiRecord, Notification, SavedLocation, User, UserPreference
from utils.aqi_calc import calculate_overall_aqi, classify_aqi
from utils.open_meteo import OpenMeteoError, fetch_air_quality, parse_current_snapshot

DEFAULT_COMPARISON_CITIES = [
    {"city_name": "New Delhi", "latitude": 28.6139, "longitude": 77.2090},
    {"city_name": "Mumbai", "latitude": 19.0760, "longitude": 72.8777},
    {"city_name": "Bengaluru", "latitude": 12.9716, "longitude": 77.5946},
    {"city_name": "London", "latitude": 51.5074, "longitude": -0.1278},
    {"city_name": "New York", "latitude": 40.7128, "longitude": -74.0060},
    {"city_name": "Tokyo", "latitude": 35.6762, "longitude": 139.6503},
]


def _parse_iso_naive(ts_str: str) -> datetime:
    try:
        dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
        return dt
    except ValueError:
        return datetime.now(timezone.utc).replace(tzinfo=None)


def _persist_aqi_record(
    city_name: str,
    latitude: float,
    longitude: float,
    recorded_at: datetime,
    aqi_result: dict[str, Any],
    pollutants: dict[str, Optional[float]],
    user_id: Optional[int] = None,
    location_id: Optional[int] = None,
    source: str = "open-meteo",
) -> AqiRecord:
    """Insert or return existing hourly AQI record to prevent duplicate rows."""
    hour_bucket = recorded_at.replace(minute=0, second=0, microsecond=0)
    existing = AqiRecord.query.filter(
        AqiRecord.city_name == city_name,
        AqiRecord.recorded_at == hour_bucket,
    ).first()
    if existing:
        return existing

    record = AqiRecord(
        user_id=user_id,
        location_id=location_id,
        city_name=city_name,
        latitude=latitude,
        longitude=longitude,
        recorded_at=hour_bucket,
        aqi_value=aqi_result["aqi"],
        aqi_category=aqi_result["category"],
        pm25=pollutants.get("pm25"),
        pm10=pollutants.get("pm10"),
        co=pollutants.get("co"),
        no2=pollutants.get("no2"),
        so2=pollutants.get("so2"),
        o3=pollutants.get("o3"),
        source=source,
    )
    db.session.add(record)
    db.session.commit()
    return record


def evaluate_and_create_alert(
    user: Optional[User],
    city_name: str,
    aqi_value: int,
    dominant_pollutant: str,
) -> Optional[dict]:
    """Generate an unhealthy-air notification when AQI crosses the user's alert threshold."""
    if not user:
        return None

    prefs = user.preferences
    if not prefs:
        prefs = UserPreference(user_id=user.id)
        db.session.add(prefs)
        db.session.commit()

    if not prefs.push_alerts_enabled:
        return None

    threshold = prefs.aqi_alert_threshold
    if aqi_value < threshold:
        return None

    # Deduplicate alerts within the last 3 hours for the same city
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=3)
    recent = Notification.query.filter(
        Notification.user_id == user.id,
        Notification.city_name == city_name,
        Notification.created_at >= cutoff,
    ).first()
    if recent:
        return recent.to_dict()

    if aqi_value >= 301:
        severity = "critical"
    elif aqi_value >= 201:
        severity = "danger"
    elif aqi_value >= 151:
        severity = "warning"
    else:
        severity = "info"

    category_meta = classify_aqi(aqi_value)
    notif = Notification(
        user_id=user.id,
        city_name=city_name,
        aqi_value=aqi_value,
        threshold_value=threshold,
        severity=severity,
        title=f"Air Quality Alert: {city_name} ({category_meta['category']})",
        message=(
            f"Current AQI in {city_name} reached {aqi_value} "
            f"(your threshold: {threshold}). Dominant pollutant: {dominant_pollutant.upper()}. "
            "Reduce outdoor exposure and follow health advisory guidance."
        ),
    )
    db.session.add(notif)
    db.session.commit()
    return notif.to_dict()


def get_realtime_aqi(
    latitude: float,
    longitude: float,
    city_name: str = "Selected Location",
    user: Optional[User] = None,
) -> dict[str, Any]:
    """Fetch live air quality from Open-Meteo, falling back to latest DB record if offline."""
    try:
        raw = fetch_air_quality(latitude, longitude, past_days=2, forecast_days=2)
        snapshot = parse_current_snapshot(raw)
        pollutants = snapshot["pollutants"]
        aqi_meta = calculate_overall_aqi(pollutants, snapshot["reported_us_aqi"])
        recorded_dt = _parse_iso_naive(snapshot["recorded_at"])

        location_id = None
        if user:
            loc = SavedLocation.query.filter_by(
                user_id=user.id, latitude=round(latitude, 6), longitude=round(longitude, 6)
            ).first()
            location_id = loc.id if loc else None

        _persist_aqi_record(
            city_name=city_name,
            latitude=latitude,
            longitude=longitude,
            recorded_at=recorded_dt,
            aqi_result=aqi_meta,
            pollutants=pollutants,
            user_id=user.id if user else None,
            location_id=location_id,
            source="open-meteo",
        )

        alert = evaluate_and_create_alert(
            user=user,
            city_name=city_name,
            aqi_value=aqi_meta["aqi"],
            dominant_pollutant=aqi_meta["dominant_pollutant"],
        )

        # Keep last 48 past/current hourly points for charts
        hourly_clean = [pt for pt in snapshot["hourly"] if pt["us_aqi"] is not None or pt["pm25"] is not None]
        return {
            "city_name": city_name,
            "latitude": latitude,
            "longitude": longitude,
            "timezone": snapshot["timezone"],
            "recorded_at": snapshot["recorded_at"],
            "aqi": aqi_meta["aqi"],
            "category": aqi_meta["category"],
            "color": aqi_meta["color"],
            "description": aqi_meta["description"],
            "dominant_pollutant": aqi_meta["dominant_pollutant"],
            "sub_indices": aqi_meta["sub_indices"],
            "pollutants": pollutants,
            "hourly": hourly_clean[:48],
            "alert_triggered": alert,
            "is_cached": False,
            "source": "open-meteo",
        }
    except OpenMeteoError as exc:
        cached = (
            AqiRecord.query.filter(
                AqiRecord.city_name == city_name,
            )
            .order_by(AqiRecord.recorded_at.desc())
            .first()
        )
        if not cached:
            # Try nearest coordinates in DB
            cached = (
                AqiRecord.query.filter(
                    AqiRecord.latitude.between(latitude - 0.5, latitude + 0.5),
                    AqiRecord.longitude.between(longitude - 0.5, longitude + 0.5),
                )
                .order_by(AqiRecord.recorded_at.desc())
                .first()
            )
        if not cached:
            raise exc

        pollutants = {
            "pm25": cached.pm25,
            "pm10": cached.pm10,
            "co": cached.co,
            "no2": cached.no2,
            "so2": cached.so2,
            "o3": cached.o3,
        }
        aqi_meta = calculate_overall_aqi(pollutants, cached.aqi_value)
        return {
            "city_name": cached.city_name,
            "latitude": float(cached.latitude),
            "longitude": float(cached.longitude),
            "timezone": "UTC",
            "recorded_at": cached.recorded_at.isoformat(),
            "aqi": aqi_meta["aqi"],
            "category": aqi_meta["category"],
            "color": aqi_meta["color"],
            "description": aqi_meta["description"],
            "dominant_pollutant": aqi_meta["dominant_pollutant"],
            "sub_indices": aqi_meta["sub_indices"],
            "pollutants": pollutants,
            "hourly": [],
            "alert_triggered": None,
            "is_cached": True,
            "source": "database-cache",
            "warning": f"Live Open-Meteo API unavailable ({exc}). Showing last cached reading.",
        }


def get_historical_analytics(
    latitude: float,
    longitude: float,
    city_name: str = "Selected Location",
    days: int = 7,
) -> dict[str, Any]:
    """Fetch multi-day hourly history and summary statistics."""
    days = max(1, min(int(days), 30))
    series = []
    source = "open-meteo"
    try:
        raw = fetch_air_quality(latitude, longitude, past_days=days, forecast_days=1)
        snapshot = parse_current_snapshot(raw)
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:00")
        for pt in snapshot["hourly"]:
            if pt["time"] <= now_iso or len(series) < days * 24:
                aqi_val = pt["us_aqi"]
                if aqi_val is None and pt["pm25"] is not None:
                    aqi_val = calculate_overall_aqi(pt)["aqi"]
                if aqi_val is not None:
                    series.append({**pt, "aqi": round(aqi_val)})
    except OpenMeteoError:
        source = "database-cache"
        cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=days)
        rows = (
            AqiRecord.query.filter(
                AqiRecord.city_name == city_name,
                AqiRecord.recorded_at >= cutoff,
            )
            .order_by(AqiRecord.recorded_at.asc())
            .all()
        )
        for row in rows:
            series.append(
                {
                    "time": row.recorded_at.isoformat(),
                    "aqi": row.aqi_value,
                    "pm25": row.pm25,
                    "pm10": row.pm10,
                    "co": row.co,
                    "no2": row.no2,
                    "so2": row.so2,
                    "o3": row.o3,
                }
            )

    aqi_values = [item["aqi"] for item in series if item.get("aqi") is not None]
    pm25_values = [item["pm25"] for item in series if item.get("pm25") is not None]

    summary = {
        "count": len(series),
        "avg_aqi": round(sum(aqi_values) / len(aqi_values), 1) if aqi_values else None,
        "min_aqi": min(aqi_values) if aqi_values else None,
        "max_aqi": max(aqi_values) if aqi_values else None,
        "avg_pm25": round(sum(pm25_values) / len(pm25_values), 1) if pm25_values else None,
    }

    return {
        "city_name": city_name,
        "days": days,
        "source": source,
        "summary": summary,
        "series": series,
    }


def compare_cities(cities: Optional[list[dict[str, Any]]] = None) -> list[dict[str, Any]]:
    """Fetch current AQI and key pollutants across multiple cities for comparison."""
    targets = cities or DEFAULT_COMPARISON_CITIES
    results = []
    for target in targets:
        city_name = target["city_name"]
        lat = float(target["latitude"])
        lon = float(target["longitude"])
        try:
            snap = get_realtime_aqi(lat, lon, city_name=city_name)
            results.append(
                {
                    "city_name": city_name,
                    "latitude": lat,
                    "longitude": lon,
                    "aqi": snap["aqi"],
                    "category": snap["category"],
                    "color": snap["color"],
                    "dominant_pollutant": snap["dominant_pollutant"],
                    "pm25": snap["pollutants"].get("pm25"),
                    "pm10": snap["pollutants"].get("pm10"),
                    "no2": snap["pollutants"].get("no2"),
                    "o3": snap["pollutants"].get("o3"),
                    "source": snap["source"],
                    "is_cached": snap["is_cached"],
                }
            )
        except OpenMeteoError as exc:
            results.append(
                {
                    "city_name": city_name,
                    "latitude": lat,
                    "longitude": lon,
                    "aqi": None,
                    "category": "Unavailable",
                    "color": "#64748B",
                    "error": str(exc),
                }
            )
    return results
