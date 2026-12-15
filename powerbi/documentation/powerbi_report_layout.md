# P13: Power BI 3-Page Report Layout & Build Specification

**Theme File:** `powerbi/rfm_theme.json`  
**Source Data:** `powerbi/source_data/*.csv`  
**DAX Measures:** `powerbi/dax_measures.dax`  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Environment Status & Remaining Manual `.pbix` Step

Power BI Desktop (`PBIDesktop.exe`) is not installed in the current automated environment, and `.pbix` requires Power BI Desktop's VertiPaq engine to compile its binary `DataModel`. All data tables, relationships, DAX measures, JSON theme, and page specifications are 100% prepared and reconciled with Python/SQL.

**Remaining manual step on a workstation with Power BI Desktop:**
1. Import the 5 CSVs from `powerbi/source_data/`.
2. Set the 4 relationships and mark `dim_date` as Date Table per `powerbi/documentation/powerbi_model_and_dax.md`.
3. Paste all measures from `powerbi/dax_measures.dax` into a `_Measures` table.
4. Import `powerbi/rfm_theme.json` via **View -> Themes -> Browse for themes**.
5. Build the 3 report pages below and save as `powerbi/dashboard.pbix`.

---

## 2. 3-Page RFM Report Layout

### Page 1: Executive RFM Overview
- **Top Slicers:** `dim_customer[country]`, `dim_date[year_month]`, `dim_rfm_segment[segment_name]`.
- **KPI Card Row (5 Cards):**
  - `Total Customers` (`850`)
  - `Total Net Revenue` (`£1,040,403.78`)
  - `Avg Recency (Days)` (`97.08`)
  - `Avg Frequency (Orders)` (`3.71`)
  - `Avg Net Monetary (£)` (`£1,224.00`)
- **Primary Visuals:**
  - **Clustered Bar Chart (Left):** *Segment Size (Customer Count)* — Axis: `dim_rfm_segment[segment_name]` (enable *Show items with no data*); Values: `[Segment Customer Count]`, `[Customer Share %]` in tooltips.
  - **Clustered Bar Chart (Right):** *Segment Net Revenue (£)* — Axis: `dim_rfm_segment[segment_name]`; Values: `[Segment Net Revenue]`, `[Revenue Share %]` in tooltips.
  - **Line Chart (Bottom):** *Monthly Purchase Revenue Trend* — Axis: `dim_date[year_month]`; Value: `[Transaction Gross Revenue]`.

### Page 2: Segment Matrix & Strategy Comparison
- **Slicers:** `dim_customer[country]`, `fact_customer_rfm[is_single_order]`.
- **Visuals:**
  - **Scatter Chart:** *Recency vs. Net Monetary by Segment* — X: `Avg Recency (Days)`, Y: `Avg Net Monetary (£)`, Size: `Segment Customer Count`, Legend: `dim_rfm_segment[segment_name]`.
  - **3 Clustered Column Charts:** Avg Recency, Avg Frequency, and Avg Net Monetary across segments.
  - **Matrix / Table:** `dim_rfm_segment[segment_name]`, `[Segment Customer Count]`, `[Segment Net Revenue]`, `[Revenue Share %]`, and `dim_rfm_segment[marketing_action]`.

### Page 3: Single-Order Buyers, Refunds & Customer Drill-Through
- **Drill-Through Configuration:** Add `dim_rfm_segment[segment_name]` to the **Drill through** filter well on Page 3 (or a dedicated Customer Detail sub-view) so right-clicking any segment on Page 1–2 filters the customer table directly.
- **Visuals:**
  - **Donut / Stacked Bar Chart:** *Single-Order (`F=1`) vs. Repeat Buyers (`F>=2`)* showing customer count (`247` vs `603`) and net revenue (`£50,810.17` vs `£989,593.61`).
  - **Clustered Column Chart:** *Refund Impact by Segment* (`[Total Gross Revenue]` vs `[Total Refund Amount]` and `[Refund Rate %]`).
  - **Country Summary Table:** `dim_customer[country]`, `[Total Customers]`, `[Total Net Revenue]`, `[Refund Rate %]`.
  - **Customer Detail Table (Drill-Through Target):** `customer_id`, `country`, `last_purchase_date`, `recency_days`, `frequency_orders`, `gross_monetary`, `refund_amount`, `net_monetary`, `r_score`, `f_score`, `m_score`, `rfm_code`, `segment_name`.

---

## 3. UI/UX & Colour Formatting Guidelines
- **Canvas Background:** Soft off-white `#F8F9FA` with crisp `#FFFFFF` cards and `#E2E8F0` 1px borders (no heavy drop shadows or neon gradients).
- **Semantic Segment Palette (consistent with Python charts):**
  - `Champions`: `#1B4F72` | `Loyal Customers`: `#2E86AB` | `Potential Loyalists`: `#52B788`
  - `New / Single-Order Customers`: `#F4A261` | `At Risk`: `#E76F51` | `Hibernating / Lost`: `#6C757D`
- **Reconciliation Check:** Unfiltered KPI cards must exactly match `Total Customers = 850` and `Total Net Revenue = £1,040,403.78`.
