"""Dashboard metric cards, risk banner, THI chart, and early-warning UI."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from advisory.messages import t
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
    RISK_ORANGE,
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
from ui.voice import speak_text

_BANNER_STYLES: dict[str, tuple[str, str, str, str]] = {
    RISK_GREEN: ("#FFFFFF", "#43A047", "LOW RISK (GREEN)", "😊"),
    RISK_YELLOW: ("#1F2933", "#F9A825", "MODERATE RISK (YELLOW)", "🙂"),
    RISK_ORANGE: ("#FFFFFF", "#FB8C00", "HIGH RISK (ORANGE)", "😟"),
    RISK_RED: ("#FFFFFF", "#E53935", "URGENT RISK (RED)", "🚨"),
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
        y_min = 55.0
        y_max = max(90.0, float(chart_df["thi"].max()) + 2.0)
        fig = go.Figure()
        fig.add_hrect(y0=y_min, y1=72, fillcolor="rgba(67,160,71,0.12)", line_width=0)
        fig.add_hrect(y0=72, y1=78, fillcolor="rgba(249,168,37,0.14)", line_width=0)
        fig.add_hrect(y0=78, y1=82, fillcolor="rgba(251,140,0,0.16)", line_width=0)
        fig.add_hrect(y0=82, y1=y_max, fillcolor="rgba(229,57,53,0.14)", line_width=0)
        fig.add_trace(
            go.Scatter(
                x=chart_df["time"],
                y=chart_df["thi"],
                mode="lines",
                line={"color": "#1B5E20", "width": 3, "shape": "spline"},
                name="THI",
                hovertemplate="%{x|%d %b %H:%M}<br>THI: %{y:.1f}<extra></extra>",
            )
        )
        now_ts = pd.Timestamp.now(tz=APP_TIMEZONE).floor("h")
        if chart_df["time"].min() <= now_ts <= chart_df["time"].max():
            fig.add_vline(
                x=now_ts.timestamp() * 1000,
                line_dash="dash",
                line_color="#1F2933",
                annotation_text="Now",
                annotation_position="top right",
            )
        fig.update_layout(
            yaxis={"range": [y_min, y_max], "title": "THI"},
            xaxis={"title": "Time"},
            margin={"l": 10, "r": 10, "t": 20, "b": 10},
            height=280,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)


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


def render_header_banner(lang: str, is_offline: bool = False) -> None:
    """Render green gradient hero banner with SDG 2/3/13 pills and optional offline badge."""
    offline_html = (
        f'<span class="sdg-pill" style="background:#B71C1C;">⚠️ {t("offline_badge", lang)}</span>'
        if is_offline
        else ""
    )
    st.markdown(
        f"""
        <div class="hero-banner">
            <div style="font-size:1.65rem;font-weight:800;">🐄 {t("app_title", lang)}</div>
            <div style="font-size:1.0rem;opacity:0.95;margin-top:2px;">
                {t("app_tagline", lang)}
            </div>
            <div>
                <span class="sdg-pill">SDG 2 Zero Hunger</span>
                <span class="sdg-pill">SDG 3 Good Health</span>
                <span class="sdg-pill">SDG 13 Climate Action</span>
                {offline_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_verdict_card(
    risk: str,
    score: int,
    advice: str,
    breakdown: list[dict[str, object]],
    override_reason: str | None = None,
) -> None:
    """Render the top traffic-light verdict card and 'Why this level?' breakdown."""
    text_color, bg_color, title, face = _BANNER_STYLES[risk]
    pulse_cls = "red-verdict-pulse" if risk == RISK_RED else ""
    st.markdown(
        f"""
        <div class="{pulse_cls}" style="
            background-color: {bg_color};
            color: {text_color};
            padding: 1.1rem 1.4rem;
            border-radius: 16px;
            margin: 0.5rem 0 1rem 0;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        ">
            <div style="font-size: 1.6rem; font-weight: 800; line-height: 1.2;">
                {face} {title} &nbsp;|&nbsp; Score: {score}
            </div>
            <div style="font-size: 1.1rem; font-weight: 600; margin-top: 0.4rem;">
                {advice}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.expander("Why this level?"):
        if override_reason:
            st.warning(f"Safety override triggered: {override_reason}")
        for item in breakdown:
            st.markdown(f"- **{item['factor']}**: {item['points']}")


def render_risk_result(risk: str, score: int, advice: str, notes: list[str]) -> None:
    """Render detected warning signs and advisory note."""
    st.subheader("Recommended Action")
    st.info(f"{advice} (Possible heat-stress signs — advisory only, not a diagnosis.)")

    st.subheader("Detected Warning Signs")
    if notes:
        for note in notes:
            st.markdown(f"- {note}")
    else:
        st.markdown("- No physiological warning signs detected.")


def render_action_playbook(
    risk: str,
    species: str,
    title: str = "Action Playbook",
    lang: str = "en",
) -> None:
    """Render numbered action playbook with icons, urgent highlight, and per-step Listen button."""
    st.subheader(f"{title} ({species.title()})")
    step_keys = [
        ("💧", "playbook_step_1"),
        ("🌳", "playbook_step_2"),
        ("💦", "playbook_step_3"),
        ("📞", "playbook_step_4"),
    ]
    for idx, (icon, key) in enumerate(step_keys, start=1):
        text = t(key, lang)
        c_txt, c_btn = st.columns([5, 1])
        is_urgent = (risk in (RISK_ORANGE, RISK_RED) and idx in (3, 4)) or (
            risk == RISK_YELLOW and idx == 1
        )
        prefix = "🚨 " if is_urgent else ""
        c_txt.markdown(f"**{idx}. {prefix}{icon} {text}**")
        if c_btn.button("🔊", key=f"pb_speak_{idx}", use_container_width=True):
            speak_text(text, lang=lang, autoplay=True, key=f"pb_tts_{idx}")


def render_footer() -> None:
    """Render system scope, AI note, and veterinary disclaimer."""
    st.divider()
    st.caption(
        "Limitations: Thresholds are calibrated for dairy cattle and may vary by breed and age. "
        "Uses weather forecasts and farmer-entered values instead of live sensors. "
        "Advisory only, not a diagnosis — AI explains, it does not diagnose. "
        "Built by Team El Niño Resilience (PS-19)."
    )
