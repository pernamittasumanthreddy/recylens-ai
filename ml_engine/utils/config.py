"""Centralized configuration for RecycLens AI ML Engine."""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
ML_ROOT = Path(__file__).resolve().parent

DATASETS_DIR = Path(os.environ.get("ML_DATASETS_ROOT", ML_ROOT / "datasets"))
TRAINED_MODELS_DIR = Path(os.environ.get("ML_ARTIFACTS_ROOT", ML_ROOT / "trained_models"))
EXPERIMENTS_DIR = ML_ROOT / "experiments"
METRICS_DIR = ML_ROOT / "metrics"
REGISTRY_PATH = TRAINED_MODELS_DIR / "registry.json"

SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
DEFAULT_IMAGE_SIZE = (128, 128)
CNN_IMAGE_SIZE = (64, 64)
MAX_IMAGE_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB

MATERIAL_CATEGORIES = [
    "plastic",
    "metals",
    "paper",
    "glass",
    "electronic_waste",
    "other_recyclables",
]

CATEGORY_DISPLAY_NAMES = {
    "plastic": "Plastic",
    "metals": "Metals",
    "paper": "Paper & Cardboard",
    "glass": "Glass",
    "electronic_waste": "Electronic Waste",
    "other_recyclables": "Other Recyclables",
}

MATERIAL_SUBTYPES = {
    "plastic": [
        ("pet", "PET (Polyethylene Terephthalate)"),
        ("hdpe", "HDPE (High-Density Polyethylene)"),
        ("pvc", "PVC (Polyvinyl Chloride)"),
        ("ldpe", "LDPE (Low-Density Polyethylene)"),
        ("pp", "PP (Polypropylene)"),
        ("ps", "PS (Polystyrene)"),
        ("mixed_plastic", "Mixed Plastics"),
    ],
    "metals": [
        ("aluminium", "Aluminium"),
        ("copper", "Copper"),
        ("iron", "Iron"),
        ("steel", "Steel"),
        ("brass", "Brass"),
        ("other_metal", "Other Recyclable Metals"),
    ],
    "paper": [
        ("newspaper", "Newspaper"),
        ("cardboard", "Cardboard"),
        ("office_paper", "Office Paper"),
        ("mixed_paper", "Mixed Paper"),
        ("packaging_paper", "Packaging Paper"),
    ],
    "glass": [
        ("clear_glass", "Clear Glass"),
        ("green_glass", "Green Glass"),
        ("brown_glass", "Brown Glass"),
        ("mixed_glass", "Mixed Glass"),
    ],
    "electronic_waste": [
        ("circuit_board", "Circuit Boards (PCB)"),
        ("electronic_components", "Electronic Components"),
        ("cables", "Cables & Wiring"),
        ("computer_parts", "Computer Parts"),
        ("small_devices", "Small Electronic Devices"),
    ],
    "other_recyclables": [
        ("textiles", "Textiles"),
        ("rubber", "Rubber"),
        ("batteries", "Batteries"),
        ("organic_recyclable", "Organic Recyclable Waste"),
    ],
}

ALL_SUBTYPE_CODES = [code for subs in MATERIAL_SUBTYPES.values() for code, _ in subs]

SUBTYPE_TO_CATEGORY = {
    code: cat for cat, subs in MATERIAL_SUBTYPES.items() for code, _ in subs
}

# Default reference baseline rates (USD/kg) stored in DB as editable admin rates.
# Clearly labeled as illustrative baseline rates, NOT live external market prices.
DEFAULT_REFERENCE_RATES = {
    "pet": 0.42,
    "hdpe": 0.56,
    "pvc": 0.18,
    "ldpe": 0.30,
    "pp": 0.38,
    "ps": 0.14,
    "mixed_plastic": 0.16,
    "aluminium": 1.48,
    "copper": 7.65,
    "iron": 0.24,
    "steel": 0.31,
    "brass": 4.95,
    "other_metal": 0.85,
    "newspaper": 0.11,
    "cardboard": 0.15,
    "office_paper": 0.22,
    "mixed_paper": 0.09,
    "packaging_paper": 0.13,
    "clear_glass": 0.08,
    "green_glass": 0.05,
    "brown_glass": 0.06,
    "mixed_glass": 0.04,
    "circuit_board": 11.50,
    "electronic_components": 6.20,
    "cables": 3.40,
    "computer_parts": 4.80,
    "small_devices": 2.90,
    "textiles": 0.26,
    "rubber": 0.19,
    "batteries": 1.85,
    "organic_recyclable": 0.05,
}

# Typical processing cost per kg (USD/kg) for local estimation baseline.
DEFAULT_PROCESSING_COST_PER_KG = {
    "plastic": 0.10,
    "metals": 0.16,
    "paper": 0.05,
    "glass": 0.03,
    "electronic_waste": 0.85,
    "other_recyclables": 0.12,
}

QUALITY_GRADES = [
    ("premium", 85, 100, 1.00),
    ("good", 70, 84, 0.88),
    ("average", 50, 69, 0.72),
    ("low", 25, 49, 0.48),
    ("rejected", 0, 24, 0.10),
]

CONFIDENCE_THRESHOLDS = {
    "high": 0.75,
    "moderate": 0.50,
    "low": 0.30,
}

UNIT_CONVERSION_TO_KG = {
    "g": 0.001,
    "kg": 1.0,
    "t": 1000.0,
    "tonne": 1000.0,
    "tonnes": 1000.0,
    "metric_tonne": 1000.0,
}


def ensure_ml_directories() -> None:
    """Create all local ML directories if they do not exist."""
    for path in (DATASETS_DIR, TRAINED_MODELS_DIR, EXPERIMENTS_DIR, METRICS_DIR):
        path.mkdir(parents=True, exist_ok=True)
