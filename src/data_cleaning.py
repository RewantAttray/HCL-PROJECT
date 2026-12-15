"""Reproducible Data Cleaning Pipeline for RFM Customer Segmentation (P6).

Reads `data/raw/retail_transactions_raw.csv`, audits and fixes data-quality issues
without silently dropping any rows, separates refunds into `data/processed/refunds.csv`,
quarantines invalid records into `data/processed/excluded_rows.csv`, writes valid
purchases to `data/processed/cleaned_transactions.csv`, and exports a row-counted
audit log to `data/outputs/data_quality_log.csv`.
"""

from __future__ import annotations

from pathlib import Path
import re
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "data" / "raw" / "retail_transactions_raw.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUTS_DIR = BASE_DIR / "data" / "outputs"

COUNTRY_MAP = {
    "uk": "United Kingdom",
    "u.k.": "United Kingdom",
    "united kingdom": "United Kingdom",
    "germany": "Germany",
    "france": "France",
    "india": "India",
    "netherlands": "Netherlands",
    "spain": "Spain",
}

SKU_CANONICAL_DESC = {
    "SKU101": "Wireless Optical Mouse",
    "SKU102": "Mechanical Keyboard RGB",
    "SKU103": "USB-C Multiport Hub",
    "SKU104": "Laptop Cooling Stand",
    "SKU105": "Noise Cancelling Earbuds",
    "SKU106": "27-Inch Monitor Arm",
    "SKU107": "HD Webcam 1080p",
    "SKU108": "Ergonomic Wrist Rest",
    "SKU109": "Portable SSD 500GB",
    "SKU110": "Desk LED Light Bar",
    "SKU111": "Braided USB-C Cable 2m",
    "SKU112": "Bluetooth Travel Speaker",
}


def parse_positive_customer_id(raw_val: object) -> int | None:
    """Convert valid CustomerID string (including '10045.0') to positive int, else None."""
    if pd.isna(raw_val):
        return None
    text = str(raw_val).strip()
    if not text:
        return None
    if re.fullmatch(r"\d+(\.0+)?", text):
        cid = int(float(text))
        return cid if cid > 0 else None
    return None


def standardize_country(raw_val: object) -> str:
    """Trim whitespace and normalize country aliases such as 'UK' to canonical names."""
    if pd.isna(raw_val):
        return "Unknown"
    cleaned = " ".join(str(raw_val).strip().split())
    return COUNTRY_MAP.get(cleaned.lower(), cleaned.title())


def standardize_description(sku: object, raw_desc: object) -> str:
    """Trim whitespace and normalize product description casing."""
    sku_str = str(sku).strip().upper() if not pd.isna(sku) else ""
    if sku_str in SKU_CANONICAL_DESC:
        return SKU_CANONICAL_DESC[sku_str]
    if pd.isna(raw_desc):
        return "Unknown Product"
    return " ".join(str(raw_desc).strip().split()).title()


