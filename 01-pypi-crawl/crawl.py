# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx[http2]>=0.27", "orjson"]
# ///
"""
Experiment 01 (data): resumable crawler for the PyPI JSON API.

For a seeded random sample of project names from the PyPI simple index:
  1. GET https://pypi.org/pypi/<name>/json            (project + release history)
  2. GET https://pypi.org/pypi/<name>/<first>/json    (metadata AS OF the first release:
     requires_dist and README text dated to the package's creation)
Step 2 only for projects whose first upload is on/after 2018-01-01.

Output: shared_data/raw/pypi_<shard>.jsonl.gz, one compact record per project.
Resumable: names already present in any shard are skipped.

Usage: uv run crawl.py --frac 0.2 --seed 0 --concurrency 24
"""
import argparse, asyncio, gzip, os, random, sys, time
from pathlib import Path
import httpx, orjson

SEQ_DIR = Path(__file__).resolve().parent.parent
RAW = SEQ_DIR / "shared_data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
UA = "research-crawler/0.1 (academic study of package metadata; low rate)"
MAX_DESC = 30000


def earliest(files):
    ts = [f["upload_time_iso_8601"] for f in files if f.get("upload_time_iso_8601")]
    return min(ts) if ts else None


def compact(d, first=None):
    info = d["info"]
    rel = []
    for v, files in d.get("releases", {}).items():
        t = earliest(files)
        if t is None:
            continue
        rel.append({
            "v": v, "t": t,
            "types": sorted({f.get("packagetype") for f in files}),
            "yanked": any(f.get("yanked") for f in files),
        })
    rel.sort(key=lambda r: r["t"])
    rec = {
        "name": info.get("name"),
        "summary": info.get("summary"),
        "author": info.get("author"), "author_email": info.get("author_email"),
        "maintainer": info.get("maintainer"), "maintainer_email": info.get("maintainer_email"),
        "home_page": info.get("home_page"), "project_urls": info.get("project_urls"),
        "keywords": info.get("keywords"), "classifiers": info.get("classifiers"),
        "license": (info.get("license") or "")[:200], "license_expression": info.get("license_expression"),
        "requires_python": info.get("requires_python"),
        "latest_version": info.get("version"),
        "latest_requires_dist": info.get("requires_dist"),
        "latest_desc_type": info.get("description_content_type"),
        "latest_desc": (info.get("description") or "")[:MAX_DESC],
        "ownership": d.get("ownership"),
        "releases": rel,
    }
    if first is not None:
        fi = first["info"]
        rec["first_version"] = fi.get("version")
        rec["first_requires_dist"] = fi.get("requires_dist")
        rec["first_desc_type"] = fi.get("description_content_type")
        rec["first_desc"] = (fi.get("description") or "")[:MAX_DESC]
        rec["first_summary"] = fi.get("summary")
        rec["first_files"] = [{"type": u.get("packagetype"), "fn": u.get("filename")} for u in first.get("urls", [])]
    return rec


async def get_json(client, url, tries=4):
    for k in range(tries):
        try:
            r = await client.get(url)
            if r.status_code == 404:
                return None
            if r.status_code == 200:
                return orjson.loads(r.content)
            await asyncio.sleep(2 ** k)
        except (httpx.HTTPError, orjson.JSONDecodeError):
            await asyncio.sleep(2 ** k)
    return "ERR"


async def worker(name_q, client, out, stats):
    while True:
        name = await name_q.get()
        if name is None:
            name_q.task_done(); return
        d = await get_json(client, f"https://pypi.org/pypi/{name}/json")
        if d is None or d == "ERR":
            out.write(orjson.dumps({"name": name, "_status": "missing" if d is None else "error"}) + b"\n")
            stats["miss"] += 1
        else:
            first = None
            rel = [(earliest(f), v) for v, f in d.get("releases", {}).items() if earliest(f)]
            if rel:
                t0, v0 = min(rel)
                if t0 >= "2018-01-01":
                    f = await get_json(client, f"https://pypi.org/pypi/{name}/{v0}/json")
                    if isinstance(f, dict):
                        first = f
            rec = compact(d, first)
            rec["_query_name"] = name
            out.write(orjson.dumps(rec) + b"\n")
            stats["ok"] += 1
        stats["n"] += 1
        if stats["n"] % 2000 == 0:
            el = time.time() - stats["t0"]
            print(f"{stats['n']} done ({stats['ok']} ok, {stats['miss']} miss) {stats['n']/el:.1f}/s", flush=True)
            out.flush()
        name_q.task_done()


def done_names():
    s = set()
    for p in RAW.glob("pypi_*.jsonl.gz"):
        try:
            with gzip.open(p, "rb") as f:
                for line in f:
                    try:
                        s.add(orjson.loads(line)["_query_name" if b"_query_name" in line else "name"])
                    except Exception:
                        pass
        except EOFError:
            pass
    return s


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frac", type=float, default=0.2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--concurrency", type=int, default=24)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    idx = orjson.loads((SEQ_DIR / "shared_data" / "simple_index.json").read_bytes())
    names = sorted(p["name"] for p in idx["projects"])
    rng = random.Random(a.seed)
    sample = [n for n in names if rng.random() < a.frac]
    (SEQ_DIR / "shared_data" / f"sample_frac{a.frac}_seed{a.seed}.txt").write_text("\n".join(sample))
    done = done_names()
    todo = [n for n in sample if n not in done]
    if a.limit:
        todo = todo[: a.limit]
    print(f"index {len(names)}, sample {len(sample)}, done {len(done)}, todo {len(todo)}", flush=True)
    shard = RAW / f"pypi_{int(time.time())}.jsonl.gz"
    q = asyncio.Queue()
    for n in todo:
        q.put_nowait(n)
    for _ in range(a.concurrency):
        q.put_nowait(None)
    stats = {"n": 0, "ok": 0, "miss": 0, "t0": time.time()}
    limits = httpx.Limits(max_connections=a.concurrency, max_keepalive_connections=a.concurrency)
    async with httpx.AsyncClient(http2=True, timeout=30, headers={"User-Agent": UA}, limits=limits) as client:
        with gzip.open(shard, "wb", compresslevel=5) as out:
            ws = [asyncio.create_task(worker(q, client, out, stats)) for _ in range(a.concurrency)]
            await asyncio.gather(*ws)
    print(f"finished {stats} in {time.time()-stats['t0']:.0f}s", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
