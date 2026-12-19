"""Session-state reading history table and CSV export."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from config.settings import APP_TIMEZONE


def render_history(current_record: dict[str, object]) -> None:
    """Render save button, session history table, and CSV download."""
    st.subheader("Reading History")
    if "history" not in st.session_state:
        st.session_state["history"] = []

    if st.button("Save this reading", key="save_reading_btn"):
        record = {
            "timestamp": pd.Timestamp.now(tz=APP_TIMEZONE).strftime("%Y-%m-%d %H:%M:%S"),
            **current_record,
        }
        st.session_state["history"].append(record)

    history_rows: list[dict[str, object]] = st.session_state["history"]
    if not history_rows:
        st.caption("No readings saved yet. Click 'Save this reading' to record an observation.")
        return

    history_df = pd.DataFrame(history_rows)
    st.dataframe(history_df)

    csv_data = history_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download CSV",
        data=csv_data,
        file_name="livestock_heat_stress_history.csv",
        mime="text/csv",
        key="download_csv_btn",
    )
