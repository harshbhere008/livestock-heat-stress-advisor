"""Pure-Python herd aggregation and veterinary escalation report builder."""

from __future__ import annotations

import pandas as pd

from config.settings import (
    DEFAULT_MILK_PRICE_INR,
    DEFAULT_MILK_YIELD_L,
    RISK_GREEN,
    RISK_RED,
    RISK_YELLOW,
)


def _to_dataframe(records: list[dict[str, object]] | pd.DataFrame) -> pd.DataFrame:
    """Convert list of dicts or DataFrame into a normalized DataFrame."""
    if isinstance(records, pd.DataFrame):
        return records.copy()
    if not records:
        return pd.DataFrame()
    return pd.DataFrame(records)


def summarize_herd(
    records: list[dict[str, object]] | pd.DataFrame,
    *,
    milk_yield_l: float = DEFAULT_MILK_YIELD_L,
    milk_price_inr: float = DEFAULT_MILK_PRICE_INR,
) -> dict[str, float | int]:
    """Summarize herd risk counts, average THI, average milk drop %, and total daily loss."""
    df = _to_dataframe(records)
    if df.empty:
        return {
            "total_animals": 0,
            "green_count": 0,
            "yellow_count": 0,
            "red_count": 0,
            "avg_thi": 0.0,
            "avg_milk_drop_pct": 0.0,
            "total_daily_loss_inr": 0.0,
        }

    risk_col = "risk" if "risk" in df.columns else "risk_level"
    milk_col = "milk_drop_pct" if "milk_drop_pct" in df.columns else None

    green_count = int((df[risk_col] == RISK_GREEN).sum())
    yellow_count = int((df[risk_col] == RISK_YELLOW).sum())
    red_count = int((df[risk_col] == RISK_RED).sum())

    avg_thi = float(df["thi"].mean()) if "thi" in df.columns else 0.0
    avg_milk_drop = float(df[milk_col].mean()) if milk_col else 0.0

    if "daily_loss_inr" in df.columns:
        total_loss = float(df["daily_loss_inr"].sum())
    elif milk_col:
        total_loss = float(
            (milk_yield_l * (df[milk_col].astype(float) / 100.0) * milk_price_inr).sum()
        )
    else:
        total_loss = 0.0

    return {
        "total_animals": len(df),
        "green_count": green_count,
        "yellow_count": yellow_count,
        "red_count": red_count,
        "avg_thi": round(avg_thi, 2),
        "avg_milk_drop_pct": round(avg_milk_drop, 2),
        "total_daily_loss_inr": round(total_loss, 2),
    }


def build_vet_report(
    records: list[dict[str, object]] | pd.DataFrame,
    *,
    location: str = "Unspecified",
) -> str:
    """Build a plain-text veterinary escalation summary for RED-risk animals and THI trend."""
    df = _to_dataframe(records)
    summary = summarize_herd(df)

    lines = [
        "=== VETERINARY HEAT STRESS ESCALATION REPORT ===",
        f"Location: {location}",
        (
            f"Herd Summary: Total={summary['total_animals']} | "
            f"GREEN={summary['green_count']} | "
            f"YELLOW={summary['yellow_count']} | "
            f"RED={summary['red_count']}"
        ),
        (
            f"Average THI: {summary['avg_thi']} | "
            f"Est. Daily Milk Loss: INR {summary['total_daily_loss_inr']}"
        ),
    ]

    if df.empty:
        lines.append("No animal observations recorded yet.")
        return "\n".join(lines)

    if "thi" in df.columns:
        lines.append(f"THI Range: {df['thi'].min():.1f} to {df['thi'].max():.1f}")

    risk_col = "risk" if "risk" in df.columns else "risk_level"
    red_df = df[df[risk_col] == RISK_RED]
    if red_df.empty:
        lines.append("\nUrgent RED Animals: None at this time.")
    else:
        lines.append(f"\nUrgent RED Animals ({len(red_df)}):")
        for idx, row in red_df.iterrows():
            tag = row.get("animal_id") or f"Row-{idx}"
            species = row.get("species", "unknown")
            status = row.get("status", "N/A")
            thi_val = row.get("thi", "N/A")
            signs = row.get("signs_display") or row.get("signs") or "None"
            lines.append(f"- {tag} ({species}, {status}): THI={thi_val}, Signs={signs}")

    lines.append(
        "\nRecommended Urgent Actions: Move RED animals to deep shade, apply continuous "
        "fan/sprinkler cooling, offer cool electrolyte water, halt transport, and perform "
        "veterinary triage for persistent panting or fever (>40.5 C)."
    )
    return "\n".join(lines)
