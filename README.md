# Order Analytics Engine

A  data engineering project that takes e-commerce order data through a complete process from generating raw data and cleaning it to storing it in SQLite and running SQL-based analysis.

## About the Project

I built this project to understand how a basic data pipeline works in a practical e-commerce scenario.

The project starts by creating sample customer, product, order, and order-item data. Some common data problems are intentionally added to the raw data so that the cleaning process is closer to what we may see in real datasets.

After cleaning the data with Pandas, it is loaded into a SQLite database. SQL queries are then used to analyze sales, customers, revenue trends, customer retention, and RFM segments.

## Project Structure

```text
order-analytics-engine/
│
├── data/
│   ├── raw/                    # Raw generated CSV files
│   └── cleaned/                # Cleaned CSV files
│
├── scripts/
│   ├── generate_data.py        # Generates the sample data
│   ├── clean_data.py           # Cleans and validates the data
│   └── load_to_sqlite.py       # Loads data into SQLite
│
├── sql/
│   ├── schema.sql              # Database tables and constraints
│   ├── aggregations.sql        # Revenue and order analysis
│   ├── window_functions.sql   # Rankings and running calculations
│   ├── cohort_analysis.sql     # Customer retention analysis
│   └── rfm_segmentation.sql    # RFM customer segmentation
│
├── ecommerce.db                # SQLite database
└── README.md
```

## Dataset

The project works with four main tables:

| Table       | Raw Rows | Cleaned Rows | Problems Added                                      |
| ----------- | -------: | -----------: | --------------------------------------------------- |
| customers   |      315 |          300 | Duplicates, invalid emails, future dates            |
| products    |       88 |           77 | Negative/zero prices, duplicates                    |
| orders      |      812 |          770 | Invalid customer IDs, future dates, duplicates      |
| order_items |     2015 |         1822 | Invalid quantities, orphan IDs, incorrect subtotals |

The numbers above are from the current generated dataset. They may change if the data generation script is run again.

## How the Pipeline Works

### 1. Generate the Data

The `generate_data.py` script creates sample data using Faker.

I intentionally added some data quality issues such as:

* Missing values
* Duplicate records
* Invalid customer/product IDs
* Future dates
* Negative or zero prices
* Invalid quantities

This gives the cleaning step some realistic cases to handle.

### 2. Clean the Data

The `clean_data.py` script uses Pandas to clean the four datasets.

Some of the cleaning includes:

* Removing duplicate records
* Removing duplicate primary IDs
* Cleaning text fields and whitespace
* Converting dates into the correct format
* Removing future-dated records
* Checking and clearing invalid email addresses
* Handling invalid product prices
* Removing products with zero prices
* Checking relationships between tables
* Recalculating order subtotals and totals

The idea is to make sure that only usable data reaches the database.

### 3. Load the Data into SQLite

After cleaning, the datasets are loaded into a SQLite database.

The database contains:

* Primary keys
* Foreign keys
* `NOT NULL` constraints
* `CHECK` constraints
* Indexes for commonly used columns

These constraints help maintain the relationships and quality of the data after it is loaded.

## SQL Analysis

Once the data is in SQLite, I used SQL to answer different business questions.

### Revenue and Order Analysis

Some of the queries look at:

* Top customers by revenue
* Revenue by product category
* Monthly revenue trends
* Average order value by customer segment

### Window Functions

Window functions are used for calculations such as:

* Ranking customers using `RANK()` and `DENSE_RANK()`
* Calculating running revenue totals
* Finding 3-month moving averages
* Using CTEs to make complex queries easier to manage

### Cohort Analysis

Cohort analysis is used to understand customer retention.

Customers are grouped according to the month of their first purchase, and their activity in later months is tracked.

This helps identify:

* How many customers return after their first purchase
* Repeat purchase patterns
* Retained customers
* Customers who stop purchasing

### RFM Segmentation

I also used RFM analysis to group customers based on their purchasing behavior.

* **Recency** — How recently the customer ordered
* **Frequency** — How many orders the customer made
* **Monetary** — How much the customer spent

Based on these scores, customers are grouped into segments such as:

* Champions
* Loyal
* At Risk
* Lost

## Reporting Tool

The project also includes a simple reporting function so that common reports can be generated without manually running each SQL query.

```python
run_report("top_customers")
run_report("category_revenue")
run_report("monthly_trend")
run_report("rfm_segments")
run_report("cohort_analysis")
```

Each option generates a different report based on the data in the database.

## Technologies Used

* **Python 3.x**
* **Pandas** — Data cleaning and processing
* **Faker** — Sample data generation
* **NumPy** — Data manipulation
* **SQLite** — Database storage
* **SQL** — Analysis and reporting
* **Google Colab** — Development and testing

## Running the Project

Clone the repository and install the required libraries:

```bash
pip install faker pandas numpy
```

Then run the scripts in order:

```bash
python scripts/generate_data.py
python scripts/clean_data.py
python scripts/load_to_sqlite.py
```

After loading the data, the SQL files can be run against the SQLite database to perform the analysis.

If you are using Google Colab, the notebook can also be executed cell by cell in the same order.

## What I Learned

Working on this project helped me understand how different parts of a data pipeline fit together — starting from raw data, handling data quality issues, validating relationships, loading the data into a database, and finally using SQL to generate useful insights.

The main focus of the project was not just writing queries, but understanding what happens to data **before it reaches the database and how it can be used after that**.


