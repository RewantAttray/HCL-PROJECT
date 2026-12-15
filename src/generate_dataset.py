"""Deterministic retail transaction generator for RFM Customer Segmentation (P4).

Generates `data/raw/retail_transactions_raw.csv` using fixed random seed (42)
with realistic purchase histories plus controlled data-quality issues and
RFM edge cases (single-order customers, refunds, tied metrics, missing/invalid IDs,
duplicates, invalid dates, negative/zero prices, and inconsistent text).
"""

from __future__ import annotations

import csv
from datetime import datetime, timedelta
from pathlib import Path
import random

SEED = 42
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_OUTPUT = BASE_DIR / "data" / "raw" / "retail_transactions_raw.csv"

PRODUCTS = [
    ("SKU101", "Wireless Optical Mouse", 14.99),
    ("SKU102", "Mechanical Keyboard RGB", 54.50),
    ("SKU103", "USB-C Multiport Hub", 28.00),
    ("SKU104", "Laptop Cooling Stand", 24.75),
    ("SKU105", "Noise Cancelling Earbuds", 42.00),
    ("SKU106", "27-Inch Monitor Arm", 65.00),
    ("SKU107", "HD Webcam 1080p", 36.25),
    ("SKU108", "Ergonomic Wrist Rest", 12.50),
    ("SKU109", "Portable SSD 500GB", 72.00),
    ("SKU110", "Desk LED Light Bar", 31.00),
    ("SKU111", "Braided USB-C Cable 2m", 9.99),
    ("SKU112", "Bluetooth Travel Speaker", 48.00),
]

COUNTRIES = [
    ("United Kingdom", 0.58),
    ("Germany", 0.14),
    ("France", 0.11),
    ("India", 0.08),
    ("Netherlands", 0.05),
    ("Spain", 0.04),
]


def weighted_choice(rng: random.Random, choices: list[tuple[str, float]]) -> str:
    items, weights = zip(*choices)
    return rng.choices(items, weights=weights, k=1)[0]


