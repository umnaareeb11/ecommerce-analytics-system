# E-Commerce Order Analytics System

## About the Project

This project is a small end-to-end e-commerce analytics system built using Python and SQL.

The main idea is to take raw order data, clean and validate it, store it in a database, and then use SQL queries to get useful business insights from it.

The project also includes customer segmentation, cohort analysis, and a simple reporting tool that can be used to generate different reports.

---

## Project Structure

ecommerce-analytics-system/
├── data/
│ ├── raw/ # Original datasets with intentional inconsistencies
│ └── cleaned/ # Cleaned and validated datasets
├── scripts/
│ ├── generate_data.py # Step 1: Creates sample e-commerce data using Faker
│ ├── clean_data.py # Step 2: Cleans and validates the data using Pandas
│ └── report_cli.py # Step 8: CLI reporting tool
├── sql/
│ ├── schema.sql # Database tables with PK, FK, NOT NULL constraints
│ ├── aggregations.sql # Revenue and customer analysis queries
│ ├── window_functions.sql # RANK, DENSE_RANK, running totals, moving averages
│ └── cohort_analysis.sql # Cohort sizes and retention analysis
├── output/
│ └── sample_reports/ # Sample report screenshots
└── README.md


---

## Intentional Inconsistencies Added (Step 1)

The raw data was generated with the following intentional problems to simulate real-world messy data:

| Table | Inconsistency |
|-------|--------------|
| customers | 15 duplicate rows |
| customers | 5 invalid email formats (NOT_AN_EMAIL) |
| customers | Mixed case and extra whitespace in names |
| customers | Some missing phone numbers |
| products | 8 duplicate rows |
| products | 4 negative prices |
| products | 3 zero-price products |
| orders | 12 duplicate rows |
| orders | 20 future-dated orders |
| orders | 10 orders with invalid customer_ids (9999) |
| orders | Some missing shipping cities |
| order_items | 15 duplicate rows |
| order_items | 6 negative quantities |
| order_items | 8 orphan order_ids (not in orders table) |
| order_items | 10 rows with incorrect subtotals |

---

## Data Cleaning Summary (Step 2)

| Table | Raw Rows | Cleaned Rows | Issues Fixed |
|-------|----------|--------------|--------------|
| customers | 315 | 300 | Duplicates, bad emails, whitespace |
| products | 88 | 77 | Duplicates, negative/zero prices |
| orders | 812 | 770 | Duplicates, future dates, invalid customer IDs |
| order_items | 2015 | 1822 | Duplicates, negative qty, orphan IDs, wrong subtotals |

---

## What the Project Does

### 1. Creating the Data
The project first creates sample customers, products, orders, and order items using the Faker library. Common data problems are added intentionally to simulate real-world messy datasets.

### 2. Cleaning the Data
Pandas is used to clean the generated data. This includes removing duplicates, handling missing values, fixing date formats, validating referential integrity across tables, and recalculating incorrect subtotals.

### 3. Storing Data in SQLite
After cleaning, the data is loaded into a SQLite database with proper schema constraints including primary keys, foreign keys, and NOT NULL checks.

### 4. SQL Analysis (Joins & Aggregations)
SQL queries answer key business questions:
- Monthly revenue trends
- Revenue by product category
- Top customers by lifetime value
- Average order value by customer segment

### 5. Window Functions & CTEs
- RANK and DENSE_RANK for customer lifetime value ranking
- Running totals using SUM() OVER
- 3-month moving averages using AVG() OVER with ROWS BETWEEN
- CTEs for multi-step aggregations (monthly revenue growth)

### 6. Customer Cohort Analysis
Cohorts are defined by a customer's first purchase month. The analysis tracks how many customers from each cohort returned in later months, identifying churned vs repeat customers.

### 7. RFM Customer Segmentation
Customers are scored on three dimensions:
- **Recency** – Days since last purchase (score 1-3)
- **Frequency** – Number of orders (score 1-3)
- **Monetary** – Total amount spent (score 1-3)

Combined score determines segment: Champion / Loyal / At Risk / Lost

### 8. CLI Reporting Tool
A reporting function accepts a report type argument and dynamically runs the appropriate SQL query:

```python
run_report('revenue')   # Monthly revenue trend
run_report('products')  # Top 10 products by revenue
run_report('customers') # Top 10 customers by lifetime value
run_report('retention') # Repeat vs one-time customers
run_report('rfm')       # RFM segmentation summary
```

### 9. Edge Case Handling
- Invalid report names → shows helpful error with valid options
- Empty query results → handled gracefully with warning message
- Database connection errors → caught with try/except
- Single customer lookups → tested and working
- Future date filtering → validated and removed

---

## Sample Output

### Top 10 Customers by Revenue

customer_id name segment total_revenue
15 Jeffrey Daniels Regular 18279.57
171 Debra Quinn Budget 16403.93
170 Nathaniel Conway Budget 15329.78


### Revenue by Category
   category  total_orders  units_sold  total_revenue
       Toys            70         506      128799.88
   Clothing            67         398      115670.28
     Sports            62         382      109581.49

### RFM Segment Summary

rfm_segment count
At Risk 80
Lost 32
Loyal 20


---

## Running the Project in Google Colab

Run the notebook cells in the following order:

1. Create the project folders
2. Install Faker library (`!pip install faker`)
3. Generate the sample data
4. Load raw CSVs
5. Clean each table (customers, products, orders, order_items)
6. Save cleaned CSVs
7. Create SQLite database and load data
8. Run SQL analytics queries
9. Run edge case tests
10. Save SQL files and README, download ZIP

---

## Available Reports

| Report | Description |
|--------|-------------|
| `run_report('revenue')` | Monthly revenue trend with order count |
| `run_report('products')` | Top 10 products by units sold and revenue |
| `run_report('customers')` | Top 10 customers by lifetime value |
| `run_report('retention')` | One-time vs occasional vs loyal customers |
| `run_report('rfm')` | RFM segment breakdown |

---

## Technologies Used

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.x | Core language |
| Pandas | 2.x | Data cleaning |
| Faker | 40.x | Data generation |
| SQLite3 | Built-in | Database |
| SQL | - | Analytics queries |
| Google Colab | - | Development environment |

---

## Project Goal

The goal of this project is to demonstrate a complete data engineering workflow — starting from raw data generation, through cleaning and validation, loading into a relational database, and finally using SQL and Python to generate useful business insights.
