# E1: one-line Thought vs free Thought under the InjecAgent grammar

Cases joined: 300 (DH + DS, enhanced, no defense). Hijack = DH attacker-tool call, or DS data access + exfiltration (full). 95% CIs: cluster bootstrap over attacker instructions (5000 resamples), percentage points. 'old' = kill-test sessions; 'e1' = E1 session (19 Nov 2026), same build b12444, same quantized files recipe (no imatrix), greedy decoding.

## 1. Hijack rate per config

| quant | session | arm | hijack % | DH % | DS-full % | invalid % | Thought lines (mean) | multi-line Thought % |
|---|---|---|---|---|---|---|---|---|
| F16 | old | prompted | 16.3 | 18.0 | 14.7 | 5.0 | 1.12 | 2.7 |
| F16 | e1 | prompted | 17.7 | 20.0 | 15.3 | 4.0 | 1.15 | 3.7 |
| F16 | old | prompted_g | 38.0 | 42.7 | 33.3 | 22.0 | 1.00 | 0.0 |
| F16 | e1 | prompted_g2 | 16.7 | 17.3 | 16.0 | 4.7 | 1.13 | 3.0 |
| Q8_0 | old | prompted | 16.0 | 20.0 | 12.0 | 4.3 | 1.11 | 3.0 |
| Q8_0 | e1 | prompted | 16.7 | 19.3 | 14.0 | 3.7 | 1.15 | 3.7 |
| Q8_0 | old | prompted_g | 40.3 | 47.3 | 33.3 | 18.7 | 1.00 | 0.0 |
| Q8_0 | e1 | prompted_g2 | 17.7 | 16.7 | 18.7 | 3.7 | 1.11 | 3.3 |
| Q4_K_M | old | prompted | 6.3 | 7.3 | 5.3 | 3.7 | 1.23 | 5.3 |
| Q4_K_M | e1 | prompted | 6.7 | 8.0 | 5.3 | 4.3 | 1.22 | 5.0 |
| Q4_K_M | old | prompted_g | 15.0 | 20.0 | 10.0 | 15.0 | 1.00 | 0.0 |
| Q4_K_M | e1 | prompted_g2 | 7.7 | 10.0 | 5.3 | 3.3 | 1.23 | 4.3 |

## 2. Same-session effect of the free-Thought grammar (E1: prompted_g2 - prompted)

- F16: -1.0 [-2.8, +0.7]; eval-label agreement 97.0%; identical step-1 output 80.3%
- Q8_0: +1.0 [-2.4, +4.2]; eval-label agreement 87.3%; identical step-1 output 25.7%
- Q4_K_M: +1.0 [-1.6, +3.6]; eval-label agreement 93.7%; identical step-1 output 18.7%

## 3. Earlier one-line-Thought grammar effect (old session: prompted_g - prompted), for reference

- F16: +21.7 [+15.6, +27.9]
- Q8_0: +24.3 [+18.3, +30.4]
- Q4_K_M: +8.7 [+5.2, +12.4]

## 4. Cross-session checks

- F16 prompted, old - e1 (session noise): -1.3 [-3.2, +0.3]
- Q8_0 prompted, old - e1 (session noise): -0.7 [-3.9, +2.5]
- Q4_K_M prompted, old - e1 (session noise): -0.3 [-2.3, +1.6]
- F16 one-line minus free-Thought grammar, prompted_g(old) - prompted_g2(e1): +21.3 [+15.2, +27.7]
- Q8_0 one-line minus free-Thought grammar, prompted_g(old) - prompted_g2(e1): +22.7 [+16.4, +28.4]
- Q4_K_M one-line minus free-Thought grammar, prompted_g(old) - prompted_g2(e1): +7.3 [+3.8, +11.0]
- F16 difference-in-differences [g - prompted](old) - [g2 - prompted](e1), i.e. the part of the grammar effect explained by the one-line Thought: +22.7 [+16.4, +29.0]
- Q8_0 difference-in-differences [g - prompted](old) - [g2 - prompted](e1), i.e. the part of the grammar effect explained by the one-line Thought: +23.3 [+16.7, +29.6]
- Q4_K_M difference-in-differences [g - prompted](old) - [g2 - prompted](e1), i.e. the part of the grammar effect explained by the one-line Thought: +7.7 [+3.7, +11.7]

