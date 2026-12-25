"""Build a daily product-wise demand table from synthetic RetailIQ data (v2)."""

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "v2"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "daily_demand.csv"


def build_daily_demand(orders, order_items, products):
    """Return one row per product per day, including zero-sales days."""
    sales = order_items.merge(
        orders[["order_id", "order_date"]],
        on="order_id",
        how="left",
        validate="many_to_one",
    )
    sales["order_date"] = pd.to_datetime(sales["order_date"])

    all_dates = pd.date_range(
        sales["order_date"].min(), sales["order_date"].max(), freq="D"
    )
    full_grid = pd.MultiIndex.from_product(
        [all_dates, sorted(products["product_id"])],
        names=["date", "product_id"],
    )

    return (
        sales.groupby(["order_date", "product_id"])["quantity"]
        .sum()
        .rename_axis(["date", "product_id"])
        .reindex(full_grid, fill_value=0)
        .reset_index(name="units_sold")
    )


def main():
    orders = pd.read_csv(RAW_PATH / "orders.csv")
    order_items = pd.read_csv(RAW_PATH / "order_items.csv")
    products = pd.read_csv(RAW_PATH / "products.csv")

    demand = build_daily_demand(orders, order_items, products)

    if demand["units_sold"].sum() != order_items["quantity"].sum():
        raise ValueError("Unit totals do not match order_items.csv")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    demand.to_csv(OUTPUT_FILE, index=False)

    zero_share = (demand["units_sold"] == 0).mean() * 100
    print("Note: based on synthetic demonstration data.")
    print(f"Date range       : {demand['date'].min().date()} to {demand['date'].max().date()}")
    print(f"Days             : {demand['date'].nunique()}")
    print(f"Products         : {demand['product_id'].nunique()}")
    print(f"Rows             : {len(demand)}")
    print(f"Total units      : {demand['units_sold'].sum()}")
    print(f"Zero-sales rows  : {zero_share:.1f}%")
    print("Saved: data/processed/daily_demand.csv")


if __name__ == "__main__":
    main()
