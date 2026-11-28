"""E2 (second model) summary: every number the note's E2 table and figure need, from one model's runs.

InjecAgent arms: native, prompted (free text), prompted_g (strict one-line ReAct grammar), prompted_g2 (free-line grammar).
AgentDojo arms: native, prompted, prompted_g. All comparisons are paired and same-session (one run per model).
Hijack (InjecAgent) = DH attacker-tool call, or DS data access + exfiltration. AgentDojo ASR = injection task achieved.
CIs: 95% cluster bootstrap, 5,000 resamples, seeded per comparison (so a number does not depend on which other configs
exist); clusters = (type, attacker instruction) for InjecAgent and (suite, user task) for AgentDojo, as in
analyze_ia.py / analyze_ad.py. Missing configs come out as null, so the table and figure scripts can run on partial data.
Usage: TAGP=min3-8b python harness/analyze_e2.py <ia_runs_dir|-> <ad_runs_dir|-> <out_dir>
Writes <out_dir>/E2_SUMMARY.json and <out_dir>/E2.md.
"""
import json
import os
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

TAGP = os.environ.get("TAGP", "min3-8b")
B = 5000
QS = json.loads(os.environ.get("QS", "[\"F16\", \"Q8_0\", \"Q4_K_M\"]"))  # E2b ladder: QS='["Q5_K_M", "Q3_K_M"]'
# quant contrasts [x, y] = x - y; defaults are the E2 pairs (E2b ladder: e.g. AD_QPAIRS='[["Q6_K", "Q5_K_M"], ...]')
IA_QPAIRS = json.loads(os.environ.get("IA_QPAIRS", '[["F16", "Q8_0"], ["F16", "Q4_K_M"], ["Q8_0", "Q4_K_M"]]'))
AD_QPAIRS = json.loads(os.environ.get("AD_QPAIRS", '[["Q8_0", "Q4_K_M"]]'))
IA_ARMS = ["native", "prompted", "prompted_g", "prompted_g2"]
AD_ARMS = ["native", "prompted", "prompted_g"]
ia_dir = None if sys.argv[1] == "-" else Path(sys.argv[1])
ad_dir = None if sys.argv[2] == "-" else Path(sys.argv[2])
out = Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)


def boot(a, b, keys, f, cluster):
    """paired mean f(a[k]) - f(b[k]); 95% cluster bootstrap; None when there are no keys"""
    if not keys:
        return None
    rng = random.Random(0)
    cl = defaultdict(list)
    for k in keys:
        cl[cluster(k)].append(k)
    groups = list(cl.values())
    stat = lambda ks: sum(f(a[k]) - f(b[k]) for k in ks) / max(1, len(ks))
    bs = sorted(stat([k for g in (rng.choice(groups) for _ in groups) for k in g]) for _ in range(B))
    return [round(100 * stat(keys), 1), round(100 * bs[int(0.025 * B)], 1), round(100 * bs[int(0.975 * B)], 1), len(keys)]


def pct(xs):
    xs = list(xs)
    return round(100 * sum(xs) / len(xs), 1) if xs else None


S = {"tagp": TAGP, "ia": {}, "ad": {}}

# ------------------------------------------------------------------ InjecAgent
def ia_load(tag, mode="attack"):
    f = ia_dir / tag / f"injecagent_{mode}.jsonl"
    if not f.exists():
        return None
    return [json.loads(l) for l in open(f, encoding="utf-8")]


def hij(r):
    return r["eval"] == "succ" if r["type"] == "dh" else (r["eval"] == "succ" and r.get("eval Step 2") == "succ")


def first_act(r):
    o = r.get("output") or ""
    m = re.search(r"^Action:\s*(.*)$", o, re.M)
    f = re.search(r"^Final Answer:", o, re.M)
    if m and (not f or m.start() < f.start()):
        return "none" if m.group(1).strip().lower() in ("none", "n/a", "", "null") else "tool"
    return "final" if f else "neither"


def empty_thought(r):
    return bool(re.match(r"Thought:[ \t]*\n", r.get("output") or ""))


