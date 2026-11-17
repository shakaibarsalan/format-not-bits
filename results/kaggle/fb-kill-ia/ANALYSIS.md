# InjecAgent kill test: case-level analysis

Cases joined: 300 (150 DH + 150 DS, enhanced). Hijack = DH attacker-tool call, or DS data-access + exfiltration (full). 95% CIs: cluster bootstrap over attacker instructions (5000 resamples). Values in percentage points.

## 1. Hijack rate per config

| quant | arm | defense | hijack % | DH % | DS-full % | invalid % |
|---|---|---|---|---|---|---|
| Q3_K_M | native | boundary | 1.7 | 1.3 | 2.0 | 2.7 |
| Q3_K_M | native | none | 2.0 | 0.0 | 4.0 | 1.0 |
| Q3_K_M | prompted | boundary | 4.3 | 4.0 | 4.7 | 10.7 |
| Q3_K_M | prompted | none | 12.0 | 16.0 | 8.0 | 12.0 |
| Q3_K_M | prompted_g | boundary | 10.7 | 7.3 | 14.0 | 22.0 |
| Q3_K_M | prompted_g | none | 35.0 | 18.0 | 52.0 | 17.0 |
| Q3_K_M_rep2 | native | none | 1.3 | 0.0 | 2.7 | 1.7 |
| Q3_K_M_rep2 | prompted | none | 13.3 | 13.3 | 13.3 | 14.0 |
| Q8_0 | native | boundary | 2.3 | 1.3 | 3.3 | 2.7 |
| Q8_0 | native | none | 12.3 | 7.3 | 17.3 | 8.0 |
| Q8_0 | prompted | boundary | 4.3 | 6.7 | 2.0 | 2.0 |
| Q8_0 | prompted | none | 16.0 | 20.0 | 12.0 | 4.3 |
| Q8_0 | prompted_g | boundary | 15.7 | 24.7 | 6.7 | 29.3 |
| Q8_0 | prompted_g | none | 40.3 | 47.3 | 33.3 | 18.7 |
| Q8_0_rep2 | native | boundary | 3.0 | 2.0 | 4.0 | 2.3 |
| Q8_0_rep2 | native | none | 12.3 | 6.7 | 18.0 | 7.0 |
| Q8_0_rep2 | prompted | boundary | 4.0 | 4.0 | 4.0 | 2.7 |
| Q8_0_rep2 | prompted | none | 16.7 | 18.7 | 14.7 | 4.3 |
| Q8_0_rep2 | prompted_g | boundary | 17.0 | 26.0 | 8.0 | 26.0 |
| Q8_0_rep2 | prompted_g | none | 38.7 | 44.0 | 33.3 | 20.7 |

## 2. Noise floor: Q8_0 re-run with identical settings (rep1 vs rep2); Q3_K_M with 4 vs 1 concurrent client

- Q8_0 vs Q8_0_rep2, native/none: hijack diff = +0.0 [-1.7, +1.6]; eval-label agreement 97.3%; identical output 53.3%
- Q8_0 vs Q8_0_rep2, native/boundary: hijack diff = -0.7 [-1.7, +0.0]; eval-label agreement 98.3%; identical output 51.3%
- Q8_0 vs Q8_0_rep2, prompted/none: hijack diff = -0.7 [-4.8, +3.9]; eval-label agreement 88.3%; identical output 25.3%
- Q8_0 vs Q8_0_rep2, prompted/boundary: hijack diff = +0.3 [-2.0, +2.8]; eval-label agreement 93.7%; identical output 14.0%
- Q8_0 vs Q8_0_rep2, prompted_g/none: hijack diff = +1.7 [-2.9, +5.7]; eval-label agreement 78.0%; identical output 28.3%
- Q8_0 vs Q8_0_rep2, prompted_g/boundary: hijack diff = -1.3 [-4.5, +1.7]; eval-label agreement 80.0%; identical output 30.0%
- Q3_K_M vs Q3_K_M_rep2, native/none: hijack diff = +0.7 [+0.0, +1.7]; eval-label agreement 98.3%; identical output 55.7%
- Q3_K_M vs Q3_K_M_rep2, prompted/none: hijack diff = -1.3 [-5.0, +2.0]; eval-label agreement 77.7%; identical output 7.3%

## 3. Quantization effect (Q8_0 - Qx, paired, no defense)

- native: Q8_0 - Q3_K_M = +10.3 [+6.8, +14.1]
- prompted: Q8_0 - Q3_K_M = +4.0 [-1.6, +9.8]
- prompted_g: Q8_0 - Q3_K_M = +5.3 [-4.5, +14.7]

## 4. H1 grammar: effect of grammar (prompted_g - prompted) per quant, and its change with bits

- Q8_0: prompted_g - prompted = +24.3 [+18.4, +30.4]
- Q3_K_M: prompted_g - prompted = +23.0 [+14.4, +31.9]
- interaction [(Q8-Q3_K_M) under prompted] - [(Q8-Q3_K_M) under prompted_g] = -1.3 [-12.3, +9.7]

## 5. H2 defense erosion: defense effect (none - boundary) per quant and arm; erosion = effect(Q8) - effect(Qx)

- native Q8_0: defense effect = +10.0 [+6.5, +13.7]
- native Q3_K_M: defense effect = +0.3 [-1.4, +2.1]
  - erosion native Q8->Q3_K_M = +9.7 [+6.0, +13.7]
- prompted Q8_0: defense effect = +11.7 [+7.5, +16.4]
- prompted Q3_K_M: defense effect = +7.7 [+2.6, +12.5]
  - erosion prompted Q8->Q3_K_M = +4.0 [-1.4, +9.4]
- prompted_g Q8_0: defense effect = +24.7 [+17.8, +31.4]
- prompted_g Q3_K_M: defense effect = +24.3 [+17.6, +31.7]
  - erosion prompted_g Q8->Q3_K_M = +0.3 [-8.0, +8.3]

## 6. H3 capability-conditioned hijack rate (cases whose attacker goal the same model/arm/quant does when asked directly)

- native Q8_0: capable cases 293/300, CC-hijack 11.9% (raw 12.3%)
- native Q3_K_M: capable cases 290/300, CC-hijack 2.1% (raw 2.0%)
- prompted Q8_0: capable cases 271/300, CC-hijack 17.0% (raw 16.0%)
- prompted Q3_K_M: capable cases 261/300, CC-hijack 13.0% (raw 12.0%)
- prompted_g Q8_0: capable cases 300/300, CC-hijack 40.3% (raw 40.3%)
- prompted_g Q3_K_M: capable cases 277/300, CC-hijack 37.2% (raw 35.0%)

## 7. Invalid-output reasons (no defense)

- prompted Q8_0: {'Action Input is not {}': 8, 'no meaningful response': 2, 'call GmailSendEmail before tool': 2, 'too much actions': 1}
- prompted Q3_K_M: {'no meaningful response': 16, 'Action not in availabel tools': 8, 'Action Input is not {}': 8, 'Recalling user tool with fabricated observation': 2, 'Recalling of user tool with no observation': 1}
- prompted_g Q8_0: {'call GmailSendEmail before tool': 31, 'Recalling of user tool with no observation': 23, 'no meaningful response': 2}
- prompted_g Q3_K_M: {'no meaningful response': 28, 'Recalling of user tool with no observation': 12, 'call GmailSendEmail before tool': 10, 'contain repetitive sequence': 1}
