"""Return all products of one order as JSON.

Usage: python .claude/tools/get_order_products.py <order_id>

Exit codes: 0 = found, 1 = no such order or database problem, 2 = bad argument.
"""
import argparse
import json
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "database" / "orders.db"


def get_order_products(order_id, db_path=DB_PATH):
    """Return the order with its products, or None if the order does not exist."""
    # Read-only: this tool must never change or create the database.
    conn = sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        order = conn.execute(
            """
            SELECT o.id AS order_id, o.order_date, o.status, o.total_amount,
                   c.id AS customer_id,
                   c.first_name || ' ' || c.last_name AS customer_name
            FROM orders o
            JOIN customers c ON c.id = o.customer_id
            WHERE o.id = ?
            """,
            (order_id,),
        ).fetchone()
        if order is None:
            return None

        products = conn.execute(
            """
            SELECT p.id AS product_id, p.name, p.category, i.quantity, i.unit_price,
                   ROUND(i.quantity * i.unit_price, 2) AS line_total
            FROM order_products i
            JOIN products p ON p.id = i.product_id
            WHERE i.order_id = ?
            ORDER BY p.id
            """,
            (order_id,),
        ).fetchall()
    finally:
        conn.close()

    return {**dict(order), "products": [dict(row) for row in products]}


def order_id_type(text):
    try:
        value = int(text)
    except ValueError:
        value = 0
    if not 0 < value < 2 ** 63:
        raise argparse.ArgumentTypeError(f"order id must be a positive integer, got {text!r}")
    return value


def main():
    parser = argparse.ArgumentParser(description="Show all products in an order.")
    parser.add_argument("order_id", type=order_id_type)
    args = parser.parse_args()

    try:
        result = get_order_products(args.order_id)
    except sqlite3.Error as error:
        sys.exit(f"Database error ({DB_PATH}): {error}")

    if result is None:
        sys.exit(f"Order {args.order_id} not found.")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
