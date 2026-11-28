
import json, sys, time
from vllm import LLM, SamplingParams
sys.path.insert(0, "/kaggle/working")
from niches import NICHES, PROMPT_TMPL
slug, repo, n, max_tok, out = sys.argv[1:6]
n, max_tok = int(n), int(max_tok)
t = time.time()
kw = dict(tensor_parallel_size=2, dtype="half", max_model_len=4096, gpu_memory_utilization=0.90, enforce_eager=False, trust_remote_code=True)
llm = LLM(repo, **kw)
print("LOADED", time.time() - t, flush=True)
msgs, keys = [], []
for niche, cfg in NICHES.items():
    msgs.append([{"role": "user", "content": PROMPT_TMPL.format(task=cfg["task"])}]); keys.append(niche)
sp = SamplingParams(n=n, temperature=0.8, top_p=0.95, max_tokens=max_tok, seed=0)
ctk = {"enable_thinking": False}
try:
    outs = llm.chat(msgs, sp, chat_template_kwargs=ctk)
except Exception as e:
    print("CHAT_KW_FAIL", str(e)[:200], flush=True)
    outs = llm.chat(msgs, sp)
with open(out, "w") as f:
    for niche, o in zip(keys, outs):
        for i, c in enumerate(o.outputs):
            f.write(json.dumps({"model": slug, "repo": repo, "niche": niche, "i": i, "text": c.text,
                                "n_tokens": len(c.token_ids), "finish": c.finish_reason}) + "\n")
print("DONE", time.time() - t, flush=True)
