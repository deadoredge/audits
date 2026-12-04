# Findings — batch 1: daily-timeframe components (2026-09-27)

Data: 10 FX pairs, NY-17:00 daily bars 2005–2026, races resolved on H1. Full tables: `daily_components.md`; artefact control: `synthetic_control.md`.

Method:
- **Hit-rate claims.** Measured as the excess over the exact driftless random-walk probability of reaching one barrier before the other.
- **Trade claims.** R per trade after 2 pips of cost, with a 2R target and a stop beyond the structure.
- **CIs.** Bootstrapped by calendar year.
- **Controls.**
  - T0 = arbitrary barriers on real data. Result: +0.9% [−0.5, +2.3], so the race method has no built-in bias.
  - Synthetic = real H1 bars shuffled as whole units. It isolates artefacts of the measurement itself.

| Test | ICT claim | Result (all 10 pairs) | Verdict |
|---|---|---|---|
| T1 (H5) | FVGs get filled / rebalanced | +0.4% (small gaps), −1.2% (≥ 0.5 ATR). Same as synthetic | **No effect** |
| T2 (H14/H15/H25) | Order-flow bias → which 20/60-TD liquidity gets taken | D/W bias: 0. **Monthly bias → 60-TD side: +2.3% [+0.7, +3.9]**. But 60-day momentum alone gives +2.1% [+0.7, +3.5]. When M-bias and momentum disagree, M-bias adds nothing (+0.4% [−1.9, +2.6]). Weaker in 2016–26 | **Momentum in disguise.** Not an ICT-specific edge |
| T3 (H1) | OTE 62–79% retracement beats a 38–50% one | All depths negative. The *same* pattern appears on shuffled data (−12.2% … −2.7%), so the depth gradient is a measurement artefact. Real − synthetic ≈ +1.4 pp at every depth, flat | **No effect.** No depth is special |
| T4 (H9/H19) | Validated OBs hold; ≥ 2× displacement is better | OB all −0.022R; disp ≥ 2 −0.020R vs disp < 2 −0.026R; "any candle" baseline −0.003R. Weekly-bias agreement is slightly *worse* (−0.038R) | **No effect** |
| T5 (H20) | Breakers (swept) beat mitigation blocks | Breaker −0.028R vs mitigation −0.019R (primary: breaker −0.10R) | **No effect**, if anything reversed |
| T6 (H12/H16) | SMT at a swing → reversal | vs DXY: 0. EURUSD (ref GBPUSD): 0. **GBPUSD swings with EURUSD not confirming: +3.5% [+0.6, +6.9]**, but null in 2005–15 (+1.0%) and driven by 2016–26 | **Weak candidate.** One of ~45 comparisons, so treat as noise until the 4H/H1 retest |
| T7 (H68) | 18-month consolidation → fade the last 3 months; trend → continue | All groups ≈ 0; halves flip sign | **No effect** |
| T8 (H2) | Equal highs/lows get run more than single swings | −0.6% vs −0.6% | **No effect** |

## What this means

1. **ICT's daily-chart PD arrays show no predictive value** in any test: order blocks, breakers, mitigation blocks, FVGs, OTE depth and equal highs/lows. The trades come out at about minus the cost, the same as picking any candle.
2. The one robust daily effect, the monthly order-flow bias, is **time-series momentum** (a known factor, and weaker in the last decade). Model A's "HTF bias" can be replaced by a plain momentum sign with no loss.
3. This matches every earlier video-derived project here (break-retest, bos-retest-xau, MMM, daily-profile-nq): the structural patterns carry no edge once measured against a proper baseline.
4. Not tested yet, and the more distinctive part of the course:
   - the **time-of-day** claims (kill zones, London low-of-day, Tuesday weekly extreme, CBDR/Asian SD projections, NY reversal at a 4H array)
   - **intraday SMT**, which M12-E03 says is "where the heart of its effectiveness exists"
   These are batch 2 (H1/M5 data).

## Consequences for the model draft
- **Model A as specified is not worth backtesting.** Its building blocks are the PD arrays (T1/T4/T5) and the M/W order flow (T2 = momentum). A momentum-only baseline would do the same job.
- Batch 2 decides whether Models B/N have anything to stand on.

---

# Findings — batch 2: intraday time-of-day, bias trades, 4H SMT (2026-09-27)

