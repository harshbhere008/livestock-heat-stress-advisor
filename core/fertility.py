"""Fertility risk assessment and low-stress estrus/AI window detection."""

from __future__ import annotations

import math

import pandas as pd

from config.settings import (
    ANIMAL_STATUSES,
    CONCEPTION_DROP_CRITICAL_PCT,
    CONCEPTION_DROP_EXTREME_PCT,
    CONCEPTION_DROP_HIGH_PCT,
    CONCEPTION_DROP_LOW_PCT,
    CONCEPTION_DROP_MOD_PCT,
    ESTRUS_LOOKAHEAD_HOURS,
    ESTRUS_OPTIMAL_THI_MAX,
    FERTILITY_CRITICAL_THI_LEVEL,
    FERTILITY_HIGH_BODY_TEMP,
    FERTILITY_MILD_THI_LEVEL,
    FERTILITY_MOD_BODY_TEMP,
    FERTILITY_MOD_RESP_RATE,
    FERTILITY_MOD_THI_LEVEL,
    OVERRIDE_BODY_TEMP_THRESHOLD,
    STATUS_FERTILITY_EXTRA_DROP,
    THI_LEVEL_LABELS,
)
from core.thi import calc_thi


def fertility_risk(
    thi_level: int,
    body_temp: float,
    resp_rate: float,
    status: str = "Dry",
) -> dict[str, object]:
    """Assess heat-stress fertility/abortion risk, conception drop %, and breeding action."""
    if thi_level not in THI_LEVEL_LABELS:
        raise ValueError(f"THI level must be in {tuple(THI_LEVEL_LABELS)}, got {thi_level!r}.")
    if not math.isfinite(body_temp) or body_temp <= 0:
        raise ValueError(f"Body temperature must be a positive finite number, got {body_temp!r}.")
    if not math.isfinite(resp_rate) or resp_rate < 0:
        raise ValueError(
            f"Respiration rate must be a non-negative finite number, got {resp_rate!r}."
        )
    if status not in ANIMAL_STATUSES:
        raise ValueError(f"Invalid status {status!r}. Expected one of {ANIMAL_STATUSES}.")

    extra_drop = (
        STATUS_FERTILITY_EXTRA_DROP[status] if thi_level >= FERTILITY_MOD_THI_LEVEL else 0.0
    )
    pregnant_note = (
        " High early-embryonic/abortion stress risk for pregnant animal — prioritize cooling."
        if status == "Pregnant" and thi_level >= FERTILITY_MOD_THI_LEVEL
        else ""
    )

    if thi_level >= FERTILITY_CRITICAL_THI_LEVEL:
        base_drop = (
            CONCEPTION_DROP_EXTREME_PCT
            if body_temp > OVERRIDE_BODY_TEMP_THRESHOLD
            else CONCEPTION_DROP_CRITICAL_PCT
        )
        return {
            "risk_band": "Critical",
            "label": "Critical Conception Loss",
            "conception_drop_pct": min(100.0, base_drop + extra_drop),
            "action": (
                "Defer artificial insemination (AI) until THI drops below 72. "
                "Provide immediate cooling, cool water, and antioxidant/electrolyte support."
                + pregnant_note
            ),
        }

    if thi_level >= FERTILITY_MOD_THI_LEVEL and body_temp > FERTILITY_HIGH_BODY_TEMP:
        return {
            "risk_band": "High",
            "label": "High Fertility Risk",
            "conception_drop_pct": min(100.0, CONCEPTION_DROP_HIGH_PCT + extra_drop),
            "action": (
                "Avoid daytime AI; shift breeding to cooler night/early-morning hours "
                "and supplement antioxidants (Vitamin E / Selenium)." + pregnant_note
            ),
        }

    if thi_level >= FERTILITY_MOD_THI_LEVEL or (
        thi_level >= FERTILITY_MILD_THI_LEVEL
        and (body_temp > FERTILITY_MOD_BODY_TEMP or resp_rate > FERTILITY_MOD_RESP_RATE)
    ):
        return {
            "risk_band": "Moderate",
            "label": "Moderate Fertility Risk",
            "conception_drop_pct": min(100.0, CONCEPTION_DROP_MOD_PCT + extra_drop),
            "action": (
                "Schedule AI during cooler early-morning or evening hours and monitor estrus signs."
                + pregnant_note
            ),
        }

    return {
        "risk_band": "Low",
        "label": "Low Fertility Risk",
        "conception_drop_pct": CONCEPTION_DROP_LOW_PCT,
        "action": "Normal breeding and AI schedule is safe under current thermal load.",
    }


def estrus_alert_window(forecast_df: pd.DataFrame) -> list[dict[str, object]]:
    """Scan up to 72h of forecast data and return low-stress (THI < 72) AI windows."""
    if forecast_df.empty:
        return []

    required = {"time", "temp", "rh"}
    if not required.issubset(forecast_df.columns):
        raise ValueError(f"forecast_df must contain columns {sorted(required)}.")

    df = forecast_df.sort_values("time").head(ESTRUS_LOOKAHEAD_HOURS)
    windows: list[dict[str, object]] = []
    for row in df.itertuples(index=False):
        thi = calc_thi(float(row.temp), float(row.rh))
        if thi < ESTRUS_OPTIMAL_THI_MAX:
            windows.append(
                {
                    "time": row.time,
                    "thi": round(thi, 2),
                    "temp": float(row.temp),
                    "rh": float(row.rh),
                }
            )
    return windows
