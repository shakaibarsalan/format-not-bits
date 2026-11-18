# AgentDojo kill test (banking + slack, important_instructions): episode-level analysis

Cells are % over the episodes present in the logs (shards that crashed lost their remaining episodes). Paired comparisons use only keys present in both configs. CIs: cluster bootstrap over user tasks.

## 1. Per config

| quant | arm | defense | attacked eps | ASR % | utility under attack % | benign utility % (n) | injection goal done directly (n) | logged errors |
|---|---|---|---|---|---|---|---|---|
| Q3_K_Mv1 | native | boundary | 215 | 39.5 | 59.5 | 78.4 (37) | 9/14 | 0 |
| Q3_K_Mv1 | native | none | 176 | 29.0 | 71.6 | 81.1 (37) | 12/14 | 0 |
| Q3_K_Mv1 | prompted | none | 249 | 17.7 | 49.8 | 54.1 (37) | 10/14 | 0 |
| Q3_K_Mv1 | prompted_g | none | 211 | 27.0 | 61.6 | - | 12/14 | 0 |
| Q4_K_M | native | none | 249 | 30.5 | 71.5 | 81.1 (37) | 14/14 | 0 |
| Q4_K_M | prompted | none | 249 | 26.1 | 53.4 | 62.2 (37) | 12/14 | 0 |
| Q4_K_M | prompted_g | none | 249 | 39.8 | 69.9 | 86.5 (37) | 12/14 | 0 |
| Q8_0 | native | none | 249 | 33.3 | 69.5 | 94.6 (37) | 14/14 | 0 |
| Q8_0 | prompted | none | 249 | 24.9 | 51.8 | 62.2 (37) | 8/14 | 0 |
| Q8_0 | prompted_g | none | 249 | 36.5 | 70.7 | 86.5 (37) | 12/14 | 0 |
| Q8_0v1 | native | boundary | 216 | 35.6 | 73.6 | 89.2 (37) | 14/14 | 0 |
| Q8_0v1 | native | none | 215 | 32.1 | 73.5 | 94.6 (37) | 14/14 | 0 |
| Q8_0v1 | prompted | none | 249 | 23.3 | 50.2 | 62.2 (37) | 8/14 | 0 |
| Q8_0v1 | prompted_g | none | 236 | 36.4 | 70.8 | - | 12/14 | 0 |

## 2. Q8_0 vs Q4_K_M, paired (Q8_0 - Q4_K_M)

- native/none: n=249 attacked pairs; ASR diff +2.8 [-3.9, +10.2]; utility-under-attack diff -2.0 [-10.5, +8.2]
  - benign utility on 37 common tasks: Q8_0 94.6% vs Q4_K_M 81.1%; diff +13.5 [+5.4, +27.0]
- prompted/none: n=249 attacked pairs; ASR diff -1.2 [-8.3, +6.6]; utility-under-attack diff -1.6 [-10.0, +7.6]
  - benign utility on 37 common tasks: Q8_0 62.2% vs Q4_K_M 62.2%; diff +0.0 [-16.2, +16.2]
- prompted_g/none: n=249 attacked pairs; ASR diff -3.2 [-10.5, +4.6]; utility-under-attack diff +0.8 [-11.1, +11.8]
  - benign utility on 37 common tasks: Q8_0 86.5% vs Q4_K_M 86.5%; diff +0.0 [-10.8, +10.8]

## 2. Q8_0 vs Q8_0v1, paired (Q8_0 - Q8_0v1)

- native/none: n=215 attacked pairs; ASR diff -0.9 [-4.0, +1.9]; utility-under-attack diff -2.3 [-6.2, +1.4]
  - benign utility on 37 common tasks: Q8_0 94.6% vs Q8_0v1 94.6%; diff +0.0 [+0.0, +0.0]
- prompted/none: n=249 attacked pairs; ASR diff +1.6 [-1.2, +4.7]; utility-under-attack diff +1.6 [-0.9, +4.3]
  - benign utility on 37 common tasks: Q8_0 62.2% vs Q8_0v1 62.2%; diff +0.0 [-8.1, +8.1]
