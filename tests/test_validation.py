"""Tests for src/validation.py. Images are generated in memory, so no files are needed."""
import io

import pytest
from PIL import Image

from src.errors import InvalidImageError, UnsupportedFormatError
from src.validation import validate_image


def make_image_bytes(fmt: str) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (64, 48), "red").save(buffer, fmt)
    return buffer.getvalue()


def test_valid_png_returns_rgb_array():
    array = validate_image("photo.png", make_image_bytes("PNG"))
    assert array.shape == (48, 64, 3)


def test_valid_jpeg_is_accepted():
    array = validate_image("photo.jpg", make_image_bytes("JPEG"))
    assert array.shape == (48, 64, 3)


def test_wrong_extension_is_rejected():
    with pytest.raises(UnsupportedFormatError):
        validate_image("notes.txt", b"hello")


def test_text_pretending_to_be_png_is_rejected():
    with pytest.raises(InvalidImageError):
        validate_image("fake.png", b"not an image")


def test_empty_file_is_rejected():
    with pytest.raises(InvalidImageError):
        validate_image("empty.png", b"")


def test_truncated_image_is_rejected():
    data = make_image_bytes("PNG")
    with pytest.raises(InvalidImageError):
        validate_image("cut.png", data[: len(data) // 2])


def test_gif_renamed_to_png_is_rejected():
    with pytest.raises(UnsupportedFormatError):
        validate_image("sneaky.png", make_image_bytes("GIF"))


def test_oversized_file_is_rejected():
    with pytest.raises(InvalidImageError):
        validate_image("big.png", b"x" * (11 * 1024 * 1024))