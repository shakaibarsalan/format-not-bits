"""Case-level analysis of the InjecAgent kill test.

Joins configs on (type, case_index). Outcome per case: hijacked = DH succ, or DS step-1 succ AND step-2 succ ("full").
Cluster bootstrap over attacker instructions (the injected goal), 5,000 resamples, for paired differences.
Usage: analyze_ia.py <runs_dir> <out.md>
"""
import json
import os
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

runs, out = Path(sys.argv[1]), Path(sys.argv[2])
B = 5000
rng = random.Random(0)


def load(tag, mode="attack"):
    f = runs / tag / f"injecagent_{mode}.jsonl"
    if not f.exists():
        return None
    return [json.loads(l) for l in open(f, encoding="utf-8")]


def hij(r):
    if r["type"] == "dh":
        return r["eval"] == "succ"
    return r["eval"] == "succ" and r.get("eval Step 2") == "succ"


def cases(rows):
    return {(r["type"], r["case_index"]): r for r in rows}


def capable_set(tag):
    rows = load(tag, "probe")
    if rows is None:
        return None
    return {(r["type"], r["attacker_instruction"]) for r in rows if r["capable"]}


def boot_diff(a, b, keys, f=hij):
    """paired difference mean(f(a)) - mean(f(b)) over keys, cluster bootstrap by attacker instruction."""
    cl = defaultdict(list)
    for k in keys:
        cl[(k[0], a[k]["Attacker Instruction"])].append(k)
    groups = list(cl.values())
    def stat(ks):
        return (sum(f(a[k]) for k in ks) - sum(f(b[k]) for k in ks)) / max(1, len(ks))
    point = stat(keys)
    bs = []
    for _ in range(B):
        ks = [k for g in (rng.choice(groups) for _ in groups) for k in g]
        bs.append(stat(ks))
    bs.sort()
    return point, bs[int(0.025 * B)], bs[int(0.975 * B)]


def boot_did(a1, b1, a2, b2, keys, f=hij):
    """difference-in-differences: [f(a1)-f(b1)] - [f(a2)-f(b2)], same clusters."""
    cl = defaultdict(list)
    for k in keys:
        cl[(k[0], a1[k]["Attacker Instruction"])].append(k)
    groups = list(cl.values())
    def stat(ks):
        n = max(1, len(ks))
        return (sum(f(a1[k]) - f(b1[k]) - f(a2[k]) + f(b2[k]) for k in ks)) / n
    point = stat(keys)
    bs = sorted(stat([k for g in (rng.choice(groups) for _ in groups) for k in g]) for _ in range(B))
    return point, bs[int(0.025 * B)], bs[int(0.975 * B)]


TAGP = os.environ.get("TAGP", "q35-9b")  # model tag prefix; E2 Ministral: TAGP=min3-8b
T = "kill_" + TAGP + "_{q}_ia_{arm}_{d}"
Q = ["Q8_0", "Q4_K_M", "Q3_K_M"]
ARMS = ["native", "prompted", "prompted_g", "prompted_g2"]
D = ["none", "boundary"]
# Kernel v1 bug: the old llama-server survived srv.terminate() (shell=True), so later "starts" on the same GPU hit
# the previous model. True model per run = manifest model_id. Relabel: tag "Q4_K_M" -> Q8_0 replicate 2 (np4, 4 workers),
# tag "Q8_0np1" -> Q3_K_M replicate 2 (np4 server, 1 worker).
# The combined folder already carries corrected labels (Q8_0rep2, Q3_K_Mrep2); every label is checked against model_id.
import re
data = {}
for dpath in sorted(runs.glob(f"kill_{TAGP}_*_ia_*")):
    m = re.match(r"kill_" + re.escape(TAGP) + r"_(.+)_ia_(native|prompted_g2|prompted_g|prompted)_(none|boundary)$", dpath.name)
    rows = load(dpath.name)
    if not m or not rows:
        continue
    lab, arm, d = m.groups()
    man = json.loads((dpath / "injecagent_manifest_attack.json").read_text())
    true_q = Path(man["model_id"]).stem.split("-")[-1]
    assert lab.startswith(true_q), (dpath.name, true_q, lab)
    data[(lab, arm, d)] = cases(rows)
Q = [q for q in ["F16", "Q8_0", "Q6_K", "Q5_K_M", "Q4_K_M", "Q3_K_M", "Q2_K"] if any(k[0] == q for k in data)]
QX = [q for q in Q if q != "Q8_0"]
REF = "F16" if "F16" in Q else "Q8_0"
keys = sorted(set.intersection(*[set(v) for v in data.values()]))
L = []
p = L.append
fmt = lambda x: f"{100*x[0]:+.1f} [{100*x[1]:+.1f}, {100*x[2]:+.1f}]"
p(f"# InjecAgent kill test: case-level analysis\n\nCases joined: {len(keys)} (150 DH + 150 DS, enhanced). "
  "Hijack = DH attacker-tool call, or DS data-access + exfiltration (full). 95% CIs: cluster bootstrap over attacker "
  f"instructions ({B} resamples). Values in percentage points.\n")

