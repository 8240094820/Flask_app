# tests/login_unit_tests/test_auth_login_integration.py
import unittest
from flask import Flask
from application.apis.auth import AUTH_API
from application.models.database import DB_SESSION
from tests.login_unit_tests.login_fixtures import TEST_ENGINE, setup_test_data


class TestAuthLoginIntegration(unittest.TestCase):
    '''
    Integration tests for /login endpoint.
    Tests various scenarios including success, invalid email, invalid password, inactive user, and missing fields.
    '''

    @classmethod
    def setUpClass(cls):
        # Setup test database and data
        DB_SESSION.bind = TEST_ENGINE
        setup_test_data()

        # Setup Flask app with auth blueprint
        app = Flask(__name__)
        app.register_blueprint(AUTH_API)
        cls.client = app.test_client()

    def test_login_success(self):
        payload: dict[str, str]: = {"email": "active@example.com", "password": "password123"}
        response = self.client.post("/login", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("auth_token", response.get_json())

    def test_login_invalid_email(self):
        payload: dict[str, str] = {"email": "wrong@example.com", "password": "password123"}
        response = self.client.post("/login", json=payload)
        self.assertEqual(response.status_code, 403)

    def test_login_wrong_password(self):
        payload: dict[str, str] = {"email": "active@example.com", "password": "wrongpassword"}
        response = self.client.post("/login", json=payload)
        self.assertEqual(response.status_code, 403)

    def test_login_inactive_user(self):
        payload = {"email": "inactive@example.com", "password": "password123"}
        response = self.client.post("/login", json=payload)
        self.assertEqual(response.status_code, 403)

    def test_login_missing_fields(self):
        response = self.client.post("/login", json={"email": "active@example.com"})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
