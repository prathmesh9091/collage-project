"""Tests for personalized health advisories, notifications, and admin role guards."""

from tests.conftest import AirAwareTestCase


class TestAdvisoryAndAdmin(AirAwareTestCase):
    def test_health_advisory_profiles(self):
        resp_asthma = self.client.get(
            "/api/advisory?aqi=175&dominant=pm25&sensitivity=asthma_respiratory"
        )
        self.assertEqual(resp_asthma.status_code, 200)
        adv = resp_asthma.get_json()
        self.assertEqual(adv["category"], "Unhealthy")
        self.assertEqual(adv["risk_level"], "High")
        self.assertIn("windows sealed", adv["personalized_tip"].lower())
        self.assertIn("hepa", adv["indoor_guidance"].lower())

        bad_aqi = self.client.get("/api/advisory?aqi=2500")
        self.assertEqual(bad_aqi.status_code, 400)

    def test_admin_rbac_and_user_management(self):
        user_token = self.register_user(email="student@test.edu").get_json()["token"]
        forbidden = self.client.get(
            "/api/admin/overview", headers={"Authorization": f"Bearer {user_token}"}
        )
        self.assertEqual(forbidden.status_code, 403)

        admin_token = self.create_admin_and_login()
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        overview = self.client.get("/api/admin/overview", headers=admin_headers)
        self.assertEqual(overview.status_code, 200)
        self.assertEqual(overview.get_json()["stats"]["total_users"], 2)

        users_resp = self.client.get("/api/admin/users", headers=admin_headers)
        student = next(u for u in users_resp.get_json()["users"] if u["email"] == "student@test.edu")
        suspend_resp = self.client.patch(
            f"/api/admin/users/{student['id']}",
            headers=admin_headers,
            json={"is_active": False},
        )
        self.assertEqual(suspend_resp.status_code, 200)
        self.assertFalse(suspend_resp.get_json()["user"]["is_active"])

        # Suspended user cannot log in
        login_suspended = self.client.post(
            "/api/auth/login",
            json={"email": "student@test.edu", "password": "Password123"},
        )
        self.assertEqual(login_suspended.status_code, 403)
