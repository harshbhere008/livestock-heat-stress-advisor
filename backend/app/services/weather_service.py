"""Weather intelligence service exposing live/cached/demo metadata and 24h/72h forecasts."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from backend.app.engines.thi_species import species_thi_level
from core.thi import calc_thi
from data.sample_data import generate_sample_data
from data.weather_api import WeatherAPIError, get_weather, load_last_cached_weather


def fetch_weather_intelligence(
    *,
    lat: float,
    lon: float,
    location_name: str = "Custom",
    species: str = "cow",
) -> dict[str, object]:
    """Fetch 24h/72h hourly & daily weather with explicit LIVE/CACHED/DEMO freshness status."""
    now_utc = datetime.now(timezone.utc)
    status = "LIVE"
    source_name = "Open-Meteo Forecast API"
    freshness = "Live (fetched just now)"
    warning: str | None = None

    try:
        df = get_weather(lat, lon)
    except WeatherAPIError as exc:
        cached = load_last_cached_weather()
        if cached is not None:
            df, saved_at = cached
            status = "CACHED"
            source_name = "Open-Meteo (Local Cache)"
            freshness = f"Cached at {saved_at}"
            warning = f"Live weather unavailable; showing cached data from {saved_at}."
        else:
            df = generate_sample_data()
            status = "DEMO"
            source_name = "Offline Synthetic Summer Model (Demo)"
            freshness = "Simulated fallback (not live weather)"
            warning = f"Offline mode ({exc}); showing synthetic demonstration weather."

    work = df.copy()
    work["thi"] = [round(calc_thi(float(t), float(h)), 2) for t, h in zip(work["temp"], work["rh"])]
    work["risk_level"] = [
        {0: "GREEN", 1: "YELLOW", 2: "YELLOW", 3: "ORANGE", 4: "RED"}[
            species_thi_level(float(thi), species)[0]
        ]
        for thi in work["thi"]
    ]

    now_local = pd.Timestamp.now(tz="Asia/Kolkata").floor("h")
    past_or_now = work[work["time"] <= now_local]
    current_row = past_or_now.iloc[-1] if not past_or_now.empty else work.iloc[0]

    future_24 = work[
        (work["time"] > current_row["time"])
        & (work["time"] <= current_row["time"] + pd.Timedelta(hours=24))
    ]
    future_72 = work[work["time"] >= current_row["time"]].head(72)

    hourly_records = [
        {
            "time": row.time.isoformat(),
            "temp_c": round(float(row.temp), 1),
            "rh_pct": round(float(row.rh), 1),
            "thi": float(row.thi),
            "risk_level": str(row.risk_level),
        }
        for row in future_72.itertuples(index=False)
    ]

    # Daily summary
    work["date_str"] = work["time"].dt.strftime("%Y-%m-%d")
    daily_groups = work.groupby("date_str", as_index=False).agg(
        min_temp=("temp", "min"),
        max_temp=("temp", "max"),
        avg_rh=("rh", "mean"),
        peak_thi=("thi", "max"),
    )
    daily_records = [
        {
            "date": str(r.date_str),
            "min_temp_c": round(float(r.min_temp), 1),
            "max_temp_c": round(float(r.max_temp), 1),
            "avg_rh_pct": round(float(r.avg_rh), 1),
            "peak_thi": round(float(r.peak_thi), 2),
        }
        for r in daily_groups.itertuples(index=False)
    ]

    peak_24 = float(future_24["thi"].max()) if not future_24.empty else float(current_row["thi"])
    peak_72 = float(future_72["thi"].max()) if not future_72.empty else float(current_row["thi"])

    return {
        "source": source_name,
        "status": status,
        "location": location_name,
        "lat": lat,
        "lon": lon,
        "timestamp": now_utc.isoformat(timespec="seconds"),
        "freshness": freshness,
        "warning": warning,
        "current": {
            "time": current_row["time"].isoformat(),
            "temp_c": round(float(current_row["temp"]), 1),
            "rh_pct": round(float(current_row["rh"]), 1),
            "thi": float(current_row["thi"]),
            "risk_level": str(current_row["risk_level"]),
        },
        "peak_thi_24h": round(peak_24, 2),
        "peak_thi_72h": round(peak_72, 2),
        "hourly_72h": hourly_records,
        "daily": daily_records,
    }
