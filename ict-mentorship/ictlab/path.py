"""
Barrier races on daily bars, resolved on H1 bars when both barriers trade
the same day. Same-hour ties count as the adverse outcome (conservative for
trades) and are reported separately.

Driftless random-walk baseline for a race from price P to barriers U > P > D:
    P(U first) = (P - D) / (U - D)
Every "does price go to X" claim is compared with that, never with 50%.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data as D


class Paths:
    def __init__(self, symbol: str, d: pd.DataFrame | None = None, h_raw: pd.DataFrame | None = None):
        """h_raw: optional H1 frame in lake schema (for synthetic controls);
        d then defaults to the NY-17:00 daily bars built from it."""
        self.symbol = symbol
        if h_raw is not None and d is None:
            d = D.daily_from_h1(h_raw)
        self.d = D.daily(symbol) if d is None else d
        h = D.with_ny(D.load_raw(symbol, "H1") if h_raw is None else h_raw)
        h = h[h["tday"].isin(self.d.index)]
        self.hh = h["high"].to_numpy(float)
        self.hl = h["low"].to_numpy(float)
        self.hny = h["ny"].dt.hour.to_numpy()
        pos = pd.Series(np.arange(len(h)), index=h["tday"].to_numpy())
        g = pos.groupby(level=0)
        first, last = g.min(), g.max()
        self.hstart = first.reindex(self.d.index).to_numpy()
        self.hend = last.reindex(self.d.index).to_numpy() + 1
        self.dh = self.d["high"].to_numpy(float)
        self.dl = self.d["low"].to_numpy(float)
        self.dc = self.d["close"].to_numpy(float)
        self.do = self.d["open"].to_numpy(float)
        self.n = len(self.d)

    def first_touch(self, start: int, level: float, side: int, horizon: int):
        """First day in [start, start+horizon) where price trades to level
        (side=+1: high >= level, -1: low <= level). Returns (day, hour_pos) or (None, None)."""
        end = min(start + horizon, self.n)
        arr = self.dh if side == 1 else self.dl
        seg = arr[start:end]
        hit = np.flatnonzero(seg >= level) if side == 1 else np.flatnonzero(seg <= level)
        if len(hit) == 0:
            return None, None
        day = start + int(hit[0])
        a, b = self.hstart[day], self.hend[day]
        harr = self.hh[a:b] if side == 1 else self.hl[a:b]
        hh = np.flatnonzero(harr >= level) if side == 1 else np.flatnonzero(harr <= level)
        hpos = a + int(hh[0]) if len(hh) else a
        return day, hpos

    def race(self, start: int, up: float, dn: float, horizon: int, hour_from: int | None = None):
        """Which barrier trades first from day `start` (optionally from H1 bar
        position `hour_from` within that day, inclusive).
        Returns (outcome, day): +1 up, -1 dn, 0 neither in horizon, 2 same-hour tie."""
        end = min(start + horizon, self.n)
        for day in range(start, end):
            if hour_from is not None and day == start:
                a, b = hour_from, self.hend[day]
                hi, lo = self.hh[a:b], self.hl[a:b]
                up_hit, dn_hit = (hi >= up).any(), (lo <= dn).any()
                if not (up_hit or dn_hit):
                    continue
            else:
                up_hit, dn_hit = self.dh[day] >= up, self.dl[day] <= dn
                if not (up_hit or dn_hit):
                    continue
                if up_hit != dn_hit:
                    return (1 if up_hit else -1), day
                a, b = self.hstart[day], self.hend[day]
                hi, lo = self.hh[a:b], self.hl[a:b]
            u = np.flatnonzero(hi >= up)
            v = np.flatnonzero(lo <= dn)
            iu = u[0] if len(u) else 10**9
            iv = v[0] if len(v) else 10**9
            if iu < iv:
                return 1, day
            if iv < iu:
                return -1, day
            if iu == 10**9:
                continue
            return 2, day
        return 0, end - 1


def rw_p_up(price, up, dn):
    return (np.asarray(price) - np.asarray(dn)) / (np.asarray(up) - np.asarray(dn))
