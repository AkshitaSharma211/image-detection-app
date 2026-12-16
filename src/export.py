"""Turn images and detections into downloadable bytes. No Streamlit here."""
import csv
import io
import json
from collections import Counter

import cv2
import numpy as np

from src.errors import AppError

CSV_FIELDS = ["label", "confidence", "x1", "y1", "x2", "y2"]


def image_to_png_bytes(image_rgb: np.ndarray) -> bytes:
    ok, buffer = cv2.imencode(".png", image_rgb[:, :, ::-1])  # RGB -> BGR for OpenCV
    if not ok:
        raise AppError("Could not prepare the image for download.")
    return buffer.tobytes()


def detections_to_csv(detections: list[dict]) -> bytes:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=CSV_FIELDS)
    writer.writeheader()
    writer.writerows(detections)
    return out.getvalue().encode("utf-8")


def detections_to_json(image_name: str, threshold: float,
                       detections: list[dict]) -> bytes:
    payload = {
        "image": image_name,
        "threshold": threshold,
        "total_objects": len(detections),
        "category_counts": dict(Counter(d["label"] for d in detections).most_common()),
        "detections": detections,
    }
    return json.dumps(payload, indent=2).encode("utf-8")