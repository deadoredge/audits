"""
Batch 2: intraday time-of-day claims (H3/H44, H4, H15, H37/H50, H38, H43,
H46, H49, H54, H56, H57, H72).

Null = seasonal bootstrap: each real H1 bar is replaced by a bar drawn from a
random real week at the same hour-of-week (bar shape kept, prices chained).
It keeps the intraday/intraweek volatility profile and fat tails and destroys
all dependence between hours. Every statistic is computed identically on
real and null series; the effect is real minus null, with a year-clustered
CI on the real per-day values.

Statistics where the null would be wrong because it also destroys
volatility clustering (H46, H49) are compared with real unconditional rates.

Run: python research/intraday_components.py -> research/results/intraday_components.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ictlab import data as D  # noqa: E402
from ictlab.stats import cluster_boot, fmt, verdict  # noqa: E402

PRIMARY = ["EURUSD", "GBPUSD"]
N_NULL = 8
OUT = Path(__file__).resolve().parent / "results"


# ------------------------------------------------------------ series

def hourly(sym: str) -> pd.DataFrame:
    h = D.with_ny(D.load_raw(sym, "H1"))
    h["hour"] = h["ny"].dt.hour
    h["dow"] = h["tday"].dt.dayofweek  # trading-day weekday (Sun-evening bars -> Monday)
    h["week"] = h["tday"] - pd.to_timedelta(h["dow"], unit="D")
    h["cdate"] = h["ny"].dt.tz_localize(None).dt.normalize()
    return h.reset_index(drop=True)


def seasonal_null(h: pd.DataFrame, seed: int) -> pd.DataFrame:
    r = np.random.default_rng(seed)
    o, hi, lo, c = (np.log(h[x].to_numpy(float)) for x in ("open", "high", "low", "close"))
    body, up, dn = c - o, hi - o, lo - o
    key = (h["dow"] * 24 + h["hour"]).to_numpy()
    src = np.empty(len(h), int)
    for k in np.unique(key):
        idx = np.flatnonzero(key == k)
        src[idx] = r.choice(idx, len(idx), replace=True)
    b, u, d_ = body[src], up[src], dn[src]
    close = o[0] + np.cumsum(b)
    open_ = np.r_[o[0], close[:-1]]
    out = h.copy()
    out["open"], out["close"] = np.exp(open_), np.exp(close)
    out["high"], out["low"] = np.exp(open_ + u), np.exp(open_ + d_)
    return out


# ------------------------------------------------------------ per-day measures

def _win(h, g, mask, col, fn):
    return h[mask].groupby(g[mask])[col].agg(fn)


def day_measures(h: pd.DataFrame, pip: float) -> pd.DataFrame:
    g = h["tday"]
    day = h.groupby(g).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                           close=("close", "last"), n=("close", "size"))
    ih = h.groupby(g)["high"].idxmax()
    il = h.groupby(g)["low"].idxmin()
    day["h_hour"] = h.loc[ih.values, "hour"].to_numpy()
    day["l_hour"] = h.loc[il.values, "hour"].to_numpy()
    day["h_pos"] = (ih - h.groupby(g).apply(lambda x: x.index[0])).to_numpy()
    day["l_pos"] = (il - h.groupby(g).apply(lambda x: x.index[0])).to_numpy()
    day = day[day["n"] >= 20]
    hr = h["hour"]
    # 00:00 NY open, London (01-05), NY KZ (07-10), NY session (08-12), true-day close 15:00
    def first_open(m):
        return h[m].groupby(g[m])["open"].first()
    day["o00"] = first_open(hr == 0)
    day["o02"] = first_open(hr == 2)
    day["o07"] = first_open(hr == 7)
    day["o08"] = first_open(hr == 8)
    day["o05"] = first_open(hr == 5)
    day["o12"] = first_open(hr == 12)
    day["o10"] = first_open(hr == 10)
    day["c1459"] = h[hr == 14].groupby(g[hr == 14])["close"].last()
    lm = hr.between(1, 4)
    day["lon_hi"], day["lon_lo"] = _win(h, g, lm, "high", "max"), _win(h, g, lm, "low", "min")
    m5 = hr.isin([17, 18, 19, 20, 21, 22, 23, 0, 1, 2, 3, 4])
    day["to05_hi"], day["to05_lo"] = _win(h, g, m5, "high", "max"), _win(h, g, m5, "low", "min")
    m1030 = m5 | hr.between(5, 9)
    day["to10_hi"], day["to10_lo"] = _win(h, g, m1030, "high", "max"), _win(h, g, m1030, "low", "min")
    m12 = hr.between(10, 11)
    day["h10_12_hi"], day["h10_12_lo"] = _win(h, g, m12, "high", "max"), _win(h, g, m12, "low", "min")
    day["c11"] = h[hr == 11].groupby(g[hr == 11])["close"].last()
    # CBDR = 14:00-20:00 NY of the previous calendar day (Tue-Fri only)
    cm = hr.between(14, 19)
    cb = h[cm].groupby(h.loc[cm, "cdate"]).agg(cb_hi=("high", "max"), cb_lo=("low", "min"), cb_n=("close", "size"))
    cb.index = cb.index + pd.Timedelta(days=1)
    day = day.join(cb, how="left")
    day.loc[day["cb_n"] < 6, ["cb_hi", "cb_lo"]] = np.nan
    day["adr5"] = (day["high"] - day["low"]).rolling(5).mean().shift(1)
    day["range"] = day["high"] - day["low"]
    day["up"] = day["close"] > day["open"]
    day["pip"] = pip
    return day


def week_measures(h: pd.DataFrame) -> pd.DataFrame:
    g = h["week"]
    wk = h.groupby(g).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                          close=("close", "last"), n=("close", "size"))
    ih = h.groupby(g)["high"].idxmax()
    il = h.groupby(g)["low"].idxmin()
    wk["h_dow"] = h.loc[ih.values, "dow"].to_numpy()
    wk["l_dow"] = h.loc[il.values, "dow"].to_numpy()
    wk["h_hour"] = h.loc[ih.values, "hour"].to_numpy()
    wk["l_hour"] = h.loc[il.values, "hour"].to_numpy()
    wk["h_idx"], wk["l_idx"] = ih.to_numpy(), il.to_numpy()
    wk = wk[wk["n"] >= 100]
    # Monday 00:00 NY open
    mm = (h["dow"] == 0) & (h["hour"] == 0)
    wk["mon00"] = h[mm].groupby(g[mm])["open"].first()
    # Wed 11:00: range covered through Wed 10:59
    wm = (h["dow"] < 2) | ((h["dow"] == 2) & ((h["hour"] <= 10) | (h["hour"] >= 17)))
    wk["to_wed11_hi"] = h[wm].groupby(g[wm])["high"].max()
    wk["to_wed11_lo"] = h[wm].groupby(g[wm])["low"].min()
    # Tue 00:00 -> Thu 10:00 window
    tm = ((h["dow"] == 1) & (h["hour"] < 17)) | ((h["dow"] == 2)) | ((h["dow"] == 3) & (h["hour"] < 10)) \
        | ((h["dow"] == 3) & (h["hour"] >= 17))
    tm &= ~((h["dow"] == 1) & (h["hour"] >= 17))  # Tue-evening bars belong to Wed tday already
    wk["tt_hi"] = h[tm].groupby(g[tm])["high"].max()
    wk["tt_lo"] = h[tm].groupby(g[tm])["low"].min()
    # did price trade below both opens before the week's high? (up weeks)
    lo_before_hi = []
    hi_before_lo = []
    lows, highs = h["low"].to_numpy(), h["high"].to_numpy()
    starts = h.groupby(g).apply(lambda x: x.index[0])
    for w, r in wk.iterrows():
        s = starts[w]
        a = lows[s:int(r.h_idx) + 1].min()
        b = highs[s:int(r.l_idx) + 1].max()
        ref_lo = min(r.open, r.mon00) if not np.isnan(r.mon00) else r.open
        ref_hi = max(r.open, r.mon00) if not np.isnan(r.mon00) else r.open
        lo_before_hi.append(a < ref_lo)
        hi_before_lo.append(b > ref_hi)
    wk["below_opens_first"] = lo_before_hi
    wk["above_opens_first"] = hi_before_lo
    wk["up"] = wk["close"] > wk["open"]
    return wk


# ------------------------------------------------------------ statistics
# each returns {name: Series indexed by date (per-event 0/1 or value)}

def day_stats(d: pd.DataFrame) -> dict[str, pd.Series]:
    s = {}
    up, dn = d["up"], ~d["up"]
    s["H44 daily high in 01-05 or 07-10"] = d["h_hour"].isin([1, 2, 3, 4, 7, 8, 9]).astype(float)
    s["H44 daily low in 01-05 or 07-10"] = d["l_hour"].isin([1, 2, 3, 4, 7, 8, 9]).astype(float)
    s["H3 up day: low in London 01-05"] = d.loc[up, "l_hour"].isin([1, 2, 3, 4]).astype(float)
    s["H3 down day: high in London 01-05"] = d.loc[dn, "h_hour"].isin([1, 2, 3, 4]).astype(float)
    s["H15 up day: low below 00:00 open"] = (d.loc[up, "low"] < d.loc[up, "o00"]).astype(float)[d.loc[up, "o00"].notna()]
    s["H15 down day: high above 00:00 open"] = (d.loc[dn, "high"] > d.loc[dn, "o00"]).astype(float)[d.loc[dn, "o00"].notna()]
    ok = d[["o00", "o02", "c1459"]].notna().all(axis=1)
    j = np.sign(d["o02"] - d["o00"]) * np.sign(d["c1459"] - d["o02"])
    s["H4 Judas: 00-02 move opposite to 02-15 move"] = (j[ok] < 0).astype(float)
    ok = d[["o02", "o05", "o08", "o12"]].notna().all(axis=1)
    lon = np.sign(d["o05"] - d["o02"])
    ny = np.sign(d["o12"] - d["o08"])
    s["H54 NY 08-12 continues London 02-05"] = (lon[ok] == ny[ok]).astype(float)
    frac = ((d["to05_hi"] - d["to05_lo"]) / d["range"])
    s["H57 up day: share of daily range done by 05:00"] = frac[up]
    cb = d["cb_hi"] - d["cb_lo"]
    okc = cb.notna() & (cb < 40 * d["pip"]) & (cb > 0)
    lo_sd = (d["cb_lo"] - d["low"]) / cb
    hi_sd = (d["high"] - d["cb_hi"]) / cb
    s["H43 CBDR<40: up day low within 1-2 SD below CBDR"] = lo_sd[okc & up].between(1, 2).astype(float)
    s["H43 CBDR<40: down day high within 1-2 SD above CBDR"] = hi_sd[okc & dn].between(1, 2).astype(float)
    big = d["to10_hi"] - d["to10_lo"] >= 1.25 * d["adr5"]
    okb = big & d[["o10", "h10_12_hi"]].notna().all(axis=1)
    rng10 = d["to10_hi"] - d["to10_lo"]
    upish = d["o10"] > d["to10_hi"] - 0.5 * rng10
    retr = np.where(upish, d["to10_hi"] - d["h10_12_lo"], d["h10_12_hi"] - d["to10_lo"]) / rng10
    s["H56 range>=1.25 ADR5 by 10:00 -> >=20% retrace 10-12"] = pd.Series(retr >= 0.2, index=d.index)[okb].astype(float)
    return s


def day_stats_realonly(d: pd.DataFrame) -> dict[str, tuple[pd.Series, pd.Series]]:
    """(conditional, unconditional) pairs on real data only."""
    r = d["range"] / d["adr5"]
    nxt = r.shift(-1)
    out = {}
    cond = (d["range"] < d["adr5"]).shift(1).fillna(False).astype(bool)
    exp = (d["range"] > d["adr5"]).astype(float)
    out["H49 yesterday < ADR5 -> today > ADR5"] = (exp[cond], exp[d["adr5"].notna()])
    big = d["range"] > 2 * d["adr5"]
    out["H46 after day > 2x ADR5: next range/ADR5 (lower = ICT right)"] = (-nxt[big], -nxt[d["adr5"].notna()])
    return out


def week_stats(w: pd.DataFrame) -> dict[str, pd.Series]:
    s = {}
    up, dn = w["up"], ~w["up"]
    s["H37 up week: low Mon-Wed"] = w.loc[up, "l_dow"].isin([0, 1, 2]).astype(float)
    s["H37 down week: high Mon-Wed"] = w.loc[dn, "h_dow"].isin([0, 1, 2]).astype(float)
    s["H50 up week: low on Tuesday"] = (w.loc[up, "l_dow"] == 1).astype(float)
    s["H50 down week: high on Tuesday"] = (w.loc[dn, "h_dow"] == 1).astype(float)
    s["H50 up week: low Tuesday London 01-05"] = ((w.loc[up, "l_dow"] == 1) & w.loc[up, "l_hour"].isin([1, 2, 3, 4])).astype(float)
    rng = w["high"] - w["low"]
    s["H38 share of weekly range done by Wed 11:00"] = (w["to_wed11_hi"] - w["to_wed11_lo"]) / rng
    s["H72 share of weekly range inside Tue 00:00-Thu 10:00"] = (w["tt_hi"] - w["tt_lo"]) / rng
    s["H72 up week: below both weekly opens before the high"] = w.loc[up, "below_opens_first"].astype(float)
    s["H72 down week: above both weekly opens before the low"] = w.loc[dn, "above_opens_first"].astype(float)
    return s


# ------------------------------------------------------------ runner

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []       # (stat, sym, date, real_value, null_mean)
    ronly = []      # (stat, sym, date, value, kind)
    for sym in D.FX_ALL:
        h = hourly(sym)
        pip = D.pip_size(sym)
        dr, wr = day_measures(h, pip), week_measures(h)
        real = {**day_stats(dr), **week_stats(wr)}
        null_vals = {k: [] for k in real}
        for seed in range(N_NULL):
            hn = seasonal_null(h, 1000 + seed)
            ns = {**day_stats(day_measures(hn, pip)), **week_stats(week_measures(hn))}
            for k in real:
                null_vals[k].append(ns[k].mean())
        for k, ser in real.items():
            nm = float(np.mean(null_vals[k]))
            for dt, v in ser.dropna().items():
                rows.append((k, sym, dt.year, v, nm))
        for k, (c, u) in day_stats_realonly(dr).items():
            um = u.dropna().mean()
            for dt, v in c.dropna().items():
                ronly.append((k, sym, dt.year, v, um))
        print(sym, flush=True)
    df = pd.DataFrame(rows, columns=["stat", "sym", "year", "val", "null"])
    ro = pd.DataFrame(ronly, columns=["stat", "sym", "year", "val", "null"])
    df.to_parquet(OUT / "intraday_rows.parquet")
    ro.to_parquet(OUT / "intraday_realonly_rows.parquet")
    report(df, ro)


def report(df, ro):
    L = ["# Intraday time-of-day tests (H1, 10 FX pairs, 2005-2026)", "",
         "Real = observed rate/share. Null = the same statistic on seasonal-bootstrap series "
         f"({N_NULL} per pair; keeps hour-of-week volatility, destroys dependence). "
         "Effect = real - null, 95% CI by year-clustered bootstrap. Primary = EURUSD+GBPUSD.", "",
         "| claim | n (all) | real (all) | null (all) | effect: primary | effect: all | 2005-15 | 2016-26 | verdict |",
         "|---|---|---|---|---|---|---|---|---|"]
    for k, g in df.groupby("stat", sort=True):
        g = g.assign(ex=g.val - g.null)
        c = []
        for sub in (g[g.sym.isin(PRIMARY)], g, g[g.year <= 2015], g[g.year >= 2016]):
            c.append(cluster_boot(sub.ex, sub.year))
        L.append(f"| {k} | {len(g)} | {g.val.mean()*100:.1f}% | {g.null.mean()*100:.1f}% | "
                 + " | ".join(fmt(*x, pct=True) for x in c) + f" | {verdict(c[1][1], c[1][2])} |")
    L += ["", "## Compared with real unconditional rates (null would remove volatility clustering)", "",
          "| claim | n | conditional | unconditional | effect (all) | verdict |", "|---|---|---|---|---|---|"]
    for k, g in ro.groupby("stat", sort=True):
        g = g.assign(ex=g.val - g.null)
        e = cluster_boot(g.ex, g.year)
        pct = "ADR5" not in k or "->" in k and "range/ADR5" not in k
        L.append(f"| {k} | {len(g)} | {g.val.mean():+.3f} | {g.null.mean():+.3f} | {fmt(*e, nd=3)} | {verdict(e[1], e[2])} |")
    text = "\n".join(L)
    (OUT / "intraday_components.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--report":
        report(pd.read_parquet(OUT / "intraday_rows.parquet"), pd.read_parquet(OUT / "intraday_realonly_rows.parquet"))
    else:
        main()
