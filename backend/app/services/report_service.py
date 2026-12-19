"""Report generation service: PDF (ReportLab), CSV, and localized WhatsApp/SMS summaries."""

from __future__ import annotations

import csv
import io
import json

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from advisory.messages import t
from backend.app.models.entities import Observation


def build_csv_report(observations: list[Observation]) -> str:
    """Export farm observations to CSV string."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "id",
            "observed_at",
            "animal_tag",
            "species",
            "status",
            "temp_c",
            "rh_pct",
            "thi",
            "water_access",
            "shelter",
            "signs",
            "score",
            "risk_level",
            "notes",
        ]
    )
    for obs in observations:
        writer.writerow(
            [
                obs.id,
                obs.observed_at.isoformat() if obs.observed_at else "",
                obs.animal_tag,
                obs.species,
                obs.status,
                obs.temp_c,
                obs.rh_pct,
                obs.thi,
                obs.water_access,
                obs.shelter,
                ", ".join(json.loads(obs.signs_json or "[]")),
                obs.score,
                obs.risk_level,
                obs.notes,
            ]
        )
    return buf.getvalue()


def build_pdf_report(
    *,
    farm_name: str,
    location: str,
    observations: list[Observation],
    lang: str = "en",
) -> bytes:
    """Generate a downloadable PDF summary report using ReportLab."""
    buf = io.BytesIO()
    pdf = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = height - 48

    pdf.setFont("Helvetica-Bold", 15)
    pdf.drawString(40, y, "Livestock Heat Stress Advisory - Farm Report")
    y -= 20
    pdf.setFont("Helvetica", 10)
    pdf.drawString(40, y, f"Farm: {farm_name} | Location: {location} | Language: {lang}")
    y -= 14
    pdf.drawString(40, y, "Disclaimer: Advisory only, not a diagnosis. Consult a veterinarian.")
    y -= 22

    total = len(observations)
    red_cnt = sum(1 for o in observations if o.risk_level == "RED")
    orange_cnt = sum(1 for o in observations if o.risk_level == "ORANGE")
    yellow_cnt = sum(1 for o in observations if o.risk_level == "YELLOW")
    green_cnt = sum(1 for o in observations if o.risk_level == "GREEN")
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(
        40,
        y,
        f"Summary ({total} records): GREEN={green_cnt}, YELLOW={yellow_cnt}, "
        f"ORANGE={orange_cnt}, RED={red_cnt}",
    )
    y -= 20

    pdf.setFont("Helvetica", 9)
    for obs in observations[:30]:
        if y < 60:
            pdf.showPage()
            y = height - 48
            pdf.setFont("Helvetica", 9)
        ts = obs.observed_at.strftime("%Y-%m-%d %H:%M") if obs.observed_at else ""
        line = (
            f"{ts} | {obs.animal_tag} ({obs.species}) | T={obs.temp_c}C RH={obs.rh_pct}% "
            f"THI={obs.thi} | Risk={obs.risk_level} (Score={obs.score})"
        )
        pdf.drawString(40, y, line[:105])
        y -= 14

    pdf.save()
    return buf.getvalue()


def build_share_summary(
    *,
    farm_name: str,
    risk_level: str,
    thi: float,
    lang: str = "en",
) -> dict[str, str]:
    """Generate WhatsApp and concise SMS summaries in English, Hindi, or Marathi."""
    verdict = t(f"verdict_{risk_level}", lang)
    whatsapp_text = (
        f"*{t('app_title', lang)}* ({farm_name})\n"
        f"THI: {thi:.1f} | {risk_level}\n"
        f"{verdict}\n"
        f"1. {t('playbook_step_1', lang)}\n"
        f"2. {t('playbook_step_2', lang)}\n"
        f"3. {t('playbook_step_3', lang)}\n"
        f"{t('call_vet_now', lang)}\n"
        f"_{t('advisory_disclaimer', lang)}_"
    )
    sms_text = f"{farm_name} THI {thi:.1f} ({risk_level}): {verdict} {t('call_vet_now', lang)}"
    return {"whatsapp": whatsapp_text, "sms": sms_text}
