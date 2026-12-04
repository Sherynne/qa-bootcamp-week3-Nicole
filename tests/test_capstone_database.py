"""Capstone Area B: shop database integrity.

Every expected result is a rule I defined myself (no foreign keys, UNIQUE or CHECK
constraints exist in the schema, so nothing enforces these). Each rule query must return
ZERO rows. Failing tests are left failing on purpose: they report real data defects.

Two meta-tests prove the queries can fail (planted violations in an in-memory copy)
and do not over-flag clean data.
"""
import sqlite3
from pathlib import Path

import pytest

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "shop.db"

SCHEMA = """
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL,
    country TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
    price REAL NOT NULL, stock INTEGER NOT NULL);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, status TEXT NOT NULL,
    created_at TEXT NOT NULL, total REAL NOT NULL);
CREATE TABLE order_items (id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL, quantity INTEGER NOT NULL, unit_price REAL NOT NULL);
"""

# ---- Rule queries: each returns the violating rows ---------------------------------
Q_ORDER_HAS_CUSTOMER = """
SELECT o.id FROM orders o
LEFT JOIN customers c ON o.customer_id = c.id
WHERE c.id IS NULL"""

Q_ITEM_HAS_ORDER_AND_PRODUCT = """
SELECT oi.id FROM order_items oi
LEFT JOIN orders o ON oi.order_id = o.id
LEFT JOIN products p ON oi.product_id = p.id
WHERE o.id IS NULL OR p.id IS NULL"""

Q_QUANTITY_VALID = """
SELECT id FROM order_items
WHERE quantity < 1 OR typeof(quantity) <> 'integer'"""

Q_EMAIL_UNIQUE = """
SELECT LOWER(TRIM(email)) AS email, COUNT(*) AS n FROM customers
GROUP BY LOWER(TRIM(email)) HAVING COUNT(*) > 1"""

Q_STOCK_VALID = """
SELECT id FROM products
WHERE stock < 0 OR typeof(stock) <> 'integer'"""

# Decision: a 'pending' order may be an empty draft cart, so it is the allowed exception.
# Remove the status filter if you decide empty pending orders are also defects.
Q_ORDER_HAS_ITEMS = """
SELECT o.id FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.id
WHERE oi.id IS NULL AND LOWER(o.status) <> 'pending'"""

# orders has no tax/shipping/discount columns, so total must equal the sum of its lines.
# Compared to unit_price (price at sale time), NOT products.price.
Q_TOTAL_MATCHES_ITEMS = """
SELECT o.id FROM orders o
JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id, o.total
HAVING ABS(o.total - SUM(oi.quantity * oi.unit_price)) > 0.005"""

ALL_RULES = {
    "order_has_customer": Q_ORDER_HAS_CUSTOMER,
    "item_has_order_and_product": Q_ITEM_HAS_ORDER_AND_PRODUCT,
    "quantity_valid": Q_QUANTITY_VALID,
    "email_unique": Q_EMAIL_UNIQUE,
    "stock_valid": Q_STOCK_VALID,
    "order_has_items": Q_ORDER_HAS_ITEMS,
    "total_matches_items": Q_TOTAL_MATCHES_ITEMS,
}


@pytest.fixture
def capstone_db():
    """Read-only connection: any write attempt raises an error."""
    con = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
    yield con
    con.close()


def violations(con, query):
    return con.execute(query).fetchall()


# ---- Tests against the real database -----------------------------------------------
@pytest.mark.xfail(
    raises=AssertionError, strict=True,
    reason=("Known data defect: orders 1, 24, 48 reference customers that do not exist. Found by running the read-only rule query (orders LEFT JOIN customers, customer missing) against data/shop.db. The schema declares no foreign keys."),
)
def test_capstone_every_order_has_a_customer(capstone_db):
    """Catches orders whose customer was deleted or never existed."""
    rows = violations(capstone_db, Q_ORDER_HAS_CUSTOMER)
    assert rows == [], f"Orders with no matching customer: {rows}"


def test_capstone_every_item_has_order_and_product(capstone_db):
    """Catches order lines left behind without a parent order or product."""
    rows = violations(capstone_db, Q_ITEM_HAS_ORDER_AND_PRODUCT)
    assert rows == [], f"Order items with missing order/product: {rows}"


@pytest.mark.xfail(
    raises=AssertionError, strict=True,
    reason=("Known data defect: order_items 77, 110, 130, 135 have quantity below 1 (0, -2, -1, 0). Found by running the read-only rule query quantity < 1 against data/shop.db. The schema has no CHECK constraint."),
)
def test_capstone_quantity_is_positive_integer(capstone_db):
    """Catches missing quantity validation (0, negatives, text in an INTEGER column)."""
    rows = violations(capstone_db, Q_QUANTITY_VALID)
    assert rows == [], f"Order items with invalid quantity (ids): {rows}"


