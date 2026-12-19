"""Judge-ready informational and AI Advisor tabs (Evidence, Cost & Scale, Ethics, Ask Advisor)."""

from __future__ import annotations

import os

import requests
import streamlit as st

from advisory.messages import t
from ui.voice import render_voice_input_widget, speak_text


def render_evidence_tab() -> None:
    """Render Evidence & Data Sources + About section (Phase 6 item 26 & Phase 8 item 34)."""
    st.subheader("Evidence & Data Sources")
    st.markdown(
        """
- **Temperature-Humidity Index (THI)**:
  `THI = (1.8*T + 32) - (0.55 - 0.0055*RH) * (1.8*T - 26)`
  *(Source: dairy cattle thermal index — to be validated with a veterinarian for local breeds).*
- **Weather Data Source**: [Open-Meteo Forecast API](https://open-meteo.com/)
  (`temperature_2m`, `relative_humidity_2m`, `Asia/Kolkata`), with disk-cached offline fallback.
- **Thresholds Used**:
  - THI `< 72`: Normal | `72–78`: Mild | `78–89`: Moderate | `89–98`: Severe | `>= 98`: Emergency
  - Combined 4-level score: **GREEN** (`< 3`), **YELLOW** (`3–4`), **ORANGE** (`5–6`),
    **RED** (`>= 7` or safety overrides: resp `> 80`, body temp `> 40.5 °C`, THI level `4`).
- **Honest Limitations**:
  - Thresholds are dairy-cattle calibrated and vary by breed, age, and acclimatization.
  - Uses weather forecasts and farmer-entered values rather than live on-farm sensors
    (ESP32+DHT22 is simulated in Demo mode).
  - **Advisory only, not a diagnosis.** Always consult a qualified veterinarian.
        """
    )

    st.subheader("About & Architecture")
    st.markdown(
        """
**Problem Statement (PS-19)**: Livestock Heat-Stress Observation and Advisory Tool.
Built for low-literacy, multilingual farmers using picture-first cards, voice I/O, and vet referral.

```text
[Open-Meteo API / Disk Cache / CSV / ESP32-DHT22 Sim / Easy Picture Cards]
                         │
                         ▼
         data/sensor_interface.py (Normalized DataFrame)
                         │
                         ▼
   core/risk.py (Single Unified 4-Level Engine: GREEN/YELLOW/ORANGE/RED)
     ├── core/thi.py        ├── core/physiology.py
     ├── core/fertility.py  └── core/economics.py
                         │
                         ▼
   advisory/translations.json (10 Indian Languages) ──▶ UI Tabs & Voice TTS/STT
```
        """
    )


def render_cost_and_scale_tab() -> None:
    """Render Cost & Scale + Low-Smartphone Access roadmap (Phase 3 item 18 & Phase 6 item 27)."""
    st.subheader("Cost & Scale Plan")
    c1, c2, c3 = st.columns(3)
    c1.metric("Software Cost / Farmer", "₹0 / month", delta="Open-source + Free Open-Meteo")
    c2.metric("Low-Cost Cooling Kit", "₹150 – ₹400", delta="Shade net / misting / electrolytes")
    c3.metric("Milk Loss Prevented", "₹1,500 – ₹3,750 / mo", delta="Per lactating cow")

    st.markdown(
        """
### 3-Step Implementation Plan
1. **Stage 1 — 1-Village Pilot (100 farmers)**: Partner with local dairy cooperative & KVK;
   print village posters, onboard ASHA/paravet helpers using Helper Mode.
2. **Stage 2 — District Rollout (Nagpur / Vidarbha)**: Integrate district Animal Husbandry Dept
   (`1962` helpline) and local fodder/chiller directory.
3. **Stage 3 — State Scale**: Deploy low-cost ESP32 + DHT22 shed nodes at cooperative collection
   centers and automate regional heatwave alerts.

### Low-Smartphone Access (Future Roadmap)
- **Missed-Call / IVR Flow**: Farmer gives a missed call → automated callback:
  *"Press 1 for हिंदी, Press 2 for मराठी..."* → plays today's verdict & 4 cooling steps.
- **Voice SMS & WhatsApp Voice Notes**: Sends short audio clips generated from the exact same
  `translations.json` sentences to feature phones.
- *(Note: Described as future roadmap; not yet connected to a live telecom gateway.)*
        """
    )


