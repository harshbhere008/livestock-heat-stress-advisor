"""Pydantic v2 request and response schemas for the REST API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

SpeciesType = Literal["cow", "buffalo", "goat", "sheep", "poultry"]
RiskType = Literal["GREEN", "YELLOW", "ORANGE", "RED"]
LangType = Literal["en", "hi", "mr"]


class AdvisoryRequest(BaseModel):
    """Input payload for unified species-aware heat-stress advisory."""

    temp_c: float = Field(..., ge=-10.0, le=60.0)
    rh_pct: float = Field(..., ge=0.0, le=100.0)
    species: SpeciesType = "cow"
    status: Literal["Lactating", "Pregnant", "Dry", "Heifer"] = "Lactating"
    resp_rate: float = Field(30.0, ge=0.0, le=200.0)
    body_temp_c: float = Field(38.5, ge=35.0, le=45.0)
    feed_drop_pct: float = Field(0.0, ge=0.0, le=100.0)
    milk_drop_pct: float = Field(0.0, ge=0.0, le=100.0)
    water_access: Literal["adequate", "limited", "none"] = "adequate"
    shelter: Literal["shaded and ventilated", "partial", "none"] = "shaded and ventilated"
    signs: list[str] = Field(default_factory=list)
    lang: LangType = "en"


class EconomicsRequest(BaseModel):
    """Input payload for economic loss & cooling ROI calculator."""

    species: SpeciesType = "cow"
    milk_yield_l: float = Field(12.0, ge=0.0, le=100.0)
    milk_price_inr: float = Field(45.0, ge=0.0, le=500.0)
    feed_drop_pct: float = Field(10.0, ge=0.0, le=100.0)
    milk_drop_pct: float = Field(15.0, ge=0.0, le=100.0)
    thi_level: int = Field(2, ge=0, le=4)
    cooling_cost_inr: float = Field(150.0, ge=0.0, le=50000.0)
    operating_cost_inr: float = Field(30.0, ge=0.0, le=10000.0)
    days: int = Field(1, ge=1, le=365)


class FarmCreateRequest(BaseModel):
    """Create a farm location for hyperlocal monitoring and farm-level isolation."""

    name: str = Field(..., min_length=2, max_length=120)
    location_label: str = Field(..., min_length=2, max_length=120)
    lat: float = Field(..., ge=-90.0, le=90.0)
    lon: float = Field(..., ge=-180.0, le=180.0)


class AnimalCreateRequest(BaseModel):
    """Register an animal or herd group under a farm."""

    tag_id: str = Field(..., min_length=1, max_length=64)
    species: SpeciesType
    breed: str = Field("Mixed", max_length=64)
    age_years: float = Field(3.0, ge=0.0, le=40.0)
    herd_size: int = Field(1, ge=1, le=10000)
    baseline_milk_l: float = Field(0.0, ge=0.0, le=100.0)
    status: Literal["Lactating", "Pregnant", "Dry", "Heifer"] = "Lactating"


class ObservationCreateRequest(BaseModel):
    """Create or sync a farmer observation record."""

    client_sync_id: str | None = Field(None, max_length=64)
    animal_tag: str = Field("Herd-01", max_length=64)
    species: SpeciesType = "cow"
    status: Literal["Lactating", "Pregnant", "Dry", "Heifer"] = "Lactating"
    signs: list[str] = Field(default_factory=list)
    temp_c: float = Field(..., ge=-10.0, le=60.0)
    rh_pct: float = Field(..., ge=0.0, le=100.0)
    water_access: Literal["adequate", "limited", "none"] = "adequate"
    shelter: Literal["shaded and ventilated", "partial", "none"] = "shaded and ventilated"
    resp_rate: float = Field(30.0, ge=0.0, le=200.0)
    body_temp_c: float = Field(38.5, ge=35.0, le=45.0)
    feed_drop_pct: float = Field(0.0, ge=0.0, le=100.0)
    milk_drop_pct: float = Field(0.0, ge=0.0, le=100.0)
    notes: str = Field("", max_length=500)


class MarketplaceCreateRequest(BaseModel):
    """Create a genuine farmer/supplier marketplace listing."""

    name: str = Field(..., min_length=2, max_length=120)
    category: str = Field(..., min_length=2, max_length=80)
    location: str = Field(..., min_length=2, max_length=80)
    distance_km: float = Field(5.0, ge=0.0, le=500.0)
    items: list[str] = Field(default_factory=list)
    role: str = Field("Seller", max_length=48)
    contact: str = Field(..., min_length=6, max_length=32)
    notes: str = Field("", max_length=400)


class AiQuestionRequest(BaseModel):
    """Request payload for the safe multilingual AI livestock assistant."""

    question: str = Field(..., min_length=1, max_length=500)
    species: SpeciesType = "cow"
    risk_level: RiskType = "GREEN"
    thi: float = Field(70.0, ge=0.0, le=150.0)
    lang: LangType = "en"
