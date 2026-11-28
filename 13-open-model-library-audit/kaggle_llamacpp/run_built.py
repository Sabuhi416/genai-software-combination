# Experiment 13, run 3: generation with llama.cpp on Kaggle 2x T4.
# vLLM could not serve Gemma 4 (Triton kernel needs 96 KB shared memory, T4 has 64 KB) or the Qwen3.6/3.8
# hybrid-attention models (kernel JIT build fails on sm75), and gpt-oss MXFP4 needs sm80 in vLLM.
# llama.cpp supports sm75 for all of them. Same prompts, 20 samples per niche, temperature 0.8, top_p 0.95.
import json, os, re, subprocess, sys, time, shutil, threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

W = Path("/kaggle/working"); W.mkdir(exist_ok=True, parents=True)
MD = Path("/tmp/models"); MD.mkdir(exist_ok=True)
ST = {"t0": time.time(), "models": {}}
def save():
    (W / "status.json").write_text(json.dumps(ST, indent=1))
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
sys.path.insert(0, str(W))
from niches import NICHES, PROMPT_TMPL
N_SAMPLES, MAX_TOK = 20, 1800

# slug, candidate GGUF repos (explicit, then "SEARCH:" query), vintage, max_tokens, chat_template_kwargs
MODELS = [
  ("qwen3.6-27b", ["unsloth/Qwen3.6-27B-GGUF", "bartowski/Qwen_Qwen3.6-27B-GGUF", "SEARCH:Qwen3.6-27B GGUF"], "2026-04", MAX_TOK, {"enable_thinking": False}),
  ("gemma-4-31b-it", ["unsloth/gemma-4-31B-it-GGUF", "ggml-org/gemma-4-31B-it-GGUF", "bartowski/google_gemma-4-31B-it-GGUF", "SEARCH:gemma-4-31B-it GGUF"], "2026-04", MAX_TOK, {}),
  ("qwen3.8-27b", ["unsloth/Qwen3.8-27B-GGUF", "bartowski/Qwen_Qwen3.8-27B-GGUF", "SEARCH:Qwen3.8-27B GGUF"], "2026-08", MAX_TOK, {"enable_thinking": False}),
  ("gpt-oss-20b", ["ggml-org/gpt-oss-20b-GGUF", "unsloth/gpt-oss-20b-GGUF", "SEARCH:gpt-oss-20b GGUF"], "2025-08", 2400, {"reasoning_effort": "low"}),
]

# 1. build llama.cpp for sm75
t = time.time()
libcuda = subprocess.run("ls /usr/lib/x86_64-linux-gnu/libcuda.so* /usr/local/cuda/lib64/stubs/libcuda.so* "
                         "/usr/local/cuda/targets/x86_64-linux/lib/stubs/libcuda.so* /usr/local/nvidia/lib64/libcuda.so* 2>/dev/null",
                         shell=True, capture_output=True, text=True).stdout.split()
if not libcuda:
    libcuda = subprocess.run("find / -name 'libcuda.so*' -not -path '/proc/*' 2>/dev/null | head -5", shell=True,
                             capture_output=True, text=True).stdout.split()
ST["libcuda_found"] = libcuda; save()
drv = f"-DCUDA_cuda_driver_LIBRARY={libcuda[0]}" if libcuda else ""
b = subprocess.run("cd /tmp && rm -rf llama.cpp && git clone --depth 1 https://github.com/ggml-org/llama.cpp && cd llama.cpp && "
                   f"cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=75 -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF {drv} "
                   "> /tmp/cmake.log 2>&1 && cmake --build build --config Release -j 4 --target llama-server > /tmp/build.log 2>&1",
                   shell=True)
ST["build_rc"] = b.returncode; ST["build_s"] = time.time() - t
if b.returncode:
    ST["build_tail"] = (Path("/tmp/cmake.log").read_text()[-2000:] + Path("/tmp/build.log").read_text()[-3000:]) if Path("/tmp/build.log").exists() else Path("/tmp/cmake.log").read_text()[-3000:]
save()
SERVER = "/tmp/llama.cpp/build/bin/llama-server"
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "huggingface_hub", "requests"], check=False)
import requests
from huggingface_hub import hf_hub_download

def files_of(repo):
    r = requests.get(f"https://huggingface.co/api/models/{repo}", timeout=60)
    if r.status_code != 200:
        return None
    return [s["rfilename"] for s in r.json().get("siblings", [])]

def search(q):
    r = requests.get("https://huggingface.co/api/models", params={"search": q, "limit": "50"}, timeout=60)
    ids = [m["id"] for m in r.json()] if r.status_code == 200 else []
    out = []
    for i in ids[:20]:
        try:
            out.append((requests.get(f"https://huggingface.co/api/models/{i}", timeout=30).json().get("downloads", 0), i))
        except Exception:
            pass
    return [i for _, i in sorted(out, reverse=True)]

