"""Local checks (no GPU, no network): python tests/local_test.py
Covers: syntax of all scripts, slugs, owner lookup, job rendering into the kernel (quotes, backslashes, unicode,
multi-turn), GGUF file choice and split-file detection, and the server-layout decision."""
import ast, json, os, re, sys, tempfile
from pathlib import Path

H = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(H))
import harness

fails = []
def check(name, cond, info=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  ({info})" if info and not cond else ""))
    if not cond:
        fails.append(name)

# 1. every script parses
for f in ["harness.py", "kernel_gen.py", "kernel_build.py"]:
    try:
        ast.parse((H / f).read_text()); check(f"syntax {f}", True)
    except SyntaxError as e:
        check(f"syntax {f}", False, e)

# 2. slugs are valid Kaggle slugs
for raw, want in [("libaudit-qwen3.6-27b", "libaudit-qwen3-6-27b"), ("A B/C", "a-b-c")]:
    check(f"slugify {raw!r}", harness.slugify(raw) == want, harness.slugify(raw))
check("slug length <= 50", len(harness.slugify("x" * 80)) <= 50)

# 3. owner lookup: --owner, then KAGGLE_USERNAME, then kaggle.json
argv, env = sys.argv[:], dict(os.environ)
try:
    sys.argv = ["harness.py", "status", "x", "--owner", "flaguser"]; check("owner from --owner", harness.owner() == "flaguser")
    sys.argv = ["harness.py"]; os.environ["KAGGLE_USERNAME"] = "envuser"; check("owner from env", harness.owner() == "envuser")
    del os.environ["KAGGLE_USERNAME"]
    with tempfile.TemporaryDirectory() as d:
        Path(d, "kaggle.json").write_text(json.dumps({"username": "fileuser", "key": "dummy"}))
        os.environ["KAGGLE_CONFIG_DIR"] = d; check("owner from kaggle.json", harness.owner() == "fileuser")
finally:
    sys.argv = argv; os.environ.clear(); os.environ.update(env)

# 4. rendering: the job read back inside the kernel must equal the job sent
tricky = "triple ''' single ' double \" backslash \\ \\n literal, newline\nunicode Здравствуйте 你好 ✓ emoji 🚀 r'''x'''"
job = {"model": {"slug": "m", "repos": ["a/b"]}, "n_samples": 2, "server": {}, "sampling": {"temperature": 0.8},
       "prompts": [{"id": "t", "messages": [{"role": "system", "content": tricky}, {"role": "user", "content": tricky},
                                             {"role": "assistant", "content": "ok"}, {"role": "user", "content": "again"}]}]}
code = harness.render(json.loads(json.dumps(job)))
try:
    tree = ast.parse(code)
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "JOB")
    back = eval(compile(ast.Expression(node.value), "job", "eval"), {"json": json})
    want = json.loads(json.dumps(job)); want["sampling"]["max_tokens"] = 1800
    check("render round-trip (quotes, backslashes, unicode, multi-turn)", back == want)
    check("render default max_tokens", back["sampling"]["max_tokens"] == 1800)
except Exception as e:
    check("render round-trip", False, repr(e))

# 5. GGUF choice and split detection, using the kernel's own pick() and regex
src = (H / "kernel_gen.py").read_text()
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "pick")
ns = {}; exec(compile(ast.Module([fn], []), "pick", "exec"), ns); pick = ns["pick"]
files = ["README.md", "mmproj-F16.gguf", "M-Q8_0.gguf", "M-Q4_K_M.gguf", "M-UD-Q4_K_M.gguf", "M-IQ4_XS.gguf"]
check("pick first preference", pick(files, ["Q4_K_M"]) == "M-Q4_K_M.gguf", pick(files, ["Q4_K_M"]))
check("pick UD variant when asked", pick(files, ["UD-Q4_K_M", "Q4_K_M"]) == "M-UD-Q4_K_M.gguf")
check("pick falls through preferences", pick(files, ["Q2_K", "IQ4_XS"]) == "M-IQ4_XS.gguf")
check("pick ignores mmproj", pick(["mmproj-Q4_K_M.gguf", "M-Q4_K_M.gguf"], ["Q4_K_M"]) == "M-Q4_K_M.gguf")
check("pick none when ambiguous", pick(["a.gguf", "b.gguf"], ["Q4_K_M"]) is None)
check("pick single file", pick(["only.gguf"], ["Q4_K_M"]) == "only.gguf")
split = re.search(r"-(\d{5})-of-(\d{5})\.gguf$", "Q4_K_M/M-Q4_K_M-00001-of-00002.gguf")
check("split file detected", bool(split) and split.group(2) == "00002")

# 6. layout decision: one copy per GPU only when the weights fit
def two(size_gb, opt="auto", limit=12.5):
    return (opt is True) or (opt == "auto" and size_gb <= limit)
check("layout gpt-oss 12.1 GB -> one per GPU", two(12.11))
check("layout 27B 16.8 GB -> split", not two(16.82))
check("layout forced off", not two(5.0, opt=False))
check("layout expression matches kernel", "two = (per_gpu is True) or (per_gpu == \"auto\" and size_gb <= " in src)

print(f"\n{len(fails)} failed" if fails else "\nall local checks passed")
sys.exit(1 if fails else 0)
