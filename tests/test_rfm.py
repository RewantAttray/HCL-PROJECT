"""Automated QA & Reconciliation Test Suite for Customer Segmentation RFM (P15).

Covers all Section 5 & Section 15 mandatory test conditions:
- Missing values, duplicates, invalid dates, invalid/negative monetary values
- Single-order customers, refund transactions, tied RFM scores, empty segments
- Invalid customer identifiers, segment assignment completeness, segment revenue sums
- Python vs. SQL reconciliation, Power BI source reconciliation, Excel 20-customer audit

Run with either:
  pytest -v tests/test_rfm.py
  python tests/test_rfm.py
"""

from __future__ import annotations

from pathlib import Path
import sqlite3
import sys
import openpyxl
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from rfm_calculation import score_frequency, score_monetary, score_recency  # noqa: E402
from segmentation import ALL_SEGMENTS, assign_segment, summarize_segments  # noqa: E402

RAW_CSV = BASE_DIR / "data" / "raw" / "retail_transactions_raw.csv"
CLEAN_CSV = BASE_DIR / "data" / "processed" / "cleaned_transactions.csv"
REFUND_CSV = BASE_DIR / "data" / "processed" / "refunds.csv"
EXCLUDED_CSV = BASE_DIR / "data" / "processed" / "excluded_rows.csv"
DQ_LOG_CSV = BASE_DIR / "data" / "outputs" / "data_quality_log.csv"
RFM_CSV = BASE_DIR / "data" / "outputs" / "rfm_customers.csv"
SEG_CSV = BASE_DIR / "data" / "outputs" / "segment_summary.csv"
VAL20_CSV = BASE_DIR / "data" / "outputs" / "manual_verification_20.csv"
SQL_DB = BASE_DIR / "data" / "outputs" / "rfm_analytics.db"
PBI_RFM_CSV = BASE_DIR / "powerbi" / "source_data" / "fact_customer_rfm.csv"
EXCEL_XLSX = BASE_DIR / "excel" / "rfm_analysis.xlsx"
TEST_RESULTS_CSV = BASE_DIR / "data" / "outputs" / "test_results.csv"


def test_01_missing_values_logged_and_clean() -> None:
    clean_df = pd.read_csv(CLEAN_CSV)
    rfm_df = pd.read_csv(RFM_CSV, dtype={"RFM_Code": str})
    dq_df = pd.read_csv(DQ_LOG_CSV)
    assert int(clean_df.isna().sum().sum()) == 0
    assert int(rfm_df.isna().sum().sum()) == 0
    miss_row = dq_df.loc[dq_df["issue"] == "Missing CustomerID", "rows_affected"].iloc[0]
    assert int(miss_row) == 260


def test_02_duplicate_records_removed_and_unique_keys() -> None:
    dq_df = pd.read_csv(DQ_LOG_CSV)
    rfm_df = pd.read_csv(RFM_CSV)
    dup_logged = int(dq_df.loc[dq_df["issue"] == "Exact duplicate rows", "rows_affected"].iloc[0])
    assert dup_logged == 180
    assert rfm_df["CustomerID"].is_unique


def test_03_invalid_dates_logged_and_parsed() -> None:
    dq_df = pd.read_csv(DQ_LOG_CSV)
    clean_df = pd.read_csv(CLEAN_CSV)
    inv_dt_logged = int(dq_df.loc[dq_df["issue"] == "Invalid InvoiceDate", "rows_affected"].iloc[0])
    assert inv_dt_logged == 35
    parsed = pd.to_datetime(clean_df["InvoiceDate"], errors="coerce")
    assert parsed.notna().all()


def test_04_invalid_negative_monetary_values() -> None:
    dq_df = pd.read_csv(DQ_LOG_CSV)
    clean_df = pd.read_csv(CLEAN_CSV)
    rfm_df = pd.read_csv(RFM_CSV)
    bad_price = int(dq_df.loc[dq_df["issue"] == "Zero or negative UnitPrice", "rows_affected"].iloc[0])
    assert bad_price == 50
    assert (clean_df["UnitPrice"] > 0).all()
    assert (clean_df["LineTotal"] > 0).all()
    assert (rfm_df["Monetary"] >= 0).all()


