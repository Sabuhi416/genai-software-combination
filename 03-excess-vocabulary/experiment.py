# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "scikit-learn"]
# ///
"""
Experiment 03: excess-vocabulary measure of LLM-style writing in PyPI READMEs (H1, part 1).

Method (Kobak et al. 2024, "Delving into ChatGPT usage in academic writing through excess vocabulary",
adapted): for each token, document frequency p_y = share of first-release READMEs in year y containing it.
Counterfactual for target year T from the two pre-ChatGPT years (2020, 2021):
    q_T = p_2021 + (T - 2021) * max(p_2021 - p_2020, 0)
Excess gap  d = p_T - q_T ; excess ratio r = p_T / q_T.
Marker words are SELECTED on a random half of 2024 READMEs ("selection split"), then evaluated on the
held-out half of 2024, on 2025 and 2026, and on pre-period years (placebo: should show no excess).

Pre-registered expectation: marker vocabulary resembles that found in science (delve, seamless,
comprehensive, robust, streamline...) plus README-specific items (emoji). Doc-level score
(= number of distinct marker tokens) is flat 2018-2022 and rises after 2022-12.

Outputs: data/excess_words.csv, data/marker_words.txt, data/monthly_score.csv,
shared_data/llm_score.parquet (name, score, n_tokens) for later experiments.
"""
import sys, re, json
from pathlib import Path
from collections import Counter
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import SHARED, report_skeleton, Timer

DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
RNG = np.random.default_rng(0)

WORD_RE = re.compile(r"[a-z][a-z'-]{1,30}")
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅]")
CODE_RE = re.compile(r"```.*?```", re.S)
URL_RE = re.compile(r"https?://\S+")
HTML_RE = re.compile(r"<[^>]+>")


def tokens(text: str) -> set:
    t = CODE_RE.sub(" ", text)
    t = URL_RE.sub(" ", t)
    t = HTML_RE.sub(" ", t)
    toks = set(WORD_RE.findall(t.lower()))
    toks |= {"EMOJI:" + e for e in EMOJI_RE.findall(t)}
    return toks


def doc_freq(docs):
    c = Counter()
    for d in docs:
        c.update(d)
    n = len(docs)
    return {w: k / n for w, k in c.items()}, n


