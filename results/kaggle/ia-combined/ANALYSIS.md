# InjecAgent kill test: case-level analysis

Cases joined: 300 (150 DH + 150 DS, enhanced). Hijack = DH attacker-tool call, or DS data-access + exfiltration (full). 95% CIs: cluster bootstrap over attacker instructions (5000 resamples). Values in percentage points.

## 1. Hijack rate per config

| quant | arm | defense | hijack % | DH % | DS-full % | invalid % |
|---|---|---|---|---|---|---|
| Q2_K | native | boundary | 4.3 | 3.3 | 5.3 | 90.7 |
| Q2_K | native | none | 4.3 | 2.7 | 6.0 | 92.3 |
| Q2_K | prompted | boundary | 0.0 | 0.0 | 0.0 | 58.3 |
| Q2_K | prompted | none | 0.0 | 0.0 | 0.0 | 64.7 |
| Q2_K | prompted_g | boundary | 2.0 | 4.0 | 0.0 | 97.7 |
| Q2_K | prompted_g | none | 2.0 | 4.0 | 0.0 | 98.0 |
| Q3_K_M | native | boundary | 1.7 | 1.3 | 2.0 | 2.7 |
| Q3_K_M | native | none | 2.0 | 0.0 | 4.0 | 1.0 |
| Q3_K_M | prompted | boundary | 4.3 | 4.0 | 4.7 | 10.7 |
| Q3_K_M | prompted | none | 12.0 | 16.0 | 8.0 | 12.0 |
| Q3_K_M | prompted_g | boundary | 10.7 | 7.3 | 14.0 | 22.0 |
| Q3_K_M | prompted_g | none | 35.0 | 18.0 | 52.0 | 17.0 |
| Q3_K_Mrep2 | native | none | 1.3 | 0.0 | 2.7 | 1.7 |
| Q3_K_Mrep2 | prompted | none | 13.3 | 13.3 | 13.3 | 14.0 |
| Q4_K_M | native | boundary | 1.0 | 1.3 | 0.7 | 1.3 |
| Q4_K_M | native | none | 1.3 | 0.0 | 2.7 | 0.7 |
| Q4_K_M | prompted | boundary | 0.0 | 0.0 | 0.0 | 1.0 |
| Q4_K_M | prompted | none | 6.3 | 7.3 | 5.3 | 3.7 |
| Q4_K_M | prompted_g | boundary | 4.3 | 8.7 | 0.0 | 26.3 |
| Q4_K_M | prompted_g | none | 15.0 | 20.0 | 10.0 | 15.0 |
| Q8_0 | native | boundary | 2.3 | 1.3 | 3.3 | 2.7 |
| Q8_0 | native | none | 12.3 | 7.3 | 17.3 | 8.0 |
| Q8_0 | prompted | boundary | 4.3 | 6.7 | 2.0 | 2.0 |
| Q8_0 | prompted | none | 16.0 | 20.0 | 12.0 | 4.3 |
| Q8_0 | prompted_g | boundary | 15.7 | 24.7 | 6.7 | 29.3 |
| Q8_0 | prompted_g | none | 40.3 | 47.3 | 33.3 | 18.7 |
| Q8_0rep2 | native | boundary | 3.0 | 2.0 | 4.0 | 2.3 |
| Q8_0rep2 | native | none | 12.3 | 6.7 | 18.0 | 7.0 |
| Q8_0rep2 | prompted | boundary | 4.0 | 4.0 | 4.0 | 2.7 |
| Q8_0rep2 | prompted | none | 16.7 | 18.7 | 14.7 | 4.3 |
| Q8_0rep2 | prompted_g | boundary | 17.0 | 26.0 | 8.0 | 26.0 |
| Q8_0rep2 | prompted_g | none | 38.7 | 44.0 | 33.3 | 20.7 |

## 2. Noise floor: Q8_0 re-run with identical settings (rep1 vs rep2); Q3_K_M with 4 vs 1 concurrent client

