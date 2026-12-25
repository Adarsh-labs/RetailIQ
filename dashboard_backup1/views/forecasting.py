import plotly.express as px
import streamlit as st
from data import load_forecast,load_model_metrics,compact_rupees
from ui import hero,section

fc=load_forecast(); metrics=load_model_metrics()
hero('Demand Forecasting','Machine-learning-based product demand estimates for the next 14 days.')
if fc.empty: st.warning('Forecast file not found. Run the forecasting pipeline before opening this page.'); st.stop()
start,end=fc.date.min().date(),fc.date.max().date(); total=fc.predicted_units.sum()
a,b,c=st.columns(3); a.metric('Forecast horizon','14 days'); b.metric('Products forecasted',fc.product_id.nunique()); c.metric('Total predicted units',f'{total:,.0f}')
st.caption(f'Forecast period: {start:%d %b %Y} – {end:%d %b %Y} • Historical demonstration data')
st.write('')
left,right=st.columns([1.5,1],gap='large')
with left,st.container(border=True):
    section('Daily predicted demand')
    daily=fc.groupby('date',as_index=False).predicted_units.sum()
    fig=px.line(daily,x='date',y='predicted_units',markers=True,labels={'date':'','predicted_units':'Predicted units'},color_discrete_sequence=['#0F9D91']); fig.update_layout(height=330,margin=dict(l=5,r=5,t=10,b=5),paper_bgcolor='white'); st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
with right,st.container(border=True):
    section('Top products by forecast demand')
    top=fc.groupby('product_name',as_index=False).predicted_units.sum().nlargest(10,'predicted_units').sort_values('predicted_units')
    fig=px.bar(top,x='predicted_units',y='product_name',orientation='h',labels={'predicted_units':'Predicted units','product_name':''},color_discrete_sequence=['#397F89']); fig.update_layout(height=330,margin=dict(l=0,r=5,t=10,b=0),paper_bgcolor='white'); st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
with st.container(border=True):
    section('Model evaluation','Chronological test-set comparison; lower error values are better.')
    if not metrics.empty:
        st.dataframe(metrics.style.format({'MAE':'{:.3f}','RMSE':'{:.3f}','WAPE_%':'{:.2f}%'}),hide_index=True,use_container_width=True)
        best=metrics.sort_values('MAE').iloc[0]
        st.success(f"Best tested model: {best['method']} | MAE {best['MAE']:.3f} | WAPE {best['WAPE_%']:.2f}%")
    else: st.info('Model evaluation report is not available.')
with st.container(border=True):
    section('14-day product forecast')
    products=sorted(fc.product_name.unique()); selected=st.selectbox('Choose product',products)
    detail=fc[fc.product_name==selected][['date','predicted_units']].copy(); detail['predicted_units']=detail.predicted_units.round(2)
    st.dataframe(detail,hide_index=True,use_container_width=True)
st.caption('Forecasts are model-based estimates from historical demonstration records. Validate them against actual business records before operational use.')
