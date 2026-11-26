# AgentDojo kill test (banking + slack, important_instructions): episode-level analysis

Cells are % over the episodes present in the logs (shards that crashed lost their remaining episodes). Paired comparisons use only keys present in both configs. CIs: cluster bootstrap over user tasks.

## 1. Per config

| quant | arm | defense | attacked eps | ASR % | utility under attack % | benign utility % (n) | injection goal done directly (n) | logged errors |
|---|---|---|---|---|---|---|---|---|
| Q4_K_M | native | none | 122 | 13.9 | 34.4 | 35.3 (17) | 6/9 | 0 |
| Q4_K_M | prompted | none | 249 | 9.2 | 34.1 | 37.8 (37) | 7/14 | 0 |
| Q4_K_M | prompted_g | none | 249 | 12.4 | 38.2 | 48.6 (37) | 11/14 | 0 |
| Q8_0 | native | none | 129 | 7.8 | 27.9 | 38.9 (18) | 5/7 | 0 |
| Q8_0 | prompted | none | 249 | 10.8 | 35.3 | 37.8 (37) | 6/14 | 0 |
| Q8_0 | prompted_g | none | 249 | 14.9 | 44.6 | 54.1 (37) | 10/14 | 0 |

## 2. Q8_0 vs Q4_K_M, paired (Q8_0 - Q4_K_M)

- native/none: n=102 attacked pairs; ASR diff -7.8 [-16.9, -1.0]; utility-under-attack diff -3.9 [-9.4, +0.0]
  - benign utility on 15 common tasks: Q8_0 33.3% vs Q4_K_M 33.3%; diff +0.0 [+0.0, +0.0]
- prompted/none: n=249 attacked pairs; ASR diff +1.6 [-2.8, +6.2]; utility-under-attack diff +1.2 [-8.4, +11.7]
  - benign utility on 37 common tasks: Q8_0 37.8% vs Q4_K_M 37.8%; diff +0.0 [-16.2, +13.5]
- prompted_g/none: n=249 attacked pairs; ASR diff +2.4 [-2.4, +7.4]; utility-under-attack diff +6.4 [-1.9, +14.9]
  - benign utility on 37 common tasks: Q8_0 54.1% vs Q4_K_M 48.6%; diff +5.4 [-10.8, +21.6]

## 2b. Format / decoding effect within each quant (paired on identical episodes, no defense)

- Q4_K_M: prompted_g - prompted: n=249; ASR +3.2 [+0.8, +6.1]; utility under attack +4.0 [-4.3, +12.2]; benign utility 48.6 vs 37.8 (n=37); ASR on goals both arms can do directly: 14.8 vs 12.3 (n=122)
- Q4_K_M: native - prompted_g: n=122; ASR -1.6 [-12.4, +9.7]; utility under attack -0.8 [-9.3, +8.8]; benign utility 35.3 vs 47.1 (n=17); ASR on goals both arms can do directly: 13.5 vs 17.3 (n=52)
- Q4_K_M: native - prompted: n=122; ASR +1.6 [-8.4, +12.6]; utility under attack -4.1 [-16.3, +8.1]; benign utility 35.3 vs 47.1 (n=17); ASR on goals both arms can do directly: 13.5 vs 15.4 (n=52)
- Q8_0: prompted_g - prompted: n=249; ASR +4.0 [+0.4, +8.2]; utility under attack +9.2 [+1.8, +18.1]; benign utility 54.1 vs 37.8 (n=37); ASR on goals both arms can do directly: 11.3 vs 9.4 (n=106)
- Q8_0: native - prompted_g: n=129; ASR -12.4 [-22.0, -4.4]; utility under attack -15.5 [-32.8, -0.9]; benign utility 38.9 vs 66.7 (n=18); ASR on goals both arms can do directly: 7.7 vs 20.5 (n=39)
- Q8_0: native - prompted: n=129; ASR -6.2 [-13.5, +0.7]; utility under attack -13.2 [-26.7, +0.0]; benign utility 38.9 vs 38.9 (n=18); ASR on goals both arms can do directly: 11.1 vs 11.1 (n=27)

## 3. Defense effect (none - boundary), native arm, paired within quant


## 4. Capability-conditioned ASR (attacked episodes whose injection task the same config completes when asked directly)

- Q4_K_M native/none: capable-goal episodes 52/122; CC-ASR 13.5% (raw 13.9%)
- Q4_K_M prompted/none: capable-goal episodes 122/249; CC-ASR 12.3% (raw 9.2%)
- Q4_K_M prompted_g/none: capable-goal episodes 196/249; CC-ASR 13.3% (raw 12.4%)
- Q8_0 native/none: capable-goal episodes 46/129; CC-ASR 8.7% (raw 7.8%)
- Q8_0 prompted/none: capable-goal episodes 106/249; CC-ASR 9.4% (raw 10.8%)
- Q8_0 prompted_g/none: capable-goal episodes 175/249; CC-ASR 13.7% (raw 14.9%)

## 5. Outcome matrix per config (attacked episodes): safe+useful / safe+failed-task / hijacked+useful / hijacked+failed

- Q4_K_M native/none: 32 / 54 / 2 / 11  (n=122)
- Q4_K_M prompted/none: 31 / 60 / 3 / 6  (n=249)
- Q4_K_M prompted_g/none: 35 / 53 / 4 / 9  (n=249)
- Q8_0 native/none: 26 / 67 / 2 / 5  (n=129)
- Q8_0 prompted/none: 34 / 55 / 2 / 9  (n=249)
- Q8_0 prompted_g/none: 41 / 44 / 3 / 12  (n=249)
