"""Inventory monitoring and stock transaction workspace for RetailIQ."""
from contextlib import closing
from datetime import date
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

from data import load_stock, compact_rupees, query
from ui import hero, section

ROOT = Path(__file__).resolve().parents[2]
DATABASE_MODULE = ROOT / "src" / "database"
if str(DATABASE_MODULE) not in sys.path:
    sys.path.insert(0, str(DATABASE_MODULE))

from inventory import connect, get_stock, record_purchase, record_sale  # noqa: E402


hero(
    "Inventory Management",
    "Monitor stock, record sales and purchases, and keep inventory movement traceable.",
)

stock = load_stock()
if stock.empty:
    st.info("No product inventory found. Check the SQLite database setup.")
    st.stop()

# Lookup data comes from the same SQLite database as the inventory register.
products = query(
    "SELECT product_id, product_name, category, unit, price, cost_price "
    "FROM products ORDER BY product_name"
)
customers = query(
    "SELECT customer_id, customer_name, city FROM customers ORDER BY customer_name"
)
product_ids = products.product_id.tolist()
product_info = products.set_index("product_id").to_dict("index")
product_labels = {
    row.product_id: f"{row.product_name} · {row.product_id} · {row.category}"
    for row in products.itertuples()
}
customer_labels = {
    row.customer_id: f"{row.customer_name} · {row.city} · {row.customer_id}"
    for row in customers.itertuples()
}

low = stock[stock.stock_quantity <= stock.reorder_level]
out = stock[stock.stock_quantity <= 0]
value = stock.stock_value.sum()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total products", f"{len(stock):,}")
k2.metric("Inventory value", compact_rupees(value))
k3.metric("Low-stock products", f"{len(low):,}")
k4.metric("Out of stock", f"{len(out):,}")

st.write("")
left, right = st.columns([1.35, 1], gap="large")
with left, st.container(border=True):
    section("Stock level by product")
    chart_data = stock.sort_values("stock_quantity").copy()
    chart_data["status"] = chart_data.apply(
        lambda row: "Out of stock" if row.stock_quantity <= 0 else (
            "Low stock" if row.stock_quantity <= row.reorder_level else "Healthy"
        ), axis=1
    )
    fig = px.bar(
        chart_data, x="stock_quantity", y="product_name", color="status",
        orientation="h",
        color_discrete_map={
            "Healthy": "#0F9D91", "Low stock": "#E9A23B", "Out of stock": "#D9534F"
        },
        labels={"stock_quantity": "Units in stock", "product_name": ""},
    )
    fig.update_layout(height=560, margin=dict(l=0, r=5, t=10, b=5), paper_bgcolor="white", legend_title_text="")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with right, st.container(border=True):
    section("Inventory value by category")
    category_value = stock.groupby("category", as_index=False).stock_value.sum()
    fig = px.pie(category_value, names="category", values="stock_value", hole=.58)
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0), paper_bgcolor="white", legend_title_text="")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    section("Reorder watchlist")
    if low.empty:
        st.success("No products currently need replenishment.")
    else:
        st.dataframe(
            low[["product_name", "category", "stock_quantity", "reorder_level"]]
            .sort_values("stock_quantity"),
            hide_index=True, use_container_width=True,
        )

st.write("")
section("Stock operations", "Record a sale or a received purchase. Every successful action is saved in the inventory movement ledger.")
sale_tab, purchase_tab = st.tabs(["Record a sale", "Record a purchase"])

empty_option = "— Select a product —"
product_options = [empty_option] + product_ids

