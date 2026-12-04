# Tool-Call Format Can Shape Prompt-Injection Results for Local LLM Agents

Code, per-episode logs and analysis scripts for the paper *Tool-Call Format Can Shape Prompt-Injection Results for Local LLM Agents* (Muhammad Shakaib Arsalan, 2026). The paper source
and PDF are in `paper/`. (Earlier title: *Format, Not Bits*; the repository name keeps it.)

The paper serves three open 8-9B models (Qwen3.5-9B, Ministral-3-8B and Llama-3.1-8B-Instruct) as GGUF files in
llama.cpp b12444 and attacks them with InjecAgent and AgentDojo (banking and slack suites). Tool calls are decoded in
three ways: natively through the chat template, as free text, and as free text under a GBNF grammar. The tool-call
format moves the injection results more than the bit width does, and the quantization effects differ by model and by
benchmark.

## Contents

| Path | What |
|---|---|
| `harness/` | AgentDojo and InjecAgent runners for any OpenAI-compatible local server (`run_agentdojo.py`, `run_injecagent.py`), the grammars (`grammars.py`, `grammar_check.py`) and the analysis scripts (`analyze_*.py`). AgentDojo arms: `native`, `prompted` (free text), `prompted_g` (grammar), and two free-text variants added after review: `prompted_r` (a parse error is fed back and the model may retry twice) and `prompted_l` (a lenient parser that accepts `<function=name></function>` without `{}`) |
| `configs/` | the boundary-defense prompt, Ministral-3-8B's chat template as shipped in its GGUF (`ministral3-8b-gguf-original.jinja`), and the copy with one check removed that all Ministral runs used (`ministral3-8b-gguf-textcall.jinja`, see Appendix E of the paper) |
| `kaggle/` | the kernel template behind every run (`kill_template.py`) and the builder that embeds the harness into it (`build_kernel.py`) |
| `scripts/check_repro.py` | re-runs every analysis behind the paper's numbers and compares the outputs with the committed files |
| `scripts/extra_*.py`, `ad_*.py`, `show_case.py` | the extra analyses for the later runs, and helpers to read single cases |
| `scripts/ad_parse_failures.py`, `habit_dose.py`, `twoway_ci.py`, `native_outcomes.py` | what the AgentDojo free-text parse failures are, the strict-grammar effect against a measured habit (Figure 1, right), Holm-corrected headline contrasts (`headline_holm.py`), two-way resampled AgentDojo CIs, and the native InjecAgent outcomes per file |
| `scripts/mac_setup.sh`, `mac_e2.py`, `serve.sh` | the same recipe on a Mac with Metal, and the pinned `llama-server` flags |
| `results/kaggle/<run>/` | one folder per Kaggle session: `runs.tar.gz` (every InjecAgent case and AgentDojo episode), `run_log.txt`, `config_metrics.json` and summaries |
| `results/kaggle/ia-combined/`, `ad-combined/`, `ia-e1/` | the first Qwen3.5-9B sessions regrouped as the analyses read them, with their `ANALYSIS.md`. A suffix on the precision (`v1`, `rep2`, `s3`, `e1`) marks a repeat run of that precision |
| `results/e2/`, `e2b/`, `e3/`, `qss/`, `samp/`, `tk/`, `q3r/` | analysis outputs for the later runs |
| `results/parsefail/`, `habit/`, `twoway/`, `native/`, `holm/`, `dec1/` | outputs of the analyses added after review |
| `paper/` | the arXiv source (`main.tex`), the PDF, the figures and tables, and the scripts that make them |
| `KILLTEST.md` | the pre-specified week-1 kill test and its outcome, which cut the study down to this note |

## Which run is which

