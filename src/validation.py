"""Validate uploaded files and turn them into clean RGB numpy arrays.

No Streamlit here: this takes a file name and raw bytes, so it can be
tested with plain Python and reused by any front end.
"""
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from src import config
from src.errors import InvalidImageError, UnsupportedFormatError


def validate_image(filename: str, data: bytes) -> np.ndarray:
    """Return the image as an RGB uint8 array of shape (height, width, 3).

    Raises UnsupportedFormatError or InvalidImageError with a message
    that is safe to show directly to the user.
    """
    if not filename:
        raise InvalidImageError("The file has no name.")

    # Check 1: extension (cheap, catches obvious mistakes like .pdf or .txt)
    extension = Path(filename).suffix.lower()
    if extension not in config.ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(config.ALLOWED_EXTENSIONS))
        raise UnsupportedFormatError(
            f"'{filename}' is not supported. Allowed formats: {allowed}."
        )

    # Check 2: empty file
    if not data:
        raise InvalidImageError(f"'{filename}' is empty.")

    # Check 3: size
    size_mb = len(data) / (1024 * 1024)
    if size_mb > config.MAX_FILE_SIZE_MB:
        raise InvalidImageError(
            f"'{filename}' is {size_mb:.1f} MB. "
            f"The limit is {config.MAX_FILE_SIZE_MB} MB."
        )

    # Check 4: the contents really are an image
    try:
        with Image.open(io.BytesIO(data)) as probe:
            actual_format = probe.format
            probe.verify()  # checks file structure without decoding pixels
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError,
            Image.DecompressionBombError) as exc:
        raise InvalidImageError(
            f"'{filename}' is not a valid image or is corrupted."
        ) from exc

    # Check 5: the real format matches what we allow (catches renamed files)
    if actual_format not in config.ALLOWED_FORMATS:
        raise UnsupportedFormatError(
            f"'{filename}' is really a {actual_format} file "
            f"disguised with a {extension} name."
        )

    # Decode fully. verify() invalidates the object, so we reopen the bytes.
    try:
        with Image.open(io.BytesIO(data)) as img:
            img = ImageOps.exif_transpose(img)  # apply phone-camera rotation
            img = img.convert("RGB")            # drop alpha, normalise greyscale
            return np.array(img)
    except (OSError, SyntaxError, ValueError,
            Image.DecompressionBombError) as exc:
        raise InvalidImageError(
            f"'{filename}' could not be read (it may be truncated)."
        ) from exc