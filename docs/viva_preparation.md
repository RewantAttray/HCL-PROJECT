# P18: Code Walkthrough, Demo Script & Viva Preparation Guide

**Project:** Customer Segmentation Using RFM Analysis  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Plain-English Code Walkthrough

### A. Data Cleaning (`src/data_cleaning.py`)
1. Reads `data/raw/retail_transactions_raw.csv` with `dtype=str` so malformed `CustomerID`s (`"INVALID_ID"`, `"-999"`) and `".0"` floats (`"10045.0"`) are detected before type casting.
2. Quarantines exact duplicates (`180` rows), blank `CustomerID`s (`260` rows), malformed `CustomerID`s (`45` rows), invalid dates (`35` rows), and zero/negative `UnitPrice` rows (`50` rows) into `data/processed/excluded_rows.csv` with an `exclusion_reason` column—zero silent drops!
3. Standardizes `Country` (`"UK"` -> `"United Kingdom"`) and `Description`, computes `LineTotal = Quantity * UnitPrice`, and separates refunds (`InvoiceNo` starting with `"C"` or `Quantity < 0` -> `160` rows) into `data/processed/refunds.csv`.
4. Verifies `len(clean_df) + len(refunds_df) + len(excluded_df) == 8,624` and exports `data/outputs/data_quality_log.csv`.

### B. RFM Scoring & Segmentation (`src/rfm_calculation.py` & `src/segmentation.py`)
1. Sets `ReferenceDate = max(valid InvoiceDate normalized) + 1 day` (`2025-12-31`).
2. Aggregates per customer: `Recency` (calendar days), `Frequency` (distinct valid purchase `InvoiceNo`s), `GrossMonetary`, `RefundAmount`, and `Monetary = MAX(0, GrossMonetary - RefundAmount)`.
3. Scores `R_Score`, `F_Score`, `M_Score` (`1–5`) via explicit quintile-aligned thresholds (`score_recency`, `score_frequency`, `score_monetary`) so tied customers receive identical scores and single-order buyers deterministically get `F_Score = 1`.
4. Maps every customer to **1 of 6 segments** via `assign_segment()`, and calls `.reindex(ALL_SEGMENTS).fillna(0.0)` in `summarize_segments()` so empty segments never vanish.

### C. SQL & Cross-Tool Reconciliation (`src/run_sql.py` & `tests/test_rfm.py`)
1. Builds `data/outputs/rfm_analytics.db` from `sql/schema_sqlite.sql`, loads all 5 star-schema tables, computes RFM & segments inside SQL, and exports `sql_dq*.csv` and `sql_q1..q7.csv`.
2. `tests/test_rfm.py` asserts `13` test cases comparing Python CSVs, SQLite tables, Power BI CSVs, and Excel cached formula results (`850` customers, `£1,040,403.78` net revenue, `20/20` Excel manual audit match).

---

## 2. 12 Viva Questions & Model Answers

1. **Q: What is RFM analysis and why is it used?**  
   **A:** RFM stands for **Recency** (days since last purchase), **Frequency** (number of purchase orders), and **Monetary** (net revenue spent). It segments customers based on proven purchasing behavior so marketing teams can retain VIPs, convert new buyers, and reactivate at-risk accounts instead of sending generic campaigns.

2. **Q: Why did you set the Reference Date to `2025-12-31`?**  
   **A:** The latest valid purchase date in our dataset is `2025-12-30`. Setting `ReferenceDate = max(InvoiceDate normalized) + 1 day` (`2025-12-31`) guarantees every customer has `Recency >= 1` day and makes results 100% reproducible regardless of when the code runs.

3. **Q: How did you handle customers with only one order (`Frequency = 1`)?**  
   **A:** All `247` single-order buyers (`29.06%`) were retained—never filtered out—and assigned `F_Score = 1`. Recent single-order buyers (`R >= 3`) map to **`New / Single-Order Customers`** (`140` customers), while older single-order buyers (`R <= 2`) map to **`Hibernating / Lost`** (or `At Risk` if high spend).

4. **Q: How did you handle refund transactions?**  
   **A:** Refund rows (`160` rows prefixed with `C` or `Quantity < 0`, totaling `£9,239.44`) were separated into `refunds.csv` rather than deleted. They do **not** inflate purchase Frequency or reset Recency, and their value is deducted from `GrossMonetary` (`£1,049,643.22`) to obtain `Net Monetary` (`£1,040,403.78`), floored at `0`.

