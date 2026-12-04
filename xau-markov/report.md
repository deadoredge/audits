# XAUUSD Markov-switching regression — walk-forward test

Daily XAUUSD (Dukascopy, local lake), out-of-sample 2008-01-01 → 2026-06-19. Monthly refit on an expanding window; trades use only the Hamilton-filtered regime probability at the prior close. Costs 3 bp per unit of position change; broker swap on long gold not included (it would hurt every long-biased line, buy & hold included).

## 2008–2026

| Strategy | CAGR | vol | Sharpe | max DD | exposure | trades/yr |
|---|---|---|---|---|---|---|
| buy & hold | +8.8% | 17.5% | 0.57 | -44.9% | 100% | 0.1 |
| SMA200 trend | +6.9% | 14.2% | 0.54 | -32.7% | 67% | 7.4 |
| SMA50 trend | +6.0% | 13.3% | 0.51 | -38.6% | 56% | 17.4 |
| MS k=2 long50 (walk-forward, filtered) | +8.1% | 12.8% | 0.67 | -40.5% | 81% | 9.9 |
| MS k=2 long70 (walk-forward, filtered) | +6.7% | 12.2% | 0.60 | -44.5% | 77% | 9.1 |
| MS k=2 ls (walk-forward, filtered) | +5.9% | 17.5% | 0.41 | -41.1% | 100% | 9.9 |
| MS k=2 volfilt (walk-forward, filtered) | +8.1% | 12.8% | 0.67 | -40.5% | 81% | 9.9 |
| MS k=2 long50 CHEAT smoothed | +9.6% | 11.4% | 0.86 | -27.0% | 80% | 3.3 |
| MS k=2 ls CHEAT smoothed | +8.4% | 17.5% | 0.55 | -35.6% | 100% | 3.3 |
| MS k=2 long50 fullfit filtered | +7.6% | 13.1% | 0.63 | -43.9% | 82% | 12.6 |
| MS k=2 ls fullfit filtered | +5.0% | 17.5% | 0.37 | -48.0% | 100% | 12.6 |
| MS k=3 long50 (walk-forward, filtered) | +3.6% | 11.3% | 0.37 | -45.6% | 53% | 29.3 |
| MS k=3 long70 (walk-forward, filtered) | +4.0% | 9.7% | 0.45 | -31.9% | 37% | 33.3 |
| MS k=3 ls (walk-forward, filtered) | +0.8% | 13.3% | 0.13 | -57.4% | 60% | 29.9 |
| MS k=3 volfilt (walk-forward, filtered) | +7.4% | 14.1% | 0.58 | -41.3% | 88% | 4.9 |
| MS k=3 long50 CHEAT smoothed | +3.2% | 9.8% | 0.38 | -44.0% | 51% | 107.1 |
| MS k=3 ls CHEAT smoothed | +2.3% | 16.0% | 0.22 | -50.3% | 68% | 108.5 |
| MS k=3 long50 fullfit filtered | +4.7% | 10.0% | 0.51 | -31.2% | 50% | 102.7 |
| MS k=3 ls fullfit filtered | +2.9% | 15.2% | 0.26 | -37.9% | 67% | 110.3 |

## 2008–2016

| Strategy | CAGR | vol | Sharpe | max DD | exposure | trades/yr |
|---|---|---|---|---|---|---|
| buy & hold | +3.5% | 19.0% | 0.28 | -44.9% | 100% | 0.1 |
| SMA200 trend | +3.9% | 13.9% | 0.34 | -32.7% | 59% | 7.1 |
| SMA50 trend | +1.6% | 13.3% | 0.18 | -38.6% | 51% | 18.7 |
| MS k=2 long50 (walk-forward, filtered) | +3.5% | 13.3% | 0.32 | -40.5% | 75% | 10.4 |
| MS k=2 long70 (walk-forward, filtered) | +2.6% | 12.6% | 0.27 | -44.5% | 71% | 8.9 |
| MS k=2 ls (walk-forward, filtered) | +1.5% | 19.0% | 0.17 | -41.1% | 100% | 10.4 |
| MS k=2 volfilt (walk-forward, filtered) | +3.5% | 13.3% | 0.32 | -40.5% | 75% | 10.4 |
| MS k=2 long50 CHEAT smoothed | +6.8% | 11.6% | 0.62 | -27.0% | 73% | 3.6 |
| MS k=2 ls CHEAT smoothed | +7.7% | 19.0% | 0.48 | -30.3% | 100% | 3.7 |
| MS k=2 long50 fullfit filtered | +2.0% | 13.8% | 0.21 | -43.9% | 76% | 16.7 |
| MS k=2 ls fullfit filtered | -1.3% | 19.0% | 0.03 | -48.0% | 100% | 16.7 |
| MS k=3 long50 (walk-forward, filtered) | +2.9% | 11.4% | 0.30 | -45.6% | 56% | 32.7 |
| MS k=3 long70 (walk-forward, filtered) | +4.6% | 10.0% | 0.50 | -28.5% | 41% | 38.1 |
| MS k=3 ls (walk-forward, filtered) | +1.0% | 12.5% | 0.14 | -53.7% | 63% | 33.8 |
| MS k=3 volfilt (walk-forward, filtered) | +3.5% | 14.5% | 0.31 | -41.3% | 82% | 4.6 |
| MS k=3 long50 CHEAT smoothed | +2.1% | 9.8% | 0.26 | -35.0% | 45% | 102.0 |
| MS k=3 ls CHEAT smoothed | +2.5% | 17.5% | 0.23 | -33.5% | 69% | 103.3 |
| MS k=3 long50 fullfit filtered | +3.2% | 9.8% | 0.37 | -28.4% | 44% | 97.3 |
| MS k=3 ls fullfit filtered | +0.8% | 16.5% | 0.13 | -32.0% | 67% | 108.7 |

