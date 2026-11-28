# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "statsmodels"]
# ///
"""
Experiment 12: is the 2025-2026 concentration (experiment 05) a creator-composition effect?

Incumbents = owners whose first package in the crawl sample was created before 2022-01-01.
Newcomers  = owners whose first package was created in the same year as the package or later than 2022.
For packages created in each year 2022-2026 by each group (non-AI, owner-balanced), compute rarefied
Hill-1, Hill-2, top-20 share (experiment 05 code, 1,000 mentions x 30 draws, yearly pools).
If incumbents show the same 2025-2026 drop, composition (novice creators) cannot explain it.
Also: share of each group's packages that use the "new stack" (pydantic, httpx, rich, typer, fastapi, ...).
"""
import sys, importlib.util
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED, report_skeleton, Timer
spec = importlib.util.spec_from_file_location("e05", EXP.parent / "05-concentration" / "experiment.py")
e05 = importlib.util.module_from_spec(spec); spec.loader.exec_module(e05)
DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
NEW = {"pydantic", "httpx", "rich", "typer", "fastapi", "python-dotenv", "uvicorn", "pydantic-settings"}
AI_DEPS = {"openai", "anthropic", "langchain", "langchain-core", "langchain-openai", "langchain-community",
           "llama-index", "litellm", "ollama", "tiktoken", "google-generativeai", "google-genai", "mcp",
           "fastmcp", "transformers", "sentence-transformers", "groq", "mistralai", "cohere"}


def hill_pool(g, rng, n=1000, reps=30):
    mentions = np.concatenate(g.deps_first.values)
    if len(mentions) < n:
        return [np.nan] * 4
    codes, inv = np.unique(mentions, return_inverse=True)
    acc = [e05.hill(np.bincount(inv[rng.choice(len(mentions), n, replace=False)], minlength=len(codes)).astype(float))
           for _ in range(reps)]
    return list(np.mean(acc, axis=0))


def main():
    pk = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "owner", "first_upload", "month", "deps_first", "ai_topic"])
    pk = pk[pk.owner.notna() & (pk.month <= "2026-10-01")].copy()
    first = pk.groupby("owner").first_upload.min()
    pk["owner_first_year"] = pk.owner.map(first).dt.year
    pk["year"] = pk.month.dt.year
    pk = pk[(pk.year >= 2019) & (pk.deps_first.str.len() > 0)]
    pk["ai_dep"] = pk.deps_first.map(lambda ds: bool(set(ds) & AI_DEPS))
    pk = pk[~pk.ai_topic & ~pk.ai_dep].sample(frac=1, random_state=0).drop_duplicates(["owner", "month"])
    pk["group"] = np.where(pk.owner_first_year <= 2021, "incumbent (first pkg <= 2021)",
                           np.where(pk.owner_first_year == pk.year, "newcomer (first pkg this year)", "other"))
    rng = np.random.default_rng(0)
    rows = []
    for (y, gname), g in pk.groupby(["year", "group"]):
        if gname == "other":
            continue
        h0, h1, h2, t20 = hill_pool(g, rng)
        rows.append({"year": y, "group": gname, "n_pkgs": len(g), "hill1": h1, "hill2": h2, "top20_share": t20,
                     "new_stack_share": g.deps_first.map(lambda ds: bool(set(ds) & NEW)).mean()})
    r = pd.DataFrame(rows)
    r.to_csv(DATA / "by_group_year.csv", index=False)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    for ax, col in zip(axes, ["hill2", "top20_share", "new_stack_share"]):
        for gname, g in r.groupby("group"):
            ax.plot(g.year, g[col], marker="o", label=gname)
        ax.set_title(col); ax.axvline(2022.9, color="r", ls="--", lw=1)
    axes[0].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(FIG / "incumbents_newcomers.png", dpi=130); plt.close(fig)
    return r


if __name__ == "__main__":
    with Timer() as T:
        r = main()
    print(r.round(3).to_string())
    report_skeleton(EXP, "12 Incumbents vs newcomers", __doc__, T.s, {"By group and year": r.round(3)},
                    [FIG / "incumbents_newcomers.png"])
