"""
Swing points (notes/concepts/swing-points-and-impulse.md).

STH/STL = 3-bar swing (strict on both sides), known at the close of bar i+1.
ITH = an STH with lower STHs on both sides, known when the next STH is known.
LTH = an ITH with lower ITHs on both sides (same recursion).
Every event carries `known`: the first bar index at whose close it is
observable. Consumers must only use an event at bars >= known.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _st(high: np.ndarray, low: np.ndarray):
    n = len(high)
    sh = np.zeros(n, bool)
    sl = np.zeros(n, bool)
    sh[1:-1] = (high[1:-1] > high[:-2]) & (high[1:-1] > high[2:])
    sl[1:-1] = (low[1:-1] < low[:-2]) & (low[1:-1] < low[2:])
    return sh, sl


def _promote(idx: np.ndarray, price: np.ndarray, known: np.ndarray, is_high: bool):
    """From a sequence of swing points, keep those beyond both neighbours."""
    keep_i, keep_k = [], []
    for j in range(1, len(idx) - 1):
        a, b, c = price[j - 1], price[j], price[j + 1]
        if (b > a and b > c) if is_high else (b < a and b < c):
            keep_i.append(j)
            keep_k.append(known[j + 1])
    return np.array(keep_i, int), np.array(keep_k, int)


def swings(df: pd.DataFrame) -> pd.DataFrame:
    """All swing events: columns i, kind ('H'/'L'), level (1=ST, 2=IT, 3=LT), price, known."""
    high = df["high"].to_numpy(float)
    low = df["low"].to_numpy(float)
    sh, sl = _st(high, low)
    rows = []
    for kind, mask, arr in (("H", sh, high), ("L", sl, low)):
        idx = np.flatnonzero(mask)
        price = arr[idx]
        known = idx + 1
        lvl_idx, lvl_price, lvl_known = idx, price, known
        for level in (1, 2, 3):
            for i, p, k in zip(lvl_idx, lvl_price, lvl_known):
                rows.append((int(i), kind, level, float(p), int(k)))
            if level == 3:
                break
            pos, k2 = _promote(lvl_idx, lvl_price, lvl_known, kind == "H")
            lvl_idx, lvl_price, lvl_known = lvl_idx[pos], lvl_price[pos], k2
    out = pd.DataFrame(rows, columns=["i", "kind", "level", "price", "known"])
    return out.sort_values(["known", "i", "level"]).reset_index(drop=True)


def atr(df: pd.DataFrame, n: int = 14) -> np.ndarray:
    """Wilder-free simple ATR, value at i uses bars <= i."""
    h, l, c = (df[k].to_numpy(float) for k in ("high", "low", "close"))
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    return pd.Series(tr).rolling(n, min_periods=n).mean().to_numpy()
