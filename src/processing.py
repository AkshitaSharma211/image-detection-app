"""Image processing operations. Pure functions: image in, new image out.

All images are RGB uint8 arrays of shape (height, width, 3).
"""
import cv2
import numpy as np

from src import config


def _clamp(value, low, high):
    return max(low, min(high, value))


def to_grayscale(image: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)  # back to 3 channels


def adjust_brightness_contrast(image: np.ndarray, brightness: float = 0,
                               contrast: float = 1.0) -> np.ndarray:
    brightness = _clamp(brightness, *config.BRIGHTNESS_RANGE)
    contrast = _clamp(contrast, *config.CONTRAST_RANGE)
    return cv2.convertScaleAbs(image, alpha=contrast, beta=brightness)


def resize(image: np.ndarray, percent: float) -> np.ndarray:
    percent = _clamp(percent, *config.RESIZE_PERCENT_RANGE)
    height, width = image.shape[:2]
    new_w = max(1, round(width * percent / 100))
    new_h = max(1, round(height * percent / 100))
    method = cv2.INTER_AREA if percent < 100 else cv2.INTER_LINEAR
    return cv2.resize(image, (new_w, new_h), interpolation=method)


def rotate(image: np.ndarray, angle: float) -> np.ndarray:
    """Rotate counter-clockwise by `angle` degrees; the canvas grows so nothing is cut off."""
    height, width = image.shape[:2]
    centre = (width / 2, height / 2)
    matrix = cv2.getRotationMatrix2D(centre, angle, 1.0)
    cos, sin = abs(matrix[0, 0]), abs(matrix[0, 1])
    new_w = int(height * sin + width * cos)
    new_h = int(height * cos + width * sin)
    matrix[0, 2] += new_w / 2 - centre[0]
    matrix[1, 2] += new_h / 2 - centre[1]
    return cv2.warpAffine(image, matrix, (new_w, new_h))


def blur(image: np.ndarray, kernel: int = 5) -> np.ndarray:
    kernel = _clamp(int(kernel), *config.BLUR_KERNEL_RANGE)
    if kernel % 2 == 0:
        kernel += 1  # Gaussian blur needs an odd size
    return cv2.GaussianBlur(image, (kernel, kernel), 0)


def detect_edges(image: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, *config.CANNY_THRESHOLDS)
    return cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)