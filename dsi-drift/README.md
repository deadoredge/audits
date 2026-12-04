# "+267% in 68 days" on Deriv's Drift Switch index. I rebuilt it and ran the EA. Here's what happened.

*A [Dead or Edge](../README.md) audit.*

**Verdict: Dead.** The drift is real, but the spread costs about as much as the drift can ever pay.

## The claim

A PDF going around Telegram, "DSI 10 Drift Switch Study", with a compiled EA to go with it. The method:
- Fit a GJR-GARCH volatility model and a 2-state hidden Markov model to Deriv's Drift Switch Index 10.
- When the model says there's more than an 80% chance the index is in a drift regime, trade in that direction.
- Hold 3 hours, enter on a cheap spread, risk 6% per trade.

The headline: +267% in 68 days (18 Sep to 25 Nov 2026), 165 trades.

## What I did

I pulled every tick and 1-minute bar for DSI 10, 20 and 30 from a Deriv demo MT5 terminal, 30 Dec 2025 to 26 Nov 2026. That covers the PDF's window plus eight and a half months it never saw.

Then I did two things:
1. Rebuilt the model from the PDF and checked it matched their figures.
2. Ran their compiled EA in the MT5 Strategy Tester on real ticks with the default settings. I couldn't read the EA's code, but I could run it.

## What I found

The signal replicates exactly. ATR, spread and the "chance of up" curve on 30 Oct all match the PDF's figures minute for minute. So this isn't a story about a bad copy.

The drift is real, but small.

![The drift is real. It's just smaller than the spread.](charts/markout_vs_spread.png)

After an 80%+ signal, price moves about 1.6 points your way in 15 minutes and about 1.9 in 30. Then it stops. The 3-hour hold ends up about where the 30-minute mark was, with six times the noise.

The model itself tells you why. With perfect knowledge of the regime, the most you can expect to make is about 9.5 basis points. The median spread on DSI 10 is about 9 basis points.

The EA:

![The shared EA, run on real ticks](charts/ea_in_vs_out.png)

- On the PDF's window: +273.9%, 164 trades, 58.5% wins. It reproduces the claim.
- On the eight and a half months before it: -75.3%, 356 trades, 48% wins, 84% max drawdown. Six of nine months were negative.

The edge only exists in the window it was tuned on. The PDF's rules came out of a 740-combination search over stop, wait and hold settings, and that's what a search finds.

Cheap-tick entries don't save it. I tried entering and exiting only on the cheapest ticks. The round trip still costs about 2.3 to 3 bp against 1.5 to 2 bp of gross move.

Filters don't save it either. This is the interesting part. On the demo data, the spread widens as the model gets more confident:

![DSI 10: the spread widens as the signal gets stronger](charts/spread_vs_confidence.png)

When a cheap tick does show up at a signal, the move that follows is smaller (2.2 bp vs 5.5 bp over 30 minutes). Every combination of confidence, spread and hold time I tested was net negative, in both the design and test periods. The price already has the drift in it.

DSI 20 and DSI 30 show the same pattern: 0 of 168 combinations were net positive.

## What survived

Nothing. All three Drift Switch indices: no edge.

## Why it doesn't work

Who is on the other side? On a synthetic index, it's the broker, and the broker sets the spread. If the spread grows with the signal, the signal is already priced in. A backtest that assumes a fixed spread will show you money that was never there.

## Check it yourself

- Model rebuild: [src/model.py](src/model.py), [src/replicate.py](src/replicate.py)
- Move after the signal: [src/markout.py](src/markout.py)
- Rule backtests and the grid: [src/backtest.py](src/backtest.py), [src/bt2.py](src/bt2.py), [src/grid.py](src/grid.py)
- Filters: [src/filters.py](src/filters.py)
- DSI 20 and 30: [src/fit_and_check.py](src/fit_and_check.py)
- EA tester settings: [tester/](tester/)

The tick data isn't included. [src/fetch_ticks.py](src/fetch_ticks.py) and [src/fetch_ticks2.py](src/fetch_ticks2.py) pull it from your own MT5 terminal (needs the `MetaTrader5` package and a Deriv demo login). The PDF and the EA aren't included either.

Technical notes: [TECHNICAL.md](TECHNICAL.md)

Research only. Not financial advice. All results come from a demo account.
