# Dead or Edge

Every trading strategy gets one of two verdicts: dead, or a real edge.

I take trading strategies people sell or share (courses, Telegram PDFs, "this model works" claims), code them exactly as described, and test them with real costs, out-of-sample data and a proper random baseline. Then I publish the verdict and the code.

| Audit | The claim | Verdict |
|---|---|---|
| [ICT 2016-17 mentorship](ict-mentorship/) | Order blocks, FVGs, order flow bias, kill zones, SMT | **Dead.** 72 claims tested, no tradeable edge |
| [DSI 10 Drift Switch](dsi-drift/) | "+267% in 68 days" with GARCH and a hidden Markov model | **Dead.** The spread is about the size of the drift |
| [Gold Markov regimes](xau-markov/) | A regime model on XAUUSD "works" | **Dead as a signal.** Less money than holding gold |

## How every audit is run

1. **Who pays you, and why?** If nobody has a reason to keep losing money to the strategy, I say so before testing.
2. **Break-even cost.** The average move per trade against the real spread, fees and slippage.
3. **The source's own rules, no tuning.** Settings come from the source and are fixed before the test.
4. **Out of sample.** Walk-forward, or data the source never saw.
5. **A proper baseline.** Hit rates against a random walk, time-of-day claims against shuffled data, trades against the same trade with the side flipped or picked at random.
6. **Look for the usual tricks.** Lookahead, a tuned window, an edge that only lives in one period.

## Running the code

```
python -m venv .venv
.venv/Scripts/activate        # Windows; use .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
```

Price data isn't included because the vendors don't allow redistribution. See [data/README.md](data/README.md) for the layout the scripts expect, then set `AUDITS_LAKE` to your copy. Every committed results table and chart was produced by the scripts in this repo. `python make_charts.py` rebuilds the charts.

## Found a mistake?

Open an issue. If I coded a rule differently from the source, point me to where it says so and I'll rerun it and update the verdict, whichever way it goes.

## Licence

Code: MIT. Write-ups and charts: CC BY 4.0. See [LICENSE](LICENSE).

Research and education only. Nothing here is financial advice or a recommendation to trade.
