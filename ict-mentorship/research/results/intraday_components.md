# Intraday time-of-day tests (H1, 10 FX pairs, 2005-2026)

Real = observed rate/share. Null = the same statistic on seasonal-bootstrap series (8 per pair; keeps hour-of-week volatility, destroys dependence). Effect = real - null, 95% CI by year-clustered bootstrap. Primary = EURUSD+GBPUSD.

| claim | n (all) | real (all) | null (all) | effect: primary | effect: all | 2005-15 | 2016-26 | verdict |
|---|---|---|---|---|---|---|---|---|
| H15 down day: high above 00:00 open | 26971 | 100.0% | 100.0% | -0.0% [-0.1, +0.0] | -0.0% [-0.0, +0.0] | -0.0% [-0.0, +0.0] | +0.0% [+0.0, +0.0] | no effect |
| H15 up day: low below 00:00 open | 28642 | 100.0% | 100.0% | +0.0% [+0.0, +0.0] | -0.0% [-0.0, +0.0] | -0.0% [-0.0, +0.0] | +0.0% [+0.0, +0.0] | no effect |
| H3 down day: high in London 01-05 | 26971 | 23.1% | 21.3% | +3.3% [+1.4, +5.2] | +1.8% [+0.9, +2.7] | +1.9% [+0.5, +3.2] | +1.7% [+0.5, +3.0] | POSITIVE |
| H3 up day: low in London 01-05 | 28642 | 20.5% | 19.8% | +3.1% [+1.3, +4.9] | +0.7% [-0.4, +1.7] | +2.0% [+0.7, +3.2] | -0.6% [-2.0, +0.6] | no effect |
| H37 down week: high Mon-Wed | 5333 | 86.5% | 85.2% | +0.9% [-2.2, +4.1] | +1.3% [-0.0, +2.5] | +1.8% [+0.2, +3.4] | +0.6% [-1.2, +2.6] | no effect |
| H37 up week: low Mon-Wed | 5730 | 87.2% | 85.7% | +0.7% [-1.7, +2.8] | +1.4% [+0.3, +2.5] | +2.3% [+0.7, +3.7] | +0.5% [-0.9, +2.1] | POSITIVE |
| H38 share of weekly range done by Wed 11:00 | 11063 | 74.1% | 73.9% | -0.8% [-1.9, +0.2] | +0.2% [-0.7, +1.0] | +0.1% [-1.2, +1.3] | +0.2% [-0.9, +1.4] | no effect |
| H4 Judas: 00-02 move opposite to 02-15 move | 55572 | 50.1% | 50.1% | -0.1% [-1.1, +1.0] | -0.0% [-0.6, +0.6] | +0.3% [-0.6, +1.2] | -0.4% [-1.1, +0.5] | no effect |
| H43 CBDR<40: down day high within 1-2 SD above CBDR | 15589 | 14.9% | 16.8% | -1.7% [-2.8, -0.5] | -1.9% [-2.6, -1.3] | -2.1% [-3.0, -1.2] | -1.8% [-2.7, -0.9] | NEGATIVE |
| H43 CBDR<40: up day low within 1-2 SD below CBDR | 16084 | 14.1% | 15.8% | -1.2% [-2.5, -0.1] | -1.7% [-2.6, -0.8] | -1.0% [-2.6, +0.7] | -2.3% [-3.1, -1.5] | NEGATIVE |
| H44 daily high in 01-05 or 07-10 | 55613 | 31.1% | 29.2% | +2.9% [+1.3, +4.5] | +2.0% [+1.2, +2.8] | +1.7% [+0.6, +2.9] | +2.2% [+1.0, +3.4] | POSITIVE |
| H44 daily low in 01-05 or 07-10 | 55613 | 29.3% | 28.4% | +2.3% [+1.0, +3.4] | +0.9% [+0.1, +1.8] | +1.6% [+0.2, +2.9] | +0.3% [-0.6, +1.3] | POSITIVE |
| H50 down week: high on Tuesday | 5333 | 21.2% | 20.3% | +1.4% [-1.6, +4.2] | +0.9% [-1.0, +2.7] | -0.2% [-3.5, +3.0] | +2.0% [+0.7, +3.3] | no effect |
| H50 up week: low Tuesday London 01-05 | 5730 | 4.9% | 4.8% | +1.8% [+0.2, +3.3] | +0.1% [-0.6, +0.8] | +0.9% [-0.0, +2.0] | -0.8% [-1.5, -0.0] | no effect |
| H50 up week: low on Tuesday | 5730 | 21.2% | 20.8% | +1.2% [-2.6, +5.1] | +0.5% [-1.3, +2.4] | +1.6% [-1.0, +4.7] | -0.7% [-2.8, +1.3] | no effect |
| H54 NY 08-12 continues London 02-05 | 55613 | 49.8% | 50.0% | +0.8% [-0.1, +1.6] | -0.2% [-0.8, +0.4] | -0.6% [-1.3, +0.1] | +0.2% [-0.6, +1.1] | no effect |
| H56 range>=1.25 ADR5 by 10:00 -> >=20% retrace 10-12 | 7042 | 68.2% | 66.5% | +0.6% [-3.0, +3.9] | +1.7% [-0.4, +3.5] | +0.7% [-2.4, +3.3] | +2.8% [+0.4, +5.2] | no effect |
| H57 up day: share of daily range done by 05:00 | 28642 | 65.3% | 64.9% | -1.0% [-2.1, +0.0] | +0.4% [-0.1, +0.9] | +0.4% [-0.1, +0.9] | +0.4% [-0.4, +1.3] | no effect |
| H72 down week: above both weekly opens before the low | 5333 | 99.4% | 99.2% | -0.1% [-0.6, +0.3] | +0.2% [-0.1, +0.4] | -0.2% [-0.5, +0.1] | +0.6% [+0.3, +0.8] | no effect |
| H72 share of weekly range inside Tue 00:00-Thu 10:00 | 11063 | 74.1% | 73.4% | +0.3% [-0.7, +1.3] | +0.7% [+0.1, +1.2] | +0.4% [-0.3, +1.2] | +1.0% [+0.2, +1.6] | POSITIVE |
| H72 up week: below both weekly opens before the high | 5730 | 96.7% | 97.7% | +1.0% [-0.1, +1.8] | -1.0% [-2.0, -0.1] | +0.6% [+0.0, +1.1] | -2.7% [-3.8, -1.5] | NEGATIVE |

## Compared with real unconditional rates (null would remove volatility clustering)

| claim | n | conditional | unconditional | effect (all) | verdict |
|---|---|---|---|---|---|
| H46 after day > 2x ADR5: next range/ADR5 (lower = ICT right) | 1993 | -1.080 | -1.034 | -0.046 [-0.079, -0.011] | NEGATIVE |
| H49 yesterday < ADR5 -> today > ADR5 | 31447 | +0.429 | +0.434 | -0.005 [-0.014, +0.006] | no effect |