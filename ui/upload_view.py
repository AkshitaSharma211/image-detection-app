"""Upload: the uploader lives in the sidebar; previews show on the Upload page."""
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


def render_uploader() -> None:
    """Sidebar uploader. Validates files and stores good ones in session_state."""
    with st.sidebar:
        uploaded_files = st.file_uploader(
            "Upload images",
            type=[ext.lstrip(".") for ext in config.ALLOWED_EXTENSIONS],
            accept_multiple_files=True,
            help=f"JPG, JPEG or PNG, up to {config.MAX_FILE_SIZE_MB} MB each.",
        )

        if not uploaded_files:
            st.session_state["images"] = {}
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
        st.caption(
            f"{len(uploaded_files)} uploaded: "
            f"{len(valid_images)} ready, {rejected} rejected."
        )


def render_previews() -> None:
    """Main-area preview grid for the Upload page."""
    st.header("Uploaded images")
    images = st.session_state.get("images", {})
    if not images:
        st.info("Use the sidebar to upload one or more images.")
        return

    columns = st.columns(PREVIEW_COLUMNS)
    for index, (name, array) in enumerate(images.items()):
        with columns[index % PREVIEW_COLUMNS]:
            st.image(array, caption=name, width="stretch")