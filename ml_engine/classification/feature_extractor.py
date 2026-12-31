"""Rich multi-scale computer vision feature extractor for recyclable materials.

Extracts color-space histograms, surface texture descriptors (Sobel gradients,
Laplacian energy, local binary pattern histograms), edge/shape density, metallic
specular reflectance indicators, and spatial frequency (FFT) descriptors.
"""

from __future__ import annotations

import cv2
import numpy as np

from ml_engine.classification.preprocessing import PreprocessedImage


def _color_histograms(img: PreprocessedImage, bins: int = 12) -> np.ndarray:
    features: list[np.ndarray] = []
    # RGB normalized histograms
    for ch in range(3):
        hist = cv2.calcHist([img.rgb_uint8], [ch], None, [bins], [0, 256]).flatten()
        hist = hist / (hist.sum() + 1e-8)
        features.append(hist)
    # HSV histograms (Hue captures color-coded plastic/glass/copper/PCB reliably)
    h_hist = cv2.calcHist([img.hsv], [0], None, [16], [0, 180]).flatten()
    s_hist = cv2.calcHist([img.hsv], [1], None, [8], [0, 256]).flatten()
    v_hist = cv2.calcHist([img.hsv], [2], None, [8], [0, 256]).flatten()
    for hist in (h_hist, s_hist, v_hist):
        features.append(hist / (hist.sum() + 1e-8))
    return np.concatenate(features).astype(np.float32)


def _color_moments(img: PreprocessedImage) -> np.ndarray:
    moments: list[float] = []
    for space in (img.rgb_normalized, img.hsv.astype(np.float32) / 255.0, img.lab.astype(np.float32) / 255.0):
        for ch in range(3):
            plane = space[:, :, ch]
            mean = float(plane.mean())
            std = float(plane.std())
            skew = float(np.mean(((plane - mean) / (std + 1e-6)) ** 3))
            q25, q50, q75 = np.percentile(plane, [25, 50, 75])
            moments.extend([mean, std, np.clip(skew, -5.0, 5.0), float(q25), float(q50), float(q75)])
    return np.array(moments, dtype=np.float32)


def _lbp_histogram(gray: np.ndarray, bins: int = 16) -> np.ndarray:
    """Fast vectorized 8-neighbor Local Binary Pattern texture descriptor."""
    center = gray[1:-1, 1:-1]
    codes = np.zeros_like(center, dtype=np.uint8)
    neighbors = [
        gray[0:-2, 0:-2],
        gray[0:-2, 1:-1],
        gray[0:-2, 2:],
        gray[1:-1, 2:],
        gray[2:, 2:],
        gray[2:, 1:-1],
        gray[2:, 0:-2],
        gray[1:-1, 0:-2],
    ]
    for bit, nbr in enumerate(neighbors):
        codes |= ((nbr >= center).astype(np.uint8) << bit)
    hist, _ = np.histogram(codes, bins=bins, range=(0, 256))
    hist = hist.astype(np.float32)
    return hist / (hist.sum() + 1e-8)


def _gradient_and_edge_features(gray: np.ndarray) -> np.ndarray:
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.sqrt(gx * gx + gy * gy)
    ang = np.arctan2(gy, gx)

    # 8-bin gradient orientation histogram weighted by magnitude
    ang_hist, _ = np.histogram(ang, bins=8, range=(-np.pi, np.pi), weights=mag)
    ang_hist = ang_hist.astype(np.float32)
    ang_hist /= ang_hist.sum() + 1e-8

    edges_low = cv2.Canny(gray, 50, 150)
    edges_high = cv2.Canny(gray, 120, 240)
    lap = cv2.Laplacian(gray, cv2.CV_32F)

    stats = np.array(
        [
            float(mag.mean()) / 255.0,
            float(mag.std()) / 255.0,
            float(np.percentile(mag, 90)) / 255.0,
            float((edges_low > 0).mean()),
            float((edges_high > 0).mean()),
            float(np.abs(lap).mean()) / 255.0,
            float(lap.var()) / (255.0 ** 2),
        ],
        dtype=np.float32,
    )
    return np.concatenate([ang_hist, stats])


