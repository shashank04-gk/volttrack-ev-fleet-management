from tests.conftest import register


def add_vehicle(client, registration="EV-2048"):
    return client.post(
        "/vehicles/new",
        data={
            "registration_number": registration,
            "model": "Electric Sedan",
            "battery_capacity": "75",
        },
        follow_redirects=True,
    )


def add_session(client, **overrides):
    values = {
        "vehicle_id": "1",
        "start_time": "2026-06-10T09:00",
        "end_time": "2026-06-10T10:00",
        "battery_before": "20",
        "battery_after": "80",
        "energy_kwh": "45",
        "total_cost": "13.50",
    }
    values.update(overrides)
    return client.post("/sessions/new", data=values, follow_redirects=True)


def test_vehicle_creation_and_duplicate_rejection(account):
    response = add_vehicle(account)
    assert b"EV-2048" in response.data
    duplicate = add_vehicle(account, "ev-2048")
    assert b"already registered" in duplicate.data


def test_session_creation_and_invalid_time(account):
    add_vehicle(account)
    response = add_session(account)
    assert b"Charging session recorded" in response.data
    invalid = add_session(account, start_time="2026-06-11T11:00", end_time="2026-06-11T11:00")
    assert b"End time must be later" in invalid.data


def test_invalid_battery_percentages_rejected(account):
    add_vehicle(account)
    response = add_session(account, battery_before="20", battery_after="101")
    assert b"between 0 and 100" in response.data
    response = add_session(account, battery_before="80", battery_after="60")
    assert b"must exceed the starting level" in response.data


def test_energy_must_be_positive_and_finite(account):
    add_vehicle(account)
    zero_energy = add_session(account, energy_kwh="0")
    assert b"number greater than 0" in zero_energy.data
    infinite_cost = add_session(account, total_cost="inf")
    assert b"finite number" in infinite_cost.data


def test_overlapping_sessions_rejected(account):
    add_vehicle(account)
    add_session(account)
    response = add_session(
        account,
        start_time="2026-06-10T09:30",
        end_time="2026-06-10T10:30",
    )
    assert b"already has a session" in response.data


def test_vehicle_and_session_data_are_isolated_between_operators(app, client):
    add_vehicle(client, "OP-ONE")
    client.post("/auth/logout")
    register(client, email="other@example.com", password="other-pass-123")
    assert b"OP-ONE" not in client.get("/vehicles/").data
    assert b"not found" in client.post("/vehicles/1/delete", follow_redirects=True).data
    response = client.post(
        "/sessions/new",
        data={
            "vehicle_id": "1",
            "start_time": "2026-06-10T09:00",
            "end_time": "2026-06-10T10:00",
            "battery_before": "20",
            "battery_after": "80",
            "energy_kwh": "45",
            "total_cost": "13.50",
        },
        follow_redirects=True,
    )
    assert b"Add a vehicle before recording" in response.data
