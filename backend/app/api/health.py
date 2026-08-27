"""Health-check endpoint."""
from flask import Blueprint, current_app, jsonify
from sqlalchemy import text

from app.db import get_session
from app.services import get_predictor

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    """Report database connectivity and whether the model is loaded."""
    db_status = "up"
    try:
        get_session().execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001 - any failure means the DB is unreachable
        db_status = "down"

    model_loaded = get_predictor(current_app.config["MODEL_PATH"]) is not None
    status = "ok" if (db_status == "up" and model_loaded) else "degraded"

    return jsonify({"status": status, "db": db_status, "model_loaded": model_loaded})
