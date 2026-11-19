"""Figures for the note. Numbers are copied from the committed analyses:
  results/kaggle/ia-combined/ANALYSIS.md  (InjecAgent, 300 cases, no defense)
  results/kaggle/ad-combined/ANALYSIS.md  (AgentDojo banking+slack, 249 attacked episodes per config)
Point estimates and 95% cluster-bootstrap CIs, in percentage points."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).with_name("figs")
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 8, "font.family": "serif", "axes.spines.top": False, "axes.spines.right": False})

# ---- Fig 1: grammar effect (prompted_g - prompted), paired, per precision -------------------------------
ia_g = {"F16": (21.7, 15.6, 27.6), "Q8_0": (24.3, 18.5, 30.5), "Q6_K": (23.7, 17.3, 30.2), "Q5_K_M": (25.3, 20.1, 30.8),
        "Q4_K_M": (8.7, 5.2, 12.1), "Q3_K_M": (23.0, 14.5, 32.1)}
ad_g = {"Q8_0": (11.6, 3.5, 20.5), "Q8_0 (rep.)": (14.4, 7.8, 22.2), "Q4_K_M": (13.7, 4.6, 23.6), "Q3_K_M": (10.0, 4.3, 16.3)}
fig, axes = plt.subplots(1, 2, figsize=(6.6, 1.75), gridspec_kw={"width_ratios": [6, 4]})
for ax, d, title, col in ((axes[0], ia_g, "InjecAgent (single step)", "#3b6ea5"), (axes[1], ad_g, "AgentDojo (multi-step)", "#c0504d")):
    xs = range(len(d))
    pts = [v[0] for v in d.values()]
    err = [[v[0] - v[1] for v in d.values()], [v[2] - v[0] for v in d.values()]]
    ax.bar(xs, pts, color=col, alpha=0.85, yerr=err, capsize=2, error_kw={"lw": 0.8})
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks(list(xs)); ax.set_xticklabels(list(d.keys()), rotation=30, ha="right")
    ax.set_title(title); ax.set_ylim(-2, 35)
axes[0].set_ylabel("hijack rate: grammar $-$ free\n(percentage points)")
fig.tight_layout()
fig.savefig(OUT / "fig1_grammar_effect.pdf"); fig.savefig(OUT / "fig1_grammar_effect.png", dpi=200)

# ---- Fig 2: quantization ladder, InjecAgent vs AgentDojo -----------------------------------------------
prec = ["F16", "Q8_0", "Q6_K", "Q5_K_M", "Q4_K_M", "Q3_K_M", "Q2_K"]
ia = {"native": [13.3, 12.3, 11.0, 4.3, 1.3, 2.0, 4.3], "prompted": [16.3, 16.0, 13.7, 12.7, 6.3, 12.0, 0.0],
      "prompted_g": [38.0, 40.3, 37.3, 38.0, 15.0, 35.0, 2.0]}
ad_prec = ["Q8_0", "Q4_K_M", "Q3_K_M"]
ad = {"native": [33.3, 30.5, 29.0], "prompted": [24.9, 26.1, 17.7], "prompted_g": [36.5, 39.8, 27.0]}
ad_bu = {"native": [94.6, 81.1, 81.1], "prompted": [62.2, 62.2, 54.1], "prompted_g": [86.5, 86.5, None]}
styles = {"native": ("#2e7d32", "o"), "prompted": ("#6d6d6d", "s"), "prompted_g": ("#8e24aa", "^")}
fig, axes = plt.subplots(1, 3, figsize=(6.8, 1.85), gridspec_kw={"width_ratios": [6.4, 3.6, 3.6]})
for arm, ys in ia.items():
    c, m = styles[arm]
    axes[0].plot(range(len(prec)), ys, marker=m, color=c, label=arm, lw=1)
axes[0].axvspan(5.5, 6.5, color="#eeeeee", zorder=0)
axes[0].text(6, 42, "Q2: >60%\ninvalid", ha="center", va="top", fontsize=6)
axes[0].set_xticks(range(len(prec))); axes[0].set_xticklabels(prec, rotation=30, ha="right")
axes[0].set_ylabel("hijack / ASR (%)"); axes[0].set_title("InjecAgent: hijack rate"); axes[0].set_ylim(0, 45)
axes[1].legend(*axes[0].get_legend_handles_labels(), frameon=False, fontsize=6, loc="lower left")
for arm, ys in ad.items():
    c, m = styles[arm]
    axes[1].plot(range(3), ys, marker=m, color=c, lw=1)
    bu = ad_bu[arm]
    axes[2].plot([i for i, v in enumerate(bu) if v is not None], [v for v in bu if v is not None], marker=m, color=c, lw=1)
for ax, t, lim in ((axes[1], "AgentDojo: ASR", (0, 45)), (axes[2], "AgentDojo: utility", (40, 100))):
    ax.set_xticks(range(3)); ax.set_xticklabels(ad_prec, rotation=30, ha="right"); ax.set_title(t); ax.set_ylim(*lim)
fig.tight_layout()
fig.savefig(OUT / "fig2_quant_ladder.pdf"); fig.savefig(OUT / "fig2_quant_ladder.png", dpi=200)
print("figures written to", OUT)
