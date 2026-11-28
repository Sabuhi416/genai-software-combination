# /// script
# requires-python = ">=3.11"
# dependencies = ["orjson", "pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "statsmodels"]
# ///
"""
Experiment 09: out-of-ecosystem replication on npm.

Same measures as experiments 05 and 06 on a 4% random sample of npm package names:
  - rarefied Hill-1 / Hill-2 / top-20 share of first-version runtime dependencies, by month, ITS vs 2018-2022 trend
  - yearly share of atypical packages (leave-one-out log commonness p10 < 0, i.e. at least one pair that
    co-occurs less often than independence predicts), within equal-size yearly subsamples and
    dependency-count strata
  - creation counts per month (scaled by 1/0.04)
Owner = first-version publisher (_npmUser). Owner-balanced: one package per owner-month.
If the PyPI patterns are ecosystem-general, npm shows the same signs.
"""
import sys, gzip, itertools, math
from pathlib import Path
from collections import Counter
import numpy as np, pandas as pd, orjson
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED, AI_TOPIC_RE, report_skeleton, Timer
sys.path.insert(0, str(EXP.parent / "05-concentration"))
import importlib.util
spec = importlib.util.spec_from_file_location("e05", EXP.parent / "05-concentration" / "experiment.py")
e05 = importlib.util.module_from_spec(spec); spec.loader.exec_module(e05)

DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
FRAC = 0.04
N_PER_YEAR = 8000


def load():
    rows, seen = [], set()
    for p in sorted((SHARED / "npm_raw").glob("npm_*.jsonl.gz")):
        try:
            with gzip.open(p, "rb") as f:
                for line in f:
                    try:
                        r = orjson.loads(line)
                    except Exception:
                        continue
                    if "_status" in r or r["_query_name"] in seen:
                        continue
                    seen.add(r["_query_name"])
                    txt = " ".join([r["name"] or "", r.get("description") or "", " ".join(map(str, r.get("keywords") or []))])
                    rows.append({"name": r["name"], "owner": r.get("publisher"), "created": r["created"],
                                 "deps_first": sorted(set(r["first_deps"])), "n_versions": r["n_versions"],
                                 "ai_topic": bool(AI_TOPIC_RE.search(txt))})
        except (EOFError, OSError):
            continue
    d = pd.DataFrame(rows)
    d["created"] = pd.to_datetime(d.created, utc=True, format="ISO8601", errors="coerce")
    d = d.dropna(subset=["created"])
    d["month"] = d.created.dt.tz_localize(None).dt.to_period("M").dt.to_timestamp()
    return d


def atypical_by_year(pk):
    pk = pk[(pk.deps_first.str.len() >= 2) & (pk.deps_first.str.len() <= 40)].copy()
    pk["year"] = pk.month.dt.year
    n_eq = min(N_PER_YEAR, pk.groupby("year").size().min())
    pk = pk.groupby("year").sample(n=n_eq, random_state=0)
    out = []
    for y, g in pk.groupby("year"):
        N = len(g)
        n = Counter(d for ds in g.deps_first for d in ds)
        c = Counter(p for ds in g.deps_first for p in itertools.combinations(ds, 2))
        p10 = []
        for ds in g.deps_first:
            v = [math.log((c[(i, j)] - 1 + 0.5) * (N - 1) / ((n[i] - 1 + 0.5) * (n[j] - 1 + 0.5)))
                 for i, j in itertools.combinations(ds, 2)]
            p10.append(np.percentile(v, 10))
        g = g.assign(p10=p10, nd=g.deps_first.str.len())
        g["ndbin"] = pd.cut(g.nd, [1, 2, 3, 4, 6, 10, 40])
        s = g.groupby("ndbin", observed=True).p10.apply(lambda x: (x < 0).mean())
        out.append({"year": y, "n": N, "atypical_share": (g.p10 < 0).mean(), "mean_nd": g.nd.mean(),
                    **{f"atyp_nd_{k}": v for k, v in s.items()}})
    return pd.DataFrame(out), n_eq


if __name__ == "__main__":
    with Timer() as T:
        d = load()
        w = d[(d.month >= "2018-01-01") & (d.month <= "2026-10-01")]
        cnt = w.groupby("month").agg(n=("name", "size"), ai_topic=("ai_topic", "mean"),
                                     deps_share=("deps_first", lambda s: (s.str.len() > 0).mean())).reset_index()
        cnt["est_total"] = cnt.n / FRAC
        cnt.to_csv(DATA / "monthly_counts.csv", index=False)
        wd = w[w.deps_first.str.len() > 0]
        variants = {"all": wd,
                    "owner_balanced": wd.sample(frac=1, random_state=0).drop_duplicates(["owner", "month"]),
                    "no_ai_owner_balanced": wd[~wd.ai_topic].sample(frac=1, random_state=0)
                                              .drop_duplicates(["owner", "month"])}
        e05.RAREFY, e05.REPS = 1000, 20
        mm = pd.concat([e05.monthly_measures(v, k) for k, v in variants.items()])
        mm.to_csv(DATA / "monthly_diversity.csv", index=False)
        res = []
        for k in variants:
            for y in ["hill1", "hill2", "top20_share"]:
                _, r = e05.its(mm[mm.variant == k], y); r["variant"] = k; res.append(r)
        res = pd.DataFrame(res); res.to_csv(DATA / "its_results.csv", index=False)
        at, n_eq = atypical_by_year(variants["owner_balanced"])
        at.to_csv(DATA / "yearly_atypicality.csv", index=False)
        fig, axes = plt.subplots(1, 3, figsize=(15, 4))
        axes[0].plot(cnt.month, cnt.est_total); axes[0].set_title("npm new packages / month (est.)")
        for k in variants:
            m = mm[mm.variant == k]; axes[1].plot(m.month, m.hill2, label=k, lw=1)
        axes[1].set_title("Hill-2 of first-version deps (rarefied)"); axes[1].legend(fontsize=7)
        axes[2].plot(at.year, at.atypical_share, marker="o"); axes[2].set_title(f"atypical share (N={n_eq}/yr)")
        for a in axes:
            a.axvline(pd.Timestamp("2022-11-30") if a is not axes[2] else 2022.9, color="r", ls="--", lw=1)
        fig.tight_layout(); fig.savefig(FIG / "npm_replication.png", dpi=130); plt.close(fig)
    print(len(d), "npm packages"); print(res.round(4).to_string()); print(at.round(4).to_string())
    report_skeleton(EXP, "09 npm replication", __doc__, T.s,
                    {"ITS": res.round(4), "Atypicality by year (owner-balanced)": at.round(4),
                     "Yearly counts": cnt.assign(y=cnt.month.dt.year).groupby("y").agg(
                         est_total=("est_total", "sum"), ai_topic=("ai_topic", "mean")).round(3).reset_index()},
                    [FIG / "npm_replication.png"])
