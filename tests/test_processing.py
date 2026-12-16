"""Tests for src/processing.py, using small generated images."""
import numpy as np

from src import processing


def make_image(height=40, width=60):
    rng = np.random.default_rng(0)
    return rng.integers(0, 256, (height, width, 3), dtype=np.uint8)


def test_grayscale_keeps_shape_and_equal_channels():
    out = processing.to_grayscale(make_image())
    assert out.shape == (40, 60, 3)
    assert np.array_equal(out[:, :, 0], out[:, :, 1])
    assert np.array_equal(out[:, :, 1], out[:, :, 2])


def test_brightness_makes_image_brighter():
    img = make_image()
    out = processing.adjust_brightness_contrast(img, brightness=50, contrast=1.0)
    assert out.mean() > img.mean()


def test_resize_halves_dimensions():
    out = processing.resize(make_image(40, 60), 50)
    assert out.shape == (20, 30, 3)


def test_rotate_90_swaps_dimensions():
    out = processing.rotate(make_image(40, 60), 90)
    assert abs(out.shape[0] - 60) <= 1
    assert abs(out.shape[1] - 40) <= 1


def test_blur_accepts_even_kernel_without_error():
    out = processing.blur(make_image(), 4)  # even sizes are fixed to odd internally
    assert out.shape == (40, 60, 3)


def test_edges_returns_three_channel_image():
    out = processing.detect_edges(make_image())
    assert out.shape == (40, 60, 3)


def test_functions_do_not_modify_the_original():
    img = make_image()
    backup = img.copy()
    processing.to_grayscale(img)
    processing.blur(img, 9)
    processing.rotate(img, 30)
    processing.detect_edges(img)
    assert np.array_equal(img, backup)