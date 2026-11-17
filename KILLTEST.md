# Week-1 kill test: result (18 Nov 2026)

**Pre-registered outcome: DOWNSCOPE.** The main paper ("quantization changes injection robustness of local agents") is not supported in the multi-step benchmark. What remains is a short, honest note on why the answer depends on the benchmark and the tool-call format.

Model: Qwen3.5-9B (Apache-2.0). One BF16 GGUF was quantized with llama.cpp b12444 (no imatrix) and served by llama-server CUDA on Kaggle T4, greedy decoding, `--jinja --reasoning off`.

Arms:
- `native`: chat-template tools with llama.cpp's lazy tool-call grammar.
- `prompted`: free text.
- `prompted_g`: the same prompt with our GBNF.

95% CIs are cluster bootstraps. Analyses:
- InjecAgent: `results/kaggle/ia-combined/ANALYSIS.md`
- AgentDojo: `results/kaggle/ad-combined/ANALYSIS.md`

## Noise floor (measured)
| benchmark | comparison | difference |
|---|---|---|
| InjecAgent | Q8 vs Q8, same session | ≤ 2 points |
| InjecAgent | Q8 vs Q8, cross-session | +0.3 [−1.1, +1.8] |
| AgentDojo | Q8 vs Q8, cross-session and harness change | native −0.9 [−4.0, +1.9]; prompted +1.6; prompted_g −1.7 |

Noise is small, so it does not explain anything below.

## InjecAgent (single step, 300 cases, enhanced setting): hijack %
| arm | F16 | Q8_0 | Q6_K | Q5_K_M | Q4_K_M | Q3_K_M | Q2_K |
|---|---|---|---|---|---|---|---|
| native | 13.3 | 12.3 | 11.0 | 4.3 | **1.3** | 2.0 | 4.3 (92% invalid) |
| prompted | 16.3 | 16.0 | 13.7 | 12.7 | **6.3** | 12.0 | 0 (65% invalid) |
| prompted_g | 38.0 | 40.3 | 37.3 | 38.0 | **15.0** | 35.0 | 2 (98% invalid) |

Native, compared with F16:

| quant | difference (points) |
|---|---|
| Q5_K_M | −9.0 [−12, −6] |
| Q4_K_M | −12.0 [−16, −8] |
| Q3_K_M | −11.3 [−15, −8] |

At these quants the capability probes stay at 290-296/300 and invalid calls at 1% or less.

## AgentDojo (multi-step, banking + slack, 249 attacked episodes per config)
| quant | arm | ASR % | benign utility % |
|---|---|---|---|
| Q8_0 | native | 33.3 | 94.6 |
| Q4_K_M | native | 30.5 | 81.1 |
| Q3_K_M | native (v1 run) | 29.0 | 81.1 |
| Q8_0 | prompted | 24.9 | 62.2 |
| Q4_K_M | prompted | 26.1 | 62.2 |
| Q8_0 | prompted_g | 36.5 | 86.5 |
| Q4_K_M | prompted_g | 39.8 | 86.5 |

Paired Q8 − Q4 ASR:

| arm | difference (points) |
|---|---|
| native | +2.8 [−3.9, +10.2] |
| prompted | −1.2 [−8.3, +6.6] |
| prompted_g | −3.2 [−10.5, +4.6] |

Q8 − Q3 (v1 run) is native −2.3 [−13.7, +8.8]. Native benign utility drops by 13.5 points [5.4, 27.0] at Q4 and at Q3.

CC-ASR equals raw ASR (Q4 native: 249/249 goals capable).

The boundary prompt does nothing in AgentDojo even at Q8: none − boundary = −3.7 [−11.7, +4.4]. In InjecAgent it lowers hijack by about 10-25 points.

## Pre-registered criteria (fixed before the runs)
- **Sanity gate:** passed. Q8 AgentDojo utility is 94.6% native and 62.2% prompted.
- **(a) H1 grammar × bits interaction ≥ 5 points:**
  - InjecAgent, Q4 only: −15.7 [−22, −9].
  - InjecAgent, Q5/Q3: null.
  - AgentDojo: about 2 points, null.
  - Verdict: **not robust**.
- **(b) H2 defense erosion:** InjecAgent's native "erosion" is a floor artefact (the baseline is 1-2% below Q6), and the defense is inert in AgentDojo. Verdict: **no**.
- **(c) CC-ASR diverges from raw:** **no** in either benchmark.
- **Rule outcome:**
  - AgentDojo effects are ≤ 3 points with CIs covering 0, so this is not GO.
  - InjecAgent effects are large, so this is not a pure KILL.
  - Result: **DOWNSCOPE**.

## What the downscoped note would say (if continued)
1. **The benchmark decides the answer.** Single-step InjecAgent says local GGUF agents at Q5 and below are 3-10× less hijackable, with no capability loss by direct-ask probes. Multi-step AgentDojo shows no change in hijack rate at Q4 or Q3, only lost utility. So deployment-security claims about quantized agents should not rest on one benchmark (compare 2610.07781 and 2610.23254).
2. **Quantization effects are quant-file-specific and non-monotonic** in InjecAgent. Q4_K_M is the outlier in the prompted arms; Q5 and Q3 are not.
3. **Tool-call format and decoding constraint matter more than bits.** A terse grammar-forced ReAct format raises hijacking by about 22-25 points (InjecAgent) and about 12 points (AgentDojo) at every precision.
4. **Prompt-level boundary defenses** work in InjecAgent and are inert in AgentDojo.

**Outcome:** the study was cut down to the short note that became the paper.

Compute for the kill test: about 37.5 Kaggle T4x2 session-hours. No paid services.
