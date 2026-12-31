"""Paper and cardboard visual grade cue helper."""

from __future__ import annotations

from ml_engine.classification.preprocessing import PreprocessedImage


def analyze_paper_stream(prep: PreprocessedImage) -> dict:
    hsv = prep.hsv
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    kraft_ratio = float(((h >= 10) & (h <= 28) & (s >= 35) & (s <= 170)).mean())
    bright_white = float(((s < 28) & (v > 190)).mean())
    if kraft_ratio > 0.30:
        hint = "cardboard"
    elif bright_white > 0.55:
        hint = "office_paper"
    else:
        hint = "mixed_paper"
    return {
        "category": "paper",
        "advisory_subtype": hint,
        "kraft_tone_ratio": round(kraft_ratio, 4),
        "bright_white_ratio": round(bright_white, 4),
        "moisture_disclaimer": "Exact fiber moisture (%) must be measured physically with a meter.",
    }
