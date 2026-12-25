
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

files = {
    "orders": ("orders.csv", "city"),
    "customers": ("customers.csv", "city"),
    "stores": ("stores.csv", "city"),
    "riders": ("riders.csv", "city"),
}

for name, (filename, column) in files.items():
    df = pd.read_csv(RAW_DIR / filename)

    print(f"\n{'=' * 50}")
    print(f"{name.upper()} CITY VALUES")
    print("=" * 50)

    counts = df[column].value_counts(dropna=False)
    print(counts.to_string())

# Check refund links
orders = pd.read_csv(RAW_DIR / "orders.csv")

refunds = orders[orders["status"] == "REFUNDED"].copy()
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

original_ids = set(orders.loc[
    orders["status"] != "REFUNDED", "order_id"
])

linked = refunds["original_order_id"].isin(original_ids)

print("\nREFUND LINK CHECK")
print("Total refund rows:", len(refunds))
print("Refunds with matching original order:", linked.sum())
print("Refunds without matching original order:", (~linked).sum())

print("\nNo files were modified.")
