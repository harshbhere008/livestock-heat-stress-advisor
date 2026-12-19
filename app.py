"""Entry point for the Livestock Heat Stress Advisory Streamlit application."""

from __future__ import annotations

import streamlit as st

from advisory.messages import get_advice
from core.physiology import physio_points
from core.risk import final_risk
from data.sensor_interface import get_readings_with_status
from ui.components import (
    compute_thi_summary,
    render_animal_inputs,
    render_dashboard,
    render_footer,
    render_risk_result,
)
from ui.history import render_history
from ui.sidebar import render_sidebar


def main() -> None:
    """Wire together sidebar, data acquisition, core scoring, advisory, and UI."""
    st.set_page_config(
        page_title="Livestock Heat Stress Advisory",
        page_icon="🐄",
        layout="wide",
    )
    st.title("Livestock Heat Stress Advisory")

    sidebar = render_sidebar()
    source = "manual" if sidebar.manual_mode else "weather"
    readings_df, _, fallback_warning = get_readings_with_status(
        source=source,
        lat=sidebar.lat,
        lon=sidebar.lon,
        manual_temp=sidebar.manual_temp,
        manual_rh=sidebar.manual_rh,
    )

    summary = compute_thi_summary(readings_df)
    render_dashboard(summary, fallback_warning)

    resp, body_temp, feed_drop, milk_drop = render_animal_inputs()
    points, notes = physio_points(resp, body_temp, feed_drop, milk_drop)
    risk, score = final_risk(
        thi_lvl=int(summary["current_lvl"]),
        points=points,
        resp=resp,
        body_temp=body_temp,
    )
    advice = get_advice(risk, sidebar.lang)

    render_risk_result(risk=risk, score=score, advice=advice, notes=notes)

    render_history(
        {
            "location": "Manual" if sidebar.manual_mode else sidebar.location_name,
            "temp_c": round(float(summary["current_temp"]), 1),
            "rh_pct": round(float(summary["current_rh"]), 1),
            "thi": round(float(summary["current_thi"]), 2),
            "resp_rate": resp,
            "body_temp": body_temp,
            "feed_drop_pct": feed_drop,
            "milk_drop_pct": milk_drop,
            "score": score,
            "risk": risk,
        }
    )
    render_footer()


if __name__ == "__main__":
    main()
