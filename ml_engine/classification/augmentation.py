"""Deterministic & reproducible image augmentation utilities for CNN training."""

from __future__ import annotations

import cv2
import numpy as np


def random_horizontal_flip(image: np.ndarray, rng: np.random.Generator, prob: float = 0.5) -> np.ndarray:
    if rng.random() < prob:
        return np.ascontiguousarray(image[:, ::-1, :])
    return image


def random_vertical_flip(image: np.ndarray, rng: np.random.Generator, prob: float = 0.25) -> np.ndarray:
    if rng.random() < prob:
        return np.ascontiguousarray(image[::-1, :, :])
    return image


def random_rotation(image: np.ndarray, rng: np.random.Generator, max_angle: float = 20.0) -> np.ndarray:
    angle = float(rng.uniform(-max_angle, max_angle))
    h, w = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle, 1.0)
    return cv2.warpAffine(image, matrix, (w, h), borderMode=cv2.BORDER_REFLECT_101)


def random_brightness_contrast(
    image: np.ndarray,
    rng: np.random.Generator,
    brightness_delta: float = 0.18,
    contrast_range: tuple[float, float] = (0.85, 1.15),
) -> np.ndarray:
    alpha = float(rng.uniform(contrast_range[0], contrast_range[1]))
    beta = float(rng.uniform(-brightness_delta * 255, brightness_delta * 255))
    adjusted = image.astype(np.float32) * alpha + beta
    return np.clip(adjusted, 0, 255).astype(np.uint8)


def random_gaussian_noise(image: np.ndarray, rng: np.random.Generator, sigma_max: float = 8.0) -> np.ndarray:
    sigma = float(rng.uniform(0.0, sigma_max))
    if sigma < 0.5:
        return image
    noise = rng.normal(0.0, sigma, size=image.shape)
    return np.clip(image.astype(np.float32) + noise, 0, 255).astype(np.uint8)


def random_crop_and_resize(
    image: np.ndarray, rng: np.random.Generator, min_scale: float = 0.80
) -> np.ndarray:
    h, w = image.shape[:2]
    scale = float(rng.uniform(min_scale, 1.0))
    nh, nw = max(16, int(h * scale)), max(16, int(w * scale))
    y0 = int(rng.integers(0, max(1, h - nh + 1)))
    x0 = int(rng.integers(0, max(1, w - nw + 1)))
    crop = image[y0 : y0 + nh, x0 : x0 + nw]
    return cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA)


def random_color_jitter(image: np.ndarray, rng: np.random.Generator, hue_shift: int = 6) -> np.ndarray:
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV).astype(np.int16)
    hsv[:, :, 0] = (hsv[:, :, 0] + int(rng.integers(-hue_shift, hue_shift + 1))) % 180
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * float(rng.uniform(0.88, 1.12)), 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)


def augment_image(image: np.ndarray, rng: np.random.Generator | None = None) -> np.ndarray:
    """Apply a balanced stochastic augmentation sequence suitable for material images."""
    if rng is None:
        rng = np.random.default_rng()
    out = image.copy()
    out = random_horizontal_flip(out, rng, prob=0.5)
    out = random_vertical_flip(out, rng, prob=0.2)
    out = random_rotation(out, rng, max_angle=18.0)
    out = random_crop_and_resize(out, rng, min_scale=0.82)
    out = random_brightness_contrast(out, rng)
    out = random_color_jitter(out, rng, hue_shift=5)
    out = random_gaussian_noise(out, rng, sigma_max=6.0)
    return out


def generate_augmented_batch(
    images: list[np.ndarray],
    labels: list[int],
    copies_per_image: int = 2,
    seed: int = 42,
) -> tuple[list[np.ndarray], list[int]]:
    """Expand a training set deterministically using augmented variants."""
    rng = np.random.default_rng(seed)
    aug_images = list(images)
    aug_labels = list(labels)
    for img, lbl in zip(images, labels):
        for _ in range(copies_per_image):
            aug_images.append(augment_image(img, rng))
            aug_labels.append(lbl)
    return aug_images, aug_labels
