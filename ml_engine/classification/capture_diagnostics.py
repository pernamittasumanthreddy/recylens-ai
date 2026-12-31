"""Image capture readiness diagnostics for reliable CNN inference."""

from __future__ import annotations

from ml_engine.classification.preprocessing import PreprocessedImage


def score_capture_quality(prep: PreprocessedImage) -> dict:
    meta = prep.metadata
    brightness = float(meta.get("mean_brightness", 128.0))
    contrast = float(meta.get("contrast_std", 40.0))
    sharpness = float(meta.get("sharpness_laplacian_var", 100.0))

    score = 100.0
    tips: list[str] = []
    if brightness < 50:
        score -= 30.0
        tips.append("Increase lighting; image is underexposed.")
    elif brightness > 220:
        score -= 20.0
        tips.append("Reduce direct glare; image appears overexposed.")
    if sharpness < 35:
        score -= 30.0
        tips.append("Hold camera steady to improve focus clarity.")
    if contrast < 18:
        score -= 15.0
        tips.append("Frame material against a contrasting background.")

    bounded = round(max(0.0, min(100.0, score)), 1)
    return {
        "capture_score": bounded,
        "ready_for_inference": bounded >= 55.0,
        "tips": tips,
    }
