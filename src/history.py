"""SQLite history: save, list, get and delete records. No Streamlit here."""
import json
import logging
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from src import config
from src.errors import HistoryError

logger = logging.getLogger(__name__)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    image_name    TEXT    NOT NULL,
    processed_at  TEXT    NOT NULL,
    threshold     REAL    NOT NULL,
    object_count  INTEGER NOT NULL,
    detections    TEXT    NOT NULL,
    image_path    TEXT    NOT NULL
)
"""


def _connect() -> sqlite3.Connection:
    config.ensure_dirs()
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row  # rows behave like dicts
    conn.execute(_SCHEMA)
    return conn


def save_record(image_name: str, image_rgb: np.ndarray,
                detections: list[dict], threshold: float) -> int:
    """Store the image on disk and a row in the database. Returns the new id."""
    config.ensure_dirs()
    image_path = config.IMAGES_DIR / f"{uuid.uuid4().hex}.png"
    try:
        if not cv2.imwrite(str(image_path), image_rgb[:, :, ::-1]):
            raise OSError("image could not be written")
        with closing(_connect()) as conn, conn:
            cursor = conn.execute(
                "INSERT INTO history (image_name, processed_at, threshold, "
                "object_count, detections, image_path) VALUES (?, ?, ?, ?, ?, ?)",
                (image_name, datetime.now().isoformat(timespec="seconds"),
                 threshold, len(detections), json.dumps(detections),
                 str(image_path)),
            )
            return cursor.lastrowid
    except (sqlite3.Error, OSError) as exc:
        image_path.unlink(missing_ok=True)  # don't leave an orphan image behind
        logger.exception("Could not save history record")
        raise HistoryError("Could not save this result to history.") from exc


def list_records() -> list[dict]:
    """All records, newest first (detections left out to keep the list light)."""
    try:
        with closing(_connect()) as conn:
            rows = conn.execute(
                "SELECT id, image_name, processed_at, threshold, object_count "
                "FROM history ORDER BY id DESC"
            ).fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as exc:
        logger.exception("Could not read history")
        raise HistoryError("Could not read the history.") from exc


def get_record(record_id: int) -> dict:
    """One full record, with 'detections' as a list and 'image' as an RGB array."""
    try:
        with closing(_connect()) as conn:
            row = conn.execute(
                "SELECT * FROM history WHERE id = ?", (record_id,)
            ).fetchone()
    except sqlite3.Error as exc:
        logger.exception("Could not read history record")
        raise HistoryError("Could not read that history record.") from exc

    if row is None:
        raise HistoryError("That history record no longer exists.")

    record = dict(row)
    record["detections"] = json.loads(record["detections"])
    bgr = cv2.imread(record["image_path"])
    if bgr is None:
        raise HistoryError("The saved image for this record is missing.")
    record["image"] = np.ascontiguousarray(bgr[:, :, ::-1])
    return record


def delete_record(record_id: int) -> None:
    """Remove the row and its image file."""
    try:
        with closing(_connect()) as conn, conn:
            row = conn.execute(
                "SELECT image_path FROM history WHERE id = ?", (record_id,)
            ).fetchone()
            if row is None:
                return
            conn.execute("DELETE FROM history WHERE id = ?", (record_id,))
        Path(row["image_path"]).unlink(missing_ok=True)
    except (sqlite3.Error, OSError) as exc:
        logger.exception("Could not delete history record")
        raise HistoryError("Could not delete that record.") from exc