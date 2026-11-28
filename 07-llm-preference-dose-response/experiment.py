# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "statsmodels", "scipy"]
# ///
"""
Experiment 07: do libraries that LLMs over-use gain field adoption after ChatGPT? (lab benchmark -> field)

External, independent measure of LLM library preference: Twist et al. (ACL Findings 2026, arXiv 2503.17181),
released data at github.com/itsluketwist/llm-code-bias (cloned 2026-11-05; read as JSON data only).
  - BigCodeBench (525 tasks x 3 samples x 8 LLMs): how often each LLM imports library L (llm_rate) versus how
    often the ground-truth solution uses L (gt_rate).  overuse = log((llm_rate + e) / (gt_rate + e)), e = 0.005.
  - Project tasks (5 niches x 100 samples x 8 LLMs): the LLM's library choice within a niche.

Field outcome (PyPI, first releases of new packages, owner-balanced, non-AI packages):
  s_L(year) = share of new packages listing L as a base dependency.
  growth_post = log s(2024-2026) - log s(2021-2022);  growth_pre = log s(2021-2022) - log s(2018-2019).
Library-level regression: growth_post ~ overuse + growth_pre + log s(2021-2022)  (HC1 SEs).
Hypothesis (homogenization via LLMs): coefficient on overuse > 0.
Niche test: within each niche, compare the field share change of the LLM-preferred library vs alternatives.
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from scipy.stats import spearmanr

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED, report_skeleton, Timer

DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
TWIST = EXP / "llm-code-bias"
# git clone --depth 1 https://github.com/itsluketwist/llm-code-bias 07-llm-preference-dose-response/llm-code-bias

IMPORT2PYPI = {"sklearn": "scikit-learn", "bs4": "beautifulsoup4", "PIL": "pillow", "cv2": "opencv-python",
               "yaml": "pyyaml", "dateutil": "python-dateutil", "dotenv": "python-dotenv",
               "mpl_toolkits": "matplotlib", "skimage": "scikit-image", "Crypto": "pycryptodome",
               "docx": "python-docx", "OpenSSL": "pyopenssl", "magic": "python-magic", "Levenshtein": "levenshtein",
               "wtforms": "wtforms", "flask_restful": "flask-restful", "flask_cors": "flask-cors",
               "flask_sqlalchemy": "flask-sqlalchemy", "flask_mail": "flask-mail", "flask_login": "flask-login",
               "flask_wtf": "flask-wtf", "torchvision": "torchvision", "jwt": "pyjwt", "serial": "pyserial",
               "usb": "pyusb", "git": "gitpython", "fitz": "pymupdf", "attr": "attrs", "google": None,
               "models": None, "database": None, "db": None, "none": None, "mpi4py": "mpi4py"}
NICHE_ALTS = {  # alternatives within each niche (PyPI names) for the field-side comparison
    "webserver": ["flask", "fastapi", "django", "aiohttp", "starlette", "tornado", "sanic", "bottle", "litestar"],
    "webscraper": ["beautifulsoup4", "scrapy", "selenium", "playwright", "lxml", "httpx", "requests-html", "parsel"],
    "database": ["sqlalchemy", "peewee", "tortoise-orm", "pony", "sqlmodel", "django", "pymongo", "psycopg2", "asyncpg"],
    "deeplearning": ["torch", "tensorflow", "keras", "jax", "flax", "mxnet", "paddlepaddle"],
    "distributed": ["dask", "ray", "celery", "mpi4py", "joblib", "pyspark", "redis"],
}


def to_pypi(lib):
    if lib in IMPORT2PYPI:
        return IMPORT2PYPI[lib]
    return lib.lower().replace("_", "-")


def llm_preferences():
    gt = json.loads((TWIST / "data/library/benchmark_tasks/groundtruth.json").read_text())
    res = json.loads((TWIST / "output/library_results/benchmark_tasks/bigcodebench_results.json").read_text())
    n_tasks = len(gt)
    gt_counts = pd.Series([to_pypi(l) for v in gt.values() for l in set(v["ext_libs"])]).value_counts()
    gt_rate = gt_counts / n_tasks
    per_model = []
    n_resp = res["metadata"]["total_tasks"]
    for m, v in res["evaluations"].items():
        s = pd.Series(v["response_counts"], dtype=float)
        s.index = [to_pypi(i) for i in s.index]
        s = s[[i is not None for i in s.index]].groupby(level=0).sum() / n_resp
        per_model.append(s.rename(m))
    llm = pd.concat(per_model, axis=1).fillna(0)
    llm_rate = llm.mean(axis=1)
    libs = sorted(set(gt_rate.index) | set(llm_rate.index))
    pref = pd.DataFrame({"lib": libs})
    pref["gt_rate"] = pref.lib.map(gt_rate).fillna(0)
    pref["llm_rate"] = pref.lib.map(llm_rate).fillna(0)
    e = 0.005
    pref["overuse"] = np.log((pref.llm_rate + e) / (pref.gt_rate + e))
    niche = {}
    for t in NICHE_ALTS:
        r = json.loads((TWIST / f"output/library_results/project_tasks/{t}_results.json").read_text())["evaluations"]
        tot = pd.Series(dtype=float)
        for m, v in r.items():
            s = pd.Series(v["response_counts"], dtype=float)
            s.index = [to_pypi(i) for i in s.index]
            s = s[[i is not None for i in s.index]].groupby(level=0).sum()
            tot = tot.add(s / 100.0, fill_value=0)
        niche[t] = tot / len(r)
    return pref, niche


def field_shares(libs):
    pk = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "owner", "month", "deps_first", "ai_topic"])
    pk = pk[(pk.month >= "2018-01-01") & (pk.month <= "2026-10-01")]
    pk = pk[(pk.deps_first.str.len() > 0) & ~pk.ai_topic]
    pk = pk.sample(frac=1, random_state=0).drop_duplicates(["owner", "month"])
    pk["year"] = pk.month.dt.year
    libs = set(libs)
    rows = []
    for y, g in pk.groupby("year"):
        c = pd.Series([d for ds in g.deps_first for d in ds if d in libs]).value_counts()
        for l in libs:
            rows.append({"lib": l, "year": y, "share": c.get(l, 0) / len(g), "n_year": len(g)})
    return pd.DataFrame(rows)


def main():
    pref, niche = llm_preferences()
    niche_libs = {l for v in NICHE_ALTS.values() for l in v} | {l for s in niche.values() for l in s.index}
    fs = field_shares(set(pref.lib) | niche_libs)
    fs.to_csv(DATA / "field_shares_by_year.csv", index=False)
    piv = fs.pivot(index="lib", columns="year", values="share")
    eps = 1e-4
    g = pd.DataFrame({
        "s_18_19": piv[[2018, 2019]].mean(axis=1), "s_21_22": piv[[2021, 2022]].mean(axis=1),
        "s_24_26": piv[[2024, 2025, 2026]].mean(axis=1)})
    g["growth_pre"] = np.log(g.s_21_22 + eps) - np.log(g.s_18_19 + eps)
    g["growth_post"] = np.log(g.s_24_26 + eps) - np.log(g.s_21_22 + eps)
    g["log_base"] = np.log(g.s_21_22 + eps)
    d = pref.merge(g.reset_index(), on="lib")
    d = d[(d.s_21_22 >= 0.001)]  # at least 0.1% of new packages in the base period
    d.to_csv(DATA / "library_level.csv", index=False)
    m1 = smf.ols("growth_post ~ overuse", data=d).fit(cov_type="HC1")
    m2 = smf.ols("growth_post ~ overuse + growth_pre + log_base", data=d).fit(cov_type="HC1")
    m3 = smf.ols("growth_post ~ np.log(llm_rate + 0.005) + np.log(gt_rate + 0.005) + growth_pre + log_base",
                 data=d).fit(cov_type="HC1")
    reg = pd.DataFrame([
        {"model": "bivariate", "term": "overuse", "coef": m1.params["overuse"], "se": m1.bse["overuse"],
         "p": m1.pvalues["overuse"], "n": int(m1.nobs)},
        {"model": "+pre-growth, base share", "term": "overuse", "coef": m2.params["overuse"],
         "se": m2.bse["overuse"], "p": m2.pvalues["overuse"], "n": int(m2.nobs)},
        {"model": "split llm/gt", "term": "log llm_rate", "coef": m3.params["np.log(llm_rate + 0.005)"],
         "se": m3.bse["np.log(llm_rate + 0.005)"], "p": m3.pvalues["np.log(llm_rate + 0.005)"], "n": int(m3.nobs)},
        {"model": "split llm/gt", "term": "log gt_rate", "coef": m3.params["np.log(gt_rate + 0.005)"],
         "se": m3.bse["np.log(gt_rate + 0.005)"], "p": m3.pvalues["np.log(gt_rate + 0.005)"], "n": int(m3.nobs)},
    ])
    reg.to_csv(DATA / "regressions.csv", index=False)
    # niche test
    nrows = []
    for t, alts in NICHE_ALTS.items():
        pref_t = niche[t].reindex(alts).fillna(0)
        sub = g.reindex(alts)
        within = sub[["s_21_22", "s_24_26"]].div(sub[["s_21_22", "s_24_26"]].sum())
        for l in alts:
            nrows.append({"niche": t, "lib": l, "llm_choice_rate": pref_t[l],
                          "within_niche_share_21_22": within.loc[l, "s_21_22"],
                          "within_niche_share_24_26": within.loc[l, "s_24_26"]})
    nt = pd.DataFrame(nrows)
    nt["share_change_pp"] = 100 * (nt.within_niche_share_24_26 - nt.within_niche_share_21_22)
    nt.to_csv(DATA / "niche_test.csv", index=False)
    rho, p = spearmanr(nt.llm_choice_rate, nt.share_change_pp)
    top = nt.loc[nt.groupby("niche").llm_choice_rate.idxmax()]
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(d.overuse, d.growth_post, s=12)
    for _, r in d.iterrows():
        if abs(r.overuse) > 1.2 or abs(r.growth_post) > 1:
            ax.annotate(r.lib, (r.overuse, r.growth_post), fontsize=6)
    ax.axhline(0, color="k", lw=.5); ax.axvline(0, color="k", lw=.5)
    ax.set_xlabel("LLM overuse in BigCodeBench, log(llm rate / ground-truth rate)")
    ax.set_ylabel("field growth, log share 2024-26 vs 2021-22")
    fig.tight_layout(); fig.savefig(FIG / "overuse_vs_growth.png", dpi=130); plt.close(fig)
    return reg, nt, top, rho, p


if __name__ == "__main__":
    with Timer() as T:
        reg, nt, top, rho, p = main()
    print(reg.round(4)); print(top.round(4)); print("spearman niche", rho, p)
    report_skeleton(EXP, "07 LLM library preference (benchmark) vs field adoption", __doc__, T.s,
                    {"Library-level regressions": reg.round(4),
                     "Niche: LLM-preferred library per niche": top.round(4),
                     "Niche: all": nt.round(4),
                     "Spearman(llm choice, share change)": pd.DataFrame([{"rho": rho, "p": p, "n": len(nt)}]).round(4)},
                    [FIG / "overuse_vs_growth.png"])
