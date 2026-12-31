"""Material quality feature extraction from preprocessed imagery.

Note: Visual indicators provide approximate screening estimates only and cannot
measure chemical purity, exact moisture percentage, or internal composition.
"""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np

from ml_engine.classification.preprocessing import PreprocessedImage


def extract_quality_visual_features(prep: PreprocessedImage) -> dict[str, Any]:
    """Compute interpretable visual surface metrics for quality screening."""
    hsv = prep.hsv
    gray = prep.gray
    lab = prep.lab

    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    # 1. Surface dirt/dark-patch indicator (brownish/muddy low-luminance regions)
    dark_blotch_ratio = float(((v < 70) & (s > 30)).mean())
    brown_residue_ratio = float(((h >= 8) & (h <= 25) & (s >= 45) & (v >= 35) & (v <= 140)).mean())
    dirt_indicator = float(np.clip((dark_blotch_ratio * 0.65 + brown_residue_ratio * 0.35) * 180.0, 0.0, 100.0))

    # 2. Color uniformity / potential visible mixture of materials (spatial patch entropy)
    small_hsv = cv2.resize(hsv, (16, 16), interpolation=cv2.INTER_AREA)
    hue_hist, _ = np.histogram(small_hsv[:, :, 0], bins=12, range=(0, 180))
    hue_probs = hue_hist.astype(np.float64) / (hue_hist.sum() + 1e-8)
    hue_entropy = float(-np.sum(hue_probs * np.log2(hue_probs + 1e-12)) / np.log2(12.0))
    mixture_indicator = float(np.clip(hue_entropy * 100.0, 0.0, 100.0))

    # 3. Surface damage / jagged edges / tear density via Canny & Laplacian variance
    edges = cv2.Canny(gray, 80, 180)
    edge_density = float((edges > 0).mean())
    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    damage_indicator = float(np.clip(edge_density * 220.0 + min(lap_var / 60.0, 30.0), 0.0, 100.0))

    # 4. Moisture sheen proxy (localized high-brightness low-saturation reflections)
    sheen_ratio = float(((v > 228) & (s < 42)).mean())
    moisture_proxy = float(np.clip(sheen_ratio * 280.0, 0.0, 100.0))

    # 5. Surface cleanliness & brightness uniformity (LAB L channel std)
    l_std = float(lab[:, :, 0].std())
    uniformity_score = float(np.clip(100.0 - (l_std / 85.0) * 60.0 - (hue_entropy * 25.0), 10.0, 100.0))

    return {
        "dirt_indicator": round(dirt_indicator, 2),
        "mixture_indicator": round(mixture_indicator, 2),
        "damage_indicator": round(damage_indicator, 2),
        "moisture_proxy": round(moisture_proxy, 2),
        "surface_uniformity": round(uniformity_score, 2),
        "edge_density": round(edge_density, 4),
        "hue_entropy": round(hue_entropy, 4),
        "specular_sheen_ratio": round(sheen_ratio, 4),
        "sharpness_laplacian_var": round(lap_var, 2),
        "is_visual_estimate_only": True,
    }
