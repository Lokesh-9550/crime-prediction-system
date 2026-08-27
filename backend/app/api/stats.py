"""Aggregate statistics for the dashboard."""
from collections import Counter

from flask import Blueprint, current_app, jsonify

from app.db import Incident, get_session
from app.services import load_metrics

stats_bp = Blueprint("stats", __name__)


@stats_bp.get("/stats")
def stats():
    """Return dashboard statistics.

    Response::

        {
          "total_incidents": 300,
          "model_accuracy": 0.97,
          "category_distribution": [{"category": "Theft", "count": 42}, ...],
          "incidents_over_time": [{"date": "2026-01-01", "count": 3}, ...]
        }

    Time-series bucketing and distribution are computed in Python so the query
    behaves identically on MySQL and SQLite.
    """
    session = get_session()

    rows = session.query(
        Incident.predicted_category, Incident.occurred_at, Incident.created_at
    ).all()

    total = len(rows)
    distribution = Counter()
    per_day = Counter()

    for predicted_category, occurred_at, created_at in rows:
        if predicted_category:
            distribution[predicted_category] += 1
        timestamp = occurred_at or created_at
        if timestamp is not None:
            per_day[timestamp.date().isoformat()] += 1

    category_distribution = [
        {"category": category, "count": count}
        for category, count in sorted(distribution.items(), key=lambda kv: kv[1], reverse=True)
    ]
    incidents_over_time = [
        {"date": day, "count": count} for day, count in sorted(per_day.items())
    ]

    metrics = load_metrics(current_app.config["METRICS_PATH"])
    model_accuracy = metrics.get("accuracy") if metrics else None

    return jsonify(
        {
            "total_incidents": total,
            "model_accuracy": model_accuracy,
            "category_distribution": category_distribution,
            "incidents_over_time": incidents_over_time,
        }
    )
