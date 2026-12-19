"""Demo dataset loader populating 5 sample animals across GREEN/YELLOW/ORANGE/RED."""

from __future__ import annotations

from pathlib import Path

from config.settings import OBSERVATIONS_DB_PATH
from data.observation_log import save_observation

DEMO_ANIMALS: tuple[dict[str, object], ...] = (
    {
        "animal_id": "Cow-01 (DEMO)",
        "location": "Nagpur",
        "species": "cow",
        "status": "Lactating",
        "signs": [],
        "temp_c": 27.0,
        "rh_pct": 50.0,
        "thi": 74.3,
        "water_access": "adequate",
        "shelter": "shaded and ventilated",
        "score": 1,
        "risk": "GREEN",
        "milk_drop_pct": 0.0,
        "daily_loss_inr": 0.0,
    },
    {
        "animal_id": "Buffalo-02 (DEMO)",
        "location": "Nagpur",
        "species": "buffalo",
        "status": "Lactating",
        "signs": ["panting"],
        "temp_c": 34.0,
        "rh_pct": 55.0,
        "thi": 84.3,
        "water_access": "limited",
        "shelter": "shaded and ventilated",
        "score": 4,
        "risk": "YELLOW",
        "milk_drop_pct": 10.0,
        "daily_loss_inr": 40.5,
    },
    {
        "animal_id": "Cow-03 (DEMO)",
        "location": "Butibori",
        "species": "cow",
        "status": "Pregnant",
        "signs": ["panting", "reduced feed"],
        "temp_c": 37.5,
        "rh_pct": 55.0,
        "thi": 89.2,
        "water_access": "limited",
        "shelter": "partial",
        "score": 6,
        "risk": "ORANGE",
        "milk_drop_pct": 18.0,
        "daily_loss_inr": 97.2,
    },
    {
        "animal_id": "Goat-04 (DEMO)",
        "location": "Butibori",
        "species": "goat",
        "status": "Dry",
        "signs": ["shade-seeking"],
        "temp_c": 33.0,
        "rh_pct": 50.0,
        "thi": 82.2,
        "water_access": "adequate",
        "shelter": "partial",
        "score": 4,
        "risk": "YELLOW",
        "milk_drop_pct": 5.0,
        "daily_loss_inr": 5.6,
    },
    {
        "animal_id": "Cow-05 (DEMO)",
        "location": "Nagpur",
        "species": "cow",
        "status": "Lactating",
        "signs": ["panting", "drooling", "lethargy", "reduced milk or eggs"],
        "temp_c": 41.5,
        "rh_pct": 60.0,
        "thi": 96.1,
        "water_access": "none",
        "shelter": "none",
        "score": 11,
        "risk": "RED",
        "milk_drop_pct": 30.0,
        "daily_loss_inr": 162.0,
    },
)


def load_demo_observations(db_path: Path | str | None = None) -> list[dict[str, object]]:
    """Save 5 demo animal observations across GREEN/YELLOW/ORANGE/RED into SQLite."""
    target_db = OBSERVATIONS_DB_PATH if db_path is None else db_path
    loaded: list[dict[str, object]] = []
    for item in DEMO_ANIMALS:
        save_observation(
            location=str(item["location"]),
            species=str(item["species"]),
            signs=list(item["signs"]),  # type: ignore[arg-type]
            temp_c=float(item["temp_c"]),
            rh_pct=float(item["rh_pct"]),
            thi=float(item["thi"]),
            water_access=str(item["water_access"]),
            shelter=str(item["shelter"]),
            score=int(item["score"]),
            risk_level=str(item["risk"]),
            db_path=target_db,
        )
        loaded.append(dict(item))
    return loaded
