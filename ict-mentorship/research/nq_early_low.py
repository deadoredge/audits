"""
NQ early-low effect as a trade (follow-up to index_model_n.py N1:
the RTH low forms in 09:30-10:30 +7.6 pp more often than a seasonal null).

Rules fixed before running (5-minute RTH bars, conservative same-bar ties):
  L1  10:30 buy at the open of the 10:30 bar; stop = first-hour (09:30-10:30) low;
      exit 16:00 close.
  L2  L1 + 2R target.
  L3  L1 only when the 10:30 open is above the first-hour midpoint.
  S1  mirror short (stop = first-hour high) -- the control; the effect predicts L1 > S1.
  B0  buy 10:30, hold to 16:00, no stop; reported in R using L1's risk (pure drift).
Skip days where risk < 0.05 * ADR5 (prior 5 RTH ranges).
Markets: NQ (discovery), ES/YM (discovery set), RTY 2017-2026 (holdout: not
used in the discovery run). Each rule also runs on seasonal-bootstrap data
(each 5m slot redrawn from a random day's same slot), which keeps the
intraday drift/volatility profile per slot and removes within-day dependence.

Run: python research/nq_early_low.py -> research/results/nq_early_low.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ictlab.stats import cluster_boot, fmt, verdict  # noqa: E402
import index_model_n as MN  # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
COST = {"NQ": 0.75, "ES": 0.5, "YM": 2.0, "RTY": 0.3}  # round-trip points
N_NULL = 5


def trades(b: pd.DataFrame, sym: str) -> pd.DataFrame:
    rows = []
    days = b["sday"].to_numpy()
    starts = np.flatnonzero(np.r_[True, days[1:] != days[:-1]])
    o, h, l, c = (b[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    rng = pd.Series([h[s:s + 78].max() - l[s:s + 78].min() for s in starts])
    adr5 = rng.rolling(5).mean().shift(1).to_numpy()
    cost = COST[sym]
    for k, s in enumerate(starts):
        if np.isnan(adr5[k]):
            continue
        fh_hi, fh_lo = h[s:s + 12].max(), l[s:s + 12].min()
        e = o[s + 12]
        rest = slice(s + 12, s + 78)
        hi, lo = h[rest], l[rest]
        exit_px = c[s + 77]
        y = pd.Timestamp(days[s]).year
        for name, side, stop, filt, tgt_mult in (
            ("L1 long, stop 1st-hour low, exit 16:00", 1, fh_lo, True, None),
            ("L2 = L1 + 2R target", 1, fh_lo, True, 2.0),
            ("L3 = L1 if 10:30 above 1st-hour mid", 1, fh_lo, e > (fh_hi + fh_lo) / 2, None),
            ("S1 mirror short (control)", -1, fh_hi, True, None),
        ):
            risk = (e - stop) * side
            if not filt or risk < 0.05 * adr5[k]:
                continue
            st = (lo <= stop) if side == 1 else (hi >= stop)
            si = np.argmax(st) if st.any() else 10**9
            ti = 10**9
            if tgt_mult:
                tgt = e + side * tgt_mult * risk
                tg = (hi >= tgt) if side == 1 else (lo <= tgt)
                ti = np.argmax(tg) if tg.any() else 10**9
            if si == ti == 10**9:
                r = (exit_px - e) * side / risk
            elif si <= ti:
                r = -1.0
            else:
                r = tgt_mult
            rows.append((sym, y, name, r - cost / risk))
            if name.startswith("L1"):
                rows.append((sym, y, "B0 buy 10:30 hold to 16:00, no stop (R of L1 risk)",
                             (exit_px - e) / risk - cost / risk))
    return pd.DataFrame(rows, columns=["sym", "year", "rule", "R"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    real, null = [], []
    for sym in ("NQ", "ES", "YM", "RTY"):
        b = MN.rth5(MN.load(sym))
        real.append(trades(b, sym))
        for seed in range(N_NULL):
            t = trades(MN.seasonal_null_5m(b, 900 + seed), sym)
            t["year"] = t["year"] + 10000 * (seed + 1)  # keep null years distinct for clustering
            null.append(t)
        print(sym, flush=True)
    R, N = pd.concat(real), pd.concat(null)
    R.to_parquet(OUT / "nq_early_low_rows.parquet")
    L = ["# NQ early-low effect as a trade", "",
         "R per trade after costs (NQ 0.75 / ES 0.5 / YM 2 / RTY 0.3 pt). 5m RTH bars. "
         "Null = the same rule on seasonal-bootstrap days. RTY 2017-26 is the holdout market.", ""]
    for sym in ("NQ", "ES", "YM", "RTY"):
        L += [f"## {sym}", "", "| rule | n | R/trade real | null | real − null | first half | second half | verdict (real − null) |",
              "|---|---|---|---|---|---|---|---|"]
        r, n = R[R.sym == sym], N[N.sym == sym]
        ys = sorted(r.year.unique())
        mid = ys[len(ys) // 2]
        for rule in sorted(r.rule.unique()):
            g, gn = r[r.rule == rule], n[n.rule == rule]
            nm = gn.R.mean()
            e = cluster_boot(g.R, g.year)
            d = cluster_boot(g.R - nm, g.year)
            h1 = cluster_boot(g[g.year < mid].R, g[g.year < mid].year)
            h2 = cluster_boot(g[g.year >= mid].R, g[g.year >= mid].year)
            L.append(f"| {rule} | {len(g)} | {fmt(*e)} | {nm:+.3f} | {fmt(*d)} | {fmt(*h1)} | {fmt(*h2)} | {verdict(d[1], d[2])} |")
        L.append("")
    # yearly L1 for NQ and RTY
    L += ["## L1 by year", "", "| year | NQ | RTY |", "|---|---|---|"]
    l1 = R[R.rule.str.startswith("L1")]
    for y in sorted(l1.year.unique()):
        cell = lambda s: (f"{l1[(l1.sym == s) & (l1.year == y)].R.mean():+.3f}" if ((l1.sym == s) & (l1.year == y)).any() else "")
        L.append(f"| {y} | {cell('NQ')} | {cell('RTY')} |")
    text = "\n".join(L)
    (OUT / "nq_early_low.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
