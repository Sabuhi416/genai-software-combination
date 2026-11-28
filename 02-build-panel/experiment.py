# /// script
# requires-python = ">=3.11"
# dependencies = ["orjson", "pandas", "pyarrow", "packaging", "matplotlib", "tabulate"]
# ///
"""
Experiment 02: build the package-level panel and validate the crawl against an external benchmark.

Hypothesis / checks:
  (a) Monthly package creation estimated from the 40% sample (count / 0.4) should match Answer.AI's public
      figure (>25,000 new PyPI packages in March 2026, nearly double March 2025) within ~25%.
      Deleted projects are absent from the index, so we expect to undercount somewhat.
  (b) Measurement-coverage check: the share of new packages with parseable first-release dependencies
      (requires_dist) and README text must be tracked over time, because a change in coverage would
      fake a change in recombination.
Outputs: shared_data/packages.parquet (one row per project), data/monthly_counts.csv, figures.
"""
import sys, re, time
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from packaging.requirements import Requirement, InvalidRequirement
from packaging.utils import canonicalize_name

EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP.parent))
from common import iter_raw, SHARED, AI_TOPIC_RE, report_skeleton, Timer

DATA = EXP / "data"; FIG = EXP / "figures"
DATA.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
FRAC = 0.4
GH_RE = re.compile(r"github\.com[/:]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.I)


def parse_deps(rd):
    """Return (base deps, extra-only deps) as canonical names. Base = no 'extra ==' marker."""
    base, extra = set(), set()
    for s in rd or []:
        try:
            r = Requirement(s)
        except InvalidRequirement:
            continue
        n = canonicalize_name(r.name)
        if r.marker is not None and "extra" in str(r.marker):
            extra.add(n)
        else:
            base.add(n)
    return sorted(base), sorted(extra)


def gh_repo(rec):
    urls = [rec.get("home_page") or ""]
    pu = rec.get("project_urls") or {}
    if isinstance(pu, dict):
        urls += list(pu.values())
    for u in urls:
        m = GH_RE.search(u or "")
        if m:
            o, r = m.group(1), m.group(2)
            r = re.sub(r"\.git$", "", r)
            if o.lower() not in {"sponsors", "orgs"}:
                return f"{o}/{r}"
    return None


def owner_of(rec):
    own = rec.get("ownership") or {}
    roles = own.get("roles") or []
    owners = sorted(r["user"] for r in roles if r.get("role") == "Owner")
    return (owners[0] if owners else None), len(roles), own.get("organization")


def main():
    rows = []
    for rec in iter_raw():
        if "_status" in rec:
            continue
        rel = rec.get("releases") or []
        if not rel:
            continue
        o, nroles, org = owner_of(rec)
        fb, fe = parse_deps(rec.get("first_requires_dist")) if "first_version" in rec else ([], [])
        lb, le = parse_deps(rec.get("latest_requires_dist"))
        text = " ".join(filter(None, [rec.get("name"), rec.get("summary"), rec.get("keywords")]))
        rows.append({
            "name": canonicalize_name(rec["name"]),
            "owner": o, "n_roles": nroles, "org": org,
            "author_email": (rec.get("author_email") or "").lower()[:200],
            "first_upload": rel[0]["t"], "last_upload": rel[-1]["t"],
            "n_releases": len(rel),
            "release_times": [r["t"] for r in rel],
            "first_types": ",".join(rel[0]["types"]),
            "has_first_meta": "first_version" in rec,
            "first_requires_dist_present": rec.get("first_requires_dist") is not None,
            "deps_first": fb, "deps_first_extra": fe,
            "deps_latest": lb,
            "summary": rec.get("summary") or "",
            "readme_first": rec.get("first_desc") or "",
            "readme_first_type": rec.get("first_desc_type") or "",
            "readme_latest": rec.get("latest_desc") or "",
            "classifiers": rec.get("classifiers") or [],
            "requires_python": rec.get("requires_python") or "",
            "license": rec.get("license_expression") or rec.get("license") or "",
            "gh_repo": gh_repo(rec),
            "ai_topic": bool(AI_TOPIC_RE.search(text)),
        })
    df = pd.DataFrame(rows)
    df["first_upload"] = pd.to_datetime(df["first_upload"], utc=True, format="ISO8601")
    df["month"] = df["first_upload"].dt.tz_localize(None).dt.to_period("M").dt.to_timestamp()
    df.to_parquet(SHARED / "packages.parquet")
    return df


if __name__ == "__main__":
    with Timer() as T:
        df = main()
        w = df[(df.month >= "2018-01-01") & (df.month <= "2026-10-01")].copy()
        w["has_wheel_first"] = w.first_types.str.contains("bdist_wheel")
        w["has_deps_first"] = w.deps_first.str.len() > 0
        w["has_readme_first"] = w.readme_first.str.len() > 200
        w["has_owner"] = w.owner.notna()
        g = w.groupby("month").agg(
            n=("name", "size"), est_total=("name", lambda s: len(s) / FRAC),
            wheel_share=("has_wheel_first", "mean"), deps_share=("has_deps_first", "mean"),
            readme_share=("has_readme_first", "mean"), ai_topic_share=("ai_topic", "mean"),
            gh_share=("gh_repo", lambda s: s.notna().mean()), owner_share=("has_owner", "mean"),
            mean_ndeps=("deps_first", lambda s: s.str.len().mean()),
        ).reset_index()
        g.to_csv(DATA / "monthly_counts.csv", index=False)

        fig, axes = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
        axes[0].plot(g.month, g.est_total, color="k")
        axes[0].set_ylabel("new projects / month\n(estimated, sample/0.4)")
        axes[0].axvline(pd.Timestamp("2022-11-30"), color="r", ls="--", lw=1)
        for c, lab in [("wheel_share", "first release has wheel"), ("deps_share", "first release lists deps"),
                       ("readme_share", "README > 200 chars"), ("ai_topic_share", "AI/LLM topic"),
                       ("gh_share", "links a GitHub repo")]:
            axes[1].plot(g.month, g[c], label=lab)
        axes[1].axvline(pd.Timestamp("2022-11-30"), color="r", ls="--", lw=1)
        axes[1].set_ylabel("share of new projects"); axes[1].legend(fontsize=8)
        fig.tight_layout(); fig.savefig(FIG / "creation_and_coverage.png", dpi=130); plt.close(fig)

        bench = g[g.month.isin(pd.to_datetime(["2025-03-01", "2026-03-01"]))][["month", "n", "est_total"]]
    print(bench)
    print("rows", len(df), "window", len(w))
    report_skeleton(EXP, "02 Build panel and validate crawl", __doc__, T.s,
                    {"Benchmark months (Answer.AI: Mar-2026 > 25,000, about 2x Mar-2025)": bench,
                     "Yearly coverage": w.assign(y=w.month.dt.year).groupby("y").agg(
                         n=("name", "size"), wheel=("has_wheel_first", "mean"), deps=("has_deps_first", "mean"),
                         readme=("has_readme_first", "mean"), ai_topic=("ai_topic", "mean"),
                         owner=("has_owner", "mean")).round(3).reset_index()},
                    [FIG / "creation_and_coverage.png"])
