"""Unit tests for core.risk."""

from __future__ import annotations

import math

import pytest

from core.risk import assess_heat_stress, env_management_points, final_risk


@pytest.mark.parametrize(
    ("thi_lvl", "points", "expected_risk", "expected_score"),
    [
        (0, 0, "GREEN", 0),
        (1, 1, "GREEN", 2),
        (1, 2, "YELLOW", 3),
        (2, 2, "YELLOW", 4),
        (2, 3, "ORANGE", 5),
        (3, 3, "ORANGE", 6),
        (3, 4, "RED", 7),
    ],
)
def test_final_risk_score_boundaries(
    thi_lvl: int, points: int, expected_risk: str, expected_score: int
) -> None:
    """Verify GREEN (<3), YELLOW (3..5), and RED (>=6) score cutoffs."""
    risk, score = final_risk(thi_lvl=thi_lvl, points=points, resp=30, body_temp=38.5)
    assert risk == expected_risk
    assert score == expected_score


def test_override_respiration_forces_red() -> None:
    """Respiration > 80 forces RED even when total score is low."""
    risk, score = final_risk(thi_lvl=0, points=1, resp=81, body_temp=38.5)
    assert score == 1
    assert risk == "RED"


def test_override_body_temp_forces_red() -> None:
    """Body temperature > 40.5 forces RED even when total score is low."""
    risk, score = final_risk(thi_lvl=0, points=1, resp=30, body_temp=40.6)
    assert score == 1
    assert risk == "RED"


def test_override_thi_level_4_forces_red() -> None:
    """THI level 4 forces RED even with 0 physiology points."""
    risk, score = final_risk(thi_lvl=4, points=0, resp=30, body_temp=38.5)
    assert score == 4
    assert risk == "RED"


@pytest.mark.parametrize(
    ("thi_lvl", "points", "resp", "body_temp"),
    [
        (5, 0, 30, 38.5),
        (-1, 0, 30, 38.5),
        (0, -1, 30, 38.5),
        (0, 0, -5, 38.5),
        (0, 0, math.nan, 38.5),
        (0, 0, 30, 0),
        (0, 0, 30, math.nan),
    ],
)
def test_final_risk_invalid_inputs(
    thi_lvl: int, points: int, resp: float, body_temp: float
) -> None:
    """Invalid risk inputs raise ValueError."""
    with pytest.raises(ValueError):
        final_risk(thi_lvl=thi_lvl, points=points, resp=resp, body_temp=body_temp)


def test_env_management_points_scoring() -> None:
    """Water access, shelter, and behavioral signs contribute transparent points."""
    pts, notes = env_management_points(
        water_access="limited",
        shelter="none",
        signs=["panting", "shade-seeking"],
    )
    assert pts == 1 + 2 + 2
    assert len(notes) == 4

    risk, score = final_risk(thi_lvl=1, points=0, resp=30, body_temp=38.5, extra_points=pts)
    assert score == 6
    assert risk == "ORANGE"


def test_assess_heat_stress_unified_function() -> None:
    """assess_heat_stress combines THI, physiology, water, shelter, and signs."""
    res = assess_heat_stress(
        thi_lvl=2,
        resp=55,
        body_temp=39.5,
        feed_drop=15,
        milk_drop=0,
        water_access="limited",
        shelter="partial",
        signs=["panting"],
    )
    # 2 (THI) + 1 (resp) + 1 (bt) + 1 (feed) + 1 (water) + 1 (shelter) + 1 (sign) = 8 -> RED
    assert res["score"] == 8
    assert res["risk"] == "RED"
    assert len(res["breakdown"]) >= 4  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("water", "shelter", "signs"),
    [
        ("bad", "partial", []),
        ("adequate", "bad", []),
        ("adequate", "partial", ["bad-sign"]),
    ],
)
def test_env_management_points_invalid_inputs(water: str, shelter: str, signs: list[str]) -> None:
    """Invalid management or sign values raise ValueError."""
    with pytest.raises(ValueError):
        env_management_points(water_access=water, shelter=shelter, signs=signs)
