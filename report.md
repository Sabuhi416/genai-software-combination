# Final report: Generative AI and recombination in open-source software creation

Experiments 01-12 were run on 2026-11-05 and experiment 13 (open-weight model audit on free Kaggle GPUs) on
2026-11-19/20. Thirteen experiments, all executed. Every number below comes from a script output in this
repository; file paths are given for each finding.

## 1. What was executed, and why these data

The question: does generative AI change how people recombine existing components when they create, and does it
make people individually more exploratory but collectively more homogeneous? This joins research on GenAI and the
diversity of exploration with research on recombination (Yu and Romero, PNAS 2024). A new software package is a
recombination of existing packages (its dependencies), in the same way a paper recombines datasets.

Sources such as WildChat, arXiv, OpenAlex, Semantic Scholar, the Stack Exchange dump and Wikimedia were not
accessible from the compute environment used. PyPI, npm and public GitHub were, so the study uses them.

Data collected and used:
- 362,007 PyPI projects (40% random sample of all 932,737), with first-release dependencies and README text (exp 01, 02).
- 179,254 npm packages (4% random sample of 4.64M) for out-of-ecosystem replication (exp 09).
- First-upload dates for 392,771 dependency targets (exp 10).
- GitHub checks of 4,000 linked repositories for AI-agent configuration files (CLAUDE.md, AGENTS.md, .cursorrules, ...) (exp 04).
- The released data of Twist et al. (ACL Findings 2026) on which libraries 8 LLMs choose (exp 07).

Hypotheses were pre-registered in `README.md` before outcome analysis (H1 to H5 at the start; H6 and H7 added mid-run,
before their outcome data were analysed).

| # | Experiment | Hypothesis | Result |
|---|---|---|---|
| 01 | PyPI crawl | data | 362k projects |
| 02 | Panel + external check | crawl matches public counts | Yes: Mar-2026 estimate 23.6k vs Answer.AI ">25k" |
| 03 | Excess vocabulary in READMEs | H1: flat pre-2022, rises after | Supported (population level); strong style drift 2024 to 2026 |
| 04 | Validate README score vs agent files | H1: AUC > 0.65 | **Failed** (AUC 0.53) for the 2024 vocabulary on 2025+ data |
| 05 | Ecosystem concentration | H2: concentration rises | **Supported**, with the break in 2024-08 to 2025-03, not 2022-11 |
| 06 | Uzzi atypicality | H3: atypicality falls | **Opposite** (rises); decomposition shows hub-diffusion artifact |
| 07 | LLM benchmark preference vs field | H7: LLM-overused libs gain | **Null**; field moved away from the LLM default in 4/5 niches |
| 08 | Individual vs collective novelty | H4 | **Supported** 2023-2025, placebo-clean; within-owner part not replicated in 2025-26 |
| 09 | npm replication | H2/H3 generalize | Same direction, smaller magnitude |
| 10 | Dependency vintage | H6: knowledge-cutoff lock-in | **Not supported** (placebo shows the same gap) |
| 11 | Detector drift repair | AUC > 0.65 with era-matched words | Marginal: 0.66 (CI 0.62-0.69); supervised ceiling 0.70 |
| 12 | Incumbents vs newcomers | concentration = composition? | No: incumbents concentrate too (Hill-2 -16%); newcomers more (-29%) |
| 13 | Open-weight model library audit (Kaggle) | H8: model choices closer to 2025-26 field than 2019-21 | **Mixed**: 1 of 6 models passes (Gemma 4, p = 0.029), none after Holm; all six far more concentrated than the field |

H5 (productivity event study) was **not run**. The only timing signal for a creator's AI adoption is a package release,
so an event study of release counts would be mechanically biased. Section 6 explains how to fix this.

## 2. Findings

### Finding 1. Dependency choice in new Python packages has become sharply more concentrated, starting 2024-08 to 2025-03
Evidence: `05-concentration/` (report, `data/its_results.csv`, `data/break_dates.csv`, `figures/diversity_its.png`).
- Rarefied diversity of first-release dependencies (non-AI packages, one package per owner-month, 1,500 mentions
  per month): Hill-2 (inverse Simpson) was 86-98 every year from 2019 to 2024, then 81.6 (2025) and 63.8 (2026).
  The top-20 dependency share was 0.33-0.35, then 0.38 and 0.45. The 2026 values are outside the 2018-2024 range.
- A data-driven break search puts the break at 2024-08 to 2025-03 (sup-F 48 to 215; 5% critical value about 12),
  about two years after ChatGPT. That period matches the spread of agentic coding tools. The release of
  ChatGPT itself shows no level change in concentration.
