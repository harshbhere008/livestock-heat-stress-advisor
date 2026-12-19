"""Species-specific THI thresholds and unified advisory engine reusing core/ modules."""

from __future__ import annotations

from datetime import datetime, timezone

from advisory.messages import get_advice, get_fertility_advice, get_vet_escalation_message
from config.settings import RISK_GREEN, RISK_ORANGE, RISK_RED, RISK_YELLOW
from core.economics import estimate_loss, intervention_roi
from core.fertility import fertility_risk
from core.risk import assess_heat_stress
from core.thi import calc_thi

# Species-specific THI cutoffs (normal_max, mild_max, mod_max, severe_max)
# Dairy cattle: NRC / Thom-based standard (<72, 72-78, 78-89, >=89)
# Buffalo: lower sweating capacity -> slightly lower severe tolerance
# Goat / Sheep: higher heat tolerance than high-yielding dairy cattle
# Poultry: sensitive above THI 70-76 due to lack of sweat glands
SPECIES_THI_THRESHOLDS: dict[str, dict[str, object]] = {
    "cow": {
        "cutoffs": (72.0, 78.0, 89.0, 98.0),
        "rationale": (
            "High-yielding dairy cattle begin mild stress near THI 72 and severe stress at 89+."
        ),
        "uncertainty": (
            "Varies by breed (crossbred vs indigenous Bos indicus), milk yield, and shade."
        ),
    },
    "buffalo": {
        "cutoffs": (70.0, 76.0, 85.0, 94.0),
        "rationale": (
            "Buffaloes have fewer sweat glands and dark coats; wallowing/shade is critical early."
        ),
        "uncertainty": "To be validated locally with a veterinarian for Murrah vs local breeds.",
    },
    "goat": {
        "cutoffs": (75.0, 82.0, 90.0, 98.0),
        "rationale": (
            "Goats tolerate higher dry heat but suffer feed intake drop under humid heat."
        ),
        "uncertainty": "To be validated locally with a veterinarian by age and lactation stage.",
    },
    "sheep": {
        "cutoffs": (74.0, 81.0, 89.0, 97.0),
        "rationale": "Wool thickness and humidity strongly affect heat dissipation in sheep.",
        "uncertainty": "Shearing status and breed significantly shift individual thresholds.",
    },
    "poultry": {
        "cutoffs": (70.0, 75.0, 81.0, 88.0),
        "rationale": (
            "Poultry lack sweat glands and rely on panting; high humidity raises mortality risk."
        ),
        "uncertainty": "Stocking density and shed airflow strongly alter bird-level heat load.",
    },
}


def species_thi_level(thi: float, species: str = "cow") -> tuple[int, str]:
    """Classify THI using species-specific thresholds (never applying cattle cutoffs blindly)."""
    profile = SPECIES_THI_THRESHOLDS.get(species, SPECIES_THI_THRESHOLDS["cow"])
    n_max, m_max, mod_max, s_max = profile["cutoffs"]  # type: ignore[misc]
    if thi < n_max:
        return 0, "Normal"
    if thi < m_max:
        return 1, "Mild stress"
    if thi < mod_max:
        return 2, "Moderate stress"
    if thi < s_max:
        return 3, "Severe stress"
    return 4, "Emergency"


def run_full_advisory(
    *,
    temp_c: float,
    rh_pct: float,
    species: str = "cow",
    status: str = "Lactating",
    resp_rate: float = 30.0,
    body_temp_c: float = 38.5,
    feed_drop_pct: float = 0.0,
    milk_drop_pct: float = 0.0,
    water_access: str = "adequate",
    shelter: str = "shaded and ventilated",
    signs: list[str] | None = None,
    lang: str = "en",
) -> dict[str, object]:
    """Run unified species-aware THI, risk, fertility, and evidence-backed advisory."""
    thi_val = round(calc_thi(temp_c, rh_pct), 2)
    thi_lvl, thi_label = species_thi_level(thi_val, species=species)
    assessment = assess_heat_stress(
        thi_lvl=thi_lvl,
        resp=resp_rate,
        body_temp=body_temp_c,
        feed_drop=feed_drop_pct,
        milk_drop=milk_drop_pct,
        water_access=water_access,
        shelter=shelter,
        signs=signs or [],
    )
    risk = str(assessment["risk"])
    fert = fertility_risk(
        thi_level=thi_lvl,
        body_temp=body_temp_c,
        resp_rate=resp_rate,
        status=status,
        animal_risk=risk,
    )
    species_meta = SPECIES_THI_THRESHOLDS.get(species, SPECIES_THI_THRESHOLDS["cow"])

    return {
        "calculated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "species": species,
        "thi": thi_val,
        "thi_formula": "THI = (1.8*T + 32) - (0.55 - 0.0055*RH) * (1.8*T - 26)",
        "thi_units": "T in °C, RH in %",
        "thi_level": thi_lvl,
        "thi_label": thi_label,
        "risk_level": risk,
        "score": assessment["score"],
        "breakdown": assessment["breakdown"],
        "notes": assessment["notes"],
        "override_reason": assessment["override_reason"],
        "verdict_text": get_advice(risk, lang),
        "vet_escalation": (
            get_vet_escalation_message(lang) if risk in (RISK_ORANGE, RISK_RED) else None
        ),
        "fertility": {
            **fert,
            "localized_action": get_fertility_advice(str(fert["risk_band"]), lang),
            "limitation": (
                "Fertility risk is a population-level thermal indicator, not an individual "
                "conception prediction from weather alone."
            ),
        },
        "species_science": {
            "cutoffs": species_meta["cutoffs"],
            "rationale": species_meta["rationale"],
            "uncertainty": species_meta["uncertainty"],
            "disclaimer": "Advisory only, not a diagnosis. Consult a qualified veterinarian.",
        },
        "risk_colors": {
            RISK_GREEN: "#43A047",
            RISK_YELLOW: "#F9A825",
            RISK_ORANGE: "#FB8C00",
            RISK_RED: "#E53935",
        },
    }


def run_economics_calculation(
    *,
    species: str,
    milk_yield_l: float,
    milk_price_inr: float,
    feed_drop_pct: float,
    milk_drop_pct: float,
    thi_level: int,
    cooling_cost_inr: float,
    operating_cost_inr: float,
    days: int,
) -> dict[str, object]:
    """Compute economic loss and ROI including daily operating cost."""
    loss = estimate_loss(
        species=species,
        milk_yield_l=milk_yield_l,
        milk_price=milk_price_inr,
        feed_drop_pct=feed_drop_pct,
        milk_drop_pct=milk_drop_pct,
        thi_level=thi_level,
        days=days,
    )
    risk_key = RISK_GREEN if thi_level == 0 else (RISK_YELLOW if thi_level <= 2 else RISK_RED)
    total_cost = cooling_cost_inr + operating_cost_inr * days
    roi = intervention_roi(
        current_risk=risk_key,
        estimated_loss=loss["period_milk_loss_inr"],
        cooling_cost_inr=total_cost,
    )
    return {
        "loss": loss,
        "roi": roi,
        "assumptions": {
            "formula_milk_loss": "milk_yield_l * (milk_drop_pct / 100) * milk_price_inr * days",
            "cooling_cost_inr": cooling_cost_inr,
            "operating_cost_inr_per_day": operating_cost_inr,
            "disclaimer": (
                "Estimates depend on local milk prices and cooling effectiveness; "
                "not a financial guarantee."
            ),
        },
    }
