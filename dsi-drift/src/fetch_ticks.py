"""Pull DSI ticks from MT5 day by day and reduce them to one row per minute.

Per minute we keep what the backtest needs to fill realistically:
  bid_c, ask_c         last tick of the minute (the price at candle close)
  bid_cheap, ask_cheap first tick in the minute with spread <= CAP (NaN if none)
  sp_min, sp_med       spread stats in the minute
Usage: py -3.14 fetch_ticks.py "Drift Switch Index 10" 10
"""
import sys, datetime as dt
from pathlib import Path
import MetaTrader5 as mt5
import pandas as pd
import numpy as np

CAP = 2.0
sym, tag = sys.argv[1], sys.argv[2]
out = Path(__file__).resolve().parents[1] / "data" / f"{tag}_ticks_m1.parquet"

mt5.initialize()
mt5.symbol_select(sym, True)
parts = []
d = dt.datetime(2025, 12, 31)
end = dt.datetime.now() + dt.timedelta(days=1)
while d < end:
    t = mt5.copy_ticks_range(sym, d, d + dt.timedelta(days=1), mt5.COPY_TICKS_ALL)
    if t is not None and len(t):
        df = pd.DataFrame(t)[["time", "bid", "ask"]]
        df["sp"] = df.ask - df.bid
        df["m"] = df.time // 60 * 60
        g = df.groupby("m")
        agg = pd.DataFrame({
            "bid_c": g.bid.last(), "ask_c": g.ask.last(),
            "sp_min": g.sp.min(), "sp_med": g.sp.median(), "n": g.sp.size(),
        })
        ch = df[df.sp <= CAP].groupby("m").first()
        agg["bid_cheap"] = ch.bid
        agg["ask_cheap"] = ch.ask
        parts.append(agg)
        print(d.date(), len(df), flush=True)
    d += dt.timedelta(days=1)

res = pd.concat(parts)
res = res[~res.index.duplicated()]
res.index = pd.to_datetime(res.index, unit="s")
res.index.name = "time"
res.to_parquet(out)
print("saved", out, len(res), res.index[0], res.index[-1])
