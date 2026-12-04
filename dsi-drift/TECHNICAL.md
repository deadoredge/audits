# dsi-drift: check of "DSI 10 Drift Switch Study" (Telegram PDF)

Source: a PDF shared in Telegram groups, "DSI 10 Drift Switch Study", plus a compiled EA (`DSI10_HMM_EA.ex5`). Neither is included here.
Claim: GJR-GARCH + 2-state HMM, trade when P(drift) > 80%, hold 3 h, cheap-spread entry,
6% risk → +267% in 68 days (18 Sep–25 Nov 2026).

## Data
Deriv-Demo MT5 (terminal on this machine), DSI 10/20/30 1-min bars + every tick,
**30 Dec 2025 → 26 Nov 2026** (the PDF only had 18 Sep on; Jan–17 Sep is unseen by it).
`src/fetch_ticks.py` (abs 2.0-pt cap, for the replication) and `src/fetch_ticks2.py`
(relative bp caps, next-tick fill) reduce ticks to per-minute parquet in `data/`.

## Findings (2026-11-26)
1. **Signal replicated exactly.** Price, ATR(30m) 11.34 vs 11.4, spread 2.56 vs 2.6, and the
   30 Oct "chance of UP" curve match the PDF's Fig 3 minute for minute (`src/model.py`).
2. **The drift is real but small.** After a ≥80% signal, the mid moves in the signal's direction
   by +1.6 pts at 15 min and ~+2 pts at 30 min. It then stops growing: 180 min ≈ 30 min, but with
   6× the noise (`src/markout.py`). That is what the model itself implies: max move with
   perfect regime knowledge = u/(1-λ) ≈ 9.5 bp ≈ the median spread (~9 bp).
3. **PDF rules lose.** Their window: 503 trades (not 165, which no variant reproduced),
   -0.18 pts/trade, -46% at 6% risk. Unseen Jan–17 Sep: 1850 trades, -0.30 pts/trade, -95%.
   Their implied gross (~5.8 pts/trade ≈ 20 bp) is about 2× the model's own ceiling, so it was luck
   in a 3 h hold that is mostly noise, plus selection (740-combo search, picked stop/wait/hold).
4. **Cheap-tick execution doesn't rescue it.** The spread is symmetric around the mid (the mid is
   the true index) and 25% of ticks are ≤4 bp. Even entering and exiting only on those ticks
   (fill next tick), the round trip costs ~2.3–3 bp against ~1.5–2 bp gross at entry. On the
   Jan–Jun design grid, 4% of 216 configs were net positive, all with n=2 (`src/grid.py`).

**Verdict: no edge. The spread is sized to about the drift's full expected value.** Not worth a demo bot.
Possible next looks, only if wanted: DSI 20/30 (longer regimes → larger u/(1-λ) per spread?).

## The shared EA (DSI10_HMM_EA.ex5): Strategy Tester, real ticks, $1,000, 1:1000, default inputs (6% risk)
Compiled/encrypted, so it couldn't be read; it was run in the tester (`tester/*.ini`, reports in the terminal's `Tester/`).
- PDF window 18 Sep–25 Nov: **+273.9%**, 164 trades, 58.5% win, PF 1.69 → reproduces the PDF (+267%, 165).
- Unseen 1 Jan–17 Sep: **−75.3%**, 356 trades, 48% win, PF 0.79, max equity DD 84%. 6 of 9 months negative.
  It only trades ~1.4/day because the 1.981-pt cap is absolute (rarely hit when price was ~4,800).
The EA's edge exists only in the window it was tuned on. Same conclusion as the rebuild.

## Why no filter helps (`src/filters.py` + checks, 2026-11-26)
Deriv's spread tracks the model's confidence: spread ≈ 2.6 bp when P(drift) is 50-60%, 5.6 at 60-70%,
10.5 at 70-80%, 12-13 bp above 80%. When a cheap (≤6 bp) tick exists at a signal, the next-30-min
move is 2.2 bp, against 5.5 bp when there isn't one. Across every confidence × spread × hold (15/30/60) cell, net is
negative in both design and test (best −3.25 bp). Filters on regime age, vol, momentum, spread
and hour shift the gross by ≤1.5 bp and none of them hold in the test period. The house prices the drift into the spread live.

## DSI 20 and DSI 30 (`src/fit_and_check.py`, 2026-11-26)
Model refit per index on Jan-Jun by likelihood (drift fit landed on the grid floor, 0.004%/min, for both).
| | regime fit | move after 80% signal, 120 m | spread at >80% confidence | cells net > 0 (design / also test) |
|---|---|---|---|---|
| DSI 20 | 60 min | +5.3 bp | 14-15 bp | 0 of 80 / 0 |
| DSI 30 | 90 min | +4.5 bp | 10-12.5 bp | 0 of 88 / 0 |
Same mechanism as DSI 10: the spread widens with the model's confidence (DSI 20: 5 → 15 bp; DSI 30: 3.4 → 12.5 bp).
All three Drift Switch indices: no edge.
