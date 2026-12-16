"""Tests for src/export.py."""
import csv
import io
import json

import numpy as np

from src import export

SAMPLE = [
    {"label": "person", "confidence": 0.91, "x1": 10, "y1": 20, "x2": 110, "y2": 220},
    {"label": "person", "confidence": 0.75, "x1": 30, "y1": 40, "x2": 90, "y2": 200},
    {"label": "bus", "confidence": 0.88, "x1": 0, "y1": 5, "x2": 300, "y2": 250},
]


def test_csv_has_header_and_one_row_per_detection():
    text = export.detections_to_csv(SAMPLE).decode("utf-8")
    rows = list(csv.reader(io.StringIO(text)))
    assert rows[0] == ["label", "confidence", "x1", "y1", "x2", "y2"]
    assert len(rows) == 1 + len(SAMPLE)


def test_csv_with_no_detections_is_header_only():
    text = export.detections_to_csv([]).decode("utf-8")
    assert len(list(csv.reader(io.StringIO(text)))) == 1


def test_json_contains_totals_and_counts():
    data = json.loads(export.detections_to_json("bus.jpg", 0.5, SAMPLE))
    assert data["image"] == "bus.jpg"
    assert data["threshold"] == 0.5
    assert data["total_objects"] == 3
    assert data["category_counts"] == {"person": 2, "bus": 1}
    assert len(data["detections"]) == 3


def test_png_bytes_start_with_png_signature():
    image = np.zeros((10, 10, 3), dtype=np.uint8)
    assert export.image_to_png_bytes(image).startswith(b"\x89PNG")