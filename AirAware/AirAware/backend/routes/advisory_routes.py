"""Personalized health advisory API routes."""

from flask import Blueprint, g, jsonify, request

from utils.auth import optional_auth
from utils.health_advisory import SENSITIVITY_LABELS, generate_health_advisory

advisory_bp = Blueprint("advisory", __name__, url_prefix="/api/advisory")


@advisory_bp.get("")
@optional_auth
def get_advisory():
    aqi_raw = request.args.get("aqi")
    if aqi_raw is None:
        return jsonify({"error": "Query parameter 'aqi' is required."}), 400
    try:
        aqi_val = float(aqi_raw)
    except (TypeError, ValueError):
        return jsonify({"error": "Parameter 'aqi' must be numeric."}), 400

    if aqi_val < 0 or aqi_val > 1000:
        return jsonify({"error": "Parameter 'aqi' must be between 0 and 1000."}), 400

    dominant = (request.args.get("dominant") or "pm25").strip().lower()
    sensitivity = (request.args.get("sensitivity") or "").strip()
    if not sensitivity and g.current_user and g.current_user.preferences:
        sensitivity = g.current_user.preferences.health_sensitivity
    if not sensitivity:
        sensitivity = "general"

    advisory = generate_health_advisory(
        aqi_value=aqi_val,
        sensitivity=sensitivity,
        dominant_pollutant=dominant,
    )
    advisory["available_sensitivities"] = SENSITIVITY_LABELS
    return jsonify(advisory)
