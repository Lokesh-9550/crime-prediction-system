"""Inference: load a persisted model and predict incident categories.

The :class:`Predictor` loads the joblib pipeline once and exposes a small,
JSON-friendly API used by the Flask service layer.
"""
import os

import joblib
import numpy as np


class Predictor:
    """Loads a trained pipeline and produces category predictions + confidence."""

    def __init__(self, model_path):
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                "Model artifact not found at '%s'. Train the model first "
                "(python -m ml.train)." % model_path
            )
        self.model_path = model_path
        self.pipeline = joblib.load(model_path)
        # Class labels in the order used by predict_proba.
        self.classes_ = [str(c) for c in self.pipeline.classes_]

    def predict(self, text):
        """Predict a single description. Returns a JSON-serialisable dict."""
        return self.predict_batch([text])[0]

    def predict_batch(self, texts):
        """Predict a list of descriptions. Returns a list of result dicts.

        Each result has the shape::

            {
              "predicted_category": "Theft",
              "confidence": 0.87,
              "probabilities": [
                  {"category": "Theft", "probability": 0.87},
                  {"category": "Robbery", "probability": 0.06},
                  ...
              ]
            }

        Probabilities are sorted high -> low and sum to ~1.0.
        """
        proba = self.pipeline.predict_proba(list(texts))
        results = []
        for row in np.asarray(proba):
            pairs = sorted(
                zip(self.classes_, row), key=lambda pair: pair[1], reverse=True
            )
            top_category, top_prob = pairs[0]
            results.append(
                {
                    "predicted_category": str(top_category),
                    "confidence": round(float(top_prob), 4),
                    "probabilities": [
                        {"category": str(cat), "probability": round(float(prob), 4)}
                        for cat, prob in pairs
                    ],
                }
            )
        return results
