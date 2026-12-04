"""Per-minute tick aggregates with RELATIVE spread caps and a realistic 1-tick fill delay.

For each cap c (bp of mid): the first tick in the minute with spread <= c is the trigger;
the fill is the NEXT tick (~1 s later, matching the ~0.9 s measured latency).
Columns: mid_c, sp_c (bp) at minute close; fb{c}/fa{c} fill bid/ask, NaN if no trigger.
Usage: py -3.14 fetch_ticks2.py "Drift Switch Index 10" 10
"""
import sys, datetime as dt
from pathlib import Path
import MetaTrader5 as mt5
import numpy as np
import pandas as pd

CAPS = [2, 3, 4, 6]
sym, tag = sys.argv[1], sys.argv[2]
out = Path(__file__).resolve().parents[1] / "data" / f"{tag}_ticks2_m1.parquet"
mt5.initialize()
mt5.symbol_select(sym, True)
parts = []
d = dt.datetime(2025, 12, 31)
end = dt.datetime.now() + dt.timedelta(days=1)
while d < end:
    t = mt5.copy_ticks_range(sym, d, d + dt.timedelta(days=1), mt5.COPY_TICKS_ALL)
    if t is not None and len(t) > 1:
        df = pd.DataFrame(t)[["time", "bid", "ask"]]
        mid = (df.bid + df.ask) / 2
        df["bp"] = (df.ask - df.bid) / mid * 1e4
        df["m"] = df.time // 60 * 60
        df["nb"], df["na"] = df.bid.shift(-1), df.ask.shift(-1)   # next-tick fill
        g = df.groupby("m")
        agg = pd.DataFrame({"bid_c": g.bid.last(), "ask_c": g.ask.last(), "sp_bp": g.bp.last()})
        for c in CAPS:
            ch = df[df.bp <= c].groupby("m").first()
            agg[f"fb{c}"], agg[f"fa{c}"] = ch.nb, ch.na
        parts.append(agg)
    d += dt.timedelta(days=1)
res = pd.concat(parts)
res = res[~res.index.duplicated()]
res.index = pd.to_datetime(res.index, unit="s")
res.index.name = "time"
res.to_parquet(out)
print("saved", out, len(res), res.index[0], res.index[-1])
