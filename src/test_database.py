
from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "zippto.duckdb"

con = duckdb.connect(str(DB_PATH), read_only=True)

print("ZIPTTO DATABASE CONNECTION TEST")
print("=" * 45)

# Test 1: Total delivered orders
result = con.execute("""
    SELECT COUNT(*)
    FROM delivered_orders
""").fetchone()[0]

print("Delivered orders:", result)

# Test 2: Orders by city
print("\nDelivered orders by city:")

result = con.execute("""
    SELECT
        city,
        COUNT(*) AS delivered_orders
    FROM delivered_orders
    GROUP BY city
    ORDER BY delivered_orders DESC
""").df()

print(result.to_string(index=False))

# Test 3: Night vs day classification
print("\nNight vs day order counts:")

result = con.execute("""
    SELECT
        CASE
            WHEN EXTRACT(HOUR FROM created_at_ist) >= 0
             AND EXTRACT(HOUR FROM created_at_ist) < 4
            THEN 'Night'
            ELSE 'Day'
        END AS period,
        COUNT(*) AS total_orders
    FROM delivered_orders
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
    GROUP BY period
    ORDER BY period
""").df()

print(result.to_string(index=False))

con.close()

print("\nDatabase connection and SQL tests passed.")
