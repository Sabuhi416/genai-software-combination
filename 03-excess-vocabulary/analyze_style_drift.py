# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "tabulate", "matplotlib", "scikit-learn"]
# ///
"""
Follow-up to experiment 03: why does the 2024-selected marker score fall in 2026?
Hypothesis A (style drift): LLM README vocabulary changed (newer models / agentic tools), so markers
selected on 2024 miss 2026 text. Test: select excess words with 2026 as target year (same method) and
compare with 2024-selected markers; check whether 2026-selected markers are flat pre-2022.
Hypothesis B (composition): 2026 READMEs are dominated by a different package mix. Test: score among
non-AI-topic packages and per-100-token density.
"""
import sys, re
from pathlib import Path
from collections import Counter
import numpy as np, pandas as pd

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent)); sys.path.insert(0, str(EXP))
from common import SHARED
import importlib.util
spec = importlib.util.spec_from_file_location("e03", EXP / "experiment.py")
e03 = importlib.util.module_from_spec(spec); spec.loader.exec_module(e03)

df = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "owner", "month", "readme_first", "ai_topic"])
df = df[(df.month >= "2018-01-01") & (df.month <= "2026-10-01") & (df.readme_first.str.len() >= 200)].copy()
df["year"] = df.month.dt.year
df = df[df.year.isin([2020, 2021, 2024, 2026])]
df["toks"] = df.readme_first.map(e03.tokens)
df["n_tokens"] = df.readme_first.map(lambda x: len(e03.WORD_RE.findall(e03.CODE_RE.sub(" ", x.lower()))))
edges = np.quantile(df.n_tokens, np.linspace(0, 1, 11)[1:-1])
df["lbin"] = np.searchsorted(edges, df.n_tokens)


def rw(sub, w):
    out = Counter()
    for b, wb in w.items():
        docs = sub[sub.lbin == b].toks.tolist()
        if not docs:
            continue
        c = Counter()
        for d in docs:
            c.update(d)
        for k, v in c.items():
            out[k] += wb * v / len(docs)
    return out


def dfreq(sub):
    c = Counter()
    for t in sub:
        c.update(t)
    return {k: v / len(sub) for k, v in c.items()}, c


out = {}
for T in [2024, 2026]:
    sub = df[df.year == T]
    wT = sub.lbin.value_counts(normalize=True).sort_index()
    p20 = rw(df[df.year == 2020], wT); p21 = rw(df[df.year == 2021], wT)  # length-reweighted to year T
    pT, cnt = dfreq(sub.toks)
    occ_owner = {}
    rows = []
    for w, p in pT.items():
        if p < 0.005:
            continue
        a, b = p20.get(w, 0), p21.get(w, 0)
        q = b + (T - 2021) * max(b - a, 0)
        rows.append({"word": w, "p": p, "q": q, "ratio": p / max(q, 1e-4), "gap": p - q})
    ex = pd.DataFrame(rows)
    ex = ex[(ex.ratio > 2) & (ex.p > 0.005) | (ex.gap > 0.01) & (ex.ratio > 1.5)]
    # owner diversity
    cand = set(ex.word)
    oc = {w: Counter() for w in cand}
    for o, t in zip(sub.owner.fillna("?"), sub.toks):
        for w in t & cand:
            oc[w][o] += 1
    ex["n_owners"] = ex.word.map(lambda w: len(oc[w]))
    ex["top_owner_share"] = ex.word.map(lambda w: max(oc[w].values()) / sum(oc[w].values()))
    ex = ex[(ex.n_owners >= 100) & (ex.top_owner_share <= 0.05)].sort_values("gap", ascending=False)
    out[T] = ex
s24, s26 = set(out[2024].head(100).word), set(out[2026].head(100).word)
print("top-100 overlap 2024 vs 2026:", len(s24 & s26))
print("2026-only top excess:", [w for w in out[2026].word if w not in set(out[2024].word)][:50])
print("2024-only top excess:", [w for w in out[2024].word if w not in set(out[2026].word)][:50])
print(out[2026].head(40).round(4).to_string())
res = pd.DataFrame({"year2024_top": out[2024].head(40).word.values,
                    "year2026_top": out[2026].head(40).word.values})
res.to_csv(EXP / "data" / "style_drift_top40.csv", index=False)
sc = pd.read_parquet(SHARED / "llm_score.parquet")
d = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "month", "ai_topic"]).merge(sc, on="name")
d["year"] = d.month.dt.year
print(d[d.year >= 2018].groupby(["year", "ai_topic"]).agg(score=("score", "mean"), per100=("score_per100", "mean"),
      ntok=("n_tokens", "median"), n=("name", "size")).round(3).to_string())
