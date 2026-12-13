
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw"

# ==========================================
# 2. LOAD DATASETS
# ==========================================

products = pd.read_csv(DATA_PATH / "products.csv")
order_items = pd.read_csv(DATA_PATH / "order_items.csv")

orders = pd.read_csv(DATA_PATH / "orders.csv")

orders["order_date"] = pd.to_datetime(orders["order_date"])

# ==========================================
# 3. PREPARE SALES DATA
# ==========================================

sales_data = order_items.merge(
    products,
    on="product_id",
    how="left"
)

# Calculate revenue for each order item
sales_data["item_revenue"] = (
    sales_data["quantity"] * sales_data["unit_price"]
)

# ==========================================
# 4. CATEGORY-WISE REVENUE
# ==========================================

category_sales = (
    sales_data.groupby("category")["item_revenue"]
    .sum()
    .sort_values(ascending=False)
)

# ==========================================
# 5. CATEGORY REVENUE BAR CHART
# ==========================================

plt.figure(figsize=(10, 6))

bars = plt.bar(
    category_sales.index,
    category_sales.values
)

plt.title("Category-wise Revenue Analysis", fontsize=16)
plt.xlabel("Product Category")
plt.ylabel("Revenue (Rs.)")

# Display revenue labels above bars
for bar in bars:
    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height,
        f"Rs. {height:,.0f}",
        ha="center",
        va="bottom"
    )

plt.tight_layout()

# Save chart
OUTPUT_PATH = PROJECT_ROOT / "reports"
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

plt.savefig(
    OUTPUT_PATH / "category_revenue.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Category revenue chart generated successfully!")



# ==========================================
# 6. TOP 5 PRODUCTS REVENUE CHART
# ==========================================

product_sales = (
    sales_data.groupby("product_name")["item_revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
    .sort_values(ascending=True)
)

plt.figure(figsize=(10, 6))

bars = plt.barh(
    product_sales.index,
    product_sales.values
)

plt.title("Top 5 Products by Revenue", fontsize=16)
plt.xlabel("Revenue (Rs.)")
plt.ylabel("Product Name")

# Display revenue labels
for bar in bars:
    width = bar.get_width()

    plt.text(
        width,
        bar.get_y() + bar.get_height() / 2,
        f" Rs. {width:,.0f}",
        va="center"
    )

plt.tight_layout()

plt.savefig(
    OUTPUT_PATH / "top_5_products.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Top 5 products chart generated successfully!")



# ==========================================
# 7. DAILY SALES TREND CHART
# ==========================================

daily_sales = (
    orders.set_index("order_date")
    .resample("D")["total_amount"]
    .sum()
)

plt.figure(figsize=(12, 6))

plt.plot(
    daily_sales.index,
    daily_sales.values,
    marker="o",
    linewidth=2
)

plt.title("Daily Sales Revenue Trend", fontsize=16)
plt.xlabel("Order Date")
plt.ylabel("Revenue (Rs.)")

plt.xticks(rotation=45)
plt.grid(True, linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    OUTPUT_PATH / "daily_sales_trend.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Daily sales trend chart generated successfully!")
