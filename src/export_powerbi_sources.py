"""Export Power BI Star-Schema Source Tables from Validated SQLite DB (P12).

Ensures Power BI Desktop consumes the exact same dimension and fact tables
reconciled across Python and SQL (`data/outputs/rfm_analytics.db`).
"""

from __future__ import annotations

from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "outputs" / "rfm_analytics.db"
PBI_SOURCE_DIR = BASE_DIR / "powerbi" / "source_data"


def export_powerbi_tables() -> dict[str, int]:
    """Export all 5 star-schema tables to `powerbi/source_data/` and return row counts."""
    PBI_SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    tables = [
        "dim_customer",
        "dim_date",
        "dim_rfm_segment",
        "fact_transactions",
        "fact_customer_rfm",
    ]
    counts: dict[str, int] = {}
    conn = sqlite3.connect(DB_PATH)
    try:
        for tbl in tables:
            df = pd.read_sql_query(f"SELECT * FROM {tbl}", conn)
            df.to_csv(PBI_SOURCE_DIR / f"{tbl}.csv", index=False)
            counts[tbl] = len(df)
    finally:
        conn.close()
    return counts


if __name__ == "__main__":
    summary = export_powerbi_tables()
    print("Exported Power BI source tables:")
    for tbl, cnt in summary.items():
        print(f"  {tbl}.csv: {cnt} rows")
