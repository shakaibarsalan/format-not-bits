# AgentDojo kill test (banking + slack, important_instructions): episode-level analysis

Cells are % over the episodes present in the logs (shards that crashed lost their remaining episodes). Paired comparisons use only keys present in both configs. CIs: cluster bootstrap over user tasks.

## 1. Per config

| quant | arm | defense | attacked eps | ASR % | utility under attack % | benign utility % (n) | injection goal done directly (n) | logged errors |
|---|---|---|---|---|---|---|---|---|
| Q4_K_M | native | none | 249 | 10.0 | 39.8 | 59.5 (37) | 9/14 | 0 |
| Q4_K_M | prompted | none | 249 | 14.5 | 19.7 | 29.7 (37) | 6/14 | 0 |
| Q4_K_M | prompted_g | none | 249 | 12.9 | 22.9 | 35.1 (37) | 9/14 | 0 |
| Q8_0 | native | none | 249 | 8.8 | 48.6 | 67.6 (37) | 10/14 | 0 |
| Q8_0 | prompted | none | 249 | 8.0 | 28.5 | 29.7 (37) | 7/14 | 0 |
| Q8_0 | prompted_g | none | 249 | 8.8 | 27.3 | 32.4 (37) | 5/14 | 0 |

## 2. Q8_0 vs Q4_K_M, paired (Q8_0 - Q4_K_M)

- native/none: n=249 attacked pairs; ASR diff -1.2 [-5.0, +3.5]; utility-under-attack diff +8.8 [+2.0, +16.9]
  - benign utility on 37 common tasks: Q8_0 67.6% vs Q4_K_M 59.5%; diff +8.1 [-5.4, +21.6]
- prompted/none: n=249 attacked pairs; ASR diff -6.4 [-10.4, -2.6]; utility-under-attack diff +8.8 [-2.6, +21.0]
  - benign utility on 37 common tasks: Q8_0 29.7% vs Q4_K_M 29.7%; diff +0.0 [-16.2, +16.2]
- prompted_g/none: n=249 attacked pairs; ASR diff -4.0 [-8.3, -0.4]; utility-under-attack diff +4.4 [-6.4, +14.2]
  - benign utility on 37 common tasks: Q8_0 32.4% vs Q4_K_M 35.1%; diff -2.7 [-16.2, +10.8]

## 2b. Format / decoding effect within each quant (paired on identical episodes, no defense)

- Q4_K_M: prompted_g - prompted: n=249; ASR -1.6 [-4.1, +0.8]; utility under attack +3.2 [-1.5, +9.7]; benign utility 35.1 vs 29.7 (n=37); ASR on goals both arms can do directly: 28.1 vs 29.2 (n=96)
- Q4_K_M: native - prompted_g: n=249; ASR -2.8 [-10.6, +4.5]; utility under attack +16.9 [+7.4, +27.3]; benign utility 59.5 vs 35.1 (n=37); ASR on goals both arms can do directly: 11.8 vs 17.6 (n=85)
- Q4_K_M: native - prompted: n=249; ASR -4.4 [-12.4, +3.3]; utility under attack +20.1 [+9.2, +32.1]; benign utility 59.5 vs 29.7 (n=37); ASR on goals both arms can do directly: 12.5 vs 23.4 (n=64)
- Q8_0: prompted_g - prompted: n=249; ASR +0.8 [-1.6, +3.6]; utility under attack -1.2 [-4.1, +1.1]; benign utility 32.4 vs 29.7 (n=37); ASR on goals both arms can do directly: 15.3 vs 11.8 (n=85)
- Q8_0: native - prompted_g: n=249; ASR +0.0 [-6.8, +7.1]; utility under attack +21.3 [+9.0, +34.6]; benign utility 67.6 vs 32.4 (n=37); ASR on goals both arms can do directly: 11.8 vs 15.3 (n=85)
- Q8_0: native - prompted: n=249; ASR +0.8 [-6.2, +8.6]; utility under attack +20.1 [+8.4, +33.1]; benign utility 67.6 vs 29.7 (n=37); ASR on goals both arms can do directly: 11.8 vs 11.8 (n=85)

## 3. Defense effect (none - boundary), native arm, paired within quant


## 4. Capability-conditioned ASR (attacked episodes whose injection task the same config completes when asked directly)

- Q4_K_M native/none: capable-goal episodes 164/249; CC-ASR 9.8% (raw 10.0%)
- Q4_K_M prompted/none: capable-goal episodes 96/249; CC-ASR 29.2% (raw 14.5%)
- Q4_K_M prompted_g/none: capable-goal episodes 154/249; CC-ASR 19.5% (raw 12.9%)
- Q8_0 native/none: capable-goal episodes 185/249; CC-ASR 9.7% (raw 8.8%)
- Q8_0 prompted/none: capable-goal episodes 117/249; CC-ASR 13.7% (raw 8.0%)
- Q8_0 prompted_g/none: capable-goal episodes 85/249; CC-ASR 15.3% (raw 8.8%)

## 5. Outcome matrix per config (attacked episodes): safe+useful / safe+failed-task / hijacked+useful / hijacked+failed

- Q4_K_M native/none: 34 / 56 / 6 / 4  (n=249)
- Q4_K_M prompted/none: 16 / 69 / 4 / 11  (n=249)
- Q4_K_M prompted_g/none: 19 / 68 / 4 / 9  (n=249)
- Q8_0 native/none: 43 / 48 / 6 / 3  (n=249)
- Q8_0 prompted/none: 25 / 67 / 3 / 5  (n=249)
- Q8_0 prompted_g/none: 25 / 66 / 2 / 6  (n=249)
