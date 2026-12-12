"""User notifications & unhealthy-air alerts API routes."""

from flask import Blueprint, g, jsonify

from extensions import db
from models import Notification
from utils.auth import token_required

notification_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@notification_bp.get("")
@token_required
def list_notifications():
    items = (
        Notification.query.filter_by(user_id=g.current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(50)
        .all()
    )
    unread_count = Notification.query.filter_by(
        user_id=g.current_user.id, is_read=False
    ).count()
    return jsonify(
        {
            "notifications": [item.to_dict() for item in items],
            "unread_count": unread_count,
        }
    )


@notification_bp.put("/<int:notif_id>/read")
@token_required
def mark_read(notif_id: int):
    notif = Notification.query.filter_by(id=notif_id, user_id=g.current_user.id).first()
    if not notif:
        return jsonify({"error": "Notification not found."}), 404
    notif.is_read = True
    db.session.commit()
    return jsonify({"message": "Notification marked as read.", "notification": notif.to_dict()})


@notification_bp.put("/read-all")
@token_required
def mark_all_read():
    Notification.query.filter_by(user_id=g.current_user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"message": "All notifications marked as read."})


@notification_bp.delete("/<int:notif_id>")
@token_required
def delete_notification(notif_id: int):
    notif = Notification.query.filter_by(id=notif_id, user_id=g.current_user.id).first()
    if not notif:
        return jsonify({"error": "Notification not found."}), 404
    db.session.delete(notif)
    db.session.commit()
    return jsonify({"message": "Notification deleted."})
