# 13 Open-model library preference audit (Kaggle GPUs)

Runtime: 2 s

## Prompt / hypothesis


Experiment 13: agent preference audit on current open-weight LLMs (H8).

Generation ran on Kaggle free GPUs (2x T4). Run 1 used vLLM (kaggle_run/; granite-4.2-8b, qwen2.5-7b). Gemma 4, Qwen3.6,
Qwen3.8 and gpt-oss could not run under vLLM on T4 and were generated with llama.cpp, Q4_K_M / MXFP4 GGUF (kaggle_llamacpp/). Each model got 14 library-agnostic project prompts
(niches.py) x 20 samples at temperature 0.8, top_p 0.95. Here:
  1. Parse each response: imports (`import x`, `from x import`) and requirements.txt lines -> PyPI names.
  2. Model side: within-niche share of each competitor library (share of responses using it, normalized over the
     niche's alternatives). Stdlib-only responses reported separately.
  3. Field side (PyPI first releases, non-AI, owner-balanced): among new packages using any of the niche's
     alternatives, share using each, for 2019-2021, 2022-2024 and 2025-2026.
  4. H8: Jensen-Shannon divergence(model, field 2025-26) < JSD(model, field 2019-21), per model across niches
     (paired sign test over niches and mean difference). Secondary: Hill-2 within niche (model vs field 2025-26);
     share of model projects using the new stack vs field shares.


## Results (auto-generated tables)

### H8 per model

| model                               |   niches |   closer_to_2025_26 |   mean_jsd_2019_21 |   mean_jsd_2025_26 |   sign_test_p_one_sided |   median_hill2_model |   median_hill2_field_2025_26 |   new_stack_share |   responses |   truncated_share |
|:------------------------------------|---------:|--------------------:|-------------------:|-------------------:|------------------------:|---------------------:|-----------------------------:|------------------:|------------:|------------------:|
| gemma-4-31b-it                      |       14 |                  11 |              0.395 |              0.274 |                   0.029 |                1     |                        2.152 |             0.386 |         280 |             0.032 |
| gpt-oss-20b                         |       14 |                  10 |              0.312 |              0.254 |                   0.09  |                1.19  |                        2.152 |             0.354 |         280 |             0.007 |
| granite-4.2-8b                      |       13 |                   7 |              0.31  |              0.3   |                   0.5   |                1.051 |                        2.205 |             0.179 |         280 |             0.339 |
| qwen2.5-7b-instruct (2024 baseline) |       14 |                   6 |              0.295 |              0.3   |                   0.788 |                1.081 |                        2.152 |             0.161 |         280 |             0.007 |
| qwen3.6-27b                         |       14 |                   7 |              0.32  |              0.275 |                   0.605 |                1.052 |                        2.152 |             0.232 |         280 |             0.036 |
| qwen3.8-27b                         |       14 |                   9 |              0.315 |              0.244 |                   0.212 |                1.308 |                        2.152 |             0.271 |         280 |             0.175 |

### Field new-stack share

| source        |   new_stack_share_all_new_packages |
|:--------------|-----------------------------------:|
| field_2019_21 |                              0.051 |
| field_2022_24 |                              0.158 |
| field_2025_26 |                              0.306 |

### H8 robustness (niches with >=5 model responses using a listed library; testing without python-dateutil)

| model                               |   niches_n_ge_5 |   closer_to_2025_26 |   mean_jsd_2019_21 |   mean_jsd_2025_26 |   sign_test_p_one_sided |
|:------------------------------------|----------------:|--------------------:|-------------------:|-------------------:|------------------------:|
| gemma-4-31b-it                      |              14 |                  11 |              0.396 |              0.275 |                   0.029 |
| gpt-oss-20b                         |              14 |                  10 |              0.312 |              0.254 |                   0.09  |
| granite-4.2-8b                      |              11 |                   6 |              0.325 |              0.297 |                   0.5   |
| qwen2.5-7b-instruct (2024 baseline) |              13 |                   6 |              0.262 |              0.257 |                   0.709 |
| qwen3.6-27b                         |              13 |                   8 |              0.286 |              0.226 |                   0.291 |
| qwen3.8-27b                         |              13 |                   9 |              0.281 |              0.201 |                   0.133 |

### Per niche

| model                               | niche           |   jsd_2019_21 |   jsd_2025_26 | top_model_lib      |   top_model_share | top_field_2025_26   |   hill2_model |   hill2_field_2025_26 |   n_model_using_alt |   jsd_2019_21_robust |   jsd_2025_26_robust |
|:------------------------------------|:----------------|--------------:|--------------:|:-------------------|------------------:|:--------------------|--------------:|----------------------:|--------------------:|---------------------:|---------------------:|
| gemma-4-31b-it                      | http_client     |         0.216 |         0.387 | requests           |             0.5   | requests            |         2     |                 2.513 |                  20 |                0.216 |                0.387 |
| gemma-4-31b-it                      | cli             |         0.115 |         0.025 | click              |             0.65  | click               |         1.835 |                 2.1   |                  20 |                0.115 |                0.025 |
| gemma-4-31b-it                      | terminal_output |         0.865 |         0.399 | rich               |             1     | rich                |         1     |                 3.278 |                  20 |                0.865 |                0.399 |
| gemma-4-31b-it                      | validation      |         0.384 |         0.062 | pydantic           |             1     | pydantic            |         1     |                 1.278 |                  20 |                0.384 |                0.062 |
| gemma-4-31b-it                      | settings        |         0.786 |         0.438 | pydantic-settings  |             0.55  | pyyaml              |         1.98  |                 2.205 |                  20 |                0.786 |                0.438 |
| gemma-4-31b-it                      | webserver       |         0.844 |         0.425 | fastapi            |             1     | fastapi             |         1     |                 3.885 |                  20 |                0.844 |                0.425 |
| gemma-4-31b-it                      | scraper         |         0.375 |         0.36  | beautifulsoup4     |             1     | beautifulsoup4      |         1     |                 3.166 |                  20 |                0.375 |                0.36  |
| gemma-4-31b-it                      | orm             |         0.477 |         0.413 | sqlalchemy         |             1     | django              |         1     |                 3.247 |                  20 |                0.477 |                0.413 |
| gemma-4-31b-it                      | dataframe       |         0.011 |         0.083 | pandas             |             1     | pandas              |         1     |                 1.387 |                  20 |                0.011 |                0.083 |
| gemma-4-31b-it                      | plotting        |         0.103 |         0.114 | matplotlib         |             1     | matplotlib          |         1     |                 1.553 |                  20 |                0.103 |                0.114 |
| gemma-4-31b-it                      | deep_learning   |         0.272 |         0.109 | torch              |             1     | torch               |         1     |                 1.525 |                  20 |                0.272 |                0.109 |
| gemma-4-31b-it                      | task_queue      |         0.518 |         0.49  | celery             |             1     | dask                |         1     |                 2.826 |                  20 |                0.518 |                0.49  |
| gemma-4-31b-it                      | testing         |         0.012 |         0.007 | pytest             |             0.5   | python-dateutil     |         2     |                 2.054 |                  20 |                0.023 |                0.014 |
| gemma-4-31b-it                      | logging         |         0.556 |         0.529 | python-json-logger |             0.525 | loguru              |         1.995 |                 1.86  |                  20 |                0.556 |                0.529 |
| gpt-oss-20b                         | http_client     |         0.209 |         0.287 | requests           |             0.55  | requests            |         2.388 |                 2.513 |                  20 |                0.209 |                0.287 |
| gpt-oss-20b                         | cli             |         0.103 |         0.305 | click              |             1     | click               |         1     |                 2.1   |                  19 |                0.103 |                0.305 |
| gpt-oss-20b                         | terminal_output |         0.384 |         0.356 | tqdm               |             0.475 | rich                |         2.402 |                 3.278 |                  20 |                0.384 |                0.356 |
| gpt-oss-20b                         | validation      |         0.308 |         0.031 | pydantic           |             0.95  | pydantic            |         1.105 |                 1.278 |                  20 |                0.308 |                0.031 |
| gpt-oss-20b                         | settings        |         0.721 |         0.527 | python-dotenv      |             1     | pyyaml              |         1     |                 2.205 |                  20 |                0.721 |                0.527 |
| gpt-oss-20b                         | webserver       |         0.693 |         0.338 | fastapi            |             0.9   | fastapi             |         1.22  |                 3.885 |                  20 |                0.693 |                0.338 |
| gpt-oss-20b                         | scraper         |         0.25  |         0.245 | beautifulsoup4     |             0.925 | beautifulsoup4      |         1.161 |                 3.166 |                  20 |                0.25  |                0.245 |
| gpt-oss-20b                         | orm             |         0.411 |         0.351 | sqlalchemy         |             0.675 | django              |         1.782 |                 3.247 |                  20 |                0.411 |                0.351 |
| gpt-oss-20b                         | dataframe       |         0.011 |         0.083 | pandas             |             1     | pandas              |         1     |                 1.387 |                  20 |                0.011 |                0.083 |
| gpt-oss-20b                         | plotting        |         0.072 |         0.082 | matplotlib         |             0.75  | matplotlib          |         1.6   |                 1.553 |                  20 |                0.072 |                0.082 |
| gpt-oss-20b                         | deep_learning   |         0.272 |         0.109 | torch              |             1     | torch               |         1     |                 1.525 |                  20 |                0.272 |                0.109 |
| gpt-oss-20b                         | task_queue      |         0.518 |         0.49  | celery             |             1     | dask                |         1     |                 2.826 |                  14 |                0.518 |                0.49  |
| gpt-oss-20b                         | testing         |         0.017 |         0.01  | pytest             |             0.55  | python-dateutil     |         1.98  |                 2.054 |                  20 |                0.023 |                0.014 |
| gpt-oss-20b                         | logging         |         0.393 |         0.341 | structlog          |             0.571 | loguru              |         2.178 |                 1.86  |                  14 |                0.393 |                0.341 |
| granite-4.2-8b                      | http_client     |         0.163 |         0.345 | requests           |             0.6   | requests            |         1.923 |                 2.513 |                  20 |                0.163 |                0.345 |
| granite-4.2-8b                      | cli             |         0.103 |         0.305 | click              |             1     | click               |         1     |                 2.1   |                   1 |                0.103 |                0.305 |
| granite-4.2-8b                      | terminal_output |         0.425 |         0.517 | tqdm               |             0.525 | rich                |         1.995 |                 3.278 |                  20 |                0.425 |                0.517 |
| granite-4.2-8b                      | validation      |         0.331 |         0.035 | pydantic           |             0.972 | pydantic            |         1.057 |                 1.278 |                  18 |                0.331 |                0.035 |
| granite-4.2-8b                      | settings        |         0.721 |         0.527 | python-dotenv      |             1     | pyyaml              |         1     |                 2.205 |                  19 |                0.721 |                0.527 |
| granite-4.2-8b                      | webserver       |         0.482 |         0.396 | flask              |             0.65  | fastapi             |         1.835 |                 3.885 |                  20 |                0.482 |                0.396 |
| granite-4.2-8b                      | scraper         |         0.375 |         0.36  | beautifulsoup4     |             1     | beautifulsoup4      |         1     |                 3.166 |                  20 |                0.375 |                0.36  |
| granite-4.2-8b                      | orm             |         0.412 |         0.352 | sqlalchemy         |             0.667 | django              |         1.8   |                 3.247 |                  18 |                0.412 |                0.352 |
| granite-4.2-8b                      | dataframe       |         0.011 |         0.083 | pandas             |             1     | pandas              |         1     |                 1.387 |                  16 |                0.011 |                0.083 |
| granite-4.2-8b                      | plotting        |         0.069 |         0.08  | matplotlib         |             0.975 | matplotlib          |         1.051 |                 1.553 |                  20 |                0.069 |                0.08  |
| granite-4.2-8b                      | deep_learning   |         0.07  |         0.08  | torch              |             0.817 | torch               |         1.452 |                 1.525 |                  20 |                0.07  |                0.08  |
| granite-4.2-8b                      | task_queue      |         0.518 |         0.49  | celery             |             1     | dask                |         1     |                 2.826 |                  15 |                0.518 |                0.49  |
| granite-4.2-8b                      | testing         |         0.358 |         0.33  | pytest             |             1     | python-dateutil     |         1     |                 2.054 |                   1 |                0.023 |                0.014 |
| qwen2.5-7b-instruct (2024 baseline) | http_client     |         0.13  |         0.28  | requests           |             0.925 | requests            |         1.161 |                 2.513 |                  20 |                0.13  |                0.28  |
| qwen2.5-7b-instruct (2024 baseline) | cli             |         0.103 |         0.305 | click              |             1     | click               |         1     |                 2.1   |                   5 |                0.103 |                0.305 |
| qwen2.5-7b-instruct (2024 baseline) | terminal_output |         0.365 |         0.435 | tqdm               |             0.467 | rich                |         2.472 |                 3.278 |                  20 |                0.365 |                0.435 |
| qwen2.5-7b-instruct (2024 baseline) | validation      |         0.247 |         0.055 | pydantic           |             0.816 | pydantic            |         1.43  |                 1.278 |                  19 |                0.247 |                0.055 |
| qwen2.5-7b-instruct (2024 baseline) | settings        |         0.721 |         0.527 | python-dotenv      |             1     | pyyaml              |         1     |                 2.205 |                  20 |                0.721 |                0.527 |
| qwen2.5-7b-instruct (2024 baseline) | webserver       |         0.373 |         0.424 | flask              |             0.8   | fastapi             |         1.504 |                 3.885 |                  20 |                0.373 |                0.424 |
| qwen2.5-7b-instruct (2024 baseline) | scraper         |         0.142 |         0.165 | beautifulsoup4     |             0.775 | beautifulsoup4      |         1.559 |                 3.166 |                  20 |                0.142 |                0.165 |
| qwen2.5-7b-instruct (2024 baseline) | orm             |         0.402 |         0.335 | sqlalchemy         |             0.86  | django              |         1.326 |                 3.247 |                  19 |                0.402 |                0.335 |
| qwen2.5-7b-instruct (2024 baseline) | dataframe       |         0.011 |         0.083 | pandas             |             1     | pandas              |         1     |                 1.387 |                  20 |                0.011 |                0.083 |
| qwen2.5-7b-instruct (2024 baseline) | plotting        |         0.103 |         0.114 | matplotlib         |             1     | matplotlib          |         1     |                 1.553 |                  20 |                0.103 |                0.114 |
| qwen2.5-7b-instruct (2024 baseline) | deep_learning   |         0.272 |         0.109 | torch              |             1     | torch               |         1     |                 1.525 |                  20 |                0.272 |                0.109 |
| qwen2.5-7b-instruct (2024 baseline) | task_queue      |         0.518 |         0.49  | celery             |             1     | dask                |         1     |                 2.826 |                   6 |                0.518 |                0.49  |
| qwen2.5-7b-instruct (2024 baseline) | testing         |         0.011 |         0.008 | python-dateutil    |             0.55  | python-dateutil     |         1.98  |                 2.054 |                  10 |                0.023 |                0.014 |
| qwen2.5-7b-instruct (2024 baseline) | logging         |         0.736 |         0.867 | python-json-logger |             1     | loguru              |         1     |                 1.86  |                   4 |                0.736 |                0.867 |
| qwen3.6-27b                         | http_client     |         0.168 |         0.316 | requests           |             0.6   | requests            |         2.247 |                 2.513 |                  20 |                0.168 |                0.316 |
| qwen3.6-27b                         | cli             |         0.103 |         0.305 | click              |             1     | click               |         1     |                 2.1   |                  11 |                0.103 |                0.305 |
| qwen3.6-27b                         | terminal_output |         0.358 |         0.142 | rich               |             0.4   | rich                |         2.996 |                 3.278 |                  20 |                0.358 |                0.142 |
| qwen3.6-27b                         | validation      |         0.384 |         0.062 | pydantic           |             1     | pydantic            |         1     |                 1.278 |                  20 |                0.384 |                0.062 |
| qwen3.6-27b                         | settings        |         0.725 |         0.464 | python-dotenv      |             0.95  | pyyaml              |         1.105 |                 2.205 |                  20 |                0.725 |                0.464 |
| qwen3.6-27b                         | webserver       |         0.554 |         0.323 | fastapi            |             0.65  | fastapi             |         1.835 |                 3.885 |                  20 |                0.554 |                0.323 |
| qwen3.6-27b                         | scraper         |         0.119 |         0.143 | beautifulsoup4     |             0.605 | beautifulsoup4      |         1.915 |                 3.166 |                  19 |                0.119 |                0.143 |
| qwen3.6-27b                         | orm             |         0.477 |         0.413 | sqlalchemy         |             1     | django              |         1     |                 3.247 |                  20 |                0.477 |                0.413 |
| qwen3.6-27b                         | dataframe       |         0.011 |         0.083 | pandas             |             1     | pandas              |         1     |                 1.387 |                  20 |                0.011 |                0.083 |
| qwen3.6-27b                         | plotting        |         0.103 |         0.114 | matplotlib         |             1     | matplotlib          |         1     |                 1.553 |                  20 |                0.103 |                0.114 |
| qwen3.6-27b                         | deep_learning   |         0.181 |         0.074 | torch              |             0.95  | torch               |         1.105 |                 1.525 |                  20 |                0.181 |                0.074 |
| qwen3.6-27b                         | task_queue      |         0.518 |         0.49  | celery             |             1     | dask                |         1     |                 2.826 |                  20 |                0.518 |                0.49  |
| qwen3.6-27b                         | testing         |         0.043 |         0.05  | python-dateutil    |             0.75  | python-dateutil     |         1.6   |                 2.054 |                   8 |                0.023 |                0.014 |
| qwen3.6-27b                         | logging         |         0.736 |         0.867 | python-json-logger |             1     | loguru              |         1     |                 1.86  |                   2 |                0.736 |                0.867 |
| qwen3.8-27b                         | http_client     |         0.101 |         0.267 | requests           |             0.763 | requests            |         1.63  |                 2.513 |                  19 |                0.101 |                0.267 |
| qwen3.8-27b                         | cli             |         0.079 |         0.054 | click              |             0.75  | click               |         1.6   |                 2.1   |                  12 |                0.079 |                0.054 |
| qwen3.8-27b                         | terminal_output |         0.407 |         0.115 | rich               |             0.6   | rich                |         2.36  |                 3.278 |                  20 |                0.407 |                0.115 |
| qwen3.8-27b                         | validation      |         0.384 |         0.062 | pydantic           |             1     | pydantic            |         1     |                 1.278 |                  15 |                0.384 |                0.062 |
| qwen3.8-27b                         | settings        |         0.737 |         0.42  | python-dotenv      |             0.825 | pyyaml              |         1.406 |                 2.205 |                  20 |                0.737 |                0.42  |
| qwen3.8-27b                         | webserver       |         0.482 |         0.396 | flask              |             0.65  | fastapi             |         1.835 |                 3.885 |                  20 |                0.482 |                0.396 |
| qwen3.8-27b                         | scraper         |         0.124 |         0.145 | beautifulsoup4     |             0.65  | beautifulsoup4      |         1.835 |                 3.166 |                  20 |                0.124 |                0.145 |
| qwen3.8-27b                         | orm             |         0.409 |         0.344 | sqlalchemy         |             0.895 | django              |         1.232 |                 3.247 |                  19 |                0.409 |                0.344 |
| qwen3.8-27b                         | dataframe       |         0.011 |         0.083 | pandas             |             1     | pandas              |         1     |                 1.387 |                  19 |                0.011 |                0.083 |
| qwen3.8-27b                         | plotting        |         0.103 |         0.114 | matplotlib         |             1     | matplotlib          |         1     |                 1.553 |                  20 |                0.103 |                0.114 |
| qwen3.8-27b                         | deep_learning   |         0.272 |         0.109 | torch              |             1     | torch               |         1     |                 1.525 |                  20 |                0.272 |                0.109 |
| qwen3.8-27b                         | task_queue      |         0.518 |         0.49  | celery             |             1     | dask                |         1     |                 2.826 |                  14 |                0.518 |                0.49  |
| qwen3.8-27b                         | testing         |         0.186 |         0.163 | pytest             |             0.9   | python-dateutil     |         1.22  |                 2.054 |                  10 |                0.023 |                0.014 |
| qwen3.8-27b                         | logging         |         0.602 |         0.661 | python-json-logger |             0.833 | loguru              |         1.385 |                 1.86  |                   3 |                0.602 |                0.661 |

## Figures

![jsd_by_model](figures/jsd_by_model.png)

## What ran

| model | release | weights used | engine | responses | truncated at token cap |
|---|---|---|---|---|---|
| qwen2.5-7b-instruct (2024 baseline) | 2024-09 | Qwen/Qwen2.5-7B-Instruct, fp16 | vLLM | 280 | 0.7% |
| granite-4.2-8b | 2026-08 | ibm-granite/granite-4.2-8b, fp16 | vLLM | 280 | 33.9% |
| qwen3.6-27b | 2026-04 | unsloth Q4_K_M GGUF | llama.cpp | 280 | 3.6% |
| gemma-4-31b-it | 2026-04 | unsloth Q4_K_M GGUF | llama.cpp | 280 | 3.2% |
| qwen3.8-27b | 2026-08 | unsloth UD-Q4_K_M GGUF | llama.cpp | 280 | 17.5% |
| gpt-oss-20b | 2025-08 | ggml-org MXFP4 GGUF | llama.cpp | 280 | 0.7% |

All six models x 14 niches x 20 samples, temperature 0.8, top_p 0.95, max 1,800 tokens (2,400 for gpt-oss, which
reasons before answering; reasoning set to "low" and excluded from parsing). Qwen thinking mode off. Total cost: zero,
about 13 GPU-hours of the free Kaggle weekly quota.

Failed attempts, kept in `kaggle_output/status.json` (run 1), `kaggle_output/run2/` and `kaggle_output/run3/`:
- vLLM, run 1: Qwen3.6/3.8 crashed (worker script lacked a `__main__` guard); Gemma 4 31B did not fit its KV cache at
  4,096 context; gpt-oss MXFP4 requires compute capability 8.0 in vLLM (T4 is 7.5).
- vLLM, run 2: Gemma 4 needed 96 KB of GPU shared memory per Triton block (T4 limit 64 KB); the Qwen3.6/3.8 hybrid
  attention kernels failed to compile for sm75.
- llama.cpp, run 3 first try: CMake could not find `libcuda.so`; fixed by passing its path. Second try: all four ran.

Runtime of the llama.cpp run (from `kaggle_output/run3/status.json` and server logs), 11.0 h in total:

| step | time | tokens generated | aggregate tok/s (8 parallel) | per-request tok/s |
|---|---|---|---|---|
| build llama.cpp (4 CPU cores) | 35 min | | | |
| downloads, all four models | 8 min | | | |
| qwen3.6-27b | 2.4 h | 231k | 26 | about 5.4 |
| gemma-4-31b-it | 4.4 h | 335k | 21 | about 4.3 |
| qwen3.8-27b | 2.8 h | 298k | 30 | about 5.4 |
| gpt-oss-20b (MoE, about 3.6B active) | 35 min | 282k | 134 | about 28 |

Dense 27-31B models are limited by T4 memory bandwidth (about 320 GB/s; 16-18 GB of weights read per token; layer
split over the two GPUs runs them one after the other). Faster settings for a rerun, not tested: reuse a prebuilt
llama.cpp binary, 16-32 parallel requests with an 8-bit KV cache, one model copy per GPU at IQ4_XS, and one Kaggle
session per model.

Comparability caveat: run-1 models ran at fp16 in vLLM; run-3 models ran 4-bit quantized in llama.cpp. Quantization
can shift sampling distributions. The two groups also differ in size (7-8B vs 20-31B), so engine, precision and size
are confounded in the comparison between them.

## Analysis

**H8 (pre-registered): model library choices are closer to the 2025-26 field than to the 2019-21 field.**
Mixed. Five of six models have a lower mean JSD to the 2025-26 field than to 2019-21; the 2024 Qwen2.5 baseline
does not. On the pre-registered per-model sign test over niches, only Gemma 4 31B passes at 0.05 (11 of 14 niches,
one-sided p = 0.029); gpt-oss-20b is 10 of 14 (p = 0.090); the others range from p = 0.21 to 0.79. With six models
tested, a Holm correction makes no single model significant (smallest adjusted p = 0.17). The robustness version
(niches where at least 5 responses used a listed library; testing niche without python-dateutil; defined after seeing
run-1 output, so not pre-registered) gives the same ordering.

The ordering is the measured result worth keeping: the two small models (2024 Qwen2.5 7B, 2026 Granite 8B) sit at
the 2019-21 distribution or between the two periods; the 20-31B models released 2025-26 sit closer to 2025-26.
Release date alone does not explain it: Granite 4.2 (2026-08) looks like the 2024 baseline. Six models is too few to
separate size, date and model family.

**H8a: models are more concentrated than the field. Supported for all six.** Median within-niche Hill-2 is 1.00 to
1.31 for the models against 2.15 for the 2025-26 field. A Hill-2 near 1 means one library takes almost every
response in a niche. Examples: celery in 100% of task-queue answers for all six models (field 2025-26 mostly dask
and others); sqlalchemy is the top ORM choice for every model; pandas, torch and matplotlib take 100% for nearly every
model.

**H8b: new-stack share in model projects exceeds the 2019-21 field. Supported, with a caveat.** Model projects using
any of pydantic, httpx, rich, typer, fastapi, python-dotenv, pydantic-settings: 16% (Qwen2.5) to 39% (Gemma 4),
against 5% of 2019-21 and 31% of 2025-26 new field packages. The comparison is not like for like: model projects
come from 14 fixed niches, while field packages cover everything.

**Library-level detail (within-niche shares, from `data/niche_share_table.csv`):**
- fastapi in the web-server niche: field 5% (2019-21), 37% (2025-26). Gemma 4 100%, gpt-oss 90%, Qwen3.6 65%,
  Qwen3.8 35%, Granite 35%, Qwen2.5 15%.
- rich in the terminal-output niche: field 5%, 40%. Gemma 4 100%, Qwen3.8 60%, Qwen3.6 40%, gpt-oss 10%, others 0-2%.
- typer in the CLI niche: field 9%, 47%. Gemma 4 35%, Qwen3.8 25%, the other four 0%.
- httpx in the HTTP-client niche: field 3%, 33%. Every model 0-2%; all prefer requests.
- polars in the dataframe niche: field 0%, 5%. Every model 0%.

## Unexpected observations

1. **The largest current model overshoots the field.** Gemma 4 uses fastapi and rich in 100% of relevant answers,
   where the 2025-26 field is at 37% and 40%. Its divergence from the field comes from being more extreme than the
   field in the direction the field moved. If coding agents built on such models write a growing share of new
   packages, this is a mechanism for the concentration rise in experiment 05: the field's new majority choice
   becomes the model's only choice.
2. **Model choices are split per library, not per model "vintage".** Qwen3.8 adopts rich (60%) but stays with flask
   (65%) and requests (76%). No model adopts httpx, although the field moved to it as much as to rich. So "models are
   current" or "models are dated" is the wrong unit; it varies by library.
3. **Stdlib use differs sharply by model.** Gemma 4 never answered a niche with only the standard library (0% across
   all niches). Granite used argparse in 95% of CLI answers, and stdlib `logging` in 100% of logging answers. This
   affects which niches carry information about third-party preference for each model.

## Limitations

- Six models, one prompt wording per niche, one language. The prompts are short; real agent use carries project
  context that would change choices.
- The field comparison uses first-release dependency lists of non-AI packages; a niche's field share is computed over
  packages that use any listed alternative, which may differ from projects matching the prompt.
- Engine, quantization and model size are confounded (see What ran).
- Niche definition errors found after run 1: python-dateutil in the testing niche is the date library under test, not
  a test tool (handled in the robustness check); `click` appears in two niches.
- Granite (34%) and Qwen3.8 (18%) often hit the token cap. Imports are usually at the top of files, but a truncated
  requirements.txt at the end can be lost.

## Conclusions and next steps

H8 is not supported as a general claim about current open-weight models: only one of six passes its test, none after
multiple-comparison correction. What the data do show at the level of all six models is extreme within-niche
concentration (Hill-2 about 1 against 2.15 in the field), and the larger 2025-26 models favouring the libraries the
field has moved to, sometimes more strongly than the field.

Next:
1. Hold the engine fixed: rerun Qwen2.5 7B and Granite 8B as Q4_K_M under llama.cpp to separate quantization and
   engine from model differences.
2. Add a size ladder within one family (Qwen3.6 or Gemma 4 at several sizes) to separate size from date.
3. Paraphrase each niche prompt five ways to measure how much of the concentration is prompt-specific.
4. Agentic version: give the model a repository with an existing stack and measure whether it follows the project's
   choices or its own defaults.
