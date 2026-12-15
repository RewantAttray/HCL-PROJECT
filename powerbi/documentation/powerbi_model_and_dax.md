# P12: Power BI Star Schema Model & DAX Reference

**Source CSV Directory:** `powerbi/source_data/`  
**DAX Script:** `powerbi/dax_measures.dax`  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Click-by-Click Data Loading in Power BI Desktop

1. Open **Power BI Desktop** -> **Home** -> **Get Data** -> **Text/CSV**.
2. Load each of the 5 star-schema CSVs from `powerbi/source_data/`:
   - `dim_customer.csv` (`850` rows)
   - `dim_date.csv` (`356` unique active transaction dates)
   - `dim_rfm_segment.csv` (`6` rows)
   - `fact_transactions.csv` (`8,054` rows: `7,894` purchases + `160` refunds)
   - `fact_customer_rfm.csv` (`850` rows)
3. Click **Transform Data** -> confirm `Use First Row as Headers` and verify types:
   - `dim_date[full_date]` and `fact_customer_rfm[last_purchase_date]` -> `Date`
   - `fact_transactions[invoice_timestamp]` -> `Date/Time`
   - `customer_id`, `date_key`, `segment_id`, `recency_days`, `frequency_orders`, `r_score`, `f_score`, `m_score` -> `Whole Number`
   - `unit_price`, `line_total`, `gross_monetary`, `refund_amount`, `net_monetary` -> `Decimal Number` (Currency `£`)
4. Click **Close & Apply**.

---

## 2. Star Schema Relationships (Model View)

Configure these exact relationships in **Model View**:

| From Table (Dimension / Lookup) | To Table (Fact) | Cardinality | Cross-Filter Direction |
|---|---|---|---|
| `dim_customer[customer_id]` | `fact_transactions[customer_id]` | `1 : *` | Single (`dim_customer` filters `fact_transactions`) |
| `dim_date[date_key]` | `fact_transactions[date_key]` | `1 : *` | Single (`dim_date` filters `fact_transactions`) |
| `dim_customer[customer_id]` | `fact_customer_rfm[customer_id]` | `1 : 1` | Both (or Single from `dim_customer` -> `fact_customer_rfm` for country slicing) |
| `dim_rfm_segment[segment_id]` | `fact_customer_rfm[segment_id]` | `1 : *` | Single (`dim_rfm_segment` filters `fact_customer_rfm`) |

> [!TIP]
> **Empty Segment Handling in Visuals:** In visuals using `dim_rfm_segment[segment_name]`, right-click the field in the visual well and enable **"Show items with no data"**. Because the DAX measures wrap aggregations in `COALESCE(..., 0)`, any empty segment under a Country or Buyer Type filter displays `0` customers and `£0.00` instead of vanishing.

---

## 3. Mark Date Table & Sort Order

1. Right-click **`dim_date`** -> **Mark as date table** -> select **`full_date`**.
2. Select **`dim_rfm_segment[segment_name]`** -> **Column tools** -> **Sort by column** -> choose **`priority_order`** (ensures `Champions` through `Hibernating / Lost` always display in business priority order).
3. Select **`dim_date[year_month]`** -> **Sort by column** -> **`date_key`** (or `month_num`) so monthly trends sort chronologically.

---

## 4. DAX Measures (One-Line Explanations)

| Measure Name | One-Line Explanation |
|---|---|
| `Total Customers` | Counts total customers in `fact_customer_rfm`, returning `0` when filtered empty. |
| `Total Gross Revenue` | Sums customer purchase spend before refund deductions (`£1,049,643.22` unfiltered). |
| `Total Refund Amount` | Sums total customer refund deductions (`£9,239.44` unfiltered). |
| `Total Net Revenue` | Sums net customer revenue after refunds (`£1,040,403.78` unfiltered). |
| `Refund Rate %` | Divides total refund amount by gross purchase revenue (`0.88%` overall). |
| `Avg Recency (Days)` | Computes mean days since last purchase across selected customers (`97.08` overall). |
| `Avg Frequency (Orders)` | Computes mean distinct purchase invoices per customer (`3.71` overall). |
| `Avg Net Monetary (£)` | Computes mean net customer spend (`£1,224.00` overall). |
| `Segment Customer Count` | Returns distinct customer count per segment, showing `0` for empty segments. |
| `Segment Net Revenue` | Returns net revenue per segment, showing `£0.00` for empty segments. |
| `Customer Share %` | Computes each segment's percentage share of all customers across `ALL(dim_rfm_segment)`. |
| `Revenue Share %` | Computes each segment's percentage share of total net revenue across `ALL(dim_rfm_segment)`. |
| `Single-Order Customers` | Counts customers with `is_single_order = 1` (`247` overall). |
| `Single-Order Customer %` | Share of customers who purchased only one order (`29.06%`). |
| `Total Orders (Transactions)` | Counts distinct `PURCHASE` invoices in `fact_transactions` over time. |
