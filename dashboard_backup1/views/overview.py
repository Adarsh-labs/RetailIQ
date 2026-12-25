import pandas as pd
import plotly.express as px
import streamlit as st
from data import load_sales,load_stock,load_customers,compact_rupees,CATEGORY_COLORS
from ui import hero,section

sales=load_sales(); stock=load_stock(); customers=load_customers()
if sales.empty: st.warning('No sales data found in the SQLite database.'); st.stop()
start,end=sales.order_date.min().date(),sales.order_date.max().date()
with st.sidebar:
    st.markdown('### Dashboard filters')
    dates=st.date_input('Order date range',(start,end),min_value=start,max_value=end,key='overview_dates')
    cats=st.multiselect('Product categories',sorted(sales.category.unique()),key='overview_cats')
if not isinstance(dates,(tuple,list)) or len(dates)!=2: st.info('Select a start and end date.'); st.stop()
df=sales[sales.order_date.between(pd.Timestamp(dates[0]),pd.Timestamp(dates[1]))]
if cats: df=df[df.category.isin(cats)]
if df.empty: st.info('No records match the selected filters.'); st.stop()
revenue=df.revenue.sum(); orders=df.order_id.nunique(); aov=revenue/orders if orders else 0
low=stock[stock.stock_quantity<=stock.reorder_level]
hero('Executive Overview','A consolidated view of sales, customers and inventory performance.')
a,b,c,d=st.columns(4)
a.metric('Total Revenue',compact_rupees(revenue),help='Revenue within selected date range')
b.metric('Total Orders',f'{orders:,}')
c.metric('Average Order Value',compact_rupees(aov))
d.metric('Low Stock Products',f'{len(low)}',delta='Needs attention' if len(low) else 'Healthy',delta_color='inverse')
st.write('')
left,right=st.columns([1.65,1],gap='large')
with left,st.container(border=True):
    section('Revenue trend','Sales performance over the selected period')
    freq='D' if (dates[1]-dates[0]).days<=90 else 'W'
    trend=df.assign(period=df.order_date.dt.to_period(freq).dt.start_time).groupby('period',as_index=False).revenue.sum()
    fig=px.area(trend,x='period',y='revenue',labels={'period':'','revenue':'Revenue'},color_discrete_sequence=['#0F9D91'])
    fig.update_traces(line_width=3,fillcolor='rgba(15,157,145,.12)'); fig.update_layout(height=320,margin=dict(l=5,r=5,t=15,b=5),paper_bgcolor='white',plot_bgcolor='white')
    st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
with right,st.container(border=True):
    section('Revenue by category')
    cat=df.groupby('category',as_index=False).revenue.sum()
    fig=px.pie(cat,names='category',values='revenue',hole=.64,color='category',color_discrete_map=CATEGORY_COLORS)
    fig.update_layout(height=320,margin=dict(l=0,r=0,t=10,b=5),legend_title_text='',paper_bgcolor='white')
    st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
left,right=st.columns(2,gap='large')
with left,st.container(border=True):
    section('Top performing products')
    top=df.groupby('product_name',as_index=False).revenue.sum().nlargest(7,'revenue').sort_values('revenue')
    fig=px.bar(top,x='revenue',y='product_name',orientation='h',labels={'revenue':'Revenue','product_name':''},color_discrete_sequence=['#397F89'])
    fig.update_layout(height=310,margin=dict(l=0,r=5,t=10,b=5),paper_bgcolor='white',plot_bgcolor='white')
    st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
with right,st.container(border=True):
    section('Inventory watchlist')
    if low.empty: st.success('All products are above their reorder levels.')
    else: st.dataframe(low[['product_name','category','stock_quantity','reorder_level']].head(8),hide_index=True,use_container_width=True)
st.caption('Illustrative business dataset • Figures update when the SQLite database is updated.')
