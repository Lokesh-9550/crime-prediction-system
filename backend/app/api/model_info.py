"""Model-info endpoint: exposes the training metrics summary."""
from flask import Blueprint, current_app, jsonify

from app.services import load_metrics

model_bp = Blueprint("model", __name__)


@model_bp.get("/model/info")
def model_info():
    """Return the trained-model metrics summary (accuracy, per-class, etc.)."""
    metrics = load_metrics(current_app.config["METRICS_PATH"])
    if not metrics:
        return jsonify(
            {"available": False, "message": "The model has not been trained yet."}
        )

    payload = dict(metrics)
    payload["available"] = True
    return jsonify(payload)
