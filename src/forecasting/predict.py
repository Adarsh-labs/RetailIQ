"""Forecast the next 14 days of demand with the saved model."""

import joblib
import numpy as np
import pandas as pd

from baselines import HORIZON, OUTPUT_PATH, load_demand
from final_model import MODEL_FILE
from train_models import PRODUCTS_FILE, load_categories, make_features


def forecast():
    """Return one row per product per day for the next 14 days."""
    if not MODEL_FILE.exists():
        raise FileNotFoundError("No saved model. Run final_model.py first.")

    bundle = joblib.load(MODEL_FILE)
    table = load_demand()
    if list(table.columns) != bundle["products"]:
        raise ValueError("Products changed. Run final_model.py again.")
    if table.index[-1] != bundle["trained_until"]:
        raise ValueError("Sales data changed. Run final_model.py again.")

    features = make_features(table, len(table), load_categories(table))
    dates = pd.date_range(table.index[-1] + pd.Timedelta(days=1),
                          periods=HORIZON)
    return pd.DataFrame({
        "date": np.repeat(dates, len(table.columns)),
        "product_id": np.tile(table.columns, HORIZON),
        "predicted_units": bundle["model"].predict(features).round(2),
    })


def main():
    predictions = forecast()
    names = pd.read_csv(PRODUCTS_FILE)[["product_id", "product_name"]]
    predictions = predictions.merge(names, on="product_id", how="left")

    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(OUTPUT_PATH / "next_14_days.csv", index=False)

    totals = (predictions.groupby("product_name")["predicted_units"].sum()
              .sort_values(ascending=False))
    print("Note: forecast from synthetic demonstration data.")
    print(f"Forecast: {predictions['date'].min().date()} "
          f"to {predictions['date'].max().date()}")
    print("\nTop 5 products by predicted units:")
    print(totals.head(5).round(1).to_string())
    print("\nSaved: reports/forecasting/next_14_days.csv")


if __name__ == "__main__":
    main()
