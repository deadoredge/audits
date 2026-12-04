"""
XAUUSD Markov-switching regression (Hamilton) — honest walk-forward vs the usual lookahead version.

Model: daily log returns (%, Sunday stubs merged into Monday) = mu[S_t] + sigma[S_t] * e_t,
S_t a k-state Markov chain (statsmodels MarkovRegression, switching mean + switching variance).
Regimes are pinned every refit: bull = highest mean, bear = lowest mean, hivol = highest variance.

Honest version: refit at the start of every month on data up to the previous close (expanding
window, first fit uses 2003-05..2007-12), then run the Hamilton FILTER with those fixed params
through the month; the position for day t+1 uses only P(S_t | returns up to t).

Cheat versions (what a too-good backtest usually is):
  smoothed  - fit once on the full sample, use SMOOTHED probabilities (uses future returns)
  fullfit   - fit once on the full sample, FILTERED probabilities (parameter lookahead only)

Rules (position held over day t+1, decided at close t):
  long50  long if P(bull) > 0.5            long70  long if P(bull) > 0.7
  ls      +1 if P(bull) > 0.5, -1 if P(bear) > 0.5, else 0
  volfilt long unless P(hivol) > 0.5 (then flat)
Baselines: buy & hold, SMA200 (long if close > SMA200), SMA50.
Costs: 3 bp per unit of position change. Broker swap/financing not included (see report).
"""
from __future__ import annotations

import glob
import os
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent
LAKE = Path(os.environ.get("AUDITS_LAKE", ROOT.parent / "data" / "lake")) / "fx" / "XAUUSD" / "D1"
COST = 0.0003
OOS_START = "2008-01-01"


def load() -> pd.Series:
    df = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(LAKE / "*.parquet")))])
    df = df.set_index("ts").sort_index()
    df.index = df.index.tz_convert("UTC")
    df = df[df.index.dayofweek != 6]                       # Sunday stub bars: Monday return spans Fri->Mon
    return df["close"]


def fit(y: np.ndarray, k: int, start=None):
    m = MarkovRegression(y, k_regimes=k, trend="c", switching_variance=True)
    best = None
    tries = [start] if start is not None else []
    tries += [None]
    for sp in tries:
        try:
            np.random.seed(0)  # search_reps draws random starts; seed so full-sample k=3 fits are reproducible
            r = m.fit(start_params=sp, disp=False, maxiter=200, search_reps=0 if sp is not None else 10)
            if best is None or r.llf > best.llf:
                best = r
        except Exception:
            continue
    return best


def labels(res, k: int):
    p = np.asarray(res.params)
    names = list(res.model.param_names)
    mu = np.array([p[names.index(f"const[{i}]")] for i in range(k)])
    var = np.array([p[names.index(f"sigma2[{i}]")] for i in range(k)])
    return int(np.argmax(mu)), int(np.argmin(mu)), int(np.argmax(var)), mu, var


def filtered_with(params, y: np.ndarray, k: int) -> np.ndarray:
    m = MarkovRegression(y, k_regimes=k, trend="c", switching_variance=True)
    return np.asarray(m.filter(params).filtered_marginal_probabilities)


