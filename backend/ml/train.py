"""Train, evaluate and persist the incident-classification model.

Pipeline (end to end)::

    generate synthetic data  ->  clean + tokenize (NLP)  ->  TF-IDF features
    ->  Logistic Regression  ->  evaluate (accuracy + per-class report)
    ->  persist model.joblib + metrics.json

Run directly::

    python -m ml.train
"""
import argparse
import json
import os
from datetime import datetime, timezone

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from ml import default_dataset_path, default_model_dir
from ml.generate_data import CATEGORIES, generate_dataset
from ml.model import build_pipeline


def _round_report_entry(entry):
    return {
        "precision": round(float(entry["precision"]), 4),
        "recall": round(float(entry["recall"]), 4),
        "f1": round(float(entry["f1-score"]), 4),
        "support": int(entry["support"]),
    }


def train(dataset_path=None, model_dir=None, test_size=0.2, seed=42, min_df=1):
    """Train the model and write ``model.joblib`` + ``metrics.json``.

    Returns a ``(metrics_dict, model_path)`` tuple.
    """
    dataset_path = dataset_path or default_dataset_path()
    model_dir = model_dir or default_model_dir()

    # Generate the dataset on the fly if it does not exist yet.
    if not os.path.exists(dataset_path):
        generate_dataset(dataset_path)

    frame = pd.read_csv(dataset_path)
    frame = frame.dropna(subset=["description", "category"])
    features = frame["description"].astype(str)
    labels = frame["category"].astype(str)

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=test_size,
        random_state=seed,
        stratify=labels,
    )

    pipeline = build_pipeline(min_df=min_df)
    pipeline.fit(x_train, y_train)

    y_pred = pipeline.predict(x_test)
    accuracy = float(accuracy_score(y_test, y_pred))
    report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)

    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, "model.joblib")
    metrics_path = os.path.join(model_dir, "metrics.json")

    joblib.dump(pipeline, model_path)

    label_set = sorted(set(labels))
    per_class = {
        label: _round_report_entry(report[label])
        for label in label_set
        if label in report
    }

    metrics = {
        "model_type": "TF-IDF (1-2 gram) + Logistic Regression",
        "accuracy": round(accuracy, 4),
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset_size": int(len(frame)),
        "train_size": int(len(x_train)),
        "test_size": int(len(x_test)),
        "categories": label_set,
        "n_features": int(len(pipeline.named_steps["tfidf"].vocabulary_)),
        "per_class": per_class,
        "macro_avg": _round_report_entry(report["macro avg"]),
        "weighted_avg": _round_report_entry(report["weighted avg"]),
    }

    with open(metrics_path, "w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=2)

    return metrics, model_path


def main():
    parser = argparse.ArgumentParser(description="Train the incident classifier.")
    parser.add_argument("--dataset", default=None, help="Dataset CSV path.")
    parser.add_argument("--model-dir", default=None, help="Output directory for artifacts.")
    parser.add_argument("--test-size", type=float, default=0.2, help="Test split fraction.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument("--min-df", type=int, default=1, help="Min document frequency.")
    args = parser.parse_args()

    metrics, model_path = train(
        dataset_path=args.dataset,
        model_dir=args.model_dir,
        test_size=args.test_size,
        seed=args.seed,
        min_df=args.min_df,
    )

    print("=" * 60)
    print("Model trained: %s" % metrics["model_type"])
    print("Categories   : %s" % ", ".join(metrics["categories"]))
    print("Dataset size : %d (train=%d, test=%d)" % (
        metrics["dataset_size"], metrics["train_size"], metrics["test_size"]))
    print("Test accuracy: %.4f" % metrics["accuracy"])
    print("Vocabulary   : %d features" % metrics["n_features"])
    print("Saved model  -> %s" % model_path)
    print("=" * 60)
    # Full per-class report for the console / logs.
    for label in metrics["categories"]:
        stats = metrics["per_class"].get(label, {})
        print("  %-18s precision=%.3f recall=%.3f f1=%.3f (support=%d)" % (
            label,
            stats.get("precision", 0.0),
            stats.get("recall", 0.0),
            stats.get("f1", 0.0),
            stats.get("support", 0),
        ))


if __name__ == "__main__":
    main()
