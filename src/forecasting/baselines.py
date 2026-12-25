"""Evaluate simple forecasting baselines on the validation period.

Forecasts are made 14 days ahead. Within each 14-day block, a method may only
use sales from before the block starts.
"""

from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEMAND_FILE = PROJECT_ROOT / "data" / "processed" / "daily_demand.csv"
OUTPUT_PATH = PROJECT_ROOT / "reports" / "forecasting"

HORIZON = 14
VALIDATION_DAYS = 56
TEST_DAYS = 56


def load_demand():
    """Return a table with one row per date and one column per product."""
    demand = pd.read_csv(DEMAND_FILE, parse_dates=["date"])
    return demand.pivot(
        index="date", columns="product_id", values="units_sold"
    ).sort_index()


def last_value(history):
    return np.tile(history.iloc[-1].to_numpy(), (HORIZON, 1))


def same_weekday_last_week(history):
    last_week = history.iloc[-7:].to_numpy()
    return np.tile(last_week, (HORIZON // 7, 1))


def moving_average_28(history):
    return np.tile(history.iloc[-28:].mean().to_numpy(), (HORIZON, 1))


def weekday_average_8_weeks(history):
    recent = history.iloc[-56:].to_numpy()
    weekly = recent.reshape(8, 7, -1).mean(axis=0)
    return np.tile(weekly, (HORIZON // 7, 1))


BASELINES = {
    "Last value": last_value,
    "Same weekday last week": same_weekday_last_week,
    "28-day moving average": moving_average_28,
    "8-week weekday average": weekday_average_8_weeks,
}


def score(actual, predicted):
    error = actual - predicted
    return {
        "MAE": np.abs(error).mean(),
        "RMSE": np.sqrt((error ** 2).mean()),
        "WAPE_%": np.abs(error).sum() / actual.sum() * 100,
    }


def main():
    table = load_demand()
    test_start = len(table) - TEST_DAYS
    validation_start = test_start - VALIDATION_DAYS
    block_starts = range(validation_start, test_start, HORIZON)

    actual = table.iloc[validation_start:test_start].to_numpy()
    results = {}
    for name, method in BASELINES.items():
        predicted = np.vstack(
            [method(table.iloc[:start]) for start in block_starts]
        )
        results[name] = score(actual, predicted)

    results = pd.DataFrame(results).T.sort_values("MAE").round(3)
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT_PATH / "baseline_results.csv", index_label="method")

    print("Note: based on synthetic demonstration data.")
    print(f"Training history ends : {table.index[validation_start - 1].date()}")
    print(f"Validation period     : {table.index[validation_start].date()} "
          f"to {table.index[test_start - 1].date()}")
    print(f"Test period (unused)  : {table.index[test_start].date()} "
          f"to {table.index[-1].date()}")
    print(f"Forecast horizon      : {HORIZON} days\n")
    print(results.to_string())


if __name__ == "__main__":
    main()
