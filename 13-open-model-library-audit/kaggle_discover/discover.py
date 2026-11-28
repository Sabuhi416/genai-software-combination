# CPU-only: list recent text models on Hugging Face (plain HTTP) with parameter counts.
import json, requests
R = {"probe": [], "orgs": {}, "search": {}}
B = "https://huggingface.co/api/models"
variants = [{"sort": "createdAt", "direction": "-1"}, {"sort": "createdAt"}, {"sort": "lastModified", "direction": "-1"}, {}]
def get(params):
    for v in variants:
        p = dict(params, **v, limit="80")
        r = requests.get(B, params=p, timeout=60)
        R["probe"].append([str(p)[:160], r.status_code, r.text[:200] if r.status_code != 200 else ""])
        if r.status_code == 200:
            return r.json(), v
    return None, None
def sizes(ids):
    out = {}
    for i in ids:
        try:
            j = requests.get(f"{B}/{i}", params={"expand[]": ["safetensors", "createdAt", "downloads", "pipeline_tag"]}, timeout=60).json()
            out[i] = {"params": (j.get("safetensors") or {}).get("total"), "created": str(j.get("createdAt"))[:10],
                      "dl": j.get("downloads"), "tag": j.get("pipeline_tag")}
        except Exception as e:
            out[i] = {"err": str(e)[:100]}
    return out
for org in ["Qwen","mistralai","google","openai","deepseek-ai","meta-llama","facebook","zai-org","moonshotai","ibm-granite","microsoft","allenai","nvidia","NousResearch","JetBrains","swiss-ai","HuggingFaceTB"]:
    js, v = get({"author": org})
    if js is None:
        R["orgs"][org] = "ERR"; continue
    ids = [m["id"] for m in js][:40]
    R["orgs"][org] = {"sort": v, "models": sizes(ids)}
for q in ["Qwen3.8", "Glimmer", "Devstral", "gpt-oss", "gemma", "Coder-30B", "AWQ"]:
    js, v = get({"search": q})
    R["search"][q] = [m["id"] for m in js][:60] if js else "ERR"
open("/kaggle/working/discover.json", "w").write(json.dumps(R, indent=1)); print("done")
