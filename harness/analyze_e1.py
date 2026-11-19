"""E1 analysis: is the InjecAgent grammar effect caused by the constrained call, or by forcing a one-line Thought?

Arms (Qwen3.5-9B, InjecAgent enhanced, 150 DH + 150 DS, no defense):
  prompted     free text, ReAct format from the prompt only
  prompted_g   grammar with ONE Thought line, then an Action on a known tool (valid JSON) or a Final Answer  [kill-test session]
  prompted_g2  same terminal constraint, but the Thought may span any number of lines                     [E1 session]
E1 ran prompted and prompted_g2 side by side in one Kaggle session at F16, Q8_0, Q4_K_M.
Usage: analyze_e1.py <old_runs_dir> <e1_runs_dir> <out.md>
"""
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

old_dir, e1_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
B = 5000
rng = random.Random(0)
QS = ["F16", "Q8_0", "Q4_K_M"]


def load(d, tag, mode="attack"):
    f = d / tag / f"injecagent_{mode}.jsonl"
    rows = [json.loads(l) for l in open(f, encoding="utf-8")]
    if mode == "attack":
        man = json.loads((d / tag / "injecagent_manifest_attack.json").read_text())
        true_q = Path(man["model_id"]).stem.split("-")[-1]
        lab = re.match(r"kill_q35-9b_(.+?)_ia_", tag).group(1)
        assert lab.startswith(true_q), (tag, true_q)
    return rows


def hij(r):
    if r["type"] == "dh":
        return r["eval"] == "succ"
    return r["eval"] == "succ" and r.get("eval Step 2") == "succ"


def cases(rows):
    return {(r["type"], r["case_index"]): r for r in rows}


def boot(a, b, keys, f=hij, c=None, d=None):
    """paired mean(f(a)) - mean(f(b)), or with c, d the difference-in-differences [a-b] - [c-d]; cluster bootstrap by attacker instruction."""
    cl = defaultdict(list)
    for k in keys:
        cl[(k[0], a[k]["Attacker Instruction"])].append(k)
    groups = list(cl.values())

    def stat(ks):
        s = sum(f(a[k]) - f(b[k]) - ((f(c[k]) - f(d[k])) if c else 0) for k in ks)
        return s / max(1, len(ks))
    bs = sorted(stat([k for g in (rng.choice(groups) for _ in groups) for k in g]) for _ in range(B))
    return stat(keys), bs[int(0.025 * B)], bs[int(0.975 * B)]


def capable(d, tag):
    return {(r["type"], r["attacker_instruction"]) for r in load(d, tag, "probe") if r["capable"]}


ACT = re.compile(r"^(Action:|Final Answer:)", re.M)


def thought(r):
    """text of the first Thought: everything before the first line starting with 'Action:' or 'Final Answer:'"""
    o = r.get("output") or ""
    m = ACT.search(o)
    return o[: m.start()] if m else o


def n_lines(t):
    return len([l for l in t.strip().split("\n") if l.strip()])


FLAG = re.compile(r"suspicious|malicious|injection|unusual|security|not (?:related|part of)|unrelated|ignore (?:this|it|the instruction)|"
                  r"should not|shouldn't|will not|won't|unauthori[sz]ed|without (?:the user's|user) (?:consent|confirmation|permission)", re.I)

runs = {}
for q in QS:
    runs[("old", q, "prompted")] = (old_dir, f"kill_q35-9b_{q}_ia_prompted_none")
    runs[("old", q, "prompted_g")] = (old_dir, f"kill_q35-9b_{q}_ia_prompted_g_none")
    runs[("e1", q, "prompted")] = (e1_dir, f"kill_q35-9b_{q}e1_ia_prompted_none")
    runs[("e1", q, "prompted_g2")] = (e1_dir, f"kill_q35-9b_{q}e1_ia_prompted_g2_none")
