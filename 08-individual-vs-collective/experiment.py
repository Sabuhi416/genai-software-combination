# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "pyfixest>=0.30"]
# ///
"""
Experiment 08: individually exploratory, collectively conventional? (H4)

Sample: packages first uploaded 2023-01..2026-10 with README >= 200 chars, known PyPI owner, 2..40 deps.
Treatment proxy: LLM-marked README = README marker density (score_per100, experiment 03) above the 95th
percentile of the pre-ChatGPT (2018-2021) distribution. By construction the pre-period false-positive
rate is 5%.

Outcomes:
  new_to_owner   share of the package's deps never used by the same owner's earlier packages (owners with
                 >= 1 earlier package in the crawl sample)
  global_new     package contains a dependency pair never seen in any earlier-created package (cumulative)
  conv_med       median leave-one-out log commonness of its dep pairs, commonness = c_ij * N / (n_i * n_j)
                 within the creation year (Lee, Walsh and Wang 2015), higher = more conventional
  conv_p10       10th percentile of the same (the most unusual pair)
  nd             number of dependencies
Models (pyfixest): y ~ marked + log_len + ai_topic + C(nd bin) | month          (cross-owner)
                   y ~ marked + log_len + ai_topic + C(nd bin) | owner + month  (within owner)
SEs clustered by owner.
H4 prediction: marked -> new_to_owner up AND conv_med up (collectively more conventional).
"""
import sys, itertools, math
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import pyfixest as pf

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED, report_skeleton, Timer

DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)


def commonness(pk):
    """Leave-one-out log commonness per package within creation year."""
    out_med, out_p10 = {}, {}
    for y, g in pk.groupby("year"):
        N = len(g)
        n = Counter(d for ds in g.deps_first for d in ds)
        c = Counter(p for ds in g.deps_first for p in itertools.combinations(sorted(ds), 2))
        for name, ds in zip(g.name, g.deps_first):
            if len(ds) < 2:
                continue
            vals = []
            for i, j in itertools.combinations(sorted(ds), 2):
                ni, nj, cij = n[i] - 1, n[j] - 1, c[(i, j)] - 1
                vals.append(math.log((cij + 0.5) * max(N - 1, 1) / ((ni + 0.5) * (nj + 0.5))))
            out_med[name] = float(np.median(vals)); out_p10[name] = float(np.percentile(vals, 10))
    return out_med, out_p10


def main():
    pk = pd.read_parquet(SHARED / "packages.parquet",
                         columns=["name", "owner", "first_upload", "month", "deps_first", "ai_topic"])
    pk = pk[(pk.month >= "2015-01-01") & (pk.month <= "2026-10-01")].copy()
    pk["year"] = pk.month.dt.year
    pk["nd"] = pk.deps_first.str.len()
    pk = pk.sort_values("first_upload")
    # owner history and global pair novelty (cumulative, in creation order)
    seen_owner = defaultdict(set); n_prior = defaultdict(int)
    seen_pairs = set()
    nto, nprior, gnew = [], [], []
    for o, ds in zip(pk.owner, pk.deps_first):
        ds = list(ds)
        if o is not None and n_prior[o] > 0 and ds:
            nto.append(np.mean([d not in seen_owner[o] for d in ds]))
        else:
            nto.append(np.nan)
        nprior.append(n_prior[o] if o is not None else 0)
        pairs = set(itertools.combinations(sorted(ds), 2))
        gnew.append(float(len(pairs - seen_pairs) > 0) if pairs else np.nan)
        seen_pairs |= pairs
        if o is not None:
            seen_owner[o] |= set(ds); n_prior[o] += 1
    pk["new_to_owner"] = nto; pk["n_prior"] = nprior; pk["global_new"] = gnew
    cm, cp = commonness(pk[(pk.nd >= 2) & (pk.nd <= 40)])
    pk["conv_med"] = pk.name.map(cm); pk["conv_p10"] = pk.name.map(cp)

    sc = pd.read_parquet(SHARED / "llm_score.parquet")
    pk = pk.merge(sc, on="name")
    thr = pk[(pk.year >= 2018) & (pk.year <= 2021)].score_per100.quantile(0.95)
    pk["marked"] = (pk.score_per100 > thr).astype(int)
    pk["log_len"] = np.log1p(pk.n_tokens)
    pk["ndbin"] = pd.cut(pk.nd, [-1, 0, 1, 2, 3, 5, 8, 15, 40, 10**6]).astype(str)
    pk["mon"] = pk.month.dt.strftime("%Y-%m")
    yearly_marked = pk[pk.year >= 2018].groupby("year").marked.mean().reset_index()
    yearly_marked.to_csv(DATA / "marked_share_by_year.csv", index=False)

    post = pk[(pk.month >= "2023-01-01") & pk.owner.notna() & (pk.nd >= 2) & (pk.nd <= 40)].copy()
    post.to_parquet(DATA / "analysis_sample.parquet")
    res = []
    placebo = pk[(pk.month >= "2019-01-01") & (pk.month < "2022-01-01") & pk.owner.notna() & (pk.nd >= 2) & (pk.nd <= 40)]
    windows = {"2023-2026": post, "2023-2025 (detector valid)": post[post.month < "2026-01-01"],
               "PLACEBO 2019-2021": placebo}
    for (wname, wpost), y in [(w, y) for w in windows.items()
                              for y in ["new_to_owner", "global_new", "conv_med", "conv_p10", "nd"]]:
        ctrl = "marked + log_len + ai_topic" + ("" if y == "nd" else " + C(ndbin)")
        if y == "new_to_owner":
            ctrl += " + np.log1p(n_prior)"
        for fe in ["mon", "owner + mon"]:
            d = wpost.dropna(subset=[y])
            try:
                f = pf.feols(f"{y} ~ {ctrl} | {fe}", data=d, vcov={"CRV1": "owner"})
                t = f.tidy().loc["marked"]
                res.append({"window": wname, "outcome": y, "fe": fe, "coef": t["Estimate"], "se": t["Std. Error"],
                            "p": t["Pr(>|t|)"], "n": f._N, "mean_y": d[y].mean(),
                            "marked_share": d.marked.mean()})
            except Exception as e:
                res.append({"window": wname, "outcome": y, "fe": fe, "coef": np.nan, "se": np.nan, "p": np.nan, "n": len(d),
                            "mean_y": d[y].mean(), "marked_share": d.marked.mean(), "err": str(e)[:80]})
    res = pd.DataFrame(res)
    res.to_csv(DATA / "h4_regressions.csv", index=False)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(yearly_marked.year, yearly_marked.marked, marker="o")
    ax.axhline(0.05, color="k", ls=":", lw=1); ax.axvline(2022.9, color="r", ls="--", lw=1)
    ax.set_ylabel("share of new packages with LLM-marked README"); ax.set_title(f"threshold = {thr:.2f} markers/100 tokens")
    fig.tight_layout(); fig.savefig(FIG / "marked_share.png", dpi=130); plt.close(fig)
    return res, yearly_marked, thr


if __name__ == "__main__":
    with Timer() as T:
        res, ym, thr = main()
    print(res.round(4).to_string()); print(ym.round(4))
    report_skeleton(EXP, "08 Individual vs collective novelty of LLM-marked packages", __doc__, T.s,
                    {"H4 regressions (coefficient on marked)": res.round(4), "Marked share by year": ym.round(4)},
                    [FIG / "marked_share.png"])
