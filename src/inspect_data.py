
from pathlib import Path
import pandas as pd
import json

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

report = []

report.append("ZIPTTO NIGHT OWL - DATA INSPECTION REPORT")
report.append("=" * 55)

# Inspect all CSV files
csv_files = sorted(RAW_DIR.glob("*.csv"))

for file in csv_files:
    report.append(f"\nFILE: {file.name}")
    report.append("-" * 55)

    try:
        df = pd.read_csv(file)

        report.append(f"Rows: {len(df):,}")
        report.append(f"Columns: {len(df.columns)}")
        report.append(f"Exact duplicate rows: {df.duplicated().sum():,}")

        if "order_id" in df.columns:
            report.append(
                f"Duplicate order IDs: {df['order_id'].duplicated().sum():,}"
            )

        report.append("\nCOLUMN DETAILS:")

        for column in df.columns:
            missing = df[column].isna().sum()
            report.append(
                f"{column} | Type: {df[column].dtype} | "
                f"Missing: {missing:,}"
            )

    except Exception as error:
        report.append(f"ERROR: {error}")

# Inspect JSON
json_file = RAW_DIR / "cost_sheet.json"

report.append(f"\nFILE: {json_file.name}")
report.append("-" * 55)

try:
    with open(json_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    report.append(json.dumps(data, indent=4))

except Exception as error:
    report.append(f"ERROR: {error}")

# Inspect Markdown files
for filename in ["questions.md", "README.md"]:
    file_path = RAW_DIR / filename

    report.append(f"\nFILE: {filename}")
    report.append("-" * 55)

    try:
        content = file_path.read_text(encoding="utf-8")
        report.append(content)

    except Exception as error:
        report.append(f"ERROR: {error}")

# Save report
output_file = REPORT_DIR / "data_inspection.txt"
output_file.write_text("\n".join(report), encoding="utf-8")

print("\n".join(report))
print("\nInspection report saved to:", output_file)
