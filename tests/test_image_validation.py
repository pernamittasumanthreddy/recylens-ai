"""Unit tests for deep image upload magic-byte validation."""

from io import BytesIO

import pytest
from PIL import Image

from apps.materials.validators import validate_image_bytes


def _bytes_for(fmt: str, size=(64, 64)) -> bytes:
    buf = BytesIO()
    Image.new("RGB", size, (100, 140, 120)).save(buf, format=fmt)
    return buf.getvalue()


def test_accepts_valid_png_and_jpeg():
    png_info = validate_image_bytes(_bytes_for("PNG"), "test.png")
    assert png_info["detected_format"] == "png"
    jpg_info = validate_image_bytes(_bytes_for("JPEG"), "test.jpg")
    assert jpg_info["detected_format"] == "jpeg"


def test_rejects_spoofed_text_file():
    with pytest.raises(ValueError):
        validate_image_bytes(b"not really an image", "fake.png")


def test_flags_extreme_aspect_ratio():
    info = validate_image_bytes(_bytes_for("PNG", size=(200, 40)), "strip.png")
    assert info["extreme_aspect_warning"] is True
