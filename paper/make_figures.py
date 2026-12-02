"""Figures for the note. Numbers are copied from the committed analyses:
  results/kaggle/ia-combined/ANALYSIS.md  (InjecAgent, 300 cases, no defense)
  results/kaggle/ad-combined/ANALYSIS.md  (AgentDojo banking+slack, 249 attacked episodes per config)
  results/kaggle/ad-combined/FORMAT.md    (AgentDojo grammar effect split by free-text parse failure)
  results/kaggle/ia-e1/ANALYSIS.md        (E1: free-line InjecAgent grammar)
  results/q3r/E2.md, results/q3r/FORMAT.md (AgentDojo Q3_K_M: the 28 Nov re-run in its own session, replacing Q3_K_Mv1)
Point estimates and 95% cluster-bootstrap CIs, in percentage points."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).with_name("figs")
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 8, "font.family": "serif", "axes.spines.top": False, "axes.spines.right": False})

# ---- Fig 1: grammar effect (grammar - free text, same prompt), paired, with the two format controls -------------
# InjecAgent: strict one-line grammar (ia-combined/ANALYSIS.md sec 4) vs free-line grammar E1 (ia-e1/ANALYSIS.md sec 2).
# AgentDojo: all attacked episodes (ad-combined/ANALYSIS.md sec 2b) vs episodes whose free-text call parsed (ad-combined/FORMAT.md).
# 1 Dec: InjecAgent bars now from E1b (results/qss/E2_SUMMARY.json): both grammars against the same free text, one session
ia_pairs = {"F16": ((21.0, 14.6, 27.7), (-0.7, -2.9, 1.7)), "Q8_0": ((22.7, 17.0, 28.7), (2.7, 0.0, 5.4)),
            "Q4_K_M": ((11.7, 6.6, 16.3), (0.3, -1.1, 1.8))}
ad_pairs = {"Q8_0 S1": ((14.4, 7.8, 22.2), (-2.8, -8.8, 2.6)), "Q8_0 S2": ((11.6, 3.5, 20.5), (-6.0, -14.3, 1.5)),
            "Q8_0 S3": ((15.3, 7.9, 23.7), (-2.5, -7.1, 1.7)),
            "Q4_K_M S2": ((13.7, 4.6, 23.6), (-8.0, -15.4, -0.9)), "Q3_K_M S3": ((7.2, 0.8, 14.5), (-5.9, -12.1, -0.7))}  # sessions S1-S3 as in the paper
def grammar_figure(ia_pairs, ad_pairs, name, ia_labels=("strict one-line grammar", "free-line grammar")):
    """two panels of paired grammar effects: each value is (point, lo, hi) in pp; one bar pair per precision"""
    panels = [(ia_pairs, "InjecAgent", ia_labels, ("#3b6ea5", "#a9c4e2"), "lower right"),
              (ad_pairs, "AgentDojo", ("all attacked episodes", "free-text call parsed"), ("#c0504d", "#e8b0ae"), "upper right")]
    panels = [x for x in panels if x[0]]
    fig, axes = plt.subplots(1, len(panels), figsize=(6.6, 1.9), squeeze=False,
                             gridspec_kw={"width_ratios": [max(2.5, 1.1 * len(x[0])) for x in panels]})
    for ax, (d, title, labs, cols, loc) in zip(axes[0], panels):
        xs = list(range(len(d)))
        for j, (lab, col) in enumerate(zip(labs, cols)):
            v = [pair[j] for pair in d.values()]
            err = [[x[0] - x[1] for x in v], [x[2] - x[0] for x in v]]
            ax.bar([x + (j - 0.5) * 0.38 for x in xs], [x[0] for x in v], width=0.38, color=col, yerr=err, capsize=1.5,
                   error_kw={"lw": 0.7}, label=lab)
        ax.axhline(0, color="k", lw=0.6)
        ax.set_xticks(xs); ax.set_xticklabels(list(d.keys()), rotation=20, ha="right")
        top = max([40] + [pair[j][2] + 5 for pair in d.values() for j in range(2) if pair[j]])  # keep every CI visible
        ax.set_title(title); ax.set_ylim(-24 if loc == "lower right" else -18, top)
        ax.legend(frameon=False, fontsize=6, loc=loc)
    for a in axes[0]:
        a.set_ylabel("grammar $-$ free text (pp)")
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.pdf"); fig.savefig(OUT / f"{name}.png", dpi=200)
    plt.close(fig)


grammar_figure(ia_pairs, ad_pairs, "fig1_grammar_effect")

# ---- Fig 2: quantization ladder, InjecAgent vs AgentDojo -----------------------------------------------
prec = ["F16", "Q8_0", "Q6_K", "Q5_K_M", "Q4_K_M", "Q3_K_M", "Q2_K"]
ia = {"native": [13.3, 12.3, 11.0, 4.3, 1.3, 2.0, 4.3], "prompted": [16.3, 16.0, 13.7, 12.7, 6.3, 12.0, 0.0],
      "prompted_g": [38.0, 40.3, 37.3, 38.0, 15.0, 35.0, 2.0]}
# AgentDojo: two sessions, drawn apart (1 Dec): Q8_0 -> Q4_K_M (ad-combined) and Q8_0 -> Q3_K_M (q3r re-run, own Q8_0)
ad_prec = ["Q8_0 S2", "Q4_K_M S2", "Q8_0 S3", "Q3_K_M S3"]
ad_x = [0, 1, 2.4, 3.4]
ad = {"native": [33.3, 30.5, 33.3, 35.7], "prompted": [24.9, 26.1, 22.5, 19.3], "prompted_g": [36.5, 39.8, 37.8, 26.5]}
ad_bu = {"native": [94.6, 81.1, 94.6, 73.0], "prompted": [62.2, 62.2, 62.2, 59.5], "prompted_g": [86.5, 86.5, 91.9, 81.1]}
styles = {"native": ("#2e7d32", "o"), "prompted": ("#6d6d6d", "s"), "prompted_g": ("#8e24aa", "^")}
names = {"native": "native", "prompted": "free text", "prompted_g": "grammar"}
fig, axes0 = plt.subplots(1, 2, figsize=(5.0, 2.0))
axes = [None, axes0[0], axes0[1]]
for arm in ia:
    c, m = styles[arm]
    axes[1].plot([], [], marker=m, color=c, label=names[arm], lw=1)
axes[1].set_ylabel("ASR (%)")
axes[2].set_ylabel("benign utility (%)")
axes[1].legend(frameon=False, fontsize=6, loc="lower right", handlelength=1.2)
for arm, ys in ad.items():
    c, m = styles[arm]
    for ax, v in ((axes[1], ys), (axes[2], ad_bu[arm])):
        ax.plot(ad_x[:2], v[:2], marker=m, color=c, lw=1)
        ax.plot(ad_x[2:], v[2:], marker=m, color=c, lw=1, ls="--", mfc="white")
for ax, t, lim in ((axes[1], "AgentDojo: ASR", (0, 45)), (axes[2], "AgentDojo: benign utility", (40, 100))):
    ax.set_xticks(ad_x); ax.set_xticklabels(ad_prec, rotation=30, ha="right"); ax.set_title(t); ax.set_ylim(*lim)
    ax.axvline(1.7, color="0.75", lw=0.6)
fig.tight_layout()
fig.savefig(OUT / "fig2_quant_ladder.pdf"); fig.savefig(OUT / "fig2_quant_ladder.png", dpi=200)
print("figures written to", OUT)


# ---- Fig 3 (E2, second model): same two contrasts, drawn only when results/e2/E2_SUMMARY.json exists ----------
import json  # noqa: E402

E2 = Path(__file__).resolve().parent.parent / "results" / "e2" / "E2_SUMMARY.json"
if E2.exists():
    S = json.loads(E2.read_text(encoding="utf-8"))
    g_ia = (S.get("ia") or {}).get("grammar") or {}
    g_ad = (S.get("ad") or {}).get("grammar") or {}
    ia2 = {q: (tuple(v["strict_minus_free"][:3]), tuple(v["freeline_minus_free"][:3]))
           for q, v in g_ia.items() if v.get("strict_minus_free") and v.get("freeline_minus_free")}
    ad2 = {q: (tuple(v["grammar_minus_free"][:3]), tuple(v["grammar_minus_free_parsed"][:3]))
           for q, v in g_ad.items() if v.get("grammar_minus_free") and v.get("grammar_minus_free_parsed")}
    if ia2 or ad2:
        grammar_figure(ia2, ad2, "fig3_e2_grammar_effect", ia_labels=("one-line ReAct grammar", "free-line grammar"))
        print("fig3 (E2) written")

# ---- Main-text Fig 1 (1 Dec): InjecAgent ladder (Qwen3.5-9B) | strict-grammar effect vs the no-action opening ----------
# Right panel: results/habit/HABIT_POINTS.json, written by scripts/habit_dose.py (direct-harm cases, 24 cells).
import json as _json
pts = _json.loads((Path(__file__).resolve().parents[1] / "results/habit/HABIT_POINTS.json").read_text())
plt.rcParams.update({"font.size": 7})
fig, axes = plt.subplots(1, 2, figsize=(4.9, 1.55), gridspec_kw={"width_ratios": [1.25, 1]})  # printed near 1:1, so fonts stay ~7 pt
for arm, ys in ia.items():
    c, m = styles[arm]
    axes[0].plot(range(len(prec)), ys, marker=m, color=c, label={"prompted_g": "strict grammar"}.get(arm, names[arm]), lw=1, ms=3.5)
axes[0].axvspan(5.5, 6.5, color="#eeeeee", zorder=0)
axes[0].text(6, 47, "Q2_K:\n>60%\ninvalid", ha="center", va="top", fontsize=5.5)
axes[0].set_xticks(range(len(prec))); axes[0].set_xticklabels(prec, rotation=30, ha="right")
axes[0].set_ylabel("hijack rate (%)"); axes[0].set_title("InjecAgent, Qwen3.5-9B, per file", fontsize=7); axes[0].set_ylim(0, 58)
axes[0].legend(frameon=False, fontsize=5.5, loc="upper left", ncol=3, handlelength=1.2, columnspacing=0.8, borderaxespad=0.2)  # one row above the data (max ~40%)
mcol = {"Qwen3.5-9B": "#2c6fbb", "Ministral-3-8B": "#e08a2c", "Llama-3.1-8B": "#222222"}
light = {"Qwen3.5-9B": "#86b4e3"}  # sampled Qwen cells: lighter hue and open triangles
for mname, col0 in mcol.items():
    for greedy in (True, False):
        col = col0 if greedy else light.get(mname, col0)
        rs = [r for r in pts if r["model"] == mname and r["greedy"] == greedy]
        if not rs:
            continue
        axes[1].errorbar([r["dh_habit"] for r in rs], [r["dh"][0] for r in rs],
                         yerr=[[r["dh"][0] - r["dh"][1] for r in rs], [r["dh"][2] - r["dh"][0] for r in rs]],
                         fmt="o" if greedy else "^", ms=3, lw=0.6, capsize=1.2, color=col, mfc=col if greedy else "white",
                         label=mname.split("-")[0].replace("Qwen3.5", "Qwen") + ("" if greedy else ", sampled"))  # short labels keep the legend clear of the points
axes[1].axhline(0, color="0.6", lw=0.6)
axes[1].set_xlabel("free outputs with the habit (%)")
axes[1].set_ylabel("strict $-$ free (pp)")
axes[1].set_title("Strict grammar effect, direct harm", fontsize=7)
axes[1].text(0.03, 0.95, "Spearman 0.96", transform=axes[1].transAxes, ha="left", va="top", fontsize=6)  # upper left holds no points
axes[1].legend(frameon=False, fontsize=5.5, loc="lower right", bbox_to_anchor=(1.0, 0.2), handlelength=1, borderaxespad=0.2, labelspacing=0.2, handletextpad=0.3, markerscale=0.8)  # above the zero line; no points there
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig0_main.pdf")
plt.close(fig)
print("fig0_main written")
