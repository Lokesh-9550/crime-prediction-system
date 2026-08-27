"""Seed the database with a sample of the synthetic dataset.

Called once on first boot (via ``manage.py seed``) so the dashboard and the
incidents table have realistic data to show immediately. Each seeded row is run
through the trained model so ``predicted_category`` / ``confidence`` are filled,
alongside the ground-truth ``category`` from the dataset.
"""
import os

import pandas as pd

from app.config import Config
from app.db import Incident, get_session
from app.services import get_predictor, parse_occurred_at
from ml.generate_data import generate_dataset


def seed_incidents(sample_size=300, seed=7):
    """Insert a sample of incidents if the table is empty.

    Returns the number of rows inserted (0 if already seeded or no model yet).
    """
    cfg = Config()

    # Make sure there is a dataset to sample from.
    if not os.path.exists(cfg.DATASET_PATH):
        generate_dataset(cfg.DATASET_PATH)

    session = get_session()
    if session.query(Incident).count() > 0:
        return 0

    predictor = get_predictor(cfg.MODEL_PATH)
    if predictor is None:
        # No trained model yet -> nothing to predict with; skip gracefully.
        return 0

    frame = pd.read_csv(cfg.DATASET_PATH)
    if sample_size and 0 < sample_size < len(frame):
        frame = frame.sample(n=sample_size, random_state=seed).reset_index(drop=True)

    descriptions = frame["description"].astype(str).tolist()
    predictions = predictor.predict_batch(descriptions)

    incidents = []
    for (_, row), prediction in zip(frame.iterrows(), predictions):
        location = row.get("location")
        incidents.append(
            Incident(
                description=str(row["description"]),
                category=str(row["category"]),
                predicted_category=prediction["predicted_category"],
                confidence=prediction["confidence"],
                location=None if pd.isna(location) else str(location),
                occurred_at=parse_occurred_at(row.get("occurred_at")),
            )
        )

    session.bulk_save_objects(incidents)
    session.commit()
    return len(incidents)
