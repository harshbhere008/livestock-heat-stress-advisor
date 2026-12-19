"""Unit tests for advisory.messages."""

from __future__ import annotations

import pytest

from advisory.messages import get_advice
from config.settings import VALID_RISK_LEVELS


@pytest.mark.parametrize("risk", VALID_RISK_LEVELS)
@pytest.mark.parametrize("lang", ["en", "mr"])
def test_get_advice_returns_non_empty(risk: str, lang: str) -> None:
    """Every supported risk level and language returns a non-empty string."""
    advice = get_advice(risk, lang)
    assert isinstance(advice, str)
    assert len(advice.strip()) > 20


@pytest.mark.parametrize("risk", VALID_RISK_LEVELS)
def test_marathi_differs_from_english_and_is_valid_unicode(risk: str) -> None:
    """Marathi advice uses Devanagari Unicode and differs from English."""
    en_text = get_advice(risk, "en")
    mr_text = get_advice(risk, "mr")
    assert mr_text != en_text
    assert any("\u0900" <= ch <= "\u097f" for ch in mr_text)


def test_red_advice_mentions_veterinarian() -> None:
    """RED advice instructs the farmer to call a veterinarian."""
    assert "veterinarian" in get_advice("RED", "en").lower()


@pytest.mark.parametrize("risk", VALID_RISK_LEVELS)
def test_unknown_language_falls_back_to_english(risk: str) -> None:
    """Unsupported language codes fall back cleanly to English."""
    assert get_advice(risk, "fr") == get_advice(risk, "en")


@pytest.mark.parametrize("bad_risk", ["BLUE", "", "CRITICAL"])
def test_unknown_risk_raises_value_error(bad_risk: str) -> None:
    """Unknown risk levels raise ValueError."""
    with pytest.raises(ValueError, match="Unknown risk level"):
        get_advice(bad_risk, "en")
