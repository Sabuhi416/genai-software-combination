# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "statsmodels"]
# ///
"""
Experiment 06: atypical recombination of dependencies (H3), Uzzi et al. (2013) z-scores.

For each calendar year Y, take the bipartite graph packages(created in Y) x dependencies(first release).
Null model: degree-preserving randomization by the Curveball algorithm (Strona et al. 2014, from ecology),
which keeps each package's number of dependencies and each dependency's usage count.
For every dependency pair (i, j) observed in year Y: z_ij = (obs_ij - mean_null_ij) / sd_null_ij over K nulls.
Package-level, as in Uzzi et al.: median z (conventionality) and 10th-percentile z (novelty);
"atypical" = 10th-percentile z < 0 ; "high conventionality" = median z above the pre-period median.

Pre-registered H3: share of atypical packages falls after 2022-11 relative to the 2018-2022 trend.
Packages need 2..40 dependencies. Each year is subsampled to the same N packages (z depends on N). Owner-balanced and non-AI variants as in experiment 05.
Output: shared_data/pair_z.parquet (package-level z stats for later experiments), data/yearly_atypicality.csv
"""
import sys, itertools
from pathlib import Path
from collections import Counter
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED, report_skeleton, Timer

DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
K_NULL = 20
N_PER_YEAR = 12000
AI_DEPS = {"openai", "anthropic", "langchain", "langchain-core", "langchain-openai", "langchain-community",
           "llama-index", "litellm", "ollama", "tiktoken", "google-generativeai", "google-genai", "mcp",
           "fastmcp", "transformers", "sentence-transformers", "groq", "mistralai", "cohere"}


def curveball(rows, rng, n_trades):
    rows = [list(r) for r in rows]
    n = len(rows)
    for _ in range(n_trades):
        a, b = rng.integers(n), rng.integers(n)
        if a == b:
            continue
        A, B = set(rows[a]), set(rows[b])
        sa, sb = sorted(A - B), sorted(B - A)
        if not sa or not sb:
            continue
        pool = sa + sb
        rng.shuffle(pool)
        common = sorted(A & B)
        rows[a] = common + pool[:len(sa)]
        rows[b] = common + pool[len(sa):]
    return rows


def pair_counts(rows):
    c = Counter()
    for r in rows:
        if len(r) >= 2:
            c.update(itertools.combinations(sorted(r), 2))
    return c


def year_z(rows, rng):
    obs = pair_counts(rows)
    keys = list(obs)
    idx = {k: i for i, k in enumerate(keys)}
    s1 = np.zeros(len(keys)); s2 = np.zeros(len(keys))
    for _ in range(K_NULL):
        nc = pair_counts(curveball(rows, rng, n_trades=5 * len(rows)))
        v = np.array([nc.get(k, 0) for k in keys], float)
        s1 += v; s2 += v * v
    mu = s1 / K_NULL
    sd = np.sqrt(np.maximum(s2 / K_NULL - mu ** 2, 0))
    o = np.array([obs[k] for k in keys], float)
    # pairs never produced by the null have sd 0; use the Poisson approximation sd = sqrt(max(mu, 1/K))
    sd = np.where(sd > 0, sd, np.sqrt(np.maximum(mu, 1.0 / K_NULL)))
    z = (o - mu) / sd
    return {k: z[i] for k, i in idx.items()}


