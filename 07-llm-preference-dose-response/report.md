# 07 LLM library preference (benchmark) vs field adoption

Runtime: 2 s

## Prompt / hypothesis


Experiment 07: do libraries that LLMs over-use gain field adoption after ChatGPT? (lab benchmark -> field)

External, independent measure of LLM library preference: Twist et al. (ACL Findings 2026, arXiv 2503.17181),
released data at github.com/itsluketwist/llm-code-bias (cloned 2026-11-05; read as JSON data only).
  - BigCodeBench (525 tasks x 3 samples x 8 LLMs): how often each LLM imports library L (llm_rate) versus how
    often the ground-truth solution uses L (gt_rate).  overuse = log((llm_rate + e) / (gt_rate + e)), e = 0.005.
  - Project tasks (5 niches x 100 samples x 8 LLMs): the LLM's library choice within a niche.

Field outcome (PyPI, first releases of new packages, owner-balanced, non-AI packages):
  s_L(year) = share of new packages listing L as a base dependency.
  growth_post = log s(2024-2026) - log s(2021-2022);  growth_pre = log s(2021-2022) - log s(2018-2019).
Library-level regression: growth_post ~ overuse + growth_pre + log s(2021-2022)  (HC1 SEs).
Hypothesis (homogenization via LLMs): coefficient on overuse > 0.
Niche test: within each niche, compare the field share change of the LLM-preferred library vs alternatives.


## Results (auto-generated tables)

### Library-level regressions

| model                   | term         |    coef |     se |      p |   n |
|:------------------------|:-------------|--------:|-------:|-------:|----:|
| bivariate               | overuse      |  0.0731 | 0.1551 | 0.6376 |  49 |
| +pre-growth, base share | overuse      |  0.0491 | 0.1178 | 0.6767 |  49 |
| split llm/gt            | log llm_rate |  0.0241 | 0.1132 | 0.8311 |  49 |
| split llm/gt            | log gt_rate  | -0.0495 | 0.1204 | 0.6811 |  49 |

### Niche: LLM-preferred library per niche

| niche        | lib            |   llm_choice_rate |   within_niche_share_21_22 |   within_niche_share_24_26 |   share_change_pp |
|:-------------|:---------------|------------------:|---------------------------:|---------------------------:|------------------:|
| database     | sqlalchemy     |            0.9988 |                     0.3631 |                     0.3744 |            1.123  |
| deeplearning | tensorflow     |            0.6962 |                     0.2532 |                     0.0998 |          -15.3407 |
| distributed  | dask           |            0.5212 |                     0.1609 |                     0.1291 |           -3.1808 |
| webscraper   | beautifulsoup4 |            1      |                     0.3349 |                     0.1908 |          -14.4023 |
| webserver    | flask          |            0.8825 |                     0.2125 |                     0.1412 |           -7.1271 |

### Niche: all

