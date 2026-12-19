"""SQLite persistence and query helpers for farmer observation logs."""

from __future__ import annotations

import json
import math
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from config.settings import (
    APP_TIMEZONE,
    MAX_HUMIDITY,
    MIN_HUMIDITY,
    OBSERVATIONS_DB_PATH,
    SHELTER_POINTS,
    SIGN_LABELS,
    SUPPORTED_SPECIES,
    TEMP_MAX_C,
    TEMP_MIN_C,
    VALID_RISK_LEVELS,
    WATER_ACCESS_POINTS,
)


def init_db(db_path: Path | str = OBSERVATIONS_DB_PATH) -> None:
    """Create the observations SQLite table if it does not already exist."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as conn:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS observations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    date TEXT NOT NULL,
                    location TEXT NOT NULL,
                    species TEXT NOT NULL,
                    signs TEXT NOT NULL,
                    temp_c REAL NOT NULL,
                    rh_pct REAL NOT NULL,
                    thi REAL NOT NULL,
                    water_access TEXT NOT NULL,
                    shelter TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    risk_level TEXT NOT NULL
                )
                """
            )


def _validate_observation(
    *,
    location: str,
    species: str,
    signs: list[str],
    temp_c: float,
    rh_pct: float,
    thi: float,
    water_access: str,
    shelter: str,
    score: int,
    risk_level: str,
) -> None:
    """Validate all observation fields before inserting into SQLite."""
    if not isinstance(location, str) or not location.strip():
        raise ValueError("Location must be a non-empty string.")
    if species not in SUPPORTED_SPECIES:
        raise ValueError(f"Unsupported species {species!r}. Expected one of {SUPPORTED_SPECIES}.")
    for sign in signs:
        if sign not in SIGN_LABELS:
            raise ValueError(f"Unknown sign {sign!r}. Expected one of {tuple(SIGN_LABELS)}.")
    if not math.isfinite(temp_c) or temp_c < TEMP_MIN_C or temp_c > TEMP_MAX_C:
        raise ValueError(f"Temperature must be between {TEMP_MIN_C} and {TEMP_MAX_C} °C.")
    if not math.isfinite(rh_pct) or rh_pct < MIN_HUMIDITY or rh_pct > MAX_HUMIDITY:
        raise ValueError(f"Humidity must be between {MIN_HUMIDITY} and {MAX_HUMIDITY}%.")
    if not math.isfinite(thi):
        raise ValueError(f"THI must be finite, got {thi!r}.")
    if water_access not in WATER_ACCESS_POINTS:
        raise ValueError(f"Invalid water_access {water_access!r}.")
    if shelter not in SHELTER_POINTS:
        raise ValueError(f"Invalid shelter {shelter!r}.")
    if score < 0:
        raise ValueError(f"Score must be non-negative, got {score!r}.")
    if risk_level not in VALID_RISK_LEVELS:
        raise ValueError(f"Invalid risk_level {risk_level!r}.")


def save_observation(
    *,
    location: str,
    species: str,
    signs: list[str],
    temp_c: float,
    rh_pct: float,
    thi: float,
    water_access: str,
    shelter: str,
    score: int,
    risk_level: str,
    obs_date: str | None = None,
    db_path: Path | str = OBSERVATIONS_DB_PATH,
) -> int:
    """Validate and save one farmer observation to SQLite, returning the new row ID."""
    _validate_observation(
        location=location,
        species=species,
        signs=signs,
        temp_c=temp_c,
        rh_pct=rh_pct,
        thi=thi,
        water_access=water_access,
        shelter=shelter,
        score=score,
        risk_level=risk_level,
    )
    init_db(db_path)

    now = pd.Timestamp.now(tz=APP_TIMEZONE)
    created_at = now.isoformat(timespec="seconds")
    date_str = obs_date if obs_date is not None else now.strftime("%Y-%m-%d")

    with closing(sqlite3.connect(Path(db_path))) as conn:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO observations (
                    created_at, date, location, species, signs,
                    temp_c, rh_pct, thi, water_access, shelter, score, risk_level
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    created_at,
                    date_str,
                    location.strip(),
                    species,
                    json.dumps(list(signs)),
                    round(float(temp_c), 2),
                    round(float(rh_pct), 2),
                    round(float(thi), 2),
                    water_access,
                    shelter,
                    int(score),
                    risk_level,
                ),
            )
            return int(cursor.lastrowid or 0)


def load_observations(
    db_path: Path | str = OBSERVATIONS_DB_PATH,
    *,
    species: str | None = None,
    risk_level: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Load observation logs from SQLite with optional species, risk, and date filters."""
    init_db(db_path)
    query = "SELECT * FROM observations WHERE 1=1"
    params: list[object] = []

    if species and species != "All":
        query += " AND species = ?"
        params.append(species)
    if risk_level and risk_level != "All":
        query += " AND risk_level = ?"
        params.append(risk_level)
    if start_date:
        query += " AND date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND date <= ?"
        params.append(end_date)

    query += " ORDER BY id DESC"

    with closing(sqlite3.connect(Path(db_path))) as conn:
        df = pd.read_sql_query(query, conn, params=params)

    if not df.empty:
        df["signs_list"] = df["signs"].apply(json.loads)
        df["signs_display"] = df["signs_list"].apply(
            lambda items: ", ".join(items) if items else "None"
        )
    else:
        df["signs_list"] = pd.Series(dtype="object")
        df["signs_display"] = pd.Series(dtype="object")

    return df
