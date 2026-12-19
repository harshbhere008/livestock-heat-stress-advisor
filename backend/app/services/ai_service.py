"""Safe multilingual AI livestock assistant (no diagnosis, no medication, vet referral)."""

from __future__ import annotations

import requests

from advisory.messages import t
from backend.app.core.config import settings


def answer_livestock_question(
    *,
    question: str,
    species: str,
    risk_level: str,
    thi: float,
    lang: str = "en",
) -> dict[str, object]:
    """Answer farmer question safely in en/hi/mr, falling back to template if no key or error."""
    verdict = t(f"verdict_{risk_level}", lang)
    template_answer = "\n".join(
        [
            f"1. {verdict} (THI: {thi:.1f}, {species})",
            f"2. {t('playbook_step_1', lang)}",
            f"3. {t('playbook_step_2', lang)}",
            f"4. {t('playbook_step_3', lang)}",
            f"5. {t('call_vet_now', lang)}",
        ]
    )

    if not settings.openai_api_key:
        return {
            "answer": template_answer,
            "mode": "template_fallback",
            "disclaimer": t("ai_note", lang),
        }

    system_prompt = (
        "You are a livestock heat-stress helper for farmers. Answer in at most 5 short lines "
        f"in language '{lang}'. NEVER diagnose a disease, NEVER name a medicine or dosage, "
        "NEVER invent phone numbers. Only explain THI, heat signs, water, shade, cooling, "
        "and end with: Call vet 1962 if worried."
    )
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": (
                            f"Species={species}, Risk={risk_level}, THI={thi:.1f}. "
                            f"Question: {question}"
                        ),
                    },
                ],
                "max_tokens": 200,
                "temperature": 0.2,
            },
            timeout=10,
        )
        resp.raise_for_status()
        ai_text = str(resp.json()["choices"][0]["message"]["content"]).strip()
        return {
            "answer": ai_text,
            "mode": "ai_assisted",
            "disclaimer": t("ai_note", lang),
        }
    except Exception:
        return {
            "answer": template_answer,
            "mode": "template_fallback",
            "disclaimer": t("ai_note", lang),
        }
