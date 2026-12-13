
import pandas as pd
import numpy as np
from pathlib import Path

# Reproducible synthetic data
np.random.seed(42)

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw"

RAW_DATA_PATH.mkdir(parents=True, exist_ok=True)



# 1. Generate Products

product_categories = [
    "Sweets",
    "Snacks",
    "Non-Veg",
    "Beverages"
]

products = pd.DataFrame({
    "product_id": [f"P{i:03d}" for i in range(1, 31)],
    "product_name": [
        f"Product {i}" for i in range(1, 31)
    ],
    "category": np.random.choice(
        product_categories, 30
    ),
})

   # Assign product-specific measurement units
unit_mapping = {
    "Sweets": ("kg", 1),
    "Snacks": ("packet", 1),
    "Non-Veg": ("plate", 1),
    "Beverages": ("litre", 1)
}

products["unit"] = products["category"].map(
    lambda category: unit_mapping[category][0]
)

products["unit_quantity"] = products["category"].map(
    lambda category: unit_mapping[category][1]
)

     # Generate selling prices
products["price"] = np.random.randint(50, 1001, 30)

     # Generate cost prices between 45% and 85% of selling prices
products["cost_price"] = (
    products["price"] * np.random.uniform(0.45, 0.85, 30)
).astype(int)

     # Generate inventory
products["stock_quantity"] = np.random.randint(10, 101, 30)
products["reorder_level"] = np.random.randint(5, 20, 30)


# 2. Generate Customers
customers = pd.DataFrame({
    "customer_id": [f"C{i:04d}" for i in range(1, 201)],
    "customer_name": [
        f"Customer {i}" for i in range(1, 201)
    ],
    "city": np.random.choice(
        ["Bettiah", "Motihari", "Patna", "Gopalganj"],
        200
    ),
    "registration_date": pd.to_datetime(
        np.random.choice(
            pd.date_range("2026-01-01", "2026-06-30"),
            200
        )
    )
})


# 3. Generate Orders
number_of_orders = 1000

orders = pd.DataFrame({
    "order_id": [
        f"O{i:05d}" for i in range(1, number_of_orders + 1)
    ],
    "customer_id": np.random.choice(
        customers["customer_id"],
        number_of_orders
    ),
    "order_date": pd.to_datetime(
        np.random.choice(
            pd.date_range("2026-07-01", "2026-12-13"),
            number_of_orders
        )
    )
})


# 4. Generate Order Items
items = []

for order_id in orders["order_id"]:

    number_of_items = np.random.randint(1, 4)

    selected_products = products.sample(
        n=number_of_items,
        replace=False
    )

    for _, product in selected_products.iterrows():

        quantity = np.random.randint(1, 5)

        items.append({
            "order_id": order_id,
            "product_id": product["product_id"],
            "quantity": quantity,
            "unit_price": product["price"]
        })


order_items = pd.DataFrame(items)

order_items.insert(
    0,
    "order_item_id",
    [f"I{i:05d}" for i in range(1, len(order_items) + 1)]
)


# 5. Calculate Order Totals
order_items["item_total"] = (
    order_items["quantity"] * order_items["unit_price"]
)

order_totals = (
    order_items.groupby("order_id")["item_total"]
    .sum()
    .reset_index()
)

orders = orders.merge(
    order_totals,
    on="order_id",
    how="left"
)

orders = orders.rename(
    columns={"item_total": "total_amount"}
)


# 6. Save CSV Files
datasets = {
    "products.csv": products,
    "customers.csv": customers,
    "orders.csv": orders,
    "order_items.csv": order_items.drop(columns=["item_total"])
}

for filename, dataframe in datasets.items():

    dataframe.to_csv(
        RAW_DATA_PATH / filename,
        index=False
    )

    print(f"Generated {filename}: {len(dataframe)} rows")


print("\nAll RetailIQ synthetic datasets generated successfully!")
