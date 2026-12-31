"""Local sample dataset generator for development training and pipeline verification.

IMPORTANT:
Images and tabular valuation rows generated here are EXPLICITLY LABELED as
synthetic development data (`is_development_data=True`) so the platform never
misrepresents synthetic metrics as real-world market prices or production CNN accuracy.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pandas as pd

from ml_engine.utils.config import (
    DATASETS_DIR,
    DEFAULT_PROCESSING_COST_PER_KG,
    DEFAULT_REFERENCE_RATES,
    MATERIAL_CATEGORIES,
    MATERIAL_SUBTYPES,
    ensure_ml_directories,
)


def _render_material_texture(category: str, size: int, rng: np.random.Generator) -> np.ndarray:
    """Create visually distinct synthetic material texture patches for dev CNN verification."""
    img = np.zeros((size, size, 3), dtype=np.uint8)
    if category == "plastic":
        # Translucent cool cyan/clear/white polymer bottle silhouettes with specular streaks
        base = np.array([rng.integers(155, 225), rng.integers(190, 235), rng.integers(205, 245)], dtype=np.uint8)
        img[:] = base
        for _ in range(rng.integers(3, 7)):
            x0, y0 = int(rng.integers(5, size - 25)), int(rng.integers(5, size - 25))
            x1, y1 = x0 + int(rng.integers(18, 45)), y0 + int(rng.integers(24, 52))
            color = tuple(int(c) for c in rng.integers(180, 255, size=3))
            cv2.rectangle(img, (x0, y0), (min(x1, size - 1), min(y1, size - 1)), color, -1)
            cv2.line(img, (x0 + 4, y0), (x0 + 4, min(y1, size - 1)), (250, 253, 255), 2)
    elif category == "metals":
        # High-contrast brushed metallic / copper / aluminium sheen
        if rng.random() < 0.45:
            # Copper/brass tone
            base = np.array([rng.integers(175, 225), rng.integers(95, 145), rng.integers(45, 85)], dtype=np.uint8)
        else:
            # Aluminium/steel tone
            val = int(rng.integers(135, 200))
            base = np.array([val, val + 2, val + 5], dtype=np.uint8)
        img[:] = base
        for y in range(0, size, 2):
            delta = int(rng.integers(-28, 29))
            img[y : y + 1, :] = np.clip(img[y : y + 1, :].astype(np.int16) + delta, 0, 255).astype(np.uint8)
        for _ in range(rng.integers(2, 5)):
            cx, cy = int(rng.integers(15, size - 15)), int(rng.integers(15, size - 15))
            cv2.circle(img, (cx, cy), int(rng.integers(10, 26)), (235, 235, 240), 2)
    elif category == "paper":
        # Warm kraft cardboard flutes / recycled fiber texture
        base = np.array([rng.integers(162, 205), rng.integers(126, 162), rng.integers(85, 120)], dtype=np.uint8)
        img[:] = base
        for x in range(0, size, int(rng.integers(5, 9))):
            shade = int(rng.integers(-22, 16))
            img[:, x : x + 2] = np.clip(img[:, x : x + 2].astype(np.int16) + shade, 0, 255).astype(np.uint8)
        noise = rng.normal(0, 7, size=img.shape)
        img = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    elif category == "glass":
        # Clear / forest-green / amber cullet refraction triangles
        tint = rng.choice(["green", "amber", "clear"])
        if tint == "green":
            base = np.array([rng.integers(38, 78), rng.integers(110, 165), rng.integers(68, 108)], dtype=np.uint8)
        elif tint == "amber":
            base = np.array([rng.integers(120, 168), rng.integers(72, 110), rng.integers(25, 55)], dtype=np.uint8)
        else:
            base = np.array([rng.integers(170, 205), rng.integers(195, 225), rng.integers(195, 220)], dtype=np.uint8)
        img[:] = base
        for _ in range(rng.integers(5, 10)):
            pts = rng.integers(0, size, size=(3, 2)).astype(np.int32)
            col = tuple(int(np.clip(int(c) + int(rng.integers(20, 65)), 0, 255)) for c in base)
            cv2.fillPoly(img, [pts], col)
            cv2.polylines(img, [pts], True, (240, 250, 245), 1)
    elif category == "electronic_waste":
        # Dark emerald PCB with crisp orthogonal gold/copper traces & IC packages
        base = np.array([rng.integers(14, 34), rng.integers(68, 106), rng.integers(42, 68)], dtype=np.uint8)
        img[:] = base
        for _ in range(rng.integers(8, 15)):
            y = int(rng.integers(4, size - 4))
            cv2.line(img, (0, y), (size, y), (186, 162, 68), 1)
            x = int(rng.integers(4, size - 4))
            cv2.line(img, (x, 0), (x, size), (170, 148, 56), 1)
        for _ in range(rng.integers(3, 6)):
            x0, y0 = int(rng.integers(8, size - 24)), int(rng.integers(8, size - 24))
            cv2.rectangle(img, (x0, y0), (x0 + 18, y0 + 14), (24, 26, 28), -1)
            cv2.circle(img, (x0 + 4, y0 + 4), 2, (218, 188, 92), -1)
    else:
        # Other recyclables: mottled organic/rubber/textile weave
        base = np.array([rng.integers(72, 118), rng.integers(68, 108), rng.integers(58, 98)], dtype=np.uint8)
        img[:] = base
        for y in range(0, size, 6):
            for x in range(0, size, 6):
                if (x // 6 + y // 6) % 2 == 0:
                    cv2.rectangle(img, (x, y), (x + 5, y + 5), tuple(int(np.clip(c + 24, 0, 255)) for c in base), -1)
        noise = rng.normal(0, 11, size=img.shape)
        img = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)

    # Mild blur + noise for realism
    if rng.random() < 0.4:
        img = cv2.GaussianBlur(img, (3, 3), 0.7)
    return img


def generate_development_image_dataset(
    output_dir: str | Path | None = None,
    images_per_class: int = 24,
    size: int = 128,
    seed: int = 42,
) -> dict[str, Any]:
    """Generate a compact local sample image dataset strictly for development testing."""
    ensure_ml_directories()
    root = Path(output_dir) if output_dir else DATASETS_DIR / "sample_images"
    rng = np.random.default_rng(seed)
    counts: dict[str, int] = {}

    for cat in MATERIAL_CATEGORIES:
        cat_dir = root / cat
        cat_dir.mkdir(parents=True, exist_ok=True)
        for idx in range(images_per_class):
            rgb = _render_material_texture(cat, size=size, rng=rng)
            bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
            cv2.imwrite(str(cat_dir / f"dev_{cat}_{idx:03d}.png"), bgr)
        counts[cat] = images_per_class

    return {
        "dataset_dir": str(root),
        "images_per_class": images_per_class,
        "total_images": sum(counts.values()),
        "counts": counts,
        "is_development_data": True,
        "notice": "Synthetic texture images generated locally strictly for development pipeline verification.",
    }


def generate_synthetic_valuation_dataset(
    output_path: str | Path | None = None,
    n_samples: int = 2400,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate clearly labelled synthetic valuation training dataset using domain formulas."""
    ensure_ml_directories()
    rng = np.random.default_rng(seed)
    rows: list[dict[str, Any]] = []

    category_codes = MATERIAL_CATEGORIES
    for _ in range(n_samples):
        category = str(rng.choice(category_codes))
        subtypes = MATERIAL_SUBTYPES[category]
        subtype = str(subtypes[int(rng.integers(0, len(subtypes)))][0])

        weight_kg = float(np.round(np.exp(rng.uniform(np.log(0.5), np.log(800.0))), 2))
        quality_score = float(np.round(np.clip(rng.normal(68.0, 19.0), 5.0, 100.0), 2))
        contamination_pct = float(
            np.round(np.clip(100.0 - quality_score + rng.normal(0.0, 9.0), 0.0, 85.0), 2)
        )
        base_rate = DEFAULT_REFERENCE_RATES[subtype]
        # Slight realistic local rate variation around baseline (±18%)
        admin_rate_per_kg = float(np.round(base_rate * rng.uniform(0.82, 1.18), 4))

        recovery_efficiency = float(
            np.round(np.clip(0.45 + 0.50 * (quality_score / 100.0) + rng.normal(0.0, 0.03), 0.12, 0.98), 4)
        )
        recoverable_pct = float(
            np.round(np.clip((100.0 - contamination_pct) * recovery_efficiency, 2.0, 98.5), 2)
        )
        recoverable_weight_kg = weight_kg * (recoverable_pct / 100.0)

        # Quality rate multiplier curve (smooth, reflecting grading tiers)
        quality_multiplier = float(np.clip(0.18 + 0.86 * (quality_score / 100.0), 0.10, 1.04))
        quality_adjusted_rate = admin_rate_per_kg * quality_multiplier

        # Economies of scale on processing cost per kg
        base_proc_cost = DEFAULT_PROCESSING_COST_PER_KG[category]
        scale_factor = float(np.clip(1.0 - 0.18 * np.log10(max(weight_kg, 1.0)), 0.58, 1.15))
        contam_surcharge = 1.0 + (contamination_pct / 100.0) * 0.65
        processing_cost_per_kg = float(np.round(base_proc_cost * scale_factor * contam_surcharge, 4))
        processing_cost = weight_kg * processing_cost_per_kg

        gross_value = recoverable_weight_kg * quality_adjusted_rate
        # Add realistic ±4% local lot variance
        noise_factor = float(rng.normal(1.0, 0.04))
        net_recovery_value = max(0.0, gross_value * noise_factor - processing_cost)

        rows.append(
            {
                "category": category,
                "subtype": subtype,
                "weight_kg": weight_kg,
                "quality_score": quality_score,
                "contamination_pct": contamination_pct,
                "recoverable_pct": recoverable_pct,
                "recovery_efficiency": recovery_efficiency,
                "admin_rate_per_kg": admin_rate_per_kg,
                "processing_cost_per_kg": processing_cost_per_kg,
                "processing_cost": round(processing_cost, 4),
                "recoverable_weight_kg": round(recoverable_weight_kg, 4),
                "quality_adjusted_rate": round(quality_adjusted_rate, 4),
                "gross_value": round(gross_value, 4),
                "net_recovery_value": round(net_recovery_value, 4),
                "is_synthetic": True,
            }
        )

    df = pd.DataFrame(rows)
    target_path = Path(output_path) if output_path else DATASETS_DIR / "synthetic_valuation_data.csv"
    target_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(target_path, index=False)
    return df
