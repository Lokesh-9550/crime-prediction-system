"""Machine-learning package for the Crime Prediction System.

This package contains the full, reproducible ML pipeline:

    generate_data.py  ->  create a synthetic, labelled incident dataset (offline)
    preprocess.py     ->  NLP text cleaning + tokenization (used by the model)
    model.py          ->  scikit-learn Pipeline builder (TF-IDF -> classifier)
    train.py          ->  train / evaluate / persist the model + metrics
    predict.py        ->  load the persisted model and run inference

The dataset is *synthetic* and generated locally so the project trains and
runs with a single command and requires no external data downloads.
"""
import os

__all__ = ["default_model_dir", "default_dataset_path", "default_metrics_path"]

# Absolute path to the ``backend`` directory (one level above this package).
_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def default_model_dir():
    """Directory where model artifacts (model.joblib, metrics.json) live.

    Controlled by the ``MODEL_DIR`` environment variable so that the same value
    is shared between the Flask app, the training scripts and Docker.
    """
    return os.environ.get("MODEL_DIR", os.path.join(_BACKEND_DIR, "model"))


def default_dataset_path():
    """Path to the generated dataset CSV (kept alongside the model artifacts)."""
    return os.environ.get("DATASET_PATH", os.path.join(default_model_dir(), "dataset.csv"))


def default_metrics_path():
    """Path to the metrics.json produced by training."""
    return os.path.join(default_model_dir(), "metrics.json")
