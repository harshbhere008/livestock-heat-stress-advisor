"""Multilingual advisory messages keyed by risk level."""

from __future__ import annotations

from config.settings import (
    DEFAULT_LANGUAGE,
    RISK_GREEN,
    RISK_ORANGE,
    RISK_RED,
    RISK_YELLOW,
    VALID_RISK_LEVELS,
)

ADVICE_MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        RISK_GREEN: ("Low risk. Keep clean cool water and shade ready."),
        RISK_YELLOW: ("Mild heat stress. Move to shade, give cool water, feed at cool hours."),
        RISK_ORANGE: ("Possible heat-stress signs. Cool with water and fans, call vet if needed."),
        RISK_RED: ("Urgent heat-stress signs! Cool now with water, do not move, call vet 1962."),
    },
    "mr": {
        RISK_GREEN: ("धोका कमी आहे. थंड पाणी व सावली नेहमी उपलब्ध ठेवा."),
        RISK_YELLOW: ("सौम्य उष्णतेचा ताण. सावलीत ठेवा, थंड पाणी द्या, सकाळी-संध्याकाळी चारा द्या."),
        RISK_ORANGE: ("उष्णतेच्या ताणाची शक्यता. पाणी व पंख्याने थंडावा द्या, गरज असल्यास पशुवैद्यक बोलवा."),
        RISK_RED: ("तातडीचे उष्णतेचे लक्षण! थंड पाण्याने भिजवा, जनावर हलवू नका, १९६२ वर पशुवैद्यक बोलवा."),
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
