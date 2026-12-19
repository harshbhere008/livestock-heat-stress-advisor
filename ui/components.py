"""Dashboard metric cards, risk banner, THI chart, and early-warning UI."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from config.settings import (
    ANIMAL_STATUSES,
    APP_TIMEZONE,
    BODY_TEMP_DEFAULT,
    BODY_TEMP_MAX,
    BODY_TEMP_MIN,
    EARLY_WARNING_MIN_THI_LEVEL,
    FEED_DROP_DEFAULT,
    FEED_DROP_MAX,
    FEED_DROP_MIN,
    FORECAST_LOOKAHEAD_HOURS,
    MILK_DROP_DEFAULT,
    MILK_DROP_MAX,
    MILK_DROP_MIN,
    RESP_DEFAULT,
    RESP_MAX,
    RESP_MIN,
    RISK_GREEN,
    RISK_RED,
    RISK_YELLOW,
    SHELTER_POINTS,
    SIGN_LABELS,
    SPECIES_LABELS,
    SPECIES_SIGNS,
    SUPPORTED_SPECIES,
    WATER_ACCESS_POINTS,
)
from core.thi import calc_thi, thi_level

_BANNER_STYLES: dict[str, tuple[str, str, str]] = {
    RISK_GREEN: ("#1b5e20", "#e8f5e9", "LOW RISK (GREEN)"),
    RISK_YELLOW: ("#8a5300", "#fff8e1", "MODERATE RISK (YELLOW)"),
    RISK_RED: ("#b71c1c", "#ffebee", "HIGH / EMERGENCY RISK (RED)"),
}


def compute_thi_summary(df: pd.DataFrame) -> dict[str, object]:
    """Compute current and next-24h peak THI metrics from an environmental DataFrame."""
    work = df.copy()
    work["thi"] = [calc_thi(float(t), float(h)) for t, h in zip(work["temp"], work["rh"])]

    now = pd.Timestamp.now(tz=APP_TIMEZONE).floor("h")
    past_or_now = work[work["time"] <= now]
    current_row = past_or_now.iloc[-1] if not past_or_now.empty else work.iloc[0]

    current_time = current_row["time"]
    current_temp = float(current_row["temp"])
    current_rh = float(current_row["rh"])
    current_thi = float(current_row["thi"])
    current_lvl, current_label = thi_level(current_thi)

    horizon = current_time + pd.Timedelta(hours=FORECAST_LOOKAHEAD_HOURS)
    future_24h = work[(work["time"] > current_time) & (work["time"] <= horizon)]
    if future_24h.empty:
        peak_thi = current_thi
        peak_lvl, peak_label = current_lvl, current_label
    else:
        peak_thi = float(future_24h["thi"].max())
        peak_lvl, peak_label = thi_level(peak_thi)

    early_warning = peak_lvl >= EARLY_WARNING_MIN_THI_LEVEL and current_lvl < peak_lvl

    return {
        "df_with_thi": work,
        "current_temp": current_temp,
        "current_rh": current_rh,
        "current_thi": current_thi,
        "current_lvl": current_lvl,
        "current_label": current_label,
        "peak_thi": peak_thi,
        "peak_lvl": peak_lvl,
        "peak_label": peak_label,
        "early_warning": early_warning,
    }


def render_dashboard(summary: dict[str, object], fallback_warning: str | None) -> None:
    """Render weather metrics, early-warning alert, and THI trend chart."""
    if fallback_warning:
        st.warning(f"Live weather unavailable ({fallback_warning}). Showing offline sample data.")

    col1, col2 = st.columns(2)
    col1.metric("Temperature", f"{summary['current_temp']:.1f} °C")
    col2.metric("Relative Humidity", f"{summary['current_rh']:.0f}%")

    col3, col4 = st.columns(2)
    col3.metric(
        "Current THI",
        f"{summary['current_thi']:.1f}",
        delta=str(summary["current_label"]),
        delta_color="off",
    )
    col4.metric(
        "Peak THI (Next 24h)",
        f"{summary['peak_thi']:.1f}",
        delta=str(summary["peak_label"]),
        delta_color="off",
    )

    if summary["early_warning"]:
        st.warning(
            f"Early Warning: THI is forecast to reach {summary['peak_thi']:.1f} "
            f"({summary['peak_label']}) within the next 24 hours. Prepare cooling measures early."
        )

    chart_df: pd.DataFrame = summary["df_with_thi"]  # type: ignore[assignment]
    if len(chart_df) > 1:
        st.subheader("THI Forecast Trend")
        st.line_chart(chart_df.set_index("time")["thi"])


def render_farmer_observations() -> tuple[str, list[str], str, str]:
    """Render species selector, behavioral sign checkboxes, water, and shelter inputs."""
    st.subheader("Animal & Shed Observations")
    col1, col2, col3 = st.columns(3)
    with col1:
        species = st.selectbox(
            "Species",
            options=list(SUPPORTED_SPECIES),
            format_func=lambda s: SPECIES_LABELS[s],
            key="species_select",
        )
    with col2:
        water_access = st.selectbox(
            "Water Access",
            options=list(WATER_ACCESS_POINTS.keys()),
            format_func=str.title,
            key="water_access_select",
        )
    with col3:
        shelter = st.selectbox(
            "Shelter Quality",
            options=list(SHELTER_POINTS.keys()),
            format_func=str.title,
            key="shelter_select",
        )

    st.markdown("**Observed Signs** (check all that apply)")
    allowed_signs = SPECIES_SIGNS[species]
    sign_cols = st.columns(2)
    selected_signs: list[str] = []
    for idx, sign in enumerate(allowed_signs):
        col = sign_cols[idx % 2]
        if col.checkbox(SIGN_LABELS[sign], key=f"sign_{sign}"):
            selected_signs.append(sign)

    return species, selected_signs, water_access, shelter


def render_animal_tag_and_status() -> tuple[str, str]:
    """Render optional local Animal ID tag and physiological status selector."""
    col1, col2 = st.columns(2)
    animal_id = col1.text_input(
        "Animal ID / Tag (optional, no owner PII)",
        value="",
        placeholder="e.g. Cow-01",
        key="animal_id_input",
    )
    status = col2.selectbox(
        "Physiological Status",
        options=list(ANIMAL_STATUSES),
        key="animal_status_select",
    )
    return animal_id.strip() or "Unspecified", status


def render_fertility_and_economics(
    fert: dict[str, object],
    estrus_windows: list[dict[str, object]],
    loss: dict[str, float],
    roi: dict[str, float],
    *,
    fertility_title: str,
    fertility_action: str,
    economics_title: str,
) -> None:
    """Render fertility risk, cool-hour AI windows, economic loss, and ROI metrics."""
    st.subheader(fertility_title)
    fcol1, fcol2 = st.columns(2)
    fcol1.metric("Fertility Risk Band", f"{fert['risk_band']} ({fert['label']})")
    fcol2.metric("Est. Conception Drop", f"{fert['conception_drop_pct']:.0f}%")
    st.info(fertility_action)

    if estrus_windows:
        next_win = estrus_windows[0]
        st.caption(
            f"Cool AI Window Detected: {len(estrus_windows)} low-stress hour(s) (THI < 72) in "
            f"the next 72h. Earliest: {next_win['time']} (THI {next_win['thi']})."
        )
    else:
        st.caption("No low-stress (THI < 72) AI windows in the next 72h forecast.")

    st.subheader(economics_title)
    ecol1, ecol2, ecol3, ecol4 = st.columns(4)
    ecol1.metric("Daily Milk Loss", f"₹{loss['daily_milk_revenue_loss_inr']:.0f}")
    ecol2.metric("30-Day Projected Loss", f"₹{loss['projected_monthly_loss_inr']:.0f}")
    ecol3.metric("Cooling Net Benefit", f"₹{roi['net_benefit_inr']:.0f}")
    payback = roi["payback_days"]
    payback_str = f"{payback:.1f} days" if payback != float("inf") else "N/A (Low risk)"
    ecol4.metric("Cooling Payback", payback_str)


def render_animal_inputs() -> tuple[float, float, float, float]:
    """Render physiological indicator inputs and return (resp, body_temp, feed_drop, milk_drop)."""
    st.subheader("Animal Physiological Indicators")
    col1, col2 = st.columns(2)
    with col1:
        resp = st.number_input(
            "Respiration Rate (breaths/min)",
            min_value=RESP_MIN,
            max_value=RESP_MAX,
            value=RESP_DEFAULT,
            step=1,
            help="Count flank movements for 1 full minute while the animal is resting.",
            key="resp_rate",
        )
        feed_drop = st.number_input(
            "Feed Intake Drop (%)",
            min_value=FEED_DROP_MIN,
            max_value=FEED_DROP_MAX,
            value=FEED_DROP_DEFAULT,
            step=1,
            key="feed_drop",
        )
    with col2:
        body_temp = st.number_input(
            "Body Temperature (°C)",
            min_value=BODY_TEMP_MIN,
            max_value=BODY_TEMP_MAX,
            value=BODY_TEMP_DEFAULT,
            step=0.1,
            format="%.1f",
            key="body_temp",
        )
        milk_drop = st.number_input(
            "Milk Yield Drop (%)",
            min_value=MILK_DROP_MIN,
            max_value=MILK_DROP_MAX,
            value=MILK_DROP_DEFAULT,
            step=1,
            key="milk_drop",
        )

    return float(resp), float(body_temp), float(feed_drop), float(milk_drop)


def render_risk_result(risk: str, score: int, advice: str, notes: list[str]) -> None:
    """Render the colored risk banner, score, advice text, and warning signs."""
    text_color, bg_color, title = _BANNER_STYLES[risk]
    st.markdown(
        f"""
        <div style="
            background-color: {bg_color};
            color: {text_color};
            border-left: 8px solid {text_color};
            padding: 1rem 1.25rem;
            border-radius: 0.5rem;
            margin: 0.75rem 0;
        ">
            <h3 style="margin: 0 0 0.25rem 0; color: {text_color};">{title}</h3>
            <p style="margin: 0; font-size: 1.05rem; font-weight: 600;">
                Combined Risk Score: {score}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Recommended Action")
    st.info(advice)

    st.subheader("Detected Warning Signs")
    if notes:
        for note in notes:
            st.markdown(f"- {note}")
    else:
        st.markdown("- No physiological warning signs detected.")


