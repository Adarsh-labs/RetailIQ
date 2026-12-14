
import pandas as pd
from pathlib import Path

# 1. PROJECT PATHS

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw"

# 2. LOAD DATASETS

customers = pd.read_csv(DATA_PATH / "customers.csv")
orders = pd.read_csv(DATA_PATH / "orders.csv")

orders["order_date"] = pd.to_datetime(orders["order_date"])

print("\n========== RETAILIQ CUSTOMER ANALYTICS ==========\n")
#print("Note: Results are based on synthetic demonstration data.")

# 3. OVERALL CUSTOMER STATISTICS

total_customers = customers["customer_id"].nunique()

purchasing_customers = orders["customer_id"].nunique()

total_orders = orders["order_id"].nunique()

print("\n1. OVERALL CUSTOMER STATISTICS")
print("--------------------------------")
print(f"Total Registered Customers : {total_customers}")
print(f"Customers With Orders      : {purchasing_customers}")
print(f"Total Orders               : {total_orders}")

# 4. CUSTOMER PERFORMANCE

customer_sales = (
    orders.groupby("customer_id")
    .agg(
        total_orders=("order_id", "nunique"),
        total_spending=("total_amount", "sum"),
        last_order_date=("order_date", "max")
    )
    .reset_index()
)

customer_performance = customer_sales.merge(
    customers,
    on="customer_id",
    how="left"
)

customer_performance["average_order_value"] = (
    customer_performance["total_spending"]
    / customer_performance["total_orders"]
)

# 5. REPEAT CUSTOMER ANALYSIS

repeat_customers = customer_performance[
    customer_performance["total_orders"] >= 2
]

repeat_customer_count = len(repeat_customers)

repeat_customer_rate = (
    repeat_customer_count / purchasing_customers * 100
    if purchasing_customers > 0 else 0
)

print("\n2. REPEAT CUSTOMER ANALYSIS")
print("--------------------------------")
print(f"Customers With 2+ Orders : {repeat_customer_count}")
print(f"Repeat Customer Rate     : {repeat_customer_rate:.2f}%")

# 6. TOP 5 CUSTOMERS BY SPENDING

top_customers = (
    customer_performance
    .sort_values("total_spending", ascending=False)
    .head(5)
)

print("\n3. TOP 5 CUSTOMERS BY SPENDING")
print("--------------------------------")

print(
    top_customers[
        [
            "customer_id",
            "customer_name",
            "city",
            "total_orders",
            "total_spending",
            "average_order_value"
        ]
    ].to_string(index=False)
)

# 7. CITY-WISE CUSTOMER ANALYSIS

city_analysis = (
    customer_performance.groupby("city")
    .agg(
        total_customers=("customer_id", "nunique"),
        total_orders=("total_orders", "sum"),
        total_spending=("total_spending", "sum")
    )
    .sort_values("total_spending", ascending=False)
)

print("\n4. CITY-WISE CUSTOMER PERFORMANCE")
print("--------------------------------")

print(city_analysis.to_string())

# 8. CUSTOMER ANALYSIS SUMMARY

total_customer_spending = customer_performance["total_spending"].sum()

print("\n5. CUSTOMER ANALYSIS SUMMARY")
print("--------------------------------")
print(f"Total Customer Spending : Rs. {total_customer_spending:,.2f}")
print(f"Average Spending/Customer : Rs. {customer_performance['total_spending'].mean():,.2f}")

print("\n========== CUSTOMER ANALYSIS COMPLETED ==========\n")
