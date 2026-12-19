"""Unit tests for core.thi."""

from __future__ import annotations

import math

import pytest

from core.thi import calc_thi, thi_level


def test_calc_thi_reference_values() -> None:
    """Verify THI calculation against exact formula outputs."""
    assert calc_thi(38, 50) == pytest.approx(88.74, abs=0.1)
    assert calc_thi(28, 50) == pytest.approx(75.69, abs=0.01)


@pytest.mark.parametrize(
    ("thi_value", "expected_level", "expected_label"),
    [
        (71.99, 0, "Normal"),
        (72.0, 1, "Mild stress"),
        (77.99, 1, "Mild stress"),
        (78.0, 2, "Moderate stress"),
        (88.99, 2, "Moderate stress"),
        (89.0, 3, "Severe stress"),
        (97.99, 3, "Severe stress"),
        (98.0, 4, "Emergency"),
    ],
)
def test_thi_level_boundaries(thi_value: float, expected_level: int, expected_label: str) -> None:
    """Verify THI classification at exact threshold boundaries."""
    level, label = thi_level(thi_value)
    assert level == expected_level
    assert label == expected_label


@pytest.mark.parametrize(
    ("temp_c", "rh"),
    [
        (math.nan, 50.0),
        (30.0, math.nan),
        (math.inf, 50.0),
        (30.0, -0.1),
        (30.0, 100.1),
    ],
)
def test_calc_thi_invalid_inputs(temp_c: float, rh: float) -> None:
    """Invalid temperature or humidity raises ValueError."""
    with pytest.raises(ValueError):
        calc_thi(temp_c, rh)


@pytest.mark.parametrize("bad_thi", [math.nan, math.inf, -math.inf])
def test_thi_level_invalid_inputs(bad_thi: float) -> None:
    """Non-finite THI raises ValueError."""
    with pytest.raises(ValueError):
        thi_level(bad_thi)
