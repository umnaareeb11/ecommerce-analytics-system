"""
generate_data.py
----------------
Step 1: Generate realistic e-commerce datasets with intentional inconsistencies.
Tables: customers, products, orders, order_items
Inconsistencies introduced:
  - Null values in optional fields
  - Duplicate rows
  - Mismatched foreign-key IDs
  - Invalid / future dates
  - Negative or zero prices/quantities
  - Mixed-case / extra-whitespace strings
"""

import random
import os
import pandas as pd
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()
random.seed(42)
Faker.seed(42)

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

#  Configuration 
NUM_CUSTOMERS = 300
NUM_PRODUCTS   = 80
NUM_ORDERS     = 800
NUM_ORDER_ITEMS = 2000

CATEGORIES = ["Electronics", "Clothing", "Books", "Home & Garden",
              "Sports", "Toys", "Beauty", "Automotive"]
SEGMENTS   = ["Premium", "Regular", "Budget"]
STATUSES   = ["completed", "pending", "cancelled", "returned"]

# 1. Customers 
def generate_customers(n: int) -> pd.DataFrame:
    rows = []
    for i in range(1, n + 1):
        row = {
            "customer_id":    i,
            "name":           fake.name(),
            "email":          fake.email() if random.random() > 0.05 else None,
            "phone":          fake.phone_number() if random.random() > 0.08 else None,
            "city":           fake.city(),
            "country":        fake.country_code(),
            "segment":        random.choice(SEGMENTS),
            "registration_date": (datetime(2020, 1, 1) +
                                  timedelta(days=random.randint(0, 1460))).date(),
        }
        if random.random() < 0.06:
            row["name"] = "  " + row["name"].upper() + "  "
        rows.append(row)

    df = pd.DataFrame(rows)
    dupes = df.sample(15, random_state=1)
    df = pd.concat([df, dupes], ignore_index=True)
    bad_idx = df.sample(5, random_state=2).index
    df.loc[bad_idx, "email"] = "NOT_AN_EMAIL"
    return df


# 2. Products
def generate_products(n: int) -> pd.DataFrame:
    rows = []
    for i in range(1, n + 1):
        price = round(random.uniform(5, 500), 2)
        row = {
            "product_id":  i,
            "name":        fake.catch_phrase(),
            "category":    random.choice(CATEGORIES),
            "price":       price,
            "stock":       random.randint(0, 500),
            "supplier":    fake.company() if random.random() > 0.07 else None,
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    bad_idx = df.sample(4, random_state=3).index
    df.loc[bad_idx, "price"] = df.loc[bad_idx, "price"] * -1
    zero_idx = df.sample(3, random_state=4).index
    df.loc[zero_idx, "price"] = 0.0
    dupes = df.sample(8, random_state=5)
    df = pd.concat([df, dupes], ignore_index=True)
    return df


# 3. Orders
def generate_orders(n: int, valid_customer_ids: list) -> pd.DataFrame:
    rows = []
    for i in range(1, n + 1):
        order_date = datetime(2021, 1, 1) + timedelta(days=random.randint(0, 1460))
        row = {
            "order_id":       i,
            "customer_id":    random.choice(valid_customer_ids),
            "order_date":     order_date.date(),
            "status":         random.choice(STATUSES),
            "shipping_city":  fake.city() if random.random() > 0.04 else None,
            "total_amount":   None,
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    future_idx = df.sample(20, random_state=6).index
    df.loc[future_idx, "order_date"] = (
        datetime.today() + timedelta(days=random.randint(30, 365))
    ).date()
    bogus_ids = [9999, 8888, 7777, 6666, 5555, 4444, 3333, 2222, 1111, 99998]
    bogus_idx = df.sample(10, random_state=7).index
    df.loc[bogus_idx, "customer_id"] = random.choices(bogus_ids, k=10)
    dupes = df.sample(12, random_state=8)
    df = pd.concat([df, dupes], ignore_index=True)
    return df


# 4. Order Items
def generate_order_items(n: int, valid_order_ids: list,
                         valid_product_ids: list) -> pd.DataFrame:
    rows = []
    for i in range(1, n + 1):
        qty = random.randint(1, 10)
        price = round(random.uniform(5, 500), 2)
        row = {
            "item_id":     i,
            "order_id":    random.choice(valid_order_ids),
            "product_id":  random.choice(valid_product_ids),
            "quantity":    qty,
            "unit_price":  price,
            "subtotal":    round(qty * price, 2),
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    neg_idx = df.sample(6, random_state=9).index
    df.loc[neg_idx, "quantity"] = -df.loc[neg_idx, "quantity"]
    orphan_oids = [9001, 9002, 9003, 9004, 9005]
    orphan_idx = df.sample(8, random_state=10).index
    df.loc[orphan_idx, "order_id"] = random.choices(orphan_oids, k=8)
    wrong_idx = df.sample(10, random_state=11).index
    df.loc[wrong_idx, "subtotal"] = df.loc[wrong_idx, "subtotal"] * random.uniform(0.5, 2.0)
    dupes = df.sample(15, random_state=12)
    df = pd.concat([df, dupes], ignore_index=True)
    return df


# Main 
def main():
    print("Generating datasets...")

    customers  = generate_customers(NUM_CUSTOMERS)
    products   = generate_products(NUM_PRODUCTS)

    valid_cids = list(range(1, NUM_CUSTOMERS + 1))
    valid_pids = list(range(1, NUM_PRODUCTS + 1))

    orders     = generate_orders(NUM_ORDERS, valid_cids)

    valid_oids = list(range(1, NUM_ORDERS + 1))
    order_items = generate_order_items(NUM_ORDER_ITEMS, valid_oids, valid_pids)

    customers.to_csv(f"{OUTPUT_DIR}/customers.csv",   index=False)
    products.to_csv(f"{OUTPUT_DIR}/products.csv",     index=False)
    orders.to_csv(f"{OUTPUT_DIR}/orders.csv",         index=False)
    order_items.to_csv(f"{OUTPUT_DIR}/order_items.csv", index=False)

    print(f"customers.csv   -> {len(customers)} rows")
    print(f"products.csv    -> {len(products)} rows")
    print(f"orders.csv      -> {len(orders)} rows")
    print(f"order_items.csv -> {len(order_items)} rows")
    print(f"Raw CSVs saved to: {os.path.abspath(OUTPUT_DIR)}")


if __name__ == "__main__":
    main()
