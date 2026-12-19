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
    BODY_TEMP_DEFAULT,
    DEFAULT_COOLING_COST_INR,
    DEFAULT_MILK_PRICE_INR,
    FEED_DROP_DEFAULT,
    MILK_DROP_DEFAULT,
    RESP_DEFAULT,
    RISK_ORANGE,
    RISK_RED,
    SPECIES_PROFILES,
)
from core.economics import estimate_loss, intervention_roi
from core.fertility import estrus_alert_window, fertility_risk
from core.risk import assess_heat_stress
from data.demo_data import load_demo_observations
from data.sensor_interface import get_readings_with_status
from styles import inject_custom_css
from ui.components import (
    compute_thi_summary,
    render_action_playbook,
    render_animal_inputs,
    render_animal_tag_and_status,
    render_dashboard,
    render_farmer_observations,
    render_fertility_and_economics,
    render_footer,
    render_header_banner,
    render_risk_result,
    render_verdict_card,
)
from ui.easy_mode import (
    render_easy_mode_inputs,
    render_language_picker,
    render_voice_and_referral_bar,
)
from ui.history import render_history, render_log_history_page
from ui.marketplace import render_marketplace_tab
from ui.pages import (
    render_ask_advisor_tab,
    render_cost_and_scale_tab,
    render_ethics_tab,
    render_evidence_tab,
)
from ui.sidebar import render_sidebar


def main() -> None:
    """Wire together language picker, sidebar, data, unified risk scoring, and 7 UI tabs."""
    st.set_page_config(
        page_title="Livestock Heat Stress Advisory",
        page_icon="🐄",
        layout="wide",
    )

    sidebar = render_sidebar()
    lang = render_language_picker()
    if sidebar.lang != lang:
        lang = sidebar.lang

    inject_custom_css(
        easy_mode=not sidebar.detailed_mode,
        helper_mode=sidebar.helper_mode,
        high_contrast=sidebar.high_contrast,
        dark_mode=sidebar.dark_mode,
    )

    if sidebar.load_demo_clicked:
        demo_rows = load_demo_observations()
        st.session_state["history"] = demo_rows
        st.success("Loaded 5 demo animals across GREEN / YELLOW / ORANGE / RED!")

    readings_df, used_fallback, fallback_warning = get_readings_with_status(
        source=sidebar.source,
        lat=sidebar.lat,
        lon=sidebar.lon,
        manual_temp=sidebar.manual_temp,
        manual_rh=sidebar.manual_rh,
        sim_scenario=sidebar.sim_scenario,
    )
    summary = compute_thi_summary(readings_df)
    thi_lvl = int(summary["current_lvl"])

    render_header_banner(lang=lang, is_offline=used_fallback)

    (
        tab_advisory,
        tab_history,
        tab_marketplace,
        tab_advisor,
        tab_evidence,
        tab_cost,
        tab_ethics,
    ) = st.tabs(
        [
            get_ui_text("tab_advisory", lang),
            get_ui_text("tab_history", lang),
            get_ui_text("tab_marketplace", lang),
            get_ui_text("tab_advisor", lang),
            get_ui_text("tab_evidence", lang),
            get_ui_text("tab_cost", lang),
            get_ui_text("tab_ethics", lang),
        ]
    )

    with tab_advisory:
        verdict_placeholder = st.container()

        if sidebar.demo_preset is not None:
            animal_id, status = "Demo-01", "Lactating"
            species, signs, water_access, shelter = (
                "cow",
                [],
                "adequate",
                "shaded and ventilated",
            )
            resp = float(sidebar.demo_preset["resp"])  # type: ignore[arg-type]
            body_temp = float(sidebar.demo_preset["body_temp"])  # type: ignore[arg-type]
            feed_drop = float(sidebar.demo_preset["feed_drop"])  # type: ignore[arg-type]
            milk_drop = float(sidebar.demo_preset["milk_drop"])  # type: ignore[arg-type]
            st.caption(
                f"Demo Preset Active — Resp: {resp:g}/min, Body Temp: {body_temp:.1f}°C, "
                f"Feed Drop: {feed_drop:g}%, Milk Drop: {milk_drop:g}%"
            )
        elif sidebar.detailed_mode:
            animal_id, status = render_animal_tag_and_status()
            species, signs, water_access, shelter = render_farmer_observations()
            resp, body_temp, feed_drop, milk_drop = render_animal_inputs()
        else:
            # Default Easy Mode: picture cards + voice input, no typing or numbers required
            animal_id, status, species = "Easy-01", "Lactating", "cow"
            signs, water_access, shelter = render_easy_mode_inputs(lang)
            resp = float(RESP_DEFAULT)
            body_temp = float(BODY_TEMP_DEFAULT)
            feed_drop = float(FEED_DROP_DEFAULT)
            milk_drop = float(MILK_DROP_DEFAULT)

        assessment = assess_heat_stress(
            thi_lvl=thi_lvl,
            resp=resp,
            body_temp=body_temp,
            feed_drop=feed_drop,
            milk_drop=milk_drop,
            water_access=water_access,
            shelter=shelter,
            signs=signs,
        )
        risk = str(assessment["risk"])
        score = int(assessment["score"])  # type: ignore[arg-type]
        all_notes: list[str] = assessment["notes"]  # type: ignore[assignment]
        breakdown: list[dict[str, object]] = assessment["breakdown"]  # type: ignore[assignment]
        override_reason: str | None = assessment["override_reason"]  # type: ignore[assignment]
        advice = get_advice(risk, lang)

        with verdict_placeholder:
            render_verdict_card(
                risk=risk,
                score=score,
                advice=advice,
                breakdown=breakdown,
                override_reason=override_reason,
            )
            render_voice_and_referral_bar(risk=risk, advice=advice, lang=lang)

        render_dashboard(summary, fallback_warning)

        if risk in (RISK_ORANGE, RISK_RED):
            st.error(get_vet_escalation_message(lang))

        render_risk_result(risk=risk, score=score, advice=advice, notes=all_notes)

        fert = fertility_risk(thi_lvl, body_temp, resp, status=status, animal_risk=risk)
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
            fertility_title=get_ui_text("fertility_header", lang),
            fertility_action=get_fertility_advice(str(fert["risk_band"]), lang),
            economics_title=get_ui_text("economics_header", lang),
        )

        render_action_playbook(
            risk=risk,
            species=species,
            title=get_ui_text("playbook_header", lang),
            lang=lang,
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

    with tab_advisor:
        render_ask_advisor_tab(risk=risk, advice=advice, lang=lang)

    with tab_evidence:
        render_evidence_tab()

    with tab_cost:
        render_cost_and_scale_tab()

    with tab_ethics:
        render_ethics_tab()

    render_footer()


if __name__ == "__main__":
    main()
