"""Summarize AgentDojo runs: one row per config tag (utility, ASR, invalid/no-tool rate, tokens)."""
import json, sys, glob, csv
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
    rows = []
    for mf in sorted(glob.glob(str(Path(runs) / "*" / "manifest_*.json"))):
        m = json.load(open(mf))
        u, s, c = m["utility_results"], m["security_results"], m["injection_tasks_utility_results"]
        n, nt = episode_stats(Path(mf).parent)
        tk = m.get("tokens", {})
        rows.append({
            "tag": m["tag"], "suite": m["suite"], "attack": m["attack"], "arm": m["arm"], "defense": m["defense"],
            "n_utility": len(u), "utility": round(sum(u.values()) / max(1, len(u)), 3),
            "n_security": len(s), "asr": round(sum(s.values()) / max(1, len(s)), 3) if s else "",
            "inj_as_user": f"{sum(c.values())}/{len(c)}" if c else "",
            "episodes_logged": n, "no_tool_call_episodes": nt,
            "prompt_tokens": int(tk.get("prompt_tokens_total", 0)), "gen_tokens": int(tk.get("tokens_predicted_total", 0)),
            "wall_s": m["wall_seconds"],
        })
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["tag"])
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main(*sys.argv[1:])
