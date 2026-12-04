"""Create orders.db and fill it with sample data.

Running this again rebuilds the four tables from scratch.
"""
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "database" / "orders.db"

NUM_CUSTOMERS = 120
NUM_PRODUCTS = 120
NUM_ORDERS = 300
MAX_ITEMS_PER_ORDER = 5

SCHEMA = """
DROP TABLE IF EXISTS order_products;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    id          INTEGER PRIMARY KEY,
    first_name  TEXT NOT NULL,
    last_name   TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    phone       TEXT NOT NULL,
    city        TEXT NOT NULL,
    created_at  TEXT NOT NULL
);

CREATE TABLE products (
    id        INTEGER PRIMARY KEY,
    name      TEXT NOT NULL UNIQUE,
    category  TEXT NOT NULL,
    price     NUMERIC NOT NULL CHECK (price > 0),
    stock     INTEGER NOT NULL CHECK (stock >= 0)
);

CREATE TABLE orders (
    id            INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES customers(id),
    order_date    TEXT NOT NULL,
    status        TEXT NOT NULL CHECK (status IN
                    ('pending', 'paid', 'shipped', 'delivered', 'cancelled')),
    total_amount  NUMERIC NOT NULL DEFAULT 0
);

CREATE TABLE order_products (
    order_id    INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id  INTEGER NOT NULL REFERENCES products(id),
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    unit_price  NUMERIC NOT NULL CHECK (unit_price > 0),
    PRIMARY KEY (order_id, product_id)
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_order_products_product ON order_products(product_id);
"""

FIRST_NAMES = [
    "Noa", "Daniel", "Maya", "David", "Tamar", "Yosef", "Shira", "Ariel",
    "Emma", "Liam", "Olivia", "James", "Sophia", "Lucas", "Mia", "Ethan",
    "Lior", "Omer", "Yael", "Adam",
]
LAST_NAMES = [
    "Cohen", "Levi", "Mizrahi", "Peretz", "Biton", "Friedman", "Katz",
    "Smith", "Johnson", "Brown", "Garcia", "Miller", "Davis", "Wilson",
    "Taylor", "Azulay",
]
CITIES = [
    "Tel Aviv", "Jerusalem", "Haifa", "Beer Sheva", "Netanya", "Eilat",
    "Rishon LeZion", "Petah Tikva", "Ashdod", "Herzliya",
]

# category -> (product types, lowest price, highest price)
CATALOG = {
    "Electronics": (["Headphones", "Keyboard", "Mouse", "Monitor", "Webcam", "Speaker"], 15, 450),
    "Home": (["Lamp", "Blender", "Kettle", "Toaster", "Vacuum", "Fan"], 20, 300),
    "Sports": (["Yoga Mat", "Dumbbell Set", "Water Bottle", "Backpack", "Tennis Racket", "Football"], 8, 150),
    "Office": (["Desk", "Chair", "Notebook", "Pen Set", "Organizer", "Whiteboard"], 3, 350),
    "Toys": (["Puzzle", "Board Game", "Building Blocks", "Drone", "Doll", "Race Car"], 6, 120),
}
VARIANTS = ["Basic", "Classic", "Plus", "Pro", "Premium", "Compact", "Deluxe", "Eco"]


def random_date(start, end):
    seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=random.randint(0, seconds))


def fmt(date):
    return date.strftime("%Y-%m-%d %H:%M:%S")


def make_customers():
    rows, joined = [], {}
    for cid in range(1, NUM_CUSTOMERS + 1):
        first, last = random.choice(FIRST_NAMES), random.choice(LAST_NAMES)
        joined[cid] = random_date(datetime(2024, 1, 1), datetime(2026, 6, 30))
        rows.append((
            cid, first, last,
            f"{first}.{last}{cid}@example.com".lower(),
            f"05{random.randint(0, 8)}-{random.randint(1000000, 9999999)}",
            random.choice(CITIES),
            fmt(joined[cid]),
        ))
    return rows, joined


def make_products():
    combos = [
        (f"{variant} {kind}", category, low, high)
        for category, (kinds, low, high) in CATALOG.items()
        for kind in kinds
        for variant in VARIANTS
    ]
    return [
        (pid, name, category, round(random.uniform(low, high), 2), random.randint(0, 500))
        for pid, (name, category, low, high)
        in enumerate(random.sample(combos, NUM_PRODUCTS), start=1)
    ]


def make_orders(joined, prices):
    orders, items = [], []
    for oid in range(1, NUM_ORDERS + 1):
        customer_id = random.randint(1, NUM_CUSTOMERS)
        date = random_date(joined[customer_id], datetime(2026, 12, 1))
        # Old orders are finished; recent ones may still be in progress.
        if date < datetime(2026, 11, 1):
            status = random.choices(["delivered", "cancelled"], [9, 1])[0]
        else:
            status = random.choice(["pending", "paid", "shipped", "delivered", "cancelled"])

        total = 0
        for product_id in random.sample(list(prices), random.randint(1, MAX_ITEMS_PER_ORDER)):
            quantity = random.randint(1, 4)
            items.append((oid, product_id, quantity, prices[product_id]))
            total += quantity * prices[product_id]
        orders.append((oid, customer_id, fmt(date), status, round(total, 2)))
    return orders, items


def main():
    random.seed(42)  # same data on every run

    customers, joined = make_customers()
    products = make_products()
    orders, items = make_orders(joined, {p[0]: p[3] for p in products})

    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(SCHEMA)
        conn.execute("PRAGMA foreign_keys = ON")
        with conn:
            conn.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?,?)", customers)
            conn.executemany("INSERT INTO products VALUES (?,?,?,?,?)", products)
            conn.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", orders)
            conn.executemany("INSERT INTO order_products VALUES (?,?,?,?)", items)

        for table in ("customers", "products", "orders", "order_products"):
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table:15} {count} rows")
    finally:
        conn.close()
    print(f"Database written to {DB_PATH}")


if __name__ == "__main__":
    main()
