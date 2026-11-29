# Volume SuperTrend AI (Zeiierman): how it was ported, and how the two ports were reconciled

Written 29 Nov 2026, before any rule of study 4 was run for profit or loss. This is for a reader who trades but does
not read Pine Script, TradingView's language. Everything below is about indicator values and event counts. No VST
rule has been run and no profit or loss has been computed.

- **The code:** `backtesting/research/tradeiq3_ind_vst.py` (port A, the production module).
- **The second port:** `tests/tradeiq3_oracle_vst.py` (port B, kept as the oracle).
- **The tests:**
  - `tests/test_tradeiq3_ind_vst.py`: the reconciliation;
  - `tests/test_tradeiq3_ind_vst_a.py` and `tests/test_tradeiq3_ind_vst_b.py`: each port's own tests.
- **The plan:** `PREREG.md` section 6.7 (the VST rows) and reading 18, 5.6 (the ports), 3.1 and 3.4 (the windows, and
  what may be printed here), 3.5 Part 3 (zero volume).
- **The spec:** `survey/spec_vstai.md` ("trap N" below is a row of its section 8).
- **The script:** "Volume SuperTrend AI (Zeiierman)", Pine v6, CC BY-NC-SA 4.0, © Zeiierman: the owner's copy
  `Volume SuperTrend AI Indicator.rtf` (sha256 `185e1ea6…9e6c`, as in the spec; checked again). Line numbers (l.N)
  are those of its plain-text conversion (`textutil -convert txt`, 195 lines). It is third-party code: cited here,
  never copied, and not in this repository. Its licence is non-commercial, so the study's VST rows are research and
  information only (PREREG 6.7).

**The bottom line.**
- Two ports were written from the script and the spec, without seeing each other's code.
- On the 1H, 4H and 1D bars of XAUUSDm and BTCUSDm, from each data start (gold 2016-01-03, BTC 2018-01-01) to
  2026-11-13, the two ports give the same numbers, bit for bit, on all 21 outputs and on every bar. That holds with
  gold's tick volume and with both of BTC's volumes (Binance, the plan's; Exness tick, its sensitivity). It holds under
  the script's own readings, under each of the ten alternative readings both ports have (the plan's VS-H control
  included), and under the script's four other centre averages. No tolerance was needed anywhere.
- They also agree on every input of both ports' own tests (1,286 calls), on more than 40,000 random and hand-made
  synthetic series and reading combinations, and on every hand-made trap of the spec.
- The reconciliation found one mismatch. It was in port B and is fixed. It needs a value beyond 1.8e308 (an
  overflow), so it changes no number in this study (section 5).
- Three things were aligned, none of which changes a value on the study's bars (section 5):
  - port B's integer inputs no longer take a string;
  - port B gained port A's third reading of how a WMA treats a missing value ("fill");
  - port A gained port B's hl2 centre, which is the plan's VS-H control (PREREG 6.7 and 5.6).
- The test is sharp: each of 20 misreadings planted in port B makes it fail, 13 of them on the real bars already
  (section 3). The one planted change it does not catch can change nothing (spec trap 11).
- Every reading the script leaves open is settled by the spec and the plan. Section 4 counts what each alternative
  would change on `dv` (2021-01-01 to 2026-11-13), the only window counted here.
  - The tie order is the reading that matters. Breaking ties oldest-first changes the AI colour on 1-2% of the `dv`
    bars and moves 0-17 triangles per series.
  - Nothing else that is a genuine reading of the script moves a single event on `dv`.
- **One finding for the plan.** BTC's 1H Binance volume has three runs of ten or more hours without volume, not one:
  from 2018-02-08, 2018-06-26 and 2019-05-15. The last two lie inside BTC's VST assertion spans of `e0` and `e1`
  (section 8, item 1).

## 1. What the script computes

All settings are the script's defaults (l.23-42); nothing is tuned. About 68 of the 195 lines compute (l.25, 56-61,
63-83, 87-96, 100-137, 141-142, 146, 178-181). The rest are inputs, tooltips, plots, a display-only "cloud" and
alerts.

1. **The centre (l.56-59).** A 10-bar weighted average of close × volume, divided by the same weighted average of the
   volume. The weights are 10, 9, ..., 1, the newest bar heaviest. So it is the close weighted by recency and by
   volume. Each average is finished before the division. The classic Supertrend uses the middle of the candle
   (high + low) / 2 instead.
2. **The bands (l.63-65).** The centre plus and minus 3 × ATR(10), Wilder's average of the true range.
3. **The ratchet (l.66-70).** This is the band logic of TradingView's built-in `ta.supertrend`.
   - The lower band only rises, unless the previous close fell below it; the upper band only falls, unless the
     previous close rose above it.
   - Before the first band exists, the "previous band" counts as 0.
4. **The direction (l.72-81).**
   - If the previous line was the upper band, the line turns up when the close is above this bar's upper band.
   - Otherwise it turns down when the close is below this bar's lower band.
   - The direction is −1 for up and +1 for down. That is `ta.supertrend`'s sign, the opposite of the study's other
     Supertrends.
   - It stays +1 until the bar after the ATR's first value.
5. **The line (l.83).** The lower band when the direction is up, the upper band when it is down.
6. **Each bar's label (l.87-96).** 1 when the 20-bar WMA of the close is above the 100-bar WMA of the line, else 0. It
   is a slow trend filter.
7. **The "AI" vote (l.90-142).**
   - Among the last 10 bars, the current one included, the 3 whose line value is nearest the current one vote with
     their labels.
   - Each vote is weighted by 1 / (distance + 0.000001).
   - The current bar always votes: its distance is 0 and its weight a million. Equal distances keep the more recent
     bar first.
8. **The colour (l.146).**
   - Bullish when the vote is exactly 1, which happens exactly when all three labels are 1.
   - Bearish when the vote is exactly 0 (all three labels 0).
   - Neutral otherwise.
9. **The signals (l.178-181).**
   - A **circle** when the colour turns fully bullish or bearish (the script's trend-start circles).
   - A **triangle** when the line flips up (down) on a bar whose own vote is exactly 1 (0). The video trades these.

**Display only, not computed by the ports:**
- the line's colouring and its split into an up and a down plot (l.147-150);
- the cloud (l.152-174);
- the shapes and colours of the circles and triangles (l.32-33, 183-186);
- the alerts (l.190-195).

**PREREG 8.4, confirmed from the code.** The plan states: "A volume-weighted Supertrend with a nearest-neighbours label;
a triangle only on a flip with full agreement; the circles are not the signal". That is true:
- l.56-61 weight the centre by volume;
- l.105-142 is a k-nearest-neighbours vote over the labels;
- l.180-181 require a flip and a vote of exactly 1 (0);
- l.178-179's circles mark colour changes only, whether or not the line flips.

**Timing.**
- Every value of bar t is final at that bar's close and uses bars 0 .. t only. Truncation tests in all three files
  check it.
- Unlike the study's other Supertrends, the flip compares the close with bands built from the same bar. So no flip
  level is known a bar ahead, and the flip has no exact stop-order version.
- The line of bar t can still serve as a trailing level during bar t + 1. That is a different rule.
- The vote includes the bar itself (its own label, at distance 0): self-inclusion, not look-ahead.
- On TradingView's live bar the close and the volume change with every tick, so everything can appear and vanish
  before the close. Closed bars never change.

**The warm-up** (bars counted from the data start, defaults).

| Output | First bar with a value |
|---|---|
| The centre and the ATR | bar 9 |
| The lower band | 0.0 on bars 0-8 (the 0 fallback holds it); the band from bar 9 |
| The upper band and the line | 0.0 on bar 0, missing on bars 1-8; the band from bar 9 |
| The direction | +1 on bars 0-9; the first possible flip on bar 10 |
| The price average | bar 19 |
| The line's 100-bar average | bar 108 (it is missing while any of its 100 values is) |
| The vote | bar 11 |
| A bearish circle | bar 11, an artefact: every label is still 0 |
| The first possible buy triangle | bar 110 |

- From bar 117 on, nothing depends on these artefacts.
- PREREG 3.5 sets VST's warm-up W at 117 bars.

## 2. The contract

`vst(o, h, l, c, v=None, k=3, n_=10, knn_price_len=20, knn_st_len=100, aisignals=True, length=10, factor=3.0,
ma_src="WMA", up_col="lime", dn_col="red", ne_col="blue", <readings>)` returns a dict with exactly these keys, in this
order.
- Each value is a numpy array with one value per bar, oldest first: the value at that bar's close.
- NaN stands for Pine's na.
- "First" is the first bar with a value under the defaults.

| Key | Dtype | Value at bar t (script lines) | First |
|---|---|---|---|
| `wcv` | float64 | the centre's numerator, the 10-bar WMA of close × volume (l.59); the other `maSrc` averages likewise (l.57-61) | 9 |
| `wv` | float64 | the centre's denominator, the same average of the volume | 9 |
| `vw` | float64 | the centre, `wcv / wv` (l.56-61); NaN where the 10-bar window has no volume | 9 |
| `atr` | float64 | the 10-bar ATR (l.63); study 1's `tradeiq_ind.atr` bit for bit | 9 |
| `lo` | float64 | the final lower band (l.69) | 0.0 on 0-8, from 9 |
| `hi` | float64 | the final upper band (l.70) | 0.0 on 0, NaN on 1-8, from 9 |
| `dir` | int8 | the direction (l.72-81): −1 up, +1 down | +1 on 0-9 |
| `st` | float64 | the line (l.83) | 0.0 on 0, NaN on 1-8, from 9 |
| `price` | float64 | the 20-bar WMA of the close (l.87) | 19 |
| `st_wma` | float64 | the 100-bar WMA of the line (l.88) | 108 |
| `lab` | int8 | the bar's label, price > st_wma (l.95) | 0 before 108 |
| `knn` | float64 | the vote (l.105-142) | 11 |
| `nb1`, `nb2`, `nb3` | int8 | how many bars back the 1st, 2nd and 3rd sorted neighbours lie (l.116-125); `nb1` is 0 wherever the line exists | 0 |
| `tie` | bool | the 3rd and 4th sorted distances are equal, so the tie order decides which bar votes | — |
| `state` | int8 | the colour (l.146): +1 bullish, −1 bearish, 0 neutral | 0 on 0-10, −1 on 11-107 |
| `start_up`, `start_dn` | bool | the circles (l.178-179) | never on bar 0 |
| `tri_up`, `tri_dn` | bool | the triangles (l.180-181) | 110 / 11 at the earliest |

**Inputs.**
- They have the script's bounds: `k` and `n_` 1-100, the two trend lengths 2-500, `len` at least 1, any finite
  factor, the five centres.
- The colours are inputs the signal logic reads (l.146, l.178-179). Only whether they are equal matters; at the
  defaults they differ.
- k = n_ = 1 stops the script with a runtime error, so both ports refuse it (section 4, row 22).

**Bars.**
- 1-D, of equal lengths, finite.
- The volume is required, because the centre reads it. The exception is VS-H's hl2 centre, which reads no volume:
  then `wcv` and `wv` are NaN.
- The open is checked but not read (only the cloud reads it).

**The readings.** Every alternative the spec names is a keyword whose default is the script as written. The two
ports chose their own names; only the keys were aligned in advance. The reconciliation maps them:

| Trap | Port A | Port B | Meaning of the alternatives |
|---|---|---|---|
| 2 | `centre`: ratio, hl2 | `centre`: ratio, hl2 (and single) | hl2 is the plan's VS-H control; "single", port B only, is one combined sum |
| 3, 4 | `nz_fallback`: zero, raw | the same | a missing previous band replaced by this bar's raw band (Kivanc's way) |
| 5 | `flip_band`: current, previous | `flip_band`: current, prev | the close tested against the previous bar's bands |
| 5 | `start_atr`: previous, current | `dir_atr`: prev, current | the direction released one bar earlier |
| 6 | `wma_na`: propagate, skip, fill | the same | a WMA over a missing value: missing, or the missing values skipped, or filled forward |
| 7 | `wma_weights`: reference, plain | `wma_weights`: ref, plain | weights (n − i) instead of (n − i) × n |
| 9 | `ties`: recent, oldest | the same | equal distances go to the older bar |
| 10 | `na_distance`: barrier, last | `na_dist`: barrier, last | missing distances sorted last |
| PREREG 15 | `ema_seed`: first, sma | the same | the EMA centre's seed |

