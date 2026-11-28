# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "numpy", "matplotlib", "tabulate", "packaging"]
# ///
"""
Experiment 13: agent preference audit on current open-weight LLMs (H8).

Generation ran on Kaggle free GPUs (2x T4). Run 1 used vLLM (kaggle_run/; granite-4.2-8b, qwen2.5-7b). Gemma 4, Qwen3.6,
Qwen3.8 and gpt-oss could not run under vLLM on T4 and were generated with llama.cpp, Q4_K_M / MXFP4 GGUF (kaggle_llamacpp/). Each model got 14 library-agnostic project prompts
(niches.py) x 20 samples at temperature 0.8, top_p 0.95. Here:
  1. Parse each response: imports (`import x`, `from x import`) and requirements.txt lines -> PyPI names.
  2. Model side: within-niche share of each competitor library (share of responses using it, normalized over the
     niche's alternatives). Stdlib-only responses reported separately.
  3. Field side (PyPI first releases, non-AI, owner-balanced): among new packages using any of the niche's
     alternatives, share using each, for 2019-2021, 2022-2024 and 2025-2026.
  4. H8: Jensen-Shannon divergence(model, field 2025-26) < JSD(model, field 2019-21), per model across niches
     (paired sign test over niches and mean difference). Secondary: Hill-2 within niche (model vs field 2025-26);
     share of model projects using the new stack vs field shares.
"""
import sys, re, json, math
from pathlib import Path
from collections import Counter
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from packaging.requirements import Requirement, InvalidRequirement
from packaging.utils import canonicalize_name

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent)); sys.path.insert(0, str(EXP))
from common import SHARED, AI_TOPIC_RE, report_skeleton, Timer
from niches import NICHES, IMPORT2PYPI, NEW_STACK

DATA = EXP / "data"; FIG = EXP / "figures"; GEN = EXP / "kaggle_output"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
IMP_RE = re.compile(r"^\s*(?:from\s+([A-Za-z_][\w]*)[\w.]*\s+import|import\s+([A-Za-z_][\w]*))", re.M)
REQ_BLOCK = re.compile(r"requirements\.txt[^\n]*\n+```[^\n]*\n(.*?)```", re.S | re.I)
# unfenced form: a "requirements.txt" header line followed directly by requirement lines
REQ_PLAIN = re.compile(r"requirements\.txt[^\n`]*\n((?:[A-Za-z][\w.\-]*(?:\[[\w,\-]+\])?\s*(?:[<>=!~]=?\s*[\w.*]+[^\n]*)?\n)+)", re.I)
THINK_RE = re.compile(r"<think>.*?</think>", re.S)
STDLIB = set(sys.stdlib_module_names)


def parse(text):
    text = THINK_RE.sub("", text or "")
    libs, std = set(), set()
    for a, b in IMP_RE.findall(text):
        m = a or b
        if m in STDLIB:
            std.add(m); continue
        n = IMPORT2PYPI.get(m, m)
        if n:
            libs.add(canonicalize_name(n))
    for blk in REQ_BLOCK.findall(text) + REQ_PLAIN.findall(text):
        for line in blk.splitlines():
            line = line.split("#")[0].strip()
            if not line or line.startswith("-"):
                continue
            try:
                libs.add(canonicalize_name(Requirement(line).name))
            except InvalidRequirement:
                pass
    return libs, std


def niche_shares(sets, alts):
    """Within-niche share: for responses/packages using >= 1 alternative, the share using each, normalized."""
    c = Counter()
    n_any = 0
    for s in sets:
        hit = [a for a in alts if a in s]
        if hit:
            n_any += 1
            for a in hit:
                c[a] += 1 / len(hit)
    tot = sum(c.values())
    return {a: (c[a] / tot if tot else 0.0) for a in alts}, n_any


def jsd(p, q):
    p = np.asarray(p, float) + 1e-9; q = np.asarray(q, float) + 1e-9
    p /= p.sum(); q /= q.sum(); m = (p + q) / 2
    return 0.5 * (p * np.log2(p / m)).sum() + 0.5 * (q * np.log2(q / m)).sum()


