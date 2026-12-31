"""File hashing, JSON persistence, and local model registry utilities."""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ml_engine.utils.config import REGISTRY_PATH, ensure_ml_directories

logger = logging.getLogger("recyclens.ml")


def sha256_file(path: str | Path, chunk_size: int = 65536) -> str:
    """Compute SHA-256 digest of a file for duplicate detection and integrity."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    """Compute SHA-256 digest of raw bytes."""
    return hashlib.sha256(data).hexdigest()


def read_json(path: str | Path, default: Any = None) -> Any:
    """Safely read JSON from disk."""
    p = Path(path)
    if not p.exists():
        return default
    with open(p, "r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: str | Path, payload: Any, indent: int = 2) -> Path:
    """Atomically write JSON to disk."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = p.with_suffix(p.suffix + ".tmp")
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=indent, default=str)
    tmp_path.replace(p)
    return p


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_registry() -> dict[str, Any]:
    ensure_ml_directories()
    data = read_json(REGISTRY_PATH, default=None)
    if not isinstance(data, dict):
        data = {
            "schema_version": "1.0",
            "classification": {"active_version": None, "models": []},
            "regression": {"active_version": None, "models": []},
        }
    return data


def save_registry(registry: dict[str, Any]) -> None:
    ensure_ml_directories()
    write_json(REGISTRY_PATH, registry)


def register_model(
    task: str,
    version: str,
    artifact_path: str,
    algorithm: str,
    metrics: dict[str, Any],
    dataset_source: str,
    is_development_data: bool,
    set_active: bool = True,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Register a locally trained model artifact in registry.json."""
    if task not in ("classification", "regression"):
        raise ValueError(f"Unsupported model task: {task}")
    registry = load_registry()
    entry = {
        "version": version,
        "artifact_path": str(artifact_path),
        "algorithm": algorithm,
        "metrics": metrics,
        "dataset_source": dataset_source,
        "is_development_data": bool(is_development_data),
        "registered_at": utc_now_iso(),
        "extra": extra or {},
    }
    models = [m for m in registry[task]["models"] if m.get("version") != version]
    models.append(entry)
    registry[task]["models"] = models
    if set_active:
        registry[task]["active_version"] = version
    save_registry(registry)
    logger.info("Registered %s model version=%s algorithm=%s active=%s", task, version, algorithm, set_active)
    return entry


def get_active_model_entry(task: str) -> dict[str, Any] | None:
    registry = load_registry()
    bucket = registry.get(task, {})
    active = bucket.get("active_version")
    if not active:
        return None
    for entry in bucket.get("models", []):
        if entry.get("version") == active:
            return entry
    return None
