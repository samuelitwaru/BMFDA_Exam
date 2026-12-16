"""Milestone 2(b): integrate Customer Behaviour and Sales Transactions on Customer_ID.

Builds two analytical tables (run m2_data_prep.py first):
  data_clean/transactions_customers.csv  - transaction level: every sale + its customer's profile
  data_clean/customer_summary.csv        - customer level: customer profile + summary of their transactions
and prints the checks used to describe the integration and its limitations.
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data_clean"
cb = pd.read_csv(DATA / "customers.csv")
st = pd.read_csv(DATA / "transactions.csv", parse_dates=["Transaction_Date"])

# ------------------------------------------------------------------ 1. transaction-level merge
tx = st.merge(cb, on="Customer_ID", how="left", validate="many_to_one", indicator=True)
print("=== TRANSACTION-LEVEL TABLE ===")
print("Shape:", tx.shape, "| match status:", tx["_merge"].value_counts().to_dict())
tx = tx.drop(columns="_merge")
tx.to_csv(DATA / "transactions_customers.csv", index=False)

# ------------------------------------------------------------------ 2. customer-level table
months = (st.Transaction_Date.max().to_period("M") - st.Transaction_Date.min().to_period("M")).n + 1
summary = st.groupby("Customer_ID").agg(
    Txn_Count=("Transaction_ID", "size"),
    Txn_Revenue_UGX=("Sales_Revenue_UGX", "sum"),
    Txn_Avg_Value_UGX=("Sales_Revenue_UGX", "mean"),
    Txn_Gross_Profit_UGX=("Gross_Profit_UGX", "sum"),
    Branches_Used=("Branch", "nunique"),
    Credit_Txns=("Is_Credit", "sum"),
    First_Purchase=("Transaction_Date", "min"),
    Last_Purchase=("Transaction_Date", "max"),
)
summary["Txn_Monthly_Revenue_UGX"] = summary.Txn_Revenue_UGX / months
cust = cb.merge(summary, on="Customer_ID", how="left", validate="one_to_one", indicator=True)
print("\n=== CUSTOMER-LEVEL TABLE ===")
print("Shape:", cust.shape, "| match status:", cust["_merge"].value_counts().to_dict(),
      f"| transaction period: {months} months")
cust = cust.drop(columns="_merge")
cust.to_csv(DATA / "customer_summary.csv", index=False)
print("Transactions per customer:", cust.Txn_Count.describe()[["min", "50%", "mean", "max"]].round(1).to_dict())

# ------------------------------------------------------------------ 3. checks behind the limitations
print("\n=== CONSISTENCY BETWEEN THE TWO SOURCES ===")
print(f"Mean Average_Monthly_Spending_UGX (customer file): {cust.Average_Monthly_Spending_UGX.mean():,.0f}")
print(f"Mean monthly revenue from transactions:            {cust.Txn_Monthly_Revenue_UGX.mean():,.0f}")
r_spend = cust[["Average_Monthly_Spending_UGX", "Txn_Monthly_Revenue_UGX"]].corr().iloc[0, 1]
r_visits = cust[["Visits_Per_Month", "Txn_Count"]].corr().iloc[0, 1]
print(f"Correlation, recorded spending vs transaction spending: r = {r_spend:.3f}")
print(f"Correlation, visits per month vs number of transactions: r = {r_visits:.3f}")
print(f"Median visits implied over {months} months: {(cust.Visits_Per_Month * months).median():.0f}"
      f" vs median transactions recorded: {cust.Txn_Count.median():.0f}")
late = cust[(cust.Churned == 1) & (cust.Last_Purchase >= "2025-10-01")]
print(f"Churned customers with a purchase in Oct-Dec 2025: {len(late)} of {(cust.Churned == 1).sum()}")
end = st.Transaction_Date.max()
hist_months = (end - cust.First_Purchase).dt.days / 30.44
print("Customers whose recorded tenure is shorter than their purchase history:",
      (cust.Customer_Tenure_Months < hist_months).sum())
print("Customers using 2+ branches:", (cust.Branches_Used >= 2).sum(),
      f"({(cust.Branches_Used >= 2).mean():.1%})")
print(f"Share of sales made at the branch matching the customer's Location: {(tx.Branch == tx.Location).mean():.1%}")
print(f"Transaction revenue vs branch revenue (UGX bn): {st.Sales_Revenue_UGX.sum() / 1e9:.2f}")
