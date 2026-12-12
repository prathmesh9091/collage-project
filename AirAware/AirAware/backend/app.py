"""AirAware Flask Application Factory & CLI entry point."""

import os
import sys
from pathlib import Path

from flask import Flask, jsonify, request

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from config import Config  # noqa: E402
from extensions import db  # noqa: E402
from models import User, UserPreference  # noqa: E402
from routes.admin_routes import admin_bp  # noqa: E402
from routes.advisory_routes import advisory_bp  # noqa: E402
from routes.aqi_routes import aqi_bp  # noqa: E402
from routes.auth_routes import auth_bp  # noqa: E402
from routes.location_routes import location_bp  # noqa: E402
from routes.notification_routes import notification_bp  # noqa: E402
from routes.prediction_routes import prediction_bp  # noqa: E402
from utils.auth import hash_password  # noqa: E402


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    # Enable CORS (uses flask-cors when installed, with clean header fallback)
    try:
        from flask_cors import CORS

        CORS(
            app,
            resources={r"/api/*": {"origins": app.config.get("CORS_ORIGINS", ["*"])}},
            supports_credentials=True,
        )
    except ImportError:
        @app.after_request
        def _add_cors_headers(response):
            origin = request.headers.get("Origin")
            allowed = app.config.get("CORS_ORIGINS", ["*"])
            if origin and ("*" in allowed or origin in allowed):
                response.headers["Access-Control-Allow-Origin"] = origin
            elif "*" in allowed:
                response.headers["Access-Control-Allow-Origin"] = "*"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
            return response

    app.register_blueprint(auth_bp)
    app.register_blueprint(aqi_bp)
    app.register_blueprint(location_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(advisory_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(admin_bp)

    @app.get("/api/health")
    def health_check():
        return jsonify({"status": "ok", "service": "AirAware API"})

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({"error": "Requested API endpoint was not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(_err):
        return jsonify({"error": "HTTP method not allowed for this endpoint."}), 405

    @app.errorhandler(500)
    def internal_error(_err):
        db.session.rollback()
        return jsonify({"error": "An unexpected internal server error occurred."}), 500

    @app.cli.command("init-db")
    def init_db_command():
        """Create all database tables via SQLAlchemy."""
        db.create_all()
        print("AirAware database tables initialized.")

    @app.cli.command("seed-admin")
    def seed_admin_command():
        """Create a default admin account for development/testing."""
        email = os.getenv("AIRAWARE_ADMIN_EMAIL", "admin@airaware.local")
        password = os.getenv("AIRAWARE_ADMIN_PASSWORD", "Admin@1234")
        existing = User.query.filter_by(email=email).first()
        if existing:
            print(f"Admin user {email} already exists.")
            return
        admin = User(
            full_name="AirAware Administrator",
            email=email,
            password_hash=hash_password(password),
            role="admin",
        )
        db.session.add(admin)
        db.session.flush()
        db.session.add(UserPreference(user_id=admin.id))
        db.session.commit()
        print(f"Created admin user: {email}")

    return app


app = create_app()

if __name__ == "__main__":
    with app.app_context():
        try:
            db.create_all()
        except Exception as exc:  # pragma: no cover
            print(f"Warning: could not auto-create tables at startup: {exc}")
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
