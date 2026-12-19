"""Browser Web Speech API (TTS/STT), gTTS offline/server fallback, and Web Audio risk chimes."""

from __future__ import annotations

import base64
import html
import io

import streamlit as st
import streamlit.components.v1 as components

from advisory.messages import get_supported_languages

# Multilingual keyword -> canonical sign mapping for voice input (Phase 3 item 13)
VOICE_SIGN_KEYWORDS: dict[str, tuple[str, ...]] = {
    "panting": (
        "pant",
        "breath",
        "heavy",
        "mouth",
        "dhap",
        "haaf",
        "saans",
        "सांस",
        "धाप",
        "तोंड",
    ),
    "reduced feed": (
        "eat",
        "feed",
        "food",
        "appetite",
        "kam kha",
        "nahi kha",
        "chara",
        "खा",
        "चारा",
        "भूक",
    ),
    "reduced milk or eggs": (
        "milk",
        "egg",
        "doodh",
        "dudh",
        "kam dudh",
        "दूध",
        "अंडी",
    ),
    "lethargy": (
        "weak",
        "tired",
        "lying",
        "down",
        "letharg",
        "sust",
        "kamjor",
        "ashakt",
        "कमजोर",
        "अशक्त",
        "सुस्त",
    ),
    "drooling": ("drool", "saliva", "laal", "लार", "लाळ"),
    "shade-seeking": ("shade", "shadow", "chaya", "savali", "छाया", "सावली"),
}


def extract_signs_from_transcript(transcript: str) -> list[str]:
    """Map spoken farmer transcript (any supported language/transliteration) to sign keys."""
    text = transcript.strip().lower()
    if not text:
        return []
    matched: list[str] = []
    for sign, keywords in VOICE_SIGN_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            matched.append(sign)
    return matched


def _bcp47_for_lang(lang: str) -> str:
    """Return BCP-47 voice locale code for a supported language."""
    langs = get_supported_languages()
    meta = langs.get(lang, langs["en"])
    return str(meta.get("bcp47", "en-IN"))


def speak_text(text: str, lang: str = "en", *, autoplay: bool = True, key: str = "tts") -> None:
    """Speak text aloud via browser Web Speech API, with gTTS audio fallback if available."""
    bcp47 = _bcp47_for_lang(lang)
    safe_text = html.escape(text).replace("\n", " ")

    if autoplay:
        components.html(
            f"""
            <script>
            (function() {{
                try {{
                    if ('speechSynthesis' in window) {{
                        window.speechSynthesis.cancel();
                        const u = new SpeechSynthesisUtterance("{safe_text}");
                        u.lang = "{bcp47}";
                        u.rate = 0.92;
                        window.speechSynthesis.speak(u);
                    }}
                }} catch (e) {{}}
            }})();
            </script>
            """,
            height=0,
        )

    # Optional gTTS fallback for browsers without an Indic Web Speech voice
    try:
        from gtts import gTTS  # type: ignore[import-untyped]

        buf = io.BytesIO()
        tts_lang = lang if lang in ("en", "hi", "mr", "gu", "ta", "te", "kn", "bn", "pa") else "hi"
        gTTS(text=text, lang=tts_lang).write_to_fp(buf)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        if autoplay:
            audio_html = (
                '<audio controls style="width:100%;height:36px;" '
                f'src="data:audio/mp3;base64,{b64}"></audio>'
            )
            st.markdown(audio_html, unsafe_allow_html=True)
    except Exception:
        if autoplay:
            st.caption("Voice playback uses your browser speaker; icons remain visible offline.")


def play_risk_tone(risk_level: str) -> None:
    """Play a short, distinct Web Audio API tone per risk level (soft chime -> urgent beeps)."""
    freqs = {
        "GREEN": [523.25],
        "YELLOW": [440.0, 523.25],
        "ORANGE": [659.25, 659.25],
        "RED": [880.0, 659.25, 880.0],
    }.get(risk_level, [440.0])

    freq_js = ",".join(str(f) for f in freqs)
    components.html(
        f"""
        <script>
        (function() {{
            try {{
                const AudioCtx = window.AudioContext || window.webkitAudioContext;
                if (!AudioCtx) return;
                const ctx = new AudioCtx();
                const freqs = [{freq_js}];
                freqs.forEach((f, idx) => {{
                    const osc = ctx.createOscillator();
                    const gain = ctx.createGain();
                    osc.type = "sine";
                    osc.frequency.value = f;
                    gain.gain.setValueAtTime(0.08, ctx.currentTime + idx * 0.18);
                    const endT = ctx.currentTime + idx * 0.18 + 0.15;
                    gain.gain.exponentialRampToValueAtTime(0.001, endT);
                    osc.connect(gain);
                    gain.connect(ctx.destination);
                    osc.start(ctx.currentTime + idx * 0.18);
                    osc.stop(ctx.currentTime + idx * 0.18 + 0.16);
                }});
            }} catch (e) {{}}
        }})();
        </script>
        """,
        height=0,
    )


def render_voice_input_widget(
    lang: str = "en",
    *,
    key: str = "voice_transcript_input",
) -> str:
    """Render browser Web Speech API microphone widget + text fallback for low-literacy input."""
    bcp47 = _bcp47_for_lang(lang)
    components.html(
        f"""
        <div style="display:flex;align-items:center;gap:8px;font-family:sans-serif;">
          <button id="micBtn_{key}" style="
            background:#2E7D32;color:#fff;border:none;border-radius:12px;
            padding:10px 16px;font-size:16px;font-weight:700;cursor:pointer;
          ">🎤 Start Mic</button>
          <span id="micStatus_{key}" style="font-size:14px;color:#1F2933;">
            Tap mic &amp; speak
          </span>
        </div>
        <script>
        const btn = document.getElementById('micBtn_{key}');
        const status = document.getElementById('micStatus_{key}');
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {{
            status.textContent = "Browser mic unavailable; tap picture cards below.";
            btn.disabled = true;
            btn.style.opacity = 0.5;
        }} else {{
            btn.onclick = () => {{
                const rec = new SpeechRecognition();
                rec.lang = "{bcp47}";
                rec.interimResults = false;
                status.textContent = "Listening...";
                rec.onresult = (e) => {{
                    const text = e.results[0][0].transcript;
                    status.textContent = "Heard: " + text + " (paste or tap cards below)";
                    if (navigator.clipboard) navigator.clipboard.writeText(text).catch(() => {{}});
                }};
                rec.onerror = (ev) => {{
                    const reason = (ev && ev.error) ? ev.error : "unavailable";
                    status.textContent = "Voice (" + reason + "); tap cards below.";
                }};
                rec.start();
            }};
        }}
        </script>
        """,
        height=54,
    )
    return st.text_input(
        "Voice transcript (or type/paste what you heard)",
        value="",
        placeholder="e.g. gai kam khaat aahe, dhap hotey",
        key=key,
    )