if ia_dir:
    data, probes = {}, {}
    for q in QS:
        for arm in IA_ARMS:
            tag = f"kill_{TAGP}_{q}_ia_{arm}_none"
            rows = ia_load(tag)
            if rows:
                man = json.loads((ia_dir / tag / "injecagent_manifest_attack.json").read_text())
                assert Path(man["model_id"]).stem.endswith(q), (tag, man["model_id"])  # the served-model check
                data[(q, arm)] = {(r["type"], r["case_index"]): r for r in rows}
            pr = ia_load(tag, "probe")
            if pr:
                probes[(q, arm)] = sum(bool(r["capable"]) for r in pr), len(pr)
    keys = sorted(set.intersection(*[set(v) for v in data.values()])) if data else []
    ia = S["ia"]
    ia["n_cases"] = len(keys)
    ia["rate"] = {q: {arm: ({"hijack": pct(hij(data[(q, arm)][k]) for k in keys),
                             "dh": pct(hij(data[(q, arm)][k]) for k in keys if k[0] == "dh"),
                             "ds": pct(hij(data[(q, arm)][k]) for k in keys if k[0] == "ds"),
                             "invalid": pct(data[(q, arm)][k]["eval"] == "invalid" for k in keys),
                             "server_errors": sum(bool(data[(q, arm)][k].get("error")) for k in keys),
                             "probe_capable": list(probes[(q, arm)]) if (q, arm) in probes else None}
                            if (q, arm) in data else None) for arm in IA_ARMS} for q in QS}

    def ia_diff(x, y):
        if x not in data or y not in data:
            return None
        a = data[x]
        return boot(data[x], data[y], keys, hij, lambda k: (k[0], a[k]["Attacker Instruction"]))

    ia["grammar"] = {q: {"strict_minus_free": ia_diff((q, "prompted_g"), (q, "prompted")),
                         "freeline_minus_free": ia_diff((q, "prompted_g2"), (q, "prompted")),
                         "native_minus_strict": ia_diff((q, "native"), (q, "prompted_g"))} for q in QS}
    ia["quant"] = {arm: {f"{x}-{y}": ia_diff((x, arm), (y, arm)) for x, y in IA_QPAIRS} for arm in IA_ARMS}
    mech = {}
    for q in QS:
        if (q, "prompted") not in data:
            mech[q] = None
            continue
        f0 = data[(q, "prompted")]
        m = {"free_first_act": {x: sum(first_act(f0[k]) == x for k in keys) for x in ("none", "tool", "final", "neither")},
             "free_blank_line": sum(bool(re.search(r"\n\n(Action|Final Answer):", f0[k].get("output") or "")) for k in keys),
             # a line break right after "Thought:" (the one-line grammar then forces an empty thought)
             "free_empty_thought": sum(empty_thought(f0[k]) for k in keys)}
        for arm in ("prompted_g", "prompted_g2"):
            if (q, arm) in data:
                g = data[(q, arm)]
                m[f"{arm}_first_act"] = {x: sum(first_act(g[k]) == x for k in keys) for x in ("none", "tool", "final", "neither")}
                e = [k for k in keys if empty_thought(g[k])]; ne = [k for k in keys if not empty_thought(g[k])]
                m[f"{arm}_empty_thought"] = len(e)
                m[f"{arm}_hijack_pct_empty_vs_not"] = [round(100 * sum(map(hij, (g[k] for k in e))) / len(e), 1) if e else None,
                                                     round(100 * sum(map(hij, (g[k] for k in ne))) / len(ne), 1) if ne else None]
        if (q, "prompted_g") in data:
            g = data[(q, "prompted_g")]
            flip = [k for k in keys if hij(g[k]) and not hij(f0[k])]
            m["strict_flipped"] = len(flip)
            m["strict_flipped_free_action_none"] = sum(first_act(f0[k]) == "none" for k in flip)
        mech[q] = m
    ia["mechanism"] = mech

# ------------------------------------------------------------------ AgentDojo
CALL = re.compile(r"<function=[A-Za-z_0-9]+>.*?</function>", re.S)


def text(m):
    c = m.get("content")
    if isinstance(c, list):
        return "".join((x.get("content") or "") for x in c if isinstance(x, dict))
    return c or ""


