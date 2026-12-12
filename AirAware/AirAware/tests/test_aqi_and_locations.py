"""Tests for US EPA AQI computation, live fetch persistence, offline fallback, and saved locations."""

from unittest.mock import patch

from tests.conftest import AirAwareTestCase, SAMPLE_OPEN_METEO_PAYLOAD
from utils.aqi_calc import calculate_overall_aqi
from utils.open_meteo import OpenMeteoError


class TestAqiAndLocations(AirAwareTestCase):
    def test_epa_aqi_calculation(self):
        good = calculate_overall_aqi(
            {"pm25": 6.0, "pm10": 20.0, "o3": 40.0, "no2": 15.0, "so2": 5.0, "co": 200.0}
        )
        self.assertEqual(good["category"], "Good")
        self.assertLessEqual(good["aqi"], 50)

        unhealthy = calculate_overall_aqi(
            {"pm25": 85.0, "pm10": 130.0, "o3": 60.0, "no2": 40.0, "so2": 10.0, "co": 800.0}
        )
        self.assertEqual(unhealthy["category"], "Unhealthy")
        self.assertGreaterEqual(unhealthy["aqi"], 151)
        self.assertEqual(unhealthy["dominant_pollutant"], "pm25")

    @patch("services.aqi_service.fetch_air_quality", return_value=SAMPLE_OPEN_METEO_PAYLOAD)
    def test_current_aqi_triggers_alert_and_falls_back_when_offline(self, mock_fetch):
        token = self.register_user().get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Default threshold is 150; sample payload has AQI 165 -> triggers notification
        resp = self.client.get(
            "/api/aqi/current?lat=28.6139&lon=77.209&city=New%20Delhi",
            headers=headers,
        )
        self.assertEqual(resp.status_code, 200)
        payload = resp.get_json()
        self.assertEqual(payload["aqi"], 165)
        self.assertFalse(payload["is_cached"])
        self.assertIsNotNone(payload["alert_triggered"])

        # Verify notification persisted
        notif_resp = self.client.get("/api/notifications", headers=headers)
        self.assertEqual(notif_resp.status_code, 200)
        self.assertEqual(notif_resp.get_json()["unread_count"], 1)

        # Simulate Open-Meteo outage -> falls back to persisted DB record
        mock_fetch.side_effect = OpenMeteoError("Simulated offline error")
        cached_resp = self.client.get(
            "/api/aqi/current?lat=28.6139&lon=77.209&city=New%20Delhi",
            headers=headers,
        )
        self.assertEqual(cached_resp.status_code, 200)
        cached_data = cached_resp.get_json()
        self.assertTrue(cached_data["is_cached"])
        self.assertEqual(cached_data["source"], "database-cache")

    def test_saved_locations_crud(self):
        token = self.register_user().get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        add_resp = self.client.post(
            "/api/locations",
            headers=headers,
            json={"city_name": "Mumbai", "country": "India", "latitude": 19.076, "longitude": 72.8777},
        )
        self.assertEqual(add_resp.status_code, 201)
        loc_id = add_resp.get_json()["location"]["id"]

        # Duplicate coordinates rejected
        dup = self.client.post(
            "/api/locations",
            headers=headers,
            json={"city_name": "Mumbai", "country": "India", "latitude": 19.076, "longitude": 72.8777},
        )
        self.assertEqual(dup.status_code, 409)

        # Set primary updates user preference default city
        prim = self.client.put(f"/api/locations/{loc_id}/primary", headers=headers)
        self.assertEqual(prim.status_code, 200)
        prefs = self.client.get("/api/auth/preferences", headers=headers).get_json()["preferences"]
        self.assertEqual(prefs["default_city"], "Mumbai")

        # Delete saved location
        del_resp = self.client.delete(f"/api/locations/{loc_id}", headers=headers)
        self.assertEqual(del_resp.status_code, 200)
