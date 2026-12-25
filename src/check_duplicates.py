
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "data" / "raw" / "orders.csv")

# 1. Count timestamps explicitly stamped with UTC "Z"
utc_mask = df["created_at"].astype(str).str.endswith("Z")
print("\n1. RAW UTC-STAMPED TIMESTAMP ROWS")
print("Count:", utc_mask.sum())

# 2. Convert timestamps to IST for comparison only
df["created_at_ist"] = pd.NaT

legacy = df["source_system"].eq("legacy_pos")
app = df["source_system"].eq("app")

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

print("\n2. TIMESTAMP PARSING")
print("Unparsed timestamps:", df["created_at_ist"].isna().sum())

# 3. Examine repeated order IDs
duplicates = df[df.duplicated("order_id", keep=False)].copy()

group_sizes = duplicates.groupby("order_id").size()

print("\n3. REPEATED ORDER ID GROUP SIZES")
print(group_sizes.value_counts().sort_index().to_string())

print("\n4. REPEATED ORDER IDS BY STATUS")
print(
    duplicates.groupby("status")["order_id"]
    .nunique()
    .to_string()
)

# 5. Check whether business fields differ within repeated IDs
compare_columns = [
    "customer_id", "store_id", "rider_id", "city", "status",
    "gmv", "discount", "delivery_fee", "promo_code",
    "promised_minutes", "delivered_minutes", "is_test"
]

different_groups = []

for order_id, group in duplicates.groupby("order_id"):
    if any(group[col].nunique(dropna=False) > 1 for col in compare_columns):
        different_groups.append(order_id)

print("\n5. REPEATED IDs WITH DIFFERENT BUSINESS DATA")
print("Count:", len(different_groups))

# 6. Check whether repeated IDs have the same IST timestamp
same_timestamp_groups = 0

for order_id, group in duplicates.groupby("order_id"):
    if group["created_at_ist"].nunique(dropna=False) == 1:
        same_timestamp_groups += 1

print("\n6. REPEATED IDs WITH SAME IST TIMESTAMP")
print("Count:", same_timestamp_groups)

# 7. Show examples where source/timestamp differs
print("\n7. EXAMPLES AFTER IST CONVERSION")

sample_ids = duplicates["order_id"].drop_duplicates().head(12)

show_columns = [
    "order_id", "status", "source_system",
    "created_at", "created_at_ist", "gmv"
]

print(
    duplicates[duplicates["order_id"].isin(sample_ids)][show_columns]
    .sort_values(["order_id", "source_system"])
    .to_string(index=False)
)

print("\nCompleted. No raw data was modified.")
