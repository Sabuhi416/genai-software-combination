# Kaggle LLM harness

Generates chat completions from open-weight models on Kaggle's free GPU quota (2x Tesla T4, 30 h/week).
Each model runs in its own Kaggle session with llama.cpp. Outputs are JSONL, one line per sample.

## Requirements
- Kaggle CLI (`pip install kaggle`) and credentials: `~/.kaggle/kaggle.json` (chmod 600), or `KAGGLE_USERNAME` and
  `KAGGLE_KEY`, or `KAGGLE_API_TOKEN` plus `KAGGLE_USERNAME`. Never commit credentials.
- Network access to `www.kaggle.com`, `api.kaggle.com`, `storage.googleapis.com`, `www.kaggleusercontent.com`.
- The Kaggle account must be phone-verified to use GPUs and internet in kernels.

## Steps
1. Once per account: `python harness.py build`, then wait until `python harness.py status-build` prints COMPLETE
   (about 35 min). Run kernels unpack this binary instead of compiling. Rebuild to update llama.cpp.
2. Write `prompts.jsonl` (`{"id": ..., "messages": [{"role": "user", "content": ...}]}` per line; extra fields
   are copied into the output) and `run.json` (format in the `harness.py` docstring; `example_run.json` is a template).
3. `python harness.py run run.json`, then `python harness.py wait run.json` (blocks until all kernels finish), then
   `python harness.py fetch run.json OUT_DIR`.
4. Check each model's `status.json`: `done`/`total`, `errors`, `tok_per_s`, `fatal`, `server_attempts`.

## Tests
- `python tests/local_test.py`: no GPU or network, seconds. Script syntax, slugs, owner lookup, job rendering
  (quotes, backslashes, unicode, multi-turn), GGUF file choice, split-file detection, layout decision.
- Kaggle smoke test, about 15 min of GPU time: `python harness.py run tests/smoke_run.json`, then `wait`, then
  `fetch tests/smoke_run.json OUT` and `python tests/check_smoke.py OUT`. Three kernels: (A) small model found by
  search, one server per GPU, per-prompt `n`, extra fields, multi-turn, thinking off; (B) impossible slot count,
  must halve until the server starts; (C) missing repo, must fail cleanly.

## What the generation kernel does
- Resolves the GGUF file on Hugging Face (`repos`: exact repo ids, or `SEARCH:<query>`; `quant`: filename patterns
  in order of preference).
- If the weights fit on one T4 (`per_gpu_max_gb`, default 12.5 GB), it runs one server per GPU. Otherwise it runs
  one server split across both.
- `parallel` request slots per server (default 16) with an 8-bit KV cache. If a server fails to start, it halves
  the slot count (down to 4) and retries.
- Seeds are 0..n-1 per prompt, so reruns are comparable.

## Speed reference (Kaggle 2x T4, Q4_K_M / MXFP4, measured 2026-11-20)
| model | setup | aggregate tok/s |
|---|---|---|
| Qwen3.6 27B (dense, 16.8 GB) | old: 8 slots, split over both GPUs | 26 |
| Qwen3.6 27B | this harness: 16 slots, 8-bit KV, split over both GPUs | 47 |
| gpt-oss-20b (MoE, 12.1 GB) | old: 8 slots, split over both GPUs | 134 |
| gpt-oss-20b | this harness: one copy per GPU, 16 slots each | 180 |
Prebuilt binary: ready 1 s after start, against 35 min to compile. Dense models are limited by T4 memory bandwidth.

## Known T4 limits
vLLM cannot serve Gemma 4 (shared-memory limit), Qwen3.6/3.8 hybrid attention (kernels do not compile for sm75) or
MXFP4 gpt-oss (needs sm80). llama.cpp runs all of them.
