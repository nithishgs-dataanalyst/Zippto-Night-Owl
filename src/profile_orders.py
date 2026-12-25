
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
ORDERS_FILE = BASE_DIR / "data" / "raw" / "orders.csv"

df = pd.read_csv(ORDERS_FILE)

print("\n1. ORDER STATUS COUNTS")
print(df["status"].value_counts(dropna=False).to_string())

print("\n2. TEST VS NON-TEST ORDERS")
print(df["is_test"].value_counts(dropna=False).to_string())

print("\n3. EXACT DUPLICATE ROWS")
print("Count:", df.duplicated().sum())

print("\n4. DUPLICATE ORDER ID SUMMARY")
duplicate_mask = df.duplicated("order_id", keep=False)
duplicate_rows = df[duplicate_mask]

print("Rows belonging to repeated order IDs:", len(duplicate_rows))
print("Number of repeated order IDs:", duplicate_rows["order_id"].nunique())

print("\n5. SAMPLE REPEATED ORDER IDs")
sample_ids = duplicate_rows["order_id"].drop_duplicates().head(10)

columns = [
    "order_id", "customer_id", "status", "gmv",
    "discount", "delivery_fee", "created_at",
    "source_system", "is_test"
]

print(
    duplicate_rows[duplicate_rows["order_id"].isin(sample_ids)][columns]
    .sort_values("order_id")
    .to_string(index=False)
)

print("\n6. SOURCE SYSTEM COUNTS")
print(df["source_system"].value_counts(dropna=False).to_string())

print("\n7. TIMESTAMP SAMPLES BY SOURCE SYSTEM")
for source, group in df.groupby("source_system"):
    print(f"\n{source}:")
    print(group["created_at"].head(5).to_string(index=False))

print("\n8. CITY SPELLING COUNTS")
print(df["city"].value_counts(dropna=False).to_string())

print("\n9. NEGATIVE GMV ROWS")
negative = df[df["gmv"] < 0]
print("Count:", len(negative))
if not negative.empty:
    print(negative[columns].head(15).to_string(index=False))

print("\n10. STATUS VS DELIVERED MINUTES")
print(
    df.groupby("status")["delivered_minutes"]
    .agg(["count", "size"])
    .to_string()
)

print("\nProfile completed. No raw data was modified.")
