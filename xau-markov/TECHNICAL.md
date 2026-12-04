# xau-markov: XAUUSD Markov-switching regression test (2026-11-27)

An "XAUUSD Markov Regression model" someone said works (no details given). This tests the standard version: statsmodels `MarkovRegression` on daily log returns, with switching mean and variance and k = 2 or 3 regimes.

- **Walk-forward:** monthly refit on an expanding window, trading only on **filtered** probabilities. Out-of-sample 2008 → 2026-06.
- **Cheat comparisons:** full-sample fit with smoothed (look-ahead) probabilities, and full-sample fit with filtered probabilities.
- **Costs:** 3 bp per position change, no swap.

Run `python backtest.py` → `report.md`; the walk-forward probabilities are cached in `wf_probs_k{2,3}.csv`.

## Verdict: no edge beyond a volatility filter
- **2 regimes:** it splits gold into **calm** (~14% vol, +4 bp/day, t 2.8) and **turbulent** (~27% vol, ~0 bp/day).
  - "Long when calm" = 8.1% CAGR, Sharpe 0.67, vs buy & hold 8.8%, Sharpe 0.57.
  - That's a small risk-adjusted gain and **less money than holding**. It behaves like vol-targeting, not prediction.
  - The long/short version is worse than holding.
- **3 regimes are worse:** Sharpe 0.13–0.45 with ~30 trades a year. The "bear" regime is followed by +9 bp days, so shorting it loses.
- **Cheat versions:** k=2 smoothed reaches Sharpe 0.86 with max DD −27%. That's the kind of curve a too-good claim would show. It's still not a big edge, which suggests a working claim mostly comes from look-ahead or a different setup (intraday data, extra regressors).
- **Swap:** retail gold CFD long swap is not included and would lower every long-biased line.

Conclusion: don't trade it as a signal. At most, it's a vol filter for an existing long-gold allocation.
