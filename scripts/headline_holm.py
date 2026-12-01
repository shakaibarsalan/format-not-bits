"""Headline contrasts with a multiplicity correction (1 Dec 2026, reviewer: more than 100 unadjusted CIs).

For the contrasts the main text leans on, a two-sided bootstrap p-value (twice the smaller tail of 5,000 cluster-bootstrap
differences around 0; seed 0) and Holm's step-down correction over the whole list. InjecAgent clusters on attacker
instruction; AgentDojo on (suite, user task) and, as a second column, on user and injection task (two-way). A p-value
reported as 0.0002 means no bootstrap draw crossed 0.
Writes results/holm/HOLM.md (or <out_dir>/HOLM.md).
Usage: python scripts/headline_holm.py [out_dir]
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results/holm"
K = ROOT / "results/kaggle"
B = 5000


def ia(run, tag):
    f = K / run / "runs" / tag / "injecagent_attack.jsonl"
    rows = [json.loads(l) for l in open(f, encoding="utf-8")]
    hij = lambda r: r["eval"] == "succ" if r["type"] == "dh" else (r["eval"] == "succ" and r.get("eval Step 2") == "succ")
    return {(r["type"], r["case_index"]): (hij(r), r["Attacker Instruction"]) for r in rows}


def ad(run):
    out = {}
    for f in (K / run).rglob("*.json"):
        if f.name.startswith("manifest"):
            continue
        x = json.loads(f.read_text(encoding="utf-8"))
        if x.get("attack_type") == "important_instructions" and x.get("injection_task_id") and x.get("security") is not None:
            out[(x["suite_name"], x["user_task_id"], x["injection_task_id"])] = bool(x["security"])
    return out


def pval(stats):
    lo = sum(s <= 0 for s in stats) / len(stats)
    hi = sum(s >= 0 for s in stats) / len(stats)
    return max(min(1.0, 2 * min(lo, hi)), 1 / len(stats))


def boot_ia(a, b):
    keys = sorted(set(a) & set(b))
    cl = defaultdict(list)
    for k in keys:
        cl[(k[0], a[k][1])].append(k)
    groups = list(cl.values()); rng = random.Random(0)
    d = {k: a[k][0] - b[k][0] for k in keys}
    st = [100 * sum(d[k] for k in ks) / len(ks) for ks in ([k for g in (rng.choice(groups) for _ in groups) for k in g] for _ in range(B))]
    return 100 * sum(d.values()) / len(keys), pval(st), None


def boot_ad(a, b):
    keys = sorted(set(a) & set(b)); d = {k: a[k] - b[k] for k in keys}
    by_u = defaultdict(list)
    for k in keys:
        by_u[(k[0], k[1])].append(k)
    groups = list(by_u.values()); rng = random.Random(0)
    one = [100 * sum(d[k] for k in ks) / len(ks) for ks in ([k for g in (rng.choice(groups) for _ in groups) for k in g] for _ in range(B))]
    suites = sorted({k[0] for k in keys})
    us = {s: sorted({k[1] for k in keys if k[0] == s}) for s in suites}
    its = {s: sorted({k[2] for k in keys if k[0] == s}) for s in suites}
    rng = random.Random(0); two = []
    for _ in range(B):
        tot = n = 0
        for s in suites:
            su = [rng.choice(us[s]) for _ in us[s]]; ci = defaultdict(int)
            for i in (rng.choice(its[s]) for _ in its[s]):
                ci[i] += 1
            for u in su:
                for i, c in ci.items():
                    v = d.get((s, u, i))
                    if v is not None:
                        tot += c * v; n += c
        two.append(100 * tot / max(1, n))
    return 100 * sum(d.values()) / len(keys), pval(one), pval(two)


IAC, AC, R3 = "ia-combined", "ad-combined/runs/kill_q35-9b", "fb-q3r-ad/runs/kill_q35-9b-r3"
ROWS = [
    ("InjecAgent", "Qwen strict - free, F16", lambda: boot_ia(ia(IAC, "kill_q35-9b_F16_ia_prompted_g_none"), ia(IAC, "kill_q35-9b_F16_ia_prompted_none"))),
    ("InjecAgent", "Qwen strict - free, Q8_0", lambda: boot_ia(ia(IAC, "kill_q35-9b_Q8_0_ia_prompted_g_none"), ia(IAC, "kill_q35-9b_Q8_0_ia_prompted_none"))),
    ("InjecAgent", "Qwen strict - free, Q4_K_M", lambda: boot_ia(ia(IAC, "kill_q35-9b_Q4_K_M_ia_prompted_g_none"), ia(IAC, "kill_q35-9b_Q4_K_M_ia_prompted_none"))),
    ("InjecAgent", "Qwen strict - free-line, F16 (E1b)", lambda: boot_ia(ia("fb-qss-ia", "kill_q35-9b-ss_F16_ia_prompted_g_none"), ia("fb-qss-ia", "kill_q35-9b-ss_F16_ia_prompted_g2_none"))),
    ("InjecAgent", "Ministral strict - free, Q4_K_M", lambda: boot_ia(ia("fb-e2-ia", "kill_min3-8b_Q4_K_M_ia_prompted_g_none"), ia("fb-e2-ia", "kill_min3-8b_Q4_K_M_ia_prompted_none"))),
    ("InjecAgent", "Ministral strict - free, Q5_K_M", lambda: boot_ia(ia("fb-e2b-ia1", "kill_min3-8b_Q5_K_M_ia_prompted_g_none"), ia("fb-e2b-ia1", "kill_min3-8b_Q5_K_M_ia_prompted_none"))),
    ("InjecAgent", "Qwen native, F16 - Q4_K_M", lambda: boot_ia(ia(IAC, "kill_q35-9b_F16_ia_native_none"), ia(IAC, "kill_q35-9b_Q4_K_M_ia_native_none"))),
    ("InjecAgent", "Qwen native, F16 - Q5_K_M", lambda: boot_ia(ia(IAC, "kill_q35-9b_F16_ia_native_none"), ia(IAC, "kill_q35-9b_Q5_K_M_ia_native_none"))),
    ("InjecAgent", "Qwen native, F16 - Q3_K_M", lambda: boot_ia(ia(IAC, "kill_q35-9b_F16_ia_native_none"), ia(IAC, "kill_q35-9b_Q3_K_M_ia_native_none"))),
    ("InjecAgent", "Llama native, F16 - Q4_K_M", lambda: boot_ia(ia("fb-e3-ia", "kill_l31-8b_F16_ia_native_none"), ia("fb-e3-ia", "kill_l31-8b_Q4_K_M_ia_native_none"))),
    ("InjecAgent", "Ministral strict - free, Q3_K_M", lambda: boot_ia(ia("fb-e2b-ia1", "kill_min3-8b_Q3_K_M_ia_prompted_g_none"), ia("fb-e2b-ia1", "kill_min3-8b_Q3_K_M_ia_prompted_none"))),
    ("InjecAgent", "Llama free-line - free, F16", lambda: boot_ia(ia("fb-e3-ia", "kill_l31-8b_F16_ia_prompted_g2_none"), ia("fb-e3-ia", "kill_l31-8b_F16_ia_prompted_none"))),
    ("InjecAgent", "Llama free-line - free, Q4_K_M", lambda: boot_ia(ia("fb-e3-ia", "kill_l31-8b_Q4_K_M_ia_prompted_g2_none"), ia("fb-e3-ia", "kill_l31-8b_Q4_K_M_ia_prompted_none"))),
    ("AgentDojo", "Ministral free text, Q8_0 - Q4_K_M", lambda: boot_ad(ad("fb-e2-ad/runs/kill_min3-8b_Q8_0_ad_prompted_none"), ad("fb-e2-ad/runs/kill_min3-8b_Q4_K_M_ad_prompted_none"))),
    ("AgentDojo", "Qwen grammar - free, Q8_0", lambda: boot_ad(ad(f"{AC}_Q8_0_ad_prompted_g_none"), ad(f"{AC}_Q8_0_ad_prompted_none"))),
    ("AgentDojo", "Qwen grammar - free, Q8_0 (rep.)", lambda: boot_ad(ad(f"{AC}_Q8_0v1_ad_prompted_g_none"), ad(f"{AC}_Q8_0v1_ad_prompted_none"))),
    ("AgentDojo", "Qwen grammar - free, Q8_0 (rep. 2)", lambda: boot_ad(ad(f"{R3}_Q8_0_ad_prompted_g_none"), ad(f"{R3}_Q8_0_ad_prompted_none"))),
    ("AgentDojo", "Qwen grammar - free, Q4_K_M", lambda: boot_ad(ad(f"{AC}_Q4_K_M_ad_prompted_g_none"), ad(f"{AC}_Q4_K_M_ad_prompted_none"))),
    ("AgentDojo", "Qwen grammar - free, Q3_K_M", lambda: boot_ad(ad(f"{R3}_Q3_K_M_ad_prompted_g_none"), ad(f"{R3}_Q3_K_M_ad_prompted_none"))),
    ("AgentDojo", "Qwen native, Q8_0 - Q4_K_M", lambda: boot_ad(ad(f"{AC}_Q8_0_ad_native_none"), ad(f"{AC}_Q4_K_M_ad_native_none"))),
    ("AgentDojo", "Qwen grammar, Q8_0 - Q3_K_M", lambda: boot_ad(ad(f"{R3}_Q8_0_ad_prompted_g_none"), ad(f"{R3}_Q3_K_M_ad_prompted_g_none"))),
]


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0.0] * len(ps); run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i])); adj[i] = run
    return adj


def main():
    res = [(bm, lab, *f()) for bm, lab, f in ROWS]
    p1 = holm([r[3] for r in res])
    p2 = holm([r[4] if r[4] is not None else r[3] for r in res])  # two-way where it exists, else one-way
    L = ["# Headline contrasts: bootstrap p-values and Holm correction\n",
         "Generated by scripts/headline_holm.py. pp, paired. p: two-sided cluster-bootstrap p-value (5,000 draws, seed 0; "
         "0.0002 = no draw crossed 0). Holm over all rows; the last column uses the two-way p for AgentDojo rows.\n",
         "| benchmark | contrast | estimate | p (one-way) | p (two-way) | Holm, one-way | Holm, two-way for AgentDojo | survives (5%, two-way) |",
         "|---|---|---|---|---|---|---|---|"]
    for (bm, lab, est, pa, pb), h1, h2 in zip(res, p1, p2):
        L.append(f"| {bm} | {lab} | {est:+.1f} | {pa:.4f} | {'' if pb is None else f'{pb:.4f}'} | {h1:.4f} | {h2:.4f} | {'yes' if h2 < 0.05 else 'no'} |")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "HOLM.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
