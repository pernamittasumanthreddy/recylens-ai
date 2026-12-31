"""Strict image validation guards for material upload endpoints."""

from __future__ import annotations

from io import BytesIO

from PIL import Image

MAX_PIXEL_COUNT = 24_000_000  # Defend against image decompression bombs
MIN_DIMENSION = 16

MAGIC_SIGNATURES = {
    b"\xff\xd8\xff": "jpeg",
    b"\x89PNG\r\n\x1a\n": "png",
    b"RIFF": "webp",
}


def detect_magic_format(header: bytes) -> str | None:
    for sig, fmt in MAGIC_SIGNATURES.items():
        if header.startswith(sig):
            if fmt == "webp" and len(header) >= 12 and header[8:12] != b"WEBP":
                return None
            return fmt
    return None


def validate_image_bytes(raw: bytes, filename: str, max_bytes: int = 15 * 1024 * 1024) -> dict:
    """Validate uploaded bytes strictly via magic signature and Pillow header verification."""
    if not raw:
        raise ValueError("Uploaded image file is empty.")
    if len(raw) > max_bytes:
        raise ValueError(f"File '{filename}' exceeds {max_bytes // (1024 * 1024)} MB limit.")

    detected = detect_magic_format(raw[:16])
    if detected is None:
        raise ValueError("File content signature does not match a valid JPG, PNG, or WEBP image.")

    try:
        with Image.open(BytesIO(raw)) as img:
            img.verify()
        with Image.open(BytesIO(raw)) as img:
            w, h = img.size
            fmt = img.format
    except Exception as exc:
        raise ValueError(f"Corrupted or unreadable image data: {exc}") from exc

    if w < MIN_DIMENSION or h < MIN_DIMENSION:
        raise ValueError(f"Image resolution ({w}x{h}) is below minimum {MIN_DIMENSION}x{MIN_DIMENSION}px.")
    if w * h > MAX_PIXEL_COUNT:
        raise ValueError(f"Image resolution ({w}x{h}) exceeds safe processing limit.")

    aspect_ratio = round(max(w, h) / max(1, min(w, h)), 2)
    return {
        "detected_format": detected,
        "pillow_format": fmt,
        "width": w,
        "height": h,
        "size_bytes": len(raw),
        "aspect_ratio": aspect_ratio,
        "extreme_aspect_warning": aspect_ratio > 3.0,
    }
