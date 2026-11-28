# Kaggle kernel: sample chat completions from one open-weight GGUF model with llama.cpp on 2x Tesla T4.
# The launcher (harness.py) replaces __JOB__ with a JSON job: model spec, prompts, sampling and server settings.
# Output: /kaggle/working/gen_<slug>.jsonl (one line per sample) and status.json (progress, timings, errors).
import json, os, re, shutil, subprocess, sys, tarfile, threading, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

JOB = json.loads(r'''__JOB__''')
W = Path("/kaggle/working"); MD = Path("/tmp/models"); MD.mkdir(exist_ok=True)
M = JOB["model"]; S = JOB["server"]; SAMP = JOB["sampling"]; SLUG = M["slug"]
ST = {"t0": time.time(), "slug": SLUG, "phase": "start"}
def save():
    (W / "status.json").write_text(json.dumps(ST, indent=1, default=str))
def log(msg):
    print(f"[{time.time() - ST['t0']:7.0f}s] {msg}", flush=True)
save()

# 1. llama-server: prebuilt tarball from the build kernel if attached, else compile (~35 min)
ST["phase"] = "server_binary"; save()
tars = list(Path("/kaggle/input").rglob("llamacpp-bin.tar.gz")) if Path("/kaggle/input").exists() else []
BIN = Path("/tmp/llama/bin")
if tars:
    Path("/tmp/llama").mkdir(exist_ok=True)
    with tarfile.open(tars[0]) as t:
        t.extractall("/tmp/llama")
    ST["binary"] = f"prebuilt: {tars[0]}"
else:
    libcuda = subprocess.run("ls /usr/local/nvidia/lib64/libcuda.so /usr/lib/x86_64-linux-gnu/libcuda.so 2>/dev/null",
                             shell=True, capture_output=True, text=True).stdout.split()
    drv = f"-DCUDA_cuda_driver_LIBRARY={libcuda[0]}" if libcuda else ""
    r = subprocess.run("cd /tmp && git clone --depth 1 https://github.com/ggml-org/llama.cpp && cd llama.cpp && "
                       f"cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=75 -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF {drv} "
                       "> /tmp/cmake.log 2>&1 && cmake --build build -j 4 --target llama-server > /tmp/build.log 2>&1", shell=True)
    if r.returncode:
        ST["fatal"] = "llama.cpp build failed: " + Path("/tmp/build.log" if Path("/tmp/build.log").exists() else "/tmp/cmake.log").read_text()[-2000:]
        save(); sys.exit(1)
    BIN = Path("/tmp/llama.cpp/build/bin"); ST["binary"] = "compiled in this kernel"
SERVER = str(BIN / "llama-server")
os.chmod(SERVER, 0o755)
ENV = dict(os.environ, LD_LIBRARY_PATH=f"{BIN}:{os.environ.get('LD_LIBRARY_PATH', '')}")
ST["binary_ready_s"] = time.time() - ST["t0"]; log(f"llama-server ready ({ST['binary']})"); save()

# 2. resolve and download the GGUF
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "huggingface_hub", "requests"], check=False)
import requests
from huggingface_hub import hf_hub_download
ST["phase"] = "download"; save()

def files_of(repo):
    r = requests.get(f"https://huggingface.co/api/models/{repo}", timeout=60)
    return [s["rfilename"] for s in r.json().get("siblings", [])] if r.status_code == 200 else None

def search(q):
    r = requests.get("https://huggingface.co/api/models", params={"search": q, "limit": "30"}, timeout=60)
    return [m["id"] for m in r.json()] if r.status_code == 200 else []

def pick(files, prefs):
    g = [f for f in files if f.endswith(".gguf") and "mmproj" not in f.lower()]
    for pat in prefs:
        c = sorted([f for f in g if pat.lower() in f.lower()], key=len)
        if c:
            return c[0]
    return g[0] if len(g) == 1 else None

repo = fname = flist = None; tried = []
for cand in M["repos"]:
    for rp in (search(cand[7:])[:6] if cand.startswith("SEARCH:") else [cand]):
        fl = files_of(rp); tried.append([rp, None if fl is None else len(fl)])
        f = pick(fl, M.get("quant", ["Q4_K_M", "MXFP4", "Q4_K_S", "IQ4_XS", "Q4_0"])) if fl else None
        if f:
            repo, fname, flist = rp, f, fl; break
    if repo:
        break
ST["resolve_tried"] = tried
if not repo:
    ST["fatal"] = "no matching GGUF file found"; save(); sys.exit(1)
m = re.search(r"-(\d{5})-of-(\d{5})\.gguf$", fname)
parts = [fname] if not m else sorted(x for x in flist if x.startswith(fname[:m.start()]) and x.endswith(".gguf"))
t = time.time()
paths = [hf_hub_download(repo, p, local_dir=str(MD)) for p in parts]
size_gb = sum(Path(p).stat().st_size for p in paths) / 1e9
ST.update(repo=repo, file=fname, size_gb=round(size_gb, 2), download_s=time.time() - t); log(f"downloaded {repo}/{fname} {size_gb:.1f} GB"); save()

