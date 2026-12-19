"""Economic loss estimation and cooling intervention ROI calculations."""

from __future__ import annotations

import math

from config.settings import (
    CONCEPTION_DROP_COST_INR,
    DAILY_FEED_COST_INR,
    DAYS_PER_MONTH,
    ECONOMIC_RECOVERY_RATE_BY_RISK,
    FERTILITY_MOD_THI_LEVEL,
    RISK_GREEN,
    RISK_RED,
    RISK_YELLOW,
    SPECIES_PROFILES,
    THI_LEVEL_LABELS,
    VALID_RISK_LEVELS,
)


def estimate_loss(
    species: str,
    milk_yield_l: float,
    milk_price: float,
    feed_drop_pct: float,
    milk_drop_pct: float,
    thi_level: int,
    days: int = 1,
) -> dict[str, float]:
    """Estimate daily/monthly milk revenue loss, feed cost delta, and recoverable value."""
    if species not in SPECIES_PROFILES:
        raise ValueError(f"Unknown species {species!r}. Expected one of {tuple(SPECIES_PROFILES)}.")
    if not math.isfinite(milk_yield_l) or milk_yield_l < 0:
        raise ValueError(f"milk_yield_l must be non-negative and finite, got {milk_yield_l!r}.")
    if not math.isfinite(milk_price) or milk_price < 0:
        raise ValueError(f"milk_price must be non-negative and finite, got {milk_price!r}.")
    if not math.isfinite(feed_drop_pct) or not (0.0 <= feed_drop_pct <= 100.0):
        raise ValueError(f"feed_drop_pct must be in [0, 100], got {feed_drop_pct!r}.")
    if not math.isfinite(milk_drop_pct) or not (0.0 <= milk_drop_pct <= 100.0):
        raise ValueError(f"milk_drop_pct must be in [0, 100], got {milk_drop_pct!r}.")
    if thi_level not in THI_LEVEL_LABELS:
        raise ValueError(f"thi_level must be in {tuple(THI_LEVEL_LABELS)}, got {thi_level!r}.")
    if days < 1:
        raise ValueError(f"days must be >= 1, got {days!r}.")

    daily_milk_loss_l = milk_yield_l * (milk_drop_pct / 100.0)
    daily_milk_revenue_loss_inr = daily_milk_loss_l * milk_price
    daily_feed_cost_saved_inr = DAILY_FEED_COST_INR * (feed_drop_pct / 100.0)

    period_milk_loss_inr = daily_milk_revenue_loss_inr * days
    projected_monthly_loss_inr = daily_milk_revenue_loss_inr * DAYS_PER_MONTH
    conception_risk_cost_inr = (
        CONCEPTION_DROP_COST_INR if thi_level >= FERTILITY_MOD_THI_LEVEL else 0.0
    )

    if thi_level == 0:
        risk_key = RISK_GREEN
    elif thi_level <= 2:
        risk_key = RISK_YELLOW
    else:
        risk_key = RISK_RED
    recovery_rate = ECONOMIC_RECOVERY_RATE_BY_RISK[risk_key]
    estimated_recovery_inr = period_milk_loss_inr * recovery_rate

    return {
        "daily_milk_loss_l": round(daily_milk_loss_l, 2),
        "daily_milk_revenue_loss_inr": round(daily_milk_revenue_loss_inr, 2),
        "daily_feed_cost_saved_inr": round(daily_feed_cost_saved_inr, 2),
        "period_milk_loss_inr": round(period_milk_loss_inr, 2),
        "projected_monthly_loss_inr": round(projected_monthly_loss_inr, 2),
        "conception_risk_cost_inr": round(conception_risk_cost_inr, 2),
        "estimated_recovery_inr": round(estimated_recovery_inr, 2),
    }


def intervention_roi(
    current_risk: str,
    estimated_loss: float,
    cooling_cost_inr: float,
) -> dict[str, float]:
    """Calculate net benefit and payback period (in days) for a cooling intervention."""
    if current_risk not in VALID_RISK_LEVELS:
        raise ValueError(f"current_risk must be one of {VALID_RISK_LEVELS}, got {current_risk!r}.")
    if not math.isfinite(estimated_loss) or estimated_loss < 0:
        raise ValueError(f"estimated_loss must be non-negative finite, got {estimated_loss!r}.")
    if not math.isfinite(cooling_cost_inr) or cooling_cost_inr < 0:
        raise ValueError(f"cooling_cost_inr must be non-negative finite, got {cooling_cost_inr!r}.")

    recovery_rate = ECONOMIC_RECOVERY_RATE_BY_RISK[current_risk]
    recoverable_inr = estimated_loss * recovery_rate
    net_benefit_inr = recoverable_inr - cooling_cost_inr

    if cooling_cost_inr == 0.0:
        payback_days = 0.0
    elif recoverable_inr <= 0.0:
        payback_days = float("inf")
    else:
        payback_days = cooling_cost_inr / recoverable_inr

    return {
        "recoverable_inr": round(recoverable_inr, 2),
        "net_benefit_inr": round(net_benefit_inr, 2),
        "payback_days": round(payback_days, 2) if math.isfinite(payback_days) else float("inf"),
    }
