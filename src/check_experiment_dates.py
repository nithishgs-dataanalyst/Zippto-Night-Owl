import duckdb

con = duckdb.connect("database/zippto.duckdb", read_only=True)

query = """
SELECT
    MIN(assigned_at) AS first_assignment,
    MAX(assigned_at) AS last_assignment,
    COUNT(*) AS total_assignments,
    COUNT(*) FILTER (
        WHERE CAST(assigned_at AS TIMESTAMP) < TIMESTAMP '2026-09-28 00:00:00'
    ) AS assignments_before_launch
FROM experiment_assignment;
"""

print(con.execute(query).df().to_string(index=False))

con.close()