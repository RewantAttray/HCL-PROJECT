# Software Requirements Specification (SRS)
## Project No. 2: Customer Segmentation Using RFM Analysis

**Version:** 1.0  
**Program:** HCL Tech B.Tech 2nd-Year Data Analytics Internship / Project  
**Institution:** ABES Engineering College, Ghaziabad  
**GitHub Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Introduction
This Software Requirements Specification (SRS) defines the functional, non-functional, data, database, dashboard, and validation requirements for the **Customer Segmentation Using RFM Analysis** system. It aligns the business problem, data cleaning rules, RFM scoring engine, Oracle/SQLite relational star schema, Microsoft Excel verification workbook, and Microsoft Power BI analytical reporting into a single auditable specification.

## 2. Purpose
The purpose of this system is to transform raw retail transaction records into reliable customer-level **Recency (R)**, **Frequency (F)**, and **Monetary (M)** metrics, classify every valid customer into actionable business segments, and reconcile all counts and revenue figures across Python, SQL, Excel, and Power BI for executive decision-making and academic evaluation.

## 3. Scope
### In-Scope
- Ingestion, inspection, and reproducible cleaning of raw retail/e-commerce transaction CSV data.
- Explicit logging of data-quality issues (missing `CustomerID`, duplicates, invalid dates, invalid/negative prices, and refund/cancellation invoices).
- RFM metric calculation relative to a fixed, documented analysis reference date.
- Tie-safe 1–5 RFM quintile scoring and deterministic mapping to six named customer segments (with explicit handling of single-order customers and empty segments).
- Relational star-schema design for Oracle SQL (with SQLite execution parity) and analytical queries.
- Multi-sheet Excel analysis workbook featuring 20-customer manual formula verification.
- Power BI star-schema model, DAX measures, and 3-page dashboard specification/artifacts.
- Automated `pytest` verification suite, Jupyter Notebook, presentation deck, PDF reports, and GitHub version control.

### Out-of-Scope
- Real-time streaming ingestion or production CRM/ERP write-back.
- Machine-learning predictive CLV/churn modeling beyond RFM segmentation.
- Automated outbound marketing execution (email/SMS dispatch).

## 4. Problem Statement
Retail and e-commerce businesses generate large volumes of transactional order data, yet treating all customers identically in marketing and retention campaigns wastes budget and misses high-value retention opportunities. Without a structured framework to measure how recently a customer purchased, how frequently they buy, and how much net revenue they contribute after refunds, teams cannot distinguish loyal VIPs from one-time buyers or churning accounts. This project builds an end-to-end, validated Customer Segmentation system using the **Recency, Frequency, and Monetary (RFM)** model across Python, SQL, Microsoft Excel, and Microsoft Power BI so business stakeholders can target each customer segment with data-driven retention and growth strategies.

## 5. Stakeholders & Target Users
| Stakeholder / User | Role | Primary Interest |
|---|---|---|
| **Marketing & Retention Manager** | Business User | Identify VIPs, one-time buyers, and churning accounts to design targeted campaigns |
| **Business / Data Analyst** | Technical Operator | Maintain cleaning pipeline, validate RFM scores, reconcile SQL/Python/BI numbers |
| **Academic & HCL Project Evaluators** | Reviewer / Assessor | Verify completeness, code clarity, 20-customer manual audit, edge-case tests, and documentation |
| **Student Developer (2nd-Year B.Tech)** | Author / Maintainer | Build, test, document, version-control, and present the end-to-end project |

### Assumptions & Constraints
- **Assumptions:** Every valid purchase belongs to an identifiable `CustomerID` and `InvoiceNo`; transaction currency is consistent across the dataset; reference date is fixed as `max(valid Purchase InvoiceDate) + 1 day`.
- **Constraints:** Understandable at a 2nd-year B.Tech level; no silent row dropping; local execution uses reproducible CSVs and SQLite alongside Oracle SQL DDL/queries where a live Oracle server is unavailable; every prompt stage (P1–P20) must be committed and pushed separately to GitHub.

