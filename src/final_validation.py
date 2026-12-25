import duckdb
import pandas as pd

con = duckdb.connect("database/zippto.duckdb", read_only=True)

checks = {
    "Raw order rows": """
        SELECT COUNT(*) FROM read_csv_auto('data/raw/orders.csv')
    """,
    "Canonical rows": """
        SELECT COUNT(*) FROM canonical_orders
    """,
    "Delivered rows": """
        SELECT COUNT(*) FROM delivered_orders
    """,
    "Refund rows": """
        SELECT COUNT(*) FROM refunds
    """,
    "Cancelled rows": """
        SELECT COUNT(*) FROM cancelled_orders
    """,
    "Duplicate canonical order IDs": """
        SELECT COUNT(*) FROM (
            SELECT order_id
            FROM canonical_orders
            GROUP BY order_id
            HAVING COUNT(*) > 1
        )
    """,
    "Delivered orders since launch": """
        SELECT COUNT(*) FROM delivered_orders
        WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
    """,
    "Night delivered orders since launch": """
        SELECT COUNT(*) FROM delivered_orders
        WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
          AND EXTRACT(HOUR FROM created_at_ist) < 4
    """,
    "Experiment assignments": """
        SELECT COUNT(*) FROM experiment_assignment
    """,
    "Unique assigned customers": """
        SELECT COUNT(DISTINCT customer_id)
        FROM experiment_assignment
    """
}

print("\n========== FINAL DATA VALIDATION ==========\n")

for name, query in checks.items():
    result = con.execute(query).fetchone()[0]
    print(f"{name}: {result:,}")

print("\n========== EXPERIMENT VALIDATION ==========\n")

print(
    con.execute("""
        SELECT
            experiment_group,
            COUNT(*) AS assigned_users,
            SUM(night_orders) AS night_orders
        FROM (
            SELECT
                e.customer_id,
                e.experiment_group,
                COALESCE(n.night_orders, 0) AS night_orders
            FROM experiment_assignment e
            LEFT JOIN (
                SELECT customer_id, COUNT(*) AS night_orders
                FROM delivered_orders
                WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
                  AND EXTRACT(HOUR FROM created_at_ist) < 4
                GROUP BY customer_id
            ) n USING (customer_id)
        ) x
        GROUP BY experiment_group
        ORDER BY experiment_group
    """).df().to_string(index=False)
)

con.close()

print("\nValidation completed.")