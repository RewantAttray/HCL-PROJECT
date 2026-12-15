# P6: Data Quality Report — Customer Segmentation Using RFM Analysis

**Script:** `src/data_cleaning.py`  
**Audit Log:** `data/outputs/data_quality_log.csv`  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Row Reconciliation Summary

Every single raw record in `data/raw/retail_transactions_raw.csv` is explicitly accounted for across the three processed outputs. **Zero rows are silently discarded.**

| Dataset / Output File | Row Count | Share of Raw | Purpose |
|---|---:|---:|---|
| **Raw Input (`retail_transactions_raw.csv`)** | **8,624** | **100.00%** | Unmodified source transaction lines |
| Clean Valid Purchases (`cleaned_transactions.csv`) | 7,894 | 91.54% | Valid positive-spend customer purchase lines |
| Refund / Cancellation Lines (`refunds.csv`) | 160 | 1.86% | Customer-attributed returns (`C...` / `Quantity < 0`) |
| Quarantined Anomalies (`excluded_rows.csv`) | 570 | 6.61% | Duplicates and unattributable/invalid records with `exclusion_reason` |
| **Total Reconciled (`7,894 + 160 + 570`)** | **8,624** | **100.00%** | **Exact 1:1 row reconciliation verified** |

---

## 2. Data-Quality Issues & Applied Rules

| Issue Detected | Rule Applied | Rows Affected | Disposition |
|---|---|---:|---|
| **Exact duplicate rows** | Kept first occurrence; quarantined exact duplicate rows to `excluded_rows.csv` | 180 | Quarantined |
| **Missing `CustomerID`** | Quarantined transactions with blank `CustomerID` because RFM requires customer attribution | 260 | Quarantined |
| **Float-formatted `CustomerID` (`.0` suffix)** | Stripped trailing `.0` and converted valid numeric `CustomerID`s to integer | 248 | Standardized in-place |
| **Invalid / malformed `CustomerID`** | Quarantined non-numeric or non-positive `CustomerID` records to `excluded_rows.csv` | 45 | Quarantined |
| **Invalid `InvoiceDate`** | Quarantined unparseable or blank `InvoiceDate` records to `excluded_rows.csv` | 35 | Quarantined |
| **Zero or negative `UnitPrice`** | Quarantined rows with missing or non-positive `UnitPrice (<= 0)` to `excluded_rows.csv` | 50 | Quarantined |
| **Zero or invalid `Quantity`** | Quarantined rows with missing or zero `Quantity` to `excluded_rows.csv` | 0 | Checked (0 found) |
| **Inconsistent `Description` text** | Trimmed whitespace and standardized product description casing via SKU canonical map | 338 | Standardized in-place |
| **Inconsistent `Country` text** | Trimmed whitespace and mapped aliases (e.g., `'UK'`, `' united kingdom '`) to canonical country names | 425 | Standardized in-place |
| **Refund / cancellation transactions** | Separated `InvoiceNo` starting with `'C'` or `Quantity < 0` into `refunds.csv` for net spend audit | 160 | Separated for net RFM |

---

## 3. Financial Summary After Cleaning

- **Unique Valid Customers:** `850` (`CustomerID` `10001`–`10850`)
- **Gross Valid Purchase Revenue (`cleaned_transactions.csv`):** `£1,049,643.22`
- **Total Refund Value (`refunds.csv`):** `£9,239.44` (`160` refund lines)
- **Net Customer Revenue (`Gross - Refunds`):** `£1,040,403.78`
