"""Build every chart in the write-ups.

    python make_charts.py            # all charts
    python make_charts.py xau dsi    # some

Inputs are files produced by each audit's own scripts (results tables are hard-coded
from the committed results/*.md where noted). DSI charts need dsi-drift/data/ (not shipped).
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent

# Palette: categorical slots 1-2 plus a neutral for baselines.
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#9c9c9c"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 100, "savefig.dpi": 200, "font.size": 11, "font.family": "DejaVu Sans",
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "axes.titlesize": 14, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "xtick.color": INK2, "ytick.color": INK2,
    "legend.frameon": False, "text.color": INK,
})


def save(fig, path: Path, note: str):
    fig.text(0.01, -0.03, note, fontsize=8.5, color=INK2, ha="left", va="top", wrap=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path.relative_to(ROOT))


# ---------------------------------------------------------------- xau-markov
def xau():
    d = ROOT / "xau-markov"
    r = pd.read_csv(d / "daily_returns.csv", index_col=0, parse_dates=True)
    cols = {"buy & hold": ("Buy and hold gold", GRAY, "-"),
            "MS k=2 long50 (walk-forward, filtered)": ("Regime model, honest walk-forward", BLUE, "-"),
            "MS k=2 long50 CHEAT smoothed": ("Same model, peeking at the future", ORANGE, "--")}
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for c, (lab, col, ls) in cols.items():
        eq = (1 + r[c].fillna(0)).cumprod()
        ax.plot(eq.index, eq.values, color=col, lw=2, ls=ls)
        ax.annotate(f"{lab}  ({eq.iloc[-1]:.1f}x)", (eq.index[-1], eq.iloc[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=10, color=INK)
    ax.set_yscale("log")
    ax.set_yticks([1, 2, 3, 4, 6]); ax.set_yticklabels(["1x", "2x", "3x", "4x", "6x"])
    ax.minorticks_off()
    ax.set_title("Gold regime model vs just holding gold, 2008 to 2026")
    ax.set_ylabel("Growth of $1 (log scale)")
    ax.set_xlim(r.index[0], r.index[-1] + pd.Timedelta(days=2400))
    ax.set_xticks([pd.Timestamp(f"{y}-01-01", tz=r.index.tz) for y in range(2008, 2027, 3)], [str(y) for y in range(2008, 2027, 3)])
    save(fig, d / "charts" / "equity.png",
         "Daily XAUUSD, monthly refit, 3 bp per position change, swap not included. Orange uses smoothed probabilities, which see future prices.")

    # drawdowns
    fig, ax = plt.subplots(figsize=(10, 3.6))
    for c, (lab, col, ls) in cols.items():
        eq = (1 + r[c].fillna(0)).cumprod()
        dd = eq / eq.cummax() - 1
        ax.plot(dd.index, dd.values * 100, color=col, lw=1.6, ls=ls, label=f"{lab} (worst {dd.min()*100:.0f}%)")
    ax.set_title("Drawdowns: the peeking version looks far safer than it is")
    ax.set_ylabel("Drawdown, %")
    ax.legend(loc="lower left", fontsize=9.5)
    save(fig, d / "charts" / "drawdown.png", "Same data and settings as the equity chart.")


# ---------------------------------------------------------------- dsi-drift
def dsi():
    d = ROOT / "dsi-drift"
    sys.path.insert(0, str(d / "src"))
    from bt2 import load2  # noqa: E402

    df = load2("10")
    conf = np.maximum(df.q, 1 - df.q)
    bins = [0.5, 0.6, 0.7, 0.8, 1.0001]
    labels = ["50 to 60%", "60 to 70%", "70 to 80%", "above 80%"]
    sp = df.groupby(pd.cut(conf, bins, labels=labels, right=False), observed=True).sp_bp.median()
    print("DSI 10 median spread by confidence (bp):", sp.round(2).to_dict())

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    x = np.arange(len(sp))
    ax.bar(x, sp.values, width=0.6, color=BLUE, edgecolor="white", linewidth=2)
    for i, v in enumerate(sp.values):
        ax.text(i, v + 0.3, f"{v:.1f} bp", ha="center", fontsize=11, color=INK)
    ax.set_xticks(x, labels)
    ax.set_xlabel("Model's confidence that the index is drifting")
    ax.set_ylabel("Median spread, bp")
    ax.grid(axis="x", visible=False)
    ax.set_title("DSI 10: the spread widens as the signal gets stronger")
    save(fig, d / "charts" / "spread_vs_confidence.png",
         "Deriv demo MT5, every minute 30 Dec 2025 to 26 Nov 2026. Spread measured at each minute's close.")

    # markout vs spread, in index points (ALL row of src/markout.py)
    h = np.array([0, 1, 5, 15, 30, 60, 120, 180])
    m = np.array([0, 0.26, 0.96, 1.64, 1.91, 1.95, 2.10, 2.06])
    ci = np.array([0, 0.01, 0.05, 0.17, 0.37, 0.76, 1.55, 2.34])
    spread_pts = float((df.ask_c - df.bid_c)[conf >= 0.8].median())
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.fill_between(h, m - ci, m + ci, color=BLUE, alpha=0.15, lw=0)
    ax.plot(h, m, color=BLUE, lw=2, marker="o", ms=5)
    ax.axhline(spread_pts, color=ORANGE, lw=2, ls="--")
    ax.text(182, spread_pts, f"  Typical spread when the\n  signal fires ({spread_pts:.1f} pts)", va="center", fontsize=10)
    ax.text(182, m[-1], "  Average move in the\n  signal's direction", va="center", fontsize=10)
    ax.set_xlim(0, 250)
    ax.set_xticks([0, 15, 30, 60, 120, 180])
    ax.set_xlabel("Minutes after an 80%+ signal")
    ax.set_ylabel("Index points")
    ax.set_title("The drift is real. It's just smaller than the spread.")
    save(fig, d / "charts" / "markout_vs_spread.png",
         "96,134 signal minutes, 30 Dec 2025 to 26 Nov 2026. Band = 95% interval. The 3 hour hold is no better than 30 minutes, with 6x the noise.")

    # EA in-window vs unseen (MT5 Strategy Tester, real ticks, default inputs)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    vals = [273.9, -75.3]
    names = ["Window it was tuned on\n18 Sep to 25 Nov 2026", "The 8.5 months before\n1 Jan to 17 Sep 2026"]
    ax.bar([0, 1], vals, width=0.55, color=[BLUE, ORANGE], edgecolor="white", linewidth=2)
    for i, v in enumerate(vals):
        ax.text(i, v + (8 if v > 0 else -22), f"{v:+.1f}%", ha="center", fontsize=13, fontweight="bold")
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks([0, 1], names)
    ax.set_ylabel("Account return, %")
    ax.set_ylim(-110, 310)
    ax.grid(axis="x", visible=False)
    ax.set_title("The shared EA, run on real ticks")
    save(fig, d / "charts" / "ea_in_vs_out.png",
         "MT5 Strategy Tester, real ticks, $1,000, default inputs (6% risk). 164 trades in window, 356 before it. Max drawdown before the window: 84%.")


# ---------------------------------------------------------------- ict-mentorship
def ict():
    d = ROOT / "ict-mentorship"
    # Effect over the matched null, percentage points, 95% CI (research/results/FINDINGS.md, all 10 pairs)
    rows = [
        ("FVGs get filled (large gaps)", -1.2, -3.4, 1.2),
        ("Equal highs/lows get run", -0.6, -2.3, 0.9),
        ("Tuesday makes the weekly high", 0.9, -1.0, 2.7),
        ("Judas swing at the open", 0.0, -0.6, 0.6),
        ("NY continues the London move", -0.2, -0.8, 0.4),
        ("CBDR 1-2 SD band holds the extreme", -1.9, -2.6, -1.3),
        ("Kill zone holds the daily high", 2.0, 1.2, 2.8),
        ("Monthly bias picks the side taken", 2.3, 0.7, 3.9),
        ("...and plain 60-day momentum", 2.1, 0.7, 3.5),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    y = np.arange(len(rows))[::-1]
    for yi, (lab, v, lo, hi) in zip(y, rows):
        col = GRAY if lab.startswith("...") else BLUE
        ax.plot([lo, hi], [yi, yi], color=col, lw=2.5, solid_capstyle="round")
        ax.plot(v, yi, "o", color=col, ms=8, mec="white", mew=2)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set_xlabel("Better than chance by (percentage points)")
    ax.grid(axis="y", visible=False)
    ax.set_title("ICT claims vs a matched random baseline")
    save(fig, d / "charts" / "claims_vs_chance.png",
         "10 FX pairs, 2005 to 2026. Line = 95% interval, bootstrapped by year. Kill zone effect is real but tiny. Monthly bias is the same as momentum.")

    # Entry around the 00:00 NY open: bias vs flipped vs random (research/results/intraday_trades_A.md, k=0)
    grp = ["Entry 00:00 to 10:00", "Entry in London 01:00 to 05:00"]
    vals = {"Daily order flow bias": [-0.042, -0.045], "Bias flipped": [-0.050, -0.041], "Random side": [-0.044, -0.037]}
    cols = [BLUE, ORANGE, GRAY]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    w = 0.25
    for i, ((lab, v), c) in enumerate(zip(vals.items(), cols)):
        xs = np.arange(2) + (i - 1) * w
        ax.bar(xs, v, width=w - 0.02, color=c, edgecolor="white", linewidth=2, label=lab)
        for xx, vv in zip(xs, v):
            ax.text(xx, vv - 0.002, f"{vv:.3f}R", ha="center", va="top", fontsize=9.5)
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(np.arange(2), grp)
    ax.set_ylabel("Average R per trade, after costs")
    ax.set_ylim(-0.075, 0.005)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="lower left", ncol=3, fontsize=9.5)
    ax.set_title("Using the ICT bias is no better than flipping a coin")
    save(fig, d / "charts" / "bias_vs_random.png",
         "1-minute EURUSD, GBPUSD, USDJPY, 2010 to 2026. Stop 0.3x ADR, 2R target, flat by 15:00 NY. All 42 variants lost money.")


if __name__ == "__main__":
    want = sys.argv[1:] or ["xau", "dsi", "ict"]
    for w in want:
        globals()[w]()
