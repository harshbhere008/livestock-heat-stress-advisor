"""FastAPI REST router for weather, advisory, alerts, herd, marketplace, economics, AI & reports."""

from __future__ import annotations

import json
import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response
from sqlalchemy.orm import Session

from backend.app.database.db import get_db
from backend.app.engines.thi_species import (
    SPECIES_THI_THRESHOLDS,
    run_economics_calculation,
    run_full_advisory,
    species_thi_level,
)
from backend.app.models.entities import (
    Alert,
    Animal,
    Farm,
    MarketplaceListing,
    Observation,
)
from backend.app.schemas.api import (
    AdvisoryRequest,
    AiQuestionRequest,
    AnimalCreateRequest,
    EconomicsRequest,
    FarmCreateRequest,
    MarketplaceCreateRequest,
    ObservationCreateRequest,
)
from backend.app.services.ai_service import answer_livestock_question
from backend.app.services.report_service import (
    build_csv_report,
    build_pdf_report,
    build_share_summary,
)
from backend.app.services.weather_service import fetch_weather_intelligence
from core.thi import calc_thi
from data.marketplace import mask_contact, search_marketplace

router = APIRouter(prefix="/api/v1", tags=["v1"])


def _get_or_create_farm(db: Session, farm_token: str | None) -> Farm:
    """Resolve farm by X-Farm-Token header for farm-level isolation, or default public demo farm."""
    if farm_token:
        farm = db.query(Farm).filter(Farm.farm_token == farm_token).first()
        if not farm:
            raise HTTPException(status_code=401, detail="Invalid farm token.")
        return farm

    default_farm = db.query(Farm).filter(Farm.farm_token == "demo-nagpur-farm").first()
    if default_farm:
        return default_farm

    default_farm = Farm(
        name="Nagpur Demo Dairy Farm",
        location_label="Nagpur",
        lat=21.1458,
        lon=79.0882,
        farm_token="demo-nagpur-farm",
    )
    db.add(default_farm)
    db.commit()
    db.refresh(default_farm)
    return default_farm


@router.get("/weather")
def get_weather_endpoint(
    lat: float = Query(21.1458, ge=-90.0, le=90.0),
    lon: float = Query(79.0882, ge=-180.0, le=180.0),
    location: str = Query("Nagpur"),
    species: str = Query("cow"),
) -> dict[str, object]:
    """Return 24h/72h weather & species THI forecast with LIVE/CACHED/DEMO metadata."""
    return fetch_weather_intelligence(lat=lat, lon=lon, location_name=location, species=species)


@router.post("/advisory")
def compute_advisory_endpoint(payload: AdvisoryRequest) -> dict[str, object]:
    """Compute unified species-aware 4-level heat-stress advisory, fertility, and breakdown."""
    return run_full_advisory(
        temp_c=payload.temp_c,
        rh_pct=payload.rh_pct,
        species=payload.species,
        status=payload.status,
        resp_rate=payload.resp_rate,
        body_temp_c=payload.body_temp_c,
        feed_drop_pct=payload.feed_drop_pct,
        milk_drop_pct=payload.milk_drop_pct,
        water_access=payload.water_access,
        shelter=payload.shelter,
        signs=payload.signs,
        lang=payload.lang,
    )


@router.post("/economics")
def economics_endpoint(payload: EconomicsRequest) -> dict[str, object]:
    """Compute milk loss, 30-day projection, net benefit, and payback period."""
    return run_economics_calculation(
        species=payload.species,
        milk_yield_l=payload.milk_yield_l,
        milk_price_inr=payload.milk_price_inr,
        feed_drop_pct=payload.feed_drop_pct,
        milk_drop_pct=payload.milk_drop_pct,
        thi_level=payload.thi_level,
        cooling_cost_inr=payload.cooling_cost_inr,
        operating_cost_inr=payload.operating_cost_inr,
        days=payload.days,
    )


