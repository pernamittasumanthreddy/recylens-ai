"""Local dataset training pipeline for RecycLens AI material classification."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import cv2
import joblib
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from ml_engine.classification.augmentation import generate_augmented_batch
from ml_engine.classification.evaluation import evaluate_classification
from ml_engine.classification.feature_extractor import extract_visual_features
from ml_engine.classification.model import detect_available_dl_backends
from ml_engine.classification.numpy_cnn import CNNConfig, NumpyMaterialCNN
from ml_engine.classification.preprocessing import load_image_rgb, preprocess_image
from ml_engine.utils.config import (
    MATERIAL_CATEGORIES,
    METRICS_DIR,
    SUPPORTED_IMAGE_EXTENSIONS,
    TRAINED_MODELS_DIR,
    ensure_ml_directories,
)
from ml_engine.utils.registry import register_model
from ml_engine.utils.registry import write_json

logger = logging.getLogger("recyclens.ml.classification")


def load_dataset_from_directory(
    dataset_dir: str | Path,
    categories: list[str] | None = None,
) -> tuple[list[np.ndarray], list[int], list[str], dict[str, int]]:
    """Load labelled images arranged as dataset_dir/<category>/*.{jpg,jpeg,png,webp}."""
    root = Path(dataset_dir)
    if not root.exists():
        raise FileNotFoundError(f"Dataset directory not found: {root}")

    if categories is None:
        discovered = sorted(d.name for d in root.iterdir() if d.is_dir())
        categories = [c for c in MATERIAL_CATEGORIES if c in discovered] + [
            c for c in discovered if c not in MATERIAL_CATEGORIES
        ]

    images: list[np.ndarray] = []
    labels: list[int] = []
    distribution: dict[str, int] = {}

    for idx, cat in enumerate(categories):
        cat_dir = root / cat
        if not cat_dir.exists():
            distribution[cat] = 0
            continue
        files = sorted(
            p for p in cat_dir.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS
        )
        count = 0
        for file_path in files:
            try:
                rgb = load_image_rgb(file_path)
                images.append(rgb)
                labels.append(idx)
                count += 1
            except Exception as exc:
                logger.warning("Skipping unreadable dataset image %s: %s", file_path, exc)
        distribution[cat] = count

    return images, labels, categories, distribution


def _prepare_cnn_tensors(images: list[np.ndarray], size: int = 32) -> np.ndarray:
    tensors = []
    for rgb in images:
        resized = cv2.resize(rgb, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        norm = (resized - 0.5) * 2.0
        tensors.append(norm.transpose(2, 0, 1))  # CHW
    return np.stack(tensors, axis=0)


def _prepare_handcrafted_features(images: list[np.ndarray]) -> np.ndarray:
    rows = []
    for rgb in images:
        prep = preprocess_image(rgb, target_size=(128, 128), cnn_size=(64, 64))
        rows.append(extract_visual_features(prep))
    return np.vstack(rows)


def train_hybrid_cnn_classifier(
    dataset_dir: str | Path,
    version: str | None = None,
    epochs: int = 16,
    augment_copies: int = 2,
    test_size: float = 0.2,
    is_development_data: bool = False,
    dataset_source: str = "local_dataset",
    seed: int = 42,
) -> dict[str, Any]:
    """Train the local NumPy CNN + visual-descriptor ensemble material classifier.

    Both the CNN and the OpenCV-descriptor ensemble are genuinely trained on the
    provided local image dataset and evaluated on a held-out stratified split.
    """
    ensure_ml_directories()
    if version is None:
        version = f"cls-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"

    images, labels, class_names, distribution = load_dataset_from_directory(dataset_dir)
    if len(images) < max(12, len(class_names) * 2):
        raise ValueError(
            f"Insufficient dataset images ({len(images)}) across {len(class_names)} classes for training."
        )

    labels_arr = np.array(labels, dtype=np.int64)
    idx_all = np.arange(len(images))
    idx_train, idx_test = train_test_split(
        idx_all, test_size=test_size, random_state=seed, stratify=labels_arr
    )

    train_imgs = [images[i] for i in idx_train]
    train_lbls = [labels[i] for i in idx_train]
    test_imgs = [images[i] for i in idx_test]
    test_lbls = np.array([labels[i] for i in idx_test], dtype=np.int64)

    # Augment training split ONLY (no leakage into test set!)
    if augment_copies > 0:
        aug_train_imgs, aug_train_lbls = generate_augmented_batch(
            train_imgs, train_lbls, copies_per_image=augment_copies, seed=seed
        )
    else:
        aug_train_imgs, aug_train_lbls = train_imgs, train_lbls

    y_train_arr = np.array(aug_train_lbls, dtype=np.int64)

    # 1. Train pure NumPy CNN on 32x32 normalized CHW tensors
    cnn_size = 32
    x_train_cnn = _prepare_cnn_tensors(aug_train_imgs, size=cnn_size)
    x_test_cnn = _prepare_cnn_tensors(test_imgs, size=cnn_size)

    cnn_cfg = CNNConfig(
        input_size=cnn_size,
        conv1_filters=8,
        conv2_filters=16,
        kernel_size=3,
        hidden_dim=48,
        num_classes=len(class_names),
        learning_rate=0.008,
        seed=seed,
    )
    cnn = NumpyMaterialCNN(cnn_cfg)
    history = cnn.fit(
        x_train_cnn,
        y_train_arr,
        x_val=x_test_cnn,
        y_val=test_lbls,
        epochs=epochs,
        batch_size=16,
        seed=seed,
    )

    # 2. Extract visual features + CNN embeddings and train ensemble head
    x_train_vis = _prepare_handcrafted_features(aug_train_imgs)
    x_test_vis = _prepare_handcrafted_features(test_imgs)
    train_emb = cnn.extract_embeddings(x_train_cnn)
    test_emb = cnn.extract_embeddings(x_test_cnn)

    x_train_combined = np.hstack([x_train_vis, train_emb])
    x_test_combined = np.hstack([x_test_vis, test_emb])

    scaler = StandardScaler()
    x_train_scaled = scaler.fit_transform(x_train_combined)
    x_test_scaled = scaler.transform(x_test_combined)

    rf = RandomForestClassifier(
        n_estimators=180, max_depth=18, random_state=seed, class_weight="balanced", n_jobs=-1
    )
    rf.fit(x_train_scaled, y_train_arr)

    et = ExtraTreesClassifier(
        n_estimators=180, max_depth=20, random_state=seed, class_weight="balanced", n_jobs=-1
    )
    et.fit(x_train_scaled, y_train_arr)

    # Soft-voting ensemble combining CNN head (0.25) + RF (0.40) + ExtraTrees (0.35)
    p_cnn = cnn.predict_proba(x_test_cnn)
    p_rf = rf.predict_proba(x_test_scaled)
    p_et = et.predict_proba(x_test_scaled)
    blend_weights = {"cnn": 0.25, "random_forest": 0.40, "extra_trees": 0.35}
    p_blend = (
        blend_weights["cnn"] * p_cnn
        + blend_weights["random_forest"] * p_rf
        + blend_weights["extra_trees"] * p_et
    )
    y_pred_blend = np.argmax(p_blend, axis=1)
    y_pred_cnn = np.argmax(p_cnn, axis=1)

    metrics_blend = evaluate_classification(test_lbls, y_pred_blend, class_names, y_proba=p_blend)
    metrics_cnn = evaluate_classification(test_lbls, y_pred_cnn, class_names, y_proba=p_cnn)

    artifact_path = TRAINED_MODELS_DIR / f"{version}.joblib"
    bundle = {
        "version": version,
        "algorithm": "numpy_cnn_hybrid_ensemble",
        "class_names": class_names,
        "cnn_input_size": cnn_size,
        "cnn_state": cnn.to_state_dict(),
        "scaler": scaler,
        "rf": rf,
        "et": et,
        "blend_weights": blend_weights,
        "is_development_data": is_development_data,
        "dataset_source": dataset_source,
        "dataset_distribution": distribution,
        "training_history": history,
        "metrics": metrics_blend,
        "cnn_only_metrics": metrics_cnn,
        "available_backends": detect_available_dl_backends(),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    joblib.dump(bundle, artifact_path, compress=3)

    metrics_payload = {
        **metrics_blend,
        "cnn_only_accuracy": metrics_cnn["accuracy"],
        "cnn_only_f1_macro": metrics_cnn["f1_macro"],
        "training_history": history,
        "dataset_distribution": distribution,
        "augmented_train_count": int(len(aug_train_imgs)),
        "held_out_test_count": int(len(test_imgs)),
        "is_development_data": is_development_data,
        "dataset_source": dataset_source,
    }
    write_json(METRICS_DIR / f"{version}_classification.json", metrics_payload)

    register_model(
        task="classification",
        version=version,
        artifact_path=str(artifact_path),
        algorithm="NumPy CNN + OpenCV Descriptor Hybrid Ensemble",
        metrics=metrics_payload,
        dataset_source=dataset_source,
        is_development_data=is_development_data,
        set_active=True,
        extra={
            "class_names": class_names,
            "dataset_distribution": distribution,
            "blend_weights": blend_weights,
        },
    )

    return {
        "version": version,
        "artifact_path": str(artifact_path),
        "metrics": metrics_payload,
        "class_names": class_names,
    }
