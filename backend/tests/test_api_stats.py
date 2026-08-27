"""Tests for /api/stats, /api/model/info and /api/health."""
from ml.generate_data import CATEGORIES

SAMPLE = "The victim's laptop was stolen from a coffee shop while left unattended."


def test_stats_shape(client):
    # Create an incident so stats are non-trivial.
    client.post("/api/predict", json={"description": SAMPLE})

    data = client.get("/api/stats").get_json()

    assert set(["total_incidents", "model_accuracy", "category_distribution", "incidents_over_time"]).issubset(data)
    assert data["total_incidents"] >= 1
    assert isinstance(data["category_distribution"], list)
    assert isinstance(data["incidents_over_time"], list)
    assert 0.0 <= data["model_accuracy"] <= 1.0

    # Distribution entries have the documented shape.
    entry = data["category_distribution"][0]
    assert "category" in entry and "count" in entry


def test_model_info(client):
    data = client.get("/api/model/info").get_json()

    assert data["available"] is True
    assert 0.0 <= data["accuracy"] <= 1.0
    assert len(data["categories"]) == len(CATEGORIES)
    assert data["dataset_size"] > 0
    assert isinstance(data["per_class"], dict) and data["per_class"]


def test_health_reports_ready(client):
    data = client.get("/api/health").get_json()
    assert data["status"] == "ok"
    assert data["db"] == "up"
    assert data["model_loaded"] is True
