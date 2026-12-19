# Livestock Heat Stress Advisory

A software-only Streamlit decision-support app that combines live weather forecasts (or manual readings) with farmer-entered physiological indicators to assess dairy cattle heat stress using the Temperature-Humidity Index (THI) and deliver actionable advice in English and Marathi.

## Features

- **Real-time & Forecast THI**: Fetches hourly temperature and relative humidity from Open-Meteo (`Asia/Kolkata`) with a 30-minute cache and automatic offline sample-data fallback.
- **Early Warning Alerts**: Warns farmers when forecast THI in the next 24 hours reaches Moderate stress or worse while current conditions are lower.
- **Physiological Scoring & Safety Overrides**: Scores respiration rate, body temperature, feed intake drop, milk yield drop, water access, shelter quality, and species-specific behavioral signs, with automatic `RED` overrides for critical thresholds.
- **Fertility & Economic Loss Engine**: Estimates conception-rate drop by physiological status (Pregnant/Lactating/Dry/Heifer), detects cool-hour (`THI < 72`) AI windows, and calculates daily/monthly milk revenue loss (INR) and cooling ROI.
- **Herd Log & Vet Escalation**: Saves observations per Animal ID to SQLite (`observations.db`), summarizes herd `GREEN/YELLOW/RED` counts, and exports a plain-text Veterinary Escalation Report.
- **Privacy-Conscious Marketplace & Relief**: Connects farmers to local fodder/feed sellers, cooling equipment, veterinary/AI services, milk chillers, and livestock markets with masked contacts and ethical transport blocks on `RED` risk.
- **ESP32/DHT22 Sensor Simulator**: Built-in hardware payload parser (`parse_esp32_payload`) and demo stream simulator (`simulate_dht22_esp32_readings`) ready for real ESP32+DHT22 integration.
- **Multilingual Advisory & Playbook**: Dynamic Action Playbook and advice in 10 Indian languages (`en`, `hi`, `mr`, `gu`, `ta`, `te`, `kn`, `bn`, `pa`, `or`), plus judge-friendly Demo Scenarios.
  > **Note:** Translations must be checked by native speakers / vet staff before field use.

## Folder Structure

```text
livestock-heat-stress-advisor/
  app.py                    # Streamlit entry point (wires modules together)
  requirements.txt          # Runtime dependencies
  requirements-dev.txt      # Test and lint dependencies
  pyproject.toml            # Ruff and pytest configuration
  config/settings.py        # Single source of truth for constants & thresholds
  core/
    thi.py                  # calc_thi(), thi_level()
    physiology.py           # physio_points()
    risk.py                 # final_risk()
  data/
    weather_api.py          # Open-Meteo client with timeout & 30-min cache
    sample_data.py          # 72-hour offline summer fallback generator
    sensor_interface.py     # Unified data-source interface + DHT22/ESP32 stub
  advisory/messages.py      # English and Marathi advice per risk level
  ui/
    sidebar.py              # Language, location, manual weather controls
    components.py           # Metrics, early warning, THI chart, inputs, risk banner
    history.py              # Session-state history table and CSV download
  tests/                    # Unit, data-layer, advisory, and AppTest UI tests
  docs/
    architecture.md         # Mermaid data-flow diagram
    references.md           # Threshold/formula citation checklist (TODOs)
    screenshots/            # Verified UI screenshots (Scenarios A, B, C)
```

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
```

## Running the App

```powershell
streamlit run app.py
```

## Running Tests & Linter

```powershell
pytest -q
pytest -q --cov=core --cov-report=term-missing
ruff check .
ruff format --check .
```

## Future DHT22 / ESP32 Hardware Upgrade

All environmental data enters through `get_readings()` / `get_readings_with_status()` in `data/sensor_interface.py`, which already includes `parse_esp32_payload()` and `simulate_dht22_esp32_readings()`.

Expected ESP32 JSON payload schema:
```json
{
  "device_id": "ESP32-SHED-01",
  "temp_c": 37.5,
  "rh": 55.0,
  "resp_rate": 62.0,
  "body_temp_c": 39.8,
  "timestamp": "2026-05-10T14:00:00+05:30"
}
```

To connect physical hardware without touching `core/` or `ui/`:
1. Implement `_read_dht22_esp32_stub()` in `data/sensor_interface.py` to read payloads via `pyserial`, HTTP, or MQTT and validate them with `parse_esp32_payload()`.
2. Return a `pandas.DataFrame` with columns `["time", "temp", "rh"]` (`datetime64[ns, Asia/Kolkata]`, `float64`, `float64`).
3. Select `source="sensor"` in `app.py`.

## Limitations

- Thresholds are calibrated for dairy cattle and may vary by breed, age, and lactation stage.
- Currently relies on weather API data and farmer-entered observations rather than live on-farm sensors.
- This is a decision-support tool and does not replace a qualified veterinarian.

## Screenshots

- **Scenario A (GREEN)**: [docs/screenshots/scenario_a_green.png](docs/screenshots/scenario_a_green.png)
- **Scenario B (YELLOW)**: [docs/screenshots/scenario_b_yellow.png](docs/screenshots/scenario_b_yellow.png)
- **Scenario C (RED)**: [docs/screenshots/scenario_c_red.png](docs/screenshots/scenario_c_red.png)
