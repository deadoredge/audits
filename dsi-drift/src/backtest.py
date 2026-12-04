"""Event backtest of the DSI study rules (PDF page 2) on M1 bars + per-minute tick aggregates.

Results are kept in POINTS per trade (sizing-free) plus an optional compounding
$ account at a chosen risk %, so the edge can be judged apart from leverage.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from model import chance_up

DATA = Path(__file__).resolve().parents[1] / "data"


def load(tag="10"):
    bars = pd.read_parquet(DATA / f"{tag}_m1.parquet").set_index("time")
    ticks = pd.read_parquet(DATA / f"{tag}_ticks_m1.parquet")
    df = bars.join(ticks, how="inner")
    df = df[df.n > 0]
    t = df.index.values.astype("datetime64[m]").astype(np.int64)
    df["ok"] = np.r_[False, np.diff(t) == 1]
    # bar OHLC is bid; use the tick close (bid_c) as the model's close
    # ATR(14) on 30-min candles, known only once that candle has closed
    h30 = df.high.resample("30min").max()
    l30 = df.low.resample("30min").min()
    c30 = df.bid_c.resample("30min").last()
    tr = pd.concat([h30 - l30, (h30 - c30.shift()).abs(), (l30 - c30.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean()
    atr.index = atr.index + pd.Timedelta("30min")         # available after the candle closes
    df["atr30"] = atr.reindex(df.index, method="ffill")
    return df


def run(df, thr=0.80, hold=180, cap=2.0, wait=30, stop_atr=2.75, slip=1.0,
        cancel_if_signal_drops=True, q=None, risk=None, start_bal=1000.0, swap_yr=0.075,
        min_lot=0.10):
    if q is None:
        q = chance_up(df.bid_c.values, df.ok.values)
    idx = df.index
    bid_c, ask_c = df.bid_c.values, df.ask_c.values
    bch, ach = df.bid_cheap.values, df.ask_cheap.values
    hi, lo = df.high.values, df.low.values
    spc = ask_c - bid_c
    atr = df.atr30.values
    n = len(df)
    tmin = idx.values.astype("datetime64[m]").astype(np.int64)
    trades = []
    bal = start_bal
    i = 1
    while i < n - 1:
        d = 1 if q[i] > thr else (-1 if q[i] < 1 - thr else 0)
        if d == 0 or np.isnan(atr[i]):
            i += 1
            continue
        # ---- entry: wait up to `wait` minutes for a cheap tick while the signal holds
        e = None
        for j in range(i + 1, min(n, i + 1 + wait)):
            if tmin[j] - tmin[i] > wait:
                break
            if cancel_if_signal_drops and not (q[j - 1] > thr if d == 1 else q[j - 1] < 1 - thr):
                break
            px = ach[j] if d == 1 else bch[j]
            if not np.isnan(px):
                e, epx = j, px
                break
        else:
            j = min(n - 1, i + wait)
        if e is None:
            if cancel_if_signal_drops and not (q[j - 1] > thr if d == 1 else q[j - 1] < 1 - thr):
                i = j
                continue
            e = j
            epx = ask_c[j] if d == 1 else bid_c[j]
        mid_e = (bid_c[e] + ask_c[e]) / 2
        sd = stop_atr * atr[i]
        stop = epx - d * sd
        # ---- hold, stop check on subsequent bars
        x, xpx, why = None, None, "time"
        k = e + 1
        while k < n and tmin[k] - tmin[e] <= hold:
            if d == 1 and lo[k] <= stop:
                x, xpx, why = k, stop - slip, "stop"
                break
            if d == -1 and hi[k] + spc[k] >= stop:
                x, xpx, why = k, stop + slip, "stop"
                break
            k += 1
        if x is None:
            if k >= n:
                break                                   # still open at data end: not counted
            # wait up to `wait` more minutes for a cheap exit tick
            for m in range(k, min(n, k + wait)):
                if d == 1 and lo[m] <= stop:
                    x, xpx, why = m, stop - slip, "stop"
                    break
                if d == -1 and hi[m] + spc[m] >= stop:
                    x, xpx, why = m, stop + slip, "stop"
                    break
                px = bch[m] if d == 1 else ach[m]
                if not np.isnan(px):
                    x, xpx = m, px
                    break
            if x is None:
                x = min(n - 1, k + wait - 1)
                xpx = bid_c[x] if d == 1 else ask_c[x]
        pts = d * (xpx - epx)
        mid_x = (bid_c[x] + ask_c[x]) / 2
        gross = d * (mid_x - mid_e) if why == "time" else pts + (spc[e] / 2) + slip
        nights = int((idx[x].normalize() - idx[e].normalize()).days)
        swap_pts = nights * swap_yr / 365 * mid_e
        pts -= swap_pts
        lot = max(min_lot, round(risk * bal / sd, 2)) if risk else min_lot
        pnl = pts * lot                                   # $1 per point per lot
        bal += pnl
        trades.append(dict(sig=idx[i], entry=idx[e], exit=idx[x], dir=d, q=q[i], epx=epx, xpx=xpx,
                           stop_dist=sd, pts=pts, gross_pts=gross, why=why, lot=lot, pnl=pnl,
                           bal=bal, R=pts / sd))
        i = x + 1
    return pd.DataFrame(trades)


def summary(t, start_bal=1000.0):
    if len(t) == 0:
        return {}
    p = t.pts
    out = dict(trades=len(t), win=(p > 0).mean(), pts_mean=p.mean(), gross_mean=t.gross_pts.mean(),
               pts_t=p.mean() / p.std() * np.sqrt(len(p)), R_mean=t.R.mean(),
               stops=(t.why == "stop").sum())
    if "bal" in t:
        eq = np.r_[start_bal, t.bal.values]
        dd = (eq / np.maximum.accumulate(eq) - 1).min()
        out.update(ret=eq[-1] / start_bal - 1, maxdd=dd)
    return out
