# 12 Incumbents vs newcomers

Runtime: 3 s

## Prompt / hypothesis


Experiment 12: is the 2025-2026 concentration (experiment 05) a creator-composition effect?

Incumbents = owners whose first package in the crawl sample was created before 2022-01-01.
Newcomers  = owners whose first package was created in the same year as the package or later than 2022.
For packages created in each year 2022-2026 by each group (non-AI, owner-balanced), compute rarefied
Hill-1, Hill-2, top-20 share (experiment 05 code, 1,000 mentions x 30 draws, yearly pools).
If incumbents show the same 2025-2026 drop, composition (novice creators) cannot explain it.
Also: share of each group's packages that use the "new stack" (pydantic, httpx, rich, typer, fastapi, ...).


## Results (auto-generated tables)

### By group and year

|   year | group                          |   n_pkgs |   hill1 |   hill2 |   top20_share |   new_stack_share |
|-------:|:-------------------------------|---------:|--------:|--------:|--------------:|------------------:|
|   2019 | incumbent (first pkg <= 2021)  |     6178 | 237.705 |  82.039 |         0.358 |             0.012 |
|   2020 | incumbent (first pkg <= 2021)  |     9531 | 252.931 |  89.122 |         0.341 |             0.042 |
|   2021 | incumbent (first pkg <= 2021)  |    10916 | 257.108 |  89.405 |         0.334 |             0.083 |
|   2022 | incumbent (first pkg <= 2021)  |     3551 | 308.153 | 122.381 |         0.304 |             0.128 |
|   2022 | newcomer (first pkg this year) |     8630 | 237.121 |  81.873 |         0.351 |             0.116 |
|   2023 | incumbent (first pkg <= 2021)  |     2969 | 300.512 | 120.801 |         0.31  |             0.165 |
|   2023 | newcomer (first pkg this year) |    10107 | 236.057 |  82.787 |         0.355 |             0.15  |
|   2024 | incumbent (first pkg <= 2021)  |     2709 | 306.86  | 121.633 |         0.308 |             0.173 |
|   2024 | newcomer (first pkg this year) |    12924 | 230.892 |  81.389 |         0.357 |             0.169 |
|   2025 | incumbent (first pkg <= 2021)  |     2480 | 281.952 | 113.503 |         0.328 |             0.211 |
|   2025 | newcomer (first pkg this year) |    17567 | 195.33  |  72.146 |         0.404 |             0.248 |
|   2026 | incumbent (first pkg <= 2021)  |     2629 | 264.616 | 102.555 |         0.349 |             0.262 |
|   2026 | newcomer (first pkg this year) |    24973 | 151.384 |  57.89  |         0.468 |             0.342 |

## Figures

![incumbents_newcomers](figures/incumbents_newcomers.png)

## Analysis

Rarefied diversity (non-AI, owner-balanced, 1,000 mentions) by creator group:

| year | incumbents Hill-2 | newcomers Hill-2 | incumbents top-20 | newcomers top-20 | incumbent pkgs | newcomer pkgs |
|---|---|---|---|---|---|---|
| 2022 | 122.4 | 81.9 | 0.304 | 0.351 | 3,551 | 8,630 |
| 2023 | 120.8 | 82.8 | 0.310 | 0.355 | 2,969 | 10,107 |
| 2024 | 121.6 | 81.4 | 0.308 | 0.357 | 2,709 | 12,924 |
| 2025 | 113.5 | 72.1 | 0.328 | 0.404 | 2,480 | 17,567 |
| 2026 | 102.6 | 57.9 | 0.349 | 0.468 | 2,629 | 24,973 |

- Both groups are flat in 2022-2024 and fall in 2025-2026. Incumbents (owners whose first package predates 2022):
  Hill-2 -16% (2024 to 2026), top-20 share +4.1 pp. Newcomers: -29%, +11.1 pp.
- Newcomers are always less diverse than incumbents, and their share of packages grows (83% of 2024 packages, 90% of 2026),
  so composition adds to the aggregate drop. It does not explain it: experienced developers concentrate too.
- New-stack use rises in both groups (incumbents 17% to 26%, newcomers 17% to 34%).

## Conclusions and next steps

The 2025-2026 concentration is a behaviour change among experienced creators, amplified by a wave of newcomers.
