from tests.conftest import register
from tests.test_fleet import add_session, add_vehicle


def test_currency_filter_formats_indian_rupees(app):
    with app.app_context():
        currency = app.jinja_env.filters["currency"]
        assert currency(123456.78) == "₹1,23,456.78"


def test_monthly_report_calculations(client):
    register(client)
    add_vehicle(client, "EV-ONE")
    add_vehicle(client, "EV-TWO")
    add_session(client, vehicle_id="1")
    add_session(
        client,
        vehicle_id="2",
        start_time="2026-06-12T09:00",
        end_time="2026-06-12T10:00",
        energy_kwh="15",
        total_cost="9.00",
    )
    response = client.get("/reports/?month=6&year=2026")
    assert response.status_code == 200
    assert b"60.0" in response.data
    assert "₹22.50".encode() in response.data
    assert "₹0.38".encode() in response.data
    assert b"2" in response.data


def test_report_is_scoped_to_logged_in_operator(client):
    register(client)
    add_vehicle(client)
    add_session(client)
    client.post("/auth/logout")
    register(client, email="other@example.com", password="other-pass-123")
    response = client.get("/reports/?month=6&year=2026")
    assert b"EV-2048" not in response.data
    assert b"45.0" not in response.data