## 2017–2026

| Strategy | CAGR | vol | Sharpe | max DD | exposure | trades/yr |
|---|---|---|---|---|---|---|
| buy & hold | +14.1% | 15.9% | 0.91 | -26.6% | 100% | 0.1 |
| SMA200 trend | +9.8% | 14.5% | 0.72 | -29.6% | 74% | 7.6 |
| SMA50 trend | +10.4% | 13.3% | 0.82 | -18.4% | 60% | 16.2 |
| MS k=2 long50 (walk-forward, filtered) | +12.7% | 12.2% | 1.04 | -19.1% | 86% | 9.4 |
| MS k=2 long70 (walk-forward, filtered) | +10.8% | 11.8% | 0.93 | -19.3% | 83% | 9.4 |
| MS k=2 ls (walk-forward, filtered) | +10.2% | 16.0% | 0.69 | -26.7% | 100% | 9.4 |
| MS k=2 volfilt (walk-forward, filtered) | +12.7% | 12.2% | 1.04 | -19.1% | 86% | 9.4 |
| MS k=2 long50 CHEAT smoothed | +12.3% | 11.3% | 1.08 | -22.8% | 87% | 3.1 |
| MS k=2 ls CHEAT smoothed | +9.1% | 16.0% | 0.63 | -35.6% | 100% | 3.1 |
| MS k=2 long50 fullfit filtered | +13.3% | 12.4% | 1.07 | -19.1% | 87% | 8.8 |
| MS k=2 ls fullfit filtered | +11.4% | 15.9% | 0.76 | -23.8% | 100% | 8.8 |
| MS k=3 long50 (walk-forward, filtered) | +4.3% | 11.2% | 0.43 | -24.4% | 50% | 26.1 |
| MS k=3 long70 (walk-forward, filtered) | +3.4% | 9.5% | 0.40 | -17.7% | 33% | 28.7 |
| MS k=3 ls (walk-forward, filtered) | +0.6% | 14.0% | 0.11 | -39.1% | 57% | 26.2 |
| MS k=3 volfilt (walk-forward, filtered) | +11.3% | 13.6% | 0.85 | -24.4% | 94% | 5.3 |
| MS k=3 long50 CHEAT smoothed | +4.4% | 9.7% | 0.49 | -27.7% | 57% | 112.0 |
| MS k=3 ls CHEAT smoothed | +2.1% | 14.4% | 0.21 | -40.8% | 68% | 113.3 |
| MS k=3 long50 fullfit filtered | +6.2% | 10.1% | 0.65 | -28.2% | 57% | 107.9 |
| MS k=3 ls fullfit filtered | +4.8% | 13.8% | 0.41 | -33.9% | 67% | 111.9 |

## Does the filtered regime predict the next day? (walk-forward, 2008–2026)

| k | state at close t | days | mean next-day return | t | ann. vol next day |
|---|---|---|---|---|---|
| 2 | P(bull)>0.5 | 3868 | +4.0 bp | 2.76 | 14.2% |
| 2 | P(bull)<=0.5 | 929 | +0.7 bp | 0.13 | 27.4% |
| 2 | P(bear)>0.5 | 929 | +0.7 bp | 0.13 | 27.4% |
| 2 | P(hivol)>0.5 | 929 | +0.7 bp | 0.13 | 27.4% |
| 3 | P(bull)>0.5 | 2535 | +3.3 bp | 1.70 | 15.5% |
| 3 | P(bull)<=0.5 | 2262 | +3.4 bp | 1.31 | 19.6% |
| 3 | P(bear)>0.5 | 350 | +9.4 bp | 1.07 | 26.0% |
| 3 | P(hivol)>0.5 | 567 | +3.9 bp | 0.49 | 30.5% |
