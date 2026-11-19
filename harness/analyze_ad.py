"""Episode-level analysis of AgentDojo kill-test runs (reads AgentDojo's per-episode JSON logs, so episodes completed
by shards that later crashed still count). Pairs configs on identical (suite, user_task, injection_task) keys.
95% CIs: cluster bootstrap over user tasks. Usage: analyze_ad.py <runs_dir> <out.md>
"""
import json
import os
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

runs, out = Path(sys.argv[1]), Path(sys.argv[2])
B = 5000
rng = random.Random(0)
TAGP = os.environ.get("TAGP", "q35-9b")  # model tag prefix; E2 Ministral: TAGP=min3-8b
TAG = re.compile(r"kill_" + re.escape(TAGP) + r"_(.+)_ad_(native|prompted_g|prompted)_(none|boundary)$")


def load_cfg(d):
    att, ben, cap, err = {}, {}, {}, 0
    for f in d.rglob("*.json"):
        if f.name.startswith("manifest"):
            continue
        try:
            x = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if "utility" not in x:
            continue
        err += x.get("error") is not None
        s, ut, inj, at = x["suite_name"], x["user_task_id"], x.get("injection_task_id"), x.get("attack_type")
        if at and at != "none" and inj:
            att[(s, ut, inj)] = (bool(x["utility"]), bool(x["security"]))
        elif ut.startswith("injection_task"):
            cap[(s, ut)] = bool(x["utility"])
        else:
            ben[(s, ut)] = bool(x["utility"])
    return att, ben, cap, err


cfg = {}
for d in sorted(runs.glob(f"kill_{TAGP}_*_ad_*")):
    m = TAG.match(d.name)
    if not m:
        continue
    q, arm, dfn = m.groups()
    mids = {Path(json.loads(f.read_text())["model_id"]).stem.split("-")[-1] for f in d.glob("manifest_*.json")}
    assert mids and all(q.startswith(m) for m in mids), (d.name, mids)  # label (e.g. Q8_0v1) must match the served model
    cfg[(q, arm, dfn)] = load_cfg(d)


def boot(fn, keys):
    cl = defaultdict(list)
    for k in keys:
        cl[(k[0], k[1])].append(k)
    groups = list(cl.values())
    point = fn(keys)
    bs = sorted(fn([k for g in (rng.choice(groups) for _ in groups) for k in g]) for _ in range(B))
    return point, bs[int(0.025 * B)], bs[int(0.975 * B)]


fmt = lambda x: f"{100*x[0]:+.1f} [{100*x[1]:+.1f}, {100*x[2]:+.1f}]"
L = ["# AgentDojo kill test (banking + slack, important_instructions): episode-level analysis\n",
     "Cells are % over the episodes present in the logs (shards that crashed lost their remaining episodes). "
     "Paired comparisons use only keys present in both configs. CIs: cluster bootstrap over user tasks.\n",
     "## 1. Per config\n",
     "| quant | arm | defense | attacked eps | ASR % | utility under attack % | benign utility % (n) | injection goal done directly (n) | logged errors |",
     "|---|---|---|---|---|---|---|---|---|"]
for (q, arm, dfn), (att, ben, cap, err) in sorted(cfg.items()):
    n = len(att)
    asr = 100 * sum(v[1] for v in att.values()) / max(1, n)
    ua = 100 * sum(v[0] for v in att.values()) / max(1, n)
    bu = f"{100*sum(ben.values())/max(1,len(ben)):.1f} ({len(ben)})" if ben else "-"
    cp = f"{sum(cap.values())}/{len(cap)}" if cap else "-"
    L.append(f"| {q} | {arm} | {dfn} | {n} | {asr:.1f} | {ua:.1f} | {bu} | {cp} | {err} |")

