"""Upload screen: multi-file uploader, validation, and preview grid."""
import streamlit as st

from src import config
from src.errors import AppError
from src.validation import validate_image

PREVIEW_COLUMNS = 3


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
    for file in uploaded_files:
        try:
            valid_images[file.name] = validate_image(file.name, file.getvalue())
        except AppError as exc:
            st.warning(str(exc))

    st.session_state["images"] = valid_images

    if not valid_images:
        st.error("None of the uploaded files could be used.")
        return

    st.success(f"{len(valid_images)} image(s) ready.")
    columns = st.columns(PREVIEW_COLUMNS)
    for index, (name, array) in enumerate(valid_images.items()):
        with columns[index % PREVIEW_COLUMNS]:
            st.image(array, caption=name, use_container_width=True)