Port B has ten more switches. They are misreadings for the spec's sharpness check, not readings of the script:
- `self_vote`, `sort`, `lab_before`, `knn_rule`, `lab_strict`, `tri_vote`, `circle_bar0`, `dir_up` and `loops`;
- `centre="single"`.

They are compared with port A's own test transcription of the same misreadings where it has one (section 3).

## 3. What was compared, and how

**The bars.**
- `tradeiq2_market.load(symbol, end="2026-11-13")`, whose end is exclusive, then `Context(mk).bars(tf)`. The last M1
  bar read is 2026-11-12 23:59. Nothing at or after 2026-11-13 00:00 UTC was loaded (PREREG 3.3): M1 bars, ticks and
  Binance klines alike.
- Gold from 2016-01-03 23:00 (its 2016 warm-up months), BTC from 2018-01-01 00:00. That gives 63,998 / 17,297 / 2,796
  gold bars and 77,495 / 19,390 / 3,233 BTC bars (1H / 4H / 1D), all complete.
- Volumes: gold's tick volume; BTC's Binance volume (`Context.volume`, the plan's) and its Exness tick volume
  (VS-T-TICK). That makes nine series.
- Study 4's own loader `load3` does not exist yet. PREREG 3.3 asks for the reconciliation of record to run on it, so
  this file switches to it then.

**What had to agree.**
- All 21 outputs on every bar of every series. Decimal numbers were compared by their 64 bits, so 0.0 and −0.0
  differ, with NaN on the same bars. Integers and yes/no flags were compared exactly. (The scratch comparisons also
  compared the bits of every NaN: they agree too on this machine. The test file leaves them out, because a NaN's bits
  are the platform's, and Pine has a single na.)
- This under the script's readings, and again under:
  - each alternative reading both ports have (hl2, raw, previous, current, skip, fill, plain, oldest, last);
  - each of the four other centres (SMA, EMA with both seeds, RMA, VWMA).
- The event tables of the spec's section 9: every flip (bar, new direction, the line's bits), every triangle and every
  circle. Port B's own table functions were compared with tables built from port A's arrays.
- The `dv` counts of section 6, recorded in the test as constants for both ports.
- The zero-volume windows, and where the centre is missing.
- A cut at 2021-01-01, which changes no earlier value in either port.

**Every input of both ports' own tests.**
- Each own test runs as written, while each of its calls to `vst` is also made in the other port, with the reading
  keywords mapped, and compared bit for bit.
- That is 821 calls in port A's 134 test cases and 465 in port B's 85.
- 345 more of port B's calls have no counterpart and are skipped: its misreading switches, colours that are integers,
  and k = n_ = 1.
- This covers every hand-made trap of both ports. Among them: exact ties in the sort, distances that tie at the 3rd
  and 4th place with different labels, a close between this bar's band and the previous bar's, a missing line inside
  the series after a zero-volume window, and the whipsaw that window causes.

**Synthetic bars in the test file.**
- 640 random series of seven kinds, with random inputs inside the script's bounds and random readings, many cut short.
  The kinds:
  - random walks with integer, decimal, heartbeat and spiky volumes on fine and coarse price grids;
  - trending, flat and gapped regimes with zero-volume windows;
  - port B's walk with flat stretches;
  - zero-volume windows with jumps;
  - staircases of flat runs;
  - a tie walk on a 0.5 grid;
  - gapped series with single bars without volume.
- 14 hand-made paths (table below), each under its own input sets, with every shared reading alone and all at once.
- Every combination of the eight readings (384, `wma_na` having three values) on five short paths.
- Every cut of five paths to 0-130 bars, under six input sets.
- Inputs at their bounds (k and n_ at 100, the trend lengths at 2 and 500, `len` 500, factors 0, −3 and 1e300, equal
  colours, the signals off).
- About 180 overflowing series (prices up to 1.7e308, volumes up to 1e300).
- Volumes scaled by 2 (exact), or replaced by another pattern.
- NaN or infinite volumes, which both ports refuse.

| Hand-made path | What it reaches |
|---|---|
| A flat market (open = high = low = close, constant volume) | true ranges of 0; every close exactly on its band (the strict tests of l.69-70, l.79 and l.81 decide); the price average equal to the line's average from bar 108 (l.95's strict `>`); ten distances of 0 in the sort |
| The same without volume | a centre that never exists, for the WMA, EMA and RMA centres |
| A staircase of flat runs | runs of equal line values and closes, exact distance ties |
| A tie walk on a 0.5 grid, volumes 1-3 | with length 1 and factor 0 the bands are the centre, which is the close to within one rounding |
| Gaps | jumps of 30 ATR, opens away from the previous close, single bars without volume |
| No volume at the start, at the end, throughout | the centre missing on bars 0-15; the last 25 bars; every bar |
| Zero-volume windows with jumps | the line missing inside the series, the 100-bar average blanked, the direction alternating with no price move (spec step 2) |
| Port B's whipsaw, port A's `na300` | the ports' own na-line paths |
| Port A's 12 hand bars, port B's trap 5 bars and flat jump | the ports' own hand-computed traps |

**In scratch, at the reconciliation** (not part of the test file, synthetic only):
- 16,300 more random cases of the same kinds;
- 17,664 hand-path × reading combinations: every combination of the nine readings (768; the EMA seed only with the
  EMA centre) on 13 hand paths and their input sets;
- 3,406 short series and 368 overflowing cases.

All of these agreed once the mismatch of section 5 was fixed.

**Port B's misreadings against port A's transcription.**
- Port A's own tests hold a second, plain-Python transcription of the script (`PineScript`). It models six of port
  B's misreadings independently:
  - the one combined sum of trap 2;
  - the current bar left out of the vote (trap 8);
  - the label with ≥;
  - a 0.5 threshold on the vote (trap 12);
  - the previous bar's vote for a triangle (trap 16);
  - na labels before bar 0 (trap 11).
- They agree bit for bit with port B's switches on six series under four input sets each. So the counts section 4
  gives for those misreadings do not rest on one engineer's code.

