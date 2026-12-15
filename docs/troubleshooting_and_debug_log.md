# P19: Troubleshooting & Debug Log

**Project:** Customer Segmentation Using RFM Analysis  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

This log documents genuine technical issues encountered during implementation and validation, their root causes in simple words, and the verified fixes applied.

---

## Issue 1: Windows Store `python.exe` Stub Access Error
- **Command / Context:** Checking `python --version` at project setup.
- **Error Observed:** `Program 'python.exe' failed to run: The file cannot be accessed by the system` (`C:\Users\rewan\AppData\Local\Microsoft\WindowsApps\python.exe`).
- **Simple Cause:** Windows includes an empty Store alias stub in `WindowsApps` when no standalone Python interpreter is installed yet.
- **Fix Applied:** Installed Python 3.12.10 cleanly, created a dedicated project `.venv`, and installed pinned dependencies from `requirements.txt`.

---

## Issue 2: `0.12`-Day Recency Discrepancy Between Prototype Python & SQLite
- **Command / Context:** Comparing initial Python `mean(Recency)` (`96.96` days) with SQLite `avg_recency_days` (`97.08` days).
- **Error Observed:** Off-by-fractional-day difference when computing `(ReferenceDate - InvoiceDate).dt.days`.
- **Simple Cause:** Subtracting full timestamps (e.g., `2025-12-31 18:00:00 - 2025-12-30 14:20:00`) truncates partial days differently from calendar-date SQL `JULIANDAY('2025-12-31') - JULIANDAY(DATE(MAX(invoice_timestamp)))` and Excel `ReferenceDate - LastPurchaseDate`.
- **Fix Applied:** Normalized `LastPurchaseDate` to midnight (`.dt.normalize()`) in `src/rfm_calculation.py` before subtracting from `2025-12-31`. Python, SQLite, and Excel all reconcile identically to **`97.08` days**.

---

## Issue 3: Jupyter Execution `PermissionError` on `.ipython` Directory
- **Command / Context:** `jupyter nbconvert --to notebook --execute --inplace notebooks/customer_segmentation_rfm.ipynb`
- **Error Observed:** `PermissionError: [WinError 5] Access is denied: 'C:\\Users\\rewan\\.ipython'`
- **Simple Cause:** Inside a restricted execution sandbox, IPython/Jupyter tries to write kernel configuration under the user's home directory, which is read-only outside the workspace.
- **Fix Applied:** Set `IPYTHONDIR`, `JUPYTER_CONFIG_DIR`, `JUPYTER_DATA_DIR`, `JUPYTER_RUNTIME_DIR`, and `MPLCONFIGDIR` to writable scratch directories; notebook executed cleanly (`exit code 0`, `155,739` bytes written with embedded outputs).

---

## Issue 4: Clipped Left Margin Labels on Power BI Preview Chart
- **Command / Context:** Inspecting `powerbi/documentation/powerbi_dashboard_preview.png`.
- **Error Observed:** Left-side segment labels (`Champions`, `New / Single-Order Customers`) were cropped at the canvas edge.
- **Simple Cause:** `fig.add_gridspec(..., left=0.05)` left insufficient horizontal room for long segment labels.
- **Fix Applied:** Increased GridSpec `left=0.19` and visually verified the regenerated PNG so every label displays cleanly.

---

## Issue 5: Excel 20-Customer Audit Returned `0/20 MATCH` (`'445'` vs `445`)
- **Command / Context:** Live Microsoft Excel COM formula verification of `excel/rfm_analysis.xlsx` (`Validation` sheet).
- **Error Observed:** `Validation_Matches=0` even though `Manual` and `Program` Monetary values and Segments matched.
- **Simple Cause:** `=H5&I5&J5` produces text `"445"`, whereas `pandas.read_csv("rfm_customers.csv")` parsed `445` as an integer when populating `Customer Segments`. In Excel, text `"445"` does not equal number `445`.
- **Fix Applied:** Read `RFM_Code` with `dtype={"RFM_Code": str}` in `src/build_excel_workbook.py` and updated the formula to `=IF(AND(ABS(G5-M5)<0.01, TEXT(K5,"000")=TEXT(N5,"000"), L5=O5), "MATCH", "MISMATCH")`. Re-running Excel COM verification returned **`Validation_Matches=20` (`20/20`)**.
