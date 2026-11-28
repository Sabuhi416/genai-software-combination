"""Shared helpers for the sequence. Import with sys.path insert of the sequence dir."""
import gzip, re, subprocess, time
from pathlib import Path
try:
    import orjson
except ImportError:
    orjson = None

SEQ_DIR = Path(__file__).resolve().parent
SHARED = SEQ_DIR / "shared_data"
RAW = SHARED / "raw"
EVENT = "2022-11-30"

AI_TOPIC_RE = re.compile(
    r"\b(llms?|gpt[-\d]*|chatgpt|openai|anthropic|claude|gemini|langchain|llama|ollama|mcp|"
    r"agents?|agentic|rag|prompts?|copilot|mistral|deepseek|qwen|transformers?|embeddings?|"
    r"generative|genai|chatbot|large language model)\b", re.I)

AGENT_FILES = ["CLAUDE.md", "AGENTS.md", "GEMINI.md", ".cursorrules", ".windsurfrules",
               ".github/copilot-instructions.md"]


def iter_raw():
    """Yield raw records from all shards; tolerate a shard that is still being written."""
    seen = set()
    for p in sorted(RAW.glob("pypi_*.jsonl.gz")):
        try:
            with gzip.open(p, "rb") as f:
                for line in f:
                    try:
                        r = orjson.loads(line)
                    except Exception:
                        continue
                    k = r.get("_query_name") or r.get("name")
                    if k in seen:
                        continue
                    seen.add(k)
                    yield r
        except (EOFError, OSError):
            continue


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=SEQ_DIR, text=True).strip()
    except Exception:
        return "unknown"


class Timer:
    def __enter__(self):
        self.t0 = time.time(); return self

    def __exit__(self, *a):
        self.s = time.time() - self.t0


def report_skeleton(exp_dir: Path, title: str, prompt: str, runtime_s: float, tables: dict, figures: list):
    lines = [f"# {title}", "", f"Commit at run time: `{git_commit()}`  ", f"Runtime: {runtime_s:.0f} s", "",
             "## Prompt / hypothesis", "", prompt, "", "## Results (auto-generated tables)", ""]
    for name, df in tables.items():
        lines += [f"### {name}", "", df.to_markdown(index=False) if hasattr(df, "to_markdown") else str(df), ""]
    if figures:
        lines += ["## Figures", ""] + [f"![{Path(f).stem}]({Path(f).relative_to(exp_dir)})" for f in figures] + [""]
    lines += ["## Analysis", "", "TBD", "", "## Conclusions and next steps", "", "TBD", ""]
    (exp_dir / "report.md").write_text("\n".join(lines))
