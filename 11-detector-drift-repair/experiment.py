# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "scikit-learn", "pyfixest>=0.30"]
# ///
"""
Experiment 11: can the README detector be repaired for the agentic era? (follows 03 and 04)

Experiment 04 found that the 2024-selected marker vocabulary does not predict AI-agent config files in
2025-2026 repos (AUC 0.53), and the 03 follow-up found near-total vocabulary turnover between 2024 and 2026
(10 of the top 100 excess words shared). Two tests:

(a) Era-matched unsupervised detector: select excess words (same Kobak-style method, length-reweighted,
    owner-diversity filter, topical words removed) on a random half of 2025-2026 READMEs ("select" half),
    score the other half. Validate against agent files ONLY for repos whose package is in the held-out half.
(b) Upper bound on the signal in README text: 5-fold cross-validated TF-IDF + logistic regression predicting
    agent-file presence directly (supervised; only tells us how much README text carries).
Pre-registered bar for usefulness (as in 04): AUC > 0.65.
"""
import sys, re, importlib.util
from pathlib import Path
from collections import Counter
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict, StratifiedKFold

EXP = Path(__file__).resolve().parent
SEQ = EXP.parent
sys.path.insert(0, str(SEQ))
from common import SHARED, AGENT_FILES, report_skeleton, Timer
spec = importlib.util.spec_from_file_location("e03", SEQ / "03-excess-vocabulary" / "experiment.py")
e03 = importlib.util.module_from_spec(spec); spec.loader.exec_module(e03)
DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
TOPICAL = re.compile(r"^(llms?|gpt.*|openai|ai|chatgpt|claude|anthropic|gemini|langchain|ollama|mcp|agents?|"
                     r"agentic|prompts?|rag|embeddings?|model|models|tokens?|sdk|cursor|copilot|codex|uv|"
                     r"pyproject|ruff|pydantic|fastapi|async|asyncio|server|api|apis|tools?|cli|json|md)$")