Full tables: `intraday_components.md` (H1, 10 pairs, 2005–26), `intraday_trades_A.md` (M1 trades, EURUSD/GBPUSD/USDJPY 2010–26; supersedes part A of `intraday_trades.md`, which had a fill-price bug), `intraday_trades.md` part B (4H SMT).

**Null for the time-of-day claims = seasonal bootstrap**: every H1 bar is redrawn from a random week at the same hour-of-week. That keeps the intraday/intraweek volatility profile and destroys dependence. It matters because FX extremes cluster in London/NY simply because that's when volatility is. ICT's raw percentages are mostly this.

## (a) Time-of-day claims (effect = real − null, all 10 pairs)

| Claim | Real | Null | Effect | Verdict |
|---|---|---|---|---|
| H44 daily high in 01–05 or 07–10 NY | 31.1% | 29.2% | +2.0 pp [+1.2, +2.8] | Real but small |
| H44 daily low in 01–05 or 07–10 NY | 29.3% | 28.4% | +0.9 pp [+0.1, +1.8] | Marginal |
| H3 down day: high in London 01–05 | 23.1% | 21.3% | +1.8 pp [+0.9, +2.7] | Real but small |
| H3 up day: low in London 01–05 | 20.5% | 19.8% | +0.7 pp [−0.4, +1.7] | No effect |
| H37 weekly extreme Mon–Wed ("~76%") | 87% | 85–86% | +1.3 pp | The high rate is almost entirely mechanical; ICT's 76% is *below* the null |
| H50 Tuesday makes the weekly extreme ("70–77%") | 21% | 20–21% | ≈ 0 | **No effect**. Tuesday is an ordinary day |
| H38 / H72 share of weekly range by Wed 11:00 / Tue–Thu | 74% | 73–74% | ≤ +0.7 pp | No meaningful effect |
| H72 price trades beyond both weekly opens before the extreme | 97–99% | 97–99% | ≈ 0 | Tautological |
| H15 up day's low below the 00:00 open | 100% | 100% | 0 | Tautological (dropped) |
| H4 Judas swing (00–02 counter to 02–15) | 50.1% | 50.1% | 0 | **No effect** |
| H54 NY continues London | 49.8% | 50.0% | 0 | **No effect** |
| H43 CBDR < 40 pips → extreme in the 1–2 SD band | 14–15% | 16–17% | −1.8 pp | **Negative**. The band is hit *less* than chance |
| H56 big morning → ≥ 20% retrace 10–12 | 68% | 67% | +1.7 pp [−0.4, +3.5] | No effect |
| H57 London share of an up day's range | 65% | 65% | 0 | No effect |
| H46 after a > 2×ADR5 day the next is smaller | — | — | Opposite: the next day is *larger* (volatility clustering) | **Wrong** |
| H49 small day → expansion day | 42.9% | 43.4% (unconditional) | 0 | No effect |

## (b) The tradeable core of Models B/D0 (M1, costs included)
- Setup:
  - daily bias (daily order flow, weekly order flow, or 20-day momentum)
  - buy at or below the 00:00 NY open (k = 0 / 0.15 / 0.3 × ADR5 beyond it), sell the mirror
  - entry window 00–10 or London 01–05
  - stop 0.3×ADR5, 2R target, flat by 15:00
- **All 42 variants ≈ −0.04 to −0.12R per trade.**
  - The bias versions are **no better than the same trade with the bias flipped, or a random side**.
  - Cost alone is ≈ 0.05R, so the gross edge is ≈ 0.
