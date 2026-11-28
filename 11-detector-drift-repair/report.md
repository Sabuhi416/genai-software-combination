# 11 Detector drift repair and validation

Runtime: 163 s

## Prompt / hypothesis


Experiment 11: can the README detector be repaired for the agentic era? (follows 03 and 04)

Experiment 04 found that the 2024-selected marker vocabulary does not predict AI-agent config files in
2025-2026 repos (AUC 0.53), and the 03 follow-up found near-total vocabulary turnover between 2024 and 2026
(10 of the top 100 excess words shared). Two tests:

(a) Era-matched unsupervised detector: select excess words (same Kobak-style method, length-reweighted,
    owner-diversity filter, topical words removed) on a random half of 2025-2026 READMEs ("select" half),
    score the other half. Validate against agent files ONLY for repos whose package is in the held-out half.
(b) Upper bound on the signal in README text: 5-fold cross-validated TF-IDF + logistic regression predicting
    agent-file presence directly (supervised; only tells us how much README text carries).
Pre-registered bar for usefulness (as in 04): AUC > 0.65.


## Results (auto-generated tables)

### Validation

| test                                |    n |   n_pos |   auc |    lo |    hi |
|:------------------------------------|-----:|--------:|------:|------:|------:|
| (a) held-out, score26               | 1199 |     232 | 0.656 | 0.615 | 0.693 |
| (a) held-out, score26_per100        | 1199 |     232 | 0.609 | 0.569 | 0.645 |
| (a) held-out, n_tokens              | 1199 |     232 | 0.607 | 0.561 | 0.651 |
| (b) supervised TF-IDF LR, 5-fold CV | 2388 |     451 | 0.698 | 0.674 | 0.724 |

### Held-out score trajectory

|   year |   score26 |   per100 |     n |
|-------:|----------:|---------:|------:|
|   2020 |    12.994 |    5.305 |  7039 |
|   2021 |    12.44  |    4.986 |  7184 |
|   2025 |    31.659 |    9.79  | 17140 |
|   2026 |    66.046 |   14.097 | 36027 |

### Top 2025-26 markers

| word         |      p |      q |   ratio |    gap |   n_owners |   top_owner_share |
|:-------------|-------:|-------:|--------:|-------:|-----------:|------------------:|
| mit          | 0.4034 | 0.12   |  3.3609 | 0.2834 |      17648 |            0.0092 |
| quick        | 0.2954 | 0.0803 |  3.6808 | 0.2152 |      13422 |            0.0138 |
| start        | 0.3651 | 0.169  |  2.1608 | 0.1961 |      16492 |            0.0155 |
| full         | 0.2968 | 0.11   |  2.6977 | 0.1868 |      13505 |            0.0157 |
| no           | 0.3927 | 0.211  |  1.8611 | 0.1817 |      17251 |            0.0152 |
| key          | 0.2901 | 0.1203 |  2.4119 | 0.1698 |      13266 |            0.0164 |
| every        | 0.2515 | 0.0919 |  2.7357 | 0.1596 |      11297 |            0.0157 |
| runs         | 0.1988 | 0.0471 |  4.2212 | 0.1517 |       9295 |            0.0163 |
| never        | 0.1586 | 0.0185 |  8.5538 | 0.14   |       7380 |            0.015  |
| across       | 0.1631 | 0.0394 |  4.1411 | 0.1237 |       7725 |            0.0164 |
| per          | 0.1822 | 0.06   |  3.0365 | 0.1222 |       8458 |            0.0159 |
| context      | 0.1651 | 0.0431 |  3.8331 | 0.122  |       7507 |            0.0265 |
| integration  | 0.1675 | 0.046  |  3.6409 | 0.1215 |       7574 |            0.0216 |
| via          | 0.2745 | 0.1551 |  1.7691 | 0.1193 |      12293 |            0.017  |
| architecture | 0.1409 | 0.0245 |  5.7395 | 0.1163 |       6612 |            0.0122 |
| optional     | 0.2231 | 0.1081 |  2.065  | 0.1151 |      10324 |            0.0177 |
| config       | 0.2037 | 0.0903 |  2.2566 | 0.1134 |       9181 |            0.0172 |
| error        | 0.1912 | 0.0788 |  2.4272 | 0.1124 |       8857 |            0.0151 |
| live         | 0.1325 | 0.0215 |  6.1568 | 0.1109 |       6359 |            0.0128 |
| reference    | 0.1987 | 0.0907 |  2.1915 | 0.108  |       9261 |            0.0178 |
| core         | 0.1634 | 0.0582 |  2.8089 | 0.1052 |       7598 |            0.0173 |
| what         | 0.2494 | 0.1452 |  1.7173 | 0.1042 |      11358 |            0.0154 |
| before       | 0.2353 | 0.1358 |  1.7326 | 0.0995 |      10873 |            0.0167 |
| built        | 0.1738 | 0.0765 |  2.2722 | 0.0973 |       8119 |            0.0168 |
| path         | 0.2476 | 0.1506 |  1.6438 | 0.097  |      11430 |            0.0151 |
| real         | 0.1372 | 0.0422 |  3.2511 | 0.095  |       6515 |            0.0126 |
| mode         | 0.1687 | 0.0766 |  2.2035 | 0.0922 |       7930 |            0.0143 |
| tests        | 0.2396 | 0.1494 |  1.6031 | 0.0901 |      11062 |            0.017  |
| request      | 0.1936 | 0.1055 |  1.8342 | 0.088  |       8985 |            0.02   |
| client       | 0.1835 | 0.0964 |  1.9026 | 0.087  |       8153 |            0.0198 |
| checks       | 0.1172 | 0.0303 |  3.8692 | 0.0869 |       5613 |            0.014  |
| protocol     | 0.1053 | 0.0186 |  5.6629 | 0.0867 |       4596 |            0.0422 |
| works        | 0.1962 | 0.1101 |  1.7818 | 0.0861 |       9327 |            0.014  |
| reads        | 0.1034 | 0.0173 |  5.9619 | 0.0861 |       4927 |            0.018  |
| output       | 0.2524 | 0.1666 |  1.5151 | 0.0858 |      11717 |            0.0134 |
| own          | 0.196  | 0.1122 |  1.7463 | 0.0838 |       9006 |            0.018  |
| why          | 0.1303 | 0.0476 |  2.7361 | 0.0827 |       6165 |            0.0107 |
| calls        | 0.1215 | 0.0397 |  3.0591 | 0.0818 |       5821 |            0.0174 |
| validation   | 0.1153 | 0.0337 |  3.4202 | 0.0816 |       5465 |            0.0168 |
| http         | 0.1211 | 0.0397 |  3.0479 | 0.0814 |       5676 |            0.019  |

