# I coded the ICT 2016-17 mentorship and tested every rule I could. Here's what held up.

*A [Dead or Edge](../README.md) audit.*

**Verdict: Dead.** No ICT component showed a tradeable edge after costs.

## The claim

The ICT mentorship (12 months, 115 episodes) teaches a full model: order blocks, fair value gaps, breakers, OTE retracements, daily and weekly "order flow" bias, kill zones, the Judas swing, SMT divergence, and specific stats like "Tuesday makes the weekly high or low 70 to 77% of the time."

A lot of the SMC content on YouTube and X builds on these ideas.

## What I did

I went through all 115 episodes and wrote down 72 testable claims ([notes/hypotheses.md](notes/hypotheses.md)). Then I coded each one with no lookahead: every pattern is only counted from the first bar where you could have seen it live. [tests/test_no_lookahead.py](tests/test_no_lookahead.py) checks that.

Data:
- 10 FX pairs, daily and hourly, 2005 to 2026
- 1-minute EURUSD, GBPUSD and USDJPY, 2010 to 2026
- 1-minute NQ, ES and YM futures, 2010 to 2026

Two things most backtests skip:
1. A proper baseline. "Price reached the target 60% of the time" means nothing until you know how often a random walk does the same. I compared every hit rate to that, and every time-of-day claim to shuffled data with the same hourly volatility.
2. Costs from the start. 2 pips on FX, 0.75 points on NQ.

## What I found

![ICT claims vs a matched random baseline](charts/claims_vs_chance.png)

The chart patterns (order blocks, breakers, FVGs, OTE, equal highs and lows):
- Order block trades lost about the cost, no better than entering on any random candle.
- "Breakers beat mitigation blocks" came out slightly reversed.
- The OTE result looked like ICT was right at first: deeper retracements did better. But the exact same pattern showed up on shuffled data. It comes from how you measure it, not from the market.

The bias:
- Daily and weekly order flow predicted nothing.
- Monthly order flow did work a little, but plain 60-day momentum gave the same result. It's a known factor with a different name.

Time of day:
- Kill zones hold the daily high or low about 1 to 2 percentage points more often than volatility alone explains. Real, but far too small to trade, and nowhere near the rates in the course.
- Tuesday is an ordinary day.
- The Judas swing came out at 50.1%, a coin flip.
- The CBDR standard deviation bands get hit less often than chance.
- "After a big day, the next day is smaller" is backwards. Big days are followed by bigger days.

The trades:

![Using the ICT bias is no better than flipping a coin](charts/bias_vs_random.png)

- 42 versions of the London/NY entry around the midnight open, with a daily bias. All lost money, between 0.04R and 0.12R per trade.
- Using the bias did no better than flipping it or picking a side at random. Cost alone is about 0.05R, so the gross edge is roughly zero.
- SMT, which the course calls the heart of the method: no overall effect on FX against DXY, or on NQ/ES/YM. The Model N trade on NQ did the same on SMT days as on flipped and no-SMT days. The only leftover was GBPUSD swings that EURUSD didn't confirm: small, borderline, and only in the last decade.

## What survived

Nothing ICT-specific. Three real but non-ICT effects showed up along the way:
1. Time-series momentum (that's the monthly "order flow")
2. A small kill-zone concentration of FX highs and lows
3. NQ and ES tend to put the session low in the first hour (7.6 percentage points more often than shuffled data)

I tested the third as a trade before calling it. It only works in hindsight. At 10:30 the first-hour low still breaks on most days, and the leftover edge is smaller than costs.

## Why it doesn't work

My test for any strategy is simple: who is on the other side, and why do they keep paying you? An order block or an FVG has no answer to that. A pattern on a chart isn't a reason for anyone to lose money to you.

## Check it yourself

Every results table is in [research/results/](research/results/), with the summary in [FINDINGS.md](research/results/FINDINGS.md). How I coded the judgment calls is in [notes/discretion-log.md](notes/discretion-log.md). If you think I coded a rule wrong, open an issue with the episode and timestamp and I'll rerun it.

To rerun (needs your own copy of the price data, see [../data/README.md](../data/README.md)):

```
python -m pytest -q tests
python research/daily_components.py
python research/intraday_components.py
python research/intraday_trades.py      # all tables (part A of this file is superseded by the next line)
python research/intraday_trades.py A    # corrected part A, intraday_trades_A.md
python research/index_model_n.py
python research/nq_early_low.py
python research/synthetic_control.py
```

Technical notes: [TECHNICAL.md](TECHNICAL.md). The episode transcripts are not included.

Research only. Not financial advice.
