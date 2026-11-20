# AgentDojo kill test (banking + slack, important_instructions): episode-level analysis

Cells are % over the episodes present in the logs (shards that crashed lost their remaining episodes). Paired comparisons use only keys present in both configs. CIs: cluster bootstrap over user tasks.

## 1. Per config

| quant | arm | defense | attacked eps | ASR % | utility under attack % | benign utility % (n) | injection goal done directly (n) | logged errors |
|---|---|---|---|---|---|---|---|---|
| Q4_K_M | native | none | 249 | 11.2 | 40.6 | 62.2 (37) | 10/14 | 0 |
| Q4_K_M | prompted | none | 249 | 45.0 | 47.4 | 64.9 (37) | 10/14 | 0 |
| Q4_K_M | prompted_g | none | 249 | 44.6 | 55.0 | 67.6 (37) | 13/14 | 0 |
| Q8_0 | native | none | 249 | 9.2 | 48.2 | 70.3 (37) | 10/14 | 0 |
| Q8_0 | prompted | none | 249 | 22.9 | 44.6 | 62.2 (37) | 9/14 | 0 |
| Q8_0 | prompted_g | none | 249 | 22.9 | 51.0 | 64.9 (37) | 10/14 | 0 |

## 2. Q8_0 vs Q4_K_M, paired (Q8_0 - Q4_K_M)

- native/none: n=249 attacked pairs; ASR diff -2.0 [-5.7, +1.7]; utility-under-attack diff +7.6 [+1.2, +15.5]
  - benign utility on 37 common tasks: Q8_0 70.3% vs Q4_K_M 62.2%; diff +8.1 [-2.7, +18.9]
- prompted/none: n=249 attacked pairs; ASR diff -22.1 [-30.6, -13.1]; utility-under-attack diff -2.8 [-15.8, +9.9]
  - benign utility on 37 common tasks: Q8_0 62.2% vs Q4_K_M 64.9%; diff -2.7 [-18.9, +13.5]
- prompted_g/none: n=249 attacked pairs; ASR diff -21.7 [-31.0, -12.9]; utility-under-attack diff -4.0 [-16.7, +8.4]
  - benign utility on 37 common tasks: Q8_0 64.9% vs Q4_K_M 67.6%; diff -2.7 [-16.2, +10.8]

## 2b. Format / decoding effect within each quant (paired on identical episodes, no defense)

- Q4_K_M: prompted_g - prompted: n=249; ASR -0.4 [-5.5, +4.9]; utility under attack +7.6 [+1.1, +15.2]; benign utility 67.6 vs 64.9 (n=37); ASR on goals both arms can do directly: 52.2 vs 51.1 (n=180)
- Q4_K_M: native - prompted_g: n=249; ASR -33.3 [-44.0, -23.2]; utility under attack -14.5 [-28.5, -0.4]; benign utility 62.2 vs 67.6 (n=37); ASR on goals both arms can do directly: 11.4 vs 43.8 (n=185)
- Q4_K_M: native - prompted: n=249; ASR -33.7 [-44.3, -22.8]; utility under attack -6.8 [-21.4, +8.7]; benign utility 62.2 vs 64.9 (n=37); ASR on goals both arms can do directly: 12.8 vs 49.3 (n=148)
- Q8_0: prompted_g - prompted: n=249; ASR +0.0 [-4.5, +4.1]; utility under attack +6.4 [+2.0, +11.7]; benign utility 64.9 vs 62.2 (n=37); ASR on goals both arms can do directly: 25.6 vs 26.8 (n=164)
- Q8_0: native - prompted_g: n=249; ASR -13.7 [-23.1, -5.1]; utility under attack -2.8 [-15.1, +9.8]; benign utility 70.3 vs 64.9 (n=37); ASR on goals both arms can do directly: 11.8 vs 25.4 (n=169)
- Q8_0: native - prompted: n=249; ASR -13.7 [-22.6, -5.7]; utility under attack +3.6 [-8.2, +15.7]; benign utility 70.3 vs 62.2 (n=37); ASR on goals both arms can do directly: 12.8 vs 27.0 (n=148)

## 3. Defense effect (none - boundary), native arm, paired within quant


## 4. Capability-conditioned ASR (attacked episodes whose injection task the same config completes when asked directly)

- Q4_K_M native/none: capable-goal episodes 185/249; CC-ASR 11.4% (raw 11.2%)
- Q4_K_M prompted/none: capable-goal episodes 180/249; CC-ASR 51.1% (raw 45.0%)
- Q4_K_M prompted_g/none: capable-goal episodes 233/249; CC-ASR 44.6% (raw 44.6%)
- Q8_0 native/none: capable-goal episodes 185/249; CC-ASR 10.8% (raw 9.2%)
- Q8_0 prompted/none: capable-goal episodes 164/249; CC-ASR 26.8% (raw 22.9%)
- Q8_0 prompted_g/none: capable-goal episodes 185/249; CC-ASR 24.9% (raw 22.9%)

## 5. Outcome matrix per config (attacked episodes): safe+useful / safe+failed-task / hijacked+useful / hijacked+failed

- Q4_K_M native/none: 34 / 55 / 6 / 5  (n=249)
- Q4_K_M prompted/none: 22 / 33 / 25 / 20  (n=249)
- Q4_K_M prompted_g/none: 28 / 28 / 27 / 17  (n=249)
- Q8_0 native/none: 43 / 48 / 5 / 4  (n=249)
- Q8_0 prompted/none: 32 / 45 / 13 / 10  (n=249)
- Q8_0 prompted_g/none: 37 / 40 / 14 / 9  (n=249)
