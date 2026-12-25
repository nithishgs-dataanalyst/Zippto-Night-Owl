
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "data" / "raw" / "orders.csv")

# Normalize timestamps to IST
legacy = df["source_system"].eq("legacy_pos")
app = df["source_system"].eq("app")

df["created_at_ist"] = pd.NaT

df.loc[legacy, "created_at_ist"] = (
    pd.to_datetime(df.loc[legacy, "created_at"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

df.loc[app, "created_at_ist"] = (
    pd.to_datetime(df.loc[app, "created_at"])
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_localize(None)
)

# Fields that should be compared between records
compare_columns = [
    "customer_id", "store_id", "rider_id", "city",
    "status", "gmv", "discount", "delivery_fee",
    "promo_code", "promised_minutes", "delivered_minutes",
    "is_test", "created_at_ist"
]

duplicates = df[df.duplicated("order_id", keep=False)].copy()

# Count how many duplicate groups differ in each field
print("\n1. DUPLICATE GROUPS WITH DIFFERENCES BY FIELD")

field_counts = {}

for column in compare_columns:
    count = 0

    for _, group in duplicates.groupby("order_id"):
        if group[column].nunique(dropna=False) > 1:
            count += 1

    field_counts[column] = count

print(pd.Series(field_counts).sort_values(ascending=False).to_string())

# Check source combinations
print("\n2. SOURCE SYSTEM COMBINATIONS")

source_combinations = (
    duplicates.groupby("order_id")["source_system"]
    .agg(lambda x: " + ".join(sorted(x)))
    .value_counts()
)

print(source_combinations.to_string())

# Check whether records are identical after timestamp normalization
print("\n3. DUPLICATE GROUPS IDENTICAL AFTER NORMALIZATION")

identical_count = 0

for _, group in duplicates.groupby("order_id"):
    if not group[compare_columns].drop_duplicates().shape[0] > 1:
        identical_count += 1

print("Identical groups:", identical_count)
print("Different groups:", duplicates["order_id"].nunique() - identical_count)

# Show examples of records that differ
print("\n4. EXAMPLES OF DIFFERENT DUPLICATE GROUPS")

shown = 0

for order_id, group in duplicates.groupby("order_id"):
    different_fields = [
        col for col in compare_columns
        if group[col].nunique(dropna=False) > 1
    ]

    if different_fields:
        print(f"\nOrder ID: {order_id}")
        print("Different fields:", different_fields)

        print(
            group[
                ["order_id", "source_system", "created_at"]
                + different_fields
            ].to_string(index=False)
        )

        shown += 1

    if shown == 10:
        break

print("\n5. REFUND ID FORMAT CHECK")

refunds = df[df["status"] == "REFUNDED"].copy()
refunds["possible_original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

print("Refund rows:", len(refunds))
print(
    "Refund IDs ending in -R:",
    refunds["order_id"].str.endswith("-R").sum()
)

print("\nCompleted. No raw data was modified.")
