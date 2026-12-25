import pandas as pd
import plotly.express as px
import streamlit as st
from data import load_sales,compact_rupees,CATEGORY_COLORS
from ui import hero,section

df=load_sales()
hero('Sales Analytics','Understand revenue trends, order patterns and product performance.')
if df.empty: st.info('No sales data available.'); st.stop()
with st.sidebar:
    st.markdown('### Sales filters')
    date_range=st.date_input('Date range',(df.order_date.min().date(),df.order_date.max().date()),min_value=df.order_date.min().date(),max_value=df.order_date.max().date(),key='sales_dates')
    selected_cats=st.multiselect('Categories',sorted(df.category.unique()),key='sales_categories')
if not isinstance(date_range,(tuple,list)) or len(date_range)!=2: st.info('Select a start and end date.'); st.stop()
d1,d2=date_range
df=df[df.order_date.between(pd.Timestamp(d1),pd.Timestamp(d2))]
if selected_cats: df=df[df.category.isin(selected_cats)]
if df.empty: st.warning('No sales match these filters.'); st.stop()
rev=df.revenue.sum(); n=df.order_id.nunique(); c1,c2,c3,c4=st.columns(4)
c1.metric('Revenue',compact_rupees(rev)); c2.metric('Orders',f'{n:,}'); c3.metric('Average order value',compact_rupees(rev/n if n else 0)); c4.metric('Units sold',f'{df.quantity.sum():,.0f}')
st.write('')
left,right=st.columns([1.5,1],gap='large')
with left,st.container(border=True):
    section('Revenue over time')
    freq='D' if (d2-d1).days<=90 else 'M'
    x=df.assign(period=df.order_date.dt.to_period(freq).dt.start_time).groupby('period',as_index=False).revenue.sum()
    fig=px.line(x,x='period',y='revenue',markers=True,labels={'period':'','revenue':'Revenue'},color_discrete_sequence=['#0F9D91']); fig.update_layout(height=330,margin=dict(l=5,r=5,t=15,b=5),paper_bgcolor='white')
    st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
with right,st.container(border=True):
    section('Category contribution')
    x=df.groupby('category',as_index=False).revenue.sum()
    fig=px.pie(x,names='category',values='revenue',hole=.58,color='category',color_discrete_map=CATEGORY_COLORS); fig.update_layout(height=330,margin=dict(l=0,r=0,t=10,b=0),paper_bgcolor='white')
    st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
left,right=st.columns(2,gap='large')
with left,st.container(border=True):
    section('Best-selling products by revenue')
    x=df.groupby(['product_name','category'],as_index=False).agg(revenue=('revenue','sum'),units=('quantity','sum')).sort_values('revenue',ascending=False).head(10)
    st.dataframe(x.style.format({'revenue':'₹{:,.0f}','units':'{:,.0f}'}),hide_index=True,use_container_width=True)
with right,st.container(border=True):
    section('Order activity by weekday')
    x=df.assign(weekday=df.order_date.dt.day_name()).groupby('weekday',as_index=False).order_id.nunique()
    order=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']; x['weekday']=pd.Categorical(x.weekday,order,ordered=True); x=x.sort_values('weekday')
    fig=px.bar(x,x='weekday',y='order_id',labels={'weekday':'','order_id':'Orders'},color_discrete_sequence=['#E9A23B']); fig.update_layout(height=300,margin=dict(l=0,r=0,t=10,b=0),paper_bgcolor='white')
    st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
st.caption("Sales figures are calculated from the project's demonstration records.")
