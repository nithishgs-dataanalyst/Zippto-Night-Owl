import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

utc_count = (
    df["created_at"]
    .astype(str)
    .str.strip()
    .str.endswith("Z")
    .sum()
)

print("Total raw rows:", len(df))
print("Rows with UTC timestamps:", utc_count)
print("Rows without UTC timestamps:", len(df) - utc_count)