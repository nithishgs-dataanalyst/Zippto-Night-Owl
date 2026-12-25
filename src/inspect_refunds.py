import duckdb

con = duckdb.connect(
    "database/zippto.duckdb",
    read_only=True
)

print("REFUNDS TABLE COLUMNS")
print("=" * 40)

columns = con.execute("""
    SELECT column_name, data_type
    FROM information_schema.columns
    WHERE table_name = 'refunds'
    ORDER BY ordinal_position
""").df()

print(columns.to_string(index=False))

print("\nSAMPLE REFUND RECORDS")

sample = con.execute("""
    SELECT *
    FROM refunds
    LIMIT 5
""").df()

print(sample.to_string(index=False))

con.close()