def walk_forward(r: pd.Series, k: int) -> pd.DataFrame:
    """P(bull), P(bear), P(hivol) at each OOS close using only data up to that close."""
    y_all = (r * 100).to_numpy()
    idx = r.index
    months = pd.date_range(pd.Timestamp(OOS_START, tz="UTC"), idx[-1], freq="MS")
    out, start, prev = [], None, None
    for mi, m0 in enumerate(months):
        m1 = months[mi + 1] if mi + 1 < len(months) else idx[-1] + pd.Timedelta(days=1)
        n_tr = int(np.searchsorted(idx, m0))                 # returns strictly before the month
        n_end = int(np.searchsorted(idx, m1))
        if n_end <= n_tr:
            continue
        res = fit(y_all[:n_tr], k, start)
        pr = None
        if res is not None:
            try:
                pr = filtered_with(res.params, y_all[:n_end], k)[n_tr:n_end]
                if not np.isfinite(pr).all():
                    pr = None
            except Exception:
                pr = None
        if pr is None:                      # numerical failure: keep last month's model
            if prev is None:
                continue
            res = prev
            pr = filtered_with(res.params, y_all[:n_end], k)[n_tr:n_end]
            print(f"  k={k} {m0:%Y-%m} refit failed, reusing previous params", flush=True)
        prev = res
        start = res.params
        bull, bear, hiv, mu, var = labels(res, k)
        for j, t in enumerate(idx[n_tr:n_end]):
            out.append(dict(ts=t, p_bull=pr[j, bull], p_bear=pr[j, bear], p_hivol=pr[j, hiv],
                            mu_bull=mu[bull], mu_bear=mu[bear]))
        print(f"  k={k} {m0:%Y-%m} mu={np.round(mu, 3)} var={np.round(var, 2)}", flush=True)
    return pd.DataFrame(out).set_index("ts")


def full_sample(r: pd.Series, k: int) -> pd.DataFrame:
    y = (r * 100).to_numpy()
    res = fit(y, k)
    bull, bear, hiv, _, _ = labels(res, k)
    sm = np.asarray(res.smoothed_marginal_probabilities)
    fi = np.asarray(res.filtered_marginal_probabilities)
    return pd.DataFrame({"s_bull": sm[:, bull], "s_bear": sm[:, bear], "s_hivol": sm[:, hiv],
                         "f_bull": fi[:, bull], "f_bear": fi[:, bear], "f_hivol": fi[:, hiv]}, index=r.index)


def positions(pb, pbe, phv) -> dict[str, pd.Series]:
    return {"long50": (pb > 0.5).astype(float), "long70": (pb > 0.7).astype(float),
            "ls": (pb > 0.5).astype(float) - (pbe > 0.5).astype(float),
            "volfilt": (phv <= 0.5).astype(float)}


def pnl(pos_at_close: pd.Series, r: pd.Series) -> pd.Series:
    """pos decided at close t earns simple return of day t+1, minus costs on position changes."""
    pos = pos_at_close.reindex(r.index).shift(1).fillna(0.0)
    simple = np.expm1(r)
    turn = pos.diff().abs().fillna(pos.abs())
    return pos * simple - COST * turn


