# Synthetic control (shuffled H1 bars, 4 pairs x 2 seeds)

Expected: hit-rate excess ~0; trade R ~ -cost (~-0.02R).

| test | group | n | value | verdict |
|---|---|---|---|---|
| T1 FVG | size<0.5ATR | 7077 | +0.3% [-0.8, +1.5] | no effect |
| T1 FVG | size>=0.5ATR | 2744 | +1.1% [-0.7, +2.9] | no effect |
| T2 draw | 20TD / D-bias | 21952 | -0.1% [-0.6, +0.4] | no effect |
| T2 draw | 20TD / M-bias | 21948 | -0.2% [-1.5, +1.3] | no effect |
| T2 draw | 20TD / M-bias & mom60 agree | 16628 | -0.0% [-1.7, +1.8] | no effect |
| T2 draw | 20TD / M-bias vs mom60 disagree | 5320 | -0.7% [-2.6, +1.2] | no effect |
| T2 draw | 20TD / W-bias | 21952 | +0.1% [-0.8, +0.9] | no effect |
| T2 draw | 20TD / mom20d | 21952 | -0.1% [-0.7, +0.6] | no effect |
| T2 draw | 20TD / mom60d | 21952 | +0.2% [-1.2, +1.6] | no effect |
| T2 draw | 60TD / D-bias | 21455 | -0.1% [-0.6, +0.4] | no effect |
| T2 draw | 60TD / M-bias | 21451 | +0.7% [-1.0, +2.5] | no effect |
| T2 draw | 60TD / M-bias & mom60 agree | 16174 | +0.9% [-1.2, +3.0] | no effect |
| T2 draw | 60TD / M-bias vs mom60 disagree | 5277 | +0.3% [-1.7, +2.3] | no effect |
| T2 draw | 60TD / W-bias | 21455 | +0.4% [-0.3, +1.1] | no effect |
| T2 draw | 60TD / mom20d | 21455 | +0.2% [-0.6, +0.9] | no effect |
| T2 draw | 60TD / mom60d | 21455 | +0.6% [-0.9, +2.2] | no effect |
| T3 OTE | depth 0.382 | 3999 | -12.2% [-13.4, -11.1] | NEGATIVE |
| T3 OTE | depth 0.500 | 3476 | -8.0% [-9.1, -6.9] | NEGATIVE |
| T3 OTE | depth 0.618 | 3001 | -5.4% [-6.8, -4.1] | NEGATIVE |
| T3 OTE | depth 0.705 | 2727 | -3.4% [-4.8, -2.2] | NEGATIVE |
| T3 OTE | depth 0.790 | 2465 | -2.7% [-3.9, -1.5] | NEGATIVE |
| T4 OB 2R | OB W-against | 2233 | -0.087 [-0.140, -0.033] | NEGATIVE |
| T4 OB 2R | OB W-agree | 4479 | +0.018 [-0.022, +0.061] | no effect |
| T4 OB 2R | OB W-none | 2 | +0.482 [+0.482, +0.482] | POSITIVE |
| T4 OB 2R | OB all | 6714 | -0.017 [-0.051, +0.016] | no effect |
| T4 OB 2R | OB disp<2 | 2524 | -0.017 [-0.075, +0.035] | no effect |
| T4 OB 2R | OB disp>=2 | 4190 | -0.016 [-0.064, +0.030] | no effect |
| T4 OB 2R | baseline: any candle | 8800 | +0.002 [-0.030, +0.032] | no effect |
| T5 MSS 2R | all MSS blocks | 5530 | -0.021 [-0.057, +0.015] | no effect |
| T5 MSS 2R | breaker (swept) | 1663 | -0.021 [-0.078, +0.038] | no effect |
| T5 MSS 2R | mitigation (no sweep) | 3867 | -0.021 [-0.065, +0.025] | no effect |
| T8 equal | equal highs/lows | 3170 | -0.4% [-2.2, +1.5] | no effect |
| T8 equal | single swing | 16423 | +0.2% [-0.5, +0.9] | no effect |