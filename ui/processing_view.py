"""Processing screen: apply edits to one image, chain them, reset to original."""
from pathlib import Path
import streamlit as st

from src import config, export, processing


def render() -> None:
    images = st.session_state.get("images", {})
    if not images:
        st.session_state["processed"] = {}
        return

    st.header("3. Process images")

    processed = st.session_state.setdefault("processed", {})
    for stale in set(processed) - set(images):  # drop edits for removed uploads
        del processed[stale]

    name = st.selectbox("Image to edit", list(images))
    original = images[name]
    current = processed.get(name, original)

    def apply(function, *args) -> None:
        processed[name] = function(current, *args)
        st.rerun()

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Grayscale", key=f"gray_{name}"):
            apply(processing.to_grayscale)
        if st.button("Edge detection", key=f"edge_{name}"):
            apply(processing.detect_edges)

        brightness = st.slider("Brightness", *config.BRIGHTNESS_RANGE, 0, key=f"b_{name}")
        contrast = st.slider("Contrast", *config.CONTRAST_RANGE, 1.0, 0.1, key=f"c_{name}")
        if st.button("Apply brightness/contrast", key=f"bc_{name}"):
            apply(processing.adjust_brightness_contrast, brightness, contrast)

    with col2:
        percent = st.slider("Resize (%)", *config.RESIZE_PERCENT_RANGE, 100, key=f"r_{name}")
        if st.button("Apply resize", key=f"rs_{name}"):
            apply(processing.resize, percent)

        angle = st.slider("Rotate (degrees)", -180, 180, 0, key=f"a_{name}")
        if st.button("Apply rotation", key=f"rot_{name}"):
            apply(processing.rotate, angle)

        kernel = st.slider("Blur strength", *config.BLUR_KERNEL_RANGE, 5, 2, key=f"k_{name}")
        if st.button("Apply blur", key=f"bl_{name}"):
            apply(processing.blur, kernel)

    if st.button("Reset to original", key=f"reset_{name}"):
        processed.pop(name, None)
        st.rerun()

    left, right = st.columns(2)
    with left:
        st.caption(f"Original {original.shape[1]}x{original.shape[0]}")
        st.image(original, width="stretch")
    with right:
        st.caption(f"Processed {current.shape[1]}x{current.shape[0]}")
        st.image(current, width="stretch")
        st.download_button(
            "Download processed image",
            export.image_to_png_bytes(current),
            file_name=f"{Path(name).stem}_processed.png",
            mime="image/png",
            key=f"dl_proc_{name}",
            on_click="ignore",
        )        