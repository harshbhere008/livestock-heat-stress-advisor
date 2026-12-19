"""Unit tests for core.herd and Phase 12 translations/status."""

from __future__ import annotations

import pytest

from advisory.messages import get_fertility_advice, get_ui_text, get_vet_escalation_message
from core.fertility import fertility_risk
from core.herd import build_vet_report, summarize_herd


def test_summarize_herd_and_vet_report() -> None:
    """Herd summary aggregates counts, avg THI, milk drop, and builds vet report."""
    records = [
        {
            "animal_id": "Cow-01",
            "species": "cow",
            "status": "Lactating",
            "thi": 74.0,
            "milk_drop_pct": 0.0,
            "risk": "GREEN",
            "signs": [],
        },
        {
            "animal_id": "Cow-02",
            "species": "cow",
            "status": "Pregnant",
            "thi": 91.0,
            "milk_drop_pct": 25.0,
            "risk": "RED",
            "signs": ["panting", "drooling"],
        },
    ]
    summary = summarize_herd(records, milk_yield_l=10.0, milk_price_inr=50.0)
    assert summary["total_animals"] == 2
    assert summary["green_count"] == 1
    assert summary["yellow_count"] == 0
    assert summary["red_count"] == 1
    assert summary["avg_thi"] == pytest.approx(82.5)
    assert summary["avg_milk_drop_pct"] == pytest.approx(12.5)
    assert summary["total_daily_loss_inr"] == pytest.approx(125.0)

    report = build_vet_report(records, location="Nagpur")
    assert "Cow-02" in report
    assert "RED=1" in report
    assert "Nagpur" in report


def test_summarize_herd_empty() -> None:
    """Empty herd returns zeroed summary and clean vet report."""
    summary = summarize_herd([])
    assert summary["total_animals"] == 0
    assert summary["total_daily_loss_inr"] == 0.0
    assert "No animal observations" in build_vet_report([])


def test_pregnant_status_increases_fertility_drop() -> None:
    """Pregnant animals incur higher conception/abortion stress risk than Dry animals."""
    dry = fertility_risk(2, body_temp=39.8, resp_rate=50, status="Dry")
    preg = fertility_risk(2, body_temp=39.8, resp_rate=50, status="Pregnant")
    assert float(preg["conception_drop_pct"]) > float(dry["conception_drop_pct"])
    assert "pregnant" in str(preg["action"]).lower()


def test_marathi_ui_and_fertility_translations() -> None:
    """Marathi translations exist and unknown language falls back to English."""
    assert get_ui_text("tab_marketplace", "mr") != get_ui_text("tab_marketplace", "en")
    assert get_ui_text("tab_marketplace", "es") == get_ui_text("tab_marketplace", "en")
    assert get_fertility_advice("High", "mr") != get_fertility_advice("High", "en")
    assert "1962" in get_vet_escalation_message("en")
    with pytest.raises(ValueError):
        get_fertility_advice("Extreme", "en")
