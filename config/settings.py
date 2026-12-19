"""Application constants, thresholds, locations, and API settings."""

from __future__ import annotations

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
RISK_RED = "RED"
VALID_RISK_LEVELS: tuple[str, ...] = (RISK_GREEN, RISK_YELLOW, RISK_RED)

RISK_YELLOW_MIN_SCORE = 3
RISK_RED_MIN_SCORE = 6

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
    "mr": "मराठी (Marathi)",
}
