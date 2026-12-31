"""Plastic-stream visual screening helper (advisory hints only)."""

from __future__ import annotations

import numpy as np

from ml_engine.classification.preprocessing import PreprocessedImage


def analyze_plastic_stream(prep: PreprocessedImage) -> dict:
    hsv = prep.hsv
    s, v = hsv[:, :, 1], hsv[:, :, 2]
    clear_ratio = float(((s < 38) & (v > 155)).mean())
    colored_opaque = float(((s > 75) & (v > 80)).mean())
    dark_ratio = float((v < 60).mean())
    if clear_ratio > 0.45:
        hint = "pet"
        note = "High clear/translucent surface ratio; verify PET (#1) stamp vs PVC (#3)."
    elif colored_opaque > 0.40:
        hint = "hdpe"
        note = "Opaque saturated polymer appearance; check HDPE (#2) or PP (#5) mold mark."
    elif dark_ratio > 0.50:
        hint = "mixed_plastic"
        note = "Dark polymer absorption limits optical resin sorting; manual verification required."
    else:
        hint = "pp"
        note = "Intermediate translucency; confirm resin code physically."
    return {
        "category": "plastic",
        "advisory_subtype": hint,
        "clear_surface_ratio": round(clear_ratio, 4),
        "opaque_color_ratio": round(colored_opaque, 4),
        "note": note,
        "requires_physical_resin_check": True,
    }