**Is the test sharp?** Port B was misread on purpose, one misreading at a time. Each was a text change to a scratch
copy that keeps its signature. The reconciliation file's synthetic tests were run against each copy. "On the real
bars" means the alternative changes some output on some real series, so the real-bar comparison would fail too (the
counts are in section 4).

| Misreading planted in port B | Fails on the real bars? | Fails on the synthetic, hand-made and replayed inputs? (tests failed of 275) |
|---|---|---|
| WMA weights (n − i) (trap 7) | yes (last bits) | yes (243) |
| ties oldest-first (trap 9) | yes | yes (253) |
| an unstable sort (trap 9) | yes (a few `nb3` values) | yes (117) |
| the current bar left out of the vote (trap 8) | yes | yes (261) |
| "na skipped" in the line's average (trap 6) | yes (bars 107-110) | yes (211) |
| "fill" read as "skip" (trap 6) | no: the line is never missing inside these series | yes (16) |
| the direction against the previous bands (trap 5) | no: no close lies between the two bands | yes (111) |
| this bar's ATR tested for na instead of the previous bar's (trap 5) | yes (the warm-up) | yes (234) |
| the raw-band fallback (traps 3-4) | yes (bars 0-8) | yes (257) |
| missing distances sorted last (trap 10) | yes (bar 9) | yes (203) |
| the label with ≥ (section 9) | no: price never equals the line's average | yes (35) |
| a 0.5 threshold on the vote (trap 12) | yes | yes (222) |
| the previous bar's vote for a triangle (trap 16) | yes (gold 1H, BTC 1H and 4H) | yes (120) |
| the sign flipped (trap 1) | yes | yes (261) |
| one combined sum for the centre (trap 2) | yes (last bits) | yes (239) |
| hl2 for the centre (trap 2) | yes | yes (257) |
| a circle on bar 0 (trap 18) | no: k = 3 has no vote on bar 0 | yes (62) |
| the EMA centre seeded with an SMA | no: the script's centre is a WMA | yes (26) |
| the restart after an overflow (the mismatch, undone) | no | yes (5) |
| a string taken for an integer (the refusal, undone) | no | yes (2) |
| na labels before bar 0 (trap 11) | no | **no** (275 pass): it can change nothing, whatever the inputs (port B's proof, trap 11 of its docstring) |

**Running it.** All three test files pass together: 514 tests (134 of port A's, 87 of port B's, 293 of the
reconciliation) in about 7 minutes (415 s), at a peak of 1.5 GB of memory, through the study's `heavy.sh` lock.
The reconciliation alone takes about 4.5 minutes. Most of that is port B, plain Python, on the real bars under
14 readings and centres.

## 4. The readings, with what each alternative changes on `dv`

The counts are on the `dv` bars (section 6) of the study's bars, port A and port B being identical.

- Each cell lists gold 1H / 4H / 1D, then BTC 1H / 4H / 1D with the Binance volume. Where the tick volume differs, its
  three follow in brackets.
- "Signals not shared" counts the bars on which a signal of one reading is not a signal of the other.
- Counts only: never a profit or a loss.

| # | Item (lines) | Reading used | Evidence | The alternative, and what it changes on `dv` |
|---|---|---|---|---|
| 1 | Sign (l.76-83; trap 1) | −1 = up, the line on the lower band | `ta.supertrend`'s convention; the script's buy triangle requires a direction of −1 (l.180) | +1 = up (port B's `dir_up`): every direction value is negated, and no event changes. The rule code converts it, never the port |
| 2 | The centre (l.56-61; trap 2) | Two weighted averages, each finished, then divided; the close, not hl2 | As written (l.59): the WMA of close × volume over `len` bars, divided by the WMA of the volume over `len` bars | One combined sum Σw·cv / Σw·v: the last bits of the centre on 12,933 / 3,529 / 559 and 17,994 / 4,509 / 732 bars (the line's on 12,667 / 3,169 / 591 and 17,751 / 4,134 / 571). No direction, label, colour or signal moves. hl2 (VS-H, a control and no reading): flips not shared 772 / 242 / 51 and 1,016 / 302 / 60, triangles not shared 171 / 57 / 12 and 232 / 75 / 15 |
| 3 | Warm-up bands (l.66-70; traps 3-4) | `nz` falls back to 0.0, so the exported warm-up is lo 0.0, hi 0.0 / missing, line 0.0 / missing | Pine's one-argument `nz` gives 0 | The raw band (Kivanc's two-argument fallback), the same as starting the bands at na: only bars 0-8 change. Nothing on `dv` |
| 4 | The flip's bands (l.79, l.81; trap 5) | This bar's final bands | As written: l.79 tests the close against `upperBand` after l.70 has reassigned it | The previous bar's bands: nothing changes on any series, any bar. No close lies between its bar's band and the previous bar's on the branch the direction tests (asserted on `dv`) |
| 5 | When the direction starts (l.76; trap 5) | +1 while the previous bar's ATR is missing (bars 0-9) | As written: the previous bar's ATR tested for na | This bar's ATR tested instead: a first flip on bar 9; the line differs until bar 111-135 at the latest; nothing on `dv` |
| 6 | The line's average over 0.0 then missing values (l.88; trap 6) | The reference arithmetic: missing while any of its 100 values is | TradingView's reference `pine_wma`; PREREG reading 18 ("the reference WMA") | "Skip" (TradingView's remark that missing values are "ignored") or "fill" (PineTS's account of the native function): the average of bar 107, and so the votes of bars 107-110, change. Nothing from bar 111, nothing on `dv`. The line is never missing inside these series (section 6), so "skip" and "fill" are the same here |
| 7 | WMA arithmetic (l.59, 87-88; trap 7) | Weights (n − i) × n, newest first, the sum then one division | `pine_wma`; study 1's `tradeiq_ind.wma` bit for bit | Weights (n − i): the same average in exact arithmetic. The last bits change on up to 30,292 / 8,195 / 1,335 and 44,294 / 11,129 / 1,843 bars (the line's average), but no direction, label, colour or signal |
| 8 | The vote includes the current bar (l.93-96, 141-142; trap 8) | Yes: lag 0 at distance 0, a weight of a million | As written: slot 0 of the window holds the current line value (l.94 with i = 0), and the query is the line itself (l.141-142) | The current bar left out (a "true" prediction): the colour changes on 1,116 / 265 / 36 and 1,445 / 328 / 53 bars, triangles not shared 2 / 2 / 0 and 3 / 1 / 0, circles not shared 1,075 / 258 / 36 and 1,401 / 321 / 52 |
| 9 | **The tie order (l.116-125; trap 9)** | **Stable: equal distances keep the more recent bar first** | The bubble sort swaps only on a strict `>`; PREREG reading 18 | **Oldest first: the colour changes on 759 / 210 / 32 and 1,040 / 172 / 26 bars (1,076 / 207 / 23), 1.1-2.2% of them; triangles not shared 8 / 1 / 0 and 17 / 1 / 0 (11 / 3 / 0); circles not shared 302 / 91 / 10 and 392 / 65 / 12 (396 / 79 / 15).** The line is not touched. An unstable (selection) sort changes `nb3` on 7 / 1 / 0 and 7 / 0 / 0 bars (11 / 1 / 0) and nothing else. The 3rd and 4th distances tie on 56-58% of the `dv` bars of every series (section 6) |
| 10 | Missing distances (l.118; trap 10) | No swap with a missing distance: it never moves and nothing passes it | A comparison with na is false | Missing distances sorted last (NumPy's way): only `nb2` / `nb3` of bar 9 change. Nothing on `dv` |
| 11 | Labels before bar 0 (l.95; trap 11) | 0 (the comparison with na is false) | As written | na: nothing changes, on any input. Such a label belongs to a missing line value, whose missing distance makes the vote missing wherever it is read (port B's proof; both ports' tests). The spec's "it matters only with other inputs" does not hold |
| 12 | The colour needs an exact vote (l.146; trap 12) | `knn == 1` bullish, `knn == 0` bearish, else neutral | As written | A 0.5 threshold: the colour changes on 1,105 / 271 / 36 and 1,478 / 324 / 52 bars (1,471 / 333 / 59), triangles not shared 26 / 6 / 0 and 32 / 4 / 0 (35 / 4 / 0). A mixed vote never comes within 9.0e-11 of 0 or 1 on `dv` (section 6), so exact equality means "the three labels agree" |
| 13 | Colours as state (l.146, 178-179; trap 13) | The colour state; the three default colours differ | Only equality of the inputs matters | Equal colours would change the circles' logic; not at the defaults. Nothing |
| 14 | The vote's window (l.25; trap 14) | n = max(k, n_) = 10 | As written | None at the defaults. k = n_ = 1 is row 22 |
| 15 | The vote's arithmetic (l.127-137; trap 15) | w = 1 / (d + 1e-6), the sums in sorted order, one division | As written | None |
| 16 | A triangle reads its own bar's vote (l.180-181; trap 16) | The flip bar's vote | As written | The previous bar's vote: triangles not shared 2 / 0 / 0 and 6 / 0 / 0 (6 / 1 / 0) |
| 17 | The cloud (l.152-174; trap 17) | Display only, not ported | Nothing reads it | None |
| 18 | Bar 0 (l.178-181; trap 18) | No circle and no triangle: the previous bar's colour and direction are missing, and comparisons with na are false | Pine v6's rules | IEEE's `!=` with na (true): a circle on bar 0, only with k = 1. Nothing |
| 19 | The volume (data; trap 19) | Gold tick volume; BTC Binance; BTC tick as a sensitivity | PREREG 2.3 and reading 8 | BTC tick against Binance: flips common to both 821 of 941 / 923 (1H), 218 of 247 / 247 (4H), 33 of 39 / 37 (1D); triangles common 130 of 158 / 155, 43 of 51 / 53, 6 of 8 / 6 |
| 20 | The label's comparison (l.95) | Strict `>` | As written | `>=`: nothing. Price never equals the line's average on `dv`; the nearest is 7.2e-4 USD (BTC 1H) |
| 21 | The EMA centre's seed (l.58; PREREG reading 15) | The first value | Study 2's PREREG 5, study 4's reading 15 | An SMA seed: nothing from bar 273 on any series, nothing on `dv`. The script's own centre is a WMA, which has no seed |
| 22 | Pine's loops (l.110, 116-117, 130) | A `for` loop whose end is below its start counts down (TradingView's v6 manual, "Loops") | Found while porting (both ports) | With n ≥ 2 every loop counts up, so nothing changes at the defaults. With k = n_ = 1, l.117 runs once on a one-element array and reads past its end: the script stops on bar 0. Both ports refuse it (port A ValueError, port B the script's runtime error); a port that read the loop as empty would give the bar's own label as the vote |
| 23 | **A missing value made by the arithmetic inside `ta.ema` / `ta.rma` / `ta.atr` (l.58, 60, 63)** | **Carried on, as study 1's verified helpers do** | Spec section 3 (the built-ins are study 1's helpers); PREREG 5.6; PPST's reconciliation made the same choice for its ATR | **The reference code's restart (`na(sum[1])`): nothing.** It needs close × volume or a true range beyond 1.8e308 with `len` = 1 (the mismatch of section 5) |
| 24 | Where the history starts | Each data start: gold 2016-01-03, BTC 2018-01-01 | Spec section 4; PREREG 5.6 | A chart starting 182 days after the data start, or on 2019-01-01, gives the same bits on every `dv` bar of all nine series: the ATR's seed and the ratchets are forgotten exactly. Starting on 2020-07-01 changes values, never an event, on 1D only: 231 gold bars, to 2021-11-24, and 178 BTC bars (186 with tick volume), to 2021-07-18. Starting on 2020-12-01, which leaves fewer than W = 117 bars before `dv` on 1D, also changes values on 4H (229 gold bars to 2021-02-24, 189 BTC bars to 2021-02-04) and on gold 1D (370 bars, to 2022-07-24). On BTC 1D it changes the direction, the label or the colour on 80 bars, to 2021-03-22, and one signal |

**How close the data come to the exact tests** (`dv`; the asserted bounds are in the test file):
- No close ever equals a band.
- No close comes nearer to either band than 3.0e-4 USD (gold 1H, 6.4e-8 of the price). That is more than a hundred
  million times the rounding of a double.
- Price never equals the line's average; the nearest gap is 7.2e-4 USD (BTC 1H, Binance).
- A mixed vote never comes within 9.0e-11 of 0 or 1 (BTC 4H, Binance), against rounding near 1e-16.

So no order of the float operations, here or in TradingView's native code, could move a flip, a label or a colour. The
plain WMA weights and the combined-sum centre show it in practice: they change tens of thousands of last bits and no
event.

## 5. Mismatches found, and how each was resolved

**One mismatch: an overflow inside `ta.ema` / `ta.rma` (l.58, l.60, and the ATR of l.63).**

- **What happens.**
  - With `len` = 1, the averages' update `alpha × x + (1 − alpha) × previous` has alpha = 1.
  - Once an average has overflowed to infinity, the next update is 1 × x + 0 × ∞, and 0 × ∞ is NaN, Pine's na.
- **Port A** uses study 1's verified `tradeiq_ind.ema`, `rma` and `atr`. They are seeded once, so the NaN is carried
  on.
- **Port B** transcribed TradingView's reference `pine_ema` / `pine_rma` literally. They branch on `na(sum[1])`, so
  port B restarted the average there: from the source (the EMA) or from a new SMA seed (the RMA).
- On close 1e150 × volume 1e300 (∞ on every bar), with the RMA centre and `len` = 1, port B's centre alternated
  ∞ / NaN and port A's stayed NaN from bar 1.
- **Who was right.** The script cannot settle it: its lines just call the built-ins, and what TradingView's native
  code does after an overflow is not documented. The spec does settle it:
  - section 3 defines the built-ins as study 1's helpers ("It equals study 1's `tradeiq_ind.atr`");
  - PREREG 5.6 has port A reuse them;
  - port B's own tests claim bit-equality with them (`test_call_sites_equal_study1_helpers`), which the overflow
    broke;
  - PPST's reconciliation met the same choice in its ATR and kept study 1's behaviour.

  So port B was wrong against the shared definition.
- **The fix.** Port B's `Ema` and `Rma` now carry an na on once they have their first value. Its `Atr` uses that `Rma`.
- **How it was found.** By probing magnitudes near the largest double in scratch. Before the fix, 14 of 224 overflowing
  cases differed: EMA and RMA centres, and two through the ATR, with true ranges beyond 1.8e308. After it, none.
- **The tests.**
  - The reconciliation has the hand-computed case (`test_mismatch_an_overflows_na_inside_ta_ema_and_ta_rma`). It also
    writes out the restarting reading and compares 180 random overflowing series.
  - Port B's own tests gained the same cases (`test_an_overflows_na_is_carried_on_as_study1_does`).
- **Effect on the study: none.** Gold's and BTC's close × volume stay below 1e12, against the 1.8e308 needed.

**Aligned at the reconciliation (not value mismatches).**
1. **Port B took a string for an integer.** Its input check converted with `float(x)`, so `k="3"` (and `Decimal`
   values) were accepted, while port A refuses them.
   - Pine's `input.int` never yields a string.
   - Port B now asks for a real number (`numbers.Real`), as port A does, for the integer inputs and the factor. So both
     accept fractions and refuse strings and `Decimal` alike (tested).
2. **Port A's third reading of trap 6, "fill", had no counterpart.** Port B's `Wma` call site gained it:
   - it is missing on an execution whose value is missing;
   - otherwise the window is the last `length` executions, each missing value replaced by the last value before it,
     once `length` values have been seen.

   It was written from port A's docstring's definition (PineTS's account), as a call site, not from port A's numpy
   code. It agrees bit for bit with port A on every series with a missing line inside it. On the real bars it equals
   "skip".
3. **Port B's hl2 centre, the plan's VS-H control, had no counterpart.** Port A gained `centre="hl2"`.
   - The centre becomes (high + low) / 2, and every other line runs unchanged. So l.63-83 become TradingView's
     reference `ta.supertrend(3, 10)`, and the labels, the vote and the signals run on that line.
   - `wcv` and `wv` stay the script's averages; without a volume they are NaN.
   - PREREG 5.6 requires the ports to be reconciled with "VST's centre source"; now they are, bit for bit, on all
     nine real series.
   - **A third opinion.** On these bars, study 4's Supertrend port (Kivanc's script, `tradeiq3_ind_st`, reconciled on
     its own) gives VS-H's direction, in the opposite sign, on every bar of all six series when run with its
     `ta.supertrend`-like readings (the zero fallback, the ratchet with >=, the flip against this bar's band, a down
     start). It also gives VS-H's bands and line bit for bit from bar 10.
     - As written, its bands are the same from bar 10, and its direction differs only before its first flip (bars
       13-31).
     - The two direction rules are not the same algorithm. They agree here because no close lies where they part.
     - The test asserts it (`test_real_bars_third_opinion_vs_h_is_study_4s_supertrend`).

**No other mismatch.**
- Apart from the overflowing cases, everything agreed bit for bit the first time it was run: the 6,300 random cases
  run before the fix, and every real-bar series, reading and own-test input, first run after it (the fix cannot
  change a value there).
- None of the arithmetic needed aligning. Both ports follow the script's order of operations and TradingView's
  reference code for the WMA, SMA, EMA, RMA, VWMA and ATR.

**Differences that are not mismatches** (outside the shared contract; tested in `test_what_only_one_port_accepts`):
- **Colours.** Port B compares colours of any kind; port A asks for colour names (strings). With distinct colours the
  two agree.
- **Negative volumes.** Port A refuses them; port B computes with them. No market has one.
- **k = n_ = 1.** Both stop: port A with ValueError up front, port B with the script's runtime error on bar 0. On an
  empty series port B returns empty arrays, since nothing runs.
- **A numpy string for a reading.** Port A takes it; port B asks for a Python string.
- **Port B's extras.** Its misreading switches (section 2) and its event-table functions.

**Corrections to the ports' own notes.**
- **Port B's finding 4 does not hold.** It said port A's docstring gives, for `len` = 2, the line's average from bar
  F + 99 and the vote from bar F + k − 1. Port A's docstring gives both rules for `len` ≥ 3 and adds that for `len`
  ≤ 2 they start at bars 99 and k − 1. That is port B's own rule. Both ports' general first-value tests agree, and the
  reconciliation compares them bit for bit.
- **Port A's tie shares.** It measured the 3rd / 4th tie on about two bars in three of a random walk. On the real bars
  it is 56-58% (section 6). The spec's synthetic 60% is closer to that.
- **The tie order's effect.** Port A measured 1.7-4.2% of random-walk bars, and the spec 1.4-2.6%. On the real bars it
  changes the colour on 1.1-2.2% of the `dv` bars (row 9 of section 4).
- **Port B's docstring** counted bars "that open on or after 2021-01-01 and close by 2026-11-13". That is the same set
  of bars as the harness's decision bars used here (closing after 2021-01-01 00:00, filled before 2026-11-13 00:00),
  and its event counts are the same as section 6's.

## 6. Event counts per symbol and timeframe on `dv` (2021-01-01 to 2026-11-13)

**The data.**
- The study's bars; values from port A and port B, which are identical.
- `dv` is PREREG 3.1's window. A bar counts when it closes after 2021-01-01 00:00 UTC and its fill comes before
  2026-11-13 00:00. The fill is the first M1 bar at or after the bar's close. That is the harness's rule for decision
  bars.
- A bar counts in the year its period ends in (its close minus one second); 2026 ends on 13 November. The window is
  2,142 days, 5.86 years.
- Counts only: no rule was run and no profit or loss was computed.
- These counts are information. The video's own figures for BTC 4H (claim 58 of the plan) are graded on `cw`, with the
  exam (PREREG 3.4), not here.

**The columns.**
- **Flips:** the line turning up / down (the VS-F events).
- **Triangles:** buy / sell, the video's signal and the VS-T events.
- **Per flip:** triangles ÷ flips.
- **Circles:** bullish / bearish colour starts (VS-C).
- **Colour:** the shares of the `dv` bars that are bullish, bearish and neutral.
- **Tie:** the share of bars whose 3rd and 4th distances tie.
- **VS-G:** flips whose own bar's label agrees (up with label 1, down with label 0), without the vote.

| Series | Bars (all) | `dv` bars | Flips (up / down) | Flips a year | Triangles (buy / sell) | Triangles a year | Per flip | Circles (bull / bear) | Circles a year | Colour (bull / bear / neutral) | Tie | VS-G (up / down) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold 1H | 63,998 | 34,626 | 359 / 360 | 122.6 | 66 / 55 | 20.6 | 0.168 | 263 / 264 | 89.9 | 50.7% / 46.1% / 3.2% | 56.8% | 81 / 66 |
| Gold 4H | 17,297 | 9,368 | 95 / 96 | 32.6 | 17 / 18 | 6.0 | 0.183 | 64 / 63 | 21.7 | 51.4% / 45.7% / 2.9% | 55.7% | 20 / 21 |
| Gold 1D | 2,796 | 1,512 | 12 / 12 | 4.1 | 2 / 3 | 0.9 | 0.208 | 9 / 9 | 3.1 | 58.0% / 39.6% / 2.4% | 57.9% | 2 / 3 |
| BTC 1H, Binance | 77,495 | 51,235 | 470 / 471 | 160.5 | 81 / 77 | 26.9 | 0.168 | 347 / 347 | 118.3 | 48.4% / 48.7% / 2.9% | 56.9% | 99 / 91 |
| BTC 1H, tick | 77,495 | 51,235 | 461 / 462 | 157.4 | 82 / 73 | 26.4 | 0.168 | 343 / 347 | 117.7 | 48.2% / 48.9% / 2.9% | 57.0% | 100 / 90 |
| BTC 4H, Binance | 19,390 | 12,815 | 123 / 124 | 42.1 | 26 / 25 | 8.7 | 0.206 | 80 / 77 | 26.8 | 47.8% / 49.7% / 2.5% | 56.3% | 28 / 27 |
| BTC 4H, tick | 19,390 | 12,815 | 123 / 124 | 42.1 | 26 / 27 | 9.0 | 0.215 | 79 / 79 | 26.9 | 48.7% / 48.7% / 2.6% | 56.7% | 29 / 28 |
| BTC 1D, Binance | 3,233 | 2,136 | 19 / 20 | 6.7 | 3 / 5 | 1.4 | 0.205 | 12 / 14 | 4.4 | 52.2% / 45.4% / 2.4% | 55.9% | 3 / 5 |
| BTC 1D, tick | 3,233 | 2,136 | 18 / 19 | 6.3 | 3 / 3 | 1.0 | 0.162 | 14 / 15 | 4.9 | 52.6% / 44.6% / 2.8% | 57.7% | 3 / 3 |

**The triangles per year** (buy / sell; the 2026 column ends on 13 November):

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | All |
|---|---|---|---|---|---|---|---|
| Gold 1H | 8 / 10 | 10 / 6 | 11 / 11 | 11 / 8 | 19 / 9 | 7 / 11 | 66 / 55 |
| Gold 4H | 4 / 5 | 4 / 4 | 3 / 2 | 3 / 2 | 3 / 1 | 0 / 4 | 17 / 18 |
| Gold 1D | 0 / 2 | 0 / 1 | 1 / 0 | 0 / 0 | 1 / 0 | 0 / 0 | 2 / 3 |
| BTC 1H, Binance | 11 / 6 | 12 / 15 | 11 / 15 | 22 / 16 | 14 / 16 | 11 / 9 | 81 / 77 |
| BTC 1H, tick | 10 / 6 | 11 / 16 | 12 / 12 | 22 / 16 | 15 / 16 | 12 / 7 | 82 / 73 |
| BTC 4H, Binance | 4 / 1 | 4 / 7 | 4 / 2 | 6 / 3 | 3 / 5 | 5 / 7 | 26 / 25 |
| BTC 4H, tick | 4 / 1 | 4 / 7 | 4 / 3 | 6 / 3 | 3 / 6 | 5 / 7 | 26 / 27 |
| BTC 1D, Binance | 1 / 0 | 0 / 4 | 1 / 0 | 1 / 0 | 0 / 0 | 0 / 1 | 3 / 5 |
| BTC 1D, tick | 1 / 0 | 0 / 2 | 1 / 0 | 1 / 0 | 0 / 0 | 0 / 1 | 3 / 3 |

**The flips per year** (up / down):

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | All |
|---|---|---|---|---|---|---|---|
| Gold 1H | 56 / 56 | 64 / 64 | 62 / 63 | 62 / 61 | 60 / 61 | 55 / 55 | 359 / 360 |
| Gold 4H | 17 / 17 | 21 / 21 | 14 / 14 | 15 / 16 | 16 / 16 | 12 / 12 | 95 / 96 |
| Gold 1D | 4 / 4 | 3 / 2 | 2 / 2 | 0 / 1 | 2 / 1 | 1 / 2 | 12 / 12 |
| BTC 1H, Binance | 68 / 69 | 84 / 84 | 79 / 78 | 87 / 87 | 87 / 88 | 65 / 65 | 470 / 471 |
| BTC 1H, tick | 67 / 68 | 80 / 80 | 77 / 76 | 85 / 85 | 88 / 89 | 64 / 64 | 461 / 462 |
| BTC 4H, Binance | 17 / 18 | 21 / 21 | 19 / 19 | 23 / 23 | 22 / 21 | 21 / 22 | 123 / 124 |
| BTC 4H, tick | 17 / 18 | 21 / 21 | 20 / 20 | 22 / 22 | 22 / 21 | 21 / 22 | 123 / 124 |
| BTC 1D, Binance | 2 / 3 | 5 / 5 | 4 / 3 | 3 / 3 | 2 / 3 | 3 / 3 | 19 / 20 |
| BTC 1D, tick | 2 / 3 | 4 / 4 | 4 / 3 | 3 / 3 | 2 / 3 | 3 / 3 | 18 / 19 |

**The circles per year** (bullish / bearish):

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | All |
|---|---|---|---|---|---|---|---|
| Gold 1H | 40 / 43 | 57 / 54 | 43 / 46 | 46 / 46 | 37 / 36 | 40 / 39 | 263 / 264 |
| Gold 4H | 10 / 9 | 15 / 14 | 10 / 9 | 9 / 11 | 13 / 11 | 7 / 9 | 64 / 63 |
| Gold 1D | 2 / 2 | 3 / 2 | 2 / 2 | 0 / 1 | 1 / 0 | 1 / 2 | 9 / 9 |
| BTC 1H, Binance | 54 / 54 | 64 / 70 | 58 / 58 | 59 / 53 | 64 / 63 | 48 / 49 | 347 / 347 |
| BTC 1H, tick | 58 / 55 | 58 / 64 | 58 / 56 | 59 / 55 | 62 / 65 | 48 / 52 | 343 / 347 |
| BTC 4H, Binance | 12 / 13 | 12 / 11 | 17 / 16 | 15 / 14 | 13 / 13 | 11 / 10 | 80 / 77 |
| BTC 4H, tick | 12 / 14 | 12 / 12 | 17 / 17 | 14 / 13 | 13 / 13 | 11 / 10 | 79 / 79 |
| BTC 1D, Binance | 1 / 2 | 1 / 1 | 3 / 3 | 2 / 2 | 3 / 4 | 2 / 2 | 12 / 14 |
| BTC 1D, tick | 1 / 2 | 2 / 2 | 3 / 2 | 4 / 4 | 2 / 3 | 2 / 2 | 14 / 15 |

**The VS-H control** (the same pipeline on hl2; it reads no volume, so BTC's two volumes give the same events). It is
listed for the reader of VS-H's rows; it is not the script.

| Series | Flips (up / down) | Triangles (buy / sell) | Triangles a year | Circles (bull / bear) |
|---|---|---|---|---|
| Gold 1H | 429 / 430 | 89 / 83 | 29.3 | 288 / 280 |
| Gold 4H | 119 / 120 | 33 / 23 | 9.5 | 69 / 73 |
| Gold 1D | 19 / 20 | 8 / 5 | 2.2 | 7 / 7 |
| BTC 1H | 574 / 575 | 121 / 113 | 39.9 | 360 / 371 |
| BTC 4H | 147 / 148 | 30 / 34 | 10.9 | 98 / 97 |
| BTC 1D | 27 / 28 | 6 / 7 | 2.2 | 14 / 17 |

- **Every triangle is a VS-G event** on every series, because the vote includes the bar's own label. VS-G adds 26 /
  6 / 0 gold flips and 32 / 4 / 0 BTC flips (Binance) that the vote rejects.
- **1D is thin.** Gold has 5 triangles in almost six years and BTC 8 (Binance), against the plan's minimum of 15
  trades over `dv` on 1D (PREREG reading 11). Gold 4H has 35 (17 of them buys) and BTC 4H 51. The video expects about
  five signals a year per market; 4H gives 6.0 (gold) and 8.7 (BTC).
- **The 3rd and 4th distances tie on 56-58% of the bars** of every series, as the spec found on synthetic walks: the
  bands hold one value for several bars. That is why the tie order (section 4, row 9) is load-bearing.
- **Zero volume.**
  - Gold's tick volume, BTC's tick volume and BTC's 4H and 1D Binance volume have no window of ten bars without
    volume.
  - BTC's 1H Binance volume has three, all before `dv`. The bar open times (UTC) are:
    - 2018-02-08 01:00 to 2018-02-09 08:00 (32 hours);
    - 2018-06-26 02:00 to 11:00 (10 hours);
    - 2019-05-15 03:00 to 12:00 (10 hours).
  - So the centre is missing on 25 bars there (909-931, 4201, 11949). The bands held, the line was never missing, and
    the vote existed on every bar from 11, in both ports (asserted).

## 7. What may still differ from TradingView

1. **BTC's volume.** TradingView on BTCUSDm uses Exness's tick volume. The plan's Binance volume gives other centres by
   design. Section 4, row 19 counts the difference.
2. **The bars themselves.**
   - TradingView's Exness charts are assumed to show the bid, as the plan does.
   - Our bars are built from Exness's tick archive on UTC boundaries, a short UTC day merged into the next.
   - TradingView's 4H and 1D bars for a broker symbol may follow the broker's session instead, and its feed may differ
     tick by tick. So a flip or a triangle can fall on another bar than on a TradingView chart, most likely on 4H and
     1D.
3. **The native arithmetic.** `ta.wma`, `ta.atr` and the others are native code on TradingView; the ports follow
   TradingView's published reference code. Any difference would be in the last bits, and section 4 shows that the data
   never come within rounding of a test. The exact-equality branch of l.78 compares stored values, so it does not
   depend on arithmetic, and the distance ties come from identical line values, which are identical under any
   arithmetic.
4. **A missing value inside the line's average** (row 6). TradingView's native `ta.wma` may treat it as "skip" or
   "fill" do. On these bars the line is never missing after bar 8, so this changes only the average of bar 107 and the
   votes of bars 107-110.
5. **The history start.** TradingView's warm-up artefacts sit at the chart's first bar, ours at the data start. It
   is forgotten in time: a chart starting two years before `dv` gives the same bits on every `dv` bar (section 4,
   row 24).
6. **The live bar.** TradingView recomputes the forming bar on every tick, so a triangle, and its alert, can appear and
   vanish before the close. Closed bars never change.
7. **The version.** The owner's file is a later revision of the 2023 script (it carries the cloud). Nothing that
   computes reads the cloud.
8. **Overflowing values** (no market reaches them). The ports carry an overflow's na on where the reference code would
   restart the average (row 23).

## 8. Readings that add to the plan (proposed entries for `DEVIATIONS.md`)

These are written before any VST result exists.

1. **BTC 1H Binance volume: three zero-volume runs, not one.**
   - **What.** PREREG 2.3 and 3.5 Part 3 expect one run of ten or more hours without volume on BTC 1H, the 32 hours
     from 2018-02-08. There are three:
     - 2018-02-08 01:00 to 2018-02-09 08:00;
     - 2018-06-26 02:00 to 11:00;
     - 2019-05-15 03:00 to 12:00 (bar open times, UTC; section 6).
   - **Why it matters.** Under 3.5 Part 3, a run inside a window's assertion span makes the series "not examinable
     (data)" on that window.
     - BTC's 1H VST span for `e0` starts at about 2018-03-27, so the 2018-06-26 run lies inside it.
     - The span for `e1` starts 117 hours before 2018-11-13, so the 2019-05-15 run lies inside it. `e1` is BTC's only
       required exam.
     - None is inside `d`, `v` or `dv`, so the ranking is unaffected.
     - Each of the two later runs makes the centre missing on one bar (4201 and 11949). The line was never missing,
       and nothing else in the script reads the volume.
   - **What to decide before `grid`.** Whether BTC 1H's VST rows are "not examinable (data)" on `e0` and `e1`, as 3.5
     Part 3 reads, or whether a run that leaves the line intact is treated as a warm-up event with a merge check.
     Either way, `DATA.md` should list all three runs.
   - **Affects:** BTC 1H VST rows that read the Binance volume; the tick volume has no run. The other series that read
     volume (RMI's and AT's MFI, PS, VOL) have windows of 14 or 20 bars, which neither 10-hour run fills; the 32-hour
     run is the one the plan already expects.
2. **VST: an overflow's na inside `ta.ema` / `ta.rma` / `ta.atr` is carried on.**
   - **What.** Spec section 3 defines the built-ins as study 1's helpers but does not say what happens to an na the
     arithmetic makes. Both ports now carry it on, as study 1 does. TradingView's reference code would restart the
     average.
   - **Why.** This was the reconciliation's one mismatch (section 5). It is the same choice as PPST's reconciliation
     made.
   - **Affects:** nothing on the study's bars; only values beyond 1.8e308.
3. **VST: k = n_ = 1 is a runtime error.**
   - **What.** The script's inputs allow k = 1 and n_ = 1, but with both at 1 the inner sort loop (l.117) runs from 0
     to −1, which Pine counts down, and l.118 reads past a one-element array: the script stops on its first bar. Both
     ports refuse it.
   - **Affects:** no row (every row uses k = 3, n_ = 10).
4. **VS-H: the hl2 centre of the VST ports.**
   - **What.** PREREG 5.6 places `ta.supertrend` (for ST-PINE and VS-H) in `tradeiq3_ind_common.py`. Both VST ports now
     compute VS-H directly, as `centre="hl2"`: l.63-83 with the centre (high + low) / 2 are `ta.supertrend(3, 10)`,
     and the vote and signals follow unchanged. The two agree bit for bit on all nine real series.
   - **Proposed.** VS-H rows read the VST port with `centre="hl2"`. A common `ta.supertrend`, when written, is tested
     against it bit for bit.
   - **Affects:** the six VS-H rows; nothing else.

## 9. Reconciliation of record (load3)

Written 29 Nov 2026, after the plan's freeze and before any rule of study 4 was run. This is the reconciliation the
plan requires on the shim's bars (PREREG 3.3, 5.6). Sections 1-8 above describe the draft reconciliation on study 2's
loader bars and stay as written. Everything below is about indicator values and event counts: no VST rule was run and
no profit or loss was computed. Every count below comes from `dv`. A check that reads the whole span, the bars before
2021-01-01 included, is reported as passed or failed only: no value, count or date of those bars is given here, in
the tests or in their output.

**What changed in the tests.**
- **The bars come from the shim.** The real-bar fixtures of the reconciliation (`tests/test_tradeiq3_ind_vst.py`) and
  of port B's own tests (`tests/test_tradeiq3_ind_vst_b.py`) load each market with
  `tradeiq3_market.load3(symbol, end="2026-11-13")`, then take `Context3(mk).bars(tf)`.
  - `load3` reads each market from its data start (`DATA_START`, its store's first month; PREREG 2.1, 5.6).
  - The end is exclusive. It is `load3`'s own default before both freezes, written out so that the tests read the
    same bars after the freezes. The last M1 bar read ends by 2026-11-13 00:00 UTC.
  - Study 2's `load`, `data_start` and `Context` are no longer called. `tests/test_tradeiq3_static.py` finds nothing
    in the three files and tolerates no draft load for `vst`.
  - Port A's own tests (`tests/test_tradeiq3_ind_vst_a.py`) read synthetic bars only. They are unchanged.
- **The volumes are the ones `Context3` serves.**
  - Every market's tick volume (`Context3.volume(tf, source="tick")`).
  - BTC's Binance BTCUSDT volume, the plan's (`Context3.volume(tf)`). It comes from the 1h klines that `load3` sets on
    the market (PREREG 2.3). BTC's tick volume is VS-T-TICK's.
  - The test checks that `load3` set BTC's klines, with the plan's `last_day`, and no other market's.
- **Four more series:** the 4H bars of EURUSDm, GBPUSDm, USDJPYm and USTECm, with their tick volume (PREREG 5.6, 6.11).
- **A failure prints no value.**
  - Each real-bar check reports pass or fail (`check`). A failure names the series, the reading and the keys that
    differ, or the `dv` counts at stake.
  - An error raised on the real bars, by a port, by the Supertrend port or by the shim, is reported by its type only.
  - A plain `assert` on an expression holding arrays would let pytest print them, from the data start.
- **No constant about the bars before 2021 is asserted any more.**
  - The draft tests recorded some facts of the whole span: each series' bar count from the data start, the dates of
    BTC 1H's zero-volume runs, the warm-up bars from which some readings stop changing a value, and a bound on where
    the Supertrend port as written parts from VS-H. Those facts stay in sections 1-8, in port B's docstring and in the
    tests as committed (14e705a), as written (PREREG 11, item 9). Nothing is hidden; the tests of record just no
    longer rest on them.
  - The tests now check instead, pass or fail:
    - the warm-up readings (section 4, rows 3, 5, 6 and 10) and the EMA centre's seed (row 21): a change somewhere,
      and none on any bar from the first `dv` bar on;
    - the zero-volume windows: the same in both ports, exactly the windows of the runs of ten or more bars without
      volume, none on `dv`, and those runs exactly the ones `DATA.md` part 1 lists (`data_zero_volume.csv`, where their
      dates are printed; PREREG 2.4, 6.7);
    - the third opinion: the Supertrend port as written has another direction than VS-H only before its own first
      flip.
  - The checks keep the warm-up bars that the script itself fixes (section 1's table): the centre from bar 9, the vote
    from bar 11 and the line's average from bar 108. Two more follow from that table: numpy's vote is compared from
    bar 18 (the first ten-bar window of the line from bar 9), and the Supertrend port's bands from bar 10 (section 5,
    item 3). They come from the script's code and hold on any bars with volume at the start; none of them was measured
    on the market's bars.
- **More of section 6 is asserted.** The draft tests recorded the flips, triangles, circles, states and ties on `dv`,
  with the triangles per year. Section 6's flips and circles per year, its VS-G counts and its VS-H table are now
  recorded as well, for both ports.
- **Truncation (5.6)** is checked at three cuts: 2021-01-01, as in the draft, and PREREG 7.5's 2024-01-01 and
  2026-11-01.
- The reconciliation's real-bar tests run market by market (`scope="module"`), so that each market is loaded once.

**The series: thirteen.**
- Gold at 1H, 4H and 1D, with its tick volume.
- BTC at 1H, 4H and 1D, each with the Binance volume and with the tick volume.
- The four claim markets at 4H, with their tick volume.
- Each from its data start (PREREG 2.1, 5.6), each to 2026-11-13 00:00 UTC, exclusive.

**What was compared, and the result.** Port A was compared with port B on every bar from each series' data start:
floats by their 64 bits with NaN on the same bars, integers and flags exactly.

| Check | Series | Result |
|---|---|---|
| All 21 outputs under the script's readings | all 13 | pass |
| The same under each of the 14 other cases: every alternative of the nine shared readings (VS-H's hl2 centre among them) and the other centres (SMA, EMA with both seeds, RMA, VWMA) | all 13 | pass |
| The event tables: every flip (bar, side, the line's bits, open time), triangle and circle, and port B's own table functions | all 13 | pass |
| Truncation (5.6), both ports: each series cut after its last bar closing at or before 2021-01-01, 2024-01-01 and 2026-11-01 | all 13 | pass |
| The recorded `dv` counts, both ports | all 13 | pass. Gold and BTC: section 6's tables, unchanged |
| VS-H's `dv` counts, both ports | the ten series | pass. Gold and BTC: section 6's VS-H table, unchanged |
| What the readings change (section 4), as above | all 13 | pass. Gold and BTC: row 9's `dv` counts, unchanged |
| The zero-volume windows, and their runs against `DATA.md`'s list | all 13 | pass |
| The third opinion for VS-H: study 4's Supertrend port | the ten series | pass |
| The bars: from the data start, nothing at or after the cut, complete and finite, BTC's klines set by `load3`, every volume finite and at least 0, BTC's two volumes different, `dv` as defined | the six markets | pass |
| Port B's own real-bar checks: study 1's helpers, the reference band loop, numpy's vote, the equivalent form of the vote, the invariants, a cut inside `dv`, and its docstring's readings as far as `dv` goes | all 13 | pass |

- **Identical.** Every comparison passed in the run of record. No mismatch was found, neither port was changed, and
  no tolerance was used.
- Before that run, a scratch scan of the four claim markets computed their `dv` counts, which the test now records,
  and checked every data-dependent assertion of the real-bar tests there (77 per market, all passed).
- The synthetic, hand-made, overflow and own-test parts of the reconciliation (its sections 0-3) read no market bars.
  They were rerun with it and pass.
- **Running it.** All three files together ran 566 tests, none skipped:
  - 341 in the reconciliation, 66 of them on the real bars;
  - 134 in port A's file;
  - 91 in port B's, 6 of them on the real bars.

  They took 451 s (7.5 minutes) at a peak resident size of 1.8 GB, through the agents' memory lock.

**`dv` on the claim markets.**
- PREREG 3.1 defines `dv` for gold and BTC. On the claim markets the counts use the same span and the same rule: a
  bar counts when it closes after 2021-01-01 00:00 and its fill (the first M1 bar at or after its close) comes before
  2026-11-13 00:00.
- On every series but one, these are all the bars that close inside the span. USTECm 4H leaves one out:
  - the store holds no USTECm M1 bar from 2026-11-12 00:00 to the cut (`DATA.md`'s holes);
  - so the 4H bar that closes at 2026-11-12 00:00 would fill only after 2026-11-13 00:00;
  - the test records this one bar (`DV_EDGE`). PPST's reconciliation found the same bar.

**The `dv` counts.**
- **Gold and BTC.** Section 6's tables hold on `load3`'s bars for both ports, unchanged: the flips, triangles and
  circles, in all and per year; the colour shares; the ties; VS-G; and VS-H. So do section 4's counts for the
  oldest-first tie order (row 9).
- **The claim markets, 4H.** Both ports give the same counts, counted as in section 6. The window is 2,142 days (5.86
  years).

| Series | `dv` bars | Flips (up / down) | Flips a year | Triangles (buy / sell) | Triangles a year | Per flip | Circles (bull / bear) | Circles a year | Colour (bull / bear / neutral) | Tie | VS-G (up / down) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 9,419 | 99 / 99 | 33.8 | 22 / 18 | 6.8 | 0.202 | 68 / 71 | 23.7 | 46.9% / 49.9% / 3.2% | 57.6% | 24 / 22 |
| GBPUSDm 4H | 9,434 | 106 / 107 | 36.3 | 22 / 24 | 7.8 | 0.216 | 71 / 70 | 24.0 | 48.4% / 48.5% / 3.1% | 57.3% | 24 / 24 |
| USDJPYm 4H | 9,431 | 109 / 108 | 37.0 | 33 / 18 | 8.7 | 0.235 | 69 / 64 | 22.7 | 58.9% / 38.1% / 3.0% | 54.4% | 39 / 22 |
| USTECm 4H | 9,191 | 119 / 119 | 40.6 | 33 / 19 | 8.9 | 0.218 | 81 / 78 | 27.1 | 55.7% / 40.7% / 3.6% | 53.5% | 35 / 22 |

**The claim markets' triangles per year** (buy / sell; the 2026 column ends on 13 November):

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | All |
|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 2 / 3 | 4 / 3 | 9 / 4 | 2 / 4 | 3 / 2 | 2 / 2 | 22 / 18 |
| GBPUSDm 4H | 6 / 6 | 2 / 1 | 2 / 7 | 3 / 3 | 7 / 3 | 2 / 4 | 22 / 24 |
| USDJPYm 4H | 6 / 2 | 6 / 5 | 9 / 2 | 3 / 2 | 5 / 4 | 4 / 3 | 33 / 18 |
| USTECm 4H | 6 / 3 | 4 / 5 | 10 / 3 | 7 / 2 | 3 / 2 | 3 / 4 | 33 / 19 |

**Their flips per year** (up / down):

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | All |
|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 16 / 15 | 17 / 17 | 21 / 21 | 14 / 15 | 17 / 16 | 14 / 15 | 99 / 99 |
| GBPUSDm 4H | 21 / 21 | 13 / 14 | 20 / 19 | 17 / 17 | 21 / 21 | 14 / 15 | 106 / 107 |
| USDJPYm 4H | 21 / 20 | 19 / 20 | 20 / 20 | 13 / 13 | 20 / 20 | 16 / 15 | 109 / 108 |
| USTECm 4H | 20 / 20 | 22 / 23 | 23 / 22 | 21 / 22 | 17 / 17 | 16 / 15 | 119 / 119 |

**Their circles per year** (bullish / bearish):

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | All |
|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 11 / 10 | 12 / 11 | 12 / 11 | 9 / 12 | 13 / 13 | 11 / 14 | 68 / 71 |
| GBPUSDm 4H | 13 / 10 | 9 / 11 | 14 / 13 | 13 / 12 | 14 / 15 | 8 / 9 | 71 / 70 |
| USDJPYm 4H | 16 / 13 | 10 / 11 | 10 / 9 | 8 / 7 | 13 / 13 | 12 / 11 | 69 / 64 |
| USTECm 4H | 15 / 14 | 14 / 16 | 14 / 12 | 17 / 15 | 13 / 12 | 8 / 9 | 81 / 78 |

**VS-H on the claim markets** (the same pipeline on hl2; it reads no volume):

| Series | Flips (up / down) | Triangles (buy / sell) | Triangles a year | Circles (bull / bear) |
|---|---|---|---|---|
| EURUSDm 4H | 127 / 127 | 30 / 31 | 10.4 | 79 / 76 |
| GBPUSDm 4H | 133 / 134 | 31 / 35 | 11.3 | 75 / 76 |
| USDJPYm 4H | 127 / 126 | 42 / 17 | 10.1 | 78 / 77 |
| USTECm 4H | 143 / 143 | 40 / 29 | 11.8 | 80 / 82 |

**Notes on the claim markets.**
- **Section 4 holds there too.** `flip_band="previous"` changes nothing on any bar, and no close of `dv` lies between
  its bar's band and the previous bar's. The warm-up readings and the EMA centre's seed change nothing from the first
  `dv` bar on. The plain WMA weights move last bits, and no direction, label, state or signal.
- **The tie order matters a little more there.** Oldest-first ties change the colour on 2.3-2.9% of the `dv` bars
  (gold and BTC: 1.1-2.2%). They give 7, 3, 5 and 6 triangles not shared (EURUSDm, GBPUSDm, USDJPYm, USTECm) and 80-97
  circles not shared. The test records these counts (`TIES_OLDEST`).
- **The exact tests are never near a tie there either.**
  - No close equals a band.
  - Price never equals the line's average on `dv`.
  - No mixed vote of `dv` comes within 1e-12 of 0 or 1. The nearest is USTECm's, about 1.0e-9; then USDJPYm's 1.6e-7,
    GBPUSDm's 4.1e-5 and EURUSDm's 6.3e-5.
- **The 3rd and 4th distances tie** on 53.5-57.6% of their `dv` bars, a little less than on gold and BTC (56-58%).
  Port B's real-bar test checks a band of 52-59% there and keeps 55-59% for gold and BTC.
- **Zero volume.** The checks pass. `DATA.md` part 1 lists no run of ten or more bars without volume on these
  markets.
- **The third opinion holds there too:** study 4's Supertrend port, with its `ta.supertrend`-like readings, gives VS-H's
  direction on every bar.
- Their rows (6.11) are information only, and they read the script's readings alone. Every alternative was compared
  there all the same.

**Is the new test sharp?** Four misreadings were planted in copies of port B, one per copy as a changed default,
beside copies of the three test files. All were kept in scratch, outside the repository. Only the real-bar tests were
run against each copy, on EURUSDm 4H alone: the reconciliation's eleven and port B's own. (The comparison with
`DATA.md`'s list skips in a copy, which has no `DATA.md` beside it.)

| Misreading planted in port B | Real-bar tests that fail, of 11 run |
|---|---|
| Ties oldest-first (trap 9) | 6: every key, every reading, the event tables, the `dv` counts, VS-H's `dv` counts, port B's own (numpy's vote) |
| The current bar left out of the vote (trap 8) | 7: the same six, and the zero-volume windows (without the current bar the vote's first value moves past bar 11) |
| WMA weights (n − i) (trap 7; last bits only) | 4: every key, every reading, the event tables (the line's bits), port B's own (study 1's helpers) |
| A 0.5 threshold on the vote (trap 12) | 6: every key, every reading, the event tables, the `dv` counts, VS-H's `dv` counts, port B's own (the invariants) |

- The other real-bar tests cannot catch these by design. The bars test reads no port. Truncation compares a port with
  itself. The readings test and the third opinion read port A only.
- Each failure printed only the series, the check, the keys that differ and, for the counts, the misread copy's `dv`
  counts.

**Readings this pass made** (proposed entries for `DEVIATIONS.md`; none changes a number of the study):
1. **`dv` on the claim markets.** PREREG 3.1, like the shim's `WINDOWS["dv"]`, names only gold and BTC. Its span and
   its decision-bar rule are applied to the claim markets as they stand. The USTECm 4H edge bar falls out by that
   rule.
2. **The claim markets' volume and start.** Each market's tick volume (PREREG 2.3, `Context3.volume`), the only
   volume their V(VST) and K(VST) rows read. Each market starts at its `DATA_START` (5.6: "the claim markets their
   first month").
3. **Every alternative reading and centre on the claim markets.** They are compared there too, and section 4's checks
   run there, although the claim rows read only the script's readings (6.11).
4. **5.6's truncation check on the real bars.** Each series is cut after its last bar closing at or before 2021-01-01,
   2024-01-01 and 2026-11-01 (PREREG 7.5's cuts), under the script's readings, for both ports and every volume.
5. **Whole-span facts become pass-or-fail checks anchored on `dv`** (the warm-up readings, the EMA seed, the third
   opinion), as described above. The warm-up bars that the script itself fixes (section 1's table) stay in the checks.
6. **The zero-volume runs are compared with `DATA.md` part 1's list** (`data_zero_volume.csv`, PREREG 6.7: "Each
   decision is `DATA.md`'s"). The test skips when that file is not written.
7. **Section 6's other tables are recorded.** The flips and circles per year, VS-G and VS-H, on `dv`, for both ports.
8. **The load end is written out** as 2026-11-13, which is `load3`'s default before both freezes. So these tests read
   the same bars once both freezes exist.
9. **When a fixture skips.** It skips when the store lacks the market's first month or 2026-11, or when `load3` raises
   `FileNotFoundError` (the store or the klines are incomplete). The variable `ALCADEIAS_STORE_DIR` is removed while
   loading, so the repository's own store is read. The run of record had no skip.
10. **Port B's real-bar bands.** Its tie-share band is 52-59% on the claim markets (their `dv` shares are 53.5-57.6%).
    Its broad band of flips a year is now read on `dv` rather than on the whole span.
11. **Real-bar checks report pass or fail only**, and errors by their type, as described above.

**Open.**
- Port B's docstring (`tests/tradeiq3_oracle_vst.py`, "What the readings change on our bars") still gives whole-span
  facts measured on study 2's loader bars: the dates and bars of BTC 1H's zero-volume runs, the warm-up bars from which
  readings merge, and the closest approach to a band from bar 10. It was not among this pass's files. Its tests now
  check those claims only as far as `dv` goes, pass or fail. PREREG 11, item 9 lists it as written.
- Section 3's table of 20 misreadings was run on study 2's loader bars. Four of them were planted again here, on
  EURUSDm 4H's `load3` bars only (above); the other sixteen were not.
- Section 4's counts are the draft's, on study 2's loader bars, except row 9's oldest-first counts, which the tests
  recount on `load3`'s bars. Of the others:
  - rows 2-7, 10, 11, 18 and 20-22 make claims that the tests check as pass or fail (no change, no change from the
    first `dv` bar on, or no event), without recounting the bars they count;
  - rows 8, 12, 16, 19 and 24 (and row 9's selection-sort counts, beyond "nb3 at most") are not rechecked on
    `load3`'s bars;
  - rows 1, 13-15, 17 and 23 count nothing on these bars.
- `DATA.md` part 2 (the zero-volume decisions per window, 3.5 Part 3) is not written yet. This test compares the runs
  with part 1's list. The VST rule module's own assertion compares its decisions with part 2's.
- The third opinion reads `backtesting/research/tradeiq3_ind_st.py`, which another pass was changing during this one.
  It passed with that file as it stood at the run.

**Disclosure: what this work printed.**
- A scratch script outside the repository loaded the four claim markets through `load3`. Per market it printed the
  `dv` counts above, the smallest `dv` margin of a mixed vote, port B's `dv` tie share and flips a year, the number of
  `dv` edge bars, and pass or fail for each of 77 checks of the real-bar tests (all passed). An error would have been
  printed by its type only; there was none.
- The test runs printed their pass and skip summaries only. The sharpness check printed pytest's summary per copy
  and the failed checks' messages: names, keys and the misread copies' EURUSDm `dv` counts.
- Reading the repository (the plan, sections 1-8 of this note, port B's docstring, the draft tests, `DATA.md` and its
  `data_zero_volume.csv` and `holes.csv`), this pass saw the facts about bars before 2021 that those files already
  print. It repeated none of them, and nothing about a bar before 2021-01-01 was computed, printed or recorded by this
  pass.
- The port drafts' scratch logs were not opened. No rule was run, no trade list was made, and no profit or loss was
  computed.
