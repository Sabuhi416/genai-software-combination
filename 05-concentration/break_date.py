# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "numpy", "statsmodels"]
# ///
"""Data-driven break date (Andrews sup-F style scan) for the monthly diversity series of experiment 05.
Model under break k: y = a + b t + c 1[t>=k] + d 1[t>=k](t-k) + month-of-year FE. Pick k minimizing SSR over
candidate months 2019-06..2026-04 (15% trimming). Report the best date and the F statistic vs no break."""
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf
EXP = Path(__file__).resolve().parent
m = pd.read_csv(EXP / "data" / "monthly_diversity.csv", parse_dates=["month"])
out = []
for var in ["no_ai_owner_balanced", "owner_balanced"]:
    for y in ["hill1", "hill2", "top20_share"]:
        d = m[(m.variant == var) & (m.month >= "2018-07-01")].copy().reset_index(drop=True)
        d["t"] = np.arange(len(d)); d["moy"] = d.month.dt.month
        base = smf.ols(f"{y} ~ t + C(moy)", data=d).fit()
        best = None
        for k in range(int(0.15 * len(d)), int(0.85 * len(d)) + 1):
            d["post"] = (d.t >= k).astype(int); d["tp"] = d.post * (d.t - k)
            f = smf.ols(f"{y} ~ t + post + tp + C(moy)", data=d).fit()
            if best is None or f.ssr < best[1]:
                best = (k, f.ssr, f.df_resid)
        k, ssr, dfr = best
        F = ((base.ssr - ssr) / 2) / (ssr / dfr)
        out.append({"variant": var, "outcome": y, "break_month": d.month[k].strftime("%Y-%m"), "supF": round(F, 1)})
r = pd.DataFrame(out); print(r.to_string()); r.to_csv(EXP / "data" / "break_dates.csv", index=False)