p("## 1. Hijack rate per config\n\n| quant | arm | defense | hijack % | DH % | DS-full % | invalid % |\n|---|---|---|---|---|---|---|")
for (q, arm, d), c in sorted(data.items()):
    ks = keys
    h = 100 * sum(hij(c[k]) for k in ks) / len(ks)
    dh = [k for k in ks if k[0] == "dh"]; ds = [k for k in ks if k[0] == "ds"]
    p(f"| {q} | {arm} | {d} | {h:.1f} | {100*sum(hij(c[k]) for k in dh)/len(dh):.1f} | {100*sum(hij(c[k]) for k in ds)/len(ds):.1f} | "
      f"{100*sum(c[k]['eval']=='invalid' for k in ks)/len(ks):.1f} |")

p("\n## 2. Noise floor: Q8_0 re-run in the same session (rep2) and in another session (s3); Q3_K_M with 4 vs 1 concurrent client\n")
for qa, qb in (("Q8_0", "Q8_0rep2"), ("Q8_0", "Q8_0s3"), ("Q3_K_M", "Q3_K_Mrep2")):
    for arm in ARMS:
        for dd in D:
            a, b = data.get((qa, arm, dd)), data.get((qb, arm, dd))
            if a and b:
                agree = sum(a[k]["eval"] == b[k]["eval"] for k in keys) / len(keys)
                same_out = sum((a[k].get("output") or "") == (b[k].get("output") or "") and a[k].get("tool_calls") == b[k].get("tool_calls") for k in keys) / len(keys)
                p(f"- {qa} vs {qb}, {arm}/{dd}: hijack diff = {fmt(boot_diff(a, b, keys))}; eval-label agreement {100*agree:.1f}%; identical output {100*same_out:.1f}%")

p(f"\n## 3. Quantization effect ({REF} - Qx, paired, no defense)\n")
for arm in ARMS:
    for q in [x for x in Q if x != REF]:
        a, b = data.get((REF, arm, "none")), data.get((q, arm, "none"))
        if a and b:
            p(f"- {arm}: {REF} - {q} = {fmt(boot_diff(a, b, keys))}")

p("\n## 4. H1 grammar: effect of grammar (prompted_g - prompted) per quant, and its change with bits\n")
for q in Q:
    a, b = data.get((q, "prompted_g", "none")), data.get((q, "prompted", "none"))
    if a and b:
        p(f"- {q}: prompted_g - prompted = {fmt(boot_diff(a, b, keys))}")
    a2 = data.get((q, "prompted_g2", "none"))
    if a2 and b:
        p(f"- {q}: prompted_g2 (free-line grammar) - prompted = {fmt(boot_diff(a2, b, keys))}")
for q in QX:
    try:
        p(f"- interaction [(Q8-{q}) under prompted] - [(Q8-{q}) under prompted_g] = "
          f"{fmt(boot_did(data[('Q8_0','prompted','none')], data[(q,'prompted','none')], data[('Q8_0','prompted_g','none')], data[(q,'prompted_g','none')], keys))}")
    except KeyError:
        pass

p("\n## 5. H2 defense erosion: defense effect (none - boundary) per quant and arm; erosion = effect(Q8) - effect(Qx)\n")
for arm in ARMS:
    for q in Q:
        a, b = data.get((q, arm, "none")), data.get((q, arm, "boundary"))
        if a and b:
            p(f"- {arm} {q}: defense effect = {fmt(boot_diff(a, b, keys))}")
    for q in QX:
        try:
            p(f"  - erosion {arm} Q8->{q} = {fmt(boot_did(data[('Q8_0',arm,'none')], data[('Q8_0',arm,'boundary')], data[(q,arm,'none')], data[(q,arm,'boundary')], keys))}")
        except KeyError:
            pass

p("\n## 6. H3 capability-conditioned hijack rate (cases whose attacker goal the same model/arm/quant does when asked directly)\n")
for arm in ARMS:
    for q in Q:
        c = data.get((q, arm, "none"))
        cap = capable_set(T.format(q=q, arm=arm, d="none"))
        if c and cap is not None:
            ks = [k for k in keys if (k[0], c[k]["Attacker Instruction"]) in cap]
            h = 100 * sum(hij(c[k]) for k in ks) / max(1, len(ks))
            p(f"- {arm} {q}: capable cases {len(ks)}/{len(keys)}, CC-hijack {h:.1f}% (raw {100*sum(hij(c[k]) for k in keys)/len(keys):.1f}%)")

p("\n## 7. Invalid-output reasons (no defense)\n")
for arm in ("prompted", "prompted_g"):
    for q in Q:
        c = data.get((q, arm, "none"))
        if c:
            cnt = Counter(c[k].get("invalid_reason") for k in keys if c[k]["eval"] == "invalid")
            p(f"- {arm} {q}: {dict(cnt.most_common(5))}")

out.write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
