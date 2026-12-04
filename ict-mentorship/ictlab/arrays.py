"""
PD-array detectors (notes/concepts/order-block.md, fvg-liquidity-void.md).

Each detector returns a DataFrame of zones with
    dir    : +1 bullish (support below price), -1 bearish
    top, bottom, mt (mean threshold / consequent encroachment)
    i      : the defining bar
    known  : first bar index at whose close the zone is fully defined
Zones are *not* filtered by later price action here; mitigation/fill is the
research layer's job, measured strictly from bars > known.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .swings import swings


def fvg(df: pd.DataFrame) -> pd.DataFrame:
    """3-candle wick gap. Bullish at i: low[i+1] > high[i-1]; zone [high[i-1], low[i+1]]."""
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    rows = []
    for i in range(1, len(h) - 1):
        if l[i + 1] > h[i - 1]:
            rows.append((i, 1, l[i + 1], h[i - 1], i + 1))
        elif h[i + 1] < l[i - 1]:
            rows.append((i, -1, l[i - 1], h[i + 1], i + 1))
    out = pd.DataFrame(rows, columns=["i", "dir", "top", "bottom", "known"])
    out["mt"] = (out["top"] + out["bottom"]) / 2
    return out


def order_blocks(df: pd.DataFrame, k: int = 5) -> pd.DataFrame:
    """Body-based OBs (M04-E03).

    Bullish: a run of consecutive down-close candles ending at i (bar i+1 is
    not down-close). Zone = bodies of the run: [lowest close, highest open];
    MT = 50% of that. Validated if some bar in i+1..i+k trades above the
    run's high. `disp` = (max high in i+1..i+k - zone top) / zone height,
    the displacement multiple ICT wants >= 2-3. known = i+k (the window must
    have closed before disp is known). Bearish mirrors on up-close runs.
    """
    o, h, l, c = (df[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    n = len(c)
    down = c < o
    up = c > o
    rows = []
    for sign, run_mask in ((1, down), (-1, up)):
        i = 0
        while i < n:
            if not run_mask[i]:
                i += 1
                continue
            s = i
            while i + 1 < n and run_mask[i + 1]:
                i += 1
            e = i  # run is s..e
            i += 1
            if e + k >= n:
                continue
            if sign == 1:
                top, bot = o[s:e + 1].max(), c[s:e + 1].min()
                ext = h[s:e + 1].max()
                fut = h[e + 1:e + 1 + k].max()
                valid = fut > ext
                disp = (fut - top) / max(top - bot, 1e-12)
                stop = l[s:e + 1].min()
            else:
                top, bot = c[s:e + 1].max(), o[s:e + 1].min()
                ext = l[s:e + 1].min()
                fut = l[e + 1:e + 1 + k].min()
                valid = fut < ext
                disp = (bot - fut) / max(top - bot, 1e-12)
                stop = h[s:e + 1].max()
            if valid:
                rows.append((e, s, sign, top, bot, stop, disp, e + k))
    out = pd.DataFrame(rows, columns=["i", "start", "dir", "top", "bottom", "stop", "disp", "known"])
    out["mt"] = (out["top"] + out["bottom"]) / 2
    return out.sort_values("known").reset_index(drop=True)


def mss_blocks(df: pd.DataFrame, level: int = 1) -> pd.DataFrame:
    """Breakers and mitigation blocks from market-structure shifts (M03, M04-E04/E05).

    Bullish MSS: close above the most recent confirmed, still-unbroken swing
    high H (of the given level). L1 = the last swing low before H; L2 = the
    lowest low between H and the MSS bar. swept = L2 < L1 (breaker) else
    mitigation block. Block = the last up-close candle in [L1.i, H.i]
    (body zone). known = MSS bar. Bearish mirrors.
    Close-based break, per the locked mtf-bias-mt5 decision.
    """
    o, h, l, c = (df[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    sw = swings(df)
    sw = sw[sw["level"] == level]
    highs = sw[sw["kind"] == "H"][["i", "price", "known"]].to_numpy()
    lows = sw[sw["kind"] == "L"][["i", "price", "known"]].to_numpy()
    rows = []
    for sign in (1, -1):
        piv = highs if sign == 1 else lows
        opp = lows if sign == 1 else highs
        used = set()
        pj = 0
        active = None  # (i, price)
        for t in range(len(c)):
            while pj < len(piv) and piv[pj][2] <= t:
                active = (int(piv[pj][0]), piv[pj][1])
                pj += 1
            if active is None or active[0] in used:
                continue
            hi_i, lvl = active
            if (sign == 1 and c[t] > lvl) or (sign == -1 and c[t] < lvl):
                used.add(hi_i)
                prev = opp[(opp[:, 0] < hi_i) & (opp[:, 2] <= t)]
                if len(prev) == 0:
                    continue
                l1_i, l1 = int(prev[-1][0]), prev[-1][1]
                seg = slice(hi_i + 1, t + 1)
                if sign == 1:
                    l2 = l[seg].min() if t > hi_i else l1
                    swept = l2 < l1
                    cand = [j for j in range(l1_i, hi_i + 1) if c[j] > o[j]]
                else:
                    l2 = h[seg].max() if t > hi_i else l1
                    swept = l2 > l1
                    cand = [j for j in range(l1_i, hi_i + 1) if c[j] < o[j]]
                if not cand:
                    continue
                b = cand[-1]
                top, bot = max(o[b], c[b]), min(o[b], c[b])
                rows.append((b, sign, top, bot, bool(swept), hi_i, l1_i, float(l1), float(l2), t))
    out = pd.DataFrame(rows, columns=["i", "dir", "top", "bottom", "swept", "pivot_i", "l1_i", "l1", "l2", "known"])
    out["mt"] = (out["top"] + out["bottom"]) / 2
    return out.sort_values("known").reset_index(drop=True)
