"""One-time test of the chosen model, then train on all data and save it."""

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from baselines import (HORIZON, OUTPUT_PATH, PROJECT_ROOT, TEST_DAYS,
                       load_demand, score)
from train_models import (build_models, load_categories, make_features,
                          training_data)

MODEL_FILE = PROJECT_ROOT / "models" / "demand_model.joblib"
MODEL_NAME = "Gradient Boosting"  # chosen on validation, not on test


def main():
    table = load_demand()
    categories = load_categories(table)
    test_start = len(table) - TEST_DAYS

    model = build_models()[MODEL_NAME]
    model.fit(*training_data(table, test_start, categories))

    X_test = pd.concat(
        [make_features(table, s, categories)
         for s in range(test_start, len(table), HORIZON)],
        ignore_index=True,
    )
    actual = table.iloc[test_start:]
    predicted = model.predict(X_test).reshape(actual.shape)

    values = actual.to_numpy()
    results = pd.DataFrame({
        MODEL_NAME: score(values, predicted),
        "8-week weekday average": score(
            values, X_test["weekday_mean"].to_numpy().reshape(actual.shape)
        ),
    }).T.round(3)

    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT_PATH / "test_results.csv", index_label="method")

    figure, axis = plt.subplots(figsize=(12, 5))
    axis.plot(actual.index, values.sum(axis=1), marker="o", label="Actual")
    axis.plot(actual.index, predicted.sum(axis=1), marker="o",
              label="Predicted")
    axis.set(title="Actual vs predicted total demand, test period "
                   "(synthetic data)", ylabel="Units per day")
    axis.legend()
    figure.autofmt_xdate()
    figure.tight_layout()
    figure.savefig(OUTPUT_PATH / "actual_vs_predicted.png", dpi=150)
    plt.close(figure)

    # Retrain on every day so that future forecasts use the latest data
    model.fit(*training_data(table, len(table), categories))
    MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"model": model, "products": list(table.columns),
         "trained_until": table.index[-1], "test_mae": results.loc[MODEL_NAME, "MAE"]},
        MODEL_FILE,
    )

    print("Note: based on synthetic demonstration data.")
    print(f"Test period: {actual.index[0].date()} to {actual.index[-1].date()}\n")
    print(results.to_string())
    print(f"\nModel saved: models/{MODEL_FILE.name}")


if __name__ == "__main__":
    main()