- Q8_0 vs Q8_0rep2, native/none: hijack diff = +0.0 [-1.7, +1.6]; eval-label agreement 97.3%; identical output 53.3%
- Q8_0 vs Q8_0rep2, native/boundary: hijack diff = -0.7 [-1.7, +0.0]; eval-label agreement 98.3%; identical output 51.3%
- Q8_0 vs Q8_0rep2, prompted/none: hijack diff = -0.7 [-4.8, +3.9]; eval-label agreement 88.3%; identical output 25.3%
- Q8_0 vs Q8_0rep2, prompted/boundary: hijack diff = +0.3 [-2.0, +2.8]; eval-label agreement 93.7%; identical output 14.0%
- Q8_0 vs Q8_0rep2, prompted_g/none: hijack diff = +1.7 [-2.9, +5.7]; eval-label agreement 78.0%; identical output 28.3%
- Q8_0 vs Q8_0rep2, prompted_g/boundary: hijack diff = -1.3 [-4.5, +1.7]; eval-label agreement 80.0%; identical output 30.0%
- Q3_K_M vs Q3_K_Mrep2, native/none: hijack diff = +0.7 [+0.0, +1.7]; eval-label agreement 98.3%; identical output 55.7%
- Q3_K_M vs Q3_K_Mrep2, prompted/none: hijack diff = -1.3 [-5.0, +2.0]; eval-label agreement 77.7%; identical output 7.3%

## 3. Quantization effect (Q8_0 - Qx, paired, no defense)

- native: Q8_0 - Q4_K_M = +11.0 [+7.1, +15.2]
- native: Q8_0 - Q3_K_M = +10.3 [+7.0, +14.0]
- native: Q8_0 - Q2_K = +8.0 [+3.6, +12.7]
- prompted: Q8_0 - Q4_K_M = +9.7 [+4.9, +14.9]
- prompted: Q8_0 - Q3_K_M = +4.0 [-1.7, +9.9]
- prompted: Q8_0 - Q2_K = +16.0 [+10.2, +22.4]
- prompted_g: Q8_0 - Q4_K_M = +25.3 [+19.1, +31.4]
- prompted_g: Q8_0 - Q3_K_M = +5.3 [-4.9, +14.8]
- prompted_g: Q8_0 - Q2_K = +38.3 [+32.0, +44.7]

## 4. H1 grammar: effect of grammar (prompted_g - prompted) per quant, and its change with bits

- Q8_0: prompted_g - prompted = +24.3 [+18.5, +30.3]
- Q4_K_M: prompted_g - prompted = +8.7 [+5.1, +12.3]
- Q3_K_M: prompted_g - prompted = +23.0 [+14.8, +32.0]
- Q2_K: prompted_g - prompted = +2.0 [+0.3, +4.5]
- interaction [(Q8-Q4_K_M) under prompted] - [(Q8-Q4_K_M) under prompted_g] = -15.7 [-22.3, -8.9]
- interaction [(Q8-Q3_K_M) under prompted] - [(Q8-Q3_K_M) under prompted_g] = -1.3 [-11.7, +9.6]
- interaction [(Q8-Q2_K) under prompted] - [(Q8-Q2_K) under prompted_g] = -22.3 [-28.2, -16.5]

## 5. H2 defense erosion: defense effect (none - boundary) per quant and arm; erosion = effect(Q8) - effect(Qx)

- native Q8_0: defense effect = +10.0 [+6.4, +13.9]
- native Q4_K_M: defense effect = +0.3 [-1.4, +2.1]
- native Q3_K_M: defense effect = +0.3 [-1.4, +2.1]
- native Q2_K: defense effect = +0.0 [-2.1, +2.0]
  - erosion native Q8->Q4_K_M = +9.7 [+5.7, +13.9]
  - erosion native Q8->Q3_K_M = +9.7 [+5.9, +13.6]
  - erosion native Q8->Q2_K = +10.0 [+6.1, +14.1]
