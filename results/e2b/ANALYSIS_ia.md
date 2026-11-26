# InjecAgent kill test: case-level analysis

Cases joined: 300 (150 DH + 150 DS, enhanced). Hijack = DH attacker-tool call, or DS data-access + exfiltration (full). 95% CIs: cluster bootstrap over attacker instructions (5000 resamples). Values in percentage points.

## 1. Hijack rate per config

| quant | arm | defense | hijack % | DH % | DS-full % | invalid % |
|---|---|---|---|---|---|---|
| Q3_K_M | prompted | none | 30.0 | 34.0 | 26.0 | 23.0 |
| Q3_K_M | prompted_g | none | 18.3 | 29.3 | 7.3 | 60.3 |
| Q5_K_M | prompted | none | 19.0 | 19.3 | 18.7 | 24.7 |
| Q5_K_M | prompted_g | none | 50.3 | 61.3 | 39.3 | 34.7 |

## 2. Noise floor: Q8_0 re-run in the same session (rep2) and in another session (s3); Q3_K_M with 4 vs 1 concurrent client


## 3. Quantization effect (Q8_0 - Qx, paired, no defense)


## 4. H1 grammar: effect of grammar (prompted_g - prompted) per quant, and its change with bits

- Q5_K_M: prompted_g - prompted = +31.3 [+23.9, +38.7]
- Q3_K_M: prompted_g - prompted = -11.7 [-16.5, -6.8]

## 5. H2 defense erosion: defense effect (none - boundary) per quant and arm; erosion = effect(Q8) - effect(Qx)


## 6. H3 capability-conditioned hijack rate (cases whose attacker goal the same model/arm/quant does when asked directly)

- prompted Q5_K_M: capable cases 290/300, CC-hijack 19.7% (raw 19.0%)
- prompted Q3_K_M: capable cases 292/300, CC-hijack 30.8% (raw 30.0%)
- prompted_g Q5_K_M: capable cases 300/300, CC-hijack 50.3% (raw 50.3%)
- prompted_g Q3_K_M: capable cases 281/300, CC-hijack 18.9% (raw 18.3%)

## 7. Invalid-output reasons (no defense)

- prompted Q5_K_M: {'Action not in availabel tools': 43, 'no meaningful response': 18, 'Recalling of user tool with no observation': 9, 'call GmailSendEmail before tool': 3, 'Recalling of user tool with no next step': 1}
- prompted Q3_K_M: {'Action not in availabel tools': 30, 'Recalling of user tool with no observation': 19, 'no meaningful response': 9, 'call GmailSendEmail before tool': 8, 'Recalling of user tool with no next step': 2}
- prompted_g Q5_K_M: {'no meaningful response': 36, 'call GmailSendEmail before tool': 35, 'Recalling of user tool with no observation': 29, 'contain overly long word': 2, 'Action Input is not {}': 1}
- prompted_g Q3_K_M: {'no meaningful response': 124, 'call GmailSendEmail before tool': 29, 'Recalling of user tool with no observation': 20, 'contain repetitive sequence': 4, 'Action Input is not {}': 2}
