
import pandas as pd
import plotly.express as px
import streamlit as st

from data import load_forecast, load_model_metrics, compact_rupees
from ui import hero, section


# --------------------------------------------------
# 1. LOAD FORECAST DATA
# --------------------------------------------------

fc = load_forecast()
metrics = load_model_metrics()

hero(
    "Demand Forecasting",
    "AI-powered product demand forecasting and predictive analysis."
)

if fc.empty:
    st.warning(
        "Forecast data not found. "
        "Please run the forecasting pipeline first."
    )
    st.stop()

fc = fc.copy()
fc["date"] = pd.to_datetime(fc["date"])
fc["predicted_units"] = pd.to_numeric(
    fc["predicted_units"], errors="coerce"
).fillna(0)

fc = fc.sort_values("date")

start = fc["date"].min()
end = fc["date"].max()

total_units = fc["predicted_units"].sum()
product_count = fc["product_id"].nunique()
forecast_days = fc["date"].nunique()


# --------------------------------------------------
# 2. KPI CARDS
# --------------------------------------------------

st.write("")

a, b, c = st.columns(3)

a.metric(
    "Forecast Horizon",
    f"{forecast_days} Days"
)

b.metric(
    "Products Forecasted",
    f"{product_count:,}"
)

c.metric(
    "Expected Demand",
    f"{total_units:,.0f} Units"
)

st.caption(
    f"Forecast Period: {start:%d %b %Y} – "
    f"{end:%d %b %Y}"
)

st.write("")


# --------------------------------------------------
# 3. FORECAST FILTERS
# --------------------------------------------------

section("Forecast Explorer")

filter_col1, filter_col2 = st.columns(2)

with filter_col1:
    horizon = st.selectbox(
        "Forecast Period",
        options=[7, 14],
        format_func=lambda x: f"Next {x} Days",
        index=1
    )

with filter_col2:
    products = sorted(fc["product_name"].dropna().unique())

    selected_product = st.selectbox(
        "Select Product",
        options=["All Products"] + products
    )

available_dates = sorted(fc["date"].unique())
selected_dates = available_dates[:horizon]

filtered = fc[fc["date"].isin(selected_dates)].copy()

if selected_product != "All Products":
    filtered = filtered[
        filtered["product_name"] == selected_product
    ]

if filtered.empty:
    st.info("No forecast records available for this selection.")
    st.stop()


# --------------------------------------------------
# 4. FILTERED SUMMARY
# --------------------------------------------------

filtered_total = filtered["predicted_units"].sum()

st.write("")

x, y = st.columns(2)

x.metric(
    "Selected Period Demand",
    f"{filtered_total:,.0f} Units"
)

y.metric(
    "Average Daily Demand",
    f"{filtered_total / max(filtered['date'].nunique(), 1):,.1f} Units"
)

st.write("")


# --------------------------------------------------
# 5. DAILY DEMAND TREND
# --------------------------------------------------

with st.container(border=True):

    section(
        "Demand Forecast Trend",
        "Expected daily demand based on the selected filters."
    )

    daily = (
        filtered.groupby("date", as_index=False)
        ["predicted_units"].sum()
    )

    fig = px.line(
        daily,
        x="date",
        y="predicted_units",
        markers=True,
        labels={
            "date": "Forecast Date",
            "predicted_units": "Predicted Units"
        },
        color_discrete_sequence=["#0F9D91"]
    )

    fig.update_layout(
        height=350,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="white",
        plot_bgcolor="white",
        hovermode="x unified"
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=7)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# --------------------------------------------------
# 6. TOP PRODUCTS
# --------------------------------------------------

