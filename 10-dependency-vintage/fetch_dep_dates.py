# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx[http2]>=0.27", "orjson", "pandas", "pyarrow"]
# ///
"""
Fetch the first-upload date of every distinct dependency named by packages in packages.parquet
(window 2018+) that is not already in the crawl sample. Output: shared_data/dep_first_upload.parquet
(name, first_upload). Uses https://pypi.org/pypi/<name>/json.
"""
import asyncio, sys, time
from pathlib import Path
import httpx, orjson, pandas as pd

SEQ = Path(__file__).resolve().parent.parent
OUT = SEQ / "shared_data" / "dep_first_upload.parquet"


async def main():
    pk = pd.read_parquet(SEQ / "shared_data" / "packages.parquet", columns=["name", "first_upload", "month", "deps_first"])
    have = dict(zip(pk.name, pk.first_upload.astype(str)))
    w = pk[pk.month >= "2018-01-01"]
    deps = sorted({d for ds in w.deps_first for d in ds})
    known = pd.read_parquet(OUT) if OUT.exists() else pd.DataFrame(columns=["name", "first_upload"])
    todo = [d for d in deps if d not in have and d not in set(known.name)]
    print(len(deps), "deps;", len(todo), "to fetch", flush=True)
    res = []
    sem = asyncio.Semaphore(16)

    async def one(c, n):
        async with sem:
            for k in range(3):
                try:
                    r = await c.get(f"https://pypi.org/pypi/{n}/json")
                    if r.status_code == 404:
                        return {"name": n, "first_upload": None}
                    if r.status_code == 200:
                        d = orjson.loads(r.content)
                        ts = [f["upload_time_iso_8601"] for fs in d.get("releases", {}).values() for f in fs
                              if f.get("upload_time_iso_8601")]
                        return {"name": n, "first_upload": min(ts) if ts else None}
                except (httpx.HTTPError, orjson.JSONDecodeError):
                    pass
                await asyncio.sleep(2 ** k)
            return {"name": n, "first_upload": None}

    t0 = time.time()
    async with httpx.AsyncClient(http2=True, timeout=60, headers={"User-Agent": "research-crawler/0.1"}) as c:
        for i in range(0, len(todo), 2000):
            res += await asyncio.gather(*[one(c, n) for n in todo[i:i + 2000]])
            print(i + 2000, f"{(i+2000)/(time.time()-t0):.1f}/s", flush=True)
    new = pd.DataFrame(res)
    base = pd.DataFrame({"name": list(have), "first_upload": list(have.values())})
    allk = pd.concat([base, known, new]).drop_duplicates("name")
    allk.to_parquet(OUT)
    print("saved", len(allk))


if __name__ == "__main__":
    asyncio.run(main())
