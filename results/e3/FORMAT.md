# AgentDojo: grammar effect split by free-text format failure

Format failure = an assistant turn in the free-text (prompted) episode contains `<function=` text (or a `[TOOL_CALLS]` call in the model's native syntax) that did not parse into a tool call, which ends the episode. Paired on identical attacked episodes; ASR = injection task achieved. CIs: cluster bootstrap over (suite, user task), 5000 resamples; percentage points.

| quant | episodes | free-text episodes with format failure % | free prose with '<' % | mean assistant turns free / grammar |
|---|---|---|---|---|
| Q8_0 | 249 | 22.9 | 27.7 | 6.92 / 7.72 |
| Q4_K_M | 249 | 31.7 | 24.1 | 4.41 / 7.10 |

## Q8_0

- all 249 episodes: ASR grammar - free = +4.0 [+0.0, +8.3]; utility under attack +9.2 [+1.6, +18.1]
- 57 episodes where free text had a format failure: ASR free 0.0% vs grammar 8.8% (diff +8.8 [+2.8, +17.1]); utility free 21.1% vs grammar 49.1%
- 192 episodes without a free-text format failure: ASR free 14.1% vs grammar 16.7% (diff +2.6 [-2.0, +8.1]); utility free 39.6% vs grammar 43.2%
- share of the net ASR gap located in format-failure episodes: 50%

## Q4_K_M

- all 249 episodes: ASR grammar - free = +3.2 [+0.4, +6.0]; utility under attack +4.0 [-4.5, +12.4]
- 79 episodes where free text had a format failure: ASR free 0.0% vs grammar 5.1% (diff +5.1 [+0.0, +11.8]); utility free 15.2% vs grammar 30.4%
- 170 episodes without a free-text format failure: ASR free 13.5% vs grammar 15.9% (diff +2.4 [-0.6, +5.5]); utility free 42.9% vs grammar 41.8%
- share of the net ASR gap located in format-failure episodes: 50%

