"""Every event known at bar < m must be identical when computed on data[:m]."""
import numpy as np
import pandas as pd
import pytest

from ictlab import arrays, levels, smt, swings


def _walk(n=1500, seed=0):
    r = np.random.default_rng(seed)
    c = 1.2 + np.cumsum(r.normal(0, 0.004, n))
    o = np.r_[c[0], c[:-1]] + r.normal(0, 0.001, n)
    h = np.maximum(o, c) + abs(r.normal(0, 0.003, n))
    l = np.minimum(o, c) - abs(r.normal(0, 0.003, n))
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c},
                        index=pd.bdate_range("2010-01-01", periods=n))


DETECTORS = {
    "swings": swings.swings,
    "fvg": arrays.fvg,
    "ob": arrays.order_blocks,
    "mss": arrays.mss_blocks,
    "mss2": lambda d: arrays.mss_blocks(d, level=2),
}


@pytest.mark.parametrize("name", list(DETECTORS))
@pytest.mark.parametrize("m", [300, 777, 1200])
def test_truncation_invariance(name, m):
    df = _walk()
    f = DETECTORS[name]
    full = f(df)
    part = f(df.iloc[:m])
    a = full[full["known"] < m].sort_values(list(full.columns)).reset_index(drop=True)
    b = part[part["known"] < m].sort_values(list(part.columns)).reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)


def test_smt_truncation():
    a, b = _walk(seed=1), _walk(seed=2)
    full = smt.smt(a, b)
    part = smt.smt(a.iloc[:900], b.iloc[:900])
    x = full[full["known"] < 899].reset_index(drop=True)
    y = part[part["known"] < 899].reset_index(drop=True)
    pd.testing.assert_frame_equal(x, y)


def test_levels_causal():
    df = _walk()
    full = levels.ipda(df)
    part = levels.ipda(df.iloc[:500])
    pd.testing.assert_frame_equal(full.iloc[:500], part)
    b1 = levels.order_flow_bias(df)
    b2 = levels.order_flow_bias(df.iloc[:500])
    assert (b1[:500] == b2).all()


def test_fvg_definition():
    df = pd.DataFrame({"open": [1, 2, 4], "high": [1.5, 4, 5], "low": [0.5, 1.8, 3.0], "close": [1.2, 3.9, 4.5]})
    g = arrays.fvg(df)
    assert len(g) == 1 and g.iloc[0]["dir"] == 1
    assert g.iloc[0]["bottom"] == 1.5 and g.iloc[0]["top"] == 3.0


def test_swing_hierarchy():
    # highs: STHs at 1,3,5,7,9 with prices 1,2,3(ITH? needs lower both sides),2,1
    hi = [0, 1, 0, 2, 0, 5, 0, 2, 0, 1, 0]
    df = pd.DataFrame({"open": 0.0, "high": hi, "low": [-1.0] * 11, "close": 0.0})
    s = swings.swings(df)
    ith = s[(s.kind == "H") & (s.level == 2)]
    assert list(ith["i"]) == [5]
    assert list(ith["known"]) == [8]  # next STH at 7, known at 8
