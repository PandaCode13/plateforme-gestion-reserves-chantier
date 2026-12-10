import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app
from routes import auth


class DemoAuthenticationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.enabled = patch.object(auth, "DEMO_USERS_ENABLED", True)
        self.enabled.start()
        auth._sessions.clear()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        auth._sessions.clear()
        self.enabled.stop()

    def test_each_demo_role_can_sign_in_and_restore_session(self) -> None:
        credentials = (
            ("admin@teknosure.test", "DemoAdmin2026!", "Administrateur"),
            ("conducteur@teknosure.test", "DemoChantier2026!", "Conducteur de travaux"),
            ("moe@teknosure.test", "DemoMoe2026!", "Maître d’œuvre / OPC"),
            ("entreprise@teknosure.test", "DemoEntreprise2026!", "Entreprise intervenante"),
        )

        for email, password, expected_role in credentials:
            with self.subTest(role=expected_role):
                response = self.client.post(
                    "/api/auth/login",
                    json={"email": email, "password": password},
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["user"]["role"], expected_role)
                self.assertNotIn("password_hash", response.json()["user"])
                self.assertIn("HttpOnly", response.headers["set-cookie"])

                current_user = self.client.get("/api/auth/me")
                self.assertEqual(current_user.status_code, 200)
                self.assertEqual(current_user.json()["user"]["email"], email)

                logout = self.client.post("/api/auth/logout")
                self.assertEqual(logout.status_code, 204)
                self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_invalid_credentials_do_not_create_a_session(self) -> None:
        response = self.client.post(
            "/api/auth/login",
            json={"email": "admin@teknosure.test", "password": "incorrect"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_expired_session_is_rejected(self) -> None:
        self.client.post(
            "/api/auth/login",
            json={
                "email": "admin@teknosure.test",
                "password": "DemoAdmin2026!",
            },
        )
        token = self.client.cookies.get(auth.SESSION_COOKIE_NAME)
        self.assertIsNotNone(token)
        auth._sessions[token] = auth.Session(user_id="demo-admin", expires_at=0)

        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_demo_accounts_can_be_disabled(self) -> None:
        with patch.object(auth, "DEMO_USERS_ENABLED", False):
            response = self.client.post(
                "/api/auth/login",
                json={
                    "email": "admin@teknosure.test",
                    "password": "DemoAdmin2026!",
                },
            )

        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()
