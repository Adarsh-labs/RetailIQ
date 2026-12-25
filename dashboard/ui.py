
"""Reusable visual system for RetailIQ."""
import streamlit as st


CSS = """
<style>
:root {
    --ink: #172B3A;
    --muted: #718096;
    --teal: #0F9D91;
    --line: #E8EEF2;
    --surface: #FFFFFF;
    --bg: #F5F8FA;
}

.stApp {
    background: var(--bg);
}

.block-container {
    max-width: 1440px;
    padding: 1.8rem 2.4rem 3rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #102A38;
    border-right: 0;
}

[data-testid="stSidebar"] * {
    color: #EAF3F5 !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #B8CBD1 !important;
}

[data-testid="stSidebarNav"] {
    padding-top: .5rem;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #fff;
    border: 1px solid var(--line);
    padding: 17px 18px;
    border-radius: 15px;
    box-shadow: 0 5px 18px rgba(18,45,58,.04);
}

[data-testid="stMetricLabel"] {
    color: #718096;
    font-size: .82rem;
}

[data-testid="stMetricValue"] {
    color: var(--ink);
    font-weight: 750;
}

/* Hero header */
.hero {
    background: linear-gradient(
        112deg,
        #102A38 0%,
        #116C70 62%,
        #16A394 100%
    );
    padding: 25px 30px;
    border-radius: 20px;
    color: white;
    margin: 0 0 22px;
    box-shadow: 0 12px 28px rgba(16,65,73,.14);
}

.hero-inner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
}

.hero-copy {
    min-width: 0;
}

.hero h1 {
    color: #fff !important;
    font-size: 1.85rem;
    margin: 0 0 6px;
}

.hero p {
    color: #D9EEEE;
    margin: 0;
    font-size: .94rem;
}

/* RetailIQ brand logo */
.brand-lockup {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
    padding-left: 20px;
    border-left: 1px solid rgba(255,255,255,.3);
}

.brand-icon {
    width: 48px;
    height: 48px;
}

.brand-name {
    font-size: 1.55rem;
    font-weight: 800;
    letter-spacing: -.04em;
    color: #FFFFFF;
    white-space: nowrap;
}

.brand-name span {
    color: #70E0C4;
}

.brand-tagline {
    font-size: .68rem;
    color: #D9EEEE;
    white-space: nowrap;
}

/* Section styling */
h1, h2, h3 {
    color: var(--ink) !important;
    letter-spacing: -.025em;
}

.section-note {
    color: #718096;
    font-size: .86rem;
    margin-top: -8px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--line) !important;
    border-radius: 16px !important;
    background: white;
}

/* Tabs and buttons */
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}

.stTabs [data-baseweb="tab"] {
    padding: 9px 15px;
}

div.stButton > button,
div.stDownloadButton > button {
    border-radius: 10px;
    font-weight: 600;
}

/* Data tables */
[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 12px;
    overflow: hidden;
}

/* Responsive layout */
@media(max-width: 800px) {
    .block-container {
        padding: 1rem .8rem 2rem;
    }

    .hero {
        padding: 20px;
    }

    .hero h1 {
        font-size: 1.45rem;
    }

    .brand-icon {
        width: 38px;
        height: 38px;
    }

    .brand-name {
        font-size: 1.2rem;
    }

    .brand-tagline {
        font-size: .58rem;
    }
}

@media(max-width: 520px) {
    .brand-lockup {
        display: none;
    }
}
</style>
"""


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)



def hero(title, subtitle):
    html = (
        f'<div class="hero">'
        f'<div class="hero-inner">'
        f'<div class="hero-copy">'
        f'<h1>{title}</h1>'
        f'<p>{subtitle}</p>'
        f'</div>'
        f'<div class="brand-lockup">'
        f'<div style="font-size:38px;">🛒</div>'
        f'<div>'
        f'<div class="brand-name">Retail<span>IQ</span></div>'
        f'<div class="brand-tagline">Smart Retail. Smarter Decisions.</div>'
        f'</div>'
        f'</div>'
        f'</div>'
        f'</div>'
    )

    st.markdown(html, unsafe_allow_html=True)



def section(title, subtitle=None):
    st.subheader(title)

    if subtitle:
        st.markdown(
            f'<div class="section-note">{subtitle}</div>',
            unsafe_allow_html=True
        )























# """Reusable visual system for RetailIQ."""
# import streamlit as st

# CSS = '''
# <style>
# :root{--ink:#172B3A;--muted:#718096;--teal:#0F9D91;--line:#E8EEF2;--surface:#FFFFFF;--bg:#F5F8FA}
# .stApp{background:var(--bg)}
# .block-container{max-width:1440px;padding:1.8rem 2.4rem 3rem}
# [data-testid="stSidebar"]{background:#102A38;border-right:0}
# [data-testid="stSidebar"] *{color:#EAF3F5!important}
# [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#B8CBD1!important}
# [data-testid="stSidebarNav"]{padding-top:.5rem}
# [data-testid="stMetric"]{background:#fff;border:1px solid var(--line);padding:17px 18px;border-radius:15px;box-shadow:0 5px 18px rgba(18,45,58,.04)}
# [data-testid="stMetricLabel"]{color:#718096;font-size:.82rem}
# [data-testid="stMetricValue"]{color:var(--ink);font-weight:750}
# h1,h2,h3{color:var(--ink)!important;letter-spacing:-.025em}
# .hero{background:linear-gradient(112deg,#102A38 0%,#116C70 62%,#16A394 100%);padding:25px 30px;border-radius:20px;color:white;margin:0 0 22px;box-shadow:0 12px 28px rgba(16,65,73,.14)}
# .hero h1{color:#fff!important;font-size:1.85rem;margin:0 0 6px}.hero p{color:#D9EEEE;margin:0;font-size:.94rem}
# .section-note{color:#718096;font-size:.86rem;margin-top:-8px}
# div[data-testid="stVerticalBlockBorderWrapper"]{border-color:var(--line)!important;border-radius:16px!important;background:white}
# .stTabs [data-baseweb="tab-list"]{gap:10px}.stTabs [data-baseweb="tab"]{padding:9px 15px}
# div.stButton>button,div.stDownloadButton>button{border-radius:10px;font-weight:600}
# [data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
# @media(max-width:800px){.block-container{padding:1rem .8rem 2rem}.hero{padding:20px}.hero h1{font-size:1.45rem}}
# </style>'''

# def apply_style(): st.markdown(CSS,unsafe_allow_html=True)
# def hero(title,subtitle): st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)
# def section(title,subtitle=None):
#     st.subheader(title)
#     if subtitle: st.markdown(f'<div class="section-note">{subtitle}</div>',unsafe_allow_html=True)
