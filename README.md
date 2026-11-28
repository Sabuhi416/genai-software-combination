# Research sequence: Generative AI and recombination in open-source software creation

Thirteen experiments on how generative AI relates to the way new software is assembled from existing
components, using PyPI and npm package metadata (2018 to October 2026) and outputs of open-weight LLMs.
Experiments 01-12 were run on 2026-11-05 and experiment 13 on 2026-11-19/20.

Start with `report.md` for the findings, or open `results.html` in a browser for the charts. Each experiment
folder has its own `report.md`. The analysis code and reports were prepared with the help of an AI coding assistant.

## Motivation and data

The study connects two questions: (1) whether generative AI diversifies or homogenizes human exploration, and
(2) how creative work recombines existing components (Yu and Romero, PNAS 2024, on atypical dataset
combinations). Open-source package ecosystems allow both to be measured on the same products. Each new package
is built by recombining existing components (its dependencies), as a paper recombines datasets. Package
metadata is public, timestamped to the second, and covers the full period before and after ChatGPT.

Data: PyPI (JSON API), the npm registry, and public GitHub repositories (for AI-agent configuration files).
Sources such as WildChat, arXiv, OpenAlex, Stack Exchange and Wikimedia were not accessible from the compute
environment used, so they are not part of this study.

Unit of analysis: the package and its owner. GenAI use is measured by excess-vocabulary detection of
LLM-style README text, validated against AI-agent configuration files in linked GitHub repositories.

## Research question

Did generative AI change how people recombine existing components when they create software, and does
it make creators individually more exploratory while making the ecosystem collectively more homogeneous?

Prior work (see `related_work.md`):
- Daniotti, Wachs, Feng, Neffke (Science 2026, arXiv 2506.08945): AI-written Python functions on GitHub;
  AI use associated with more libraries and library combinations that are new **to the user** (+2.2%, +3.5%).
- Twist et al. (arXiv 2503.17181, "LLMs Love Python"): in generated code, LLMs favour established libraries
  (NumPy, pandas, Matplotlib). This is a lab benchmark, not field evidence.
- Doshi and Hauser (Science Advances 2024): GenAI raised individual creativity of stories and lowered collective
  diversity. This "individual up, collective down" pattern is the hypothesis tested here in field data.
- Yu, Li, Suri, Counts (arXiv 2604.10258): AI answers less diverse than search; feedback loop to user inquiry diversity.

## Pre-registration (written before any outcome analysis; only the year distribution of 600 crawled records was seen)

Main window: packages first uploaded 2018-01-01 to 2026-10-31. Event date: 2022-11-30 (ChatGPT release).
Two-sided tests, alpha 0.05, 95% CIs reported, nulls reported as nulls.

- **H1 (measurement).** A document-level score built from words with excess frequency after ChatGPT
  (method of Kobak et al. 2024, applied to README text) is flat before 2022-12 and rises after.
  Validation: among packages linked to GitHub repositories, the score predicts the presence of
  AI-agent configuration files (CLAUDE.md, AGENTS.md, GEMINI.md, .cursorrules, .windsurfrules,
  .github/copilot-instructions.md) with ROC AUC > 0.65. The marker vocabulary is selected on one period and
  validated on another.
- **H2 (ecosystem concentration).** Concentration of dependency choice among newly created packages
  (normalized HHI and share of dependency mentions going to the top 20 packages) rises after 2022-11 above the
  2018-2022 linear trend, and the rise remains after excluding AI/LLM-topic packages.
- **H3 (atypicality).** The share of new packages containing an atypical dependency pair (Uzzi-style z-score
  below 0 against a degree-preserving null) falls after 2022-11 relative to trend.
- **H4 (individual vs collective).** Among packages released after 2022-11, LLM-marked packages
  (a) use more dependencies that are new to their owner and (b) have more conventional dependency
  combinations at the ecosystem level (higher median pair z-score), than unmarked packages released in the same
  month by owners with similar history.
- **H5 (productivity).** Owners whose READMEs become LLM-marked increase their package-release rate relative to
  not-yet-marked owners (staggered event study, owner and month fixed effects).

### Added during the run, before the relevant outcome data were analysed (2026-11-05 20:30 UTC)

- **H6 (knowledge-cutoff lock-in).** LLMs know only libraries that existed before their training cutoff.
  Prediction: among packages created 2023-01 or later, LLM-marked packages list a smaller share of
  "recent" dependencies (first released within the 12 months before the package's creation) than unmarked
  packages created in the same month; and at the ecosystem level the recent-dependency share falls below its
  2018-2022 trend.
- **H7 (lab-to-field transfer, experiment 07).** Libraries that LLMs over-use in the Twist et al. benchmark
  (relative to ground truth) gained field share after ChatGPT, net of pre-trend and baseline share.

### Added 2026-11-19, before any model output was generated

- **H8 (agent preference audit, experiment 13).** Current open-weight LLMs, asked to start Python projects in
  14 functional niches (no library named in the prompt), choose libraries whose within-niche distribution is
  closer (lower Jensen-Shannon divergence) to the 2025-2026 PyPI field distribution than to the 2019-2021 one.
  Secondary: (a) models are more concentrated than the field (lower within-niche Hill-2 than the 2025-26 field);
  (b) the "new stack" (pydantic, httpx, rich, typer, fastapi, python-dotenv, pydantic-settings) appears in a larger
  share of model-generated projects than in 2019-2021 field packages. Run on Kaggle free GPUs (2x T4), vLLM, 25
  samples per niche per model, temperature 0.8.

## Layout

```
README.md                 this file (goal + pre-registration)
related_work.md           notes on related work
shared_data/              crawled raw data (not committed; regenerate with 01-pypi-crawl/crawl.py)
NN-<slug>/experiment.py   one experiment per folder; report.md inside each
report.md                 final synthesis
```

Usage: `cd 01-pypi-crawl && uv run crawl.py --frac 0.4 --seed 0` (resumable), then run the experiments in order.
Full commands are in `report.md`, section 7. Requires Python 3.11+ and `uv`.
