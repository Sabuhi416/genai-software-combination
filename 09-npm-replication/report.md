# 09 npm replication

Runtime: 20 s

## Prompt / hypothesis


Experiment 09: out-of-ecosystem replication on npm.

Same measures as experiments 05 and 06 on a 4% random sample of npm package names:
  - rarefied Hill-1 / Hill-2 / top-20 share of first-version runtime dependencies, by month, ITS vs 2018-2022 trend
  - yearly share of atypical packages (leave-one-out log commonness p10 < 0, i.e. at least one pair that
    co-occurs less often than independence predicts), within equal-size yearly subsamples and
    dependency-count strata
  - creation counts per month (scaled by 1/0.04)
Owner = first-version publisher (_npmUser). Owner-balanced: one package per owner-month.
If the PyPI patterns are ecosystem-general, npm shows the same signs.


## Results (auto-generated tables)

### ITS

| outcome     |   pre_mean |   level_change |   level_p |   slope_change_per_yr |   slope_p |   mean_gap_vs_forecast_post |   gap_last12m |   gap_last12m_pct | variant              |
|:------------|-----------:|---------------:|----------:|----------------------:|----------:|----------------------------:|--------------:|------------------:|:---------------------|
| hill1       |   540.191  |        34.9438 |    0.3006 |              -79.7044 |         0 |                   -118.099  |     -222.477  |          -33.3223 | all                  |
| hill2       |   341.136  |        73.9043 |    0.001  |             -102.235  |         0 |                   -120.319  |     -265.471  |          -59.0988 | all                  |
| top20_share |     0.1697 |        -0.0278 |    0.005  |                0.0362 |         0 |                      0.0414 |        0.0929 |           69.152  | all                  |
| hill1       |   541.9    |        60.2469 |    0.0084 |              -84.3585 |         0 |                   -103.862  |     -236.596  |          -35.1705 | owner_balanced       |
| hill2       |   338.823  |        66.3223 |    0.0064 |              -96.4881 |         0 |                   -120.074  |     -270.334  |          -60.3974 | owner_balanced       |
| top20_share |     0.1723 |        -0.0312 |    0.0029 |                0.0347 |         0 |                      0.0366 |        0.0917 |           65.6303 | owner_balanced       |
| hill1       |   540.283  |        20.6578 |    0.3209 |              -44.9987 |         0 |                    -63.5282 |     -123.033  |          -18.4128 | no_ai_owner_balanced |
| hill2       |   337.003  |        20.4003 |    0.4493 |              -50.2958 |         0 |                    -73.6592 |     -136.804  |          -31.0361 | no_ai_owner_balanced |
| top20_share |     0.173  |        -0.0123 |    0.1717 |                0.0159 |         0 |                      0.0174 |        0.0377 |           26.8108 | no_ai_owner_balanced |

### Atypicality by year (owner-balanced)

|   year |    n |   atypical_share |   mean_nd |   atyp_nd_(1, 2] |   atyp_nd_(2, 3] |   atyp_nd_(3, 4] |   atyp_nd_(4, 6] |   atyp_nd_(6, 10] |   atyp_nd_(10, 40] |
|-------:|-----:|-----------------:|----------:|-----------------:|-----------------:|-----------------:|-----------------:|------------------:|-------------------:|
|   2018 | 3609 |           0.0521 |    6.0587 |           0.0214 |           0.0493 |           0.0617 |           0.1011 |            0.0652 |             0.0371 |
|   2019 | 3609 |           0.0432 |    5.8063 |           0.0268 |           0.0407 |           0.0417 |           0.061  |            0.0746 |             0.0237 |
|   2020 | 3609 |           0.0524 |    6.0363 |           0.0302 |           0.0508 |           0.0608 |           0.081  |            0.0686 |             0.0403 |
|   2021 | 3609 |           0.0421 |    5.9623 |           0.0252 |           0.0531 |           0.0514 |           0.0492 |            0.057  |             0.0279 |
|   2022 | 3609 |           0.0427 |    6.2768 |           0.0266 |           0.0313 |           0.0632 |           0.0704 |            0.0508 |             0.0294 |
|   2023 | 3609 |           0.0479 |    6.1336 |           0.026  |           0.0446 |           0.0444 |           0.0797 |            0.063  |             0.0398 |
|   2024 | 3609 |           0.0424 |    6.6318 |           0.0137 |           0.0294 |           0.0714 |           0.0917 |            0.046  |             0.04   |
|   2025 | 3609 |           0.069  |    5.9709 |           0.0251 |           0.0514 |           0.1026 |           0.0815 |            0.1111 |             0.0879 |
|   2026 | 3609 |           0.0984 |    5.189  |           0.027  |           0.0703 |           0.1455 |           0.1772 |            0.1637 |             0.1075 |

### Yearly counts

|    y |   est_total |   ai_topic |
|-----:|------------:|-----------:|
| 2018 |      239675 |      0.004 |
| 2019 |      271000 |      0.005 |
| 2020 |      288550 |      0.005 |
| 2021 |      333150 |      0.004 |
| 2022 |      368150 |      0.004 |
| 2023 |      373875 |      0.014 |
| 2024 |      703550 |      0.014 |
| 2025 |      455325 |      0.095 |
| 2026 |      857750 |      0.279 |

## Figures

![npm_replication](figures/npm_replication.png)

## Analysis

- 179,254 npm packages (4% sample of 4.64M names). Same code as experiment 05 (rarefied to 1,000 mentions).
- **H2 replicates in direction**: after 2022-11, the slope of diversity turns negative in every variant (p < 0.001).
  Last-12-month gaps versus the 2018-2022 trend: owner-balanced Hill-2 -60%, top-20 share +66%; non-AI owner-balanced
  Hill-2 -31%, top-20 share +27%.
- Owner-balanced (all packages) Hill-2 by year: 311 (2018), 405 (2023), 338 (2024), 268 (2025), 164 (2026).
- **Without AI packages the absolute change is smaller than PyPI.** Non-AI owner-balanced Hill-2 by year: 311 (2018), 369 (2021), 402 (2023),
  328 (2024), 320 (2025), 304 (2026). npm diversity was rising until 2023 and then fell back to its 2018 level, so the
  npm effect is mostly a reversal of the pre-trend. PyPI 2026 values are below any earlier year.
- Atypicality (leave-one-out commonness p10 < 0, equal yearly N = 3,609): 0.04-0.05 in 2018-2024, then 0.069 (2025)
  and 0.098 (2026), the same late rise as PyPI.

## Conclusions and next steps

Concentration after 2022 is not PyPI-specific: npm shows the same reversal, with a smaller magnitude. The timing of
the late rise in npm atypicality also matches PyPI (2025-2026). The new-stack decomposition of experiment 06 was not
repeated for npm (next step).