def test_05_row_reconciliation_no_silent_drops() -> None:
    raw_df = pd.read_csv(RAW_CSV, dtype=str, keep_default_na=False)
    clean_df = pd.read_csv(CLEAN_CSV)
    refunds_df = pd.read_csv(REFUND_CSV)
    excluded_df = pd.read_csv(EXCLUDED_CSV)
    assert len(raw_df) == len(clean_df) + len(refunds_df) + len(excluded_df)


def test_06_single_order_customers_handled() -> None:
    rfm_df = pd.read_csv(RFM_CSV)
    single_df = rfm_df[rfm_df["Frequency"] == 1]
    assert len(single_df) == 247
    assert (single_df["IsSingleOrder"] == 1).all()
    assert (single_df["F_Score"] == 1).all()
    assert single_df["Segment"].isin(ALL_SEGMENTS).all()


def test_07_refund_transactions_handled() -> None:
    refunds_df = pd.read_csv(REFUND_CSV)
    rfm_df = pd.read_csv(RFM_CSV)
    assert len(refunds_df) == 160
    assert (refunds_df["Quantity"] < 0).all()
    assert (refunds_df["LineTotal"] < 0).all()
    expected_refund_sum = round(float(abs(refunds_df["LineTotal"].sum())), 2)
    actual_refund_sum = round(float(rfm_df["RefundAmount"].sum()), 2)
    assert abs(expected_refund_sum - actual_refund_sum) < 0.01


def test_08_tied_rfm_scores_deterministic() -> None:
    rfm_df = pd.read_csv(RFM_CSV, dtype={"RFM_Code": str})
    tied = rfm_df[rfm_df["CustomerID"].between(10841, 10850)]
    assert len(tied) == 10
    assert tied["Recency"].nunique() == 1
    assert tied["Frequency"].nunique() == 1
    assert tied["Monetary"].nunique() == 1
    assert tied["RFM_Code"].nunique() == 1
    assert tied["Segment"].nunique() == 1


def test_09_empty_segments_handled_cleanly() -> None:
    rfm_df = pd.read_csv(RFM_CSV)
    subset = rfm_df[~rfm_df["Segment"].isin(["Champions", "At Risk"])].copy()
    summary = summarize_segments(subset)
    assert len(summary) == len(ALL_SEGMENTS)
    for empty_seg in ("Champions", "At Risk"):
        row = summary.loc[summary["Segment"] == empty_seg].iloc[0]
        assert int(row["CustomerCount"]) == 0
        assert float(row["TotalRevenue"]) == 0.0


def test_10_invalid_customer_identifiers_handled() -> None:
    dq_df = pd.read_csv(DQ_LOG_CSV)
    clean_df = pd.read_csv(CLEAN_CSV)
    rfm_df = pd.read_csv(RFM_CSV)
    bad_cid = int(dq_df.loc[dq_df["issue"] == "Invalid / malformed CustomerID", "rows_affected"].iloc[0])
    assert bad_cid == 45
    assert (clean_df["CustomerID"] > 0).all()
    assert (rfm_df["CustomerID"] > 0).all()


def test_11_segment_completeness_and_revenue_sum() -> None:
    rfm_df = pd.read_csv(RFM_CSV)
    seg_df = pd.read_csv(SEG_CSV)
    assert len(seg_df) >= 4
    assert rfm_df["Segment"].notna().all()
    assert rfm_df["Segment"].isin(ALL_SEGMENTS).all()
    assert int(seg_df["CustomerCount"].sum()) == len(rfm_df)
    assert abs(float(seg_df["TotalRevenue"].sum()) - float(rfm_df["Monetary"].sum())) < 0.05


