# Project Synopsis: Customer Segmentation Using RFM Analysis

**Program:** HCL Tech — ABES Engineering College B.Tech 2nd-Year Data Analytics Project  
**Project Topic:** Project No. 2 — Customer Segmentation Using RFM Analysis  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Problem
E-commerce and retail businesses often send identical discounts and campaigns to every customer because they lack a quantitative view of customer purchasing behavior. Without tracking how recently a customer bought (**Recency**), how often they buy (**Frequency**), and how much net revenue they contribute (**Monetary**), businesses fail to retain high-value buyers, overlook one-time shoppers, and misread revenue when refunds occur. This project builds a reproducible RFM segmentation pipeline that converts raw invoice data into clear, actionable customer segments across Python, SQL, Excel, and Power BI.

---

## 2. Objectives
1. **Clean & Audit Transaction Data:** Standardize raw retail transactions, log every missing customer ID, duplicate, invalid value, and refund transaction in `data_quality_log.csv` without silently discarding records.
2. **Calculate & Score RFM Metrics:** Define an explicit analysis reference date, compute Recency, Frequency, and Monetary metrics per customer, and assign 1–5 R, F, and M scores while handling single-order buyers and tied scores deterministically.
3. **Classify & Verify Customer Segments:** Assign 100% of customers to exactly one of six business segments (exceeding the four-segment minimum), preserve empty segments if any occur, and verify 20 sample customers manually in Excel against Python/SQL outputs.
4. **Deliver Decision-Ready Dashboards & Reports:** Present segment sizes, segment revenue shares, and retention recommendations via Oracle/SQLite analytical queries, an Excel workbook, Power BI report assets, and formal academic documentation.

---

## 3. Scope (In-Scope & Out-of-Scope)

| In-Scope | Out-of-Scope |
|---|---|
| Transaction data cleaning, deduplication, and refund separation | Real-time streaming ingestion or live ERP/CRM integration |
| Customer-level RFM computation, quintile scoring, and 6-segment rule mapping | Predictive ML churn/CLV forecasting models (beyond RFM) |
| Oracle SQL star-schema DDL + SQLite execution and cross-tool reconciliation | Automated email/SMS campaign execution |
| Excel workbook with formulas, PivotTables, charts, and 20-customer verification | Multi-currency FX conversion across external rate APIs |
| Power BI star-schema model, DAX measures, and 3-page dashboard design | Deploying Power BI Service cloud gateways |
| Full SRS, test suite, PPTX/PDF reports, viva Q&A, and GitHub commits (P1–P20) | Custom web backend / user authentication portal |

---

## 4. Data Source
- **Primary Dataset:** Public **Online Retail II / E-Commerce Transaction Dataset** structure (UCI Machine Learning Repository, CC BY 4.0 license) — or a reproducible, seeded retail transaction CSV matching the same real-world schema (`InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`) with verified edge cases (cancellations/refunds prefixed with `C`, missing `CustomerID`, duplicate rows, negative/zero prices, single-order customers, and tied RFM scores).
- **License & Ethics:** Openly licensed / synthetic non-PII numeric `CustomerID` identifiers; full source and licensing details documented in `docs/dataset_source.md`.

---

## 5. Tools & Technology Stack
- **Python 3 (Pandas, NumPy, Matplotlib, Seaborn):** Data cleaning, EDA, RFM scoring, segmentation, chart generation, and `pytest` verification.
- **Jupyter Notebook:** End-to-end reproducible analytical narrative (`notebooks/customer_segmentation_rfm.ipynb`).
- **Oracle SQL & SQLite:** Star-schema database design (`schema.sql`), quality checks, and analytical queries (`JOIN`, `GROUP BY`, `CASE`, window functions).
- **Microsoft Excel:** Data inspection, Power Query workflow, PivotTables, KPI summary, and 20-customer manual RFM audit.
- **Microsoft Power BI:** Star-schema semantic model, DAX measures, and interactive 3-page RFM dashboard.
- **Git & GitHub:** Strict per-prompt commit and push workflow (`https://github.com/RewantAttray/HCL-PROJECT.git`).

---

## 6. Deliverables
1. `docs/` — Problem definition, Synopsis, SRS, Data Dictionary, Methodology, Data-Quality Report, Test Report, Viva Q&A, Submission Checklist.
2. `src/` & `notebooks/` — Modular Python scripts (`data_cleaning.py`, `rfm_calculation.py`, `segmentation.py`, `run_sql.py`) and complete Jupyter Notebook (`.ipynb`).
3. `sql/` — Oracle SQL & SQLite DDL (`schema.sql`), data-quality checks (`data_quality.sql`), and analytical queries (`analysis_queries.sql`).
4. `data/` — Raw CSVs, cleaned transactions, refund audit table, RFM customer table, segment summary, and quality/test logs.
5. `excel/rfm_analysis.xlsx` — Multi-sheet workbook with formulas, charts, and 20-customer manual verification.
6. `powerbi/` — Power BI source CSVs, DAX measure definitions, model guide, report layout, and `.pbip`/`.pbix` dashboard artifacts.
7. `reports/` & `presentation/` — `SRS.pdf`, `final_report.pdf`, `code_documentation.pdf`, `project_presentation.pptx`, `presentation.pdf`.

---

## 7. 6-Week Execution Plan

| Week | Phase | Prompts Covered | Key Milestones |
|---|---|---|---|
| **Week 1** | Initiation & Requirements | P1 – P3 | Problem definition, 1-page synopsis, full SRS with FR/NFR tables & acceptance criteria |
| **Week 2** | Data Acquisition & Cleaning | P4 – P6 | Dataset verification/generation, data dictionary, reproducible cleaning & `data_quality_log.csv` |
| **Week 3** | Database & SQL Analytics | P7 – P8 | Star-schema DDL (Oracle + SQLite), CSV loading, 7+ SQL analytical & reconciliation queries |
| **Week 4** | RFM Modeling & Notebook | P9 – P10 | RFM metrics, tie-safe 1–5 scoring, 6 segments, KPI JSON, PNG charts, Jupyter Notebook |
| **Week 5** | BI Dashboards & Excel | P11 – P14 | Power BI star-schema/DAX/3-page design & Excel workbook with 20-customer manual audit |
| **Week 6** | QA, Docs & Final Audit | P15 – P20 | Automated test suite, README, PDFs/PPTX, viva prep, debug log, final GitHub audit |

---

## 8. Expected Outcome
A fully tested, reproducible, and academically rigorous Customer Segmentation system that classifies 100% of valid customers into actionable RFM segments, reconciles customer counts and net revenue across Python, SQL, Excel, and Power BI, passes all edge-case checks (one-order buyers, refunds, tied scores, empty segments, 20-customer manual audit), and is hosted cleanly on GitHub for evaluation and viva defense.
