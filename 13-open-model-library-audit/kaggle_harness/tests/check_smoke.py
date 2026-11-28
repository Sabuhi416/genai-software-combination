"""Check the outputs of the Kaggle smoke run: python tests/check_smoke.py OUT_DIR (after harness.py fetch)."""
import json, sys
from collections import Counter
from pathlib import Path

out = Path(sys.argv[1]); fails = []
def check(name, cond, info=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  ({info})" if not cond else ""))
    if not cond:
        fails.append(name)
def load(slug):
    d = out / slug
    st = json.loads((d / "status.json").read_text()) if (d / "status.json").exists() else {}
    g = d / f"gen_{slug}.jsonl"
    rows = [json.loads(l) for l in g.read_text().splitlines()] if g.exists() else []
    return st, rows

# A: search resolution, prebuilt binary, one server per GPU, prompt handling
st, rows = load("a-search-two-gpus")
check("A finished without fatal", st.get("phase") == "done" and not st.get("fatal"), st.get("fatal"))
check("A used prebuilt binary", str(st.get("binary", "")).startswith("prebuilt"), st.get("binary"))
check("A resolved repo via SEARCH", bool(st.get("repo")), st.get("resolve_tried"))
check("A one server per GPU", len(st.get("layout", [])) == 2, st.get("layout"))
check("A all 7 samples, no errors", st.get("done") == 7 == len(rows) and st.get("errors") == 0, (st.get("done"), st.get("errors")))
c = Counter(r["id"] for r in rows)
check("A per-prompt n override (plain=3, others=2)", c == {"plain": 3, "tricky": 2, "multiturn": 2}, dict(c))
check("A seeds 0..n-1 per prompt", all(sorted(r["i"] for r in rows if r["id"] == k) == list(range(n)) for k, n in c.items()))
check("A extra prompt field copied", all(r.get("tag") == "extra-field-kept" for r in rows if r["id"] == "tricky"))
check("A no empty answers", all(r["text"].strip() for r in rows))
check("A thinking disabled (no <think>)", not any("<think>" in r["text"] for r in rows))
check("A plain prompt answered 'pong'", sum("pong" in r["text"].lower() for r in rows if r["id"] == "plain") >= 2,
      [r["text"][:40] for r in rows if r["id"] == "plain"])
check("A multi-turn context used ('teal')", any("teal" in r["text"].lower() for r in rows if r["id"] == "multiturn"),
      [r["text"][:40] for r in rows if r["id"] == "multiturn"])
check("A token counts present", all(isinstance(r["n_tokens"], int) and r["n_tokens"] > 0 for r in rows))

# B: impossible slot count -> halving until the server starts, split across both GPUs
st, rows = load("b-slot-halving")
att = st.get("server_attempts", [])
check("B finished without fatal", st.get("phase") == "done" and not st.get("fatal"), st.get("fatal"))
check("B halved slots after failures", len(att) >= 2 and not att[0]["ok"] and att[-1]["ok"] and att[-1]["parallel"] < 1024,
      [(a["parallel"], a["ok"]) for a in att])
check("B one server across both GPUs", [a["gpus"] for a in att if a["ok"]] == [["0,1"]], [a["gpus"] for a in att])
check("B all 7 samples", st.get("done") == 7 == len(rows), st.get("done"))

# C: missing repo -> clean fatal, no output
st, rows = load("c-missing-repo")
check("C fatal reports missing GGUF", "no matching GGUF" in str(st.get("fatal")), st.get("fatal"))
check("C no output rows", not rows)

print(f"\n{len(fails)} failed" if fails else "\nall smoke checks passed")
sys.exit(1 if fails else 0)
