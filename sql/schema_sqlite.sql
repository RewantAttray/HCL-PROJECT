-- ============================================================================
-- P7: SQLite Star Schema DDL (Local Execution Mirror of Oracle sql/schema.sql)
-- Repository: https://github.com/RewantAttray/HCL-PROJECT.git
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_customer_rfm;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS dim_rfm_segment;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_customer;

CREATE TABLE dim_customer (
    customer_id INTEGER PRIMARY KEY CHECK (customer_id > 0),
    country     TEXT    NOT NULL
);

CREATE TABLE dim_date (
    date_key    INTEGER PRIMARY KEY,
    full_date   TEXT    NOT NULL,
    year_num    INTEGER NOT NULL,
    quarter_num INTEGER NOT NULL CHECK (quarter_num BETWEEN 1 AND 4),
    month_num   INTEGER NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    month_name  TEXT    NOT NULL,
    year_month  TEXT    NOT NULL,
    day_of_week TEXT    NOT NULL
);

CREATE TABLE dim_rfm_segment (
    segment_id       INTEGER PRIMARY KEY,
    segment_name     TEXT    NOT NULL UNIQUE,
    priority_order   INTEGER NOT NULL,
    marketing_action TEXT    NOT NULL,
    description      TEXT    NOT NULL
);

CREATE TABLE fact_transactions (
    transaction_line_id INTEGER PRIMARY KEY,
    invoice_no          TEXT    NOT NULL,
    stock_code          TEXT    NOT NULL,
    description         TEXT    NOT NULL,
    quantity            INTEGER NOT NULL CHECK (quantity <> 0),
    unit_price          REAL    NOT NULL CHECK (unit_price > 0),
    line_total          REAL    NOT NULL,
    transaction_type    TEXT    NOT NULL CHECK (transaction_type IN ('PURCHASE', 'REFUND')),
    invoice_timestamp   TEXT    NOT NULL,
    date_key            INTEGER NOT NULL,
    customer_id         INTEGER NOT NULL,
    FOREIGN KEY (date_key) REFERENCES dim_date (date_key),
    FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id)
);

CREATE TABLE fact_customer_rfm (
    customer_id        INTEGER PRIMARY KEY,
    last_purchase_date TEXT    NOT NULL,
    recency_days       INTEGER NOT NULL CHECK (recency_days >= 1),
    frequency_orders   INTEGER NOT NULL CHECK (frequency_orders >= 1),
    gross_monetary     REAL    NOT NULL CHECK (gross_monetary > 0),
    refund_amount      REAL    NOT NULL DEFAULT 0 CHECK (refund_amount >= 0),
    refund_count       INTEGER NOT NULL DEFAULT 0 CHECK (refund_count >= 0),
    net_monetary       REAL    NOT NULL CHECK (net_monetary >= 0),
    is_single_order    INTEGER NOT NULL CHECK (is_single_order IN (0, 1)),
    r_score            INTEGER NOT NULL CHECK (r_score BETWEEN 1 AND 5),
    f_score            INTEGER NOT NULL CHECK (f_score BETWEEN 1 AND 5),
    m_score            INTEGER NOT NULL CHECK (m_score BETWEEN 1 AND 5),
    rfm_code           TEXT    NOT NULL,
    rfm_total          INTEGER NOT NULL CHECK (rfm_total BETWEEN 3 AND 15),
    segment_id         INTEGER NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    FOREIGN KEY (segment_id) REFERENCES dim_rfm_segment (segment_id)
);

CREATE INDEX idx_fact_tx_cust ON fact_transactions (customer_id);
CREATE INDEX idx_fact_tx_date ON fact_transactions (date_key);
CREATE INDEX idx_fact_rfm_seg ON fact_customer_rfm (segment_id);