def render_ethics_tab() -> None:
    """Render Ethics, Privacy, Cybersecurity, Inclusion & SDGs (Phase 6 item 28)."""
    st.subheader("Ethics, Privacy & Climate Impact")
    st.markdown(
        """
- **Data Minimisation & No PII**: No owner names, Aadhaar, or personal addresses are collected.
  Marketplace contacts are masked by default (`+91-XXXXXX1201`).
- **Consent & Voice Privacy**: Voice transcripts run in the browser Web Speech API and are
  **never stored** on disk.
- **No Automated Diagnosis**: App never names diseases, medicines, or dosages. Always displays
  *"Advisory only, not a diagnosis"* and links directly to `tel:1962`.
- **Cybersecurity Checklist**: Input range validation on all forms/SQLite/ESP32 payloads,
  parameterized SQLite queries, API keys only via environment variables / `.env`, no secrets in git.
- **Inclusion**: Picture-first Easy Mode (`96px` tap targets), 10 Indian scripts, High Contrast
  & Helper Mode, and disk-cached offline support for low-bandwidth areas.
- **El Niño & SDGs**: Supports **SDG 2 (Zero Hunger)**, **SDG 3 (Good Health & Well-being)**,
  and **SDG 13 (Climate Action)** by protecting rural dairy livelihoods during El Niño heatwaves.
        """
    )


def _fallback_ai_answer(risk: str, advice: str, lang: str) -> str:
    """Generate a safe 5-line template explanation from translations.json when no LLM key is set."""
    lines = [
        f"1. Current status: {advice}",
        f"2. Step 1: {t('playbook_step_1', lang)}",
        f"3. Step 2: {t('playbook_step_2', lang)}",
        f"4. Step 3: {t('playbook_step_3', lang)}",
        f"5. {t('call_vet_now', lang)}",
    ]
    return "\n".join(lines)


def _query_llm_safely(question: str, risk: str, advice: str, lang: str) -> str | None:
    """Optional OpenAI-compatible call using env var; returns None on missing key or error."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None
    system_prompt = (
        "You are a livestock heat-stress helper. Explain the advisory in at most 5 short lines "
        f"in language '{lang}'. NEVER diagnose a disease, NEVER name a medicine or dosage. "
        "Only explain heat signs, water, shade, cooling, and end with: Call vet 1962 if worried."
    )
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": f"Risk={risk}. Advice={advice}. Question={question}",
                    },
                ],
                "max_tokens": 180,
                "temperature": 0.3,
            },
            timeout=10,
        )
        resp.raise_for_status()
        return str(resp.json()["choices"][0]["message"]["content"]).strip()
    except Exception:
        return None


def render_ask_advisor_tab(risk: str, advice: str, lang: str) -> None:
    """Render Ask the Advisor tab with safe system prompt, voice I/O, and template fallback."""
    st.subheader(t("tab_advisor", lang))
    st.info(t("ai_note", lang))

    voice_q = render_voice_input_widget(lang, key="advisor_voice_input")
    question = st.text_input(
        "Ask a question about water, shade, or cooling",
        value=voice_q,
        placeholder="e.g. How should I cool my cow right now?",
        key="ask_advisor_question",
    )

    if st.button("Ask Advisor", key="ask_advisor_submit", type="primary") or voice_q:
        answer = _query_llm_safely(question or "Explain my status", risk, advice, lang)
        if answer is None:
            answer = _fallback_ai_answer(risk, advice, lang)
        st.session_state["last_ai_answer"] = answer

    current_answer = str(
        st.session_state.get("last_ai_answer") or _fallback_ai_answer(risk, advice, lang)
    )
    st.markdown(current_answer.replace("\n", "  \n"))
    if st.button(f"{t('listen_btn', lang)} (Advisor)", key="listen_advisor_btn"):
        speak_text(current_answer, lang=lang, autoplay=True, key="advisor_tts")
