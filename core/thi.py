"""Temperature-Humidity Index (THI) calculation and classification."""

from __future__ import annotations

import math

from config.settings import (
    MAX_HUMIDITY,
    MIN_HUMIDITY,
    THI_DRY_OFFSET,
    THI_FAHRENHEIT_OFFSET,
    THI_FAHRENHEIT_SCALE,
    THI_HUMIDITY_BASE,
    THI_HUMIDITY_FACTOR,
    THI_LEVEL_LABELS,
    THI_MILD_MAX,
    THI_MODERATE_MAX,
    THI_NORMAL_MAX,
    THI_SEVERE_MAX,
)


def calc_thi(temp_c: float, rh: float) -> float:
    """Calculate Temperature-Humidity Index (THI) from Celsius temperature and % RH."""
    if not math.isfinite(temp_c):
        raise ValueError(f"Temperature must be a finite number, got {temp_c!r}.")
    if not math.isfinite(rh) or rh < MIN_HUMIDITY or rh > MAX_HUMIDITY:
        raise ValueError(
            f"Relative humidity must be between {MIN_HUMIDITY} and {MAX_HUMIDITY}, got {rh!r}."
        )

    temp_f = THI_FAHRENHEIT_SCALE * temp_c + THI_FAHRENHEIT_OFFSET
    dry_term = THI_FAHRENHEIT_SCALE * temp_c - THI_DRY_OFFSET
    humidity_factor = THI_HUMIDITY_BASE - THI_HUMIDITY_FACTOR * rh
    return temp_f - humidity_factor * dry_term


def thi_level(thi: float) -> tuple[int, str]:
    """Return the (level_index, level_label) for a given THI value."""
    if not math.isfinite(thi):
        raise ValueError(f"THI must be a finite number, got {thi!r}.")

    if thi < THI_NORMAL_MAX:
        level = 0
    elif thi < THI_MILD_MAX:
        level = 1
    elif thi < THI_MODERATE_MAX:
        level = 2
    elif thi < THI_SEVERE_MAX:
        level = 3
    else:
        level = 4

    return level, THI_LEVEL_LABELS[level]
