-- ============================================================================
-- P7: Oracle SQL Star Schema DDL — Customer Segmentation Using RFM Analysis
-- Target RDBMS: Oracle Database 19c / 21c XE
-- Repository: https://github.com/RewantAttray/HCL-PROJECT.git
-- ============================================================================
-- Execution Note (Oracle SQL*Plus / SQLcl):
--   1. Connect to your Oracle schema (e.g., sqlplus rfm_user/password@localhost:1521/XEPDB1)
--   2. Run: @sql/schema.sql
--   3. Load dimension & fact CSVs via SQL*Loader or Oracle SQL Developer Import.
-- ============================================================================

-- Drop existing tables safely (run only if recreating schema)
-- DROP TABLE fact_customer_rfm CASCADE CONSTRAINTS;
-- DROP TABLE fact_transactions CASCADE CONSTRAINTS;
-- DROP TABLE dim_rfm_segment CASCADE CONSTRAINTS;
-- DROP TABLE dim_date CASCADE CONSTRAINTS;
-- DROP TABLE dim_customer CASCADE CONSTRAINTS;

CREATE TABLE dim_customer (
    customer_id NUMBER(10)    NOT NULL,
    country     VARCHAR2(80)  NOT NULL,
    CONSTRAINT pk_dim_customer PRIMARY KEY (customer_id),
    CONSTRAINT chk_dim_cust_id CHECK (customer_id > 0)
);

CREATE TABLE dim_date (
    date_key    NUMBER(8)     NOT NULL,
    full_date   DATE          NOT NULL,
    year_num    NUMBER(4)     NOT NULL,
    quarter_num NUMBER(1)     NOT NULL,
    month_num   NUMBER(2)     NOT NULL,
    month_name  VARCHAR2(15)  NOT NULL,
    year_month  VARCHAR2(7)   NOT NULL,
    day_of_week VARCHAR2(12)  NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT chk_dim_date_qtr CHECK (quarter_num BETWEEN 1 AND 4),
    CONSTRAINT chk_dim_date_mon CHECK (month_num BETWEEN 1 AND 12)
);

CREATE TABLE dim_rfm_segment (
    segment_id       NUMBER(2)     NOT NULL,
    segment_name     VARCHAR2(50)  NOT NULL,
    priority_order   NUMBER(2)     NOT NULL,
    marketing_action VARCHAR2(200) NOT NULL,
    description      VARCHAR2(250) NOT NULL,
    CONSTRAINT pk_dim_rfm_segment PRIMARY KEY (segment_id),
    CONSTRAINT uq_dim_seg_name UNIQUE (segment_name)
);

CREATE TABLE fact_transactions (
    transaction_line_id NUMBER(10)    NOT NULL,
    invoice_no          VARCHAR2(20)  NOT NULL,
    stock_code          VARCHAR2(20)  NOT NULL,
    description         VARCHAR2(150) NOT NULL,
    quantity            NUMBER(10)    NOT NULL,
    unit_price          NUMBER(10, 2) NOT NULL,
    line_total          NUMBER(12, 2) NOT NULL,
    transaction_type    VARCHAR2(10)  NOT NULL,
    invoice_timestamp   TIMESTAMP     NOT NULL,
    date_key            NUMBER(8)     NOT NULL,
    customer_id         NUMBER(10)    NOT NULL,
    CONSTRAINT pk_fact_transactions PRIMARY KEY (transaction_line_id),
    CONSTRAINT fk_fact_tx_date FOREIGN KEY (date_key) REFERENCES dim_date (date_key),
    CONSTRAINT fk_fact_tx_cust FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    CONSTRAINT chk_fact_tx_qty CHECK (quantity <> 0),
    CONSTRAINT chk_fact_tx_price CHECK (unit_price > 0),
    CONSTRAINT chk_fact_tx_type CHECK (transaction_type IN ('PURCHASE', 'REFUND'))
);

CREATE TABLE fact_customer_rfm (
    customer_id        NUMBER(10)    NOT NULL,
    last_purchase_date DATE          NOT NULL,
    recency_days       NUMBER(6)     NOT NULL,
    frequency_orders   NUMBER(6)     NOT NULL,
    gross_monetary     NUMBER(12, 2) NOT NULL,
    refund_amount      NUMBER(12, 2) DEFAULT 0 NOT NULL,
    refund_count       NUMBER(6)     DEFAULT 0 NOT NULL,
    net_monetary       NUMBER(12, 2) NOT NULL,
    is_single_order    NUMBER(1)     NOT NULL,
    r_score            NUMBER(1)     NOT NULL,
    f_score            NUMBER(1)     NOT NULL,
    m_score            NUMBER(1)     NOT NULL,
    rfm_code           VARCHAR2(3)   NOT NULL,
    rfm_total          NUMBER(2)     NOT NULL,
    segment_id         NUMBER(2)     NOT NULL,
    CONSTRAINT pk_fact_customer_rfm PRIMARY KEY (customer_id),
    CONSTRAINT fk_rfm_customer FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    CONSTRAINT fk_rfm_segment FOREIGN KEY (segment_id) REFERENCES dim_rfm_segment (segment_id),
    CONSTRAINT chk_rfm_recency CHECK (recency_days >= 1),
    CONSTRAINT chk_rfm_freq CHECK (frequency_orders >= 1),
    CONSTRAINT chk_rfm_gross CHECK (gross_monetary > 0),
    CONSTRAINT chk_rfm_refund CHECK (refund_amount >= 0),
    CONSTRAINT chk_rfm_net CHECK (net_monetary >= 0),
    CONSTRAINT chk_rfm_single CHECK (is_single_order IN (0, 1)),
    CONSTRAINT chk_rfm_r CHECK (r_score BETWEEN 1 AND 5),
    CONSTRAINT chk_rfm_f CHECK (f_score BETWEEN 1 AND 5),
    CONSTRAINT chk_rfm_m CHECK (m_score BETWEEN 1 AND 5),
    CONSTRAINT chk_rfm_tot CHECK (rfm_total BETWEEN 3 AND 15)
);

CREATE INDEX idx_fact_tx_cust ON fact_transactions (customer_id);
CREATE INDEX idx_fact_tx_date ON fact_transactions (date_key);
CREATE INDEX idx_fact_rfm_seg ON fact_customer_rfm (segment_id);
