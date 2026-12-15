# P7: Star Schema & ER Diagram Documentation

**Oracle SQL DDL:** `sql/schema.sql`  
**SQLite Execution DDL:** `sql/schema_sqlite.sql`  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## 1. Star Schema Design Overview

The analytical model uses **three dimension tables** and **two fact tables** separating transaction-line grain from customer-level RFM grain:

- **`dim_customer` (Dimension):** One row per valid `customer_id` with canonical `country`.
- **`dim_date` (Dimension):** Calendar attributes (`date_key` `YYYYMMDD`, `year_num`, `quarter_num`, `month_num`, `year_month`, `day_of_week`) covering all transaction dates.
- **`dim_rfm_segment` (Dimension):** Master lookup of the 6 customer segments (`Champions`, `Loyal Customers`, `Potential Loyalists`, `New / Single-Order Customers`, `At Risk`, `Hibernating / Lost`). Enables `LEFT JOIN` reporting so empty segments remain visible with `0` count and `0.00` revenue.
- **`fact_transactions` (Transaction Fact):** Line-item grain (`PURCHASE` and `REFUND`), linked to `dim_customer` and `dim_date`.
- **`fact_customer_rfm` (Customer Snapshot Fact):** Customer grain (1:1 with `dim_customer`), storing `recency_days`, `frequency_orders`, `gross_monetary`, `refund_amount`, `net_monetary`, `is_single_order`, R/F/M scores (1–5), and `segment_id` FK -> `dim_rfm_segment`.

---

## 2. Entity-Relationship Diagram (Mermaid & Draw.io Guide)

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_TRANSACTIONS : "places"
    DIM_DATE ||--o{ FACT_TRANSACTIONS : "occurs_on"
    DIM_CUSTOMER ||--|| FACT_CUSTOMER_RFM : "summarized_as"
    DIM_RFM_SEGMENT ||--o{ FACT_CUSTOMER_RFM : "classifies"

    DIM_CUSTOMER {
        int customer_id PK
        string country
    }
    DIM_DATE {
        int date_key PK
        date full_date
        int year_num
        int quarter_num
        int month_num
        string year_month
    }
    DIM_RFM_SEGMENT {
        int segment_id PK
        string segment_name
        int priority_order
        string marketing_action
    }
    FACT_TRANSACTIONS {
        int transaction_line_id PK
        string invoice_no
        string stock_code
        int quantity
        float unit_price
        float line_total
        string transaction_type
        int date_key FK
        int customer_id FK
    }
    FACT_CUSTOMER_RFM {
        int customer_id PK,FK
        date last_purchase_date
        int recency_days
        int frequency_orders
        float gross_monetary
        float refund_amount
        float net_monetary
        int is_single_order
        int r_score
        int f_score
        int m_score
        int segment_id FK
    }
```

### Draw.io Layout Instructions
1. Place **`fact_transactions`** in the upper center and **`fact_customer_rfm`** in the lower center.
2. Place **`dim_date`** to the top-left (`1 -> N` into `fact_transactions.date_key`).
3. Place **`dim_customer`** to the middle-left (`1 -> N` into `fact_transactions.customer_id` and `1 -> 1` into `fact_customer_rfm.customer_id`).
4. Place **`dim_rfm_segment`** to the bottom-right (`1 -> N` into `fact_customer_rfm.segment_id`).

---

## 3. Oracle SQL vs. SQLite Key Differences

| Feature | Oracle SQL (`sql/schema.sql`) | SQLite (`sql/schema_sqlite.sql`) |
|---|---|---|
| **Numeric Types** | `NUMBER(10)`, `NUMBER(12, 2)` | `INTEGER`, `REAL` |
| **String Types** | `VARCHAR2(n)` | `TEXT` |
| **Date / Time** | `DATE`, `TIMESTAMP` (`TO_DATE` / `SYSDATE`) | ISO-8601 `TEXT` (`YYYY-MM-DD`, `YYYY-MM-DD HH:MM:SS`) |
| **Foreign Key Enforcement** | Enabled by default | Requires `PRAGMA foreign_keys = ON;` per connection |
| **Drop Syntax** | `DROP TABLE name CASCADE CONSTRAINTS;` | `DROP TABLE IF EXISTS name;` |
| **Table/Constraint Naming** | Named `CONSTRAINT pk_...`, `fk_...`, `chk_...` | Inline `PRIMARY KEY`, `FOREIGN KEY`, `CHECK` |
