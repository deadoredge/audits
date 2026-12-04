"""
Mechanical-artefact control: rerun the path-based tests on synthetic H1 data
made by shuffling each pair's real H1 bars as whole units (shape and fat
tails kept, all time structure destroyed). Every hit-rate excess should be
~0 and every trade ~ -cost. Anything else is a measurement artefact.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ictlab import data as D  # noqa: E402
from ictlab.path import Paths  # noqa: E402
from ictlab.stats import cluster_boot, fmt, verdict  # noqa: E402
import daily_components as DC  # noqa: E402


def shuffled_h1(sym: str, seed: int) -> pd.DataFrame:
    h = D.load_raw(sym, "H1")
    o, hi, lo, c = (np.log(h[x].to_numpy(float)) for x in ("open", "high", "low", "close"))
    body, up, dn = c - o, hi - o, lo - o
    r = np.random.default_rng(seed)
    p = r.permutation(len(h))
    body, up, dn = body[p], up[p], dn[p]
    close = np.log(h["close"].iloc[0]) + np.cumsum(body)
    open_ = np.r_[np.log(h["open"].iloc[0]), close[:-1]]
    return pd.DataFrame({"ts": h["ts"], "open": np.exp(open_), "high": np.exp(open_ + up),
                         "low": np.exp(open_ + dn), "close": np.exp(close), "volume": 0.0})


def main():
    rows = []
    for sym in ("EURUSD", "GBPUSD", "USDJPY", "AUDUSD"):
        for seed in (1, 2):
            P = Paths(sym, h_raw=shuffled_h1(sym, seed))
            years = P.d.index.year.to_numpy()
            for test, rs in (("T1 FVG", DC.t1_fvg(P)), ("T2 draw", DC.t2_draw(P)), ("T3 OTE", DC.t3_ote(P)),
                             ("T4 OB 2R", DC.t4_ob(P)), ("T5 MSS 2R", DC.t5_breaker(P)), ("T8 equal", DC.t8_equal_highs(P))):
                for g, v, t in rs:
                    rows.append((test, g, v, years[t] + 100 * seed))
            print(sym, seed, flush=True)
    df = pd.DataFrame(rows, columns=["test", "group", "val", "year"])
    out = ["# Synthetic control (shuffled H1 bars, 4 pairs x 2 seeds)", "",
           "Expected: hit-rate excess ~0; trade R ~ -cost (~-0.02R).", "",
           "| test | group | n | value | verdict |", "|---|---|---|---|---|"]
    for (t, g), gg in df.groupby(["test", "group"]):
        e, lo, hi = cluster_boot(gg.val, gg.year)
        v = fmt(e, lo, hi, nd=3) if "2R" in t else fmt(e, lo, hi, pct=True)
        out.append(f"| {t} | {g} | {gg.val.notna().sum()} | {v} | {verdict(lo, hi)} |")
    text = "\n".join(out)
    (Path(__file__).resolve().parent / "results" / "synthetic_control.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
