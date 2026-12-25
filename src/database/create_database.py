"""Create the RetailIQ SQLite database from the synthetic v2 CSV files.

Stock is not stored as a fixed number. It is the sum of all rows in
inventory_movements, so every change to stock leaves a record.
"""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "v2"
DB_FILE = PROJECT_ROOT / "data" / "database" / "retailiq.db"
TABLES = ["products", "customers", "orders", "order_items"]

SCHEMA = """
CREATE TABLE products (
    product_id    TEXT PRIMARY KEY,
    product_name  TEXT NOT NULL,
    category      TEXT NOT NULL,
    unit          TEXT NOT NULL,
    unit_quantity INTEGER NOT NULL CHECK (unit_quantity > 0),
    price         INTEGER NOT NULL CHECK (price > 0),
    cost_price    INTEGER NOT NULL CHECK (cost_price > 0),
    reorder_level INTEGER NOT NULL CHECK (reorder_level >= 0)
);

CREATE TABLE customers (
    customer_id       TEXT PRIMARY KEY,
    customer_name     TEXT NOT NULL,
    city              TEXT NOT NULL,
    registration_date TEXT NOT NULL
);

CREATE TABLE orders (
    order_id     TEXT PRIMARY KEY,
    customer_id  TEXT NOT NULL REFERENCES customers (customer_id),
    order_date   TEXT NOT NULL,
    total_amount INTEGER NOT NULL CHECK (total_amount >= 0)
);

CREATE TABLE order_items (
    order_item_id TEXT PRIMARY KEY,
    order_id      TEXT NOT NULL REFERENCES orders (order_id),
    product_id    TEXT NOT NULL REFERENCES products (product_id),
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    unit_price    INTEGER NOT NULL CHECK (unit_price > 0)
);

CREATE TABLE inventory_movements (
    movement_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id    TEXT NOT NULL REFERENCES products (product_id),
    movement_date TEXT NOT NULL,
    movement_type TEXT NOT NULL
        CHECK (movement_type IN ('opening', 'purchase', 'sale', 'adjustment')),
    quantity      INTEGER NOT NULL,
    order_id      TEXT REFERENCES orders (order_id)
);

CREATE VIEW current_stock AS
SELECT p.product_id, p.product_name, p.category, p.unit, p.reorder_level,
       COALESCE(SUM(m.quantity), 0) AS stock_quantity
FROM products p
LEFT JOIN inventory_movements m ON m.product_id = p.product_id
GROUP BY p.product_id;
"""


def create_database():
    if DB_FILE.exists() and "--reset" not in sys.argv:
        sys.exit("Database already exists. Use --reset to rebuild it "
                 "(this erases anything recorded in it).")

    frames = {name: pd.read_csv(CSV_PATH / f"{name}.csv") for name in TABLES}
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    DB_FILE.unlink(missing_ok=True)

    # Historical orders are already reflected in the opening stock, so they
    # do not create sale movements.
    opening = frames["products"][["product_id", "stock_quantity"]].rename(
        columns={"stock_quantity": "quantity"}
    )
    opening["movement_type"] = "opening"
    opening["movement_date"] = frames["orders"]["order_date"].max()
    frames["products"] = frames["products"].drop(columns="stock_quantity")

    with closing(sqlite3.connect(DB_FILE)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        with connection:
            for name in TABLES:
                frames[name].to_sql(name, connection, if_exists="append",
                                    index=False)
            opening.to_sql("inventory_movements", connection,
                           if_exists="append", index=False)

        print("Note: database contains synthetic demonstration data.")
        for name in TABLES + ["inventory_movements"]:
            count = connection.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            print(f"{name:<20}: {count} rows")
        stock = connection.execute(
            "SELECT SUM(stock_quantity), "
            "SUM(stock_quantity <= reorder_level) FROM current_stock"
        ).fetchone()
        print(f"Total stock units   : {stock[0]}")
        print(f"Low-stock products  : {stock[1]}")
        errors = connection.execute("PRAGMA foreign_key_check").fetchall()
        print(f"Foreign key errors  : {len(errors)}")


if __name__ == "__main__":
    create_database()
