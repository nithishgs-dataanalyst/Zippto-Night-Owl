
from pathlib import Path
import pandas as pd
import json

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 1. LOAD RAW DATA
# --------------------------------------------------

df = pd.read_csv(RAW_DIR / "orders.csv")

raw_rows = len(df)
exact_duplicates = int(df.duplicated().sum())

print("Raw rows:", raw_rows)
print("Exact duplicate rows:", exact_duplicates)

# --------------------------------------------------
# 2. CONVERT ALL TIMESTAMPS TO IST
# --------------------------------------------------

df["created_at_ist"] = pd.NaT

legacy_mask = df["source_system"] == "legacy_pos"
app_mask = df["source_system"] == "app"

df.loc[legacy_mask, "created_at_ist"] = (
    pd.to_datetime(df.loc[legacy_mask, "created_at"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

df.loc[app_mask, "created_at_ist"] = (
    pd.to_datetime(df.loc[app_mask, "created_at"])
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_localize(None)
)

if df["created_at_ist"].isna().any():
    raise ValueError("Some timestamps could not be converted.")

# --------------------------------------------------
# 3. STANDARDIZE CITY NAMES
# --------------------------------------------------

city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",

    "mumbai": "Mumbai",
    "bombay": "Mumbai",

    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",

    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

df["city"] = (
    df["city"]
    .astype(str)
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

if df["city"].isna().any():
    unknown = df.loc[df["city"].isna(), "city"]
    raise ValueError(f"Unknown city values found: {unknown.unique()}")

# --------------------------------------------------
# 4. DEDUPLICATE ORDER IDs
# --------------------------------------------------

# Prefer app records over legacy POS records.
df["source_priority"] = df["source_system"].map({
    "app": 0,
    "legacy_pos": 1
})

if df["source_priority"].isna().any():
    raise ValueError("Unknown source_system values found.")

df = df.sort_values(
    ["source_priority"],
    kind="stable"
)

before_dedup = len(df)

df = df.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

duplicate_rows_removed = before_dedup - len(df)

df = df.drop(columns=["source_priority"])

if df["order_id"].duplicated().any():
    raise ValueError("Duplicate order IDs remain after cleaning.")

# --------------------------------------------------
# 5. SEPARATE DELIVERED, REFUND AND CANCELLED ROWS
# --------------------------------------------------

delivered = df[
    (df["status"] == "DELIVERED") &
    (~df["is_test"])
].copy()

refunds = df[
    (df["status"] == "REFUNDED") &
    (~df["is_test"])
].copy()

cancelled = df[
    (df["status"] == "CANCELLED") &
    (~df["is_test"])
].copy()

# Refund IDs use the -R suffix.
refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

delivered_ids = set(delivered["order_id"])

refunds["has_original_order"] = (
    refunds["original_order_id"].isin(delivered_ids)
)

# --------------------------------------------------
# 6. ADD LAUNCH FLAG
# --------------------------------------------------

launch_date = pd.Timestamp("2026-09-28 00:00:00")

for dataset in [delivered, refunds, cancelled]:
    dataset["since_launch"] = (
        dataset["created_at_ist"] >= launch_date
    )

# --------------------------------------------------
# 7. SAVE PROCESSED DATA
# --------------------------------------------------

df.to_parquet(
    PROCESSED_DIR / "canonical_orders.parquet",
    index=False
)

delivered.to_parquet(
    PROCESSED_DIR / "delivered_orders.parquet",
    index=False
)

refunds.to_parquet(
    PROCESSED_DIR / "refunds.parquet",
    index=False
)

cancelled.to_parquet(
    PROCESSED_DIR / "cancelled_orders.parquet",
    index=False
)

# --------------------------------------------------
# 8. SAVE CLEANING AUDIT
# --------------------------------------------------

audit = {
    "raw_rows": int(raw_rows),
    "exact_duplicate_rows_initially": int(exact_duplicates),
    "duplicate_rows_removed_by_order_id": int(duplicate_rows_removed),
    "canonical_rows": int(len(df)),
    "delivered_non_test_rows": int(len(delivered)),
    "refund_non_test_rows": int(len(refunds)),
    "cancelled_non_test_rows": int(len(cancelled)),
    "test_rows_in_canonical_data": int(df["is_test"].sum()),
    "unmatched_refunds_to_delivered_orders": int(
        (~refunds["has_original_order"]).sum()
    ),
    "remaining_duplicate_order_ids": int(
        df["order_id"].duplicated().sum()
    ),
    "cities": sorted(df["city"].dropna().unique().tolist())
}

with open(
    PROCESSED_DIR / "cleaning_audit.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(audit, file, indent=4)

# --------------------------------------------------
# 9. DISPLAY RESULTS
# --------------------------------------------------

print("\n========== CLEANING AUDIT ==========")

for key, value in audit.items():
    print(f"{key}: {value}")

print("\nProcessed files saved in:", PROCESSED_DIR)
print("Raw files were not modified.")
