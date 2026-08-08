-- aggregations.sql: Joins & Aggregations

-- Total revenue per customer
SELECT c.customer_id, c.name, c.segment,
       ROUND(SUM(oi.subtotal), 2) AS total_revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status = 'completed'
GROUP BY c.customer_id ORDER BY total_revenue DESC;

-- Revenue by category
SELECT p.category, COUNT(DISTINCT o.order_id) AS total_orders,
       SUM(oi.quantity) AS units_sold,
       ROUND(SUM(oi.subtotal), 2) AS total_revenue
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY p.category ORDER BY total_revenue DESC;

-- Monthly revenue trend
SELECT STRFTIME('%Y-%m', o.order_date) AS month,
       COUNT(DISTINCT o.order_id) AS orders_count,
       ROUND(SUM(oi.subtotal), 2) AS monthly_revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status = 'completed'
GROUP BY month ORDER BY month;

-- Average order value by segment
SELECT c.segment, COUNT(DISTINCT o.order_id) AS total_orders,
       ROUND(AVG(o.total_amount), 2) AS avg_order_value
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE o.status = 'completed'
GROUP BY c.segment ORDER BY avg_order_value DESC;
