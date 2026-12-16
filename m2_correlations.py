"""Milestone 2(d): direction and strength of relationships between visits, satisfaction and spending (AQ2).

Input (run m2_data_prep.py first): data_clean/customers.csv
Outputs: figures/fig2_3_correlations.png, Table 2.7 and group means printed to the console

Measures: Pearson r (linear association) with a Fisher-z 95% confidence interval, and Spearman rho
(rank association; suits the ordinal satisfaction score and the discrete, skewed visit count).
Pairs that involve satisfaction use the 780 customers with a recorded score (pairwise deletion, see 2(a)).
Strength scale (Cohen, 1988): |r| < 0.1 negligible, 0.1-0.3 weak, 0.3-0.5 moderate, >= 0.5 strong.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).parent
DATA, FIG = HERE / "data_clean", HERE / "figures"
FIG.mkdir(exist_ok=True)
cb = pd.read_csv(DATA / "customers.csv")
V, S, SP = "Visits_Per_Month", "Satisfaction_Score", "Average_Monthly_Spending_UGX"


def strength(r):
    a = abs(r)
    return "negligible" if a < 0.1 else "weak" if a < 0.3 else "moderate" if a < 0.5 else "strong"


# ------------------------------------------------------------------ Table 2.7
pairs = [("i", V, SP, "Visits per month vs average monthly spending"),
         ("ii", V, S, "Visits per month vs satisfaction score"),
         ("iii", S, SP, "Satisfaction score vs average monthly spending")]
rows = []
for k, x, y, label in pairs:
    d = cb[[x, y]].dropna()
    r, p = stats.pearsonr(d[x], d[y])
    z, se = np.arctanh(r), 1 / np.sqrt(len(d) - 3)
    lo, hi = np.tanh([z - 1.96 * se, z + 1.96 * se])
    rho, p_rho = stats.spearmanr(d[x], d[y])
    rows.append([k, label, len(d), r, lo, hi, p, rho, p_rho, r ** 2 * 100,
                 f"{'positive' if r > 0 else 'negative'}, {strength(r)}"])
t27 = pd.DataFrame(rows, columns=["Pair", "Variables", "n", "Pearson r", "CI low", "CI high", "p (r)",
                                  "Spearman rho", "p (rho)", "r2 %", "Direction, strength"])
pd.set_option("display.width", 200)
print("Table 2.7\n", t27.round(3).to_string(index=False))

# group means behind the interpretation
vg = cb[V].clip(upper=6).replace(6, "6+")
print("\nMean spending by visits:\n", cb.groupby(vg)[SP].agg(["size", "mean"]).round(0))
print("\nMean satisfaction by visits:\n", cb.groupby(vg)[S].agg(["count", "mean"]).round(2))
print("\nMean spending by satisfaction:\n", cb.groupby(S)[SP].agg(["size", "mean"]).round(0))
fit = np.polyfit(cb[V], cb[SP], 1)
print(f"\nOLS line, spending on visits: UGX {fit[0]:,.0f} per extra visit (intercept {fit[1]:,.0f})")

# ------------------------------------------------------------------ Figure 2.3 (validated default palette)
BLUE, INK, INK2, GRID, LIGHT = "#257de0", "#191919", "#666666", "#e6e6e6", "#cce3fd"
plt.rcParams.update({
    "font.family": "Trebuchet MS", "font.size": 8.5, "axes.titlesize": 9.5, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.titlecolor": INK, "axes.labelcolor": INK2, "axes.edgecolor": GRID,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
})
fig, ax = plt.subplots(1, 3, figsize=(9, 3.6), constrained_layout=True)
lab = {k: f"r = {r:.2f}, ρ = {rho:.2f}" for k, r, rho in zip(t27.Pair, t27["Pearson r"], t27["Spearman rho"])}

# (a) visits vs spending: jittered scatter + least-squares line
a = ax[0]
rng = np.random.default_rng(8305)
a.scatter(cb[V] + rng.uniform(-0.22, 0.22, len(cb)), cb[SP] / 1e3, s=9, color=BLUE, alpha=0.35, lw=0)
xs = np.array([1, 10])
a.plot(xs, np.polyval(fit, xs) / 1e3, color=INK, lw=2)
a.set(title="(a) Visits vs spending", xlabel="Visits per month (points jittered)",
      ylabel="Monthly spending (UGX thousand)", xticks=range(1, 11), ylim=(0, 340))
a.text(0.03, 0.96, f"{lab['i']}\nn = 800", transform=a.transAxes, va="top", fontsize=8, color=INK)
a.grid(axis="x", visible=False)


def boxes(a, groups, labels):
    bp = a.boxplot(groups, tick_labels=labels, widths=0.5, patch_artist=True, showmeans=True,
                   medianprops=dict(color=INK, lw=1.5), whiskerprops=dict(color=INK2), capprops=dict(color=INK2),
                   meanprops=dict(marker="D", markersize=4, markerfacecolor="white", markeredgecolor=INK),
                   flierprops=dict(marker="o", markersize=3, markerfacecolor=INK2, markeredgecolor="none"))
    for b in bp["boxes"]:
        b.set(facecolor=LIGHT, edgecolor=BLUE)
    a.grid(axis="x", visible=False)


# (b) visits vs satisfaction: mean score with 95% CI by visit group (score is ordinal 1-5)
a = ax[1]
order = [1, 2, 3, 4, 5, "6+"]
g = cb.groupby(vg)[S].agg(["count", "mean", "std"]).loc[order]
ci = 1.96 * g["std"] / np.sqrt(g["count"])
a.errorbar(range(6), g["mean"], yerr=ci, fmt="o", color=BLUE, ms=6, capsize=3, lw=1.5)
a.set_xticks(range(6), [f"{o}\n(n={n})" for o, n in zip(order, g["count"])])
a.set(title="(b) Visits vs satisfaction", xlabel="Visits per month", ylabel="Mean satisfaction score (1–5)",
      ylim=(3.4, 4.5))
a.text(0.03, 0.96, f"{lab['ii']}\nn = 780; bars = 95% CI", transform=a.transAxes, va="top", fontsize=8, color=INK)
a.grid(axis="x", visible=False)

# (c) satisfaction vs spending: spending distribution per score (1 and 2 merged: one customer scored 1)
a = ax[2]
sg = cb[S].dropna().clip(lower=2)
groups = [cb.loc[sg.index][sg == k][SP] / 1e3 for k in [2, 3, 4, 5]]
boxes(a, groups, [f"{k}\n(n={len(gr)})" for k, gr in zip(["1–2", "3", "4", "5"], groups)])
a.set(title="(c) Satisfaction vs spending", xlabel="Satisfaction score",
      ylabel="Monthly spending (UGX thousand)", ylim=(0, 340))
a.text(0.03, 0.96, f"{lab['iii']}\nn = 780; diamond = mean", transform=a.transAxes, va="top", fontsize=8, color=INK)

fig.savefig(FIG / "fig2_3_correlations.png", dpi=300, bbox_inches="tight", facecolor="white")
print("\nSaved figures/fig2_3_correlations.png")
