"""CLI script to run a 24-hour recursive AQI forecast from saved artifacts."""

from __future__ import annotations

import argparse
from datetime import timedelta
import json
from pathlib import Path
import sys

import joblib
import pandas as pd

ML_DIR = Path(__file__).resolve().parent
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from features import build_single_step_features  # noqa: E402


def forecast_next_24h(city_name: str, data_path: Path, artifacts_dir: Path) -> list[dict]:
    model_path = artifacts_dir / "best_model.joblib"
    metrics_path = artifacts_dir / "model_metrics.json"
    if not model_path.exists() or not metrics_path.exists():
        raise FileNotFoundError("Model artifacts missing. Run `python ml/train_models.py` first.")

    model = joblib.load(model_path)
    df = pd.read_csv(data_path, parse_dates=["timestamp"])
    city_df = df[df["city_name"] == city_name].sort_values("timestamp").tail(24)
    if len(city_df) < 24:
        raise ValueError(f"Need at least 24 hourly rows for {city_name}.")

    aqi_history = city_df["aqi"].astype(float).tolist()
    base_time = city_df["timestamp"].iloc[-1].to_pydatetime()
    tail_rows = city_df.to_dict(orient="records")

    forecasts = []
    for horizon in range(1, 25):
        target_dt = base_time + timedelta(hours=horizon)
        feats = build_single_step_features(aqi_history, tail_rows[horizon - 1], target_dt)
        pred = max(0.0, min(500.0, round(float(model.predict([feats])[0]), 2)))
        aqi_history.append(pred)
        forecasts.append(
            {
                "horizon_hours": horizon,
                "predicted_for": target_dt.isoformat(),
                "predicted_aqi": pred,
            }
        )
    return forecasts


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 24h AQI forecast via CLI.")
    parser.add_argument("--city", default="New Delhi")
    parser.add_argument("--data", type=Path, default=ML_DIR / "data" / "air_quality_history.csv")
    parser.add_argument("--artifacts", type=Path, default=ML_DIR / "artifacts")
    args = parser.parse_args()

    results = forecast_next_24h(args.city, args.data, args.artifacts)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