5. **Q: How did you handle tied RFM scores?**  
   **A:** Instead of unstable row-order splitting (`rank(method='first')`), we used explicit quintile-aligned threshold rules. Thus, our tied cohort (`CustomerID` `10841–10850`, all with `R=63, F=2, M=£112.00`) receives identical `R=2, F=2, M=1`, `RFM_Code = 221`, and `Hibernating / Lost` across Python, SQL, and Excel.

6. **Q: How does your system handle empty segments?**  
   **A:** In Python, `summarize_segments()` reindexes against `ALL_SEGMENTS`. In SQL, `Q1` performs a `LEFT JOIN` starting from `dim_rfm_segment`. In Power BI DAX, measures wrap aggregations in `COALESCE(..., 0)` with *"Show items with no data"* enabled. Test `TC09` confirms empty segments display `0` customers and `£0.00` revenue.

7. **Q: How do you prove no raw rows were silently dropped?**  
   **A:** `src/data_cleaning.py` quarantines every excluded row (`570` rows) into `excluded_rows.csv` with its `exclusion_reason` and logs exact counts in `data_quality_log.csv`. Test `TC05` verifies `8,624 raw = 7,894 clean + 160 refunds + 570 excluded`.

8. **Q: How did you manually verify 20 sample customers?**  
   **A:** The `Validation` sheet in `excel/rfm_analysis.xlsx` selects 20 customers across all 6 segments (including refund-adjusted, single-order, and tied customers), recalculates Recency, Gross/Refund/Net Monetary via `SUMIF`, assigns R/F/M scores and segments via `IF`/`AND`/`OR` formulas, looks up the Python result via `INDEX/MATCH`, and confirms `20 / 20 MATCH`.

9. **Q: Which segment contributes the most revenue, and which is the biggest risk?**  
   **A:** **`Champions`** (`142` customers / `16.71%`) generate **`£476,176.86` (`45.77%`)** of net revenue. **`At Risk`** is the largest segment by headcount (`185` customers / `21.76%`), representing **`£242,329.15` (`23.29%`)** in potential churn that needs immediate win-back outreach.

10. **Q: What is the difference between your Oracle SQL script and SQLite execution?**  
    **A:** `sql/schema.sql` uses Oracle types (`NUMBER`, `VARCHAR2`, `DATE`, `TIMESTAMP`, named constraints, `FETCH FIRST` in queries), while `sql/schema_sqlite.sql` uses SQLite equivalents (`INTEGER`, `TEXT`, `REAL`, `PRAGMA foreign_keys = ON`, `JULIANDAY`). Because Oracle Server is not installed locally, SQLite executed live while Oracle DDL was syntax-reviewed.

11. **Q: Why did you normalize `InvoiceDate` to midnight when calculating Recency?**  
    **A:** Without midnight normalization, Python's `Timedelta` subtracted `18:00:00` timestamps whereas SQL `DATE()` and Excel dates operate at calendar-day granularity, causing a `0.12`-day average mismatch (`96.96` vs `97.08`). Normalizing to date aligned Python, SQL, and Excel to exactly **`97.08` days**.

12. **Q: What happens if a `TEXT` vs `NUMBER` mismatch occurs in Excel `RFM_Code`?**  
    **A:** Concatenating `=H5&I5&J5` produces text `"445"`, whereas CSV import parses `445` as numeric. Wrapping the comparison in `TEXT(K5,"000")=TEXT(N5,"000")` resolved this so all 20 rows evaluate to `MATCH`.

---

## 3. 5-Minute Live Evaluation Demo Flow
1. **Minute 1:** Show `README.md` & GitHub commits (`git log --oneline`) illustrating P1–P20 discipline.
2. **Minute 2:** Run `pytest -v tests/test_rfm.py` live to demonstrate `13 passed` across all edge cases and cross-tool reconciliation.
3. **Minute 3:** Open `excel/rfm_analysis.xlsx` -> show `KPI Summary`, `Segment Summary` charts, and `Validation` (`20/20 MATCH`).
4. **Minute 4:** Show `notebooks/customer_segmentation_rfm.ipynb` & `reports/figures/` charts highlighting `Champions` (`45.77%` rev) vs. `At Risk` (`23.29%` rev).
5. **Minute 5:** Show `sql/schema.sql`, `sql/analysis_queries.sql`, and `powerbi/documentation/powerbi_dashboard_preview.png`.
