"""Incidents endpoints: list stored incidents and create new ones."""
from flask import Blueprint, current_app, jsonify, request

from app.db import Incident, get_session
from app.errors import ApiError
from app.services import create_incident, get_predictor, parse_occurred_at

incidents_bp = Blueprint("incidents", __name__)

_MAX_LIMIT = 500
_DEFAULT_LIMIT = 50


@incidents_bp.get("/incidents")
def list_incidents():
    """List stored incidents (most recent first).

    Query params:
        limit    -- max rows to return (default 50, capped at 500)
        category -- filter by predicted category
    """
    session = get_session()

    limit = request.args.get("limit", default=_DEFAULT_LIMIT, type=int)
    if not limit or limit <= 0:
        limit = _DEFAULT_LIMIT
    limit = min(limit, _MAX_LIMIT)

    category = request.args.get("category")

    query = session.query(Incident)
    if category:
        query = query.filter(Incident.predicted_category == category)
    query = query.order_by(Incident.created_at.desc(), Incident.id.desc()).limit(limit)

    incidents = query.all()
    return jsonify(
        {"incidents": [incident.to_dict() for incident in incidents], "count": len(incidents)}
    )


@incidents_bp.post("/incidents")
def add_incident():
    """Create an incident. Runs prediction to fill predicted_category/confidence.

    Request body::

        {"description": "...", "location": "...?", "occurred_at": "...?",
         "category": "...?"}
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

    location = data.get("location") or None
    category = data.get("category") or None
    occurred_at = parse_occurred_at(data.get("occurred_at"))

    incident, prediction = create_incident(
        get_session(),
        predictor,
        description,
        location=location,
        occurred_at=occurred_at,
        category=category,
    )

    response = jsonify({"incident": incident.to_dict(), "prediction": prediction})
    response.status_code = 201
    return response
