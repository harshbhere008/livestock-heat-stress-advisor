"""Open-Meteo weather API client with timeout, error handling, and caching."""

from __future__ import annotations

import json
import time
from typing import Any

import pandas as pd
import requests

from config.settings import (
    APP_TIMEZONE,
    PROJECT_ROOT,
    WEATHER_API_URL,
    WEATHER_CACHE_TTL_SECONDS,
    WEATHER_FORECAST_DAYS,
    WEATHER_HOURLY_PARAMS,
    WEATHER_PAST_DAYS,
    WEATHER_TIMEOUT_SECONDS,
)

DISK_CACHE_PATH = PROJECT_ROOT / ".weather_cache.json"


class WeatherAPIError(RuntimeError):
    """Raised when weather data cannot be fetched or parsed."""


_WEATHER_CACHE: dict[tuple[float, float], tuple[float, pd.DataFrame]] = {}


def clear_weather_cache() -> None:
    """Clear the in-memory weather response cache."""
    _WEATHER_CACHE.clear()


def _parse_weather_payload(payload: Any) -> pd.DataFrame:
    """Validate and convert an Open-Meteo JSON payload into a typed DataFrame."""
    if not isinstance(payload, dict) or "hourly" not in payload:
        raise WeatherAPIError("Malformed weather API response: missing 'hourly' key.")

    hourly = payload["hourly"]
    if not isinstance(hourly, dict):
        raise WeatherAPIError("Malformed weather API response: 'hourly' must be an object.")

    times = hourly.get("time")
    temps = hourly.get("temperature_2m")
    rhs = hourly.get("relative_humidity_2m")

    if not times or not temps or not rhs:
        raise WeatherAPIError("Weather API returned empty hourly data.")

    if not (len(times) == len(temps) == len(rhs)):
        raise WeatherAPIError("Malformed weather API response: mismatched hourly array lengths.")

    try:
        parsed_times = pd.to_datetime(times, errors="raise")
        if parsed_times.tz is None:
            parsed_times = parsed_times.tz_localize(APP_TIMEZONE)
        else:
            parsed_times = parsed_times.tz_convert(APP_TIMEZONE)
        parsed_times = parsed_times.as_unit("ns")

        df = pd.DataFrame(
            {
                "time": parsed_times,
                "temp": pd.Series(temps, dtype="float64"),
                "rh": pd.Series(rhs, dtype="float64"),
            }
        )
    except Exception as exc:
        raise WeatherAPIError(f"Failed to parse weather API values: {exc}") from exc

    if df.empty or df[["time", "temp", "rh"]].isna().any().any():
        raise WeatherAPIError("Weather API response contains missing or invalid values.")

    return df


def get_weather(lat: float, lon: float) -> pd.DataFrame:
    """Fetch hourly temperature and humidity from Open-Meteo with a 30-minute cache."""
    cache_key = (round(float(lat), 4), round(float(lon), 4))
    now = time.monotonic()

    cached = _WEATHER_CACHE.get(cache_key)
    if cached is not None:
        cached_at, cached_df = cached
        if now - cached_at < WEATHER_CACHE_TTL_SECONDS:
            return cached_df.copy()

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": WEATHER_HOURLY_PARAMS,
        "past_days": WEATHER_PAST_DAYS,
        "forecast_days": WEATHER_FORECAST_DAYS,
        "timezone": APP_TIMEZONE,
    }

    try:
        response = requests.get(
            WEATHER_API_URL,
            params=params,
            timeout=WEATHER_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.Timeout as exc:
        raise WeatherAPIError("Weather API request timed out.") from exc
    except requests.RequestException as exc:
        raise WeatherAPIError(f"Weather API request failed: {exc}") from exc

    try:
        payload = response.json()
    except ValueError as exc:
        raise WeatherAPIError("Weather API returned invalid JSON.") from exc

    df = _parse_weather_payload(payload)
    _WEATHER_CACHE[cache_key] = (now, df)
    try:
        saved_at = pd.Timestamp.now(tz=APP_TIMEZONE).strftime("%Y-%m-%d %H:%M")
        DISK_CACHE_PATH.write_text(
            json.dumps({"saved_at": saved_at, "payload": payload}),
            encoding="utf-8",
        )
    except OSError:
        pass
    return df.copy()


def load_last_cached_weather() -> tuple[pd.DataFrame, str] | None:
    """Return (df, saved_at) from disk cache if available, else None."""
    if not DISK_CACHE_PATH.exists():
        return None
    try:
        raw = json.loads(DISK_CACHE_PATH.read_text(encoding="utf-8"))
        df = _parse_weather_payload(raw["payload"])
        return df, str(raw.get("saved_at", "earlier"))
    except Exception:
        return None
