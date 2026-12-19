"""Entry point for the Livestock Heat Stress Advisory Streamlit application."""

from __future__ import annotations

import streamlit as st

from advisory.messages import (
    get_advice,
    get_fertility_advice,
    get_ui_text,
    get_vet_escalation_message,
)
from config.settings import (
    DEFAULT_COOLING_COST_INR,
    DEFAULT_MILK_PRICE_INR,
    RISK_RED,
    SPECIES_PROFILES,
)
from core.economics import estimate_loss, intervention_roi
from core.fertility import estrus_alert_window, fertility_risk
from core.physiology import physio_points
from core.risk import env_management_points, final_risk
from data.sensor_interface import get_readings_with_status
from ui.components import (
    compute_thi_summary,
    render_action_playbook,
    render_animal_inputs,
    render_animal_tag_and_status,
    render_dashboard,
    render_farmer_observations,
    render_fertility_and_economics,
    render_footer,
    render_risk_result,
)
from ui.history import render_history, render_log_history_page
from ui.marketplace import render_marketplace_tab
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
    tab_advisory, tab_history, tab_marketplace = st.tabs(
        [
            get_ui_text("tab_advisory", sidebar.lang),
            get_ui_text("tab_history", sidebar.lang),
            get_ui_text("tab_marketplace", sidebar.lang),
        ]
    )

    readings_df, _, fallback_warning = get_readings_with_status(
        source=sidebar.source,
        lat=sidebar.lat,
        lon=sidebar.lon,
        manual_temp=sidebar.manual_temp,
        manual_rh=sidebar.manual_rh,
        sim_scenario=sidebar.sim_scenario,
    )
    summary = compute_thi_summary(readings_df)

    with tab_advisory:
        render_dashboard(summary, fallback_warning)

        animal_id, status = render_animal_tag_and_status()
        species, signs, water_access, shelter = render_farmer_observations()

        if sidebar.demo_preset is not None:
            resp = float(sidebar.demo_preset["resp"])  # type: ignore[arg-type]
            body_temp = float(sidebar.demo_preset["body_temp"])  # type: ignore[arg-type]
            feed_drop = float(sidebar.demo_preset["feed_drop"])  # type: ignore[arg-type]
            milk_drop = float(sidebar.demo_preset["milk_drop"])  # type: ignore[arg-type]
            st.caption(
                f"Demo Preset Active — Resp: {resp:g}/min, Body Temp: {body_temp:.1f}°C, "
                f"Feed Drop: {feed_drop:g}%, Milk Drop: {milk_drop:g}%"
            )
        else:
            resp, body_temp, feed_drop, milk_drop = render_animal_inputs()

        thi_lvl = int(summary["current_lvl"])
        points, notes = physio_points(resp, body_temp, feed_drop, milk_drop)
        mgmt_points, mgmt_notes = env_management_points(
            water_access=water_access,
            shelter=shelter,
            signs=signs,
        )
        risk, score = final_risk(
            thi_lvl=thi_lvl,
            points=points,
            resp=resp,
            body_temp=body_temp,
            extra_points=mgmt_points,
        )
        advice = get_advice(risk, sidebar.lang)
        all_notes = [*notes, *mgmt_notes]

        render_risk_result(risk=risk, score=score, advice=advice, notes=all_notes)
        if risk == RISK_RED:
            st.error(get_vet_escalation_message(sidebar.lang))

        fert = fertility_risk(thi_lvl, body_temp, resp, status=status)
        estrus_windows = estrus_alert_window(readings_df)
        baseline_yield = float(SPECIES_PROFILES[species]["baseline_yield_l"])
        econ_loss = estimate_loss(
            species=species,
            milk_yield_l=baseline_yield,
            milk_price=DEFAULT_MILK_PRICE_INR,
            feed_drop_pct=feed_drop,
            milk_drop_pct=milk_drop,
            thi_level=thi_lvl,
        )
        roi = intervention_roi(
            current_risk=risk,
            estimated_loss=econ_loss["daily_milk_revenue_loss_inr"],
            cooling_cost_inr=DEFAULT_COOLING_COST_INR,
        )
        render_fertility_and_economics(
            fert=fert,
            estrus_windows=estrus_windows,
            loss=econ_loss,
            roi=roi,
            fertility_title=get_ui_text("fertility_header", sidebar.lang),
            fertility_action=get_fertility_advice(str(fert["risk_band"]), sidebar.lang),
            economics_title=get_ui_text("economics_header", sidebar.lang),
        )

        render_action_playbook(
            risk=risk,
            species=species,
            title=get_ui_text("playbook_header", sidebar.lang),
        )

        render_history(
            {
                "animal_id": animal_id,
                "location": "Manual" if sidebar.manual_mode else sidebar.location_name,
                "species": species,
                "status": status,
                "signs": signs,
                "temp_c": round(float(summary["current_temp"]), 1),
                "rh_pct": round(float(summary["current_rh"]), 1),
                "thi": round(float(summary["current_thi"]), 2),
                "water_access": water_access,
                "shelter": shelter,
                "resp_rate": resp,
                "body_temp": body_temp,
                "feed_drop_pct": feed_drop,
                "milk_drop_pct": milk_drop,
                "daily_loss_inr": econ_loss["daily_milk_revenue_loss_inr"],
                "score": score,
                "risk": risk,
            }
        )

    with tab_history:
        render_log_history_page()

    with tab_marketplace:
        render_marketplace_tab(
            risk_level=risk,
            feed_drop_pct=feed_drop,
            location=sidebar.location_name,
            body_temp=body_temp,
            resp_rate=resp,
        )

    render_footer()


if __name__ == "__main__":
    main()
