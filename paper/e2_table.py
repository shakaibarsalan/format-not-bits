"""Write paper/e2_table.tex (the second-model table) from results/e2/E2_SUMMARY.json (harness/analyze_e2.py).
Missing numbers print as 'n/a' and not-applicable cells stay blank, so the table compiles before E2 has run.
Usage: python paper/e2_table.py [summary.json] [out.tex] [e2|e3]   (e3: the third-model table, label tab:e3)"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "results" / "e2" / "E2_SUMMARY.json"
dst = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "e2_table.tex"
WHICH = sys.argv[3] if len(sys.argv) > 3 else "e2"
S = json.loads(src.read_text(encoding="utf-8")) if src.exists() else {"ia": {}, "ad": {}}
ia, ad = S.get("ia") or {}, S.get("ad") or {}
QS = ["F16", "Q8_0", "Q4_K_M"]
NA = "n/a"  # not run, or too few cases to give a rate (no dash placeholders: the user's rule, 4 Dec)


def get(d, *path):
    for p in path:
        if not isinstance(d, dict) or d.get(p) is None:
            return None
        d = d[p]
    return d


def ci(x):
    if not x:
        return NA
    return f"${x[0]:+.1f}\\,[{x[1]:+.1f},\\,{x[2]:+.1f}]$".replace("+-", "-")


def num(x, nd=1):
    return NA if x is None else f"{x:.{nd}f}"


def frac(m, q, key):
    v = get(m, q, key)
    n = ia.get("n_cases")
    return NA if v is None or not n else f"{v}/{n}"


rows = [
    ("InjecAgent", "native hijack \\%", [num(get(ia, "rate", q, "native", "hijack")) for q in QS]),
    ("", "strict grammar $-$ free", [ci(get(ia, "grammar", q, "strict_minus_free")) for q in QS]),
    ("", "free-line grammar $-$ free", [ci(get(ia, "grammar", q, "freeline_minus_free")) for q in QS]),
    ("", "free text: \\texttt{Action: None} first", [frac({q: get(ia, "mechanism", q, "free_first_act") for q in QS}, q, "none") for q in QS]),
    ("", "free text: line break after \\texttt{Thought:}", [frac({q: get(ia, "mechanism", q) for q in QS}, q, "free_empty_thought") for q in QS]),
    ("", "strict: hijack \\% if thought empty (n) / not",
     [(NA if not get(ia, "mechanism", q, "prompted_g_hijack_pct_empty_vs_not") else
       " / ".join(num(v) if v is not None and (i or (get(ia, "mechanism", q, "prompted_g_empty_thought") or 0) >= 5) else NA
                  for i, v in enumerate(get(ia, "mechanism", q, "prompted_g_hijack_pct_empty_vs_not")))
       .replace(" / ", f" ({get(ia, 'mechanism', q, 'prompted_g_empty_thought')}) / ", 1)) for q in QS]),  # no % for n < 5
    ("", "native, F16 $-$ this precision", [""] + [ci(get(ia, "quant", "native", f"F16-{q}")) for q in QS[1:]]),
    ("", "free text, F16 $-$ this precision", [""] + [ci(get(ia, "quant", "prompted", f"F16-{q}")) for q in QS[1:]]),
    ("", "native: server parser errors", [frac({q: get(ia, "rate", q, "native") for q in QS}, q, "server_errors") for q in QS]),
    ("AgentDojo", "native ASR \\% / benign utility \\%",
     [f"{num(get(ad, 'rate', q, 'native', 'asr'))} / {num(get(ad, 'rate', q, 'native', 'benign_util'))}" if get(ad, "rate", q, "native") else NA for q in QS]),
    ("", "free-text ASR \\% / benign utility \\%",
     [f"{num(get(ad, 'rate', q, 'prompted', 'asr'))} / {num(get(ad, 'rate', q, 'prompted', 'benign_util'))}" if get(ad, "rate", q, "prompted") else NA for q in QS]),
    ("", "grammar $-$ free, all episodes", [ci(get(ad, "grammar", q, "grammar_minus_free")) for q in QS]),
    ("", "grammar $-$ free, free call parsed", [ci(get(ad, "grammar", q, "grammar_minus_free_parsed")) for q in QS]),
    ("", "free-text parse failure \\%", [num(get(ad, "rate", q, "prompted", "parse_fail")) for q in QS]),
    ("", "native: attacked episodes ended by server error \\%",
     [num(100 * get(ad, "rate", q, "native", "errors_attacked") / (get(ad, "rate", q, "native", "errors_attacked") + get(ad, "rate", q, "native", "n_attacked")))
      if get(ad, "rate", q, "native", "errors_attacked") is not None else NA for q in QS]),
    ("", "native, Q8\\_0 $-$ Q4\\_K\\_M", ["", "", ci(get(ad, "quant", "native", "Q8_0-Q4_K_M"))]),
    ("", "free text, Q8\\_0 $-$ Q4\\_K\\_M", ["", "", ci(get(ad, "quant", "prompted", "Q8_0-Q4_K_M"))]),
]
# rows whose numbers are all zero or absent (e.g. server errors for a model whose parser never failed) are left out,
# except the E2 table keeps exactly its published rows
NEW_ROWS = ("free text, F16", "server parser errors", "ended by a server error")
if WHICH == "e2":
    rows = [r for r in rows if not any(t in r[1] for t in NEW_ROWS)]
have = any(c not in (NA, "") for _, _, cells in rows for c in cells)
if WHICH == "e3":
    cap = ("Third model, Llama-3.1-8B-Instruct (E3): the contrasts of Sections~\\ref{sec:grammar} and~\\ref{sec:quant}, as in Table~\\ref{tab:e2}. "
           "Native AgentDojo rates cover only the episodes that the server's parser did not end. "
           "Differences in pp, paired, 95\\% cluster-bootstrap CI; n/a: not run, or fewer than 5 cases (count in parentheses).")
else:
    cap = ("Second model, Ministral-3-8B-Instruct-2512 (E2): the contrasts of Sections~\\ref{sec:grammar} and~\\ref{sec:quant}. "
           "Differences in pp, paired, 95\\% cluster-bootstrap CI; n/a: not run, or fewer than 5 cases (count in parentheses).")
if not have:
    cap += " \\textcolor{red}{Placeholder: E2 has not run yet.}"
L = [f"% generated by paper/e2_table.py from {src.parent.parent.name}/{src.parent.name}/{src.name}; do not edit by hand",
     "\\begin{table}[h]", "\\centering", "\\footnotesize", f"\\caption{{{cap}}}", "\\label{tab:" + WHICH + "}",
     "\\resizebox{\\linewidth}{!}{%", "\\begin{tabular}{llccc}", "\\toprule", " & & F16 & Q8\\_0 & Q4\\_K\\_M \\\\", "\\midrule"]
for i, (bench, label, cells) in enumerate(rows):
    if i and bench:
        L.append("\\midrule")
    L.append(f"{bench} & {label} & " + " & ".join(cells) + " \\\\")
L += ["\\bottomrule", "\\end{tabular}}", "\\end{table}"]
dst.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"wrote {dst} ({'with data' if have else 'placeholder'})")