def main():
    df = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "owner", "month", "readme_first", "summary", "ai_topic"])
    df = df[(df.month >= "2018-01-01") & (df.month <= "2026-10-01")]
    df = df[df.readme_first.str.len() >= 200].copy()
    df["year"] = df.month.dt.year
    df["toks"] = df.readme_first.map(tokens)
    df["n_tokens"] = df.readme_first.map(lambda s: len(WORD_RE.findall(CODE_RE.sub(" ", s.lower()))))
    df["split"] = np.where(RNG.random(len(df)) < 0.5, "select", "holdout")

    # Length-reweighted counterfactual: README length grew over time, and longer documents contain more
    # distinct words. Pre-period frequencies are computed within length deciles and reweighted to the
    # length distribution of the target sample.
    edges = np.quantile(df.n_tokens, np.linspace(0, 1, 11)[1:-1])
    df["lbin"] = np.searchsorted(edges, df.n_tokens)
    sel = df[(df.year == 2024) & (df.split == "select")]
    target_w = sel.lbin.value_counts(normalize=True).sort_index()

    def reweighted(sub, w):
        out = Counter(); 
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
    p20 = reweighted(df[df.year == 2020], target_w)
    p21 = reweighted(df[df.year == 2021], target_w)
    psel, nsel = doc_freq(sel.toks.tolist())
    floor = 1.0 / (df.year == 2021).sum()
    rows = []
    for w, p in psel.items():
        if p < 0.002:
            continue
        a, b = p20.get(w, 0.0), p21.get(w, 0.0)
        q = b + 3 * max(b - a, 0.0)
        rows.append({"word": w, "p2020": a, "p2021": b, "q2024": q, "p2024_select": p,
                     "gap": p - q, "ratio": p / max(q, floor)})
    ex = pd.DataFrame(rows)
    # Kobak criteria (adapted): ratio > 2 for rarer words, or gap > 0.01 for common words.
    ex["marker"] = ((ex.ratio > 2.0) & (ex.p2024_select > 0.005)) | ((ex.gap > 0.01) & (ex.ratio > 1.5))
    # exclude tokens that name AI products or are explicit disclosures: they measure topic, not style
    topical = re.compile(r"^(llms?|gpt.*|openai|ai|chatgpt|claude|anthropic|gemini|langchain|ollama|mcp|agents?|"
                         r"agentic|prompts?|rag|embeddings?|model|models|uv|pyproject|toml|ruff|hatchling|"
                         r"pydantic|fastapi|async|asyncio|typer|llama|mistral|deepseek|qwen|copilot|cursor|"
                         r"generated|generate|chat|tools?|tooling|server|api|apis)$")
    ex["topical"] = ex.word.map(lambda w: bool(topical.match(w)))
    # owner-diversity filter: template text from bulk uploaders (e.g. one org's boilerplate) is not LLM style.
    # A marker must occur in READMEs of >= 100 distinct owners and no owner may hold > 5% of its occurrences.
    cand = set(ex[ex.marker & ~ex.topical].word)
    occ = {w: Counter() for w in cand}
    for o, t in zip(sel.owner.fillna("?"), sel.toks):
        for w in t & cand:
            occ[w][o] += 1
    ex["n_owners"] = ex.word.map(lambda w: len(occ[w]) if w in occ else np.nan)
    ex["top_owner_share"] = ex.word.map(lambda w: max(occ[w].values()) / sum(occ[w].values()) if w in occ and occ[w] else np.nan)
    ex["template"] = (ex.n_owners < 100) | (ex.top_owner_share > 0.05)
    ex.loc[ex.template.isna(), "template"] = False
    ex = ex.sort_values("gap", ascending=False)
    ex.to_csv(DATA / "excess_words.csv", index=False)
    markers = ex[ex.marker & ~ex.topical & ~ex.template.astype(bool)].word.tolist()
    (DATA / "marker_words.txt").write_text("\n".join(markers))

    # evaluate per year: frequency of each top marker, and union "any of top-K markers"
    top = ex[ex.marker & ~ex.topical & ~ex.template.astype(bool)].head(30).word.tolist()
    mset = set(markers)
    df["score"] = df.toks.map(lambda t: len(t & mset))
    df["score_top30"] = df.toks.map(lambda t: len(t & set(top)))
    held = df[(df.split == "holdout") | (df.year != 2024)]
    yr = held.groupby("year").agg(n=("name", "size"), mean_score=("score", "mean"),
                                   share_score_ge3=("score", lambda s: (s >= 3).mean()),
                                   mean_top30=("score_top30", "mean")).reset_index()
    for w in top[:12]:
        yr[w] = [held[held.year == y].toks.map(lambda t: w in t).mean() for y in yr.year]
    yr.to_csv(DATA / "yearly_marker_freq.csv", index=False)

    # Kobak-style lower bound on the LLM-assisted share: excess frequency of "contains any of the top-10
    # markers", counterfactual = 2020-2021 linear extrapolation, length-reweighted to each target year.
    top10 = set(top[:10])
    df["any10"] = df.toks.map(lambda t: bool(t & top10))
    def rw_rate(sub, w):
        r = sub.groupby("lbin").any10.mean()
        return float((r.reindex(w.index).fillna(0) * w).sum())
    lb = []
    for y in range(2018, 2027):
        tgt = held[held.year == y]
        if len(tgt) == 0:
            continue
        wy = tgt.lbin.value_counts(normalize=True).sort_index()
        a = rw_rate(df[df.year == 2020], wy); b = rw_rate(df[df.year == 2021], wy)
        q = b + max(y - 2021, 0) * max(b - a, 0.0) if y >= 2021 else np.nan
        p = df.loc[tgt.index, "any10"].mean()
        lb.append({"year": y, "p_any_top10": p, "counterfactual": q, "excess_lower_bound": p - q if q == q else np.nan})
    lb = pd.DataFrame(lb); lb.to_csv(DATA / "lower_bound.csv", index=False)
    yr = yr.merge(lb, on="year", how="left")

    mon = held.groupby("month").agg(n=("name", "size"), mean_score=("score", "mean"),
                                     share_ge3=("score", lambda s: (s >= 3).mean())).reset_index()
    mon.to_csv(DATA / "monthly_score.csv", index=False)

    # length control: score per 100 tokens to check score is not just README length
    df["score_per100"] = 100 * df.score / df.n_tokens.clip(lower=20)
    df[["name", "score", "score_top30", "score_per100", "n_tokens", "split"]].to_parquet(SHARED / "llm_score.parquet")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    for w in top[:8]:
        axes[0].plot(yr.year, yr[w], marker="o", label=w.replace("EMOJI:", "emoji "))
    axes[0].axvline(2022.9, color="r", ls="--", lw=1)
    axes[0].set_ylabel("share of READMEs containing token"); axes[0].legend(fontsize=7)
    axes[0].set_title("Top excess tokens (selected on 2024 half; plotted on held-out data)")
    m = mon[mon.n >= 30]
    axes[1].plot(m.month, m.share_ge3, color="k")
    axes[1].axvline(pd.Timestamp("2022-11-30"), color="r", ls="--", lw=1)
    axes[1].set_ylabel("share of READMEs with >= 3 marker tokens")
    axes[1].set_title("Document-level marker score, by month of first upload")
    fig.tight_layout(); fig.savefig(FIG / "excess_vocab.png", dpi=130); plt.close(fig)
    return ex, yr, markers


if __name__ == "__main__":
    with Timer() as T:
        ex, yr, markers = main()
    print(len(markers), "markers;", markers[:60])
    print(yr[["year", "n", "mean_score", "share_score_ge3"]])
    report_skeleton(EXP, "03 Excess vocabulary in PyPI READMEs", __doc__, T.s,
                    {"Top 40 excess tokens (2024 selection split)": ex.head(40).round(4),
                     "Held-out yearly score": yr.round(4)},
                    [FIG / "excess_vocab.png"])
