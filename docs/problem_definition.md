# P1: Problem Definition — Customer Segmentation Using RFM Analysis

**Project:** HCL Tech B.Tech 2nd-Year Data Analytics Project (Project No. 2)  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Problem Statement

Retail and e-commerce businesses generate large volumes of transactional order data, yet treating all customers identically in marketing and retention campaigns wastes budget and misses high-value retention opportunities. Without a structured framework to measure how recently a customer purchased, how frequently they buy, and how much net revenue they generate after refunds, teams cannot distinguish loyal VIPs from one-time buyers or churning accounts. This project builds an end-to-end, validated Customer Segmentation system using the **Recency, Frequency, and Monetary (RFM)** model across Python, SQL, Microsoft Excel, and Microsoft Power BI so business stakeholders can target each customer segment with data-driven retention and growth strategies.

---

## 2. Measurable Objectives

1. **Reproducible Data Cleaning & Refund Accounting:** Clean 100% of raw transaction records using a documented Python pipeline (`src/data_cleaning.py`) that logs every missing identifier, duplicate row, invalid date/price, and refund/cancellation transaction in `data_quality_log.csv` without silently discarding records.
2. **Transparent RFM Metric & Scoring Engine:** Compute exact **Recency** (days since last purchase relative to an explicit reference date), **Frequency** (distinct completed orders), and **Monetary** (net valid spend) values for 100% of valid customers, assigning deterministic 1–5 R, F, and M scores that handle single-order customers and tied scores consistently.
3. **Complete Multi-Segment Classification & Manual Verification:** Assign every valid customer to exactly one of at least four (six defined) actionable RFM segments—preserving zero-count segments cleanly if empty—and achieve a **100% exact match (20/20)** between programmatic Python/SQL calculations and manual Excel formula verification.
4. **Cross-Platform BI Reconciliation:** Deliver SQL analytical scripts, an Excel analysis workbook, and Power BI dashboard assets displaying segment size and segment revenue where total customer count and total net revenue reconcile identically across Python, SQL, and Excel/Power BI.

---

## 3. Core Business Questions

1. **Segment Size & Revenue Concentration:** How are customers distributed across the RFM segments, and what share of total net revenue does each segment generate?
2. **One-Order vs. Repeat Buyers:** What percentage of customers placed only a single order, and how do their recency and revenue contribution compare with repeat-purchase segments?
3. **Refund & Cancellation Impact:** How many transactions represent refunds or cancellations, what is their gross financial impact, and how are net vs. gross customer values handled in RFM scoring?
4. **Churn Risk & Retention Targets:** Which previously frequent or high-spending customers fall into `At Risk` or `Hibernating` segments based on rising recency days, representing immediate win-back opportunities?
5. **Actionable Marketing Strategy:** What differentiated offers, loyalty incentives, and reactivation campaigns should be prioritized for each segment based on its average Recency, Frequency, Monetary value, and revenue weight?

---

## 4. Key Methodology & Design Decisions

| Parameter | Decision | Rationale |
|---|---|---|
| **Analysis / Reference Date** | `max(valid Purchase InvoiceDate) + 1 day` | Standard reproducible RFM convention ensuring `Recency >= 1` day for all customers regardless of when the script is executed. |
| **Single-Order Customers** | Included (`Frequency = 1`) | Explicitly retained and classified (e.g., `New / Potential` or `Hibernating` depending on Recency) rather than filtered out. |
| **Refunds / Cancellations** | Separated into `refunds.csv` and tracked per customer | Prevents negative monetary totals or artificial order counts from distorting positive purchase Frequency while preserving full auditability and gross/refund/net reconciliation. |
| **Tied RFM Scores** | Deterministic ranking (`rank(method='first')` / documented boundary rules) | Ensures `qcut` / quintile scoring never fails or drops duplicate quantile bin edges on skewed Frequency (e.g., many `Frequency = 1` customers). |
| **Segment Count & Empty Segments** | 6 named segments (exceeding the minimum 4), explicitly reindexed in summaries | Guarantees every customer maps to 1 segment and any segment with 0 customers still appears cleanly with `0` count and `0.00` revenue. |
