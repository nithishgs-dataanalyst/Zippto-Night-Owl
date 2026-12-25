import duckdb

con = duckdb.connect(
    "database/zippto.duckdb",
    read_only=True
)

result = con.execute("""
    SELECT
        MIN(CAST(created_at_ist AS DATE)) AS first_date,

        MAX(CAST(created_at_ist AS DATE)) AS last_date,

        COUNT(DISTINCT CAST(created_at_ist AS DATE))
            AS active_dates,

        MAX(
            CASE
                WHEN EXTRACT(HOUR FROM created_at_ist) < 4
                THEN CAST(created_at_ist AS DATE)
            END
        ) AS last_night_order_date

    FROM delivered_orders

    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
""").df()

print(result.to_string(index=False))

con.close()