def auc_ci(y, s, B=500):
    rng = np.random.default_rng(0); y = np.asarray(y); s = np.asarray(s); bs = []
    for _ in range(B):
        i = rng.integers(0, len(y), len(y))
        if y[i].min() != y[i].max():
            bs.append(roc_auc_score(y[i], s[i]))
    return roc_auc_score(y, s), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def main():
    df = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "owner", "month", "readme_first", "gh_repo"])
    df = df[(df.month >= "2018-01-01") & (df.month <= "2026-10-01") & (df.readme_first.str.len() >= 200)].copy()
    df["year"] = df.month.dt.year
    df = df[df.year.isin([2020, 2021]) | (df.year >= 2025)].copy()
    df["toks"] = df.readme_first.map(e03.tokens)
    df["n_tokens"] = df.readme_first.map(lambda x: len(e03.WORD_RE.findall(e03.CODE_RE.sub(" ", x.lower()))))
    edges = np.quantile(df.n_tokens, np.linspace(0, 1, 11)[1:-1]); df["lbin"] = np.searchsorted(edges, df.n_tokens)
    rng = np.random.default_rng(1)
    df["split"] = np.where(rng.random(len(df)) < 0.5, "select", "holdout")
    sel = df[(df.year >= 2025) & (df.split == "select")]
    w = sel.lbin.value_counts(normalize=True).sort_index()

    def rw(sub):
        out = Counter()
        for b, wb in w.items():
            docs = sub[sub.lbin == b].toks.tolist()
            c = Counter()
            for d in docs:
                c.update(d)
            for k, v in c.items():
                out[k] += wb * v / max(len(docs), 1)
        return out
    p20, p21 = rw(df[df.year == 2020]), rw(df[df.year == 2021])
    c = Counter()
    for t in sel.toks:
        c.update(t)
    rows = []
    T = 2025.5  # midpoint of the 2025-2026 selection window
    for wd, k in c.items():
        p = k / len(sel)
        if p < 0.005:
            continue
        a, b = p20.get(wd, 0), p21.get(wd, 0)
        q = b + (T - 2021) * max(b - a, 0)
        rows.append({"word": wd, "p": p, "q": q, "ratio": p / max(q, 1e-4), "gap": p - q})
    ex = pd.DataFrame(rows)
    ex = ex[((ex.ratio > 2) & (ex.p > 0.005)) | ((ex.gap > 0.01) & (ex.ratio > 1.5))]
    ex = ex[~ex.word.map(lambda x: bool(TOPICAL.match(x)))]
    cand = set(ex.word); oc = {x: Counter() for x in cand}
    for o, t in zip(sel.owner.fillna("?"), sel.toks):
        for x in t & cand:
            oc[x][o] += 1
    ex["n_owners"] = ex.word.map(lambda x: len(oc[x]))
    ex["top_owner_share"] = ex.word.map(lambda x: max(oc[x].values()) / sum(oc[x].values()))
    ex = ex[(ex.n_owners >= 100) & (ex.top_owner_share <= 0.05)].sort_values("gap", ascending=False)
    ex.to_csv(DATA / "markers_2025_26.csv", index=False)
    M = set(ex.word)
    df["score26"] = df.toks.map(lambda t: len(t & M))
    df["score26_per100"] = 100 * df.score26 / df.n_tokens.clip(lower=20)
    # placebo trajectory of the new score on held-out data
    traj = df[df.split == "holdout"].groupby("year").agg(score26=("score26", "mean"), per100=("score26_per100", "mean"),
                                                         n=("name", "size")).reset_index()
    # validation against agent files (held-out half only)
    chk = pd.read_csv(SEQ / "04-validate-agent-files" / "data" / "agent_files.csv")
    chk = chk[chk["README.md"].isin([200, 404])]
    chk = chk[chk[AGENT_FILES + ["README.md"]].eq(200).any(axis=1)].copy()
    chk["agent_file"] = chk[AGENT_FILES].eq(200).any(axis=1).astype(int)
    v = df[(df.year >= 2025)].dropna(subset=["gh_repo"]).drop_duplicates("gh_repo").merge(chk[["gh_repo", "agent_file"]], on="gh_repo")
    vh = v[v.split == "holdout"]
    res = []
    for col in ["score26", "score26_per100", "n_tokens"]:
        a, lo, hi = auc_ci(vh.agent_file, vh[col])
        res.append({"test": f"(a) held-out, {col}", "n": len(vh), "n_pos": int(vh.agent_file.sum()), "auc": a, "lo": lo, "hi": hi})
    # (b) supervised upper bound on all validated 2025+ repos
    tf = TfidfVectorizer(min_df=3, max_features=30000, ngram_range=(1, 2), sublinear_tf=True)
    X = tf.fit_transform(v.readme_first.map(lambda s: e03.CODE_RE.sub(" ", s)))
    pred = cross_val_predict(LogisticRegression(C=2.0, max_iter=2000), X, v.agent_file,
                             cv=StratifiedKFold(5, shuffle=True, random_state=0), method="predict_proba")[:, 1]
    a, lo, hi = auc_ci(v.agent_file, pred)
    res.append({"test": "(b) supervised TF-IDF LR, 5-fold CV", "n": len(v), "n_pos": int(v.agent_file.sum()), "auc": a, "lo": lo, "hi": hi})
    lr = LogisticRegression(C=2.0, max_iter=2000).fit(X, v.agent_file)
    coefs = pd.Series(lr.coef_[0], index=tf.get_feature_names_out()).sort_values()
    top = pd.DataFrame({"neg_terms": coefs.head(25).index, "pos_terms": coefs.tail(25).index[::-1]})
    res = pd.DataFrame(res); res.to_csv(DATA / "validation.csv", index=False)
    top.to_csv(DATA / "supervised_top_terms.csv", index=False)
    traj.to_csv(DATA / "score26_trajectory.csv", index=False)
    # (c) robustness of experiment 08's main result with the era-matched detector, held-out half, 2025-2026
    import pyfixest as pf
    thr = df[df.year.isin([2020, 2021]) & (df.split == "holdout")].score26_per100.quantile(0.95)
    a8 = pd.read_parquet(SEQ / "08-individual-vs-collective" / "data" / "analysis_sample.parquet")
    a8 = a8[a8.month >= "2025-01-01"].merge(df[["name", "score26_per100", "split"]].rename(columns={"split": "split11"}), on="name")
    a8 = a8[a8.split11 == "holdout"].copy()
    a8["marked26"] = (a8.score26_per100 > thr).astype(int)
    rob = []
    for y in ["global_new", "new_to_owner"]:
        for fe in ["mon", "owner + mon"]:
            d = a8.dropna(subset=[y])
            f = pf.feols(f"{y} ~ marked26 + log_len + ai_topic + C(ndbin) | {fe}", data=d, vcov={"CRV1": "owner"})
            t = f.tidy().loc["marked26"]
            rob.append({"outcome": y, "fe": fe, "coef": t["Estimate"], "se": t["Std. Error"], "p": t["Pr(>|t|)"],
                        "n": f._N, "marked_share": d.marked26.mean()})
    rob = pd.DataFrame(rob); rob.to_csv(DATA / "h4_robustness_era_detector.csv", index=False)
    print(rob.round(4).to_string())
    return ex, res, traj, top


if __name__ == "__main__":
    with Timer() as T:
        ex, res, traj, top = main()
    print(len(ex), "markers:", ex.word.head(50).tolist()); print(res.round(3).to_string()); print(traj.round(3)); print(top.to_string())
    report_skeleton(EXP, "11 Detector drift repair and validation", __doc__, T.s,
                    {"Validation": res.round(3), "Held-out score trajectory": traj.round(3),
                     "Top 2025-26 markers": ex.head(40).round(4), "Supervised top terms": top}, [])
