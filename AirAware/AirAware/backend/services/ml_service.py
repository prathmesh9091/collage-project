"""Machine Learning inference and evaluation reporting service."""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

from flask import current_app

from extensions import db
from models import AqiRecord, PredictionHistory, User
from utils.aqi_calc import calculate_overall_aqi, classify_aqi
from utils.open_meteo import OpenMeteoError, fetch_air_quality, parse_current_snapshot

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.features import build_single_step_features  # noqa: E402


def _load_artifacts(artifacts_dir: Path) -> tuple[Optional[Any], Optional[dict[str, Any]]]:
    model_path = artifacts_dir / "best_model.joblib"
    metrics_path = artifacts_dir / "model_metrics.json"
    if not model_path.exists() or not metrics_path.exists():
        return None, None

    import joblib

    model = joblib.load(model_path)
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    return model, metrics


def get_model_metrics() -> dict[str, Any]:
    """Return real evaluated model metrics from ml/artifacts/model_metrics.json."""
    artifacts_dir = Path(current_app.config["ML_ARTIFACTS_DIR"])
    metrics_path = artifacts_dir / "model_metrics.json"
    if not metrics_path.exists():
        return {
            "model_trained": False,
            "message": (
                "ML models have not been trained yet. "
                "Run `python ml/train_models.py` to train and evaluate models."
            ),
            "models": [],
            "actual_vs_predicted_test": [],
        }

    data = json.loads(metrics_path.read_text(encoding="utf-8"))
    data["model_trained"] = True
    return data


def _obtain_recent_24h_series(
    latitude: float,
    longitude: float,
    city_name: str,
) -> tuple[list[dict[str, Any]], str]:
    """Fetch last 24+ hourly observations from Open-Meteo or fallback to DB history."""
    try:
        raw = fetch_air_quality(latitude, longitude, past_days=2, forecast_days=0)
        snapshot = parse_current_snapshot(raw)
        series = []
        for pt in snapshot["hourly"]:
            aqi_val = pt["us_aqi"]
            if aqi_val is None and pt["pm25"] is not None:
                aqi_val = calculate_overall_aqi(pt)["aqi"]
            if aqi_val is not None:
                series.append({**pt, "aqi": float(aqi_val)})
        if len(series) >= 24:
            return series[-48:], "open-meteo"
    except OpenMeteoError:
        pass

    rows = (
        AqiRecord.query.filter_by(city_name=city_name)
        .order_by(AqiRecord.recorded_at.desc())
        .limit(48)
        .all()
    )
    rows.reverse()
    if len(rows) >= 24:
        series = [
            {
                "time": row.recorded_at.isoformat(),
                "aqi": float(row.aqi_value),
                "pm25": row.pm25 or 0.0,
                "pm10": row.pm10 or 0.0,
                "no2": row.no2 or 0.0,
                "o3": row.o3 or 0.0,
                "so2": row.so2 or 0.0,
                "co": row.co or 0.0,
            }
            for row in rows
        ]
        return series, "database-cache"

    raise ValueError(
        "At least 24 hourly AQI observations are required to generate a 24-hour forecast, "
        "and live Open-Meteo data could not be retrieved."
    )


def generate_24h_predictions(
    latitude: float,
    longitude: float,
    city_name: str,
    user: Optional[User] = None,
) -> dict[str, Any]:
    """Generate next 24-hour AQI predictions using the trained best ML model."""
    artifacts_dir = Path(current_app.config["ML_ARTIFACTS_DIR"])
    model, metrics = _load_artifacts(artifacts_dir)
    if model is None or metrics is None:
        return {
            "model_trained": False,
            "city_name": city_name,
            "message": (
                "No trained ML model found. Run `python ml/train_models.py` first "
                "to train and evaluate Linear Regression, Random Forest, and XGBoost."
            ),
            "predictions": [],
        }

    recent_series, data_source = _obtain_recent_24h_series(latitude, longitude, city_name)
    aqi_history = [float(item["aqi"]) for item in recent_series]
    last_time_str = recent_series[-1]["time"]
    try:
        base_time = datetime.fromisoformat(last_time_str.replace("Z", "+00:00"))
        if base_time.tzinfo is not None:
            base_time = base_time.astimezone(timezone.utc).replace(tzinfo=None)
    except ValueError:
        base_time = datetime.now(timezone.utc).replace(tzinfo=None).replace(minute=0, second=0, microsecond=0)

    best_model_name = metrics.get("best_model", "Unknown")
    model_version = metrics.get("model_version", "1.0.0")

    predictions = []
    # Recursive 24-hour horizon rollout: at step h (1..24), pollutant lag-24 comes from recent_series[-25 + h]
    tail_24 = recent_series[-24:]
    for horizon in range(1, 25):
        target_dt = base_time + timedelta(hours=horizon)
        lag24_obs = tail_24[horizon - 1]
        features = build_single_step_features(aqi_history, lag24_obs, target_dt)
        pred_raw = float(model.predict([features])[0])
        pred_aqi = max(0.0, min(500.0, round(pred_raw, 2)))
        cat_meta = classify_aqi(pred_aqi)

        aqi_history.append(pred_aqi)

        row = PredictionHistory(
            user_id=user.id if user else None,
            city_name=city_name,
            latitude=latitude,
            longitude=longitude,
            predicted_for=target_dt,
            horizon_hours=horizon,
            predicted_aqi=pred_aqi,
            predicted_category=cat_meta["category"],
            model_name=best_model_name,
            model_version=model_version,
        )
        db.session.add(row)

        predictions.append(
            {
                "horizon_hours": horizon,
                "predicted_for": target_dt.isoformat(),
                "predicted_aqi": pred_aqi,
                "category": cat_meta["category"],
                "color": cat_meta["color"],
            }
        )

    db.session.commit()

    return {
        "model_trained": True,
        "city_name": city_name,
        "latitude": latitude,
        "longitude": longitude,
        "data_source": data_source,
        "model_name": best_model_name,
        "model_version": model_version,
        "evaluation_metrics": metrics.get("best_model_metrics"),
        "predictions": predictions,
    }
