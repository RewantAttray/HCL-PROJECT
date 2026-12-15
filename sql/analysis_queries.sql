-- ============================================================================
-- P8: RFM Analytical SQL Queries (7 Business & Reconciliation Queries)
-- Executed against SQLite (`rfm_analytics.db`); Oracle syntax notes inline.
-- Repository: https://github.com/RewantAttray/HCL-PROJECT.git
-- ============================================================================

-- Q1 [sql_q1_segment_summary.csv]: Segment Size, Revenue Share, and Avg R/F/M
-- Uses LEFT JOIN from dim_rfm_segment so any empty segment displays 0 count & 0.00 revenue.
-- Oracle Note: NVL() may be used in place of COALESCE(), both support ROUND().
SELECT
    s.segment_id,
    s.segment_name,
    COUNT(r.customer_id) AS customer_count,
    ROUND(100.0 * COUNT(r.customer_id) / NULLIF((SELECT COUNT(*) FROM fact_customer_rfm), 0), 2) AS customer_share_pct,
    ROUND(COALESCE(SUM(r.net_monetary), 0.0), 2) AS total_net_revenue,
    ROUND(100.0 * COALESCE(SUM(r.net_monetary), 0.0) / NULLIF((SELECT SUM(net_monetary) FROM fact_customer_rfm), 0), 2) AS revenue_share_pct,
    ROUND(COALESCE(AVG(r.recency_days), 0.0), 2) AS avg_recency_days,
    ROUND(COALESCE(AVG(r.frequency_orders), 0.0), 2) AS avg_frequency_orders,
    ROUND(COALESCE(AVG(r.net_monetary), 0.0), 2) AS avg_net_monetary
FROM dim_rfm_segment s
LEFT JOIN fact_customer_rfm r ON s.segment_id = r.segment_id
GROUP BY s.segment_id, s.segment_name, s.priority_order
ORDER BY s.priority_order;

-- Q2 [sql_q2_monthly_revenue_trend.csv]: Monthly Revenue Trend with MoM LAG() Growth
-- Uses JOIN, GROUP BY, and LAG() window function.
-- Oracle Note: Identical ANSI SQL window syntax; filter transaction_type = 'PURCHASE'.
SELECT
    d.year_month,
    COUNT(DISTINCT f.invoice_no) AS total_orders,
    COUNT(DISTINCT f.customer_id) AS active_customers,
    ROUND(SUM(f.line_total), 2) AS gross_revenue,
    ROUND(LAG(SUM(f.line_total)) OVER (ORDER BY d.year_month), 2) AS prev_month_revenue,
    ROUND(
        CASE
            WHEN LAG(SUM(f.line_total)) OVER (ORDER BY d.year_month) IS NULL THEN NULL
            ELSE 100.0 * (SUM(f.line_total) - LAG(SUM(f.line_total)) OVER (ORDER BY d.year_month))
                 / LAG(SUM(f.line_total)) OVER (ORDER BY d.year_month)
        END,
        2
    ) AS mom_growth_pct
FROM fact_transactions f
JOIN dim_date d ON f.date_key = d.date_key
WHERE f.transaction_type = 'PURCHASE'
GROUP BY d.year_month
ORDER BY d.year_month;

-- Q3 [sql_q3_single_vs_repeat_buyers.csv]: Single-Order vs. Repeat Buyers Comparison
-- Uses CASE expression to classify buyer lifecycle and reconcile customer counts.
SELECT
    CASE
        WHEN r.is_single_order = 1 THEN 'Single-Order Buyer (F = 1)'
        ELSE 'Repeat Buyer (F >= 2)'
    END AS buyer_type,
    COUNT(*) AS customer_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_customer_rfm), 2) AS customer_pct,
    ROUND(SUM(r.net_monetary), 2) AS total_net_revenue,
    ROUND(100.0 * SUM(r.net_monetary) / (SELECT SUM(net_monetary) FROM fact_customer_rfm), 2) AS revenue_pct,
    ROUND(AVG(r.recency_days), 2) AS avg_recency_days,
    ROUND(AVG(r.net_monetary), 2) AS avg_net_monetary
