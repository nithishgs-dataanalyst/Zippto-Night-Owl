
from pathlib import Path
import pandas as pd
import json

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

print("ZIPTTO CLEANED DATA VALIDATION")
print("=" * 45)

# Load processed datasets
canonical = pd.read_parquet(
    PROCESSED_DIR / "canonical_orders.parquet"
)

delivered = pd.read_parquet(
    PROCESSED_DIR / "delivered_orders.parquet"
)

refunds = pd.read_parquet(
    PROCESSED_DIR / "refunds.parquet"
)

cancelled = pd.read_parquet(
    PROCESSED_DIR / "cancelled_orders.parquet"
)

# 1. Row counts
print("\n1. ROW COUNTS")
print("Canonical:", len(canonical))
print("Delivered:", len(delivered))
print("Refunds:", len(refunds))
print("Cancelled:", len(cancelled))

# 2. Duplicate validation
print("\n2. DUPLICATE VALIDATION")
print("Duplicate canonical IDs:", canonical["order_id"].duplicated().sum())

# 3. City validation
print("\n3. CITY VALIDATION")
print(canonical["city"].value_counts().to_string())

# 4. Status validation
print("\n4. STATUS VALIDATION")
print("Delivered statuses:", delivered["status"].unique())
print("Refund statuses:", refunds["status"].unique())
print("Cancelled statuses:", cancelled["status"].unique())

# 5. Test order validation
print("\n5. TEST ORDER VALIDATION")
print("Test rows in delivered:", delivered["is_test"].sum())
print("Test rows in refunds:", refunds["is_test"].sum())
print("Test rows in cancelled:", cancelled["is_test"].sum())

# 6. Timestamp validation
print("\n6. TIMESTAMP VALIDATION")
print("Missing canonical IST timestamps:", canonical["created_at_ist"].isna().sum())
print("Minimum timestamp:", canonical["created_at_ist"].min())
print("Maximum timestamp:", canonical["created_at_ist"].max())

# 7. Refund validation
print("\n7. REFUND VALIDATION")
print("Unmatched refunds:", (~refunds["has_original_order"]).sum())
print("Refund GMV total:", refunds["gmv"].sum())

# 8. Launch-period validation
print("\n8. LAUNCH PERIOD")
print("Delivered since launch:", delivered["since_launch"].sum())
print("Refunds since launch:", refunds["since_launch"].sum())

# 9. Read audit file
print("\n9. CLEANING AUDIT")
with open(PROCESSED_DIR / "cleaning_audit.json", encoding="utf-8") as f:
    print(json.dumps(json.load(f), indent=4))

print("\nValidation completed. No files were modified.")
