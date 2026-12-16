"""Upload screen: multi-file uploader, validation, and preview grid."""
from pathlib import Path

import streamlit as st

from src import config
from src.errors import AppError
from src.validation import validate_image

PREVIEW_COLUMNS = 3


def _unique_name(name: str, taken: dict) -> str:
    """Return name, or 'name (2).ext', 'name (3).ext' if already used."""
    if name not in taken:
        return name
    path = Path(name)
    counter = 2
    while f"{path.stem} ({counter}){path.suffix}" in taken:
        counter += 1
    return f"{path.stem} ({counter}){path.suffix}"


def render() -> None:
    st.header("1. Upload images")

    uploaded_files = st.file_uploader(
        "Choose one or more images",
        type=[ext.lstrip(".") for ext in config.ALLOWED_EXTENSIONS],
        accept_multiple_files=True,
        help=f"JPG, JPEG or PNG, up to {config.MAX_FILE_SIZE_MB} MB each.",
    )

    if not uploaded_files:
        st.session_state["images"] = {}
        st.info("Upload at least one image to get started.")
        return

    valid_images = {}
    rejected = 0
    for file in uploaded_files:
        try:
            array = validate_image(file.name, file.getvalue())
            valid_images[_unique_name(file.name, valid_images)] = array
        except AppError as exc:
            rejected += 1
            st.warning(str(exc))

    st.session_state["images"] = valid_images

    if not valid_images:
        st.error("None of the uploaded files could be used.")
        return

    st.success(
        f"{len(uploaded_files)} uploaded: "
        f"{len(valid_images)} ready, {rejected} rejected."
    )

    columns = st.columns(PREVIEW_COLUMNS)
    for index, (name, array) in enumerate(valid_images.items()):
        with columns[index % PREVIEW_COLUMNS]:
            st.image(array, caption=name, width="stretch")