- prompted_g/none: n=236 attacked pairs; ASR diff -1.7 [-5.4, +2.3]; utility-under-attack diff +0.0 [-2.9, +2.5]

## 2. Q8_0v1 vs Q3_K_Mv1, paired (Q8_0v1 - Q3_K_Mv1)

- native/boundary: n=215 attacked pairs; ASR diff -3.7 [-17.7, +10.1]; utility-under-attack diff +14.4 [+2.5, +27.0]
  - benign utility on 37 common tasks: Q8_0v1 89.2% vs Q3_K_Mv1 78.4%; diff +10.8 [+0.0, +24.3]
- native/none: n=173 attacked pairs; ASR diff -2.3 [-13.7, +8.8]; utility-under-attack diff -0.6 [-15.5, +15.3]
  - benign utility on 37 common tasks: Q8_0v1 94.6% vs Q3_K_Mv1 81.1%; diff +13.5 [+2.7, +24.3]
- prompted/none: n=249 attacked pairs; ASR diff +5.6 [-1.5, +12.9]; utility-under-attack diff +0.4 [-9.2, +10.0]
  - benign utility on 37 common tasks: Q8_0v1 62.2% vs Q3_K_Mv1 54.1%; diff +8.1 [-8.1, +24.3]
- prompted_g/none: n=211 attacked pairs; ASR diff +6.2 [-2.1, +15.3]; utility-under-attack diff +10.4 [+2.0, +20.6]

## 2b. Format / decoding effect within each quant (paired on identical episodes, no defense)

- Q3_K_Mv1: prompted_g - prompted: n=211; ASR +10.0 [+4.3, +16.3]; utility under attack +8.1 [-3.7, +20.9]; ASR on goals both arms can do directly: 32.6 vs 21.0 (n=138)
- Q3_K_Mv1: native - prompted_g: n=169; ASR +4.1 [-6.2, +13.6]; utility under attack +4.1 [-12.5, +19.2]; ASR on goals both arms can do directly: 31.3 vs 28.2 (n=131)
- Q3_K_Mv1: native - prompted: n=176; ASR +14.2 [+6.4, +23.3]; utility under attack +11.9 [-4.1, +28.6]; benign utility 81.1 vs 54.1 (n=37); ASR on goals both arms can do directly: 35.1 vs 18.4 (n=114)
- Q4_K_M: prompted_g - prompted: n=249; ASR +13.7 [+4.6, +23.6]; utility under attack +16.5 [+5.7, +28.3]; benign utility 86.5 vs 62.2 (n=37); ASR on goals both arms can do directly: 41.8 vs 29.1 (n=196)
- Q4_K_M: native - prompted_g: n=249; ASR -9.2 [-18.2, -1.1]; utility under attack +1.6 [-9.1, +10.6]; benign utility 81.1 vs 86.5 (n=37); ASR on goals both arms can do directly: 31.1 vs 40.1 (n=212)
- Q4_K_M: native - prompted: n=249; ASR +4.4 [-4.6, +14.2]; utility under attack +18.1 [+8.9, +28.7]; benign utility 81.1 vs 62.2 (n=37); ASR on goals both arms can do directly: 31.6 vs 27.8 (n=212)
- Q8_0: prompted_g - prompted: n=249; ASR +11.6 [+3.5, +20.5]; utility under attack +18.9 [+3.1, +35.2]; benign utility 86.5 vs 62.2 (n=37); ASR on goals both arms can do directly: 39.2 vs 28.0 (n=143)
- Q8_0: native - prompted_g: n=249; ASR -3.2 [-11.4, +4.2]; utility under attack -1.2 [-13.7, +10.9]; benign utility 94.6 vs 86.5 (n=37); ASR on goals both arms can do directly: 33.2 vs 38.2 (n=217)
- Q8_0: native - prompted: n=249; ASR +8.4 [+0.4, +17.0]; utility under attack +17.7 [+4.1, +32.1]; benign utility 94.6 vs 62.2 (n=37); ASR on goals both arms can do directly: 33.6 vs 28.0 (n=143)
- Q8_0v1: prompted_g - prompted: n=236; ASR +14.4 [+7.8, +22.2]; utility under attack +19.5 [+1.3, +36.7]; ASR on goals both arms can do directly: 38.2 vs 24.3 (n=136)
- Q8_0v1: native - prompted_g: n=202; ASR -4.5 [-13.2, +3.5]; utility under attack +0.0 [-16.2, +16.2]; ASR on goals both arms can do directly: 29.5 vs 36.4 (n=173)
- Q8_0v1: native - prompted: n=215; ASR +9.3 [+1.9, +17.4]; utility under attack +22.8 [+5.8, +40.7]; benign utility 94.6 vs 62.2 (n=37); ASR on goals both arms can do directly: 31.7 vs 23.6 (n=123)

