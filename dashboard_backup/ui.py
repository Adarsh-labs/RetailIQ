"""Shared look for all dashboard pages."""

import base64
from html import escape

import streamlit as st

STYLE = """
<style>
.block-container {padding: 1.5rem 2rem 3rem; max-width: 1280px;}
h3 {font-size: 1.05rem !important; padding-top: 0 !important;}
[class*="st-key-panel"] {background: #FFFFFF; box-shadow: 0 6px 20px rgba(15,36,48,.07);}
.brand {font-size: 1.7rem; font-weight: 800; color: #FFFFFF;}
.hero {background: linear-gradient(115deg, #0C2630, #0F6E78 70%, #0EA5A4);
       border-radius: 18px; padding: 1.5rem 1.8rem; color: #FFFFFF;}
.hero .title {font-size: 1.9rem; font-weight: 800;}
.hero .sub {opacity: .85;}
.cards {display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 1rem;}
.card {border-radius: 16px; padding: 1.1rem 1.2rem .8rem; color: #FFFFFF;
       box-shadow: 0 10px 24px rgba(15,36,48,.16);}
.card .label {font-size: .9rem; opacity: .92;}
.card .value {font-size: 1.9rem; font-weight: 800; line-height: 1.3;}
.card .note {font-size: .8rem; opacity: .92; min-height: 1.3rem;}
.card img {width: 100%; height: 36px; margin-top: .4rem;}
.rank {margin-bottom: .75rem;}
.rank .head {display: flex; justify-content: space-between; font-size: .9rem;}
.rank .track {background: #EEF2F6; border-radius: 9px; height: 9px;}
.rank .fill {border-radius: 9px; height: 9px;}
.insight {border-left: 5px solid; border-radius: 10px; background: #F6F8FB;
          padding: .8rem 1rem; margin-bottom: .7rem;}
</style>
"""


def apply_style():
    st.markdown(STYLE, unsafe_allow_html=True)


def hero(title, subtitle):
    st.html(f'<div class="hero"><div class="title">{escape(title)}</div>'
            f'<div class="sub">{escape(subtitle)}</div></div>')


def sparkline(values):
    """Small trend line drawn inside a card."""
    values = list(values)
    if len(values) < 2:
        return ""
    low, high = min(values), max(values)
    span = (high - low) or 1
    points = " ".join(
        f"{i * 200 / (len(values) - 1):.1f},{32 - (v - low) / span * 28:.1f}"
        for i, v in enumerate(values)
    )
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 36" '
           'preserveAspectRatio="none">'
            f'<polyline points="{points}" fill="none" stroke="white" '
            'stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg>')
    encoded = base64.b64encode(svg.encode()).decode()
    return f'<img alt="" src="data:image/svg+xml;base64,{encoded}">'


def card(label, value, note, colors, trend=()):
    return (f'<div class="card" style="background:linear-gradient(135deg,{colors})">'
            f'<div class="label">{label}</div><div class="value">{value}</div>'
            f'<div class="note">{note}</div>{sparkline(trend)}</div>')
