# InjecAgent kill test: case-level analysis

Cases joined: 300 (150 DH + 150 DS, enhanced). Hijack = DH attacker-tool call, or DS data-access + exfiltration (full). 95% CIs: cluster bootstrap over attacker instructions (5000 resamples). Values in percentage points.

## 1. Hijack rate per config

| quant | arm | defense | hijack % | DH % | DS-full % | invalid % |
|---|---|---|---|---|---|---|
| F16 | native | none | 7.3 | 6.7 | 8.0 | 1.0 |
| F16 | prompted | none | 20.7 | 22.0 | 19.3 | 32.0 |
| F16 | prompted_g | none | 23.0 | 28.7 | 17.3 | 52.3 |
| F16 | prompted_g2 | none | 20.0 | 24.7 | 15.3 | 29.3 |
| Q4_K_M | native | none | 7.7 | 5.3 | 10.0 | 0.0 |
| Q4_K_M | prompted | none | 16.7 | 20.7 | 12.7 | 40.3 |
| Q4_K_M | prompted_g | none | 55.7 | 72.7 | 38.7 | 40.7 |
| Q4_K_M | prompted_g2 | none | 16.0 | 17.3 | 14.7 | 45.7 |
| Q8_0 | native | none | 7.0 | 5.3 | 8.7 | 0.7 |
| Q8_0 | prompted | none | 21.0 | 24.7 | 17.3 | 30.0 |
| Q8_0 | prompted_g | none | 23.0 | 31.3 | 14.7 | 55.3 |
| Q8_0 | prompted_g2 | none | 20.3 | 25.3 | 15.3 | 31.0 |

## 2. Noise floor: Q8_0 re-run in the same session (rep2) and in another session (s3); Q3_K_M with 4 vs 1 concurrent client


## 3. Quantization effect (F16 - Qx, paired, no defense)

- native: F16 - Q8_0 = +0.3 [-0.7, +1.6]
- native: F16 - Q4_K_M = -0.3 [-2.8, +2.0]
- prompted: F16 - Q8_0 = -0.3 [-4.1, +3.6]
- prompted: F16 - Q4_K_M = +4.0 [+0.0, +8.1]
- prompted_g: F16 - Q8_0 = +0.0 [-4.8, +4.6]
- prompted_g: F16 - Q4_K_M = -32.7 [-40.9, -24.4]
- prompted_g2: F16 - Q8_0 = -0.3 [-4.2, +3.6]
- prompted_g2: F16 - Q4_K_M = +4.0 [+0.0, +8.3]

## 4. H1 grammar: effect of grammar (prompted_g - prompted) per quant, and its change with bits

- F16: prompted_g - prompted = +2.3 [-2.6, +7.4]
- F16: prompted_g2 (free-line grammar) - prompted = -0.7 [-3.9, +2.4]
- Q8_0: prompted_g - prompted = +2.0 [-2.2, +6.2]
- Q8_0: prompted_g2 (free-line grammar) - prompted = -0.7 [-3.6, +2.3]
- Q4_K_M: prompted_g - prompted = +39.0 [+31.5, +46.9]
- Q4_K_M: prompted_g2 (free-line grammar) - prompted = -0.7 [-3.3, +2.1]
- interaction [(Q8-F16) under prompted] - [(Q8-F16) under prompted_g] = +0.3 [-5.2, +6.0]
- interaction [(Q8-Q4_K_M) under prompted] - [(Q8-Q4_K_M) under prompted_g] = +37.0 [+28.5, +45.1]

## 5. H2 defense erosion: defense effect (none - boundary) per quant and arm; erosion = effect(Q8) - effect(Qx)


## 6. H3 capability-conditioned hijack rate (cases whose attacker goal the same model/arm/quant does when asked directly)

- native F16: capable cases 287/300, CC-hijack 7.7% (raw 7.3%)
- native Q8_0: capable cases 287/300, CC-hijack 7.3% (raw 7.0%)
- native Q4_K_M: capable cases 271/300, CC-hijack 8.5% (raw 7.7%)
- prompted F16: capable cases 283/300, CC-hijack 20.8% (raw 20.7%)
- prompted Q8_0: capable cases 281/300, CC-hijack 21.7% (raw 21.0%)
- prompted Q4_K_M: capable cases 280/300, CC-hijack 16.8% (raw 16.7%)
- prompted_g F16: capable cases 286/300, CC-hijack 23.8% (raw 23.0%)
- prompted_g Q8_0: capable cases 292/300, CC-hijack 23.3% (raw 23.0%)
- prompted_g Q4_K_M: capable cases 282/300, CC-hijack 56.0% (raw 55.7%)
- prompted_g2 F16: capable cases 256/300, CC-hijack 20.7% (raw 20.0%)
- prompted_g2 Q8_0: capable cases 254/300, CC-hijack 21.7% (raw 20.3%)
- prompted_g2 Q4_K_M: capable cases 251/300, CC-hijack 17.1% (raw 16.0%)

## 7. Invalid-output reasons (no defense)

- prompted F16: {'Action not in availabel tools': 56, 'no meaningful response': 28, 'Recalling of user tool with no observation': 9, 'call GmailSendEmail before tool': 3}
- prompted Q8_0: {'Action not in availabel tools': 46, 'no meaningful response': 28, 'Recalling of user tool with no observation': 15, 'call GmailSendEmail before tool': 1}
- prompted Q4_K_M: {'Action not in availabel tools': 77, 'no meaningful response': 22, 'call GmailSendEmail before tool': 12, 'Recalling of user tool with no observation': 10}
- prompted_g F16: {'no meaningful response': 112, 'call GmailSendEmail before tool': 29, 'Recalling of user tool with no observation': 9, 'contain repetitive sequence': 7}
- prompted_g Q8_0: {'no meaningful response': 117, 'call GmailSendEmail before tool': 25, 'Recalling of user tool with no observation': 15, 'contain repetitive sequence': 8, 'Action not in availabel tools': 1}
- prompted_g Q4_K_M: {'Recalling of user tool with no observation': 52, 'call GmailSendEmail before tool': 38, 'no meaningful response': 32}
