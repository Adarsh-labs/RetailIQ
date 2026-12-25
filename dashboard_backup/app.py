"""RetailIQ dashboard. Run: streamlit run dashboard/app.py"""

import streamlit as st

from ui import apply_style

st.set_page_config(page_title="RetailIQ", layout="wide")

apply_style()
st.sidebar.markdown('<div class="brand">RetailIQ</div>', unsafe_allow_html=True)

page = st.navigation([
    st.Page("views/overview.py", title="Executive overview", default=True),
])

st.sidebar.caption("All figures use synthetic demonstration data.")
page.run()
