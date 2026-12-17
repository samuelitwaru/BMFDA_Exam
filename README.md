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
| `milestone1.ipynb` | Milestone 1: project design (preliminary problem evidence, workflow diagram) |
| `milestone2.ipynb` | Milestone 2: data management and exploratory data analysis |
| `milestone3.ipynb` | Milestone 3: statistical and predictive analytics |
| `milestone4.ipynb` | Milestone 4: financial and investment analytics |
| `figures/` | Figures produced by the notebooks, as used in the report |
| `data_clean/` | Prepared data written by part 2(a) of `milestone2.ipynb` (not committed; regenerate locally) |

Each notebook is saved with its outputs, so the results can be read on GitHub without running anything.

## Notebook contents

| Notebook | Part | Output |
|---|---|---|
| `milestone1.ipynb` | 1(a) Preliminary evidence for the business problems (P1–P4) | Printed summaries |
| | 1(e) Analytical workflow | `figures/fig1_1_workflow.png` |
| `milestone2.ipynb` | 2(a) Data inspection, quality checks and preparation (no rows deleted) | `data_clean/customers.csv`, `transactions.csv`, `branch_monthly.csv` |
| | 2(b) Integration of customers and transactions on `Customer_ID` | `data_clean/transactions_customers.csv`, `customer_summary.csv` |
| | 2(c) Descriptive summaries and visualisations of customers and sales | Tables 2.4–2.6, `figures/fig2_1_customers.png`, `figures/fig2_2_sales.png` |
| | 2(d) Pearson and Spearman correlations: visits, satisfaction and spending | Table 2.7, `figures/fig2_3_correlations.png` |
| | 2(e) Branch comparison of revenue and operating expenses, 2024–2025 | Table 2.8, `figures/fig2_4_branches.png` |
| `milestone3.ipynb` | 3(a) OLS regression of average monthly spending on seven customer variables | Table 3.1, `figures/fig3_1_spending_coefficients.png` |
| | 3(b) Model adequacy: assumption tests, VIF, influence, 10-fold cross-validated R² | Table 3.2, `figures/fig3_2_spending_diagnostics.png` |
| | 3(c) Logistic regression of churn: odds ratios, marginal effects, AUC | Table 3.3, `figures/fig3_3_churn_odds_ratios.png` |
| | 3(d) Predicted churn probabilities for Customers A, B and C, with worked calculation | Tables 3.4–3.5 |
| `milestone4.ipynb` | 4(a) Current ratio, margins, inventory turnover and debt-to-equity by branch, 2024–2025 | Tables 4.1–4.2, `figures/fig4_1_branch_ratios.png` |
| | 4(b) Revenue and opex budget variances (UGX and % of budget), material months flagged | Tables 4.3–4.4, `figures/fig4_2_budget_variance.png` |
| | 4(c) NPV, IRR, payback (plus discounted payback, PI, NPV without terminal value) for three projects | Tables 4.5–4.6, `figures/fig4_3_npv_profiles.png` |
| | 4(d) Asset returns, SDs, Sharpe ratios, correlations; two fixed-weight portfolios and diversification benefit | Tables 4.7–4.9, `figures/fig4_4_risk_return.png` |

## How to reproduce

Python 3.11 or later is required. Run the notebooks from the repository root, Milestone 2 before
Milestones 3 and 4, because part 2(a) creates the `data_clean/` files that later parts read.

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace milestone2.ipynb
jupyter nbconvert --to notebook --execute --inplace milestone1.ipynb
jupyter nbconvert --to notebook --execute --inplace milestone3.ipynb
jupyter nbconvert --to notebook --execute --inplace milestone4.ipynb
```

Alternatively, open each notebook in Jupyter or VS Code and choose *Run All*.

## Data notes

- Customer and transaction records link through `Customer_ID`.
- Fraud or irregularity flags are alerts for review, not proof of fraud.
- Missing values, inconsistencies and unusual observations are handled in part 2(a) of `milestone2.ipynb`.
  Each decision is documented in the notebook and in the report, and no observation is deleted.
