-- window_functions.sql: Window Functions & CTEs

-- Customer LTV ranking with RANK and DENSE_RANK
SELECT customer_id, name, segment, total_revenue,
       RANK() OVER (ORDER BY total_revenue DESC) AS rank,
       DENSE_RANK() OVER (ORDER BY total_revenue DESC) AS dense_rank
FROM (
    SELECT c.customer_id, c.name, c.segment,
           ROUND(SUM(oi.subtotal), 2) AS total_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'completed'
    GROUP BY c.customer_id
) ORDER BY rank;

-- Running total and 3-month moving average using CTE
WITH monthly AS (
    SELECT STRFTIME('%Y-%m', o.order_date) AS month,
           ROUND(SUM(oi.subtotal), 2) AS monthly_revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'completed'
    GROUP BY month
)
SELECT month, monthly_revenue,
       ROUND(SUM(monthly_revenue) OVER (ORDER BY month), 2) AS running_total,
       ROUND(AVG(monthly_revenue) OVER (
           ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 2) AS moving_avg_3month
FROM monthly ORDER BY month;
