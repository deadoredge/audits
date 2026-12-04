"""
SMT divergence between two aligned series (M03-E05, M12-E01).

At each confirmed swing low of A (vs A's previous swing low within
`lookback` bars): did A make a lower low? Did B make a lower low over the
same two points (B's low within +/-1 bar of each)? SMT = exactly one did.
For negatively correlated pairs (EURUSD vs DXY) pass invert_b=True, so B's
highs are compared to A's lows.
Returns one row per A swing with `known` = A swing's known index.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .swings import swings


def smt(a: pd.DataFrame, b: pd.DataFrame, lookback: int = 40, invert_b: bool = False) -> pd.DataFrame:
    idx = a.index.intersection(b.index)
    a = a.loc[idx]
    b = b.loc[idx]
    sw = swings(a)
    sw = sw[sw["level"] == 1]
    bl = -b["high"].to_numpy(float) if invert_b else b["low"].to_numpy(float)
    bh = -b["low"].to_numpy(float) if invert_b else b["high"].to_numpy(float)
    n = len(a)
    rows = []
    for kind in ("L", "H"):
        s = sw[sw["kind"] == kind].sort_values("i").to_numpy()
        for j in range(1, len(s)):
            i, p = int(s[j][0]), s[j][3]
            pi, pp = int(s[j - 1][0]), s[j - 1][3]
            if i - pi > lookback:
                continue
            w = lambda k: slice(max(k - 1, 0), min(k + 2, n))
            if kind == "L":
                a_new = p < pp
                b_new = bl[w(i)].min() < bl[w(pi)].min()
            else:
                a_new = p > pp
                b_new = bh[w(i)].max() > bh[w(pi)].max()
            rows.append((i, kind, bool(a_new), bool(b_new), bool(a_new != b_new), int(s[j][4])))
    out = pd.DataFrame(rows, columns=["i", "kind", "a_new", "b_new", "smt", "known"])
    return out.sort_values(["known", "i", "kind"]).reset_index(drop=True)
