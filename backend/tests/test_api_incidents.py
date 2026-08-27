"""Tests for the /api/incidents endpoints."""
OBVIOUS_THEFT = (
    "A suspect was shoplifting merchandise and stole a wallet from the store."
)
OBVIOUS_ROBBERY = (
    "An armed suspect held up the store at gunpoint and demanded cash from the register."
)


def test_create_incident_runs_prediction(client):
    response = client.post(
        "/api/incidents",
        json={
            "description": OBVIOUS_THEFT,
            "location": "5th Avenue",
            "occurred_at": "2026-01-15T10:30:00",
        },
    )
    assert response.status_code == 201
    body = response.get_json()

    incident = body["incident"]
    assert incident["id"] is not None
    assert incident["predicted_category"] is not None
    assert 0.0 <= incident["confidence"] <= 1.0
    assert incident["location"] == "5th Avenue"
    assert incident["occurred_at"].startswith("2026-01-15T10:30:00")
    # prediction block is echoed alongside the stored incident
    assert "probabilities" in body["prediction"]


def test_list_and_filter_incidents(client):
    client.post("/api/incidents", json={"description": OBVIOUS_THEFT})
    created = client.post("/api/incidents", json={"description": OBVIOUS_ROBBERY}).get_json()
    target_category = created["incident"]["predicted_category"]

    listing = client.get("/api/incidents").get_json()
    assert listing["count"] >= 2

    filtered = client.get("/api/incidents", query_string={"category": target_category}).get_json()
    assert filtered["count"] >= 1
    assert all(item["predicted_category"] == target_category for item in filtered["incidents"])


def test_create_incident_requires_description(client):
    response = client.post("/api/incidents", json={"location": "Main St"})
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "missing_description"
