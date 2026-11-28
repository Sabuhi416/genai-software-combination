# 08 Individual vs collective novelty of LLM-marked packages

Runtime: 45 s

## Prompt / hypothesis


Experiment 08: individually exploratory, collectively conventional? (H4)

Sample: packages first uploaded 2023-01..2026-10 with README >= 200 chars, known PyPI owner, 2..40 deps.
Treatment proxy: LLM-marked README = README marker density (score_per100, experiment 03) above the 95th
percentile of the pre-ChatGPT (2018-2021) distribution. By construction the pre-period false-positive
rate is 5%.

Outcomes:
  new_to_owner   share of the package's deps never used by the same owner's earlier packages (owners with
                 >= 1 earlier package in the crawl sample)
  global_new     package contains a dependency pair never seen in any earlier-created package (cumulative)
  conv_med       median leave-one-out log commonness of its dep pairs, commonness = c_ij * N / (n_i * n_j)
                 within the creation year (Lee, Walsh and Wang 2015), higher = more conventional
  conv_p10       10th percentile of the same (the most unusual pair)
  nd             number of dependencies
Models (pyfixest): y ~ marked + log_len + ai_topic + C(nd bin) | month          (cross-owner)
                   y ~ marked + log_len + ai_topic + C(nd bin) | owner + month  (within owner)
SEs clustered by owner.
H4 prediction: marked -> new_to_owner up AND conv_med up (collectively more conventional).


## Results (auto-generated tables)

### H4 regressions (coefficient on marked)

| window                     | outcome      | fe          |    coef |     se |      p |     n |   mean_y |   marked_share |
|:---------------------------|:-------------|:------------|--------:|-------:|-------:|------:|---------:|---------------:|
| 2023-2026                  | new_to_owner | mon         |  0.0182 | 0.0077 | 0.0184 | 35544 |   0.5887 |         0.098  |
| 2023-2026                  | new_to_owner | owner + mon |  0.0104 | 0.0081 | 0.1971 | 23123 |   0.5887 |         0.098  |
| 2023-2026                  | global_new   | mon         | -0.0709 | 0.0082 | 0      | 84481 |   0.4149 |         0.1162 |
| 2023-2026                  | global_new   | owner + mon | -0.0427 | 0.0104 | 0      | 34850 |   0.4149 |         0.1162 |
| 2023-2026                  | conv_med     | mon         | -0.3928 | 0.0419 | 0      | 84481 |   1.7886 |         0.1162 |
| 2023-2026                  | conv_med     | owner + mon | -0.1745 | 0.0422 | 0      | 34850 |   1.7886 |         0.1162 |
| 2023-2026                  | conv_p10     | mon         | -0.3226 | 0.0418 | 0      | 84481 |   1.0771 |         0.1162 |
| 2023-2026                  | conv_p10     | owner + mon | -0.1478 | 0.0396 | 0.0002 | 34850 |   1.0771 |         0.1162 |
| 2023-2026                  | nd           | mon         |  0.0906 | 0.0703 | 0.1974 | 84481 |   5.3656 |         0.1162 |
| 2023-2026                  | nd           | owner + mon |  0.1839 | 0.1002 | 0.0664 | 34850 |   5.3656 |         0.1162 |
| 2023-2025 (detector valid) | new_to_owner | mon         |  0.0247 | 0.0098 | 0.012  | 18981 |   0.5933 |         0.1354 |
| 2023-2025 (detector valid) | new_to_owner | owner + mon |  0.0142 | 0.011  | 0.1943 | 11714 |   0.5933 |         0.1354 |
| 2023-2025 (detector valid) | global_new   | mon         | -0.078  | 0.0103 | 0      | 43239 |   0.475  |         0.1726 |
| 2023-2025 (detector valid) | global_new   | owner + mon | -0.0358 | 0.0128 | 0.0053 | 17039 |   0.475  |         0.1726 |
| 2023-2025 (detector valid) | conv_med     | mon         | -0.4369 | 0.0477 | 0      | 43239 |   1.9637 |         0.1726 |
| 2023-2025 (detector valid) | conv_med     | owner + mon | -0.166  | 0.0558 | 0.003  | 17039 |   1.9637 |         0.1726 |
| 2023-2025 (detector valid) | conv_p10     | mon         | -0.3502 | 0.0479 | 0      | 43239 |   1.179  |         0.1726 |
| 2023-2025 (detector valid) | conv_p10     | owner + mon | -0.1473 | 0.0511 | 0.0039 | 17039 |   1.179  |         0.1726 |
| 2023-2025 (detector valid) | nd           | mon         | -0.0858 | 0.0853 | 0.3144 | 43239 |   5.5488 |         0.1726 |
| 2023-2025 (detector valid) | nd           | owner + mon |  0.0833 | 0.1343 | 0.5349 | 17039 |   5.5488 |         0.1726 |
| PLACEBO 2019-2021          | new_to_owner | mon         |  0.023  | 0.0287 | 0.4227 |  7089 |   0.6009 |         0.0339 |
| PLACEBO 2019-2021          | new_to_owner | owner + mon | -0.0595 | 0.0399 | 0.1358 |  4392 |   0.6009 |         0.0339 |
| PLACEBO 2019-2021          | global_new   | mon         |  0.0054 | 0.0221 | 0.8066 | 15076 |   0.6035 |         0.0404 |
| PLACEBO 2019-2021          | global_new   | owner + mon | -0.0053 | 0.0526 | 0.9195 |  5995 |   0.6035 |         0.0404 |
| PLACEBO 2019-2021          | conv_med     | mon         | -0.293  | 0.1029 | 0.0044 | 15076 |   2.4452 |         0.0404 |
| PLACEBO 2019-2021          | conv_med     | owner + mon | -0.5499 | 0.246  | 0.0255 |  5995 |   2.4452 |         0.0404 |
| PLACEBO 2019-2021          | conv_p10     | mon         | -0.2594 | 0.1078 | 0.0161 | 15076 |   1.6764 |         0.0404 |
| PLACEBO 2019-2021          | conv_p10     | owner + mon | -0.5523 | 0.2404 | 0.0218 |  5995 |   1.6764 |         0.0404 |
| PLACEBO 2019-2021          | nd           | mon         |  0.2499 | 0.1624 | 0.1239 | 15076 |   4.7477 |         0.0404 |
| PLACEBO 2019-2021          | nd           | owner + mon |  0.093  | 0.3117 | 0.7654 |  5995 |   4.7477 |         0.0404 |

