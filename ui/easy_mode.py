"""Easy Mode UI: 10-language picker, 96px picture cards, Call Vet 1962, Share & Poster."""

from __future__ import annotations

import html

import streamlit as st

from advisory.messages import get_supported_languages, t
from config.settings import RISK_ORANGE, RISK_RED
from ui.voice import (
    extract_signs_from_transcript,
    play_risk_tone,
    render_voice_input_widget,
    speak_text,
)

EASY_SIGN_CARDS: tuple[tuple[str, str, str], ...] = (
    ("panting", "🐄💨", "sign_breathing"),
    ("reduced feed", "🍽️❌", "sign_not_eating"),
    ("reduced milk or eggs", "🥛⬇️", "sign_less_milk"),
    ("lethargy", "😴", "sign_weak"),
)

WATER_CARDS: tuple[tuple[str, str, str], ...] = (
    ("adequate", "💧💧", "water_adequate"),
    ("limited", "💧", "water_limited"),
    ("none", "🚫💧", "water_none"),
)

SHADE_CARDS: tuple[tuple[str, str, str], ...] = (
    ("shaded and ventilated", "🌳🌳", "shade_full"),
    ("partial", "⛅", "shade_partial"),
    ("none", "☀️", "shade_none"),
)


def render_language_picker() -> str:
    """Render big native-script language buttons with speaker icon and Auto option."""
    langs = get_supported_languages()
    if "lang" not in st.session_state:
        st.session_state["lang"] = "en"

    current_lang = str(st.session_state["lang"])
    with st.expander(
        f"🌐 {t('choose_language', current_lang)} ({langs[current_lang]['name']})", expanded=False
    ):
        cols = st.columns(5)
        for idx, (code, meta) in enumerate(langs.items()):
            col = cols[idx % 5]
            is_active = code == current_lang
            if col.button(
                f"{meta['name']}",
                key=f"lang_btn_{code}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["lang"] = code
                st.session_state["language_select"] = code
                st.session_state["speak_lang_name"] = (meta["name"], code)
                st.rerun()

        c_auto, c_speak = st.columns(2)
        if c_auto.button(
            t("auto_language", current_lang), key="lang_auto_btn", use_container_width=True
        ):
            # Best-effort browser Accept-Language detection via st.context.headers
            detected = "en"
            try:
                accept = str(st.context.headers.get("Accept-Language", ""))
                for code in langs:
                    if code in accept.lower():
                        detected = code
                        break
            except Exception:
                detected = "en"
            st.session_state["lang"] = detected
            st.session_state["language_select"] = detected
            st.rerun()

        if c_speak.button(
            f"🔊 {langs[current_lang]['name']}", key="lang_speak_btn", use_container_width=True
        ):
            speak_text(langs[current_lang]["name"], current_lang, autoplay=True, key="lang_tts")

    return str(st.session_state["lang"])


def render_easy_mode_inputs(lang: str) -> tuple[list[str], str, str]:
    """Render large 96px picture cards and voice input for low-literacy farmers."""
    if "easy_signs" not in st.session_state:
        st.session_state["easy_signs"] = []
    if "easy_water" not in st.session_state:
        st.session_state["easy_water"] = "adequate"
    if "easy_shade" not in st.session_state:
        st.session_state["easy_shade"] = "shaded and ventilated"

    # Voice input (Phase 3 item 13)
    st.markdown(f"**{t('voice_input_btn', lang)}**")
    transcript = render_voice_input_widget(lang)
    if transcript:
        detected = extract_signs_from_transcript(transcript)
        if detected:
            for s in detected:
                if s not in st.session_state["easy_signs"]:
                    st.session_state["easy_signs"].append(s)
            st.success(f"Detected signs: {', '.join(detected)}")

    # Big picture sign cards (no split <div> wrappers so Streamlit never renders literal </div>)
    s_cols = st.columns(2)
    selected_signs: list[str] = list(st.session_state["easy_signs"])
    for idx, (sign_key, emoji, msg_id) in enumerate(EASY_SIGN_CARDS):
        col = s_cols[idx % 2]
        active = sign_key in selected_signs
        label = f"{emoji}\n{t(msg_id, lang)}"
        if col.button(
            label,
            key=f"easy_card_{sign_key}",
            type="primary" if active else "secondary",
            use_container_width=True,
        ):
            if active:
                selected_signs.remove(sign_key)
            else:
                selected_signs.append(sign_key)
            st.session_state["easy_signs"] = selected_signs
            st.rerun()

    # Water cards
    st.markdown(f"**💧 {t('water_label', lang)}**")
    w_cols = st.columns(3)
    for idx, (val, emoji, msg_id) in enumerate(WATER_CARDS):
        active = st.session_state["easy_water"] == val
        if w_cols[idx].button(
            f"{emoji} {t(msg_id, lang)}",
            key=f"easy_water_{val}",
            type="primary" if active else "secondary",
            use_container_width=True,
        ):
            st.session_state["easy_water"] = val
            st.rerun()

    # Shade cards
    st.markdown(f"**🌳 {t('shade_label', lang)}**")
    sh_cols = st.columns(3)
    for idx, (val, emoji, msg_id) in enumerate(SHADE_CARDS):
        active = st.session_state["easy_shade"] == val
        if sh_cols[idx].button(
            f"{emoji} {t(msg_id, lang)}",
            key=f"easy_shade_{val}",
            type="primary" if active else "secondary",
            use_container_width=True,
        ):
            st.session_state["easy_shade"] = val
            st.rerun()

    return (
        list(st.session_state["easy_signs"]),
        str(st.session_state["easy_water"]),
        str(st.session_state["easy_shade"]),
    )


def render_voice_and_referral_bar(risk: str, advice: str, lang: str) -> None:
    """Render Listen button, Play Automatically toggle, Call Vet 1962 pill, and Share summary."""
    c1, c2, c3 = st.columns([1, 1, 1])
    play_auto = c2.checkbox(t("play_auto_label", lang), value=False, key="play_auto_tts")
    listen_clicked = c1.button(
        t("listen_btn", lang), key="listen_verdict_btn", use_container_width=True
    )

    if listen_clicked or play_auto:
        play_risk_tone(risk)
        full_spoken = (
            f"{advice} {t('call_vet_now', lang) if risk in (RISK_ORANGE, RISK_RED) else ''}"
        )
        speak_text(full_spoken, lang=lang, autoplay=True, key="verdict_tts")

    if risk in (RISK_ORANGE, RISK_RED):
        c3.markdown(
            """
            <a href="tel:1962" style="
                display:block;text-align:center;background:#B71C1C;color:#FFFFFF;
                padding:12px 16px;border-radius:999px;font-weight:800;font-size:1.05rem;
                text-decoration:none;box-shadow:0 3px 8px rgba(0,0,0,0.2);
            ">📞 Call Vet (1962)</a>
            """,
            unsafe_allow_html=True,
        )

    # Icon sequence for non-readers
    if risk == "GREEN":
        seq = "💧 → 🌳"
    elif risk == "YELLOW":
        seq = "💧 → 🌳 → 🌬️"
    else:
        seq = "💧 → 🌳 → 💦 → 🚫 → 📞 1962"
    st.markdown(
        f"<div style='font-size:1.6rem;text-align:center;margin:6px 0;'>{seq}</div>",
        unsafe_allow_html=True,
    )

    # Share summary (Phase 4 item 21)
    if st.button(t("share_summary_btn", lang), key="share_summary_btn"):
        summary_txt = (
            f"Livestock Heat Stress ({risk}): {advice}\n"
            f"1. {t('playbook_step_1', lang)}\n"
            f"2. {t('playbook_step_2', lang)}\n"
            f"3. {t('playbook_step_3', lang)}\n"
            f"{t('call_vet_now', lang)}"
        )
        st.code(summary_txt, language="text")


def build_printable_poster_html(lang: str) -> bytes:
    """Generate a village notice-board pictorial poster in the selected language."""
    title = html.escape(t("app_title", lang))
    g = html.escape(t("verdict_GREEN", lang))
    y = html.escape(t("verdict_YELLOW", lang))
    o = html.escape(t("verdict_ORANGE", lang))
    r = html.escape(t("verdict_RED", lang))
    s1 = html.escape(t("playbook_step_1", lang))
    s2 = html.escape(t("playbook_step_2", lang))
    s3 = html.escape(t("playbook_step_3", lang))
    s4 = html.escape(t("playbook_step_4", lang))
    vet = html.escape(t("call_vet_now", lang))
    disc = html.escape(t("advisory_disclaimer", lang))

    poster = f"""<!doctype html>
<html lang="{lang}">
<head><meta charset="utf-8"><title>{title}</title>
<style>
  body {{ font-family: sans-serif; margin: 24px; color: #1F2933; }}
  .box {{ padding: 14px; border-radius: 12px; margin: 10px 0; font-size: 18px; font-weight: 700; }}
  .g {{ background:#43A047;color:#fff; }} .y {{ background:#F9A825;color:#1F2933; }}
  .o {{ background:#FB8C00;color:#fff; }} .r {{ background:#E53935;color:#fff; }}
  .steps {{ border: 2px solid #2E7D32; border-radius: 12px; padding: 16px; font-size: 18px; }}
</style></head>
<body>
  <h1>🐄 {title}</h1>
  <div class="box g">😊 GREEN: {g}</div>
  <div class="box y">🙂 YELLOW: {y}</div>
  <div class="box o">😟 ORANGE: {o}</div>
  <div class="box r">🚨 RED: {r}</div>
  <div class="steps">
    <h2>💧 🌳 💦 🚫 📞</h2>
    <p>1. 💧 {s1}</p>
    <p>2. 🌳 {s2}</p>
    <p>3. 💦 {s3}</p>
    <p>4. 🚫 {s4}</p>
    <h2>📞 {vet}</h2>
  </div>
  <p><em>{disc}</em></p>
</body></html>"""
    return poster.encode("utf-8")
