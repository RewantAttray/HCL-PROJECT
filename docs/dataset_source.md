# P4: Dataset Selection, Verification, and Licensing

**Project:** Customer Segmentation Using RFM Analysis  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Public Dataset Options Evaluated

Before finalizing the project dataset, three standard public e-commerce datasets were evaluated:

| # | Dataset | Source / Link | License | Suitability & Decision |
|---|---|---|---|---|
| 1 | **Online Retail Dataset** | [UCI Machine Learning Repository (ID 352)](https://archive.ics.uci.edu/dataset/352/online+retail) | CC BY 4.0 | ~541,909 rows; classic RFM benchmark, but large size makes full Excel Raw/Cleaned inspection sluggish. |
| 2 | **Online Retail II Dataset** | [UCI Machine Learning Repository (ID 502)](https://archive.ics.uci.edu/dataset/502/online+retail+ii) | CC BY 4.0 | ~1,067,371 rows; exceeds practical single-workbook Excel responsiveness without heavy truncation. |
| 3 | **Brazilian E-Commerce (Olist)** | [Kaggle — Olist Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | CC BY-NC-SA 4.0 | Multi-table (~100k orders), requires joining 4+ tables before RFM and uses anonymized hash IDs. |

---

## 2. Selected Approach: Reproducible Seeded Retail Dataset (Online Retail Schema)

To combine **real-world Online Retail schema fidelity** with **100% reproducibility, zero licensing ambiguity, full Excel workbook coverage (no truncated rows), and guaranteed coverage of every official RFM edge case**, this project uses a deterministic Python generator (`src/generate_dataset.py`, fixed `seed=42`) producing `data/raw/retail_transactions_raw.csv`.

- **License:** MIT / Open Educational Project Data (0% PII, safe for GitHub public hosting and academic evaluation).
- **Date Window:** `2025-01-02` to `2025-12-30` (12 full months).
- **Verified Raw Scale:** `8,624` raw transaction rows across `850` unique seeded customer IDs (`10001`–`10850`) and 6 countries (`United Kingdom`, `Germany`, `France`, `Netherlands`, `Spain`, `India`), including `260` missing `CustomerID` rows, `45` malformed `CustomerID` rows, `35` invalid date rows, `50` zero/negative `UnitPrice` rows, and `180` exact duplicate rows, plus refund (`C...`) invoices and a 10-customer tied-RFM cohort.

### Schema Overview (`data/raw/retail_transactions_raw.csv`)

| Column | Raw Type | Description |
|---|---|---|
| `InvoiceNo` | String | 6-digit invoice ID; refunds/cancellations prefixed with `C` (e.g., `C501042`) |
| `StockCode` | String | Product SKU code (e.g., `SKU104`) |
| `Description` | String | Product name (contains intentional casing/whitespace inconsistencies) |
| `Quantity` | Integer | Units purchased (`>0`) or returned (`<0` on refund rows) |
| `InvoiceDate` | String (Timestamp) | Transaction date-time (`YYYY-MM-DD HH:MM:SS`; includes injected invalid strings) |
| `UnitPrice` | Float | Unit price in GBP (`£`); includes injected zero/negative anomalies |
| `CustomerID` | String / Numeric | Customer identifier (includes missing, float-formatted `"10045.0"`, and malformed `"INVALID_ID"` entries) |
| `Country` | String | Customer country (includes inconsistent casing/whitespace like `" united kingdom"`, `"UK"`) |

---

## 3. Deliberate Data-Quality & RFM Edge Cases Injected

| Issue / RFM Condition | Purpose in Testing & Acceptance Criteria |
|---|---|
| **Missing `CustomerID`** | Tests explicit logging (`data_quality_log.csv`) without silent dropping. |
| **Exact duplicate rows** | Tests deduplication accuracy and audit count logging. |
| **Invalid date strings** | Tests date parsing error capture and logging. |
| **Zero / negative `UnitPrice`** | Tests detection of invalid monetary pricing on purchase lines. |
| **Invalid / malformed `CustomerID`** | Tests handling of `"INVALID_ID"` / negative IDs (`-999`) and float-string IDs (`"10045.0"`). |
| **Inconsistent country & product text** | Tests standardization (`"UK"` / `" united kingdom"` -> `"United Kingdom"`, whitespace trimming). |
| **Refund / cancellation transactions (`C...`, `Quantity < 0`)** | Tests separation into `refunds.csv` and net vs. gross customer monetary accounting. |
| **Single-order customers (`Frequency = 1`)** | ~25% of valid customers placed only 1 purchase invoice, spanning both recent and older dates. |
| **Tied RFM values & scores** | Multiple customer cohorts intentionally share identical Recency, Frequency, or Monetary figures to test tie-safe scoring. |
