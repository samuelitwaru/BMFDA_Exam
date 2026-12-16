"""Milestone 2(c): descriptive summaries and visualisations of customer behaviour and sales transactions.

Inputs (run m2_data_prep.py and m2_integration.py first):
  data_clean/customers.csv, data_clean/transactions_customers.csv
Outputs:
  figures/fig2_1_customers.png, figures/fig2_2_sales.png, console tables
"""
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

HERE = Path(__file__).parent
DATA, FIG = HERE / "data_clean", HERE / "figures"
FIG.mkdir(exist_ok=True)
cb = pd.read_csv(DATA / "customers.csv")
tx = pd.read_csv(DATA / "transactions_customers.csv", parse_dates=["Transaction_Date"])

# ------------------------------------------------------------------ style (validated default palette)
BLUE, ORANGE = "#257de0", "#f47230"          # categorical slots 1-2
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "Trebuchet MS", "font.size": 8.5, "axes.titlesize": 9.5, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.titlecolor": INK, "axes.labelcolor": INK2, "axes.edgecolor": GRID,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False, "legend.fontsize": 8,
})
pct = mtick.PercentFormatter(decimals=0)

# ------------------------------------------------------------------ Table 2.4: numeric customer variables
num = {"Age": "Age (years)", "Customer_Tenure_Months": "Tenure (months)", "Visits_Per_Month": "Visits per month",
       "Average_Monthly_Spending_UGX": "Avg monthly spending (UGX)", "Satisfaction_Score": "Satisfaction (1-5)",
       "Complaints": "Complaints (count)"}
t24 = cb[list(num)].describe().T[["count", "mean", "50%", "std", "min", "max"]]
t24.index = list(num.values())
t24["skew"] = cb[list(num)].skew().values
print("Table 2.4\n", t24.round(2))

# ------------------------------------------------------------------ Table 2.5: customer segments
rows = []
for var in ["Customer_Type", "Loyalty_Member", "Discount_Usage", "Gender"]:
    g = cb.groupby(var, observed=True).agg(n=("Customer_ID", "size"),
                                           spend=("Average_Monthly_Spending_UGX", "mean"),
                                           visits=("Visits_Per_Month", "mean"),
                                           sat=("Satisfaction_Score", "mean"),
                                           churn=("Churned", "mean"))
    g["share"] = g.n / len(cb) * 100
    g["churn"] *= 100
    for lvl, r in g.iterrows():
        rows.append([var, lvl, int(r.n), r.share, r.spend, r.visits, r.sat, r.churn])
t25 = pd.DataFrame(rows, columns=["Variable", "Group", "n", "Share %", "Mean spending UGX", "Mean visits",
                                  "Mean satisfaction", "Churn %"])
print("\nTable 2.5\n", t25.round(1).to_string(index=False))
print("Overall churn %:", round(cb.Churned.mean() * 100, 1))
print("Churn % by satisfaction:", cb.groupby("Satisfaction_Score").Churned.agg(["size", "mean"]).round(3).to_dict())
print("Churn % by complaints:", cb.groupby("Complaints").Churned.agg(["size", "mean"]).round(3).to_dict())
print("Churn % type x loyalty:\n", cb.pivot_table(index="Customer_Type", columns="Loyalty_Member",
                                                  values="Churned", aggfunc="mean").mul(100).round(1))

# ------------------------------------------------------------------ Table 2.6: sales by category, branch, payment, customer type
def sales_by(col):
    d = tx.groupby(col).agg(n=("Transaction_ID", "size"), rev=("Sales_Revenue_UGX", "sum"),
                            gp=("Gross_Profit_UGX", "sum"), avg=("Sales_Revenue_UGX", "mean"),
                            loss=("Flag_Loss_Making", "mean"))
    d["share"] = d.rev / d.rev.sum() * 100
    d["margin"] = d.gp / d.rev * 100
    d["rev"] /= 1e6
    d["loss"] *= 100
    return d.sort_values("rev", ascending=False)

for col in ["Product_Category", "Branch", "Payment_Method", "Customer_Type"]:
    print(f"\nTable 2.6 - {col}\n", sales_by(col)[["n", "rev", "share", "avg", "margin", "loss"]].round(1))
