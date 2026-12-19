"""Sidebar controls for language, location, data source, ESP32 simulator, and demo mode."""

from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

from advisory.messages import t
from config.settings import (
    DEFAULT_LANGUAGE,
    DEFAULT_LOCATION,
    LOCATIONS,
    MAX_HUMIDITY,
    MIN_HUMIDITY,
    RH_DEFAULT,
    SUPPORTED_LANGUAGES,
    TEMP_DEFAULT_C,
    TEMP_MAX_C,
    TEMP_MIN_C,
)
from ui.easy_mode import build_printable_poster_html

DEMO_SCENARIOS: dict[str, dict[str, object] | None] = {
    "None (Use Live / Custom Inputs)": None,
    "Scenario A: Normal Day (28°C, 50% RH, healthy)": {
        "source": "manual",
        "temp": 28.0,
        "rh": 50.0,
        "resp": 30,
        "body_temp": 38.5,
        "feed_drop": 0,
        "milk_drop": 0,
    },
    "Scenario B: Rising Heat + Feed/Milk Drop (35°C, 60% RH)": {
        "source": "manual",
        "temp": 35.0,
        "rh": 60.0,
        "resp": 55,
        "body_temp": 39.5,
        "feed_drop": 15,
        "milk_drop": 12,
    },
    "Scenario C: Severe Heat Emergency + Fertility Alert (40°C, 60% RH)": {
        "source": "manual",
        "temp": 40.0,
        "rh": 60.0,
        "resp": 85,
        "body_temp": 41.0,
        "feed_drop": 30,
        "milk_drop": 25,
    },
    "Scenario D: ESP32 Heatwave Simulator": {
        "source": "esp32_sim",
        "sim_scenario": "heatwave",
        "resp": 64,
        "body_temp": 39.9,
        "feed_drop": 18,
        "milk_drop": 15,
    },
}

DATA_SOURCE_OPTIONS: dict[str, str] = {
    "weather": "Live Weather API",
    "sample": "Sample Offline Data",
    "esp32_sim": "ESP32/DHT22 Sensor Simulator (Demo)",
    "manual": "Manual Entry",
}

SIM_SCENARIO_MAP: dict[str, str] = {
    "Normal": "normal",
    "Mild": "mild",
    "Heatwave": "heatwave",
    "Extreme Emergency": "extreme",
}


@dataclass(frozen=True)
class SidebarState:
    """User selections from the sidebar."""

    lang: str
    location_name: str
    lat: float
    lon: float
    source: str
    manual_mode: bool
    manual_temp: float
    manual_rh: float
    sim_scenario: str
    demo_preset: dict[str, object] | None
    detailed_mode: bool
    helper_mode: bool
    high_contrast: bool
    dark_mode: bool
    load_demo_clicked: bool


