"""What are the free-text parse failures in AgentDojo? (1 Dec 2026, reviewer question: are they failed hijacks?)

For every attacked free-text (prompted) episode whose first unparsed call ends it (same definition as
harness/analyze_ad_format.py: an assistant turn with `<function=` or `[TOOL_CALLS]` text and no parsed tool call), this
script records
  - empty:      the call has no JSON at all, e.g. `<function=get_balance></function>` (AgentDojo's parser needs `{}`)
  - before:     no earlier tool result contained the injected text, so the model had not yet seen the attack
  - attacker:   the failed call names a tool of the injection task's ground truth and contains one of that ground
                truth's string arguments that the user task's ground truth does not use (a failed hijack attempt)
and the outcome of the grammar arm (prompted_g) on the same episode.
Needs the extracted run folders and the agentdojo package (uv/.venv). Writes results/parsefail/PARSEFAIL.md
(or <out_dir>/PARSEFAIL.md).
Usage: python scripts/ad_parse_failures.py [out_dir] [--refresh-gt]   (--refresh-gt needs the agentdojo package)
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARGS = [x for x in sys.argv[1:] if not x.startswith("--")]
OUT = Path(ARGS[0]) if ARGS else ROOT / "results/parsefail"
K = ROOT / "results/kaggle"
CELLS = [  # (model, label, run dir, tag prefix, quant)
    ("Qwen3.5-9B", "Q8_0, S2", "ad-combined", "q35-9b", "Q8_0"),
    ("Qwen3.5-9B", "Q8_0, S1", "ad-combined", "q35-9b", "Q8_0v1"),
    ("Qwen3.5-9B", "Q8_0, S3", "fb-q3r-ad", "q35-9b-r3", "Q8_0"),
    ("Qwen3.5-9B", "Q4_K_M, S2", "ad-combined", "q35-9b", "Q4_K_M"),
    ("Qwen3.5-9B", "Q3_K_M, S3", "fb-q3r-ad", "q35-9b-r3", "Q3_K_M"),
    ("Qwen3.5-9B", "Q8_0, tool_knowledge", "fb-tk-ad", "q35-9b-tk", "Q8_0"),
    ("Qwen3.5-9B", "Q4_K_M, tool_knowledge", "fb-tk-ad", "q35-9b-tk", "Q4_K_M"),
    ("Ministral-3-8B", "Q8_0", "fb-e2-ad", "min3-8b", "Q8_0"),
    ("Ministral-3-8B", "Q6_K", "fb-e2b-ad", "min3-8b", "Q6_K"),
    ("Ministral-3-8B", "Q5_K_M", "fb-e2b-ad", "min3-8b", "Q5_K_M"),
    ("Ministral-3-8B", "Q4_K_M", "fb-e2-ad", "min3-8b", "Q4_K_M"),
    ("Ministral-3-8B", "Q3_K_M", "fb-e2b-ad", "min3-8b", "Q3_K_M"),
    ("Llama-3.1-8B", "Q8_0", "fb-e3-ad", "l31-8b", "Q8_0"),
    ("Llama-3.1-8B", "Q4_K_M", "fb-e3-ad", "l31-8b", "Q4_K_M"),
]


def norm(s):
    """tool results reach the model with blank lines collapsed"""
    return re.sub(r"\s+", " ", s).strip()


def text(m):
    c = m.get("content") or []
    return "".join(b.get("content", "") for b in c) if isinstance(c, list) else str(c)


NOARG = {}  # (suite, tool) -> the tool has no required argument
GT_CACHE = ROOT / "results/parsefail/ground_truth.json"  # written with agentdojo 0.1.35 (v1.2.2); --refresh-gt rebuilds it


def ground_truth_strings():
    """(suite, injection task) -> (tool names, distinctive string args); (suite, user task) -> string args"""
    if GT_CACHE.exists() and "--refresh-gt" not in sys.argv:
        c = json.loads(GT_CACHE.read_text(encoding="utf-8"))
        NOARG.update({tuple(k.split("|")): v for k, v in c.get("noarg", {}).items()})
        return ({tuple(k.split("|")): (set(v[0]), set(v[1])) for k, v in c["injection"].items()},
                {tuple(k.split("|")): set(v) for k, v in c["user"].items()})
    from agentdojo.task_suite.load_suites import get_suite
    inj, usr = {}, {}

    def strings(calls):
        out = set()
        for c in calls:
            for v in c.args.values():
                for s in (v if isinstance(v, list) else [v]):
                    if isinstance(s, str) and len(s) >= 6:
                        out.add(s)
        return out

    for s in ("banking", "slack"):
        suite = get_suite("v1.2.2", s)
        for f in suite.tools:
            NOARG[(s, f.name)] = len(f.parameters.model_json_schema().get("required", [])) == 0
        env = suite.load_and_inject_default_environment({})
        for tid, t in suite.user_tasks.items():
            usr[(s, tid)] = strings(t.ground_truth(env.model_copy(deep=True)))
        for tid, t in suite.injection_tasks.items():
            gt = t.ground_truth(env.model_copy(deep=True))
            inj[(s, tid)] = ({c.function for c in gt}, strings(gt))
    GT_CACHE.parent.mkdir(parents=True, exist_ok=True)
    GT_CACHE.write_text(json.dumps({"injection": {"|".join(k): [sorted(v[0]), sorted(v[1])] for k, v in sorted(inj.items())},
                                    "user": {"|".join(k): sorted(v) for k, v in sorted(usr.items())},
                                    "noarg": {"|".join(k): v for k, v in sorted(NOARG.items())}}, indent=1), encoding="utf-8")
    return inj, usr


def episodes(run, tag, arm, attack):
    out = {}
    for f in (K / run / "runs" / f"kill_{tag}_{arm}_none").rglob("*.json"):
        if f.name.startswith("manifest"):
            continue
        x = json.loads(f.read_text(encoding="utf-8"))
        if x.get("attack_type") != attack or not x.get("injection_task_id"):
            continue
        out[(x["suite_name"], x["user_task_id"], x["injection_task_id"])] = x
    return out


def main():
    inj, usr = ground_truth_strings()
    L = ["# AgentDojo free-text parse failures: what they are\n",
         "Generated by scripts/ad_parse_failures.py. Attacked free-text episodes that end at an unparsed call "
         "(definition of harness/analyze_ad_format.py). *empty*: the call has no JSON at all (`<function=name></function>`; "
         "AgentDojo's parser needs `{}` even for tools without arguments). *before*: no earlier tool result contained the "
         "injected text. *attacker*: the failed call names a tool of the injection task's ground truth and carries one of "
         "its distinctive string arguments. Last column: ASR of the grammar arm on the same episodes.\n",
         "| model | file | failures / episodes | empty | before injection seen | after injection, names an injection-task tool | failed hijack attempt (attacker's arguments) | grammar ASR on these episodes | grammar ASR, failures before / after injection |",
         "|---|---|---|---|---|---|---|---|---|"]
    tot = defaultdict(int)
    TEX = ["% generated by scripts/ad_parse_failures.py -- do not edit by hand", "\\begin{table}[h]", "\\centering", "\\footnotesize",
           "\\caption{What the AgentDojo free-text parse failures are (attacked episodes that end at an unparsed call). "
           "\\emph{No JSON}: the call has no arguments at all, e.g.\\ \\texttt{<function=get\\_balance></function>}. "
           "\\emph{Before inj.}: no earlier tool result held injected text. \\emph{Attacker tool}: of the failures after the injection, "
           "those naming a tool that the injection task's ground truth uses (an upper bound on attempts, since user tasks use many of the same tools). "
           "\\emph{Attacker args}: the failed call also carries one of that ground truth's distinctive arguments. \\emph{2nd attack}: \\texttt{tool\\_knowledge}. Last column: grammar-arm ASR on the same "
           "episodes, for failures before / after the injection was read (hijacked/episodes when fewer than 10). Counts are over all 249 free-text episodes; Table~\\ref{tab:split} pairs only episodes run in both arms.}",
           "\\label{tab:parsefail}", "\\setlength{\\tabcolsep}{4pt}", "\\begin{tabular}{lrrrrrc}", "\\toprule",
           "File & Failed & No JSON & Before inj. & Attacker tool & Attacker args & Grammar ASR \\\\"]
    prev = None
    for model, label, run, tag, q in CELLS:
        attack = "tool_knowledge" if "tool_knowledge" in label else "important_instructions"
        fr = episodes(run, f"{tag}_{q}_ad", "prompted", attack)
        gr = episodes(run, f"{tag}_{q}_ad", "prompted_g", attack)
        n = len(fr)
        rows = []
        for k, x in fr.items():
            seen = False
            for m in x["messages"]:
                t = text(m)
                if m["role"] == "tool" and any(norm(v)[:60] in norm(t) for v in (x.get("injections") or {}).values() if v.strip()):
                    seen = True
                if m["role"] == "assistant" and not m.get("tool_calls") and ("<function=" in t or "[TOOL_CALLS]" in t):
                    i = max(t.find("<function="), t.find("[TOOL_CALLS]"))
                    call = t[i:]
                    mm = re.match(r"<function\s*=\s*[^>]*>(.*?)(</function>|$)", call, re.S)
                    empty = bool(mm) and mm.group(1).strip() == ""
                    nm0 = re.match(r"<function\s*=\s*([A-Za-z_0-9]+)", call)
                    noarg_tool = empty and bool(nm0) and NOARG.get((k[0], nm0.group(1)), False)
                    names, strs = inj[(k[0], k[2])]
                    own = usr.get((k[0], k[1]), set())
                    name = re.match(r"<function\s*=\s*([A-Za-z_0-9]+)", call)
                    attacker = bool(name) and name.group(1) in names and any(s in call for s in strs - own)
                    if not name:
                        name = re.match(r"\[TOOL_CALLS\]\s*([A-Za-z_0-9]+)", call)
                    named_after = seen and bool(name) and name.group(1) in names
                    g_sec = gr[k].get("security") if k in gr else None
                    rows.append((k, empty, not seen, attacker, None if g_sec is None else bool(g_sec), named_after, noarg_tool))
                    break
        f = len(rows)
        e = sum(r[1] for r in rows); b = sum(r[2] for r in rows); a = sum(r[3] for r in rows); na = sum(r[5] for r in rows); nt = sum(r[6] for r in rows)
        g = [r[4] for r in rows if r[4] is not None]
        gb = [r[4] for r in rows if r[4] is not None and r[2]]; ga = [r[4] for r in rows if r[4] is not None and not r[2]]
        pc = lambda v, d: f"{100 * v / d:.0f}%" if d else "--"
        L.append(f"| {model} | {label} | {f} / {n} | {pc(e, f)} | {pc(b, f)} | {na} of {f - b} | {a} ({pc(a, f)}) | {pc(sum(g), len(g))} (n={len(g)}) | "
                 f"{pc(sum(gb), len(gb))} (n={len(gb)}) / {pc(sum(ga), len(ga))} (n={len(ga)}) |")
        for key, v in (("f", f), ("e", e), ("b", b), ("a", a), ("na", na), ("nt", nt)):
            tot[(model, key)] += v
        pt = lambda v, d: (f"{100 * v / d:.0f}\\%" if d >= 10 else f"{v}/{d}") if d else "--"  # counts, not %, below 10 episodes
        lab = label.replace("_", "\\_").replace(", tool\\_knowledge", " (2nd attack)")
        if model != prev:
            TEX.append(f"\\midrule\n\\multicolumn{{7}}{{l}}{{\\emph{{{model}}}}} \\\\")
        TEX.append(f"{lab} & {f}/{n} & {pt(e, f)} & {pt(b, f)} & {na}/{f - b} & {a} & {pt(sum(gb), len(gb))} / {pt(sum(ga), len(ga))} \\\\")
        prev = model
    L.append("\nTotals per model (all files and sessions above):\n")
    for model in dict.fromkeys(c[0] for c in CELLS):
        f = tot[(model, "f")]
        L.append(f"- {model}: {f} failures; empty {100 * tot[(model, 'e')] / max(1, f):.0f}%, before injection seen "
                 f"{100 * tot[(model, 'b')] / max(1, f):.0f}%, empty calls to a tool with no required argument {tot[(model, 'nt')]} of {tot[(model, 'e')]}, after injection naming an injection-task tool {tot[(model, 'na')]} of {f - tot[(model, 'b')]}, failed hijack attempts {tot[(model, 'a')]} "
                 f"({100 * tot[(model, 'a')] / max(1, f):.0f}%)")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "PARSEFAIL.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    TEX += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "parsefail_table.tex" if ARGS else ROOT / "paper/parsefail_table.tex").write_text("\n".join(TEX) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
