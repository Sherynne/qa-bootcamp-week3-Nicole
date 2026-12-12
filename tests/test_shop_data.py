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


def test_every_order_has_a_customer(db):
    rows = db.execute(RULE_1_ORDERS_WITHOUT_CUSTOMER).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"


def test_no_two_customers_share_an_email(db):
    rows = db.execute(RULE_2_DUPLICATE_EMAILS).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"


def test_every_order_item_has_quantity_of_at_least_1(db):
    rows = db.execute(RULE_3_BAD_QUANTITY).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"


def test_no_product_has_negative_stock(db):
    rows = db.execute(RULE_4_NEGATIVE_STOCK).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"


def test_every_order_has_at_least_one_item(db):
    rows = db.execute(RULE_5_ORDERS_WITHOUT_ITEMS).fetchall()
    assert rows == [], f"{len(rows)} rows broke the rule, first rows: {rows[:5]}"