## 6. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| **FR1** | Ingest raw transaction CSV(s) from `data/raw/` and perform automated schema and data-quality profiling. | High |
| **FR2** | Clean raw data reproducibly via `src/data_cleaning.py`: log missing `CustomerID`, exact duplicate rows, invalid dates, zero/negative unit prices, and separate cancellation/refund transactions (`InvoiceNo` starting with `C` or `Quantity < 0`) into `data/processed/refunds.csv` without silent deletion. | High |
| **FR3** | Save a row-counted audit log (`data/outputs/data_quality_log.csv`) with columns `issue`, `rule_applied`, and `rows_affected`. | High |
| **FR4** | Define an explicit analysis reference date (`max(InvoiceDate) + 1 day`) and compute `Recency`, `Frequency` (distinct valid purchase invoices), and `Monetary` (net valid spend) for every valid customer. | High |
| **FR5** | Handle single-order customers (`Frequency = 1`), refunds, and tied R/F/M values deterministically using documented rank-based quintile scoring (1–5). | High |
| **FR6** | Classify 100% of valid customers into **exactly one** of six mutually exclusive segments (`Champions`, `Loyal Customers`, `Potential Loyalists`, `New / Single-Order Customers`, `At Risk`, `Hibernating / Lost`), ensuring empty segments still appear in summary tables with `0` count and `0.00` revenue. | High |
| **FR7** | Implement a star schema (`dim_customer`, `dim_date`, `dim_rfm_segment`, `fact_transactions`, `fact_customer_rfm`) in Oracle SQL (`sql/schema.sql`) and SQLite (`sql/schema_sqlite.sql`) with PK, FK, and CHECK constraints. | High |
| **FR8** | Execute analytical SQL queries (`JOIN`, `GROUP BY`, `CASE`, window functions) and export query results to CSV for cross-check against Python outputs. | High |
| **FR9** | Provide a multi-sheet Excel workbook (`excel/rfm_analysis.xlsx`) supporting formulas, conditional formatting, PivotTables/summaries, charts, and a **20-customer manual RFM verification** sheet. | High |
| **FR10** | Provide Power BI star-schema model instructions, DAX measures, source CSVs, and 3-page report design displaying **segment size and segment revenue** with interactive slicers. | High |
| **FR11** | Execute an automated `pytest` validation suite (`tests/test_rfm.py`) covering all data-quality, edge-case, and cross-tool reconciliation rules and export `data/outputs/test_results.csv`. | High |
| **FR12** | Generate a reproducible Jupyter Notebook (`notebooks/customer_segmentation_rfm.ipynb`), SRS PDF, Final Report PDF, Code Documentation PDF, and PowerPoint presentation (`.pptx` + `.pdf`). | Medium |

## 7. Non-Functional Requirements

| ID | Requirement | Measurement / Verification Method |
|---|---|---|
| **NFR1** | **Reproducibility:** Pipeline runs end-to-end from raw data with deterministic outputs. | Re-running `data_cleaning.py`, `rfm_calculation.py`, and `segmentation.py` yields byte-identical row counts and KPIs. |
| **NFR2** | **Data Integrity & Auditability:** Zero silent row drops; full financial and count traceability. | `raw_rows == clean_purchase_rows + refund_rows + logged_excluded_rows` verified in `data_quality_log.csv` and `test_rfm.py`. |
| **NFR3** | **Calculation Accuracy:** Exact agreement between Python, SQL, Excel, and Power BI definitions. | 20/20 manual Excel formulas match Python outputs (`0` discrepancies); Python total revenue equals SQL total revenue to `0.01`. |
| **NFR4** | **Readability & Maintainability:** Modular code suitable for a 2nd-year B.Tech student. | Separate modules under `src/`, docstrings on functions, Markdown narrative before every notebook cell. |
| **NFR5** | **Performance:** Pipeline completes within reasonable laptop limits. | Cleaning, RFM scoring, SQL loading, and test suite execute in under 30 seconds on the project dataset. |
| **NFR6** | **Traceable Version Control:** Every prompt stage tracked independently. | Distinct, validated Git commits for P1–P20 pushed and verified on `https://github.com/RewantAttray/HCL-PROJECT.git`. |

## 8. Hardware and Software Requirements
- **Hardware:** Standard student laptop (Intel i3/Ryzen 3 or higher, 8 GB RAM, 1 GB free disk space).
- **Software:** Windows 10/11, Python 3.10+ (`pandas`, `numpy`, `matplotlib`, `seaborn`, `openpyxl`, `pytest`, `jupyter`, `python-pptx`, `reportlab`), SQLite 3 (built into Python) / Oracle SQL (19c/21c XE syntax compatible), Microsoft Excel (Office 365 / 2019+), Microsoft Power BI Desktop, Git 2.x, GitHub.

## 9. Dataset Description & Data Requirements
Transactions must include invoice/order identifier (`InvoiceNo`), product code (`StockCode`), description (`Description`), quantity (`Quantity`), timestamp (`InvoiceDate`), unit price (`UnitPrice`), customer identifier (`CustomerID`), and country (`Country`). Specific source, license, and exact row counts are documented in `docs/dataset_source.md` (P4) and `docs/data_dictionary.md` (P5).

## 10. RFM Methodology
1. **Reference Date:** `Reference_Date = max(valid InvoiceDate) + 1 day`.
2. **Metrics per Customer:**
   - **Recency (`R`):** `(Reference_Date - max(Customer InvoiceDate)).days` (lower is better).
   - **Frequency (`F`):** Count of distinct valid purchase `InvoiceNo` values (`>= 1`).
   - **Monetary (`M`):** Sum of `Quantity * UnitPrice` across valid purchases (plus separate tracking of refund amounts and net spend).
