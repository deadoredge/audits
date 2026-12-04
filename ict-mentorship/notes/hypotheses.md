# Testable Hypotheses (component-level)

Lesson from our earlier projects (break-retest, bos-retest-xau, market-maker-model, daily-profile-nq): a full model can look fine while every piece of it is noise. So we test each ICT claim **on its own, against a baseline**, before assembling anything. A component that shows no effect gets dropped or demoted.

Markets: EURUSD, GBPUSD (primary); NQ, ES (secondary). Data: quant-lab lake.

| ID | Claim (source) | Test | Baseline |
|---|---|---|---|
| H1 | After an impulse leg, entries in the 62–79% zone continue beyond the leg's extreme more often than entries at 38–50% (M01-E04, E05) | For each qualifying leg: does price reach the extreme before breaching the origin, bucketed by retracement depth? | Same measurement on random-depth entries / random legs |
| H2 | Equal highs/lows get run more often than single swing highs/lows (M01-E03) | P(level traded through within N bars), equal vs non-equal | Non-equal swing points of similar age and distance |
| H3 | The day's high or low tends to form in the London (00:00–05:00) or NY (07:00–11:00) windows (M01-E02, E03) | Distribution of the hour of the daily high and low | Uniform over trading hours |
| H4 | The first move after 00:00 / 07:00 NY runs counter to the day's close-to-open direction (M01-E08) | Sign of the first-N-minute move vs the sign of the rest of the session | 50% |
| H5 | FVGs get filled more often than chance (M01-E06) | Fill rate within N bars | Randomly placed zones of equal size |
| H6 | Liquidity sweeps against the structure-break direction reverse (turtle soup) (M01-E04 @38:00) | Forward return after sweep, conditioned on bias proxy | Unconditional forward return |
| H7 | LRLR targets get hit more often than HRLR targets (M01-E07) | P(target reached) vs number of intervening swings | — (monotonic relationship expected) |
| H8 | At equilibrium, direction follows the most recent structure break (M01-E06 @07:00) | Next-leg direction vs direction of last break | 50% |

