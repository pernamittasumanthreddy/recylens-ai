"""Classification evaluation metrics: confusion matrix, report, per-class scores."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


def evaluate_classification(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    class_names: list[str],
    y_proba: np.ndarray | None = None,
) -> dict[str, Any]:
    """Compute comprehensive multi-class evaluation metrics."""
    labels = list(range(len(class_names)))
    acc = float(accuracy_score(y_true, y_pred))
    precision_macro = float(precision_score(y_true, y_pred, labels=labels, average="macro", zero_division=0))
    recall_macro = float(recall_score(y_true, y_pred, labels=labels, average="macro", zero_division=0))
    f1_macro = float(f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0))
    f1_weighted = float(f1_score(y_true, y_pred, labels=labels, average="weighted", zero_division=0))
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    report = classification_report(
        y_true, y_pred, labels=labels, target_names=class_names, output_dict=True, zero_division=0
    )

    top2_acc = None
    if y_proba is not None and y_proba.shape[1] >= 2:
        top2 = np.argsort(y_proba, axis=1)[:, -2:]
        top2_acc = float(np.mean([yt in row for yt, row in zip(y_true, top2)]))

    return {
        "accuracy": round(acc, 4),
        "precision_macro": round(precision_macro, 4),
        "recall_macro": round(recall_macro, 4),
        "f1_macro": round(f1_macro, 4),
        "f1_weighted": round(f1_weighted, 4),
        "top2_accuracy": round(top2_acc, 4) if top2_acc is not None else None,
        "class_names": class_names,
        "confusion_matrix": cm.tolist(),
        "classification_report": report,
        "sample_count": int(len(y_true)),
    }
