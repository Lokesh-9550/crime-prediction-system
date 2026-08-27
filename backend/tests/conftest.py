"""Shared pytest fixtures.

The whole suite runs **offline and without MySQL**:
  * a tiny model is trained once (session scope) into a temp directory;
  * each test gets a Flask app backed by an in-memory SQLite database.
"""
import os

import pytest


@pytest.fixture(scope="session")
def trained_model_dir(tmp_path_factory):
    """Train a small, fast model once for the whole test session."""
    model_dir = str(tmp_path_factory.mktemp("model"))
    dataset_path = os.path.join(model_dir, "dataset.csv")

    from ml.generate_data import generate_dataset
    from ml.train import train

    # Small but enough for the distinctive templates to be learned reliably.
    generate_dataset(dataset_path, per_category=20, seed=1)
    train(dataset_path=dataset_path, model_dir=model_dir, test_size=0.2, seed=1, min_df=1)
    return model_dir


@pytest.fixture()
def app(trained_model_dir, monkeypatch):
    """A Flask app bound to an in-memory SQLite DB and the tiny trained model."""
    monkeypatch.setenv("DATABASE_URL", "sqlite://")  # in-memory
    monkeypatch.setenv("MODEL_DIR", trained_model_dir)
    monkeypatch.setenv("CORS_ORIGINS", "*")

    from app import create_app
    from app.db import init_db

    application = create_app()
    with application.app_context():
        init_db()
    return application


@pytest.fixture()
def client(app):
    return app.test_client()


# A description that is unambiguously about theft (used across API tests).
OBVIOUS_THEFT = (
    "A suspect was shoplifting merchandise and stole a wallet from the store "
    "before fleeing without paying."
)
