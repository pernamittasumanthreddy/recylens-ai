"""Edge-case tests for RecycLens image preprocessing pipeline."""

import numpy as np
import pytest

from ml_engine.classification.preprocessing import (
    ImageValidationError,
    center_crop_square,
    preprocess_image,
    validate_image_file,
)


def test_handles_grayscale_and_rgba_arrays():
    gray = np.full((80, 120), 120, dtype=np.uint8)
    assert preprocess_image(gray).rgb_uint8.shape == (128, 128, 3)

    rgba = np.full((90, 90, 4), 200, dtype=np.uint8)
    assert preprocess_image(rgba).rgb_uint8.shape == (128, 128, 3)


def test_center_crop_and_missing_file_rejection():
    rect = np.zeros((100, 200, 3), dtype=np.uint8)
    assert center_crop_square(rect).shape == (100, 100, 3)

    with pytest.raises(ImageValidationError):
        validate_image_file("does_not_exist_12345.png")
