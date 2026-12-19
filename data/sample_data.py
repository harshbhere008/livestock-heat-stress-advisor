"""Offline fallback weather data generator."""

from __future__ import annotations

import math

import pandas as pd

from config.settings import APP_TIMEZONE, SAMPLE_HOURS, WEATHER_PAST_DAYS


def generate_sample_data(hours: int = SAMPLE_HOURS) -> pd.DataFrame:
    """Generate plausible hot-summer hourly weather data for offline fallback."""
    now = pd.Timestamp.now(tz=APP_TIMEZONE).floor("h")
    start = now - pd.Timedelta(days=WEATHER_PAST_DAYS)
    timestamps = pd.date_range(start=start, periods=hours, freq="h", tz=APP_TIMEZONE).as_unit("ns")

    temps: list[float] = []
    rhs: list[float] = []
    for ts in timestamps:
        # Diurnal cycle: coolest around 05:00 (~28 C, 62% RH), hottest around 14:00 (~41 C, 30% RH)
        phase = 2.0 * math.pi * ((ts.hour - 5) / 24.0)
        temp_c = 34.5 - 6.5 * math.cos(phase)
        rh_pct = 46.0 + 16.0 * math.cos(phase)
        temps.append(round(temp_c, 1))
        rhs.append(round(rh_pct, 1))

    return pd.DataFrame(
        {
            "time": timestamps,
            "temp": pd.Series(temps, dtype="float64"),
            "rh": pd.Series(rhs, dtype="float64"),
        }
    )
