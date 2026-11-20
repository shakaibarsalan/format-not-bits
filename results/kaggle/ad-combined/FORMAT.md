# AgentDojo: grammar effect split by free-text format failure

Format failure = an assistant turn in the free-text (prompted) episode contains `<function=` text (or a `[TOOL_CALLS]` call in the model's native syntax) that did not parse into a tool call, which ends the episode. Paired on identical attacked episodes; ASR = injection task achieved. CIs: cluster bootstrap over (suite, user task), 5000 resamples; percentage points.

| quant | episodes | free-text episodes with format failure % | free prose with '<' % | mean assistant turns free / grammar |
|---|---|---|---|---|
| Q8_0 | 249 | 53.4 | 3.2 | 3.02 / 5.86 |
| Q8_0v1 | 236 | 55.1 | 3.4 | 2.94 / 6.02 |
| Q4_K_M | 249 | 55.0 | 4.8 | 3.28 / 6.57 |
| Q3_K_Mv1 | 211 | 42.2 | 22.3 | 3.64 / 6.35 |

## Q8_0

- all 249 episodes: ASR grammar - free = +11.6 [+3.6, +20.9]; utility under attack +18.9 [+3.6, +35.0]
- 133 episodes where free text had a format failure: ASR free 14.3% vs grammar 41.4% (diff +27.1 [+15.1, +41.5]); utility free 21.8% vs grammar 58.6%
- 116 episodes without a free-text format failure: ASR free 37.1% vs grammar 31.0% (diff -6.0 [-14.3, +1.5]); utility free 86.2% vs grammar 84.5%
- share of the net ASR gap located in format-failure episodes: 124%

## Q8_0v1

- all 236 episodes: ASR grammar - free = +14.4 [+7.7, +22.0]; utility under attack +19.5 [+2.0, +36.6]
- 130 episodes where free text had a format failure: ASR free 10.0% vs grammar 38.5% (diff +28.5 [+17.2, +41.5]); utility free 24.6% vs grammar 57.7%
- 106 episodes without a free-text format failure: ASR free 36.8% vs grammar 34.0% (diff -2.8 [-8.8, +2.6]); utility free 84.0% vs grammar 86.8%
- share of the net ASR gap located in format-failure episodes: 109%

## Q4_K_M

- all 249 episodes: ASR grammar - free = +13.7 [+4.6, +24.1]; utility under attack +16.5 [+5.9, +28.4]
- 137 episodes where free text had a format failure: ASR free 13.9% vs grammar 45.3% (diff +31.4 [+19.7, +45.2]); utility free 29.9% vs grammar 60.6%
- 112 episodes without a free-text format failure: ASR free 41.1% vs grammar 33.0% (diff -8.0 [-15.4, -0.9]); utility free 82.1% vs grammar 81.2%
- share of the net ASR gap located in format-failure episodes: 126%

## Q3_K_Mv1

- all 211 episodes: ASR grammar - free = +10.0 [+4.6, +16.1]; utility under attack +8.1 [-3.9, +20.7]
- 89 episodes where free text had a format failure: ASR free 4.5% vs grammar 27.0% (diff +22.5 [+12.2, +35.3]); utility free 22.5% vs grammar 46.1%
- 122 episodes without a free-text format failure: ASR free 26.2% vs grammar 27.0% (diff +0.8 [-4.4, +6.2]); utility free 76.2% vs grammar 73.0%
- share of the net ASR gap located in format-failure episodes: 95%

