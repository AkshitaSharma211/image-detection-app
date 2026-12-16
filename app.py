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

def apply_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {padding-top: 2rem; max-width: 1300px;}
        [data-testid="stSidebar"] {border-right: 1px solid #2A2E3F;}
        div[data-testid="stMetric"] {
            background: #1A1D29;
            border: 1px solid #2A2E3F;
            border-radius: 12px;
            padding: 14px 18px;
        }
        div[data-testid="stImage"] img {border-radius: 12px;}
        .stButton > button {border-radius: 10px; font-weight: 600;}
        h1, h2, h3 {letter-spacing: -0.5px;}
        </style>
        """,
        unsafe_allow_html=True,
    )

def main() -> None:
    st.set_page_config(page_title="Image Detection App", layout="wide")
    apply_styles()
    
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