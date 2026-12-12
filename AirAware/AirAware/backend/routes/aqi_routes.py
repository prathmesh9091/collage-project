"""Real-time AQI, historical analytics, city search, and comparison routes."""

import json
from flask import Blueprint, g, jsonify, request

from services.aqi_service import compare_cities, get_historical_analytics, get_realtime_aqi
from utils.auth import optional_auth, validate_coordinates
from utils.open_meteo import OpenMeteoError, search_cities

aqi_bp = Blueprint("aqi", __name__, url_prefix="/api/aqi")


@aqi_bp.get("/current")
@optional_auth
def current_aqi():
    lat_raw = request.args.get("lat")
    lon_raw = request.args.get("lon")
    city_name = (request.args.get("city") or "").strip()

    user = g.current_user
    if (lat_raw is None or lon_raw is None) and user and user.preferences:
        lat_raw = user.preferences.default_latitude
        lon_raw = user.preferences.default_longitude
        if not city_name:
            city_name = user.preferences.default_city
    elif lat_raw is None or lon_raw is None:
        lat_raw = 28.6139
        lon_raw = 77.2090
        if not city_name:
            city_name = "New Delhi"

    lat, lon, err = validate_coordinates(lat_raw, lon_raw)
    if err:
        return jsonify({"error": err}), 400

    try:
        result = get_realtime_aqi(
            latitude=lat,
            longitude=lon,
            city_name=city_name or f"Location ({lat}, {lon})",
            user=user,
        )
        return jsonify(result)
    except OpenMeteoError as exc:
        return jsonify({"error": str(exc)}), 503


@aqi_bp.get("/history")
@optional_auth
def history_aqi():
    lat_raw = request.args.get("lat", 28.6139)
    lon_raw = request.args.get("lon", 77.2090)
    city_name = (request.args.get("city") or "Selected Location").strip()
    days_raw = request.args.get("days", 7)

    lat, lon, err = validate_coordinates(lat_raw, lon_raw)
    if err:
        return jsonify({"error": err}), 400

    try:
        days = int(days_raw)
    except (TypeError, ValueError):
        return jsonify({"error": "Query parameter 'days' must be an integer."}), 400

    result = get_historical_analytics(
        latitude=lat,
        longitude=lon,
        city_name=city_name,
        days=days,
    )
    return jsonify(result)


@aqi_bp.get("/search-city")
def search_city():
    query = (request.args.get("q") or "").strip()
    if len(query) < 2:
        return jsonify({"error": "Search query 'q' must be at least 2 characters."}), 400
    try:
        cities = search_cities(query)
        return jsonify({"results": cities})
    except OpenMeteoError as exc:
        return jsonify({"error": str(exc)}), 503


@aqi_bp.get("/compare")
def compare():
    cities_param = request.args.get("cities")
    custom_cities = None
    if cities_param:
        try:
            parsed = json.loads(cities_param)
            if not isinstance(parsed, list) or not parsed:
                return jsonify({"error": "Parameter 'cities' must be a non-empty JSON array."}), 400
            custom_cities = []
            for item in parsed[:10]:
                lat, lon, err = validate_coordinates(item.get("latitude"), item.get("longitude"))
                if err:
                    return jsonify({"error": err}), 400
                custom_cities.append(
                    {
                        "city_name": str(item.get("city_name") or f"({lat}, {lon})")[:120],
                        "latitude": lat,
                        "longitude": lon,
                    }
                )
        except (ValueError, TypeError, AttributeError):
            return jsonify({"error": "Invalid JSON format for 'cities' parameter."}), 400

    results = compare_cities(custom_cities)
    return jsonify({"cities": results})
