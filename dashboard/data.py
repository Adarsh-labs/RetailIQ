"""Shared data access for all RetailIQ dashboard pages.
The SQLite database built from data/raw/v2 is the single source of truth.
"""
from contextlib import closing
from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB_FILE = ROOT / 'data' / 'database' / 'retailiq.db'
RFM_FILE = ROOT / 'data' / 'processed' / 'customer_rfm.csv'
FORECAST_FILE = ROOT / 'reports' / 'forecasting' / 'next_14_days.csv'
TEST_FILE = ROOT / 'reports' / 'forecasting' / 'test_results.csv'
CATEGORY_COLORS = {'Beverages':'#0F9D91','Non-Veg':'#E76F51','Snacks':'#E9A23B','Sweets':'#8B6BD9'}


def query(sql, params=()):
    if not DB_FILE.exists():
        raise FileNotFoundError(f'Database not found: {DB_FILE}. Run python src/database/create_database.py')
    with closing(sqlite3.connect(DB_FILE)) as con:
        return pd.read_sql_query(sql, con, params=params)

@st.cache_data(ttl=60)
def load_sales():
    df = query('''SELECT o.order_id,o.order_date,o.customer_id,c.customer_name,c.city,
                 i.product_id,p.product_name,p.category,i.quantity,i.unit_price,
                 i.quantity*i.unit_price AS revenue
                 FROM order_items i JOIN orders o ON o.order_id=i.order_id
                 JOIN products p ON p.product_id=i.product_id
                 JOIN customers c ON c.customer_id=o.customer_id''')
    df['order_date'] = pd.to_datetime(df['order_date'])
    return df

@st.cache_data(ttl=60)
def load_stock():
    return query('''SELECT s.product_id,s.product_name,s.category,s.unit,s.stock_quantity,
                    s.reorder_level,p.price,p.cost_price,
                    s.stock_quantity*p.cost_price AS stock_value
                    FROM current_stock s JOIN products p ON p.product_id=s.product_id
                    ORDER BY s.stock_quantity ASC''')

@st.cache_data(ttl=60)
def load_customers():
    return query('''SELECT c.customer_id,c.customer_name,c.city,c.registration_date,
                    COUNT(DISTINCT o.order_id) AS orders,COALESCE(SUM(o.total_amount),0) AS spend,
                    MAX(o.order_date) AS last_order
                    FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id
                    GROUP BY c.customer_id,c.customer_name,c.city,c.registration_date''')

@st.cache_data(ttl=60)
def load_rfm():
    return pd.read_csv(RFM_FILE) if RFM_FILE.exists() else pd.DataFrame()

@st.cache_data(ttl=60)
def load_forecast():
    if not FORECAST_FILE.exists(): return pd.DataFrame()
    df = pd.read_csv(FORECAST_FILE)
    df['date'] = pd.to_datetime(df['date'])
    return df

@st.cache_data(ttl=60)
def load_model_metrics():
    return pd.read_csv(TEST_FILE) if TEST_FILE.exists() else pd.DataFrame()

def rupees(value):
    value = int(round(float(value or 0)))
    s = str(abs(value))
    if len(s) > 3:
        s = s[:-3] + ',' + s[-3:]
        head, tail = s.rsplit(',',1)
        parts=[]
        while len(head)>2: parts.insert(0,head[-2:]); head=head[:-2]
        s=','.join(parts+[head,tail])
    return ('-' if value < 0 else '') + '₹' + s

def compact_rupees(value):
    value=float(value or 0)
    if value >= 1e7: return f'₹{value/1e7:.2f} Cr'
    if value >= 1e5: return f'₹{value/1e5:.2f} L'
    if value >= 1e3: return f'₹{value/1e3:.1f} K'
    return rupees(value)
