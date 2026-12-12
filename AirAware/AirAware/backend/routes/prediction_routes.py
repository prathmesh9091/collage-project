"""24-hour ML AQI prediction and model evaluation routes."""

from flask import Blueprint, g, jsonify, request

from models import PredictionHistory
from services.ml_service import generate_24h_predictions, get_model_metrics
from utils.auth import optional_auth, validate_coordinates

prediction_bp = Blueprint("predictions", __name__, url_prefix="/api/predictions")


@prediction_bp.get("")
@optional_auth
def predict_24h():
    user = g.current_user
    lat_raw = request.args.get("lat")
    lon_raw = request.args.get("lon")
    city_name = (request.args.get("city") or "").strip()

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
        result = generate_24h_predictions(
            latitude=lat,
            longitude=lon,
            city_name=city_name or f"Location ({lat}, {lon})",
            user=user,
        )
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 422


@prediction_bp.get("/metrics")
def model_metrics():
    return jsonify(get_model_metrics())


@prediction_bp.get("/history")
@optional_auth
def prediction_history():
    city_name = (request.args.get("city") or "").strip()
    limit_raw = request.args.get("limit", 48)
    try:
        limit = max(1, min(int(limit_raw), 200))
    except (TypeError, ValueError):
        return jsonify({"error": "Parameter 'limit' must be an integer."}), 400

    query = PredictionHistory.query
    if city_name:
        query = query.filter_by(city_name=city_name)
    rows = query.order_by(PredictionHistory.created_at.desc(), PredictionHistory.horizon_hours.asc()).limit(limit).all()
    return jsonify({"history": [row.to_dict() for row in rows]})
