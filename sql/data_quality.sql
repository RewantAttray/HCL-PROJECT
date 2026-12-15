-- ============================================================================
-- P8: SQL Data Quality & Integrity Verification Queries
-- Compatible with SQLite & Oracle SQL (ANSI SQL standard)
-- Repository: https://github.com/RewantAttray/HCL-PROJECT.git
-- ============================================================================

-- DQ1: Verify row counts across all star-schema tables
SELECT 'dim_customer' AS table_name, COUNT(*) AS row_count FROM dim_customer
UNION ALL
SELECT 'dim_date', COUNT(*) FROM dim_date
UNION ALL
SELECT 'dim_rfm_segment', COUNT(*) FROM dim_rfm_segment
UNION ALL
SELECT 'fact_transactions', COUNT(*) FROM fact_transactions
UNION ALL
SELECT 'fact_customer_rfm', COUNT(*) FROM fact_customer_rfm;

-- DQ2: Verify zero duplicate customer keys in fact_customer_rfm (expected: 0)
SELECT COUNT(*) AS duplicate_customer_rows
FROM (
    SELECT customer_id
    FROM fact_customer_rfm
    GROUP BY customer_id
    HAVING COUNT(*) > 1
);

-- DQ3: Verify every customer in dim_customer has exactly one segment (expected: 0 missing)
SELECT COUNT(*) AS customers_without_segment
FROM dim_customer c
LEFT JOIN fact_customer_rfm r ON c.customer_id = r.customer_id
WHERE r.segment_id IS NULL;

-- DQ4: Verify zero orphan fact_transactions without matching dim_customer or dim_date (expected: 0)
SELECT COUNT(*) AS orphan_transaction_rows
FROM fact_transactions f
LEFT JOIN dim_customer c ON f.customer_id = c.customer_id
LEFT JOIN dim_date d ON f.date_key = d.date_key
WHERE c.customer_id IS NULL OR d.date_key IS NULL;

-- DQ5: Verify transaction revenue totals by type (PURCHASE vs REFUND)
SELECT
    transaction_type,
    COUNT(*) AS line_count,
    COUNT(DISTINCT invoice_no) AS invoice_count,
    COUNT(DISTINCT customer_id) AS customer_count,
    ROUND(SUM(line_total), 2) AS total_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY transaction_type;
