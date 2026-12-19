"""Application constants, thresholds, locations, and API settings."""

from __future__ import annotations

from pathlib import Path

# --- Paths ---
PROJECT_ROOT = Path(__file__).resolve().parent.parent
OBSERVATIONS_DB_PATH = PROJECT_ROOT / "observations.db"

# --- Timezone & Locations ---
APP_TIMEZONE = "Asia/Kolkata"

LOCATIONS: dict[str, tuple[float, float]] = {
    "Nagpur": (21.1458, 79.0882),
    "Butibori": (20.9667, 78.9333),
}

DEFAULT_LOCATION = "Nagpur"

# --- Open-Meteo Weather API ---
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_PAST_DAYS = 1
WEATHER_FORECAST_DAYS = 2
WEATHER_HOURLY_PARAMS = "temperature_2m,relative_humidity_2m"
WEATHER_TIMEOUT_SECONDS = 10
WEATHER_CACHE_TTL_SECONDS = 1800  # 30 minutes
SAMPLE_HOURS = 72
FORECAST_LOOKAHEAD_HOURS = 24

# --- Temperature-Humidity Index (THI) Formula Constants ---
THI_FAHRENHEIT_SCALE = 1.8
THI_FAHRENHEIT_OFFSET = 32.0
THI_HUMIDITY_BASE = 0.55
THI_HUMIDITY_FACTOR = 0.0055
THI_DRY_OFFSET = 26.0

# --- THI Classification Thresholds (upper-exclusive bounds) ---
THI_NORMAL_MAX = 72.0
THI_MILD_MAX = 78.0
THI_MODERATE_MAX = 89.0
THI_SEVERE_MAX = 98.0

THI_LEVEL_LABELS: dict[int, str] = {
    0: "Normal",
    1: "Mild stress",
    2: "Moderate stress",
    3: "Severe stress",
    4: "Emergency",
}

EARLY_WARNING_MIN_THI_LEVEL = 2

# --- Physiological Indicator Thresholds (strictly greater than, sorted descending) ---
RESP_THRESHOLDS: tuple[tuple[float, int], ...] = (
    (80.0, 3),
    (60.0, 2),
    (40.0, 1),
)

BODY_TEMP_THRESHOLDS: tuple[tuple[float, int], ...] = (
    (40.5, 3),
    (39.7, 2),
    (39.3, 1),
)

FEED_DROP_THRESHOLDS: tuple[tuple[float, int], ...] = (
    (25.0, 2),
    (10.0, 1),
)

MILK_DROP_THRESHOLDS: tuple[tuple[float, int], ...] = (
    (20.0, 2),
    (10.0, 1),
)

# --- Risk Scoring & Override Rules ---
RISK_GREEN = "GREEN"
RISK_YELLOW = "YELLOW"
RISK_ORANGE = "ORANGE"
RISK_RED = "RED"
VALID_RISK_LEVELS: tuple[str, ...] = (RISK_GREEN, RISK_YELLOW, RISK_ORANGE, RISK_RED)

RISK_YELLOW_MIN_SCORE = 3
RISK_ORANGE_MIN_SCORE = 5
RISK_RED_MIN_SCORE = 7

OVERRIDE_RESP_THRESHOLD = 80.0
OVERRIDE_BODY_TEMP_THRESHOLD = 40.5
OVERRIDE_THI_LEVEL = 4

# --- Validation & UI Input Bounds ---
MIN_HUMIDITY = 0.0
MAX_HUMIDITY = 100.0
MIN_PERCENT = 0.0
MAX_PERCENT = 100.0

TEMP_MIN_C = -10.0
TEMP_MAX_C = 60.0
TEMP_DEFAULT_C = 32.0
RH_DEFAULT = 50.0

RESP_MIN = 0
RESP_MAX = 200
RESP_DEFAULT = 30

BODY_TEMP_MIN = 35.0
BODY_TEMP_MAX = 45.0
BODY_TEMP_DEFAULT = 38.5

FEED_DROP_MIN = 0
FEED_DROP_MAX = 100
FEED_DROP_DEFAULT = 0

MILK_DROP_MIN = 0
MILK_DROP_MAX = 100
MILK_DROP_DEFAULT = 0

# --- Advisory Languages ---
DEFAULT_LANGUAGE = "en"
SUPPORTED_LANGUAGES: dict[str, str] = {
    "en": "English",
    "hi": "हिंदी",
    "mr": "मराठी",
    "gu": "ગુજરાતી",
    "ta": "தமிழ்",
    "te": "తెలుగు",
    "kn": "ಕನ್ನಡ",
    "bn": "বাংলা",
    "pa": "ਪੰਜਾਬੀ",
    "or": "ଓଡ଼ିଆ",
}

