"""Service layer: bridges the HTTP blueprints, the ML model and the database.

Keeping this logic out of the blueprints makes the routes thin and the core
behaviour (prediction + persistence) easy to unit-test.
"""
import json
import os
from datetime import datetime

from app.db import Incident
from app.errors import ApiError
from ml.predict import Predictor

# Cache of loaded predictors keyed by model path. Loading a joblib model is
# relatively expensive, so we do it once per artifact.
_predictors = {}


def get_predictor(model_path):
    """Return a cached :class:`Predictor`, or ``None`` if no model exists yet."""
    if not model_path or not os.path.exists(model_path):
        return None
    predictor = _predictors.get(model_path)
    if predictor is None:
        predictor = Predictor(model_path)
        _predictors[model_path] = predictor
    return predictor


def reset_predictor_cache():
    """Clear the predictor cache (used by tests)."""
    _predictors.clear()


def load_metrics(metrics_path):
    """Load metrics.json, or return ``None`` if it is missing / unreadable."""
    if not metrics_path or not os.path.exists(metrics_path):
        return None
    try:
        with open(metrics_path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (ValueError, OSError):
        return None


def parse_occurred_at(value):
    """Parse an ISO-8601 datetime (or date) into a naive ``datetime``.

    Accepts ``None``/empty (returns ``None``), a trailing ``Z``, or a plain
    ``YYYY-MM-DD`` date. Raises :class:`ApiError` on an unparseable value.
    """
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.replace(tzinfo=None) if value.tzinfo else value

    text = str(value).strip()
    if not text:
        return None

    normalised = text.replace("Z", "+00:00")
    parsed = None
    try:
        parsed = datetime.fromisoformat(normalised)
    except ValueError:
        try:
            parsed = datetime.strptime(text[:10], "%Y-%m-%d")
        except ValueError:
            raise ApiError(
                "Invalid 'occurred_at'; expected an ISO-8601 date or datetime.",
                400,
                "invalid_datetime",
            )
    # Store timezone-naive datetimes for consistent behaviour across MySQL/SQLite.
    if parsed.tzinfo is not None:
        parsed = parsed.replace(tzinfo=None)
    return parsed


def create_incident(session, predictor, description, location=None, occurred_at=None, category=None):
    """Run a prediction, persist the incident, and return ``(incident, prediction)``."""
    prediction = predictor.predict(description)
    incident = Incident(
        description=description,
        category=category,
        predicted_category=prediction["predicted_category"],
        confidence=prediction["confidence"],
        location=location,
        occurred_at=occurred_at,
    )
    session.add(incident)
    session.commit()
    session.refresh(incident)
    return incident, prediction
