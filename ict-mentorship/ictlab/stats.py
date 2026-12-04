"""Small stats helpers: year-clustered bootstrap CIs (events overlap in time,
so iid CIs are too narrow)."""
from __future__ import annotations

import numpy as np
import pandas as pd


def cluster_boot(values, groups, n_boot: int = 2000, seed: int = 0, stat=np.mean):
    """Point estimate and 95% CI resampling whole groups (e.g. calendar years)."""
    v = np.asarray(values, float)
    g = np.asarray(groups)
    ok = ~np.isnan(v)
    v, g = v[ok], g[ok]
    if len(v) == 0:
        return np.nan, np.nan, np.nan
    keys = np.unique(g)
    buckets = [v[g == k] for k in keys]
    r = np.random.default_rng(seed)
    res = np.empty(n_boot)
    for b in range(n_boot):
        pick = r.integers(0, len(keys), len(keys))
        res[b] = stat(np.concatenate([buckets[i] for i in pick]))
    return float(stat(v)), float(np.percentile(res, 2.5)), float(np.percentile(res, 97.5))


def fmt(est, lo, hi, pct=False, nd=3):
    if pct:
        return f"{est*100:+.1f}% [{lo*100:+.1f}, {hi*100:+.1f}]"
    return f"{est:+.{nd}f} [{lo:+.{nd}f}, {hi:+.{nd}f}]"


def verdict(lo, hi):
    if lo > 0:
        return "POSITIVE"
    if hi < 0:
        return "NEGATIVE"
    return "no effect"
