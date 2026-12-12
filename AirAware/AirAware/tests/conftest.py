"""Shared test helpers for AirAware automated test suite (unittest & pytest compatible)."""

import os
import sys
import tempfile
from pathlib import Path
from unittest import TestCase

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app  # noqa: E402
from extensions import db  # noqa: E402
from models import User, UserPreference  # noqa: E402
from utils.auth import hash_password  # noqa: E402


SAMPLE_OPEN_METEO_PAYLOAD = {
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata",
    "current": {
        "time": "2026-12-12T10:00",
        "pm10": 145.0,
        "pm2_5": 82.5,
        "carbon_monoxide": 910.0,
        "nitrogen_dioxide": 46.0,
        "sulphur_dioxide": 14.0,
        "ozone": 55.0,
        "us_aqi": 165,
    },
    "hourly": {
        "time": [f"2026-12-11T{h:02d}:00" for h in range(24)]
        + [f"2026-12-12T{h:02d}:00" for h in range(11)],
        "pm10": [120.0 + (i % 10) for i in range(35)],
        "pm2_5": [70.0 + (i % 8) for i in range(35)],
        "carbon_monoxide": [800.0 + i * 2 for i in range(35)],
        "nitrogen_dioxide": [40.0 + (i % 6) for i in range(35)],
        "sulphur_dioxide": [12.0 + (i % 4) for i in range(35)],
        "ozone": [50.0 + (i % 12) for i in range(35)],
        "us_aqi": [155 + (i % 15) for i in range(35)],
    },
}


class AirAwareTestCase(TestCase):
    """Base TestCase with an isolated temporary SQLite DB and Flask test client."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        db_path = Path(self._tmpdir.name) / "test_airaware.db"
        self.artifacts_dir = Path(self._tmpdir.name) / "ml_artifacts"
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)

        self.app = create_app(
            {
                "TESTING": True,
                "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_path.as_posix()}",
                "SQLALCHEMY_ENGINE_OPTIONS": {},
                "JWT_SECRET_KEY": "test-jwt-secret-key",
                "SECRET_KEY": "test-secret-key",
                "ML_ARTIFACTS_DIR": str(self.artifacts_dir),
            }
        )
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()
        self._tmpdir.cleanup()

    def register_user(self, email="user@example.com", password="Password123", full_name="Test User"):
        return self.client.post(
            "/api/auth/register",
            json={
                "full_name": full_name,
                "email": email,
                "password": password,
                "health_sensitivity": "asthma_respiratory",
            },
        )

    def create_admin_and_login(self, email="admin@example.com", password="AdminPass123"):
        with self.app.app_context():
            admin = User(
                full_name="Admin User",
                email=email,
                password_hash=hash_password(password),
                role="admin",
            )
            db.session.add(admin)
            db.session.flush()
            db.session.add(UserPreference(user_id=admin.id))
            db.session.commit()

        resp = self.client.post(
            "/api/auth/login",
            json={"email": email, "password": password},
        )
        return resp.get_json()["token"]