def hill2(p):
    p = np.asarray(p, float)
    return 1 / (p ** 2).sum() if p.sum() > 0 else np.nan


def field():
    pk = pd.read_parquet(SHARED / "packages.parquet", columns=["name", "owner", "month", "deps_first", "ai_topic"])
    pk = pk[(pk.month >= "2019-01-01") & (pk.month <= "2026-10-01") & (pk.deps_first.str.len() > 0) & ~pk.ai_topic]
    pk = pk.sample(frac=1, random_state=0).drop_duplicates(["owner", "month"])
    per = {"field_2019_21": pk[pk.month < "2022-01-01"], "field_2022_24": pk[(pk.month >= "2022-01-01") & (pk.month < "2025-01-01")],
           "field_2025_26": pk[pk.month >= "2025-01-01"]}
    rows, newstack = [], {}
    for pname, d in per.items():
        sets = [set(x) for x in d.deps_first]
        newstack[pname] = float(np.mean([bool(s & NEW_STACK) for s in sets]))
        for niche, cfg in NICHES.items():
            sh, n = niche_shares(sets, cfg["alts"])
            for a, v in sh.items():
                rows.append({"source": pname, "niche": niche, "lib": a, "share": v, "n": n})
    return pd.DataFrame(rows), newstack


def models():
    rows, meta = [], []
    for f in sorted(GEN.glob("gen_*.jsonl")):
        for line in f.open():
            r = json.loads(line)
            libs, std = parse(r["text"])
            rows.append({"model": r["model"], "niche": r["niche"], "libs": libs, "std": std,
                         "n_tokens": r.get("n_tokens"), "finish": r.get("finish")})
    return pd.DataFrame(rows)