| niche        | lib            |   llm_choice_rate |   within_niche_share_21_22 |   within_niche_share_24_26 |   share_change_pp |
|:-------------|:---------------|------------------:|---------------------------:|---------------------------:|------------------:|
| webserver    | flask          |            0.8825 |                     0.2125 |                     0.1412 |           -7.1271 |
| webserver    | fastapi        |            0.0912 |                     0.1144 |                     0.3118 |           19.7437 |
| webserver    | django         |            0      |                     0.2703 |                     0.202  |           -6.8376 |
| webserver    | aiohttp        |            0      |                     0.3143 |                     0.2766 |           -3.7645 |
| webserver    | starlette      |            0      |                     0.0296 |                     0.0429 |            1.3226 |
| webserver    | tornado        |            0      |                     0.0355 |                     0.016  |           -1.9486 |
| webserver    | sanic          |            0      |                     0.0176 |                     0.0022 |           -1.538  |
| webserver    | bottle         |            0      |                     0.0058 |                     0.0045 |           -0.1323 |
| webserver    | litestar       |            0      |                     0      |                     0.0028 |            0.2819 |
| webscraper   | beautifulsoup4 |            1      |                     0.3349 |                     0.1908 |          -14.4023 |
| webscraper   | scrapy         |            0      |                     0.0202 |                     0.0057 |           -1.4502 |
| webscraper   | selenium       |            0      |                     0.1232 |                     0.0492 |           -7.3934 |
| webscraper   | playwright     |            0      |                     0.0102 |                     0.0474 |            3.7139 |
| webscraper   | lxml           |            0      |                     0.2908 |                     0.1288 |          -16.1971 |
| webscraper   | httpx          |            0      |                     0.2079 |                     0.572  |           36.404  |
| webscraper   | requests-html  |            0      |                     0.0075 |                     0.0027 |           -0.4835 |
| webscraper   | parsel         |            0      |                     0.0053 |                     0.0034 |           -0.1914 |
| database     | sqlalchemy     |            0.9988 |                     0.3631 |                     0.3744 |            1.123  |
| database     | peewee         |            0      |                     0.025  |                     0.0137 |           -1.1317 |
| database     | tortoise-orm   |            0      |                     0.0089 |                     0.0076 |           -0.1363 |
| database     | pony           |            0      |                     0.0036 |                     0.0006 |           -0.2907 |
| database     | sqlmodel       |            0      |                     0.0122 |                     0.0463 |            3.4131 |
| database     | django         |            0      |                     0.402  |                     0.3878 |           -1.4166 |
| database     | pymongo        |            0      |                     0.1013 |                     0.0781 |           -2.3171 |
| database     | psycopg2       |            0      |                     0.0624 |                     0.0363 |           -2.6174 |
| database     | asyncpg        |            0      |                     0.0215 |                     0.0552 |            3.3737 |
| deeplearning | torch          |            0.1688 |                     0.6087 |                     0.7389 |           13.0151 |
| deeplearning | tensorflow     |            0.6962 |                     0.2532 |                     0.0998 |          -15.3407 |
| deeplearning | keras          |            0.1325 |                     0.0535 |                     0.0316 |           -2.1888 |
| deeplearning | jax            |            0      |                     0.0592 |                     0.1067 |            4.7508 |
| deeplearning | flax           |            0      |                     0.0166 |                     0.0162 |           -0.0412 |
| deeplearning | mxnet          |            0      |                     0.0016 |                     0      |           -0.16   |
| deeplearning | paddlepaddle   |            0      |                     0.0072 |                     0.0068 |           -0.0352 |
| distributed  | dask           |            0.5212 |                     0.1609 |                     0.1291 |           -3.1808 |
| distributed  | ray            |            0.1575 |                     0.0625 |                     0.0349 |           -2.7546 |
| distributed  | celery         |            0.0038 |                     0.0525 |                     0.066  |            1.356  |
| distributed  | mpi4py         |            0.0475 |                     0.0295 |                     0.0188 |           -1.0722 |
| distributed  | joblib         |            0.0012 |                     0.3985 |                     0.4099 |            1.1388 |
| distributed  | pyspark        |            0      |                     0.0679 |                     0.056  |           -1.1872 |
| distributed  | redis          |            0.0625 |                     0.2284 |                     0.2854 |            5.7    |

### Spearman(llm choice, share change)

|     rho |      p |   n |
|--------:|-------:|----:|
| -0.1001 | 0.5389 |  40 |

## Figures

![overuse_vs_growth](figures/overuse_vs_growth.png)

## Analysis

- **H7 null.** Across 49 libraries common enough in the field, LLM over-use in BigCodeBench (log ratio of the
  8-model mean import rate to the ground-truth rate) does not predict field growth after ChatGPT:
  coefficient 0.073 (SE 0.155, p 0.64) bivariate; 0.049 (SE 0.118, p 0.68) with pre-growth and base share.
- **Niche test: field moved away from the LLM default in 4 of 5 niches.** The averaged 2024 LLM choice was flask
  (88% of webserver tasks), beautifulsoup4 (100% of scraper tasks), sqlalchemy (100%), tensorflow (70%) and
  dask (52%). Within-niche field share change from 2021-22 to 2024-26: flask -7.1 pp (fastapi +19.7 pp),
  beautifulsoup4 -14.4 pp (httpx +36.4 pp), tensorflow -15.3 pp (torch +13.0 pp), dask -3.2 pp; sqlalchemy +1.1 pp.
  Spearman rho between LLM choice rate and share change across 40 library-niche cells: -0.10 (p 0.54).
- One model-specific pattern: the field's webserver shift (to fastapi + pydantic + uvicorn) matches Claude 3.5
  Sonnet's choice (48% fastapi+pydantic+uvicorn), not the GPT models' (flask). Only one niche shows this, so it is a
  hypothesis, not a result.

## Conclusions and next steps

Benchmark-measured LLM library preferences (2024 models, single-shot prompts) do not transfer to what people
publish. Either the benchmark preferences reflect old training data that users and newer agents override, or
the models that dominate field use (coding agents in 2025-2026) have different preferences from the chat
models benchmarked. Next: re-run the Twist et al. protocol on current agentic models and correlate per model
(requires API spend; not done).
