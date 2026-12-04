# Model N — index futures (NQ/ES/YM M1, 2010-2026)

## N1 (H59) timing of the RTH high/low vs seasonal-bootstrap null (5m bars)

| claim | n | real | null | effect NQ | effect all 3 | 2010-17 | 2018-26 | verdict |
|---|---|---|---|---|---|---|---|---|
| RTH high in 09:30-10:30 | 10339 | 35.7% | 35.1% | -0.7% [-2.5, +0.8] | +0.6% [-0.8, +1.9] | +1.4% [-0.0, +2.7] | +0.1% [-2.1, +1.9] | no effect |
| RTH high in 15:00-16:00 | 10339 | 27.4% | 26.1% | +2.2% [+0.1, +4.2] | +1.3% [-0.5, +3.1] | -0.4% [-2.0, +0.7] | +2.4% [-0.2, +4.9] | no effect |
| RTH low in 09:30-10:30 | 10339 | 42.6% | 35.0% | +8.1% [+6.1, +10.2] | +7.6% [+5.8, +9.5] | +8.9% [+5.7, +11.8] | +6.7% [+4.6, +8.9] | POSITIVE |
| RTH low in 15:00-16:00 | 10339 | 18.5% | 25.5% | -6.3% [-8.1, -4.5] | -7.0% [-8.9, -5.0] | -8.7% [-11.0, -5.3] | -6.0% [-8.2, -3.5] | NEGATIVE |
| one extreme in 09:30-10:30 AND the other in 15:00-16:00 | 10339 | 29.9% | 29.8% | +0.1% [-2.0, +2.5] | +0.1% [-1.8, +2.4] | -1.9% [-3.2, +0.1] | +1.3% [-1.4, +4.5] | no effect |

## N2/N3 (H58/H60) index SMT -> NQ return in ADR5 units, signed with the SMT

Positive = moved in the SMT direction. Compare each SMT row with its 'no SMT' control.

| test | group | n | mean (ADR5) | 2010-17 | 2018-26 |
|---|---|---|---|---|---|
| N2 AM SMT (05:00-09:30 vs overnight) -> 09:30-12:00 | all swept high, no SMT (short) | 902 | +0.007 [-0.016, +0.031] | -0.005 [-0.049, +0.038] | +0.012 [-0.012, +0.039] |
| N2 AM SMT (05:00-09:30 vs overnight) -> 09:30-12:00 | all swept low, no SMT (long) | 595 | +0.029 [-0.006, +0.065] | +0.073 [+0.033, +0.136] | +0.007 [-0.034, +0.052] |
| N2 AM SMT (05:00-09:30 vs overnight) -> 09:30-12:00 | bear SMT (short) | 438 | -0.027 [-0.070, +0.016] | +0.035 [-0.008, +0.078] | -0.050 [-0.101, +0.004] |
| N2 AM SMT (05:00-09:30 vs overnight) -> 09:30-12:00 | bull SMT (long) | 392 | +0.029 [-0.021, +0.077] | +0.017 [-0.051, +0.084] | +0.033 [-0.026, +0.103] |
| N2 AM SMT (05:00-09:30 vs overnight) -> 09:30-12:00 | unconditional long | 2907 | +0.012 [-0.005, +0.030] | +0.015 [-0.013, +0.054] | +0.011 [-0.010, +0.033] |
| N3 PM SMT (12:00-13:30 vs AM) -> 13:30-16:00 | all swept high, no SMT (short) | 506 | -0.029 [-0.048, -0.009] | -0.025 [-0.053, +0.002] | -0.031 [-0.054, -0.007] |
| N3 PM SMT (12:00-13:30 vs AM) -> 13:30-16:00 | all swept low, no SMT (long) | 433 | +0.024 [-0.003, +0.053] | +0.046 [+0.000, +0.093] | +0.014 [-0.015, +0.054] |
| N3 PM SMT (12:00-13:30 vs AM) -> 13:30-16:00 | bear SMT (short) | 625 | -0.004 [-0.020, +0.014] | -0.011 [-0.036, +0.040] | -0.001 [-0.019, +0.018] |
| N3 PM SMT (12:00-13:30 vs AM) -> 13:30-16:00 | bull SMT (long) | 431 | -0.037 [-0.091, +0.010] | -0.090 [-0.117, -0.051] | -0.016 [-0.091, +0.045] |
| N3 PM SMT (12:00-13:30 vs AM) -> 13:30-16:00 | unconditional long | 2814 | +0.009 [-0.003, +0.019] | +0.013 [-0.010, +0.029] | +0.007 [-0.006, +0.020] |

Label counts (AM): all swept high 1120, none 1049, all swept low 748, bear SMT 559, bull SMT 475, both 249

Label counts (PM): none 1557, bear SMT 786, all swept high 629, all swept low 550, bull SMT 543, both 135

## N4 Model N trade on NQ (09:30 entry, stop beyond 05:00-09:30 sweep, 2R, flat 12:00, 0.75 pt cost)

| variant | n | R/trade | 2010-17 | 2018-26 | verdict |
|---|---|---|---|---|---|
| SMT + daily order flow agree | 355 | -0.031 [-0.156, +0.083] | -0.193 [-0.368, -0.005] | +0.036 [-0.092, +0.163] | no effect |
| SMT days | 704 | -0.077 [-0.187, +0.023] | -0.279 [-0.348, -0.154] | -0.006 [-0.117, +0.099] | no effect |
| SMT days FLIPPED | 745 | -0.025 [-0.128, +0.068] | -0.115 [-0.286, -0.005] | +0.012 [-0.127, +0.126] | no effect |
| all-swept days (ICT: no setup) | 1226 | -0.069 [-0.134, -0.011] | -0.162 [-0.276, -0.074] | -0.025 [-0.095, +0.035] | NEGATIVE |