- The gainers form one stack: pydantic (+11.6 pp of new packages), httpx (+8.8), rich (+7.7), typer (+5.1), fastapi,
  python-dotenv, uvicorn, pydantic-settings.
- Not explained by AI-wrapper packages (excluded), bulk uploaders (owner-balanced), sample volume (rarefied), or
  newcomers alone: owners active before 2022 also concentrate (Hill-2 122 to 103, exp 12).
- npm shows the same post-2022 reversal: Hill-2 60% below trend for owner-balanced packages in the last 12 months, 31%
  for non-AI (exp 09). In absolute terms owner-balanced npm Hill-2 fell from 405 (2023) to 164 (2026), about half its
  2018 level; without AI-related packages it fell only to its 2018 level (304). On npm the AI packages carry more of
  the effect than on PyPI.

### Finding 2. Packages with LLM-style READMEs are individually exploratory but collectively unoriginal
Evidence: `08-individual-vs-collective/` and `11-detector-drift-repair/data/h4_robustness_era_detector.csv`.
- 2023-2025, month fixed effects, SEs clustered by owner: an LLM-marked README is associated with 7.8 pp fewer
  packages containing a dependency pair never used before in PyPI (mean 47.5%; p < 0.001). Among packages of the same
  owner the gap is 3.6 pp (p = 0.005). Marked packages use 2.5 pp more dependencies that are new to their owner (p = 0.012).
- **Placebo**: the same README property in 2019-2021, before LLM writing existed, predicts nothing for global novelty
  (+0.5 pp, p = 0.81). The effect is specific to the LLM era.
- Replication with an independently selected 2025-2026 detector on a held-out half: same signs across owners
  (-6.5 pp global novelty, +10 pp new-to-owner; both p < 0.001), but **no within-owner effect** (p = 0.71).
  The individual-level causal reading is therefore not established. The cross-sectional pattern is robust.
- This is the Doshi and Hauser (2024) pattern, "individual creativity up, collective diversity down", observed here
  in field data and measured on the same products. It reconciles Daniotti et al. (AI users adopt libraries new to
  them) with the ecosystem-level concentration in Finding 1.

### Finding 3. The standard atypicality index (Uzzi z-scores) misreads fast diffusion of new hubs as novelty
Evidence: `06-atypicality/` (report, `analyze_pairs.py`, `data/analyze_pairs_log.txt`).
- Measured the standard way (equal yearly N, 20 Curveball degree-preserving nulls), the share of packages with an
  atypical dependency pair rose from about 0.17 (2018-2022) to 0.27 (2025-2026). Taken at face value: "AI increased
  novelty". That contradicts Findings 1 and 2.
- Decomposition: packages using the new stack are atypical 41-45% of the time, other packages 15-20%, and the new-stack
  share of packages grew from 3% to 49%. Without the new stack, atypicality is back at its pre-period level in 2026
  (0.151). Negative-z pairs are increasingly "new-stack hub x other library" pairs. These pairs fall below the null
  because users of the new stack combine it mostly with itself, so the index measures segregation, not creative
  combination.
- The leave-one-out commonness index shows the same artifact, and in exp 08 it also fails the placebo.
- **Why this matters for research on dataset combinations:** Yu and Romero (PNAS 2024) use atypical dataset combinations. In ML after 2023,
  where a few benchmarks (MMLU, GSM8K, HumanEval...) became hubs quickly, the same artifact would raise measured
  atypicality without any change in behaviour. A time-local or hub-stratified null is needed.

### Finding 4. LLM writing style changed almost completely between 2024 and 2026, so fixed-vocabulary detectors decay
Evidence: `03-excess-vocabulary/` (report, `analyze_style_drift.py`, `data/style_drift_log.txt`), `04-validate-agent-files/`, `11-detector-drift-repair/`.
- Excess-vocabulary method (Kobak et al. 2024) adapted to READMEs, with length reweighting and an owner-diversity
  filter (both needed; the first versions picked up README length and bulk templates). Pre-period flat:
  1.53-1.64 markers per README in 2018-2022. Lower bound on the share of READMEs with LLM vocabulary:
  7.5% (2023), 14.8% (2024), 26.5% (2025).
