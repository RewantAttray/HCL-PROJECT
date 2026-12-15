# P20: Final Acceptance Checklist & Submission Audit

**Project:** Project No. 2 — Customer Segmentation Using RFM Analysis  
**GitHub Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## Strict Evaluation Against Section 18 Final Acceptance Checklist

| # | Acceptance Item | Status | Verification Evidence |
|---:|---|---|---|
| 1 | All applicable P1–P20 stages completed | **PASS** | P1–P20 completed sequentially (P11 documented as deliberate Power BI/Excel scope choice per Section 3) |
| 2 | Every completed prompt has its own GitHub commit | **PASS** | 20 distinct commits (`P1:` through `P20:`) verified in `git log --oneline` |
| 3 | Every commit successfully pushed and verified | **PASS** | Pushed to `origin/main` at `https://github.com/RewantAttray/HCL-PROJECT.git` |
| 4 | Dataset source and licence documented | **PASS** | `docs/dataset_source.md` + `src/generate_dataset.py` (`seed=42`, MIT/educational, 0% PII) |
| 5 | Python notebook runs successfully | **PASS** | `notebooks/customer_segmentation_rfm.ipynb` executed via `nbconvert --execute` (`exit code 0`) |
| 6 | Data cleaning is reproducible | **PASS** | `src/data_cleaning.py` reconciles `8,624 = 7,894 + 160 + 570` (`0` silent drops) |
| 7 | RFM calculations validated | **PASS** | `src/rfm_calculation.py` & `src/segmentation.py` (`Reference Date = 2025-12-31`) |
| 8 | At least four customer segments created | **PASS** | 6 mutually exclusive segments covering `850 / 850` customers (`100%`) |
| 9 | 20 customers manually verified | **PASS** | `excel/rfm_analysis.xlsx` (`Validation` sheet) & `docs/test_report.md`: `20 / 20 MATCH` |
| 10 | One-order customers handled | **PASS** | All `247` single-order buyers (`F=1`) retained, scored, and tested (`TC06`) |
| 11 | Refunds handled | **PASS** | `160` refund rows (`£9,239.44`) separated into `refunds.csv` and deducted in Net Monetary (`TC07`) |
| 12 | Tied scores handled | **PASS** | Explicit threshold scoring verified on `10841–10850` tied cohort (`TC08`) |
| 13 | Empty segments handled | **PASS** | `.reindex(ALL_SEGMENTS)`, SQL `LEFT JOIN dim_rfm_segment`, DAX `COALESCE(...,0)` verified (`TC09`) |
| 14 | Segment size and revenue displayed | **PASS** | Displayed in `segment_summary.csv`, `fig2`, Excel `Segment Summary`, and Power BI preview/spec |
| 15 | SQL scripts documented and tested to extent possible | **PASS (SQLite) / Syntax-Reviewed (Oracle)** | SQLite `rfm_analytics.db` executed live (`sql_dq1..5.csv`, `sql_q1..7.csv`); Oracle `sql/schema.sql` syntax-reviewed (`docs/sql_execution_guide.md`) |
| 16 | Excel workbook completed | **PASS** | `excel/rfm_analysis.xlsx` (9 sheets, formulas verified via Microsoft Excel COM) |
| 17 | Power BI dashboard completed or remaining manual work documented | **PARTIAL (Env Limit Documented)** | `powerbi/source_data/*.csv`, `dax_measures.dax`, `rfm_theme.json`, layout spec, and preview PNG complete; `.pbix` binary save remains manual in Power BI Desktop |
| 18 | Python, SQL and Power BI source outputs reconciled | **PASS** | `850` customers & `£1,040,403.78` net revenue match identically (`TC12`) |
| 19 | Data-quality report completed | **PASS** | `docs/data_quality_report.md` & `data/outputs/data_quality_log.csv` |
| 20 | Test report completed | **PASS** | `docs/test_report.md` & `data/outputs/test_results.csv` (`13/13 PASS`) |
| 21 | SRS completed with actual GitHub URL | **PASS** | `docs/SRS.md` & `reports/SRS.pdf` |
| 22 | README completed | **PASS** | `README.md` with verified numbers, folder tree, and 5-step run guide |
| 23 | PPTX completed | **PASS** | `presentation/project_presentation.pptx` (15 slides) |
| 24 | Presentation PDF completed | **PASS** | `reports/presentation.pdf` (converted via Microsoft PowerPoint) |
| 25 | Code documentation PDF completed | **PASS** | `reports/code_documentation.pdf` |
| 26 | Required CSV files completed | **PASS** | Raw, cleaned, refunds, excluded, quality log, RFM customers, segment summary, SQL CSVs, test results |
| 27 | Final report completed | **PASS** | `docs/final_report.md` & `reports/final_report.pdf` |
| 28 | Viva questions and answers prepared | **PASS** | `docs/viva_preparation.md` (walkthrough, 12 Q&As, 5-minute demo script) |
| 29 | Final GitHub repository inspected | **PASS** | Remote `origin/main` verified via `git ls-remote` after P20 push |
