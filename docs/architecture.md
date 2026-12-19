# System Architecture

## Data Flow

```mermaid
flowchart LR
    API["Open-Meteo Weather API"] --> SI["data/sensor_interface.py"]
    Sample["data/sample_data.py (Offline Fallback)"] --> SI
    Manual["Manual Weather Input (Sidebar)"] --> SI
    Stub["DHT22 / ESP32 Stub (Future Hardware)"] -.-> SI

    SI -->|"DataFrame (time, temp, rh)"| THI["core/thi.py (calc_thi, thi_level)"]
    Farmer["Farmer Animal Inputs (Resp, Temp, Feed, Milk)"] --> Phys["core/physiology.py (physio_points)"]

    THI -->|"THI level"| Risk["core/risk.py (final_risk)"]
    Phys -->|"Points & notes"| Risk

    Risk -->|"Risk (GREEN / YELLOW / RED) & Score"| Adv["advisory/messages.py (get_advice)"]
    Adv -->|"Localized advice (en / mr)"| UI["ui/ (dashboard, banner, history)"]
    Risk --> UI
    THI --> UI
```
