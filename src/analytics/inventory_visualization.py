
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==================================================
# 1. PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "raw"

OUTPUT_PATH = PROJECT_ROOT / "reports" / "visualizations"

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

# ==================================================
# 2. LOAD PRODUCT DATA
# ==================================================

products = pd.read_csv(DATA_PATH / "products.csv")

print("\n========== RETAILIQ INVENTORY VISUALIZATION ==========\n")

# ==================================================
# 3. INVENTORY CALCULATIONS
# ==================================================

products["inventory_value"] = (
    products["stock_quantity"] * products["cost_price"]
)

products["stock_status"] = products.apply(
    lambda row: (
        "Out of Stock" if row["stock_quantity"] == 0
        else "Low Stock" if row["stock_quantity"] <= row["reorder_level"]
        else "Available"
    ),
    axis=1
)

low_stock = products[
    products["stock_status"] == "Low Stock"
]

category_inventory = (
    products.groupby("category")["inventory_value"]
    .sum()
    .sort_values(ascending=False)
)

# ==================================================
# 4. PRODUCT-WISE STOCK STATUS
# ==================================================

plt.figure(figsize=(14, 6))

plt.bar(
    products["product_name"],
    products["stock_quantity"],
    label="Current Stock"
)

plt.plot(
    products["product_name"],
    products["reorder_level"],
    marker="o",
    label="Reorder Level"
)

plt.title("Product-wise Stock Status", fontsize=16)
plt.xlabel("Products")
plt.ylabel("Stock Quantity")

plt.xticks(rotation=90)
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_PATH / "product_stock_status.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

print("1. Product stock chart saved successfully.")

# ==================================================
# 5. CATEGORY-WISE INVENTORY VALUE
# ==================================================

plt.figure(figsize=(9, 6))

bars = plt.bar(
    category_inventory.index,
    category_inventory.values
)

plt.title("Category-wise Inventory Value", fontsize=16)
plt.xlabel("Product Category")
plt.ylabel("Inventory Value (Rs.)")

# Display value labels
for bar in bars:
    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height,
        f"Rs. {height:,.0f}",
        ha="center",
        va="bottom"
    )

plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_PATH / "category_inventory_value.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

print("2. Category inventory chart saved successfully.")

# ==================================================
# 6. LOW-STOCK PRODUCT ANALYSIS
# ==================================================

if not low_stock.empty:

    plt.figure(figsize=(9, 5))

    bars = plt.bar(
        low_stock["product_name"],
        low_stock["stock_quantity"],
        label="Current Stock"
    )

    plt.plot(
        low_stock["product_name"],
        low_stock["reorder_level"],
        marker="o",
        label="Reorder Level"
    )

    plt.title("Low-stock Product Analysis", fontsize=16)
    plt.xlabel("Products")
    plt.ylabel("Stock Quantity")

    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        OUTPUT_PATH / "low_stock_products.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()
    plt.close()

    print("3. Low-stock product chart saved successfully.")

else:
    print("No low-stock products found.")

# ==================================================
# 7. FINAL SUMMARY
# ==================================================

print("\n========== VISUALIZATION SUMMARY ==========")

print(f"Total Products       : {len(products)}")
print(f"Low-Stock Products   : {len(low_stock)}")
print(f"Inventory Value      : Rs. {products['inventory_value'].sum():,.2f}")

print(f"\nCharts saved in: {OUTPUT_PATH}")

print("\n========== INVENTORY VISUALIZATION COMPLETED ==========\n")
