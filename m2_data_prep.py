"""Milestone 2(a): inspection and preparation of Customer Behaviour, Sales Transactions and
Monthly Branch Financials. No observation is deleted: problems are fixed transparently or flagged.

Outputs: data_clean/customers.csv, data_clean/transactions.csv, data_clean/branch_monthly.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
RAW = HERE / "datasets" / "Nile_Retailers_Project_Exam_Data.xlsx"
OUT = HERE / "data_clean"
OUT.mkdir(exist_ok=True)

x = pd.read_excel(RAW, sheet_name=None)
cb = x["Customer_Behaviour"].copy()
st = x["Sales_Transactions"].copy()
mb = x["Monthly_Branch_Financials"].copy()

# ------------------------------------------------------------------ 1. structure
print("=== STRUCTURE ===")
for name, d in [("Customer_Behaviour", cb), ("Sales_Transactions", st), ("Monthly_Branch_Financials", mb)]:
    num = d.select_dtypes("number").shape[1]
    print(f"{name}: {d.shape[0]} rows x {d.shape[1]} cols | numeric {num}, "
          f"categorical {d.select_dtypes('object').shape[1]}, date {d.select_dtypes('datetime').shape[1]}")

# ------------------------------------------------------------------ 2. duplicates and identifiers
print("\n=== DUPLICATES / IDENTIFIERS ===")
print("Full duplicate rows:", cb.duplicated().sum(), st.duplicated().sum(), mb.duplicated().sum())
print("Duplicate Customer_ID:", cb.Customer_ID.duplicated().sum(),
      "| duplicate Transaction_ID:", st.Transaction_ID.duplicated().sum(),
      "| duplicate Branch-Month:", mb.duplicated(["Branch", "Month"]).sum())
print("Transactions whose Customer_ID is not in Customer_Behaviour:", (~st.Customer_ID.isin(cb.Customer_ID)).sum())
print("Months per branch:", mb.groupby("Branch").Month.nunique().to_dict())

# ------------------------------------------------------------------ 3. missing values
print("\n=== MISSING VALUES ===")
for name, d in [("CB", cb), ("ST", st), ("MB", mb)]:
    miss = d.isna().sum()
    print(name, {k: f"{v} ({v / len(d):.1%})" for k, v in miss[miss > 0].items()} or "none")
print("CB rows missing both satisfaction and complaints:",
      (cb.Satisfaction_Score.isna() & cb.Complaints.isna()).sum())
print("Churn rate by missing satisfaction:", cb.groupby(cb.Satisfaction_Score.isna()).Churned.mean().round(3).to_dict())

# ------------------------------------------------------------------ 4. internal consistency
print("\n=== CONSISTENCY CHECKS (rows failing; tolerance 2 UGX) ===")
gross = st.Quantity * st.Unit_Price_UGX
checks = {
    "ST revenue = qty x price - discount": (gross - st.Discount_UGX - st.Sales_Revenue_UGX).abs() > 2,
    "ST COGS = qty x unit cost": (st.Quantity * st.Unit_Cost_UGX - st.Cost_of_Goods_Sold_UGX).abs() > 2,
    "ST gross profit = revenue - COGS": (st.Sales_Revenue_UGX - st.Cost_of_Goods_Sold_UGX - st.Gross_Profit_UGX).abs() > 2,
    "ST discount rate = discount / (qty x price), 4 dp": (st.Discount_UGX / gross - st.Discount_Rate).abs() > 1e-4,
    "ST non-credit sale with days past due or default": (st.Payment_Method != "Credit") & ((st.Days_Past_Due > 0) | (st.Defaulted == 1)),
    "MB operating profit = revenue - COGS - opex": (mb.Actual_Revenue_UGX - mb.Cost_of_Goods_Sold_UGX
                                                    - mb.Actual_Operating_Expenses_UGX - mb.Operating_Profit_UGX).abs() > 2,
    "MB total assets = liabilities + equity": (mb.Total_Assets_UGX - mb.Total_Liabilities_UGX - mb.Equity_UGX).abs() > 2,
    "MB salaries + rent + marketing > opex": (mb.Salaries_UGX + mb.Rent_UGX + mb.Marketing_UGX) > mb.Actual_Operating_Expenses_UGX,
    "CB satisfaction outside 1-5": ~cb.Satisfaction_Score.dropna().between(1, 5),
}
for k, v in checks.items():
    print(f"  {k}: {int(v.sum())}")
other = 1 - (mb.Salaries_UGX + mb.Rent_UGX + mb.Marketing_UGX) / mb.Actual_Operating_Expenses_UGX
print(f"  'Other' opex share: {other.min():.3f}-{other.max():.3f}")

# ------------------------------------------------------------------ 5. unusual observations
print("\n=== UNUSUAL OBSERVATIONS ===")
def iqr_count(s):
    q1, q3 = s.quantile([.25, .75]); i = q3 - q1
    return int(((s < q1 - 1.5 * i) | (s > q3 + 1.5 * i)).sum())
for c in ["Age", "Customer_Tenure_Months", "Visits_Per_Month", "Average_Monthly_Spending_UGX", "Complaints"]:
    print(f"  CB IQR outliers {c}: {iqr_count(cb[c].dropna())}")
for c in ["Quantity", "Unit_Price_UGX", "Sales_Revenue_UGX", "Gross_Profit_UGX", "Days_Past_Due"]:
    print(f"  ST IQR outliers {c}: {iqr_count(st[c])}")
print("  Loss-making transactions (gross profit < 0):", (st.Gross_Profit_UGX < 0).sum(),
      "| median discount rate:", st.loc[st.Gross_Profit_UGX < 0, "Discount_Rate"].median())
print("  Fraud flags:", st.Fraud_Flag.sum())
print("  Tenure implies joining before age 18:", (cb.Customer_Tenure_Months > (cb.Age - 18) * 12).sum())
print("  Spending exactly at minimum UGX 30,000:", (cb.Average_Monthly_Spending_UGX == 30000).sum())
for c in ["Actual_Revenue_UGX", "Actual_Operating_Expenses_UGX", "Budgeted_Operating_Expenses_UGX"]:
    z = mb.groupby("Branch")[c].transform(lambda s: (s - s.mean()) / s.std())
    for _, r in mb[z.abs() > 3].iterrows():
        print(f"  MB |z|>3 within branch: {c} {r.Branch} {r.Month:%b %Y} (z = {z[_]:.2f})")

# ------------------------------------------------------------------ 6. preparation decisions
# Customer Behaviour
cb["Location"] = cb["Location"].fillna("Unknown")
cb["Flag_Missing_Satisfaction"] = cb.Satisfaction_Score.isna().astype(int)
cb["Flag_Missing_Complaints"] = cb.Complaints.isna().astype(int)
cb["Flag_Tenure_Before_18"] = (cb.Customer_Tenure_Months > (cb.Age - 18) * 12).astype(int)
cb["Flag_Spending_At_Floor"] = (cb.Average_Monthly_Spending_UGX == 30000).astype(int)
cb["Complaints"] = cb["Complaints"].astype("Int64")            # count variable, missing kept as <NA>
for c in ["Gender", "Location", "Customer_Type", "Loyalty_Member", "Discount_Usage"]:
    cb[c] = cb[c].astype("category")

# Sales Transactions
st["Flag_Discount_Rate_Recomputed"] = st.Discount_Rate.isna().astype(int)
st["Discount_Rate"] = st.Discount_Rate.fillna((st.Discount_UGX / gross).round(4))
st["Product_Category"] = st["Product_Category"].fillna("Unknown")
st["Flag_Loss_Making"] = (st.Gross_Profit_UGX < 0).astype(int)
st["Is_Credit"] = (st.Payment_Method == "Credit").astype(int)
st["Year"] = st.Transaction_Date.dt.year
st["YearMonth"] = st.Transaction_Date.dt.to_period("M").astype(str)

# Monthly Branch Financials
mb["Year"] = mb.Month.dt.year
mb["Other_Opex_UGX"] = mb.Actual_Operating_Expenses_UGX - mb.Salaries_UGX - mb.Rent_UGX - mb.Marketing_UGX

print("\n=== AFTER PREPARATION ===")
print("Rows kept:", len(cb), len(st), len(mb), "(no deletions)")
print("CB complete cases for M3 models:", cb[["Satisfaction_Score", "Complaints"]].notna().all(axis=1).sum())
print("Remaining missing:", {"CB": cb.isna().sum()[lambda s: s > 0].to_dict(),
                             "ST": int(st.isna().sum().sum()), "MB": int(mb.isna().sum().sum())})

cb.to_csv(OUT / "customers.csv", index=False)
st.to_csv(OUT / "transactions.csv", index=False)
mb.to_csv(OUT / "branch_monthly.csv", index=False)
print("Saved cleaned files to", OUT.name)
