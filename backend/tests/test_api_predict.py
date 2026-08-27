"""Tests for the /api/predict endpoint."""
from ml.generate_data import CATEGORIES

OBVIOUS_THEFT = (
    "A suspect was shoplifting merchandise and stole a wallet from the store "
    "before fleeing without paying."
)


def test_predict_returns_valid_category(client):
    response = client.post(
        "/api/predict", json={"description": OBVIOUS_THEFT, "persist": False}
    )
    assert response.status_code == 200
    data = response.get_json()

    assert data["predicted_category"] in CATEGORIES
    assert 0.0 <= data["confidence"] <= 1.0
    assert len(data["probabilities"]) == len(CATEGORIES)

    total = sum(item["probability"] for item in data["probabilities"])
    assert abs(total - 1.0) < 0.01

    assert data["persisted"] is False
    assert data["incident_id"] is None


def test_predict_missing_description_returns_400(client):
    response = client.post("/api/predict", json={})
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "missing_description"


def test_predict_persists_incident_by_default(client):
    response = client.post("/api/predict", json={"description": OBVIOUS_THEFT})
    assert response.status_code == 200
    data = response.get_json()
    assert data["persisted"] is True
    assert isinstance(data["incident_id"], int)

    listing = client.get("/api/incidents").get_json()
    assert listing["count"] >= 1