def stats(x: pd.Series, pos: pd.Series | None = None) -> dict:
    x = x.dropna()
    yrs = len(x) / 252
    eq = (1 + x).cumprod()
    cagr = eq.iloc[-1] ** (1 / yrs) - 1 if yrs > 0 else math.nan
    vol = x.std() * math.sqrt(252)
    sharpe = x.mean() / x.std() * math.sqrt(252) if x.std() > 0 else math.nan
    dd = (eq / eq.cummax() - 1).min()
    d = dict(CAGR=cagr, vol=vol, Sharpe=sharpe, maxDD=dd)
    if pos is not None:
        p = pos.reindex(x.index).shift(1).fillna(0)
        d["exposure"] = float((p != 0).mean())
        d["trades_yr"] = float((p.diff().abs() > 0).sum() / yrs)
    return d


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    close = load()
    r = np.log(close).diff().dropna()
    oos = r.index >= pd.Timestamp(OOS_START, tz=r.index.tz)
    r_oos = r[oos]
    rows, cond, curves = [], [], {}
    sma = {n: (close > close.rolling(n).mean()).astype(float) for n in (50, 200)}

    def add(name, pos, ret=None):
        ret = pnl(pos, r)[oos] if ret is None else ret
        curves[name] = ret
        for per, sl in (("2008–2026", slice(None)), ("2008–2016", slice(None, "2016-12-31")),
                        ("2017–2026", slice("2017-01-01", None))):
            s = stats(ret.loc[sl], pos.loc[sl] if pos is not None else None)
            rows.append(dict(strategy=name, period=per, **s))

    add("buy & hold", pd.Series(1.0, index=r.index))
    add("SMA200 trend", sma[200].reindex(r.index))
    add("SMA50 trend", sma[50].reindex(r.index))
    for k in (2, 3):
        print(f"walk-forward k={k}", flush=True)
        cache = ROOT / f"wf_probs_k{k}.csv"
        if cache.exists():
            wf = pd.read_csv(cache, index_col=0, parse_dates=True)
        else:
            wf = walk_forward(r, k)
            wf.to_csv(cache)
        for rule, pos in positions(wf.p_bull, wf.p_bear, wf.p_hivol).items():
            add(f"MS k={k} {rule} (walk-forward, filtered)", pos)
        # signal quality: next-day return after P(bull)>0.5 vs not
        nxt = r.shift(-1).reindex(wf.index)
        for name, m in (("P(bull)>0.5", wf.p_bull > 0.5), ("P(bull)<=0.5", wf.p_bull <= 0.5),
                        ("P(bear)>0.5", wf.p_bear > 0.5), ("P(hivol)>0.5", wf.p_hivol > 0.5)):
            v = nxt[m].dropna()
            cond.append(dict(k=k, state=name, n=len(v), mean_bp=v.mean() * 1e4,
                             t=v.mean() / v.std() * math.sqrt(len(v)) if len(v) > 2 else math.nan,
                             ann_vol=v.std() * math.sqrt(252)))
        print(f"full-sample k={k}", flush=True)
        fs = full_sample(r, k)
        for rule, pos in positions(fs.s_bull, fs.s_bear, fs.s_hivol).items():
            if rule in ("long50", "ls"):
                add(f"MS k={k} {rule} CHEAT smoothed", pos)
        for rule, pos in positions(fs.f_bull, fs.f_bear, fs.f_hivol).items():
            if rule in ("long50", "ls"):
                add(f"MS k={k} {rule} fullfit filtered", pos)

    res = pd.DataFrame(rows)
    res.to_csv(ROOT / "results.csv", index=False)
    pd.DataFrame(curves).to_csv(ROOT / "daily_returns.csv")  # out-of-sample daily returns, for charts
    write_report(res, pd.DataFrame(cond), r_oos)


def write_report(res, cond, r_oos):
    f = lambda v: f"{v * 100:+.1f}%"
    L = ["# XAUUSD Markov-switching regression — walk-forward test", "",
         f"Daily XAUUSD (Dukascopy, local lake), out-of-sample {r_oos.index[0]:%Y-%m-%d} → {r_oos.index[-1]:%Y-%m-%d}. "
         "Monthly refit on an expanding window; trades use only the Hamilton-filtered regime probability at the prior close. "
         "Costs 3 bp per unit of position change; broker swap on long gold not included (it would hurt every long-biased line, buy & hold included).", ""]
    for per in ("2008–2026", "2008–2016", "2017–2026"):
        L += [f"## {per}", "", "| Strategy | CAGR | vol | Sharpe | max DD | exposure | trades/yr |", "|---|---|---|---|---|---|---|"]
        for x in res[res.period == per].itertuples():
            ex = "—" if pd.isna(getattr(x, "exposure", np.nan)) else f"{x.exposure * 100:.0f}%"
            tr = "—" if pd.isna(getattr(x, "trades_yr", np.nan)) else f"{x.trades_yr:.1f}"
            L.append(f"| {x.strategy} | {f(x.CAGR)} | {x.vol * 100:.1f}% | {x.Sharpe:.2f} | {f(x.maxDD)} | {ex} | {tr} |")
        L.append("")
    L += ["## Does the filtered regime predict the next day? (walk-forward, 2008–2026)", "",
          "| k | state at close t | days | mean next-day return | t | ann. vol next day |", "|---|---|---|---|---|---|"]
    for x in cond.itertuples():
        L.append(f"| {x.k} | {x.state} | {x.n} | {x.mean_bp:+.1f} bp | {x.t:.2f} | {x.ann_vol * 100:.1f}% |")
    L.append("")
    (ROOT / "report.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