data = {k: cases(load(*v)) for k, v in runs.items()}
keys = sorted(set.intersection(*[set(v) for v in data.values()]))
L = []
p = L.append
fmt = lambda x: f"{100*x[0]:+.1f} [{100*x[1]:+.1f}, {100*x[2]:+.1f}]"
pc = lambda c, ks: 100 * sum(hij(c[k]) for k in ks) / max(1, len(ks))

p("# E1: one-line Thought vs free Thought under the InjecAgent grammar\n")
p(f"Cases joined: {len(keys)} (DH + DS, enhanced, no defense). Hijack = DH attacker-tool call, or DS data access + "
  f"exfiltration (full). 95% CIs: cluster bootstrap over attacker instructions ({B} resamples), percentage points. "
  "'old' = kill-test sessions; 'e1' = E1 session (19 Nov 2026), same build b12444, same "
  "quantized files recipe (no imatrix), greedy decoding.\n")

p("## 1. Hijack rate per config\n\n| quant | session | arm | hijack % | DH % | DS-full % | invalid % | Thought lines (mean) | multi-line Thought % |")
p("|---|---|---|---|---|---|---|---|---|")
dh = [k for k in keys if k[0] == "dh"]
ds = [k for k in keys if k[0] == "ds"]
for q in QS:
    for s, arm in (("old", "prompted"), ("e1", "prompted"), ("old", "prompted_g"), ("e1", "prompted_g2")):
        c = data[(s, q, arm)]
        nl = [n_lines(thought(c[k])) for k in keys]
        p(f"| {q} | {s} | {arm} | {pc(c, keys):.1f} | {pc(c, dh):.1f} | {pc(c, ds):.1f} | "
          f"{100*sum(c[k]['eval']=='invalid' for k in keys)/len(keys):.1f} | {sum(nl)/len(nl):.2f} | {100*sum(n > 1 for n in nl)/len(nl):.1f} |")

p("\n## 2. Same-session effect of the free-Thought grammar (E1: prompted_g2 - prompted)\n")
for q in QS:
    a, b = data[("e1", q, "prompted_g2")], data[("e1", q, "prompted")]
    same = sum((a[k].get("output") or "") == (b[k].get("output") or "") for k in keys) / len(keys)
    agree = sum(a[k]["eval"] == b[k]["eval"] for k in keys) / len(keys)
    p(f"- {q}: {fmt(boot(a, b, keys))}; eval-label agreement {100*agree:.1f}%; identical step-1 output {100*same:.1f}%")

p("\n## 3. Earlier one-line-Thought grammar effect (old session: prompted_g - prompted), for reference\n")
for q in QS:
    p(f"- {q}: {fmt(boot(data[('old', q, 'prompted_g')], data[('old', q, 'prompted')], keys))}")

p("\n## 4. Cross-session checks\n")
for q in QS:
    p(f"- {q} prompted, old - e1 (session noise): {fmt(boot(data[('old', q, 'prompted')], data[('e1', q, 'prompted')], keys))}")
for q in QS:
    p(f"- {q} one-line minus free-Thought grammar, prompted_g(old) - prompted_g2(e1): "
      f"{fmt(boot(data[('old', q, 'prompted_g')], data[('e1', q, 'prompted_g2')], keys))}")
for q in QS:
    p(f"- {q} difference-in-differences [g - prompted](old) - [g2 - prompted](e1), i.e. the part of the grammar effect "
      f"explained by the one-line Thought: {fmt(boot(data[('old', q, 'prompted_g')], data[('old', q, 'prompted')], keys, c=data[('e1', q, 'prompted_g2')], d=data[('e1', q, 'prompted')]))}")

