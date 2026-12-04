import pytest

# Queries copied from sql/data-quality.sql.
# Each test runs its query and asserts that no rows are returned.

RULE_1_ORDERS_WITHOUT_CUSTOMER = """
SELECT o.*
FROM orders o
LEFT JOIN customers c
ON o.customer_id = c.id
WHERE c.id IS NULL;
"""

RULE_2_DUPLICATE_EMAILS = """
SELECT email, COUNT(email) AS email_count
FROM customers
GROUP BY email
HAVING COUNT(email) > 1;
"""

RULE_3_BAD_QUANTITY = """
SELECT *
FROM order_items
WHERE quantity < 1;
"""

RULE_4_NEGATIVE_STOCK = """
SELECT *
FROM products
WHERE stock < 0;
"""

RULE_5_ORDERS_WITHOUT_ITEMS = """
SELECT o.*
FROM orders o
LEFT JOIN order_items oi
ON o.id = oi.order_id
WHERE oi.order_id IS NULL;
"""


@pytest.mark.xfail(raises=AssertionError, strict=True, reason=(
    "Known data defect: orders 1, 24, 48 reference customers 9003, 9002, 9001 that do not "
    "exist. Found by Tuesday's rule 1 query against data/shop.db."))
def test_every_order_has_a_customer(db):
    rows = db.execute(RULE_1_ORDERS_WITHOUT_CUSTOMER).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"


@pytest.mark.xfail(raises=AssertionError, strict=True, reason=(
    "Known data defect: faraji.bello@example.com and neema.achola@example.com each belong "
    "to two customers. Found by Tuesday's rule 2 query against data/shop.db."))
def test_no_two_customers_share_an_email(db):
    rows = db.execute(RULE_2_DUPLICATE_EMAILS).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"


@pytest.mark.xfail(raises=AssertionError, strict=True, reason=(
    "Known data defect: order_items 77, 110, 130, 135 have quantity 0, -2, -1, 0. "
    "Found by Tuesday's rule 3 query against data/shop.db."))
def test_every_order_item_has_quantity_of_at_least_1(db):
    rows = db.execute(RULE_3_BAD_QUANTITY).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"


def test_no_product_has_negative_stock(db):
    rows = db.execute(RULE_4_NEGATIVE_STOCK).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"


@pytest.mark.xfail(raises=AssertionError, strict=True, reason=(
    "Known data defect: orders 11 (shipped) and 36 (pending) have no order_items. "
    "Found by Tuesday's rule 5 query against data/shop.db."))
def test_every_order_has_at_least_one_item(db):
    rows = db.execute(RULE_5_ORDERS_WITHOUT_ITEMS).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"