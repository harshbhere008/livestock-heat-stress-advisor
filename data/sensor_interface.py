"""Unified sensor/data-source interface with ESP32/DHT22 simulator and payload parser."""

from __future__ import annotations

import math

import pandas as pd

from config.settings import (
    APP_TIMEZONE,
    DEFAULT_LOCATION,
    LOCATIONS,
    MAX_HUMIDITY,
    MIN_HUMIDITY,
    RH_DEFAULT,
    TEMP_DEFAULT_C,
    TEMP_MAX_C,
    TEMP_MIN_C,
)
from data.sample_data import generate_sample_data
from data.weather_api import WeatherAPIError, get_weather, load_last_cached_weather

SIMULATOR_SCENARIOS: dict[str, tuple[float, float, float, float]] = {
    "normal": (26.0, 50.0, 30.0, 38.5),
    "mild": (31.0, 55.0, 44.0, 39.2),
    "heatwave": (38.0, 55.0, 64.0, 39.9),
    "extreme": (42.0, 62.0, 88.0, 41.1),
}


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


def parse_esp32_payload(payload: dict[str, object]) -> dict[str, object]:
    """Validate and normalize an incoming ESP32 + DHT22 JSON sensor payload."""
    required = {"device_id", "temp_c", "rh", "timestamp"}
    if not isinstance(payload, dict) or not required.issubset(payload.keys()):
        raise ValueError(f"ESP32 payload must include keys {sorted(required)}.")

    device_id = str(payload["device_id"]).strip()
    if not device_id:
        raise ValueError("ESP32 payload 'device_id' must be non-empty.")

    try:
        temp_c = float(payload["temp_c"])  # type: ignore[arg-type]
        rh = float(payload["rh"])  # type: ignore[arg-type]
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid numeric temp_c or rh in ESP32 payload: {exc}") from exc

    if not math.isfinite(temp_c) or not (TEMP_MIN_C <= temp_c <= TEMP_MAX_C):
        raise ValueError(f"Sensor temp_c out of range [{TEMP_MIN_C}, {TEMP_MAX_C}]: {temp_c!r}.")
    if not math.isfinite(rh) or not (MIN_HUMIDITY <= rh <= MAX_HUMIDITY):
        raise ValueError(f"Sensor rh out of range [{MIN_HUMIDITY}, {MAX_HUMIDITY}]: {rh!r}.")

    resp_raw = payload.get("resp_rate")
    resp_rate: float | None = None
    if resp_raw is not None:
        resp_rate = float(resp_raw)  # type: ignore[arg-type]
        if not math.isfinite(resp_rate) or resp_rate < 0:
            raise ValueError(f"Sensor resp_rate must be non-negative, got {resp_rate!r}.")

    bt_raw = payload.get("body_temp_c")
    body_temp_c: float | None = None
    if bt_raw is not None:
        body_temp_c = float(bt_raw)  # type: ignore[arg-type]
        if not math.isfinite(body_temp_c) or not (30.0 <= body_temp_c <= 46.0):
            raise ValueError(f"Sensor body_temp_c out of range [30.0, 46.0], got {body_temp_c!r}.")

    ts = pd.Timestamp(str(payload["timestamp"]))
    if ts.tzinfo is None:
        ts = ts.tz_localize(APP_TIMEZONE)
    else:
        ts = ts.tz_convert(APP_TIMEZONE)

    return {
        "device_id": device_id,
        "temp_c": round(temp_c, 2),
        "rh": round(rh, 2),
        "resp_rate": resp_rate,
        "body_temp_c": body_temp_c,
        "timestamp": ts.isoformat(timespec="seconds"),
    }


