"""Write prompts and run configs for ../kaggle_harness from niches.py (experiment 13 protocol)."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent))
from niches import NICHES, PROMPT_TMPL

with open(H / "prompts.jsonl", "w") as f:
    for niche, cfg in NICHES.items():
        f.write(json.dumps({"id": niche, "niche": niche,
                            "messages": [{"role": "user", "content": PROMPT_TMPL.format(task=cfg["task"])}]}) + "\n")
MODELS = [
    {"slug": "qwen3.6-27b", "repos": ["unsloth/Qwen3.6-27B-GGUF", "SEARCH:Qwen3.6-27B GGUF"], "quant": ["Q4_K_M"],
     "chat_template_kwargs": {"enable_thinking": False}},
    {"slug": "gemma-4-31b-it", "repos": ["unsloth/gemma-4-31B-it-GGUF", "SEARCH:gemma-4-31B-it GGUF"], "quant": ["Q4_K_M"]},
    {"slug": "qwen3.8-27b", "repos": ["unsloth/Qwen3.8-27B-GGUF", "SEARCH:Qwen3.8-27B GGUF"], "quant": ["UD-Q4_K_M", "Q4_K_M"],
     "chat_template_kwargs": {"enable_thinking": False}},
    {"slug": "gpt-oss-20b", "repos": ["ggml-org/gpt-oss-20b-GGUF"], "quant": ["MXFP4"],
     "chat_template_kwargs": {"reasoning_effort": "low"}, "sampling": {"max_tokens": 2400}},
]
base = {"prompts": "prompts.jsonl", "n_samples": 20, "sampling": {"temperature": 0.8, "top_p": 0.95, "max_tokens": 1800},
        "server": {"parallel": 16, "kv_type": "q8_0", "one_copy_per_gpu": "auto", "per_gpu_max_gb": 12.5}}
(H / "run.json").write_text(json.dumps({"name": "libaudit", **base, "models": MODELS}, indent=1))
# speed benchmark: 3 niches x 20 samples, Qwen3.6 27B (dense, 2 GPUs) and gpt-oss-20b (fits one GPU each)
bench = [l for l in (H / "prompts.jsonl").read_text().splitlines() if json.loads(l)["id"] in ("http_client", "webserver", "orm")]
(H / "bench_prompts.jsonl").write_text("\n".join(bench) + "\n")
(H / "bench_run.json").write_text(json.dumps({"name": "bench", **base, "prompts": "bench_prompts.jsonl",
                                              "models": [MODELS[0], MODELS[3]]}, indent=1))
print("wrote", sorted(p.name for p in H.iterdir()))
