"""v2 backtest: same GJR+HMM signal, but costs handled by cheap-tick entry/exit.

All P&L in basis points of price (sizing-free). One position at a time.
Entry: signal at minute-close i (q>thr or q<1-thr). In minutes i+1..i+we, while the
       signal still holds, take the first minute whose first tick has spread <= ce bp;
       fill on the NEXT tick (fa/fb columns). No trigger -> no trade.
Exit:  mode "time": after `hold` minutes; mode "sig": once q crosses back through `xq`
       (0.5 = model no longer favours our side), checked at minute closes, max `hold` min.
       Then the first tick with spread <= cx bp within wx minutes (next-tick fill);
       otherwise at the close of the last wait minute.
Stop:  optional catastrophic stop at `stop_bp` adverse on minute-close mid.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from numba import njit
from model import chance_up

DATA = Path(__file__).resolve().parents[1] / "data"
CAPS = [2, 3, 4, 6]


def load2(tag="10"):
    df = pd.read_parquet(DATA / f"{tag}_ticks2_m1.parquet")
    t = df.index.values.astype("datetime64[m]").astype(np.int64)
    df["ok"] = np.r_[False, np.diff(t) == 1]
    df["mid"] = (df.bid_c + df.ask_c) / 2
    df["q"] = chance_up(df.mid.values, df.ok.values)
    df["tmin"] = t
    return df


@njit(cache=True)
def _run(tmin, q, bid_c, ask_c, mid, fbe, fae, fbx, fax, thr, we, hold, xmode, xq, wx, stop_bp):
    n = len(q)
    out = np.full((n // 5 + 10, 6), np.nan)  # sig_i, entry_i, exit_i, dir, net_bp, gross_bp
    k = 0
    i = 1
    while i < n - 1:
        d = 1 if q[i] > thr else (-1 if q[i] < 1 - thr else 0)
        if d == 0:
            i += 1
            continue
        e = -1
        j = i + 1
        while j < n and tmin[j] - tmin[i] <= we:
            hold_sig = q[j - 1] > thr if d == 1 else q[j - 1] < 1 - thr
            if not hold_sig:
                break
            px = fae[j] if d == 1 else fbe[j]
            if not np.isnan(px):
                e = j
                epx = px
                break
            j += 1
        if e < 0:
            i = max(j, i + 1)
            continue
        emid = mid[e]
        # holding
        x = -1
        m = e
        stopped = False
        while m + 1 < n and tmin[m + 1] - tmin[e] <= hold:
            m += 1
            if stop_bp > 0 and d * (mid[m] - epx) / emid * 1e4 < -stop_bp:
                stopped = True
                break
            if xmode == 1:
                if (d == 1 and q[m] < xq) or (d == -1 and q[m] > 1 - xq):
                    break
        if m + 1 >= n:
            break
        if stopped:
            x = m
            xpx = bid_c[m] if d == 1 else ask_c[m]
        else:
            mm = m + 1
            while mm < n and tmin[mm] - tmin[m] <= wx:
                px = fbx[mm] if d == 1 else fax[mm]
                if not np.isnan(px):
                    x = mm
                    xpx = px
                    break
                mm += 1
            if x < 0:
                x = min(mm - 1, n - 1)
                xpx = bid_c[x] if d == 1 else ask_c[x]
        net = d * (xpx - epx) / emid * 1e4
        gross = d * (mid[x] - emid) / emid * 1e4
        out[k, 0] = i; out[k, 1] = e; out[k, 2] = x; out[k, 3] = d; out[k, 4] = net; out[k, 5] = gross
        k += 1
        i = x + 1
    return out[:k]


def run2(df, thr=0.85, ce=3, we=5, hold=30, xmode="time", xq=0.5, cx=3, wx=15, stop_bp=0.0, q=None):
    q = df.q.values if q is None else q
    o = _run(df.tmin.values, q, df.bid_c.values, df.ask_c.values, df.mid.values,
             df[f"fb{ce}"].values, df[f"fa{ce}"].values, df[f"fb{cx}"].values, df[f"fa{cx}"].values,
             thr, we, hold, 1 if xmode == "sig" else 0, xq, wx, stop_bp)
    t = pd.DataFrame(o, columns=["si", "ei", "xi", "dir", "net", "gross"])
    if len(t):
        t["entry"] = df.index[t.ei.astype(int)]
        t["mins"] = (df.tmin.values[t.xi.astype(int)] - df.tmin.values[t.ei.astype(int)])
    return t


def stats(t, days=None):
    if len(t) == 0:
        return dict(n=0)
    p = t.net
    r = dict(n=len(t), net=p.mean(), gross=t.gross.mean(), cost=(t.gross - t.net).mean(),
             win=(p > 0).mean(), t=p.mean() / p.std() * np.sqrt(len(p)), mins=t.mins.mean())
    if days:
        r["per_day"] = len(t) / days
        r["bp_day"] = p.sum() / days
    return r
