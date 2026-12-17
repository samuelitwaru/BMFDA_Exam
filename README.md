---
noteId: "54f2a430f96f11f1ac99d366ea5fa6d9"
tags: []

---

# Nile Retailers Ltd: Business, Management and Financial Data Analytics

Project code for the DSC8305 (Business, Management and Financial Data Analytics) take-home project, Advent 2026.
The analysis covers customer behaviour and churn, sales transactions, branch financial and budget
performance, investment appraisal and portfolio risk for Nile Retailers Ltd, a four-branch retailer
in Uganda (Kampala, Wakiso, Mukono, Jinja). All monetary values are in Uganda shillings (UGX).

## Repository structure

| Path | Contents |
|---|---|
| `datasets/` | Exam data: `Nile_Retailers_Project_Exam_Data.xlsx` (six sheets) and the data dictionary |
| `m1_*.py` | Milestone 1: project design (preliminary problem evidence, workflow diagram) |
| `m2_*.py` | Milestone 2: data management and exploratory data analysis |
| `m3_*.py` | Milestone 3: statistical and predictive analytics *(in progress)* |
| `m4_*.py` | Milestone 4: financial and investment analytics *(in progress)* |
| `figures/` | Figures produced by the scripts, as used in the report |
| `data_clean/` | Prepared data written by `m2_data_prep.py` (not committed; regenerate locally) |

## Scripts by milestone

| Script | Milestone | Output |
|---|---|---|
| `m1_headline_figures.py` | 1(a) Preliminary evidence for the business problems | Console summary |
| `m1_workflow.py` | 1(e) Analytical workflow | `figures/fig1_1_workflow.png` |
| `m2_data_prep.py` | 2(a) Data inspection, quality checks and preparation (no rows deleted) | `data_clean/customers.csv`, `transactions.csv`, `branch_monthly.csv` |
| `m2_integration.py` | 2(b) Integration of customers and transactions on `Customer_ID` | `data_clean/transactions_customers.csv`, `customer_summary.csv` |
| `m2_descriptives.py` | 2(c) Descriptive summaries and visualisations of customers and sales | Tables 2.4–2.6 (console), `figures/fig2_1_customers.png`, `figures/fig2_2_sales.png` |
| `m2_correlations.py` | 2(d) Pearson and Spearman correlations: visits, satisfaction and spending | Table 2.7 (console), `figures/fig2_3_correlations.png` |
| `m2_branch_trends.py` | 2(e) Branch comparison of revenue and operating expenses, 2024–2025 | Table 2.8 (console), `figures/fig2_4_branches.png` |

## How to reproduce

Python 3.11 or later is required.

```bash
pip install -r requirements.txt
python m2_data_prep.py        # run first: creates data_clean/ used by later scripts
python m2_integration.py
python m2_descriptives.py
python m2_correlations.py
python m2_branch_trends.py
python m1_headline_figures.py
python m1_workflow.py
```

Run each script from the repository root.

## Data notes

- Customer and transaction records link through `Customer_ID`.
- Fraud or irregularity flags are alerts for review, not proof of fraud.
- Missing values, inconsistencies and unusual observations are handled in `m2_data_prep.py`.
  Each decision is documented in the script and in the report, and no observation is deleted.