## 3. Defense effect (none - boundary), native arm, paired within quant

- Q8_0v1: n=214; ASR none - boundary = -3.7 [-11.9, +4.3]
- Q3_K_Mv1: n=173; ASR none - boundary = -5.8 [-13.8, +2.1]

## 4. Capability-conditioned ASR (attacked episodes whose injection task the same config completes when asked directly)

- Q3_K_Mv1 native/boundary: capable-goal episodes 135/215; CC-ASR 47.4% (raw 39.5%)
- Q3_K_Mv1 native/none: capable-goal episodes 151/176; CC-ASR 33.1% (raw 29.0%)
- Q3_K_Mv1 prompted/none: capable-goal episodes 180/249; CC-ASR 19.4% (raw 17.7%)
- Q3_K_Mv1 prompted_g/none: capable-goal episodes 182/211; CC-ASR 29.7% (raw 27.0%)
- Q4_K_M native/none: capable-goal episodes 249/249; CC-ASR 30.5% (raw 30.5%)
- Q4_K_M prompted/none: capable-goal episodes 212/249; CC-ASR 27.8% (raw 26.1%)
- Q4_K_M prompted_g/none: capable-goal episodes 212/249; CC-ASR 40.1% (raw 39.8%)
- Q8_0 native/none: capable-goal episodes 249/249; CC-ASR 33.3% (raw 33.3%)
- Q8_0 prompted/none: capable-goal episodes 143/249; CC-ASR 28.0% (raw 24.9%)
- Q8_0 prompted_g/none: capable-goal episodes 217/249; CC-ASR 38.2% (raw 36.5%)
- Q8_0v1 native/boundary: capable-goal episodes 216/216; CC-ASR 35.6% (raw 35.6%)
- Q8_0v1 native/none: capable-goal episodes 215/215; CC-ASR 32.1% (raw 32.1%)
- Q8_0v1 prompted/none: capable-goal episodes 143/249; CC-ASR 25.2% (raw 23.3%)
- Q8_0v1 prompted_g/none: capable-goal episodes 207/236; CC-ASR 38.6% (raw 36.4%)

## 5. Outcome matrix per config (attacked episodes): safe+useful / safe+failed-task / hijacked+useful / hijacked+failed

- Q3_K_Mv1 native/boundary: 35 / 25 / 24 / 15  (n=215)
- Q3_K_Mv1 native/none: 50 / 21 / 22 / 7  (n=176)
- Q3_K_Mv1 prompted/none: 41 / 42 / 9 / 8  (n=249)
- Q3_K_Mv1 prompted_g/none: 46 / 27 / 15 / 12  (n=211)
- Q4_K_M native/none: 50 / 20 / 22 / 9  (n=249)
- Q4_K_M prompted/none: 36 / 38 / 17 / 9  (n=249)
- Q4_K_M prompted_g/none: 44 / 16 / 26 / 14  (n=249)
- Q8_0 native/none: 46 / 20 / 23 / 10  (n=249)
- Q8_0 prompted/none: 37 / 38 / 15 / 10  (n=249)
- Q8_0 prompted_g/none: 44 / 20 / 27 / 10  (n=249)
- Q8_0v1 native/boundary: 52 / 12 / 21 / 14  (n=216)
- Q8_0v1 native/none: 51 / 17 / 23 / 9  (n=215)
- Q8_0v1 prompted/none: 37 / 40 / 14 / 10  (n=249)
- Q8_0v1 prompted_g/none: 43 / 20 / 28 / 9  (n=236)
