from tests.conftest import login, register


def test_registration_creates_hashed_password_and_signs_in(client, app):
    response = register(client)
    assert response.status_code == 200
    assert b"Good" in response.data
    from app.models import User
    from app import db

    with app.app_context():
        user = db.session.scalar(db.select(User))
        assert user.email == "operator@example.com"
        assert user.password_hash != "secure-pass-123"
        assert user.check_password("secure-pass-123")


def test_duplicate_registration_is_rejected(client):
    register(client)
    client.post("/auth/logout")
    response = register(client)
    assert b"already exists" in response.data


def test_login_authentication(client):
    register(client)
    client.post("/auth/logout")
    response = login(client)
    assert response.status_code == 200
    assert b"YOUR FLEET AT A GLANCE" in response.data


def test_invalid_login_does_not_authenticate(client):
    register(client)
    client.post("/auth/logout")
    response = login(client, password="wrong-password")
    assert b"Email or password is incorrect" in response.data
    assert b"Good" not in response.data


def test_private_route_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/auth/login" in response.location
