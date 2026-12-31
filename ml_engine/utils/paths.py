"""Canonical path resolution helpers for the RecycLens AI local ML engine."""

from __future__ import annotations

from pathlib import Path

ML_ENGINE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = ML_ENGINE_DIR.parent


def resolve_ml_dir(subdir: str, create: bool = False) -> Path:
    """Resolve a subdirectory directly under ml_engine/ preventing path traversal."""
    candidate = (ML_ENGINE_DIR / subdir).resolve()
    if not str(candidate).startswith(str(ML_ENGINE_DIR.resolve())):
        raise ValueError(f"Unsafe ML directory path: {subdir}")
    if create:
        candidate.mkdir(parents=True, exist_ok=True)
    return candidate


def list_artifact_files(directory: Path, suffixes: tuple[str, ...] = (".joblib", ".pt", ".h5")) -> list[Path]:
    if not directory.exists():
        return []
    return sorted(p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in suffixes)
