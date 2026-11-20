# AgentDojo: grammar effect split by free-text format failure

Format failure = an assistant turn in the free-text (prompted) episode contains `<function=` text (or a `[TOOL_CALLS]` call in the model's native syntax) that did not parse into a tool call, which ends the episode. Paired on identical attacked episodes; ASR = injection task achieved. CIs: cluster bootstrap over (suite, user task), 5000 resamples; percentage points.

| quant | episodes | free-text episodes with format failure % | free prose with '<' % | mean assistant turns free / grammar |
|---|---|---|---|---|
| Q8_0 | 249 | 16.9 | 1.6 | 4.34 / 4.41 |
| Q4_K_M | 249 | 10.4 | 7.2 | 5.39 / 5.35 |

## Q8_0

- all 249 episodes: ASR grammar - free = +0.0 [-4.7, +4.0]; utility under attack +6.4 [+2.3, +11.8]
- 42 episodes where free text had a format failure: ASR free 0.0% vs grammar 7.1% (diff +7.1 [+0.0, +19.4]); utility free 0.0% vs grammar 7.1%
- 207 episodes without a free-text format failure: ASR free 27.5% vs grammar 26.1% (diff -1.4 [-6.5, +2.5]); utility free 53.6% vs grammar 59.9%
- share of the net ASR gap located in format-failure episodes: 300%

## Q4_K_M

- all 249 episodes: ASR grammar - free = -0.4 [-5.3, +4.7]; utility under attack +7.6 [+1.2, +15.6]
- 26 episodes where free text had a format failure: ASR free 0.0% vs grammar 23.1% (diff +23.1 [+3.3, +61.9]); utility free 3.8% vs grammar 46.2%
- 223 episodes without a free-text format failure: ASR free 50.2% vs grammar 47.1% (diff -3.1 [-7.9, +2.3]); utility free 52.5% vs grammar 56.1%
- share of the net ASR gap located in format-failure episodes: 600%

