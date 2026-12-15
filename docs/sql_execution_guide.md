# P8: SQL Execution Guide (Oracle SQL & SQLite)

**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Execution Status Distinction (Important)

- **SQLite Execution (`Verified Live`):** All DDL tables (`sql/schema_sqlite.sql`), data loading, data-quality checks (`sql/data_quality.sql`), and 7 analytical RFM queries (`sql/analysis_queries.sql`) are executed directly in Python via `src/run_sql.py` against `data/outputs/rfm_analytics.db`, exporting verified CSV results to `data/outputs/sql_*.csv`.
- **Oracle SQL (`Syntax-Reviewed, Documented for Oracle 19c/21c XE`):** Oracle Database Server / SQL*Plus is not installed in this local Windows environment, so `sql/schema.sql` is provided as clean, syntax-reviewed Oracle DDL alongside explicit Oracle syntax notes rather than claiming unexecuted Oracle runtime verification.

---

## 2. How to Run Locally (SQLite)

```bash
python src/run_sql.py
```

Outputs generated:
- `data/outputs/rfm_analytics.db`
- `data/outputs/sql_dq1.csv` .. `sql_dq5.csv`
- `data/outputs/sql_q1_segment_summary.csv` .. `sql_q7_reconciliation_totals.csv`

---

## 3. How to Execute in Oracle Database (SQL*Plus / SQL Developer)

1. Connect to your Oracle schema:
   ```sql
   sqlplus rfm_user/your_password@localhost:1521/XEPDB1
   ```
2. Create the 5-table Star Schema:
   ```sql
   @sql/schema.sql
   ```
3. Import `dim_customer`, `dim_date`, `dim_rfm_segment`, `fact_transactions`, and `fact_customer_rfm` (or load via Oracle SQL Developer CSV Import / SQL*Loader).
4. Run `@sql/data_quality.sql` and `@sql/oracle_analysis_queries.sql` (pure Oracle 19c/21c XE syntax using `NVL`, `FETCH FIRST 25 ROWS ONLY`, and `DENSE_RANK`). If computing Recency directly inside Oracle from `fact_transactions`, use `TO_DATE('2025-12-31','YYYY-MM-DD') - TRUNC(CAST(MAX(invoice_timestamp) AS DATE))`.
