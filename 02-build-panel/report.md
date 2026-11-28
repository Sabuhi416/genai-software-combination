# 02 Build panel and validate crawl

Runtime: 354 s

## Prompt / hypothesis


Experiment 02: build the package-level panel and validate the crawl against an external benchmark.

Hypothesis / checks:
  (a) Monthly package creation estimated from the 40% sample (count / 0.4) should match Answer.AI's public
      figure (>25,000 new PyPI packages in March 2026, nearly double March 2025) within ~25%.
      Deleted projects are absent from the index, so we expect to undercount somewhat.
  (b) Measurement-coverage check: the share of new packages with parseable first-release dependencies
      (requires_dist) and README text must be tracked over time, because a change in coverage would
      fake a change in recombination.
Outputs: shared_data/packages.parquet (one row per project), data/monthly_counts.csv, figures.


## Results (auto-generated tables)

### Benchmark months (Answer.AI: Mar-2026 > 25,000, about 2x Mar-2025)

| month               |    n |   est_total |
|:--------------------|-----:|------------:|
| 2025-03-01 00:00:00 | 3985 |      9962.5 |
| 2026-03-01 00:00:00 | 9449 |     23622.5 |

### Yearly coverage

|    y |     n |   wheel |   deps |   readme |   ai_topic |   owner |
|-----:|------:|--------:|-------:|---------:|-----------:|--------:|
| 2018 | 13982 |   0.579 |  0.365 |    0.512 |      0.006 |   0.993 |
| 2019 | 17948 |   0.675 |  0.425 |    0.545 |      0.009 |   0.996 |
| 2020 | 25188 |   0.713 |  0.462 |    0.552 |      0.011 |   0.995 |
| 2021 | 27079 |   0.779 |  0.503 |    0.538 |      0.011 |   0.992 |
| 2022 | 28453 |   0.8   |  0.536 |    0.545 |      0.011 |   0.991 |
| 2023 | 31609 |   0.855 |  0.596 |    0.575 |      0.042 |   0.985 |
| 2024 | 35616 |   0.907 |  0.673 |    0.603 |      0.064 |   0.987 |
| 2025 | 48866 |   0.964 |  0.744 |    0.704 |      0.166 |   0.978 |
| 2026 | 85126 |   0.986 |  0.738 |    0.843 |      0.311 |   0.982 |

## Figures

![creation_and_coverage](figures/creation_and_coverage.png)

## Analysis

- Crawl: 373,325 sampled names (40% of the 932,737-name PyPI simple index, seed 0), 362,007 returned JSON, 10,718 were
  missing (deleted between index fetch and crawl, or never published). 359,518 projects with at least one release;
  313,867 first uploaded 2018-01 to 2026-10. Runtime of the crawl: 3,180 s at about 117 requests/s.
- **External validation of the crawl** against Answer.AI (2026-03-12 post): estimated new projects in March 2026 =
  9,449 / 0.4 = 23,622 (Answer.AI: "over 25,000"); March 2025 = 9,963 (ratio 2.37; Answer.AI: "nearly double").
  The level is within 6%. Our count excludes projects deleted since (malware and spam removals), which explains
  the shortfall. The ratio is somewhat higher than "nearly double", consistent with more 2025 packages having
  been removed by now.
- **Coverage drifts strongly and must be controlled**: share of first releases with a wheel 0.58 (2018) to 0.99 (2026);
  share listing dependencies 0.37 to 0.74; README >200 chars 0.51 to 0.84; AI/LLM topic 0.6% to 31%.
  Every later experiment uses within-year or rarefied measures and AI-topic exclusions because of this.

## Conclusions and next steps

The panel is usable and externally consistent. The 2026 package boom (85k projects in the 40% sample by October, versus
49k in all of 2025) is a composition shock that later experiments must separate from behaviour change.
