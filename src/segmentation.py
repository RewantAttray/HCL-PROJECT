"""Customer Segmentation, KPI Export, and Exploratory/RFM Chart Generator (P9).

Assigns every customer to exactly one of six mutually exclusive RFM segments,
preserves empty segments explicitly in summary tables, exports `rfm_customers.csv`,
`segment_summary.csv`, `manual_verification_20.csv`, `reports/kpis.json`, and
saves four clean PNG visualisations under `reports/figures/`.
"""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from rfm_calculation import compute_rfm_table

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUTS_DIR = BASE_DIR / "data" / "outputs"
REPORTS_DIR = BASE_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

ALL_SEGMENTS = [
    "Champions",
    "Loyal Customers",
    "Potential Loyalists",
    "New / Single-Order Customers",
    "At Risk",
    "Hibernating / Lost",
]

SEGMENT_PALETTE = {
    "Champions": "#1B4F72",
    "Loyal Customers": "#2E86AB",
    "Potential Loyalists": "#52B788",
    "New / Single-Order Customers": "#F4A261",
    "At Risk": "#E76F51",
    "Hibernating / Lost": "#6C757D",
}


def assign_segment(r_score: int, f_score: int, m_score: int) -> str:
    """Map (R, F, M) scores to one of six mutually exclusive segments."""
    if r_score >= 4 and f_score >= 4 and m_score >= 4:
        return "Champions"
    if r_score >= 3 and f_score >= 3:
        return "Loyal Customers"
    if r_score >= 3 and f_score == 2:
        return "Potential Loyalists"
    if r_score >= 3 and f_score == 1:
        return "New / Single-Order Customers"
    if r_score <= 2 and (f_score >= 3 or m_score >= 3):
        return "At Risk"
    return "Hibernating / Lost"


def summarize_segments(rfm_segmented: pd.DataFrame) -> pd.DataFrame:
    """Summarize customer count and net revenue across all 6 segments, preserving empty segments."""
    total_customers = len(rfm_segmented)
    total_revenue = float(rfm_segmented["Monetary"].sum())

    if len(rfm_segmented) > 0:
        grouped = rfm_segmented.groupby("Segment", observed=False).agg(
            CustomerCount=("CustomerID", "count"),
            TotalRevenue=("Monetary", "sum"),
            AvgRecency=("Recency", "mean"),
            AvgFrequency=("Frequency", "mean"),
            AvgMonetary=("Monetary", "mean"),
        )
    else:
        grouped = pd.DataFrame(
            columns=["CustomerCount", "TotalRevenue", "AvgRecency", "AvgFrequency", "AvgMonetary"]
        )

    # Reindex ensures empty segments appear cleanly with 0 counts and 0.00 revenue
    summary = grouped.reindex(ALL_SEGMENTS).fillna(0.0).reset_index()
    summary = summary.rename(columns={"index": "Segment"})
    summary["CustomerCount"] = summary["CustomerCount"].astype(int)
    summary["TotalRevenue"] = summary["TotalRevenue"].round(2)
    summary["AvgRecency"] = summary["AvgRecency"].round(2)
    summary["AvgFrequency"] = summary["AvgFrequency"].round(2)
    summary["AvgMonetary"] = summary["AvgMonetary"].round(2)
    summary["CustomerSharePct"] = (
        (100.0 * summary["CustomerCount"] / total_customers).round(2) if total_customers > 0 else 0.0
    )
    summary["RevenueSharePct"] = (
        (100.0 * summary["TotalRevenue"] / total_revenue).round(2) if total_revenue > 0 else 0.0
    )

    cols = [
        "Segment", "CustomerCount", "CustomerSharePct",
        "TotalRevenue", "RevenueSharePct",
        "AvgRecency", "AvgFrequency", "AvgMonetary",
    ]
    return summary[cols]


def select_20_sample_customers(rfm_segmented: pd.DataFrame) -> pd.DataFrame:
    """Select 20 representative customers covering all segments, 1-order buyers, refunds, and ties."""
    chosen_ids: list[int] = []
    # Pick 2-3 from each segment plus explicit edge cases (refund, single-order, tied cohort)
    for seg in ALL_SEGMENTS:
        seg_ids = rfm_segmented.loc[rfm_segmented["Segment"] == seg, "CustomerID"].head(2).tolist()
        chosen_ids.extend(seg_ids)

    # Ensure refund-affected customers are included
    refund_ids = rfm_segmented.loc[rfm_segmented["RefundCount"] > 0, "CustomerID"].head(3).tolist()
    # Ensure tied-cohort customers (10841-10850) are represented
    tied_ids = rfm_segmented.loc[rfm_segmented["CustomerID"].between(10841, 10850), "CustomerID"].head(3).tolist()
    # Ensure single-order customers
    single_ids = rfm_segmented.loc[rfm_segmented["IsSingleOrder"] == 1, "CustomerID"].tail(3).tolist()

    for cid in refund_ids + tied_ids + single_ids:
        if cid not in chosen_ids and len(chosen_ids) < 20:
            chosen_ids.append(cid)

    # Top up to exactly 20 if needed
    for cid in rfm_segmented["CustomerID"].tolist():
        if cid not in chosen_ids and len(chosen_ids) < 20:
            chosen_ids.append(cid)

    sample = rfm_segmented[rfm_segmented["CustomerID"].isin(chosen_ids[:20])].copy()
    return sample.sort_values("CustomerID").reset_index(drop=True)


