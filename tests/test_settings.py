from tests.conftest import register
from tests.test_fleet import add_vehicle


def test_electricity_rate_can_be_saved_and_used_for_session_estimate(client):
    register(client)
    add_vehicle(client)
    response = client.post(
        "/settings/electricity",
        data={"location_label": "Bengaluru domestic bill", "rate_per_kwh": "8.5"},
        follow_redirects=True,
    )
    assert "electricity rate has been saved".encode() in response.data

    response = client.get("/sessions/new")
    assert b'data-rate="8.5"' in response.data
    assert "₹8.50 / kWh".encode() in response.data


def test_electricity_rate_requires_positive_amount(client):
    register(client)
    response = client.post(
        "/settings/electricity",
        data={"location_label": "My utility", "rate_per_kwh": "0"},
    )
    assert b"greater than 0" in response.data


def test_electricity_rate_is_private_to_operator(client):
    register(client)
    client.post(
        "/settings/electricity",
        data={"location_label": "Private utility label", "rate_per_kwh": "8.5"},
    )
    client.post("/auth/logout")
    register(client, email="other@example.com", password="other-pass-123")
    response = client.get("/settings/electricity")
    assert b"Private utility label" not in response.data
