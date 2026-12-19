"""Multilingual advisory messages keyed by risk level."""

from __future__ import annotations

from config.settings import (
    DEFAULT_LANGUAGE,
    RISK_GREEN,
    RISK_RED,
    RISK_YELLOW,
    VALID_RISK_LEVELS,
)

ADVICE_MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        RISK_GREEN: (
            "Low heat stress risk. Maintain normal routine: ensure clean, cool drinking water "
            "and adequate shade are always available, and keep shed ventilation open."
        ),
        RISK_YELLOW: (
            "Moderate heat stress risk. Move animals to shaded, well-ventilated areas. "
            "Provide plenty of cool drinking water, shift feeding to cooler morning and evening "
            "hours, and turn on fans or foggers if available."
        ),
        RISK_RED: (
            "High / Emergency heat stress risk! Immediately move animals into deep shade, "
            "run fans and water sprinklers/mist cooling, wet the body (especially neck and flanks) "
            "with cool water, and offer cool water with electrolytes. "
            "Call a veterinarian immediately if panting or high fever persists."
        ),
    },
    "mr": {
        RISK_GREEN: (
            "उष्णतेचा ताण कमी आहे. नियमित व्यवस्थापन सुरू ठेवा: जनावरांना स्वच्छ व थंड पिण्याचे पाणी, "
            "पुरेशी सावली आणि गोठ्यात मोकळी हवा खेळती राहील याची खात्री करा."
        ),
        RISK_YELLOW: (
            "मध्यम उष्णतेचा ताण आहे. जनावरांना सावलीत आणि हवेशीर गोठ्यात ठेवा. "
            "भरपूर थंड पिण्याचे पाणी द्या, चारा व खुराक सकाळी किंवा संध्याकाळी थंड वेळेत द्या, "
            "आणि उपलब्ध असल्यास पंखे किंवा फॉगर सुरू करा."
        ),
        RISK_RED: (
            "अतिउच्च / आणीबाणीचा उष्णतेचा ताण! तात्काळ जनावरांना दाट सावलीत हलवा, "
            "पंखे आणि पाण्याचे फवारे/स्प्रिंकलर सुरू करा, मान व अंगावर थंड पाणी टाका आणि "
            "इलेक्ट्रोलाइट्ससह थंड पाणी द्या. धाप लागणे किंवा जास्त ताप कायम राहिल्यास "
            "तात्काळ पशुवैद्यकांचा सल्ला घ्या."
        ),
    },
}


def get_advice(risk: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Return practical heat-stress management advice for the given risk level and language."""
    normalized_risk = risk.strip().upper()
    if normalized_risk not in VALID_RISK_LEVELS:
        raise ValueError(f"Unknown risk level: {risk!r}. Expected one of {VALID_RISK_LEVELS}.")

    lang_messages = ADVICE_MESSAGES.get(lang.strip().lower(), ADVICE_MESSAGES[DEFAULT_LANGUAGE])
    return lang_messages[normalized_risk]
