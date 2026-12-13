
import pandas as pd
from pathlib import Path

# 1. PROJECT PATHS

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw"

# 2. LOAD DATASETS

products = pd.read_csv(DATA_PATH / "products.csv")
customers = pd.read_csv(DATA_PATH / "customers.csv")
orders = pd.read_csv(DATA_PATH / "orders.csv")
order_items = pd.read_csv(DATA_PATH / "order_items.csv")

# Convert order date into datetime format
orders["order_date"] = pd.to_datetime(orders["order_date"])

# 3. PREPARE SALES DATA

sales_data = order_items.merge(
    products,
    on="product_id",
    how="left"
)

# Calculate revenue for each order item
sales_data["item_revenue"] = (
    sales_data["quantity"] * sales_data["unit_price"]
)

print("\n========== RETAILIQ SALES ANALYTICS ==========\n")
print("Note: Results are based on synthetic demonstration data.")

# 4. OVERALL SALES PERFORMANCE

total_revenue = orders["total_amount"].sum()
total_orders = orders["order_id"].nunique()

average_order_value = (
    total_revenue / total_orders if total_orders > 0 else 0
)

total_units_sold = order_items["quantity"].sum()

print("\n1. OVERALL SALES PERFORMANCE")
print("--------------------------------")
print(f"Total Revenue       : Rs. {total_revenue:,.2f}")
print(f"Total Orders        : {total_orders:,}")
print(f"Average Order Value : Rs. {average_order_value:,.2f}")
print(f"Total Units Sold    : {total_units_sold:,}")

# 5. PRODUCT PERFORMANCE

product_sales = (
    sales_data.groupby(
        ["product_id", "product_name", "category", "unit"],
        as_index=False
    )
    .agg(
        quantity_sold=("quantity", "sum"),
        revenue=("item_revenue", "sum")
    )
    .sort_values("revenue", ascending=False)
)

print("\n2. TOP 5 PRODUCTS BY REVENUE")
print("--------------------------------")
print(product_sales.head(5).to_string(index=False))

# 6. CATEGORY-WISE PERFORMANCE

category_sales = (
    sales_data.groupby("category")
    .agg(
        total_quantity=("quantity", "sum"),
        total_revenue=("item_revenue", "sum")
    )
    .sort_values("total_revenue", ascending=False)
)

print("\n3. CATEGORY-WISE SALES")
print("--------------------------------")
print(category_sales.to_string())

# 7. CUSTOMER PERFORMANCE

customer_sales = orders.merge(
    customers,
    on="customer_id",
    how="left"
)

customer_performance = (
    customer_sales.groupby(
        ["customer_id", "customer_name", "city"]
    )
    .agg(
        total_orders=("order_id", "count"),
        total_spending=("total_amount", "sum")
    )
    .sort_values("total_spending", ascending=False)
)

print("\n4. TOP 5 CUSTOMERS BY SPENDING")
print("--------------------------------")
print(customer_performance.head(5).to_string())

# 8. DAILY SALES ANALYSIS

daily_sales = (
    orders.groupby(orders["order_date"].dt.date)
    .agg(
        total_orders=("order_id", "count"),
        total_revenue=("total_amount", "sum")
    )
    .sort_index()
)

print("\n5. FIRST 5 DAYS OF DAILY SALES")
print("--------------------------------")
print(daily_sales.head(5).to_string())

# 9. SALES DATA CONSISTENCY CHECK

category_total_revenue = category_sales["total_revenue"].sum()

print("\n6. SALES DATA CONSISTENCY")
print("--------------------------------")

if abs(total_revenue - category_total_revenue) < 0.01:
    print("Revenue Check       : PASS")
else:
    print("Revenue Check       : FAIL")

print(f"Orders Revenue      : Rs. {total_revenue:,.2f}")
print(f"Category Revenue    : Rs. {category_total_revenue:,.2f}")

# 10. COMPLETION

print("\n========== SALES ANALYSIS COMPLETED ==========\n")
