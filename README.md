# Zippto Night Owl - Executive Analytics

## Are Late-Night Orders Making or Losing Money?

**Competition:** India AI Open Challenge - Round 2  
**Track:** Data Analyst (Gen AI) - Build  
**Night Window:** 00:00-04:00 IST  
**Analysis Period:** 28 September 2026 - 22 November 2026 (56 calendar nights)

---

## 1. Project Overview

Zippto Night Owl is an end-to-end data analytics project developed to evaluate the operational performance and financial sustainability of late-night food delivery operations.

The project analyzes customer demand, average order value, delivery performance, contribution margin, city-level profitability, repeat customer behaviour, refunds, and a free-delivery experiment.

The primary objective is to determine whether late-night orders generate positive contributions and identify opportunities to improve business performance.

## 2. Technology Stack

- **Python** - Data processing and analysis
- **Pandas** - Data cleaning and transformation
- **DuckDB** - Analytical database and SQL queries
- **PyArrow** - Parquet data processing
- **SQL** - Business analysis and metric calculations
- **Streamlit** - Interactive dashboard
- **Plotly** - Data visualization

## 3. Project Structure

```text
Zippto_Night_Owl/
|
|-- dashboard/
|   |-- app.py
|
|-- data/
|   |-- raw/
|   |   |-- orders.csv
|   |   |-- customers.csv
|   |   |-- stores.csv
|   |   |-- riders.csv
|   |   |-- experiment_assignment.csv
|   |   |-- cost_rider_by_hour.csv
|   |   |-- cost_sheet.json
|   |   |-- questions.md
|   |   |-- README.md
|   |
|   |-- processed/
|       |-- canonical_orders.parquet
|       |-- delivered_orders.parquet
|       |-- refunds.parquet
|       |-- cancelled_orders.parquet
|       |-- cleaning_audit.json
|
|-- database/
|   |-- zippto.duckdb
|
|-- reports/
|   |-- data_inspection.txt
|   |-- q01_result.txt
|   |-- sql_analysis_results.md
|
|-- sql/
|   |-- analysis/
|       |-- q01_cleaned_delivered_orders.sql
|       |-- q02_net_gmv_by_city.sql
|       |-- q02_validation.sql
|       |-- q03_night_order_share.sql
|       |-- q04_night_day_aov.sql
|       |-- q05_on_time_delivery.sql
|       |-- q06_contribution_margin.sql
|       |-- q07_city_night_margin.sql
|       |-- q08_night_repeat_rate.sql
|       |-- q09_refund_rate.sql
|       |-- q10_duplicates_removed.sql
|       |-- q12_experiment_lift.sql
|
|-- src/
|   |-- build_database.py
|   |-- check_city_mapping.py
|   |-- check_duplicates.py
|   |-- check_experiment.py
|   |-- check_experiment_dates.py
|   |-- check_reporting_dates.py
|   |-- check_utc_rows.py
|   |-- clean_data.py
|   |-- duplicate_diagnostics.py
|   |-- final_validation.py
|   |-- inspect_data.py
|   |-- inspect_refunds.py
|   |-- profile_orders.py
|   |-- test_database.py
|   |-- validate_clean_data.py
|
|-- README.md
|-- requirements.txt
```

## 4. Data Processing and Cleaning

The original source files are preserved unchanged. Data cleaning and transformation are performed using Python.

The cleaning process includes:

- Standardizing timestamps to Indian Standard Time (IST).
- Normalizing city names.
- Removing duplicate order IDs.
- Excluding test orders from business analysis.
- Separating refund records and linking them to original orders.
- Creating cleaned datasets in Parquet format.
- Validating cleaned data and database consistency.

### Cleaning Results

| Metric | Rows |
|---|---:|
| Raw order rows | 340,249 |
| Canonical order rows | 336,547 |
| Delivered orders | 316,981 |
| Refund rows | 10,005 |
| Cancelled orders | 8,661 |
| Duplicate order ID rows removed | 3,702 |

The 3,702 duplicate order ID rows represent records removed beyond the first occurrence of each order ID.

## 5. Key Analysis Results

The analysis covers the period from 28 September 2026 through 22 November 2026.

| Metric | Result |
|---|---:|
| Delivered orders since launch | 173,726 |
| Night delivered orders | 29,343 |
| Day delivered orders | 144,383 |
| Night order share | 16.89% |
| Night AOV | INR 475.08 |
| Day AOV | INR 575.30 |
| Night on-time delivery rate | 80.31% |
| Day on-time delivery rate | 66.58% |
| Night contribution per order | -INR 21.52 |
| Day contribution per order | INR 97.17 |
| Night repeat customer rate | 85.72% |
| Night refund rate | 2.72% |
| Day refund rate | 1.81% |
| Free-delivery experiment lift | +14.85% |

