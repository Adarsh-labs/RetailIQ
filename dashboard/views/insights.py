
import pandas as pd
import plotly.express as px
import streamlit as st

from data import (
    load_sales,
    load_stock,
    load_customers,
    load_forecast,
    compact_rupees,
)
from ui import hero, section


# --------------------------------------------------
# 1. Load dashboard data
# --------------------------------------------------

sales = load_sales()
stock = load_stock()
customers = load_customers()
forecast = load_forecast()

hero(
    "Business Insights",
    "Business performance observations and data-driven recommendations."
)


# --------------------------------------------------
# 2. Prepare data safely
# --------------------------------------------------

if not sales.empty:
    sales = sales.copy()
    sales["order_date"] = pd.to_datetime(
        sales["order_date"], errors="coerce"
    )
    sales["revenue"] = pd.to_numeric(
        sales["revenue"], errors="coerce"
    ).fillna(0)
    sales["quantity"] = pd.to_numeric(
        sales["quantity"], errors="coerce"
    ).fillna(0)

if not stock.empty:
    stock = stock.copy()
    stock["stock_quantity"] = pd.to_numeric(
        stock["stock_quantity"], errors="coerce"
    ).fillna(0)
    stock["reorder_level"] = pd.to_numeric(
        stock["reorder_level"], errors="coerce"
    ).fillna(0)

if not customers.empty:
    customers = customers.copy()
    customers["orders"] = pd.to_numeric(
        customers["orders"], errors="coerce"
    ).fillna(0)
    customers["spend"] = pd.to_numeric(
        customers["spend"], errors="coerce"
    ).fillna(0)

if not forecast.empty:
    forecast = forecast.copy()
    forecast["date"] = pd.to_datetime(
        forecast["date"], errors="coerce"
    )
    forecast["predicted_units"] = pd.to_numeric(
        forecast["predicted_units"], errors="coerce"
    ).fillna(0)


# --------------------------------------------------
# 3. Key performance indicators
# --------------------------------------------------

revenue = sales["revenue"].sum() if not sales.empty else 0
order_count = sales["order_id"].nunique() if not sales.empty else 0
aov = revenue / order_count if order_count else 0

active_customers = (
    customers[customers["orders"] > 0]
    if not customers.empty else pd.DataFrame()
)

repeat_customers = (
    active_customers[active_customers["orders"] > 1]
    if not active_customers.empty else pd.DataFrame()
)

retention_rate = (
    len(repeat_customers) / len(active_customers) * 100
    if len(active_customers) else 0
)

low_stock = (
    stock[stock["stock_quantity"] <= stock["reorder_level"]]
    if not stock.empty else pd.DataFrame()
)

total_products = len(stock)
low_stock_count = len(low_stock)


section(
    "Business Performance",
    "A snapshot of the current business records."
)

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Revenue", compact_rupees(revenue))
k2.metric("Total Orders", f"{order_count:,}")
k3.metric("Average Order Value", compact_rupees(aov))
k4.metric("Repeat Customer Rate", f"{retention_rate:.1f}%")

st.write("")

k5, k6 = st.columns(2)
k5.metric("Products Requiring Attention", f"{low_stock_count}")
k6.metric("Total Products Monitored", f"{total_products}")


# --------------------------------------------------
# 4. Sales performance
# --------------------------------------------------

section(
    "Sales Performance",
    "Understand which categories and products contribute most to revenue."
)

if sales.empty:
    st.info("Sales records are not available yet.")
