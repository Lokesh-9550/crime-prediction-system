"""Prediction endpoint."""
from flask import Blueprint, current_app, jsonify, request

from app.db import get_session
from app.errors import ApiError
from app.services import create_incident, get_predictor, parse_occurred_at

predict_bp = Blueprint("predict", __name__)


@predict_bp.post("/predict")
def predict():
    """Predict the category of an incident description.

    Request body::

        {"description": "...", "location": "...?", "occurred_at": "...?",
         "persist": true}

    By default the prediction is persisted as an incident so it shows up in the
    incidents table and dashboard. Pass ``"persist": false`` for pure inference.
    """
    data = request.get_json(silent=True) or {}
    description = (data.get("description") or "").strip()
    if not description:
        raise ApiError("Field 'description' is required.", 400, "missing_description")

    predictor = get_predictor(current_app.config["MODEL_PATH"])
    if predictor is None:
        raise ApiError(
            "The model is not available yet. It may still be training; try again shortly.",
            503,
            "model_unavailable",
        )

    persist = bool(data.get("persist", True))
    location = data.get("location") or None
    occurred_at = parse_occurred_at(data.get("occurred_at"))

    if persist:
        incident, prediction = create_incident(
            get_session(), predictor, description, location=location, occurred_at=occurred_at
        )
        payload = dict(prediction)
        payload["incident_id"] = incident.id
        payload["persisted"] = True
        return jsonify(payload)

    prediction = predictor.predict(description)
    payload = dict(prediction)
    payload["incident_id"] = None
    payload["persisted"] = False
    return jsonify(payload)
