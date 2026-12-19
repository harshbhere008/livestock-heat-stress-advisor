# Public Production Deployment Guide

## 1. Push Repository to GitHub
```powershell
git remote add origin https://github.com/<YOUR_USERNAME>/livestock-heat-stress-advisor.git
git branch -M main
git push -u origin main
```

## 2. Deploy Backend (FastAPI + PostgreSQL) on Render
1. Go to https://dashboard.render.com -> **New +** -> **Blueprint**.
2. Connect your GitHub repository and select `deployment/render.yaml`.
3. Set `OPENAI_API_KEY` (optional, for LLM explanations; falls back safely if unset).
4. Copy your Render URL, e.g. `https://livestock-heat-stress-api.onrender.com`, and verify `/health`.

## 3. Deploy Frontend (React + Vite PWA) on Vercel
1. Go to https://vercel.com/new -> Import your GitHub repository.
2. Set **Root Directory** to `frontend`.
3. Add Environment Variable:
   - `VITE_API_BASE_URL` = `https://livestock-heat-stress-api.onrender.com`
4. Deploy and copy your `https://*.vercel.app` URL.
5. Update `CORS_ORIGINS` in Render to match your Vercel URL.

## 4. Alternative 1-Click Streamlit Cloud Deploy (Backup MVP)
1. Go to https://share.streamlit.io -> **New app**.
2. Select your GitHub repo, branch `main`, main file `app.py`.
3. Deploy (uses `requirements.txt` at repo root).
