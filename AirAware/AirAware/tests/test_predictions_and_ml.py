"""Tests for ML leak-free feature engineering, honest untrained behavior, and prediction API."""

from datetime import datetime, timedelta
import sys
from pathlib import Path

from tests.conftest import AirAwareTestCase

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.features import FEATURE_COLUMNS, build_single_step_features  # noqa: E402


class TestPredictionsAndMl(AirAwareTestCase):
    def test_untrained_model_does_not_return_fake_metrics(self):
        metrics_resp = self.client.get("/api/predictions/metrics")
        self.assertEqual(metrics_resp.status_code, 200)
        data = metrics_resp.get_json()
        self.assertFalse(data["model_trained"])
        self.assertEqual(data["models"], [])

        pred_resp = self.client.get("/api/predictions?lat=28.6139&lon=77.209&city=New%20Delhi")
        self.assertEqual(pred_resp.status_code, 200)
        self.assertFalse(pred_resp.get_json()["model_trained"])

    def test_single_step_feature_vector_shape(self):
        history = [100.0 + i for i in range(24)]
        lag24 = {"pm25": 42.0, "pm10": 80.0, "no2": 30.0, "o3": 50.0, "so2": 10.0, "co": 500.0}
        vec = build_single_step_features(history, lag24, datetime(2026, 12, 12, 14, 0))
        self.assertEqual(len(vec), len(FEATURE_COLUMNS))

        with self.assertRaises(ValueError):
            build_single_step_features(history[:10], lag24, datetime(2026, 12, 12, 14, 0))
