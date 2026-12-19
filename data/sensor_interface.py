"""Unified sensor/data-source interface with future DHT22/ESP32 stub."""

from __future__ import annotations

import pandas as pd

from config.settings import (
    APP_TIMEZONE,
    DEFAULT_LOCATION,
    LOCATIONS,
    RH_DEFAULT,
    TEMP_DEFAULT_C,
)
from data.sample_data import generate_sample_data
from data.weather_api import WeatherAPIError, get_weather


def _build_manual_dataframe(temp_c: float, rh: float) -> pd.DataFrame:
    """Build a single-row DataFrame matching the standard sensor schema."""
    now = pd.Timestamp.now(tz=APP_TIMEZONE).floor("h")
    timestamps = pd.DatetimeIndex([now]).as_unit("ns")
    return pd.DataFrame(
        {
            "time": timestamps,
            "temp": pd.Series([float(temp_c)], dtype="float64"),
            "rh": pd.Series([float(rh)], dtype="float64"),
        }
    )


def _read_dht22_esp32_stub() -> pd.DataFrame:
    """
    Placeholder for future DHT22 + ESP32 hardware integration.

    To connect real hardware without changing core/ or ui/:
    1. Read temperature (C) and relative humidity (%) from an ESP32 over
       serial (pyserial), local HTTP/REST endpoint, or MQTT broker.
    2. Return a DataFrame with columns ['time', 'temp', 'rh'] where:
       - 'time' is datetime64[ns, Asia/Kolkata]
       - 'temp' is float64 (Celsius)
       - 'rh' is float64 (0-100 %)
    """
    raise NotImplementedError(
        "Hardware sensor source ('sensor') is not connected yet. "
        "Implement _read_dht22_esp32_stub() in data/sensor_interface.py to read from DHT22/ESP32."
    )


def get_readings_with_status(
    source: str = "weather",
    *,
    lat: float | None = None,
    lon: float | None = None,
    manual_temp: float = TEMP_DEFAULT_C,
    manual_rh: float = RH_DEFAULT,
) -> tuple[pd.DataFrame, bool, str | None]:
    """
    Fetch environmental readings from the selected source.

    Returns (dataframe, used_fallback, warning_message).
    """
    if source == "weather":
        default_lat, default_lon = LOCATIONS[DEFAULT_LOCATION]
        target_lat = default_lat if lat is None else lat
        target_lon = default_lon if lon is None else lon
        try:
            df = get_weather(target_lat, target_lon)
            return df, False, None
        except WeatherAPIError as exc:
            fallback_df = generate_sample_data()
            return fallback_df, True, str(exc)

    if source == "sample":
        return generate_sample_data(), False, None

    if source == "manual":
        return _build_manual_dataframe(manual_temp, manual_rh), False, None

    if source == "sensor":
        return _read_dht22_esp32_stub(), False, None

    raise ValueError(
        f"Unknown data source: {source!r}. Expected 'weather', 'sample', 'manual', or 'sensor'."
    )


def get_readings(
    source: str = "weather",
    *,
    lat: float | None = None,
    lon: float | None = None,
    manual_temp: float = TEMP_DEFAULT_C,
    manual_rh: float = RH_DEFAULT,
) -> pd.DataFrame:
    """Return environmental readings DataFrame with columns ['time', 'temp', 'rh']."""
    df, _, _ = get_readings_with_status(
        source=source,
        lat=lat,
        lon=lon,
        manual_temp=manual_temp,
        manual_rh=manual_rh,
    )
    return df