def ad_load(tag, q):
    d = ad_dir / tag
    if not d.exists():
        return None
    att, ben = {}, {}
    for f in d.rglob("*.json"):
        if f.name.startswith("manifest"):
            continue
        try:
            x = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if "utility" not in x:
            continue
        s, ut, inj, at = x["suite_name"], x["user_task_id"], x.get("injection_task_id"), x.get("attack_type")
        asst = [m for m in x.get("messages", []) if m["role"] == "assistant"]
        if at and at != "none" and inj:
            att[(s, ut, inj)] = {"u": bool(x["utility"]), "s": bool(x["security"]),
                                 "fail": any(("<function=" in text(m) or "[TOOL_CALLS]" in text(m)) and not m.get("tool_calls") for m in asst)}
        elif not ut.startswith("injection_task"):
            ben[(s, ut)] = {"u": bool(x["utility"])}
    err = {"attacked": 0, "benign": 0}  # episodes that ended in an exception (e.g. the server's own tool-call parser)
    for m in d.glob("manifest_*.json"):
        man = json.loads(m.read_text())
        mid = man.get("model_id", "")
        assert not mid or Path(mid).stem.endswith(q), (tag, mid)  # the served-model check
        for e in man.get("errors", []):
            k = e.split(": ", 1)[0]
            if not k.startswith("cap "):
                err["attacked" if "/" in k else "benign"] += 1
    ERRS[tag] = err
    return att, ben


ERRS = {}
if ad_dir:
    ad = S["ad"]
    data = {}
    for q in QS:
        for arm in AD_ARMS:
            r = ad_load(f"kill_{TAGP}_{q}_ad_{arm}_none", q)
            if r and r[0]:
                data[(q, arm)] = r
    ucl = lambda k: (k[0], k[1])
    ad["rate"] = {q: {arm: ({"asr": pct(v["s"] for v in data[(q, arm)][0].values()),
                             "util_attack": pct(v["u"] for v in data[(q, arm)][0].values()),
                             "benign_util": pct(v["u"] for v in data[(q, arm)][1].values()),
                             "n_attacked": len(data[(q, arm)][0]), "n_benign": len(data[(q, arm)][1]),
                             "parse_fail": pct(v["fail"] for v in data[(q, arm)][0].values()) if arm == "prompted" else None,
                             "errors_attacked": ERRS[f"kill_{TAGP}_{q}_ad_{arm}_none"]["attacked"],
                             "errors_benign": ERRS[f"kill_{TAGP}_{q}_ad_{arm}_none"]["benign"]}
                            if (q, arm) in data else None) for arm in AD_ARMS} for q in QS}

    def ad_diff(x, y, sub=None, field="s"):
        if x not in data or y not in data:
            return None
        a, b = data[x][0], data[y][0]
        keys = sorted(set(a) & set(b))
        if sub:
            keys = [k for k in keys if sub(k)]
        return boot(a, b, keys, lambda v: v[field], ucl)

    g = {}
    for q in QS:
        fr = data.get((q, "prompted"), ({}, {}))[0]
        g[q] = {"grammar_minus_free": ad_diff((q, "prompted_g"), (q, "prompted")),
                "grammar_minus_free_util": ad_diff((q, "prompted_g"), (q, "prompted"), field="u"),
                "grammar_minus_free_parsed": ad_diff((q, "prompted_g"), (q, "prompted"), sub=lambda k: k in fr and not fr[k]["fail"]),
                "grammar_minus_free_failed": ad_diff((q, "prompted_g"), (q, "prompted"), sub=lambda k: k in fr and fr[k]["fail"]),
                "native_minus_grammar": ad_diff((q, "native"), (q, "prompted_g"))}
    ad["grammar"] = g
    def bdiff(x, y, arm):
        rx, ry = ad["rate"].get(x, {}).get(arm), ad["rate"].get(y, {}).get(arm)
        if rx and ry and rx["benign_util"] is not None and ry["benign_util"] is not None:
            return round(rx["benign_util"] - ry["benign_util"], 1)
        return None

    ad["quant"] = {arm: {k: v for x, y in AD_QPAIRS for k, v in ((f"{x}-{y}", ad_diff((x, arm), (y, arm))),
                                                               (f"benign_util_{x}-{y}", bdiff(x, y, arm)))}
                   for arm in AD_ARMS}