def render_action_playbook(risk: str, species: str, title: str = "Action Playbook") -> None:
    """Render dynamic step-by-step action playbook tailored to risk level and species."""
    st.subheader(f"{title} ({species.title()})")
    if risk == RISK_GREEN:
        steps = [
            "Maintain clean, cool drinking water access at all times.",
            "Keep shed roof shade and cross-ventilation unobstructed.",
            "Log routine observations daily to track seasonal THI trends.",
        ]
    elif risk == RISK_YELLOW:
        steps = [
            "Shift feeding to early morning (before 08:00) and evening/night hours.",
            "Add oral electrolytes and mineral mixture to drinking water.",
            "Turn on shed fans/misters and check respiration rate every 2 hours.",
            "Check the 72h Estrus Window above before scheduling AI.",
        ]
    else:
        steps = [
            "Immediate cooling: run fans + water sprinklers/misters and wet neck/flanks.",
            "Provide cool drinking water with electrolytes in deep shade.",
            "STOP moving or transporting animals; isolate heavily panting animals.",
            "Call veterinarian immediately (Helpline 1962) and use Marketplace Relief matches.",
        ]
    for idx, step in enumerate(steps, start=1):
        st.markdown(f"{idx}. {step}")


def render_footer() -> None:
    """Render system scope and veterinary disclaimer."""
    st.divider()
    st.caption(
        "Limitations: Thresholds are calibrated for dairy cattle and may vary by breed and age. "
        "This software uses weather data and farmer-entered values instead of live sensors. "
        "It is a decision-support tool and does not replace a qualified veterinarian."
    )
