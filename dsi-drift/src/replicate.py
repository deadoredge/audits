import pandas as pd, numpy as np
from backtest import load, run, summary
from model import chance_up
df = load("10"); q = chance_up(df.bid_c.values, df.ok.values); df["q"] = q
print("spread at close median", (df.ask_c-df.bid_c).median(), " minutes with a <=2.0 tick", df.ask_cheap.notna().mean().round(3), " ATR30 mean", df.atr30.mean().round(2))
def win(a,b,**kw):
    s = df[a:b]; t = run(s, q=s.q.values, **kw); return t, summary(t)
for name,(a,b) in {"PDF window 18Sep-25Nov":("2026-09-18","2026-11-25 23:59"),
                   " their 'new data' 18Sep-14Oct":("2026-09-18","2026-10-14 12:00"),
                   " their fit window 14-28Oct":("2026-10-14 12:00","2026-10-28"),
                   " their rule-chosen 28Oct-25Nov":("2026-10-28","2026-11-25 23:59"),
                   "UNSEEN Jan-17Sep":("2026-01-01","2026-09-17 23:59"),
                   "after PDF 26Nov":("2026-11-26","2026-11-30")}.items():
    t,s = win(a,b,risk=0.06)
    print(f"{name:32s}", {k:(round(v,3) if isinstance(v,float) else v) for k,v in s.items()})
