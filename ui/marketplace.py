"""Streamlit UI for the privacy-conscious Relief & Marketplace directory."""

from __future__ import annotations

import streamlit as st

from config.settings import LOCATIONS, RISK_GREEN
from data.marketplace import (
    MARKETPLACE_CATEGORIES,
    match_emergency_supply,
    search_marketplace,
    validate_livestock_trade,
)


def render_marketplace_tab(
    *,
    risk_level: str,
    feed_drop_pct: float,
    location: str,
    body_temp: float,
    resp_rate: float,
) -> None:
    """Render the Marketplace & Relief tab with filters, emergency matches, and trade checks."""
    st.subheader("Local Relief & Agri-Livestock Marketplace")

    mask_contacts = st.checkbox(
        "Show masked contact (privacy mode)",
        value=True,
        key="mkt_mask_contacts",
    )

    if risk_level != RISK_GREEN:
        matches = match_emergency_supply(
            risk_level=risk_level,
            feed_drop_pct=feed_drop_pct,
            location=location,
            mask_contacts=mask_contacts,
        )
        match_names = ", ".join(f"{m['category']} ({m['name']})" for m in matches)
        st.warning(f"Quick Relief Matches ({risk_level}): {match_names}")

    col1, col2, col3, col4 = st.columns(4)
    category = col1.selectbox(
        "Category",
        options=["All", *MARKETPLACE_CATEGORIES],
        key="mkt_category",
    )
    loc_options = ["All", *LOCATIONS.keys()]
    default_loc_idx = loc_options.index(location) if location in loc_options else 0
    loc_filter = col2.selectbox(
        "Location",
        options=loc_options,
        index=default_loc_idx,
        key="mkt_location",
    )
    query = col3.text_input("Search items or name", value="", key="mkt_query")
    max_dist = col4.slider(
        "Max Distance (km)",
        min_value=5,
        max_value=50,
        value=25,
        key="mkt_max_dist",
    )

    if category in ("All", "Livestock Buyer/Seller Market"):
        vet_ok = st.checkbox(
            "Emergency veterinary clearance obtained for transport",
            value=False,
            key="mkt_vet_clearance",
        )
        trade_status = validate_livestock_trade(
            risk_level=risk_level,
            body_temp=body_temp,
            resp_rate=resp_rate,
            vet_clearance=vet_ok,
        )
        if not trade_status["allowed"]:
            st.error(str(trade_status["message"]))
        elif trade_status["status"] == "CAUTION":
            st.warning(str(trade_status["message"]))
        else:
            st.success(str(trade_status["message"]))

    listings = search_marketplace(
        category=category,
        location=loc_filter,
        query=query,
        max_distance_km=float(max_dist),
        mask_contacts=mask_contacts,
    )

    if not listings:
        st.info("No local listings match your current filters.")
        return

    for item in listings:
        with st.container(border=True):
            st.markdown(
                f"**{item['name']}** — `{item['category']}` ({item['role']})  \n"
                f"Location: {item['location']} ({item['distance_km']} km) | "
                f"Items: {', '.join(item['items'])}"  # type: ignore[arg-type]
            )
            st.caption(str(item["notes"]))
            st.code(
                f"Request Quote / Contact: {item['display_contact']} | "
                f"Ref: {item['name']} ({item['location']})",
                language="text",
            )
