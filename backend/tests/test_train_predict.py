"""Tests for training and inference."""
import json
import os

from ml.generate_data import CATEGORIES
from ml.predict import Predictor

OBVIOUS_THEFT = (
    "A suspect was shoplifting merchandise and stole a wallet from the store "
    "before fleeing without paying."
)


def test_training_creates_artifacts_and_metrics(trained_model_dir):
    model_path = os.path.join(trained_model_dir, "model.joblib")
    metrics_path = os.path.join(trained_model_dir, "metrics.json")

    assert os.path.exists(model_path)
    assert os.path.exists(metrics_path)

    with open(metrics_path, "r", encoding="utf-8") as handle:
        metrics = json.load(handle)

    assert 0.0 <= metrics["accuracy"] <= 1.0
    assert sorted(metrics["categories"]) == sorted(CATEGORIES)
    assert metrics["dataset_size"] > 0
    assert metrics["n_features"] > 0
    assert set(metrics["per_class"]).issubset(set(CATEGORIES))


def test_predictor_predicts_obvious_example(trained_model_dir):
    predictor = Predictor(os.path.join(trained_model_dir, "model.joblib"))
    result = predictor.predict(OBVIOUS_THEFT)

    assert result["predicted_category"] == "Theft"
    assert 0.0 <= result["confidence"] <= 1.0
    assert len(result["probabilities"]) == len(CATEGORIES)

    # Probabilities are sorted high -> low and sum to ~1.
    probs = [p["probability"] for p in result["probabilities"]]
    assert probs == sorted(probs, reverse=True)
    assert abs(sum(probs) - 1.0) < 0.01
