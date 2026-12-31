"""Metal-stream chromatic and specular reflectance screening helper."""

from __future__ import annotations

from ml_engine.classification.preprocessing import PreprocessedImage


def analyze_metal_stream(prep: PreprocessedImage) -> dict:
    hsv = prep.hsv
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    copper_ratio = float(((h >= 5) & (h <= 20) & (s > 80) & (v > 75)).mean())
    brass_ratio = float(((h >= 21) & (h <= 34) & (s > 65) & (v > 85)).mean())
    bright_neutral = float(((s < 40) & (v > 145)).mean())
    if copper_ratio > 0.25:
        hint = "copper"
    elif brass_ratio > 0.25:
        hint = "brass"
    elif bright_neutral > 0.50:
        hint = "aluminium"
    else:
        hint = "steel"
    return {
        "category": "metals",
        "advisory_subtype": hint,
        "copper_hue_ratio": round(copper_ratio, 4),
        "brass_hue_ratio": round(brass_ratio, 4),
        "bright_neutral_ratio": round(bright_neutral, 4),
        "recommended_verification": "Confirm ferrous vs non-ferrous with magnet test before pricing.",
    }
