-- cohort_analysis.sql: Cohort & Retention Analysis

-- Cohort sizes by first purchase month
WITH first_purchase AS (
    SELECT customer_id,
           STRFTIME('%Y-%m', MIN(order_date)) AS cohort_month
    FROM orders WHERE status = 'completed'
    GROUP BY customer_id
)
SELECT cohort_month, COUNT(DISTINCT customer_id) AS total_customers
FROM first_purchase
GROUP BY cohort_month ORDER BY cohort_month;

-- Churned vs Repeat customers
WITH purchase_counts AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS total_orders
    FROM orders WHERE status = 'completed'
    GROUP BY customer_id
)
SELECT
    CASE WHEN total_orders = 1 THEN 'One-Time'
         WHEN total_orders BETWEEN 2 AND 3 THEN 'Occasional'
         ELSE 'Loyal' END AS customer_type,
    COUNT(*) AS customer_count
FROM purchase_counts
GROUP BY customer_type ORDER BY customer_count DESC;
