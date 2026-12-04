"""
Liquidity levels, dealing ranges and order-flow bias
(notes/concepts/ipda-data-ranges.md, premium-discount-equilibrium.md,
institutional-order-flow.md). Every series at index t uses bars < t unless
stated, so it can be compared with bar t's price without lookahead.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def ipda(df: pd.DataFrame, windows=(20, 40, 60)) -> pd.DataFrame:
    """HH/LL/EQ of the prior w bars (excluding the current bar)."""
    out = pd.DataFrame(index=df.index)
    for w in windows:
        out[f"hh{w}"] = df["high"].rolling(w).max().shift(1)
        out[f"ll{w}"] = df["low"].rolling(w).min().shift(1)
        out[f"eq{w}"] = (out[f"hh{w}"] + out[f"ll{w}"]) / 2
    return out


def body_range(df: pd.DataFrame, w: int = 60) -> pd.DataFrame:
    """60-TD dealing range on candle bodies (M07-E05), prior w bars."""
    bh = df[["open", "close"]].max(axis=1)
    bl = df[["open", "close"]].min(axis=1)
    hi = bh.rolling(w).max().shift(1)
    lo = bl.rolling(w).min().shift(1)
    return pd.DataFrame({"hi": hi, "lo": lo, "eq": (hi + lo) / 2}, index=df.index)


def range_position(price, lo, hi):
    """0 = range low, 1 = range high."""
    return (np.asarray(price) - np.asarray(lo)) / (np.asarray(hi) - np.asarray(lo))


def order_flow_bias(df: pd.DataFrame, bodies: bool = False) -> np.ndarray:
    """Candle order-flow rule (M03-E02/E04), generalised to any timeframe.

    State flips bullish when a bar trades above the high of the most recent
    down-close candle, bearish when it trades below the low of the most
    recent up-close candle. Returns bias known at the *close* of each bar
    (+1/-1/0); to trade bar t+1 use value [t].
    With bodies=True the trigger levels are the body extremes (C11 variant).
    """
    o, h, l, c = (df[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    n = len(c)
    bias = np.zeros(n, int)
    state = 0
    last_down_hi = np.nan
    last_up_lo = np.nan
    for t in range(n):
        if not np.isnan(last_down_hi) and h[t] > last_down_hi and state != 1:
            state = 1
        elif not np.isnan(last_up_lo) and l[t] < last_up_lo and state != -1:
            state = -1
        if c[t] < o[t]:
            last_down_hi = o[t] if bodies else h[t]
        elif c[t] > o[t]:
            last_up_lo = o[t] if bodies else l[t]
        bias[t] = state
    return bias
