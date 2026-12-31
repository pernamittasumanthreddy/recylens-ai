"""Local inference engine for recyclable material classification."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import cv2
import joblib
import numpy as np

from ml_engine.classification.feature_extractor import extract_visual_features
from ml_engine.classification.numpy_cnn import NumpyMaterialCNN
from ml_engine.classification.preprocessing import PreprocessedImage, preprocess_image
from ml_engine.utils.config import (
    CATEGORY_DISPLAY_NAMES,
    CONFIDENCE_THRESHOLDS,
    MATERIAL_SUBTYPES,
)
from ml_engine.utils.registry import get_active_model_entry

logger = logging.getLogger("recyclens.ml.predict")

_MODEL_CACHE: dict[str, dict[str, Any]] = {}


def clear_classifier_cache() -> None:
    _MODEL_CACHE.clear()


def load_active_classifier() -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Load the active classification model bundle from the local registry."""
    entry = get_active_model_entry("classification")
    if not entry:
        return None, None
    artifact_path = Path(entry["artifact_path"])
    if not artifact_path.exists():
        logger.warning("Registered classifier artifact missing: %s", artifact_path)
        return None, entry
    cache_key = str(artifact_path)
    if cache_key not in _MODEL_CACHE:
        _MODEL_CACHE[cache_key] = joblib.load(artifact_path)
    return _MODEL_CACHE[cache_key], entry


def _suggest_subtype_hint(category: str, prep: PreprocessedImage) -> tuple[str, str]:
    """Heuristic subtype suggestion clearly marked as an advisory hint, not CNN certainty."""
    hsv = prep.hsv
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    mean_v = float(v.mean())
    mean_s = float(s.mean())
    green_frac = float(((h >= 38) & (h <= 85) & (s > 45)).mean())
    brown_frac = float(((h >= 8) & (h <= 26) & (s > 40)).mean())
    copper_frac = float(((h >= 5) & (h <= 22) & (s > 85) & (v > 90)).mean())
    low_sat = float((s < 35).mean())

    if category == "plastic":
        if mean_v > 165 and low_sat > 0.45:
            return "pet", "Clear/high-brightness polymer cue suggests PET (verify resin code #1)"
        if mean_s > 65 and mean_v > 110:
            return "hdpe", "Opaque colored polymer cue suggests HDPE (verify resin code #2)"
        return "mixed_plastic", "Insufficient visual cues to distinguish resin code reliably"
    if category == "metals":
        if copper_frac > 0.22:
            return "copper", "Warm orange-red metallic hue cue suggests Copper"
        if brown_frac > 0.25 and mean_s > 55 and mean_v > 100:
            return "brass", "Yellow-gold metallic hue cue suggests Brass"
        if mean_v > 155 and low_sat > 0.50:
            return "aluminium", "Bright neutral metallic reflectance suggests Aluminium"
        return "steel", "Dark/grey metallic tone suggests Steel or Iron (confirm via magnet test)"
    if category == "paper":
        if brown_frac > 0.30:
            return "cardboard", "Warm kraft tone suggests Corrugated Cardboard"
        if mean_v > 180 and low_sat > 0.65:
            return "office_paper", "High-brightness neutral sheet tone suggests Office Paper"
        return "mixed_paper", "Mixed fiber/print surface suggests Mixed Paper"
    if category == "glass":
        if green_frac > 0.25:
            return "green_glass", "Green tint detected"
        if brown_frac > 0.22:
            return "brown_glass", "Amber/brown tint detected"
        if low_sat > 0.55 and mean_v > 125:
            return "clear_glass", "Clear/neutral glass reflectance detected"
        return "mixed_glass", "Mixed glass color hues detected"
    if category == "electronic_waste":
        if green_frac > 0.20:
            return "circuit_board", "Green solder-mask trace signature suggests Circuit Board (PCB)"
        if copper_frac > 0.12:
            return "cables", "Visible insulated/copper strand tone suggests Cables"
        return "electronic_components", "Mixed electronic assembly signature"
    default_sub = MATERIAL_SUBTYPES.get(category, [("other", "Other")])[0][0]
    return default_sub, "General visual category estimate — manual subtype verification recommended"


def _confidence_band(conf: float) -> str:
    if conf >= CONFIDENCE_THRESHOLDS["high"]:
        return "high"
    if conf >= CONFIDENCE_THRESHOLDS["moderate"]:
        return "moderate"
    return "low"


