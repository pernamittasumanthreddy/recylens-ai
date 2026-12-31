"""Tests for multi-class classification evaluation helper."""

import numpy as np

from ml_engine.classification.evaluation import evaluate_classification


def test_classification_metrics_and_top2():
    names = ["plastic", "metals", "paper"]
    y_true = np.array([0, 1, 2, 0])
    y_pred = np.array([0, 1, 1, 0])
    y_proba = np.array(
        [
            [0.8, 0.1, 0.1],
            [0.1, 0.7, 0.2],
            [0.05, 0.55, 0.40],  # true=2 is rank #2
            [0.9, 0.05, 0.05],
        ]
    )
    res = evaluate_classification(y_true, y_pred, names, y_proba=y_proba)
    assert res["accuracy"] == 0.75
    assert res["top2_accuracy"] == 1.0
    assert len(res["confusion_matrix"]) == 3
