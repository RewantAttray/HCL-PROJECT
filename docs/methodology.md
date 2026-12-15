# P9: RFM Methodology & Edge-Case Handling

**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Analysis / Reference Date Definition
- **Reference Date:** `2025-12-31` — defined deterministically as `max(valid Purchase InvoiceDate normalized to midnight) + 1 day` (`2025-12-30 + 1 day`).
- Normalizing transaction dates to midnight (`YYYY-MM-DD`) ensures `Recency = (ReferenceDate - LastPurchaseDate).days` is an exact calendar-day integer (`>= 1`) matching Python, SQL (`DATE(MAX(invoice_timestamp))`), and Excel (`=ReferenceDate - LastPurchaseDate`) identically.

---

## 2. RFM Metric Definitions
- **Recency (`R`):** Days elapsed since the customer's most recent **valid purchase** invoice (`PURCHASE` rows only; refunds do not refresh recency).
- **Frequency (`F`):** Count of distinct valid purchase `InvoiceNo` values (`>= 1`).
- **Monetary (`M`):** Net customer spend: `MAX(0.00, GrossMonetary - RefundAmount)`, where `GrossMonetary` sums valid purchases and `RefundAmount` sums absolute values of separated `refunds.csv` lines.

---

## 3. Scoring Rules (1–5 Scale) & Tie Handling

| Metric | Score 5 | Score 4 | Score 3 | Score 2 | Score 1 |
|---|---:|---:|---:|---:|---:|
| **Recency (days)** | `<= 16` | `17 – 33` | `34 – 62` | `63 – 218` | `> 218` |
| **Frequency (orders)** | `>= 7` | `5 – 6` | `3 – 4` | `2` | `1` |
| **Monetary (£ net)** | `>= 1,950` | `1,075 – 1,949.99` | `480 – 1,074.99` | `225 – 479.99` | `< 225` |

### Why Explicit Quintile-Aligned Thresholds?
1. **Tied RFM Scores:** Customers with identical `(R, F, M)` values always receive identical `(R_Score, F_Score, M_Score)` and identical segment assignments (unlike `pd.qcut(..., rank(method='first'))`, which can split tied customers across adjacent bins by row order).
2. **Single-Order Customers (`Frequency = 1`):** All 247 single-order buyers deterministically receive `F_Score = 1` without `qcut` duplicate-bin errors.
3. **Cross-Tool Parity:** Python (`src/rfm_calculation.py`), SQL (`CASE WHEN` in `src/run_sql.py`), Power BI DAX, and Excel formulas (`IF` / `IFS`) produce **100% identical scores**.

---

## 4. Six Mutually Exclusive Customer Segments

| Priority | Segment | Exact Scoring Rule | Business Strategy |
|---:|---|---|---|
| 1 | **Champions** | `R >= 4 AND F >= 4 AND M >= 4` | VIP rewards, early access, referral advocacy |
| 2 | **Loyal Customers** | `R >= 3 AND F >= 3` (excl. Champions) | Tiered loyalty perks and bundle upsells |
| 3 | **Potential Loyalists** | `R >= 3 AND F = 2` | Targeted cross-sell and 3rd-order incentives |
| 4 | **New / Single-Order Customers** | `R >= 3 AND F = 1` | Onboarding nurture and 2nd-order welcome coupon |
| 5 | **At Risk** | `R <= 2 AND (F >= 3 OR M >= 3)` | Personalized win-back campaign and reactivation offer |
| 6 | **Hibernating / Lost** | `R <= 2 AND F <= 2 AND M <= 2` | Low-cost automated re-engagement or suppression |

Every `(R, F, M)` combination in `{1..5}^3` maps to **exactly one** segment. In summary outputs (`summarize_segments()` and SQL `LEFT JOIN dim_rfm_segment`), all six segment names are explicitly preserved via `.reindex(ALL_SEGMENTS)` so empty segments display `0` customers and `0.00` revenue cleanly.
