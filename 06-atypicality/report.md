# 06 Atypical dependency combinations (Uzzi z-scores)

Runtime: 44 s

## Prompt / hypothesis


Experiment 06: atypical recombination of dependencies (H3), Uzzi et al. (2013) z-scores.

For each calendar year Y, take the bipartite graph packages(created in Y) x dependencies(first release).
Null model: degree-preserving randomization by the Curveball algorithm (Strona et al. 2014, from ecology),
which keeps each package's number of dependencies and each dependency's usage count.
For every dependency pair (i, j) observed in year Y: z_ij = (obs_ij - mean_null_ij) / sd_null_ij over K nulls.
Package-level, as in Uzzi et al.: median z (conventionality) and 10th-percentile z (novelty);
"atypical" = 10th-percentile z < 0 ; "high conventionality" = median z above the pre-period median.

Pre-registered H3: share of atypical packages falls after 2022-11 relative to the 2018-2022 trend.
Packages need 2..40 dependencies. Each year is subsampled to the same N packages (z depends on N). Owner-balanced and non-AI variants as in experiment 05.
Output: shared_data/pair_z.parquet (package-level z stats for later experiments), data/yearly_atypicality.csv


## Results (auto-generated tables)

### Yearly

| variant              |   year |    n |   atypical_share |   highconv_share |   z_med_median |   mean_nd |   atypical_share_nd_adj |
|:---------------------|-------:|-----:|-----------------:|-----------------:|---------------:|----------:|------------------------:|
| all                  |   2018 | 3271 |           0.1602 |           0.487  |         3.9091 |    4.3534 |                  0.1727 |
| all                  |   2019 | 3271 |           0.1672 |           0.5035 |         4.1542 |    4.5717 |                  0.1766 |
| all                  |   2020 | 3271 |           0.1733 |           0.4934 |         4.0344 |    4.8453 |                  0.1762 |
| all                  |   2021 | 3271 |           0.1532 |           0.5161 |         4.3589 |    4.7166 |                  0.1588 |
| all                  |   2022 | 3271 |           0.1672 |           0.5008 |         4.1664 |    4.6824 |                  0.1704 |
| all                  |   2023 | 3271 |           0.2051 |           0.4726 |         3.6951 |    5.1954 |                  0.1975 |
| all                  |   2024 | 3271 |           0.2528 |           0.4253 |         3.1558 |    5.5136 |                  0.2397 |
| all                  |   2025 | 3271 |           0.3008 |           0.4005 |         3      |    5.613  |                  0.2736 |
| all                  |   2026 | 3271 |           0.2791 |           0.4301 |         3.2724 |    4.9138 |                  0.2755 |
| owner_balanced       |   2018 | 2739 |           0.1807 |           0.4538 |         3.5382 |    4.3286 |                  0.1916 |
| owner_balanced       |   2019 | 2887 |           0.1794 |           0.4835 |         3.9053 |    4.6876 |                  0.1851 |
| owner_balanced       |   2020 | 2960 |           0.1855 |           0.4716 |         3.7216 |    4.8605 |                  0.1862 |
| owner_balanced       |   2021 | 2927 |           0.1674 |           0.4968 |         4.0415 |    4.8514 |                  0.1696 |
| owner_balanced       |   2022 | 2962 |           0.1772 |           0.4774 |         3.7914 |    4.79   |                  0.177  |
| owner_balanced       |   2023 | 2965 |           0.2189 |           0.4459 |         3.4749 |    5.2877 |                  0.2088 |
| owner_balanced       |   2024 | 3064 |           0.2617 |           0.4086 |         3.0171 |    5.531  |                  0.2471 |
| owner_balanced       |   2025 | 2981 |           0.3046 |           0.3918 |         3      |    5.6575 |                  0.2753 |
| owner_balanced       |   2026 | 3088 |           0.2801 |           0.4281 |         3.266  |    4.9388 |                  0.2752 |
| no_ai_owner_balanced |   2018 | 2718 |           0.1814 |           0.4562 |         3.5906 |    4.3694 |                  0.1921 |
| no_ai_owner_balanced |   2019 | 2848 |           0.1777 |           0.4867 |         3.9389 |    4.6703 |                  0.1836 |
| no_ai_owner_balanced |   2020 | 2898 |           0.186  |           0.4707 |         3.7097 |    4.8309 |                  0.1876 |
| no_ai_owner_balanced |   2021 | 2860 |           0.1647 |           0.5003 |         4.1093 |    4.7843 |                  0.1681 |
| no_ai_owner_balanced |   2022 | 2876 |           0.1766 |           0.4771 |         3.7816 |    4.7576 |                  0.1773 |
| no_ai_owner_balanced |   2023 | 2696 |           0.2047 |           0.4614 |         3.6231 |    5.0538 |                  0.2002 |
| no_ai_owner_balanced |   2024 | 2653 |           0.2424 |           0.4259 |         3.2118 |    5.1021 |                  0.2369 |
| no_ai_owner_balanced |   2025 | 2257 |           0.2712 |           0.4377 |         3.3819 |    5.2583 |                  0.2538 |
| no_ai_owner_balanced |   2026 | 1953 |           0.2258 |           0.488  |         3.9849 |    4.5837 |                  0.2304 |

