"""Shared leak-free feature engineering for AirAware AQI forecasting.

Used identically by both ml/train_models.py and backend/services/ml_service.py
to guarantee zero training-serving skew.
"""

from __future__ import annotations

import math
from datetime import datetime
from typing import TYPE_CHECKING, Any, Mapping

import numpy as np

if TYPE_CHECKING:
    import pandas as pd

FEATURE_COLUMNS = [
    "aqi_lag_1",
    "aqi_lag_2",
    "aqi_lag_3",
    "aqi_lag_6",
    "aqi_lag_12",
    "aqi_lag_24",
    "aqi_roll_mean_6",
    "aqi_roll_std_6",
    "aqi_roll_mean_24",
    "pm25_lag_24",
    "pm10_lag_24",
    "no2_lag_24",
    "o3_lag_24",
    "so2_lag_24",
    "co_lag_24",
    "hour_sin",
    "hour_cos",
    "dow_sin",
    "dow_cos",
    "is_weekend",
]


def build_training_dataframe(df: "pd.DataFrame") -> "pd.DataFrame":
    """Create chronological lag, rolling, and cyclical calendar features without leakage.

    Expects df sorted ascending by timestamp with columns:
    ['timestamp', 'aqi', 'pm25', 'pm10', 'no2', 'o3', 'so2', 'co']
    (optionally grouped by 'city_name' if multiple cities are present).
    """
    import pandas as pd

    work = df.copy()
    work["timestamp"] = pd.to_datetime(work["timestamp"])

    group_col = "city_name" if "city_name" in work.columns else None
    if group_col:
        work = work.sort_values([group_col, "timestamp"]).reset_index(drop=True)
        grouped = work.groupby(group_col, sort=False)
    else:
        work = work.sort_values("timestamp").reset_index(drop=True)
        grouped = [(None, work)]

    frames = []
    for _, grp in grouped:
        g = grp.copy()
        # Past-only AQI lags
        for lag in (1, 2, 3, 6, 12, 24):
            g[f"aqi_lag_{lag}"] = g["aqi"].shift(lag)

        # Rolling stats strictly over shifted past values (t-1 backwards)
        past_aqi = g["aqi"].shift(1)
        g["aqi_roll_mean_6"] = past_aqi.rolling(window=6, min_periods=3).mean()
        g["aqi_roll_std_6"] = past_aqi.rolling(window=6, min_periods=3).std().fillna(0.0)
        g["aqi_roll_mean_24"] = past_aqi.rolling(window=24, min_periods=12).mean()

        # 24-hour lagged pollutants (always observed across a 24h forecast window)
        for col in ("pm25", "pm10", "no2", "o3", "so2", "co"):
            g[f"{col}_lag_24"] = pd.to_numeric(g[col], errors="coerce").shift(24)

        # Cyclical calendar features for target timestamp
        hours = g["timestamp"].dt.hour
        dows = g["timestamp"].dt.dayofweek
        g["hour_sin"] = np.sin(2 * np.pi * hours / 24.0)
        g["hour_cos"] = np.cos(2 * np.pi * hours / 24.0)
        g["dow_sin"] = np.sin(2 * np.pi * dows / 7.0)
        g["dow_cos"] = np.cos(2 * np.pi * dows / 7.0)
        g["is_weekend"] = (dows >= 5).astype(float)

        frames.append(g)

    out = pd.concat(frames, ignore_index=True)
    out = out.dropna(subset=FEATURE_COLUMNS + ["aqi"]).reset_index(drop=True)
    return out


def build_single_step_features(
    aqi_history: list[float],
    lag24_pollutants: Mapping[str, float],
    target_time: datetime,
) -> list[float]:
    """Build one feature vector matching FEATURE_COLUMNS for recursive inference."""
    if len(aqi_history) < 24:
        raise ValueError("At least 24 hours of AQI history are required for forecasting.")

    lag_1 = float(aqi_history[-1])
    lag_2 = float(aqi_history[-2])
    lag_3 = float(aqi_history[-3])
    lag_6 = float(aqi_history[-6])
    lag_12 = float(aqi_history[-12])
    lag_24 = float(aqi_history[-24])

    last_6 = [float(v) for v in aqi_history[-6:]]
    last_24 = [float(v) for v in aqi_history[-24:]]
    roll_mean_6 = float(np.mean(last_6))
    roll_std_6 = float(np.std(last_6, ddof=1)) if len(last_6) > 1 else 0.0
    roll_mean_24 = float(np.mean(last_24))

    hour = target_time.hour
    dow = target_time.weekday()
    hour_sin = math.sin(2.0 * math.pi * hour / 24.0)
    hour_cos = math.cos(2.0 * math.pi * hour / 24.0)
    dow_sin = math.sin(2.0 * math.pi * dow / 7.0)
    dow_cos = math.cos(2.0 * math.pi * dow / 7.0)
    is_weekend = 1.0 if dow >= 5 else 0.0

    return [
        lag_1,
        lag_2,
        lag_3,
        lag_6,
        lag_12,
        lag_24,
        roll_mean_6,
        roll_std_6,
        roll_mean_24,
        float(lag24_pollutants.get("pm25", 0.0) or 0.0),
        float(lag24_pollutants.get("pm10", 0.0) or 0.0),
        float(lag24_pollutants.get("no2", 0.0) or 0.0),
        float(lag24_pollutants.get("o3", 0.0) or 0.0),
        float(lag24_pollutants.get("so2", 0.0) or 0.0),
        float(lag24_pollutants.get("co", 0.0) or 0.0),
        hour_sin,
        hour_cos,
        dow_sin,
        dow_cos,
        is_weekend,
    ]
