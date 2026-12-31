"""OpenCV-based image validation, preprocessing, and normalization pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageOps

from ml_engine.utils.config import (
    CNN_IMAGE_SIZE,
    DEFAULT_IMAGE_SIZE,
    MAX_IMAGE_FILE_SIZE_BYTES,
    SUPPORTED_IMAGE_EXTENSIONS,
)


class ImageValidationError(ValueError):
    """Raised when an uploaded image fails security or format validation."""


@dataclass
class PreprocessedImage:
    original_shape: tuple[int, int, int]
    rgb_uint8: np.ndarray
    rgb_normalized: np.ndarray
    cnn_tensor: np.ndarray
    hsv: np.ndarray
    lab: np.ndarray
    gray: np.ndarray
    metadata: dict[str, Any]


def validate_image_file(file_path: str | Path) -> dict[str, Any]:
    """Validate file existence, extension, size, and readable image header."""
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        raise ImageValidationError("Image file does not exist.")

    ext = path.suffix.lower()
    if ext not in SUPPORTED_IMAGE_EXTENSIONS:
        raise ImageValidationError(
            f"Unsupported format '{ext}'. Supported formats: {', '.join(sorted(SUPPORTED_IMAGE_EXTENSIONS))}"
        )

    size_bytes = path.stat().st_size
    if size_bytes <= 0:
        raise ImageValidationError("Uploaded image file is empty.")
    if size_bytes > MAX_IMAGE_FILE_SIZE_BYTES:
        mb = size_bytes / (1024 * 1024)
        raise ImageValidationError(f"Image size {mb:.1f} MB exceeds the 15 MB limit.")

    try:
        with Image.open(path) as img:
            img.verify()
        with Image.open(path) as img:
            width, height = img.size
            mode = img.mode
            fmt = img.format
    except Exception as exc:
        raise ImageValidationError(f"Corrupted or unreadable image file: {exc}") from exc

    if width < 16 or height < 16:
        raise ImageValidationError(f"Image dimensions ({width}x{height}) are too small (minimum 16x16).")

    return {
        "path": str(path),
        "extension": ext,
        "size_bytes": size_bytes,
        "width": width,
        "height": height,
        "mode": mode,
        "format": fmt,
    }


def load_image_rgb(file_path: str | Path) -> np.ndarray:
    """Load an image respecting EXIF orientation as an RGB uint8 NumPy array."""
    validate_image_file(file_path)
    with Image.open(file_path) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode != "RGB":
            img = img.convert("RGB")
        return np.asarray(img, dtype=np.uint8)


def apply_clahe_lighting_normalization(rgb: np.ndarray) -> np.ndarray:
    """Normalize uneven industrial lighting using CLAHE on the L channel."""
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l_norm = clahe.apply(l_channel)
    merged = cv2.merge((l_norm, a_channel, b_channel))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2RGB)


def denoise_image(rgb: np.ndarray) -> np.ndarray:
    """Light bilateral denoising preserving material edges and surface texture."""
    return cv2.bilateralFilter(rgb, d=5, sigmaColor=35, sigmaSpace=35)


def center_crop_square(rgb: np.ndarray) -> np.ndarray:
    """Crop the central square region when aspect ratio is extreme."""
    h, w = rgb.shape[:2]
    if h == w:
        return rgb
    side = min(h, w)
    y0 = (h - side) // 2
    x0 = (w - side) // 2
    return rgb[y0 : y0 + side, x0 : x0 + side]


def preprocess_image(
    source: str | Path | np.ndarray,
    target_size: tuple[int, int] = DEFAULT_IMAGE_SIZE,
    cnn_size: tuple[int, int] = CNN_IMAGE_SIZE,
    normalize_lighting: bool = True,
    apply_denoise: bool = False,
) -> PreprocessedImage:
    """Execute the full deterministic preprocessing pipeline for classification and quality."""
    if isinstance(source, np.ndarray):
        rgb = source.copy()
        if rgb.ndim == 2:
            rgb = cv2.cvtColor(rgb, cv2.COLOR_GRAY2RGB)
        elif rgb.shape[2] == 4:
            rgb = cv2.cvtColor(rgb, cv2.COLOR_RGBA2RGB)
        rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        meta: dict[str, Any] = {"width": int(rgb.shape[1]), "height": int(rgb.shape[0]), "source": "ndarray"}
    else:
        meta = validate_image_file(source)
        rgb = load_image_rgb(source)

    original_shape = rgb.shape
    cropped = center_crop_square(rgb)
    resized = cv2.resize(cropped, target_size, interpolation=cv2.INTER_AREA)

    if apply_denoise:
        resized = denoise_image(resized)
    if normalize_lighting:
        lighting_norm = apply_clahe_lighting_normalization(resized)
    else:
        lighting_norm = resized

    rgb_float = lighting_norm.astype(np.float32) / 255.0
    cnn_rgb = cv2.resize(lighting_norm, cnn_size, interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    # Standardize channels to zero mean / unit-ish range for stable CNN inference
    cnn_tensor = (cnn_rgb - 0.5) * 2.0  # shape (H, W, 3)

    hsv = cv2.cvtColor(lighting_norm, cv2.COLOR_RGB2HSV)
    lab = cv2.cvtColor(lighting_norm, cv2.COLOR_RGB2LAB)
    gray = cv2.cvtColor(lighting_norm, cv2.COLOR_RGB2GRAY)

    # Compute basic image quality diagnostics
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    mean_brightness = float(gray.mean())
    contrast = float(gray.std())
    meta.update(
        {
            "preprocessed_size": list(target_size),
            "cnn_input_size": list(cnn_size),
            "sharpness_laplacian_var": round(sharpness, 2),
            "mean_brightness": round(mean_brightness, 2),
            "contrast_std": round(contrast, 2),
            "low_light_warning": mean_brightness < 45.0,
            "overexposed_warning": mean_brightness > 220.0,
            "blur_warning": sharpness < 30.0,
        }
    )

    return PreprocessedImage(
        original_shape=original_shape,
        rgb_uint8=lighting_norm,
        rgb_normalized=rgb_float,
        cnn_tensor=cnn_tensor,
        hsv=hsv,
        lab=lab,
        gray=gray,
        metadata=meta,
    )
