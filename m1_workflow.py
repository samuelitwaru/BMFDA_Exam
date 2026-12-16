"""Milestone 1(e): analytical workflow diagram -> figures/fig1_1_workflow.png"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).parent / "figures" / "fig1_1_workflow.png"
OUT.parent.mkdir(exist_ok=True)

NAVY, BORDER, TEXT, MUTED = "#1F3A5F", "#8EA9C8", "#1A1A1A", "#555555"
FILL = {"core": "#E8EEF6", "model": "#EAF3EA", "report": "#FBF1E3"}
plt.rcParams["font.family"] = "Trebuchet MS"

fig, ax = plt.subplots(figsize=(6.5, 7.6))
ax.set_xlim(0, 6.5); ax.set_ylim(-0.08, 7.6); ax.axis("off")

H = 0.86  # box height


def box(x, y, w, title, body, tag, kind="core", h=H, tag_bottom=False):
    """Box with lower-left corner (x, y): bold title, activities, milestone tag."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=FILL[kind], ec=BORDER, lw=1.1))
    ax.text(x + 0.12, y + h - 0.14, title, ha="left", va="top", fontsize=9.5, weight="bold", color=NAVY,
            linespacing=1.15)
    if tag_bottom:
        ax.text(x + w - 0.1, y + 0.08, tag, ha="right", va="bottom", fontsize=8, color=MUTED, style="italic")
    else:
        ax.text(x + w - 0.1, y + h - 0.14, tag, ha="right", va="top", fontsize=8, color=MUTED, style="italic")
    title_lines = title.count("\n") + 1
    ax.text(x + 0.12, y + h - 0.14 - 0.2 * title_lines - 0.08, body, ha="left", va="top", fontsize=8,
            color=TEXT, linespacing=1.25)
    return x, y, w


def arrow(p, q, color=NAVY, **kw):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, color=color, lw=1.2,
                                 shrinkA=0, shrinkB=0, **kw))


X, W = 0.75, 5.6           # main column
ys = [6.62, 5.42, 4.22, 2.45, 1.22, 0.0]
H4 = 1.3

b1 = box(X, ys[0], W, "1. Business understanding",
         "Define management problems, project objectives and analytical questions.", "Milestone 1")
b2 = box(X, ys[1], W, "2. Data preparation",
         "Inspect the six datasets with the data dictionary; handle missing values,\nduplicates, inconsistencies and outliers; merge customers and transactions.",
         "Milestone 2(a)–(b)")
b3 = box(X, ys[2], W, "3. Exploratory data analysis",
         "Descriptive statistics, visualisations, correlations and\nbranch revenue and expense comparisons.", "Milestone 2(c)–(e)")
half = (W - 0.2) / 2
b4a = box(X, ys[3], half, "4a. Statistical and\npredictive modelling",
          "Spending regression (OLS), churn\nlogistic regression, churn probabilities.", "Milestone 3", "model",
          h=H4, tag_bottom=True)
b4b = box(X + half + 0.2, ys[3], half, "4b. Financial and\ninvestment analytics",
          "Ratios, budget variances, NPV, IRR,\npayback, portfolio risk, Sharpe ratio.", "Milestone 4", "model",
          h=H4, tag_bottom=True)
b5 = box(X, ys[4], W, "5. Interpretation",
         "Test significance and model adequacy, explain results in the context of\nNile Retailers, and note the limitations.", "Milestones 3–4")
b6 = box(X, ys[5], W, "6. Management reporting",
         "Integrated report, key visualisations and five evidence-based\nrecommendations for management.", "Milestone 5", "report")

cx = X + W / 2
for top, bottom in ((ys[0], ys[1]), (ys[1], ys[2]), (ys[4], ys[5])):
    arrow((cx, top), (cx, bottom + H))
for bx in (X + half / 2, X + half + 0.2 + half / 2):   # 3 -> 4a/4b -> 5
    arrow((bx, ys[2]), (bx, ys[3] + H4))
    arrow((bx, ys[3]), (bx, ys[4] + H))

# feedback loop: interpretation -> data preparation
fx = 0.38
ax.plot([X, fx, fx], [ys[4] + H / 2, ys[4] + H / 2, ys[1] + H / 2], color=MUTED, lw=1.1, ls="--")
arrow((fx, ys[1] + H / 2), (X, ys[1] + H / 2), color=MUTED, ls="--")
ax.text(fx - 0.1, (ys[4] + ys[1] + H) / 2, "Feedback: refine data and models", rotation=90,
        ha="center", va="center", fontsize=8, color=MUTED, style="italic")

fig.savefig(OUT, dpi=300, bbox_inches="tight", facecolor="white")
print("saved", OUT)