def main():
    pk = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "owner", "month", "deps_first", "ai_topic"])
    pk = pk[(pk.month >= "2018-01-01") & (pk.month <= "2026-10-01")].copy()
    pk["nd"] = pk.deps_first.str.len()
    pk = pk[(pk.nd >= 2) & (pk.nd <= 40)].copy()
    pk["year"] = pk.month.dt.year
    pk["ai_dep"] = pk.deps_first.map(lambda ds: bool(set(ds) & AI_DEPS))
    # z-scores scale with sqrt(sample size): equalize the number of packages per year
    n_eq = min(N_PER_YEAR, pk.groupby("year").size().min())
    pk = pk.groupby("year").sample(n=n_eq, random_state=0)
    print("packages per year", n_eq, flush=True)
    rng = np.random.default_rng(0)
    out, pair_rows = [], []
    for y, g in pk.groupby("year"):
        rows = g.deps_first.map(list).tolist()
        z = year_z(rows, rng)
        pair_rows.extend((y, a, b, v) for (a, b), v in z.items())
        for name, ds in zip(g.name, rows):
            zs = np.array([z[p] for p in itertools.combinations(sorted(ds), 2)])
            out.append({"name": name, "year": y, "z_med": np.median(zs), "z_p10": np.percentile(zs, 10),
                        "n_pairs": len(zs)})
        print(y, len(g), "pairs", len(z), flush=True)
    pd.DataFrame(pair_rows, columns=["year", "a", "b", "z"]).to_parquet(DATA / "pair_z_by_year.parquet")
    zdf = pd.DataFrame(out)
    pk = pk.merge(zdf, on=["name", "year"])
    pk[["name", "year", "z_med", "z_p10", "n_pairs", "nd"]].to_parquet(SHARED / "pair_z.parquet")
    pre_med = pk[pk.year <= 2021].z_med.median()
    pk["atypical"] = (pk.z_p10 < 0).astype(int)
    pk["highconv"] = (pk.z_med > pre_med).astype(int)
    variants = {"all": pk,
                "owner_balanced": pk.sample(frac=1, random_state=0).drop_duplicates(["owner", "month"]),
                "no_ai_owner_balanced": pk[~pk.ai_topic & ~pk.ai_dep].sample(frac=1, random_state=0)
                                          .drop_duplicates(["owner", "month"])}
    rows = []
    for k, v in variants.items():
        for y, g in v.groupby("year"):
            rows.append({"variant": k, "year": y, "n": len(g), "atypical_share": g.atypical.mean(),
                         "highconv_share": g.highconv.mean(), "z_med_median": g.z_med.median(),
                         "mean_nd": g.nd.mean()})
    yr = pd.DataFrame(rows)
    # length-adjusted: atypical share within dependency-count strata (nd 2,3,4,5-6,7-10,11+), reweighted to
    # the pooled nd distribution, since more deps mechanically means more chances for an atypical pair
    pk["ndbin"] = pd.cut(pk.nd, [1, 2, 3, 4, 6, 10, 40])
    w = pk.ndbin.value_counts(normalize=True)
    adj = []
    for k, v in variants.items():
        v = v.assign(ndbin=pd.cut(v.nd, [1, 2, 3, 4, 6, 10, 40]))
        for y, g in v.groupby("year"):
            s = g.groupby("ndbin", observed=True).atypical.mean()
            adj.append({"variant": k, "year": y, "atypical_share_nd_adj": float((s * w.reindex(s.index)).sum()
                                                                               / w.reindex(s.index).sum())})
    yr = yr.merge(pd.DataFrame(adj), on=["variant", "year"])
    yr.to_csv(DATA / "yearly_atypicality.csv", index=False)
    # trend test: fit 2018-2022 linear trend per variant, compare 2023-2026
    tests = []
    for k, v in yr.groupby("variant"):
        for col in ["atypical_share_nd_adj", "highconv_share", "z_med_median"]:
            pre = v[v.year <= 2022]
            b = np.polyfit(pre.year, pre[col], 1)
            post = v[v.year >= 2023]
            gaps = post[col].values - np.polyval(b, post.year.values)
            resid_sd = np.std(pre[col] - np.polyval(b, pre.year), ddof=2)
            tests.append({"variant": k, "outcome": col, "pre_slope": b[0], "gap_2023": gaps[0],
                          "gap_2026": gaps[-1], "pre_resid_sd": resid_sd})
    tests = pd.DataFrame(tests)
    tests.to_csv(DATA / "trend_gaps.csv", index=False)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for ax, col in zip(axes, ["atypical_share_nd_adj", "highconv_share", "z_med_median"]):
        for k, v in yr.groupby("variant"):
            ax.plot(v.year, v[col], marker="o", label=k)
        ax.axvline(2022.9, color="r", ls="--", lw=1); ax.set_title(col)
    axes[0].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(FIG / "atypicality.png", dpi=130); plt.close(fig)
    return yr, tests


if __name__ == "__main__":
    with Timer() as T:
        yr, tests = main()
    print(yr.round(4).to_string()); print(tests.round(4).to_string())
    report_skeleton(EXP, "06 Atypical dependency combinations (Uzzi z-scores)", __doc__, T.s,
                    {"Yearly": yr.round(4), "Gaps vs 2018-2022 trend": tests.round(4)}, [FIG / "atypicality.png"])
