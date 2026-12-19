"""Unit and integration tests for the data layer."""

from __future__ import annotations

import pandas as pd
import pytest
import requests

from config.settings import APP_TIMEZONE, LOCATIONS, SAMPLE_HOURS
from data.demo_data import load_demo_observations
from data.sample_data import generate_sample_data
from data.sensor_interface import get_readings, get_readings_with_status, parse_csv_readings
from data.weather_api import WeatherAPIError, clear_weather_cache, get_weather


@pytest.fixture(autouse=True)
def _reset_cache(tmp_path, mocker) -> None:
    """Ensure each test starts with an empty weather cache and isolated disk cache."""
    clear_weather_cache()
    mocker.patch("data.weather_api.DISK_CACHE_PATH", tmp_path / "weather_cache.json")


def _mock_open_meteo_payload() -> dict:
    """Return a minimal valid Open-Meteo hourly JSON payload."""
    return {
        "hourly": {
            "time": [
                "2026-05-01T10:00",
                "2026-05-01T11:00",
                "2026-05-01T12:00",
            ],
            "temperature_2m": [34.0, 36.5, 38.0],
            "relative_humidity_2m": [48, 42, 38],
        }
    }


def test_get_weather_success(mocker) -> None:
    """Successful API response is parsed into a typed Asia/Kolkata DataFrame."""
    mock_resp = mocker.Mock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = _mock_open_meteo_payload()
    mock_get = mocker.patch("data.weather_api.requests.get", return_value=mock_resp)

    df = get_weather(21.1458, 79.0882)

    assert list(df.columns) == ["time", "temp", "rh"]
    assert len(df) == 3
    assert isinstance(df["time"].dtype, pd.DatetimeTZDtype)
    assert str(df["time"].dtype.tz) == APP_TIMEZONE
    assert df["temp"].dtype == "float64"
    assert df["rh"].dtype == "float64"
    assert mock_get.call_count == 1

    # Second call within TTL uses cache
    df_cached = get_weather(21.1458, 79.0882)
    assert len(df_cached) == 3
    assert mock_get.call_count == 1


def test_get_weather_timeout(mocker) -> None:
    """Timeout raises WeatherAPIError."""
    mocker.patch("data.weather_api.requests.get", side_effect=requests.Timeout("timed out"))
    with pytest.raises(WeatherAPIError, match="timed out"):
        get_weather(21.1458, 79.0882)


def test_get_weather_http_error(mocker) -> None:
    """HTTP error raises WeatherAPIError."""
    mock_resp = mocker.Mock()
    mock_resp.raise_for_status.side_effect = requests.HTTPError("500 Server Error")
    mocker.patch("data.weather_api.requests.get", return_value=mock_resp)
    with pytest.raises(WeatherAPIError, match="failed"):
        get_weather(21.1458, 79.0882)


def test_get_weather_malformed_json(mocker) -> None:
    """Invalid JSON raises WeatherAPIError."""
    mock_resp = mocker.Mock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.side_effect = ValueError("No JSON")
    mocker.patch("data.weather_api.requests.get", return_value=mock_resp)
    with pytest.raises(WeatherAPIError, match="invalid JSON"):
        get_weather(21.1458, 79.0882)


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"hourly": {}},
        {"hourly": {"time": [], "temperature_2m": [], "relative_humidity_2m": []}},
        {
            "hourly": {
                "time": ["2026-05-01T10:00"],
                "temperature_2m": [35.0],
                "relative_humidity_2m": [],
            }
        },
    ],
)
def test_get_weather_empty_or_malformed_payload(mocker, payload: dict) -> None:
    """Empty or malformed JSON structures raise WeatherAPIError."""
    mock_resp = mocker.Mock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = payload
    mocker.patch("data.weather_api.requests.get", return_value=mock_resp)
    with pytest.raises(WeatherAPIError):
        get_weather(21.1458, 79.0882)


def test_sample_data_shape() -> None:
    """Sample data generates 72 hourly rows with plausible summer values."""
    df = generate_sample_data()
    assert len(df) == SAMPLE_HOURS
    assert list(df.columns) == ["time", "temp", "rh"]
    assert df["temp"].between(20.0, 50.0).all()
    assert df["rh"].between(0.0, 100.0).all()


def test_sensor_interface_fallback_on_api_failure(mocker) -> None:
    """API failure falls back cleanly to sample data with a warning."""
    mocker.patch(
        "data.weather_api.requests.get",
        side_effect=requests.ConnectionError("offline"),
    )
    df, used_fallback, warning = get_readings_with_status("weather")
    assert used_fallback is True
    assert warning is not None
    assert len(df) == SAMPLE_HOURS
    assert list(df.columns) == ["time", "temp", "rh"]


def test_all_sources_return_identical_columns_and_dtypes(mocker) -> None:
    """weather, sample, and manual sources all return identical columns and dtypes."""
    mock_resp = mocker.Mock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = _mock_open_meteo_payload()
    mocker.patch("data.weather_api.requests.get", return_value=mock_resp)

    df_weather = get_readings("weather", lat=21.1458, lon=79.0882)
    df_sample = get_readings("sample")
    df_manual = get_readings("manual", manual_temp=35.0, manual_rh=50.0)

    assert (
        list(df_weather.columns)
        == list(df_sample.columns)
        == list(df_manual.columns)
        == [
            "time",
            "temp",
            "rh",
        ]
    )
    assert df_weather.dtypes.to_dict() == df_sample.dtypes.to_dict() == df_manual.dtypes.to_dict()


def test_sensor_stub_raises_not_implemented() -> None:
    """Future hardware sensor stub raises NotImplementedError."""
    with pytest.raises(NotImplementedError, match="DHT22/ESP32"):
        get_readings("sensor")


def test_unknown_source_raises_value_error() -> None:
    """Unknown data source raises ValueError."""
    with pytest.raises(ValueError, match="Unknown data source"):
        get_readings("invalid_source")


@pytest.mark.live
def test_live_open_meteo_nagpur() -> None:
    """Optional live smoke test hitting the real Open-Meteo API for Nagpur."""
    lat, lon = LOCATIONS["Nagpur"]
    try:
        df = get_weather(lat, lon)
    except WeatherAPIError as exc:
        pytest.skip(f"Live Open-Meteo API unavailable: {exc}")
    assert not df.empty
    assert list(df.columns) == ["time", "temp", "rh"]


def test_parse_csv_readings_and_demo_data(tmp_path) -> None:
    """CSV adapter parses valid sensor CSVs and load_demo_observations seeds 5 rows."""
    csv_file = tmp_path / "sensor.csv"
    csv_file.write_text("time,temp,rh\n2026-05-10 10:00,34.5,52.0\n", encoding="utf-8")
    df = parse_csv_readings(csv_file)
    assert list(df.columns) == ["time", "temp", "rh"]
    assert len(df) == 1

    demo_db = tmp_path / "demo.db"
    rows = load_demo_observations(db_path=demo_db)
    assert len(rows) == 5
    assert {r["risk"] for r in rows} == {"GREEN", "YELLOW", "ORANGE", "RED"}