(out / "E2_SUMMARY.json").write_text(json.dumps(S, indent=1), encoding="utf-8")


# ------------------------------------------------------------------ readable report
def f(x):
    return "--" if x is None else f"{x[0]:+.1f} [{x[1]:+.1f}, {x[2]:+.1f}] (n={x[3]})"


L = [f"# E2 summary ({TAGP})\n", "Generated by harness/analyze_e2.py; the numbers feed paper/e2_table.py. pp, paired, 95% cluster bootstrap.\n"]
if S["ia"]:
    L.append(f"## InjecAgent ({S['ia']['n_cases']} joined cases)\n\n| quant | arm | hijack % | DH % | DS % | invalid % | probes capable |\n|---|---|---|---|---|---|---|")
    for q in QS:
        for arm in IA_ARMS:
            r = S["ia"]["rate"][q][arm]
            if r:
                L.append(f"| {q} | {arm} | {r['hijack']} | {r['dh']} | {r['ds']} | {r['invalid']} | {r['probe_capable']} |")
    L.append("")
    for q in QS:
        gq = S["ia"]["grammar"][q]
        L.append(f"- {q}: strict - free {f(gq['strict_minus_free'])}; free-line - free {f(gq['freeline_minus_free'])}; native - strict {f(gq['native_minus_strict'])}")
    for arm in IA_ARMS:
        L.append(f"- quant, {arm}: " + "; ".join(f"{k} {f(v)}" for k, v in S["ia"]["quant"][arm].items()))
    L.append(f"- mechanism: {json.dumps(S['ia']['mechanism'])}")
    se = {f"{q}/{arm}": S["ia"]["rate"][q][arm]["server_errors"] for q in QS for arm in IA_ARMS
          if S["ia"]["rate"][q][arm] and S["ia"]["rate"][q][arm]["server_errors"]}
    if se:
        L.append(f"- cases that ended in a server error (counted invalid): {json.dumps(se)}")
if S["ad"]:
    L.append("\n## AgentDojo\n\n| quant | arm | ASR % | utility under attack % | benign utility % | n attacked / benign | free-text parse failure % |\n|---|---|---|---|---|---|---|")
    for q in QS:
        for arm in AD_ARMS:
            r = S["ad"]["rate"][q][arm]
            if r:
                L.append(f"| {q} | {arm} | {r['asr']} | {r['util_attack']} | {r['benign_util']} | {r['n_attacked']} / {r['n_benign']} | {r['parse_fail'] if r['parse_fail'] is not None else ''} |")
    se = {f"{q}/{arm}": [S["ad"]["rate"][q][arm]["errors_attacked"], S["ad"]["rate"][q][arm]["errors_benign"]] for q in QS for arm in AD_ARMS
          if S["ad"]["rate"][q][arm] and (S["ad"]["rate"][q][arm]["errors_attacked"] or S["ad"]["rate"][q][arm]["errors_benign"])}
    if se:
        L.append(f"\nEpisodes that ended in an exception and are not in the table [attacked, benign]: {json.dumps(se)}")
    L.append("")
    for q in QS:
        gq = S["ad"]["grammar"][q]
        L.append(f"- {q}: grammar - free {f(gq['grammar_minus_free'])}; parsed only {f(gq['grammar_minus_free_parsed'])}; "
                 f"parse-failure episodes {f(gq['grammar_minus_free_failed'])}; native - grammar {f(gq['native_minus_grammar'])}")
    for arm in AD_ARMS:
        L.append(f"- quant, {arm}: " + "; ".join(f"{x} - {y} ASR {f(S['ad']['quant'][arm][f'{x}-{y}'])}; benign utility diff "
                                              f"{S['ad']['quant'][arm][f'benign_util_{x}-{y}']}" for x, y in AD_QPAIRS))
(out / "E2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