def generate_dataset(output_path: Path = RAW_OUTPUT, seed: int = SEED) -> dict[str, int]:
    """Generate raw retail transactions CSV and return generation summary counts."""
    rng = random.Random(seed)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    start_date = datetime(2025, 1, 2, 9, 0, 0)
    end_date = datetime(2025, 12, 30, 18, 0, 0)
    total_days = (end_date - start_date).days

    rows: list[list[str | int | float]] = []
    invoice_seq = 500100
    customer_ids = list(range(10001, 10851))  # 850 customers

    # Assign customer archetypes so distribution covers Champions through Hibernating + 1-order buyers
    archetypes: dict[int, str] = {}
    for idx, cid in enumerate(customer_ids):
        if idx < 110:
            archetypes[cid] = "champion"
        elif idx < 280:
            archetypes[cid] = "loyal"
        elif idx < 450:
            archetypes[cid] = "potential"
        elif idx < 590:
            archetypes[cid] = "single_recent"
        elif idx < 660:
            archetypes[cid] = "single_old"
        elif idx < 760:
            archetypes[cid] = "at_risk"
        else:
            archetypes[cid] = "hibernating"

    # Dedicated tied-RFM cohort (10 customers with identical R, F, M) to verify tie-breaking
    tied_cohort = customer_ids[840:850]

    for cid in customer_ids:
        country = weighted_choice(rng, COUNTRIES)
        if cid in tied_cohort:
            # Exactly 2 invoices on identical dates with identical line totals -> identical R, F, M
            for offset_days in (100, 300):
                invoice_seq += 1
                inv_no = str(invoice_seq)
                inv_dt = start_date + timedelta(days=offset_days, hours=11)
                rows.append([inv_no, "SKU103", "USB-C Multiport Hub", 2, inv_dt.strftime("%Y-%m-%d %H:%M:%S"), 28.00, str(cid), country])
            continue

        arch = archetypes[cid]
        if arch == "champion":
            n_orders = rng.randint(6, 12)
            day_min, day_max = 180, total_days
            qty_range = (2, 8)
        elif arch == "loyal":
            n_orders = rng.randint(4, 7)
            day_min, day_max = 90, total_days - 10
            qty_range = (1, 6)
        elif arch == "potential":
            n_orders = rng.randint(2, 4)
            day_min, day_max = 220, total_days
            qty_range = (1, 4)
        elif arch == "single_recent":
            n_orders = 1
            day_min, day_max = total_days - 45, total_days
            qty_range = (1, 4)
        elif arch == "single_old":
            n_orders = 1
            day_min, day_max = 10, 150
            qty_range = (1, 3)
        elif arch == "at_risk":
            n_orders = rng.randint(3, 5)
            day_min, day_max = 20, 210
            qty_range = (2, 5)
        else:  # hibernating
            n_orders = rng.randint(1, 2)
            day_min, day_max = 0, 140
            qty_range = (1, 3)

        for _ in range(n_orders):
            invoice_seq += 1
            inv_no = str(invoice_seq)
            day_offset = rng.randint(day_min, day_max)
            hour_offset = rng.randint(0, 9)
            minute_offset = rng.randint(0, 59)
            inv_dt = start_date + timedelta(days=day_offset, hours=hour_offset, minutes=minute_offset)

            n_items = rng.randint(1, 4)
            chosen_products = rng.sample(PRODUCTS, k=n_items)
            purchased_lines: list[tuple[str, str, int, float]] = []

            for sku, desc, price in chosen_products:
                qty = rng.randint(*qty_range)
                # Inject inconsistent whitespace/casing on ~5% of descriptions & countries
                out_desc = f"  {desc.lower()} " if rng.random() < 0.04 else desc
                out_country = country
                if country == "United Kingdom" and rng.random() < 0.04:
                    out_country = rng.choice(["UK", " united kingdom ", "United kingdom"])
                elif rng.random() < 0.03:
                    out_country = f" {country.lower()} "

                # Float-formatted CustomerID on ~3% of valid rows (e.g. "10045.0")
                out_cid = f"{cid}.0" if rng.random() < 0.03 else str(cid)

                rows.append([
                    inv_no,
                    sku,
                    out_desc,
                    qty,
                    inv_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    price,
                    out_cid,
                    out_country,
                ])
                purchased_lines.append((sku, desc, qty, price))

            # Inject realistic refund/cancellation (~4.5% of orders) 2-10 days after purchase
            if rng.random() < 0.045:
                r_sku, r_desc, r_qty, r_price = purchased_lines[0]
                refund_qty = -max(1, r_qty // 2)
                refund_dt = min(end_date, inv_dt + timedelta(days=rng.randint(2, 10)))
                rows.append([
                    f"C{inv_no}",
                    r_sku,
                    r_desc,
                    refund_qty,
                    refund_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    r_price,
                    str(cid),
                    country,
                ])

    clean_base_count = len(rows)

    # Inject controlled data-quality anomalies
    # 1. Missing CustomerID rows (260 rows)
    for i in range(260):
        invoice_seq += 1
        sku, desc, price = rng.choice(PRODUCTS)
        dt = start_date + timedelta(days=rng.randint(0, total_days))
        rows.append([str(invoice_seq), sku, desc, rng.randint(1, 3), dt.strftime("%Y-%m-%d %H:%M:%S"), price, "", weighted_choice(rng, COUNTRIES)])

    # 2. Malformed/invalid CustomerID rows (45 rows)
    for bad_cid in ["INVALID_ID", "-999", "CUST_NA"] * 15:
        invoice_seq += 1
        sku, desc, price = rng.choice(PRODUCTS)
        dt = start_date + timedelta(days=rng.randint(0, total_days))
        rows.append([str(invoice_seq), sku, desc, 1, dt.strftime("%Y-%m-%d %H:%M:%S"), price, bad_cid, "United Kingdom"])

    # 3. Invalid dates (35 rows)
    for bad_date in ["2025-13-45 10:00:00", "INVALID_DATE", "2025/99/01", "", "31-02-2025"] * 7:
        invoice_seq += 1
        sku, desc, price = rng.choice(PRODUCTS)
        rows.append([str(invoice_seq), sku, desc, 2, bad_date, price, str(rng.choice(customer_ids)), "Germany"])

    # 4. Zero or negative UnitPrice on purchase lines (50 rows)
    for i in range(50):
        invoice_seq += 1
        sku, desc, _ = rng.choice(PRODUCTS)
        dt = start_date + timedelta(days=rng.randint(0, total_days))
        bad_price = 0.00 if i % 2 == 0 else -round(rng.uniform(5.0, 25.0), 2)
        rows.append([str(invoice_seq), sku, desc, 2, dt.strftime("%Y-%m-%d %H:%M:%S"), bad_price, str(rng.choice(customer_ids)), "France"])

    # 5. Exact duplicate rows (180 rows sampled from the clean base rows)
    duplicate_samples = rng.sample(rows[:clean_base_count], k=180)
    rows.extend(duplicate_samples)

    # Shuffle deterministically while keeping header fixed
    rng.shuffle(rows)

    header = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]
    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(header)
        writer.writerows(rows)

    return {
        "total_raw_rows": len(rows),
        "unique_customers_seeded": len(customer_ids),
        "missing_customer_id": 260,
        "invalid_customer_id": 45,
        "invalid_dates": 35,
        "invalid_unit_price": 50,
        "injected_duplicates": 180,
    }


if __name__ == "__main__":
    summary = generate_dataset()
    print("Generated dataset:", RAW_OUTPUT)
    for k, v in summary.items():
        print(f"  {k}: {v}")