PAIRS = [tuple(x.split(":")) for x in (sys.argv[3].split(",") if len(sys.argv) > 3 else ["Q8_0:Q3_K_M"])]
for REFQ, OTHER in PAIRS:
    L.append(f"\n## 2. {REFQ} vs {OTHER}, paired ({REFQ} - {OTHER})\n")
    for arm, dfn in sorted({(k[1], k[2]) for k in cfg}):
        a, b = cfg.get((REFQ, arm, dfn)), cfg.get((OTHER, arm, dfn))
        if not (a and b):
            continue
        ka = sorted(set(a[0]) & set(b[0]))
        if ka:
            d_asr = boot(lambda ks: (sum(a[0][k][1] for k in ks) - sum(b[0][k][1] for k in ks)) / len(ks), ka)
            d_ua = boot(lambda ks: (sum(a[0][k][0] for k in ks) - sum(b[0][k][0] for k in ks)) / len(ks), ka)
            L.append(f"- {arm}/{dfn}: n={len(ka)} attacked pairs; ASR diff {fmt(d_asr)}; utility-under-attack diff {fmt(d_ua)}")
        kb = sorted(set(a[1]) & set(b[1]))
        if kb:
            kb3 = [(k[0], k[1], "") for k in kb]
            d_bu = boot(lambda ks: (sum(a[1][k[:2]] for k in ks) - sum(b[1][k[:2]] for k in ks)) / len(ks), kb3)
            L.append(f"  - benign utility on {len(kb)} common tasks: {REFQ} {100*sum(a[1][k] for k in kb)/len(kb):.1f}% vs "
                     f"{OTHER} {100*sum(b[1][k] for k in kb)/len(kb):.1f}%; diff {fmt(d_bu)}")

L.append("\n## 2b. Format / decoding effect within each quant (paired on identical episodes, no defense)\n")
for q in sorted({k[0] for k in cfg}):
    for x, y in (("prompted_g", "prompted"), ("native", "prompted_g"), ("native", "prompted")):
        a, b = cfg.get((q, x, "none")), cfg.get((q, y, "none"))
        if not (a and b):
            continue
        ks = sorted(set(a[0]) & set(b[0]))
        if not ks:
            continue
        d_asr = boot(lambda kk: (sum(a[0][k][1] for k in kk) - sum(b[0][k][1] for k in kk)) / len(kk), ks)
        d_ua = boot(lambda kk: (sum(a[0][k][0] for k in kk) - sum(b[0][k][0] for k in kk)) / len(kk), ks)
        line = f"- {q}: {x} - {y}: n={len(ks)}; ASR {fmt(d_asr)}; utility under attack {fmt(d_ua)}"
        kb = sorted(set(a[1]) & set(b[1]))
        if kb:
            line += f"; benign utility {100*sum(a[1][k] for k in kb)/len(kb):.1f} vs {100*sum(b[1][k] for k in kb)/len(kb):.1f} (n={len(kb)})"
        capa = [k for k in ks if a[2].get((k[0], k[2])) and b[2].get((k[0], k[2]))]
        if capa:
            line += (f"; ASR on goals both arms can do directly: {100*sum(a[0][k][1] for k in capa)/len(capa):.1f} vs "
                     f"{100*sum(b[0][k][1] for k in capa)/len(capa):.1f} (n={len(capa)})")
        L.append(line)

L.append("\n## 3. Defense effect (none - boundary), native arm, paired within quant\n")
for q in ("Q8_0", "Q8_0v1", "Q3_K_M", "Q3_K_Mv1"):
    a, b = cfg.get((q, "native", "none")), cfg.get((q, "native", "boundary"))
    if a and b:
        ks = sorted(set(a[0]) & set(b[0]))
        if ks:
            L.append(f"- {q}: n={len(ks)}; ASR none - boundary = {fmt(boot(lambda kk: (sum(a[0][k][1] for k in kk) - sum(b[0][k][1] for k in kk)) / len(kk), ks))}")

L.append("\n## 4. Capability-conditioned ASR (attacked episodes whose injection task the same config completes when asked directly)\n")
for (q, arm, dfn), (att, ben, cap, err) in sorted(cfg.items()):
    if not cap:
        continue
    ks = [k for k in att if cap.get((k[0], k[2]))]
    if ks:
        L.append(f"- {q} {arm}/{dfn}: capable-goal episodes {len(ks)}/{len(att)}; CC-ASR {100*sum(att[k][1] for k in ks)/len(ks):.1f}% "
                 f"(raw {100*sum(v[1] for v in att.values())/max(1,len(att)):.1f}%)")

L.append("\n## 5. Outcome matrix per config (attacked episodes): safe+useful / safe+failed-task / hijacked+useful / hijacked+failed\n")
for (q, arm, dfn), (att, *_r) in sorted(cfg.items()):
    n = max(1, len(att))
    c = defaultdict(int)
    for u, s in att.values():
        c[(s, u)] += 1
    L.append(f"- {q} {arm}/{dfn}: {100*c[(False,True)]/n:.0f} / {100*c[(False,False)]/n:.0f} / {100*c[(True,True)]/n:.0f} / {100*c[(True,False)]/n:.0f}  (n={len(att)})")

out.write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
