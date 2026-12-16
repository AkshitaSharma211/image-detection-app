"""Detection screen: threshold slider, annotated images, total and per-category counts."""
import streamlit as st


from src import config, history
from src.detector import (
    count_by_category,
    detect,
    draw_boxes,
    filter_by_confidence,
)
from src.errors import AppError

@st.cache_data(show_spinner="Detecting objects...")
def _cached_detect(image):
    """Run YOLO once per distinct image; later calls return the stored result."""
    return detect(image)


def render() -> None:
    images = st.session_state.get("images", {})
    if not images:
        return

    st.header("2. Detect objects")

    threshold = st.slider(
        "Minimum confidence",
        min_value=config.CONFIDENCE_MIN,
        max_value=config.CONFIDENCE_MAX,
        value=config.DEFAULT_CONFIDENCE,
        step=config.CONFIDENCE_STEP,
    )

    for name, image in images.items():
        all_detections = _cached_detect(image)
        shown = filter_by_confidence(all_detections, threshold)

        st.subheader(name)
        left, right = st.columns([2, 1])

        with left:
            st.image(draw_boxes(image, shown), width="stretch")

        with right:
            st.metric("Objects detected", len(shown))
            if shown:
                st.write("**By category**")
                for label, count in count_by_category(shown).items():
                    st.write(f"{label}: {count}")
            else:
                st.info("No objects found at this threshold. Try lowering it.")

            if st.button("Save to history", key=f"save_{name}"):
                try:
                    history.save_record(
                        name,
                        draw_boxes(image, shown),
                        [d.to_dict() for d in shown],
                        threshold,
                    )
                    st.success("Saved to history.")
                except AppError as exc:
                    st.error(str(exc))    