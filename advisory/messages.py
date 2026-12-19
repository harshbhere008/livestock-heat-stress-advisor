"""Multilingual advisory and UI translation loader backed by translations.json."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from config.settings import DEFAULT_LANGUAGE, VALID_RISK_LEVELS

TRANSLATIONS_PATH = Path(__file__).resolve().parent / "translations.json"


@lru_cache(maxsize=1)
def _load_translations() -> dict[str, dict[str, object]]:
    """Load and cache all translations from translations.json."""
    with TRANSLATIONS_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def get_supported_languages() -> dict[str, dict[str, str]]:
    """Return metadata (native name and BCP-47 code) for all 10 supported languages."""
    data = _load_translations()
    return dict(data["languages"])  # type: ignore[arg-type]


def t(key: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Look up a message ID in translations.json, falling back to Hindi/English."""
    data = _load_translations()
    code = lang.strip().lower()
    lang_map = data.get(code)
    if isinstance(lang_map, dict) and key in lang_map:
        return str(lang_map[key])

    # For Indic languages with partial translations, fall back to English (or Hindi if present)
    en_map = data.get(DEFAULT_LANGUAGE, {})
    if isinstance(en_map, dict) and key in en_map:
        return str(en_map[key])
    return key


def get_advice(risk: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Return practical heat-stress management advice for the given risk level and language."""
    normalized_risk = risk.strip().upper()
    if normalized_risk not in VALID_RISK_LEVELS:
        raise ValueError(f"Unknown risk level: {risk!r}. Expected one of {VALID_RISK_LEVELS}.")
    return t(f"verdict_{normalized_risk}", lang)


def get_ui_text(key: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Return a localized UI string with fallback to English."""
    return t(key, lang)


def get_fertility_advice(risk_band: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Return localized fertility/breeding advice for Low/Moderate/High/Critical."""
    valid_bands = ("Low", "Moderate", "High", "Critical")
    if risk_band not in valid_bands:
        raise ValueError(f"Unknown fertility risk_band: {risk_band!r}.")
    return t(f"fertility_{risk_band}", lang)


def get_vet_escalation_message(lang: str = DEFAULT_LANGUAGE) -> str:
    """Return localized urgent veterinary escalation message."""
    return t("vet_escalation_red", lang)


def get_required_core_keys() -> tuple[str, ...]:
    """Return the core message IDs expected for English, Hindi, and Marathi."""
    data = _load_translations()
    en_map = data[DEFAULT_LANGUAGE]
    return tuple(en_map.keys())
