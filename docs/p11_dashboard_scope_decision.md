# P11: Dashboard Tooling Scope Decision (Streamlit Adaptation)

**Project:** Customer Segmentation Using RFM Analysis  
**Repository:** https://github.com/RewantAttray/HCL-PROJECT.git

---

## Decision Summary
In accordance with **Section 3 (Technology Stack)** of the project specification:

> *"P11 of the Prompt Pack is Streamlit-specific. Do not automatically make Streamlit a mandatory deliverable. Use it only if the official requirements or a deliberate project decision justify it. P12–P13 should be adapted to Power BI, and P14 to Excel."*

Because **Microsoft Power BI** (P12–P13) and **Microsoft Excel** (P14) are the primary interactive Business Intelligence deliverables for this HCL Tech B.Tech 2nd-Year project—and the official project requirements do not mandate a web-served Python app—**Streamlit is intentionally omitted** to avoid redundant maintenance and keep the technology stack focused, student-defensible, and cleanly aligned with Power BI, Excel, Oracle SQL, and Python.

All interactive filtering requirements from P11 (segment filter, country filter, single-order vs. repeat buyer filter, KPI cards, segment size, and segment revenue visuals) are implemented directly in **P12–P13 (Power BI)** and **P14 (Excel)**.
