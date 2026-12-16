"""Object detection with a pre-trained YOLO model.

No Streamlit here. Flow: detect() runs the model ONCE at a low confidence,
then filter_by_confidence() / count_by_category() / draw_boxes() work on
that stored list, so a slider can change the view without re-running the model.
"""
import logging
import zlib
from collections import Counter
from dataclasses import asdict, dataclass
from functools import lru_cache

import cv2
import numpy as np

from src import config
from src.errors import ModelError

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Detection:
    """One detected object, independent of any library."""
    label: str
    confidence: float
    x1: int
    y1: int
    x2: int
    y2: int

    def to_dict(self) -> dict:
        return asdict(self)


@lru_cache(maxsize=1)
def load_model():
    """Load the YOLO model once and reuse it for every later call."""
    try:
        from ultralytics import YOLO  # imported here so a broken install is caught below
        logger.info("Loading model %s", config.MODEL_NAME)
        return YOLO(config.MODEL_NAME)
    except Exception as exc:
        raise ModelError(
            "The detection model could not be loaded. Check your internet "
            "connection (needed on first run) and that 'ultralytics' is installed."
        ) from exc


def detect(image_rgb: np.ndarray) -> list[Detection]:
    """Run the model on an RGB image and return every detection above BASE_CONFIDENCE,
    sorted from most to least confident. An empty list means nothing was found."""
    model = load_model()

    # Ultralytics treats numpy arrays as BGR (OpenCV convention); ours is RGB.
    bgr = np.ascontiguousarray(image_rgb[:, :, ::-1])

    try:
        results = model.predict(bgr, conf=config.BASE_CONFIDENCE, verbose=False)
    except Exception as exc:
        raise ModelError("Detection failed while processing this image.") from exc

    result = results[0]
    names = result.names  # {0: 'person', 1: 'bicycle', ...}
    detections = [
        Detection(
            label=names[int(cls)],
            confidence=round(conf, 3),
            x1=int(x1), y1=int(y1), x2=int(x2), y2=int(y2),
        )
        for (x1, y1, x2, y2), conf, cls in zip(
            result.boxes.xyxy.tolist(),
            result.boxes.conf.tolist(),
            result.boxes.cls.tolist(),
        )
    ]
    detections.sort(key=lambda d: d.confidence, reverse=True)
    return detections


def filter_by_confidence(detections: list[Detection], threshold: float) -> list[Detection]:
    """Keep only detections at or above the threshold."""
    return [d for d in detections if d.confidence >= threshold]


def count_by_category(detections: list[Detection]) -> dict[str, int]:
    """{'person': 4, 'bus': 1}, most common first."""
    return dict(Counter(d.label for d in detections).most_common())


def _color_for(label: str) -> tuple[int, int, int]:
    """Same label -> same colour every time (crc32 is stable; Python's hash() is not)."""
    h = zlib.crc32(label.encode())
    return (60 + h % 160, 60 + (h >> 8) % 160, 60 + (h >> 16) % 160)


def draw_boxes(image_rgb: np.ndarray, detections: list[Detection]) -> np.ndarray:
    """Return a NEW image with boxes and 'label 0.87' captions. Input is untouched."""
    out = image_rgb.copy()
    height, width = out.shape[:2]
    thickness = max(2, round(width / 400))
    font_scale = max(0.5, width / 1500)

    for d in detections:
        color = _color_for(d.label)
        cv2.rectangle(out, (d.x1, d.y1), (d.x2, d.y2), color, thickness)

        caption = f"{d.label} {d.confidence:.2f}"
        (text_w, text_h), baseline = cv2.getTextSize(
            caption, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
        )
        # Put the caption above the box, or inside it if the box touches the top edge.
        top = d.y1 - text_h - baseline - 4
        if top < 0:
            top = d.y1
        cv2.rectangle(out, (d.x1, top), (d.x1 + text_w + 4, top + text_h + baseline + 4), color, -1)
        cv2.putText(out, caption, (d.x1 + 2, top + text_h + 2),
                    cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), thickness)
    return out