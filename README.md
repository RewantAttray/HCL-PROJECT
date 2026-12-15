# Customer Segmentation Using RFM Analysis

**HCL Tech — ABES Engineering College B.Tech 2nd-Year Data Analytics Project (Project No. 2)**  
**GitHub Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Problem Statement
Retail and e-commerce businesses generate large volumes of transactional order data, yet treating all customers identically in marketing and retention campaigns wastes budget and misses high-value retention opportunities. Without a structured framework to measure how recently a customer purchased (**Recency**), how frequently they buy (**Frequency**), and how much net revenue they contribute after refunds (**Monetary**), teams cannot distinguish loyal VIPs from one-time buyers or churning accounts. This project builds an end-to-end, reproducible Customer Segmentation system using the **RFM model** across **Python, Oracle/SQLite SQL, Microsoft Excel, and Microsoft Power BI**.

---

## 2. Key Verified Results (`Reference Date = 2025-12-31`)

| KPI / Metric | Verified Value |
|---|---:|
| **Raw Transaction Rows Audited** | `8,624` (`7,894` clean purchases + `160` refunds + `570` quarantined anomalies; `0` silent drops) |
| **Total Valid Customers** | `850` (`CustomerID` `10001–10850`) |
| **Total Gross Purchase Revenue** | `£1,049,643.22` |
| **Total Refund Deductions** | `£9,239.44` (`160` lines across `141` customers; `0.88%` refund rate) |
| **Total Net Customer Revenue** | `£1,040,403.78` (reconciled 100% across Python, SQLite, Excel, and Power BI CSVs) |
| **Average Recency / Frequency / Net Monetary** | `97.08 days` / `3.71 orders` / `£1,224.00` |
| **Single-Order Customers (`Frequency = 1`)** | `247` (`29.06%` of customers; `£50,810.17` / `4.88%` net revenue) |
| **Automated QA & Manual Audit** | `13 / 13` `pytest` checks **PASS**; `20 / 20` Excel manual customer formulas **MATCH** |

### Segment Size & Revenue Summary

| Segment | Customers | Customer Share | Net Revenue (£) | Revenue Share | Avg Recency | Avg Frequency | Avg Monetary (£) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Champions** | 142 | 16.71% | 476,176.86 | 45.77% | 15.82 d | 8.04 | 3,353.36 |
| **Loyal Customers** | 183 | 21.53% | 237,228.01 | 22.80% | 31.89 d | 4.43 | 1,296.33 |
| **Potential Loyalists** | 37 | 4.35% | 18,627.18 | 1.79% | 33.62 d | 2.00 | 503.44 |
| **New / Single-Order Customers** | 140 | 16.47% | 29,964.42 | 2.88% | 24.17 d | 1.00 | 214.03 |
| **At Risk** | 185 | 21.76% | 242,329.15 | 23.29% | 155.35 d | 4.14 | 1,309.89 |
| **Hibernating / Lost** | 163 | 19.18% | 36,078.16 | 3.47% | 251.93 d | 1.35 | 221.34 |
| **Total** | **850** | **100.00%** | **1,040,403.78** | **100.00%** | **97.08 d** | **3.71** | **1,224.00** |

---

## 3. Repository Structure

```text
HCL-PROJECT/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/
│   │   └── retail_transactions_raw.csv
│   ├── processed/
│   │   ├── cleaned_transactions.csv
│   │   ├── refunds.csv
│   │   └── excluded_rows.csv
│   └── outputs/
│       ├── data_quality_log.csv
│       ├── rfm_customers.csv
│       ├── segment_summary.csv
│       ├── manual_verification_20.csv
│       ├── rfm_analytics.db
│       ├── sql_dq1.csv ... sql_dq5.csv
│       ├── sql_q1_segment_summary.csv ... sql_q7_reconciliation_totals.csv
│       └── test_results.csv
├── src/
│   ├── generate_dataset.py
│   ├── data_cleaning.py
│   ├── rfm_calculation.py
│   ├── segmentation.py
│   ├── run_sql.py
│   ├── export_powerbi_sources.py
│   └── build_excel_workbook.py
├── notebooks/
│   └── customer_segmentation_rfm.ipynb
├── sql/
│   ├── schema.sql
│   ├── schema_sqlite.sql
│   ├── data_quality.sql
│   └── analysis_queries.sql
├── excel/
│   └── rfm_analysis.xlsx
├── powerbi/
│   ├── rfm_theme.json
│   ├── dax_measures.dax
│   ├── source_data/
│   └── documentation/
│       ├── powerbi_model_and_dax.md
│       ├── powerbi_report_layout.md
│       └── powerbi_dashboard_preview.png
├── reports/
│   ├── kpis.json
│   ├── figures/
│   ├── SRS.pdf
│   ├── final_report.pdf
│   ├── code_documentation.pdf
│   └── presentation.pdf
├── presentation/
│   └── project_presentation.pptx
├── tests/
│   └── test_rfm.py
└── docs/
    ├── problem_definition.md
    ├── project_synopsis.md
    ├── SRS.md
    ├── dataset_source.md
    ├── data_dictionary.md
    ├── data_quality_report.md
    ├── er_diagram.md
    ├── sql_execution_guide.md
    ├── methodology.md
    ├── p11_dashboard_scope_decision.md
    ├── excel_power_query_guide.md
    ├── test_report.md
    ├── viva_preparation.md
    ├── troubleshooting_and_debug_log.md
    └── submission_checklist.md
```

---

## 4. How to Run in 5 Steps

1. **Create and activate virtual environment & install dependencies:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Generate raw dataset & run reproducible data cleaning:**
   ```bash
   python src/generate_dataset.py
   python src/data_cleaning.py
   ```
3. **Build SQLite star schema & export SQL analytical query outputs:**
   ```bash
   python src/run_sql.py
   ```
4. **Compute RFM scores, 6 segments, KPIs, charts, Excel workbook & Power BI CSVs:**
   ```bash
   python src/segmentation.py
   python src/export_powerbi_sources.py
   python src/build_excel_workbook.py
   ```
5. **Run automated QA & cross-platform reconciliation tests:**
   ```bash
   pytest -v tests/test_rfm.py
   ```

---

## 5. Data Source, Key Assumptions & Environment Notes
- **Data Source & License:** Deterministic seeded synthetic dataset (`src/generate_dataset.py`, `seed=42`, MIT / educational license, 0% PII) modeled on the UCI Online Retail schema (`docs/dataset_source.md`).
- **Key Assumptions:** Reference date fixed at `2025-12-31` (`max(InvoiceDate normalized) + 1 day`); refunds (`C...` or `Quantity < 0`) separated from purchase frequency and deducted from gross spend (`Monetary = MAX(0, Gross - Refund)`); explicit quintile-aligned score thresholds ensure deterministic tie handling and 100% Python/SQL/Excel parity.
- **Oracle SQL & Power BI Status:** `sql/schema.sql` provides syntax-reviewed Oracle 19c/21c XE DDL while live SQL verification runs locally via SQLite (`src/run_sql.py`). Power BI star-schema CSVs, DAX measures, theme JSON, layout specification, and preview PNG are complete; opening Power BI Desktop to bind `powerbi/source_data/*.csv` and save `dashboard.pbix` remains manual where Power BI Desktop is unavailable.
- **AI Assistance & Verification:** AI tooling assisted in structuring scripts, documentation, and test scaffolding; every dataset row count, RFM score, Excel formula, SQL query output, and test assertion was executed and verified locally (`13/13` `pytest` pass, `20/20` Excel manual audit match).
