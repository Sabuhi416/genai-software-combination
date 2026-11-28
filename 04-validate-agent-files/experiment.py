# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx[http2]", "pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "scikit-learn", "statsmodels"]
# ///
"""
Experiment 04: external validation of the README marker score (H1, part 2).

Independent signal: the linked GitHub repository contains an AI coding-agent configuration file
(CLAUDE.md, AGENTS.md, GEMINI.md, .cursorrules, .windsurfrules, .github/copilot-instructions.md).
These files exist only to instruct AI coding tools, so their presence means the maintainers use such tools.
The README score was built without any GitHub information, so this is an out-of-sample test.

Pre-registered threshold: ROC AUC > 0.65 for packages first uploaded 2025-01 or later.
Placebo: for packages first uploaded 2018-2021 (README written before ChatGPT), the score should have
AUC near 0.5 for current config-file presence (any residual reflects maintainer type, not README text).

Repo state is observed now (2026-11), README at first release, so the test is conservative.
Outputs: data/agent_files.csv (checked repos), data/auc.csv, figures/roc.png
"""
import sys, asyncio, random
from pathlib import Path
import numpy as np, pandas as pd, httpx
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score, roc_curve
import statsmodels.formula.api as smf

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED, AGENT_FILES, report_skeleton, Timer

DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
N_POST, N_PRE, CONC = 3000, 1000, 10


async def check_repo(client, repo, sem):
    out = {"gh_repo": repo}
    async with sem:
        for f in ["README.md"] + AGENT_FILES:
            code = None
            for k in range(3):
                try:
                    r = await client.head(f"https://raw.githubusercontent.com/{repo}/HEAD/{f}")
                    code = r.status_code
                    if code in (200, 404):
                        break
                    await asyncio.sleep(2 + 3 * k)
                except httpx.HTTPError:
                    await asyncio.sleep(2 + 3 * k)
            out[f] = code
    return out


async def run_checks(repos):
    cache = DATA / "agent_files.csv"
    done = pd.read_csv(cache) if cache.exists() else pd.DataFrame(columns=["gh_repo"])
    todo = [r for r in repos if r not in set(done.gh_repo)]
    sem = asyncio.Semaphore(CONC)
    res = []
    async with httpx.AsyncClient(http2=True, timeout=20, headers={"User-Agent": "research-check/0.1"}) as c:
        for i in range(0, len(todo), 200):
            chunk = await asyncio.gather(*[check_repo(c, r, sem) for r in todo[i:i + 200]])
            res += chunk
            pd.concat([done, pd.DataFrame(res)]).to_csv(cache, index=False)
            print(f"checked {len(res)}/{len(todo)}", flush=True)
    return pd.read_csv(cache)


def main():
    pk = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "month", "gh_repo", "owner", "ai_topic"])
    sc = pd.read_parquet(SHARED / "llm_score.parquet")
    d = pk.merge(sc, on="name").dropna(subset=["gh_repo"])
    d = d[~((d.month.dt.year == 2024) & (d.split == "select"))]  # never validate on the selection split
    d = d.drop_duplicates("gh_repo")
    post = d[d.month >= "2025-01-01"].sample(min(N_POST, (d.month >= "2025-01-01").sum()), random_state=0)
    pre = d[(d.month >= "2018-01-01") & (d.month < "2022-01-01")]
    pre = pre.sample(min(N_PRE, len(pre)), random_state=0)
    frame = pd.concat([post.assign(period="post2025"), pre.assign(period="pre2022")])
    chk = asyncio.run(run_checks(frame.gh_repo.tolist()))
    m = frame.merge(chk, on="gh_repo")
    m = m[m["README.md"].isin([200, 404])]
    alive = m[AGENT_FILES + ["README.md"]].eq(200).any(axis=1)
    m = m[alive].copy()
    m["agent_file"] = m[AGENT_FILES].eq(200).any(axis=1).astype(int)
    m["log_len"] = np.log1p(m.n_tokens)
    rows = []
    for per, g in m.groupby("period"):
        for col in ["score", "score_per100", "score_top30"]:
            auc = roc_auc_score(g.agent_file, g[col]) if g.agent_file.nunique() == 2 else np.nan
            # bootstrap CI
            bs = []
            rng = np.random.default_rng(0)
            for _ in range(500):
                s = g.sample(len(g), replace=True, random_state=int(rng.integers(1e9)))
                if s.agent_file.nunique() == 2:
                    bs.append(roc_auc_score(s.agent_file, s[col]))
            rows.append({"period": per, "measure": col, "n": len(g), "n_pos": int(g.agent_file.sum()),
                         "auc": auc, "ci_lo": np.percentile(bs, 2.5), "ci_hi": np.percentile(bs, 97.5)})
        a_len = roc_auc_score(g.agent_file, g.log_len) if g.agent_file.nunique() == 2 else np.nan
        rows.append({"period": per, "measure": "log_len (README length only)", "n": len(g),
                     "n_pos": int(g.agent_file.sum()), "auc": a_len, "ci_lo": np.nan, "ci_hi": np.nan})
    auc = pd.DataFrame(rows)
    auc.to_csv(DATA / "auc.csv", index=False)
    post_m = m[m.period == "post2025"].copy()
    post_m["mon"] = post_m.month.dt.strftime("%Y-%m")
    lg = smf.logit("agent_file ~ score_per100 + log_len + ai_topic + C(mon)", data=post_m).fit(disp=0)
    coef = pd.DataFrame({"term": ["score_per100", "log_len", "ai_topic[T.True]"],
                         "coef": [lg.params[t] for t in ["score_per100", "log_len", "ai_topic[T.True]"]],
                         "se": [lg.bse[t] for t in ["score_per100", "log_len", "ai_topic[T.True]"]],
                         "p": [lg.pvalues[t] for t in ["score_per100", "log_len", "ai_topic[T.True]"]]})
    coef.to_csv(DATA / "logit.csv", index=False)
    fig, ax = plt.subplots(figsize=(5, 5))
    for per, g in m.groupby("period"):
        if g.agent_file.nunique() == 2:
            f, t, _ = roc_curve(g.agent_file, g.score_per100)
            ax.plot(f, t, label=f"{per} (n={len(g)}, pos={g.agent_file.sum()})")
    ax.plot([0, 1], [0, 1], "k:", lw=1); ax.set_xlabel("FPR"); ax.set_ylabel("TPR")
    ax.set_title("README marker score vs agent config file in repo"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "roc.png", dpi=130); plt.close(fig)
    file_rates = m.groupby("period")[AGENT_FILES].apply(lambda x: x.eq(200).mean()).round(4).reset_index()
    return auc, coef, file_rates


if __name__ == "__main__":
    with Timer() as T:
        auc, coef, rates = main()
    print(auc); print(coef); print(rates)
    report_skeleton(EXP, "04 External validation: README score vs AI-agent config files", __doc__, T.s,
                    {"ROC AUC": auc.round(3), "Logit (post-2025, month FE)": coef.round(4),
                     "Agent file prevalence": rates}, [FIG / "roc.png"])
