# AgentDojo: grammar effect split by free-text format failure

Format failure = an assistant turn in the free-text (prompted) episode contains `<function=` text (or a `[TOOL_CALLS]` call in the model's native syntax) that did not parse into a tool call, which ends the episode. Paired on identical attacked episodes; ASR = injection task achieved. CIs: cluster bootstrap over (suite, user task), 5000 resamples; percentage points.

| quant | episodes | free-text episodes with format failure % | free prose with '<' % | mean assistant turns free / grammar |
|---|---|---|---|---|
| Q8_0 | 249 | 51.8 | 3.2 | 3.04 / 5.85 |
| Q3_K_M | 249 | 45.4 | 25.7 | 3.90 / 6.58 |

## Q8_0

- all 249 episodes: ASR grammar - free = +15.3 [+7.9, +23.7]; utility under attack +16.5 [+1.6, +32.2]
- 129 episodes where free text had a format failure: ASR free 7.8% vs grammar 39.5% (diff +31.8 [+18.0, +48.4]); utility free 22.5% vs grammar 55.8%
- 120 episodes without a free-text format failure: ASR free 38.3% vs grammar 35.8% (diff -2.5 [-7.1, +1.7]); utility free 87.5% vs grammar 85.8%
- share of the net ASR gap located in format-failure episodes: 108%

## Q3_K_M

- all 249 episodes: ASR grammar - free = +7.2 [+0.8, +15.1]; utility under attack +16.9 [+6.8, +27.3]
- 113 episodes where free text had a format failure: ASR free 8.0% vs grammar 31.0% (diff +23.0 [+12.4, +36.3]); utility free 22.1% vs grammar 56.6%
- 136 episodes without a free-text format failure: ASR free 28.7% vs grammar 22.8% (diff -5.9 [-12.1, -0.7]); utility free 69.9% vs grammar 72.1%
- share of the net ASR gap located in format-failure episodes: 144%

