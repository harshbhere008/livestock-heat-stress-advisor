# System Architecture

## Data Flow

```mermaid
flowchart LR
    API["Open-Meteo Weather API"] --> SI["data/sensor_interface.py"]
    Sample["data/sample_data.py (Offline Fallback)"] --> SI
    Manual["Manual Weather Input (Sidebar)"] --> SI
    ESP32["ESP32/DHT22 Simulator & Payload Parser"] --> SI

    SI -->|"DataFrame (time, temp, rh)"| THI["core/thi.py (calc_thi, thi_level)"]
    Farmer["Farmer Inputs (Species, Status, Water, Shelter, Signs, Vitals)"] --> Phys["core/physiology.py & core/risk.py"]

    THI -->|"THI level"| Risk["core/risk.py (final_risk)"]
    Phys -->|"Points & notes"| Risk

    THI -->|"THI & forecast"| Fert["core/fertility.py (fertility_risk, estrus_alert_window)"]
    THI -->|"THI level"| Econ["core/economics.py (estimate_loss, intervention_roi)"]

    Risk -->|"GREEN / YELLOW / RED & Score"| Adv["advisory/messages.py (en / mr)"]
    Risk -->|"Emergency matches & trade check"| Mkt["data/marketplace.py -> ui/marketplace.py"]
    Risk -->|"Save & Vet Escalation"| Herd["data/observation_log.py & core/herd.py"]

    Adv --> UI["ui/ (Live Advisory, Action Playbook, Herd History, Marketplace)"]
    Fert --> UI
    Econ --> UI
    Herd --> UI
```