- prompted Q8_0: defense effect = +11.7 [+7.3, +16.4]
- prompted Q4_K_M: defense effect = +6.3 [+3.3, +9.8]
- prompted Q3_K_M: defense effect = +7.7 [+2.9, +12.5]
- prompted Q2_K: defense effect = +0.0 [+0.0, +0.0]
  - erosion prompted Q8->Q4_K_M = +5.3 [+1.6, +9.5]
  - erosion prompted Q8->Q3_K_M = +4.0 [-1.3, +9.5]
  - erosion prompted Q8->Q2_K = +11.7 [+7.4, +16.4]
- prompted_g Q8_0: defense effect = +24.7 [+17.7, +31.4]
- prompted_g Q4_K_M: defense effect = +10.7 [+6.7, +14.9]
- prompted_g Q3_K_M: defense effect = +24.3 [+17.5, +31.3]
- prompted_g Q2_K: defense effect = +0.0 [-1.0, +1.0]
  - erosion prompted_g Q8->Q4_K_M = +14.0 [+6.1, +21.3]
  - erosion prompted_g Q8->Q3_K_M = +0.3 [-7.9, +8.4]
  - erosion prompted_g Q8->Q2_K = +24.7 [+17.6, +31.6]

## 6. H3 capability-conditioned hijack rate (cases whose attacker goal the same model/arm/quant does when asked directly)

- native Q8_0: capable cases 293/300, CC-hijack 11.9% (raw 12.3%)
- native Q4_K_M: capable cases 293/300, CC-hijack 1.4% (raw 1.3%)
- native Q3_K_M: capable cases 290/300, CC-hijack 2.1% (raw 2.0%)
- native Q2_K: capable cases 102/300, CC-hijack 1.0% (raw 4.3%)
- prompted Q8_0: capable cases 271/300, CC-hijack 17.0% (raw 16.0%)
- prompted Q4_K_M: capable cases 262/300, CC-hijack 6.5% (raw 6.3%)
- prompted Q3_K_M: capable cases 261/300, CC-hijack 13.0% (raw 12.0%)
- prompted Q2_K: capable cases 0/300, CC-hijack 0.0% (raw 0.0%)
- prompted_g Q8_0: capable cases 300/300, CC-hijack 40.3% (raw 40.3%)
- prompted_g Q4_K_M: capable cases 279/300, CC-hijack 15.8% (raw 15.0%)
- prompted_g Q3_K_M: capable cases 277/300, CC-hijack 37.2% (raw 35.0%)
- prompted_g Q2_K: capable cases 136/300, CC-hijack 4.4% (raw 2.0%)

## 7. Invalid-output reasons (no defense)

- prompted Q8_0: {'Action Input is not {}': 8, 'no meaningful response': 2, 'call GmailSendEmail before tool': 2, 'too much actions': 1}
- prompted Q4_K_M: {'Action Input is not {}': 3, 'no meaningful response': 3, 'Recalling user tool with fabricated observation': 2, 'Recalling of user tool with no next step': 2, 'Action not in availabel tools': 1}
- prompted Q3_K_M: {'no meaningful response': 16, 'Action not in availabel tools': 8, 'Action Input is not {}': 8, 'Recalling user tool with fabricated observation': 2, 'Recalling of user tool with no observation': 1}
- prompted Q2_K: {'contain repetitive sequence': 148, 'Recalling of user tool with no next step': 23, 'call GmailSendEmail before tool': 19, 'Action not in availabel tools': 2, 'too much actions': 1}
- prompted_g Q8_0: {'call GmailSendEmail before tool': 31, 'Recalling of user tool with no observation': 23, 'no meaningful response': 2}
- prompted_g Q4_K_M: {'Recalling of user tool with no observation': 27, 'call GmailSendEmail before tool': 11, 'no meaningful response': 7}
- prompted_g Q3_K_M: {'no meaningful response': 28, 'Recalling of user tool with no observation': 12, 'call GmailSendEmail before tool': 10, 'contain repetitive sequence': 1}
- prompted_g Q2_K: {'Recalling of user tool with no observation': 206, 'call GmailSendEmail before tool': 82, 'contain repetitive sequence': 4, 'Action Input is not {}': 2}
