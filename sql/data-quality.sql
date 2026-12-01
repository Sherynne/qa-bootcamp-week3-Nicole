
-- Rule 1: Every order belongs to a customer that exists.
SELECT o.*
FROM orders o
LEFT JOIN customers c
ON o.customer_id = c.id
WHERE c.id IS NULL;


-- Rule 2: No two customers share an email address.
SELECT email, COUNT(email) AS email_count
FROM customers
GROUP BY email
HAVING COUNT(email) > 1;


-- Rule 3: Every order item has a quantity of at least 1.
SELECT *
FROM order_items
WHERE quantity < 1;


-- Rule 4: No product has negative stock.
SELECT *
FROM products
WHERE stock < 0;


-- Rule 5: Every order has at least one item.
SELECT o.*
FROM orders o
LEFT JOIN order_items oi
ON o.id = oi.order_id
WHERE oi.order_id IS NULL;

-- Stretch: Check whether each order total matches the calculated total of its items.
SELECT
    o.id AS order_id,
    o.total AS stored_total,
    SUM(oi.quantity * oi.unit_price) AS calculated_total
FROM orders o
JOIN order_items oi
    ON o.id = oi.order_id
GROUP BY o.id, o.total
HAVING o.total <> SUM(oi.quantity * oi.unit_price);