def predict_material(
    image_source: str | Path | np.ndarray,
    preprocessed: PreprocessedImage | None = None,
) -> dict[str, Any]:
    """Run local classification inference and return transparent class probabilities."""
    prep = preprocessed if preprocessed is not None else preprocess_image(image_source)
    bundle, entry = load_active_classifier()

    if bundle is None:
        return {
            "status": "model_untrained",
            "predicted_category": None,
            "display_name": "Model Not Trained",
            "suggested_subtype": None,
            "subtype_note": "No trained classification model is currently registered locally.",
            "confidence": 0.0,
            "confidence_band": "none",
            "uncertainty_warning": True,
            "uncertainty_message": (
                "No trained CNN model artifact was found. Train a model in Model Intelligence "
                "or run scripts/train_all_models.py to enable local predictions."
            ),
            "probabilities": {},
            "model_version": None,
            "algorithm": None,
            "is_development_model": False,
            "image_diagnostics": prep.metadata,
        }

    class_names: list[str] = bundle["class_names"]
    cnn_size = int(bundle.get("cnn_input_size", 32))
    cnn_img = cv2.resize(prep.rgb_uint8, (cnn_size, cnn_size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    cnn_input = ((cnn_img - 0.5) * 2.0).transpose(2, 0, 1)[None, ...]

    cnn = NumpyMaterialCNN.from_state_dict(bundle["cnn_state"])
    p_cnn = cnn.predict_proba(cnn_input)
    cnn_emb = cnn.extract_embeddings(cnn_input)

    vis_vec = extract_visual_features(prep)[None, ...]
    combined = np.hstack([vis_vec, cnn_emb])
    scaled = bundle["scaler"].transform(combined)

    p_rf = bundle["rf"].predict_proba(scaled)
    p_et = bundle["et"].predict_proba(scaled)

    weights = bundle.get("blend_weights", {"cnn": 0.25, "random_forest": 0.40, "extra_trees": 0.35})
    p_blend = (
        weights["cnn"] * p_cnn
        + weights["random_forest"] * p_rf
        + weights["extra_trees"] * p_et
    )[0]

    # Normalize safely
    p_blend = p_blend / (p_blend.sum() + 1e-12)
    top_idx = int(np.argmax(p_blend))
    top_category = class_names[top_idx]
    confidence = float(p_blend[top_idx])
    band = _confidence_band(confidence)

    probabilities = {
        cat: round(float(prob), 4)
        for cat, prob in sorted(zip(class_names, p_blend), key=lambda x: x[1], reverse=True)
    }
    component_predictions = {
        "cnn_top": class_names[int(np.argmax(p_cnn[0]))],
        "cnn_confidence": round(float(np.max(p_cnn[0])), 4),
        "random_forest_top": class_names[int(np.argmax(p_rf[0]))],
        "random_forest_confidence": round(float(np.max(p_rf[0])), 4),
        "extra_trees_top": class_names[int(np.argmax(p_et[0]))],
        "extra_trees_confidence": round(float(np.max(p_et[0])), 4),
    }

    subtype, subtype_note = _suggest_subtype_hint(top_category, prep)
    is_dev = bool(bundle.get("is_development_data", False))

    uncertainty_messages: list[str] = []
    if band != "high":
        uncertainty_messages.append(
            f"Prediction confidence ({confidence * 100:.1f}%) is {band}; please verify material category manually."
        )
    if prep.metadata.get("low_light_warning"):
        uncertainty_messages.append("Low image brightness detected; retake photo under brighter lighting.")
    if prep.metadata.get("blur_warning"):
        uncertainty_messages.append("Image appears slightly blurry; sharper imagery improves accuracy.")
    if is_dev:
        uncertainty_messages.append(
            "Active model was trained on bundled development sample data. Replace with labelled real photographs for production grading."
        )

    return {
        "status": "success",
        "predicted_category": top_category,
        "display_name": CATEGORY_DISPLAY_NAMES.get(top_category, top_category.replace("_", " ").title()),
        "suggested_subtype": subtype,
        "subtype_note": subtype_note,
        "confidence": round(confidence, 4),
        "confidence_band": band,
        "uncertainty_warning": bool(uncertainty_messages),
        "uncertainty_message": " ".join(uncertainty_messages) if uncertainty_messages else "",
        "probabilities": probabilities,
        "component_predictions": component_predictions,
        "model_version": bundle.get("version") or (entry["version"] if entry else None),
        "algorithm": bundle.get("algorithm", "numpy_cnn_hybrid_ensemble"),
        "is_development_model": is_dev,
        "image_diagnostics": prep.metadata,
    }