def render_sidebar() -> SidebarState:
    """Render sidebar controls and return the current user selections."""
    st.sidebar.header("Settings")

    if "lang" not in st.session_state:
        st.session_state["lang"] = DEFAULT_LANGUAGE

    lang_codes = list(SUPPORTED_LANGUAGES.keys())
    current_idx = (
        lang_codes.index(st.session_state["lang"]) if st.session_state["lang"] in lang_codes else 0
    )
    lang = st.sidebar.selectbox(
        "Language / भाषा",
        options=lang_codes,
        index=current_idx,
        format_func=lambda code: SUPPORTED_LANGUAGES[code],
        key="language_select",
    )
    st.session_state["lang"] = lang

    detailed_mode = st.sidebar.checkbox(
        t("detailed_mode_label", lang),
        value=False,
        key="detailed_mode_toggle",
    )
    helper_mode = st.sidebar.checkbox(
        t("helper_mode_label", lang),
        value=False,
        key="helper_mode_toggle",
    )
    high_contrast = st.sidebar.checkbox(
        t("high_contrast_label", lang),
        value=False,
        key="high_contrast_toggle",
    )
    dark_mode = st.sidebar.checkbox(
        t("dark_mode_label", lang),
        value=False,
        key="dark_mode_toggle",
    )

    load_demo_clicked = st.sidebar.button(
        f"🐄 {t('load_demo_btn', lang)}",
        key="load_demo_data_btn",
        use_container_width=True,
    )

    st.sidebar.download_button(
        label="🖨️ Village Poster (HTML)",
        data=build_printable_poster_html(lang),
        file_name=f"heat_stress_poster_{lang}.html",
        mime="text/html",
        key="download_poster_btn",
        use_container_width=True,
    )

    demo_label = st.sidebar.selectbox(
        "Demo Scenarios (Quick Select)",
        options=list(DEMO_SCENARIOS.keys()),
        key="demo_scenario_select",
    )
    demo_preset = DEMO_SCENARIOS[demo_label]

    location_options = [*LOCATIONS.keys(), "Custom"]
    location_name = st.sidebar.selectbox(
        "Location",
        options=location_options,
        index=location_options.index(DEFAULT_LOCATION),
        key="location_select",
    )

    if location_name == "Custom":
        default_lat, default_lon = LOCATIONS[DEFAULT_LOCATION]
        lat = st.sidebar.number_input(
            "Latitude",
            min_value=-90.0,
            max_value=90.0,
            value=default_lat,
            format="%.4f",
            key="custom_lat",
        )
        lon = st.sidebar.number_input(
            "Longitude",
            min_value=-180.0,
            max_value=180.0,
            value=default_lon,
            format="%.4f",
            key="custom_lon",
        )
    else:
        lat, lon = LOCATIONS[location_name]

    source_keys = list(DATA_SOURCE_OPTIONS.keys())
    selected_source = st.sidebar.selectbox(
        "Data Source",
        options=source_keys,
        format_func=lambda k: DATA_SOURCE_OPTIONS[k],
        key="data_source_select",
    )

    manual_checkbox = st.sidebar.checkbox(
        "Enter weather manually",
        value=False,
        key="manual_weather",
    )

    if demo_preset is not None:
        source = str(demo_preset["source"])
        manual_mode = source == "manual"
        manual_temp = float(demo_preset.get("temp", TEMP_DEFAULT_C))  # type: ignore[arg-type]
        manual_rh = float(demo_preset.get("rh", RH_DEFAULT))  # type: ignore[arg-type]
        sim_scenario = str(demo_preset.get("sim_scenario", "heatwave"))
        if source == "esp32_sim":
            st.sidebar.success("Simulated Hardware Status: ESP32 Connected (Demo Payload)")
        return SidebarState(
            lang=lang,
            location_name=location_name,
            lat=float(lat),
            lon=float(lon),
            source=source,
            manual_mode=manual_mode,
            manual_temp=manual_temp,
            manual_rh=manual_rh,
            sim_scenario=sim_scenario,
            demo_preset=demo_preset,
            detailed_mode=detailed_mode,
            helper_mode=helper_mode,
            high_contrast=high_contrast,
            dark_mode=dark_mode,
            load_demo_clicked=load_demo_clicked,
        )

    manual_mode = manual_checkbox or selected_source == "manual"
    source = "manual" if manual_mode else selected_source

    manual_temp = TEMP_DEFAULT_C
    manual_rh = RH_DEFAULT
    if manual_mode:
        manual_temp = st.sidebar.number_input(
            "Temperature (°C)",
            min_value=TEMP_MIN_C,
            max_value=TEMP_MAX_C,
            value=TEMP_DEFAULT_C,
            step=0.5,
            key="manual_temp",
        )
        manual_rh = st.sidebar.number_input(
            "Relative Humidity (%)",
            min_value=MIN_HUMIDITY,
            max_value=MAX_HUMIDITY,
            value=RH_DEFAULT,
            step=1.0,
            key="manual_rh",
        )

    sim_scenario = "heatwave"
    if source == "esp32_sim":
        st.sidebar.success("Simulated Hardware Status: ESP32 Connected (Demo Payload)")
        sim_label = st.sidebar.selectbox(
            "ESP32 Simulator Scenario",
            options=list(SIM_SCENARIO_MAP.keys()),
            index=2,
            key="esp32_sim_scenario",
        )
        sim_scenario = SIM_SCENARIO_MAP[sim_label]

    return SidebarState(
        lang=lang,
        location_name=location_name,
        lat=float(lat),
        lon=float(lon),
        source=source,
        manual_mode=manual_mode,
        manual_temp=float(manual_temp),
        manual_rh=float(manual_rh),
        sim_scenario=sim_scenario,
        demo_preset=None,
        detailed_mode=detailed_mode,
        helper_mode=helper_mode,
        high_contrast=high_contrast,
        dark_mode=dark_mode,
        load_demo_clicked=load_demo_clicked,
    )
