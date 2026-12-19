"""Combined heat stress risk scoring and override rules."""

from __future__ import annotations

import math

from config.settings import (
    OVERRIDE_BODY_TEMP_THRESHOLD,
    OVERRIDE_RESP_THRESHOLD,
    OVERRIDE_THI_LEVEL,
    RISK_GREEN,
    RISK_RED,
    RISK_RED_MIN_SCORE,
    RISK_YELLOW,
    RISK_YELLOW_MIN_SCORE,
    THI_LEVEL_LABELS,
)


def final_risk(
    thi_lvl: int,
    points: int,
    resp: float,
    body_temp: float,
) -> tuple[str, int]:
    """Compute final (risk_level, total_score) from THI level, physiology points, and overrides."""
    if thi_lvl not in THI_LEVEL_LABELS:
        raise ValueError(f"THI level must be in {tuple(THI_LEVEL_LABELS)}, got {thi_lvl!r}.")
    if points < 0:
        raise ValueError(f"Physiology points must be non-negative, got {points!r}.")
    if not math.isfinite(resp) or resp < 0:
        raise ValueError(f"Respiration rate must be a non-negative finite number, got {resp!r}.")
    if not math.isfinite(body_temp) or body_temp <= 0:
        raise ValueError(f"Body temperature must be a positive finite number, got {body_temp!r}.")

    score = thi_lvl + points

    is_override = (
        resp > OVERRIDE_RESP_THRESHOLD
        or body_temp > OVERRIDE_BODY_TEMP_THRESHOLD
        or thi_lvl == OVERRIDE_THI_LEVEL
    )
    if is_override or score >= RISK_RED_MIN_SCORE:
        return RISK_RED, score
    if score >= RISK_YELLOW_MIN_SCORE:
        return RISK_YELLOW, score
    return RISK_GREEN, score
