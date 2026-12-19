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
    """estrus_alert_window returns only future hours with THI < 72."""
    now = pd.Timestamp("2026-05-01 05:00", tz="Asia/Kolkata")
    df = pd.DataFrame(
        {
            "time": pd.date_range("2026-05-01 04:00", periods=5, freq="h", tz="Asia/Kolkata"),
            "temp": [19.0, 20.0, 22.0, 36.0, 40.0],
            "rh": [50.0, 50.0, 50.0, 50.0, 55.0],
        }
    )
    windows = estrus_alert_window(df, now=now)
    # 04:00 (past) and 05:00 (now, not > now) are excluded; 06:00 (22 C) is future & THI < 72
    assert len(windows) == 1
    assert windows[0]["thi"] < 72.0


def test_fertility_reflects_animal_red_risk() -> None:
    """Even if weather THI is Normal (0), RED animal risk never shows Low/0% drop."""
    res = fertility_risk(0, body_temp=38.5, resp_rate=30, status="Lactating", animal_risk="RED")
    assert res["risk_band"] in ("High", "Critical")
    assert float(res["conception_drop_pct"]) >= 30.0


def test_estrus_alert_window_empty_and_missing_cols() -> None:
    """Empty DataFrame returns [] and missing columns raise ValueError."""
    assert estrus_alert_window(pd.DataFrame()) == []
    with pytest.raises(ValueError, match="must contain columns"):
        estrus_alert_window(pd.DataFrame({"time": [1], "temp": [30.0]}))
