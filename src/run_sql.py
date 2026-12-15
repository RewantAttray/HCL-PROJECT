"""SQLite Star-Schema Loader & Analytical Query Runner (P8).

Creates `data/outputs/rfm_analytics.db` from `sql/schema_sqlite.sql`, loads cleaned
purchases and refunds into the star schema, computes RFM metrics, deterministic 1-5
scores, and 6 segments inside SQL, executes `sql/data_quality.sql` and
`sql/analysis_queries.sql`, and saves every query output as CSV under `data/outputs/`.
"""

from __future__ import annotations

from pathlib import Path
import re
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUTS_DIR = BASE_DIR / "data" / "outputs"
SQL_DIR = BASE_DIR / "sql"
DB_PATH = OUTPUTS_DIR / "rfm_analytics.db"

SEGMENTS_SEED = [
    (1, "Champions", 1, "VIP rewards, early product access, referral incentives", "Recent, frequent, highest-spending customers (R>=4, F>=4, M>=4)"),
    (2, "Loyal Customers", 2, "Upsell bundles, tiered loyalty points, exclusive previews", "Steady repeat buyers with strong recency (R>=3, F>=3)"),
    (3, "Potential Loyalists", 3, "Cross-sell recommendations and second/third-order coupons", "Recent 2-order buyers ready to convert to loyal tier (R>=3, F=2)"),
    (4, "New / Single-Order Customers", 4, "Onboarding sequence and second-purchase welcome discount", "Recent first-time single-order buyers (R>=3, F=1)"),
    (5, "At Risk", 5, "Targeted win-back campaign with personalized reactivation offer", "Previously frequent or high-spend buyers turning inactive (R<=2, F>=3 or M>=3)"),
    (6, "Hibernating / Lost", 6, "Low-cost automated re-engagement or sunset suppression", "Low recency, low frequency, and low spend buyers (R<=2, F<=2, M<=2)"),
]


