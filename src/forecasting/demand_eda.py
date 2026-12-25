"""Explore demand trend and seasonality in the synthetic v2 data."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save charts without opening windows
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEMAND_FILE = PROJECT_ROOT / "data" / "processed" / "daily_demand.csv"
PRODUCTS_FILE = PROJECT_ROOT / "data" / "raw" / "v2" / "products.csv"
OUTPUT_PATH = PROJECT_ROOT / "reports" / "forecasting"

# The last 56 days are kept unseen for final model testing
TEST_DAYS = 56
DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def save(figure, name):
    figure.tight_layout()
    figure.savefig(OUTPUT_PATH / name, dpi=150)
    plt.close(figure)


def main():
    demand = pd.read_csv(DEMAND_FILE, parse_dates=["date"])
    products = pd.read_csv(PRODUCTS_FILE)
    demand = demand.merge(
        products[["product_id", "product_name", "category"]],
        on="product_id", how="left", validate="many_to_one",
    )

    cutoff = demand["date"].max() - pd.Timedelta(days=TEST_DAYS - 1)
    demand = demand[demand["date"] < cutoff]
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    # 1. Overall trend
    total = demand.groupby("date")["units_sold"].sum()
    figure, axis = plt.subplots(figsize=(12, 5))
    axis.plot(total, alpha=0.4, label="Daily units")
    axis.plot(total.rolling(28).mean(), linewidth=2, label="28-day average")
    axis.set(title="Daily demand (synthetic data)", ylabel="Units")
    axis.legend()
    save(figure, "demand_trend.png")

    # 2. Weekly pattern: average units per day for each category
    daily_category = (
        demand.groupby(["date", "category"])["units_sold"].sum().unstack()
    )
    weekly = daily_category.groupby(daily_category.index.day_of_week).mean()
    weekly.index = DAY_NAMES
    figure, axis = plt.subplots(figsize=(10, 5))
    weekly.plot(ax=axis, marker="o")
    axis.set(title="Weekly pattern (synthetic data)",
             ylabel="Average units per day")
    save(figure, "weekly_pattern.png")

    # 3. Monthly seasonality, averaged so partial months compare fairly
    monthly = daily_category.resample("MS").mean()
    figure, axis = plt.subplots(figsize=(12, 5))
    monthly.plot(ax=axis, marker="o")
    axis.set(title="Seasonality by category (synthetic data)",
             xlabel="Month", ylabel="Average units per day")
    save(figure, "monthly_seasonality.png")

    product_mean = (
        demand.groupby("product_name")["units_sold"].mean()
        .sort_values(ascending=False)
    )

    print("Note: based on synthetic demonstration data.")
    print(f"Analysed up to    : {demand['date'].max().date()}")
    print("\nAverage units per day by weekday:")
    print(weekly.round(1).to_string())
    print("\nHighest-demand products (units/day):")
    print(product_mean.head(3).round(2).to_string())
    print("\nLowest-demand products (units/day):")
    print(product_mean.tail(3).round(2).to_string())
    print("\nCharts saved in: reports/forecasting")


if __name__ == "__main__":
    main()
