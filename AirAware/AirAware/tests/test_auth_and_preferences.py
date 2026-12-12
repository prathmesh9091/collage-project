"""Tests for registration, login, JWT protection, and user preferences."""

from tests.conftest import AirAwareTestCase


class TestAuthAndPreferences(AirAwareTestCase):
    def test_register_and_login_flow(self):
        reg_resp = self.register_user(email="aarav@test.edu", password="Password1")
        self.assertEqual(reg_resp.status_code, 201)
        data = reg_resp.get_json()
        self.assertIn("token", data)
        self.assertEqual(data["user"]["email"], "aarav@test.edu")
        self.assertEqual(data["preferences"]["health_sensitivity"], "asthma_respiratory")

        # Duplicate email rejected
        dup_resp = self.register_user(email="aarav@test.edu", password="Password1")
        self.assertEqual(dup_resp.status_code, 409)

        # Login succeeds with valid credentials
        login_resp = self.client.post(
            "/api/auth/login",
            json={"email": "aarav@test.edu", "password": "Password1"},
        )
        self.assertEqual(login_resp.status_code, 200)
        token = login_resp.get_json()["token"]

        # Protected /api/auth/me succeeds with Bearer token
        me_resp = self.client.get(
            "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
        )
        self.assertEqual(me_resp.status_code, 200)
        self.assertEqual(me_resp.get_json()["user"]["email"], "aarav@test.edu")

    def test_validation_and_unauthorized_access(self):
        # Weak password rejected
        weak_resp = self.register_user(email="bad@test.edu", password="short")
        self.assertEqual(weak_resp.status_code, 400)

        # Invalid email rejected
        bad_email = self.register_user(email="not-an-email", password="Password1")
        self.assertEqual(bad_email.status_code, 400)

        # Wrong password rejected
        self.register_user(email="valid@test.edu", password="Password1")
        wrong_login = self.client.post(
            "/api/auth/login",
            json={"email": "valid@test.edu", "password": "WrongPassword1"},
        )
        self.assertEqual(wrong_login.status_code, 401)

        # Protected route without token returns 401
        unauth = self.client.get("/api/auth/me")
        self.assertEqual(unauth.status_code, 401)

    def test_update_preferences_validation(self):
        token = self.register_user().get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Out-of-bounds threshold fails
        bad_thresh = self.client.put(
            "/api/auth/preferences",
            headers=headers,
            json={"aqi_alert_threshold": 999},
        )
        self.assertEqual(bad_thresh.status_code, 400)

        # Valid update persists
        ok_resp = self.client.put(
            "/api/auth/preferences",
            headers=headers,
            json={
                "aqi_alert_threshold": 120,
                "health_sensitivity": "outdoor_athlete",
                "default_city": "Bengaluru",
                "default_latitude": 12.9716,
                "default_longitude": 77.5946,
            },
        )
        self.assertEqual(ok_resp.status_code, 200)
        prefs = ok_resp.get_json()["preferences"]
        self.assertEqual(prefs["aqi_alert_threshold"], 120)
        self.assertEqual(prefs["health_sensitivity"], "outdoor_athlete")
        self.assertEqual(prefs["default_city"], "Bengaluru")