@router.get("/evidence")
def evidence_endpoint() -> dict[str, object]:
    """Return transparent scientific evidence, species thresholds, and AI vs science distinction."""
    return {
        "thi_formula": "THI = (1.8*T + 32) - (0.55 - 0.0055*RH) * (1.8*T - 26)",
        "species_thresholds": SPECIES_THI_THRESHOLDS,
        "categories": {
            "scientific_evidence": (
                "Thermal stress thresholds and physiological indicators calibrated from "
                "dairy extension literature (to be locally validated with veterinary universities)."
            ),
            "weather_observations": "Open-Meteo hourly temperature_2m and relative_humidity_2m.",
            "calculated_predictions": "Deterministic THI and 4-level risk score.",
            "ai_explanations": "Optional plain-language explanation only; never diagnoses.",
        },
        "sources": [
            {
                "organization": "Open-Meteo",
                "title": "Open-Meteo Weather Forecast API",
                "url": "https://open-meteo.com/",
                "type": "weather_data",
            },
            {
                "organization": "National Research Council / Thom (1959)",
                "title": "Temperature-Humidity Index (THI) formulation (to be validated with vet)",
                "url": "",
                "type": "scientific_formula",
            },
        ],
    }


@router.post("/farms")
def create_farm_endpoint(
    payload: FarmCreateRequest,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Register a farm location and return a farm-scoped token."""
    token = secrets.token_urlsafe(16)
    farm = Farm(
        name=payload.name,
        location_label=payload.location_label,
        lat=payload.lat,
        lon=payload.lon,
        farm_token=token,
    )
    db.add(farm)
    db.commit()
    db.refresh(farm)
    return {
        "id": farm.id,
        "name": farm.name,
        "location_label": farm.location_label,
        "lat": farm.lat,
        "lon": farm.lon,
        "farm_token": farm.farm_token,
    }


@router.get("/farms/current")
def get_current_farm(
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Return active farm profile."""
    farm = _get_or_create_farm(db, x_farm_token)
    return {
        "id": farm.id,
        "name": farm.name,
        "location_label": farm.location_label,
        "lat": farm.lat,
        "lon": farm.lon,
    }


@router.get("/herd/animals")
def list_animals(
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    """List animals registered under the authenticated farm."""
    farm = _get_or_create_farm(db, x_farm_token)
    rows = db.query(Animal).filter(Animal.farm_id == farm.id).order_by(Animal.id.desc()).all()
    return [
        {
            "id": a.id,
            "tag_id": a.tag_id,
            "species": a.species,
            "breed": a.breed,
            "age_years": a.age_years,
            "herd_size": a.herd_size,
            "baseline_milk_l": a.baseline_milk_l,
            "status": a.status,
        }
        for a in rows
    ]


@router.post("/herd/animals")
def create_animal(
    payload: AnimalCreateRequest,
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Register an animal in the farmer's herd."""
    farm = _get_or_create_farm(db, x_farm_token)
    animal = Animal(
        farm_id=farm.id,
        tag_id=payload.tag_id,
        species=payload.species,
        breed=payload.breed,
        age_years=payload.age_years,
        herd_size=payload.herd_size,
        baseline_milk_l=payload.baseline_milk_l,
        status=payload.status,
    )
    db.add(animal)
    db.commit()
    db.refresh(animal)
    return {"id": animal.id, "tag_id": animal.tag_id, "species": animal.species}


@router.get("/observations")
def list_observations(
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    """List farm-scoped heat-stress observations."""
    farm = _get_or_create_farm(db, x_farm_token)
    rows = (
        db.query(Observation)
        .filter(Observation.farm_id == farm.id)
        .order_by(Observation.id.desc())
        .limit(200)
        .all()
    )
    return [
        {
            "id": o.id,
            "client_sync_id": o.client_sync_id,
            "animal_tag": o.animal_tag,
            "species": o.species,
            "status": o.status,
            "signs": json.loads(o.signs_json or "[]"),
            "temp_c": o.temp_c,
            "rh_pct": o.rh_pct,
            "thi": o.thi,
            "water_access": o.water_access,
            "shelter": o.shelter,
            "score": o.score,
            "risk_level": o.risk_level,
            "notes": o.notes,
            "observed_at": o.observed_at.isoformat() if o.observed_at else "",
        }
        for o in rows
    ]


@router.post("/observations")
def create_or_sync_observation(
    payload: ObservationCreateRequest,
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Save observation with client_sync_id deduplication for offline PWA sync."""
    farm = _get_or_create_farm(db, x_farm_token)
    if payload.client_sync_id:
        existing = (
            db.query(Observation)
            .filter(Observation.client_sync_id == payload.client_sync_id)
            .first()
        )
        if existing:
            return {"id": existing.id, "deduplicated": True, "risk_level": existing.risk_level}

    adv = run_full_advisory(
        temp_c=payload.temp_c,
        rh_pct=payload.rh_pct,
        species=payload.species,
        status=payload.status,
        resp_rate=payload.resp_rate,
        body_temp_c=payload.body_temp_c,
        feed_drop_pct=payload.feed_drop_pct,
        milk_drop_pct=payload.milk_drop_pct,
        water_access=payload.water_access,
        shelter=payload.shelter,
        signs=payload.signs,
    )
    obs = Observation(
        farm_id=farm.id,
        client_sync_id=payload.client_sync_id,
        animal_tag=payload.animal_tag,
        species=payload.species,
        status=payload.status,
        signs_json=json.dumps(payload.signs),
        temp_c=payload.temp_c,
        rh_pct=payload.rh_pct,
        thi=float(adv["thi"]),  # type: ignore[arg-type]
        water_access=payload.water_access,
        shelter=payload.shelter,
        score=int(adv["score"]),  # type: ignore[arg-type]
        risk_level=str(adv["risk_level"]),
        notes=payload.notes,
        observed_at=datetime.now(timezone.utc),
    )
    db.add(obs)
    db.commit()
    db.refresh(obs)
    return {
        "id": obs.id,
        "deduplicated": False,
        "thi": obs.thi,
        "score": obs.score,
        "risk_level": obs.risk_level,
    }


@router.get("/alerts")
def list_and_check_alerts(
    species: str = Query("cow"),
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    """Monitor forecast THI for the farm, deduplicate alerts, and return alert history."""
    farm = _get_or_create_farm(db, x_farm_token)
    weather = fetch_weather_intelligence(
        lat=farm.lat, lon=farm.lon, location_name=farm.location_label, species=species
    )
    peak_thi = float(weather["peak_thi_24h"])  # type: ignore[arg-type]
    thi_lvl, _ = species_thi_level(peak_thi, species)
    if thi_lvl >= 2:
        risk_map = {2: "YELLOW", 3: "ORANGE", 4: "RED"}
        risk_lvl = risk_map.get(thi_lvl, "RED")
        existing_unack = (
            db.query(Alert)
            .filter(
                Alert.farm_id == farm.id,
                Alert.species == species,
                Alert.risk_level == risk_lvl,
                Alert.acknowledged.is_(False),
            )
            .first()
        )
        if not existing_unack:
            db.add(
                Alert(
                    farm_id=farm.id,
                    species=species,
                    peak_thi=peak_thi,
                    risk_level=risk_lvl,
                    message=(
                        f"Forecast peak THI {peak_thi:.1f} ({risk_lvl}) at {farm.location_label} "
                        f"for {species} in the next 24h."
                    ),
                )
            )
            db.commit()

    alerts = db.query(Alert).filter(Alert.farm_id == farm.id).order_by(Alert.id.desc()).all()
    return [
        {
            "id": a.id,
            "species": a.species,
            "peak_thi": a.peak_thi,
            "risk_level": a.risk_level,
            "message": a.message,
            "acknowledged": a.acknowledged,
            "created_at": a.created_at.isoformat() if a.created_at else "",
        }
        for a in alerts
    ]


@router.post("/alerts/{alert_id}/ack")
def acknowledge_alert(
    alert_id: int,
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Acknowledge a hyperlocal alert."""
    farm = _get_or_create_farm(db, x_farm_token)
    alert = db.query(Alert).filter(Alert.id == alert_id, Alert.farm_id == farm.id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found.")
    alert.acknowledged = True
    db.commit()
    return {"id": alert.id, "acknowledged": True}


@router.get("/marketplace")
def get_marketplace_listings(
    category: str = Query("All"),
    location: str = Query("All"),
    query: str = Query(""),
    max_distance_km: float = Query(50.0, ge=1.0, le=500.0),
    mask_contacts: bool = Query(True),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    """Return genuine DB listings + clearly labeled demonstration directory listings."""
    db_rows = (
        db.query(MarketplaceListing)
        .filter(MarketplaceListing.reported.is_(False))
        .order_by(MarketplaceListing.id.desc())
        .all()
    )
    combined: list[dict[str, object]] = []
    q_low = query.strip().lower()
    for row in db_rows:
        if category != "All" and row.category != category:
            continue
        if location not in ("All", "Custom") and row.location.lower() != location.lower():
            continue
        if row.distance_km > max_distance_km:
            continue
        items = json.loads(row.items_json or "[]")
        if q_low and q_low not in f"{row.name} {row.notes} {' '.join(items)}".lower():
            continue
        combined.append(
            {
                "id": f"db-{row.id}",
                "name": row.name,
                "category": row.category,
                "location": row.location,
                "distance_km": row.distance_km,
                "items": items,
                "role": row.role,
                "display_contact": mask_contact(row.contact) if mask_contacts else row.contact,
                "notes": row.notes,
                "is_demo": row.is_demo,
            }
        )

    demo_items = search_marketplace(
        category=category,
        location=location,
        query=query,
        max_distance_km=max_distance_km,
        mask_contacts=mask_contacts,
    )
    for item in demo_items:
        item["is_demo"] = True
        combined.append(item)
    return combined


@router.post("/marketplace")
def create_marketplace_listing(
    payload: MarketplaceCreateRequest,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Create a genuine farmer/supplier marketplace listing."""
    listing = MarketplaceListing(
        name=payload.name,
        category=payload.category,
        location=payload.location,
        distance_km=payload.distance_km,
        items_json=json.dumps(payload.items),
        role=payload.role,
        contact=payload.contact,
        notes=payload.notes,
        is_demo=False,
    )
    db.add(listing)
    db.commit()
    db.refresh(listing)
    return {"id": f"db-{listing.id}", "name": listing.name, "is_demo": False}


@router.post("/marketplace/{listing_id}/report")
def report_marketplace_listing(listing_id: str, db: Session = Depends(get_db)) -> dict[str, object]:
    """Flag a listing for review."""
    if listing_id.startswith("db-"):
        row_id = int(listing_id.replace("db-", ""))
        row = db.query(MarketplaceListing).filter(MarketplaceListing.id == row_id).first()
        if row:
            row.reported = True
            db.commit()
    return {"id": listing_id, "reported": True}


@router.get("/reports/csv")
def export_csv_report(
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> Response:
    """Download farm observations as CSV."""
    farm = _get_or_create_farm(db, x_farm_token)
    rows = (
        db.query(Observation)
        .filter(Observation.farm_id == farm.id)
        .order_by(Observation.id.desc())
        .all()
    )
    csv_text = build_csv_report(rows)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=heat_stress_report.csv"},
    )


@router.get("/reports/pdf")
def export_pdf_report(
    lang: str = Query("en"),
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> Response:
    """Download farm observations as a formatted PDF report."""
    farm = _get_or_create_farm(db, x_farm_token)
    rows = (
        db.query(Observation)
        .filter(Observation.farm_id == farm.id)
        .order_by(Observation.id.desc())
        .all()
    )
    pdf_bytes = build_pdf_report(
        farm_name=farm.name,
        location=farm.location_label,
        observations=rows,
        lang=lang,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=heat_stress_report.pdf"},
    )


@router.get("/reports/share")
def get_share_summaries(
    risk_level: str = Query("GREEN"),
    thi: float = Query(70.0),
    lang: str = Query("en"),
    x_farm_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Generate localized WhatsApp and SMS summaries."""
    farm = _get_or_create_farm(db, x_farm_token)
    return build_share_summary(farm_name=farm.name, risk_level=risk_level, thi=thi, lang=lang)


@router.post("/ai/ask")
def ask_ai_endpoint(payload: AiQuestionRequest) -> dict[str, object]:
    """Safe multilingual AI livestock assistant endpoint."""
    return answer_livestock_question(
        question=payload.question,
        species=payload.species,
        risk_level=payload.risk_level,
        thi=payload.thi,
        lang=payload.lang,
    )


@router.get("/thi/quick")
def quick_thi_endpoint(
    temp_c: float = Query(..., ge=-10.0, le=60.0),
    rh_pct: float = Query(..., ge=0.0, le=100.0),
    species: str = Query("cow"),
) -> dict[str, object]:
    """Quick species-aware THI calculation endpoint."""
    thi = round(calc_thi(temp_c, rh_pct), 2)
    lvl, label = species_thi_level(thi, species)
    return {"thi": thi, "level": lvl, "label": label, "species": species}
