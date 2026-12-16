"""Milestone 1(a): preliminary headline figures (raw, uncleaned data) supporting the problem statements."""
import pandas as pd

DATA = "datasets/Nile_Retailers_Project_Exam_Data.xlsx"
x = pd.read_excel(DATA, sheet_name=None)
cb, st = x["Customer_Behaviour"], x["Sales_Transactions"]
mb, fs = x["Monthly_Branch_Financials"], x["Branch_Financial_Statements"]
ia, mr = x["Investment_Appraisal"], x["Monthly_Investment_Returns"]

# P1 Branch performance: 24-month revenue, growth and revenue budget variance
mb["Year"] = pd.to_datetime(mb["Month"]).dt.year
br = mb.groupby("Branch").agg(Revenue=("Actual_Revenue_UGX", "sum"),
                              Budget_Rev=("Budgeted_Revenue_UGX", "sum"),
                              Opex=("Actual_Operating_Expenses_UGX", "sum"),
                              Budget_Opex=("Budgeted_Operating_Expenses_UGX", "sum"))
br["Rev_var_%"] = (br.Revenue / br.Budget_Rev - 1) * 100
br["Opex_var_%"] = (br.Opex / br.Budget_Opex - 1) * 100
br["Opex_to_Rev_%"] = br.Opex / br.Revenue * 100
yr = mb.groupby(["Branch", "Year"])["Actual_Revenue_UGX"].sum().unstack()
br["Growth_2025_%"] = (yr[2025] / yr[2024] - 1) * 100
print("P1/P4 Branch summary (24 months)\n", br.round(2))

# P2 Churn
print("\nP2 Churn rate:", round(cb.Churned.mean() * 100, 1), "%")
print(cb.groupby("Loyalty_Member").Churned.mean().mul(100).round(1))
print(cb.groupby("Customer_Type").Churned.mean().mul(100).round(1))

# P3 Sales performance (transactions)
st["Year"] = st.Transaction_Date.dt.year
ty = st.groupby("Year").Sales_Revenue_UGX.sum()
print("\nP3 Transaction revenue by year\n", ty, "\nchange %:", round((ty[2025] / ty[2024] - 1) * 100, 1))
loss = st[st.Gross_Profit_UGX < 0]
print("Loss-making transactions:", len(loss), f"({len(loss) / len(st):.1%}); median discount rate:",
      loss.Discount_Rate.median())

# P4 Opex over budget months
print("\nP4 Branch-months with opex above budget:",
      (mb.Actual_Operating_Expenses_UGX > mb.Budgeted_Operating_Expenses_UGX).sum(), "of", len(mb))

# P5/P6 Ratios from financial statements
fs["Current_ratio"] = fs.Current_Assets_UGX / fs.Current_Liabilities_UGX
fs["Net_margin_%"] = fs.Net_Profit_UGX / fs.Revenue_UGX * 100
fs["Inv_turnover"] = fs.Cost_of_Goods_Sold_UGX / ((fs.Opening_Inventory_UGX + fs.Closing_Inventory_UGX) / 2)
fs["Debt_to_equity"] = fs.Total_Liabilities_UGX / fs.Equity_UGX
print("\nP5/P6 Preliminary ratios\n",
      fs[["Branch", "Financial_Year", "Current_ratio", "Net_margin_%", "Inv_turnover", "Debt_to_equity"]].round(2))

# P7 Investment
print("\nP7 Total capital requested (UGX):", ia.Initial_Investment_UGX.sum())
print(ia[["Project_Name", "Initial_Investment_UGX", "Discount_Rate"]])
print(mr.drop(columns="Month").std().mul(100).round(2).rename("Monthly SD %"))

# P8 Credit risk, irregularities, data quality
cr = st[st.Payment_Method == "Credit"]
print("\nP8 Credit share:", f"{len(cr) / len(st):.1%}", "| default rate on credit:", f"{cr.Defaulted.mean():.1%}",
      "| fraud flags:", st.Fraud_Flag.sum())
print("Missing values:\n", pd.concat([cb.isna().sum(), st.isna().sum()]).loc[lambda s: s > 0])
