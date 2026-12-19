"""Unit tests for core.fertility."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from core.fertility import estrus_alert_window, fertility_risk


@pytest.mark.parametrize(
    ("thi_lvl", "body_temp", "resp_rate", "expected_band", "expected_drop"),
    [
        (0, 38.5, 30, "Low", 0.0),
        (1, 39.0, 45, "Low", 0.0),
        (1, 39.4, 45, "Moderate", 15.0),
        (1, 39.0, 61, "Moderate", 15.0),
        (2, 39.5, 50, "Moderate", 15.0),
        (2, 39.8, 50, "High", 30.0),
        (3, 39.5, 50, "Critical", 45.0),
        (3, 40.6, 85, "Critical", 55.0),
        (4, 41.0, 90, "Critical", 55.0),
    ],
)
def test_fertility_risk_bands(
    thi_lvl: int,
    body_temp: float,
    resp_rate: float,
    expected_band: str,
    expected_drop: float,
) -> None:
    """Verify all fertility risk bands and conception drop percentages."""
    res = fertility_risk(thi_lvl, body_temp, resp_rate)
    assert res["risk_band"] == expected_band
    assert res["conception_drop_pct"] == expected_drop
    assert isinstance(res["action"], str) and len(res["action"]) > 10


@pytest.mark.parametrize(
    ("thi_lvl", "body_temp", "resp_rate"),
    [
        (-1, 38.5, 30),
        (5, 38.5, 30),
        (0, 0.0, 30),
        (0, math.nan, 30),
        (0, 38.5, -1.0),
    ],
)
def test_fertility_risk_invalid_inputs(thi_lvl: int, body_temp: float, resp_rate: float) -> None:
    """Invalid fertility inputs raise ValueError."""
    with pytest.raises(ValueError):
        fertility_risk(thi_lvl, body_temp, resp_rate)


def test_estrus_alert_window_filters_cool_hours() -> None:
    """estrus_alert_window returns only hours with THI < 72."""
    df = pd.DataFrame(
        {
            "time": pd.date_range("2026-05-01 04:00", periods=4, freq="h"),
            "temp": [20.0, 22.0, 36.0, 40.0],
            "rh": [50.0, 50.0, 50.0, 55.0],
        }
    )
    windows = estrus_alert_window(df)
    assert len(windows) == 2
    assert all(w["thi"] < 72.0 for w in windows)


def test_estrus_alert_window_empty_and_missing_cols() -> None:
    """Empty DataFrame returns [] and missing columns raise ValueError."""
    assert estrus_alert_window(pd.DataFrame()) == []
    with pytest.raises(ValueError, match="must contain columns"):
        estrus_alert_window(pd.DataFrame({"time": [1], "temp": [30.0]}))
