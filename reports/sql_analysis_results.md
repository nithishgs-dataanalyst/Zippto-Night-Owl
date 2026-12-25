\# Zippto Night Owl — SQL Analysis Results



\## Project

Are Late-Night Orders Making or Losing Money?



Competition: India AI Open Challenge — Round 2

Analysis period: 28 September 2026 to 22 November 2026 (56 calendar nights)

Night window: 00:00–04:00 IST



\---



\## Q1. Cleaned delivered orders



\*\*Result: 316,981 orders\*\*



Count of delivered orders after removing test orders and duplicate order IDs.



\## Q2. Net GMV by city since launch



\*\*Overall net GMV: ₹95,121,024.41\*\*



Net GMV = Delivered GMV − Refund GMV.



| City | Net GMV (₹) | Rank |

|---|---:|---:|

| Bengaluru | 32,123,771.74 | 1 |

| Mumbai | 29,164,027.49 | 2 |

| Gurugram | 17,017,372.66 | 3 |

| Hyderabad | 16,815,852.52 | 4 |



Refunds are attributed to the original delivered order's city and order date.



\## Q3. Night order share



\*\*Result: 16.89%\*\*



\- Total delivered orders since launch: 173,726

\- Night orders: 29,343

\- Day orders: 144,383



Night order share = Night orders / Total delivered orders × 100.



Approximately 17% of delivered orders occurred during the night window.



\## Q4. Night versus day AOV



| Period | Orders | AOV (₹) |

|---|---:|---:|

| Night | 29,343 | 475.08 |

| Day | 144,383 | 575.30 |



Night AOV is ₹100.22 lower, approximately 17.42% below day AOV.



AOV = Delivered GMV / Delivered orders.



\## Q5. On-time delivery rate



| Period | On-time orders | Total orders | On-time rate |

|---|---:|---:|---:|

| Night | 23,566 | 29,343 | 80.31% |

| Day | 96,136 | 144,383 | 66.58% |



An order is considered on time when delivered\_minutes is less than or equal to promised\_minutes.



Night delivery performance is 13.73 percentage points higher.



\## Q6. Contribution margin per order



| Metric | Night | Day |

|---|---:|---:|

| Orders | 29,343 | 144,383 |

| Net revenue (₹) | 3,336,581.57 | 20,067,264.76 |

| Rider cost (₹) | 1,701,894.00 | 5,026,270.00 |

| Packaging cost (₹) | 205,401.00 | 1,010,681.00 |

| Night store cost (₹) | 2,060,800.00 | 0 |

| Total contribution margin (₹) | -631,513.43 | 14,030,313.76 |

| Contribution per order (₹) | -21.52 | 97.17 |



Formula:



Net revenue = 22% × (GMV − discount) + delivery fee.



Contribution margin = Net revenue − Rider cost − Packaging cost − Applicable night store cost.



Night store cost calculation:

16 night-enabled stores × 56 nights × ₹2,300 = ₹2,060,800.



The 56-night reporting period runs from 28 September to 22 November 2026. Zero-order store-nights are included in fixed store costs.



Refunds are excluded from this contribution margin calculation because the supplied cost formula does not explicitly specify refund treatment. Refund sensitivity should be evaluated separately.



\## Q7. City with the lowest night contribution margin per order



| City | Night orders | Contribution per order (₹) |

|---|---:|---:|

| Hyderabad | 5,061 | -52.14 |

| Gurugram | 5,239 | -50.65 |

| Mumbai | 8,973 | -9.41 |

| Bengaluru | 10,070 | -1.77 |



\*\*Worst-performing city: Hyderabad (-₹52.14 per night order).\*\*



Each city has four night-enabled stores. Fixed store cost is allocated across 224 store-nights per city.



\## Q8. Night repeat customer rate



\*\*Result: 85.72%\*\*



\- Night customers: 8,968

\- Repeat night customers: 7,687



Repeat rate = Customers with at least two night orders / Customers with at least one night order × 100.



This measures repeat behaviour within the reporting period, not long-term retention.



\## Q9. Refund rate — Night versus day



| Period | Delivered GMV (₹) | Refunded GMV (₹) | Refund rate |

|---|---:|---:|---:|

| Night | 13,940,154.26 | 378,998.28 | 2.72% |

| Day | 83,063,651.18 | 1,503,782.75 | 1.81% |



Refund rate = Absolute refunded GMV / Delivered GMV × 100.



Refunds are attributed to the original order's time period.



Night refund rate is 0.91 percentage points higher.



\## Q10. Duplicate order rows removed



\- Raw order rows: 340,249

\- Duplicate order-ID rows removed: 3,702

\- Canonical rows remaining: 336,547

\- Exact duplicate raw rows: 1,133



The 1,133 exact duplicate rows are included within the 3,702 duplicate order-ID rows removed. They must not be added together.



\## Q11. Raw rows with UTC timestamps



\- Total raw rows: 340,249

\- UTC-stamped rows: 102,224

\- Rows without UTC suffix: 238,025



Approximately 30.05% of raw rows had timestamps ending in Z, indicating UTC.



UTC timestamps were converted to IST during cleaning. Timestamps without the UTC suffix were interpreted as IST according to the source-system rules.



\## Q12. Free-delivery experiment



| Metric | Control | Free delivery |

|---|---:|---:|

| Assigned users | 20,902 | 21,098 |

| Night orders | 13,589 | 15,754 |

| Night orders per assigned user | 0.6501 | 0.7467 |



\*\*Free-delivery lift: +14.85%.\*\*



Lift = (Free-delivery average − Control average) / Control average × 100.



All assigned users are included, including users with zero night orders. This is an intention-to-treat comparison.



The result is an observed experiment lift. A causal interpretation depends on valid random assignment and correct experiment execution.



\---



\## Overall findings



1\. Night orders account for 16.89% of delivered orders.

2\. Night AOV is lower than day AOV.

3\. Night on-time delivery performance is higher than daytime performance.

4\. Night contribution margin is negative at -₹21.52 per order under the supplied cost assumptions.

5\. Hyderabad has the lowest night contribution margin per order.

6\. Night repeat customer rate is high at 85.72%.

7\. Night refund rate is higher than daytime refund rate.

8\. The free-delivery experiment group recorded 14.85% higher night orders per assigned user.

\## Methodology notes



\- Night is defined as 00:00–04:00 IST.

\- Launch date is 28 September 2026, inclusive.

\- Test orders and duplicate order IDs are excluded from cleaned analysis.

\- Refunds are kept separate and linked to original orders.

\- Raw source files remain unchanged.

\- Contribution margin follows the supplied cost sheet; refund treatment is separately disclosed.

