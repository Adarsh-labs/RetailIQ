"""RetailIQ | Intelligent Retail Analytics and Predictive Decision Support."""
import streamlit as st
from ui import apply_style

st.set_page_config(page_title='RetailIQ | Retail Intelligence',page_icon='📊',layout='wide',initial_sidebar_state='expanded')
apply_style()
st.sidebar.markdown('## 🟢 RetailIQ')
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
st.sidebar.caption('DEMO ENVIRONMENT • ILLUSTRATIVE DATA')
nav.run()