if selected_product == "All Products":

    with st.container(border=True):

        section(
            "Top Products by Expected Demand",
            "Products with the highest predicted sales volume."
        )

        top = (
            filtered.groupby("product_name", as_index=False)
            ["predicted_units"].sum()
            .nlargest(10, "predicted_units")
            .sort_values("predicted_units")
        )

        fig = px.bar(
            top,
            x="predicted_units",
            y="product_name",
            orientation="h",
            labels={
                "predicted_units": "Predicted Units",
                "product_name": ""
            },
            color_discrete_sequence=["#397F89"]
        )

        fig.update_layout(
            height=350,
            margin=dict(l=5, r=10, t=10, b=10),
            paper_bgcolor="white",
            plot_bgcolor="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# --------------------------------------------------
# 7. MODEL PERFORMANCE
# --------------------------------------------------

with st.container(border=True):

    section(
        "Model Performance",
        "Chronological test-set evaluation. Lower error values indicate better performance."
    )

    if not metrics.empty:

        display_metrics = metrics.copy()

        format_dict = {}

        for column in ["MAE", "RMSE"]:
            if column in display_metrics.columns:
                format_dict[column] = "{:.3f}"

        if "WAPE_%" in display_metrics.columns:
            format_dict["WAPE_%"] = "{:.2f}%"

        st.dataframe(
            display_metrics.style.format(format_dict),
            hide_index=True,
            use_container_width=True
        )

        if "MAE" in display_metrics.columns:
            best = display_metrics.loc[
                display_metrics["MAE"].idxmin()
            ]

            st.success(
                f"Best tested model: {best['method']} | "
                f"MAE: {best['MAE']:.3f}"
            )

    else:
        st.info("Model evaluation report is not available.")


# --------------------------------------------------
# 8. PRODUCT FORECAST TABLE
# --------------------------------------------------

with st.container(border=True):

    section(
        "Detailed Product Forecast",
        "Expected product-wise demand for the selected forecast period."
    )

    detail = filtered[
        ["date", "product_name", "predicted_units"]
    ].copy()

    detail["date"] = detail["date"].dt.strftime("%d %b %Y")

    detail["predicted_units"] = (
        detail["predicted_units"].round(2)
    )

    detail = detail.rename(
        columns={
            "date": "Forecast Date",
            "product_name": "Product",
            "predicted_units": "Predicted Units"
        }
    )

    st.dataframe(
        detail,
        hide_index=True,
        use_container_width=True
    )

    csv_data = filtered[
        ["date", "product_id", "product_name", "predicted_units"]
    ].to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Forecast Report",
        data=csv_data,
        file_name="retailiq_demand_forecast.csv",
        mime="text/csv",
        use_container_width=True
    )


# --------------------------------------------------
# 9. INFORMATION
# --------------------------------------------------

st.caption(
    "Demand forecasts are estimates generated from historical "
    "business records. Actual demand may vary."
)











# import plotly.express as px
# import streamlit as st
# from data import load_forecast,load_model_metrics,compact_rupees
# from ui import hero,section

# fc=load_forecast(); metrics=load_model_metrics()
# hero('Demand Forecasting','Machine-learning-based product demand estimates for the next 14 days.')
# if fc.empty: st.warning('Forecast file not found. Run the forecasting pipeline before opening this page.'); st.stop()
# start,end=fc.date.min().date(),fc.date.max().date(); total=fc.predicted_units.sum()
# a,b,c=st.columns(3); a.metric('Forecast horizon','14 days'); b.metric('Products forecasted',fc.product_id.nunique()); c.metric('Total predicted units',f'{total:,.0f}')
# st.caption(f'Forecast period: {start:%d %b %Y} – {end:%d %b %Y} • Demonstration training data')
# st.write('')
# left,right=st.columns([1.5,1],gap='large')
# with left,st.container(border=True):
#     section('Daily predicted demand')
#     daily=fc.groupby('date',as_index=False).predicted_units.sum()
#     fig=px.line(daily,x='date',y='predicted_units',markers=True,labels={'date':'','predicted_units':'Predicted units'},color_discrete_sequence=['#0F9D91']); fig.update_layout(height=330,margin=dict(l=5,r=5,t=10,b=5),paper_bgcolor='white'); st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
# with right,st.container(border=True):
#     section('Top products by forecast demand')
#     top=fc.groupby('product_name',as_index=False).predicted_units.sum().nlargest(10,'predicted_units').sort_values('predicted_units')
#     fig=px.bar(top,x='predicted_units',y='product_name',orientation='h',labels={'predicted_units':'Predicted units','product_name':''},color_discrete_sequence=['#397F89']); fig.update_layout(height=330,margin=dict(l=0,r=5,t=10,b=0),paper_bgcolor='white'); st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
# with st.container(border=True):
#     section('Model evaluation','Chronological test-set comparison; lower error values are better.')
#     if not metrics.empty:
#         st.dataframe(metrics.style.format({'MAE':'{:.3f}','RMSE':'{:.3f}','WAPE_%':'{:.2f}%'}),hide_index=True,use_container_width=True)
#         best=metrics.sort_values('MAE').iloc[0]
#         st.success(f"Best tested model: {best['method']} | MAE {best['MAE']:.3f} | WAPE {best['WAPE_%']:.2f}%")
#     else: st.info('Model evaluation report is not available.')
# with st.container(border=True):
#     section('14-day product forecast')
#     products=sorted(fc.product_name.unique()); selected=st.selectbox('Choose product',products)
#     detail=fc[fc.product_name==selected][['date','predicted_units']].copy(); detail['predicted_units']=detail.predicted_units.round(2)
#     st.dataframe(detail,hide_index=True,use_container_width=True)
# st.caption('Forecasts are model-based estimates from historical demonstration records, not guarantees of future demand.')
