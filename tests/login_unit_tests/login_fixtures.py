# tests/login_unit_tests/login_fixtures.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from application.models.user import MODEL as USER_MODEL, UserAccess
from application.models.role import MODEL as ROLE_MODEL, Role
from werkzeug.security import generate_password_hash

# Create a separate in-memory SQLite DB for testing
TEST_ENGINE = create_engine("sqlite:///:memory:", echo=False)
TEST_SESSION = sessionmaker(bind=TEST_ENGINE)()

def setup_test_data():
    # Create tables in the test DB
    USER_MODEL.metadata.create_all(TEST_ENGINE)
    ROLE_MODEL.metadata.create_all(TEST_ENGINE)

    session = TEST_SESSION

    # Add roles
    admin_role = Role(id=1, role_name="Admin")
    user_role = Role(id=2, role_name="Staff")
    session.add_all([admin_role, user_role])
    session.commit()

    # Add users
    active_user = UserAccess(
        id=1,
        name="Active User",
        email="active@example.com",
        password_hash=generate_password_hash("password123"),
        active=True,
        role_id=user_role.id
    )
    inactive_user = UserAccess(
        id=2,
        name="Inactive User",
        email="inactive@example.com",
        password_hash=generate_password_hash("password123"),
        active=False,
        role_id=user_role.id
    )
    session.add_all([active_user, inactive_user])
    session.commit()
    return session  # Return session to be used in tests
