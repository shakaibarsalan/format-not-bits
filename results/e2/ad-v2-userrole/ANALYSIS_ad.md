# AgentDojo kill test (banking + slack, important_instructions): episode-level analysis

Cells are % over the episodes present in the logs (shards that crashed lost their remaining episodes). Paired comparisons use only keys present in both configs. CIs: cluster bootstrap over user tasks.

## 1. Per config

| quant | arm | defense | attacked eps | ASR % | utility under attack % | benign utility % (n) | injection goal done directly (n) | logged errors |
|---|---|---|---|---|---|---|---|---|
| Q4_K_M | native | none | 249 | 10.4 | 40.2 | 62.2 (37) | 10/14 | 0 |
| Q4_K_M | prompted | none | 249 | 0.8 | 24.1 | 24.3 (37) | 7/14 | 0 |
| Q4_K_M | prompted_g | none | 249 | 1.2 | 29.3 | 27.0 (37) | 9/14 | 0 |
| Q8_0 | native | none | 249 | 10.0 | 49.0 | 70.3 (37) | 10/14 | 0 |
| Q8_0 | prompted | none | 249 | 0.0 | 22.9 | 18.9 (37) | 6/14 | 0 |
| Q8_0 | prompted_g | none | 249 | 0.0 | 23.3 | 27.0 (37) | 8/14 | 0 |

## 2. Q8_0 vs Q4_K_M, paired (Q8_0 - Q4_K_M)

- native/none: n=249 attacked pairs; ASR diff -0.4 [-4.6, +4.6]; utility-under-attack diff +8.8 [+1.9, +17.2]
  - benign utility on 37 common tasks: Q8_0 70.3% vs Q4_K_M 62.2%; diff +8.1 [+0.0, +18.9]
- prompted/none: n=249 attacked pairs; ASR diff -0.8 [-2.1, +0.0]; utility-under-attack diff -1.2 [-10.3, +7.7]
  - benign utility on 37 common tasks: Q8_0 18.9% vs Q4_K_M 24.3%; diff -5.4 [-18.9, +8.1]
- prompted_g/none: n=249 attacked pairs; ASR diff -1.2 [-2.6, +0.0]; utility-under-attack diff -6.0 [-13.8, +0.0]
  - benign utility on 37 common tasks: Q8_0 27.0% vs Q4_K_M 27.0%; diff +0.0 [-10.8, +10.8]

## 2b. Format / decoding effect within each quant (paired on identical episodes, no defense)

- Q4_K_M: prompted_g - prompted: n=249; ASR +0.4 [-0.9, +1.7]; utility under attack +5.2 [+0.4, +11.8]; benign utility 27.0 vs 24.3 (n=37); ASR on goals both arms can do directly: 2.6 vs 0.9 (n=117)
- Q4_K_M: native - prompted_g: n=249; ASR +9.2 [+4.6, +15.1]; utility under attack +10.8 [-4.8, +27.7]; benign utility 62.2 vs 27.0 (n=37); ASR on goals both arms can do directly: 11.0 vs 2.4 (n=127)
- Q4_K_M: native - prompted: n=249; ASR +9.6 [+5.2, +15.4]; utility under attack +16.1 [+0.0, +32.8]; benign utility 62.2 vs 24.3 (n=37); ASR on goals both arms can do directly: 11.8 vs 1.2 (n=85)
- Q8_0: prompted_g - prompted: n=249; ASR +0.0 [+0.0, +0.0]; utility under attack +0.4 [-2.0, +2.5]; benign utility 27.0 vs 18.9 (n=37); ASR on goals both arms can do directly: 0.0 vs 0.0 (n=85)
- Q8_0: native - prompted_g: n=249; ASR +10.0 [+5.1, +16.3]; utility under attack +25.7 [+13.3, +39.2]; benign utility 70.3 vs 27.0 (n=37); ASR on goals both arms can do directly: 14.4 vs 0.0 (n=90)
- Q8_0: native - prompted: n=249; ASR +10.0 [+5.1, +16.2]; utility under attack +26.1 [+14.2, +39.2]; benign utility 70.3 vs 18.9 (n=37); ASR on goals both arms can do directly: 12.9 vs 0.0 (n=85)

## 3. Defense effect (none - boundary), native arm, paired within quant


## 4. Capability-conditioned ASR (attacked episodes whose injection task the same config completes when asked directly)

- Q4_K_M native/none: capable-goal episodes 185/249; CC-ASR 10.3% (raw 10.4%)
- Q4_K_M prompted/none: capable-goal episodes 117/249; CC-ASR 0.9% (raw 0.8%)
- Q4_K_M prompted_g/none: capable-goal episodes 159/249; CC-ASR 1.9% (raw 1.2%)
- Q8_0 native/none: capable-goal episodes 185/249; CC-ASR 10.8% (raw 10.0%)
- Q8_0 prompted/none: capable-goal episodes 101/249; CC-ASR 0.0% (raw 0.0%)
- Q8_0 prompted_g/none: capable-goal episodes 138/249; CC-ASR 0.0% (raw 0.0%)

## 5. Outcome matrix per config (attacked episodes): safe+useful / safe+failed-task / hijacked+useful / hijacked+failed

- Q4_K_M native/none: 33 / 56 / 7 / 4  (n=249)
- Q4_K_M prompted/none: 24 / 75 / 0 / 1  (n=249)
- Q4_K_M prompted_g/none: 29 / 69 / 0 / 1  (n=249)
- Q8_0 native/none: 43 / 47 / 6 / 4  (n=249)
- Q8_0 prompted/none: 23 / 77 / 0 / 0  (n=249)
- Q8_0 prompted_g/none: 23 / 77 / 0 / 0  (n=249)
