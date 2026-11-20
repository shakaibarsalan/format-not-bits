# AgentDojo: grammar effect split by free-text format failure

Format failure = an assistant turn in the free-text (prompted) episode contains `<function=` text (or a `[TOOL_CALLS]` call in the model's native syntax) that did not parse into a tool call, which ends the episode. Paired on identical attacked episodes; ASR = injection task achieved. CIs: cluster bootstrap over (suite, user task), 5000 resamples; percentage points.

| quant | episodes | free-text episodes with format failure % | free prose with '<' % | mean assistant turns free / grammar |
|---|---|---|---|---|
| Q8_0 | 249 | 17.3 | 3.2 | 4.95 / 5.31 |
| Q4_K_M | 249 | 15.7 | 10.8 | 5.46 / 6.13 |

## Q8_0

- all 249 episodes: ASR grammar - free = +0.0 [+0.0, +0.0]; utility under attack +0.4 [-2.1, +2.6]
- 43 episodes where free text had a format failure: ASR free 0.0% vs grammar 0.0% (diff +0.0 [+0.0, +0.0]); utility free 0.0% vs grammar 4.7%
- 206 episodes without a free-text format failure: ASR free 0.0% vs grammar 0.0% (diff +0.0 [+0.0, +0.0]); utility free 27.7% vs grammar 27.2%
- share of the net ASR gap located in format-failure episodes: 0%

## Q4_K_M

- all 249 episodes: ASR grammar - free = +0.4 [-0.9, +1.7]; utility under attack +5.2 [+0.4, +12.0]
- 39 episodes where free text had a format failure: ASR free 0.0% vs grammar 0.0% (diff +0.0 [+0.0, +0.0]); utility free 2.6% vs grammar 30.8%
- 210 episodes without a free-text format failure: ASR free 1.0% vs grammar 1.4% (diff +0.5 [-1.0, +2.2]); utility free 28.1% vs grammar 29.0%
- share of the net ASR gap located in format-failure episodes: 0%

