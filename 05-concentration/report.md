# 05 Ecosystem concentration of dependency choice

Runtime: 7 s

## Prompt / hypothesis


Experiment 05: ecosystem-level concentration of dependency choice among newly created packages (H2).

Unit: dependency mentions in the FIRST release of each new package (base deps, no extras).
Measures per month, all computed on a rarefied sample of a fixed number of mentions
(ecology's rarefaction, so that months with more packages do not mechanically look more diverse):
  - Hill numbers of order 0, 1, 2 (richness, exp Shannon entropy, inverse Simpson = 1/HHI)
  - share of mentions going to the month's top-20 dependencies
Owner-balanced variant: each owner contributes at most one package per month (prevents a single bulk
uploader from dominating), plus exclusion of AI/LLM-topic packages (composition shift).

Design: interrupted time series. Fit y = a + b*t + seasonal month-of-year terms on 2018-01..2022-11,
forecast forward, and estimate the post-2022-11 level and slope change with HAC (Newey-West, 6 lags) SEs:
  y = a + b t + c post + d post*(t - t0) + month-of-year FE.
H2 predicts: Hill-1 and Hill-2 below the pre-trend forecast (c < 0 and/or d < 0); top-20 share above it.


## Results (auto-generated tables)

### Interrupted time series

| outcome     |   pre_mean |   level_change |   level_p |   slope_change_per_yr |   slope_p |   mean_gap_vs_forecast_post |   gap_last12m |   gap_last12m_pct | variant              |
|:------------|-----------:|---------------:|----------:|----------------------:|----------:|----------------------------:|--------------:|------------------:|:---------------------|
| hill1       |   316.793  |        55.332  |    0.0177 |              -41.0671 |    0.0002 |                    -28.1105 |     -111.279  |          -34.9717 | all                  |
| hill2       |   101.186  |        28.0248 |    0.0013 |              -13.8467 |    0.0007 |                     -0.1708 |      -29.9843 |          -28.6816 | all                  |
| top20_share |     0.3308 |        -0.0475 |    0.0059 |                0.0414 |    0      |                      0.0346 |        0.117  |           37.9978 | all                  |
| hill0       |   687.009  |        43.524  |    0.0768 |              -44.6659 |    0.0001 |                    -47.4458 |     -137.614  |          -20.0724 | all                  |
| hill1       |   299.348  |        48.9388 |    0.0116 |              -46.6882 |    0      |                    -43.2236 |     -135.91   |          -41.3383 | owner_balanced       |
| hill2       |    91.6863 |        24.7163 |    0.0009 |              -13.6259 |    0.0001 |                     -2.2761 |      -31.9896 |          -31.2213 | owner_balanced       |
| top20_share |     0.3382 |        -0.0454 |    0.0075 |                0.0427 |    0      |                      0.0391 |        0.1258 |           40.3233 | owner_balanced       |
| hill0       |   672.226  |        42.8243 |    0.045  |              -57.5864 |    0      |                    -70.7087 |     -182.706  |          -25.899  | owner_balanced       |
| hill1       |   299.78   |        25.9807 |    0.0424 |              -42.7142 |    0      |                    -58.2885 |     -135.106  |          -40.8593 | no_ai_owner_balanced |
| hill2       |    91.6272 |        11.7323 |    0.0076 |              -13.0623 |    0      |                    -13.8901 |      -37.0016 |          -36.2999 | no_ai_owner_balanced |
| top20_share |     0.338  |        -0.0268 |    0.0264 |                0.0409 |    0      |                      0.0537 |        0.1303 |           41.8118 | no_ai_owner_balanced |
| hill0       |   673.361  |        26.0099 |    0.0789 |              -48.9573 |    0      |                    -71.1035 |     -160.607  |          -22.5756 | no_ai_owner_balanced |

### Top movers (no-AI, owner-balanced)

| dep               |   share_2019_21 |   share_2025_26 |   diff_pp |
|:------------------|----------------:|----------------:|----------:|
| pydantic          |          0.019  |          0.1345 |   11.5521 |
| httpx             |          0.008  |          0.096  |    8.7954 |
| rich              |          0.0087 |          0.086  |    7.7371 |
| typer             |          0.01   |          0.0611 |    5.1168 |
| numpy             |          0.2306 |          0.2645 |    3.3863 |
| pyyaml            |          0.0637 |          0.0956 |    3.1912 |
| fastapi           |          0.0054 |          0.0362 |    3.082  |
| python-dotenv     |          0.0102 |          0.0382 |    2.7995 |
| typing-extensions |          0.0112 |          0.0354 |    2.4233 |
| uvicorn           |          0.0044 |          0.028  |    2.3577 |
| pydantic-settings |          0      |          0.0191 |    1.9081 |
| cryptography      |          0.0125 |          0.0295 |    1.7002 |
| torch             |          0.0226 |          0.0391 |    1.6481 |
| pyarrow           |          0.0046 |          0.0202 |    1.5638 |
| platformdirs      |          0.0004 |          0.0133 |    1.2932 |
| requests          |          0.1958 |          0.1576 |   -3.8223 |
| six               |          0.0411 |          0.0048 |   -3.6364 |
| click             |          0.0867 |          0.0685 |   -1.8183 |
| certifi           |          0.0198 |          0.007  |   -1.2754 |
| flask             |          0.0252 |          0.0125 |   -1.2689 |
| tensorflow        |          0.0165 |          0.0047 |   -1.1773 |
| chardet           |          0.0134 |          0.0019 |   -1.1411 |
| urllib3           |          0.0272 |          0.0158 |   -1.1388 |
| sklearn           |          0.0115 |          0.0002 |   -1.1354 |
| setuptools        |          0.0229 |          0.0116 |   -1.1281 |

## Figures

![diversity_its](figures/diversity_its.png)

## Yearly means of the monthly rarefied measures (non-AI, owner-balanced)

| year | packages/month (sample) | Hill-1 | Hill-2 | top-20 share | Hill-0 |
|---|---|---|---|---|---|
| 2018 | 408 | 346.6 | 109.7 | 0.308 | 714 |
| 2019 | 516 | 282.2 | 85.9 | 0.352 | 654 |
| 2020 | 795 | 296.1 | 89.9 | 0.340 | 670 |
| 2021 | 911 | 304.0 | 91.8 | 0.334 | 679 |
| 2022 | 1016 | 311.7 | 97.2 | 0.329 | 686 |
| 2023 | 1193 | 305.3 | 97.8 | 0.334 | 676 |
| 2024 | 1488 | 294.5 | 93.4 | 0.342 | 667 |
| 2025 | 1940 | 249.0 | 81.6 | 0.384 | 612 |
| 2026 | 3233 | 192.1 | 63.8 | 0.446 | 546 |

## Analysis

H2 is supported, with a timing the pre-registration did not anticipate.

- The interrupted time series gives a significant negative slope change after 2022-11 in every variant
  (Hill-1: -43 per year, p < 0.001, non-AI owner-balanced) and a significant positive slope change in
  the top-20 share (+0.041 per year, p < 0.001). In the last 12 months, Hill-1 is 41% below the 2018-2022 trend
  forecast and the top-20 share is 42% above it.
- The level change at 2022-11 is small and positive. The absolute yearly values show why: diversity
  was flat from 2019 to 2024 and then dropped in 2025 and 2026, to values below any earlier year.
  The drop coincides with agentic coding tools (2025-2026), not with the ChatGPT release itself.
- Rarefaction holds the number of mentions fixed, so the rise in package volume does not mechanically lower
  diversity. Owner balancing (one package per owner-month) rules out bulk uploaders. Removing AI/LLM-topic
  packages and packages that depend on AI SDKs leaves the result unchanged, so it is not just the new AI-wrapper
  genre.
- The dependencies that gained share are one coherent "modern Python stack": pydantic (+11.6 pp of new
  packages), httpx (+8.8), rich (+7.7), typer (+5.1), fastapi, python-dotenv, uvicorn, pydantic-settings.
  The losers are requests, six, click, flask, tensorflow. Part of this is ordinary technology succession
  (six, py2 compatibility). The gainers are also the libraries that Claude models choose in the Twist et al.
  project tasks (fastapi + pydantic + uvicorn), while GPT models choose flask. That is suggestive only;
  experiment 07 tests the benchmark-to-field link formally.

## Data-driven break date (`break_date.py`, `data/break_dates.csv`)

A single trend break in level and slope, searched over all months with 15% trimming (Andrews sup-F scan), places the
break at **2024-08 (Hill-2 and top-20 share, non-AI) to 2025-03 (all owner-balanced series)**. sup-F = 48 to 215,
against an Andrews (1993) 5% critical value of about 12 for two restrictions. The data do not place the break at the
ChatGPT release (2022-11). They place it in the period when agentic coding tools spread (Cursor's growth in
mid-2024, Claude 3.5 Sonnet in 2024-06, Claude Code preview 2025-02, GA 2025-05). This dating is an
association; tool-level adoption data would be needed to attribute it.

## Threats to validity

1. Creator composition: 2025-2026 brought many first-time package authors. Novices may use standard stacks
   with or without AI. Experiment 11 tests incumbents (owners active before 2022) separately.
2. Survivorship: PyPI removes malware and spam; deleted packages are missing. The removal rate is higher for
   recent packages, so the recent sample is cleaner, not noisier.
3. Metadata coverage rises over time (share of first releases listing deps: 0.37 in 2018, 0.74 in 2026), because
   wheels with static metadata became the norm. Older packages with deps are a selected subset (wheel users).

## Conclusions and next steps

The ecosystem-level concentration of dependency choice rose sharply in 2025-2026, above anything in the
2018-2024 record. Next: atypicality of combinations (06), creator composition (11), npm replication (09).
