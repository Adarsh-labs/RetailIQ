import plotly.express as px
import streamlit as st
from data import load_customers,load_rfm,compact_rupees
from ui import hero,section

customers=load_customers(); rfm=load_rfm()
hero('Customer Analytics','Explore customer value, repeat purchasing and RFM-based segments.')
if customers.empty: st.info('No customer records found.'); st.stop()
active=customers[customers.orders>0]; repeat=active[active.orders>1]
a,b,c,d=st.columns(4); a.metric('Registered customers',f'{len(customers):,}'); b.metric('Customers with orders',f'{len(active):,}'); c.metric('Repeat customers',f'{len(repeat):,}'); d.metric('Repeat customer rate',f'{len(repeat)/len(active):.1%}' if len(active) else '0%')
st.write('')
left,right=st.columns(2,gap='large')
with left,st.container(border=True):
    section('Customer segments','RFM segmentation from the prepared customer analysis dataset')
    if not rfm.empty and 'customer_segment' in rfm:
        seg=rfm.customer_segment.value_counts().rename_axis('segment').reset_index(name='customers')
        fig=px.pie(seg,names='segment',values='customers',hole=.58); fig.update_layout(height=330,margin=dict(l=0,r=0,t=10,b=0),paper_bgcolor='white',legend_title_text=''); st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
    else: st.warning('RFM report not found. Run the RFM analysis script.')
with right,st.container(border=True):
    section('Revenue by customer city')
    city=customers.groupby('city',as_index=False).spend.sum().nlargest(10,'spend').sort_values('spend')
    fig=px.bar(city,x='spend',y='city',orientation='h',labels={'spend':'Revenue','city':''},color_discrete_sequence=['#397F89']); fig.update_layout(height=330,margin=dict(l=0,r=5,t=10,b=0),paper_bgcolor='white'); st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
left,right=st.columns(2,gap='large')
with left,st.container(border=True):
    section('Top customers by spending')
    top=customers.nlargest(10,'spend')[['customer_name','city','orders','spend']].copy(); top['spend']=top.spend.map(compact_rupees); st.dataframe(top,hide_index=True,use_container_width=True)
with right,st.container(border=True):
    section('RFM segment summary')
    if not rfm.empty:
        summary=rfm.groupby('customer_segment').agg(customers=('customer_id','count'),avg_frequency=('frequency','mean'),avg_monetary=('monetary','mean')).reset_index()
        summary['avg_monetary']=summary.avg_monetary.round(0).map(compact_rupees); summary['avg_frequency']=summary.avg_frequency.round(1); st.dataframe(summary,hide_index=True,use_container_width=True)
    else: st.info('RFM summary is unavailable.')
st.caption('Customer metrics are calculated from the available demonstration records.')