def test_12_python_sql_powerbi_reconciliation() -> None:
    rfm_df = pd.read_csv(RFM_CSV, dtype={"RFM_Code": str})
    pbi_df = pd.read_csv(PBI_RFM_CSV, dtype={"rfm_code": str})
    conn = sqlite3.connect(SQL_DB)
    try:
        sql_rfm = pd.read_sql_query("SELECT * FROM fact_customer_rfm ORDER BY customer_id", conn)
        orphans = conn.execute(
            "SELECT COUNT(*) FROM fact_transactions f LEFT JOIN dim_customer c ON f.customer_id = c.customer_id WHERE c.customer_id IS NULL"
        ).fetchone()[0]
    finally:
        conn.close()

    assert orphans == 0
    assert len(sql_rfm) == len(rfm_df) == len(pbi_df) == 850
    assert abs(float(sql_rfm["net_monetary"].sum()) - float(rfm_df["Monetary"].sum())) < 0.01
    assert abs(float(pbi_df["net_monetary"].sum()) - float(rfm_df["Monetary"].sum())) < 0.01
    assert (sql_rfm["rfm_code"].astype(str).values == rfm_df["RFM_Code"].astype(str).values).all()


def test_13_manual_20_customer_and_excel_verification() -> None:
    val20 = pd.read_csv(VAL20_CSV, dtype={"RFM_Code": str})
    assert len(val20) == 20
    for row in val20.itertuples(index=False):
        r_sc = score_recency(int(row.Recency))
        f_sc = score_frequency(int(row.Frequency))
        m_sc = score_monetary(float(row.Monetary))
        seg = assign_segment(r_sc, f_sc, m_sc)
        assert r_sc == int(row.R_Score)
        assert f_sc == int(row.F_Score)
        assert m_sc == int(row.M_Score)
        assert f"{r_sc}{f_sc}{m_sc}" == str(row.RFM_Code)
        assert seg == str(row.Segment)

    wb = openpyxl.load_workbook(EXCEL_XLSX, data_only=True)
    ws_val = wb["Validation"]
    ws_kpi = wb["KPI Summary"]
    assert int(ws_val["B26"].value) == 20
    assert int(ws_kpi["B5"].value) == 850
    assert abs(float(ws_kpi["B8"].value) - 1040403.78) < 0.01


def run_and_export_report() -> int:
    tests = [
        ("TC01", "Missing values logged and clean tables null-free", test_01_missing_values_logged_and_clean),
        ("TC02", "Duplicate rows quarantined and unique CustomerIDs", test_02_duplicate_records_removed_and_unique_keys),
        ("TC03", "Invalid dates logged and valid dates parsed", test_03_invalid_dates_logged_and_parsed),
        ("TC04", "Invalid/negative prices logged and net Monetary >= 0", test_04_invalid_negative_monetary_values),
        ("TC05", "Zero silent drops (raw = clean + refunds + excluded)", test_05_row_reconciliation_no_silent_drops),
        ("TC06", "Single-order customers (F=1) retained and scored", test_06_single_order_customers_handled),
        ("TC07", "Refund transactions separated and reconciled", test_07_refund_transactions_handled),
        ("TC08", "Tied RFM scores produce identical deterministic segment", test_08_tied_rfm_scores_deterministic),
        ("TC09", "Empty customer segments preserved with 0 count/revenue", test_09_empty_segments_handled_cleanly),
        ("TC10", "Malformed/invalid CustomerIDs quarantined", test_10_invalid_customer_identifiers_handled),
        ("TC11", "100% segment assignment completeness & revenue sum", test_11_segment_completeness_and_revenue_sum),
        ("TC12", "Python, SQLite, and Power BI source reconciliation", test_12_python_sql_powerbi_reconciliation),
        ("TC13", "20-customer manual verification & Excel workbook match", test_13_manual_20_customer_and_excel_verification),
    ]
    rows = []
    failures = 0
    for tc_id, desc, fn in tests:
        try:
            fn()
            status = "PASS"
            detail = "Verified"
        except Exception as exc:  # pragma: no cover
            status = "FAIL"
            detail = str(exc)
            failures += 1
        print(f"[{status}] {tc_id}: {desc}")
        rows.append({"test_case_id": tc_id, "description": desc, "status": status, "detail": detail})

    TEST_RESULTS_CSV.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(TEST_RESULTS_CSV, index=False)
    print(f"\nCompleted {len(tests)} tests | Passed: {len(tests) - failures} | Failed: {failures}")
    return failures


if __name__ == "__main__":
    sys.exit(run_and_export_report())
