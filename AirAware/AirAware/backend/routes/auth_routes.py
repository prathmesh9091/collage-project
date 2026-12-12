"""Authentication and user preferences API routes."""

from flask import Blueprint, g, jsonify, request

from extensions import db
from models import SavedLocation, User, UserPreference
from utils.auth import (
    create_jwt_token,
    hash_password,
    token_required,
    validate_coordinates,
    validate_email,
    validate_password,
    verify_password,
)
from utils.health_advisory import SENSITIVITY_LABELS

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    sensitivity = (data.get("health_sensitivity") or "general").strip()

    if len(full_name) < 2 or len(full_name) > 120:
        return jsonify({"error": "Full name must be between 2 and 120 characters."}), 400
    if not validate_email(email):
        return jsonify({"error": "Please enter a valid email address."}), 400
    pwd_err = validate_password(password)
    if pwd_err:
        return jsonify({"error": pwd_err}), 400
    if sensitivity not in SENSITIVITY_LABELS:
        return jsonify({"error": "Invalid health sensitivity category."}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists."}), 409

    user = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        role="user",
    )
    db.session.add(user)
    db.session.flush()

    prefs = UserPreference(
        user_id=user.id,
        health_sensitivity=sensitivity,
    )
    default_loc = SavedLocation(
        user_id=user.id,
        city_name="New Delhi",
        country="India",
        latitude=28.6139,
        longitude=77.2090,
        is_primary=True,
    )
    db.session.add(prefs)
    db.session.add(default_loc)
    db.session.commit()

    token = create_jwt_token(user)
    return (
        jsonify(
            {
                "message": "Registration successful.",
                "token": token,
                "user": user.to_dict(),
                "preferences": prefs.to_dict(),
            }
        ),
        201,
    )


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not validate_email(email) or not password:
        return jsonify({"error": "Valid email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(password, user.password_hash):
        return jsonify({"error": "Invalid email or password."}), 401
    if not user.is_active:
        return jsonify({"error": "Your account has been deactivated by an administrator."}), 403

    if not user.preferences:
        db.session.add(UserPreference(user_id=user.id))
        db.session.commit()

    token = create_jwt_token(user)
    return jsonify(
        {
            "message": "Login successful.",
            "token": token,
            "user": user.to_dict(),
            "preferences": user.preferences.to_dict(),
        }
    )


@auth_bp.get("/me")
@token_required
def me():
    user = g.current_user
    if not user.preferences:
        db.session.add(UserPreference(user_id=user.id))
        db.session.commit()
    return jsonify({"user": user.to_dict(), "preferences": user.preferences.to_dict()})


@auth_bp.get("/preferences")
@token_required
def get_preferences():
    user = g.current_user
    if not user.preferences:
        db.session.add(UserPreference(user_id=user.id))
        db.session.commit()
    return jsonify({"preferences": user.preferences.to_dict()})


@auth_bp.put("/preferences")
@token_required
def update_preferences():
    user = g.current_user
    prefs = user.preferences
    if not prefs:
        prefs = UserPreference(user_id=user.id)
        db.session.add(prefs)

    data = request.get_json(silent=True) or {}

    if "aqi_alert_threshold" in data:
        try:
            threshold = int(data["aqi_alert_threshold"])
        except (TypeError, ValueError):
            return jsonify({"error": "AQI alert threshold must be an integer."}), 400
        if not (25 <= threshold <= 500):
            return jsonify({"error": "AQI alert threshold must be between 25 and 500."}), 400
        prefs.aqi_alert_threshold = threshold

    if "health_sensitivity" in data:
        sensitivity = str(data["health_sensitivity"]).strip()
        if sensitivity not in SENSITIVITY_LABELS:
            return jsonify({"error": "Unsupported health sensitivity profile."}), 400
        prefs.health_sensitivity = sensitivity

    if "preferred_unit" in data:
        unit = str(data["preferred_unit"]).strip()
        if unit not in ("metric", "imperial"):
            return jsonify({"error": "Preferred unit must be 'metric' or 'imperial'."}), 400
        prefs.preferred_unit = unit

    if "email_alerts_enabled" in data:
        prefs.email_alerts_enabled = bool(data["email_alerts_enabled"])

    if "push_alerts_enabled" in data:
        prefs.push_alerts_enabled = bool(data["push_alerts_enabled"])

    if "default_city" in data:
        city = str(data["default_city"]).strip()
        if not city or len(city) > 120:
            return jsonify({"error": "Default city must be between 1 and 120 characters."}), 400
        prefs.default_city = city

    if "default_latitude" in data and "default_longitude" in data:
        lat, lon, err = validate_coordinates(data["default_latitude"], data["default_longitude"])
        if err:
            return jsonify({"error": err}), 400
        prefs.default_latitude = lat
        prefs.default_longitude = lon

    db.session.commit()
    return jsonify({"message": "Preferences updated.", "preferences": prefs.to_dict()})
