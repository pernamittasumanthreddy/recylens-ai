"""Unified material classification model factory (PyTorch / Keras / NumPy-CNN Hybrid)."""

from __future__ import annotations

import importlib.util
from typing import Any


def detect_available_dl_backends() -> dict[str, bool]:
    """Check which deep learning frameworks are locally installed."""
    return {
        "pytorch": importlib.util.find_spec("torch") is not None,
        "tensorflow": importlib.util.find_spec("tensorflow") is not None,
        "numpy_cnn": True,
        "sklearn_ensemble": True,
    }


def select_best_backend(preferred: str | None = None) -> str:
    """Select the highest-capability locally available CNN backend."""
    available = detect_available_dl_backends()
    if preferred and available.get(preferred):
        return preferred
    if available["pytorch"]:
        return "pytorch"
    if available["tensorflow"]:
        return "tensorflow"
    return "numpy_cnn_hybrid"


def build_torch_cnn_architecture(num_classes: int = 6) -> Any:
    """Construct a PyTorch 4-block CNN for local GPU/CPU training when torch is installed."""
    import torch.nn as nn

    class RecycLensTorchCNN(nn.Module):
        def __init__(self, classes: int) -> None:
            super().__init__()
            self.features = nn.Sequential(
                nn.Conv2d(3, 32, kernel_size=3, padding=1),
                nn.BatchNorm2d(32),
                nn.ReLU(inplace=True),
                nn.MaxPool2d(2),
                nn.Conv2d(32, 64, kernel_size=3, padding=1),
                nn.BatchNorm2d(64),
                nn.ReLU(inplace=True),
                nn.MaxPool2d(2),
                nn.Conv2d(64, 128, kernel_size=3, padding=1),
                nn.BatchNorm2d(128),
                nn.ReLU(inplace=True),
                nn.AdaptiveAvgPool2d((2, 2)),
            )
            self.classifier = nn.Sequential(
                nn.Flatten(),
                nn.Dropout(0.35),
                nn.Linear(128 * 4, 128),
                nn.ReLU(inplace=True),
                nn.Dropout(0.25),
                nn.Linear(128, classes),
            )

        def forward(self, x: Any) -> Any:
            return self.classifier(self.features(x))

    return RecycLensTorchCNN(num_classes)


def build_keras_cnn_architecture(input_shape: tuple[int, int, int] = (128, 128, 3), num_classes: int = 6) -> Any:
    """Construct a TensorFlow/Keras CNN architecture when tensorflow is installed."""
    import tensorflow as tf

    model = tf.keras.Sequential(
        [
            tf.keras.layers.Input(shape=input_shape),
            tf.keras.layers.Conv2D(32, 3, padding="same", activation="relu"),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(64, 3, padding="same", activation="relu"),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(128, 3, padding="same", activation="relu"),
            tf.keras.layers.GlobalAveragePooling2D(),
            tf.keras.layers.Dropout(0.35),
            tf.keras.layers.Dense(128, activation="relu"),
            tf.keras.layers.Dense(num_classes, activation="softmax"),
        ]
    )
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model