def simulate_dht22_esp32_readings(
    hours: int = 24,
    scenario: str = "heatwave",
) -> pd.DataFrame:
    """Generate a realistic hourly ESP32 + DHT22 sensor stream for demo/testing."""
    key = scenario.strip().lower()
    if key not in SIMULATOR_SCENARIOS:
        raise ValueError(
            f"Unknown simulator scenario {scenario!r}. "
            f"Expected one of {tuple(SIMULATOR_SCENARIOS)}."
        )
    if hours < 1:
        raise ValueError(f"hours must be >= 1, got {hours!r}.")

    base_temp, base_rh, base_resp, base_bt = SIMULATOR_SCENARIOS[key]
    now = pd.Timestamp.now(tz=APP_TIMEZONE).floor("h")
    timestamps = pd.date_range(start=now, periods=hours, freq="h", tz=APP_TIMEZONE).as_unit("ns")

    rows: list[dict[str, object]] = []
    for idx, ts in enumerate(timestamps):
        # Small diurnal variation around the scenario baseline
        wave = math.sin(2.0 * math.pi * (idx / 24.0))
        t_val = round(min(TEMP_MAX_C, max(TEMP_MIN_C, base_temp + 2.0 * wave)), 1)
        rh_val = round(min(MAX_HUMIDITY, max(MIN_HUMIDITY, base_rh - 4.0 * wave)), 1)
        parsed = parse_esp32_payload(
            {
                "device_id": "ESP32-DHT22-SIM-01",
                "temp_c": t_val,
                "rh": rh_val,
                "resp_rate": round(base_resp + 2.0 * wave, 1),
                "body_temp_c": round(base_bt + 0.1 * wave, 1),
                "timestamp": ts.isoformat(),
            }
        )
        rows.append(
            {
                "time": ts,
                "temp": float(parsed["temp_c"]),
                "rh": float(parsed["rh"]),
                "device_id": parsed["device_id"],
                "resp_rate": parsed["resp_rate"],
                "body_temp_c": parsed["body_temp_c"],
                "timestamp": parsed["timestamp"],
                "source": "ESP32-SIM",
            }
        )

    df = pd.DataFrame(rows)
    df["temp"] = df["temp"].astype("float64")
    df["rh"] = df["rh"].astype("float64")
    return df


def _read_dht22_esp32_stub() -> pd.DataFrame:
    """
    Placeholder for future physical DHT22 + ESP32 hardware integration.

    To connect real hardware without changing core/ or ui/:
    1. Read JSON payloads matching parse_esp32_payload() over serial/HTTP/MQTT.
    2. Return a DataFrame with columns ['time', 'temp', 'rh'].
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
    sim_scenario: str = "heatwave",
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
            cached = load_last_cached_weather()
            if cached is not None:
                cached_df, saved_at = cached
                return cached_df, True, f"Offline — using cached data from {saved_at}"
            fallback_df = generate_sample_data()
            return fallback_df, True, str(exc)

    if source == "sample":
        return generate_sample_data(), False, None

    if source == "manual":
        return _build_manual_dataframe(manual_temp, manual_rh), False, None

    if source == "esp32_sim":
        sim_df = simulate_dht22_esp32_readings(hours=24, scenario=sim_scenario)
        return sim_df[["time", "temp", "rh"]].copy(), False, None

    if source == "sensor":
        return _read_dht22_esp32_stub(), False, None

    raise ValueError(
        f"Unknown data source: {source!r}. "
        "Expected 'weather', 'sample', 'manual', 'esp32_sim', or 'sensor'."
    )


def parse_csv_readings(csv_file: object) -> pd.DataFrame:
    """Adapter for uploaded CSV sensor/weather files with columns ['time', 'temp', 'rh']."""
    df = pd.read_csv(csv_file)  # type: ignore[arg-type]
    required = {"time", "temp", "rh"}
    if not required.issubset(df.columns):
        raise ValueError(f"Uploaded CSV must contain columns {sorted(required)}.")
    times = pd.to_datetime(df["time"], errors="raise")
    if times.dt.tz is None:
        times = times.dt.tz_localize(APP_TIMEZONE)
    else:
        times = times.dt.tz_convert(APP_TIMEZONE)
    out = pd.DataFrame(
        {
            "time": times.dt.as_unit("ns"),
            "temp": df["temp"].astype("float64"),
            "rh": df["rh"].astype("float64"),
        }
    )
    if out.empty or out.isna().any().any():
        raise ValueError("Uploaded CSV contains empty or invalid rows.")
    return out


def get_readings(
    source: str = "weather",
    *,
    lat: float | None = None,
    lon: float | None = None,
    manual_temp: float = TEMP_DEFAULT_C,
    manual_rh: float = RH_DEFAULT,
    sim_scenario: str = "heatwave",
) -> pd.DataFrame:
    """Return environmental readings DataFrame with columns ['time', 'temp', 'rh']."""
    df, _, _ = get_readings_with_status(
        source=source,
        lat=lat,
        lon=lon,
        manual_temp=manual_temp,
        manual_rh=manual_rh,
        sim_scenario=sim_scenario,
    )
    return df
