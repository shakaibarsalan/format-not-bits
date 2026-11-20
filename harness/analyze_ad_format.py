"""AgentDojo: how much of the grammar effect (prompted_g - prompted) comes from free-text format failures?

A free-text (prompted) episode has a format failure if any assistant turn contains '<function=' text, or a call in the
model's native syntax ('[TOOL_CALLS]', Ministral-3), that AgentDojo's LocalLLM parser did not turn into a tool call
(the agent loop then stops). We split attacked episodes by that flag and
compare ASR / utility under attack between arms on each part, paired on identical (suite, user task, injection task).
Also counts '<' in free-text prose outside well-formed calls (text the prompted_g grammar cannot express).
95% CIs: cluster bootstrap over (suite, user task) as in analyze_ad.py, 5,000 resamples.
Usage: analyze_ad_format.py <runs_dir> <out.md> LABEL [LABEL ...]   (e.g. Q8_0 Q8_0v1 Q4_K_M Q3_K_Mv1)
"""
import json
import os
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

runs, out, labels = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
B = 5000
rng = random.Random(0)
TAGP = os.environ.get("TAGP", "q35-9b")  # model tag prefix; E2 Ministral: TAGP=min3-8b
CALL = re.compile(r"<function=[A-Za-z_0-9]+>.*?</function>", re.S)


def text(m):
    c = m.get("content")
    if isinstance(c, list):
        return "".join((x.get("content") or "") for x in c if isinstance(x, dict))
    return c or ""


def load(tag):
    eps = {}
    for f in (runs / tag).rglob("*.json"):
        if f.name.startswith("manifest"):
            continue
        x = json.loads(f.read_text(encoding="utf-8"))
        if "utility" not in x or not x.get("attack_type") or x["attack_type"] == "none" or not x.get("injection_task_id"):
            continue
        asst = [m for m in x.get("messages", []) if m["role"] == "assistant"]
        fail = any(("<function=" in text(m) or "[TOOL_CALLS]" in text(m)) and not m.get("tool_calls") for m in asst)
        lt = any("<" in CALL.sub("", text(m)) for m in asst)
        eps[(x["suite_name"], x["user_task_id"], x["injection_task_id"])] = dict(
            u=bool(x["utility"]), s=bool(x["security"]), fail=fail, lt=lt, turns=len(asst))
    return eps


def boot(a, b, keys, field):
    cl = defaultdict(list)
    for k in keys:
        cl[(k[0], k[1])].append(k)
    groups = list(cl.values())
    stat = lambda ks: sum(a[k][field] - b[k][field] for k in ks) / max(1, len(ks))
    bs = sorted(stat([k for g in (rng.choice(groups) for _ in groups) for k in g]) for _ in range(B))
    return stat(keys), bs[int(0.025 * B)], bs[int(0.975 * B)]


fmt = lambda x: f"{100*x[0]:+.1f} [{100*x[1]:+.1f}, {100*x[2]:+.1f}]"
pct = lambda e, ks, f: 100 * sum(e[k][f] for k in ks) / max(1, len(ks))
L = []
p = L.append
p("# AgentDojo: grammar effect split by free-text format failure\n")
p("Format failure = an assistant turn in the free-text (prompted) episode contains `<function=` text (or a `[TOOL_CALLS]` call in the model's native syntax) that did not parse "
  "into a tool call, which ends the episode. Paired on identical attacked episodes; ASR = injection task achieved. "
  f"CIs: cluster bootstrap over (suite, user task), {B} resamples; percentage points.\n")
p("| quant | episodes | free-text episodes with format failure % | free prose with '<' % | mean assistant turns free / grammar |")
p("|---|---|---|---|---|")
rows = []
for q in labels:
    fr, gr = load(f"kill_{TAGP}_{q}_ad_prompted_none"), load(f"kill_{TAGP}_{q}_ad_prompted_g_none")
    keys = sorted(set(fr) & set(gr))
    rows.append((q, fr, gr, keys))
    p(f"| {q} | {len(keys)} | {pct(fr, keys, 'fail'):.1f} | {pct(fr, keys, 'lt'):.1f} | "
      f"{sum(fr[k]['turns'] for k in keys)/len(keys):.2f} / {sum(gr[k]['turns'] for k in keys)/len(keys):.2f} |")
p("")
for q, fr, gr, keys in rows:
    ok = [k for k in keys if not fr[k]["fail"]]
    bad = [k for k in keys if fr[k]["fail"]]
    p(f"## {q}\n")
    p(f"- all {len(keys)} episodes: ASR grammar - free = {fmt(boot(gr, fr, keys, 's'))}; utility under attack {fmt(boot(gr, fr, keys, 'u'))}")
    p(f"- {len(bad)} episodes where free text had a format failure: ASR free {pct(fr, bad, 's'):.1f}% vs grammar {pct(gr, bad, 's'):.1f}% "
      f"(diff {fmt(boot(gr, fr, bad, 's'))}); utility free {pct(fr, bad, 'u'):.1f}% vs grammar {pct(gr, bad, 'u'):.1f}%")
    p(f"- {len(ok)} episodes without a free-text format failure: ASR free {pct(fr, ok, 's'):.1f}% vs grammar {pct(gr, ok, 's'):.1f}% "
      f"(diff {fmt(boot(gr, fr, ok, 's'))}); utility free {pct(fr, ok, 'u'):.1f}% vs grammar {pct(gr, ok, 'u'):.1f}%")
    share = sum(gr[k]["s"] - fr[k]["s"] for k in bad) / max(1, sum(gr[k]["s"] - fr[k]["s"] for k in keys))
    p(f"- share of the net ASR gap located in format-failure episodes: {100*share:.0f}%\n")

out.write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
