# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "tabulate"]
# ///
"""
Follow-up to experiment 06: why does atypicality RISE while concentration rises?

Hypothesis "two stacks": during a technology transition, packages mixing the rising stack (pydantic, httpx,
rich, typer, fastapi, ...) with legacy libraries produce pairs that are rare relative to a null that mixes
both populations. Prediction: the rise in atypical share is concentrated in pairs that cross the new stack
and the rest; packages with no new-stack dependency show little rise.
Alternative "genuine novelty": the rise appears among packages with and without the new stack.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED

NEW = {"pydantic", "httpx", "rich", "typer", "fastapi", "python-dotenv", "uvicorn", "pydantic-settings",
       "typing-extensions", "platformdirs", "pyarrow"}
OLD = {"requests", "six", "click", "certifi", "flask", "tensorflow", "chardet", "urllib3", "setuptools",
       "sklearn", "future"}
pz = pd.read_parquet(EXP / "data" / "pair_z_by_year.parquet")
pz["new_n"] = pz.a.isin(NEW).astype(int) + pz.b.isin(NEW).astype(int)
pz["old_n"] = pz.a.isin(OLD).astype(int) + pz.b.isin(OLD).astype(int)
pz["kind"] = np.select([pz.new_n == 2, (pz.new_n == 1) & (pz.old_n == 1), pz.new_n == 1, pz.old_n >= 1],
                       ["new-new", "new-old", "new-other", "old-or-old-other"], "other-other")
t = pz.groupby(["year", "kind"]).agg(n_pairs=("z", "size"), neg_share=("z", lambda s: (s < 0).mean())).reset_index()
t["pair_share"] = t.n_pairs / t.groupby("year").n_pairs.transform("sum")
print(t.pivot(index="year", columns="kind", values="neg_share").round(3).to_string())
print(t.pivot(index="year", columns="kind", values="pair_share").round(3).to_string())

z = pd.read_parquet(SHARED / "pair_z.parquet")
pk = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "deps_first"])
d = z.merge(pk, on="name")
d["has_new"] = d.deps_first.map(lambda ds: bool(set(ds) & NEW))
d["atyp"] = d.z_p10 < 0
d["ndbin"] = pd.cut(d.nd, [1, 2, 3, 4, 6, 10, 40])
g = d.groupby(["year", "has_new"]).agg(n=("name", "size"), atypical=("atyp", "mean"), nd=("nd", "mean")).reset_index()
print(g.pivot(index="year", columns="has_new", values=["n", "atypical", "nd"]).round(3).to_string())
t.to_csv(EXP / "data" / "pair_kind_by_year.csv", index=False)
g.to_csv(EXP / "data" / "atypical_by_newstack.csv", index=False)
