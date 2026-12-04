# Can a Markov regime model trade gold? I tested it on 18 years out of sample.

*A [Dead or Edge](../README.md) audit.*

**Verdict: Dead as a signal.** At best it's a volatility filter, and it made less money than just holding gold.

## The claim

Someone told me an "XAUUSD Markov Regression model works" and gave no other details. Regime models get pitched a lot in trading groups because they sound advanced and the charts look great.

So I tested the standard version: a Markov-switching regression on daily gold returns, where the mean and volatility both change by regime, with 2 or 3 regimes.

## What I did

- Daily XAUUSD, out of sample from January 2008 to June 2026.
- Walk-forward: refit the model every month using only past data, and trade on the probability the model gives at that day's close.
- Costs: 3 bp each time the position changes. Broker swap on long gold isn't included, so every long-biased result here is a bit too kind, buy and hold included.

I also ran two "cheat" versions on purpose, to show what a too-good-to-be-true chart looks like:
1. Fit on all 18 years at once, then trade on it.
2. Same, but using smoothed probabilities. These use future data to decide what regime you were in yesterday.

## What I found

With 2 regimes, the model splits gold into:
- Calm: about 14% volatility, +4 bp a day
- Turbulent: about 27% volatility, about 0 a day

![Gold regime model vs just holding gold](charts/equity.png)

| Strategy, 2008 to 2026 | Yearly return | Sharpe | Max drawdown |
|---|---|---|---|
| Buy and hold gold | 8.8% | 0.57 | -44.9% |
| Long only when calm (honest) | 8.1% | 0.67 | -40.5% |
| Long or short by regime (honest) | 5.9% | 0.41 | -41.1% |
| Long when calm, smoothed (cheat) | 9.6% | 0.86 | -27.0% |

Going long only in calm regimes gives a slightly better Sharpe with less money than holding. That's just volatility targeting under another name: you step aside when gold gets wild.

Going short in the bad regime is worse than holding.

3 regimes is worse again. The long and long/short versions score a Sharpe of 0.13 to 0.45 and trade about 30 times a year. The "bear" regime is actually followed by up days on average (+9 bp, not significant), so shorting it loses.

![Drawdowns](charts/drawdown.png)

The cheat version is the one to remember. Same model, same data, but it peeks at the future. The drawdown drops from -40% to -27% and the Sharpe goes from 0.67 to 0.86. If someone shows you a regime model with a clean equity curve, ask how the regimes were labelled. If they used smoothed probabilities or fit on the whole history, the chart is lying.

## What survived

Not a trading signal. If you already hold gold and want a smoother ride, it can work as a volatility filter. A simple volatility target would do the same job with less machinery.

## Why it doesn't work

A regime model describes the past well. That isn't the same as predicting tomorrow. You can see it in the trade count: the honest model changes position about 10 times a year, the cheat only about 3. In real time it keeps getting faked out by moves the cheat already knows will reverse.

## Check it yourself

[backtest.py](backtest.py) produces [report.md](report.md) (every variant, both halves of the period, and the next-day test) and [results.csv](results.csv). The walk-forward probabilities are cached in `wf_probs_k2.csv` and `wf_probs_k3.csv`, so you can check the trades without refitting.

```
python backtest.py
```

One caveat if you rerun: the 3-regime full-sample fits (the k=3 "fullfit" and "CHEAT" rows in the report) land on slightly different optimums from run to run. That model is barely identified on daily gold. Nothing in this write-up relies on those rows. Everything quoted here reproduces exactly.

Technical notes: [TECHNICAL.md](TECHNICAL.md). Price data isn't included, see [../data/README.md](../data/README.md).

Research only. Not financial advice.
