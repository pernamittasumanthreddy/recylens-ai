"""Unit tests for deterministic image augmentation transforms."""

import numpy as np

from ml_engine.classification.augmentation import (
    augment_image,
    generate_augmented_batch,
    random_brightness_contrast,
    random_color_jitter,
    random_crop_and_resize,
    random_gaussian_noise,
    random_horizontal_flip,
    random_rotation,
)


def _sample_img():
    return np.random.default_rng(1).integers(20, 230, (64, 64, 3), dtype=np.uint8)


def test_all_transforms_preserve_shape_and_dtype():
    img = _sample_img()
    rng = np.random.default_rng(42)
    for fn in (
        random_horizontal_flip,
        random_rotation,
        random_brightness_contrast,
        random_gaussian_noise,
        random_crop_and_resize,
        random_color_jitter,
        augment_image,
    ):
        out = fn(img, rng)
        assert out.shape == img.shape
        assert out.dtype == np.uint8


def test_batch_augmentation_expands_count_deterministically():
    imgs = [_sample_img(), _sample_img()]
    labels = [0, 1]
    aug_imgs, aug_labels = generate_augmented_batch(imgs, labels, copies_per_image=2, seed=9)
    assert len(aug_imgs) == 6
    assert aug_labels == [0, 1, 0, 0, 1, 1]