# 3. start servers: one copy per GPU when the weights fit on one T4, else one copy split across both
ST["phase"] = "server_start"; save()
max_tok = SAMP["max_tokens"]
ctx_slot = max_tok + S.get("prompt_tokens", 400)
per_gpu = S.get("one_copy_per_gpu", "auto")
two = (per_gpu is True) or (per_gpu == "auto" and size_gb <= S.get("per_gpu_max_gb", 12.5))

def start(port, gpus, np_):
    cmd = [SERVER, "-m", paths[0], "--jinja", "-ngl", "999", "-np", str(np_), "-c", str(np_ * ctx_slot),
           "-fa", "on", "--cache-type-k", S.get("kv_type", "q8_0"), "--cache-type-v", S.get("kv_type", "q8_0"),
           "--port", str(port), "--host", "127.0.0.1", "--no-webui"] + S.get("extra_args", [])
    env = dict(ENV, CUDA_VISIBLE_DEVICES=gpus)
    lf = open(f"/tmp/server_{port}.log", "w")
    p = subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT, env=env)
    for _ in range(900):
        time.sleep(2)
        if p.poll() is not None:
            break
        try:
            if requests.get(f"http://127.0.0.1:{port}/health", timeout=5).status_code == 200:
                return p
        except Exception:
            pass
    p.kill(); return None

layouts = ([("0", 8080), ("1", 8081)] if two else []) + [("0,1", 8080)]
servers = []; np_ = S.get("parallel", 16); attempts = []
for layout in ([layouts[:2], [layouts[-1]]] if two else [[layouts[-1]]]):
    n = np_
    while n >= 4 and not servers:
        procs = [(start(port, g, n), port) for g, port in layout]
        ok = all(p for p, _ in procs)
        attempts.append({"gpus": [g for g, _ in layout], "parallel": n, "ok": ok})
        if ok:
            servers = [(p, port, n) for p, port in procs]; break
        for p, _ in procs:
            if p: p.kill()
        attempts[-1]["log_tail"] = Path(f"/tmp/server_{layout[0][1]}.log").read_text()[-1500:]
        n //= 2
    if servers:
        break
ST["server_attempts"] = attempts
if not servers:
    ST["fatal"] = "llama-server did not start"; save(); sys.exit(1)
ST["layout"] = [{"port": port, "parallel": n} for _, port, n in servers]; log(f"servers up: {ST['layout']}"); save()

# 4. generate
ST["phase"] = "generate"; save()
jobs = [(p, i) for p in JOB["prompts"] for i in range(p.get("n", JOB["n_samples"]))]
slots = [port for _, port, n in servers for _ in range(n)]
out = W / f"gen_{SLUG}.jsonl"; fh = open(out, "w"); lock = threading.Lock()
done = [0]; toks = [0]; errs = []; t0 = time.time()

def one(k_job):
    k, (p, i) = k_job
    port = slots[k % len(slots)]
    body = {"messages": p["messages"], "max_tokens": max_tok, "seed": i,
            **{k2: v for k2, v in SAMP.items() if k2 != "max_tokens"}}
    if M.get("chat_template_kwargs"):
        body["chat_template_kwargs"] = M["chat_template_kwargs"]
    err = None
    for _ in range(3):
        try:
            r = requests.post(f"http://127.0.0.1:{port}/v1/chat/completions", json=body, timeout=3600).json()
            ch = r["choices"][0]; msg = ch["message"]
            row = {"model": SLUG, "repo": f"{repo}/{fname}", "id": p["id"], "i": i, "text": msg.get("content") or "",
                   "reasoning_chars": len(msg.get("reasoning_content") or ""),
                   "n_tokens": r.get("usage", {}).get("completion_tokens"), "finish": ch.get("finish_reason"),
                   **{k2: v for k2, v in p.items() if k2 not in ("messages", "id", "n")}}
            with lock:
                fh.write(json.dumps(row) + "\n"); fh.flush()
                done[0] += 1; toks[0] += row["n_tokens"] or 0
                if done[0] % 20 == 0 or done[0] == len(jobs):
                    el = time.time() - t0
                    ST.update(done=done[0], total=len(jobs), gen_s=el, tokens=toks[0], tok_per_s=toks[0] / el)
                    save(); log(f"{done[0]}/{len(jobs)} done, {toks[0] / el:.1f} tok/s aggregate")
            return
        except Exception as e:
            err = repr(e)[:300]
    errs.append(err)

with ThreadPoolExecutor(len(slots)) as ex:
    list(ex.map(one, enumerate(jobs)))
fh.close()
el = time.time() - t0
ST.update(phase="done", done=done[0], total=len(jobs), errors=len(errs), error_examples=errs[:3], gen_s=el,
          tokens=toks[0], tok_per_s=toks[0] / max(el, 1e-9), total_s=time.time() - ST["t0"])
for p, port, _ in servers:
    p.terminate()
save(); log(f"finished: {done[0]}/{len(jobs)}, {len(errs)} errors, {toks[0] / el:.1f} tok/s")
