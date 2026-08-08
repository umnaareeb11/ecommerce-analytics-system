"""
clean_data.py
-------------
Step 2: Data Cleaning & Validation using Pandas.

Actions performed:
  - Remove duplicate rows
  - Strip whitespace / normalise casing
  - Handle missing values (drop or fill based on column criticality)
  - Fix data-type issues (dates, numerics)
  - Validate referential integrity across tables
  - Remove / flag invalid business-logic values
  - Export cleaned CSVs to data/cleaned/
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime, date

RAW_DIR   = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
CLEAN_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cleaned")
os.makedirs(CLEAN_DIR, exist_ok=True)

TODAY = date.today()

def report(label: str, before: int, after: int):
    removed = before - after
    print(f"   [{label}] {before:>5} -> {after:>5} rows  (removed {removed})")


# ── 1. Clean Customers ───────────────────────────────────────────────────────
def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    print("\n-- Cleaning customers --")
    n0 = len(df)

    df["name"]    = df["name"].astype(str).str.strip().str.title()
    df["city"]    = df["city"].astype(str).str.strip().str.title()
    df["country"] = df["country"].astype(str).str.strip().str.upper()
    df["segment"] = df["segment"].astype(str).str.strip().str.title()

    df = df.drop_duplicates()
    report("drop_duplicates", n0, len(df)); n0 = len(df)

    df = df.drop_duplicates(subset=["customer_id"], keep="first")
    report("unique customer_id", n0, len(df)); n0 = len(df)

    df["registration_date"] = pd.to_datetime(df["registration_date"], errors="coerce").dt.date

    mask_future = df["registration_date"].apply(
        lambda d: d > TODAY if pd.notna(d) else False
    )
    df = df[~mask_future]
    report("future reg dates", n0, len(df)); n0 = len(df)

    email_mask = df["email"].notna() & ~df["email"].astype(str).str.contains(
        r"^[^@]+@[^@]+\.[^@]+$", regex=True
    )
    df.loc[email_mask, "email"] = np.nan
    print(f"   [bad emails nullified] {email_mask.sum()} emails cleared")

    df["phone"] = df["phone"].fillna("N/A")

    valid_segs = {"Premium", "Regular", "Budget"}
    df = df[df["segment"].isin(valid_segs)]
    report("valid segment", n0, len(df))

    print(f"   customers cleaned: {len(df)} rows")
    return df.reset_index(drop=True)


# ── 2. Clean Products ────────────────────────────────────────────────────────
def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    print("\n-- Cleaning products --")
    n0 = len(df)

    df["name"]     = df["name"].astype(str).str.strip().str.title()
    df["category"] = df["category"].astype(str).str.strip().str.title()
    df["supplier"] = df["supplier"].fillna("Unknown Supplier")

    df = df.drop_duplicates()
    report("drop_duplicates", n0, len(df)); n0 = len(df)

    df = df.drop_duplicates(subset=["product_id"], keep="first")
    report("unique product_id", n0, len(df)); n0 = len(df)

    neg_mask = df["price"] < 0
    df.loc[neg_mask, "price"] = df.loc[neg_mask, "price"].abs()
    print(f"   [negative prices fixed] {neg_mask.sum()} rows corrected")

    zero_mask = df["price"] == 0
    df = df[~zero_mask]
    report("zero prices removed", n0, len(df)); n0 = len(df)

    df["stock"] = df["stock"].clip(lower=0)

    valid_cats = {"Electronics", "Clothing", "Books", "Home & Garden",
                  "Sports", "Toys", "Beauty", "Automotive"}
    df = df[df["category"].isin(valid_cats)]
    report("valid category", n0, len(df))

    print(f"   products cleaned: {len(df)} rows")
    return df.reset_index(drop=True)


# ── 3. Clean Orders ──────────────────────────────────────────────────────────
def clean_orders(df: pd.DataFrame, valid_customer_ids: set) -> pd.DataFrame:
    print("\n-- Cleaning orders --")
    n0 = len(df)

    df["shipping_city"] = df["shipping_city"].fillna("Unknown")
    df["status"]        = df["status"].astype(str).str.strip().str.lower()

    df = df.drop_duplicates()
    report("drop_duplicates", n0, len(df)); n0 = len(df)

    df = df.drop_duplicates(subset=["order_id"], keep="first")
    report("unique order_id", n0, len(df)); n0 = len(df)

    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce").dt.date

    df = df[df["order_date"].notna()]
    report("non-null order_date", n0, len(df)); n0 = len(df)

    future_mask = df["order_date"].apply(lambda d: d > TODAY)
    df = df[~future_mask]
    report("future orders removed", n0, len(df)); n0 = len(df)

    df = df[df["customer_id"].isin(valid_customer_ids)]
    report("valid customer_id (RI)", n0, len(df)); n0 = len(df)

    valid_statuses = {"completed", "pending", "cancelled", "returned"}
    df = df[df["status"].isin(valid_statuses)]
    report("valid status", n0, len(df))

    print(f"   orders cleaned: {len(df)} rows")
    return df.reset_index(drop=True)


# ── 4. Clean Order Items ─────────────────────────────────────────────────────
def clean_order_items(df: pd.DataFrame,
                      valid_order_ids: set,
                      valid_product_ids: set) -> pd.DataFrame:
    print("\n-- Cleaning order_items --")
    n0 = len(df)

    df = df.drop_duplicates()
    report("drop_duplicates", n0, len(df)); n0 = len(df)

    df = df.drop_duplicates(subset=["item_id"], keep="first")
    report("unique item_id", n0, len(df)); n0 = len(df)

    df = df[df["quantity"] > 0]
    report("positive quantity", n0, len(df)); n0 = len(df)

    df = df[df["unit_price"] > 0]
    report("positive unit_price", n0, len(df)); n0 = len(df)

    df["subtotal"] = (df["quantity"] * df["unit_price"]).round(2)
    print("   [subtotal recalculated] all rows corrected")

    df = df[df["order_id"].isin(valid_order_ids)]
    report("valid order_id (RI)", n0, len(df)); n0 = len(df)

    df = df[df["product_id"].isin(valid_product_ids)]
    report("valid product_id (RI)", n0, len(df))

    print(f"   order_items cleaned: {len(df)} rows")
    return df.reset_index(drop=True)


# ── 5. Update order total_amount ─────────────────────────────────────────────
def fill_order_totals(orders: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    totals = items.groupby("order_id")["subtotal"].sum().reset_index()
    totals.rename(columns={"subtotal": "total_amount"}, inplace=True)
    orders = orders.drop(columns=["total_amount"], errors="ignore")
    orders = orders.merge(totals, on="order_id", how="left")
    orders["total_amount"] = orders["total_amount"].fillna(0).round(2)
    return orders


# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    print("=" * 55)
    print("  E-Commerce Data Cleaning Pipeline")
    print("=" * 55)

    customers   = pd.read_csv(f"{RAW_DIR}/customers.csv")
    products    = pd.read_csv(f"{RAW_DIR}/products.csv")
    orders      = pd.read_csv(f"{RAW_DIR}/orders.csv")
    order_items = pd.read_csv(f"{RAW_DIR}/order_items.csv")

    print(f"\nRaw row counts:")
    print(f"  customers   : {len(customers)}")
    print(f"  products    : {len(products)}")
    print(f"  orders      : {len(orders)}")
    print(f"  order_items : {len(order_items)}")

    customers_clean   = clean_customers(customers)
    products_clean    = clean_products(products)

    valid_cids = set(customers_clean["customer_id"])
    valid_pids = set(products_clean["product_id"])

    orders_clean      = clean_orders(orders, valid_cids)

    valid_oids = set(orders_clean["order_id"])

    order_items_clean = clean_order_items(order_items, valid_oids, valid_pids)

    orders_clean = fill_order_totals(orders_clean, order_items_clean)

    customers_clean.to_csv(f"{CLEAN_DIR}/customers_clean.csv",     index=False)
    products_clean.to_csv(f"{CLEAN_DIR}/products_clean.csv",       index=False)
    orders_clean.to_csv(f"{CLEAN_DIR}/orders_clean.csv",           index=False)
    order_items_clean.to_csv(f"{CLEAN_DIR}/order_items_clean.csv", index=False)

    print("\n" + "=" * 55)
    print("  Cleaned row counts:")
    print(f"  customers_clean   : {len(customers_clean)}")
    print(f"  products_clean    : {len(products_clean)}")
    print(f"  orders_clean      : {len(orders_clean)}")
    print(f"  order_items_clean : {len(order_items_clean)}")
    print(f"\nCleaned CSVs saved to: {os.path.abspath(CLEAN_DIR)}")
    print("=" * 55)


if __name__ == "__main__":
    main()
