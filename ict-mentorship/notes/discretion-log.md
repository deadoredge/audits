# Discretion Log

Places where the rule depends on judgement ("clear", "sloppy", "you'll know"). Each one needs a fixed, codable choice. Where possible that choice becomes a **parameter we sweep** rather than a value we guess.

| ID | Where | What ICT says | Proposed operationalisation |
|---|---|---|---|
| D1 | Impulse / displacement | "Strong conviction", "moves quickly", "large ranges, little wicks" (M01-E04 @06:00, M01-E06 @03:01) | Leg range ≥ k·ATR(14) **and** it breaks the prior opposite swing; optional body/range ≥ 0.6 on its largest candle. Sweep k ∈ {1, 1.5, 2, 3}. |
| D2 | Which swing to measure premium/discount on | Most recent; parent swing; nested child; "one with more price action around it"; skip "sloppy" ones (M01-E04, E05 @09:01, @19:00) | Default = the most recent impulse leg that passes D1, extended while its extreme keeps breaking. Alternative = the largest-range leg in the last N bars. Test both. |
| D3 | HTF directional bias | Not taught in M01 ("easy, we'll get to that" @47:00) | Hold until M02–M05. Temporary proxy: most recent close-based structure break on the daily chart (M01-E06 @07:00). |
| D4 | Equal highs/lows tolerance | "Too clean", "close proximity" (M01-E03 @15:01) | abs(h1−h2) ≤ 0.1·ATR (or ≤ 2–3 pips on FX majors), ≥ 3 bars apart. |
| D5 | Sweep vs real breakout | 10–20 pips beyond, then rejection (M01-E04 @51:03) | Wick beyond the level and close back inside within 1–3 bars; overshoot capped at x·ATR. |
| D6 | HRLR vs LRLR | Qualitative "lots of price action in the way" (M01-E07) | Count confirmed opposing swings between current price and the target. 0–1 = LRLR, ≥3 = HRLR. |
| D7 | Lower-timeframe entry at the zone | M01: "go down to lower timeframes and hunt". **M02 answers part of it**: (a) turtle soup into the HTF level, then buy the LTF OB (M02-E01/E02); (b) LTF swing-high break, then buy the return to the last down candle (M02-E07 @22:01) | Entry = after price is in the HTF zone: an LTF close above the last swing high → limit at that leg's origin OB open; stop below the OB low / MT. |
| D9 | Which LTF to refine to | 1H → 15m → 5m, "tighter stop only if you understand it" (M02-E02) | Fixed pairs: HTF daily→LTF 15m, HTF 4H→LTF 5m. Test each. |
| D11 | "Immediate dynamic response" = sponsorship | If price is lethargic after entry, cut or exit (M03-E03 @13:00) | Time stop: if not at +0.5R within N bars of entry (N ∈ {3, 6, 12} on the entry TF), exit at market. Test on/off. |
| D12 | Which HTF bias rule wins | Monthly range method (M03-E04), DXY SMT (E05), bonds (E06), daily structure | Hierarchy for v0.3: M/W order flow (E04 rule) sets the allowed side; DXY SMT picks the regime; daily sets the day's setup. Bonds tested later as a filter. |
| D13 | M and W disagree | Not taught | Default: stand aside. Variant: follow W. |
| D14 | OB "near a support level"; displacement window | "near support", "2–3× the body" (M04-E03) | "Near" = OB body overlaps a HTF PD array zone or lies within 0.25·ATR(HTF) of it. Displacement measured over the next k ≤ 5 bars. |
| D15 | Minimum setup size | ≥ 40 pips from entry to the retraced-from high on 15m/1H FX (M04-E02 @33:03) | FX: ≥ 40 pips. NQ/ES/XAU: convert to an ATR multiple (≈ 40 pips / EURUSD daily ATR). |
| D16 | Stop-run depth | 10–20 pips (15m), > 25 pips = a real break (M04-E11); 1H+ = measured-move projection (M04-E14) | Sweep = wick beyond the level by ≤ 0.3·ATR(D) and close back inside; > 0.4·ATR(D) = a break. Calibrate to FX pips on EURUSD. |
| D17 | "Most obvious" quarterly shift for the anchor | "Everyone would raise their hand" (M05-E03 @12:00) | The month containing the most recent daily close beyond the 40-TD high/low against the prior 60-TD direction. |
| D18 | "M/W PD array draw above price" for Model A | Discretionary pick of the M/W OB/FVG (M05-E16/E18) | Nearest untaken M or W PD array in the bias direction, found via the hierarchy rule; bias from the M03-E04 order-flow rule. |
| D19 | Expected M/W range (for the 50/75% trail switch) | "The range you expect to unfold" (M05-E18) | From the entry-day swing extreme to the target PD array. |
| D20 | "Is the 9–18-month trend clear?" (M12-E01) | Eyeball the last 18 monthly candles | Trend = the 18-month close-to-close move > k·(18-month high−low), k ∈ {0.5, 0.6}, AND the last LTH/LTL in the same direction; else consolidation. |
| D21 | Which portion of structure frames the PD-array range (M12-E01/E02) | "The portion I wish to analyze" | Most recent LTH ↔ LTL pair on that TF; on a break beyond it, move to the next opposing array (ERL rule). |
| D22 | Weekly profile from the economic calendar (M12-E03) | ICT: no systematic method | Not coded. Use H72 statistics (Mon–Wed vs Tue–Thu) and the week's high-impact-news days as a filter only. |
| D23 | Setup #2 "turns just short of the array" (M12-E04) | Visual | A swing low whose low is within 0.5·ATR(TF) above the array's top and doesn't touch it, followed by a later low that trades into the array. |
| D10 | Big-picture/intermediate factors that aren't price | Macro, rates, COT, sentiment, seasonals (M02-E06) | Start without them. Add codable ones (COT, rate differentials, seasonals) later as optional filters. Drop sentiment (no clean data). |
| D8 | "Context is bullish" for turtle soup | Assumed known | Same as D3. |
