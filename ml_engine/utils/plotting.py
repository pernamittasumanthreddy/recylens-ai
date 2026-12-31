"""Headless Matplotlib visualization helpers for local ML reports."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def save_confusion_matrix_plot(
    cm: list[list[int]] | np.ndarray,
    class_names: list[str],
    output_path: str | Path,
    title: str = "RecycLens AI Confusion Matrix",
) -> Path:
    arr = np.asarray(cm, dtype=np.int64)
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    im = ax.imshow(arr, cmap="YlGn")
    ax.set_xticks(range(len(class_names)))
    ax.set_yticks(range(len(class_names)))
    ax.set_xticklabels([c[:8] for c in class_names], rotation=35, ha="right", fontsize=8)
    ax.set_yticklabels([c[:10] for c in class_names], fontsize=8)
    for i in range(arr.shape[0]):
        for j in range(arr.shape[1]):
            ax.text(j, i, str(arr[i, j]), ha="center", va="center", color="#12261E", fontsize=9)
    ax.set_title(title, fontsize=11, color="#12261E", fontweight="bold")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def save_training_curves_plot(
    history: dict[str, list[float]],
    output_path: str | Path,
    title: str = "NumPy CNN Training History",
) -> Path:
    epochs = list(range(1, len(history.get("train_loss", [])) + 1))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 3.8))
    ax1.plot(epochs, history.get("train_loss", []), color="#173127", lw=2, label="Train Loss")
    if history.get("val_loss"):
        ax1.plot(epochs, history["val_loss"], color="#B8734A", lw=2, label="Val Loss")
    ax1.set_title("Cross-Entropy Loss", fontsize=10)
    ax1.set_xlabel("Epoch")
    ax1.legend(fontsize=8)
    ax1.grid(alpha=0.25)

    ax2.plot(epochs, history.get("train_accuracy", []), color="#173127", lw=2, label="Train Acc")
    if history.get("val_accuracy"):
        ax2.plot(epochs, history["val_accuracy"], color="#96C23D", lw=2, label="Val Acc")
    ax2.set_title("Classification Accuracy", fontsize=10)
    ax2.set_xlabel("Epoch")
    ax2.legend(fontsize=8)
    ax2.grid(alpha=0.25)

    fig.suptitle(title, fontsize=11, fontweight="bold", color="#12261E")
    fig.tight_layout()
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out
