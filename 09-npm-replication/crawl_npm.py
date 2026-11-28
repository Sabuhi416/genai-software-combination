# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx[http2]>=0.27", "orjson"]
# ///
"""
npm crawler for the replication (experiment 09). Seeded random sample of names from the
`all-the-package-names` 2.0.2615 package (4.64M names, published 2026-11-05).
Per package: GET https://registry.npmjs.org/<name> (full packument); keep creation time, first and latest
version runtime dependencies, maintainers, repository URL, latest README (npm stores only the latest).
Output: shared_data/npm_raw/npm_<ts>.jsonl.gz. Resumable.
"""
import argparse, asyncio, gzip, random, time
from pathlib import Path
from urllib.parse import quote
import httpx, orjson

SEQ = Path(__file__).resolve().parent.parent
OUT = SEQ / "shared_data" / "npm_raw"; OUT.mkdir(parents=True, exist_ok=True)
NAMES = SEQ / "shared_data" / "npm_names" / "package" / "names.json"
MAXBYTES = 8_000_000


def compact(d, qname):
    t = d.get("time") or {}
    vers = d.get("versions") or {}
    vt = sorted((ts, v) for v, ts in t.items() if v in vers)
    if not vt:
        return {"_query_name": qname, "_status": "noversions"}
    first_v, last_v = vt[0][1], vt[-1][1]
    fv, lv = vers[first_v], vers[last_v]
    repo = d.get("repository") or lv.get("repository") or {}
    return {"_query_name": qname, "name": d.get("name"), "created": t.get("created") or vt[0][0],
            "n_versions": len(vt), "version_times": [x[0] for x in vt],
            "first_version": first_v, "first_deps": sorted((fv.get("dependencies") or {}).keys()),
            "latest_deps": sorted((lv.get("dependencies") or {}).keys()),
            "first_dev_deps_n": len(fv.get("devDependencies") or {}),
            "publisher": (fv.get("_npmUser") or {}).get("name"),
            "maintainers": [m.get("name") for m in (d.get("maintainers") or []) if isinstance(m, dict)],
            "description": (d.get("description") or "")[:500],
            "keywords": d.get("keywords") if isinstance(d.get("keywords"), list) else [],
            "repo": repo.get("url") if isinstance(repo, dict) else str(repo),
            "readme": (d.get("readme") or "")[:30000]}


async def worker(q, client, out, st):
    while True:
        n = await q.get()
        if n is None:
            return
        rec = None
        for k in range(4):
            try:
                async with client.stream("GET", "https://registry.npmjs.org/" + quote(n, safe="@")) as r:
                    if r.status_code == 404:
                        rec = {"_query_name": n, "_status": "missing"}; break
                    if r.status_code != 200:
                        await asyncio.sleep(2 ** k); continue
                    buf = bytearray()
                    async for ch in r.aiter_bytes():
                        buf += ch
                        if len(buf) > MAXBYTES:
                            break
                    if len(buf) > MAXBYTES:
                        rec = {"_query_name": n, "_status": "toolarge"}; break
                    rec = compact(orjson.loads(bytes(buf)), n); break
            except (httpx.HTTPError, orjson.JSONDecodeError):
                await asyncio.sleep(2 ** k)
        if rec is None:
            rec = {"_query_name": n, "_status": "error"}
        out.write(orjson.dumps(rec) + b"\n")
        st["n"] += 1
        if st["n"] % 2000 == 0:
            print(f"{st['n']} {st['n']/(time.time()-st['t0']):.1f}/s", flush=True); out.flush()


def done():
    s = set()
    for p in OUT.glob("npm_*.jsonl.gz"):
        try:
            with gzip.open(p, "rb") as f:
                for line in f:
                    try: s.add(orjson.loads(line)["_query_name"])
                    except Exception: pass
        except (EOFError, OSError):
            pass
    return s


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--frac", type=float, default=0.04)
    ap.add_argument("--concurrency", type=int, default=16); a = ap.parse_args()
    names = orjson.loads(NAMES.read_bytes())
    rng = random.Random(0)
    sample = [n for n in names if rng.random() < a.frac]
    d = done(); todo = [n for n in sample if n not in d]
    print("sample", len(sample), "todo", len(todo), flush=True)
    q = asyncio.Queue()
    for n in todo: q.put_nowait(n)
    for _ in range(a.concurrency): q.put_nowait(None)
    st = {"n": 0, "t0": time.time()}
    async with httpx.AsyncClient(http2=True, timeout=60, headers={"User-Agent": "research-crawler/0.1",
                                 "Accept": "application/json"}) as c:
        with gzip.open(OUT / f"npm_{int(time.time())}.jsonl.gz", "wb", compresslevel=5) as out:
            await asyncio.gather(*[worker(q, c, out, st) for _ in range(a.concurrency)])
    print("finished", st, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
