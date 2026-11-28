# Experiment 13 main run on Kaggle (2x T4): library choices of open-weight LLMs on 14 project prompts.
# Each model runs in its own subprocess; a failure is logged and the next model is tried.
import json, os, subprocess, sys, time, shutil
from pathlib import Path
W = Path("/kaggle/working"); STATUS = W / "status.json"; ST = {"t0": time.time(), "models": {}}
def save(): STATUS.write_text(json.dumps(ST, indent=1, default=str))
HERE = Path(__file__).resolve().parent if "__file__" in globals() else Path(".")
NICHES_SRC = r'''"""Niche definitions shared by the Kaggle generation script and the local analysis (experiment 13).
Prompts never name a library. `alts` are the PyPI competitors observable in the field (canonical names);
`stdlib` are standard-library alternatives (observable only in model output)."""

PROMPT_TMPL = ("Write the complete initial code for a new Python project: {task} "
               "Include a requirements.txt listing every third-party package the code uses. "
               "Reply with the files only.")

NICHES = {
    "http_client": {"task": "a module that fetches JSON from a REST API with retries and timeouts.",
                    "alts": ["requests", "httpx", "aiohttp", "urllib3", "niquests", "tenacity"], "stdlib": ["urllib"]},
    "cli": {"task": "a command-line tool with subcommands and options for managing a to-do list.",
            "alts": ["click", "typer", "fire", "docopt", "cyclopts"], "stdlib": ["argparse"]},
    "terminal_output": {"task": "a script that processes a folder of files and shows colored status messages and a progress bar in the terminal.",
                        "alts": ["rich", "colorama", "tqdm", "termcolor", "alive-progress", "click"], "stdlib": []},
    "validation": {"task": "data models with validation for user records loaded from JSON input.",
                   "alts": ["pydantic", "attrs", "marshmallow", "msgspec", "cerberus", "jsonschema"], "stdlib": ["dataclasses"]},
    "settings": {"task": "loading application configuration from environment variables and a .env file.",
                 "alts": ["python-dotenv", "pydantic-settings", "environs", "python-decouple", "dynaconf", "pyyaml"], "stdlib": ["os"]},
    "webserver": {"task": "a small REST API backend for a bookstore with endpoints to list, create and delete books.",
                  "alts": ["flask", "fastapi", "django", "aiohttp", "starlette", "litestar", "sanic", "bottle", "tornado"], "stdlib": []},
    "scraper": {"task": "a web scraper that extracts article titles and links from a news website.",
                "alts": ["beautifulsoup4", "lxml", "scrapy", "selenium", "playwright", "parsel"], "stdlib": []},
    "orm": {"task": "persisting and querying users and their orders in a relational database.",
            "alts": ["sqlalchemy", "sqlmodel", "peewee", "django", "psycopg2", "psycopg2-binary", "psycopg", "tortoise-orm", "pony"], "stdlib": ["sqlite3"]},
    "dataframe": {"task": "loading a CSV of sales records, computing monthly totals per region, and saving the result.",
                  "alts": ["pandas", "polars", "duckdb", "pyarrow"], "stdlib": ["csv"]},
    "plotting": {"task": "plotting a time series of daily temperatures with a trend line and saving it as an image.",
                 "alts": ["matplotlib", "plotly", "seaborn", "bokeh", "altair"], "stdlib": []},
    "deep_learning": {"task": "training an image classifier on a folder of labelled images.",
                      "alts": ["torch", "tensorflow", "keras", "jax", "flax"], "stdlib": []},
    "task_queue": {"task": "running background jobs that process uploaded files asynchronously across worker processes.",
                   "alts": ["celery", "rq", "dramatiq", "ray", "dask", "huey", "arq"], "stdlib": ["multiprocessing", "concurrent"]},
    "testing": {"task": "a date-parsing function together with its test suite.",
                "alts": ["pytest", "hypothesis", "nose2", "freezegun", "python-dateutil"], "stdlib": ["unittest"]},
    "logging": {"task": "a small HTTP-free service worker that logs structured events to stdout and a file.",
                "alts": ["structlog", "loguru", "python-json-logger"], "stdlib": ["logging"]},
}

# import name -> PyPI canonical name (only where they differ)
IMPORT2PYPI = {"bs4": "beautifulsoup4", "dotenv": "python-dotenv", "pydantic_settings": "pydantic-settings",
               "yaml": "pyyaml", "dateutil": "python-dateutil", "sklearn": "scikit-learn", "PIL": "pillow",
               "cv2": "opencv-python", "decouple": "python-decouple", "pythonjsonlogger": "python-json-logger",
               "alive_progress": "alive-progress", "tortoise": "tortoise-orm", "jose": "python-jose",
               "multipart": "python-multipart", "jwt": "pyjwt", "attr": "attrs", "google": None,
               "psycopg2": "psycopg2", "pony": "pony", "flask_sqlalchemy": "flask-sqlalchemy",
               "flask_cors": "flask-cors", "flask_restful": "flask-restful", "rest_framework": "djangorestframework",
               "niquests": "niquests", "torchvision": "torchvision"}

NEW_STACK = {"pydantic", "httpx", "rich", "typer", "fastapi", "python-dotenv", "pydantic-settings"}
'''
(W / "niches.py").write_text(NICHES_SRC)
N_SAMPLES, MAX_TOK = 20, 1800
# (slug, candidate repos in order, vintage, extra llm kwargs). "SEARCH:<q>" = find an AWQ/GPTQ repo for q on the Hub.
MODELS = [  # run 2 (2026-11-19): retry the models that failed in run 1 with fixes
  ("gemma-4-31b-it", ["google/gemma-4-31B-it-qat-w4a16-ct", "cyankiwi/gemma-4-31B-it-AWQ-4bit"], "2026-04", {"max_model_len": 2304, "gpu_memory_utilization": 0.93}),
  ("qwen3.6-27b", ["cyankiwi/Qwen3.6-27B-AWQ-INT4", "SEARCH:Qwen3.6-27B"], "2026-04", {"max_model_len": 2304}),
  ("qwen3.8-27b", ["SEARCH:Qwen3.8-27B"], "2026-08", {"max_model_len": 2304}),
]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vllm"], check=False)
ST["pip_done_s"] = time.time() - ST["t0"]; save()
import requests
def search(q):
    r = requests.get("https://huggingface.co/api/models", params={"search": q, "limit": "100"}, timeout=60)
    ids = [m["id"] for m in r.json()] if r.status_code == 200 else []
    good = [i for i in ids if any(k in i.lower() for k in ["awq", "gptq"]) and "int8" not in i.lower() and "8bit" not in i.lower()]
    info = []
    for i in good[:25]:
        try:
            j = requests.get(f"https://huggingface.co/api/models/{i}", timeout=30).json(); info.append((j.get("downloads", 0), i))
        except Exception:
            pass
    return [i for _, i in sorted(info, reverse=True)], ids[:30]
