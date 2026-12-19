"""Unified 4-level heat stress risk scoring, factor breakdown, and override rules."""

from __future__ import annotations

import math

from config.settings import (
    BEHAVIORAL_SIGN_POINT,
    OVERRIDE_BODY_TEMP_THRESHOLD,
    OVERRIDE_RESP_THRESHOLD,
    OVERRIDE_THI_LEVEL,
    RISK_GREEN,
    RISK_ORANGE,
    RISK_ORANGE_MIN_SCORE,
    RISK_RED,
    RISK_RED_MIN_SCORE,
    RISK_YELLOW,
    RISK_YELLOW_MIN_SCORE,
    SHELTER_POINTS,
    SIGN_LABELS,
    THI_LEVEL_LABELS,
    WATER_ACCESS_POINTS,
)
from core.physiology import physio_points


def env_management_points(
    water_access: str = "adequate",
    shelter: str = "shaded and ventilated",
    signs: list[str] | tuple[str, ...] | None = None,
) -> tuple[int, list[str]]:
    """Score water access, shelter quality, and observed behavioral signs."""
    if water_access not in WATER_ACCESS_POINTS:
        raise ValueError(
            f"Invalid water_access {water_access!r}. Expected one of {tuple(WATER_ACCESS_POINTS)}."
        )
    if shelter not in SHELTER_POINTS:
        raise ValueError(f"Invalid shelter {shelter!r}. Expected one of {tuple(SHELTER_POINTS)}.")

    points = 0
    notes: list[str] = []

    water_pts = WATER_ACCESS_POINTS[water_access]
    if water_pts > 0:
        points += water_pts
        notes.append(f"Water access: {water_access} (+{water_pts})")

    shelter_pts = SHELTER_POINTS[shelter]
    if shelter_pts > 0:
        points += shelter_pts
        notes.append(f"Shelter: {shelter} (+{shelter_pts})")

    if signs:
        for sign in signs:
            if sign not in SIGN_LABELS:
                raise ValueError(
                    f"Invalid behavioral sign {sign!r}. Expected one of {tuple(SIGN_LABELS)}."
                )
            points += BEHAVIORAL_SIGN_POINT
            notes.append(f"Observed sign: {sign} (+{BEHAVIORAL_SIGN_POINT})")

    return points, notes


def final_risk(
    thi_lvl: int,
    points: int,
    resp: float,
    body_temp: float,
    extra_points: int = 0,
) -> tuple[str, int]:
    """Compute 4-level (risk_level, total_score) from THI, physiology, management, and overrides."""
    if thi_lvl not in THI_LEVEL_LABELS:
        raise ValueError(f"THI level must be in {tuple(THI_LEVEL_LABELS)}, got {thi_lvl!r}.")
    if points < 0:
        raise ValueError(f"Physiology points must be non-negative, got {points!r}.")
    if extra_points < 0:
        raise ValueError(f"Extra management points must be non-negative, got {extra_points!r}.")
    if not math.isfinite(resp) or resp < 0:
        raise ValueError(f"Respiration rate must be a non-negative finite number, got {resp!r}.")
    if not math.isfinite(body_temp) or body_temp <= 0:
        raise ValueError(f"Body temperature must be a positive finite number, got {body_temp!r}.")

    score = thi_lvl + points + extra_points

    is_override = (
        resp > OVERRIDE_RESP_THRESHOLD
        or body_temp > OVERRIDE_BODY_TEMP_THRESHOLD
        or thi_lvl == OVERRIDE_THI_LEVEL
    )
    if is_override or score >= RISK_RED_MIN_SCORE:
        return RISK_RED, score
    if score >= RISK_ORANGE_MIN_SCORE:
        return RISK_ORANGE, score
    if score >= RISK_YELLOW_MIN_SCORE:
        return RISK_YELLOW, score
    return RISK_GREEN, score


def assess_heat_stress(
    *,
    thi_lvl: int,
    resp: float = 30.0,
    body_temp: float = 38.5,
    feed_drop: float = 0.0,
    milk_drop: float = 0.0,
    water_access: str = "adequate",
    shelter: str = "shaded and ventilated",
    signs: list[str] | tuple[str, ...] | None = None,
) -> dict[str, object]:
    """
    Single unified risk function used across Live Advisory, Fertility, Marketplace, and Playbook.

    Combines THI level, physiological indicators, water access, shelter, and observed signs
    into a 4-level verdict (GREEN / YELLOW / ORANGE / RED) with a transparent factor breakdown.
    """
    if thi_lvl not in THI_LEVEL_LABELS:
        raise ValueError(f"THI level must be in {tuple(THI_LEVEL_LABELS)}, got {thi_lvl!r}.")

    phys_pts, phys_notes = physio_points(resp, body_temp, feed_drop, milk_drop)
    mgmt_pts, mgmt_notes = env_management_points(water_access, shelter, signs)
    risk, score = final_risk(
        thi_lvl=thi_lvl,
        points=phys_pts,
        resp=resp,
        body_temp=body_temp,
        extra_points=mgmt_pts,
    )

    breakdown: list[dict[str, object]] = [
        {
            "factor": f"Weather THI Level ({THI_LEVEL_LABELS[thi_lvl]})",
            "points": thi_lvl,
        }
    ]
    for note in phys_notes:
        breakdown.append({"factor": note, "points": "included in physiology"})
    if phys_pts > 0:
        breakdown.append({"factor": "Physiological indicators subtotal", "points": phys_pts})
    for note in mgmt_notes:
        breakdown.append({"factor": note, "points": "included in care/signs"})
    if mgmt_pts > 0:
        breakdown.append({"factor": "Water, shelter & signs subtotal", "points": mgmt_pts})

    override_reasons: list[str] = []
    if resp > OVERRIDE_RESP_THRESHOLD:
        override_reasons.append(f"Respiration > {OVERRIDE_RESP_THRESHOLD:g} breaths/min")
    if body_temp > OVERRIDE_BODY_TEMP_THRESHOLD:
        override_reasons.append(f"Body temperature > {OVERRIDE_BODY_TEMP_THRESHOLD:.1f} °C")
    if thi_lvl == OVERRIDE_THI_LEVEL:
        override_reasons.append("Emergency THI level (4)")

    return {
        "risk": risk,
        "score": score,
        "phys_points": phys_pts,
        "mgmt_points": mgmt_pts,
        "notes": [*phys_notes, *mgmt_notes],
        "breakdown": breakdown,
        "override_reason": "; ".join(override_reasons) if override_reasons else None,
    }
