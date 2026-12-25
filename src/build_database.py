
from pathlib import Path
import duckdb
import pandas as pd
import json

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_DIR = BASE_DIR / "database"

DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "zippto.duckdb"

# Connect to the local DuckDB database
con = duckdb.connect(str(DB_PATH))

print("Building Zippto DuckDB database...")
print("Database:", DB_PATH)

# --------------------------------------------------
# 1. LOAD PROCESSED ORDER TABLES
# --------------------------------------------------

parquet_tables = {
    "canonical_orders": "canonical_orders.parquet",
    "delivered_orders": "delivered_orders.parquet",
    "refunds": "refunds.parquet",
    "cancelled_orders": "cancelled_orders.parquet"
}

for table_name, filename in parquet_tables.items():
    file_path = (PROCESSED_DIR / filename).as_posix()

    con.execute(
        f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT * FROM read_parquet('{file_path}')
        """
    )

    print(f"Loaded table: {table_name}")

# --------------------------------------------------
# 2. LOAD REFERENCE CSV TABLES
# --------------------------------------------------

csv_tables = {
    "customers": "customers.csv",
    "stores": "stores.csv",
    "riders": "riders.csv",
    "cost_rider_by_hour": "cost_rider_by_hour.csv",
    "experiment_assignment": "experiment_assignment.csv"
}

for table_name, filename in csv_tables.items():
    file_path = (RAW_DIR / filename).as_posix()

    con.execute(
        f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT * FROM read_csv_auto(
            '{file_path}',
            header = true
        )
        """
    )

    print(f"Loaded table: {table_name}")

# --------------------------------------------------
# 3. LOAD COST PARAMETERS
# --------------------------------------------------

with open(RAW_DIR / "cost_sheet.json", encoding="utf-8") as file:
    cost_data = json.load(file)

parameters = pd.DataFrame([
    {
        "parameter": "gross_margin_on_goods",
        "value": cost_data["gross_margin_on_goods"]
    },
    {
        "parameter": "packaging_cost_per_order",
        "value": cost_data["packaging_cost_per_order"]
    },
    {
        "parameter": "night_store_cost_per_store_per_night_inr",
        "value": cost_data[
            "night_store_cost_per_store_per_night_inr"
        ]
    }
])

con.register("parameters_df", parameters)

con.execute("""
    CREATE OR REPLACE TABLE cost_parameters AS
    SELECT * FROM parameters_df
""")

con.execute("""
    CREATE OR REPLACE TABLE cost_notes AS
    SELECT ? AS notes
""", [cost_data["notes"]])

print("Loaded table: cost_parameters")
print("Loaded table: cost_notes")

# --------------------------------------------------
# 4. VALIDATE TABLE COUNTS
# --------------------------------------------------

table_names = [
    "canonical_orders",
    "delivered_orders",
    "refunds",
    "cancelled_orders",
    "customers",
    "stores",
    "riders",
    "cost_rider_by_hour",
    "experiment_assignment",
    "cost_parameters",
    "cost_notes"
]

print("\n========== DATABASE TABLE VALIDATION ==========")

for table in table_names:
    count = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count:,} rows")

# --------------------------------------------------
# 5. VERIFY IMPORTANT TABLE COUNTS
# --------------------------------------------------

expected = {
    "canonical_orders": 336547,
    "delivered_orders": 316981,
    "refunds": 10005,
    "cancelled_orders": 8661,
    "customers": 42000,
    "stores": 28,
    "riders": 240,
    "cost_rider_by_hour": 24,
    "experiment_assignment": 42000
}

print("\n========== EXPECTED COUNT CHECK ==========")

for table, expected_count in expected.items():
    actual_count = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    result = "PASS" if actual_count == expected_count else "CHECK"

    print(
        f"{table}: expected={expected_count:,}, "
        f"actual={actual_count:,} [{result}]"
    )

con.close()

print("\nDatabase build completed.")