tot_rev, tot_gp = tx.Sales_Revenue_UGX.sum(), tx.Gross_Profit_UGX.sum()
print(f"\nTotal: {len(tx)} sales, UGX {tot_rev / 1e6:.1f} m revenue, gross margin {tot_gp / tot_rev:.1%}, "
      f"median sale UGX {tx.Sales_Revenue_UGX.median():,.0f}, mean UGX {tx.Sales_Revenue_UGX.mean():,.0f}")
yr = tx.groupby(tx.Transaction_Date.dt.year).agg(n=("Transaction_ID", "size"), rev=("Sales_Revenue_UGX", "sum"))
print("By year:", yr.to_dict(), f"change {yr.rev.iloc[1] / yr.rev.iloc[0] - 1:.1%}")
cr = tx[tx.Is_Credit == 1]
print(f"Credit: {len(cr)} sales, default rate {cr.Defaulted.mean():.1%}, median days past due {cr.Days_Past_Due.median():.0f};"
      " by branch", cr.groupby("Branch").Defaulted.mean().mul(100).round(1).to_dict())
bands = pd.cut(tx.Discount_Rate, [0, .05, .10, .15, .20, .25], include_lowest=True,
               labels=["0-5%", "5-10%", "10-15%", "15-20%", "20-25%"])
disc = tx.groupby(bands, observed=True).apply(
    lambda d: pd.Series({"n": len(d), "margin": d.Gross_Profit_UGX.sum() / d.Sales_Revenue_UGX.sum() * 100,
                         "loss": d.Flag_Loss_Making.mean() * 100}), include_groups=False)
print("Margin by discount band\n", disc.round(1))

# ------------------------------------------------------------------ Figure 2.1: customer behaviour
fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.6))
fig.subplots_adjust(hspace=0.55, wspace=0.32)

a = ax[0, 0]
a.hist(cb.Average_Monthly_Spending_UGX / 1e3, bins=24, color=BLUE, edgecolor="white", linewidth=0.8)
med = cb.Average_Monthly_Spending_UGX.median() / 1e3
a.axvline(med, color=INK2, lw=1.2, ls=(0, (6, 4)))
a.set_ylim(0, 98)
a.text(med + 6, 90, f"Median {med:,.0f}K", color=INK2, fontsize=8)
a.set(title="(a) Average monthly spending", xlabel="UGX thousand per month", ylabel="Customers")
a.grid(axis="x", visible=False)

a = ax[0, 1]
order = ["Occasional", "Regular", "Premium"]
data = [cb.loc[cb.Customer_Type == t, "Average_Monthly_Spending_UGX"] / 1e3 for t in order]
bp = a.boxplot(data, tick_labels=order, widths=0.45, patch_artist=True, showfliers=True,
               medianprops=dict(color=INK, lw=1.5), whiskerprops=dict(color=INK2), capprops=dict(color=INK2),
               flierprops=dict(marker="o", markersize=3, markerfacecolor=INK2, markeredgecolor="none"))
for b in bp["boxes"]:
    b.set(facecolor="#cce3fd", edgecolor=BLUE)
a.set(title="(b) Spending by customer type", ylabel="UGX thousand per month")
a.grid(axis="x", visible=False)

a = ax[1, 0]
ct = cb.pivot_table(index="Customer_Type", columns="Loyalty_Member", values="Churned", aggfunc="mean").loc[order] * 100
xs = range(len(order)); w = 0.34
for i, (lvl, col, lab) in enumerate([("No", BLUE, "Not a loyalty member"), ("Yes", ORANGE, "Loyalty member")]):
    pos = [x + (i - 0.5) * (w + 0.03) for x in xs]
    a.bar(pos, ct[lvl], width=w, color=col, label=lab)
    for p, v in zip(pos, ct[lvl]):
        a.text(p, v + 0.8, f"{v:.0f}%", ha="center", fontsize=7.5, color=INK)
a.set_xticks(list(xs), order)
a.set(title="(c) Churn rate by customer type and loyalty", ylabel="Churned (%)", ylim=(0, 38))
a.yaxis.set_major_formatter(pct)
a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
a.grid(axis="x", visible=False)

