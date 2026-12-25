import streamlit as st
from data import load_sales,load_stock,load_customers,load_forecast,compact_rupees
from ui import hero,section

sales=load_sales(); stock=load_stock(); customers=load_customers(); forecast=load_forecast()
hero('Business Insights','A concise decision-support view generated from the current demonstration dataset.')
if sales.empty: st.info('No transaction data available.'); st.stop()
revenue=sales.revenue.sum(); orders=sales.order_id.nunique(); aov=revenue/orders if orders else 0
low=stock[stock.stock_quantity<=stock.reorder_level]
repeat=customers[(customers.orders>1)&(customers.orders.notna())]
active=customers[customers.orders>0]
top_cat=sales.groupby('category').revenue.sum().sort_values(ascending=False)
top_prod=sales.groupby('product_name').revenue.sum().sort_values(ascending=False)
section('Key observations','Automatically calculated from the prepared sales and inventory records.')
with st.container(border=True):
    st.markdown(f'**1. Revenue performance**  \nThe dataset records **{compact_rupees(revenue)}** across **{orders:,} orders**, with an average order value of **{compact_rupees(aov)}**.')
    st.markdown(f'**2. Leading category**  \n**{top_cat.index[0]}** is the largest revenue-contributing category, generating **{compact_rupees(top_cat.iloc[0])}**.')
    st.markdown(f'**3. Product performance**  \n**{top_prod.index[0]}** is the highest-revenue product at **{compact_rupees(top_prod.iloc[0])}**.')
    rate=len(repeat)/len(active) if len(active) else 0
    st.markdown(f'**4. Customer retention**  \n**{rate:.1%}** of customers with at least one order have placed more than one order.')
    st.markdown(f'**5. Inventory attention**  \n**{len(low)} products** are at or below their reorder level. Review these items before replenishment.')
    if not forecast.empty:
        demand=forecast.groupby('product_name').predicted_units.sum().sort_values(ascending=False)
        st.markdown(f'**6. Upcoming demand**  \nThe forecast estimates **{forecast.predicted_units.sum():,.0f} units** over 14 days. **{demand.index[0]}** has the highest predicted demand.')
section('Suggested actions')
with st.container(border=True):
    st.markdown('- Review low-stock products and compare available stock with forecast demand before placing replenishment orders.')
    st.markdown('- Monitor the leading revenue category and maintain sufficient stock for its best-performing products.')
    st.markdown('- Use RFM segments to prioritize customer engagement and retention activities.')
    st.markdown('- Re-train and re-evaluate the forecasting model when new transaction data becomes available.')
st.warning('These insights use demonstration records. Validate recommendations with actual business records before operational use.')
