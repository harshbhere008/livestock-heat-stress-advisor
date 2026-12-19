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


UI_TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "tab_advisory": "Live Advisory",
        "tab_history": "Observation Log & Herd",
        "tab_marketplace": "Marketplace & Relief",
        "fertility_header": "Fertility & Conception Outlook",
        "economics_header": "Economic Loss & Cooling ROI",
        "herd_header": "Herd Summary & Vet Escalation",
        "vet_escalation_red": (
            "URGENT VET ESCALATION: Contact veterinarian immediately (Helpline 1962). "
            "Do not transport RED-zone animals."
        ),
        "playbook_header": "Action Playbook",
        "cat_fodder": "Fodder & Feed Sellers",
        "cat_cooling": "Cooling & Equipment Buyers/Sellers",
        "cat_vet": "Veterinary & AI Services",
        "cat_livestock": "Livestock Buyer/Seller Market",
        "cat_milk": "Milk Chilling / Collection Buyers",
    },
    "mr": {
        "tab_advisory": "थेट सल्ला",
        "tab_history": "नोंद इतिहास व कळप",
        "tab_marketplace": "बाजारपेठ व मदत",
        "fertility_header": "प्रजनन क्षमता व गर्भधारणा धोका",
        "economics_header": "आर्थिक नुकसान व थंडावा गुंतवणूक परतावा",
        "herd_header": "कळप सारांश व पशुवैद्यकीय अहवाल",
        "vet_escalation_red": (
            "तातडीचा पशुवैद्यकीय सल्ला: तात्काळ पशुवैद्यकांशी संपर्क साधा (हेल्पलाइन १९६२). "
            "लाल श्रेणीतील जनावरांची वाहतूक करू नका."
        ),
        "playbook_header": "कृती आराखडा",
        "cat_fodder": "चारा व पशुखाद्य विक्रेते",
        "cat_cooling": "थंडावा व उपकरणे खरेदी/विक्री",
        "cat_vet": "पशुवैद्यकीय व कृत्रिम रेतन सेवा",
        "cat_livestock": "पशुधन खरेदी/विक्री बाजार",
        "cat_milk": "दूध शीतकरण व संकलन केंद्रे",
    },
}

FERTILITY_ADVICE: dict[str, dict[str, str]] = {
    "en": {
        "Low": "Normal breeding and AI schedule is safe under current thermal load.",
        "Moderate": "Schedule AI during cooler early-morning or evening hours and monitor estrus.",
        "High": "Avoid daytime AI; shift to night/early-morning AI and supplement antioxidants.",
        "Critical": "Defer AI until THI < 72; provide immediate cooling and electrolytes.",
    },
    "mr": {
        "Low": "सध्याच्या हवामानात नियमित प्रजनन व कृत्रिम रेतन (AI) सुरक्षित आहे.",
        "Moderate": "कृत्रिम रेतन सकाळी लवकर किंवा संध्याकाळी थंड वेळेत करा आणि माजावर लक्ष ठेवा.",
        "High": "दुपारच्या उन्हात AI टाळा; रात्री किंवा पहाटे AI करा आणि अँटिऑक्सिडंट्स द्या.",
        "Critical": "THI ७२ च्या खाली येईपर्यंत AI पुढे ढकला; तात्काळ थंडावा व इलेक्ट्रोलाइट्स द्या.",
    },
}


def get_ui_text(key: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Return a localized UI string with fallback to English."""
    lang_map = UI_TRANSLATIONS.get(lang.strip().lower(), UI_TRANSLATIONS[DEFAULT_LANGUAGE])
    return lang_map.get(key, UI_TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key))


def get_fertility_advice(risk_band: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Return localized fertility/breeding advice for Low/Moderate/High/Critical."""
    lang_map = FERTILITY_ADVICE.get(lang.strip().lower(), FERTILITY_ADVICE[DEFAULT_LANGUAGE])
    if risk_band not in lang_map:
        raise ValueError(f"Unknown fertility risk_band: {risk_band!r}.")
    return lang_map[risk_band]


def get_vet_escalation_message(lang: str = DEFAULT_LANGUAGE) -> str:
    """Return localized urgent veterinary escalation message."""
    return get_ui_text("vet_escalation_red", lang)
