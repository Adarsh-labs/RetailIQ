"""Compare ML models with the best baseline on the validation period.

The test period is not used here. Each row is one forecast: standing at an
"origin" date, predict a product's sales h days ahead (h = 1 to 14) using only
sales from before the origin.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import (HistGradientBoostingRegressor,
                              RandomForestRegressor)
from sklearn.linear_model import LinearRegression

from baselines import (HORIZON, OUTPUT_PATH, PROJECT_ROOT, TEST_DAYS,
                       VALIDATION_DAYS, load_demand, score,
                       weekday_average_8_weeks)

PRODUCTS_FILE = PROJECT_ROOT / "data" / "raw" / "v2" / "products.csv"
MIN_HISTORY = 56


def make_features(table, origin, categories):
    """Features for the 14 days starting at row number `origin`."""
    history = table.iloc[:origin]
    dates = pd.date_range(history.index[-1] + pd.Timedelta(days=1),
                          periods=HORIZON)
    products = table.columns
    count = len(products)

    frame = pd.DataFrame({
        "horizon": np.repeat(np.arange(1, HORIZON + 1), count),
        "product_code": np.tile(np.arange(count), HORIZON),
        "category_code": np.tile(categories, HORIZON),
        "mean_7": np.tile(history.iloc[-7:].mean(), HORIZON),
        "mean_28": np.tile(history.iloc[-28:].mean(), HORIZON),
        "mean_all": np.tile(history.mean(), HORIZON),
        "weekday_mean": weekday_average_8_weeks(history).ravel(),
    })
    day_of_week = np.repeat(dates.day_of_week.to_numpy(), count)
    for day in range(7):
        frame[f"weekday_{day}"] = (day_of_week == day).astype(int)

    angle = 2 * np.pi * np.repeat(dates.day_of_year.to_numpy(), count) / 365.25
    frame["year_sin"] = np.sin(angle)
    frame["year_cos"] = np.cos(angle)
    return frame


def training_data(table, end, categories):
    """Examples whose target dates all fall before row number `end`."""
    origins = range(MIN_HISTORY, end - HORIZON + 1)
    features = pd.concat(
        [make_features(table, o, categories) for o in origins],
        ignore_index=True,
    )
    target = np.concatenate(
        [table.iloc[o:o + HORIZON].to_numpy().ravel() for o in origins]
    )
    return features, target


def build_models():
    return {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=100, min_samples_leaf=50, max_features=0.7,
            random_state=42, n_jobs=-1,
        ),
        "Gradient Boosting": HistGradientBoostingRegressor(
            loss="poisson", learning_rate=0.03, max_iter=300,
            max_leaf_nodes=15, min_samples_leaf=100, random_state=42,
        ),
    }


def load_categories(table):
    products = pd.read_csv(PRODUCTS_FILE).set_index("product_id")
    return pd.factorize(products.loc[table.columns, "category"], sort=True)[0]


def main():
    table = load_demand()
    categories = load_categories(table)
    test_start = len(table) - TEST_DAYS
    validation_start = test_start - VALIDATION_DAYS
    block_starts = range(validation_start, test_start, HORIZON)

    X_train, y_train = training_data(table, validation_start, categories)
    X_valid = pd.concat(
        [make_features(table, s, categories) for s in block_starts],
        ignore_index=True,
    )
    actual = table.iloc[validation_start:test_start].to_numpy().ravel()

    print("Note: based on synthetic demonstration data.")
    print(f"Training examples   : {len(X_train)}")
    print(f"Validation forecasts: {len(X_valid)}\n")

    results = {"8-week weekday average": score(actual, X_valid["weekday_mean"].to_numpy())}
    for name, model in build_models().items():
        print(f"Training {name}...")
        model.fit(X_train, y_train)
        predicted = np.clip(model.predict(X_valid), 0, None)
        results[name] = score(actual, predicted)

    results = pd.DataFrame(results).T.sort_values("MAE").round(3)
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT_PATH / "model_results.csv", index_label="method")
    print()
    print(results.to_string())


if __name__ == "__main__":
    main()
