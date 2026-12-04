"""
Daily-timeframe component tests for the ICT claims (notes/hypotheses.md).

Every test produces event rows with
    val   : the measured quantity, signed so that > 0 means "ICT's claim holds"
            (an excess hit rate over the exact random-walk probability, or R per trade)
    group : the split being compared
Results are pooled over the primary pairs (EURUSD, GBPUSD) and, separately,
all 10 FX pairs; CIs are bootstrapped by calendar year.

Run: python research/daily_components.py  -> research/results/daily_components.md
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ictlab import arrays, data as D, levels, smt as S, swings as SW  # noqa: E402
from ictlab.path import Paths, rw_p_up  # noqa: E402
from ictlab.stats import cluster_boot, fmt, verdict  # noqa: E402

PRIMARY = ["EURUSD", "GBPUSD"]
ALL = D.FX_ALL
COST_PIPS = 2.0  # round-trip spread + slippage on a daily-scale trade
OUT = Path(__file__).resolve().parent / "results"


def _race_excess(P: Paths, t: int, price: float, up: float, dn: float, want: int, horizon: int, hour_from=None):
    """Excess hit rate of the `want` barrier over the random-walk probability.
    Ties count against the claim. Returns nan if neither barrier trades."""
    o, _ = P.race(t, up, dn, horizon, hour_from)
    if o == 0:
        return np.nan
    p_up = float(rw_p_up(price, up, dn))
    hit = 1.0 if o == want else 0.0
    base = p_up if want == 1 else 1 - p_up
    return hit - base


def _trade_R(P: Paths, t: int, hour_from, entry: float, stop: float, target: float, side: int, horizon: int):
    """R multiple of a trade entered at `entry` (already filled at H1 pos hour_from on day t)."""
    risk = abs(entry - stop)
    if risk <= 0:
        return np.nan
    up, dn = (target, stop) if side == 1 else (stop, target)
    o, day = P.race(t, up, dn, horizon, hour_from)
    cost = COST_PIPS * D.pip_size(P.symbol) / risk
    if o == 0:
        r = (P.dc[day] - entry) * side / risk
    elif o == 2:
        r = -1.0
    else:
        r = abs(target - entry) / risk if o == side else -1.0
    return r - cost


# ---------------------------------------------------------------- tests

def t0_calibration(P: Paths, rng):
    """Arbitrary asymmetric barriers from every 3rd day. Must show ~0 excess."""
    a = SW.atr(P.d)
    rows = []
    for t in range(20, P.n - 61, 3):
        if np.isnan(a[t]):
            continue
        ku, kd = rng.uniform(0.5, 3, 2)
        price = P.dc[t]
        rows.append(("all", _race_excess(P, t + 1, price, price + ku * a[t], price - kd * a[t], 1, 60), t))
    return rows


def t1_fvg(P: Paths):
    """H5: after a FVG forms, price trades back to its CE before moving the same
    distance further away."""
    a = SW.atr(P.d)
    g = arrays.fvg(P.d)
    rows = []
    for r in g.itertuples():
        k = r.known
        if k + 1 >= P.n or np.isnan(a[k]):
            continue
        price = P.dc[k]
        dist = (price - r.mt) * r.dir
        if dist <= 0:
            continue
        size = (r.top - r.bottom) / a[k]
        grp = "size>=0.5ATR" if size >= 0.5 else "size<0.5ATR"
        if r.dir == 1:
            v = _race_excess(P, k + 1, price, price + dist, r.mt, -1, 60)
        else:
            v = _race_excess(P, k + 1, price, r.mt, price - dist, 1, 60)
        rows.append((grp, v, k))
    return rows


def _bias_by_day(P: Paths, tf: str) -> np.ndarray:
    """Order-flow bias of the last *completed* D/W/M bar before each day."""
    if tf == "D":
        b = levels.order_flow_bias(P.d)
        return np.r_[0, b[:-1]]
    htf = D.resample_days(P.d, tf)
    b = pd.Series(levels.order_flow_bias(htf), index=htf.index)
    idx = P.d.index
    key = idx - pd.to_timedelta(idx.dayofweek, unit="D") if tf == "W" else idx.to_period("M").to_timestamp()
    pos = htf.index.get_indexer(key)
    out = np.zeros(len(idx), int)
    ok = pos > 0
    out[ok] = b.to_numpy()[pos[ok] - 1]
    return out


def t2_draw(P: Paths):
    """H14/H15/H25: the order-flow bias side's 20/40/60-TD extreme is taken
    before the opposite one, beyond the random-walk odds."""
    ip = levels.ipda(P.d)
    biases = {tf: _bias_by_day(P, tf) for tf in ("D", "W", "M")}
    # momentum baselines, known at the close of day t -> stored at t+1 like the D bias
    c = P.dc
    for lb in (20, 60):
        m = np.zeros(P.n, int)
        m[lb + 1:] = np.sign(c[lb:-1] - c[:-lb - 1]).astype(int)
        biases[f"mom{lb}d"] = m
    mb = biases["M"]
    biases["M-bias & mom60 agree"] = np.where(mb == biases["mom60d"], mb, 0)
    biases["M-bias vs mom60 disagree"] = np.where((mb != biases["mom60d"]) & (biases["mom60d"] != 0), mb, 0)
    rows = []
    for w in (20, 60):
        hh = ip[f"hh{w}"].to_numpy()
        ll = ip[f"ll{w}"].to_numpy()
        for t in range(61, P.n - 1, 2):
            # levels as known after bar t closes = window ending at t
            up, dn = hh[t + 1], ll[t + 1]
            price = P.dc[t]
            if not (up > price > dn):
                continue
            o, _ = P.race(t + 1, up, dn, 120)
            if o in (0,):
                continue
            p_up = float(rw_p_up(price, up, dn))
            sides = dict(biases)
            for tf, b in sides.items():
                side = b[t + 1]
                if side == 0:
                    continue
                hit = 1.0 if o == side else 0.0
                base = p_up if side == 1 else 1 - p_up
                rows.append((f"{w}TD / {tf}" + ("-bias" if len(tf) == 1 else ""), hit - base, t))
    return rows


def t3_ote(P: Paths, k_atr: float = 2.0):
    """H1: after an impulse leg (>= k_atr ATR, swing low -> swing high), an
    entry at retracement depth x reaches the leg extreme before the origin
    more often than the random-walk probability (1 - x). ICT: best at 62-79%."""
    a = SW.atr(P.d)
    sw = SW.swings(P.d)
    sw = sw[sw.level == 1].sort_values("i")
    rows = []
    s = sw.to_numpy()
    for j in range(1, len(s)):
        i1, k1, p1, kn1 = int(s[j][0]), s[j][1], s[j][3], int(s[j][4])
        i0, k0, p0 = int(s[j - 1][0]), s[j - 1][1], s[j - 1][3]
        if k1 == k0 or np.isnan(a[i1]):
            continue
        side = 1 if k1 == "H" else -1  # leg direction
        L = (p1 - p0) * side
        if L < k_atr * a[i1]:
            continue
        if kn1 + 1 >= P.n:
            continue
        for x in (0.382, 0.5, 0.618, 0.705, 0.79):
            lvl = p1 - side * x * L
            # the retrace must reach lvl before the extreme is exceeded
            up, dn = (p1 + 1e-9, lvl) if side == 1 else (lvl, p1 - 1e-9)
            o, day = P.race(kn1 + 1, up, dn, 60)
            if o != -side:
                continue
            _, hpos = P.first_touch(day, lvl, -side, 1)
            ext_up, ext_dn = (p1, p0) if side == 1 else (p0, p1)
            v = _race_excess(P, day, lvl, ext_up, ext_dn, side, 120, hour_from=hpos)
            rows.append((f"depth {x:.3f}", v, i1))
    return rows


def _htf_bias_at(P: Paths, tf="W"):
    return _bias_by_day(P, tf)


def t4_ob(P: Paths):
    """H9/H19: buy the first return to a validated bullish OB's top (sell the
    bearish mirror), stop beyond the OB, target 2R. Split by displacement
    multiple and by weekly order-flow agreement. Baseline: the same trade on
    every opposite-colour run (unvalidated) = 'any candle'."""
    wb = _htf_bias_at(P, "W")
    ob = arrays.order_blocks(P.d)
    a = SW.atr(P.d)
    rows = []
    for r in ob.itertuples():
        k = r.known
        if k + 1 >= P.n or np.isnan(a[k]):
            continue
        entry = r.top if r.dir == 1 else r.bottom
        stop = r.stop - r.dir * 0.1 * a[k]
        if (P.dc[k] - entry) * r.dir <= 0:
            continue  # already back inside at the window close
        day, hpos = P.first_touch(k + 1, entry, -r.dir, 40)
        if day is None:
            continue
        risk = abs(entry - stop)
        tgt = entry + r.dir * 2 * risk
        v = _trade_R(P, day, hpos, entry, stop, tgt, r.dir, 120)
        dgrp = "disp>=2" if r.disp >= 2 else "disp<2"
        agree = "W-agree" if wb[day] == r.dir else ("W-against" if wb[day] == -r.dir else "W-none")
        rows.append((f"OB {dgrp}", v, k))
        rows.append((f"OB {agree}", v, k))
        rows.append(("OB all", v, k))
    # baseline: every down/up-close run, no validation, same trade mechanics
    o_, c_, h_, l_ = (P.d[x].to_numpy(float) for x in ("open", "close", "high", "low"))
    for e in range(5, P.n - 6):
        if np.isnan(a[e]):
            continue
        for sgn in (1, -1):
            if not ((c_[e] < o_[e]) if sgn == 1 else (c_[e] > o_[e])):
                continue
            if (c_[e + 1] < o_[e + 1]) if sgn == 1 else (c_[e + 1] > o_[e + 1]):
                continue
            entry = o_[e]
            stop = (l_[e] if sgn == 1 else h_[e]) - sgn * 0.1 * a[e]
            k = e + 5
            if (P.dc[k] - entry) * sgn <= 0:
                continue
            day, hpos = P.first_touch(k + 1, entry, -sgn, 40)
            if day is None:
                continue
            risk = abs(entry - stop)
            v = _trade_R(P, day, hpos, entry, stop, entry + sgn * 2 * risk, sgn, 120)
            rows.append(("baseline: any candle", v, e))
    return rows


def t5_breaker(P: Paths):
    """H20: breaker (swept) vs mitigation block (not swept). Buy the first
    return to the block top, stop beyond the pre-MSS extreme (L2), target 2R."""
    mb = arrays.mss_blocks(P.d)
    a = SW.atr(P.d)
    rows = []
    for r in mb.itertuples():
        k = r.known
        if k + 1 >= P.n or np.isnan(a[k]):
            continue
        entry = r.top if r.dir == 1 else r.bottom
        stop = r.l2 - r.dir * 0.1 * a[k]
        if (entry - stop) * r.dir <= 0:
            continue
        day, hpos = P.first_touch(k + 1, entry, -r.dir, 40)
        if day is None:
            continue
        risk = abs(entry - stop)
        v = _trade_R(P, day, hpos, entry, stop, entry + r.dir * 2 * risk, r.dir, 120)
        rows.append(("breaker (swept)" if r.swept else "mitigation (no sweep)", v, k))
        rows.append(("all MSS blocks", v, k))
    return rows


def t6_smt(P: Paths, other: pd.DataFrame, label: str, invert: bool):
    """H12/H16: at a swing, SMT vs the reference series -> reversal
    (away from the swing) wins a +/-1.5 ATR race more often than at non-SMT swings."""
    a = SW.atr(P.d)
    ev = S.smt(P.d, other, invert_b=invert)
    idx = P.d.index.intersection(other.index)
    pos = P.d.index.get_indexer(idx)
    rows = []
    for r in ev.itertuples():
        k = int(pos[r.known]) if r.known < len(pos) else None
        if k is None or k + 1 >= P.n or np.isnan(a[k]):
            continue
        price = P.dc[k]
        want = 1 if r.kind == "L" else -1
        v = _race_excess(P, k + 1, price, price + 1.5 * a[k], price - 1.5 * a[k], want, 60)
        rows.append((f"{label} {'SMT' if r.smt else 'no SMT'}", v, k))
    return rows


def t7_monthly_rule(sym: str):
    """H68: 18-month range consolidating -> next 1/3 months reverse the last
    3 months; trending -> continue the 18M trend."""
    m = D.monthly(sym)
    c, h, l = m["close"].to_numpy(), m["high"].to_numpy(), m["low"].to_numpy()
    rows = []
    for t in range(18, len(m) - 3):
        rng_ = h[t - 17:t + 1].max() - l[t - 17:t + 1].min()
        trend = c[t] - c[t - 18]
        last3 = np.sign(c[t] - c[t - 3])
        if abs(trend) >= 0.5 * rng_:
            pred, grp = np.sign(trend), "trending: continue 18M"
        else:
            pred, grp = -last3, "consolidating: fade 3M"
        if pred == 0:
            continue
        for hz in (1, 3):
            hit = float(np.sign(c[t + hz] - c[t]) == pred)
            rows.append((f"{grp} ({hz}M)", hit - 0.5, m.index[t]))
            mom = float(np.sign(c[t + hz] - c[t]) == last3)
            rows.append((f"baseline 3M momentum ({hz}M)", mom - 0.5, m.index[t]))
    return rows


def t8_equal_highs(P: Paths, tol_atr: float = 0.1):
    """H2: equal highs/lows get run more than single swings (mirror-distance race)."""
    a = SW.atr(P.d)
    sw = SW.swings(P.d)
    sw = sw[sw.level == 1].sort_values("i")
    rows = []
    for kind, want in (("H", 1), ("L", -1)):
        s = sw[sw.kind == kind].to_numpy()
        for j in range(1, len(s)):
            i, p, kn = int(s[j][0]), s[j][3], int(s[j][4])
            if kn + 1 >= P.n or np.isnan(a[i]):
                continue
            prev = s[max(0, j - 3):j]
            eq = any(abs(q[3] - p) <= tol_atr * a[i] and i - q[0] <= 20 for q in prev)
            lvl = max(p, max((q[3] for q in prev if abs(q[3] - p) <= tol_atr * a[i]), default=p)) if want == 1 \
                else min(p, min((q[3] for q in prev if abs(q[3] - p) <= tol_atr * a[i]), default=p))
            price = P.dc[kn]
            dist = (lvl - price) * want
            if dist <= 0.1 * a[i]:
                continue
            up, dn = (lvl, price - dist) if want == 1 else (price + dist, lvl)
            v = _race_excess(P, kn + 1, price, up, dn, want, 60)
            rows.append(("equal highs/lows" if eq else "single swing", v, i))
    return rows


# ---------------------------------------------------------------- runner

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)
    rows = []
    dxy = D.dxy_daily()
    t0 = time.time()
    for sym in ALL:
        P = Paths(sym)
        years = P.d.index.year.to_numpy()
        def add(test, rs):
            for g, v, t in rs:
                y = t.year if isinstance(t, pd.Timestamp) else years[t]
                rows.append((test, sym, g, v, y))
        add("T0 calibration", t0_calibration(P, rng))
        add("T1 FVG fill (H5)", t1_fvg(P))
        add("T2 draw on liquidity by order-flow bias (H14/H15/H25)", t2_draw(P))
        add("T3 OTE depth (H1)", t3_ote(P))
        add("T4 order block trade, 2R (H9/H19)", t4_ob(P))
        add("T5 breaker vs mitigation, 2R (H20)", t5_breaker(P))
        if sym in ("EURUSD", "GBPUSD"):
            ref = "GBPUSD" if sym == "EURUSD" else "EURUSD"
            add("T6 SMT at swings (H12/H16)", t6_smt(P, D.daily(ref), f"vs {ref}", False))
        if sym in D.FX_MAJORS:
            add("T6 SMT at swings (H12/H16)", t6_smt(P, dxy, "vs DXY", not sym.startswith("USD")))
        add("T7 monthly 18M rule (H68)", t7_monthly_rule(sym))
        add("T8 equal highs/lows (H2)", t8_equal_highs(P))
        print(f"{sym} done  {time.time()-t0:.0f}s", flush=True)
    df = pd.DataFrame(rows, columns=["test", "sym", "group", "val", "year"])
    df.to_parquet(OUT / "daily_components_rows.parquet")
    write_report(df)


def write_report(df: pd.DataFrame):
    lines = ["# Daily component tests", "",
             "`val` > 0 means ICT's claim holds. Hit-rate tests show the excess over the exact random-walk "
             "probability (percentage points); trade tests (T4/T5) show R per trade after "
             f"{COST_PIPS} pips cost. 95% CIs by year-clustered bootstrap. "
             "Primary = EURUSD+GBPUSD; All = 10 FX pairs (overlapping USD exposure, so not independent).", ""]
    for test, g in df.groupby("test", sort=True):
        is_R = "2R" in test
        lines += [f"## {test}", "", "| group | Primary n | Primary | All n | All | 2005-15 (all) | 2016-26 (all) | verdict (all) |",
                  "|---|---|---|---|---|---|---|---|"]
        for grp, gg in g.groupby("group", sort=True):
            pr = gg[gg.sym.isin(PRIMARY)]
            cells = []
            for sub in (pr, gg, gg[gg.year <= 2015], gg[gg.year >= 2016]):
                e, lo, hi = cluster_boot(sub.val, sub.year)
                cells.append((e, lo, hi, sub.val.notna().sum()))
            f = (lambda c: fmt(c[0], c[1], c[2], nd=3)) if is_R else (lambda c: fmt(c[0], c[1], c[2], pct=True))
            lines.append(f"| {grp} | {cells[0][3]} | {f(cells[0])} | {cells[1][3]} | {f(cells[1])} | "
                         f"{f(cells[2])} | {f(cells[3])} | {verdict(cells[1][1], cells[1][2])} |")
        lines.append("")
    (OUT / "daily_components.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--report":
        write_report(pd.read_parquet(OUT / "daily_components_rows.parquet"))
    else:
        main()