@pytest.mark.xfail(
    raises=AssertionError, strict=True,
    reason=("Known data defect: faraji.bello@example.com and neema.achola@example.com each belong to two customers. Found by grouping LOWER(TRIM(email)) with a count above 1 against data/shop.db. The schema has no UNIQUE constraint."),
)
def test_capstone_customer_emails_unique(capstone_db):
    """Catches duplicate accounts, including case/whitespace variants of one email."""
    rows = violations(capstone_db, Q_EMAIL_UNIQUE)
    assert rows == [], f"Duplicate emails (email, count): {rows}"


def test_capstone_stock_never_negative(capstone_db):
    """Catches overselling or bad stock writes. Expected to PASS on current data."""
    rows = violations(capstone_db, Q_STOCK_VALID)
    assert rows == [], f"Products with invalid stock (ids): {rows}"


@pytest.mark.xfail(
    raises=AssertionError, strict=True,
    reason=("Known data defect: non-pending order 11 has no order_items. Found by running the read-only rule query (orders LEFT JOIN order_items, no item, status not pending) against data/shop.db."),
)
def test_capstone_non_pending_orders_have_items(capstone_db):
    """Catches shipped/delivered orders with no contents."""
    rows = violations(capstone_db, Q_ORDER_HAS_ITEMS)
    assert rows == [], f"Non-pending orders with no items: {rows}"


@pytest.mark.xfail(
    raises=AssertionError, strict=True,
    reason=("Known data defect: order 57 has a stored total that differs from sum(quantity * unit_price) of its items by more than 0.005. Found by running the read-only rule query against data/shop.db. Cause not yet established (may stem from the bad quantities)."),
)
def test_capstone_order_total_equals_sum_of_items(capstone_db):
    """Catches wrong stored totals, or item edits that never updated the order."""
    rows = violations(capstone_db, Q_TOTAL_MATCHES_ITEMS)
    assert rows == [], f"Orders whose total != sum(quantity * unit_price): {rows}"


# ---- Meta-tests: prove the rule queries themselves are sound -----------------------
@pytest.fixture
def clean_mem_db():
    con = sqlite3.connect(":memory:")
    con.executescript(SCHEMA)
    con.executescript("""
        INSERT INTO customers VALUES (1,'Ann','ann@x.com','KE','2026-01-01');
        INSERT INTO products VALUES (1,'Hammer','tools',5.0,10);
        INSERT INTO orders VALUES (1,1,'shipped','2026-01-01',10.0);
        INSERT INTO order_items VALUES (1,1,1,2,5.0);
        INSERT INTO orders VALUES (2,1,'pending','2026-01-02',0.0);
    """)
    yield con
    con.close()


def test_capstone_rules_do_not_flag_clean_data(clean_mem_db):
    """Guards against over-strict rules: a valid dataset (incl. an empty pending order)
    must produce zero violations for every rule."""
    for name, query in ALL_RULES.items():
        assert violations(clean_mem_db, query) == [], f"{name} flagged clean data"


PLANTED = [
        ("order_has_customer", "INSERT INTO orders VALUES (90,999,'shipped','2026-01-01',5.0)"),
        ("item_has_order_and_product", "INSERT INTO order_items VALUES (90,999,1,1,5.0)"),
        ("item_has_order_and_product", "INSERT INTO order_items VALUES (90,1,999,1,5.0)"),
        ("quantity_valid", "INSERT INTO order_items VALUES (90,1,1,0,5.0)"),
        ("quantity_valid", "INSERT INTO order_items VALUES (90,1,1,-2,5.0)"),
        ("quantity_valid", "INSERT INTO order_items VALUES (90,1,1,'abc',5.0)"),
        ("email_unique", "INSERT INTO customers VALUES (90,'Ann2',' ANN@x.com','KE','2026-01-01')"),
        ("stock_valid", "UPDATE products SET stock = -1 WHERE id = 1"),
        ("order_has_items", "INSERT INTO orders VALUES (90,1,'shipped','2026-01-01',0.0)"),
        ("total_matches_items", "INSERT INTO orders VALUES (90,1,'shipped','2026-01-01',999.0);"
                                "INSERT INTO order_items VALUES (90,90,1,1,5.0)"),
]
PLANTED_IDS = [
    "order_without_customer", "item_without_order", "item_without_product",
    "quantity_zero", "quantity_negative", "quantity_text",
    "email_duplicate_case_whitespace", "stock_negative",
    "shipped_order_without_items", "total_mismatch",
]


@pytest.mark.parametrize("rule, plant", PLANTED, ids=PLANTED_IDS)
def test_capstone_rule_detects_planted_violation(clean_mem_db, rule, plant):
    """Proves each rule CAN fail. Without this, a zero-row result is not evidence."""
    clean_mem_db.executescript(plant)
    assert violations(clean_mem_db, ALL_RULES[rule]) != [], f"{rule} missed: {plant}"