### Gaps vs 2018-2022 trend

| variant              | outcome               |   pre_slope |   gap_2023 |   gap_2026 |   pre_resid_sd |
|:---------------------|:----------------------|------------:|-----------:|-----------:|---------------:|
| all                  | atypical_share_nd_adj |     -0.0022 |     0.0333 |     0.118  |         0.0073 |
| all                  | highconv_share        |      0.004  |    -0.0395 |    -0.094  |         0.0104 |
| all                  | z_med_median          |      0.0719 |    -0.6453 |    -1.2837 |         0.1418 |
| no_ai_owner_balanced | atypical_share_nd_adj |     -0.0045 |     0.0319 |     0.0757 |         0.007  |
| no_ai_owner_balanced | highconv_share        |      0.0055 |    -0.0334 |    -0.0234 |         0.0163 |
| no_ai_owner_balanced | z_med_median          |      0.0552 |    -0.3686 |    -0.1725 |         0.2109 |
| owner_balanced       | atypical_share_nd_adj |     -0.0045 |     0.0403 |     0.12   |         0.0057 |
| owner_balanced       | highconv_share        |      0.006  |    -0.0489 |    -0.0847 |         0.0145 |
| owner_balanced       | z_med_median          |      0.0643 |    -0.5175 |    -0.9191 |         0.1852 |

## Figures

![atypicality](figures/atypicality.png)

## Analysis

**H3 is rejected in the opposite direction, and the decomposition shows why.**

- Equal-size yearly samples (3,271 packages with 2-40 deps per year; z depends on N), 20 Curveball nulls per year.
  Owner-balanced, dependency-count-adjusted atypical share: about 0.17-0.20 in 2018-2022 and 0.25-0.27 in
  2024-2026. Against the 2018-2022 linear trend the 2026 gap is +0.12 (pre-period residual SD 0.006).
  Median package z (conventionality) falls.
- First implementation was not reproducible across processes (set ordering in Curveball depends on Python's
  string hash seed). Fixed by sorting; two runs now give identical output. The pre-fix runs differed by about
  0.01 in the 2026 gap, which is small relative to the effect.
- Decomposition (`analyze_pairs.py`, `data/analyze_pairs_log.txt`). Define the "new stack" as the top gainers from
  experiment 05 (pydantic, httpx, rich, typer, fastapi, python-dotenv, uvicorn, pydantic-settings,
  typing-extensions, platformdirs, pyarrow):

  | year | share of pkgs with new-stack dep | atypical share, without | atypical share, with |
  |---|---|---|---|
  | 2019 | 0.03 | 0.166 | 0.220 |
  | 2021 | 0.11 | 0.140 | 0.260 |
  | 2022 | 0.16 | 0.147 | 0.271 |
  | 2023 | 0.22 | 0.159 | 0.370 |
  | 2024 | 0.28 | 0.193 | 0.410 |
  | 2025 | 0.41 | 0.198 | 0.449 |
  | 2026 | 0.49 | 0.151 | 0.411 |

  Most of the aggregate rise is the growth of new-stack packages, which are atypical much more often.
  Packages without the new stack show at most a small rise (2024-2025) and are back at the pre-period
  level in 2026. At the pair level, the share of negative-z pairs among "new-stack x other library" pairs rose from 0.04
  (2019) to 0.16 (2025-2026), and these pairs grew from 1% to 16% of all observed pairs.
- Interpretation. The degree-preserving null spreads each hub's usage across all packages. When a new stack
  diffuses fast, its users mostly combine it with each other and with few legacy libraries, so
  "new hub x other" pairs fall below the null. The index records **segregation between a fast-spreading stack and
  the rest of the ecosystem**, not creative recombination.

## Conclusions and next steps

1. Measured with the standard science-of-science index, PyPI looks more "novel" after ChatGPT. The decomposition
   shows that this mostly reflects the diffusion of one dominant stack, which experiment 05 shows as concentration.
2. Methodological point for dataset-combination studies (Yu and Romero 2024; the dataset-repurposing
   paper): a rapid shift in which items are hubs (for example LLM benchmarks becoming standard after 2023) can
   raise Uzzi atypicality without any change in creative behaviour. A within-hub-group or time-local null
   would be needed. This is testable on Papers with Code once its data are reachable.
3. Next: check with the leave-one-out commonness measure (exp 08, 09), creator composition (11).
