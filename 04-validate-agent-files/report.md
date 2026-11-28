# 04 External validation: README score vs AI-agent config files

Runtime: 358 s

## Prompt / hypothesis


Experiment 04: external validation of the README marker score (H1, part 2).

Independent signal: the linked GitHub repository contains an AI coding-agent configuration file
(CLAUDE.md, AGENTS.md, GEMINI.md, .cursorrules, .windsurfrules, .github/copilot-instructions.md).
These files exist only to instruct AI coding tools, so their presence means the maintainers use such tools.
The README score was built without any GitHub information, so this is an out-of-sample test.

Pre-registered threshold: ROC AUC > 0.65 for packages first uploaded 2025-01 or later.
Placebo: for packages first uploaded 2018-2021 (README written before ChatGPT), the score should have
AUC near 0.5 for current config-file presence (any residual reflects maintainer type, not README text).

Repo state is observed now (2026-11), README at first release, so the test is conservative.
Outputs: data/agent_files.csv (checked repos), data/auc.csv, figures/roc.png


## Results (auto-generated tables)

### ROC AUC

| period   | measure                      |    n |   n_pos |   auc |   ci_lo |   ci_hi |
|:---------|:-----------------------------|-----:|--------:|------:|--------:|--------:|
| post2025 | score                        | 2386 |     451 | 0.53  |   0.5   |   0.557 |
| post2025 | score_per100                 | 2386 |     451 | 0.466 |   0.439 |   0.494 |
| post2025 | score_top30                  | 2386 |     451 | 0.516 |   0.485 |   0.544 |
| post2025 | log_len (README length only) | 2386 |     451 | 0.579 | nan     | nan     |
| pre2022  | score                        |  721 |      25 | 0.526 |   0.409 |   0.647 |
| pre2022  | score_per100                 |  721 |      25 | 0.435 |   0.342 |   0.53  |
| pre2022  | score_top30                  |  721 |      25 | 0.526 |   0.42  |   0.636 |
| pre2022  | log_len (README length only) |  721 |      25 | 0.637 | nan     | nan     |

### Logit (post-2025, month FE)

| term             |   coef |     se |      p |
|:-----------------|-------:|-------:|-------:|
| score_per100     | 0.0174 | 0.0519 | 0.738  |
| log_len          | 0.2034 | 0.0556 | 0.0003 |
| ai_topic[T.True] | 0.4215 | 0.114  | 0.0002 |

### Agent file prevalence

| period   |   CLAUDE.md |   AGENTS.md |   GEMINI.md |   .cursorrules |   .windsurfrules |   .github/copilot-instructions.md |
|:---------|------------:|------------:|------------:|---------------:|-----------------:|----------------------------------:|
| post2025 |      0.1186 |      0.1136 |       0.005 |         0.0046 |           0.0017 |                            0.0147 |
| pre2022  |      0.0194 |      0.0222 |       0     |         0      |           0      |                            0.0028 |

## Figures

![roc](figures/roc.png)

## Analysis

- 4,000 repos checked (3,000 packages from 2025+, 1,000 from 2018-2021); 3,107 live repos used.
  19% of 2025+ repos contain an agent configuration file (CLAUDE.md alone: 11.9%), versus 3.5% of 2018-2021
  repos (files added later to old projects).
- **Pre-registered test failed**: AUC of the 2024-vocabulary score for agent-file presence is 0.53
  (95% CI 0.50-0.56) for 2025+ packages, below the 0.65 bar. The density version is 0.47. README length alone
  gives 0.58. In a logit with month FE, the score has no association (p = 0.74), while length and AI topic do.
- Cause, established in the experiment 03 follow-up and in experiment 11: the validation sample comes from the
  period where the 2024 vocabulary no longer describes LLM-written text.

## Conclusions and next steps

Document-level use of the 2024 detector outside 2023-2024 is not valid. Package-level analyses are restricted to
2023-2025, with placebo tests, and experiment 11 builds and validates an era-matched detector. The ground truth is
itself imperfect: agent files are observed in November 2026 while READMEs date from first release, and many AI
users keep no config file.
