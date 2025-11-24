import unittest
from flask import Flask
from application.apis.users import USER_API
from application.models.database import DB_SESSION
from application.models.user import UserAccess



class TestCreateUserEndpoint(unittest.TestCase):
    """
    Direct unit tests for /users (POST) endpoint.
    Tests success, missing fields, and duplicate users.
    """

    def setUp(self) -> None:
        self.app = Flask(__name__)
        self.app.register_blueprint(USER_API)
        self.client = self.app.test_client()
        self.session = DB_SESSION

    def tearDown(self) -> None:
        self.session.query(UserAccess).filter_by(email="sandip@example.com").delete()
        self.session.commit()

    def test_create_user_success(self) -> None:
        payload: dict[str, str] = {
            "name": "Sandip",
            "email": "sandip@example.com",
            "password": "password123",
            "role": "Admin"
        }
        response: TestResponse = self.client.post("/users", json=payload)
        self.assertEqual(response.status_code, 201)
        self.assertIn("message", response.get_json())
        self.assertEqual(response.get_json()["message"], "User created successfully")

    def test_create_user_missing_field(self) -> None:
        payload: dict[str, str] = {"name": "Sandip"}
        response: TestResponse = self.client.post("/users", json=payload)
        self.assertEqual(response.status_code, 400)

    def test_create_user_duplicate_email(self) -> None:
        payload: dict[str, str] = {
            "name": "Sandip",
            "email": "sandip@example.com",
            "password": "password123",
            "role": "Admin"
        }
        self.client.post("/users", json=payload)
        response: TestResponse = self.client.post("/users", json=payload)
        self.assertEqual(response.status_code, 409)



if __name__ == "__main__":
    unittest.main(verbosity=2)