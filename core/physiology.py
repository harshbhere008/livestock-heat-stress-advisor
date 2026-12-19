"""Physiological indicator scoring and warning sign extraction."""

from __future__ import annotations

import math

from config.settings import (
    BODY_TEMP_THRESHOLDS,
    FEED_DROP_THRESHOLDS,
    MAX_PERCENT,
    MILK_DROP_THRESHOLDS,
    MIN_PERCENT,
    RESP_THRESHOLDS,
)


def _score_from_thresholds(value: float, thresholds: tuple[tuple[float, int], ...]) -> int:
    """Return points for the highest threshold strictly exceeded by value."""
    for threshold, points in thresholds:
        if value > threshold:
            return points
    return 0


def _validate_non_negative(value: float, name: str) -> None:
    """Raise ValueError if value is not finite or is negative."""
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a non-negative finite number, got {value!r}.")


def _validate_percent(value: float, name: str) -> None:
    """Raise ValueError if value is not finite or outside [0, 100]."""
    if not math.isfinite(value) or value < MIN_PERCENT or value > MAX_PERCENT:
        raise ValueError(f"{name} must be between {MIN_PERCENT} and {MAX_PERCENT}, got {value!r}.")


def physio_points(
    resp: float,
    body_temp: float,
    feed_drop: float,
    milk_drop: float,
) -> tuple[int, list[str]]:
    """Compute total physiological stress points and warning sign descriptions."""
    _validate_non_negative(resp, "Respiration rate")
    if not math.isfinite(body_temp) or body_temp <= 0:
        raise ValueError(f"Body temperature must be a positive finite number, got {body_temp!r}.")
    _validate_percent(feed_drop, "Feed intake drop")
    _validate_percent(milk_drop, "Milk yield drop")

    indicators: tuple[tuple[float, tuple[tuple[float, int], ...], str], ...] = (
        (resp, RESP_THRESHOLDS, f"Elevated respiration rate ({resp:g} breaths/min)"),
        (body_temp, BODY_TEMP_THRESHOLDS, f"Elevated body temperature ({body_temp:.1f} °C)"),
        (feed_drop, FEED_DROP_THRESHOLDS, f"Feed intake drop ({feed_drop:g}%)"),
        (milk_drop, MILK_DROP_THRESHOLDS, f"Milk yield drop ({milk_drop:g}%)"),
    )

    total_points = 0
    notes: list[str] = []
    for value, thresholds, note in indicators:
        pts = _score_from_thresholds(value, thresholds)
        total_points += pts
        if pts > 0:
            notes.append(note)

    return total_points, notes
