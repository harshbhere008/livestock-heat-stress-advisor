"""Sidebar controls for language, location, and manual weather."""

from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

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


@dataclass(frozen=True)
class SidebarState:
    """User selections from the sidebar."""

    lang: str
    location_name: str
    lat: float
    lon: float
    manual_mode: bool
    manual_temp: float
    manual_rh: float


def render_sidebar() -> SidebarState:
    """Render sidebar controls and return the current user selections."""
    st.sidebar.header("Settings")

    lang_codes = list(SUPPORTED_LANGUAGES.keys())
    lang = st.sidebar.selectbox(
        "Language / भाषा",
        options=lang_codes,
        index=lang_codes.index(DEFAULT_LANGUAGE),
        format_func=lambda code: SUPPORTED_LANGUAGES[code],
        key="language_select",
    )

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

    manual_mode = st.sidebar.checkbox(
        "Enter weather manually",
        value=False,
        key="manual_weather",
    )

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

    return SidebarState(
        lang=lang,
        location_name=location_name,
        lat=float(lat),
        lon=float(lon),
        manual_mode=manual_mode,
        manual_temp=float(manual_temp),
        manual_rh=float(manual_rh),
    )
