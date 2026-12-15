"""RFM Metric Calculation and Tie-Safe Scoring Engine (P9).

Reads cleaned purchases and refund audit records, computes customer-level Recency,
Frequency, and Net Monetary metrics relative to an explicit reference date
(max purchase date normalized + 1 day), and assigns deterministic 1-5 R, F, M
scores that handle single-order buyers, refunds, and tied values identically to SQL
and Excel formulas.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUTS_DIR = BASE_DIR / "data" / "outputs"


def score_recency(days: int) -> int:
    """Assign 1-5 Recency score (5 = most recent, 1 = least recent)."""
    if days <= 16:
        return 5
    if days <= 33:
        return 4
    if days <= 62:
        return 3
    if days <= 218:
        return 2
    return 1


def score_frequency(orders: int) -> int:
    """Assign 1-5 Frequency score (1 = single-order customer, 5 = 7+ orders)."""
    if orders >= 7:
        return 5
    if orders >= 5:
        return 4
    if orders >= 3:
        return 3
    if orders == 2:
        return 2
    return 1


def score_monetary(net_spend: float) -> int:
    """Assign 1-5 Monetary score based on net spend thresholds (GBP)."""
    if net_spend >= 1950.0:
        return 5
    if net_spend >= 1075.0:
        return 4
    if net_spend >= 480.0:
        return 3
    if net_spend >= 225.0:
        return 2
    return 1


def compute_rfm_table(
    clean_df: pd.DataFrame,
    refunds_df: pd.DataFrame,
    reference_date: pd.Timestamp | None = None,
) -> tuple[pd.DataFrame, pd.Timestamp]:
    """Compute customer-level RFM metrics and deterministic 1-5 scores."""
    clean = clean_df.copy()
    clean["InvoiceDate"] = pd.to_datetime(clean["InvoiceDate"])

    if reference_date is None:
        reference_date = clean["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)

    # Primary country per customer (mode)
    country_mode = (
        clean.groupby("CustomerID")["Country"]
        .agg(lambda s: s.mode().iloc[0])
        .rename("Country")
    )

    purchase_agg = clean.groupby("CustomerID").agg(
        LastPurchaseTimestamp=("InvoiceDate", "max"),
        Frequency=("InvoiceNo", "nunique"),
        GrossMonetary=("LineTotal", "sum"),
    )
    purchase_agg["LastPurchaseDate"] = purchase_agg["LastPurchaseTimestamp"].dt.normalize()
    purchase_agg["Recency"] = (reference_date - purchase_agg["LastPurchaseDate"]).dt.days.astype(int)
    purchase_agg["GrossMonetary"] = purchase_agg["GrossMonetary"].round(2)

    if len(refunds_df) > 0:
        refund_agg = refunds_df.groupby("CustomerID").agg(
            RefundAmount=("LineTotal", lambda s: round(float(abs(s.sum())), 2)),
            RefundCount=("InvoiceNo", "nunique"),
        )
    else:
        refund_agg = pd.DataFrame(columns=["RefundAmount", "RefundCount"])

    rfm = purchase_agg.join(country_mode).join(refund_agg, how="left")
    rfm["RefundAmount"] = rfm["RefundAmount"].fillna(0.0).round(2)
    rfm["RefundCount"] = rfm["RefundCount"].fillna(0).astype(int)
    # Net Monetary floored at 0.00 so full-order refunds cannot create negative customer spend
    rfm["Monetary"] = (rfm["GrossMonetary"] - rfm["RefundAmount"]).clip(lower=0.0).round(2)
    rfm["IsSingleOrder"] = (rfm["Frequency"] == 1).astype(int)

    rfm["R_Score"] = rfm["Recency"].apply(score_recency)
    rfm["F_Score"] = rfm["Frequency"].apply(score_frequency)
    rfm["M_Score"] = rfm["Monetary"].apply(score_monetary)
    rfm["RFM_Code"] = (
        rfm["R_Score"].astype(str) + rfm["F_Score"].astype(str) + rfm["M_Score"].astype(str)
    )
    rfm["RFM_Total"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

    rfm = rfm.reset_index()
    rfm["LastPurchaseDate"] = rfm["LastPurchaseDate"].dt.strftime("%Y-%m-%d")
    ordered_cols = [
        "CustomerID", "Country", "LastPurchaseDate", "Recency", "Frequency",
        "GrossMonetary", "RefundAmount", "RefundCount", "Monetary", "IsSingleOrder",
        "R_Score", "F_Score", "M_Score", "RFM_Code", "RFM_Total",
    ]
    return rfm[ordered_cols].sort_values("CustomerID").reset_index(drop=True), reference_date


if __name__ == "__main__":
    c_df = pd.read_csv(PROCESSED_DIR / "cleaned_transactions.csv")
    r_df = pd.read_csv(PROCESSED_DIR / "refunds.csv")
    rfm_df, ref_dt = compute_rfm_table(c_df, r_df)
    print(f"Computed RFM for {len(rfm_df)} customers (Reference Date = {ref_dt.strftime('%Y-%m-%d')})")
