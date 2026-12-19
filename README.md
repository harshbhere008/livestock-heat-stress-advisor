# Livestock Heat Stress Advisory

A software-only Streamlit decision-support app that combines live weather forecasts (or manual readings) with farmer-entered physiological indicators to assess dairy cattle heat stress using the Temperature-Humidity Index (THI) and deliver actionable advice in English and Marathi.

## Features

- **Real-time & Forecast THI**: Fetches hourly temperature and relative humidity from Open-Meteo (`Asia/Kolkata`) with a 30-minute cache and automatic offline sample-data fallback.
- **Early Warning Alerts**: Warns farmers when forecast THI in the next 24 hours reaches Moderate stress or worse while current conditions are lower.
- **Physiological Scoring & Safety Overrides**: Scores respiration rate, body temperature, feed intake drop, and milk yield drop, with automatic `RED` overrides for critical thresholds.
- **Multilingual Advisory**: Practical management advice in English (`en`) and Marathi (`mr`).
- **Session History & CSV Export**: Save observations during a session and download them as CSV.
- **Hardware-Ready Abstraction**: `data/sensor_interface.py` isolates data sources so a DHT22/ESP32 sensor can replace the weather API without changing `core/` or `ui/`.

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

All environmental data enters through `get_readings()` / `get_readings_with_status()` in `data/sensor_interface.py`. To integrate a real DHT22 temperature/humidity sensor connected to an ESP32:

1. Implement `_read_dht22_esp32_stub()` in `data/sensor_interface.py` to read from your ESP32 (via `pyserial`, a local HTTP endpoint, or an MQTT subscriber).
2. Return a `pandas.DataFrame` with columns `["time", "temp", "rh"]` (`datetime64[ns, Asia/Kolkata]`, `float64`, `float64`).
3. Pass `source="sensor"` in `app.py` (or add a sidebar toggle). Neither `core/` nor `ui/` requires any changes.

## Limitations

- Thresholds are calibrated for dairy cattle and may vary by breed, age, and lactation stage.
- Currently relies on weather API data and farmer-entered observations rather than live on-farm sensors.
- This is a decision-support tool and does not replace a qualified veterinarian.

## Screenshots

- **Scenario A (GREEN)**: [docs/screenshots/scenario_a_green.png](docs/screenshots/scenario_a_green.png)
- **Scenario B (YELLOW)**: [docs/screenshots/scenario_b_yellow.png](docs/screenshots/scenario_b_yellow.png)
- **Scenario C (RED)**: [docs/screenshots/scenario_c_red.png](docs/screenshots/scenario_c_red.png)
