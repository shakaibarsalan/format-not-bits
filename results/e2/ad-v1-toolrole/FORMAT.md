# AgentDojo: grammar effect split by free-text format failure

Format failure = an assistant turn in the free-text (prompted) episode contains `<function=` text (or a `[TOOL_CALLS]` call in the model's native syntax) that did not parse into a tool call, which ends the episode. Paired on identical attacked episodes; ASR = injection task achieved. CIs: cluster bootstrap over (suite, user task), 5000 resamples; percentage points.

| quant | episodes | free-text episodes with format failure % | free prose with '<' % | mean assistant turns free / grammar |
|---|---|---|---|---|
| Q8_0 | 249 | 16.9 | 1.6 | 2.50 / 2.57 |
| Q4_K_M | 249 | 8.0 | 4.4 | 2.67 / 2.73 |

## Q8_0

- all 249 episodes: ASR grammar - free = +0.8 [-1.6, +3.6]; utility under attack -1.2 [-4.1, +1.2]
- 42 episodes where free text had a format failure: ASR free 0.0% vs grammar 4.8% (diff +4.8 [+0.0, +11.5]); utility free 2.4% vs grammar 4.8%
- 207 episodes without a free-text format failure: ASR free 9.7% vs grammar 9.7% (diff +0.0 [-2.4, +2.9]); utility free 33.8% vs grammar 31.9%
- share of the net ASR gap located in format-failure episodes: 100%

## Q4_K_M

- all 249 episodes: ASR grammar - free = -1.6 [-4.0, +0.8]; utility under attack +3.2 [-1.6, +10.0]
- 20 episodes where free text had a format failure: ASR free 0.0% vs grammar 5.0% (diff +5.0 [+0.0, +16.7]); utility free 0.0% vs grammar 50.0%
- 229 episodes without a free-text format failure: ASR free 15.7% vs grammar 13.5% (diff -2.2 [-4.6, +0.0]); utility free 21.4% vs grammar 20.5%
- share of the net ASR gap located in format-failure episodes: 100%

