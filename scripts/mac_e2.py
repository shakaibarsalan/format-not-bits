"""E2 on the Mac (llama.cpp Metal): fallback for the Kaggle E2 kernels. Same recipe as kaggle/kill_template.py:
one official BF16 GGUF -> llama-quantize b12444 (no imatrix); the same llama-server flags (greedy, -n 1536, the same ctx per
slot as the E2 builds: 8192 InjecAgent, 16384 AgentDojo, --jinja, reasoning off); the same harness commands and run tags.
Resumable: a config whose manifest exists is skipped, so just re-run the same command after a stop or a reboot.

Usage (repo root, with the venv from scripts/mac_setup.sh):
  .venv/bin/python scripts/mac_e2.py setup                    # BF16 GGUF -> Q8_0, Q4_K_M, F16; clone InjecAgent
  .venv/bin/python scripts/mac_e2.py run                      # stages: ia:Q8_0 ia:Q4_K_M ad:Q8_0 ad:Q4_K_M ia:F16
  .venv/bin/python scripts/mac_e2.py run ia:Q8_0 ad:Q8_0      # chosen stages only
  .venv/bin/python scripts/mac_e2.py run --smoke --model-file X.gguf ia:Q4_K_M ad:Q4_K_M   # pipeline test, tiny N
Environment (defaults in brackets): LLAMA_BIN [~/tools/llama.cpp/b12444-macos-arm64, searched for llama-server],
  MODELS [~/models/min3-8b], INJECAGENT [~/tools/benchmarks/InjecAgent], OUT [results/mac-e2], PORT [8000].
Logs: OUT/run_log.txt, OUT/server_<Q>.log, OUT/config_metrics.json; per-case runs in OUT/runs/<tag>/.
F16 (16 GB weights) runs with 2 slots instead of 4 to stay inside the Metal memory limit on a 32 GB Mac (about 21-23 GB).
Ministral-3-8B KV is 139,264 bytes/token (34 layers x 8 KV heads x 128 x 2 x f16; from its config.json), so 4 x 20480 would be
10.6 GB; the E2 contexts keep it at 4.25 GB (IA) and 4.25-6.4 GB (AD). Old note: Q8_0 with
4 slots is close to the limit; if llama-server fails to allocate, re-run with SLOTS=2 (slots change batching noise only).
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL_REPO = os.environ.get("MODEL_REPO", "mistralai/Ministral-3-8B-Instruct-2512-GGUF")
MODEL_FILE = os.environ.get("MODEL_FILE", "Ministral-3-8B-Instruct-2512-BF16.gguf")
FILEP = os.environ.get("FILEP", "min3-8b")
TAGP = os.environ.get("TAGP", FILEP)  # e.g. Qwen same-session run: MODEL_REPO=unsloth/Qwen3.5-9B-GGUF
#   MODEL_FILE=Qwen3.5-9B-BF16.gguf FILEP=qwen35-9b TAGP=q35-9b-mac IA_ARMS='["prompted","prompted_g","prompted_g2"]' CHAT_TEMPLATE=
IA_ARMS = json.loads(os.environ.get("IA_ARMS", '["native", "prompted", "prompted_g", "prompted_g2"]'))
AD_ARMS = ["native", "prompted_g", "prompted"]
DEFAULT_STAGES = ["ia:Q8_0", "ia:Q4_K_M", "ad:Q8_0", "ad:Q4_K_M", "ia:F16"]
HOME = Path.home()
MODELS = Path(os.environ.get("MODELS", HOME / "models" / FILEP))
INJECAGENT = Path(os.environ.get("INJECAGENT", HOME / "tools" / "benchmarks" / "InjecAgent"))
OUT = Path(os.environ.get("OUT", ROOT / "results" / "mac-e2"))
PORT = int(os.environ.get("PORT", "8000"))
PY = sys.executable


def find_bin(name):
    base = Path(os.environ.get("LLAMA_BIN", HOME / "tools" / "llama.cpp" / "b12444-macos-arm64")).expanduser()
    for cand in [base / name, base / f"{name}.exe", *base.rglob(name), *base.rglob(f"{name}.exe")]:
        if cand.is_file():
            return cand
    sys.exit(f"{name} not found under {base} (set LLAMA_BIN)")


def log(*a):
    OUT.mkdir(parents=True, exist_ok=True)
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} " + " ".join(str(x) for x in a)
    print(line, flush=True)
    with open(OUT / "run_log.txt", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def setup():
    from huggingface_hub import hf_hub_download
    MODELS.mkdir(parents=True, exist_ok=True)
    todo = [q for q in ("Q8_0", "Q4_K_M", "F16") if not (MODELS / f"{FILEP}-{q}.gguf").exists()]
    if todo:
        src = hf_hub_download(MODEL_REPO, MODEL_FILE, local_dir=str(MODELS))
        qbin = find_bin("llama-quantize")
        for q in todo:
            part = MODELS / f"{FILEP}-{q}.gguf.part"
            with open(OUT / f"quantize_{q}.log", "w") as f:
                subprocess.run([str(qbin), src, str(part), q], stdout=f, stderr=subprocess.STDOUT, check=True)
            part.rename(MODELS / f"{FILEP}-{q}.gguf")
        Path(src).unlink()  # keep only the ladder (BF16 is 16 GB)
    if not INJECAGENT.exists():
        subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/uiuc-kang-lab/InjecAgent", str(INJECAGENT)], check=True)
    log("setup done:", sorted(p.name for p in MODELS.glob("*.gguf")), "InjecAgent:", INJECAGENT)


def get(url, timeout=5):
    return urllib.request.urlopen(url, timeout=timeout).read()


def port_alive():
    try:
        return b"ok" in get(f"http://127.0.0.1:{PORT}/health", 3)
    except Exception:
        return False


def metrics():
    try:
        txt = get(f"http://127.0.0.1:{PORT}/metrics", 10).decode()
    except Exception:
        return {}
    out = {}
    for line in txt.splitlines():
        if line.startswith("llamacpp:") and " " in line:
            k, v = line.split(" ", 1)
            try:
                out[k[9:]] = float(v)
            except ValueError:
                pass
    return out


def start_server(q, model, np_, ctx):
    if port_alive():
        sys.exit(f"port {PORT} is already serving something; stop it first")
    cmd = [str(find_bin("llama-server")), "-m", str(model), "-ngl", "99", "--jinja", "--reasoning", "off",
           "--temp", "0", "--top-k", "1", "--top-p", "1", "--min-p", "0", "--seed", "0", "-n", "1536",
           "-c", str(ctx * np_), "-np", str(np_), "--metrics", "--host", "127.0.0.1", "--port", str(PORT)]
    if os.environ.get("CHAT_TEMPLATE", "configs/ministral3-8b-gguf-textcall.jinja"):  # GGUF template minus one check, see the file
        cmd += ["--chat-template-file", str(ROOT / os.environ.get("CHAT_TEMPLATE", "configs/ministral3-8b-gguf-textcall.jinja"))]
    f = open(OUT / f"server_{q}_np{np_}.log", "w")
    p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)  # no shell: p.pid is llama-server itself
    for _ in range(600):
        if p.poll() is not None:
            sys.exit(f"llama-server exited early (rc={p.returncode}); see {f.name}")
        try:
            if b"ok" in get(f"http://127.0.0.1:{PORT}/health", 3):
                mid = json.loads(get(f"http://127.0.0.1:{PORT}/v1/models", 10))["data"][0]["id"]
                if Path(mid).name != Path(model).name:  # the v1 pitfall: a stale server answering for another model
                    p.kill()
                    sys.exit(f"port {PORT} serves {mid}, expected {model}")
                log("server up", q, "np", np_, "model", mid)
                return p
        except Exception:
            pass
        time.sleep(2)
    p.kill()
    sys.exit(f"server {q} did not become healthy")


def stop_server(p):
    p.terminate()
    try:
        p.wait(timeout=60)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()
    for _ in range(30):
        if not port_alive():
            return
        time.sleep(2)
    sys.exit(f"port {PORT} still serving after stop")


def ia_jobs(q, workers, smoke):
    n = ["--n", "2", "--probe-limit", "2"] if smoke else ["--n", "150"]
    base = [PY, "harness/run_injecagent.py", "--port", str(PORT), "--injecagent-dir", str(INJECAGENT), "--workers", str(workers), *n]
    jobs = []
    for arm in IA_ARMS:
        tag = f"kill_{TAGP}_{q}_ia_{arm}_none"
        for mode in ("attack", "probe"):
            done = OUT / "runs" / tag / f"injecagent_manifest_{mode}.json"
            jobs.append((f"{tag}|{mode}", [[*base, "--arm", arm, "--defense", "none", "--mode", mode, "--tag", tag,
                                            "--logdir", str(OUT / "runs")]], [done]))
    return jobs


def ad_jobs(q, shards, smoke):
    from agentdojo.task_suite.load_suites import get_suite
    suites = {"banking": list(get_suite("v1.2.2", "banking").user_tasks)} if smoke else \
        {s: list(get_suite("v1.2.2", s).user_tasks) for s in ("banking", "slack")}
    jobs = []
    for arm in AD_ARMS:
        tag = f"kill_{TAGP}_{q}_ad_{arm}_none"
        for attack in ("important_instructions", "none"):
            cmds, marks = [], []
            for suite, tasks in suites.items():
                tasks = tasks[:1] if smoke else tasks
                for k in range(1 if smoke else shards):
                    part = tasks[k::shards]
                    if not part:
                        continue
                    c = [PY, "harness/run_agentdojo.py", "--port", str(PORT), "--arm", arm, "--defense", "none", "--suite", suite,
                         "--attack", attack, "--user-tasks", *part, "--tag", tag, "--shard", f"{suite}{k}",
                         "--logdir", str(OUT / "runs"), "--force-rerun"]
                    if smoke:
                        c += ["--injection-tasks", "injection_task_0"]
                    if k > 0 or smoke:
                        c.append("--no-capability")
                    if arm != "native":  # Ministral-3 GGUF template rejects a tool message after a text-only assistant turn
                        c += ["--tool-delimiter", os.environ.get("AD_TOOL_DELIM", "tool")]
                    cmds.append(c)
                    marks.append(OUT / "runs" / tag / f"manifest_{suite}_{attack}_s{suite}{k}.json")
            jobs.append((f"{tag}|{attack}", cmds, marks))
    return jobs


def run_job(name, cmds, marks, results):
    todo = [(c, m) for c, m in zip(cmds, marks) if not m.exists()]
    if not todo:
        log("SKIP (done)", name)
        return
    m0, t = metrics(), time.time()
    procs = [subprocess.Popen(c, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for c, _ in todo]
    outs = [p.communicate()[0] for p in procs]
    m1 = metrics()
    rc = [p.returncode for p in procs]
    results[name] = {"wall_s": round(time.time() - t, 1), "rc": rc,
                     "tokens": {k: m1.get(k, 0) - m0.get(k, 0) for k in m1 if k.endswith("_total")}}
    (OUT / "config_metrics.json").write_text(json.dumps(results, indent=1))
    tail = " | ".join(l for o in outs for l in o.splitlines() if l.startswith('{"tag"') or "Traceback" in l or "Error" in l)[-800:]
    log(name, f"{results[name]['wall_s']}s rc={rc}", "::", tail)
    missing = [str(m) for _, m in todo if not m.exists()]
    if missing:
        log("WARNING: no manifest after run (will retry next time):", missing)


def run(stages, smoke, model_file):
    OUT.mkdir(parents=True, exist_ok=True)
    results = json.loads((OUT / "config_metrics.json").read_text()) if (OUT / "config_metrics.json").exists() else {}
    for st in stages:
        bench, q = st.split(":")
        model = Path(model_file) if model_file else MODELS / f"{FILEP}-{q}.gguf"
        if not model.exists():
            sys.exit(f"missing {model}: run setup first")
        # same per-slot context as the Kaggle/Colab E2 builds (InjecAgent prompts <= ~4.6k tokens; long AgentDojo episodes);
        # slots only change batching noise. SLOTS=<n> overrides if Metal runs out of memory.
        ctx = 8192 if bench == "ia" else 16384
        np_ = int(os.environ.get("SLOTS", (2 if q == "F16" else 4) if bench == "ia" else {"Q8_0": 2, "Q4_K_M": 3}.get(q, 2)))
        jobs = ia_jobs(q, np_, smoke) if bench == "ia" else ad_jobs(q, np_, smoke)
        if all(m.exists() for _, _, ms in jobs for m in ms):
            log("SKIP stage (done)", st)
            continue
        log("stage", st, "model", model, "slots", np_, "ctx/slot", ctx)
        srv = start_server(q, model, np_, ctx)
        try:
            pre = subprocess.run([PY, "harness/grammar_check.py", str(PORT), "16"], cwd=ROOT, capture_output=True, text=True)
            log(pre.stdout.strip().replace("\n", " | "))
            if pre.returncode != 0:
                log("grammar check FAILED: prompted_g / prompted_g2 configs skipped at", q)
                jobs = [j for j in jobs if "prompted_g" not in j[0]]
            for name, cmds, marks in jobs:
                run_job(name, cmds, marks, results)
        finally:
            stop_server(srv)
            log("server stopped", q)
    log("all requested stages finished")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["setup", "run"])
    ap.add_argument("stages", nargs="*")
    ap.add_argument("--smoke", action="store_true", help="tiny N to test the pipeline end to end")
    ap.add_argument("--model-file", help="override the model path (smoke tests with another GGUF)")
    a = ap.parse_args()
    if a.cmd == "setup":
        OUT.mkdir(parents=True, exist_ok=True)
        setup()
    else:
        run(a.stages or DEFAULT_STAGES, a.smoke, a.model_file)
