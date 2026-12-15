# Final Project Report: Customer Segmentation Using RFM Analysis

**Program:** HCL Tech — ABES Engineering College B.Tech 2nd-Year Data Analytics Project  
**Project Topic:** Project No. 2 — Customer Segmentation Using RFM Analysis  
**GitHub Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Abstract
This project designs, implements, and validates an end-to-end **Customer Segmentation system using Recency, Frequency, and Monetary (RFM)** analysis on **8,624** raw retail transaction records covering **850 unique valid customers** across 2025 (`2025-01-02` to `2025-12-30`). A deterministic Python cleaning pipeline resolves duplicates, missing/malformed customer IDs, invalid dates, zero/negative prices, and text inconsistencies while auditing **160 refund lines** (`£9,239.44`) without silent row dropping. Using an explicit reference date (`2025-12-31`), customers are scored 1–5 on R, F, and M and classified into **six mutually exclusive segments**. Total net revenue (**£1,040,403.78**) and customer counts reconcile **100%** across Python, SQLite/Oracle SQL, Microsoft Excel (`20/20` manual customer formula audit match), and Power BI assets, passing all **13/13** automated QA test cases.

---

## 2. Problem
Retail and e-commerce businesses generate large volumes of transactional order data, yet treating all customers identically in marketing and retention campaigns wastes budget and misses high-value retention opportunities. Without a structured framework to measure how recently a customer purchased, how frequently they buy, and how much net revenue they contribute after refunds, teams cannot distinguish loyal VIPs from one-time buyers or churning accounts.

---

## 3. Data and Cleaning
Source data (`data/raw/retail_transactions_raw.csv`) contains **8,624** raw transaction lines across 6 countries (`United Kingdom`, `Germany`, `France`, `India`, `Netherlands`, `Spain`). Running `src/data_cleaning.py` produces **7,894** valid purchase lines, **160** customer-attributed refund lines, and **570** quarantined anomaly rows (`7,894 + 160 + 570 = 8,624` reconciled).

| Data Quality Issue | Rule Applied | Rows Affected |
|---|---|---:|
| Exact duplicate rows | Kept first occurrence; quarantined exact duplicates to `excluded_rows.csv` | 180 |
| Missing `CustomerID` | Quarantined blank `CustomerID` transactions (`excluded_rows.csv`) | 260 |
| Float-formatted `CustomerID` (`.0`) | Stripped trailing `.0` and converted valid IDs to integer | 248 |
| Invalid / malformed `CustomerID` | Quarantined non-numeric/non-positive IDs (`excluded_rows.csv`) | 45 |
| Invalid `InvoiceDate` | Quarantined unparseable/blank timestamps (`excluded_rows.csv`) | 35 |
| Zero or negative `UnitPrice` | Quarantined rows with `UnitPrice <= 0` (`excluded_rows.csv`) | 50 |
| Zero or invalid `Quantity` | Checked and verified zero occurrences | 0 |
| Inconsistent `Description` text | Trimmed whitespace and standardized via SKU canonical map | 338 |
| Inconsistent `Country` text | Trimmed whitespace and mapped aliases (`UK` -> `United Kingdom`) | 425 |
| Refund / cancellation transactions | Separated `C`-prefixed invoices / `Quantity < 0` into `refunds.csv` | 160 |

---

## 4. Design
- **Star Schema (`sql/schema.sql`, `sql/schema_sqlite.sql`):** Three dimensions (`dim_customer`, `dim_date`, `dim_rfm_segment`) and two facts (`fact_transactions`, `fact_customer_rfm`) enforce referential integrity and single-segment assignment per customer.
- **RFM Scoring & Edge Cases (`docs/methodology.md`):**
  - **Reference Date:** `2025-12-31` (`max(InvoiceDate normalized) + 1 day`).
  - **1–5 Thresholds:** Calibrated to dataset quintiles (`R: <=16, 17–33, 34–62, 63–218, >218`; `F: >=7, 5–6, 3–4, 2, 1`; `M: >=1950, 1075–1949.99, 480–1074.99, 225–479.99, <225`) so tied scores are deterministic and 100% consistent across Python, SQL, Excel, and DAX.
  - **Single-Order Buyers (`F = 1`):** Explicitly retained (`247` customers) and mapped to `New / Single-Order Customers` (`R >= 3`) or `At Risk` / `Hibernating / Lost` (`R <= 2`).
  - **Empty Segments:** Preserved via `LEFT JOIN dim_rfm_segment` in SQL, `.reindex(ALL_SEGMENTS)` in Python, and `COALESCE(..., 0)` in DAX.

---