- Deeper entries against the open (k = 0.3, ICT's "buy below the Asian low / deep discount") are *worse* with the bias than flipped. Price that has fallen 0.3 ADR5 below the open tends to keep going.

## (c) 4H SMT (M12-E03: "the heart of its effectiveness")
- **No overall effect** for EURUSD or GBPUSD against DXY, or EURUSD against GBPUSD.
- Slot splits scatter both ways: 4 positive, 2 negative out of 56, about what noise gives.
- One recurring direction: **GBPUSD swings that EURUSD doesn't confirm**. +0.062 ATR at 12×4H [+0.002, +0.132], which matches the daily +3.5%. It's small, borderline, and found in overlapping data, so it's the only candidate left.

## Overall verdict after batches 1–2
- ICT's structural PD arrays: no edge. Order flow = momentum.
- Time-of-day: the kill zones hold daily extremes ~1–2 pp more often than volatility seasonality implies. That's statistically real, but far too small to trade and far from ICT's stated rates. The specific rules (Tuesday, Judas, CBDR SD bands, NY continuation) show nothing.
- The London/NY entry around the 00:00 open, with any bias proxy, loses exactly the transaction cost.
- **Models A, B, D0 and S have no component that survived.** Model N (NQ/ES index SMT) is untested, but it rests on the same SMT idea that failed in FX.

---

# Findings — batch 3: Model N, index futures (NQ/ES/YM M1, 2010–2026) (2026-09-29)

Full tables: `index_model_n.md`. Sessions are CME 18:00→17:00 NY. All roll jumps in the continuous series sit at the 18:00 open, so they never fall inside a measurement window.

| Test | ICT claim | Result | Verdict |
|---|---|---|---|
| N1 (H59) | The RTH high or low forms in 09:30–10:30, the other in 15:00–16:00 | Against a seasonal bootstrap of 5m bars:<br>• **low in the first hour 42.6% vs 35.0% null (+7.6 pp [+5.8, +9.5])**, stable in both halves<br>• high in the first hour: 0<br>• low in the last hour −7 pp<br>• "one extreme in each window" 29.9% vs 29.8% | ICT's symmetric claim fails. What exists is an **equity-specific asymmetry**: lows cluster early, and the day trends up from the open more than chance. That's intraday up-trend persistence, not a two-sided opening-range rule |
| N2 (H58) | AM SMT (05:00–09:30 sweep of the overnight extreme by 1–2 of NQ/ES/YM) predicts 09:30–12:00 | Bull SMT +0.029 ADR5 vs all-swept-low (no SMT) +0.029. Bear SMT −0.027 (wrong way) vs all-swept-high +0.007 | **No effect** |
| N3 (H60) | PM SMT (12:00–13:30 vs the AM range) predicts 13:30–16:00 | Bull SMT −0.037 (wrong way); bear SMT −0.004 | **No effect** |
| N4 | Model N trade on NQ: SMT day, 09:30 entry, stop beyond the sweep, 2R, flat 12:00 | SMT days −0.077R; + daily order-flow agreement −0.031R; flipped −0.025R; no-SMT days −0.069R. All CIs include 0 or are negative | **No edge.** SMT is no better than flipping it |

## Final verdict (batches 1–3)
Every codable ICT component was tested against a proper baseline with costs:
- 10 FX pairs over 21 years
- 1-minute FX (EURUSD/GBPUSD/USDJPY) and NQ/ES/YM over 16 years

No component showed a tradeable edge: PD arrays (OB, breaker, mitigation, FVG, OTE, equal highs), order-flow bias, time-of-day rules, the 00:00-open entry, SMT on daily/4H/index. The only real, non-ICT structures found:
1. Time-series momentum (the monthly "order flow").
2. A small kill-zone concentration of FX extremes (+1–2 pp over volatility seasonality).
3. The NQ/ES early-low / trend-up-from-the-open asymmetry (+7.6 pp).

None of these three has been tested as a trade. Each would be a new, non-ICT project.

---

# Follow-up: NQ early-low effect as a trade (2026-09-29)

Full tables: `nq_early_low.md`. Rules fixed before running, on 5m RTH bars with conservative ties. Costs: NQ 0.75, ES 0.5, YM 2, RTY 0.3 pt. RTY 2017–26 is a holdout market (not in the discovery run).

- **Rules:**
  - L1 = buy 10:30, stop at the first-hour low, exit 16:00
  - L2 = L1 + 2R target
  - L3 = L1 if 10:30 is above the first-hour midpoint
  - S1 = mirror short (control)
  - B0 = buy 10:30, hold to 16:00, no stop
- **NQ L1: +0.004R** (seasonal null −0.015R, difference +0.019 [−0.020, +0.059]). ES/YM L1 are negative, with only +0.01R over the null. The yearly sign flips.
- **RTY holdout L1: −0.069R**, significantly below its null (−0.056R [−0.088, −0.029]). The short control does better than the long.
- Why the +7.6 pp timing statistic doesn't monetise: it's only known in hindsight. At 10:30 the first-hour low still breaks on most days, the payoff shape matches the null, and the residual ≈ 0.02R is eaten by costs.
- **Verdict: no edge. ICT project closed.**
