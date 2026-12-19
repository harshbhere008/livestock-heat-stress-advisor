"""Unit tests for SQLite observation logging (data.observation_log)."""

from __future__ import annotations

from pathlib import Path

import pytest

from data.observation_log import load_observations, save_observation


def test_save_and_load_observation_round_trip(tmp_path: Path) -> None:
    """Saved observations can be loaded back with decoded signs."""
    db_file = tmp_path / "obs.db"
    row_id = save_observation(
        location="Nagpur",
        species="cow",
        signs=["panting", "shade-seeking"],
        temp_c=38.0,
        rh_pct=50.0,
        thi=88.74,
        water_access="limited",
        shelter="partial",
        score=6,
        risk_level="RED",
        obs_date="2026-05-10",
        db_path=db_file,
    )
    assert row_id == 1

    df = load_observations(db_path=db_file)
    assert len(df) == 1
    row = df.iloc[0]
    assert row["location"] == "Nagpur"
    assert row["species"] == "cow"
    assert row["signs_list"] == ["panting", "shade-seeking"]
    assert row["water_access"] == "limited"
    assert row["shelter"] == "partial"
    assert row["risk_level"] == "RED"
    assert row["date"] == "2026-05-10"


def test_load_observations_filters(tmp_path: Path) -> None:
    """Filters by species, risk_level, and date range work accurately."""
    db_file = tmp_path / "obs.db"
    save_observation(
        location="Nagpur",
        species="cow",
        signs=["panting"],
        temp_c=35.0,
        rh_pct=50.0,
        thi=84.5,
        water_access="adequate",
        shelter="shaded and ventilated",
        score=3,
        risk_level="YELLOW",
        obs_date="2026-05-01",
        db_path=db_file,
    )
    save_observation(
        location="Butibori",
        species="poultry",
        signs=["panting", "lethargy"],
        temp_c=41.0,
        rh_pct=55.0,
        thi=94.2,
        water_access="none",
        shelter="none",
        score=9,
        risk_level="RED",
        obs_date="2026-05-05",
        db_path=db_file,
    )

    assert len(load_observations(db_path=db_file, species="poultry")) == 1
    assert len(load_observations(db_path=db_file, risk_level="YELLOW")) == 1
    assert len(load_observations(db_path=db_file, start_date="2026-05-03")) == 1
    assert len(load_observations(db_path=db_file, end_date="2026-05-02")) == 1


@pytest.mark.parametrize(
    "overrides",
    [
        {"location": "   "},
        {"species": "camel"},
        {"signs": ["unknown-sign"]},
        {"temp_c": 100.0},
        {"rh_pct": 105.0},
        {"water_access": "infinite"},
        {"shelter": "underground"},
        {"score": -1},
        {"risk_level": "PURPLE"},
    ],
)
def test_save_observation_validation_errors(tmp_path: Path, overrides: dict) -> None:
    """Invalid observation fields raise ValueError."""
    base = {
        "location": "Nagpur",
        "species": "buffalo",
        "signs": ["panting"],
        "temp_c": 36.0,
        "rh_pct": 50.0,
        "thi": 85.8,
        "water_access": "adequate",
        "shelter": "partial",
        "score": 3,
        "risk_level": "YELLOW",
        "db_path": tmp_path / "obs.db",
    }
    base.update(overrides)
    with pytest.raises(ValueError):
        save_observation(**base)  # type: ignore[arg-type]