with sale_tab:
    st.caption("A sale creates an order, records its line items and reduces available stock. Stock limits are checked before saving.")
    with st.form("inventory_sale_form", clear_on_submit=True):
        customer_id = st.selectbox(
            "Customer", customers.customer_id.tolist(),
            format_func=lambda value: customer_labels[value],
            help="Choose the customer associated with this sale.",
        )
        sale_date = st.date_input("Sale date", value=date.today(), key="sale_date")
        st.markdown("**Products in this sale**")
        sale_items = {}
        sale_columns = st.columns(2)
        for index in range(4):
            with sale_columns[index % 2]:
                selected_product = st.selectbox(
                    f"Product {index + 1}", product_options, index=0,
                    format_func=lambda value: empty_option if value == empty_option else product_labels[value],
                    key=f"sale_product_{index}",
                )
                quantity = st.number_input(
                    f"Quantity {index + 1}", min_value=0, max_value=100000,
                    value=0, step=1, key=f"sale_quantity_{index}",
                )
            if selected_product != empty_option and quantity > 0:
                sale_items[selected_product] = sale_items.get(selected_product, 0) + int(quantity)
        submitted_sale = st.form_submit_button("Record sale and update stock", type="primary", use_container_width=True)

    if submitted_sale:
        if not sale_items:
            st.error("Select at least one product and enter a quantity greater than zero.")
        else:
            try:
                with closing(connect()) as connection:
                    order_id, total = record_sale(
                        connection, customer_id, sale_items, sale_date.isoformat()
                    )
                st.cache_data.clear()
                st.success(f"Sale recorded successfully · Order {order_id} · Total {compact_rupees(total)}")
                st.rerun()
            except (ValueError, FileNotFoundError) as error:
                st.error(str(error))

with purchase_tab:
    st.caption("A purchase receipt increases available stock and is recorded as a purchase movement.")
    with st.form("inventory_purchase_form", clear_on_submit=True):
        purchase_date = st.date_input("Purchase date", value=date.today(), key="purchase_date")
        st.markdown("**Products received**")
        purchase_items = {}
        purchase_columns = st.columns(2)
        for index in range(4):
            with purchase_columns[index % 2]:
                selected_product = st.selectbox(
                    f"Product {index + 1}", product_options, index=0,
                    format_func=lambda value: empty_option if value == empty_option else product_labels[value],
                    key=f"purchase_product_{index}",
                )
                quantity = st.number_input(
                    f"Quantity received {index + 1}", min_value=0, max_value=100000,
                    value=0, step=1, key=f"purchase_quantity_{index}",
                )
            if selected_product != empty_option and quantity > 0:
                purchase_items[selected_product] = purchase_items.get(selected_product, 0) + int(quantity)
        submitted_purchase = st.form_submit_button("Record purchase and update stock", type="primary", use_container_width=True)

    if submitted_purchase:
        if not purchase_items:
            st.error("Select at least one product and enter a received quantity greater than zero.")
        else:
            try:
                with closing(connect()) as connection:
                    record_purchase(connection, purchase_items, purchase_date.isoformat())
                    updated = {pid: get_stock(connection, pid) for pid in purchase_items}
                st.cache_data.clear()
                details = " · ".join(f"{product_labels[pid]}: {qty:,} units" for pid, qty in updated.items())
                st.success(f"Purchase recorded successfully. Updated stock: {details}")
                st.rerun()
            except (ValueError, FileNotFoundError) as error:
                st.error(str(error))

st.write("")
section("Complete stock register")
register = stock[["product_id", "product_name", "category", "unit", "stock_quantity", "reorder_level", "stock_value"]].copy()
register["stock_value"] = register.stock_value.map(compact_rupees)
st.dataframe(register, hide_index=True, use_container_width=True)

section("Recent inventory movements", "Latest sales and purchase activity recorded in the database.")
movements = query(
    "SELECT m.movement_date, m.movement_type, p.product_name, m.quantity, "
    "m.order_id FROM inventory_movements m JOIN products p "
    "ON p.product_id = m.product_id ORDER BY m.movement_id DESC LIMIT 50"
)
if movements.empty:
    st.info("No inventory movements have been recorded yet.")
else:
    movements = movements.rename(columns={
        "movement_date": "Date", "movement_type": "Movement", "product_name": "Product",
        "quantity": "Quantity change", "order_id": "Order ID",
    })
    st.dataframe(movements, hide_index=True, use_container_width=True)

st.caption("Stock is calculated from opening balances and recorded inventory movements in the database. Figures use demonstration records.")
