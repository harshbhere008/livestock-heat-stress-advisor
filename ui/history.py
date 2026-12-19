"""Session-state and SQLite reading history, filters, charts, and CSV export."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from config.settings import (
    APP_TIMEZONE,
    OBSERVATIONS_DB_PATH,
    SUPPORTED_SPECIES,
    VALID_RISK_LEVELS,
)
from core.herd import build_vet_report, summarize_herd
from data.demo_data import load_demo_observations
from data.observation_log import load_observations, save_observation


def render_history(
    current_record: dict[str, object],
    *,
    db_path: Path | str | None = None,
) -> None:
    """Render save button (persisting to session_state and SQLite), table, and CSV download."""
    target_db = OBSERVATIONS_DB_PATH if db_path is None else db_path
    st.subheader("Save Observation")
    if "history" not in st.session_state:
        st.session_state["history"] = []

    if st.button("Save this reading", key="save_reading_btn"):
        now_str = pd.Timestamp.now(tz=APP_TIMEZONE).strftime("%Y-%m-%d %H:%M:%S")
        record = {"timestamp": now_str, **current_record}
        st.session_state["history"].append(record)
        save_observation(
            location=str(current_record["location"]),
            species=str(current_record["species"]),
            signs=list(current_record["signs"]),  # type: ignore[arg-type]
            temp_c=float(current_record["temp_c"]),
            rh_pct=float(current_record["rh_pct"]),
            thi=float(current_record["thi"]),
            water_access=str(current_record["water_access"]),
            shelter=str(current_record["shelter"]),
            score=int(current_record["score"]),
            risk_level=str(current_record["risk"]),
            db_path=target_db,
        )
        st.success("Observation saved to local log.")

    history_rows: list[dict[str, object]] = st.session_state["history"]
    if not history_rows:
        st.caption("No readings saved in this session yet. Click 'Save this reading' to record.")
        return

    history_df = pd.DataFrame(history_rows)
    herd_summary = summarize_herd(history_df)
    st.markdown("**Session Herd Summary**")
    h1, h2, h3, h4 = st.columns(4)
    h1.metric("Animals Logged", str(herd_summary["total_animals"]))
    h2.metric(
        "Risk Split (G/Y/R)",
        f"{herd_summary['green_count']}/{herd_summary['yellow_count']}/{herd_summary['red_count']}",
    )
    h3.metric("Avg THI", f"{herd_summary['avg_thi']:.1f}")
    h4.metric("Est. Daily Loss", f"₹{herd_summary['total_daily_loss_inr']:.0f}")

    st.dataframe(history_df)

    dl1, dl2 = st.columns(2)
    csv_data = history_df.to_csv(index=False).encode("utf-8")
    dl1.download_button(
        label="Download Session CSV",
        data=csv_data,
        file_name="livestock_heat_stress_history.csv",
        mime="text/csv",
        key="download_csv_btn",
    )
    vet_report_txt = build_vet_report(history_df).encode("utf-8")
    dl2.download_button(
        label="Export Vet Report (Text)",
        data=vet_report_txt,
        file_name="vet_escalation_report.txt",
        mime="text/plain",
        key="download_vet_report_btn",
    )


def render_log_history_page(db_path: Path | str | None = None) -> None:
    """Render SQLite observation log history with herd summary, filters, charts, and exports."""
    st.subheader("Farmer Observation Log & Animal Husbandry Store")

    target_db = OBSERVATIONS_DB_PATH if db_path is None else db_path
    all_df = load_observations(db_path=target_db)
    if all_df.empty:
        st.info("No saved observations yet. Save a reading or load 5 sample herd records.")
        if st.button("🐄 Load 5 Sample Herd Records", key="history_load_demo_btn"):
            load_demo_observations(db_path=target_db)
            st.rerun()
        return

    # Persistent SQLite Herd Summary
    db_summary = summarize_herd(all_df)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Records", str(db_summary["total_animals"]))
    m2.metric(
        "Risk Split (G/Y/R)",
        f"{db_summary['green_count']}/{db_summary['yellow_count']}/{db_summary['red_count']}",
    )
    m3.metric("Avg THI", f"{db_summary['avg_thi']:.1f}")
    m4.metric("Species Logged", str(all_df["species"].nunique()))

    col1, col2, col3, col4 = st.columns(4)
    species_filter = col1.selectbox(
        "Filter by Species",
        options=["All", *SUPPORTED_SPECIES],
        key="history_species_filter",
    )
    risk_filter = col2.selectbox(
        "Filter by Risk Level",
        options=["All", *VALID_RISK_LEVELS],
        key="history_risk_filter",
    )

    min_date = pd.to_datetime(all_df["date"]).min().date()
    max_date = pd.to_datetime(all_df["date"]).max().date()
    start_date = col3.date_input("From Date", value=min_date, key="history_start_date")
    end_date = col4.date_input("To Date", value=max_date, key="history_end_date")

    filtered_df = load_observations(
        db_path=target_db,
        species=species_filter,
        risk_level=risk_filter,
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
    )

    if filtered_df.empty:
        st.warning("No observations match the selected filters.")
        return

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.markdown("**Risk Levels Over Time**")
        risk_by_date = filtered_df.groupby(["date", "risk_level"]).size().unstack(fill_value=0)
        st.bar_chart(risk_by_date)

    with chart_col2:
        st.markdown("**Observed Signs Over Time**")
        exploded = filtered_df[["date", "signs_list"]].explode("signs_list").dropna()
        if exploded.empty:
            st.caption("No behavioral signs recorded in the filtered entries.")
        else:
            signs_by_date = exploded.groupby(["date", "signs_list"]).size().unstack(fill_value=0)
            st.bar_chart(signs_by_date)

    display_cols = [
        "date",
        "location",
        "species",
        "signs_display",
        "temp_c",
        "rh_pct",
        "thi",
        "water_access",
        "shelter",
        "score",
        "risk_level",
    ]
    st.dataframe(filtered_df[display_cols])

    csv_bytes = filtered_df[display_cols].to_csv(index=False).encode("utf-8")
    ex1, ex2 = st.columns(2)
    ex1.download_button(
        label="Export Filtered Log CSV",
        data=csv_bytes,
        file_name="observation_log_export.csv",
        mime="text/csv",
        key="export_log_csv_btn",
    )
    vet_txt = build_vet_report(filtered_df).encode("utf-8")
    ex2.download_button(
        label="Export Vet Escalation Report (TXT)",
        data=vet_txt,
        file_name="sqlite_vet_escalation_report.txt",
        mime="text/plain",
        key="export_log_vet_btn",
    )