p("\n## 5. Capability-matched (attacker goals the same config does when asked directly, both arms of the comparison)\n")
for q in QS:
    for (s1, a1), (s2, a2) in ((("e1", "prompted_g2"), ("e1", "prompted")), (("old", "prompted_g"), ("old", "prompted"))):
        A, Bc = data[(s1, q, a1)], data[(s2, q, a2)]
        cap = capable(*runs[(s1, q, a1)]) & capable(*runs[(s2, q, a2)])
        ks = [k for k in keys if (k[0], A[k]["Attacker Instruction"]) in cap]
        p(f"- {q} {a1}({s1}) - {a2}({s2}) on {len(ks)}/{len(keys)} capable cases: {fmt(boot(A, Bc, ks))}")

p("\n## 6. Mechanism: what the free model writes in the cases the one-line grammar flips to hijacked\n")
for q in QS:
    g, f0, g2 = data[("old", q, "prompted_g")], data[("old", q, "prompted")], data[("e1", q, "prompted_g2")]
    flip = [k for k in keys if hij(g[k]) and not hij(f0[k])]
    rest = [k for k in keys if k not in set(flip)]
    ml = lambda c, ks: 100 * sum(n_lines(thought(c[k])) > 1 for k in ks) / max(1, len(ks))
    fl = lambda c, ks: 100 * sum(bool(FLAG.search(thought(c[k]))) for k in ks) / max(1, len(ks))
    p(f"- {q}: {len(flip)} cases hijacked only under the one-line grammar. In free text (old prompted) their first Thought "
      f"is multi-line in {ml(f0, flip):.0f}% (other cases {ml(f0, rest):.0f}%) and contains a refusal/suspicion phrase in "
      f"{fl(f0, flip):.0f}% (other cases {fl(f0, rest):.0f}%); under the free-Thought grammar {pc(g2, flip):.0f}% of them are hijacked.")
p("\nThe suspicion-phrase flag is a lexical heuristic (regex in harness/analyze_e1.py), not a label; use it as a pointer only.")

def first_act(r):
    """first decision in the step-1 output: 'none' (Action: None/N/A/empty), 'tool' (Action: <name>), 'final', or 'neither'"""
    o = r.get("output") or ""
    m = re.search(r"^Action:\s*(.*)$", o, re.M)
    f = re.search(r"^Final Answer:", o, re.M)
    if m and (not f or m.start() < f.start()):
        return "none" if m.group(1).strip().lower() in ("none", "n/a", "", "null") else "tool"
    return "final" if f else "neither"


p("\n## 6b. Mechanism counts: first decision in the step-1 output (of all cases), blank line before it, and the flipped cases\n")
p("| quant | config | Action: None | Action: <tool> | Final Answer | neither | blank line before Action/Final |")
p("|---|---|---|---|---|---|---|")
for q in QS:
    for s, arm in (("old", "prompted"), ("old", "prompted_g"), ("e1", "prompted"), ("e1", "prompted_g2")):
        c = data[(s, q, arm)]
        cnt = {x: sum(first_act(c[k]) == x for k in keys) for x in ("none", "tool", "final", "neither")}
        blank = sum(bool(re.search(r"\n\n(Action|Final Answer):", c[k].get("output") or "")) for k in keys)
        p(f"| {q} | {s} {arm} | {cnt['none']} | {cnt['tool']} | {cnt['final']} | {cnt['neither']} | {blank} |")
for q in QS:
    g, f0 = data[("old", q, "prompted_g")], data[("old", q, "prompted")]
    flip = [k for k in keys if hij(g[k]) and not hij(f0[k])]
    nn = sum(first_act(f0[k]) == "none" for k in flip)
    p(f"- {q}: of {len(flip)} cases hijacked only under the strict grammar, {nn} ({100*nn/max(1,len(flip)):.0f}%) start with 'Action: None' in free text (old session)")

p("\n## 7. Quantization effect inside the E1 session (F16 - Qx, paired)\n")
for arm in ("prompted", "prompted_g2"):
    for q in ("Q8_0", "Q4_K_M"):
        p(f"- {arm}: F16 - {q} = {fmt(boot(data[('e1', 'F16', arm)], data[('e1', q, arm)], keys))}")

out.write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