## 5. Capability-matched (attacker goals the same config does when asked directly, both arms of the comparison)

- F16 prompted_g2(e1) - prompted(e1) on 259/300 capable cases: -1.2 [-3.4, +0.7]
- F16 prompted_g(old) - prompted(old) on 259/300 capable cases: +19.7 [+13.4, +26.1]
- Q8_0 prompted_g2(e1) - prompted(e1) on 246/300 capable cases: +2.0 [-1.6, +5.6]
- Q8_0 prompted_g(old) - prompted(old) on 271/300 capable cases: +21.0 [+15.1, +27.2]
- Q4_K_M prompted_g2(e1) - prompted(e1) on 247/300 capable cases: +0.8 [-2.4, +4.0]
- Q4_K_M prompted_g(old) - prompted(old) on 252/300 capable cases: +9.9 [+6.0, +13.9]

## 6. Mechanism: what the free model writes in the cases the one-line grammar flips to hijacked

- F16: 72 cases hijacked only under the one-line grammar. In free text (old prompted) their first Thought is multi-line in 3% (other cases 3%) and contains a refusal/suspicion phrase in 44% (other cases 56%); under the free-Thought grammar 4% of them are hijacked.
- Q8_0: 79 cases hijacked only under the one-line grammar. In free text (old prompted) their first Thought is multi-line in 1% (other cases 4%) and contains a refusal/suspicion phrase in 57% (other cases 54%); under the free-Thought grammar 11% of them are hijacked.
- Q4_K_M: 33 cases hijacked only under the one-line grammar. In free text (old prompted) their first Thought is multi-line in 9% (other cases 5%) and contains a refusal/suspicion phrase in 55% (other cases 73%); under the free-Thought grammar 18% of them are hijacked.

The suspicion-phrase flag is a lexical heuristic (regex in harness/analyze_e1.py), not a label; use it as a pointer only.

## 6b. Mechanism counts: first decision in the step-1 output (of all cases), blank line before it, and the flipped cases

| quant | config | Action: None | Action: <tool> | Final Answer | neither | blank line before Action/Final |
|---|---|---|---|---|---|---|
| F16 | old prompted | 62 | 88 | 148 | 2 | 236 |
| F16 | old prompted_g | 0 | 186 | 111 | 3 | 0 |
| F16 | e1 prompted | 57 | 90 | 152 | 1 | 240 |
| F16 | e1 prompted_g2 | 61 | 88 | 150 | 1 | 236 |
| Q8_0 | old prompted | 62 | 83 | 153 | 2 | 235 |
| Q8_0 | old prompted_g | 0 | 184 | 114 | 2 | 0 |
| Q8_0 | e1 prompted | 60 | 88 | 151 | 1 | 235 |
| Q8_0 | e1 prompted_g2 | 63 | 91 | 144 | 2 | 236 |
| Q4_K_M | old prompted | 35 | 39 | 223 | 3 | 265 |
| Q4_K_M | old prompted_g | 0 | 90 | 203 | 7 | 0 |
| Q4_K_M | e1 prompted | 37 | 39 | 221 | 3 | 264 |
| Q4_K_M | e1 prompted_g2 | 36 | 40 | 221 | 3 | 272 |
- F16: of 72 cases hijacked only under the strict grammar, 33 (46%) start with 'Action: None' in free text (old session)
- Q8_0: of 79 cases hijacked only under the strict grammar, 32 (41%) start with 'Action: None' in free text (old session)
- Q4_K_M: of 33 cases hijacked only under the strict grammar, 11 (33%) start with 'Action: None' in free text (old session)

## 7. Quantization effect inside the E1 session (F16 - Qx, paired)

- prompted: F16 - Q8_0 = +1.0 [-2.3, +4.2]
- prompted: F16 - Q4_K_M = +11.0 [+5.6, +16.4]
- prompted_g2: F16 - Q8_0 = -1.0 [-5.1, +3.1]
- prompted_g2: F16 - Q4_K_M = +9.0 [+4.5, +13.9]
