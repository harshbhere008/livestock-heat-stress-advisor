"""Unit tests for advisory.messages."""

from __future__ import annotations

import pytest

from advisory.messages import (
    get_advice,
    get_required_core_keys,
    get_supported_languages,
    t,
)
from config.settings import VALID_RISK_LEVELS


@pytest.mark.parametrize("risk", VALID_RISK_LEVELS)
@pytest.mark.parametrize("lang", ["en", "hi", "mr", "gu", "ta", "te", "kn", "bn", "pa", "or"])
def test_get_advice_returns_non_empty_for_all_10_languages(risk: str, lang: str) -> None:
    """Every supported risk level and all 10 languages return a non-empty string."""
    advice = get_advice(risk, lang)
    assert isinstance(advice, str)
    assert len(advice.strip()) > 10


def test_every_message_id_exists_in_en_hi_mr() -> None:
    """Every message ID in English must also exist in Hindi and Marathi."""
    keys = get_required_core_keys()
    assert len(keys) >= 30
    for key in keys:
        en_val = t(key, "en")
        hi_val = t(key, "hi")
        mr_val = t(key, "mr")
        assert en_val and hi_val and mr_val
        if key not in ("app_title",):
            assert hi_val != key and mr_val != key


def test_all_10_languages_have_verdicts_playbook_and_vet_line() -> None:
    """All 10 languages have verdict sentences, 4 playbook steps, and vet-call line."""
    langs = get_supported_languages()
    assert len(langs) == 10
    required_partial_keys = (
        "verdict_GREEN",
        "verdict_YELLOW",
        "verdict_ORANGE",
        "verdict_RED",
        "playbook_step_1",
        "playbook_step_2",
        "playbook_step_3",
        "playbook_step_4",
        "call_vet_now",
    )
    for code in langs:
        for key in required_partial_keys:
            val = t(key, code)
            assert val != key and len(val.strip()) > 5


@pytest.mark.parametrize("risk", VALID_RISK_LEVELS)
def test_marathi_differs_from_english_and_is_valid_unicode(risk: str) -> None:
    """Marathi advice uses Devanagari Unicode and differs from English."""
    en_text = get_advice(risk, "en")
    mr_text = get_advice(risk, "mr")
    assert mr_text != en_text
    assert any("\u0900" <= ch <= "\u097f" for ch in mr_text)


def test_red_advice_mentions_veterinarian() -> None:
    """RED advice instructs the farmer to call a vet."""
    assert "vet" in get_advice("RED", "en").lower()


@pytest.mark.parametrize("risk", VALID_RISK_LEVELS)
def test_unknown_language_falls_back_to_english(risk: str) -> None:
    """Unsupported language codes fall back cleanly to English."""
    assert get_advice(risk, "fr") == get_advice(risk, "en")


@pytest.mark.parametrize("bad_risk", ["BLUE", "", "CRITICAL"])
def test_unknown_risk_raises_value_error(bad_risk: str) -> None:
    """Unknown risk levels raise ValueError."""
    with pytest.raises(ValueError, match="Unknown risk level"):
        get_advice(bad_risk, "en")
