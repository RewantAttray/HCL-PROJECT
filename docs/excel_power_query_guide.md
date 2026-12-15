# P14: Microsoft Excel Analysis & Power Query Guide

**Workbook:** `excel/rfm_analysis.xlsx`  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Workbook Sheets Included (`excel/rfm_analysis.xlsx`)

| Sheet Name | Contents & Functionality |
|---|---|
| **`KPI Summary`** | Executive KPIs driven by live Excel formulas (`COUNTA`, `SUM`, `ABS`, `AVERAGE`, `COUNTIF`) |
| **`Segment Summary`** | Live `COUNTIF`, `SUMIF`, `AVERAGEIF` aggregation for all 6 segments + 2 native Excel Bar Charts |
| **`Validation`** | Official **20-customer manual verification** (`SUMIF` gross/refunds, `IF` R/F/M scores & segment vs. Program output, conditional `MATCH`) |
| **`RFM Analysis`** | All 850 customers with live Excel R/F/M score formulas, `RFM_Total` color scale, and segment formulas |
| **`Customer Segments`** | Formatted Excel Table (`tblCustomerSegments`) for PivotTables and lookups |
| **`Data Quality`** | Cleaning rule audit log + live raw-to-clean row reconciliation (`8,624 = 7,894 + 160 + 570`) |
| **`Cleaned Data`** | All `7,894` valid purchase rows (`tblCleanedData`) |
| **`Refunds`** | All `160` refund rows (`tblRefunds`) |
| **`Raw Data`** | All `8,624` unmodified raw source rows (`tblRawData`) |

---

## 2. Reproducing Data Cleaning via Excel Power Query

If cleaning `data/raw/retail_transactions_raw.csv` inside Excel Power Query (`Data -> Get Data -> From Text/CSV`):
1. **Remove Exact Duplicates:** Select all columns -> `Home -> Remove Rows -> Remove Duplicates` (`180` rows removed).
2. **Filter Missing & Malformed CustomerID:** Filter out blank `CustomerID`; duplicate/parse as `Whole Number` and `Remove Errors` (`260` missing + `45` malformed).
3. **Standardize Text:** `Transform -> Format -> Trim` and `Clean` on `Description` and `Country`; `Replace Values` (`"UK"` -> `"United Kingdom"`).
4. **Parse Dates & Remove Invalid Dates:** Set `InvoiceDate` to `Date/Time` -> `Remove Errors` (`35` rows).
5. **Filter Invalid UnitPrice & Separate Refunds:** Filter `UnitPrice > 0` (`50` invalid rows removed); split `Quantity > 0` (and not starting with `"C"`) for purchases vs. `Quantity < 0` for refunds.
6. **Add `LineTotal`:** `Add Column -> Custom Column` -> `[Quantity] * [UnitPrice]`.

---

## 3. PivotTable & Slicer Cross-Check Steps

1. Click inside `Customer Segments` (`tblCustomerSegments`) -> `Insert -> PivotTable`.
2. **Pivot 1 (Segment Size & Revenue):** Rows = `Segment`, Values = `Count of CustomerID` & `Sum of Monetary`.
3. **Pivot 2 (Country Performance):** Rows = `Country`, Columns = `Segment`, Values = `Sum of Monetary`.
4. **Insert Slicers:** `PivotTable Analyze -> Insert Slicer` -> select `Country`, `IsSingleOrder`, and `Segment`.
5. **Cross-Check Formulas:** Verify PivotTable totals equal `=COUNTA('Customer Segments'!A2:A851)` (`850`) and `=SUM('Customer Segments'!I2:I851)` (`£1,040,403.78`).
