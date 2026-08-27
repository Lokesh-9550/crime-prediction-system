"""Application configuration, driven entirely by environment variables.

``Config`` reads the environment *when instantiated* (not at import time) so the
test-suite can set ``DATABASE_URL`` / ``MODEL_DIR`` via monkeypatch and get a
fresh config on ``create_app()``.
"""
import os

# Absolute path to the ``backend`` directory (one level above this ``app`` pkg).
_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Config:
    """Environment-driven configuration object."""

    def __init__(self):
        # --- Database -----------------------------------------------------
        # Defaults to a local SQLite file so the backend runs with zero setup.
        # In Docker this is overridden with the MySQL URL (see docker-compose).
        default_sqlite = "sqlite:///" + os.path.join(_BACKEND_DIR, "crime.db")
        self.DATABASE_URL = os.environ.get("DATABASE_URL", default_sqlite)

        # --- Model artifacts ---------------------------------------------
        self.MODEL_DIR = os.environ.get("MODEL_DIR", os.path.join(_BACKEND_DIR, "model"))
        self.MODEL_PATH = os.path.join(self.MODEL_DIR, "model.joblib")
        self.METRICS_PATH = os.path.join(self.MODEL_DIR, "metrics.json")
        self.DATASET_PATH = os.environ.get(
            "DATASET_PATH", os.path.join(self.MODEL_DIR, "dataset.csv")
        )

        # --- CORS ---------------------------------------------------------
        # Comma-separated list of allowed origins, or "*" for all (dev default).
        origins = os.environ.get("CORS_ORIGINS", "*").strip()
        if origins == "*" or origins == "":
            self.CORS_ORIGINS = "*"
        else:
            self.CORS_ORIGINS = [o.strip() for o in origins.split(",") if o.strip()]

        # --- Seeding ------------------------------------------------------
        self.SEED_SAMPLE_SIZE = int(os.environ.get("SEED_SAMPLE_SIZE", "300"))
