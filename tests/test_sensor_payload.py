"""Unit tests for ESP32/DHT22 payload parsing and sensor simulator."""

from __future__ import annotations

import pytest

from data.sensor_interface import (
    get_readings,
    parse_esp32_payload,
    simulate_dht22_esp32_readings,
)


def test_parse_esp32_payload_valid() -> None:
    """Valid ESP32/DHT22 payload is parsed and normalized."""
    parsed = parse_esp32_payload(
        {
            "device_id": "ESP32-SHED-01",
            "temp_c": 37.5,
            "rh": 55.0,
            "resp_rate": 62.0,
            "body_temp_c": 39.8,
            "timestamp": "2026-05-10T14:00:00",
        }
    )
    assert parsed["device_id"] == "ESP32-SHED-01"
    assert parsed["temp_c"] == 37.5
    assert parsed["rh"] == 55.0
    assert parsed["resp_rate"] == 62.0
    assert parsed["body_temp_c"] == 39.8


@pytest.mark.parametrize(
    "bad_payload",
    [
        {"device_id": "ESP32-1", "temp_c": 35.0},  # missing rh, timestamp
        {"device_id": "   ", "temp_c": 35.0, "rh": 50.0, "timestamp": "2026-05-10T14:00:00"},
        {"device_id": "ESP32-1", "temp_c": 99.0, "rh": 50.0, "timestamp": "2026-05-10T14:00:00"},
        {"device_id": "ESP32-1", "temp_c": 35.0, "rh": 120.0, "timestamp": "2026-05-10T14:00:00"},
        {
            "device_id": "ESP32-1",
            "temp_c": 35.0,
            "rh": 50.0,
            "resp_rate": -5.0,
            "timestamp": "2026-05-10T14:00:00",
        },
        {
            "device_id": "ESP32-1",
            "temp_c": 35.0,
            "rh": 50.0,
            "body_temp_c": 50.0,
            "timestamp": "2026-05-10T14:00:00",
        },
    ],
)
def test_parse_esp32_payload_invalid(bad_payload: dict) -> None:
    """Invalid ESP32 payloads raise ValueError."""
    with pytest.raises(ValueError):
        parse_esp32_payload(bad_payload)


@pytest.mark.parametrize("scenario", ["normal", "mild", "heatwave", "extreme"])
def test_simulate_dht22_esp32_readings_scenarios(scenario: str) -> None:
    """Simulator produces expected columns and source tag for every scenario."""
    df = simulate_dht22_esp32_readings(hours=12, scenario=scenario)
    assert len(df) == 12
    assert (df["source"] == "ESP32-SIM").all()
    assert {"time", "temp", "rh", "device_id", "resp_rate", "body_temp_c"}.issubset(df.columns)


def test_get_readings_esp32_sim_matches_standard_schema() -> None:
    """get_readings('esp32_sim') returns identical columns/dtypes as weather/sample."""
    df_sim = get_readings("esp32_sim", sim_scenario="heatwave")
    df_sample = get_readings("sample")
    assert list(df_sim.columns) == ["time", "temp", "rh"]
    assert df_sim.dtypes.to_dict() == df_sample.dtypes.to_dict()
