# 01 PyPI crawl (data collection)

Script: `crawl.py` (resumable). Command: `uv run crawl.py --frac 0.4 --seed 0 --concurrency 24`.
Started 2026-11-05 20:11 UTC, finished in 3,180 s.

- Source: PyPI simple index (932,737 project names, fetched 2026-11-05 20:09 UTC) and the PyPI JSON API.
- Seeded 40% Bernoulli sample: 373,325 names; 362,007 JSON records; 10,718 missing.
- For projects first uploaded 2018-01-01 or later, a second request fetched the first release's own metadata
  (requires_dist and README text as of the first release), so text and dependencies are dated to creation.
- Raw output: `shared_data/raw/pypi_*.jsonl.gz` (699 MB, not committed; regenerate with the command above. PyPI
  content changes over time as projects are deleted, so an exact re-run will differ slightly).
- Fields kept: owner usernames (PyPI ownership roles), release history with upload times and file types, latest and
  first-release requires_dist, README, summary, classifiers, project URLs.

Difficulty: none beyond pandas 3 date parsing (mixed ISO8601 precision needs `format="ISO8601"`).
