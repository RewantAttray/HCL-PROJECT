# P15: Validation & Test Report — Customer Segmentation Using RFM Analysis

**Test Suite:** `tests/test_rfm.py`  
**Results Log:** `data/outputs/test_results.csv`  
**Excel Audit:** `excel/rfm_analysis.xlsx` (`Validation` sheet)  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Automated QA & Reconciliation Results (`13 / 13 PASS`)

| Test ID | Test Case | Status | Verified Result |
|---|---|---|---|
| **TC01** | Missing values logged & clean tables null-free | **PASS** | `260` missing `CustomerID` rows logged; `0` nulls in clean/RFM tables |
| **TC02** | Duplicate rows quarantined & unique `CustomerID`s | **PASS** | `180` exact duplicate rows quarantined; `850` unique customers |
| **TC03** | Invalid dates logged & valid dates parsed | **PASS** | `35` invalid date rows logged; `7,894` valid dates parsed |
| **TC04** | Invalid/negative prices logged & `Monetary >= 0` | **PASS** | `50` zero/negative `UnitPrice` rows quarantined; all clean prices `> 0` |
| **TC05** | Zero silent drops (`raw = clean + refunds + excluded`) | **PASS** | `8,624 = 7,894 + 160 + 570` exact 1:1 row reconciliation |
| **TC06** | Single-order customers (`F = 1`) retained & scored | **PASS** | All `247` single-order buyers retained with `F_Score = 1` & valid segments |
| **TC07** | Refund transactions separated & reconciled | **PASS** | `160` refund lines (`£9,239.44`) reconciled across `141` customers |
| **TC08** | Tied RFM scores deterministic | **PASS** | Tied cohort (`10841–10850`) receives identical `221` score & segment |
| **TC09** | Empty customer segments preserved | **PASS** | Simulated filter with `0` Champions & At Risk returns `0` count / `£0.00` |
| **TC10** | Malformed/invalid `CustomerID`s quarantined | **PASS** | `45` malformed IDs logged; all clean/RFM IDs are positive integers |
| **TC11** | Segment assignment completeness & revenue sum | **PASS** | `850 / 850` customers in 1 of 6 segments; `£1,040,403.78` exact sum |
| **TC12** | Python, SQLite, and Power BI source reconciliation | **PASS** | `0` orphan FKs; exact `850` customers & `£1,040,403.78` across all 3 |
| **TC13** | 20-customer manual audit & Excel workbook check | **PASS** | Excel `Validation!B26 = 20` matches; `KPI Summary` = `850` / `£1,040,403.78` |

---

## 2. Official 20-Customer Manual Verification Record (`Reference Date = 2025-12-31`)

All 20 sample customers—covering all 6 segments, single-order buyers, refund deductions, and tied scores—were verified using independent Excel formulas (`Validation` sheet in `excel/rfm_analysis.xlsx`) against Python/SQL outputs:

| CustomerID | Last Purchase | Recency | Frequency | Net Monetary (£) | R | F | M | Manual RFM / Segment | Program RFM / Segment | Match Status |
|---:|---|---:|---:|---:|---:|---:|---:|---|---|---|
| 10001 | 2025-12-14 | 17 | 6 | 2,931.64 | 4 | 4 | 5 | `445` / Champions | `445` / Champions | **MATCH** |
| 10002 | 2025-12-15 | 16 | 7 | 3,574.87 | 5 | 5 | 5 | `555` / Champions | `555` / Champions | **MATCH** |
| 10003 | 2025-12-18 | 13 | 9 | 3,956.11 | 5 | 5 | 5 | `555` / Champions | `555` / Champions | **MATCH** |
| 10009 | 2025-11-26 | 35 | 6 | 3,639.42 | 3 | 4 | 5 | `345` / Loyal Customers | `345` / Loyal Customers | **MATCH** |
| 10011 | 2025-12-26 | 5 | 10 | 4,522.10 | 5 | 5 | 5 | `555` / Champions | `555` / Champions | **MATCH** |
| 10013 | 2025-11-25 | 36 | 10 | 3,565.73 | 3 | 5 | 5 | `355` / Loyal Customers | `355` / Loyal Customers | **MATCH** |
| 10018 | 2025-10-25 | 67 | 12 | 5,851.34 | 2 | 5 | 5 | `255` / At Risk | `255` / At Risk | **MATCH** |
| 10032 | 2025-10-04 | 88 | 6 | 1,858.68 | 2 | 4 | 4 | `244` / At Risk | `244` / At Risk | **MATCH** |
| 10281 | 2025-12-29 | 2 | 2 | 225.98 | 5 | 2 | 2 | `522` / Potential Loyalists | `522` / Potential Loyalists | **MATCH** |
| 10286 | 2025-11-13 | 48 | 2 | 442.48 | 3 | 2 | 2 | `322` / Potential Loyalists | `322` / Potential Loyalists | **MATCH** |
| 10287 | 2025-10-28 | 64 | 2 | 411.92 | 2 | 2 | 2 | `222` / Hibernating / Lost | `222` / Hibernating / Lost | **MATCH** |
| 10291 | 2025-10-15 | 77 | 2 | 369.25 | 2 | 2 | 2 | `222` / Hibernating / Lost | `222` / Hibernating / Lost | **MATCH** |
| 10451 | 2025-11-29 | 32 | 1 | 114.21 | 4 | 1 | 1 | `411` / New / Single-Order Customers | `411` / New / Single-Order Customers | **MATCH** |
| 10452 | 2025-11-23 | 38 | 1 | 194.00 | 3 | 1 | 1 | `311` / New / Single-Order Customers | `311` / New / Single-Order Customers | **MATCH** |
| 10834 | 2025-02-01 | 333 | 1 | 197.99 | 1 | 1 | 1 | `111` / Hibernating / Lost | `111` / Hibernating / Lost | **MATCH** |
| 10838 | 2025-02-08 | 326 | 1 | 256.25 | 1 | 1 | 2 | `112` / Hibernating / Lost | `112` / Hibernating / Lost | **MATCH** |
| 10839 | 2025-01-16 | 349 | 1 | 86.97 | 1 | 1 | 1 | `111` / Hibernating / Lost | `111` / Hibernating / Lost | **MATCH** |
| 10841 | 2025-10-29 | 63 | 2 | 112.00 | 2 | 2 | 1 | `221` / Hibernating / Lost | `221` / Hibernating / Lost | **MATCH** |
| 10842 | 2025-10-29 | 63 | 2 | 112.00 | 2 | 2 | 1 | `221` / Hibernating / Lost | `221` / Hibernating / Lost | **MATCH** |
| 10843 | 2025-10-29 | 63 | 2 | 112.00 | 2 | 2 | 1 | `221` / Hibernating / Lost | `221` / Hibernating / Lost | **MATCH** |

*Note: Customers `10001`, `10011`, and `10018` verify refund deductions (`£144.00`, `£126.00`, `£183.25`); `10451–10839` verify single-order buyers; `10841–10843` verify identical scores/segments on tied RFM values.*