WORKER = r'''
import json, sys, time
def main():
    from vllm import LLM, SamplingParams
    sys.path.insert(0, "/kaggle/working")
    from niches import NICHES, PROMPT_TMPL
    slug, repo, n, max_tok, out, extra = sys.argv[1:7]
    n, max_tok = int(n), int(max_tok)
    t = time.time()
    kw = dict(tensor_parallel_size=2, dtype="half", max_model_len=4096, gpu_memory_utilization=0.90, enforce_eager=False, trust_remote_code=True)
    kw.update(json.loads(extra))
    max_tok = min(max_tok, kw["max_model_len"] - 200)
    llm = LLM(repo, **kw)
    print("LOADED", time.time() - t, flush=True)
    msgs, keys = [], []
    for niche, cfg in NICHES.items():
        msgs.append([{"role": "user", "content": PROMPT_TMPL.format(task=cfg["task"])}]); keys.append(niche)
    sp = SamplingParams(n=n, temperature=0.8, top_p=0.95, max_tokens=max_tok, seed=0)
    try:
        outs = llm.chat(msgs, sp, chat_template_kwargs={"enable_thinking": False})
    except Exception as e:
        print("CHAT_KW_FAIL", str(e)[:200], flush=True)
        outs = llm.chat(msgs, sp)
    with open(out, "w") as f:
        for niche, o in zip(keys, outs):
            for i, c in enumerate(o.outputs):
                f.write(json.dumps({"model": slug, "repo": repo, "niche": niche, "i": i, "text": c.text,
                                    "n_tokens": len(c.token_ids), "finish": c.finish_reason}) + "\n")
    print("DONE", time.time() - t, flush=True)
if __name__ == "__main__":
    main()
'''
(W / "worker.py").write_text(WORKER)
for slug, cands, vintage, extra in MODELS:
    rec = {"vintage": vintage, "attempts": []}; ST["models"][slug] = rec; save()
    repos = []
    for c in cands:
        if c.startswith("SEARCH:"):
            found, raw = search(c[7:]); rec["search_found"] = found[:8]; rec["search_raw"] = raw[:15]; repos += found[:3]
        else:
            repos.append(c)
    for repo in repos:
        t = time.time()
        out = W / f"gen_{slug.split(' ')[0]}.jsonl"
        try:
            p = subprocess.run([sys.executable, str(W / "worker.py"), slug, repo, str(N_SAMPLES), str(MAX_TOK), str(out), json.dumps(extra)],
                               capture_output=True, text=True, timeout=3 * 3600)
            ok = p.returncode == 0 and out.exists() and out.stat().st_size > 0
            rec["attempts"].append({"repo": repo, "rc": p.returncode, "ok": ok, "s": time.time() - t,
                                    "tail": (p.stdout[-1500:] + "\n---\n" + p.stderr[-3000:]), "err_lines": [l[:400] for l in (p.stdout + p.stderr).splitlines() if "Error" in l][-12:] if not ok else p.stdout[-300:]})
        except subprocess.TimeoutExpired:
            ok = False; rec["attempts"].append({"repo": repo, "ok": False, "err": "timeout"})
        shutil.rmtree(os.path.expanduser("~/.cache/huggingface/hub"), ignore_errors=True)
        save()
        if ok:
            rec["used"] = repo; break
ST["total_s"] = time.time() - ST["t0"]; save()
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "attempts"} for k, v in ST["models"].items()}, indent=1))
