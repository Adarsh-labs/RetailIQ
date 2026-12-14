
import pandas as pd
from pathlib import Path

# ==================================================
# 1. PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw"

# ==================================================
# 2. LOAD PRODUCT DATA
# ==================================================

products = pd.read_csv(DATA_PATH / "products.csv")

print("\n========== RETAILIQ INVENTORY ANALYTICS ==========\n")
#print("Note: Results are based on synthetic demonstration data.")

# ==================================================
# 3. OVERALL INVENTORY STATISTICS
# ==================================================

total_products = products["product_id"].nunique()

low_stock_products = products[
    products["stock_quantity"] <= products["reorder_level"]
]

out_of_stock_products = products[
    products["stock_quantity"] == 0
]

total_inventory_value = (
    products["stock_quantity"] * products["cost_price"]
).sum()

print("\n1. OVERALL INVENTORY STATISTICS")
print("--------------------------------")
print(f"Total Products          : {total_products}")
print(f"Low-Stock Products      : {len(low_stock_products)}")
print(f"Out-of-Stock Products   : {len(out_of_stock_products)}")
print(f"Inventory Cost Value    : Rs. {total_inventory_value:,.2f}")

# ==================================================
# 4. PRODUCT-WISE STOCK STATUS
# ==================================================

products["stock_status"] = products.apply(
    lambda row: (
        "Out of Stock" if row["stock_quantity"] == 0
        else "Low Stock" if row["stock_quantity"] <= row["reorder_level"]
        else "Available"
    ),
    axis=1
)

print("\n2. PRODUCT-WISE STOCK STATUS")
print("--------------------------------")

print(
    products[
        [
            "product_id",
            "product_name",
            "category",
            "unit",
            "stock_quantity",
            "reorder_level",
            "stock_status"
        ]
    ].to_string(index=False)
)

# ==================================================
# 5. LOW-STOCK PRODUCT REPORT
# ==================================================

print("\n3. LOW-STOCK PRODUCT REPORT")
print("--------------------------------")

if low_stock_products.empty:
    print("No products currently require restocking.")
else:
    print(
        low_stock_products[
            [
                "product_id",
                "product_name",
                "category",
                "unit",
                "stock_quantity",
                "reorder_level"
            ]
        ].to_string(index=False)
    )



# ==================================================
# 6. REORDER RECOMMENDATIONS
# ==================================================

reorder_recommendations = low_stock_products.copy()

reorder_recommendations["recommended_quantity"] = (
    reorder_recommendations["reorder_level"]
    - reorder_recommendations["stock_quantity"]
).clip(lower=0)

reorder_recommendations["estimated_reorder_cost"] = (
    reorder_recommendations["recommended_quantity"]
    * reorder_recommendations["cost_price"]
)

print("\n4. REORDER RECOMMENDATIONS")
print("--------------------------------")

if reorder_recommendations.empty:
    print("No products require replenishment.")
else:
    print(
        reorder_recommendations[
            [
                "product_id",
                "product_name",
                "unit",
                "stock_quantity",
                "reorder_level",
                "recommended_quantity",
                "estimated_reorder_cost"
            ]
        ].to_string(index=False)
    )

total_reorder_cost = reorder_recommendations[
    "estimated_reorder_cost"
].sum()

print(
    f"\nTotal Estimated Reorder Cost: "
    f"Rs. {total_reorder_cost:,.2f}"
)

# ==================================================
# 6. CATEGORY-WISE INVENTORY ANALYSIS
# ==================================================

category_inventory = (
    products.groupby("category")
    .agg(
        total_products=("product_id", "nunique"),
        inventory_value=(
            "cost_price",
            lambda x: (
                x * products.loc[x.index, "stock_quantity"]
            ).sum()
        ),
        low_stock_count=(
            "stock_status",
            lambda x: (x == "Low Stock").sum()
        )
    )
    .sort_values("inventory_value", ascending=False)
)

print("\n4. CATEGORY-WISE INVENTORY ANALYSIS")
print("--------------------------------")

print(category_inventory.to_string())

# ==================================================
# 7. INVENTORY VALUE CONSISTENCY CHECK
# ==================================================

category_value = category_inventory["inventory_value"].sum()

print("\n5. INVENTORY VALUE CONSISTENCY")
print("--------------------------------")

print(f"Product Inventory Value : Rs. {total_inventory_value:,.2f}")
print(f"Category Inventory Value: Rs. {category_value:,.2f}")

if abs(total_inventory_value - category_value) < 0.01:
    print("Inventory Value Check  : PASS")
else:
    print("Inventory Value Check  : FAIL")

print("\n========== INVENTORY ANALYSIS COMPLETED ==========\n")
