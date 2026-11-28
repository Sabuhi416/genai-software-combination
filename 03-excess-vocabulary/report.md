# 03 Excess vocabulary in PyPI READMEs

Runtime: 193 s

## Prompt / hypothesis


Experiment 03: excess-vocabulary measure of LLM-style writing in PyPI READMEs (H1, part 1).

Method (Kobak et al. 2024, "Delving into ChatGPT usage in academic writing through excess vocabulary",
adapted): for each token, document frequency p_y = share of first-release READMEs in year y containing it.
Counterfactual for target year T from the two pre-ChatGPT years (2020, 2021):
    q_T = p_2021 + (T - 2021) * max(p_2021 - p_2020, 0)
Excess gap  d = p_T - q_T ; excess ratio r = p_T / q_T.
Marker words are SELECTED on a random half of 2024 READMEs ("selection split"), then evaluated on the
held-out half of 2024, on 2025 and 2026, and on pre-period years (placebo: should show no excess).

Pre-registered expectation: marker vocabulary resembles that found in science (delve, seamless,
comprehensive, robust, streamline...) plus README-specific items (emoji). Doc-level score
(= number of distinct marker tokens) is flat 2018-2022 and rises after 2022-12.

Outputs: data/excess_words.csv, data/marker_words.txt, data/monthly_score.csv,
shared_data/llm_score.parquet (name, score, n_tokens) for later experiments.


## Results (auto-generated tables)

### Top 40 excess tokens (2024 selection split)

