"""Unit tests for core.economics."""

from __future__ import annotations

import pytest

from core.economics import estimate_loss, intervention_roi


def test_estimate_loss_basic_and_monthly_projection() -> None:
    """Verify daily, period, monthly, and recovery calculations."""
    res = estimate_loss(
        species="cow",
        milk_yield_l=10.0,
        milk_price=50.0,
        feed_drop_pct=20.0,
        milk_drop_pct=25.0,
        thi_level=2,
        days=2,
    )
    assert res["daily_milk_loss_l"] == pytest.approx(2.5)
    assert res["daily_milk_revenue_loss_inr"] == pytest.approx(125.0)
    assert res["period_milk_loss_inr"] == pytest.approx(250.0)
    assert res["projected_monthly_loss_inr"] == pytest.approx(3750.0)
    assert res["conception_risk_cost_inr"] == pytest.approx(3500.0)
    assert res["estimated_recovery_inr"] == pytest.approx(125.0)


def test_estimate_loss_zero_yield() -> None:
    """Zero milk yield produces zero milk revenue loss."""
    res = estimate_loss(
        species="poultry",
        milk_yield_l=0.0,
        milk_price=45.0,
        feed_drop_pct=15.0,
        milk_drop_pct=0.0,
        thi_level=0,
    )
    assert res["daily_milk_loss_l"] == 0.0
    assert res["daily_milk_revenue_loss_inr"] == 0.0
    assert res["conception_risk_cost_inr"] == 0.0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"species": "unknown"},
        {"milk_yield_l": -1.0},
        {"milk_price": -10.0},
        {"feed_drop_pct": 120.0},
        {"milk_drop_pct": -5.0},
        {"thi_level": 5},
        {"days": 0},
    ],
)
def test_estimate_loss_invalid_inputs(kwargs: dict) -> None:
    """Invalid economic inputs raise ValueError."""
    base = {
        "species": "cow",
        "milk_yield_l": 12.0,
        "milk_price": 45.0,
        "feed_drop_pct": 10.0,
        "milk_drop_pct": 10.0,
        "thi_level": 1,
        "days": 1,
    }
    base.update(kwargs)
    with pytest.raises(ValueError):
        estimate_loss(**base)  # type: ignore[arg-type]


def test_intervention_roi_calculations() -> None:
    """Verify ROI net benefit, payback days, and zero-recovery infinity payback."""
    roi_red = intervention_roi("RED", estimated_loss=500.0, cooling_cost_inr=175.0)
    assert roi_red["recoverable_inr"] == pytest.approx(350.0)
    assert roi_red["net_benefit_inr"] == pytest.approx(175.0)
    assert roi_red["payback_days"] == pytest.approx(0.5)

    roi_green = intervention_roi("GREEN", estimated_loss=100.0, cooling_cost_inr=100.0)
    assert roi_green["recoverable_inr"] == 0.0
    assert roi_green["payback_days"] == float("inf")

    roi_free = intervention_roi("GREEN", estimated_loss=0.0, cooling_cost_inr=0.0)
    assert roi_free["payback_days"] == 0.0
