"""
Batch 2b.

(A) Bias + intraday entry below/above the 00:00 NY open (H53, H15, Model D0/B core).
    Bias (known at the prior day's close): daily order flow, weekly order flow,
    20-day momentum; baselines: the same trade with bias flipped, and a random side.
    Bull: buy limit at 00:00 open - k*ADR5, fill window 00:00-10:00 NY (or London
    01:00-05:00 only), stop = entry - 0.3*ADR5, target = entry + 0.6*ADR5 (2R),
    else exit at 15:00 NY. Mirror for bear. M1 data, conservative ties (a bar
    touching both stop and target, or the stop in the fill bar, is a loss).

(B) SMT on NY-aligned 4H bars, EURUSD vs GBPUSD (and each vs DXY):
    reversal-direction forward return (ATR-normalised) after SMT vs non-SMT
    swings, split by kill-zone slot. M12-E03: "daily into 4H is the heart of it".

Run: python research/intraday_trades.py -> research/results/intraday_trades.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ictlab import data as D, levels, smt as S, swings as SW  # noqa: E402
from ictlab.stats import cluster_boot, fmt, verdict  # noqa: E402
import daily_components as DC  # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
COST = {"EURUSD": 1.2, "GBPUSD": 1.8, "USDJPY": 1.4}  # round-trip pips incl. slippage


# ------------------------------------------------------------ (A)

class Minute:
    def __init__(self, sym):
        m = D.with_ny(D.load_raw(sym, "M1"))
        self.hi = m["high"].to_numpy(float)
        self.lo = m["low"].to_numpy(float)
        self.cl = m["close"].to_numpy(float)
        self.op = m["open"].to_numpy(float)
        ny = m["ny"]
        self.mins = (ny.dt.hour * 60 + ny.dt.minute).to_numpy()
        td = m["tday"].to_numpy()
        self.days, first = np.unique(td, return_index=True)
        self.first = first
        self.last = np.r_[first[1:], len(m)]

    def day_slice(self, i):
        return self.first[i], self.last[i]


def run_trade(M: Minute, a, b, side, entry, stop, target, fill_from, fill_to, exit_at):
    """Minute-of-day windows in NY minutes (0..1439); the day runs 17:00 -> 17:00."""
    mins = M.mins[a:b]
    # 17:00-23:59 are the evening before; only the 00:00-17:00 part is used here
    day_part = mins < 17 * 60
    fill = np.flatnonzero(day_part & (mins >= fill_from) & (mins < fill_to) &
                          ((M.lo[a:b] <= entry) if side == 1 else (M.hi[a:b] >= entry)))
    if len(fill) == 0:
        return None
    f = a + fill[0]
    # a limit order resting through a gap fills at the bar open (the better price)
    entry = min(entry, M.op[f]) if side == 1 else max(entry, M.op[f])
    if (entry - stop) * side <= 0:
        return None
    risk = abs(entry - stop)
    # stop in the fill bar -> loss (conservative)
    if (M.lo[f] <= stop) if side == 1 else (M.hi[f] >= stop):
        return -1.0
    j = np.arange(f + 1, b)
    jm = M.mins[f + 1:b]
    live = (jm < exit_at)
    j, = np.nonzero(live)
    j = j + f + 1
    if len(j) == 0:
        return (M.cl[f] - entry) * side / risk
    hs, ls = M.hi[j], M.lo[j]
    st = (ls <= stop) if side == 1 else (hs >= stop)
    tg = (hs >= target) if side == 1 else (ls <= target)
    s_i = np.argmax(st) if st.any() else 10**9
    t_i = np.argmax(tg) if tg.any() else 10**9
    if s_i == t_i == 10**9:
        return (M.cl[j[-1]] - entry) * side / risk
    if s_i <= t_i:
        return -1.0
    return abs(target - entry) / risk


def bias_trades(sym, rng):
    d = D.daily(sym)
    M = Minute(sym)
    adr5 = (d["high"] - d["low"]).rolling(5).mean().shift(1).to_numpy()
    P = type("P", (), {})()
    P.d, P.dc, P.n = d, d["close"].to_numpy(float), len(d)
    bias = {"D order flow": DC._bias_by_day(P, "D"), "W order flow": DC._bias_by_day(P, "W")}
    c = P.dc
    m20 = np.zeros(P.n, int)
    m20[21:] = np.sign(c[20:-1] - c[:-21]).astype(int)
    bias["20d momentum"] = m20
    pos = pd.Index(M.days).get_indexer(d.index)
    pip = D.pip_size(sym)
    rows = []
    for t in range(30, P.n):
        mi = pos[t]
        if mi < 0 or np.isnan(adr5[t]):
            continue
        a, b = M.day_slice(mi)
        mins = M.mins[a:b]
        z = np.flatnonzero(mins == 0)
        if len(z) == 0:
            continue
        o00 = M.op[a + z[0]]
        A = adr5[t]
        rside = rng.choice([-1, 1])
        for win, (f0, f1) in (("00-10", (0, 600)), ("London 01-05", (60, 300))):
            for k in (0.0, 0.15, 0.3):
                sides = {f"{bn}": bv[t] for bn, bv in bias.items()}
                sides.update({f"{bn} FLIPPED": -bv[t] for bn, bv in bias.items()})
                sides["random side"] = rside
                for name, sd in sides.items():
                    if sd == 0:
                        continue
                    entry = o00 - sd * k * A
                    stop = entry - sd * 0.3 * A
                    tgt = entry + sd * 0.6 * A
                    r = run_trade(M, a, b, sd, entry, stop, tgt, f0, f1, 15 * 60)
                    if r is None:
                        continue
                    r -= COST[sym] * pip / (0.3 * A)
                    rows.append((sym, d.index[t].year, name, win, k, r))
    return rows


# ------------------------------------------------------------ (B)

def h4(sym: str | None, h1: pd.DataFrame | None = None) -> pd.DataFrame:
    h = D.with_ny(D.load_raw(sym, "H1") if h1 is None else h1)
    slot = ((h["ny"].dt.hour - 17) % 24) // 4
    key = h["tday"] + pd.to_timedelta(slot * 4, unit="h")
    out = h.groupby(key).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                             close=("close", "last"), n=("close", "size"))
    out = out[out["n"] >= 3].drop(columns="n")
    out["slot"] = ((out.index - out.index.normalize()) / pd.Timedelta(hours=4)).astype(int)
    return out


SLOT_NAME = {0: "17-21", 1: "21-01", 2: "01-05 London", 3: "05-09 London/NY", 4: "09-13 NY", 5: "13-17"}


def smt_4h(a: pd.DataFrame, b: pd.DataFrame, label: str, invert: bool):
    ev = S.smt(a, b, lookback=30, invert_b=invert)
    idx = a.index.intersection(b.index)
    A = a.loc[idx]
    at = SW.atr(A)
    c = A["close"].to_numpy()
    rows = []
    for r in ev.itertuples():
        k = r.known
        if k + 12 >= len(A) or np.isnan(at[k]):
            continue
        want = 1 if r.kind == "L" else -1
        for hz in (6, 12):
            fr = (c[k + hz] - c[k]) * want / at[k]
            rows.append((label, A.index[r.i].year, SLOT_NAME[int(A["slot"].iloc[r.i])],
                         "SMT" if r.smt else "no SMT", hz, fr))
    return rows


def main(only_a: bool = False):
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(3)
    L = ["# Intraday trades & 4H SMT", ""]
    # (A)
    rows = []
    for sym in COST:
        rows += bias_trades(sym, rng)
        print(sym, "trades", flush=True)
    tr = pd.DataFrame(rows, columns=["sym", "year", "bias", "window", "k", "R"])
    tr.to_parquet(OUT / "intraday_trades_rows.parquet")
    L += ["## (A) Daily bias + entry beyond the 00:00 NY open (M1, EURUSD/GBPUSD/USDJPY 2010-2026)", "",
          "R per trade after costs; stop 0.3xADR5, target 2R, flat 15:00 NY. k = entry distance beyond the 00:00 open in ADR5 units.", "",
          "| window | k | bias | n | R/trade | 2010-17 | 2018-26 | verdict |", "|---|---|---|---|---|---|---|---|"]
    for (w, k, bn), g in tr.groupby(["window", "k", "bias"]):
        e = cluster_boot(g.R, g.year)
        e1 = cluster_boot(g[g.year <= 2017].R, g[g.year <= 2017].year)
        e2 = cluster_boot(g[g.year >= 2018].R, g[g.year >= 2018].year)
        L.append(f"| {w} | {k} | {bn} | {len(g)} | {fmt(*e)} | {fmt(*e1)} | {fmt(*e2)} | {verdict(e[1], e[2])} |")
    if only_a:
        text = chr(10).join(L)
        (OUT / "intraday_trades_A.md").write_text(text, encoding="utf-8")
        print(text)
        return
    # (B)
    e4, g4 = h4("EURUSD"), h4("GBPUSD")
    dx = h4(None, D.dxy_hourly())
    rows = smt_4h(e4, g4, "EURUSD vs GBPUSD", False) + smt_4h(g4, e4, "GBPUSD vs EURUSD", False) \
        + smt_4h(e4, dx, "EURUSD vs DXY", True) + smt_4h(g4, dx, "GBPUSD vs DXY", True)
    sm = pd.DataFrame(rows, columns=["pair", "year", "slot", "smt", "hz", "fr"])
    sm.to_parquet(OUT / "smt4h_rows.parquet")
    L += ["", "## (B) 4H SMT: reversal-direction forward return in ATR(4H) units", "",
          "Difference = SMT swings minus non-SMT swings (positive = ICT right).", "",
          "| pair | horizon | slot | n SMT | SMT | no SMT | difference | verdict |", "|---|---|---|---|---|---|---|---|"]
    for (p, hz), g in sm.groupby(["pair", "hz"]):
        for slot in ["all"] + sorted(g.slot.unique()):
            gg = g if slot == "all" else g[g.slot == slot]
            s1, s0 = gg[gg.smt == "SMT"], gg[gg.smt == "no SMT"]
            m0 = s0.fr.mean()
            e = cluster_boot(s1.fr - m0, s1.year)
            L.append(f"| {p} | {hz}x4H | {slot} | {len(s1)} | {s1.fr.mean():+.3f} | {m0:+.3f} | {fmt(*e)} | {verdict(e[1], e[2])} |")
    text = "\n".join(L)
    (OUT / "intraday_trades.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main(only_a=len(sys.argv) > 1 and sys.argv[1] == "A")
