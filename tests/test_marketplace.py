"""Unit tests for data.marketplace."""

from __future__ import annotations

import pytest

from data.marketplace import (
    MARKETPLACE_CATEGORIES,
    mask_contact,
    match_emergency_supply,
    search_marketplace,
    validate_livestock_trade,
)


def test_mask_contact_hides_digits() -> None:
    """Contact masking preserves only prefix and last 4 digits."""
    masked = mask_contact("+91-9823011201")
    assert masked.endswith("1201")
    assert "982301" not in masked


def test_search_marketplace_filters() -> None:
    """Filtering by category, location, query, and distance works."""
    all_items = search_marketplace()
    assert len(all_items) >= 10
    assert all("XXXXXX" in str(item["display_contact"]) for item in all_items)

    unmasked = search_marketplace(mask_contacts=False)
    assert all("XXXXXX" not in str(item["display_contact"]) for item in unmasked)

    feed_nagpur = search_marketplace(
        category="Fodder & Feed Sellers",
        location="Nagpur",
        query="electrolytes",
        max_distance_km=10.0,
    )
    assert len(feed_nagpur) == 1
    assert feed_nagpur[0]["location"] == "Nagpur"


def test_all_five_categories_present() -> None:
    """Directory contains listings for all 5 required categories."""
    for cat in MARKETPLACE_CATEGORIES:
        assert len(search_marketplace(category=cat)) >= 1


def test_match_emergency_supply() -> None:
    """GREEN returns no emergency matches; YELLOW/RED return relevant relief suppliers."""
    assert match_emergency_supply("GREEN", 0.0, "Nagpur") == []

    red_matches = match_emergency_supply("RED", 20.0, "Butibori")
    categories = {m["category"] for m in red_matches}
    assert "Fodder & Feed Sellers" in categories
    assert "Cooling & Equipment Buyers/Sellers" in categories
    assert "Veterinary & AI Services" in categories
    assert "Milk Chilling / Collection Buyers" in categories


def test_validate_livestock_trade_welfare_rules() -> None:
    """RED or critical physiology blocks trade unless vet_clearance=True."""
    blocked = validate_livestock_trade("RED", body_temp=41.0, resp_rate=85)
    assert blocked["allowed"] is False
    assert blocked["status"] == "BLOCKED"

    cleared = validate_livestock_trade("RED", body_temp=41.0, resp_rate=85, vet_clearance=True)
    assert cleared["allowed"] is True
    assert cleared["status"] == "CAUTION"

    yellow = validate_livestock_trade("YELLOW", body_temp=39.5, resp_rate=55)
    assert yellow["allowed"] is True
    assert yellow["status"] == "CAUTION"

    green = validate_livestock_trade("GREEN", body_temp=38.5, resp_rate=30)
    assert green["allowed"] is True
    assert green["status"] == "ALLOWED"


def test_marketplace_invalid_risk_raises() -> None:
    """Invalid risk level raises ValueError."""
    with pytest.raises(ValueError):
        match_emergency_supply("BLUE", 0.0, "Nagpur")
    with pytest.raises(ValueError):
        validate_livestock_trade("BLUE", 38.5, 30)
