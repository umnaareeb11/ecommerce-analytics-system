"""
report_cli.py
-------------
Step 8: CLI Reporting Tool
Connects to the SQLite database and runs queries dynamically.
Usage: run_report("report_name")
Available reports: top_customers, category_revenue, monthly_trend,
                   rfm_segments, cohort_analysis
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "ecommerce.db")

QUERIES = {
    "top_customers": """
        SELECT c.name, COUNT(o.order_id) AS total_orders,
               ROUND(SUM(o.total_amount), 2) AS total_revenue
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.status = 'completed'
        GROUP BY c.customer_id
        ORDER BY total_revenue DESC
        LIMIT 10;
    """,

    "category_revenue": """
        SELECT p.category,
               COUNT(oi.item_id) AS items_sold,
               ROUND(SUM(oi.subtotal), 2) AS total_revenue
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.status = 'completed'
        GROUP BY p.category
        ORDER BY total_revenue DESC;
    """,

    "monthly_trend": """
        SELECT STRFTIME('%Y-%m', order_date) AS month,
               COUNT(order_id) AS total_orders,
               ROUND(SUM(total_amount), 2) AS monthly_revenue
        FROM orders
        WHERE status = 'completed'
        GROUP BY month
        ORDER BY month;
    """,

    "rfm_segments": """
        WITH rfm AS (
            SELECT c.customer_id, c.name,
                   JULIANDAY('now') - JULIANDAY(MAX(o.order_date)) AS recency,
                   COUNT(o.order_id) AS frequency,
                   ROUND(SUM(o.total_amount), 2) AS monetary
            FROM customers c
            JOIN orders o ON c.customer_id = o.customer_id
            WHERE o.status = 'completed'
            GROUP BY c.customer_id
        ),
        scored AS (
            SELECT *,
                   CASE WHEN recency <= 30 THEN 3
                        WHEN recency <= 90 THEN 2 ELSE 1 END AS r_score,
                   CASE WHEN frequency >= 5 THEN 3
                        WHEN frequency >= 2 THEN 2 ELSE 1 END AS f_score,
                   CASE WHEN monetary >= 1000 THEN 3
                        WHEN monetary >= 300 THEN 2 ELSE 1 END AS m_score
            FROM rfm
        )
        SELECT
            CASE WHEN r_score=3 AND f_score=3 THEN 'Champions'
                 WHEN r_score>=2 AND f_score>=2 THEN 'Loyal'
                 WHEN r_score=1 AND f_score>=2 THEN 'At Risk'
                 ELSE 'Lost' END AS segment,
            COUNT(*) AS customer_count
        FROM scored
        GROUP BY segment
        ORDER BY customer_count DESC;
    """,

    "cohort_analysis": """
        WITH first_purchase AS (
            SELECT customer_id,
                   STRFTIME('%Y-%m', MIN(order_date)) AS cohort_month
            FROM orders
            WHERE status = 'completed'
            GROUP BY customer_id
        ),
        cohort_orders AS (
            SELECT fp.cohort_month,
                   COUNT(DISTINCT o.customer_id) AS active_customers,
                   COUNT(o.order_id) AS total_orders
            FROM first_purchase fp
            JOIN orders o ON fp.customer_id = o.customer_id
            WHERE o.status = 'completed'
            GROUP BY fp.cohort_month
        )
        SELECT cohort_month, active_customers, total_orders,
               ROUND(CAST(total_orders AS FLOAT) / active_customers, 2) AS avg_orders_per_customer
        FROM cohort_orders
        ORDER BY cohort_month;
    """
}


def run_report(report_name: str, db_path: str = DB_PATH):
    # Validate report name
    if not report_name or not isinstance(report_name, str):
        print("Error: report_name must be a non-empty string.")
        print(f"Available reports: {', '.join(QUERIES.keys())}")
        return

    report_name = report_name.strip().lower()

    if report_name not in QUERIES:
        print(f"Error: Unknown report '{report_name}'.")
        print(f"Available reports: {', '.join(QUERIES.keys())}")
        return

    # Handle database connection errors
    if not os.path.exists(db_path):
        print(f"Error: Database not found at {db_path}")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(QUERIES[report_name])
        rows = cursor.fetchall()
        headers = [desc[0] for desc in cursor.description]
        conn.close()

        # Handle empty results
        if not rows:
            print(f"No data found for report: {report_name}")
            return

        # Print results as a table
        print(f"\n{'='*55}")
        print(f"  Report: {report_name.upper()}")
        print(f"{'='*55}")
        col_widths = [max(len(str(h)), max(len(str(r[i])) for r in rows))
                      for i, h in enumerate(headers)]
        header_line = "  ".join(str(h).ljust(col_widths[i]) for i, h in enumerate(headers))
        print(header_line)
        print("-" * len(header_line))
        for row in rows:
            print("  ".join(str(v).ljust(col_widths[i]) for i, v in enumerate(row)))
        print(f"{'='*55}\n")

    except sqlite3.Error as e:
        print(f"Database error: {e}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        run_report(sys.argv[1])
    else:
        print("Available reports:")
        for name in QUERIES:
            print(f"  - {name}")
        print('\nUsage: python report_cli.py <report_name>')
