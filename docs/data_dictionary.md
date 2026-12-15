# P5: Data Dictionary — Customer Segmentation Using RFM Analysis

**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

This data dictionary documents every table and column across the raw input, cleaned transaction outputs, refund audit log, customer-level RFM results, segment summary, and data-quality log. All tables are formatted for direct copy-paste into Excel or documentation.

---

## 1. Raw Input Table: `data/raw/retail_transactions_raw.csv`

| Table | Column | Type | Description | Example / Validation Rule |
|---|---|---|---|---|
| `retail_transactions_raw` | `InvoiceNo` | `STRING` | Unique invoice identifier; refund/cancellation invoices begin with `C` | `502423`, `C500525`; non-null 6-digit or `C`+6-digit string |
| `retail_transactions_raw` | `StockCode` | `STRING` | Product SKU identifier | `SKU111`; non-null alphanumeric code |
| `retail_transactions_raw` | `Description` | `STRING` | Product name (raw contains mixed casing and extra spaces) | `Wireless Optical Mouse`; trimmed and title/standardized during cleaning |
| `retail_transactions_raw` | `Quantity` | `INTEGER` | Units purchased (`>0`) or returned (`<0`) | `2`, `-3`; non-zero integer |
| `retail_transactions_raw` | `InvoiceDate` | `STRING` | Raw transaction timestamp (contains injected invalid strings) | `2025-09-04 10:11:00`; parsed to ISO datetime |
| `retail_transactions_raw` | `UnitPrice` | `FLOAT` | Unit price in GBP (`£`) | `9.99`; must be `> 0` for valid transactions |
| `retail_transactions_raw` | `CustomerID` | `STRING` | Raw customer identifier (includes blanks, `.0` floats, and malformed strings) | `10424`, `10045.0`; cleaned to integer `10001–10850` |
| `retail_transactions_raw` | `Country` | `STRING` | Country of customer (contains `"UK"` and whitespace variants) | `United Kingdom`; standardized to canonical country names |

---

## 2. Cleaned Purchase Table: `data/processed/cleaned_transactions.csv`

| Table | Column | Type | Description | Example / Validation Rule |
|---|---|---|---|---|
| `cleaned_transactions` | `InvoiceNo` | `STRING` | Valid non-cancelled purchase invoice identifier | `502423`; does not start with `C` |
| `cleaned_transactions` | `StockCode` | `STRING` | Standardized uppercase SKU code | `SKU111`; non-null |
| `cleaned_transactions` | `Description` | `STRING` | Cleaned product description (trimmed, normalized casing) | `Laptop Cooling Stand`; non-null |
| `cleaned_transactions` | `Quantity` | `INTEGER` | Positive number of units purchased | `4`; strictly `> 0` |
| `cleaned_transactions` | `InvoiceDate` | `DATETIME` | Valid parsed transaction timestamp | `2025-11-17 17:41:00`; valid datetime in `2025-01-02`..`2025-12-30` |
| `cleaned_transactions` | `InvoiceYearMonth` | `STRING` | Year-month key for trend reporting | `2025-11`; format `YYYY-MM` |
| `cleaned_transactions` | `UnitPrice` | `FLOAT` | Valid positive unit price (`£`) | `28.00`; strictly `> 0.0` |
| `cleaned_transactions` | `CustomerID` | `INTEGER` | Standardized integer customer identifier | `10568`; strictly `> 0`, non-null |
| `cleaned_transactions` | `Country` | `STRING` | Standardized canonical country name | `United Kingdom`; one of 6 canonical countries |
| `cleaned_transactions` | `LineTotal` | `FLOAT` | Extended line revenue (`Quantity * UnitPrice`) | `112.00`; strictly `> 0.0`, rounded to 2 decimals |

---

## 3. Refund Audit Table: `data/processed/refunds.csv`

| Table | Column | Type | Description | Example / Validation Rule |
|---|---|---|---|---|
| `refunds` | `InvoiceNo` | `STRING` | Cancellation/refund invoice identifier | `C500525`; starts with `C` or `Quantity < 0` |
| `refunds` | `StockCode` | `STRING` | Returned product SKU | `SKU112`; non-null |
| `refunds` | `Description` | `STRING` | Cleaned product description | `Bluetooth Travel Speaker` |
| `refunds` | `Quantity` | `INTEGER` | Returned quantity (negative integer) | `-3`; `< 0` |
| `refunds` | `InvoiceDate` | `DATETIME` | Refund transaction timestamp | `2025-08-25 12:11:00` |
| `refunds` | `UnitPrice` | `FLOAT` | Unit price at refund (`£`) | `48.00`; `> 0` |
| `refunds` | `CustomerID` | `INTEGER` | Customer identifier associated with refund | `10051`; `> 0` |
| `refunds` | `Country` | `STRING` | Standardized customer country | `France` |
| `refunds` | `LineTotal` | `FLOAT` | Negative monetary impact (`Quantity * UnitPrice`) | `-144.00`; `< 0` |

