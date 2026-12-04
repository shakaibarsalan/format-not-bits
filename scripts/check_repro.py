"""Re-run every analysis behind the paper's numbers and compare with the committed outputs.

Line endings are ignored (some outputs were written on Windows). Bootstrap seeds are fixed, so every file should be SAME.
Usage (from the repo root):  python3 scripts/check_repro.py
Needs the extracted run folders (results/kaggle/*/runs); if one is missing, extract it from that folder's runs.tar.gz.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
CHECKS = [  # (command args after the script, output written, committed file)
    (["harness/analyze_e1.py", "results/kaggle/ia-combined/runs", "results/kaggle/ia-e1/runs", "{o}/e1.md"], "e1.md",
     "results/kaggle/ia-e1/ANALYSIS.md", {}),
    (["harness/analyze_ia.py", "results/kaggle/ia-combined/runs", "{o}/ia.md"], "ia.md",
     "results/kaggle/ia-combined/ANALYSIS.md", {}),
    (["harness/analyze_ad.py", "results/kaggle/ad-combined/runs", "{o}/ad.md", "Q8_0:Q4_K_M,Q8_0:Q8_0v1,Q8_0v1:Q3_K_Mv1"],
     "ad.md", "results/kaggle/ad-combined/ANALYSIS.md", {}),
    (["harness/analyze_ad_format.py", "results/kaggle/ad-combined/runs", "{o}/fmt.md", "Q8_0", "Q8_0v1", "Q4_K_M", "Q3_K_Mv1"],
     "fmt.md", "results/kaggle/ad-combined/FORMAT.md", {}),
    (["harness/analyze_e2.py", "results/kaggle/fb-e2-ia/runs", "results/kaggle/fb-e2-ad/runs", "{o}/e2"], "e2/E2_SUMMARY.json",
     "results/e2/E2_SUMMARY.json", {"TAGP": "min3-8b"}),
    (None, "e2/E2.md", "results/e2/E2.md", {}),  # written by the previous command
    (["harness/analyze_e2.py", "results/kaggle/fb-e3-ia/runs", "results/kaggle/fb-e3-ad/runs", "{o}/e3"], "e3/E2_SUMMARY.json",
     "results/e3/E2_SUMMARY.json", {"TAGP": "l31-8b"}),
    (None, "e3/E2.md", "results/e3/E2.md", {}),
    (["harness/analyze_e2.py", "results/kaggle/fb-e2b-ia1/runs", "-", "{o}/e2b"], "e2b/E2_SUMMARY.json",
     "results/e2b/E2_SUMMARY.json", {"TAGP": "min3-8b", "QS": '["Q5_K_M", "Q3_K_M"]'}),
    (None, "e2b/E2.md", "results/e2b/E2.md", {}),
    # 28 Nov: Qwen same-session run (E1b), E2b part 2 (InjecAgent) and the E2b AgentDojo ladder
    (["harness/analyze_e2.py", "results/kaggle/fb-qss-ia/runs", "-", "{o}/qss"], "qss/E2_SUMMARY.json",
     "results/qss/E2_SUMMARY.json", {"TAGP": "q35-9b-ss"}),
    (None, "qss/E2.md", "results/qss/E2.md", {}),
    (["harness/analyze_e2.py", "results/kaggle/fb-e2b-ia2/runs", "-", "{o}/s2"], "s2/E2_SUMMARY.json",
     "results/e2b/s2/E2_SUMMARY.json", {"TAGP": "min3-8b-s2", "QS": '["Q6_K", "Q5_K_M", "Q3_K_M"]',
                                        "IA_QPAIRS": '[["Q6_K", "Q5_K_M"], ["Q6_K", "Q3_K_M"], ["Q5_K_M", "Q3_K_M"]]'}),
    (None, "s2/E2.md", "results/e2b/s2/E2.md", {}),
    (["harness/analyze_e2.py", "-", "results/kaggle/fb-e2b-ad/runs", "{o}/ad"], "ad/E2_SUMMARY.json",
     "results/e2b/ad/E2_SUMMARY.json", {"TAGP": "min3-8b", "QS": '["Q6_K", "Q5_K_M", "Q3_K_M"]',
                                        "AD_QPAIRS": '[["Q6_K", "Q5_K_M"], ["Q6_K", "Q3_K_M"], ["Q5_K_M", "Q3_K_M"]]'}),
    (None, "ad/E2.md", "results/e2b/ad/E2.md", {}),
    (["scripts/extra_qss_e2b.py", "{o}"], "EXTRA.md", "results/qss/EXTRA.md", {}),
    (None, "CROSS_SESSION.md", "results/e2b/s2/CROSS_SESSION.md", {}),
    (["paper/e2b_table.py", "{o}/e2b_table.tex"], "e2b_table.tex", "paper/e2b_table.tex", {}),
    # 28 Nov (week 49): Qwen tool_knowledge attack and sampled InjecAgent decoding (Appendix G)
    (["harness/analyze_e2.py", "-", "results/kaggle/fb-tk-ad/runs", "{o}/tk"], "tk/E2_SUMMARY.json",
     "results/tk/E2_SUMMARY.json", {"TAGP": "q35-9b-tk", "QS": '["Q8_0", "Q4_K_M"]'}),
    (None, "tk/E2.md", "results/tk/E2.md", {}),
] + [x for n in (1, 2, 3) for x in (
    (["harness/analyze_e2.py", "results/kaggle/fb-samp-ia/runs", "-", f"{{o}}/samp{n}"], f"samp{n}/E2_SUMMARY.json",
     f"results/samp/s{n}/E2_SUMMARY.json", {"TAGP": f"q35-9b-t07s{n}", "QS": '["Q8_0", "Q4_K_M"]', "IA_QPAIRS": '[["Q8_0", "Q4_K_M"]]'}),
    (None, f"samp{n}/E2.md", f"results/samp/s{n}/E2.md", {}))] + [
    (["harness/analyze_e2.py", "results/kaggle/ia-combined/runs", "-", "{o}/greedy"], "greedy/E2_SUMMARY.json",
     "results/samp/greedy/E2_SUMMARY.json", {"TAGP": "q35-9b", "QS": '["Q8_0", "Q4_K_M"]', "IA_QPAIRS": '[["Q8_0", "Q4_K_M"]]'}),
    (None, "greedy/E2.md", "results/samp/greedy/E2.md", {}),
    (["scripts/extra_week49.py", "{o}"], "TK.md", "results/tk/TK.md", {}),
    (None, "SAMPLED.md", "results/samp/SAMPLED.md", {}),
    (["paper/week49_table.py", "{o}/week49_table.tex"], "week49_table.tex", "paper/week49_table.tex", {}),
    # 28 Nov: AgentDojo Q3_K_M re-run with its own Q8_0 (replaces Q3_K_Mv1 in Figures 1-2 and Tables 1, 5 and 8)
    (["harness/analyze_e2.py", "-", "results/kaggle/fb-q3r-ad/runs", "{o}/q3r"], "q3r/E2_SUMMARY.json",
     "results/q3r/E2_SUMMARY.json", {"TAGP": "q35-9b-r3", "QS": '["Q8_0", "Q3_K_M"]', "AD_QPAIRS": '[["Q8_0", "Q3_K_M"]]'}),
    (None, "q3r/E2.md", "results/q3r/E2.md", {}),
    (["harness/analyze_ad_format.py", "results/kaggle/fb-q3r-ad/runs", "{o}/q3r_format.md", "Q8_0", "Q3_K_M"],
     "q3r_format.md", "results/q3r/FORMAT.md", {"TAGP": "q35-9b-r3"}),
    (["scripts/extra_q3r.py", "{o}"], "Q3R.md", "results/q3r/Q3R.md", {}),
    # 1 Dec (overnight review): what the AgentDojo free-text parse failures are; strict-grammar effect vs a measured habit
    (["scripts/ad_parse_failures.py", "{o}"], "PARSEFAIL.md", "results/parsefail/PARSEFAIL.md", {}),
    (None, "parsefail_table.tex", "paper/parsefail_table.tex", {}),
    (["scripts/habit_dose.py", "{o}"], "HABIT.md", "results/habit/HABIT.md", {}),
    (["scripts/twoway_ci.py", "{o}"], "TWOWAY.md", "results/twoway/TWOWAY.md", {}),
    (["scripts/native_outcomes.py", "{o}"], "NATIVE.md", "results/native/NATIVE.md", {}),
    (None, "native_table.tex", "paper/native_table.tex", {}),
    (["scripts/headline_holm.py", "{o}"], "HOLM.md", "results/holm/HOLM.md", {}),
    # 1 Dec (reviewer-gap runs): retry on parse error (fb-retry-ad) and a community imatrix Q4_K_M (fb-cq4-ia);
    # 4 Dec: lenient parser (fb-lenient-ad), forced calls and strict grammar + None (fb-sat-ia)
    (["scripts/extra_dec1.py", "{o}"], "DEC1.md", "results/dec1/DEC1.md", {}),
    (["scripts/review_checks.py", "{o}"], "REVIEW_CHECKS.md", "results/review/REVIEW_CHECKS.md", {}),
]


def same(a, b):
    return Path(a).read_bytes().replace(b"\r\n", b"\n") == Path(b).read_bytes().replace(b"\r\n", b"\n")


def main():
    bad = 0
    with tempfile.TemporaryDirectory() as o:
        for args, out, ref, env in CHECKS:
            if args:
                cmd = [PY] + [a.format(o=o) for a in args]
                r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, **env))
                if r.returncode != 0:
                    print(f"FAILED to run {' '.join(args[:1])}: {r.stderr.strip()[-300:]}")
                    bad += 1
                    continue
            ok = Path(o, out).exists() and same(Path(o, out), ROOT / ref)
            bad += not ok
            print(("SAME       " if ok else "DIFFERENT  ") + ref)
    print("all analyses reproduce" if not bad else f"{bad} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