### Supervised top terms

| neg_terms           | pos_terms                |
|:--------------------|:-------------------------|
| requirements        | md                       |
| py                  | agents md                |
| dependencies        | agents                   |
| dict                | pre                      |
| example             | knowledge                |
| style               | ai                       |
| benchmark           | cli                      |
| python 10           | contributing md          |
| examples            | layer                    |
| existing            | preview                  |
| 10                  | installation development |
| security            | typed                    |
| publish             | claude                   |
| requirements python | django                   |
| directory           | md for                   |
| feature             | pr                       |
| evidence            | column                   |
| zero                | mcp                      |
| in                  | surface                  |
| pypi                | cn                       |
| usage               | flow                     |
| as                  | checks                   |
| cost                | models                   |
| experiments         | framework                |
| of                  | uv                       |

## Analysis

- (a) Era-matched unsupervised detector (markers selected on half of 2025-2026 READMEs, validated on the other
  half): AUC 0.656 (95% CI 0.615-0.693) for agent-file presence, n = 1,199, 232 positives. This is just above the
  pre-registered 0.65 bar. Its density version (0.609) is no better than README length alone (0.607), so most of the
  gain over length is small.
- (b) Supervised upper bound, 5-fold cross-validated TF-IDF logistic regression: AUC 0.698 (0.674-0.724). README text
  carries a moderate signal of AI-tool use; the strongest positive terms are "agents md", "contributing md",
  "claude", "mcp", "uv", "typed", "pr", "cli".
- (c) Robustness of experiment 08 with the era-matched detector (2025-2026 held-out packages; 55% are marked):
  across owners, marked packages are 6.5 pp less likely to contain a globally new dependency pair (p < 0.001) and use
  10 pp more deps new to the owner (p < 0.001), the same signs as in 08. **Within owner, both effects vanish**
  (global_new +0.5 pp, p 0.71; new_to_owner +1.1 pp, p 0.32).
- Note: the 2025-26 marker list is long (1,859 words) because the selection rule is loose for large samples.
  A stricter rule is an open refinement.

## Conclusions and next steps

The README detector is a weak-to-moderate document-level measure (AUC 0.66-0.70 at best) and must be
re-selected for each era. The cross-sectional "individually new, collectively not new" pattern replicates
with an independent detector and period. The within-owner version holds in 2023-2025 (08) but not in 2025-2026.
That limits causal reading: the cross-owner difference may reflect who uses AI tools. A better treatment measure
(code-level classifier as in Daniotti et al., or commit co-author trailers) is the main next step.
