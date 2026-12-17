"""Detection screen: slider, annotated images, counts, save, export, statistics."""
import time
from pathlib import Path

import streamlit as st

from src import config, export, history
from src.detector import (
    count_by_category,
    detect,
    draw_boxes,
    filter_by_confidence,
)
from src.errors import AppError


@st.cache_data(show_spinner="Detecting objects...")
def _cached_detect(image):
    """Run YOLO once per distinct image; return (detections, seconds taken)."""
    start = time.perf_counter()
    result = detect(image)
    return result, time.perf_counter() - start


def render() -> None:
    images = st.session_state.get("images", {})
    if not images:
        return

    st.header("Detect objects")

    threshold = st.slider(
        "Minimum confidence",
        min_value=config.CONFIDENCE_MIN,
        max_value=config.CONFIDENCE_MAX,
        value=config.DEFAULT_CONFIDENCE,
        step=config.CONFIDENCE_STEP,
    )

    stats = []
    zip_items = []

    for name, image in images.items():
        try:
            all_detections, seconds = _cached_detect(image)
        except AppError as exc:
            st.subheader(name)
            st.error(str(exc))
            continue

        shown = filter_by_confidence(all_detections, threshold)
        shown_dicts = [d.to_dict() for d in shown]
        annotated = draw_boxes(image, shown)
        stem = Path(name).stem

        stats.append({
            "Image": name,
            "Size": f"{image.shape[1]}x{image.shape[0]}",
            "Inference (ms)": round(seconds * 1000),
            "Objects shown": len(shown),
        })
        zip_items.append(
            {"name": name, "annotated": annotated, "detections": shown_dicts}
        )

        st.subheader(name)
        left, right = st.columns([2, 1])

        with left:
            st.image(annotated, width="stretch")

        with right:
            st.metric("Objects detected", len(shown))
            st.caption(
                f"Inference: {seconds * 1000:.0f} ms | "
                f"Image: {image.shape[1]}x{image.shape[0]} | Model: {config.MODEL_NAME}"
            )
            if shown:
                st.write("**By category**")
                for label, count in count_by_category(shown).items():
                    st.write(f"{label}: {count}")
            else:
                st.info("No objects found at this threshold. Try lowering it.")

            if st.button("Save to history", key=f"save_{name}"):
                try:
                    history.save_record(name, annotated, shown_dicts, threshold)
                    st.success("Saved to history.")
                except AppError as exc:
                    st.error(str(exc))

            st.download_button(
                "Download image with boxes",
                export.image_to_png_bytes(annotated),
                file_name=f"{stem}_detected.png",
                mime="image/png",
                key=f"dl_img_{name}",
                on_click="ignore",
            )
            st.download_button(
                "Download results (CSV)",
                export.detections_to_csv(shown_dicts),
                file_name=f"{stem}_detections.csv",
                mime="text/csv",
                key=f"dl_csv_{name}",
                on_click="ignore",
            )
            st.download_button(
                "Download results (JSON)",
                export.detections_to_json(name, threshold, shown_dicts),
                file_name=f"{stem}_detections.json",
                mime="application/json",
                key=f"dl_json_{name}",
                on_click="ignore",
            )

    if stats:
        st.divider()
        st.subheader("Performance statistics")
        average_ms = sum(row["Inference (ms)"] for row in stats) / len(stats)
        c1, c2, c3 = st.columns(3)
        c1.metric("Images processed", len(stats))
        c2.metric("Average inference", f"{average_ms:.0f} ms")
        c3.metric("Model", config.MODEL_NAME)
        st.dataframe(stats, hide_index=True, width="stretch")
        st.download_button(
            "Download all results (ZIP)",
            export.build_zip(zip_items, threshold),
            file_name="detection_results.zip",
            mime="application/zip",
            key="dl_zip",
            on_click="ignore",
        )