"""SQLAlchemy ORM models mapping to the AirAware MySQL schema."""

from datetime import datetime, timezone
from extensions import db


def utc_now_naive() -> datetime:
    """Return current UTC timestamp as naive datetime for MySQL DATETIME compatibility."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user", index=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now_naive)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=utc_now_naive, onupdate=utc_now_naive
    )

    preferences = db.relationship(
        "UserPreference",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    saved_locations = db.relationship(
        "SavedLocation",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    notifications = db.relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "is_active": bool(self.is_active),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class UserPreference(db.Model):
    __tablename__ = "user_preferences"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        unique=True,
    )
    aqi_alert_threshold = db.Column(db.Integer, nullable=False, default=150)
    health_sensitivity = db.Column(db.String(40), nullable=False, default="general")
    preferred_unit = db.Column(db.String(20), nullable=False, default="metric")
    email_alerts_enabled = db.Column(db.Boolean, nullable=False, default=False)
    push_alerts_enabled = db.Column(db.Boolean, nullable=False, default=True)
    default_city = db.Column(db.String(120), nullable=False, default="New Delhi")
    default_latitude = db.Column(db.Float, nullable=False, default=28.6139)
    default_longitude = db.Column(db.Float, nullable=False, default=77.2090)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=utc_now_naive, onupdate=utc_now_naive
    )

    user = db.relationship("User", back_populates="preferences")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "aqi_alert_threshold": self.aqi_alert_threshold,
            "health_sensitivity": self.health_sensitivity,
            "preferred_unit": self.preferred_unit,
            "email_alerts_enabled": bool(self.email_alerts_enabled),
            "push_alerts_enabled": bool(self.push_alerts_enabled),
            "default_city": self.default_city,
            "default_latitude": float(self.default_latitude),
            "default_longitude": float(self.default_longitude),
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class SavedLocation(db.Model):
    __tablename__ = "saved_locations"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    city_name = db.Column(db.String(120), nullable=False, index=True)
    country = db.Column(db.String(100), nullable=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    is_primary = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now_naive)

    user = db.relationship("User", back_populates="saved_locations")

    __table_args__ = (
        db.UniqueConstraint("user_id", "latitude", "longitude", name="uq_user_city_coords"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "city_name": self.city_name,
            "country": self.country,
            "latitude": float(self.latitude),
            "longitude": float(self.longitude),
            "is_primary": bool(self.is_primary),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class AqiRecord(db.Model):
    __tablename__ = "aqi_records"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
    )
    location_id = db.Column(
        db.Integer,
        db.ForeignKey("saved_locations.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
    )
    city_name = db.Column(db.String(120), nullable=False, index=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    recorded_at = db.Column(db.DateTime, nullable=False, index=True)
    aqi_value = db.Column(db.Integer, nullable=False)
    aqi_category = db.Column(db.String(64), nullable=False)
    pm25 = db.Column(db.Float, nullable=True)
    pm10 = db.Column(db.Float, nullable=True)
    co = db.Column(db.Float, nullable=True)
    no2 = db.Column(db.Float, nullable=True)
    so2 = db.Column(db.Float, nullable=True)
    o3 = db.Column(db.Float, nullable=True)
    source = db.Column(db.String(50), nullable=False, default="open-meteo")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now_naive)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "city_name": self.city_name,
            "latitude": float(self.latitude),
            "longitude": float(self.longitude),
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
            "aqi": self.aqi_value,
            "category": self.aqi_category,
            "pollutants": {
                "pm25": self.pm25,
                "pm10": self.pm10,
                "co": self.co,
                "no2": self.no2,
                "so2": self.so2,
                "o3": self.o3,
            },
            "source": self.source,
        }


class PredictionHistory(db.Model):
    __tablename__ = "prediction_history"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
    )
    city_name = db.Column(db.String(120), nullable=False, index=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    predicted_for = db.Column(db.DateTime, nullable=False, index=True)
    horizon_hours = db.Column(db.Integer, nullable=False)
    predicted_aqi = db.Column(db.Float, nullable=False)
    predicted_category = db.Column(db.String(64), nullable=False)
    actual_aqi = db.Column(db.Integer, nullable=True)
    model_name = db.Column(db.String(80), nullable=False)
    model_version = db.Column(db.String(40), nullable=False, default="1.0.0")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now_naive, index=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "city_name": self.city_name,
            "latitude": float(self.latitude),
            "longitude": float(self.longitude),
            "predicted_for": self.predicted_for.isoformat() if self.predicted_for else None,
            "horizon_hours": self.horizon_hours,
            "predicted_aqi": round(float(self.predicted_aqi), 2),
            "predicted_category": self.predicted_category,
            "actual_aqi": self.actual_aqi,
            "model_name": self.model_name,
            "model_version": self.model_version,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    city_name = db.Column(db.String(120), nullable=False)
    aqi_value = db.Column(db.Integer, nullable=False)
    threshold_value = db.Column(db.Integer, nullable=False)
    severity = db.Column(db.String(20), nullable=False, default="warning")
    title = db.Column(db.String(180), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now_naive, index=True)

    user = db.relationship("User", back_populates="notifications")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "city_name": self.city_name,
            "aqi_value": self.aqi_value,
            "threshold_value": self.threshold_value,
            "severity": self.severity,
            "title": self.title,
            "message": self.message,
            "is_read": bool(self.is_read),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
