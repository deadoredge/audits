"""Does any filter lift the post-signal move above cost? Events = minutes where q crosses 0.8/0.2.
Gross = signed mid move from the NEXT minute's mid, in bp. Cheapest realistic round trip ~2.5 bp."""
import numpy as np, pandas as pd
from bt2 import load2
df = load2("10")
q, mid, t = df.q.values, df.mid.values, df.tmin.values
r = np.r_[0, np.diff(np.log(mid))] * 1e4
prev = np.r_[0.5, q[:-1]]
d = np.where((q > .8) & (prev <= .8), 1, np.where((q < .2) & (prev >= .2), -1, 0))
ev = np.where(d != 0)[0]; ev = ev[ev + 70 < len(q)]
def fwd(k):
    j = ev + 1 + k; ok = t[j] - t[ev + 1] == k
    return np.where(ok, d[ev] * (mid[j] / mid[ev + 1] - 1) * 1e4, np.nan)
E = pd.DataFrame({"time": df.index[ev], "g15": fwd(15), "g30": fwd(30), "g60": fwd(60)})
# candidate filters (all known at signal time)
last_opp = pd.Series(np.where((q < .5) & (d[0] == 0) | True, np.nan, np.nan))
side = np.sign(q - .5)
flip = np.r_[0, np.where(np.diff(side) != 0)[0] + 1]
age = t - t[flip[np.searchsorted(flip, np.arange(len(q)), side="right") - 1]]
E["age"] = age[ev]                                             # minutes since model last switched side
E["vol"] = pd.Series(r).rolling(30).std().values[ev]           # recent 1-min vol, bp
E["mom30"] = d[ev] * (mid[ev] / mid[ev - 30] - 1) * 1e4        # move already made in signal direction
E["spread"] = df.sp_bp.values[ev]
E["hour"] = df.index[ev].hour
E["qmax_next5"] = np.nan
E["period"] = np.where(E.time < "2026-07-01", "design", "test")
print("all events:", E.groupby("period")[["g15", "g30", "g60"]].mean().round(2).to_string(), "\n")
for f in ["age", "vol", "mom30", "spread", "hour"]:
    b = pd.qcut(E[f], 4, duplicates="drop") if f != "hour" else pd.cut(E[f], [0, 6, 12, 18, 24], right=False)
    tab = E.groupby([b, "period"], observed=True).g30.agg(["mean", "count"]).unstack().round(2)
    print(f"--- g30 bp by {f}\n{tab.to_string()}\n")
