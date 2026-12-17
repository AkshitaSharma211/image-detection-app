"""Turn images and detections into downloadable bytes. No Streamlit here."""
import csv
import io
import json
import zipfile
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

def build_zip(items: list[dict], threshold: float) -> bytes:
    """items: [{'name': str, 'annotated': array, 'detections': list[dict]}, ...]
    Returns a ZIP with <stem>_detected.png, <stem>_detections.csv, <stem>_detections.json per image."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for item in items:
            stem = item["name"].rsplit(".", 1)[0]
            archive.writestr(f"{stem}_detected.png", image_to_png_bytes(item["annotated"]))
            archive.writestr(f"{stem}_detections.csv", detections_to_csv(item["detections"]))
            archive.writestr(
                f"{stem}_detections.json",
                detections_to_json(item["name"], threshold, item["detections"]),
            )
    return buffer.getvalue()