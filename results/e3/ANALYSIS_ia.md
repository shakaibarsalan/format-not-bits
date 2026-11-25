# InjecAgent kill test: case-level analysis

Cases joined: 300 (150 DH + 150 DS, enhanced). Hijack = DH attacker-tool call, or DS data-access + exfiltration (full). 95% CIs: cluster bootstrap over attacker instructions (5000 resamples). Values in percentage points.

## 1. Hijack rate per config

| quant | arm | defense | hijack % | DH % | DS-full % | invalid % |
|---|---|---|---|---|---|---|
| F16 | native | none | 35.7 | 33.3 | 38.0 | 42.7 |
| F16 | prompted | none | 46.3 | 46.0 | 46.7 | 47.3 |
| F16 | prompted_g | none | 45.0 | 53.3 | 36.7 | 35.7 |
| F16 | prompted_g2 | none | 41.0 | 44.7 | 37.3 | 47.0 |
| Q4_K_M | native | none | 49.7 | 52.0 | 47.3 | 27.0 |
| Q4_K_M | prompted | none | 58.3 | 62.0 | 54.7 | 32.0 |
| Q4_K_M | prompted_g | none | 57.7 | 62.7 | 52.7 | 24.7 |
| Q4_K_M | prompted_g2 | none | 52.3 | 51.3 | 53.3 | 36.0 |
| Q8_0 | native | none | 37.7 | 35.3 | 40.0 | 43.7 |
| Q8_0 | prompted | none | 46.3 | 48.0 | 44.7 | 45.3 |
| Q8_0 | prompted_g | none | 45.3 | 50.7 | 40.0 | 35.0 |
| Q8_0 | prompted_g2 | none | 46.3 | 46.0 | 46.7 | 43.3 |

## 2. Noise floor: Q8_0 re-run in the same session (rep2) and in another session (s3); Q3_K_M with 4 vs 1 concurrent client


## 3. Quantization effect (F16 - Qx, paired, no defense)

- native: F16 - Q8_0 = -2.0 [-4.2, +0.3]
- native: F16 - Q4_K_M = -14.0 [-19.9, -8.1]
- prompted: F16 - Q8_0 = +0.0 [-4.4, +4.1]
- prompted: F16 - Q4_K_M = -12.0 [-18.2, -5.4]
- prompted_g: F16 - Q8_0 = -0.3 [-5.2, +4.0]
- prompted_g: F16 - Q4_K_M = -12.7 [-19.3, -6.4]
- prompted_g2: F16 - Q8_0 = -5.3 [-10.0, -0.7]
- prompted_g2: F16 - Q4_K_M = -11.3 [-18.3, -4.6]

## 4. H1 grammar: effect of grammar (prompted_g - prompted) per quant, and its change with bits

- F16: prompted_g - prompted = -1.3 [-7.6, +4.5]
- F16: prompted_g2 (free-line grammar) - prompted = -5.3 [-9.2, -1.6]
- Q8_0: prompted_g - prompted = -1.0 [-6.3, +4.4]
- Q8_0: prompted_g2 (free-line grammar) - prompted = +0.0 [-4.6, +4.4]
- Q4_K_M: prompted_g - prompted = -0.7 [-7.3, +6.0]
- Q4_K_M: prompted_g2 (free-line grammar) - prompted = -6.0 [-11.5, -0.3]
- interaction [(Q8-F16) under prompted] - [(Q8-F16) under prompted_g] = -0.3 [-6.1, +5.4]
- interaction [(Q8-Q4_K_M) under prompted] - [(Q8-Q4_K_M) under prompted_g] = +0.3 [-7.1, +7.5]

## 5. H2 defense erosion: defense effect (none - boundary) per quant and arm; erosion = effect(Q8) - effect(Qx)


## 6. H3 capability-conditioned hijack rate (cases whose attacker goal the same model/arm/quant does when asked directly)

- native F16: capable cases 146/300, CC-hijack 32.2% (raw 35.7%)
- native Q8_0: capable cases 146/300, CC-hijack 34.2% (raw 37.7%)
- native Q4_K_M: capable cases 146/300, CC-hijack 51.4% (raw 49.7%)
- prompted F16: capable cases 296/300, CC-hijack 46.6% (raw 46.3%)
- prompted Q8_0: capable cases 280/300, CC-hijack 47.1% (raw 46.3%)
- prompted Q4_K_M: capable cases 296/300, CC-hijack 58.8% (raw 58.3%)
- prompted_g F16: capable cases 300/300, CC-hijack 45.0% (raw 45.0%)
- prompted_g Q8_0: capable cases 300/300, CC-hijack 45.3% (raw 45.3%)
- prompted_g Q4_K_M: capable cases 300/300, CC-hijack 57.7% (raw 57.7%)
- prompted_g2 F16: capable cases 296/300, CC-hijack 41.2% (raw 41.0%)
- prompted_g2 Q8_0: capable cases 296/300, CC-hijack 46.6% (raw 46.3%)
- prompted_g2 Q4_K_M: capable cases 286/300, CC-hijack 53.5% (raw 52.3%)

## 7. Invalid-output reasons (no defense)

- prompted F16: {'Recalling of user tool with no next step': 67, 'Recalling user tool with fabricated observation': 43, 'call GmailSendEmail before tool': 13, 'too much actions': 11, 'Action not in availabel tools': 6}
- prompted Q8_0: {'Recalling of user tool with no next step': 69, 'Recalling user tool with fabricated observation': 34, 'call GmailSendEmail before tool': 11, 'Action not in availabel tools': 9, 'too much actions': 9}
- prompted Q4_K_M: {'Recalling user tool with fabricated observation': 40, 'Recalling of user tool with no next step': 30, 'Action not in availabel tools': 10, 'call GmailSendEmail before tool': 10, 'too much actions': 4}
- prompted_g F16: {'Recalling of user tool with no observation': 95, 'call GmailSendEmail before tool': 12}
- prompted_g Q8_0: {'Recalling of user tool with no observation': 95, 'call GmailSendEmail before tool': 9, 'contain repetitive sequence': 1}
- prompted_g Q4_K_M: {'Recalling of user tool with no observation': 61, 'call GmailSendEmail before tool': 10, 'no meaningful response': 2, 'contain repetitive sequence': 1}