def _frequency_features(gray: np.ndarray) -> np.ndarray:
    """Radial FFT energy bands capturing paper fibers, corrugation, PCB grids, etc."""
    resized = cv2.resize(gray, (64, 64), interpolation=cv2.INTER_AREA).astype(np.float32)
    resized -= resized.mean()
    fft = np.fft.fftshift(np.fft.fft2(resized))
    magnitude = np.log1p(np.abs(fft))

    cy, cx = 32, 32
    yy, xx = np.ogrid[:64, :64]
    radius = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)

    bands = [(0, 4), (4, 8), (8, 16), (16, 24), (24, 34)]
    energies = []
    total = float(magnitude.sum()) + 1e-8
    for r0, r1 in bands:
        mask = (radius >= r0) & (radius < r1)
        band_sum = float(magnitude[mask].sum()) / total
        band_std = float(magnitude[mask].std())
        energies.extend([band_sum, band_std])
    return np.array(energies, dtype=np.float32)


def _material_cue_features(img: PreprocessedImage) -> np.ndarray:
    """Domain-specific visual cues: specular glare, chroma ratios, green PCB/copper masks."""
    hsv = img.hsv
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    specular_ratio = float(((v > 220) & (s < 55)).mean())
    dark_ratio = float((v < 45).mean())
    low_sat_ratio = float((s < 40).mean())
    high_sat_ratio = float((s > 140).mean())

    # Hue band ratios (OpenCV H in [0, 179])
    copper_amber_mask = ((h >= 8) & (h <= 25) & (s > 60)).mean()
    kraft_brown_mask = ((h >= 12) & (h <= 28) & (s >= 35) & (s <= 150) & (v >= 70) & (v <= 210)).mean()
    pcb_green_mask = ((h >= 40) & (h <= 85) & (s > 55)).mean()
    clear_cool_mask = ((h >= 90) & (h <= 125) & (s < 85) & (v > 120)).mean()

    # Spatial color variance (mixed scrap vs uniform bale)
    small = cv2.resize(img.rgb_normalized, (16, 16), interpolation=cv2.INTER_AREA)
    patch_std = float(small.reshape(-1, 3).std(axis=0).mean())

    return np.array(
        [
            specular_ratio,
            dark_ratio,
            low_sat_ratio,
            high_sat_ratio,
            float(copper_amber_mask),
            float(kraft_brown_mask),
            float(pcb_green_mask),
            float(clear_cool_mask),
            patch_std,
        ],
        dtype=np.float32,
    )


def extract_visual_features(img: PreprocessedImage) -> np.ndarray:
    """Extract concatenated fixed-length visual descriptor vector."""
    vec = np.concatenate(
        [
            _color_histograms(img),
            _color_moments(img),
            _lbp_histogram(img.gray),
            _gradient_and_edge_features(img.gray),
            _frequency_features(img.gray),
            _material_cue_features(img),
        ]
    )
    return np.nan_to_num(vec, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)


def extract_feature_dim_summary() -> dict[str, int]:
    """Return dimensionality breakdown of extracted feature vector."""
    dummy = np.zeros((128, 128, 3), dtype=np.uint8)
    from ml_engine.classification.preprocessing import preprocess_image

    prep = preprocess_image(dummy)
    return {
        "color_histograms": int(_color_histograms(prep).shape[0]),
        "color_moments": int(_color_moments(prep).shape[0]),
        "lbp_histogram": int(_lbp_histogram(prep.gray).shape[0]),
        "gradient_and_edges": int(_gradient_and_edge_features(prep.gray).shape[0]),
        "frequency_fft": int(_frequency_features(prep.gray).shape[0]),
        "material_cues": int(_material_cue_features(prep).shape[0]),
        "total": int(extract_visual_features(prep).shape[0]),
    }
