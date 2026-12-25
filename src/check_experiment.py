import duckdb

con = duckdb.connect("database/zippto.duckdb", read_only=True)

query = """
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    COUNT(DISTINCT customer_id) AS unique_customers
FROM experiment_assignment
GROUP BY experiment_group
ORDER BY experiment_group;
"""

print(con.execute(query).df().to_string(index=False))

con.close()