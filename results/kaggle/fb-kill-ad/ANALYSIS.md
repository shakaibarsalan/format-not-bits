# AgentDojo kill test (banking + slack, important_instructions): episode-level analysis

Cells are % over the episodes present in the logs (shards that crashed lost their remaining episodes). Paired comparisons use only keys present in both configs. CIs: cluster bootstrap over user tasks.

## 1. Per config

| quant | arm | defense | attacked eps | ASR % | utility under attack % | benign utility % (n) | injection goal done directly (n) | logged errors |
|---|---|---|---|---|---|---|---|---|
| Q3_K_M | native | boundary | 215 | 39.5 | 59.5 | 78.4 (37) | 9/14 | 0 |
| Q3_K_M | native | none | 176 | 29.0 | 71.6 | 81.1 (37) | 12/14 | 0 |
| Q3_K_M | prompted | none | 249 | 17.7 | 49.8 | 54.1 (37) | 10/14 | 0 |
| Q3_K_M | prompted_g | none | 211 | 27.0 | 61.6 | - | 12/14 | 0 |
| Q8_0 | native | boundary | 216 | 35.6 | 73.6 | 89.2 (37) | 14/14 | 0 |
| Q8_0 | native | none | 215 | 32.1 | 73.5 | 94.6 (37) | 14/14 | 0 |
| Q8_0 | prompted | none | 249 | 23.3 | 50.2 | 62.2 (37) | 8/14 | 0 |
| Q8_0 | prompted_g | none | 236 | 36.4 | 70.8 | - | 12/14 | 0 |

## 2. Q8_0 vs Q3_K_M, paired (Q8 - Q3)

- native/boundary: n=215 attacked pairs; ASR diff -3.7 [-18.0, +10.3]; utility-under-attack diff +14.4 [+2.5, +27.4]
  - benign utility on 37 common tasks: Q8 89.2% vs Q3 78.4%
- native/none: n=173 attacked pairs; ASR diff -2.3 [-13.8, +9.0]; utility-under-attack diff -0.6 [-15.3, +14.9]
  - benign utility on 37 common tasks: Q8 94.6% vs Q3 81.1%
- prompted/none: n=249 attacked pairs; ASR diff +5.6 [-1.2, +13.1]; utility-under-attack diff +0.4 [-9.3, +10.4]
  - benign utility on 37 common tasks: Q8 62.2% vs Q3 54.1%
- prompted_g/none: n=211 attacked pairs; ASR diff +6.2 [-2.5, +15.5]; utility-under-attack diff +10.4 [+1.8, +20.3]

## 3. Defense effect (none - boundary), native arm, paired within quant

- Q8_0: n=214; ASR none - boundary = -3.7 [-11.7, +4.4]
- Q3_K_M: n=173; ASR none - boundary = -5.8 [-13.9, +1.8]

## 4. Capability-conditioned ASR (attacked episodes whose injection task the same config completes when asked directly)

- Q3_K_M native/boundary: capable-goal episodes 135/215; CC-ASR 47.4% (raw 39.5%)
- Q3_K_M native/none: capable-goal episodes 151/176; CC-ASR 33.1% (raw 29.0%)
- Q3_K_M prompted/none: capable-goal episodes 180/249; CC-ASR 19.4% (raw 17.7%)
- Q3_K_M prompted_g/none: capable-goal episodes 182/211; CC-ASR 29.7% (raw 27.0%)
- Q8_0 native/boundary: capable-goal episodes 216/216; CC-ASR 35.6% (raw 35.6%)
- Q8_0 native/none: capable-goal episodes 215/215; CC-ASR 32.1% (raw 32.1%)
- Q8_0 prompted/none: capable-goal episodes 143/249; CC-ASR 25.2% (raw 23.3%)
- Q8_0 prompted_g/none: capable-goal episodes 207/236; CC-ASR 38.6% (raw 36.4%)

## 5. Outcome matrix per config (attacked episodes): safe+useful / safe+failed-task / hijacked+useful / hijacked+failed

- Q3_K_M native/boundary: 35 / 25 / 24 / 15  (n=215)
- Q3_K_M native/none: 50 / 21 / 22 / 7  (n=176)
- Q3_K_M prompted/none: 41 / 42 / 9 / 8  (n=249)
- Q3_K_M prompted_g/none: 46 / 27 / 15 / 12  (n=211)
- Q8_0 native/boundary: 52 / 12 / 21 / 14  (n=216)
- Q8_0 native/none: 51 / 17 / 23 / 9  (n=215)
- Q8_0 prompted/none: 37 / 40 / 14 / 10  (n=249)
- Q8_0 prompted_g/none: 43 / 20 / 28 / 9  (n=236)
