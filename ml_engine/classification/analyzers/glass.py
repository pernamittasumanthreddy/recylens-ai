"""Glass cullet color-sorting visual analyzer."""

from __future__ import annotations

from ml_engine.classification.preprocessing import PreprocessedImage


def analyze_glass_stream(prep: PreprocessedImage) -> dict:
    hsv = prep.hsv
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    green = float(((h >= 36) & (h <= 88) & (s > 40)).mean())
    amber = float(((h >= 8) & (h <= 26) & (s > 55)).mean())
    clear = float(((s < 35) & (v > 120)).mean())
    if green > 0.30 and green > amber:
        hint = "green_glass"
    elif amber > 0.30:
        hint = "brown_glass"
    elif clear > 0.50:
        hint = "clear_glass"
    else:
        hint = "mixed_glass"
    return {
        "category": "glass",
        "advisory_subtype": hint,
        "green_ratio": round(green, 4),
        "amber_ratio": round(amber, 4),
        "clear_ratio": round(clear, 4),
        "csp_warning": "Visually inspect for ceramics, stones, or porcelain before remelting.",
    }
