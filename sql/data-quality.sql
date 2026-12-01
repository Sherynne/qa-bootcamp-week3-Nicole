SELECT o.*
FROM orders o
LEFT JOIN customers c
ON o.customer_id = c.id
WHERE c.id IS NULL;

SELECT email, COUNT(email) AS email_count
FROM customers
GROUP BY email
HAVING COUNT(email) > 1;

SELECT *
FROM order_items
WHERE quantity < 1;


SELECT *
FROM products
WHERE stock < 0;


SELECT o.*
FROM orders o
LEFT JOIN order_items oi
ON o.id = oi.order_id
WHERE oi.order_id IS NULL;