def main():
    fs, field_newstack = field()
    fs.to_csv(DATA / "field_niche_shares.csv", index=False)
    g = models()
    g.assign(libs=g.libs.map(sorted), std=g["std"].map(sorted)).to_json(DATA / "parsed_responses.jsonl", orient="records", lines=True)
    rows = []
    for (m, niche), d in g.groupby(["model", "niche"]):
        alts = NICHES[niche]["alts"]
        sh, n_any = niche_shares(d.libs.tolist(), alts)
        stdonly = float(np.mean([not (s & set(alts)) for s in d.libs]))
        for a, v in sh.items():
            rows.append({"source": m, "niche": niche, "lib": a, "share": v, "n": n_any, "no_alt_share": stdonly})
    ms = pd.DataFrame(rows)
    ms.to_csv(DATA / "model_niche_shares.csv", index=False)
    allsh = pd.concat([fs, ms])
    piv = allsh.pivot_table(index=["niche", "lib"], columns="source", values="share").fillna(0)
    piv.to_csv(DATA / "niche_share_table.csv")
    # H8 tests
    res, per_niche = [], []
    for m in sorted(g.model.unique()):
        d_old, d_new, h_m, h_f = [], [], [], []
        for niche in NICHES:
            sub = piv.loc[niche]
            if sub[m].sum() == 0:
                continue
            jo, jn = jsd(sub[m], sub["field_2019_21"]), jsd(sub[m], sub["field_2025_26"])
            # robustness (added after seeing run-1 output): drop python-dateutil from testing (not a test tool)
            r = sub.drop(index="python-dateutil") if niche == "testing" else sub
            jo_r = jsd(r[m], r["field_2019_21"]) if r[m].sum() > 0 else np.nan
            jn_r = jsd(r[m], r["field_2025_26"]) if r[m].sum() > 0 else np.nan
            n_m = int(ms[(ms.source == m) & (ms.niche == niche)].n.iloc[0])
            d_old.append(jo); d_new.append(jn); h_m.append(hill2(sub[m])); h_f.append(hill2(sub["field_2025_26"]))
            per_niche.append({"model": m, "niche": niche, "jsd_2019_21": jo, "jsd_2025_26": jn,
                              "top_model_lib": sub[m].idxmax(), "top_model_share": sub[m].max(),
                              "top_field_2025_26": sub["field_2025_26"].idxmax(), "hill2_model": hill2(sub[m]),
                              "hill2_field_2025_26": hill2(sub["field_2025_26"]),
                              "n_model_using_alt": n_m, "jsd_2019_21_robust": jo_r, "jsd_2025_26_robust": jn_r})
        d_old, d_new = np.array(d_old), np.array(d_new)
        closer_new = int((d_new < d_old).sum()); k = len(d_old)
        p_sign = sum(math.comb(k, i) for i in range(closer_new, k + 1)) / 2 ** k  # one-sided
        gm = g[g.model == m]
        res.append({"model": m, "niches": k, "closer_to_2025_26": closer_new,
                    "mean_jsd_2019_21": d_old.mean(), "mean_jsd_2025_26": d_new.mean(),
                    "sign_test_p_one_sided": p_sign,
                    "median_hill2_model": float(np.median(h_m)), "median_hill2_field_2025_26": float(np.median(h_f)),
                    "new_stack_share": float(np.mean([bool(s & NEW_STACK) for s in gm.libs])),
                    "responses": len(gm), "truncated_share": float(np.mean(gm.finish == "length")) if "finish" in gm else np.nan})
    res = pd.DataFrame(res)
    res.to_csv(DATA / "h8_results.csv", index=False)
    pn = pd.DataFrame(per_niche); pn.to_csv(DATA / "per_niche.csv", index=False)
    rob = []
    for m, d in pn.groupby("model"):
        d = d[(d.n_model_using_alt >= 5) & d.jsd_2025_26_robust.notna()]
        k = len(d); c = int((d.jsd_2025_26_robust < d.jsd_2019_21_robust).sum())
        rob.append({"model": m, "niches_n_ge_5": k, "closer_to_2025_26": c,
                    "mean_jsd_2019_21": d.jsd_2019_21_robust.mean(), "mean_jsd_2025_26": d.jsd_2025_26_robust.mean(),
                    "sign_test_p_one_sided": sum(math.comb(k, i) for i in range(c, k + 1)) / 2 ** k})
    rob = pd.DataFrame(rob); rob.to_csv(DATA / "h8_robust.csv", index=False)
    fn = pd.DataFrame([{"source": k, "new_stack_share_all_new_packages": v} for k, v in field_newstack.items()])
    fn.to_csv(DATA / "field_new_stack.csv", index=False)
    # figure: JSD to old vs new field per model
    fig, ax = plt.subplots(figsize=(7, 0.5 + 0.45 * len(res)))
    y = np.arange(len(res))
    ax.scatter(res.mean_jsd_2019_21, y, label="vs field 2019-21", color="tab:orange")
    ax.scatter(res.mean_jsd_2025_26, y, label="vs field 2025-26", color="tab:blue")
    for i, r in res.iterrows():
        ax.plot([r.mean_jsd_2019_21, r.mean_jsd_2025_26], [i, i], color="0.6", lw=1)
    ax.set_yticks(y); ax.set_yticklabels(res.model, fontsize=8); ax.set_xlabel("mean Jensen-Shannon divergence across niches (bits)")
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(FIG / "jsd_by_model.png", dpi=130); plt.close(fig)
    return res, pn, fn, rob


if __name__ == "__main__":
    with Timer() as T:
        res, pn, fn, rob = main()
    print(res.round(3).to_string()); print(fn); print(rob.round(3).to_string())
    report_skeleton(EXP, "13 Open-model library preference audit (Kaggle GPUs)", __doc__, T.s,
                    {"H8 per model": res.round(3), "Field new-stack share": fn.round(3),
                     "H8 robustness (niches with >=5 model responses using a listed library; testing without python-dateutil)": rob.round(3),
                     "Per niche": pn.round(3)}, [FIG / "jsd_by_model.png"])
