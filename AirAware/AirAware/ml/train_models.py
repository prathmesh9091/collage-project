"""Train and evaluate Linear Regression, Random Forest, and XGBoost AQI models.

Uses strict chronological train/test splitting (no random shuffling) and
past-only lag/rolling features to prevent data leakage.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ML_DIR = Path(__file__).resolve().parent
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from features import FEATURE_COLUMNS, build_training_dataframe  # noqa: E402


def chronological_split(df: pd.DataFrame, train_ratio: float = 0.8) -> tuple[pd.DataFrame, pd.DataFrame, pd.Timestamp]:
    """Split each city's time series chronologically without future leakage."""
    train_parts = []
    test_parts = []
    cutoff_timestamps = []

    for _, grp in df.groupby("city_name", sort=False):
        g = grp.sort_values("timestamp").reset_index(drop=True)
        split_idx = int(len(g) * train_ratio)
        if split_idx < 10 or len(g) - split_idx < 5:
            continue
        train_parts.append(g.iloc[:split_idx])
        test_parts.append(g.iloc[split_idx:])
        cutoff_timestamps.append(g.iloc[split_idx]["timestamp"])

    if not train_parts or not test_parts:
        raise ValueError("Dataset is too small for chronological train/test splitting.")

    train_df = pd.concat(train_parts, ignore_index=True)
    test_df = pd.concat(test_parts, ignore_index=True)
    cutoff = min(cutoff_timestamps)
    return train_df, test_df, cutoff


def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = float(r2_score(y_true, y_pred))
    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "r2": round(r2, 4),
    }


def train_and_evaluate(data_path: Path, artifacts_dir: Path, train_ratio: float = 0.8) -> dict:
    if not data_path.exists():
        raise FileNotFoundError(
            f"Historical dataset not found at {data_path}. Run `python ml/collect_data.py` first."
        )

    raw_df = pd.read_csv(data_path, parse_dates=["timestamp"])
    feat_df = build_training_dataframe(raw_df)

    train_df, test_df, cutoff_ts = chronological_split(feat_df, train_ratio=train_ratio)
    X_train = train_df[FEATURE_COLUMNS].values
    y_train = train_df["aqi"].values
    X_test = test_df[FEATURE_COLUMNS].values
    y_test = test_df["aqi"].values

    models = {
        "Linear Regression": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("regressor", LinearRegression()),
            ]
        ),
        "Random Forest": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                (
                    "regressor",
                    RandomForestRegressor(
                        n_estimators=200,
                        max_depth=12,
                        min_samples_leaf=3,
                        random_state=42,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
    }

    try:
        from xgboost import XGBRegressor

        models["XGBoost"] = Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                (
                    "regressor",
                    XGBRegressor(
                        n_estimators=250,
                        max_depth=6,
                        learning_rate=0.05,
                        subsample=0.85,
                        colsample_bytree=0.85,
                        random_state=42,
                        objective="reg:squarederror",
                        n_jobs=-1,
                    ),
                ),
            ]
        )
    except ImportError as exc:
        raise ImportError(
            "xgboost is required for AirAware model training. Install dependencies from ml/requirements.txt."
        ) from exc

    results = []
    fitted_models = {}
    test_predictions = {}

    for name, pipeline in models.items():
        pipeline.fit(X_train, y_train)
        preds = np.clip(pipeline.predict(X_test), 0.0, 500.0)
        metrics = evaluate_predictions(y_test, preds)
        results.append({"model": name, **metrics})
        fitted_models[name] = pipeline
        test_predictions[name] = preds

    # Select best model by lowest RMSE on chronological holdout test set
    best_entry = min(results, key=lambda item: item["rmse"])
    best_name = best_entry["model"]
    best_pipeline = fitted_models[best_name]
    best_preds = test_predictions[best_name]

    # Sample up to 120 chronological test points for Actual vs Predicted visualization
    sample_city = test_df["city_name"].iloc[0]
    city_mask = (test_df["city_name"] == sample_city).values
    city_test_df = test_df[city_mask].tail(120)
    city_preds = best_preds[city_mask][-120:]

    actual_vs_predicted = [
        {
            "timestamp": ts.isoformat(),
            "city_name": sample_city,
            "actual_aqi": round(float(actual), 2),
            "predicted_aqi": round(float(pred), 2),
        }
        for ts, actual, pred in zip(
            city_test_df["timestamp"], city_test_df["aqi"], city_preds
        )
    ]

    artifacts_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipeline, artifacts_dir / "best_model.joblib")
    (artifacts_dir / "feature_columns.json").write_text(
        json.dumps(FEATURE_COLUMNS, indent=2), encoding="utf-8"
    )

    metrics_payload = {
        "model_version": "1.0.0",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "split_strategy": f"Chronological per-city split ({int(train_ratio * 100)}% train / {int((1 - train_ratio) * 100)}% test)",
        "split_cutoff_utc": pd.Timestamp(cutoff_ts).isoformat(),
        "train_samples": int(len(train_df)),
        "test_samples": int(len(test_df)),
        "feature_count": len(FEATURE_COLUMNS),
        "best_model": best_name,
        "best_model_metrics": {
            "mae": best_entry["mae"],
            "rmse": best_entry["rmse"],
            "r2": best_entry["r2"],
        },
        "models": results,
        "actual_vs_predicted_city": sample_city,
        "actual_vs_predicted_test": actual_vs_predicted,
    }
    (artifacts_dir / "model_metrics.json").write_text(
        json.dumps(metrics_payload, indent=2), encoding="utf-8"
    )

    # Save Actual vs Predicted evaluation chart if matplotlib is installed
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plots_dir = artifacts_dir / "plots"
        plots_dir.mkdir(parents=True, exist_ok=True)
        fig, ax = plt.subplots(figsize=(10, 4.5))
        x_vals = range(len(actual_vs_predicted))
        ax.plot(x_vals, [p["actual_aqi"] for p in actual_vs_predicted], label="Actual AQI", color="#0A192F", linewidth=2)
        ax.plot(x_vals, [p["predicted_aqi"] for p in actual_vs_predicted], label=f"Predicted ({best_name})", color="#0D9488", linestyle="--", linewidth=2)
        ax.set_title(f"Chronological Test Evaluation: Actual vs Predicted AQI ({sample_city})")
        ax.set_xlabel("Test Hour Index")
        ax.set_ylabel("US AQI")
        ax.legend()
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(plots_dir / "actual_vs_predicted.png", dpi=150)
        plt.close(fig)
    except ImportError:
        pass

    return metrics_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and compare AirAware AQI forecasting models.")
    parser.add_argument("--data", type=Path, default=ML_DIR / "data" / "air_quality_history.csv")
    parser.add_argument("--artifacts", type=Path, default=ML_DIR / "artifacts")
    parser.add_argument("--train-ratio", type=float, default=0.8)
    args = parser.parse_args()

    report = train_and_evaluate(args.data, args.artifacts, train_ratio=args.train_ratio)
    print(f"Training complete. Train samples: {report['train_samples']}, Test samples: {report['test_samples']}")
    for m in report["models"]:
        print(f"  - {m['model']}: MAE={m['mae']}, RMSE={m['rmse']}, R2={m['r2']}")
    print(f"Selected Best Model: {report['best_model']}")


if __name__ == "__main__":
    main()
