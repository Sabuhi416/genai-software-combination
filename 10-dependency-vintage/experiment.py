# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "pyfixest>=0.30", "statsmodels"]
# ///
"""
Experiment 10: knowledge-cutoff lock-in? Age of the dependencies that new packages choose (H6).

For each new package (first release, base deps) and each dependency: age = package creation time minus the
dependency's first PyPI upload (dates from the crawl plus fetch_dep_dates.py).
  recent_share = share of the package's deps first released within the 365 days before the package.
  median_age   = median dependency age in years.
Ecosystem level: monthly mean recent_share (owner-balanced, non-AI), ITS vs 2018-2022 trend (exp. 05 code).
Supply control: recent_share depends on how many young libraries exist. We report, per month, the share of all
dependency targets (any package ever depended on in the window) born in the prior 365 days.
Package level (2023-01+): recent_share ~ marked + controls | month  and  | owner + month (pyfixest, CRV1 owner).
H6 predicts negative coefficients on marked and a below-trend ecosystem series.
"""
import sys, importlib.util
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import pyfixest as pf

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED, report_skeleton, Timer
spec = importlib.util.spec_from_file_location("e05", EXP.parent / "05-concentration" / "experiment.py")
e05 = importlib.util.module_from_spec(spec); spec.loader.exec_module(e05)

DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)


def main():
    pk = pd.read_parquet(SHARED / "packages.parquet",
                         columns=["name", "owner", "first_upload", "month", "deps_first", "ai_topic"])
    pk = pk[(pk.month >= "2018-01-01") & (pk.month <= "2026-10-01") & (pk.deps_first.str.len() > 0)].copy()
    dd = pd.read_parquet(SHARED / "dep_first_upload.parquet")
    born = dict(zip(dd.name, pd.to_datetime(dd.first_upload, utc=True, format="ISO8601", errors="coerce")))
    rec, med, cov = [], [], []
    for t, ds in zip(pk.first_upload, pk.deps_first):
        ages = [(t - born[d]).days / 365.25 for d in ds if d in born and pd.notna(born[d])]
        ages = [a for a in ages if a >= -0.01]  # a dep cannot be younger than its user (clock noise)
        cov.append(len(ages) / len(ds))
        rec.append(np.mean([a < 1.0 for a in ages]) if ages else np.nan)
        med.append(np.median(ages) if ages else np.nan)
    pk["recent_share"] = rec; pk["median_age"] = med; pk["date_cov"] = cov
    pk = pk.dropna(subset=["recent_share"])
    ob = pk[~pk.ai_topic].sample(frac=1, random_state=0).drop_duplicates(["owner", "month"])
    mon = ob.groupby("month").agg(recent_share=("recent_share", "mean"), median_age=("median_age", "median"),
                                  n=("name", "size")).reset_index()
    # supply: share of dependency targets (ever used in window) born in the previous 365 days, per month
    targets = sorted({d for ds in pk.deps_first for d in ds if d in born and pd.notna(born[d])})
    tb = pd.Series([born[d] for d in targets])
    sup = []
    for m in mon.month:
        mt = pd.Timestamp(m, tz="UTC")
        alive = (tb <= mt).sum()
        young = ((tb <= mt) & (tb > mt - pd.Timedelta(days=365))).sum()
        sup.append(young / max(alive, 1))
    mon["supply_young_share"] = sup
    mon["recent_over_supply"] = mon.recent_share / mon.supply_young_share
    mon.to_csv(DATA / "monthly_vintage.csv", index=False)
    its = []
    for y in ["recent_share", "median_age", "supply_young_share", "recent_over_supply"]:
        _, r = e05.its(mon, y); its.append(r)
    its = pd.DataFrame(its); its.to_csv(DATA / "its_vintage.csv", index=False)

    sc = pd.read_parquet(SHARED / "llm_score.parquet")
    d = pk.merge(sc, on="name")
    thr = d[(d.month.dt.year >= 2018) & (d.month.dt.year <= 2021)].score_per100.quantile(0.95)
    d["marked"] = (d.score_per100 > thr).astype(int)
    d["log_len"] = np.log1p(d.n_tokens)
    d["nd"] = d.deps_first.str.len()
    d["ndbin"] = pd.cut(d.nd, [0, 1, 2, 3, 5, 8, 15, 40, 10**6]).astype(str)
    d["mon"] = d.month.dt.strftime("%Y-%m")
    post = d[(d.month >= "2023-01-01") & d.owner.notna()]
    res = []
    for y in ["recent_share", "median_age"]:
        for fe in ["mon", "owner + mon"]:
            f = pf.feols(f"{y} ~ marked + log_len + ai_topic + C(ndbin) | {fe}", data=post, vcov={"CRV1": "owner"})
            t = f.tidy().loc["marked"]
            res.append({"outcome": y, "fe": fe, "coef": t["Estimate"], "se": t["Std. Error"], "p": t["Pr(>|t|)"],
                        "n": f._N, "mean_y": post[y].mean()})
    # placebo: same regression in 2019-2021, when no README could be LLM-written
    pre = d[(d.month >= "2019-01-01") & (d.month < "2022-01-01") & d.owner.notna()]
    for y in ["recent_share", "median_age"]:
        f = pf.feols(f"{y} ~ marked + log_len + ai_topic + C(ndbin) | mon", data=pre, vcov={"CRV1": "owner"})
        t = f.tidy().loc["marked"]
        res.append({"outcome": y, "fe": "mon (PLACEBO 2019-2021)", "coef": t["Estimate"], "se": t["Std. Error"],
                    "p": t["Pr(>|t|)"], "n": f._N, "mean_y": pre[y].mean()})
    res = pd.DataFrame(res); res.to_csv(DATA / "h6_regressions.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].plot(mon.month, mon.recent_share, label="recent-dep share (new pkgs)")
    axes[0].plot(mon.month, mon.supply_young_share, label="supply: young share of dep targets")
    axes[0].legend(fontsize=8)
    axes[1].plot(mon.month, mon.median_age); axes[1].set_title("median dependency age (years)")
    for a in axes:
        a.axvline(pd.Timestamp("2022-11-30"), color="r", ls="--", lw=1)
    fig.tight_layout(); fig.savefig(FIG / "vintage.png", dpi=130); plt.close(fig)
    return its, res, float(np.mean(cov))


if __name__ == "__main__":
    with Timer() as T:
        its, res, cov = main()
    print(its.round(4).to_string()); print(res.round(4).to_string()); print("date coverage", cov)
    report_skeleton(EXP, "10 Dependency vintage and knowledge-cutoff lock-in", __doc__, T.s,
                    {"ITS (owner-balanced, non-AI)": its.round(4), "H6 regressions": res.round(4)},
                    [FIG / "vintage.png"])
