"""
Batch 3: Model N (index futures, M10-E10..E14) on NQ/ES/YM M1, 2010-2026.

Session = CME Globex 18:00 -> 17:00 NY, labelled by its closing date. All
roll jumps in the continuous series sit at the 18:00 open, so every
measurement stays inside one session.

N1 (H59): the RTH (09:30-16:00) high/low forms in 09:30-10:30 or 15:00-16:00.
    Null: seasonal bootstrap of RTH 5-minute bars (each slot redrawn from a
    random session's same slot), which keeps the U-shaped volume/volatility profile.
N2 (H58): AM index SMT. Window 05:00-09:30; reference = overnight 18:00-05:00
    low (high). Bull SMT = at least one of NQ/ES/YM trades below its overnight
    low and at least one does not. Outcome: 09:30 -> 12:00 return in ADR5
    units, signed with the SMT. Control: days where all three swept (no divergence).
N3 (H60): PM SMT. Window 12:00-13:30; reference = the 09:30-12:00 low/high.
    Outcome: 13:30 -> 16:00.
N4: Model N trade on NQ: on bull-SMT days buy NQ at 09:30, stop below NQ's
    05:00-09:30 low, target 2R, flat 12:00 (bear mirror). Variants: all SMT
    days / with daily order-flow agreement / flipped / all-swept days. M1
    path, conservative ties, cost 0.75 pt round trip.

Run: python research/index_model_n.py -> research/results/index_model_n.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ictlab import data as D, levels  # noqa: E402
from ictlab.stats import cluster_boot, fmt, verdict  # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
SYMS = ["NQ", "ES", "YM"]
COST_NQ = 0.75
N_NULL = 8


def load(sym):
    m = D.load_raw(sym, "M1", "futures")
    ny = m["ts"].dt.tz_convert(D.NY)
    m["mod"] = (ny.dt.hour * 60 + ny.dt.minute).to_numpy()
    m["sday"] = (ny + pd.Timedelta(hours=6)).dt.tz_localize(None).dt.normalize()
    m = m[m["sday"].dt.dayofweek < 5].reset_index(drop=True)
    return m


def T(h, mi=0):
    return h * 60 + mi


def win(m, a, b):
    """Bars with NY minute-of-day in [a, b); a > b wraps midnight."""
    x = m["mod"]
    return (x >= a) & (x < b) if a < b else (x >= a) | (x < b)


def session_table(m):
    g = m["sday"]
    out = {}
    def agg(mask, col, fn, name):
        out[name] = m[mask].groupby(g[mask])[col].agg(fn)
    agg(win(m, T(18), T(5)), "low", "min", "on_lo")
    agg(win(m, T(18), T(5)), "high", "max", "on_hi")
    agg(win(m, T(5), T(9, 30)), "low", "min", "am_lo")
    agg(win(m, T(5), T(9, 30)), "high", "max", "am_hi")
    rth = win(m, T(9, 30), T(16))
    agg(rth, "low", "min", "rth_lo")
    agg(rth, "high", "max", "rth_hi")
    agg(win(m, T(9, 30), T(12)), "low", "min", "s1_lo")
    agg(win(m, T(9, 30), T(12)), "high", "max", "s1_hi")
    agg(win(m, T(12), T(13, 30)), "low", "min", "l_lo")
    agg(win(m, T(12), T(13, 30)), "high", "max", "l_hi")
    for name, t in (("p0930", T(9, 30)), ("p1200", T(12)), ("p1330", T(13, 30))):
        mk = m["mod"] == t
        out[name] = m[mk].groupby(g[mk])["open"].first()
    mk = m["mod"] == T(15, 59)
    out["p1600"] = m[mk].groupby(g[mk])["close"].last()
    s = pd.DataFrame(out)
    s["rng"] = s["rth_hi"] - s["rth_lo"]
    s["adr5"] = s["rng"].rolling(5).mean().shift(1)
    return s


# ------------------------------------------------------------ N1

def rth5(m):
    r = m[win(m, T(9, 30), T(16))].copy()
    r["slot"] = (r["mod"] - T(9, 30)) // 5
    b = r.groupby(["sday", "slot"]).agg(open=("open", "first"), high=("high", "max"),
                                         low=("low", "min"), close=("close", "last")).reset_index()
    full = b.groupby("sday")["slot"].transform("size") == 78
    return b[full].reset_index(drop=True)


def extreme_stats(b):
    ih = b.groupby("sday")["high"].idxmax()
    il = b.groupby("sday")["low"].idxmin()
    hs, ls = b.loc[ih, "slot"].to_numpy(), b.loc[il, "slot"].to_numpy()
    first = lambda s: s < 12          # 09:30-10:30
    last = lambda s: s >= 66          # 15:00-16:00
    days = ih.index
    return {
        "RTH high in 09:30-10:30": pd.Series(first(hs), days).astype(float),
        "RTH low in 09:30-10:30": pd.Series(first(ls), days).astype(float),
        "RTH high in 15:00-16:00": pd.Series(last(hs), days).astype(float),
        "RTH low in 15:00-16:00": pd.Series(last(ls), days).astype(float),
        "one extreme in 09:30-10:30 AND the other in 15:00-16:00":
            pd.Series((first(hs) & last(ls)) | (first(ls) & last(hs)), days).astype(float),
    }


def seasonal_null_5m(b, seed):
    r = np.random.default_rng(seed)
    o, h, l, c = (np.log(b[x].to_numpy(float)) for x in ("open", "high", "low", "close"))
    body, up, dn = c - o, h - o, l - o
    slot = b["slot"].to_numpy()
    src = np.empty(len(b), int)
    for s in range(78):
        idx = np.flatnonzero(slot == s)
        src[idx] = r.choice(idx, len(idx))
    nb = b.copy()
    # rebuild each day independently from its first open
    first_open = b.groupby("sday")["open"].transform("first").to_numpy()
    cb = pd.Series(body[src]).groupby(b["sday"].to_numpy()).cumsum().to_numpy()
    close = np.log(first_open) + cb
    open_ = close - body[src]
    nb["open"], nb["close"] = np.exp(open_), np.exp(close)
    nb["high"], nb["low"] = np.exp(open_ + up[src]), np.exp(open_ + dn[src])
    return nb


# ------------------------------------------------------------ N2/N3

def smt_days(S, lo_ref, lo_win, hi_ref, hi_win):
    """Per session: +1 bull SMT, -1 bear SMT, 'all_lo'/'all_hi' confirmed sweeps, 0 other."""
    swept_lo = pd.DataFrame({s: S[s][lo_win] < S[s][lo_ref] for s in SYMS}).dropna()
    swept_hi = pd.DataFrame({s: S[s][hi_win] > S[s][hi_ref] for s in SYMS}).dropna()
    idx = swept_lo.index.intersection(swept_hi.index)
    nlo, nhi = swept_lo.loc[idx].sum(axis=1), swept_hi.loc[idx].sum(axis=1)
    bull = (nlo >= 1) & (nlo <= 2)
    bear = (nhi >= 1) & (nhi <= 2)
    lab = pd.Series("none", index=idx)
    lab[bull & ~bear] = "bull SMT"
    lab[bear & ~bull] = "bear SMT"
    lab[bull & bear] = "both"
    lab[(nlo == 3) & ~bear] = "all swept low"
    lab[(nhi == 3) & ~bull] = "all swept high"
    return lab


def smt_outcomes(S, lab, p_from, p_to, name):
    rows = []
    s = S["NQ"]
    ret = (s[p_to] - s[p_from]) / s["adr5"]
    for day, l in lab.items():
        r = ret.get(day, np.nan)
        if np.isnan(r):
            continue
        if l == "bull SMT":
            rows.append((name, "bull SMT (long)", day.year, r))
        elif l == "bear SMT":
            rows.append((name, "bear SMT (short)", day.year, -r))
        elif l == "all swept low":
            rows.append((name, "all swept low, no SMT (long)", day.year, r))
        elif l == "all swept high":
            rows.append((name, "all swept high, no SMT (short)", day.year, -r))
        rows.append((name, "unconditional long", day.year, r))
    return rows


# ------------------------------------------------------------ N4

def nq_trades(m, S, lab, bias):
    s = S["NQ"]
    g = m.groupby("sday").indices
    hi, lo, cl, op, mod = (m[x].to_numpy() for x in ("high", "low", "close", "open", "mod"))
    rows = []
    for day, l in lab.items():
        if day not in g or np.isnan(s.at[day, "adr5"]) if day in s.index else True:
            continue
        idx = g[day]
        mm = mod[idx]
        live = idx[(mm >= T(9, 30)) & (mm < T(12))]
        if len(live) < 100:
            continue
        variants = []
        if l in ("bull SMT", "bear SMT"):
            side = 1 if l == "bull SMT" else -1
            variants += [("SMT days", side), ("SMT days FLIPPED", -side)]
            b = bias.get(day, 0)
            if b == side:
                variants.append(("SMT + daily order flow agree", side))
        elif l in ("all swept low", "all swept high"):
            variants.append(("all-swept days (ICT: no setup)", 1 if l == "all swept low" else -1))
        for name, side in variants:
            entry = op[live[0]]
            stop = s.at[day, "am_lo"] if side == 1 else s.at[day, "am_hi"]
            risk = (entry - stop) * side
            if risk <= 0.05 * s.at[day, "adr5"]:
                continue
            tgt = entry + side * 2 * risk
            st = (lo[live] <= stop) if side == 1 else (hi[live] >= stop)
            tg = (hi[live] >= tgt) if side == 1 else (lo[live] <= tgt)
            si = np.argmax(st) if st.any() else 10**9
            ti = np.argmax(tg) if tg.any() else 10**9
            if si == ti == 10**9:
                r = (cl[live[-1]] - entry) * side / risk
            elif si <= ti:
                r = -1.0
            else:
                r = 2.0
            rows.append((name, day.year, r - COST_NQ / risk))
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    M = {s: load(s) for s in SYMS}
    S = {s: session_table(M[s]) for s in SYMS}
    print("loaded", flush=True)
    L = ["# Model N — index futures (NQ/ES/YM M1, 2010-2026)", ""]

    # N1
    rows = []
    for s in SYMS:
        b = rth5(M[s])
        real = extreme_stats(b)
        nulls = {k: [] for k in real}
        for seed in range(N_NULL):
            ns = extreme_stats(seasonal_null_5m(b, 500 + seed))
            for k in real:
                nulls[k].append(ns[k].mean())
        for k, ser in real.items():
            nm = np.mean(nulls[k])
            for d, v in ser.items():
                rows.append((k, s, d.year, v, nm))
        print("N1", s, flush=True)
    n1 = pd.DataFrame(rows, columns=["stat", "sym", "year", "val", "null"])
    L += ["## N1 (H59) timing of the RTH high/low vs seasonal-bootstrap null (5m bars)", "",
          "| claim | n | real | null | effect NQ | effect all 3 | 2010-17 | 2018-26 | verdict |", "|---|---|---|---|---|---|---|---|---|"]
    for k, g in n1.groupby("stat"):
        g = g.assign(ex=g.val - g.null)
        c = [cluster_boot(x.ex, x.year) for x in (g[g.sym == "NQ"], g, g[g.year <= 2017], g[g.year >= 2018])]
        L.append(f"| {k} | {len(g)} | {g.val.mean()*100:.1f}% | {g.null.mean()*100:.1f}% | "
                 + " | ".join(fmt(*x, pct=True) for x in c) + f" | {verdict(c[1][1], c[1][2])} |")

    # N2 / N3
    am = smt_days(S, "on_lo", "am_lo", "on_hi", "am_hi")
    pm = smt_days(S, "s1_lo", "l_lo", "s1_hi", "l_hi")
    rows = smt_outcomes(S, am, "p0930", "p1200", "N2 AM SMT (05:00-09:30 vs overnight) -> 09:30-12:00") \
        + smt_outcomes(S, pm, "p1330", "p1600", "N3 PM SMT (12:00-13:30 vs AM) -> 13:30-16:00")
    so = pd.DataFrame(rows, columns=["test", "group", "year", "val"])
    L += ["", "## N2/N3 (H58/H60) index SMT -> NQ return in ADR5 units, signed with the SMT", "",
          "Positive = moved in the SMT direction. Compare each SMT row with its 'no SMT' control.", "",
          "| test | group | n | mean (ADR5) | 2010-17 | 2018-26 |", "|---|---|---|---|---|---|"]
    for (t, gname), g in so.groupby(["test", "group"]):
        e = cluster_boot(g.val, g.year)
        e1 = cluster_boot(g[g.year <= 2017].val, g[g.year <= 2017].year)
        e2 = cluster_boot(g[g.year >= 2018].val, g[g.year >= 2018].year)
        L.append(f"| {t} | {gname} | {len(g)} | {fmt(*e)} | {fmt(*e1)} | {fmt(*e2)} |")
    L += ["", "Label counts (AM): " + ", ".join(f"{k} {v}" for k, v in am.value_counts().items()),
          "", "Label counts (PM): " + ", ".join(f"{k} {v}" for k, v in pm.value_counts().items())]

    # N4
    nqd = S["NQ"].dropna(subset=["rth_hi"])
    dd = pd.DataFrame({"open": nqd["p0930"], "high": nqd["rth_hi"], "low": nqd["rth_lo"], "close": nqd["p1600"]}).dropna()
    ob = levels.order_flow_bias(dd)
    bias = dict(zip(dd.index[1:], ob[:-1]))  # known at the prior session's close
    tr = pd.DataFrame(nq_trades(M["NQ"], S, am, bias), columns=["variant", "year", "R"])
    L += ["", "## N4 Model N trade on NQ (09:30 entry, stop beyond 05:00-09:30 sweep, 2R, flat 12:00, 0.75 pt cost)", "",
          "| variant | n | R/trade | 2010-17 | 2018-26 | verdict |", "|---|---|---|---|---|---|"]
    for v, g in tr.groupby("variant"):
        e = cluster_boot(g.R, g.year)
        e1 = cluster_boot(g[g.year <= 2017].R, g[g.year <= 2017].year)
        e2 = cluster_boot(g[g.year >= 2018].R, g[g.year >= 2018].year)
        L.append(f"| {v} | {len(g)} | {fmt(*e)} | {fmt(*e1)} | {fmt(*e2)} | {verdict(e[1], e[2])} |")
    text = "\n".join(L)
    (OUT / "index_model_n.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