## 6. City-Level Night Profitability

The analysis evaluates night contribution margin across four cities.

| City | Night Orders | Contribution per Order |
|---|---:|---:|
| Bengaluru | 10,070 | -INR 1.77 |
| Mumbai | 8,973 | -INR 9.41 |
| Gurugram | 5,239 | -INR 50.65 |
| Hyderabad | 5,061 | -INR 52.14 |

Hyderabad has the lowest night contribution per order, followed by Gurugram.

Bengaluru performs closest to break-even among the four cities.

## 7. Main Business Findings

1. Night orders contribute 16.89% of delivered orders since launch.
2. Night AOV is lower than daytime AOV by INR 100.22.
3. Night on-time delivery performance is higher than daytime performance.
4. Night operations generate a negative contribution of INR 21.52 per order under the supplied cost assumptions.
5. Hyderabad records the lowest night contribution per order at -INR 52.14.
6. The night repeat customer rate is 85.72% within the reporting period.
7. Night refund rate is higher than the daytime refund rate.
8. The free-delivery experiment group recorded a 14.85% higher night-order rate per assigned user than the control group.

## 8. Contribution Margin Methodology

### Net Revenue

Net Revenue = 22% x (GMV - Discount) + Delivery Fee

### Contribution Margin

Contribution Margin = Net Revenue - Rider Cost - Packaging Cost - Applicable Night Store Cost

### Cost Assumptions

- Gross margin: 22%.
- Packaging cost: INR 7 per order.
- Night store cost: INR 2,300 per enabled store per night.
- Enabled stores: 16 across four cities.
- Enabled stores per city: 4.
- Reporting period: 56 calendar nights.

Fixed night store costs include zero-order store-nights.

Refunds are excluded from the contribution margin formula because the supplied cost formula does not specify their treatment. Refund impact is analyzed separately.

## 9. Experiment Methodology

The free-delivery experiment compares night delivered orders per assigned user between the control and free-delivery groups.

- Control group: 20,902 assigned users.
- Free-delivery group: 21,098 assigned users.
- Total assigned users: 42,000.

All assigned users are included in the calculation, including users with zero night orders.

The observed night-order rate lift is +14.85%.

This represents an intention-to-treat comparison. Causal interpretation depends on valid random assignment and correct experiment execution.

## 10. How to Run the Project

### Step 1: Clone the Repository

```powershell
git clone https://github.com/nithishgs-dataanalyst/Zippto-Night-Owl.git
cd Zippto_Night_Owl
```

### Step 2: Create a Virtual Environment

```powershell
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Run the Dashboard

From the project root:

```powershell
python -m streamlit run dashboard/app.py
```

Open the following URL in your browser:

```text
http://localhost:8501
```

### Step 6: Run Final Validation

```powershell
python src/final_validation.py
```

## 11. Dashboard Features

The Streamlit dashboard provides interactive analysis through the following sections:

- **Executive Overview:** Key business metrics and overall performance.
- **Night vs Day:** Comparison of order demand, AOV, and delivery performance.
- **Profitability:** Contribution margin analysis and city-level profitability.
- **Customer & Experiment:** Repeat customer behaviour and free-delivery experiment results.
- **Data Quality:** Cleaning and validation results.
- **Methodology:** Metric definitions, cost assumptions, and analytical limitations.

The dashboard includes city and date filters to support interactive exploration.

## 12. Important Notes and Limitations

- Original raw source files are preserved unchanged.
- Cleaned datasets are stored in Parquet format.
- DuckDB is used for analytical queries.
- Contribution margin follows the supplied cost assumptions.
- Fixed night store costs include zero-order store-nights.
- Refund impact is reported separately from contribution margin.
- Repeat customer rate represents behaviour within the reporting period, not long-term retention.
- Experiment results should be interpreted using the stated assignment assumptions.
- Results depend on the accuracy and completeness of the supplied source data.

## 13. Project Conclusion

The analysis indicates that late-night food delivery has meaningful customer engagement and better on-time delivery performance compared with daytime operations.

However, night operations generate a negative contribution margin under the supplied cost structure, while daytime operations remain profitable.

The findings suggest that improving order economics, optimizing night operating costs, reviewing city-level performance, and evaluating promotional effectiveness are important before expanding late-night operations.

The recommended approach is to optimize existing night operations and evaluate city-level opportunities before making further expansion decisions.

---

**ZIPTO - NIGHT OWL INTELLIGENCE**

Built with Python | Pandas | DuckDB | SQL | Streamlit | Plotly

**India AI Open Challenge - Round 2**