"""Signed mid-price move k minutes after every minute where the model is >=80% sure.
Selection-free measure of the raw edge, in index points. Spread paid is ~2-2.6 pts."""
import sys, numpy as np, pandas as pd
from backtest import load
from model import chance_up
tag = sys.argv[1] if len(sys.argv) > 1 else "10"
df = load(tag); df["q"] = chance_up(df.bid_c.values, df.ok.values)
mid = ((df.bid_c + df.ask_c) / 2).values
t = df.index.values.astype("datetime64[m]").astype(np.int64)
d = np.where(df.q > .8, 1, np.where(df.q < .2, -1, 0))
ks = [1, 5, 15, 30, 60, 120, 180]
u = 0.0126/100; lam = 2*0.9333-1
print(f"DSI {tag}: model-implied max move (perfect knowledge) over 180m = {u*mid.mean()/(1-lam):.2f} pts;"
      f" at q=0.85 = {0.7*u*mid.mean()/(1-lam):.2f}")
for name, (a, b) in {"Jan-Mar": ("2026-01", "2026-03"), "Apr-Jun": ("2026-04", "2026-06"),
                     "Jul-17Sep": ("2026-07", "2026-09-17"), "PDF 18Sep-25Nov": ("2026-09-18", "2026-11-25"),
                     "ALL": ("2026-01", "2026-11")}.items():
    m = (df.index >= a) & (df.index <= pd.Timestamp(b) + pd.offsets.MonthEnd(0) if len(b) == 7 else (df.index >= a) & (df.index <= b + " 23:59"))
    row = []
    for k in ks:
        j = np.searchsorted(t, t + k)
        j = np.minimum(j, len(t) - 1)
        okk = m & (d != 0) & (t[j] == t + k)
        mv = d[okk] * (mid[j[okk]] - mid[okk])
        row.append(f"{k:>3}m {mv.mean():+5.2f}±{1.96*mv.std()/np.sqrt(len(mv)/max(k,1)):.2f}")
    print(f"{name:16s} n={int(((d!=0)&m).sum()):6d} | " + " | ".join(row))