else:
    category_sales = (
        sales.groupby("category", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )

    product_sales = (
        sales.groupby("product_name", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )

    left, right = st.columns(2)

    with left:
        with st.container(border=True):
            section("Revenue by Category")

            fig = px.bar(
                category_sales,
                x="category",
                y="revenue",
                labels={
                    "category": "Category",
                    "revenue": "Revenue (₹)"
                },
                color_discrete_sequence=["#0F9D91"],
            )
            fig.update_layout(
                height=330,
                margin=dict(l=10, r=10, t=15, b=10),
                paper_bgcolor="white",
                plot_bgcolor="white",
            )
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with right:
        with st.container(border=True):
            section("Top 10 Products by Revenue")

            top_products = product_sales.head(10).sort_values("revenue")

            fig = px.bar(
                top_products,
                x="revenue",
                y="product_name",
                orientation="h",
                labels={
                    "product_name": "Product",
                    "revenue": "Revenue (₹)"
                },
                color_discrete_sequence=["#397F89"],
            )
            fig.update_layout(
                height=330,
                margin=dict(l=10, r=10, t=15, b=10),
                paper_bgcolor="white",
                plot_bgcolor="white",
            )
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

    if not category_sales.empty and not product_sales.empty:
        st.info(
            f"**Leading category:** {category_sales.iloc[0]['category']} "
            f"({compact_rupees(category_sales.iloc[0]['revenue'])})  \n"
            f"**Top product:** {product_sales.iloc[0]['product_name']} "
            f"({compact_rupees(product_sales.iloc[0]['revenue'])})"
        )


# --------------------------------------------------
# 5. Customer insights
# --------------------------------------------------

section(
    "Customer Insights",
    "Understand customer activity and repeat purchasing behaviour."
)

c1, c2 = st.columns(2)

with c1:
    with st.container(border=True):
        section("Customer Overview")

        st.metric("Total Customers", f"{len(customers):,}")
        st.metric("Customers with Orders", f"{len(active_customers):,}")
        st.metric("Repeat Customers", f"{len(repeat_customers):,}")

with c2:
    with st.container(border=True):
        section("Retention Observation")

        st.metric("Repeat Customer Rate", f"{retention_rate:.1f}%")

        if len(active_customers):
            st.write(
                f"{len(repeat_customers):,} out of "
                f"{len(active_customers):,} active customers "
                "have placed more than one order."
            )
        else:
            st.info("Customer order activity is not available.")

st.caption(
    "Repeat customer rate = customers with more than one order "
    "divided by customers with at least one order."
)


# --------------------------------------------------
# 6. Inventory attention
# --------------------------------------------------

section(
    "Inventory Attention",
    "Products whose current stock is at or below their reorder level."
)

if low_stock.empty:
    st.success("No products are currently at or below their reorder level.")
else:
    display_stock = low_stock[
        [
            "product_name",
            "category",
            "stock_quantity",
            "reorder_level",
            "unit",
        ]
    ].copy()

    display_stock = display_stock.rename(
        columns={
            "product_name": "Product",
            "category": "Category",
            "stock_quantity": "Current Stock",
            "reorder_level": "Reorder Level",
            "unit": "Unit",
        }
    )

    st.dataframe(
        display_stock,
        hide_index=True,
        use_container_width=True,
    )

    st.warning(
        f"{len(low_stock)} product(s) need an inventory review. "
        "Check their current stock before replenishment."
    )


# --------------------------------------------------
# 7. Demand forecast insights
# --------------------------------------------------

section(
    "Demand Planning",
    "Use the available forecast to support inventory planning."
)

today = pd.Timestamp.today().normalize()

future_forecast = (
    forecast[
        forecast["date"].notna()
        & (forecast["date"] >= today)
    ].copy()
    if not forecast.empty else pd.DataFrame()
)

if future_forecast.empty:
    st.info(
        "No current or future forecast dates are available. "
        "Run the forecasting pipeline again to refresh the forecast."
    )
else:
    forecast_units = future_forecast["predicted_units"].sum()
    forecast_products = future_forecast["product_name"].nunique()

    f1, f2, f3 = st.columns(3)
    f1.metric("Forecasted Demand", f"{forecast_units:,.0f} Units")
    f2.metric("Products Forecasted", f"{forecast_products:,}")
    f3.metric(
        "Forecast Days",
        f"{future_forecast['date'].nunique()}"
    )

    demand_by_product = (
        future_forecast.groupby("product_name", as_index=False)
        ["predicted_units"]
        .sum()
        .sort_values("predicted_units", ascending=False)
    )

    if not demand_by_product.empty:
        top_demand = demand_by_product.iloc[0]

        st.info(
            f"**Highest expected demand:** {top_demand['product_name']} "
            f"({top_demand['predicted_units']:.1f} units)"
        )

        fig = px.bar(
            demand_by_product.head(10).sort_values("predicted_units"),
            x="predicted_units",
            y="product_name",
            orientation="h",
            labels={
                "product_name": "Product",
                "predicted_units": "Predicted Units"
            },
            color_discrete_sequence=["#0F9D91"],
        )
        fig.update_layout(
            height=350,
            margin=dict(l=10, r=10, t=15, b=10),
            paper_bgcolor="white",
            plot_bgcolor="white",
        )
        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
        )


# --------------------------------------------------
# 8. Recommended business actions
# --------------------------------------------------

section(
    "Recommended Business Actions",
    "Prioritized suggestions based on the available records."
)

recommendations = []

if low_stock_count:
    recommendations.append(
        (
            "High",
            f"Review {low_stock_count} low-stock product(s) "
            "and compare their stock with expected demand."
        )
    )
else:
    recommendations.append(
        (
            "Normal",
            "Continue monitoring stock levels and reorder thresholds."
        )
    )

if not sales.empty:
    recommendations.append(
        (
            "Medium",
            "Monitor the leading revenue category and its best-performing "
            "products when planning inventory."
        )
    )

if len(active_customers):
    recommendations.append(
        (
            "Medium",
            "Use customer RFM segments to identify groups for suitable "
            "retention and engagement activities."
        )
    )

if future_forecast.empty:
    recommendations.append(
        (
            "Medium",
            "Refresh the demand forecasting pipeline to generate "
            "current future-demand estimates."
        )
    )
else:
    recommendations.append(
        (
            "Medium",
            "Compare forecasted demand with current inventory before "
            "making replenishment decisions."
        )
    )

recommendations.append(
    (
        "Ongoing",
        "Re-evaluate model performance as new transaction records "
        "become available."
    )
)

with st.container(border=True):
    for priority, recommendation in recommendations:
        st.markdown(f"**{priority} Priority**")
        st.write(recommendation)
        st.divider()


# --------------------------------------------------
# 9. Data note
# --------------------------------------------------

st.caption(
    "Insights are calculated from the available demonstration records. "
    "Forecasts are estimates; actual business demand may vary. "
    "Review recommendations against current business conditions."
)

























# import streamlit as st
# from data import load_sales,load_stock,load_customers,load_forecast,compact_rupees
# from ui import hero,section

# sales=load_sales(); stock=load_stock(); customers=load_customers(); forecast=load_forecast()
# hero('Business Insights','A concise decision-support view generated from the current demonstration data.')
# if sales.empty: st.info('No transaction data available.'); st.stop()
# revenue=sales.revenue.sum(); orders=sales.order_id.nunique(); aov=revenue/orders if orders else 0
# low=stock[stock.stock_quantity<=stock.reorder_level]
# repeat=customers[(customers.orders>1)&(customers.orders.notna())]
# active=customers[customers.orders>0]
# top_cat=sales.groupby('category').revenue.sum().sort_values(ascending=False)
# top_prod=sales.groupby('product_name').revenue.sum().sort_values(ascending=False)
# section('Key observations','Automatically calculated from the available sales and inventory records.')
# with st.container(border=True):
#     st.markdown(f'**1. Revenue performance**  \nThe dataset records **{compact_rupees(revenue)}** across **{orders:,} orders**, with an average order value of **{compact_rupees(aov)}**.')
#     st.markdown(f'**2. Leading category**  \n**{top_cat.index[0]}** is the largest revenue-contributing category, generating **{compact_rupees(top_cat.iloc[0])}**.')
#     st.markdown(f'**3. Product performance**  \n**{top_prod.index[0]}** is the highest-revenue product at **{compact_rupees(top_prod.iloc[0])}**.')
#     rate=len(repeat)/len(active) if len(active) else 0
#     st.markdown(f'**4. Customer retention**  \n**{rate:.1%}** of customers with at least one order have placed more than one order.')
#     st.markdown(f'**5. Inventory attention**  \n**{len(low)} products** are at or below their reorder level. Review these items before replenishment.')
#     if not forecast.empty:
#         demand=forecast.groupby('product_name').predicted_units.sum().sort_values(ascending=False)
#         st.markdown(f'**6. Upcoming demand**  \nThe forecast estimates **{forecast.predicted_units.sum():,.0f} units** over 14 days. **{demand.index[0]}** has the highest predicted demand.')
# section('Suggested actions')
# with st.container(border=True):
#     st.markdown('- Review low-stock products and compare available stock with forecast demand before placing replenishment orders.')
#     st.markdown('- Monitor the leading revenue category and maintain sufficient stock for its best-performing products.')
#     st.markdown('- Use RFM segments to prioritize customer engagement and retention activities.')
#     st.markdown('- Re-train and re-evaluate the forecasting model when new transaction data becomes available.')
# st.warning('These insights are based on demonstration records. Review recommendations against current business conditions before operational use.')
