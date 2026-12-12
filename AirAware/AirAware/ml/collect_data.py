"""Collect historical hourly air quality data from Open-Meteo for ML training."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from utils.aqi_calc import calculate_overall_aqi  # noqa: E402

OPEN_METEO_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

TRAINING_CITIES = [
    {"city_name": "New Delhi", "latitude": 28.6139, "longitude": 77.2090},
    {"city_name": "Mumbai", "latitude": 19.0760, "longitude": 72.8777},
    {"city_name": "Bengaluru", "latitude": 12.9716, "longitude": 77.5946},
    {"city_name": "London", "latitude": 51.5074, "longitude": -0.1278},
    {"city_name": "New York", "latitude": 40.7128, "longitude": -74.0060},
    {"city_name": "Tokyo", "latitude": 35.6762, "longitude": 139.6503},
]


def fetch_city_history(city: dict, past_days: int = 90) -> pd.DataFrame:
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone,us_aqi",
        "past_days": past_days,
        "forecast_days": 0,
        "timezone": "UTC",
    }
    resp = requests.get(OPEN_METEO_URL, params=params, timeout=30)
    resp.raise_for_status()
    payload = resp.json()
    hourly = payload.get("hourly", {})
    if "time" not in hourly:
        raise ValueError(f"Missing hourly data for {city['city_name']}")

    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(hourly["time"]),
            "city_name": city["city_name"],
            "latitude": city["latitude"],
            "longitude": city["longitude"],
            "pm25": hourly.get("pm2_5"),
            "pm10": hourly.get("pm10"),
            "co": hourly.get("carbon_monoxide"),
            "no2": hourly.get("nitrogen_dioxide"),
            "so2": hourly.get("sulphur_dioxide"),
            "o3": hourly.get("ozone"),
            "us_aqi": hourly.get("us_aqi"),
        }
    )
    return df


def preprocess_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Sort chronologically, interpolate gaps within each city, and compute valid AQI."""
    df = df.sort_values(["city_name", "timestamp"]).reset_index(drop=True)
    numeric_cols = ["pm25", "pm10", "co", "no2", "so2", "o3", "us_aqi"]

    cleaned_groups = []
    for _, grp in df.groupby("city_name", sort=False):
        g = grp.copy()
        for col in numeric_cols:
            g[col] = pd.to_numeric(g[col], errors="coerce")
        g[numeric_cols] = g[numeric_cols].interpolate(method="linear", limit=6).ffill().bfill()

        # Fill any remaining missing us_aqi via US EPA breakpoints
        computed_aqi = []
        for row in g.itertuples(index=False):
            if pd.notna(row.us_aqi):
                computed_aqi.append(float(row.us_aqi))
            else:
                res = calculate_overall_aqi(
                    {
                        "pm25": row.pm25,
                        "pm10": row.pm10,
                        "co": row.co,
                        "no2": row.no2,
                        "so2": row.so2,
                        "o3": row.o3,
                    }
                )
                computed_aqi.append(float(res["aqi"]))
        g["aqi"] = computed_aqi
        cleaned_groups.append(g)

    out = pd.concat(cleaned_groups, ignore_index=True)
    out = out.dropna(subset=["aqi", "pm25", "pm10"]).reset_index(drop=True)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect historical air quality data from Open-Meteo.")
    parser.add_argument("--past-days", type=int, default=90, help="Number of past days to download (1-92).")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "data" / "air_quality_history.csv",
    )
    args = parser.parse_args()

    frames = []
    for city in TRAINING_CITIES:
        print(f"Fetching {args.past_days} days of hourly air quality for {city['city_name']}...")
        frames.append(fetch_city_history(city, past_days=args.past_days))

    combined = pd.concat(frames, ignore_index=True)
    cleaned = preprocess_dataset(combined)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(args.output, index=False)
    print(f"Saved {len(cleaned)} cleaned hourly rows across {cleaned['city_name'].nunique()} cities to {args.output}")


if __name__ == "__main__":
    main()
