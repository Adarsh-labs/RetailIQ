
import sys

import pandas as pd
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw"

# Optional dataset folder, for example: validate_dataset.py v2
if len(sys.argv) > 1:
    DATA_PATH = DATA_PATH / sys.argv[1]

# Load datasets
products = pd.read_csv(DATA_PATH / "products.csv")
customers = pd.read_csv(DATA_PATH / "customers.csv")
orders = pd.read_csv(DATA_PATH / "orders.csv")
order_items = pd.read_csv(DATA_PATH / "order_items.csv")

print("\n========== RETAILIQ DATA VALIDATION ==========\n")


def check(condition, message):
    if condition:
        print(f"PASS: {message}")
    else:
        print(f"FAIL: {message}")


# 1. Check missing values
all_data = [products, customers, orders, order_items]

check(
    all(df.isnull().sum().sum() == 0 for df in all_data),
    "No missing values"
)

# 2. Check duplicate primary IDs
check(
    products["product_id"].is_unique,
    "Unique product IDs"
)

check(
    customers["customer_id"].is_unique,
    "Unique customer IDs"
)

check(
    orders["order_id"].is_unique,
    "Unique order IDs"
)

check(
    order_items["order_item_id"].is_unique,
    "Unique order item IDs"
)

# 3. Check foreign key relationships
check(
    orders["customer_id"].isin(customers["customer_id"]).all(),
    "All order customer IDs exist"
)

check(
    order_items["order_id"].isin(orders["order_id"]).all(),
    "All order IDs in order items exist"
)

check(
    order_items["product_id"].isin(products["product_id"]).all(),
    "All product IDs in order items exist"
)

# 4. Check product pricing and inventory
check(
    (products["price"] > 0).all(),
    "All selling prices are positive"
)

check(
    (products["cost_price"] > 0).all()
    and (products["cost_price"] < products["price"]).all(),
    "All cost prices are positive and below selling prices"
)

check(
    (products["stock_quantity"] >= 0).all(),
    "Stock quantities are valid"
)

check(
    (products["unit_quantity"] > 0).all(),
    "Product unit quantities are positive"
)

# 5. Check order item values
check(
    (order_items["quantity"] > 0).all(),
    "All order quantities are positive"
)

check(
    (order_items["unit_price"] > 0).all(),
    "All order item prices are positive"
)

# 6. Verify order totals
calculated_totals = (
    order_items.assign(
        item_total=order_items["quantity"] * order_items["unit_price"]
    )
    .groupby("order_id")["item_total"]
    .sum()
)

recorded_totals = orders.set_index("order_id")["total_amount"]

check(
    recorded_totals.sort_index().equals(
        calculated_totals.sort_index()
    ),
    "Order totals match order items"
)

# 7. Check duplicate complete records
check(
    all(df.duplicated().sum() == 0 for df in all_data),
    "No completely duplicated records"
)

print("\n========== VALIDATION COMPLETED ==========")
