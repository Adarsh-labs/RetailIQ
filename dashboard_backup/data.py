"""Data loading shared by all dashboard pages."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
import streamlit as st

DB_FILE = Path(__file__).resolve().parents[1] / "data" / "database" / "retailiq.db"

CATEGORY_COLORS = {
    "Beverages": "#0EA5A4",
    "Non-Veg": "#E5533D",
    "Snacks": "#F2A31B",
    "Sweets": "#8B5CF6",
}


def query(sql):
    with closing(sqlite3.connect(DB_FILE)) as connection:
        return pd.read_sql(sql, connection)


@st.cache_data(ttl=60)
def load_sales():
    """One row per order item, with order and product details."""
    sales = query("""
        SELECT o.order_id, o.order_date, o.customer_id, p.product_name,
               p.category, i.quantity, i.quantity * i.unit_price AS revenue
        FROM order_items i
        JOIN orders o ON o.order_id = i.order_id
        JOIN products p ON p.product_id = i.product_id
    """)
    sales["order_date"] = pd.to_datetime(sales["order_date"])
    return sales


@st.cache_data(ttl=60)
def load_stock():
    return query("""
        SELECT s.*, p.cost_price
        FROM current_stock s
        JOIN products p ON p.product_id = s.product_id
    """)


@st.cache_data(ttl=60)
def count_customers():
    return int(query("SELECT COUNT(*) AS n FROM customers")["n"].iat[0])


def rupees(value):
    """Format with Indian digit grouping, for example Rs 26,81,802."""
    digits = str(int(round(value)))
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return "₹" + ",".join(groups + [tail])


def short_rupees(value):
    """Shorten large amounts to crore or lakh so that they fit on a card."""
    if value >= 1e7:
        return f"₹{value / 1e7:.2f} Cr"
    if value >= 1e5:
        return f"₹{value / 1e5:.2f} L"
    return rupees(value)
