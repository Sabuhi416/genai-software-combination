# Kaggle preflight for experiment 13: model discovery + vLLM on 2x T4.
import json, subprocess, sys, time, os
from pathlib import Path
R = {"t0": time.time()}
OUT = Path("/kaggle/working/preflight13.json")
def save(): OUT.write_text(json.dumps(R, indent=1, default=str))
# 1. latest instruct models per org, with parameter counts
try:
    from huggingface_hub import HfApi
    api = HfApi(); R["models"] = {}
    for org in ["Qwen","mistralai","google","openai","deepseek-ai","meta-llama","zai-org","moonshotai","ibm-granite","microsoft","allenai","nvidia","LiquidAI","inclusionAI","baidu","tencent","swiss-ai","HuggingFaceTB"]:
        try:
            ms = list(api.list_models(author=org, sort="createdAt", direction=-1, limit=40, expand=["createdAt","safetensors","downloads","pipeline_tag"]))
            R["models"][org] = [{"id": m.id, "created": str(m.createdAt)[:10], "params": (m.safetensors.total if m.safetensors else None),
                                 "dl": m.downloads, "tag": m.pipeline_tag} for m in ms]
        except Exception as e:
            R["models"][org] = str(e)[:200]
    save()
except Exception as e:
    R["hf_error"] = str(e)[:500]; save()
# 2. vLLM install + tiny generation with TP=2
t = time.time()
p = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vllm"], capture_output=True, text=True, timeout=1500)
R["vllm_install_rc"] = p.returncode; R["vllm_install_tail"] = (p.stdout + p.stderr)[-3000:]; R["vllm_install_s"] = time.time() - t; save()
code = r'''
import json, time
from vllm import LLM, SamplingParams
t=time.time()
llm = LLM("Qwen/Qwen3-0.6B", tensor_parallel_size=2, dtype="half", max_model_len=4096, gpu_memory_utilization=0.85)
o = llm.chat([[{"role":"user","content":"Write a one-line Python hello world."}]], SamplingParams(max_tokens=64, temperature=0))
print("RESULT", json.dumps({"text": o[0].outputs[0].text, "s": time.time()-t}))
'''
p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=1500)
R["vllm_test_rc"] = p.returncode
R["vllm_test_out"] = [l for l in p.stdout.splitlines() if l.startswith("RESULT")]
R["vllm_test_tail"] = (p.stdout + p.stderr)[-4000:]
try:
    import importlib.metadata as md; R["versions"] = {k: md.version(k) for k in ["vllm","torch","transformers"]}
except Exception as e: R["versions"] = str(e)
R["total_s"] = time.time() - R["t0"]; save(); print(json.dumps({k: R[k] for k in R if k != "models"}, indent=1, default=str)[:6000])