def generate_charts(
    clean_df: pd.DataFrame,
    refunds_df: pd.DataFrame,
    rfm_df: pd.DataFrame,
    summary_df: pd.DataFrame,
) -> list[str]:
    """Create 4 publication-grade PNG charts with clean restrained typography."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({"axes.edgecolor": "#CCCCCC", "axes.linewidth": 0.8})

    saved_files: list[str] = []

    # Chart 1: Monthly Gross Purchase Revenue vs Refunds
    clean_m = clean_df.groupby("InvoiceYearMonth")["LineTotal"].sum().rename("GrossPurchase")
    ref_tmp = refunds_df.copy()
    ref_tmp["InvoiceYearMonth"] = pd.to_datetime(ref_tmp["InvoiceDate"]).dt.strftime("%Y-%m")
    ref_m = ref_tmp.groupby("InvoiceYearMonth")["LineTotal"].sum().abs().rename("RefundValue")
    monthly = pd.concat([clean_m, ref_m], axis=1).fillna(0.0).sort_index()

    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(monthly.index, monthly["GrossPurchase"], marker="o", linewidth=2.4, color="#1B4F72", label="Gross Purchases (£)")
    ax.bar(monthly.index, monthly["RefundValue"], alpha=0.65, color="#E76F51", label="Refunds (£)")
    ax.set_title("Monthly Gross Purchase Revenue and Refund Impact (2025)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Month (YYYY-MM)")
    ax.set_ylabel("Amount (GBP £)")
    ax.tick_params(axis="x", rotation=45)
    ax.legend(frameon=True)
    fig.tight_layout()
    p1 = FIGURES_DIR / "fig1_monthly_revenue_trend.png"
    fig.savefig(p1, dpi=200)
    plt.close(fig)
    saved_files.append(str(p1))

    # Chart 2: Segment Size (Customers) and Net Revenue Contribution
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2))
    colors = [SEGMENT_PALETTE[s] for s in summary_df["Segment"]]

    bars1 = axes[0].barh(summary_df["Segment"], summary_df["CustomerCount"], color=colors)
    axes[0].invert_yaxis()
    axes[0].set_title("Customer Count by RFM Segment", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Number of Customers")
    for bar, pct in zip(bars1, summary_df["CustomerSharePct"]):
        w = bar.get_width()
        axes[0].text(w + 2, bar.get_y() + bar.get_height() / 2, f"{int(w)} ({pct:.1f}%)", va="center", fontsize=9)
    axes[0].set_xlim(0, max(summary_df["CustomerCount"]) * 1.25)

    bars2 = axes[1].barh(summary_df["Segment"], summary_df["TotalRevenue"], color=colors)
    axes[1].invert_yaxis()
    axes[1].set_title("Net Revenue by RFM Segment (£)", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Net Revenue (GBP £)")
    for bar, pct in zip(bars2, summary_df["RevenueSharePct"]):
        w = bar.get_width()
        axes[1].text(w + 4000, bar.get_y() + bar.get_height() / 2, f"£{w:,.0f} ({pct:.1f}%)", va="center", fontsize=9)
    axes[1].set_xlim(0, max(summary_df["TotalRevenue"]) * 1.32)

    fig.suptitle("RFM Segment Size vs. Revenue Concentration", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    p2 = FIGURES_DIR / "fig2_segment_size_and_revenue.png"
    fig.savefig(p2, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved_files.append(str(p2))

    # Chart 3: Average R, F, M Profile Across Segments
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6))
    metrics = [
        ("AvgRecency", "Average Recency (Days)", "Lower = More Recent"),
        ("AvgFrequency", "Average Frequency (Orders)", "Higher = More Loyal"),
        ("AvgMonetary", "Average Net Monetary (£)", "Higher = Higher Value"),
    ]
    for ax, (col, title, subtitle) in zip(axes, metrics):
        ax.bar(range(len(summary_df)), summary_df[col], color=colors)
        ax.set_xticks(range(len(summary_df)))
        ax.set_xticklabels(summary_df["Segment"], rotation=32, ha="right", fontsize=8.5)
        ax.set_title(f"{title}\n({subtitle})", fontsize=10.5, fontweight="bold")
        ax.set_ylabel(col)
    fig.tight_layout()
    p3 = FIGURES_DIR / "fig3_rfm_comparison_by_segment.png"
    fig.savefig(p3, dpi=200)
    plt.close(fig)
    saved_files.append(str(p3))

    # Chart 4: Country Net Revenue & Single-Order vs Repeat Buyers
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    country_rev = rfm_df.groupby("Country")["Monetary"].sum().sort_values(ascending=True)
    axes[0].barh(country_rev.index, country_rev.values, color="#2E86AB")
    axes[0].set_title("Net Revenue by Country (£)", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Net Revenue (GBP £)")
    for idx, val in enumerate(country_rev.values):
        axes[0].text(val + 5000, idx, f"£{val:,.0f}", va="center", fontsize=8.5)
    axes[0].set_xlim(0, country_rev.max() * 1.24)

    buyer_split = rfm_df.groupby("IsSingleOrder").agg(
        Customers=("CustomerID", "count"),
        Revenue=("Monetary", "sum"),
    )
    labels = ["Repeat Buyers (F >= 2)", "Single-Order (F = 1)"]
    rev_vals = [buyer_split.loc[0, "Revenue"], buyer_split.loc[1, "Revenue"]]
    cust_vals = [buyer_split.loc[0, "Customers"], buyer_split.loc[1, "Customers"]]
    x = [0, 1]
    bars = axes[1].bar(x, rev_vals, color=["#1B4F72", "#F4A261"], width=0.52)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels)
    axes[1].set_title("Single-Order vs. Repeat Buyer Revenue (£)", fontsize=12, fontweight="bold")
    axes[1].set_ylabel("Net Revenue (GBP £)")
    for bar, c_cnt, r_val in zip(bars, cust_vals, rev_vals):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            r_val + 15000,
            f"£{r_val:,.0f}\n({c_cnt} customers)",
            ha="center",
            fontsize=9,
        )
    axes[1].set_ylim(0, max(rev_vals) * 1.18)

    fig.tight_layout()
    p4 = FIGURES_DIR / "fig4_country_and_order_frequency.png"
    fig.savefig(p4, dpi=200)
    plt.close(fig)
    saved_files.append(str(p4))

    return saved_files


def run_segmentation_pipeline() -> dict[str, object]:
    """Execute RFM calculation, segmentation, KPI generation, and charting."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    clean_df = pd.read_csv(PROCESSED_DIR / "cleaned_transactions.csv", parse_dates=["InvoiceDate"])
    refunds_df = pd.read_csv(PROCESSED_DIR / "refunds.csv", parse_dates=["InvoiceDate"])

    rfm_df, ref_date = compute_rfm_table(clean_df, refunds_df)
    rfm_df["Segment"] = [
        assign_segment(r, f, m)
        for r, f, m in zip(rfm_df["R_Score"], rfm_df["F_Score"], rfm_df["M_Score"])
    ]

    summary_df = summarize_segments(rfm_df)
    sample20_df = select_20_sample_customers(rfm_df)

    rfm_df.to_csv(OUTPUTS_DIR / "rfm_customers.csv", index=False)
    summary_df.to_csv(OUTPUTS_DIR / "segment_summary.csv", index=False)
    sample20_df.to_csv(OUTPUTS_DIR / "manual_verification_20.csv", index=False)

    # Assumption: Reference Date = max(valid InvoiceDate normalized) + 1 day (2025-12-31)
    kpis = {
        "reference_date": ref_date.strftime("%Y-%m-%d"),
        "total_customers": int(len(rfm_df)),
        "total_segments": int(len(ALL_SEGMENTS)),
        "total_gross_revenue": round(float(rfm_df["GrossMonetary"].sum()), 2),
        "total_refund_amount": round(float(rfm_df["RefundAmount"].sum()), 2),
        "total_net_revenue": round(float(rfm_df["Monetary"].sum()), 2),
        "avg_recency_days": round(float(rfm_df["Recency"].mean()), 2),
        "avg_frequency_orders": round(float(rfm_df["Frequency"].mean()), 2),
        "avg_net_monetary": round(float(rfm_df["Monetary"].mean()), 2),
        "single_order_customers": int(rfm_df["IsSingleOrder"].sum()),
        "single_order_pct": round(100.0 * float(rfm_df["IsSingleOrder"].mean()), 2),
        "customers_with_refunds": int((rfm_df["RefundCount"] > 0).sum()),
        "top_segment_by_revenue": str(summary_df.sort_values("TotalRevenue", ascending=False).iloc[0]["Segment"]),
        "largest_segment_by_customers": str(summary_df.sort_values("CustomerCount", ascending=False).iloc[0]["Segment"]),
    }

    with (REPORTS_DIR / "kpis.json").open("w", encoding="utf-8") as fh:
        json.dump(kpis, fh, indent=2)

    charts = generate_charts(clean_df, refunds_df, rfm_df, summary_df)
    return {"kpis": kpis, "charts": charts}


if __name__ == "__main__":
    res = run_segmentation_pipeline()
    print("RFM Segmentation & Charting completed:")
    print(json.dumps(res["kpis"], indent=2))
    print("Saved charts:", res["charts"])
