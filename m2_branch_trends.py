"""Milestone 2(e): compare the four branches on actual revenue and operating expenses, Jan 2024 - Dec 2025 (AQ5).

Input (run m2_data_prep.py first): data_clean/branch_monthly.csv
Outputs: figures/fig2_4_branches.png, Table 2.8 and supporting figures printed to the console
"""
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
DATA, FIG = HERE / "data_clean", HERE / "figures"
FIG.mkdir(exist_ok=True)
b = pd.read_csv(DATA / "branch_monthly.csv", parse_dates=["Month"])
R, O = "Actual_Revenue_UGX", "Actual_Operating_Expenses_UGX"
ORDER = ["Kampala", "Wakiso", "Mukono", "Jinja"]          # largest to smallest revenue; fixes colour order

# ------------------------------------------------------------------ Table 2.8
g = b.groupby("Branch").agg(rev=(R, "sum"), rev_mean=(R, "mean"), rev_sd=(R, "std"),
                            opex=(O, "sum"), opex_mean=(O, "mean")).loc[ORDER]
g["rev_cv"] = g.rev_sd / g.rev_mean * 100
g["opex_pct"] = g.opex / g.rev * 100
y = b.groupby(["Branch", "Year"])[[R, O]].sum().unstack()
g["rev_growth"] = (y[R][2025] / y[R][2024] - 1).loc[ORDER] * 100
g["opex_growth"] = (y[O][2025] / y[O][2024] - 1).loc[ORDER] * 100
tot = b.groupby("Year")[[R, O]].sum()
m = b.groupby("Month")[R].sum()
g.loc["All branches"] = [b[R].sum(), m.mean(), m.std(), b[O].sum(), b.groupby("Month")[O].sum().mean(),
                         m.std() / m.mean() * 100, b[O].sum() / b[R].sum() * 100,
                         (tot[R][2025] / tot[R][2024] - 1) * 100, (tot[O][2025] / tot[O][2024] - 1) * 100]
out = g.copy()
for c in ["rev", "rev_mean", "rev_sd", "opex", "opex_mean"]:
    out[c] /= 1e6
pd.set_option("display.width", 200)
print("Table 2.8 (UGX million, %)\n", out.round(1).to_string())
print("Revenue share %:", (g.rev[ORDER] / b[R].sum() * 100).round(1).to_dict())

# ------------------------------------------------------------------ supporting facts for the interpretation
pr = b.pivot(index="Month", columns="Branch", values=R)[ORDER]
po = b.pivot(index="Month", columns="Branch", values=O)[ORDER]
ratio = (po / pr * 100)
print("\nCorrelation of monthly revenue between branches:\n", pr.corr().round(2))
season = pr.sum(axis=1).groupby(pr.index.month).mean() / 1e6
print("\nAverage total revenue by calendar month (UGX m):\n", season.round(0).to_dict())
print("Opex % of revenue by branch and year:\n",
      (y[O] / y[R] * 100).loc[ORDER].round(1))
print("Monthly opex % range by branch:", ratio.agg(["min", "max"]).round(1).to_dict())
z = (po - po.mean()) / po.std()
print("Largest opex z-score:", z.stack().idxmax(), round(z.stack().max(), 2))

# ------------------------------------------------------------------ Figure 2.4 (validated default palette, slots 1-4)
COL = dict(zip(ORDER, ["#257de0", "#f47230", "#00b894", "#f2a600"]))
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "Trebuchet MS", "font.size": 8.5, "axes.titlesize": 9.5, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.titlecolor": INK, "axes.labelcolor": INK2, "axes.edgecolor": GRID,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False, "legend.fontsize": 8,
})
fig = plt.figure(figsize=(9, 7), constrained_layout=True)
gs = fig.add_gridspec(2, 2, height_ratios=[1.1, 1])
ax_r, ax_o, ax_p = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])


def lines(a, p, label_y, fmt):
    for br in ORDER:
        a.plot(p.index, p[br] / 1e6, color=COL[br], lw=2, marker="o", ms=3)
        a.text(p.index[-1] + pd.Timedelta(days=12), label_y[br], f"{br} {fmt(p[br].iloc[-1] / 1e6)}",
               va="center", fontsize=8, color=INK)
    a.set_xticks(pd.date_range("2024-01-01", "2025-10-01", freq="3MS"))
    a.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    a.set_xlim(p.index[0] - pd.Timedelta(days=15), p.index[-1] + pd.Timedelta(days=110))
    a.grid(axis="x", visible=False)


lines(ax_r, pr, {br: pr[br].iloc[-1] / 1e6 for br in ORDER}, lambda v: f"{v:.0f}")
ax_r.axvline(pd.Timestamp("2025-01-01") - pd.Timedelta(days=15), color=GRID, lw=1.2, ls="--")
ax_r.set(title="(a) Monthly revenue by branch (labels: Dec 2025)", ylabel="UGX million", ylim=(100, 265))

lab_o = {"Kampala": 47.8, "Wakiso": 38.0, "Mukono": 33.6, "Jinja": 27.0}   # spaced to avoid overlap
lines(ax_o, po, lab_o, lambda v: f"{v:.1f}")
ax_o.set_xlim(po.index[0] - pd.Timedelta(days=15), po.index[-1] + pd.Timedelta(days=200))
ax_o.scatter([pd.Timestamp("2025-05-01")], [36.7], s=150, facecolor="none", edgecolor=INK, lw=1.2, zorder=5)
ax_o.text(0.02, 0.97, "Circled: Jinja, May 2025 = 36.7m,\nunusually high for Jinja (z = 3.1)", transform=ax_o.transAxes,
          va="top", fontsize=7.5, color=INK)
ax_o.set(title="(b) Monthly operating expenses by branch", ylabel="UGX million", ylim=(20, 60))

oy = (y[O] / y[R] * 100).loc[ORDER]
xs = np.arange(len(ORDER))
ax_p.vlines(xs, oy[2024], oy[2025], color="#b6d5f8", lw=3, zorder=1)
for yr, c in [(2024, "#84b9f3"), (2025, "#1b64be")]:
    ax_p.scatter(xs, oy[yr], s=55, color=c, label=str(yr), zorder=3)
for x_, a_, b_ in zip(xs, oy[2024], oy[2025]):
    ax_p.text(x_ + 0.12, b_, f"{b_:.1f}", va="center", fontsize=7.5, color=INK)
    ax_p.text(x_ - 0.12, a_, f"{a_:.1f}", va="center", ha="right", fontsize=7.5, color=INK2,
              bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none"))
ax_p.axhline(b[O].sum() / b[R].sum() * 100, color=INK2, lw=0.8, ls="--")
ax_p.text(0.98, 0.97, f"Dashed line: all branches,\n24 months ({b[O].sum() / b[R].sum() * 100:.1f}%)",
          transform=ax_p.transAxes, ha="right", va="top", fontsize=7.5, color=INK2)
ax_p.set_xticks(xs, ORDER)
ax_p.set(title="(c) Operating expenses as % of revenue", ylabel="% of revenue", ylim=(19.5, 21.5), xlim=(-0.4, 3.5))
ax_p.legend(loc="upper left", ncol=2, markerscale=0.8)
ax_p.grid(axis="x", visible=False)

fig.savefig(FIG / "fig2_4_branches.png", dpi=300, bbox_inches="tight", facecolor="white")
print("\nSaved figures/fig2_4_branches.png")
