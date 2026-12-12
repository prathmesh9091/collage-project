"""Exploratory Data Analysis (EDA) for AirAware historical dataset."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def run_eda(data_path: Path, artifacts_dir: Path) -> dict:
    if not data_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {data_path}. Run `python ml/collect_data.py` first."
        )

    df = pd.read_csv(data_path, parse_dates=["timestamp"])
    numeric_cols = ["aqi", "pm25", "pm10", "co", "no2", "so2", "o3"]

    summary_stats = df[numeric_cols].describe().round(3).to_dict()
    missing_counts = df[numeric_cols].isna().sum().to_dict()
    corr_matrix = df[numeric_cols].corr(numeric_only=True).round(4).to_dict()

    city_summary = (
        df.groupby("city_name")["aqi"]
        .agg(["count", "mean", "std", "min", "median", "max"])
        .round(2)
        .reset_index()
        .to_dict(orient="records")
    )

    df["hour"] = df["timestamp"].dt.hour
    hourly_profile = (
        df.groupby("hour")["aqi"]
        .mean()
        .round(2)
        .reset_index()
        .to_dict(orient="records")
    )

    report = {
        "total_rows": int(len(df)),
        "cities": sorted(df["city_name"].unique().tolist()),
        "date_range": {
            "start": df["timestamp"].min().isoformat(),
            "end": df["timestamp"].max().isoformat(),
        },
        "missing_values": {k: int(v) for k, v in missing_counts.items()},
        "summary_statistics": summary_stats,
        "correlation_with_aqi": {k: float(v) for k, v in corr_matrix["aqi"].items()},
        "city_summary": city_summary,
        "hourly_diurnal_profile": hourly_profile,
    }

    artifacts_dir.mkdir(parents=True, exist_ok=True)
    report_path = artifacts_dir / "eda_summary.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    # Save optional visualizations if matplotlib is available
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plots_dir = artifacts_dir / "plots"
        plots_dir.mkdir(parents=True, exist_ok=True)

        # 1. AQI Distribution
        fig, ax = plt.subplots(figsize=(8, 4.5))
        df["aqi"].hist(bins=35, color="#0D9488", edgecolor="#0A192F", ax=ax)
        ax.set_title("AirAware Historical AQI Distribution")
        ax.set_xlabel("US AQI")
        ax.set_ylabel("Frequency (Hours)")
        fig.tight_layout()
        fig.savefig(plots_dir / "aqi_distribution.png", dpi=150)
        plt.close(fig)

        # 2. Correlation Matrix
        corr = df[numeric_cols].corr()
        fig, ax = plt.subplots(figsize=(7, 6))
        cax = ax.imshow(corr.values, cmap="Teal", vmin=-1, vmax=1) if "Teal" in plt.colormaps() else ax.imshow(corr.values, cmap="YlGnBu", vmin=-1, vmax=1)
        ax.set_xticks(range(len(numeric_cols)))
        ax.set_yticks(range(len(numeric_cols)))
        ax.set_xticklabels(numeric_cols, rotation=45, ha="right")
        ax.set_yticklabels(numeric_cols)
        ax.set_title("Pollutant & AQI Correlation Matrix")
        fig.colorbar(cax, ax=ax)
        fig.tight_layout()
        fig.savefig(plots_dir / "correlation_matrix.png", dpi=150)
        plt.close(fig)

        # 3. Hourly Diurnal Profile
        fig, ax = plt.subplots(figsize=(8, 4.5))
        hours = [row["hour"] for row in hourly_profile]
        means = [row["aqi"] for row in hourly_profile]
        ax.plot(hours, means, marker="o", color="#0A192F", linewidth=2)
        ax.set_title("Average AQI by Hour of Day (UTC)")
        ax.set_xlabel("Hour of Day")
        ax.set_ylabel("Mean AQI")
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(plots_dir / "hourly_diurnal_pattern.png", dpi=150)
        plt.close(fig)
    except ImportError:
        pass

    return report


def main() -> None:
    ml_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Run EDA on AirAware historical dataset.")
    parser.add_argument("--data", type=Path, default=ml_dir / "data" / "air_quality_history.csv")
    parser.add_argument("--artifacts", type=Path, default=ml_dir / "artifacts")
    args = parser.parse_args()

    report = run_eda(args.data, args.artifacts)
    print(f"EDA complete: {report['total_rows']} rows across {len(report['cities'])} cities.")
    print(f"Correlations with AQI: {report['correlation_with_aqi']}")


if __name__ == "__main__":
    main()