# --- Phase 9: Species, Behavioral Signs, Water & Shelter ---
SUPPORTED_SPECIES: tuple[str, ...] = ("cow", "buffalo", "goat", "sheep", "poultry")

SPECIES_LABELS: dict[str, str] = {
    "cow": "Cow",
    "buffalo": "Buffalo",
    "goat": "Goat",
    "sheep": "Sheep",
    "poultry": "Poultry",
}

SPECIES_SIGNS: dict[str, tuple[str, ...]] = {
    "cow": (
        "panting",
        "drooling",
        "shade-seeking",
        "reduced feed",
        "reduced milk or eggs",
        "lethargy",
    ),
    "buffalo": (
        "panting",
        "drooling",
        "shade-seeking",
        "reduced feed",
        "reduced milk or eggs",
        "lethargy",
    ),
    "goat": (
        "panting",
        "drooling",
        "shade-seeking",
        "reduced feed",
        "reduced milk or eggs",
        "lethargy",
    ),
    "sheep": (
        "panting",
        "drooling",
        "shade-seeking",
        "reduced feed",
        "lethargy",
    ),
    "poultry": (
        "panting",
        "shade-seeking",
        "reduced feed",
        "reduced milk or eggs",
        "lethargy",
    ),
}

SIGN_LABELS: dict[str, str] = {
    "panting": "Panting / rapid open-mouth breathing",
    "drooling": "Excessive drooling",
    "shade-seeking": "Shade-seeking / crowding near water",
    "reduced feed": "Reduced feed intake",
    "reduced milk or eggs": "Reduced milk yield or egg production",
    "lethargy": "Lethargy / weakness",
}

WATER_ACCESS_POINTS: dict[str, int] = {
    "adequate": 0,
    "limited": 1,
    "none": 2,
}

SHELTER_POINTS: dict[str, int] = {
    "shaded and ventilated": 0,
    "partial": 1,
    "none": 2,
}

BEHAVIORAL_SIGN_POINT = 1

# --- Phase 10: Fertility Risk & Estrus Window ---
FERTILITY_MILD_THI_LEVEL = 1
FERTILITY_MOD_THI_LEVEL = 2
FERTILITY_CRITICAL_THI_LEVEL = 3
FERTILITY_HIGH_BODY_TEMP = 39.7
FERTILITY_MOD_BODY_TEMP = 39.3
FERTILITY_MOD_RESP_RATE = 60.0
ESTRUS_OPTIMAL_THI_MAX = 72.0
ESTRUS_LOOKAHEAD_HOURS = 72

CONCEPTION_DROP_LOW_PCT = 0.0
CONCEPTION_DROP_MOD_PCT = 15.0
CONCEPTION_DROP_HIGH_PCT = 30.0
CONCEPTION_DROP_CRITICAL_PCT = 45.0
CONCEPTION_DROP_EXTREME_PCT = 55.0

# --- Phase 10: Economic Loss & Species Profiles ---
DEFAULT_MILK_YIELD_L = 12.0
DEFAULT_MILK_PRICE_INR = 45.0
DAILY_FEED_COST_INR = 220.0
CONCEPTION_DROP_COST_INR = 3500.0
REPLACEMENT_COST_INR = 65000.0
DAYS_PER_MONTH = 30
DEFAULT_COOLING_COST_INR = 150.0

ECONOMIC_RECOVERY_RATE_BY_RISK: dict[str, float] = {
    "GREEN": 0.0,
    "YELLOW": 0.50,
    "ORANGE": 0.60,
    "RED": 0.70,
}

SPECIES_PROFILES: dict[str, dict[str, float | str]] = {
    "cow": {"label": "Cow (Dairy)", "thi_offset": 0.0, "baseline_yield_l": 12.0},
    "buffalo": {"label": "Buffalo", "thi_offset": 1.5, "baseline_yield_l": 9.0},
    "goat": {"label": "Goat", "thi_offset": -2.0, "baseline_yield_l": 2.5},
    "sheep": {"label": "Sheep", "thi_offset": -2.0, "baseline_yield_l": 1.0},
    "poultry": {"label": "Poultry", "thi_offset": 2.0, "baseline_yield_l": 0.0},
}

# --- Phase 12: Animal Physiological Status ---
ANIMAL_STATUSES: tuple[str, ...] = ("Lactating", "Pregnant", "Dry", "Heifer")

STATUS_FERTILITY_EXTRA_DROP: dict[str, float] = {
    "Pregnant": 10.0,
    "Lactating": 5.0,
    "Dry": 0.0,
    "Heifer": 0.0,
}

DEFAULT_VET_HELPLINE = "+91-1962"
