import pandas as pd
import plotly.express as px
import streamlit as st
from data import load_stock,compact_rupees
from ui import hero,section

stock=load_stock()
hero('Inventory Management','Monitor stock availability, identify reorder priorities and estimate inventory value.')
if stock.empty: st.info('No product inventory found.'); st.stop()
low=stock[stock.stock_quantity<=stock.reorder_level]; out=stock[stock.stock_quantity<=0]; value=stock.stock_value.sum()
a,b,c,d=st.columns(4); a.metric('Total products',len(stock)); b.metric('Inventory value',compact_rupees(value)); c.metric('Low stock',len(low)); d.metric('Out of stock',len(out))
st.write('')
left,right=st.columns([1.35,1],gap='large')
with left,st.container(border=True):
    section('Stock level by product')
    x=stock.sort_values('stock_quantity').copy(); x['status']=x.apply(lambda r:'Out of stock' if r.stock_quantity<=0 else ('Low stock' if r.stock_quantity<=r.reorder_level else 'Healthy'),axis=1)
    fig=px.bar(x,x='stock_quantity',y='product_name',color='status',orientation='h',color_discrete_map={'Healthy':'#0F9D91','Low stock':'#E9A23B','Out of stock':'#D9534F'},labels={'stock_quantity':'Units in stock','product_name':''}); fig.update_layout(height=570,margin=dict(l=0,r=5,t=10,b=5),paper_bgcolor='white',legend_title_text=''); st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
with right,st.container(border=True):
    section('Inventory value by category')
    x=stock.groupby('category',as_index=False).stock_value.sum()
    fig=px.pie(x,names='category',values='stock_value',hole=.58); fig.update_layout(height=300,margin=dict(l=0,r=0,t=10,b=0),paper_bgcolor='white',legend_title_text=''); st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
    section('Reorder watchlist')
    if low.empty: st.success('No products currently need replenishment.')
    else: st.dataframe(low[['product_name','category','stock_quantity','reorder_level']].sort_values('stock_quantity'),hide_index=True,use_container_width=True)
with st.container(border=True):
    section('Complete stock register')
    view=stock[['product_id','product_name','category','unit','stock_quantity','reorder_level','stock_value']].copy(); view['stock_value']=view.stock_value.map(compact_rupees)
    st.dataframe(view,hide_index=True,use_container_width=True)
st.caption('Inventory is calculated from opening stock and recorded inventory movements in SQLite.')