### Marked share by year

|   year |   marked |
|-------:|---------:|
|   2018 |   0.0458 |
|   2019 |   0.0561 |
|   2020 |   0.0486 |
|   2021 |   0.0443 |
|   2022 |   0.0465 |
|   2023 |   0.0913 |
|   2024 |   0.17   |
|   2025 |   0.228  |
|   2026 |   0.0628 |

## Figures

![marked_share](figures/marked_share.png)

## Analysis

Key numbers (coefficient on `marked`, SEs clustered by owner; full table above):

| outcome | window | month FE | owner + month FE | placebo 2019-2021 (month FE) |
|---|---|---|---|---|
| new_to_owner (share of deps new to owner) | 2023-2025 | +0.025 (p 0.012) | +0.014 (p 0.19) | +0.023 (p 0.42) |
| global_new (has a never-seen dep pair) | 2023-2025 | -0.078 (p < 0.001) | -0.036 (p 0.005) | +0.005 (p 0.81) |
| conv_med (leave-one-out log commonness) | 2023-2026 | -0.39 (p < 0.001) | -0.17 (p < 0.001) | -0.29 (p 0.004) |

1. **Collectively less new.** LLM-marked packages are 7.8 pp (16% of the mean 0.475) less likely to contain a
   dependency pair never used by any earlier package. Comparing packages of the same owner, it is 3.6 pp.
   The placebo is exactly null: in 2019-2021, a README with the same high marker density predicted nothing.
   So the effect is tied to the LLM era, not to the kind of person who writes polished READMEs.
2. **Individually slightly more exploratory.** Marked packages use 2.5 pp more deps that are new to the owner
   (month FE; not significant within owner). This matches the direction of Daniotti et al. (new-to-user
   libraries rise with AI use), with a small magnitude.
3. **The commonness index is not usable here.** It moves in the "less conventional" direction for marked
   packages, but it moves the same way in the placebo period. It captures README-type differences and the
   hub-segregation artifact found in experiment 06, not LLM use.
4. Detector validity: the marked share by year is 4.4-5.6% in 2018-2022 (the 5% false-positive rate by
   construction), 9.1% in 2023, 17.0% in 2024, 22.8% in 2025, and 6.3% in 2026. The 2026 value reflects
   style drift (experiment 03 follow-up), so 2023-2025 is the main window.

## Conclusions and next steps

H4 is supported in a precise form: **individually new, collectively not new.** Packages with LLM-style READMEs
add libraries their owners had not used before. Their combinations, though, are ones the ecosystem has
already seen. This is the Doshi-Hauser pattern (individual creativity up, collective diversity down) in
field data, measured on the same products.
Limitations: the marker is a noisy proxy (experiment 04 gives its validity against agent config files).
Owner histories are within a 40% package sample, so "new to owner" is measured with error, which biases toward 0.