def pick(files):
    g = [f for f in files if f.endswith(".gguf") and "mmproj" not in f.lower()]
    for pat in ["Q4_K_M", "Q4_K_S", "IQ4_XS", "MXFP4", "mxfp4", "Q4_0", "Q4"]:
        c = [f for f in g if pat in f]
        if c:
            c.sort(key=len)
            return c[0]
    return g[0] if len(g) == 1 else None

def resolve(cands, rec):
    tried = []
    for c in cands:
        repos = search(c[7:]) if c.startswith("SEARCH:") else [c]
        for repo in repos[:6]:
            fl = files_of(repo)
            tried.append([repo, None if fl is None else len(fl)])
            if fl:
                f = pick(fl)
                if f:
                    rec["resolve_tried"] = tried
                    return repo, f, fl
    rec["resolve_tried"] = tried
    return None, None, None

def download(repo, f, fl):
    # split ggufs: "-00001-of-0000N.gguf"
    m = re.search(r"-(\d{5})-of-(\d{5})\.gguf$", f)
    parts = [f] if not m else [x for x in fl if x.startswith(f[:m.start()]) and x.endswith(".gguf")]
    paths = [hf_hub_download(repo, p, local_dir=str(MD)) for p in sorted(parts)]
    return paths[0]

def run_model(slug, cands, vintage, max_tok, ctk):
    rec = {"vintage": vintage, "attempts": []}; ST["models"][slug] = rec; save()
    repo, f, fl = resolve(cands, rec)
    if not repo:
        rec["err"] = "no GGUF repo found"; save(); return
    rec["repo"], rec["file"] = repo, f; save()
    t = time.time()
    try:
        path = download(repo, f, fl)
    except Exception as e:
        rec["err"] = f"download: {e!r}"[:500]; save(); return
    rec["download_s"] = time.time() - t; save()
    for np_, ctxslot in [(8, max_tok + 400), (4, max_tok + 400)]:
        log = open(f"/tmp/server_{slug}.log", "w")
        cmd = [SERVER, "-m", path, "--jinja", "-ngl", "999", "-c", str(np_ * ctxslot), "-np", str(np_),
               "-fa", "on", "--port", "8080", "--host", "127.0.0.1", "--no-webui"]
        srv = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
        ok = False
        for _ in range(600):
            time.sleep(2)
            if srv.poll() is not None:
                break
            try:
                if requests.get("http://127.0.0.1:8080/health", timeout=5).status_code == 200:
                    ok = True; break
            except Exception:
                pass
        att = {"parallel": np_, "ctx": np_ * ctxslot, "server_ok": ok}
        rec["attempts"].append(att); save()
        if not ok:
            srv.kill(); log.close(); att["server_tail"] = Path(f"/tmp/server_{slug}.log").read_text()[-3000:]; save(); continue
        jobs = [(niche, i) for niche in NICHES for i in range(N_SAMPLES)]
        out = W / f"gen_{slug}.jsonl"; lock = threading.Lock(); done = [0]; errs = []
        fh = open(out, "w")
        def one(job):
            niche, i = job
            body = {"messages": [{"role": "user", "content": PROMPT_TMPL.format(task=NICHES[niche]["task"])}],
                    "temperature": 0.8, "top_p": 0.95, "max_tokens": max_tok, "seed": i}
            if ctk:
                body["chat_template_kwargs"] = ctk
            for k in range(3):
                try:
                    r = requests.post("http://127.0.0.1:8080/v1/chat/completions", json=body, timeout=3600).json()
                    ch = r["choices"][0]; msg = ch["message"]
                    rowd = {"model": slug, "repo": f"{repo}/{f}", "niche": niche, "i": i, "text": msg.get("content") or "",
                            "reasoning_chars": len(msg.get("reasoning_content") or ""),
                            "n_tokens": r.get("usage", {}).get("completion_tokens"), "finish": ch.get("finish_reason")}
                    with lock:
                        fh.write(json.dumps(rowd) + "\n"); fh.flush(); done[0] += 1
                        if done[0] % 20 == 0:
                            att["done"] = done[0]; att["elapsed_s"] = time.time() - t0; save()
                    return
                except Exception as e:
                    err = repr(e)[:300]
            errs.append(err)
        t0 = time.time()
        with ThreadPoolExecutor(np_) as ex:
            list(ex.map(one, jobs))
        fh.close()
        att.update({"done": done[0], "errors": len(errs), "error_examples": errs[:3], "gen_s": time.time() - t0})
        try:
            att["timings_tail"] = Path(f"/tmp/server_{slug}.log").read_text()[-800:]
        except Exception:
            pass
        srv.terminate(); srv.wait(timeout=60); log.close(); save()
        if done[0] > 0:
            break
    shutil.rmtree(MD, ignore_errors=True); MD.mkdir(exist_ok=True)
    shutil.rmtree(os.path.expanduser("~/.cache/huggingface/hub"), ignore_errors=True)

if ST["build_rc"] == 0:
    for spec in MODELS:
        try:
            run_model(*spec)
        except Exception as e:
            ST["models"].setdefault(spec[0], {})["fatal"] = repr(e)[:800]; save()
ST["total_s"] = time.time() - ST["t0"]; save()
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("attempts",)} for k, v in ST["models"].items()}, indent=1))