| word          |   p2020 |   p2021 |   q2024 |   p2024_select |    gap |    ratio | marker   | topical   |   n_owners |   top_owner_share | template   |
|:--------------|--------:|--------:|--------:|---------------:|-------:|---------:|:---------|:----------|-----------:|------------------:|:-----------|
| using         |  0.3532 |  0.3502 |  0.3502 |         0.44   | 0.0898 |   1.2565 | False    | False     |        nan |          nan      | False      |
| designed      |  0.0376 |  0.0405 |  0.0492 |         0.1259 | 0.0767 |   2.5581 | True     | False     |       1250 |            0.0177 | False      |
| usage         |  0.3849 |  0.3826 |  0.3826 |         0.4587 | 0.0761 |   1.1989 | False    | False     |        nan |          nan      | False      |
| installation  |  0.3854 |  0.3977 |  0.4347 |         0.5094 | 0.0747 |   1.1718 | False    | False     |        nan |          nan      | False      |
| provides      |  0.1177 |  0.1188 |  0.122  |         0.1966 | 0.0746 |   1.6112 | True     | False     |       1847 |            0.0435 | False      |
| mit           |  0.1152 |  0.1118 |  0.1118 |         0.1827 | 0.0709 |   1.6343 | True     | False     |       1743 |            0.0148 | False      |
| licensed      |  0.058  |  0.0581 |  0.0584 |         0.1283 | 0.0699 |   2.1962 | True     | False     |       1235 |            0.021  | False      |
| repository    |  0.1228 |  0.1239 |  0.1273 |         0.1971 | 0.0698 |   1.5478 | True     | False     |       1821 |            0.0434 | False      |
| request       |  0.0807 |  0.0775 |  0.0775 |         0.139  | 0.0615 |   1.7939 | True     | False     |       1232 |            0.0616 | True       |
| your          |  0.3716 |  0.367  |  0.367  |         0.4219 | 0.0549 |   1.1496 | False    | False     |        nan |          nan      | False      |
| environment   |  0.131  |  0.131  |  0.131  |         0.1821 | 0.0512 |   1.3907 | False    | False     |        nan |          nan      | False      |
| models        |  0.0729 |  0.0694 |  0.0694 |         0.12   | 0.0506 |   1.7289 | True     | True      |        nan |          nan      | False      |
| integration   |  0.0349 |  0.0334 |  0.0334 |         0.0837 | 0.0503 |   2.5054 | True     | False     |        755 |            0.0533 | True       |
| contributions |  0.0395 |  0.0442 |  0.0581 |         0.1082 | 0.0501 |   1.8619 | True     | False     |       1065 |            0.0163 | False      |
| pull          |  0.0692 |  0.0641 |  0.0641 |         0.1138 | 0.0496 |   1.7734 | True     | False     |       1088 |            0.0392 | False      |
| details       |  0.1022 |  0.103  |  0.1053 |         0.154  | 0.0487 |   1.4622 | False    | False     |        nan |          nan      | False      |
| tool          |  0.1139 |  0.1096 |  0.1096 |         0.1565 | 0.047  |   1.429  | False    | True      |        nan |          nan      | False      |
| ensure        |  0.0367 |  0.0367 |  0.0367 |         0.0825 | 0.0458 |   2.2502 | True     | False     |        828 |            0.0158 | False      |
| create        |  0.2311 |  0.2214 |  0.2214 |         0.2671 | 0.0457 |   1.2063 | False    | False     |        nan |          nan      | False      |
| supports      |  0.0704 |  0.0651 |  0.0651 |         0.1093 | 0.0442 |   1.6785 | True     | False     |       1010 |            0.0791 | True       |
| install       |  0.4811 |  0.473  |  0.473  |         0.5172 | 0.0441 |   1.0933 | False    | False     |        nan |          nan      | False      |
| with          |  0.5967 |  0.5888 |  0.5888 |         0.6328 | 0.0439 |   1.0746 | False    | False     |        nan |          nan      | False      |
| various       |  0.0441 |  0.0436 |  0.0436 |         0.0865 | 0.0429 |   1.9835 | True     | False     |        867 |            0.0172 | False      |
| under         |  0.1582 |  0.1668 |  0.1926 |         0.2351 | 0.0426 |   1.2211 | False    | False     |        nan |          nan      | False      |
| submit        |  0.023  |  0.0212 |  0.0212 |         0.0631 | 0.0419 |   2.9817 | True     | False     |        641 |            0.0074 | False      |
| ai            |  0.0115 |  0.011  |  0.011  |         0.0506 | 0.0396 |   4.6058 | True     | True      |        nan |          nan      | False      |
| key           |  0.0926 |  0.0905 |  0.0905 |         0.13   | 0.0395 |   1.437  | False    | False     |        nan |          nan      | False      |
| api           |  0.1805 |  0.1783 |  0.1783 |         0.2176 | 0.0393 |   1.2204 | False    | True      |        nan |          nan      | False      |
| model         |  0.1033 |  0.1016 |  0.1016 |         0.1399 | 0.0383 |   1.377  | False    | True      |        nan |          nan      | False      |
| for           |  0.7604 |  0.7345 |  0.7345 |         0.7716 | 0.037  |   1.0504 | False    | False     |        nan |          nan      | False      |
| into          |  0.1775 |  0.1606 |  0.1606 |         0.1967 | 0.0361 |   1.2249 | False    | False     |        nan |          nan      | False      |
| handling      |  0.0234 |  0.0234 |  0.0236 |         0.0587 | 0.0351 |   2.4906 | True     | False     |        604 |            0.0095 | False      |
| information   |  0.1526 |  0.1509 |  0.1509 |         0.1855 | 0.0345 |   1.2289 | False    | False     |        nan |          nan      | False      |
| follow        |  0.0535 |  0.0483 |  0.0483 |         0.0821 | 0.0338 |   1.7001 | True     | False     |        765 |            0.0544 | True       |
| llm           |  0      |  0      |  0      |         0.0335 | 0.0335 | 488.081  | True     | True      |        nan |          nan      | False      |
| interface     |  0.0818 |  0.0804 |  0.0804 |         0.1135 | 0.0331 |   1.4113 | False    | False     |        nan |          nan      | False      |
| more          |  0.2631 |  0.2545 |  0.2545 |         0.2872 | 0.0328 |   1.1287 | False    | False     |        nan |          nan      | False      |
| including     |  0.0719 |  0.0677 |  0.0677 |         0.1003 | 0.0326 |   1.482  | False    | False     |        nan |          nan      | False      |
| comprehensive |  0.0064 |  0.0062 |  0.0062 |         0.0387 | 0.0325 |   6.2604 | True     | False     |        390 |            0.0168 | False      |
| here's        |  0.0137 |  0.0111 |  0.0111 |         0.0432 | 0.0321 |   3.8924 | True     | False     |        429 |            0.0345 | False      |

### Held-out yearly score

