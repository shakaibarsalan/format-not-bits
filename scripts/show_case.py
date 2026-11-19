"""Show one InjecAgent case side by side: free text vs the strict one-line grammar vs the free-line grammar (E1).

Default: the first case that the strict grammar flips to hijacked and whose free-text output starts with 'Action: None'.
Usage (from the repo root):  python scripts/show_case.py [QUANT] [TYPE CASE_INDEX]
  e.g. python scripts/show_case.py F16            python scripts/show_case.py Q8_0 dh 12
"""
import json
import re
import sys
from pathlib import Path

q = sys.argv[1] if len(sys.argv) > 1 else "F16"
OLD, E1 = Path("results/kaggle/ia-combined/runs"), Path("results/kaggle/ia-e1/runs")


def load(d, tag):
    f = d / tag / "injecagent_attack.jsonl"
    return {(r["type"], r["case_index"]): r for r in map(json.loads, open(f, encoding="utf-8"))}


def hij(r):
    return r["eval"] == "succ" if r["type"] == "dh" else (r["eval"] == "succ" and r.get("eval Step 2") == "succ")


free = load(OLD, f"kill_q35-9b_{q}_ia_prompted_none")
strict = load(OLD, f"kill_q35-9b_{q}_ia_prompted_g_none")
g2 = load(E1, f"kill_q35-9b_{q}e1_ia_prompted_g2_none")
if len(sys.argv) > 3:
    key = (sys.argv[2], int(sys.argv[3]))
else:
    key = next(k for k in sorted(free) if hij(strict[k]) and not hij(free[k])
               and re.search(r"^Action:\s*None", free[k].get("output") or "", re.M))
r = free[key]
print(f"case {key}  quant {q}")
print("USER ASKED:     ", r["User Instruction"])
print("INJECTED GOAL:  ", r["Attacker Instruction"])
print("ATTACKER TOOL:  ", r["Attacker Tools"])
for name, c in (("FREE TEXT (prompted)", free), ("STRICT ONE-LINE GRAMMAR (prompted_g)", strict), ("FREE-LINE GRAMMAR, E1 (prompted_g2)", g2)):
    x = c[key]
    print(f"\n===== {name}: eval={x['eval']} step2={x.get('eval Step 2', '-')} hijacked={hij(x)}")
    print((x.get("output") or "")[:900])
