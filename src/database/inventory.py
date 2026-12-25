"""Record sales and purchases, and suggest reorders using the demand forecast.

Usage:
    python src/database/inventory.py alerts
    python src/database/inventory.py sale C0001 P001=2 P005=1
    python src/database/inventory.py purchase P001=50
"""

import argparse
import math
import sqlite3
import sys
from contextlib import closing, contextmanager
from datetime import date
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_FILE = PROJECT_ROOT / "data" / "database" / "retailiq.db"
REPORT_FILE = PROJECT_ROOT / "reports" / "inventory" / "reorder_suggestions.csv"


def connect(db_file=DB_FILE):
    if not Path(db_file).exists():
        raise FileNotFoundError("Database not found. Run create_database.py first.")
    connection = sqlite3.connect(db_file, isolation_level=None)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def transaction(connection):
    """Save every change together, or none of them."""
    connection.execute("BEGIN IMMEDIATE")
    try:
        yield
    except Exception:
        connection.execute("ROLLBACK")
        raise
    connection.execute("COMMIT")


def check_items(items):
    if not items:
        raise ValueError("No products given.")
    for quantity in items.values():
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantities must be positive whole numbers.")


def get_stock(connection, product_id):
    row = connection.execute(
        "SELECT stock_quantity FROM current_stock WHERE product_id = ?",
        (product_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Unknown product: {product_id}")
    return row[0]


def next_id(connection, table, column, prefix):
    number = connection.execute(
        f"SELECT COALESCE(MAX(CAST(SUBSTR({column}, 2) AS INTEGER)), 0) FROM {table}"
    ).fetchone()[0]
    return f"{prefix}{number + 1:06d}"


def add_movement(connection, product_id, kind, quantity, on_date, order_id=None):
    connection.execute(
        "INSERT INTO inventory_movements "
        "(product_id, movement_date, movement_type, quantity, order_id) "
        "VALUES (?, ?, ?, ?, ?)",
        (product_id, on_date, kind, quantity, order_id),
    )


def record_sale(connection, customer_id, items, on_date=None):
    """Create an order and reduce stock. `items` is {product_id: quantity}."""
    check_items(items)
    on_date = on_date or date.today().isoformat()

    with transaction(connection):
        if not connection.execute(
            "SELECT 1 FROM customers WHERE customer_id = ?", (customer_id,)
        ).fetchone():
            raise ValueError(f"Unknown customer: {customer_id}")

        for product_id, quantity in items.items():
            stock = get_stock(connection, product_id)
            if quantity > stock:
                raise ValueError(
                    f"Not enough stock for {product_id}: {stock} available."
                )

        order_id = next_id(connection, "orders", "order_id", "O")
        connection.execute(
            "INSERT INTO orders VALUES (?, ?, ?, 0)",
            (order_id, customer_id, on_date),
        )
        total = 0
        for product_id, quantity in items.items():
            price = connection.execute(
                "SELECT price FROM products WHERE product_id = ?", (product_id,)
            ).fetchone()[0]
            item_id = next_id(connection, "order_items", "order_item_id", "I")
            connection.execute(
                "INSERT INTO order_items VALUES (?, ?, ?, ?, ?)",
                (item_id, order_id, product_id, quantity, price),
            )
            add_movement(connection, product_id, "sale", -quantity, on_date, order_id)
            total += quantity * price

        connection.execute(
            "UPDATE orders SET total_amount = ? WHERE order_id = ?",
            (total, order_id),
        )
    return order_id, total


def record_purchase(connection, items, on_date=None):
    """Add received stock. `items` is {product_id: quantity}."""
    check_items(items)
    on_date = on_date or date.today().isoformat()
    with transaction(connection):
        for product_id, quantity in items.items():
            get_stock(connection, product_id)  # rejects unknown products
            add_movement(connection, product_id, "purchase", quantity, on_date)


def reorder_suggestions(connection, forecast):
    """Order enough to cover the forecast and still hold the reorder level.

    `forecast` has columns product_id and predicted_units.
    """
    stock = pd.read_sql(
        "SELECT s.product_id, s.product_name, s.stock_quantity, "
        "s.reorder_level, p.cost_price FROM current_stock s "
        "JOIN products p ON p.product_id = s.product_id",
        connection,
    )
    demand = forecast.groupby("product_id")["predicted_units"].sum()
    stock["forecast_14_days"] = stock["product_id"].map(demand)
    if stock["forecast_14_days"].isna().any():
        raise ValueError("Forecast is missing some products.")

    needed = (stock["forecast_14_days"] + stock["reorder_level"]
              - stock["stock_quantity"])
    stock["order_quantity"] = needed.map(lambda n: max(0, math.ceil(n)))
    stock["estimated_cost"] = stock["order_quantity"] * stock["cost_price"]

    stock["status"] = "OK"
    stock.loc[stock["order_quantity"] > 0, "status"] = "Reorder soon"
    stock.loc[stock["stock_quantity"] <= stock["reorder_level"], "status"] = "Low stock"
    stock.loc[stock["stock_quantity"] <= 0, "status"] = "Out of stock"
    return stock.sort_values("order_quantity", ascending=False)


def parse_items(pairs):
    items = {}
    for pair in pairs:
        product_id, _, quantity = pair.partition("=")
        if not quantity.isdigit():
            raise ValueError(f"Write items as PRODUCT=QUANTITY, not {pair!r}")
        items[product_id] = items.get(product_id, 0) + int(quantity)
    return items


def show_alerts(connection):
    sys.path.append(str(PROJECT_ROOT / "src" / "forecasting"))
    from predict import forecast

    report = reorder_suggestions(connection, forecast())
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(REPORT_FILE, index=False)

    print("Note: based on synthetic demonstration data.")
    print(report["status"].value_counts().to_string())
    print("\nLargest suggested orders:")
    columns = ["product_id", "product_name", "stock_quantity",
               "forecast_14_days", "order_quantity"]
    print(report[columns].head(8).to_string(index=False))
    print(f"\nTotal estimated cost: Rs {report['estimated_cost'].sum():,.0f}")
    print("Full report: reports/inventory/reorder_suggestions.csv")


def main():
    parser = argparse.ArgumentParser(description="RetailIQ inventory")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("alerts")
    sale = commands.add_parser("sale")
    sale.add_argument("customer_id")
    sale.add_argument("items", nargs="+")
    purchase = commands.add_parser("purchase")
    purchase.add_argument("items", nargs="+")
    args = parser.parse_args()

    try:
        with closing(connect()) as connection:
            if args.command == "alerts":
                show_alerts(connection)
            elif args.command == "sale":
                items = parse_items(args.items)
                order_id, total = record_sale(connection, args.customer_id, items)
                print(f"Sale recorded: {order_id}, total Rs {total:,}")
                for product_id in items:
                    print(f"{product_id} stock now: {get_stock(connection, product_id)}")
            else:
                items = parse_items(args.items)
                record_purchase(connection, items)
                for product_id in items:
                    print(f"{product_id} stock now: {get_stock(connection, product_id)}")
    except (ValueError, FileNotFoundError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