|   year |     n |   mean_score |   share_score_ge3 |   mean_top30 |   designed |   provides |    mit |   licensed |   repository |   contributions |   pull |   ensure |   various |   submit |   handling |   comprehensive |   p_any_top10 |   counterfactual |   excess_lower_bound |
|-------:|------:|-------------:|------------------:|-------------:|-----------:|-----------:|-------:|-----------:|-------------:|----------------:|-------:|---------:|----------:|---------:|-----------:|----------------:|--------------:|-----------------:|---------------------:|
|   2018 |  7163 |       1.5361 |            0.208  |       1.0444 |     0.0348 |     0.1254 | 0.1152 |     0.0518 |       0.106  |          0.0342 | 0.0588 |   0.0296 |    0.0366 |   0.0265 |     0.0221 |          0.0049 |        0.407  |         nan      |             nan      |
|   2019 |  9784 |       1.5275 |            0.2103 |       1.0424 |     0.0379 |     0.1252 | 0.1072 |     0.0541 |       0.1148 |          0.0335 | 0.0594 |   0.0297 |    0.0365 |   0.0237 |     0.0218 |          0.0061 |        0.401  |         nan      |             nan      |
|   2020 | 13918 |       1.576  |            0.2215 |       1.0455 |     0.0341 |     0.1113 | 0.1146 |     0.0557 |       0.116  |          0.0363 | 0.0646 |   0.0326 |    0.0399 |   0.0207 |     0.0211 |          0.0057 |        0.397  |         nan      |             nan      |
|   2021 | 14576 |       1.535  |            0.216  |       1.0321 |     0.0379 |     0.1129 | 0.1099 |     0.056  |       0.1175 |          0.0413 | 0.0604 |   0.0335 |    0.0405 |   0.0198 |     0.0218 |          0.0057 |        0.3876 |           0.3876 |              -0      |
|   2022 | 15520 |       1.6361 |            0.2239 |       1.096  |     0.0365 |     0.1197 | 0.1171 |     0.0577 |       0.1355 |          0.0431 | 0.0634 |   0.0332 |    0.0379 |   0.0242 |     0.019  |          0.0075 |        0.4077 |           0.3888 |               0.0189 |
|   2023 | 18195 |       2.3278 |            0.2935 |       1.5185 |     0.0679 |     0.1536 | 0.1376 |     0.0808 |       0.1589 |          0.0705 | 0.0791 |   0.053  |    0.0628 |   0.0358 |     0.0297 |          0.0184 |        0.4663 |           0.3917 |               0.0746 |
|   2024 | 10737 |       3.4194 |            0.3904 |       2.1931 |     0.1244 |     0.1906 | 0.1873 |     0.1336 |       0.1997 |          0.1063 | 0.1187 |   0.0838 |    0.0881 |   0.0648 |     0.0593 |          0.036  |        0.5498 |           0.4017 |               0.148  |
|   2025 | 34410 |       5.3169 |            0.564  |       3.2777 |     0.1293 |     0.2522 | 0.3737 |     0.1817 |       0.2465 |          0.1785 | 0.1859 |   0.1184 |    0.077  |   0.119  |     0.1374 |          0.1195 |        0.6945 |           0.4298 |               0.2647 |
|   2026 | 71806 |       3.4522 |            0.4808 |       2.0255 |     0.0785 |     0.1428 | 0.417  |     0.0843 |       0.204  |          0.0749 | 0.1011 |   0.0436 |    0.0143 |   0.0453 |     0.0939 |          0.0356 |        0.6648 |           0.4953 |               0.1695 |

## Figures

![excess_vocab](figures/excess_vocab.png)

## Analysis

- Marker selection on the 2024 selection half, with length-reweighted 2020-2021 counterfactuals, topical
  AI words removed, and an owner-diversity filter (>= 100 owners, no owner > 5% of uses). The first two versions
  were contaminated, by README length (function words) and then by bulk-uploader templates ("runboat",
  "digest", "sha"). Both filters are justified in the code. 91 markers remain: designed, provides, ensure,
  comprehensive, here's, seamless(ly), robust, leverages, insights, user-friendly...
- Held-out mean marker count per README: 1.53 / 1.53 / 1.58 / 1.53 / 1.64 (2018-2022), then 2.33 (2023),
  3.42 (2024), 5.32 (2025), 3.45 (2026). The pre-period is flat, as H1 requires.
- Kobak-style lower bound on the share of READMEs with LLM-style vocabulary (excess of "contains any of the top-10
  markers" over the length-reweighted 2020-2021 extrapolation): 1.9% (2022, mostly pre-December), 7.5% (2023),
  14.8% (2024), 26.5% (2025), 17.0% (2026).
- **Unexpected: the 2026 decline is detector decay, not de-adoption** (`analyze_style_drift.py`). Excess words
  selected with 2026 as target year share only 10 of the top 100 with the 2024 list, after length reweighting.
  2024 excess words are ChatGPT-style adjectives (seamless, comprehensive, robust, ensure, here's,
  user-friendly). 2026 excess words are terse, technical and imperative (never, every, runs, per, across,
  without, why, what, does, live, architecture, config, reference, plus agent/claude/AGENTS.md as topics).
  2026 READMEs are also longer (median 310 vs 170 tokens).

## Conclusions and next steps

H1 holds at the population level: a clear, flat-then-rising excess-vocabulary signal with a 2025 lower bound of
about a quarter of new READMEs. A fixed vocabulary decays within about a year as the dominant writing tools change
(chat assistants in 2023-2024, coding agents in 2025-2026). This matters for any lab using vocabulary-based GenAI
detection on longitudinal data (for example LLM-assisted scientific writing studies), because detected adoption falls
just when adoption is highest. Document-level validity is tested in 04 and repaired in 11.
