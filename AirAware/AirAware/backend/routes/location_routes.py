"""Saved locations CRUD routes."""

from flask import Blueprint, g, jsonify, request

from extensions import db
from models import SavedLocation
from utils.auth import token_required, validate_coordinates

location_bp = Blueprint("locations", __name__, url_prefix="/api/locations")


@location_bp.get("")
@token_required
def list_locations():
    locations = (
        SavedLocation.query.filter_by(user_id=g.current_user.id)
        .order_by(SavedLocation.is_primary.desc(), SavedLocation.created_at.desc())
        .all()
    )
    return jsonify({"locations": [loc.to_dict() for loc in locations]})


@location_bp.post("")
@token_required
def add_location():
    data = request.get_json(silent=True) or {}
    city_name = (data.get("city_name") or "").strip()
    country = (data.get("country") or "").strip() or None
    is_primary = bool(data.get("is_primary", False))

    if not city_name or len(city_name) > 120:
        return jsonify({"error": "City name must be between 1 and 120 characters."}), 400

    lat, lon, err = validate_coordinates(data.get("latitude"), data.get("longitude"))
    if err:
        return jsonify({"error": err}), 400

    existing = SavedLocation.query.filter_by(
        user_id=g.current_user.id, latitude=lat, longitude=lon
    ).first()
    if existing:
        return jsonify({"error": "This location is already saved."}), 409

    if is_primary:
        SavedLocation.query.filter_by(user_id=g.current_user.id).update({"is_primary": False})

    location = SavedLocation(
        user_id=g.current_user.id,
        city_name=city_name,
        country=country,
        latitude=lat,
        longitude=lon,
        is_primary=is_primary,
    )
    db.session.add(location)
    db.session.commit()
    return jsonify({"message": "Location saved.", "location": location.to_dict()}), 201


@location_bp.put("/<int:location_id>/primary")
@token_required
def set_primary_location(location_id: int):
    location = SavedLocation.query.filter_by(
        id=location_id, user_id=g.current_user.id
    ).first()
    if not location:
        return jsonify({"error": "Saved location not found."}), 404

    SavedLocation.query.filter_by(user_id=g.current_user.id).update({"is_primary": False})
    location.is_primary = True

    if g.current_user.preferences:
        g.current_user.preferences.default_city = location.city_name
        g.current_user.preferences.default_latitude = location.latitude
        g.current_user.preferences.default_longitude = location.longitude

    db.session.commit()
    return jsonify({"message": "Primary location updated.", "location": location.to_dict()})


@location_bp.delete("/<int:location_id>")
@token_required
def delete_location(location_id: int):
    location = SavedLocation.query.filter_by(
        id=location_id, user_id=g.current_user.id
    ).first()
    if not location:
        return jsonify({"error": "Saved location not found."}), 404

    db.session.delete(location)
    db.session.commit()
    return jsonify({"message": "Location removed."})
