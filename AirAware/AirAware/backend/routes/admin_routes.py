"""Admin dashboard routes: system metrics, user management, and ML status."""

import subprocess
import sys
from pathlib import Path

from flask import Blueprint, g, jsonify, request
from sqlalchemy import func

from extensions import db
from models import AqiRecord, Notification, PredictionHistory, SavedLocation, User
from services.ml_service import get_model_metrics
from utils.auth import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/overview")
@admin_required
def overview():
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    total_locations = SavedLocation.query.count()
    total_aqi_records = AqiRecord.query.count()
    total_predictions = PredictionHistory.query.count()
    total_alerts = Notification.query.count()

    avg_aqi = db.session.query(func.avg(AqiRecord.aqi_value)).scalar()
    recent_alerts = (
        Notification.query.order_by(Notification.created_at.desc()).limit(10).all()
    )
    recent_records = (
        AqiRecord.query.order_by(AqiRecord.recorded_at.desc()).limit(10).all()
    )

    return jsonify(
        {
            "stats": {
                "total_users": total_users,
                "active_users": active_users,
                "total_locations": total_locations,
                "total_aqi_records": total_aqi_records,
                "total_predictions": total_predictions,
                "total_alerts": total_alerts,
                "avg_recorded_aqi": round(float(avg_aqi), 1) if avg_aqi is not None else None,
            },
            "ml_status": get_model_metrics(),
            "recent_alerts": [item.to_dict() for item in recent_alerts],
            "recent_records": [rec.to_dict() for rec in recent_records],
        }
    )


@admin_bp.get("/users")
@admin_required
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify({"users": [u.to_dict() for u in users]})


@admin_bp.patch("/users/<int:user_id>")
@admin_required
def update_user(user_id: int):
    target = db.session.get(User, user_id)
    if not target:
        return jsonify({"error": "User not found."}), 404

    data = request.get_json(silent=True) or {}
    if target.id == g.current_user.id and data.get("is_active") is False:
        return jsonify({"error": "Administrators cannot deactivate their own account."}), 400

    if "is_active" in data:
        target.is_active = bool(data["is_active"])

    if "role" in data:
        role = str(data["role"]).strip()
        if role not in ("user", "admin"):
            return jsonify({"error": "Role must be 'user' or 'admin'."}), 400
        if target.id == g.current_user.id and role != "admin":
            return jsonify({"error": "Cannot remove your own admin role."}), 400
        target.role = role

    db.session.commit()
    return jsonify({"message": "User updated.", "user": target.to_dict()})


@admin_bp.post("/ml/retrain")
@admin_required
def retrain_ml():
    """Trigger ML model training pipeline using existing collected dataset."""
    project_root = Path(__file__).resolve().parents[2]
    train_script = project_root / "ml" / "train_models.py"
    if not train_script.exists():
        return jsonify({"error": "ML training script not found."}), 404

    proc = subprocess.run(
        [sys.executable, str(train_script)],
        cwd=str(project_root),
        capture_output=True,
        text=True,
        timeout=180,
    )
    if proc.returncode != 0:
        return (
            jsonify(
                {
                    "error": "ML training failed.",
                    "stderr": proc.stderr[-1000:],
                }
            ),
            500,
        )

    return jsonify(
        {
            "message": "ML models retrained and evaluated successfully.",
            "ml_status": get_model_metrics(),
            "output": proc.stdout[-1000:],
        }
    )