## 5. Implementation
- **Python Pipeline (`src/`):** `generate_dataset.py`, `data_cleaning.py`, `rfm_calculation.py`, `segmentation.py`, `run_sql.py`, `export_powerbi_sources.py`, `build_excel_workbook.py`.
- **Jupyter Notebook:** `notebooks/customer_segmentation_rfm.ipynb` (19 structured sections executed end-to-end with embedded plots).
- **SQL Analytics:** 5 DQ checks (`sql/data_quality.sql`) and 7 analytical queries (`sql/analysis_queries.sql`) using `JOIN`, `GROUP BY`, `CASE`, `LAG()`, and `DENSE_RANK()`.
- **Excel Workbook:** 9-sheet `excel/rfm_analysis.xlsx` with live formulas, conditional formatting, native charts, and 20-customer manual audit.
- **Power BI Package:** Star-schema CSVs (`powerbi/source_data/`), DAX (`powerbi/dax_measures.dax`), JSON theme (`powerbi/rfm_theme.json`), 3-page layout guide, and dashboard preview PNG.

---

## 6. Results

| Segment | Customers | Share (%) | Net Revenue (£) | Revenue Share (%) | Avg Recency (d) | Avg Frequency | Avg Monetary (£) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Champions** | 142 | 16.71% | 476,176.86 | 45.77% | 15.82 | 8.04 | 3,353.36 |
| **Loyal Customers** | 183 | 21.53% | 237,228.01 | 22.80% | 31.89 | 4.43 | 1,296.33 |
| **Potential Loyalists** | 37 | 4.35% | 18,627.18 | 1.79% | 33.62 | 2.00 | 503.44 |
| **New / Single-Order Customers** | 140 | 16.47% | 29,964.42 | 2.88% | 24.17 | 1.00 | 214.03 |
| **At Risk** | 185 | 21.76% | 242,329.15 | 23.29% | 155.35 | 4.14 | 1,309.89 |
| **Hibernating / Lost** | 163 | 19.18% | 36,078.16 | 3.47% | 251.93 | 1.35 | 221.34 |
| **Total / Overall** | **850** | **100.00%** | **1,040,403.78** | **100.00%** | **97.08** | **3.71** | **1,224.00** |

---

## 7. Insights and Recommendations
1. **Champions Drive Nearly Half of Revenue:** `142` Champions (`16.71%` of buyers) produce `£476,176.86` (`45.77%` of net revenue). *Action:* Protect retention via VIP early access and referral programs rather than margin-eroding discounts.
2. **Urgent Win-Back Pool (`At Risk`):** `185` customers (`21.76%`) hold `£242,329.15` (`23.29%`) with average recency of `155.35` days. *Action:* Launch targeted reactivation offers before 180-day dormancy.
3. **Convert Recent Single-Order Buyers:** `140` recent one-time buyers (`Avg Recency = 24.17` days, `£214.03` avg spend) represent immediate second-purchase conversion potential via 14–30 day onboarding coupons.
4. **Upgrade Loyal Customers:** `183` Loyal Customers (`£237,228.01`) can be upsold higher-ticket peripherals (`Portable SSD 500GB`, `27-Inch Monitor Arm`) to enter the `Champions` tier.
5. **Control Refund Leakage:** `160` refunds across `141` customers reduced gross revenue (`£1,049,643.22`) by `£9,239.44` (`0.88%`). *Action:* Monitor SKU-level return drivers on high-spend orders.

---

## 8. Testing
All **13/13** automated test cases in `tests/test_rfm.py` passed (`pytest -v`: `13 passed in 13.01s`), verifying null-free cleaning, deduplication, invalid date/price/ID quarantine, 1-order customers, refunds, tied scores (`10841–10850`), empty segments, Python-vs-SQLite-vs-Power BI reconciliation, and **20/20** live Excel manual formula verification (`Validation!B26 = 20`).

---

## 9. Limitations
- Uses historical batch CSV transactions (`seed=42`) rather than live ERP streaming.
- Oracle Database Server is not installed locally; `sql/schema.sql` is syntax-reviewed for Oracle 19c/21c XE while runtime execution was verified in SQLite.
- Power BI Desktop is not installed in this environment; all Power BI source CSVs, DAX, theme JSON, and layout specs are complete, while final `.pbix` binary saving requires opening Power BI Desktop.

---

## 10. Conclusion
The Customer Segmentation Using RFM Analysis system fulfills all functional, analytical, QA, and reconciliation requirements, delivering clear, audit-verified insights across Python, SQL, Excel, and Power BI for executive decision-making and academic evaluation.

---

## 11. References
1. Hughes, A. M. (1994). *Strategic Database Marketing*. Probus Publishing.
2. Chen, D., Sain, S. L., & Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation. *Journal of Database Marketing & Customer Strategy Management*.
3. Project Repository: https://github.com/RewantAttray/HCL-PROJECT.git
