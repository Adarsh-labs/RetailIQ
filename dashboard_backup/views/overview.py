"""Executive overview page."""

import pandas as pd
import plotly.express as px
import streamlit as st

from data import (CATEGORY_COLORS, DB_FILE, count_customers, load_sales,
                  load_stock, rupees, short_rupees)
from ui import card, hero

if not DB_FILE.exists():
    st.error("Database not found. Run: python src/database/create_database.py")
    st.stop()

sales = load_sales()
stock = load_stock()
if sales.empty:
    st.info("No sales recorded yet.")
    st.stop()

first, last = sales["order_date"].min().date(), sales["order_date"].max().date()

st.sidebar.markdown("### Filters")
period = st.sidebar.date_input(
    "Date range", (first, last), min_value=first, max_value=last
)
categories = st.sidebar.multiselect(
    "Categories", sorted(sales["category"].unique()),
    placeholder="All categories",
)
if len(period) != 2:
    st.info("Pick an end date to see results.")
    st.stop()

if categories:
    sales = sales[sales["category"].isin(categories)]
    stock = stock[stock["category"].isin(categories)]
selected = sales[sales["order_date"].between(*map(pd.Timestamp, period))]
if selected.empty:
    st.info("No sales match these filters. Try a wider date range.")
    st.stop()

revenue = selected["revenue"].sum()
orders = selected["order_id"].nunique()

hero("Executive overview",
     f"{period[0]:%d %b %Y} to {period[1]:%d %b %Y}  |  {len(stock)} products  |  "
     f"{count_customers():,} registered customers")

daily = selected.groupby("order_date").agg(
    revenue=("revenue", "sum"), orders=("order_id", "nunique")
)
weekly = daily.resample("W").sum()
weekly = weekly.iloc[1:-1] if len(weekly) > 3 else weekly  # drop partial weeks
weekly_aov = weekly["revenue"] / weekly["orders"]


def change(values):
    """Compare the last 30 days with the 30 days before them."""
    end = pd.Timestamp(period[1])
    if (end - pd.Timestamp(period[0])).days < 59:
        return ""
    days = pd.Timedelta(days=30)
    recent = values[values.index > end - days].sum()
    before = values[(values.index > end - 2 * days) & (values.index <= end - days)].sum()
    if not before:
        return ""
    difference = recent / before - 1
    arrow = "▲" if difference >= 0 else "▼"
    return f"{arrow} {abs(difference):.1%} in last 30 days vs previous 30"


low = stock[stock["stock_quantity"] <= stock["reorder_level"]]
stock_value = (stock["stock_quantity"] * stock["cost_price"]).sum()
cards = [
    card("Revenue", short_rupees(revenue), change(daily["revenue"]),
         "#0B7A80,#14B8A6", weekly["revenue"]),
    card("Orders", f"{orders:,}", change(daily["orders"]),
         "#5B3FD6,#8B5CF6", weekly["orders"]),
    card("Average order value", rupees(revenue / orders), "Per order, weekly trend",
         "#C2410C,#F59E0B", weekly_aov),
    card("Stock value today", short_rupees(stock_value),
         f"{len(low)} product(s) at or below reorder level", "#BE123C,#F43F5E"),
]
st.html(f'<div class="cards">{"".join(cards)}</div>')


def style_chart(figure, height):
    figure.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0),
                         paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF")
    st.plotly_chart(figure, config={"displayModeBar": False})


by_category = selected.groupby("category", as_index=False)["revenue"].sum()
left, right = st.columns([2, 1])

with left, st.container(border=True, key="panel_trend", height=440):
    short_range = (period[1] - period[0]).days <= 92
    st.subheader("Daily revenue" if short_range else "Monthly revenue")
    group = selected["order_date"].dt.to_period("D" if short_range else "M")
    trend = (selected.assign(period=group.dt.to_timestamp())
             .groupby(["period", "category"], as_index=False)["revenue"].sum())
    figure = px.bar(trend, x="period", y="revenue", color="category",
                    color_discrete_map=CATEGORY_COLORS,
                    labels={"period": "", "revenue": "", "category": ""})
    figure.update_layout(barcornerradius=5,
                         legend=dict(orientation="h", y=1.1, x=0))
    style_chart(figure, 340)

with right, st.container(border=True, key="panel_share", height=440):
    st.subheader("Revenue by category")
    figure = px.pie(by_category, names="category", values="revenue", hole=0.68,
                    color="category", color_discrete_map=CATEGORY_COLORS)
    figure.update_traces(textinfo="percent", textposition="outside")
    figure.add_annotation(text=f"<b>{short_rupees(revenue)}</b>", showarrow=False,
                          font_size=19)
    figure.update_layout(legend=dict(orientation="h", y=-0.1))
    style_chart(figure, 350)

left, right = st.columns(2)

with left, st.container(border=True, key="panel_products", height=420):
    st.subheader("Top 7 products by revenue")
    top = (selected.groupby(["product_name", "category"], as_index=False)
           ["revenue"].sum().nlargest(7, "revenue"))
    rows = "".join(
        f'<div class="rank"><div class="head"><span>{item.product_name}</span>'
        f'<b>{short_rupees(item.revenue)}</b></div><div class="track">'
        f'<div class="fill" style="width:{item.revenue / top["revenue"].max():.0%};'
        f'background:{CATEGORY_COLORS[item.category]}"></div></div></div>'
        for item in top.itertuples()
    )
    st.html(rows)

with right, st.container(border=True, key="panel_insights", height=420):
    st.subheader("What the numbers say")
    insights = []
    if len(by_category) > 1:
        best = by_category.loc[by_category["revenue"].idxmax()]
        insights.append((CATEGORY_COLORS[best["category"]],
            f"<b>{best['category']}</b> brings in the most revenue: "
            f"{best['revenue'] / revenue:.0%} of the selection."))
    by_day = daily["revenue"]
    weekend = by_day[by_day.index.day_of_week >= 5].mean()
    weekday = by_day[by_day.index.day_of_week < 5].mean()
    if pd.notna(weekend) and pd.notna(weekday):
        difference = weekend / weekday - 1
        word = "more" if difference >= 0 else "less"
        insights.append(("#0EA5A4", f"A weekend day earns <b>{abs(difference):.0%} "
                                    f"{word}</b> than a weekday, on average."))
    best_day = by_day.groupby(by_day.index.day_name()).mean().idxmax()
    insights.append(("#F2A31B", f"<b>{best_day}</b> is the strongest day of the week."))
    if low.empty:
        insights.append(("#16A34A", "No product is at or below its reorder level."))
    else:
        insights.append(("#E11D48", "<b>Restock now:</b> "
                         + ", ".join(low["product_name"]) + "."))
    st.html("".join(f'<div class="insight" style="border-color:{color}">{text}</div>'
                    for color, text in insights))
