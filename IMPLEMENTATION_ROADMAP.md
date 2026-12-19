# Implementation Roadmap (Master Prompt V2)

| Phase | Scope | Target Artifacts |
| --- | --- | --- |
| **1–2** | Repository Audit & Full Backup | `PROJECT_AUDIT.md`, `BUG_REPORT.md`, `IMPLEMENTATION_ROADMAP.md`, `FEATURE_STATUS.md`, backup copy |
| **3** | Immediate Bug Fixes in v1 | Fix stray `</div>` in `ui/easy_mode.py`, improve mic status/fallback, verify all 208 tests pass |
| **4** | FastAPI Backend Migration | `backend/app/` (`main.py`, `api/`, `schemas/`, `models/`, `database/`, `services/`, `engines/`) reusing `core/` & `data/` |
| **5** | React + TS + Vite + Tailwind UI | `frontend/` with 11 pages, forest/fresh green SaaS design system, responsive mobile drawer |
| **6** | Complete Multilingual i18n | `frontend/src/i18n/` (`en`, `hi`, `mr` 100% translated, instant switching, persistent selection) |
| **7** | Weather & Species-Specific THI Engine | GPS/manual location, 24h/72h forecasts, species-specific thresholds (cattle, buffalo, goat, sheep, poultry) |
| **8** | Hyperlocal Alerts | Multi-farm locations, forecast alert monitor, acknowledge & alert history, browser notification opt-in |
| **9** | Offline PWA | `manifest.webmanifest`, service worker, IndexedDB observation queue + auto-sync with deduplication |
| **10–11** | Evidence & AI Livestock Assistant | Transparent evidence cards (citations vs predictions vs AI), voice + text AI assistant with safety guardrails |
| **12–14** | Herd, Marketplace, Economics, Fertility, Reports | Full CRUD herd/listings, PDF & CSV exports, WhatsApp/SMS summaries, transparent formulas |
| **15–16** | Security & Full Testing | `.env.example`, CORS, rate limiting, input validation, backend pytest + frontend Vitest/Playwright/build checks |
| **17** | Public Production Deployment | `deployment/` configs (`render.yaml`, `vercel.json`, `Dockerfile`), live HTTPS verification |
