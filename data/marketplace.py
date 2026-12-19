"""Privacy-conscious local directory and emergency relief matching for livestock farmers."""

from __future__ import annotations

from config.settings import (
    OVERRIDE_BODY_TEMP_THRESHOLD,
    OVERRIDE_RESP_THRESHOLD,
    RISK_GREEN,
    RISK_ORANGE,
    RISK_RED,
    RISK_YELLOW,
    VALID_RISK_LEVELS,
)

MARKETPLACE_CATEGORIES: tuple[str, ...] = (
    "Fodder & Feed Sellers",
    "Cooling & Equipment Buyers/Sellers",
    "Veterinary & AI Services",
    "Livestock Buyer/Seller Market",
    "Milk Chilling / Collection Buyers",
)

_DIRECTORY_LISTINGS: list[dict[str, object]] = [
    {
        "id": "feed-01",
        "name": "Vidarbha Green Fodder & Mineral Co-op",
        "category": "Fodder & Feed Sellers",
        "location": "Nagpur",
        "distance_km": 6.5,
        "items": ["Green fodder", "Dry fodder", "Mineral mixture", "Electrolytes"],
        "role": "Seller",
        "contact": "+91-9823011201",
        "notes": "Same-day bulk fodder and oral electrolyte packs.",
    },
    {
        "id": "feed-02",
        "name": "Butibori Dairy Feed & Concentrate Depot",
        "category": "Fodder & Feed Sellers",
        "location": "Butibori",
        "distance_km": 4.2,
        "items": ["Concentrate feed", "Bypass fat", "Electrolytes", "Dry fodder"],
        "role": "Seller",
        "contact": "+91-9823011202",
        "notes": "High-energy summer ration and mineral blocks.",
    },
    {
        "id": "cool-01",
        "name": "Kisan Agro Cooling & Shed Solutions",
        "category": "Cooling & Equipment Buyers/Sellers",
        "location": "Nagpur",
        "distance_km": 9.0,
        "items": ["Heavy-duty shed fans", "Water sprinklers", "75% UV shade nets", "Misters"],
        "role": "Seller / Rental",
        "contact": "+91-9823011301",
        "notes": "Portable mister kits and vet digital thermometers in stock.",
    },
    {
        "id": "cool-02",
        "name": "Hingna-Butibori Farm Hardware Exchange",
        "category": "Cooling & Equipment Buyers/Sellers",
        "location": "Butibori",
        "distance_km": 7.8,
        "items": ["Shade nets", "Sprinklers", "Vet thermometers", "Used shed fans"],
        "role": "Buyer / Seller",
        "contact": "+91-9823011302",
        "notes": "Buys and sells new/refurbished dairy shed cooling gear.",
    },
    {
        "id": "vet-01",
        "name": "Nagpur District Veterinary & AI Helpline",
        "category": "Veterinary & AI Services",
        "location": "Nagpur",
        "distance_km": 5.0,
        "items": ["Emergency vet visit", "Paravet support", "Night-hour AI technician"],
        "role": "Service",
        "contact": "+91-9823011401",
        "notes": "24/7 heat-stroke IV fluid & cooling triage.",
    },
    {
        "id": "vet-02",
        "name": "Butibori Cooperative Paravet & AI Unit",
        "category": "Veterinary & AI Services",
        "location": "Butibori",
        "distance_km": 3.5,
        "items": ["Paravet first aid", "Cool-hour AI service", "Pregnancy check"],
        "role": "Service",
        "contact": "+91-9823011402",
        "notes": "Schedules AI strictly during cooler morning/evening windows.",
    },
    {
        "id": "mkt-01",
        "name": "Central India Dairy Livestock Exchange",
        "category": "Livestock Buyer/Seller Market",
        "location": "Nagpur",
        "distance_km": 12.0,
        "items": ["Lactating cows", "Murrah buffaloes", "Osmanabadi goats"],
        "role": "Buyer / Seller",
        "contact": "+91-9823011501",
        "notes": "Requires pre-transport heat-stress clearance.",
    },
    {
        "id": "mkt-02",
        "name": "Butibori Small Ruminant & Dairy Market",
        "category": "Livestock Buyer/Seller Market",
        "location": "Butibori",
        "distance_km": 8.5,
        "items": ["Dairy cattle", "Goats", "Sheep"],
        "role": "Buyer / Seller",
        "contact": "+91-9823011502",
        "notes": "Shaded holding pens; no midday transport during heatwaves.",
    },
    {
        "id": "milk-01",
        "name": "Nagpur Rapid Milk Chilling Center",
        "category": "Milk Chilling / Collection Buyers",
        "location": "Nagpur",
        "distance_km": 7.0,
        "items": ["Emergency milk pickup", "Bulk milk chilling", "Spoilage prevention"],
        "role": "Buyer",
        "contact": "+91-9823011601",
        "notes": "Insulated van pickup during extreme heat alerts.",
    },
    {
        "id": "milk-02",
        "name": "Butibori Cooperative Chilling & Collection",
        "category": "Milk Chilling / Collection Buyers",
        "location": "Butibori",
        "distance_km": 5.5,
        "items": ["Morning/evening milk collection", "Emergency chilling"],
        "role": "Buyer",
        "contact": "+91-9823011602",
        "notes": "Accepts emergency chilled lots to prevent spoilage.",
    },
]


