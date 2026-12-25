"""RetailIQ | Intelligent Retail Analytics and Predictive Decision Support."""
import streamlit as st
from ui import apply_style

st.set_page_config(page_title='RetailIQ | Retail Intelligence',page_icon='📊',layout='wide',initial_sidebar_state='expanded')
apply_style()

#st.sidebar.markdown('## 🟢 RetailIQ')
st.sidebar.markdown(
    '<div style="text-align:center;padding:12px 0 18px;">'
    '<div style="font-size:42px;">🛒</div>'
    '<div style="font-size:27px;font-weight:800;">'
    'Retail<span style="color:#70E0C4;">IQ</span>'
    '</div>'
    '<div style="font-size:11px;color:#B8CBD1;">'
    'Smart Retail. Smarter Decisions.'
    '</div></div>',
    unsafe_allow_html=True
)


st.sidebar.caption('RETAIL INTELLIGENCE PLATFORM')
st.sidebar.markdown('---')
pages = [
    st.Page('views/overview.py',title='Executive Overview',icon='🏠',default=True),
    st.Page('views/sales.py',title='Sales Analytics',icon='📈'),
    st.Page('views/customers.py',title='Customer Analytics',icon='👥'),
    st.Page('views/inventory.py',title='Inventory Management',icon='📦'),
    st.Page('views/forecasting.py',title='Demand Forecasting',icon='🔮'),
    st.Page('views/insights.py',title='Business Insights',icon='💡'),
]
nav=st.navigation(pages)
st.sidebar.markdown('---')
st.sidebar.caption('Retail analytics demonstration environment.')
nav.run()
