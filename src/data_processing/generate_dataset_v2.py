"""Generate RetailIQ synthetic dataset v2, with learnable demand patterns.

All patterns are artificial and chosen for demonstration. Original files in
data/raw are only read; new files are written to data/raw/v2.
"""

from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
V1_PATH = PROJECT_ROOT / "data" / "raw"
V2_PATH = V1_PATH / "v2"

START_DATE, END_DATE = "2025-01-01", "2026-12-13"
CUSTOMER_COUNT = 1500
CITIES = ["Bettiah", "Motihari", "Patna", "Gopalganj"]

PRODUCT_NAMES = {
    "Sweets": ["Rasgulla", "Gulab Jamun", "Kaju Katli", "Motichoor Laddu",
               "Peda", "Barfi", "Jalebi", "Rasmalai", "Khaja", "Soan Papdi"],
    "Snacks": ["Samosa Pack", "Aloo Bhujia", "Namkeen Mix", "Mathri", "Khakhra",
               "Banana Chips", "Murmura Mix", "Salted Peanuts", "Sev", "Chivda"],
    "Non-Veg": ["Chicken Curry", "Chicken Biryani", "Mutton Curry", "Egg Curry",
                "Fish Fry", "Chicken Tikka", "Mutton Biryani", "Fish Curry",
                "Chicken Roll", "Egg Biryani", "Keema", "Chicken Fry"],
    "Beverages": ["Sweet Lassi", "Buttermilk", "Mango Shake", "Lemonade",
                  "Badam Milk", "Cold Coffee", "Sugarcane Juice", "Aam Panna",
                  "Thandai", "Rose Sharbat", "Orange Juice", "Jaljeera"],
}

# Demand multipliers, Monday to Sunday
WEEKLY = {
    "Sweets": [0.9, 0.85, 0.9, 0.95, 1.05, 1.25, 1.35],
    "Snacks": [0.95, 0.9, 0.95, 1.0, 1.1, 1.2, 1.15],
    "Non-Veg": [0.8, 0.7, 1.0, 0.85, 1.15, 1.35, 1.6],
    "Beverages": [0.95, 0.9, 0.95, 1.0, 1.05, 1.2, 1.2],
}

# Yearly cycle: (size of swing, day of year when demand peaks)
YEARLY = {
    "Sweets": (0.30, 300),
    "Snacks": (0.10, 210),
    "Non-Veg": (0.15, 1),
    "Beverages": (0.45, 140),
}


def rename_products(products):
    """Replace placeholder names with a name that fits each category."""
    products = products.copy()
    for category, names in PRODUCT_NAMES.items():
        rows = products.index[products["category"] == category]
        if len(rows) > len(names):
            raise ValueError(f"Not enough names for {category}")
        products.loc[rows, "product_name"] = names[: len(rows)]
    return products


def daily_demand(products, dates, rng):
    """Return an array of units demanded, shaped (days, products)."""
    day_number = np.arange(len(dates))
    demand = np.zeros((len(dates), len(products)))

    for column, category in enumerate(products["category"]):
        base = rng.uniform(1.5, 7.0)
        yearly_growth = rng.uniform(-0.15, 0.30)
        swing, peak_day = YEARLY[category]

        weekly = np.array(WEEKLY[category])[dates.day_of_week]
        yearly = 1 + swing * np.cos(
            2 * np.pi * (dates.day_of_year.to_numpy() - peak_day) / 365.25
        )
        trend = 1 + yearly_growth * day_number / 365
        demand[:, column] = base * weekly * yearly * trend

    return rng.poisson(demand)


def build_orders(products, customers, dates, units, rng):
    """Split each day's units into customer orders of up to three lines."""
    weights = rng.lognormal(mean=0.0, sigma=1.1, size=len(customers))
    weights /= weights.sum()

    product_ids = products["product_id"].to_numpy()
    prices = products["price"].to_numpy()
    orders, items = [], []

    for day, date in enumerate(dates):
        lines = []
        for column, remaining in enumerate(units[day]):
            while remaining > 0:
                quantity = min(int(rng.integers(1, 5)), int(remaining))
                lines.append((column, quantity))
                remaining -= quantity
        rng.shuffle(lines)

        position = 0
        while position < len(lines):
            size = int(rng.integers(1, 4))
            basket = {}
            for column, quantity in lines[position: position + size]:
                basket[column] = basket.get(column, 0) + quantity
            position += size

            order_id = f"O{len(orders) + 1:06d}"
            total = 0
            for column, quantity in basket.items():
                items.append((f"I{len(items) + 1:06d}", order_id,
                              product_ids[column], quantity, prices[column]))
                total += quantity * prices[column]

            customer = rng.choice(len(customers), p=weights)
            orders.append((order_id, customers["customer_id"].iat[customer],
                           date.date(), total))

    orders = pd.DataFrame(
        orders, columns=["order_id", "customer_id", "order_date", "total_amount"]
    )
    items = pd.DataFrame(
        items,
        columns=["order_item_id", "order_id", "product_id",
                 "quantity", "unit_price"],
    )
    return orders, items


def main():
    rng = np.random.default_rng(42)
    dates = pd.date_range(START_DATE, END_DATE, freq="D")

    products = rename_products(pd.read_csv(V1_PATH / "products.csv"))
    customers = pd.DataFrame({
        "customer_id": [f"C{i:04d}" for i in range(1, CUSTOMER_COUNT + 1)],
        "customer_name": [f"Customer {i}" for i in range(1, CUSTOMER_COUNT + 1)],
        "city": rng.choice(CITIES, CUSTOMER_COUNT),
        "registration_date": rng.choice(
            pd.date_range("2024-07-01", "2024-12-31"), CUSTOMER_COUNT
        ),
    })

    units = daily_demand(products, dates, rng)
    orders, items = build_orders(products, customers, dates, units, rng)

    V2_PATH.mkdir(parents=True, exist_ok=True)
    for name, frame in [("products", products), ("customers", customers),
                        ("orders", orders), ("order_items", items)]:
        frame.to_csv(V2_PATH / f"{name}.csv", index=False)
        print(f"Generated v2/{name}.csv: {len(frame)} rows")

    print(f"Total units: {items['quantity'].sum()}")
    print("Synthetic demonstration data only.")


if __name__ == "__main__":
    main()