def split_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Parse '-- Qx [filename.csv]: ...' or '-- DQx: ...' blocks into (name, sql) pairs."""
    queries: list[tuple[str, str]] = []
    blocks = re.split(r"(?=^-- (?:Q\d+|DQ\d+)\b)", sql_text, flags=re.MULTILINE)
    for block in blocks:
        block = block.strip()
        if not block or not block.startswith("-- "):
            continue
        header_line = block.splitlines()[0]
        match_file = re.search(r"\[([^\]]+\.csv)\]", header_line)
        if match_file:
            name = match_file.group(1)
        else:
            code = header_line.split(":")[0].replace("--", "").strip().lower()
            name = f"sql_{code}.csv"
        stmt_lines = [ln for ln in block.splitlines() if not ln.strip().startswith("--")]
        stmt = "\n".join(stmt_lines).strip().rstrip(";")
        if stmt:
            queries.append((name, stmt))
    return queries


def build_and_run_sql(db_path: Path = DB_PATH) -> dict[str, object]:
    """Create SQLite star-schema DB, populate tables, run SQL queries, and export CSVs."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    clean_df = pd.read_csv(PROCESSED_DIR / "cleaned_transactions.csv", parse_dates=["InvoiceDate"])
    refunds_df = pd.read_csv(PROCESSED_DIR / "refunds.csv", parse_dates=["InvoiceDate"])

    clean_df["transaction_type"] = "PURCHASE"
    refunds_df["transaction_type"] = "REFUND"

    all_tx = pd.concat([clean_df, refunds_df], ignore_index=True)
    all_tx["date_key"] = all_tx["InvoiceDate"].dt.strftime("%Y%m%d").astype(int)
    all_tx["invoice_timestamp"] = all_tx["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    all_tx = all_tx.sort_values(["InvoiceDate", "InvoiceNo", "StockCode"]).reset_index(drop=True)
    all_tx["transaction_line_id"] = range(1, len(all_tx) + 1)

    # dim_customer: primary country by customer (mode / first canonical)
    dim_customer = (
        clean_df.groupby("CustomerID")["Country"]
        .agg(lambda s: s.mode().iloc[0])
        .reset_index()
        .rename(columns={"CustomerID": "customer_id", "Country": "country"})
        .sort_values("customer_id")
    )

    # dim_date: unique transaction dates
    unique_dates = pd.DataFrame({"full_dt": pd.to_datetime(all_tx["InvoiceDate"].dt.date.unique())}).sort_values("full_dt")
    dim_date = pd.DataFrame({
        "date_key": unique_dates["full_dt"].dt.strftime("%Y%m%d").astype(int),
        "full_date": unique_dates["full_dt"].dt.strftime("%Y-%m-%d"),
        "year_num": unique_dates["full_dt"].dt.year,
        "quarter_num": unique_dates["full_dt"].dt.quarter,
        "month_num": unique_dates["full_dt"].dt.month,
        "month_name": unique_dates["full_dt"].dt.strftime("%B"),
        "year_month": unique_dates["full_dt"].dt.strftime("%Y-%m"),
        "day_of_week": unique_dates["full_dt"].dt.strftime("%A"),
    })

    # Reference date = max valid purchase date + 1 day
    ref_date_str = (clean_df["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")

    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        conn.executescript((SQL_DIR / "schema_sqlite.sql").read_text(encoding="utf-8"))

        dim_customer.to_sql("dim_customer", conn, if_exists="append", index=False)
        dim_date.to_sql("dim_date", conn, if_exists="append", index=False)
        conn.executemany(
            "INSERT INTO dim_rfm_segment (segment_id, segment_name, priority_order, marketing_action, description) VALUES (?, ?, ?, ?, ?)",
            SEGMENTS_SEED,
        )

        fact_tx_load = all_tx[[
            "transaction_line_id", "InvoiceNo", "StockCode", "Description",
            "Quantity", "UnitPrice", "LineTotal", "transaction_type",
            "invoice_timestamp", "date_key", "CustomerID",
        ]].rename(columns={
            "InvoiceNo": "invoice_no",
            "StockCode": "stock_code",
            "Description": "description",
            "Quantity": "quantity",
            "UnitPrice": "unit_price",
            "LineTotal": "line_total",
            "CustomerID": "customer_id",
        })
        fact_tx_load.to_sql("fact_transactions", conn, if_exists="append", index=False)

        # Compute RFM metrics, 1-5 scores, and segment_id purely in SQL to populate fact_customer_rfm
        populate_rfm_sql = """
        WITH purchase_agg AS (
            SELECT
                customer_id,
                DATE(MAX(invoice_timestamp)) AS last_purchase_date,
                CAST(ROUND(JULIANDAY(?) - JULIANDAY(DATE(MAX(invoice_timestamp)))) AS INTEGER) AS recency_days,
                COUNT(DISTINCT invoice_no) AS frequency_orders,
                ROUND(SUM(line_total), 2) AS gross_monetary
            FROM fact_transactions
            WHERE transaction_type = 'PURCHASE'
            GROUP BY customer_id
        ),
        refund_agg AS (
            SELECT
                customer_id,
                ROUND(ABS(SUM(line_total)), 2) AS refund_amount,
                COUNT(DISTINCT invoice_no) AS refund_count
            FROM fact_transactions
            WHERE transaction_type = 'REFUND'
            GROUP BY customer_id
        ),
        rfm_metrics AS (
            SELECT
                p.customer_id,
                p.last_purchase_date,
                p.recency_days,
                p.frequency_orders,
                p.gross_monetary,
                COALESCE(rf.refund_amount, 0.0) AS refund_amount,
                COALESCE(rf.refund_count, 0) AS refund_count,
                ROUND(MAX(0.0, p.gross_monetary - COALESCE(rf.refund_amount, 0.0)), 2) AS net_monetary,
                CASE WHEN p.frequency_orders = 1 THEN 1 ELSE 0 END AS is_single_order
            FROM purchase_agg p
            LEFT JOIN refund_agg rf ON p.customer_id = rf.customer_id
        ),
        scored AS (
            SELECT
                *,
                CASE
                    WHEN recency_days <= 16 THEN 5
                    WHEN recency_days <= 33 THEN 4
                    WHEN recency_days <= 62 THEN 3
                    WHEN recency_days <= 218 THEN 2
                    ELSE 1
                END AS r_score,
                CASE
                    WHEN frequency_orders >= 7 THEN 5
                    WHEN frequency_orders >= 5 THEN 4
                    WHEN frequency_orders >= 3 THEN 3
                    WHEN frequency_orders = 2 THEN 2
                    ELSE 1
                END AS f_score,
                CASE
                    WHEN net_monetary >= 1950 THEN 5
                    WHEN net_monetary >= 1075 THEN 4
                    WHEN net_monetary >= 480 THEN 3
                    WHEN net_monetary >= 225 THEN 2
                    ELSE 1
                END AS m_score
            FROM rfm_metrics
        )
        INSERT INTO fact_customer_rfm (
            customer_id, last_purchase_date, recency_days, frequency_orders,
            gross_monetary, refund_amount, refund_count, net_monetary,
            is_single_order, r_score, f_score, m_score, rfm_code, rfm_total, segment_id
        )
        SELECT
            customer_id,
            last_purchase_date,
            recency_days,
            frequency_orders,
            gross_monetary,
            refund_amount,
            refund_count,
            net_monetary,
            is_single_order,
            r_score,
            f_score,
            m_score,
            CAST(r_score AS TEXT) || CAST(f_score AS TEXT) || CAST(m_score AS TEXT) AS rfm_code,
            (r_score + f_score + m_score) AS rfm_total,
            CASE
                WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 1
                WHEN r_score >= 3 AND f_score >= 3 THEN 2
                WHEN r_score >= 3 AND f_score = 2 THEN 3
                WHEN r_score >= 3 AND f_score = 1 THEN 4
                WHEN r_score <= 2 AND (f_score >= 3 OR m_score >= 3) THEN 5
                ELSE 6
            END AS segment_id
        FROM scored;
        """
        conn.execute(populate_rfm_sql, (ref_date_str,))
        conn.commit()

        # Execute data_quality.sql and analysis_queries.sql
        dq_queries = split_named_queries((SQL_DIR / "data_quality.sql").read_text(encoding="utf-8"))
        an_queries = split_named_queries((SQL_DIR / "analysis_queries.sql").read_text(encoding="utf-8"))

        exported: list[str] = []
        dq_summary: dict[str, pd.DataFrame] = {}
        for name, sql in dq_queries + an_queries:
            df_res = pd.read_sql_query(sql, conn)
            out_file = OUTPUTS_DIR / name
            df_res.to_csv(out_file, index=False)
            exported.append(name)
            dq_summary[name] = df_res

        return {
            "db_path": str(db_path),
            "reference_date": ref_date_str,
            "exported_files": exported,
            "reconciliation": dq_summary["sql_q7_reconciliation_totals.csv"].to_dict(orient="records")[0],
        }
    finally:
        conn.close()


if __name__ == "__main__":
    result = build_and_run_sql()
    print("SQLite build & analytical queries completed:")
    print("  Reference Date:", result["reference_date"])
    print("  Exported CSVs:", len(result["exported_files"]))
    print("  SQL Totals:", result["reconciliation"])