- Then an apparent fall to 17.0% in 2026. The excess words of 2026 overlap with those of 2024 in only 10 of the top
  100: from ChatGPT-style adjectives (seamless, comprehensive, robust, ensure, here's) to terse, technical words
  typical of coding agents (never, every, runs, per, across, without, why, architecture, config).
- The 2024 detector does not predict agent configuration files in 2025+ repos (AUC 0.53; pre-registered bar 0.65:
  **failed**). An era-matched detector reaches 0.66 (CI 0.62-0.69), and a supervised text classifier 0.70. README text
  carries a moderate signal of AI-tool use, and any vocabulary must be re-selected for each era.
- Implication: longitudinal studies that measure GenAI adoption by excess vocabulary (for example LLM-assisted
  scientific writing, the topic of a current lab project) will undercount adoption just as the tools change.

### Finding 5 (nulls). No transfer of benchmark LLM library preferences, and no knowledge-cutoff lock-in
- Exp 07: across 49 libraries, LLM over-use in BigCodeBench does not predict field growth (coefficient 0.05, p = 0.68).
  In 4 of 5 niches the field moved away from the library the 2024 LLMs chose: flask -7 pp (fastapi +20), beautifulsoup4
  -14 pp (httpx +36), tensorflow -15 pp (torch +13), dask -3 pp. The field's webserver shift matches Claude 3.5
  Sonnet's choice (fastapi + pydantic + uvicorn), not GPT's (flask). That is one niche only, so it is a hypothesis.
- Exp 10: relative to how many young libraries exist, new packages use young libraries more after 2022 (0.29 to 0.39;
  p < 0.001). The package-level association between LLM-marked READMEs and older dependencies also appears in the
  2019-2021 placebo, so it is not an LLM effect.

### Finding 6. Current open-weight models pick one library per niche; the larger 2025-26 models pick the field's new leaders
- Exp 13: six open-weight models (Qwen2.5 7B from 2024; Granite 4.2 8B, Qwen3.6 27B, Gemma 4 31B, Qwen3.8 27B,
  gpt-oss-20b from 2025-26) each wrote 280 project starts (14 niches, 20 samples, no library named in the prompt).
  Generated on free Kaggle T4 GPUs; zero cost.
- Concentration: median within-niche Hill-2 is 1.00 to 1.31 for the models against 2.15 for 2025-26 PyPI. All six
  use celery for every task-queue answer and sqlalchemy as the top ORM.
- H8 (pre-registered): closer to the 2025-26 field than to 2019-21 in 11/14 niches for Gemma 4 (p = 0.029),
  10/14 for gpt-oss (p = 0.09), 6-9 of 13-14 for the rest. No model passes after Holm correction.
- The 20-31B models favour libraries the field moved to: fastapi in the web-server niche is chosen by Gemma 4 in
  100% of answers and gpt-oss in 90%, against 37% of 2025-26 field packages; rich by Gemma 4 in 100% (field 40%).
  No model uses httpx (field 33%). The small models (Qwen2.5 7B, Granite 8B) match 2019-21 more.
- What this adds to Finding 1: if agents built on such models write new packages, the field's new majority choice
  becomes the model's only choice. This is consistent with the 2024-25 concentration rise but does not test it
  causally. Engine, quantization and size are confounded across the six models (see the exp 13 report).

## 3. What failed, and why

1. The data sources first considered (WildChat, arXiv, OpenAlex, Stack Exchange, Wikimedia) were not accessible
   from the compute environment, so the study uses package registries instead.
2. Pre-registered validation of the README detector failed (exp 04, AUC 0.53), because the vocabulary drifted. It was
   repaired only partly (exp 11, AUC 0.66).
3. H3 was rejected in the opposite direction, and the index itself turned out to be biased (Finding 3).
4. H6 and H7 were not supported.
5. First versions of exp 03 (length contamination, then template contamination) and exp 06 (results not reproducible
   across processes due to Python's hash-seeded set ordering in the Curveball step) were wrong and were fixed. The
   fixes are documented in the reports.
6. Exp 07 reads the released data of Twist et al. from a local clone of their repository (clone command in
   section 7); the files are not redistributed here.
7. H5 (productivity) was not attempted (section 1).
8. Exp 13: four of six models could not run under vLLM on Kaggle's T4 GPUs (Gemma 4 needs 96 KB shared memory per
   kernel block, T4 has 64 KB; Qwen3.6/3.8 hybrid-attention kernels do not compile for sm75; gpt-oss MXFP4 needs
   sm80). They ran with llama.cpp and 4-bit GGUF weights instead, after one CMake fix.
9. The related-work scan relied on search-result summaries, not full texts. One correction to an earlier
   assumption: Yu and Romero (PNAS 2024) used **ICPSR**, not Papers with Code. See `related_work.md`.

## 4. Unexpected observations

- Homogenization followed the agentic-coding period (2024-08 to 2025-03), not the chat-assistant release.
- The PyPI package boom: the 40% sample contains 85k projects created January to October 2026, against 49k in all of
  2025; AI/LLM-topic share of new projects is 31% in 2026. A sizeable part of the ecosystem is now new.
- 19% of 2025+ PyPI projects with a GitHub repo already contain an AI-agent configuration file; CLAUDE.md alone is 11.9%.
- Metadata coverage changed a lot (first releases listing dependencies: 37% in 2018 to 74% in 2026). Any PyPI time
  series that does not handle this is biased.

## 5. Limitations and open questions

- The README marker is a proxy for AI use with moderate validity. Package-level estimates are attenuated and
  could reflect who uses AI rather than what AI does. The within-owner result holds in 2023-2025 but not in 2025-2026.
- Dates are associations. Many things changed in 2024-2025 (uv / pyproject tooling, the pydantic v2 ecosystem,
  Python 2 legacy finally gone). The new stack might have won without AI. Arguments against pure succession: the break
  date, the link with LLM-marked READMEs (Finding 2), and replication in npm. None of these is a design with a
  control group.
- Survivorship: PyPI deletes spam and malware, more so for recent projects.
- Owner histories come from a 40% package sample, so "new to owner" is measured with error.
- Exp 13 compares only 6 models, one prompt per niche, and mixes engines and quantization.
- Open: does the concentrated stack equal what current coding agents choose? Exp 13 is a first partial answer for
  open-weight models without project context. Is the concentration harmful (lower
  long-run innovation, single points of failure) or a healthy standardization?

## 6. Most promising next experiments

1. **Agent preference audit, next stage.** Exp 13 ran the open-weight version. Remaining: (a) hold engine and
   quantization fixed and add a size ladder within one model family; (b) paraphrase prompts; (c) run inside a repository
   with an existing stack, to see whether models follow the project or their defaults; (d) the closed coding agents
   (Claude Code, Codex, Cursor) need API spend, about $20-40.
2. **Better treatment measure.** Commits co-authored by AI agents leave trailers ("Co-Authored-By: Claude", "Generated
   with Claude Code") in public git history. For packages with GitHub repos, the first AI-co-authored commit gives an
   exact adoption date. This enables a staggered event study (Callaway-Sant'Anna) of dependency choice and of
   release productivity (H5), with no mechanical bias.
3. **Transfer Finding 3 to scientific dataset combinations.** Recompute dataset-combination atypicality for ML papers 2018-2025
   (Papers with Code archive) with the standard null and with a hub-stratified null. Test whether the LLM-era rise in
   "atypical" combinations is a benchmark-hub artifact. Needs Hugging Face access.
4. **Era-robust AI-text detection.** Re-select excess vocabulary per half-year and track turnover as a measurable "style
   half-life", a by-product useful for longitudinal studies of LLM-assisted writing.
5. **Complete owner portfolios** (pypi.org/user/<name>/ pages) to remove the 40% sampling error in owner histories.
6. Apply the same measures to chatbot conversation logs (WildChat), for example cross-language searchability;
   the excess-vocabulary drift result suggests also measuring answer style over time there.

## 7. Reproduce

```
cd 01-pypi-crawl && uv run crawl.py --frac 0.4 --seed 0 && cd ..          # ~55 min
uv run 02-build-panel/experiment.py
uv run 03-excess-vocabulary/experiment.py && uv run 03-excess-vocabulary/analyze_style_drift.py
uv run 04-validate-agent-files/experiment.py                              # ~25 min of GitHub HEAD requests
uv run 05-concentration/experiment.py && uv run 05-concentration/break_date.py
uv run 06-atypicality/experiment.py && uv run 06-atypicality/analyze_pairs.py
git clone --depth 1 https://github.com/itsluketwist/llm-code-bias 07-llm-preference-dose-response/llm-code-bias
uv run 07-llm-preference-dose-response/experiment.py
uv run 08-individual-vs-collective/experiment.py
uv run 09-npm-replication/crawl_npm.py --frac 0.04 && uv run 09-npm-replication/experiment.py   # ~80 min crawl
uv run 10-dependency-vintage/fetch_dep_dates.py && uv run 10-dependency-vintage/experiment.py
uv run 11-detector-drift-repair/experiment.py
uv run 12-incumbents-vs-newcomers/experiment.py
# exp 13: generation on Kaggle (free T4 quota), see 13-open-model-library-audit/kaggle_harness/README.md and
#   harness_inputs/run.json; outputs of the original runs are in 13-open-model-library-audit/kaggle_output/
uv run 13-open-model-library-audit/experiment.py
```
Seeds are fixed. PyPI and npm content changes as packages are deleted, so re-crawls will differ slightly.
Raw crawls (`shared_data/`, 2.3 GB) are not committed.

## 8. Technical notes

- `uv run` with PEP 723 inline dependencies keeps each experiment script self-contained.
- pandas 3 changes: `groupby.apply` drops grouping columns, and mixed-precision ISO timestamps need `format="ISO8601"`.
