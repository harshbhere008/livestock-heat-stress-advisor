# Livestock Heat Stress Advisory (PS-19)

**Team:** El Niño Resilience  
**Repository:** https://github.com/harshbhere008/livestock-heat-stress-advisor

A multilingual, offline-capable, evidence-backed livestock heat intelligence platform helping farmers understand, predict, and respond to heat stress before it harms dairy cattle, buffaloes, goats, sheep, and poultry.

## Technology Stack

- **Frontend (v2 PWA):** React 18, TypeScript, Vite, Tailwind CSS, Lucide Icons, IndexedDB offline sync, Service Worker (`manifest.webmanifest`, `sw.js`), Web Speech API (TTS/STT)
- **Backend (v2 REST API):** Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy (PostgreSQL-ready / SQLite local), ReportLab (PDF), Open-Meteo API
- **Prototype / Field Fallback (v1):** Streamlit, Plotly, Pandas, gTTS
- **Testing & Quality:** pytest, pytest-mock, pytest-cov, Vitest, React Testing Library, Ruff

## Key Features

- **Unified 4-Level Heat Risk Engine (`GREEN` / `YELLOW` / `ORANGE` / `RED`)**: Combines Temperature-Humidity Index (THI), physiological indicators, water access, shelter quality, and behavioral signs with transparent `"Why this level?"` factor breakdowns and safety overrides.
- **Species-Specific THI Thresholds**: Tailored thermal cutoffs for Dairy Cattle, Buffalo, Goat, Sheep, and Poultry (with documented uncertainty).
- **Complete Multilingual Support**: Instant, persistent switching across **English (`en`)**, **हिंदी (`hi`)**, and **मराठी (`mr`)** (plus verdict/playbook/vet-call translations for 7 more Indian languages in `advisory/translations.json`).
  > **Note:** Translations must be checked by native speakers / vet staff before field use.
- **Offline-First PWA**: Installable web app with IndexedDB observation queuing, `client_sync_id` deduplication, and automatic sync when connectivity returns.
- **Weather Intelligence**: Live Open-Meteo 24h & 72h forecasts with explicit `LIVE`, `CACHED`, and `DEMO` freshness badges.
- **Fertility & Economic Calculator**: Species-aware thermal fertility outlook, future cool-hour AI windows, daily/30-day milk loss (INR), and cooling ROI payback.
- **Herd Management & Reports**: Farm-scoped animal registration, observation logs, PDF & CSV exports, and WhatsApp/SMS summaries.
- **Privacy-Conscious Marketplace**: Local relief & agri-livestock directory with masked contacts, `DEMO DATA` vs `VERIFIED` badges, and ethical welfare transport warnings.
- **Safe AI Livestock Assistant**: Plain-language explanations in `en`/`hi`/`mr` with strict non-diagnostic guardrails and `1962` veterinary referral.

## Installation & Usage

### 1. Backend (FastAPI) & Core Tests
```powershell
git clone https://github.com/harshbhere008/livestock-heat-stress-advisor.git
cd livestock-heat-stress-advisor
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
pip install -r backend/requirements.txt

# Copy environment template
copy .env.example .env

# Run FastAPI backend
uvicorn backend.app.main:app --reload --port 8000
```

### 2. Frontend (React + Vite PWA)
```powershell
cd frontend
npm install
npm run dev      # http://localhost:5173
npm run build    # Production build in frontend/dist/
npm test         # Vitest + React Testing Library
```

### 3. Alternative Streamlit UI (v1)
```powershell
streamlit run app.py
```

### 4. Run Automated Tests & Linter
```powershell
pytest -q -m "not live" --cov=core --cov-report=term-missing
ruff check .
ruff format --check .
```

## Public Deployment

See [deployment/DEPLOY.md](deployment/DEPLOY.md) for Render (`deployment/render.yaml` / `deployment/Dockerfile`) + Vercel (`frontend/vercel.json`) setup.

## Screenshots

- **Scenario A (GREEN)**: [docs/screenshots/scenario_a_green.png](docs/screenshots/scenario_a_green.png)
- **Scenario B (YELLOW)**: [docs/screenshots/scenario_b_yellow.png](docs/screenshots/scenario_b_yellow.png)
- **Scenario C (RED)**: [docs/screenshots/scenario_c_red.png](docs/screenshots/scenario_c_red.png)

## Limitations

- Advisory only, not a veterinary diagnosis. Never names diseases, medicines, or dosages.
- Weather forecasts and synthetic/demo datasets are explicitly labeled and never presented as live on-farm sensor measurements.
