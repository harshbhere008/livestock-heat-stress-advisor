# Project Audit — Livestock Heat Stress Advisory (PS-19)

**Date:** 2026-12-19  
**Audited Path:** `C:\Users\Computer HuB\.gemini\antigravity\scratch\livestock-heat-stress-advisor`  
**Backup Path:** `C:\Users\Computer HuB\.gemini\antigravity\scratch\livestock-heat-stress-advisor-backup`

## 1. Current Architecture Summary

The existing v1 application is a Python 3.13 + Streamlit prototype organized into 6 packages:
- `config/settings.py`: Single source of truth for THI constants, physiological thresholds, 4-level risk cutoffs (`GREEN`/`YELLOW`/`ORANGE`/`RED`), species profiles, economic assumptions, and locations (Nagpur, Butibori).
- `core/`: Pure-Python domain logic with **zero** Streamlit imports (96% unit-test coverage across 270 statements):
  - `thi.py`: `calc_thi(temp_c, rh)`, `thi_level(thi)`
  - `physiology.py`: `physio_points(resp, body_temp, feed_drop, milk_drop)`
  - `risk.py`: `assess_heat_stress(...)`, `final_risk(...)`, `env_management_points(...)`
  - `fertility.py`: `fertility_risk(...)`, `estrus_alert_window(...)`
  - `economics.py`: `estimate_loss(...)`, `intervention_roi(...)`
  - `herd.py`: `summarize_herd(...)`, `build_vet_report(...)`
- `data/`:
  - `weather_api.py`: Open-Meteo client with 10s timeout, 30-min memory cache, and `.weather_cache.json` disk fallback.
  - `sample_data.py`: 72-hour synthetic hot-summer generator.
  - `sensor_interface.py`: Unified `get_readings_with_status()` supporting `weather`, `sample`, `manual`, `esp32_sim`, CSV upload (`parse_csv_readings`), and `parse_esp32_payload()`.
  - `observation_log.py`: SQLite (`observations.db`) CRUD with input validation and filtering.
  - `marketplace.py`: Local directory (10 sample listings across 5 categories) with contact masking, emergency matching, and ethical transport check.
  - `demo_data.py`: 5-animal demo loader across `GREEN`/`YELLOW`/`ORANGE`/`RED`.
- `advisory/`:
  - `translations.json` + `messages.py`: 10-language dictionary (`en`, `hi`, `mr` full; `gu`, `ta`, `te`, `kn`, `bn`, `pa`, `or` partial).
- `ui/` + `app.py` + `styles.py`: Streamlit 7-tab interface.
- `tests/`: 208 offline tests + 1 `@pytest.mark.live` test passing.

## 2. Reusable Assets vs. Migration Targets

- **Preserve & Reuse Directly**: `config/settings.py`, `core/*`, `data/*`, `advisory/translations.json`, `advisory/messages.py`, and all unit tests in `tests/`.
- **Migrate to Production Full-Stack**:
  - Wrap `core/`, `data/`, and `advisory/` in a **FastAPI** backend (`backend/app/`) with Pydantic schemas, PostgreSQL/SQLite persistence, farm-level auth/isolation, rate limiting, CORS, and `/health` endpoint.
  - Build a **React + TypeScript + Vite + Tailwind CSS** PWA frontend (`frontend/`) with client-side i18n, IndexedDB offline sync, responsive mobile-first navigation, and Web Speech API voice support with fallbacks.