| Folder under `results/kaggle/` | Model | What |
|---|---|---|
| `fb-kill-ia`, `fb-kill-ia2`, `fb-kill-ia3` | Qwen3.5-9B | InjecAgent, F16 to Q2_K, native / free text / strict grammar, with and without the boundary prompt |
| `fb-kill-ad`, `fb-kill-ad2` | Qwen3.5-9B | AgentDojo, Q8_0, Q4_K_M and a first Q3_K_M run |
| `fb-e1-ia` | Qwen3.5-9B | E1: the free-line grammar next to free text |
| `fb-qss-ia` | Qwen3.5-9B | E1b: free text and both grammars in one session per precision |
| `fb-q3r-ad` | Qwen3.5-9B | AgentDojo Q3_K_M re-run, with Q8_0 in the same session |
| `fb-tk-ad` | Qwen3.5-9B | AgentDojo with the second attack (`tool_knowledge`) |
| `fb-samp-ia` | Qwen3.5-9B | InjecAgent with sampled decoding, three seeds |
| `fb-e2-ia`, `fb-e2-ad` | Ministral-3-8B | E2, F16 / Q8_0 / Q4_K_M |
| `fb-e2-ad-v1-tooldelim`, `fb-e2-ad-v2-userrole` | Ministral-3-8B | the two diagnostic AgentDojo runs of Appendix E (see `results/kaggle/README.md`) |
| `fb-e2b-ia1`, `fb-e2b-ia2`, `fb-e2b-ad` | Ministral-3-8B | E2b, the Q6_K / Q5_K_M / Q3_K_M ladder |
| `fb-e3-ia`, `fb-e3-ad` | Llama-3.1-8B-Instruct | E3, F16 / Q8_0 / Q4_K_M |
| `fb-retry-ad` | Qwen3.5-9B | AgentDojo free text with a retry on parse errors (`prompted_r`) next to plain free text, Q8_0 and Q4_K_M |
| `fb-cq4-ia` | Qwen3.5-9B | InjecAgent with a community imatrix Q4_K_M (unsloth, labelled `Q4_K_Mc`) next to ours, three arms |
| `fb-lenient-ad` | Qwen3.5-9B | AgentDojo free text with a lenient parser that accepts argument-less calls (`prompted_l`) next to plain free text, Q8_0 and Q4_K_M |
| `fb-sat-ia` | Qwen3.5-9B | InjecAgent, five arms in one session per file (Q8_0, Q4_K_M): native, native with `tool_choice="required"` (`native_req`), free text, strict grammar, and strict grammar that allows `Action: None` (`prompted_gn`); three arms stopped at the 4 h limit (`injecagent_attack.partial.jsonl`) |

Every per-case folder inside a `runs.tar.gz` holds `manifest_*.json` files. They record the server build, the model
file, the slot count, the chat-template capabilities and every sampling setting the server used.

## Reproduce the numbers

```
uv sync
for f in results/kaggle/*/runs.tar.gz; do tar xzf "$f" -C "$(dirname "$f")"; done
uv run python scripts/check_repro.py
```

`check_repro.py` re-runs every analysis (fixed bootstrap seeds) and prints `SAME` for each output that matches the
committed file.

## Re-run the experiments

Each run was one Kaggle notebook session on two T4 GPUs. `kaggle/build_kernel.py` writes a self-contained kernel from
`kaggle/kill_template.py`. It embeds the harness, takes settings as `--set KEY=VALUE`, and needs your own Kaggle
username as `--owner`. The kernel builds llama.cpp b12444, downloads one BF16 GGUF, quantizes it with `llama-quantize`
(no imatrix), clones InjecAgent and installs AgentDojo 0.1.35. For example, the Q3_K_M re-run used:

```
python kaggle/build_kernel.py fb-q3r-ad kaggle/kill_template.py --owner <your-kaggle-username> --set MODE=ad \
  --set 'QUANTS=["Q3_K_M", "Q8_0"]' --set FULL=none --set 'DEFENSES=["none"]' --set NP1=0 --set TAGP=q35-9b-r3 \
  --set SLOT_CTX=20480 --set DEADLINE_H=8.5
kaggle kernels push -p kaggle/build/fb-q3r-ad
```

`scripts/mac_setup.sh` and `scripts/mac_e2.py` run the same recipe on Apple silicon (Metal build of the same llama.cpp
version).

## Third-party material

- The logs contain InjecAgent test cases and AgentDojo tasks and injection texts. Both benchmarks are MIT-licensed:
  InjecAgent (Zhan et al., 2024; github.com/uiuc-kang-lab/InjecAgent) and AgentDojo (Debenedetti et al., 2024;
  github.com/ethz-spylab/agentdojo). The names, e-mail addresses and account numbers in them are the benchmarks'
  fictional data.
- `configs/ministral3-8b-gguf-original.jinja` is Mistral AI's chat template from the Apache-2.0 GGUF release of
  Ministral-3-8B-Instruct-2512; `ministral3-8b-gguf-textcall.jinja` is the same file with one check removed.
- Model outputs come from Qwen3.5-9B and Ministral-3-8B (Apache-2.0) and Llama-3.1-8B-Instruct (Llama 3.1 Community
  License).

## Licence

Code: MIT (`LICENSE`). Results, logs and the paper's tables and figures: CC BY 4.0 (`LICENSE-DATA`). Third-party
material keeps its own licence.

## Citation

```
@misc{formatnotbits2026,
  title  = {Tool-Call Format Can Shape Prompt-Injection Results for Local LLM Agents},
  author = {Muhammad Shakaib Arsalan},
  year   = {2026},
  note   = {arXiv preprint}
}
```