3. **Scoring (1–5):**
   - `R_Score`: Quintiles on `Recency` where lowest recency days receives `5` and highest receives `1` (tie-safe via deterministic ranking).
   - `F_Score`: Quintiles on `Frequency` using `rank(method='first')` so tied `Frequency = 1` customers split cleanly without `qcut` bin errors, OR documented rule-based tie handling tested explicitly.
   - `M_Score`: Quintiles on `Monetary` where highest spend receives `5`.
4. **Segmentation:** Deterministic mapping from `(R_Score, F_Score, M_Score)` into 6 non-overlapping segments (`Champions`, `Loyal Customers`, `Potential Loyalists`, `New / Single-Order Customers`, `At Risk`, `Hibernating / Lost`).

## 11. System Architecture
```text
[data/raw/*.csv]
       │
       ▼
[src/data_cleaning.py] ──► [data/processed/cleaned_transactions.csv]
       │                   [data/processed/refunds.csv]
       │                   [data/outputs/data_quality_log.csv]
       ▼
[src/rfm_calculation.py & src/segmentation.py]
       │
       ├──► [data/outputs/rfm_customers.csv & segment_summary.csv]
       ├──► [sql/schema.sql + src/run_sql.py] ──► [SQLite DB + Oracle SQL Scripts]
       ├──► [excel/rfm_analysis.xlsx] ──► [20-Customer Manual Verification]
       ├──► [powerbi/] ──► [Star Schema + DAX + 3-Page Dashboard]
       └──► [tests/test_rfm.py] ──► [data/outputs/test_results.csv]
```

## 12. Database Design
A 5-table Star Schema:
- **Dimensions:** `dim_customer`, `dim_date`, `dim_rfm_segment`
- **Facts:** `fact_transactions` (granularity: cleaned transaction line), `fact_customer_rfm` (granularity: one row per valid `CustomerID` with R, F, M metrics, scores, and `segment_id` FK).

## 13. Data Flow
Raw CSV -> Data Quality Audit & Cleaning -> Clean Purchases + Refund Audit -> SQLite/Oracle Star Schema & Python RFM Engine -> 6-Segment Classification -> Reconciliation Tests -> Excel Workbook & Power BI Dashboard -> Reports & Presentation.

## 14. Dashboard Requirements
- **KPIs:** Total Customers, Total Net Revenue, Average Recency (days), Average Frequency, Average Monetary Value, Refund Impact %, One-Order Customer %.
- **Core Visuals:** Segment-wise Customer Count (Segment Size), Segment-wise Net Revenue & Revenue %, RFM Average Comparison across Segments, Recency vs. Monetary Scatter/Matrix, Customer Detail Drill-through, and Slicers (Segment, Country, Year-Month, Order Type).
- **UI/UX:** Clean restrained corporate palette, legible typography, explicit chart titles/units, zero cluttered gradients.

## 15. Validation, Testing & Acceptance Criteria
System acceptance requires passing all tests in `tests/test_rfm.py`:
1. Missing values, duplicate records, invalid dates, and invalid/negative prices logged accurately.
2. Single-order customers (`Frequency = 1`) retained and assigned valid segments.
3. Refund transactions handled explicitly and reconciled against gross/net revenue.
4. Tied RFM scores handled without errors or non-deterministic assignment.
5. Empty customer segments preserved in `segment_summary.csv` and BI summaries with `0` count and `0.00` revenue.
6. Every customer assigned to **exactly one** of >=4 segments (`100%` coverage, `0` nulls, `0` duplicates).
7. **20 sample customers** manually calculated in Excel match programmatic Python/SQL outputs 20/20.
8. Python, SQL, Excel, and Power BI totals reconcile exactly.

## 16. Limitations
- Uses historical batch CSV transactions rather than live ERP feeds.
- Classic RFM assigns equal structural perspective to R, F, and M unless business weights are tuned; product-margin data is not included when cost prices are absent.
- Oracle SQL execution requires an external Oracle instance if not installed locally; local execution verification uses SQLite with documented Oracle syntax parity.

## 17. Expected Outcomes
A complete, reproducible, audited Customer Segmentation analytics suite demonstrating Python, SQL, Excel, Power BI, QA testing, and GitHub discipline at an industry-aligned 2nd-year B.Tech standard.

## 18. Future Enhancements
- Weighted RFM or K-Means clustering comparison.
- Automated Customer Lifetime Value (CLV) and churn probability modeling.
- Scheduled ETL pipeline with Power BI Service auto-refresh.

## 19. References
1. Hughes, A. M. (1994). *Strategic Database Marketing*. Probus Publishing.
2. Chen, D., Sain, S. L., & Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. *Journal of Database Marketing & Customer Strategy Management*.
3. Pandas, NumPy, Matplotlib, Seaborn, and Oracle SQL Official Documentation.

## 20. GitHub Repository URL
https://github.com/RewantAttray/HCL-PROJECT.git
