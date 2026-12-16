"""Entry point. Run with:  streamlit run app.py"""
import logging

import streamlit as st

from src import config
from src.errors import AppError
from ui import detection_view,upload_view,processing_view

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    st.set_page_config(page_title="Image Detection App", layout="wide")
    config.ensure_dirs()

    st.title("Image Processing & Object Detection")

    try:
        upload_view.render()
        detection_view.render()
        processing_view.render()
    except AppError as exc:
        # Expected problems: show the exact, user-friendly message.
        st.error(str(exc))
    except Exception:
        # Unexpected bugs: log the details, show a generic message.
        logger.exception("Unexpected error")
        st.error("Something went wrong. Please try again or re-upload the image.")


main()