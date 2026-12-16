"""History screen: list saved records, open one, delete one."""
from collections import Counter

import streamlit as st

from src import history
from src.errors import AppError


def render() -> None:
    st.header("4. History")

    try:
        records = history.list_records()
    except AppError as exc:
        st.error(str(exc))
        return

    if not records:
        st.info("No saved results yet. Use 'Save to history' under a detected image.")
        return

    st.dataframe(records, hide_index=True, width="stretch")

    selected = st.selectbox(
        "Open a record",
        records,
        format_func=lambda r: f"#{r['id']} - {r['image_name']} - {r['processed_at']}",
    )

    try:
        record = history.get_record(selected["id"])
    except AppError as exc:
        st.error(str(exc))
        return

    left, right = st.columns([2, 1])
    with left:
        st.image(record["image"], width="stretch")
    with right:
        st.metric("Objects detected", record["object_count"])
        st.caption(f"Threshold used: {record['threshold']:.2f}")
        counts = Counter(d["label"] for d in record["detections"])
        for label, count in counts.most_common():
            st.write(f"{label}: {count}")

        if st.button("Delete this record", key=f"delete_{record['id']}"):
            try:
                history.delete_record(record["id"])
            except AppError as exc:
                st.error(str(exc))
            else:
                st.rerun()