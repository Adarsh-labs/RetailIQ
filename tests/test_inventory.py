"""Tests for inventory updates. They use a temporary database."""

import sqlite3
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / "src" / "database"))

from create_database import SCHEMA
from inventory import (connect, get_stock, record_purchase, record_sale,
                       reorder_suggestions)


@pytest.fixture
def connection(tmp_path):
    db_file = tmp_path / "test.db"
    setup = sqlite3.connect(db_file)
    setup.executescript(SCHEMA)
    setup.executescript("""
        INSERT INTO products VALUES
            ('P1', 'A', 'Sweets', 'kg', 1, 100, 60, 5),
            ('P2', 'B', 'Snacks', 'packet', 1, 50, 30, 5);
        INSERT INTO customers VALUES ('C1', 'Test', 'Patna', '2026-01-01');
        INSERT INTO inventory_movements
            (product_id, movement_date, movement_type, quantity)
            VALUES ('P1', '2026-01-01', 'opening', 10),
                   ('P2', '2026-01-01', 'opening', 3);
    """)
    setup.commit()
    setup.close()
    database = connect(db_file)
    yield database
    database.close()


def test_sale_reduces_stock_and_saves_total(connection):
    order_id, total = record_sale(connection, "C1", {"P1": 4})
    assert total == 400
    assert get_stock(connection, "P1") == 6
    saved = connection.execute(
        "SELECT total_amount FROM orders WHERE order_id = ?", (order_id,)
    ).fetchone()[0]
    assert saved == 400


def test_oversell_changes_nothing(connection):
    with pytest.raises(ValueError):
        record_sale(connection, "C1", {"P1": 2, "P2": 4})
    assert get_stock(connection, "P1") == 10
    assert connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0


@pytest.mark.parametrize("items", [{}, {"P1": 0}, {"P1": -2}, {"NOPE": 1}])
def test_invalid_sale_is_rejected(connection, items):
    with pytest.raises(ValueError):
        record_sale(connection, "C1", items)


def test_purchase_adds_stock(connection):
    record_purchase(connection, {"P2": 7})
    assert get_stock(connection, "P2") == 10


def test_suggested_order_lifts_stock_above_reorder_level(connection):
    forecast = pd.DataFrame(
        {"product_id": ["P1", "P2"], "predicted_units": [0.0, 0.0]}
    )
    report = reorder_suggestions(connection, forecast).set_index("product_id")
    assert report.loc["P2", "order_quantity"] == 2

    forecast["predicted_units"] = [8.0, 8.0]
    report = reorder_suggestions(connection, forecast).set_index("product_id")
    assert report.loc["P2", "order_quantity"] == 10
    assert report.loc["P1", "order_quantity"] == 3
