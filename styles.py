"""Custom CSS for calm 'farm & sky' theme, Indic fonts, mobile tap targets, and accessibility."""

from __future__ import annotations

import streamlit as st


def inject_custom_css(
    *,
    easy_mode: bool = True,
    helper_mode: bool = False,
    high_contrast: bool = False,
    dark_mode: bool = False,
) -> None:
    """Inject responsive, accessible CSS into the Streamlit page."""
    base_font = "18px" if (easy_mode or helper_mode) else "16px"
    if helper_mode:
        base_font = "20px"

    bg = "#111827" if dark_mode else ("#FFFFFF" if high_contrast else "#FAF7F0")
    card_bg = "#1F2937" if dark_mode else "#FFFFFF"
    fg = "#F9FAFB" if dark_mode else ("#000000" if high_contrast else "#1F2933")
    border = (
        "2px solid #F9FAFB"
        if (dark_mode and high_contrast)
        else ("2px solid #000000" if high_contrast else "1px solid rgba(31,41,51,0.08)")
    )

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Noto+Sans+Bengali:wght@400;700&family=Noto+Sans+Devanagari:wght@400;700&family=Noto+Sans+Gujarati:wght@400;700&family=Noto+Sans+Gurmukhi:wght@400;700&family=Noto+Sans+Kannada:wght@400;700&family=Noto+Sans+Oriya:wght@400;700&family=Noto+Sans+Tamil:wght@400;700&family=Noto+Sans+Telugu:wght@400;700&family=Poppins:wght@600;700;800&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', 'Noto Sans Devanagari', 'Noto Sans Gujarati',
                'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans Kannada',
                'Noto Sans Bengali', 'Noto Sans Gurmukhi', 'Noto Sans Oriya', sans-serif;
            font-size: {base_font};
            color: {fg};
        }}
        .stApp {{
            background-color: {bg};
            color: {fg};
        }}
        h1, h2, h3 {{
            font-family: 'Poppins', 'Noto Sans Devanagari', sans-serif !important;
        }}
        .hero-banner {{
            background: linear-gradient(135deg, #2E7D32 0%, #66BB6A 100%);
            color: #FFFFFF;
            padding: 16px 24px;
            border-radius: 16px;
            margin-bottom: 16px;
            box-shadow: 0 4px 14px rgba(46, 125, 50, 0.18);
            animation: fadeIn 0.25s ease-in;
        }}
        .sdg-pill {{
            display: inline-block;
            background: rgba(255, 255, 255, 0.22);
            color: #FFFFFF;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 700;
            margin-right: 6px;
            margin-top: 6px;
        }}
        div[data-testid="stMetric"] {{
            background-color: {card_bg};
            border: {border};
            border-radius: 16px;
            padding: 12px 16px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }}
        .stButton > button {{
            min-height: 48px;
            border-radius: 12px;
            font-weight: 700;
        }}
        .easy-card-grid .stButton > button {{
            min-height: 96px;
            font-size: 1.05rem;
            white-space: pre-line;
        }}
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(4px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes pulseAlert {{
            0% {{ box-shadow: 0 0 0 0 rgba(229, 57, 53, 0.45); }}
            70% {{ box-shadow: 0 0 0 10px rgba(229, 57, 53, 0); }}
            100% {{ box-shadow: 0 0 0 0 rgba(229, 57, 53, 0); }}
        }}
        .red-verdict-pulse {{
            animation: pulseAlert 1.8s infinite;
        }}
        @media (max-width: 768px) {{
            .stHorizontalBlock {{
                flex-direction: column !important;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