---

## 4. Customer RFM Output Table: `data/outputs/rfm_customers.csv`

| Table | Column | Type | Description | Example / Validation Rule |
|---|---|---|---|---|
| `rfm_customers` | `CustomerID` | `INTEGER` | Primary key identifying unique customer | `10001`; unique, non-null |
| `rfm_customers` | `Country` | `STRING` | Primary country of customer | `United Kingdom` |
| `rfm_customers` | `LastPurchaseDate` | `DATE` | Date of customer's most recent valid purchase | `2025-12-28`; `<= ReferenceDate` |
| `rfm_customers` | `Recency` | `INTEGER` | Days elapsed between `LastPurchaseDate` and `ReferenceDate` (`2025-12-31`) | `3`; `>= 1` |
| `rfm_customers` | `Frequency` | `INTEGER` | Count of distinct valid purchase `InvoiceNo` values | `8`; `>= 1` |
| `rfm_customers` | `GrossMonetary` | `FLOAT` | Total valid purchase spend before refunds (`£`) | `1450.50`; `> 0` |
| `cleaned_transactions` / `refunds` -> `RefundAmount` | `RefundAmount` | `FLOAT` | Absolute monetary value of customer's refunds (`£`) | `48.00`; `>= 0` |
| `rfm_customers` | `RefundCount` | `INTEGER` | Number of distinct refund invoices for the customer | `1`; `>= 0` |
| `rfm_customers` | `Monetary` | `FLOAT` | Net customer monetary value (`MAX(0, GrossMonetary - RefundAmount)`) used for RFM | `1402.50`; `>= 0` |
| `rfm_customers` | `IsSingleOrder` | `INTEGER` | Flag (`1` if `Frequency == 1`, else `0`) | `0` or `1` |
| `rfm_customers` | `R_Score` | `INTEGER` | Recency quintile score (`5` = most recent, `1` = least recent) | `1`–`5` |
| `rfm_customers` | `F_Score` | `INTEGER` | Frequency quintile score (`5` = most frequent, `1` = least frequent) | `1`–`5` |
| `rfm_customers` | `M_Score` | `INTEGER` | Monetary quintile score (`5` = highest net spend, `1` = lowest) | `1`–`5` |
| `rfm_customers` | `RFM_Code` | `STRING` | Concatenated 3-digit RFM score string | `"555"`, `"412"` |
| `rfm_customers` | `RFM_Total` | `INTEGER` | Sum of `R_Score + F_Score + M_Score` | `3`–`15` |
| `rfm_customers` | `Segment` | `STRING` | Assigned customer segment (one of 6 mutually exclusive labels) | `Champions`, `Loyal Customers`, `Potential Loyalists`, `New / Single-Order Customers`, `At Risk`, `Hibernating / Lost` |

---

## 5. Segment Summary & Quality Log Tables

| Table | Column | Type | Description | Example / Validation Rule |
|---|---|---|---|---|
| `segment_summary` | `Segment` | `STRING` | One of the 6 official customer segments | `Champions`; all 6 segments always present |
| `segment_summary` | `CustomerCount` | `INTEGER` | Number of customers in segment (`0` if empty) | `124`; `>= 0` |
| `segment_summary` | `CustomerSharePct` | `FLOAT` | Percentage share of total customers | `14.59`; sums to `100.00%` |
| `segment_summary` | `TotalRevenue` | `FLOAT` | Sum of `Monetary` across customers in segment (`0.00` if empty) | `125430.50`; `>= 0` |
| `segment_summary` | `RevenueSharePct` | `FLOAT` | Percentage share of total net revenue | `36.42`; sums to `100.00%` |
| `segment_summary` | `AvgRecency` | `FLOAT` | Mean Recency (days) for segment (`0.0` if empty) | `18.4` |
| `segment_summary` | `AvgFrequency` | `FLOAT` | Mean Frequency (orders) for segment (`0.0` if empty) | `8.2` |
| `segment_summary` | `AvgMonetary` | `FLOAT` | Mean Monetary (`£`) for segment (`0.0` if empty) | `1011.54` |
| `data_quality_log` | `issue` | `STRING` | Category of raw data anomaly detected | `Missing CustomerID` |
| `data_quality_log` | `rule_applied` | `STRING` | Action applied and justification | `Quarantined to excluded_rows.csv; not silently dropped` |
| `data_quality_log` | `rows_affected` | `INTEGER` | Exact count of rows impacted by the rule | `260`; `>= 0` |
