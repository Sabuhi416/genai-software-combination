# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "statsmodels"]
# ///
"""
Experiment 05: ecosystem-level concentration of dependency choice among newly created packages (H2).

Unit: dependency mentions in the FIRST release of each new package (base deps, no extras).
Measures per month, all computed on a rarefied sample of a fixed number of mentions
(ecology's rarefaction, so that months with more packages do not mechanically look more diverse):
  - Hill numbers of order 0, 1, 2 (richness, exp Shannon entropy, inverse Simpson = 1/HHI)
  - share of mentions going to the month's top-20 dependencies
Owner-balanced variant: each owner contributes at most one package per month (prevents a single bulk
uploader from dominating), plus exclusion of AI/LLM-topic packages (composition shift).

Design: interrupted time series. Fit y = a + b*t + seasonal month-of-year terms on 2018-01..2022-11,
forecast forward, and estimate the post-2022-11 level and slope change with HAC (Newey-West, 6 lags) SEs:
  y = a + b t + c post + d post*(t - t0) + month-of-year FE.
H2 predicts: Hill-1 and Hill-2 below the pre-trend forecast (c < 0 and/or d < 0); top-20 share above it.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import statsmodels.formula.api as smf

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED, report_skeleton, Timer

DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
RAREFY, REPS = 1500, 30
T0 = pd.Timestamp("2022-12-01")


def hill(counts):
    p = counts / counts.sum()
    h0 = (counts > 0).sum()
    h1 = np.exp(-(p[p > 0] * np.log(p[p > 0])).sum())
    h2 = 1.0 / (p ** 2).sum()
    top20 = np.sort(p)[::-1][:20].sum()
    return h0, h1, h2, top20


def monthly_measures(d, label):
    rng = np.random.default_rng(0)
    rows = []
    for m, g in d.groupby("month"):
        mentions = np.concatenate(g.deps_first.values)
        if len(mentions) < RAREFY:
            continue
        codes, inv = np.unique(mentions, return_inverse=True)
        acc = []
        for _ in range(REPS):
            idx = rng.choice(len(mentions), RAREFY, replace=False)
            acc.append(hill(np.bincount(inv[idx], minlength=len(codes)).astype(float)))
        a = np.mean(acc, axis=0)
        rows.append({"variant": label, "month": m, "n_pkgs": len(g), "n_mentions": len(mentions),
                     "hill0": a[0], "hill1": a[1], "hill2": a[2], "top20_share": a[3]})
    return pd.DataFrame(rows)


def its(df, y):
    d = df.copy()
    d["t"] = (d.month.dt.year - 2018) * 12 + d.month.dt.month - 1
    t0 = (T0.year - 2018) * 12 + T0.month - 1
    d["post"] = (d.month >= T0).astype(int)
    d["tpost"] = d.post * (d.t - t0)
    d["moy"] = d.month.dt.month
    pre = d[d.post == 0]
    fit_pre = smf.ols(f"{y} ~ t + C(moy)", data=pre).fit()
    d["forecast"] = fit_pre.predict(d)
    full = smf.ols(f"{y} ~ t + post + tpost + C(moy)", data=d).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    post = d[d.post == 1]
    gap = (post[y] - post.forecast).mean()
    last12 = d[d.month >= d.month.max() - pd.DateOffset(months=11)]
    gap12 = (last12[y] - last12.forecast).mean()
    return d, {"outcome": y, "pre_mean": pre[y].mean(),
               "level_change": full.params["post"], "level_p": full.pvalues["post"],
               "slope_change_per_yr": 12 * full.params["tpost"], "slope_p": full.pvalues["tpost"],
               "mean_gap_vs_forecast_post": gap, "gap_last12m": gap12,
               "gap_last12m_pct": 100 * gap12 / last12.forecast.mean()}


def main():
    pk = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "owner", "month", "deps_first", "ai_topic"])
    pk = pk[(pk.month >= "2018-01-01") & (pk.month <= "2026-10-01")]
    pk = pk[pk.deps_first.str.len() > 0].copy()
    ai_deps = {"openai", "anthropic", "langchain", "langchain-core", "langchain-openai", "langchain-community",
               "llama-index", "litellm", "ollama", "tiktoken", "google-generativeai", "google-genai", "mcp",
               "fastmcp", "transformers", "sentence-transformers", "groq", "mistralai", "cohere"}
    pk["ai_dep"] = pk.deps_first.map(lambda ds: bool(set(ds) & ai_deps))
    variants = {
        "all": pk,
        "owner_balanced": pk.sample(frac=1, random_state=0).drop_duplicates(["owner", "month"]),
        "no_ai_owner_balanced": pk[~pk.ai_topic & ~pk.ai_dep].sample(frac=1, random_state=0)
                                  .drop_duplicates(["owner", "month"]),
    }
    mm = pd.concat([monthly_measures(v, k) for k, v in variants.items()])
    mm.to_csv(DATA / "monthly_diversity.csv", index=False)
    res, fits = [], {}
    for k in variants:
        for y in ["hill1", "hill2", "top20_share", "hill0"]:
            d, r = its(mm[mm.variant == k], y)
            r["variant"] = k
            res.append(r); fits[(k, y)] = d
    res = pd.DataFrame(res)
    res.to_csv(DATA / "its_results.csv", index=False)

    # which deps gained share (owner-balanced, non-AI): 2019-2021 vs 2025-2026
    v = variants["no_ai_owner_balanced"]
    def shares(sub):
        s = pd.Series(np.concatenate(sub.deps_first.values)).value_counts()
        return s / len(sub)
    a = shares(v[(v.month >= "2019-01-01") & (v.month < "2022-01-01")])
    b = shares(v[v.month >= "2025-01-01"])
    mov = pd.DataFrame({"share_2019_21": a, "share_2025_26": b}).fillna(0)
    mov["diff_pp"] = 100 * (mov.share_2025_26 - mov.share_2019_21)
    mov = mov.sort_values("diff_pp")
    movers = pd.concat([mov.tail(15)[::-1], mov.head(10)]).reset_index().rename(columns={"index": "dep"})
    movers.to_csv(DATA / "top_movers.csv", index=False)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for ax, y in zip(axes, ["hill1", "hill2", "top20_share"]):
        for k, c in zip(variants, ["k", "tab:blue", "tab:orange"]):
            d = fits[(k, y)]
            ax.plot(d.month, d[y], color=c, lw=1, label=k)
            ax.plot(d.month, d.forecast, color=c, lw=1, ls=":")
        ax.axvline(T0, color="r", ls="--", lw=1); ax.set_title(f"{y} (rarefied to {RAREFY} mentions)")
    axes[0].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(FIG / "diversity_its.png", dpi=130); plt.close(fig)
    return res, movers


if __name__ == "__main__":
    with Timer() as T:
        res, movers = main()
    print(res.round(4).to_string())
    print(movers.round(4).to_string())
    report_skeleton(EXP, "05 Ecosystem concentration of dependency choice", __doc__, T.s,
                    {"Interrupted time series": res.round(4), "Top movers (no-AI, owner-balanced)": movers.round(4)},
                    [FIG / "diversity_its.png"])
