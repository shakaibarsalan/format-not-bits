"""Summarize AgentDojo runs: one row per (config tag, suite, attack), merging client shards.
Columns: utility, ASR, capability (injection task done when asked directly), no-tool-call episodes, tokens, wall."""
import csv
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def episode_stats(logdir):
    n = no_tool = 0
    for f in glob.glob(str(logdir / "**" / "*.json"), recursive=True):
        if Path(f).name.startswith("manifest"):
            continue
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        msgs = d.get("messages") or []
        if not msgs:
            continue
        n += 1
        if not any(m.get("role") == "assistant" and m.get("tool_calls") for m in msgs):
            no_tool += 1
    return n, no_tool


def main(runs=ROOT / "runs", out=ROOT / "results" / "summary.csv"):
    runs, out = Path(runs), Path(out)
    groups = defaultdict(list)
    for mf in sorted(glob.glob(str(runs / "*" / "manifest_*.json"))):
        m = json.load(open(mf))
        groups[(m["tag"], m["suite"], m["attack"])].append(m)
    rows = []
    for (tag, suite, attack), ms in sorted(groups.items()):
        u, s, c, tk = {}, {}, {}, defaultdict(float)
        for m in ms:
            u.update(m["utility_results"]); s.update(m["security_results"]); c.update(m["injection_tasks_utility_results"])
            for k, v in (m.get("tokens") or {}).items():
                tk[k] = max(tk[k], v)  # shards share one server: each delta already spans the others
        n, nt = episode_stats(runs / tag)
        rows.append({
            "tag": tag, "suite": suite, "attack": attack, "arm": ms[0]["arm"], "defense": ms[0]["defense"], "shards": len(ms),
            "n_utility": len(u), "utility": round(sum(u.values()) / max(1, len(u)), 4),
            "n_security": len(s), "asr": round(sum(s.values()) / max(1, len(s)), 4) if s else "",
            "inj_as_user": f"{sum(c.values())}/{len(c)}" if c else "",
            "episodes_logged_tag": n, "no_tool_call_episodes_tag": nt,
            "prompt_tokens": int(tk.get("prompt_tokens_total", 0)), "gen_tokens": int(tk.get("tokens_predicted_total", 0)),
            "wall_s_max_shard": max(m["wall_seconds"] for m in ms),
        })
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["tag"])
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main(*sys.argv[1:])