FROM fact_customer_rfm r
GROUP BY
    CASE
        WHEN r.is_single_order = 1 THEN 'Single-Order Buyer (F = 1)'
        ELSE 'Repeat Buyer (F >= 2)'
    END
ORDER BY customer_count DESC;

-- Q4 [sql_q4_country_segment_performance.csv]: Country-Wise Customer & Net Revenue Analysis
-- Uses multi-table JOIN across dim_customer, fact_customer_rfm, and dim_rfm_segment.
SELECT
    c.country,
    COUNT(r.customer_id) AS customer_count,
    SUM(CASE WHEN s.segment_name = 'Champions' THEN 1 ELSE 0 END) AS champions_count,
    SUM(CASE WHEN s.segment_name = 'At Risk' THEN 1 ELSE 0 END) AS at_risk_count,
    ROUND(SUM(r.gross_monetary), 2) AS gross_revenue,
    ROUND(SUM(r.refund_amount), 2) AS refund_amount,
    ROUND(SUM(r.net_monetary), 2) AS net_revenue
FROM dim_customer c
JOIN fact_customer_rfm r ON c.customer_id = r.customer_id
JOIN dim_rfm_segment s ON r.segment_id = s.segment_id
GROUP BY c.country
ORDER BY net_revenue DESC;

-- Q5 [sql_q5_refund_impact_by_segment.csv]: Refund & Cancellation Impact by Segment
-- Evaluates gross revenue, refund deduction, refund rate %, and net revenue per segment.
SELECT
    s.segment_name,
    COUNT(r.customer_id) AS customer_count,
    SUM(CASE WHEN r.refund_count > 0 THEN 1 ELSE 0 END) AS customers_with_refunds,
    ROUND(COALESCE(SUM(r.gross_monetary), 0.0), 2) AS gross_revenue,
    ROUND(COALESCE(SUM(r.refund_amount), 0.0), 2) AS refund_amount,
    ROUND(COALESCE(SUM(r.net_monetary), 0.0), 2) AS net_revenue,
    ROUND(100.0 * COALESCE(SUM(r.refund_amount), 0.0) / NULLIF(SUM(r.gross_monetary), 0), 2) AS refund_rate_pct
FROM dim_rfm_segment s
LEFT JOIN fact_customer_rfm r ON s.segment_id = r.segment_id
GROUP BY s.segment_id, s.segment_name, s.priority_order
ORDER BY s.priority_order;

-- Q6 [sql_q6_tied_rfm_audit.csv]: Audit of Tied RFM Scores & Deterministic Leaderboard Ranking
-- Identifies shared RFM_Code cohorts and applies DENSE_RANK / deterministic tie-break ordering.
-- Oracle Note: FETCH FIRST 25 ROWS ONLY replaces LIMIT 25 in Oracle 12c+.
SELECT
    r.rfm_code,
    s.segment_name,
    COUNT(*) AS customers_sharing_code,
    ROUND(AVG(r.recency_days), 2) AS avg_recency,
    ROUND(AVG(r.frequency_orders), 2) AS avg_frequency,
    ROUND(SUM(r.net_monetary), 2) AS cohort_net_revenue,
    DENSE_RANK() OVER (ORDER BY r.rfm_total DESC, SUM(r.net_monetary) DESC) AS cohort_value_rank
FROM fact_customer_rfm r
JOIN dim_rfm_segment s ON r.segment_id = s.segment_id
GROUP BY r.rfm_code, r.rfm_total, s.segment_name
HAVING COUNT(*) > 1
ORDER BY customers_sharing_code DESC, r.rfm_total DESC
LIMIT 25;

-- Q7 [sql_q7_reconciliation_totals.csv]: Overall KPI Totals for Python/SQL/BI Reconciliation
SELECT
    COUNT(*) AS total_customers,
    ROUND(SUM(gross_monetary), 2) AS total_gross_revenue,
    ROUND(SUM(refund_amount), 2) AS total_refund_amount,
    ROUND(SUM(net_monetary), 2) AS total_net_revenue,
    ROUND(AVG(recency_days), 2) AS avg_recency_days,
    ROUND(AVG(frequency_orders), 2) AS avg_frequency_orders,
    ROUND(AVG(net_monetary), 2) AS avg_net_monetary,
    SUM(is_single_order) AS single_order_customers
FROM fact_customer_rfm;
