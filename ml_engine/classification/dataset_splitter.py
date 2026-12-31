"""Stratified dataset splitting with SHA-256 duplicate leakage prevention."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from ml_engine.utils.config import SUPPORTED_IMAGE_EXTENSIONS
from ml_engine.utils.registry import sha256_file


def build_stratified_split_manifest(
    dataset_dir: str | Path,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42,
) -> dict[str, Any]:
    root = Path(dataset_dir)
    if not root.exists():
        raise FileNotFoundError(f"Dataset directory not found: {root}")
    if abs((train_ratio + val_ratio + test_ratio) - 1.0) > 1e-6:
        raise ValueError("train_ratio + val_ratio + test_ratio must sum to 1.0.")

    rng = np.random.default_rng(seed)
    seen_hashes: dict[str, str] = {}
    duplicates: list[dict[str, str]] = []
    by_class: dict[str, list[str]] = defaultdict(list)

    for cat_dir in sorted(d for d in root.iterdir() if d.is_dir()):
        for fpath in sorted(cat_dir.iterdir()):
            if not fpath.is_file() or fpath.suffix.lower() not in SUPPORTED_IMAGE_EXTENSIONS:
                continue
            digest = sha256_file(fpath)
            if digest in seen_hashes:
                duplicates.append({"duplicate": str(fpath), "original": seen_hashes[digest]})
                continue
            seen_hashes[digest] = str(fpath)
            by_class[cat_dir.name].append(str(fpath))

    splits: dict[str, list[dict[str, str]]] = {"train": [], "val": [], "test": []}
    for cls_name, paths in sorted(by_class.items()):
        arr = list(paths)
        rng.shuffle(arr)
        n = len(arr)
        n_train = max(1, int(round(n * train_ratio))) if n >= 3 else n
        n_val = max(1, int(round(n * val_ratio))) if n - n_train >= 2 else 0
        for p in arr[:n_train]:
            splits["train"].append({"path": p, "label": cls_name})
        for p in arr[n_train : n_train + n_val]:
            splits["val"].append({"path": p, "label": cls_name})
        for p in arr[n_train + n_val :]:
            splits["test"].append({"path": p, "label": cls_name})

    return {
        "dataset_dir": str(root),
        "seed": seed,
        "unique_images": len(seen_hashes),
        "duplicate_count": len(duplicates),
        "duplicates": duplicates,
        "counts": {k: len(v) for k, v in splits.items()},
        "splits": splits,
    }
