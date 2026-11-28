#!/usr/bin/env python3
"""Run open-weight LLMs on Kaggle's free 2x T4 GPUs with llama.cpp, one Kaggle session per model.

  python harness.py build                      # once: compile llama.cpp on Kaggle (~35 min), reused by every run
  python harness.py run    run.json            # push one generation kernel per model
  python harness.py status run.json            # one line per model
  python harness.py wait   run.json            # block until all kernels finish (polls every 2 min)
  python harness.py fetch  run.json OUT_DIR    # download outputs: OUT_DIR/<slug>/gen_<slug>.jsonl, status.json

run.json (paths relative to run.json):
  {"name": "libaudit",                      # kernel slugs become <name>-<model slug>
   "prompts": "prompts.jsonl",              # lines: {"id": ..., "messages": [...], "n": 20 (optional), ...extra fields}
   "n_samples": 20,
   "sampling": {"temperature": 0.8, "top_p": 0.95, "max_tokens": 1800},
   "server": {"parallel": 16, "kv_type": "q8_0", "one_copy_per_gpu": "auto", "per_gpu_max_gb": 12.5},
   "models": [{"slug": "qwen3.6-27b", "repos": ["unsloth/Qwen3.6-27B-GGUF", "SEARCH:Qwen3.6-27B GGUF"],
               "quant": ["Q4_K_M"], "chat_template_kwargs": {"enable_thinking": false},
               "sampling": {"max_tokens": 2400}, "server": {...}}]}   # per-model overrides optional

Credentials: ~/.kaggle/kaggle.json, or KAGGLE_USERNAME + KAGGLE_KEY, or KAGGLE_API_TOKEN (+ KAGGLE_USERNAME or
--owner). Needs network access to www.kaggle.com, api.kaggle.com, storage.googleapis.com, www.kaggleusercontent.com.
"""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD_SLUG = "llamacpp-t4-build"


def owner():
    for i, a in enumerate(sys.argv):
        if a == "--owner":
            return sys.argv[i + 1]
    if os.environ.get("KAGGLE_USERNAME"):
        return os.environ["KAGGLE_USERNAME"]
    f = Path(os.environ.get("KAGGLE_CONFIG_DIR", Path.home() / ".kaggle")) / "kaggle.json"
    if f.exists():
        return json.loads(f.read_text())["username"]
    sys.exit("Kaggle username unknown: set KAGGLE_USERNAME, pass --owner, or provide ~/.kaggle/kaggle.json")


def kaggle(*args, check=True):
    p = subprocess.run(["kaggle", *args], capture_output=True, text=True)
    if check and p.returncode:
        sys.exit(f"kaggle {' '.join(args)} failed:\n{p.stdout}{p.stderr}")
    return p.stdout + p.stderr


def slugify(s):
    return re.sub(r"[^a-z0-9-]+", "-", s.lower()).strip("-")[:50]


def push(work, slug, code, gpu=True, sources=()):
    work.mkdir(parents=True, exist_ok=True)
    (work / "kernel.py").write_text(code)
    meta = {"id": f"{owner()}/{slug}", "title": slug, "code_file": "kernel.py", "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": gpu, "enable_tpu": False,
            "enable_internet": True, "machine_shape": "NvidiaTeslaT4" if gpu else None,
            "dataset_sources": [], "kernel_sources": list(sources), "competition_sources": [], "model_sources": []}
    (work / "kernel-metadata.json").write_text(json.dumps({k: v for k, v in meta.items() if v is not None}))
    return kaggle("kernels", "push", "-p", str(work)).strip().splitlines()[-1]


def check_auth():
    out = kaggle("kernels", "list", "--mine", "--page-size", "1", check=False)
    if "Authentication" in out or "401" in out or "Unauthorized" in out:
        sys.exit("Kaggle rejected the credentials (missing, revoked or mistyped key). Set KAGGLE_USERNAME + KAGGLE_KEY, "
                 "or KAGGLE_API_TOKEN, or ~/.kaggle/kaggle.json; a newly generated key revokes the previous one.")


