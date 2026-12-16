"""Entry point. Run with:  streamlit run app.py"""
import logging

import streamlit as st

from src import config
from src.errors import AppError
from ui import detection_view,history_view, upload_view,processing_view

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

PAGES = ["Upload", "Detect", "Process", "History"]

def main() -> None:
    st.set_page_config(page_title="Image Detection App", layout="wide")
    config.ensure_dirs()

    with st.sidebar:
        st.title("Image Studio")
        page = st.radio("Go to", PAGES, key="page")
        st.divider()

    try:
        upload_view.render_uploader()
        images = st.session_state.get("images", {})

        if page == "Upload":
            upload_view.render_previews()
        elif page == "History":
            history_view.render()
        elif not images:
            st.info("Upload at least one image in the sidebar first.")
        elif page == "Detect":
            detection_view.render()
        elif page == "Process":
            processing_view.render()
    except AppError as exc:
        st.error(str(exc))
    except Exception:
        logger.exception("Unexpected error")
        st.error("Something went wrong. Please try again or re-upload the image.")


main()