def clean_transactions(raw_path: Path = RAW_PATH) -> dict[str, int]:
    """Run full cleaning pipeline, write outputs, and return reconciliation counts."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(raw_path, dtype=str, keep_default_na=False)
    total_raw_rows = len(raw_df)

    log_entries: list[dict[str, object]] = []
    excluded_parts: list[pd.DataFrame] = []

    working = raw_df.copy()

    # 1. Exact duplicate rows
    dup_mask = working.duplicated(keep="first")
    dup_count = int(dup_mask.sum())
    if dup_count > 0:
        dup_df = working.loc[dup_mask].copy()
        dup_df["exclusion_reason"] = "Exact duplicate row"
        excluded_parts.append(dup_df)
    working = working.loc[~dup_mask].copy()
    log_entries.append({
        "issue": "Exact duplicate rows",
        "rule_applied": "Kept first occurrence; quarantined exact duplicate rows to excluded_rows.csv",
        "rows_affected": dup_count,
    })

    # 2. Missing CustomerID
    missing_cid_mask = working["CustomerID"].str.strip().eq("")
    missing_cid_count = int(missing_cid_mask.sum())
    if missing_cid_count > 0:
        miss_df = working.loc[missing_cid_mask].copy()
        miss_df["exclusion_reason"] = "Missing CustomerID"
        excluded_parts.append(miss_df)
    working = working.loc[~missing_cid_mask].copy()
    log_entries.append({
        "issue": "Missing CustomerID",
        "rule_applied": "Quarantined transactions with blank CustomerID because RFM requires customer attribution",
        "rows_affected": missing_cid_count,
    })

    # 3. CustomerID format normalization (.0 suffix) and malformed IDs
    float_cid_mask = working["CustomerID"].str.strip().str.fullmatch(r"\d+\.0+")
    float_cid_count = int(float_cid_mask.sum())
    working["CustomerID_clean"] = working["CustomerID"].apply(parse_positive_customer_id)
    invalid_cid_mask = working["CustomerID_clean"].isna()
    invalid_cid_count = int(invalid_cid_mask.sum())
    if invalid_cid_count > 0:
        bad_cid_df = working.loc[invalid_cid_mask].drop(columns=["CustomerID_clean"]).copy()
        bad_cid_df["exclusion_reason"] = "Malformed or non-positive CustomerID"
        excluded_parts.append(bad_cid_df)
    working = working.loc[~invalid_cid_mask].copy()
    working["CustomerID"] = working["CustomerID_clean"].astype(int)
    working = working.drop(columns=["CustomerID_clean"])

    log_entries.append({
        "issue": "Float-formatted CustomerID (.0 suffix)",
        "rule_applied": "Stripped trailing .0 and converted valid numeric CustomerIDs to integer",
        "rows_affected": float_cid_count,
    })
    log_entries.append({
        "issue": "Invalid / malformed CustomerID",
        "rule_applied": "Quarantined non-numeric or non-positive CustomerID records to excluded_rows.csv",
        "rows_affected": invalid_cid_count,
    })

    # 4. Invalid InvoiceDate
    parsed_dates = pd.to_datetime(working["InvoiceDate"].str.strip(), format="%Y-%m-%d %H:%M:%S", errors="coerce")
    invalid_date_mask = parsed_dates.isna()
    invalid_date_count = int(invalid_date_mask.sum())
    if invalid_date_count > 0:
        bad_dt_df = working.loc[invalid_date_mask].copy()
        bad_dt_df["exclusion_reason"] = "Invalid InvoiceDate"
        excluded_parts.append(bad_dt_df)
    working = working.loc[~invalid_date_mask].copy()
    working["InvoiceDate"] = parsed_dates.loc[~invalid_date_mask]
    log_entries.append({
        "issue": "Invalid InvoiceDate",
        "rule_applied": "Quarantined unparseable or blank InvoiceDate records to excluded_rows.csv",
        "rows_affected": invalid_date_count,
    })

    # 5. Numeric Quantity and UnitPrice validation (UnitPrice <= 0)
    working["Quantity"] = pd.to_numeric(working["Quantity"], errors="coerce")
    working["UnitPrice"] = pd.to_numeric(working["UnitPrice"], errors="coerce")
    invalid_price_mask = working["UnitPrice"].isna() | (working["UnitPrice"] <= 0)
    invalid_price_count = int(invalid_price_mask.sum())
    if invalid_price_count > 0:
        bad_price_df = working.loc[invalid_price_mask].copy()
        bad_price_df["exclusion_reason"] = "Invalid or non-positive UnitPrice"
        excluded_parts.append(bad_price_df)
    working = working.loc[~invalid_price_mask].copy()
    log_entries.append({
        "issue": "Zero or negative UnitPrice",
        "rule_applied": "Quarantined rows with missing or non-positive UnitPrice (<= 0) to excluded_rows.csv",
        "rows_affected": invalid_price_count,
    })

    # Zero or unparseable quantity check
    invalid_qty_mask = working["Quantity"].isna() | (working["Quantity"] == 0)
    invalid_qty_count = int(invalid_qty_mask.sum())
    if invalid_qty_count > 0:
        bad_qty_df = working.loc[invalid_qty_mask].copy()
        bad_qty_df["exclusion_reason"] = "Zero or invalid Quantity"
        excluded_parts.append(bad_qty_df)
    working = working.loc[~invalid_qty_mask].copy()
    working["Quantity"] = working["Quantity"].astype(int)
    log_entries.append({
        "issue": "Zero or invalid Quantity",
        "rule_applied": "Quarantined rows with missing or zero Quantity to excluded_rows.csv",
        "rows_affected": invalid_qty_count,
    })

    # 6. Standardize text fields (Description, Country, InvoiceNo, StockCode)
    working["InvoiceNo"] = working["InvoiceNo"].str.strip()
    working["StockCode"] = working["StockCode"].str.strip().str.upper()

    orig_desc = working["Description"].copy()
    working["Description"] = [
        standardize_description(sku, desc)
        for sku, desc in zip(working["StockCode"], working["Description"])
    ]
    desc_changed = int((orig_desc != working["Description"]).sum())

    orig_country = working["Country"].copy()
    working["Country"] = working["Country"].apply(standardize_country)
    country_changed = int((orig_country != working["Country"]).sum())

    log_entries.append({
        "issue": "Inconsistent product Description text",
        "rule_applied": "Trimmed whitespace and standardized product description casing via SKU canonical map",
        "rows_affected": desc_changed,
    })
    log_entries.append({
        "issue": "Inconsistent Country text",
        "rule_applied": "Trimmed whitespace and mapped aliases (e.g., 'UK', ' united kingdom ') to canonical country names",
        "rows_affected": country_changed,
    })

    # Compute LineTotal
    working["LineTotal"] = (working["Quantity"] * working["UnitPrice"]).round(2)

    # 7. Separate Refunds / Cancellations from Valid Purchases
    refund_mask = working["InvoiceNo"].str.upper().str.startswith("C") | (working["Quantity"] < 0)
    refunds_df = working.loc[refund_mask].copy()
    clean_df = working.loc[~refund_mask].copy()
    clean_df["InvoiceYearMonth"] = clean_df["InvoiceDate"].dt.strftime("%Y-%m")

    refund_count = int(len(refunds_df))
    log_entries.append({
        "issue": "Refund / cancellation transactions",
        "rule_applied": "Separated InvoiceNo starting with 'C' or Quantity < 0 into refunds.csv for net spend audit",
        "rows_affected": refund_count,
    })

    # Order columns cleanly
    clean_cols = [
        "InvoiceNo", "StockCode", "Description", "Quantity",
        "InvoiceDate", "InvoiceYearMonth", "UnitPrice", "CustomerID",
        "Country", "LineTotal",
    ]
    refund_cols = [
        "InvoiceNo", "StockCode", "Description", "Quantity",
        "InvoiceDate", "UnitPrice", "CustomerID", "Country", "LineTotal",
    ]

    clean_df = clean_df[clean_cols].sort_values(["InvoiceDate", "InvoiceNo", "StockCode"]).reset_index(drop=True)
    refunds_df = refunds_df[refund_cols].sort_values(["InvoiceDate", "InvoiceNo", "StockCode"]).reset_index(drop=True)

    if excluded_parts:
        excluded_df = pd.concat(excluded_parts, ignore_index=True)
    else:
        excluded_df = pd.DataFrame(columns=list(raw_df.columns) + ["exclusion_reason"])

    clean_df.to_csv(PROCESSED_DIR / "cleaned_transactions.csv", index=False)
    refunds_df.to_csv(PROCESSED_DIR / "refunds.csv", index=False)
    excluded_df.to_csv(PROCESSED_DIR / "excluded_rows.csv", index=False)

    log_df = pd.DataFrame(log_entries)
    log_df.to_csv(OUTPUTS_DIR / "data_quality_log.csv", index=False)

    reconciled_total = len(clean_df) + len(refunds_df) + len(excluded_df)
    if reconciled_total != total_raw_rows:
        raise AssertionError(
            f"Row reconciliation mismatch: raw={total_raw_rows}, accounted={reconciled_total}"
        )

    return {
        "total_raw_rows": total_raw_rows,
        "cleaned_purchase_rows": len(clean_df),
        "refund_rows": len(refunds_df),
        "excluded_rows": len(excluded_df),
        "reconciled_total": reconciled_total,
        "unique_valid_customers": int(clean_df["CustomerID"].nunique()),
        "gross_purchase_revenue": round(float(clean_df["LineTotal"].sum()), 2),
        "total_refund_value": round(float(abs(refunds_df["LineTotal"].sum())), 2),
    }


if __name__ == "__main__":
    stats = clean_transactions()
    print("Data cleaning completed successfully:")
    for k, v in stats.items():
        print(f"  {k}: {v}")
