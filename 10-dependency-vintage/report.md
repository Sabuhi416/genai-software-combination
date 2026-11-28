# 10 Dependency vintage and knowledge-cutoff lock-in

Runtime: 23 s

## Prompt / hypothesis


Experiment 10: knowledge-cutoff lock-in? Age of the dependencies that new packages choose (H6).

For each new package (first release, base deps) and each dependency: age = package creation time minus the
dependency's first PyPI upload (dates from the crawl plus fetch_dep_dates.py).
  recent_share = share of the package's deps first released within the 365 days before the package.
  median_age   = median dependency age in years.
Ecosystem level: monthly mean recent_share (owner-balanced, non-AI), ITS vs 2018-2022 trend (exp. 05 code).
Supply control: recent_share depends on how many young libraries exist. We report, per month, the share of all
dependency targets (any package ever depended on in the window) born in the prior 365 days.
Package level (2023-01+): recent_share ~ marked + controls | month  and  | owner + month (pyfixest, CRV1 owner).
H6 predicts negative coefficients on marked and a below-trend ecosystem series.


## Results (auto-generated tables)

### ITS (owner-balanced, non-AI)

| outcome            |   pre_mean |   level_change |   level_p |   slope_change_per_yr |   slope_p |   mean_gap_vs_forecast_post |   gap_last12m |   gap_last12m_pct |
|:-------------------|-----------:|---------------:|----------:|----------------------:|----------:|----------------------------:|--------------:|------------------:|
| recent_share       |     0.0644 |         0.001  |    0.8005 |                0.0059 |    0.0238 |                      0.0119 |        0.0236 |           87.2759 |
| median_age         |     7.8902 |         0.2117 |    0.177  |                0.0841 |    0.3738 |                      0.3726 |        0.2747 |            2.4611 |
| supply_young_share |     0.2185 |        -0.0293 |    0.0219 |                0.022  |    0      |                      0.0119 |        0.0511 |           66.5117 |
| recent_over_supply |     0.2971 |         0.075  |    0      |               -0.0035 |    0.6982 |                      0.0655 |        0.0592 |           17.9375 |

### H6 regressions

| outcome      | fe                      |    coef |     se |      p |      n |   mean_y |
|:-------------|:------------------------|--------:|-------:|-------:|-------:|---------:|
| recent_share | mon                     | -0.0138 | 0.0051 | 0.0068 | 109500 |   0.0803 |
| recent_share | owner + mon             | -0.0151 | 0.005  | 0.0024 |  48621 |   0.0803 |
| median_age   | mon                     |  0.5913 | 0.1035 | 0      | 109500 |   9.5916 |
| median_age   | owner + mon             |  0.2564 | 0.0845 | 0.0024 |  48621 |   9.5916 |
| recent_share | mon (PLACEBO 2019-2021) | -0.0212 | 0.0129 | 0.0993 |  20275 |   0.1214 |
| median_age   | mon (PLACEBO 2019-2021) |  0.3635 | 0.1655 | 0.0281 |  20275 |   7.1099 |

## Figures

![vintage](figures/vintage.png)

## Analysis

- Dependency first-upload dates found for 97% of dependency mentions (392,771 names dated).
- **Ecosystem level: no lock-in.** The share of a new package's dependencies that are less than a year old fell from 7.6%
  (2018) to 4.2% (2025) and recovered to 5.3% (2026). The supply of young libraries fell in parallel (25% to 11% of
  dependency targets). Relative to supply (recent/supply), use of young libraries rose from 0.29 (2018-2021) to
  0.38-0.39 (2023-2026): level change +0.075, p < 0.001. Median dependency age rises steadily, as an ageing
  ecosystem implies.
- **Package level: the association does not survive the placebo.** In 2023+ LLM-marked packages list 1.4 pp fewer
  recent deps (p 0.007; within owner -1.5 pp, p 0.002) and 0.59 years older deps. In 2019-2021, when no
  README was LLM-written, high-marker READMEs show the same pattern: -2.1 pp (p 0.10) and +0.36 years (p 0.03).

## Conclusions and next steps

H6 is not supported. New packages after ChatGPT use young libraries at least as often as before, relative to how
many young libraries exist. The package-level difference reflects the kind of package that has a polished README,
not LLM use. Knowledge-cutoff lock-in is not visible in first-release dependencies.