def status(slug):
    out = kaggle("kernels", "status", f"{owner()}/{slug}", check=False)
    m = re.search(r'status "?(?:KernelWorkerStatus\.)?([A-Z_]+)', out)
    return m.group(1) if m else out.strip()[-120:]


def load(cfg_path):
    cfg_path = Path(cfg_path).resolve()
    cfg = json.loads(cfg_path.read_text())
    cfg["_dir"] = cfg_path.parent
    return cfg


def kernels(cfg):
    return [(m["slug"], slugify(f"{cfg['name']}-{m['slug']}")) for m in cfg["models"]]


def cmd_build():
    check_auth()
    work = Path(os.environ.get("TMPDIR", "/tmp")) / "kaggle-harness" / BUILD_SLUG
    print(push(work, BUILD_SLUG, (HERE / "kernel_build.py").read_text()))
    print(f"Build kernel {owner()}/{BUILD_SLUG} pushed. Check: python harness.py status-build")


def cmd_run(cfg_path):
    check_auth()
    cfg = load(cfg_path)
    prompts = [json.loads(l) for l in (cfg["_dir"] / cfg["prompts"]).read_text().splitlines() if l.strip()]
    if status(BUILD_SLUG) != "COMPLETE":
        print(f"warning: build kernel {BUILD_SLUG} is not COMPLETE ({status(BUILD_SLUG)}); "
              "each run kernel will compile llama.cpp itself (~35 min extra)")
    tmpl = (HERE / "kernel_gen.py").read_text()
    for m in cfg["models"]:
        job = {"model": m, "prompts": prompts, "n_samples": cfg.get("n_samples", 20),
               "sampling": {**cfg.get("sampling", {}), **m.get("sampling", {})},
               "server": {**cfg.get("server", {}), **m.get("server", {})}}
        code = render(job, tmpl)
        slug = slugify(f"{cfg['name']}-{m['slug']}")
        work = Path(os.environ.get("TMPDIR", "/tmp")) / "kaggle-harness" / slug
        print(m["slug"], "->", push(work, slug, code, sources=[f"{owner()}/{BUILD_SLUG}"]))


def render(job, tmpl=None):
    """Insert a job into the generation kernel template. The JSON sits inside r'''...''', so escape any '''."""
    tmpl = tmpl or (HERE / "kernel_gen.py").read_text()
    job["sampling"].setdefault("max_tokens", 1800)
    return tmpl.replace("__JOB__", json.dumps(job).replace("'''", "\\u0027\\u0027\\u0027"))


def cmd_status(cfg_path):
    check_auth()
    for model, slug in kernels(load(cfg_path)):
        print(f"{model:30s} {owner()}/{slug:40s} {status(slug)}")


def cmd_wait(cfg_path, poll=120):
    ks = kernels(load(cfg_path))
    while True:
        st = {m: status(s) for m, s in ks}
        if all(v not in ("RUNNING", "QUEUED") for v in st.values()):
            print(json.dumps(st, indent=1)); return
        time.sleep(poll)


def cmd_fetch(cfg_path, out_dir):
    out_dir = Path(out_dir)
    for model, slug in kernels(load(cfg_path)):
        d = out_dir / model
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        kaggle("kernels", "output", f"{owner()}/{slug}", "-p", str(d), check=False)
        stf = d / "status.json"
        s = json.loads(stf.read_text()) if stf.exists() else {}
        print(f"{model:30s} done={s.get('done')}/{s.get('total')} tok/s={s.get('tok_per_s', 0):.1f} "
              f"errors={s.get('errors')} fatal={s.get('fatal', '')[:80]}")


if __name__ == "__main__":
    a = [x for i, x in enumerate(sys.argv[1:], 1) if x != "--owner" and sys.argv[i - 1] != "--owner"]
    if not a:
        sys.exit(__doc__)
    c = a[0]
    if c == "build":
        cmd_build()
    elif c == "status-build":
        print(status(BUILD_SLUG))
    elif c == "run":
        cmd_run(a[1])
    elif c == "status":
        cmd_status(a[1])
    elif c == "wait":
        cmd_wait(a[1])
    elif c == "fetch":
        cmd_fetch(a[1], a[2])
    else:
        sys.exit(__doc__)
