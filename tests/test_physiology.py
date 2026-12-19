"""Unit tests for core.physiology."""

from __future__ import annotations

import math

import pytest

from core.physiology import physio_points


@pytest.mark.parametrize(
    ("resp", "expected_points"),
    [(40, 0), (41, 1), (60, 1), (61, 2), (80, 2), (81, 3)],
)
def test_respiration_boundaries(resp: float, expected_points: int) -> None:
    """Verify respiration rate thresholds exclude exact boundary values."""
    points, notes = physio_points(resp=resp, body_temp=38.5, feed_drop=0, milk_drop=0)
    assert points == expected_points
    if expected_points > 0:
        assert any("respiration" in n.lower() for n in notes)
    else:
        assert notes == []


@pytest.mark.parametrize(
    ("body_temp", "expected_points"),
    [(39.3, 0), (39.4, 1), (39.7, 1), (39.8, 2), (40.5, 2), (40.6, 3)],
)
def test_body_temp_boundaries(body_temp: float, expected_points: int) -> None:
    """Verify body temperature thresholds exclude exact boundary values."""
    points, notes = physio_points(resp=30, body_temp=body_temp, feed_drop=0, milk_drop=0)
    assert points == expected_points
    if expected_points > 0:
        assert any("body temperature" in n.lower() for n in notes)
    else:
        assert notes == []


@pytest.mark.parametrize(
    ("feed_drop", "expected_points"),
    [(10, 0), (11, 1), (25, 1), (26, 2)],
)
def test_feed_drop_boundaries(feed_drop: float, expected_points: int) -> None:
    """Verify feed intake drop thresholds exclude exact boundary values."""
    points, notes = physio_points(resp=30, body_temp=38.5, feed_drop=feed_drop, milk_drop=0)
    assert points == expected_points
    if expected_points > 0:
        assert any("feed intake" in n.lower() for n in notes)
    else:
        assert notes == []


@pytest.mark.parametrize(
    ("milk_drop", "expected_points"),
    [(10, 0), (11, 1), (20, 1), (21, 2)],
)
def test_milk_drop_boundaries(milk_drop: float, expected_points: int) -> None:
    """Verify milk yield drop thresholds exclude exact boundary values."""
    points, notes = physio_points(resp=30, body_temp=38.5, feed_drop=0, milk_drop=milk_drop)
    assert points == expected_points
    if expected_points > 0:
        assert any("milk yield" in n.lower() for n in notes)
    else:
        assert notes == []


def test_combined_physiology_maximum() -> None:
    """All indicators at worst must sum to 3 + 3 + 2 + 2 = 10 with 4 notes."""
    points, notes = physio_points(resp=90, body_temp=41.0, feed_drop=30, milk_drop=25)
    assert points == 10
    assert len(notes) == 4


@pytest.mark.parametrize(
    ("resp", "body_temp", "feed_drop", "milk_drop"),
    [
        (-1, 38.5, 0, 0),
        (math.nan, 38.5, 0, 0),
        (30, 0, 0, 0),
        (30, math.nan, 0, 0),
        (30, 38.5, -5, 0),
        (30, 38.5, 105, 0),
        (30, 38.5, 0, -1),
        (30, 38.5, 0, 101),
    ],
)
def test_physio_points_invalid_inputs(
    resp: float, body_temp: float, feed_drop: float, milk_drop: float
) -> None:
    """Invalid physiological inputs raise ValueError."""
    with pytest.raises(ValueError):
        physio_points(resp=resp, body_temp=body_temp, feed_drop=feed_drop, milk_drop=milk_drop)