| H9 | A validated OB holds (price doesn't close below the mean threshold) more often than chance, especially at a HTF level (M02-E01/E04) | P(close below MT before +1R) for OBs at vs away from HTF levels | Random down candles of the same size |
| H10 | In a bullish profile, breaks below consolidations reverse; a repeating side-raid predicts the next raid (M02-E08) | After k consecutive low-side raids, P(next consolidation break is low-side and false) | Unconditional |
| H11 | Continuation flags at a HTF premium/discount fail more often than flags mid-range (M02-E07) | Flag measured-move completion rate by HTF location | Flags mid-range |
| H12 | EURUSD/GBPUSD SMT at a swing predicts reversal (M02-E06) | Forward return after SMT vs non-SMT swings | Non-SMT swings |
| H13 | Measured-move targets get hit (M02-E08) | P(reaching 1.0× prior leg) | Random target distances |

| H14 | Monthly range method: once the last down-close candle's high is taken, price returns to it and then reaches the last up candle's low more often than chance (M03-E04). Also the weekly/daily generalisation | Hit rate + time to hit | Random candle pairs |
| H15 | On days the HTF bias calls bullish, the day's low forms below the 00:00 NY open and in London/NY (M03-E03) | P(low < open), hour of the low, conditioned on the bias proxy | Unconditional days |
| H16 | DXY SMT regime: after a symmetrical swing, counter-trend reversals fail; after SMT divergence they succeed (M03-E05) | Forward return of reversal setups by regime | Regime-blind |
| H17 | Trades that don't reach +0.5R within N bars have worse final outcomes than ones that do (M03-E03) | Outcome conditioned on early excursion | — |
| H18 | LTF reactions cluster at 25/50/75% grades of the HTF range (M03-E01) | Swing-point density near grades | Random levels |

| H19 | OBs with ≥ 2–3× displacement hold their MT more often than OBs without it (M04-E03) | P(MT holds before +1R), split by displacement multiple | Weak-displacement OBs |
| H20 | Breakers (sweep + MSS) outperform mitigation blocks (MSS only) (M04-E04/E05) | Forward R from the retrace entry, swept vs not-swept | Each other + random |
| H21 | The IRL→ERL loop: entries at an FVG/OB inside the range reach the range extreme more often than entries mid-range with no PD array (M04-E02) | Hit rate to the range high before the stop | Mid-range random entries |
| H22 | Stop runs past a known low that go < ~25 pips (0.3 ATR) reverse; ones that go further keep going (M04-E11) | Forward return split by penetration depth | — |
| H23 | Double-top measured-move projections mark the run's end (M04-E14) | Distance from the actual extreme to the projection | Random projection multiples |
| H24 | 5/10/30Y triad divergence at a DXY PD array improves DXY-pair trade outcomes (M04-E01) | Trade R with vs without the triad SMT | Without |

| H25 | 20/40/60-TD highs/lows get taken during the next 60 TD more often than equally distant random levels; when a side is exhausted the next target is beyond 60 TD and the move is larger (M05-E03) | P(taken), distance-matched | Random levels at the same ATR distance |
| H26 | **Model A** (M05-E16/E17/E18): M/W draw + daily down-candle buy stop/limit + 40-TD stop + 20-TD trail is profitable after costs, walk-forward | Full backtest | Same entries with random direction; buy-and-hold |
| H27 | 10Y note & DXY moving the same direction over the prior N weeks → FX majors are more range-bound next month (M05-E06) | Variance ratio / efficiency ratio next month, by regime | Unconditional |
| H28 | Out-of-sample seasonals (built only from prior years) predict the FX window direction (M05-E10–E12) | Hit rate + mean return in ICT's windows, walk-forward | Same-length random windows |
| H29 | ≥ 15% futures OI drop during consolidation at a HTF support precedes up moves (M05-E03) | Forward 20-TD return | Unconditional |
| H30 | When a breaker lies between price and a farther PD array, price stops at the breaker more often than it reaches the far array (M05-E14) | P(reach breaker) vs P(reach far array) | Paths without a breaker |
| H31 | Significant daily swings cluster near +20/+40/+60 TD after the monthly anchor (M05-E01/E03) | Histogram of days-since-anchor for 40-TD swing extremes | Uniform |

| H32 | Volatility contraction (NR7 / NR3 / body-inside-bar) precedes larger-range days, and in the HTF-bias direction (M06-E07) | Next-N-day range and directional return after the filter | Unconditional days. (Known result: Crabel's NR7. See our `crabel` project.) |
| H33 | COT 12-month-midpoint rule: commercials above the midpoint → the market rises over the next 4–8 weeks (M06-E07) | Forward return by regime, weekly | Unconditional |
| H34 | **Model S** (M06-E08 checklist minus the untestable parts) is profitable after costs, walk-forward | Full backtest | Model S without the HTF gates; random entries at the same arrays |
| H35 | Nesting: LTF arrays inside a HTF array outperform LTF arrays outside one when the LTF is correcting (M06-E04) | Trade R by nested flag | — |
| H36 | A stop run (retrace past the prior swing) tends to occur around 50% of an expected swing range (M06-E08) | Distribution of the retracement location within realised swings | — |

| H37 | The weekly high (in down weeks) / low (in up weeks) forms Mon–Wed ~76% of the time (M07-E08) | Day-of-week of weekly extremes | Uniform over 5 days (60%) |
| H38 | 30–50% of the weekly range is done by Wed 11:00 NY (M07-E06) | Fraction of the final weekly range reached by then | Time-proportional (~55%) |
| H39 | A Thu/Fri break of the Mon–Wed extreme in the HTF-bias direction → larger follow-through (M07-E01) | Forward return to Fri close / next week | Breaks against the bias |
| H40 | Mon+Tue range > r·ADR(20) → the rest of the week retraces/reverses more often (M07-E07) | P(Fri close back inside Mon–Tue range) | Normal-range weeks |
| H41 | Price reacts more at 60-day body-range quadrant lines (0.25/0.5/0.75) than at random levels (M07-E05/E06) | Touch-and-reverse frequency | Random levels |
| H42 | 1.27 / 1.68 extensions of the week's manipulation swing mark the weekly extreme (M07-E03) | Distance from the realised extreme | Random multipliers |

| H43 | When CBDR < 40 pips, the London high (down days) / low (up days) lies within 1–2 CBDR SDs (M08-E03) | Distribution of the London extreme in SD units; hit rate of the [1, 2] band | Same using random 6-hour ranges |
| H44 | The daily high/low forms in 01:00–05:00 or 07:00–10:00 NY far more than time-proportional (M08-E01/E02) | Hour histogram of the daily extremes | Uniform over the 24h |
| H45 | Weekly-open filter: when price is above the weekly open after Tue, up-days are more likely Wed–Fri (M08-E01) | Conditional P(up day) | Unconditional |
| H46 | After a day > 2×ADR5, the next day has a smaller range and lower directional efficiency (M08-E06) | Next-day range/ADR, close-to-open / range | Other days |
| H47 | After 3 consecutive up (down) closes, the 4th day's London session retraces (M08-E06) | London-session return on day 4 | Unconditional |
| H48 | **Model D0**: prior-day daily discount-array reaction + buy at the daily open, ADR5 stop, HTF target → positive after costs (M08-E08) | Full backtest | Same entries with no PD-array condition |
| H49 | Yesterday's range < ADR5 → today's range > ADR5 more often (M08-E06) | Conditional P | Unconditional |
| H50 | Tuesday London forms the weekly low (up weeks) / high (down weeks) 70–77% (M08-E01) | Frequency | 1/5 per day, time-weighted |

| H51 | "Fill the numbers": price reaches 4 CBDR/Asian/flout SD levels or pivot levels from the entry more often than chance (M09-E02) | P(≥ 4 levels) given direction | Random-origin levels of equal spacing |
| H52 | The two fixed 20/20 scalps (Asian fade of a late-NY 5m swing; NY raid of a 5m low after London made the daily low with ADR5 pending) are profitable after costs (M09-E03) | Backtest | Same rules, direction flipped |
| H53 | Selling above the 00:00 open / Asian high with D/4H bias bearish (mirror for buys) has a positive edge (M09-E01) | Backtest | No-bias version |
| H54 | NY continues London's direction unless NY opens at a HTF PD array (M09-E05) | P(NY same direction), split by at-array flag | Unconditional |
| H55 | Within an expansion swing, a retracement that raids the prior day's low into a discount array reverses up (M09-E05) | Forward return after the raid | Prior-day-low raids outside expansions |
| H56 | When the day's range ≥ 1.25×ADR5 by 10:30, a ≥ 20% retrace occurs by 12:00 (M09-E05/E06) | Frequency | Days < ADR5 |
| H57 | On up days, London covers 40–60% of the daily range by 05:00 NY (M09-E06) | Distribution | Time-proportional |

| H58 | NQ/ES/YM SMT in 05:00–09:30 (with D/4H bias) predicts the 09:30–12:00 direction (M10-E11) | Hit rate + R of a SMT-triggered AM entry | Same entries without SMT; bias-only |
| H59 | ES/NQ: the day's high or low forms 09:30–10:30 and the opposite extreme 15:00–16:00 more than time-proportional (M10-E10/E12) | Time-of-extreme histogram (RTH) | Uniform over RTH |
| H60 | PM-session index SMT (12:00–15:00) predicts the direction into the close (M10-E12) | Return 15:00→16:00 | No SMT |
| H61 | ZB 08:00–09:00 opening range contains the bond day's high or low (M10-E06) | Frequency | 1-hour window at random |
| H62 | 5/10/30Y SMT at 08:00–08:30 on 08:30-news days predicts the NY-session direction of EURUSD/GBPUSD (M10-E09) | Direction hit rate 08:30–11:00 | Days without SMT |
| H63 | FX NY ranges are smaller on the day before US holidays, on bond-auction mornings, and when ZB is in a multi-day tight range (M10-E08) | NY range / ADR by condition | Other days |
| H64 | COT commercials above their 12-month-range midpoint ("buying") → the currency future rises over the next 4–8 weeks, especially at a HTF discount array (M10-E01) | Forward return | Unconditional |

| H65 | ZB: long at a May–June low qualified by 5/10/30Y SMT, exit Sep–Oct, is profitable (M11-E04) | Per-year P&L 1990–2025 | May–June entry without SMT; random 3-month windows |
| H66 | "Non-confirmation leader": among correlated assets at a benchmark's new extreme, the asset that fails to confirm outperforms over the next N days (M11 all, M10-E02, M03-E05) | Forward relative return, leader vs laggards | Random member of the group |
| H67 | Strongest-vs-weakest currency cross (ranked by ICT relative-strength rules) beats EURUSD/GBPUSD over 1–3 months (M11-E02) | Portfolio return of the monthly-rebalanced cross | Standard 1–3M currency momentum; buy-and-hold |
| H68 | Monthly bias: when the 18-month range is a consolidation (no clear trend), the next 1–3 months reverse the last 3–4 months' direction; when trending, they continue it (M12-E01) | Sign hit rate of the next 1–3 monthly returns | Plain 3–4-month momentum; coin flip |
| H69 | ICT setup #1: after a HTF-discount bounce, a retrace into the impulse's FVG that also takes the short-term low inside it (62–79%) beats the same FVG retrace with no STL taken (M12-E04) | R per trade after costs | FVG retraces without the STL condition; random entries in the zone |
| H70 | ICT setup #2: a low that forms *short of* a HTF discount array and is later raided into the array reverses up more often than a first touch of the array (M12-E04) | Forward R after entry in the array | First-touch entries at the same arrays |
| H71 | Two-sided OI rule: OI −15% at a HTF discount array → up; OI +15% at a HTF premium array → down; otherwise no information (M12-E03, extends H29) | Forward 20-TD return, 3 buckets | Unconditional |
| H72 | Weekly: in bullish weeks price trades below both the Sunday open and the Mon 00:00 NY open before the weekly high forms (mirror for bearish); the Tue→Thu-NY window holds the bulk of the weekly range (M12-E03) | Frequency; share of the weekly range in Tue 00:00–Thu 10:00 | Time-proportional share |

## Results so far (see `../research/results/FINDINGS.md`)

| ID | Status (2026-09-27, batch 1, daily, 10 FX pairs) |
|---|---|
| H1 | No effect. The depth gradient is a measurement artefact (same on shuffled data) |
| H2 | No effect |
| H5 | No effect |
| H9 / H19 | No effect (OB trade ≈ any-candle baseline; displacement irrelevant) |
| H12 / H16 | vs DXY: none. GBPUSD-vs-EURUSD SMT +3.5%, 2016–26 only. Weak, retest intraday |
| H14 / H15 / H25 | Monthly bias predicts the 60-TD draw (+2.3%) but = 60-day momentum; no incremental value |
| H20 | No effect (breaker not better than mitigation) |
| H68 | No effect |
| H3 / H44 | Kill-zone extremes +1–2 pp over the seasonal-volatility null. Real, tiny, not tradeable |
| H4, H49, H50, H54, H56, H57 | No effect (batch 2) |
| H37 / H38 / H72 | Mechanical; within ~1 pp of the null. ICT's quoted rates are below the null |
| H15 | Tautological (up day's low is always below the 00:00 open) |
| H43 | Negative (the CBDR 1–2 SD band is hit less than chance) |
| H46 | Opposite (volatility clustering) |
| H53 / D0 core | Bias + 00:00-open entry (M1, 42 variants): ≈ −cost; bias = flipped = random |
| H12 intraday | 4H SMT: no overall effect; GBPUSD-vs-EURUSD non-confirmation +0.06 ATR borderline (only recurring candidate) |
| H58 / H60 | Index SMT (AM and PM, NQ/ES/YM): no effect; Model N trade = flipped = no-SMT days (batch 3) |
| H59 | Symmetric claim fails; lows form in 09:30–10:30 +7.6 pp over null (equity up-trend asymmetry), highs don't |

Costs: every *trade-level* test includes spread + commission from the start (break-retest died when costs were added late).