def mask_contact(contact: str) -> str:
    """Mask phone/contact digits for privacy, keeping only the last 4 characters."""
    cleaned = contact.strip()
    if len(cleaned) <= 4:
        return "XXXX"
    prefix = cleaned[:4] if cleaned.startswith("+") else ""
    return f"{prefix}XXXXXX{cleaned[-4:]}"


def _format_listing(entry: dict[str, object], mask_contacts: bool) -> dict[str, object]:
    """Return a copy of a directory listing with optional contact masking."""
    item = dict(entry)
    raw_contact = str(entry["contact"])
    item["display_contact"] = mask_contact(raw_contact) if mask_contacts else raw_contact
    return item


def search_marketplace(
    category: str | None = None,
    location: str | None = None,
    query: str = "",
    max_distance_km: float = 50.0,
    *,
    mask_contacts: bool = True,
) -> list[dict[str, object]]:
    """Search local marketplace listings by category, location, text query, and distance."""
    q = query.strip().lower()
    loc = location.strip().lower() if location and location not in ("All", "Custom") else ""
    cat = category if category and category != "All" else ""

    results: list[dict[str, object]] = []
    for entry in _DIRECTORY_LISTINGS:
        if cat and entry["category"] != cat:
            continue
        if loc and str(entry["location"]).lower() != loc:
            continue
        if float(entry["distance_km"]) > max_distance_km:  # type: ignore[arg-type]
            continue
        if q:
            haystack = " ".join(
                [
                    str(entry["name"]),
                    str(entry["category"]),
                    str(entry["notes"]),
                    " ".join(entry["items"]),  # type: ignore[arg-type]
                ]
            ).lower()
            if q not in haystack:
                continue
        results.append(_format_listing(entry, mask_contacts))

    results.sort(key=lambda item: float(item["distance_km"]))  # type: ignore[arg-type]
    return results


def match_emergency_supply(
    risk_level: str,
    feed_drop_pct: float,
    location: str,
    *,
    mask_contacts: bool = True,
) -> list[dict[str, object]]:
    """Automatically recommend nearest relief suppliers during YELLOW or RED risk."""
    if risk_level not in VALID_RISK_LEVELS:
        raise ValueError(f"Invalid risk_level {risk_level!r}.")
    if risk_level == RISK_GREEN:
        return []

    target_categories = [
        "Cooling & Equipment Buyers/Sellers",
        "Veterinary & AI Services",
    ]
    if feed_drop_pct > 10.0 or risk_level in (RISK_ORANGE, RISK_RED):
        target_categories.insert(0, "Fodder & Feed Sellers")
    if risk_level in (RISK_ORANGE, RISK_RED):
        target_categories.append("Milk Chilling / Collection Buyers")

    matches: list[dict[str, object]] = []
    for cat in target_categories:
        cat_results = search_marketplace(
            category=cat,
            location=location,
            max_distance_km=50.0,
            mask_contacts=mask_contacts,
        )
        if not cat_results:
            cat_results = search_marketplace(
                category=cat,
                location="All",
                max_distance_km=50.0,
                mask_contacts=mask_contacts,
            )
        if cat_results:
            matches.append(cat_results[0])

    return matches


def validate_livestock_trade(
    risk_level: str,
    body_temp: float,
    resp_rate: float,
    *,
    vet_clearance: bool = False,
) -> dict[str, object]:
    """Ethical welfare check before transporting or selling livestock."""
    if risk_level not in VALID_RISK_LEVELS:
        raise ValueError(f"Invalid risk_level {risk_level!r}.")

    severe_signs = body_temp > OVERRIDE_BODY_TEMP_THRESHOLD or resp_rate > OVERRIDE_RESP_THRESHOLD
    if risk_level == RISK_RED or severe_signs:
        if vet_clearance:
            return {
                "allowed": True,
                "status": "CAUTION",
                "message": (
                    "Emergency veterinary clearance noted. Transport only in shaded, "
                    "well-ventilated vehicle during cool night hours."
                ),
            }
        return {
            "allowed": False,
            "status": "BLOCKED",
            "message": (
                "ETHICAL WELFARE BLOCK: Animal is in RED heat stress / critical condition. "
                "Do NOT transport or sell during peak heat without emergency veterinary clearance."
            ),
        }

    if risk_level in (RISK_YELLOW, RISK_ORANGE):
        return {
            "allowed": True,
            "status": "CAUTION",
            "message": (
                "Heat stress caution: avoid midday transport; move only early morning or night "
                "with drinking water available."
            ),
        }

    return {
        "allowed": True,
        "status": "ALLOWED",
        "message": "Heat stress risk is low; standard humane transport precautions apply.",
    }