a = ax[1, 1]
s = cb.groupby("Satisfaction_Score").Churned.agg(["size", "mean"])
a.bar([f"{int(i)}\n(n={n})" for i, n in zip(s.index, s["size"])], s["mean"] * 100, width=0.5, color=BLUE)
for i, m in enumerate(s["mean"]):
    a.text(i, m * 100 + 2, f"{m:.0%}", ha="center", fontsize=7.5, color=INK)
a.set(title="(d) Churn rate by satisfaction score", xlabel="Satisfaction score (1 = low, 5 = high)",
      ylabel="Churned (%)", ylim=(0, 112))
a.yaxis.set_major_formatter(pct)
a.grid(axis="x", visible=False)
fig.savefig(FIG / "fig2_1_customers.png", dpi=300, bbox_inches="tight", facecolor="white")

# ------------------------------------------------------------------ Figure 2.2: sales transactions
fig = plt.figure(figsize=(7.2, 7.4))
gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 1], hspace=0.62, wspace=0.42)

a = fig.add_subplot(gs[0, :])
mon = tx.groupby(tx.Transaction_Date.dt.to_period("M")).Sales_Revenue_UGX.sum() / 1e6
x = mon.index.to_timestamp()
a.plot(x, mon.values, color=BLUE, lw=2, marker="o", markersize=4)
for y in (2024, 2025):
    m = mon[mon.index.year == y].mean()
    xr = [pd.Timestamp(f"{y}-01-01"), pd.Timestamp(f"{y}-12-01")]
    a.plot(xr, [m, m], color=INK2, lw=1.2, ls=(0, (6, 4)))
    a.text(xr[0] + (xr[1] - xr[0]) / 2, 31.2, f"- - {y} average: UGX {m:.1f}m", color=INK2, fontsize=7.5,
           ha="center", va="bottom")
a.set(title="(a) Monthly sales revenue in the transaction sample", ylabel="UGX million", ylim=(30, 52))
a.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%b\n%Y"))
a.set_xlim(pd.Timestamp("2023-12-10"), pd.Timestamp("2025-12-22"))

cat = sales_by("Product_Category").drop(index="Unknown")
a = fig.add_subplot(gs[1, 0])
a.barh(cat.index[::-1], cat.rev[::-1], height=0.55, color=BLUE)
for i, v in enumerate(cat.rev[::-1]):
    a.text(v + 8, i, f"{v:.0f}", va="center", fontsize=7.5, color=INK)
a.set(title="(b) Revenue by product category", xlabel="UGX million", xlim=(0, 600))
a.grid(axis="y", visible=False)

a = fig.add_subplot(gs[1, 1])
cm = cat.sort_values("margin")
a.barh(cm.index, cm.margin, height=0.55, color=BLUE)
for i, (v, l) in enumerate(zip(cm.margin, cm.loss)):
    a.text(v + 0.8, i, f"{v:.0f}%" + (f"  ({l:.0f}% of sales at a loss)" if l > 0 else ""), va="center",
           fontsize=7.5, color=INK)
a.set(title="(c) Gross margin by product category", xlabel="Gross profit as % of revenue", xlim=(0, 60))
a.xaxis.set_major_formatter(pct)
a.grid(axis="y", visible=False)

a = fig.add_subplot(gs[2, 0])
a.bar(disc.index.astype(str), disc.margin, width=0.5, color=BLUE)
for i, v in enumerate(disc.margin):
    a.text(i, v + 0.7, f"{v:.0f}%", ha="center", fontsize=7.5, color=INK)
a.set(title="(d) Gross margin by discount rate", xlabel="Discount rate band", ylabel="Gross margin (%)", ylim=(0, 32))
a.yaxis.set_major_formatter(pct)
a.grid(axis="x", visible=False)

pm = sales_by("Payment_Method").sort_values("share")
a = fig.add_subplot(gs[2, 1])
a.barh(pm.index, pm.share, height=0.55, color=BLUE)
for i, v in enumerate(pm.share):
    a.text(v + 0.8, i, f"{v:.0f}%", va="center", fontsize=7.5, color=INK)
a.set(title="(e) Share of revenue by payment method", xlabel="% of transaction revenue", xlim=(0, 48))
a.xaxis.set_major_formatter(pct)
a.grid(axis="y", visible=False)
fig.savefig(FIG / "fig2_2_sales.png", dpi=300, bbox_inches="tight", facecolor="white")
print("\nSaved figures/fig2_1_customers.png and figures/fig2_2_sales.png")
