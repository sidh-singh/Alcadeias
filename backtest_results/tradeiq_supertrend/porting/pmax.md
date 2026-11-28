# Profit Maximizer (PMax, KivancOzbilgic): how it was ported, and how the two ports were reconciled

Written 29 Nov 2026, before any rule of study 4 was run for profit or loss. This is for a reader who trades but does
not read Pine Script, TradingView's language. Everything below is about indicator values and event counts. No PMax
rule has been run and no profit or loss has been computed.

- **The code:** `backtesting/research/tradeiq3_ind_pmax.py` (port A, the production module).
- **The second port:** `tests/tradeiq3_oracle_pmax.py` (port B, kept as the oracle).
- **The tests:**
  - `tests/test_tradeiq3_ind_pmax.py`: the reconciliation;
  - `tests/test_tradeiq3_ind_pmax_a.py` and `tests/test_tradeiq3_ind_pmax_b.py`: each port's own tests.
- **The plan:** `PREREG.md` sections 6.5 (the PMAX rows), 5.6 (the ports), 3.1 (the windows), 3.5 (the warm-up rule)
  and reading 21 (assert invariant I1; the source is hl2).
- **The spec:** `survey/spec_pmax.md` ("trap N" below is a row of its section 8, H1-H5 its hand tests, I1 the
  invariant of its section 3).
- **The script:** "Profit Maximizer" (short title "PMax"), Pine v4, by KivancOzbilgic, MPL-2.0. It is the owner's
  copy `Profit Maximizer Strategy.rtf` (sha256 `34460a3e...3c13`, as in the spec). Despite the file name it is an
  indicator: it places no orders. Line numbers (L..) are those of its plain-text conversion (`textutil -convert txt`,
  content on L1-L105). It is third-party code: cited here, never copied, and not in this repository.
- **The key** is `pmax`.

**The bottom line.**
- Two ports were written from the script and the spec, without seeing each other's code.
- On the 1H, 4H and 1D bars of XAUUSDm and BTCUSDm, from each data start (gold 2016-01-03, BTC 2018-01-01) to
  2026-11-13, the two ports give the same numbers, bit for bit (the sign of zero included), on all 16 outputs and on
  every bar.
  - That holds under the script's own readings and under each of the 14 alternative readings both ports have.
  - No tolerance was needed anywhere.
- They also agree on every call of both ports' own tests (1,595 calls compared, 62 refused alike) and on about
  24,000 synthetic runs in the test (and about 90,000 more in scratch).
- The reconciliation found two mismatches (section 5). Neither can occur with a chart's prices, so neither changes a
  number of this study:
  - the sign of a zero when `max` (L77) or `min` (L80) meets +0.0 and -0.0 (each port was wrong on one side);
  - prices so large (beyond about 9e307) that the source, the true range or ZLEMA's input overflows to infinity.
- The script's labels are exactly the direction's flips on every bar of every series (invariant I1), as PREREG
  reading 21 requires. They alternate, and the first is always a sell.
- On `dv` (2021-01-01 to 2026-11-13) the script labels 68.7 / 20.3 / 2.4 flips a year on gold (1H / 4H / 1D) and
  95.7 / 24.4 / 4.3 on BTC. On 4H that is 0.39 and 0.47 a week, about half of the classic Supertrend's rate (study
  4's `st.md`: 40.8 and 50.3 a year).
- None of the script's ambiguities moves a label on `dv`. The data never put the average exactly on a level it is
  tested against, so the strict tests could be either way. Only readings that the spec calls misreadings move labels
  (section 4).
- The test is sharp: each of the 18 misreadings, taken by either port, makes it fail (section 3).

## 1. What the script computes

All settings are the script's defaults (L8-L14). Nothing is tuned.

1. **The source (L8).** hl2, the midpoint of the bar: (high + low) / 2. The close is not used, except inside the
   true range.
2. **The ATR (L19-L20).** Wilder's ATR over 10 bars (the ATR-method switch, `changeATR`, is on by default).
   The first value is on bar 9 (bars counted from 0).
3. **The average (L39-L74).** An EMA of hl2 over 10 bars (alpha 2 / 11). The script offers seven other averages
   (SMA, WMA, TMA, VAR, WWMA, ZLEMA, TSF); both ports compute all of them, but no row of the plan uses them.
4. **Two bands (L75-L80).** The long band is the average minus 3 ATR, the short band the average plus 3 ATR.
   - **The ratchet.** While the average stays above the previous long band, the long band can only rise: it is the
     larger of its new value and its previous one. As soon as the average is no longer above the previous long band,
     the band resets to the average minus 3 ATR. The short band mirrors this.
   - The previous band is the previous bar's final band, after its own ratchet.
   - Both bands are updated on every bar, whatever the direction. Nothing resets at a flip.
5. **The direction (L81-L83).** It starts up (+1). It turns down when the average falls below the previous bar's long
   band, and up when the average rises above the previous bar's short band. Both tests are strict.
6. **The PMax line (L84).** The long band while the direction is up, the short band while it is down.
7. **The signals (L93-L99).**
   - **Buy / Sell labels:** the average crossing above / below the PMax line. These are the labels shown by default.
     They are exactly the bars where the direction flips (invariant I1), so the indicator is always in the market and
     its labels alternate.
   - **Price Buy / Sell** (hidden by default, with alert conditions): hl2 crossing the PMax line. PREREG's XPX exit
     reads them.

**What makes PMax different from the classic Supertrend.** The bands hang on an average instead of on price, and the
average (not the close) has to cross the band of the previous bar. One wild candle moves the average by only 2/11 of
its distance from it, so it rarely flips the line.

**Display only, not computed by the ports:** the plots (L85-L86), the label positions PMax × 0.995 / × 1.005
(L94-L100), the green / red fills against an invisible ohlc4 plot (L101-L105), the display switches (L15-L18),
the declared precision of 2 (L7, which formats the status line and rounds nothing) and the empty `resolution` (L7: the
chart's own timeframe).

**Timing.**
- Every value of bar t uses bars 0 to t only and is final at the close of bar t. No higher timeframe, no pivots, no
  look-ahead. Removing later bars changes no earlier value (tested in all three test files).
- The levels the average of bar t + 1 is tested against are the bands of bar t, so the PMax line of bar t is known
  before bar t + 1 opens. PREREG's XTL reads it that way.
- On TradingView's live bar a label can appear and vanish before the close. This study uses closed bars only.

## 2. The contract

`pmax(o, h, l, c, v=None, src="hl2", periods=10, multiplier=3.0, mav="EMA", length=10, change_atr=True,
normalize=False, **readings)` returns a dict with exactly these 16 keys, in this order, each an array with one value
per bar, oldest first, each the value at that bar's close. "First" is the first bar with a value at the defaults.

| Key | Type | First | Value (the script's names) |
|---|---|---|---|
| `atr2` | float | 10 | `atr2` (L19): the SMA over 10 bars of v4's variable `tr`, which has no value on bar 0. Used only with `change_atr` off |
| `atr` | float | 9 | `atr` (L20): Wilder's ATR(10) of `tr(true)` (bar 0: high - low), seeded with the mean of the first 10 true ranges |
| `mavg` | float | 0 | `MAvg` (L74): the EMA(10) of hl2, seeded with its first value |
| `long_stop`, `short_stop` | float | 9 | `longStop`, `shortStop` after the ratchet (L77, L80) |
| `long_stop_prev`, `short_stop_prev` | float | 9 | `longStopPrev`, `shortStopPrev` (L76, L79): the previous bar's final bands; on bar 9, the bar's own raw bands |
| `dir` | int8 | 0 | `dir` (L81-L83): +1 up, -1 down; +1 from bar 0, never missing |
| `pmax` | float | 9 | `PMax` (L84), the plotted line |
| `buy`, `sell`, `cross` | bool | 10 | the labels (L93, L95) and the alert on either cross (L87) |
| `buy_price`, `sell_price`, `cross_price` | bool | 10 | the hl2 / PMax crosses (L97, L99) and the alert on either price cross (L90) |
| `flip` | int8 | 10 | not a script variable: +1 where `dir` turns up, -1 where it turns down. Equal to the labels on every bar of the study (I1) |

- **Inputs.** The seven inputs of L8-L14 are keywords in both ports, with the script's defaults. The display inputs
  (L15-L18) are not accepted. `o` is read only by the sources "open" and "ohlc4". `v` (volume) is accepted so that
  every port of the study shares one signature, and never read: the script reads no volume.
- **Refused by both** (ValueError): bars of unequal lengths or not 1-D, a price that is missing or infinite, a volume
  of another length, inputs outside their types or ranges, an unknown reading value, TSF over one bar, TMA with an
  inner length of 0 under integer division, a zero close with `normalize`, and (since the reconciliation) finite
  prices whose source, true range or ZLEMA input overflows a double (section 5).
- **The readings, under both ports' names.** Each defaults to the script as written. They exist to measure what a
  misreading would change, and to check that the test catches a misread port. None is a reading the study may choose.

| Spec trap | Port A | Port B |
|---|---|---|
| 1, the previous band | `prev_band`: "final" / "raw" | `prev_band`: the same |
| 2, the ratchet's test | `ratchet_test`: "mavg" / "mavg_prev" / "close_prev" | `ratchet_ref`: "mavg" / "mavg1" / "close1" |
| section 3 step 5 | `ratchet_strict`: True / False | `ratchet_strict`: the same |
| 3, the flip's levels | `flip_band`: "previous" / "current" | `flip_band`: "prev" / "current" |
| 3, the flip's strictness | `flip_strict`: True / False | `flip_strict`: the same |
| 4, the start | `dir0`: 1 / -1 / 0 | `dir_start`: 1 / 0 / -1 |
| 4-5, a cross with a missing value | `cross_na`: "pine" / "ieee" | `cross_na`: False / True |
| 7, the EMA's seed | `ema_seed`: "first" / "sma" | `ema_seed`: the same |
| 8, the ATR's bar 0 | `atr_tr0`: "hl" / "na" | `atr_tr`: "true" / "var" |
| 8, `atr2`'s bar 0 | `sma_tr0`: "na" / "hl" | `sma_tr`: "var" / "true" |
| 10, integer division | `int_division`: False / True | `int_div`: the same |
| 11, VAR and WWMA's start | `var_wwma_start`: "zero" / "price" | `ma_start`: the same |
| 6, the price crosses' source | none (port A's own tests run it in their transcription) | `price_src`: "src" / "close" |
| 9, the normalisation | none (likewise) | `normalize_fix`: False / True |
| 13, rounding to 2 decimals | none (likewise) | `precision`: None / 2 |
| 14, the sign of "up" | none | `dir_up`: 1 / -1 |

## 3. What was compared, and how

- **The bars.** The study's 1H, 4H and 1D bars from `tradeiq2_market.load(symbol, end="2026-11-13")` and
  `Context(mk).bars(tf)`. The end is exclusive: the last M1 bar loaded is 2026-11-12 23:59 UTC, and the test asserts
  that nothing at or after 2026-11-13 00:00 is in memory. Gold starts on 2016-01-03 23:00, BTC on 2018-01-01 00:00.
  - The script reads no volume, so BTC's Binance volume was not loaded. Passing the tick volume as `v` changes no
    bit in either port (asserted).
- **What had to agree.**
  - All 16 outputs on every bar: floats by their 64 bits (so +0.0 and -0.0 count as different), missing values on
    the same bars, flags and integers exactly.
  - At the script's readings, and again under each of the 14 alternative reading values, in each port's own names.
  - The event tables: every label (bar, side, the PMax level's bits) and every hl2 / PMax cross.
  - The `dv` counts of section 7, recorded in the test as constants for both ports, and the label events each
    alternative reading changes on `dv` (section 4).
- **Both ports' own tests, through the other port.** Each own test runs as written, while each of its calls to
  `pmax` is also made in the other port (with the readings' names mapped) and compared bit for bit. A call the test
  expects to be refused must be refused by the other port too.
  - Port A's 323 cases made 641 calls compared and 36 refused alike.
  - Port B's 92 cases made 954 calls compared, 26 refused alike, and 10 calls with one of its four extra readings,
    which have no counterpart.
- **Synthetic bars** (about 24,000 runs in the test).
  - 1,200 random cases over eleven kinds of bars: random walks; 0.5 and whole-number grids, where averages and bands
    tie; flat runs with zero true ranges; constant markets; gaps; prices through 0 with zeros of both signs; prices
    near 1e-3 and 1e15; exact dyadic bars; BTC-like log walks. Lengths 0-800 bars. Random inputs (every source and
    average type, lengths 1-30, ATR periods 1-50, multipliers from -5 to 12 with 0, both ATR methods, the
    normalisation) and random combinations of the readings.
  - 20,000 short series of prices drawn from {±0, ±0.25, ±0.5, ±1, ±2}, with multipliers of ±0, ±0.5, ±1 and 3: the
    signed zeros of section 5.
  - 1,500 cases with prices up to 1.7e308 in magnitude: refused by both, or computed alike (bands of ±infinity and
    missing values included).
  - Exact ties of the ratchet and the flip on dyadic bars, under the strict and the relaxed readings; the spec's H1
    through both ports' band functions; the band functions with missing values anywhere in their inputs; every
    series of 0-30 bars and its prefixes; volume absent, missing, zero or tick counts.
  - Before the final test, about 90,000 random cases ran in scratch (general, signed-zero and overflow fuzzers). All
    agree after the fixes of section 5.
- **Is the test sharp?** Each of the 18 misreadings (port A's 14 alternative values and port B's 4 extra ones), taken
  by one port while the other keeps the script's reading, makes the comparison fail on at least one of six input
  sets. The strictness readings need exact ties, which only the dyadic bars give.
- **Arithmetic.** Both ports follow TradingView's published reference code (`pine_sma`, `pine_ema`, `pine_rma`,
  `pine_atr`, `pine_wma`) in its order of operations, and the script's own left-to-right order: the band offset is
  (3 × ATR) rounded, then subtracted from or added to the average (two roundings, no fused multiply-add). Nothing had
  to be aligned. `sum` (VAR's 9-bar sums) and `linreg` (TSF) have no published reference code; both ports chose the
  same order (study 1's `math_sum`: from the newest bar; `linreg`: from the oldest), and they agree bit for bit.
- **Running it.** All three test files pass together under the lock wrapper: 874 passed and 6 skipped in 79 s
  (section 10). Port A takes 17 ms on BTC 1H (77,495 bars), port B 0.58 s.

## 4. The readings, with what each alternative changes on `dv`

**How to read the counts.**
- The window is `dv`: the harness's decision bars from 2021-01-01 to 2026-11-13 (section 7).
- "Labels changed" counts the label events (bar and side) that the script and the alternative do not share: the
  script's labels the alternative lacks, plus the alternative's labels the script lacks.
- "Line bars" counts the `dv` bars on which the PMax line differs (any bit).
- Every count lists gold 1H / 4H / 1D, then BTC 1H / 4H / 1D. The script has 403 / 119 / 14 and 561 / 143 / 25
  labels on `dv`, and 1,077 / 289 / 28 and 1,583 / 367 / 81 price crosses.
- `dv` starts on bar 29,371 / 7,928 / 1,283 of gold and 26,259 / 6,574 / 1,096 of BTC, far past every warm-up effect
  below (at most 374 bars).
- Counts only.

| # | Item (lines) | Reading used | Evidence | The alternative, and what it changes on `dv` |
|---|---|---|---|---|
| 1 | Which "previous band" (L76, L79; trap 1) | The previous bar's final band, after its ratchet | Pine's `x[1]` is the value `x` ended the previous bar with, after every `:=` | The previous bar's raw band: the ratchet holds one bar at most, and a flip would need the average to move 3 ATR in one bar. **Every label disappears** on every series (403 / 119 / 14 and 561 / 143 / 25 changed). Line bars 26,737 / 6,996 / 1,088 and 40,659 / 10,027 / 1,641 |
| 2 | What the ratchet tests (L77, L80; trap 2) | The current average against the previous band | As written: the current average, strictly above `longStopPrev` | The previous bar's average: labels changed 2 / 0 / 0 and 4 / 0 / 0; line bars 183 / 20 / 19 and 177 / 74 / 0; price crosses changed 0 / 0 / 0 and 2 / 0 / 0. The bands differ on 52-68 % of the `dv` bars, mostly the one not plotted. The previous close (the classic Supertrend's test): the band resets as soon as a close dips below it, before the slow average can reach it, so almost every label disappears (409 / 121 / 14 and 566 / 142 / 25 changed; 8 / 4 / 0 and 11 / 1 / 0 labels remain); line bars 19,786 / 5,595 / 687 and 29,003 / 7,089 / 1,141 |
| 3 | Ratchet strictness (L77, L80; spec section 3 step 5) | Strict: an average exactly on the previous band resets it | As written (`>`, `<`) | `>=` / `<=`: **0 changes on every bar.** The average never equals the previous band (section 7) |
| 4 | Which levels the flip tests (L83; trap 3) | The previous bar's final bands (`longStopPrev`, `shortStopPrev`) | As written: L83 reads the `...Prev` variables, set before this bar's ratchet | This bar's ratcheted bands: with a positive multiplier the average is never below its own long band nor above its own short band, so **the direction never changes and every label disappears** (by construction; 403 / 119 / 14 and 561 / 143 / 25). Line bars 15,978 / 4,161 / 606 and 25,987 / 6,499 / 948 |
| 5 | Flip strictness (L83; trap 3) | Strict: an average exactly on the level does not flip | As written | `<=` / `>=`: **0 changes on every bar** (no exact equality) |
| 6 | The start (L81-L82; trap 4) | +1 on bar 0; it stays +1 while the bands are missing | Declared 1 (L81), then its previous value where there is one (L82) | -1: **nothing on `dv`**; every output is identical from bar 31 / 23 / 24 and 44 / 27 / 33 on. 0 (the spec's "starts at 0 or na"): neither test of L83 can pass, the line is the short band on every bar and every label disappears; line bars 18,648 / 5,207 / 906 and 25,248 / 6,316 / 1,188 |
| 7 | A cross with a missing value (L93-L99; traps 4-5) | False when any of its four values is missing, so no label on the first PMax bar (bar 9) | Pine: a comparison with na is false | "Not above before" (true when a value is missing): it can add a label only on the first PMax bar, bar 9. **Nothing on `dv`**; every output is identical from bar 10 |
| 8 | The price crosses' source (L97, L99; trap 6) | hl2, the script's `src` | As written: `src` crossing `PMax` | The close (port B only): no label changes; price crosses changed 1,418 / 394 / 32 and 1,988 / 502 / 102 |
| 9 | The EMA's seed (L46; trap 7) | Its first value (`pine_ema`; study 1's PREREG 5) | TradingView's reference code | The SMA of the first 10 values (what TradingView's runtime appears to do): **nothing on `dv`**; every output is identical bit for bit from bar 189 / 152 / 192 and 168 / 182 / 172 on |
| 10 | The ATR's bar 0 (L20; trap 8) | `atr()` averages `tr(true)`: high - low on bar 0 | `pine_atr` | v4's variable `tr` (missing on bar 0), so the seed moves to bar 10: **nothing on `dv`**; identical from bar 340 / 305 / 324 and 349 / 332 / 374 |
| 11 | `atr2`'s bar 0 (L19; trap 8) | v4's variable `tr`: no value on bar 0, so `atr2` starts on bar 10 | v4: the variable `tr` is `tr(false)` | `tr(true)`: `atr2` gains a value on bar 9. Nothing else at the defaults (the bands use `atr`) |
| 12 | The normalisation (L75, L78; trap 9) | Off (the default). When on: (3 × ATR) / close, literally | As written | The "fixed" percentage reading (port B only): nothing, because the switch is off |
| 13 | Integer division (L21, L29, L32, L54; trap 10) | Input integers divide as floats | Pine v4 truncates only a division of two literal integers | Truncation: nothing with the EMA. It would zero VAR and WWMA and change an odd TMA length |
| 14 | VAR and WWMA's start (L28, L31; trap 11) | 0 (`nz` of the missing previous value) | As written | The bar's source: nothing with the EMA |
| 15 | The averages inside `getMA` (L39-L72; trap 12) | The type is a constant input, so the chosen average's built-ins run on every bar | Pine runs a call in a branch only where the branch is taken | None possible with a constant input |
| 16 | The declared precision of 2 (L7; trap 13) | Display only: nothing is rounded | The `study()` argument formats the status line | The average and raw bands rounded to 2 decimals (port B only): labels changed 10 / 2 / 0 and 0 / 0 / 0; price crosses changed 18 / 2 / 0 and 0 / 0 / 0; every line value changes |
| 17 | The sign of "up" (L83-L84; trap 14) | +1 = up, the line under the average | As written; `ta.supertrend` uses -1 for up | -1 = up (port B only): `dir` and `flip` change sign on every bar; nothing else |
| 18 | The ATR's seed itself (L20; no keyword) | The mean of the first 10 true ranges (`pine_rma`) | TradingView's reference code | Seeded with the first true range (scratch): **nothing on `dv`**; the ATR is identical bit for bit from bar 324-347 on |
| 19 | Order of arithmetic (L75, L78; no keyword) | (3 × ATR) rounded, then the sum: two roundings | As written; IEEE double, no fused multiply-add | One rounding (a fused multiply-add, scratch): the line's last bit changes on 125 / 65 / 8 and 728 / 276 / 139 `dv` bars (never by more than one unit in the last place); no label and no direction changes |
| 20 | `max` / `min` of two zeros (L77, L80; no keyword) | +0.0 for `max`, -0.0 for `min`, whatever the order | "The greatest / least of" does not depend on the order; IEEE 754-2019's `maximum` / `minimum`, as JavaScript's and Java's `Math.max` / `Math.min` (section 5) | Returning a fixed operand on a tie changes only the sign of a zero band. **0 changes on every bar:** no band is ever 0 on these bars |
| 21 | Prices that overflow a double (no keyword) | Refused by both ports | Pine's handling of an infinity is not documented (section 5) | Computing on: impossible on these bars, whose prices are of order 1e3 to 1e5 |
| 22 | "Cross" (L87, L90) | Either a crossover or a crossunder | The spec's section 2 | Study 1's `cross` (above now differs from above before): **0 changes on every bar.** Neither the average nor hl2 ever equals the line |
| 23 | The timeframe (L7; trap 15) | The chart's own (an empty `resolution`) | As written | None |

## 5. Mismatches found, and how each was resolved

**Mismatch 1: the sign of a zero in `max` and `min` (L77, L80).**
- **What differed.**
  - When the new raw band and the previous band are equal, L77's `max` of the two (the raw band first) has two
    equal operands. Their bits can still differ in one case: +0.0 and -0.0.
  - Port A returned the second operand on a tie (the previous band), port B the first (this bar's raw band).
  - On the long band the reachable tie is a raw band of +0.0 against a previous band of -0.0. Port A gave -0.0 there,
    port B +0.0. On the short band the reachable tie is the same pair, and port A gave -0.0, port B +0.0.
- **How it was found.** A fuzzer with prices of exactly ±0 among small dyadic values: 4 of 20,000 short series
  differed, each time only in the sign of a zero (in the bands, their previous values and the line). A signed zero
  compares equal to the other zero, so no direction and no event can differ.
- **Who was right.** Each port was wrong on one band.
  - The script asks for "the greatest of" (v4's `max`) and "the least of" (`min`), which does not depend on the order
    of the operands.
  - The only rule that returns an operand and does not depend on the order is IEEE 754-2019's `maximum` / `minimum`,
    where -0.0 counts as below +0.0. JavaScript's and Java's `Math.max` / `Math.min` do the same. TradingView
    documents nothing about signed zeros, and no chart can show the difference.
  - This is the rule study 4's ST reconciliation adopted (`st.md`, section 5), so the study's ports agree with each
    other too.
  - Under it, `max(+0.0, -0.0)` is +0.0 (port B was right, port A wrong on the long band) and `min(+0.0, -0.0)` is
    -0.0 (port A was right, port B wrong on the short band).
- **The fix.** Port A's band loop calls the new numba `_max` / `_min`; port B's `pine_max` / `pine_min` follow the same
  rule (they also compute the true range, where the sign of a zero reaches no output). Port A's test transcription
  follows it too.
- **The tests.** The reconciliation has both cases by hand (`test_mismatch_signed_zeros_in_the_ratchet`):
  - long band: four bars at -0.0, then two at 4, with ATR period 1, average length 1 and multiplier 1. The raw band on
    bar 4 is 4 - 4 = +0.0 against a previous band of -0.0, so the band is +0.0 (port A gave -0.0);
  - short band: the source "open" with the normalisation, opens of -0.0 over closes of -1, then an open of -2: the
    raw band -2 + 2 = +0.0 against a previous band of -0.0, so the band is -0.0 (port B gave +0.0).
  - Both ports' own tests gained the cases, and the test's 20,000 signed-zero series agree.
- **Effect on the study: none.** It needs a band of exactly zero, and no band is ever 0 on the six series.

**Mismatch 2: prices so large that a series overflows to infinity.**
- **What differed.** With finite prices beyond about 9e307 in magnitude, three series can become infinite: the source
  (high + low overflows), the true range (|high - previous close|), and ZLEMA's input (src + (src - lagged src)).
  - Port A refused the first (its average function wants complete values), but not the other two. There, study 1's
    helpers carried a missing value for ever: with an ATR period of 1 the Wilder update is 1 × inf + 0 × inf, which
    is missing, and the EMA meets inf - inf.
  - Port B computed on. Its `Rma` and `Ema` call sites then took the reference code's "previous value is missing"
    branch and started again from a new seed, as `pine_rma` and `pine_ema` are written.
- **How it was found.** A fuzzer with prices up to 1.7e308 in magnitude: 1,275 of 6,000 cases differed (1,121 refused
  by port A only; 154 with other values, every one with an ATR period of 1 or a ZLEMA average).
- **Who was right.** Neither answer can be checked: what TradingView's native built-ins do with an infinity is not
  documented, and its reference code is not its native code. Study 1's helpers refuse a missing value inside a series
  for the same reason ("Pine's handling of an na inside the series is not ported").
- **The fix.** Both ports now refuse such bars (ValueError): port A in `_no_overflow`, port B in `_refuse_overflow`.
  Overflows that feed no Wilder or exponential average (3 × ATR, the bands) are still computed, and agree: bands of
  ±infinity, or missing where inf - inf.
- **The tests.** `test_mismatch_overflowing_prices_are_refused_alike` (with port B's old re-seeding shown by hand), the
  1,500 overflow cases of section 3, and a test in each port's own file.
- **Effect on the study: none.** Gold and BTC prices are hundreds of orders of magnitude below 9e307.

**No other mismatch.** Every real series, every reading, every random case and every hand path agreed bit for bit,
missing values included, before and after the fixes. No arithmetic needed aligning.

**Differences that are not mismatches** (outside the shared contract):
- **Names.** The readings have different names in the two ports (section 2); the test maps them.
- **Port B's four extra switches** (traps 6, 9, 13, 14). Port A's own tests run the first three as misreadings of
  their own transcription.
- **The signature.** Port B takes the script's inputs by keyword only; port A also takes them by position after `v`.
  A call by keyword works in both.
- **A non-numeric volume.** Port B converts `v` to numbers to check its shape, so it refuses one; port A checks only
  the shape. Neither reads `v`.
- **The band functions** (`bands`, the spec's H1 entry point). Port A needs the closes for the normalisation and for
  the "previous close" ratchet; port B treats missing closes as na. Given the closes, they agree bit for bit (tested
  with missing values anywhere in their inputs).

**Corrections to the ports' own notes** (the docstrings are updated):
- Port A's docstring said the "current" flip levels miss "the flips where the average lies between the two levels".
  With a positive multiplier they miss every flip, as port B's report said; the wording now says so.
- Both ports' docstrings now record the reconciliation.

## 6. A third opinion

- **Study 1's helpers.** Port B's own tests show its ATR equals `tradeiq_ind.atr` and its EMA `tradeiq_ind.ema`, bit
  for bit; port A uses those helpers. `external.wilder_atr` agrees with both within 1e-12 (port A's tests).
- **Port B's own claims about the real bars**, checked here: the counts of its docstring (68.7 / 20.3 / 2.4 and
  95.7 / 24.4 / 4.3 labels a year from 2021; price crosses 183.6 / 49.3 / 4.8 and 269.9 / 62.6 / 13.8) are those of
  section 7 (its 183.7 for gold 1H is 183.65, already rounded, rounded again; 1,077 crosses in 5.8645 years are
  183.648). Its closest approaches (9.8e-6 ATR on gold 1H) are confirmed.

## 7. Event counts per symbol and timeframe on `dv` (2021-01-01 to 2026-11-13)

**The data.**
- The study's bars, and the values of port A and port B, which are identical.
- The window is `dv` (PREREG 3.1), counted as the harness counts a decision:
  - a bar counts if it closes after 2021-01-01 00:00 UTC and its fill (the first M1 bar at or after its close) comes
    before 2026-11-13 00:00;
  - on these bars that is exactly the bars closing inside that interval, so the last bar of each series (closing at
    2026-11-13 00:00) is left out; no label falls on it.
- A bar counts in the UTC year its period ends in (its close minus one second). The window is 5.86 years long; the
  2026 column ends on 13 November.
- Counts only: no rule was run and no profit or loss was computed. The test records all of them as constants.

**The labels** (buys plus sells; they alternate, so each year's buys and sells differ by at most one).

| Series | Bars | Buys / sells | Labels a year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Median gap (bars) | Reversed within 12 bars | Direction up |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold 1H | 34,626 | 201 / 202 | 68.7 | 70 | 68 | 77 | 68 | 56 | 64 | 67 | 0.5 % | 53.9 % |
| Gold 4H | 9,368 | 59 / 60 | 20.3 | 20 | 20 | 20 | 23 | 20 | 16 | 61 | 2.5 % | 55.6 % |
| Gold 1D | 1,512 | 7 / 7 | 2.4 | 3 | 2 | 4 | 1 | 1 | 3 | 82 | 0 % | 59.9 % |
| BTC 1H | 51,235 | 280 / 281 | 95.7 | 93 | 98 | 94 | 84 | 103 | 89 | 70 | 1.1 % | 49.3 % |
| BTC 4H | 12,815 | 71 / 72 | 24.4 | 23 | 26 | 24 | 26 | 26 | 18 | 74 | 2.1 % | 49.3 % |
| BTC 1D | 2,136 | 12 / 13 | 4.3 | 5 | 4 | 5 | 4 | 3 | 4 | 61.5 | 4.2 % | 55.6 % |

Per year, buys / sells:

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Gold 1H | 35 / 35 | 34 / 34 | 38 / 39 | 34 / 34 | 28 / 28 | 32 / 32 |
| Gold 4H | 10 / 10 | 10 / 10 | 10 / 10 | 11 / 12 | 10 / 10 | 8 / 8 |
| Gold 1D | 2 / 1 | 1 / 1 | 2 / 2 | 0 / 1 | 1 / 0 | 1 / 2 |
| BTC 1H | 46 / 47 | 49 / 49 | 47 / 47 | 42 / 42 | 52 / 51 | 44 / 45 |
| BTC 4H | 11 / 12 | 13 / 13 | 12 / 12 | 13 / 13 | 13 / 13 | 9 / 9 |
| BTC 1D | 2 / 3 | 2 / 2 | 3 / 2 | 2 / 2 | 1 / 2 | 2 / 2 |

**The price crosses** (hl2 crossing the line; hidden by default; PREREG's XPX exit reads them).

| Series | Price buys / sells | A year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Per label |
|---|---|---|---|---|---|---|---|---|---|
| Gold 1H | 538 / 539 | 183.6 | 162 | 212 | 171 | 169 | 173 | 190 | 2.67 |
| Gold 4H | 144 / 145 | 49.3 | 44 | 52 | 52 | 55 | 48 | 38 | 2.43 |
| Gold 1D | 14 / 14 | 4.8 | 13 | 6 | 4 | 1 | 1 | 3 | 2.00 |
| BTC 1H | 791 / 792 | 269.9 | 225 | 282 | 306 | 260 | 278 | 232 | 2.82 |
| BTC 4H | 183 / 184 | 62.6 | 71 | 60 | 56 | 60 | 66 | 54 | 2.57 |
| BTC 1D | 40 / 41 | 13.8 | 11 | 20 | 13 | 20 | 9 | 8 | 3.24 |

Per year, price buys / sells: gold 1H 81 / 81, 106 / 106, 85 / 86, 85 / 84, 86 / 87, 95 / 95; gold 4H 22 / 22,
26 / 26, 26 / 26, 27 / 28, 24 / 24, 19 / 19; gold 1D 7 / 6, 3 / 3, 2 / 2, 0 / 1, 1 / 0, 1 / 2; BTC 1H 112 / 113,
141 / 141, 153 / 153, 130 / 130, 139 / 139, 116 / 116; BTC 4H 35 / 36, 30 / 30, 28 / 28, 30 / 30, 33 / 33, 27 / 27;
BTC 1D 5 / 6, 10 / 10, 7 / 6, 10 / 10, 4 / 5, 4 / 4 (2021 to 2026).

**The columns.**
- **Bars:** the `dv` decision bars.
- **Median gap:** the bars between two consecutive labels inside `dv`. **Reversed within 12 bars:** the share of
  those gaps that are 12 bars or less (on 4H, two days).
- **Direction up:** the share of `dv` bars with the direction at +1.
- **Per label:** price crosses per label.

**Notes on the counts.**
- **About one label every two weeks on 4H:** 0.39 a week on gold and 0.47 on BTC. Labels rarely reverse quickly
  (0-4 % within 12 bars, against 13-17 % for the classic Supertrend in `st.md`), which is the video's "one wild
  candle cannot flip it".
- **1D is very thin:** 7 gold buys and 12 BTC buys in almost six years. Any 1D row has fewer trades than the plan's
  minimums are likely to accept.
- **The warm-up.** The first PMax value is on bar 9 on every series and carries no label; the direction is +1 there.
  The first label is always a sell, on bar 139 / 57 / 191 of gold (1H closing 2016-01-11 21:00 UTC, 4H 2016-01-15
  08:00, 1D 2016-10-08) and 166 / 51 / 32 of BTC (2018-01-08 01:00, 2018-01-09 16:00, 2018-02-03). (Event counts
  outside `dv` are not reported here, as PREREG 5.6 asks.)
- **I1 holds on every bar of every series:** where the ATR is above 0 (from bar 9 on, everywhere) the line is below
  the average while the direction is up and above it while down, and the labels are exactly the flips.

**How close the data come to the tests:** the smallest distance from the average to the previous band it is tested
against (L77, L80, L83), and from hl2 to the line (the price crosses).

| Series | Average to the tested band, on `dv` | The same from bar 10 | hl2 to the line, on `dv` |
|---|---|---|---|
| Gold 1H | 9.8e-6 ATR | 3.4e-5 USD; 9.8e-6 ATR | 1.6e-3 USD; 1.1e-4 ATR |
| Gold 4H | 1.3e-4 ATR | 1.6e-3 USD; 1.3e-4 ATR | 0.029 USD; 1.6e-3 ATR |
| Gold 1D | 3.3e-4 ATR | 0.014 USD; 3.3e-4 ATR | 0.026 USD; 1.2e-3 ATR |
| BTC 1H | 1.8e-5 ATR | 3.7e-3 USD; 1.8e-5 ATR | 0.12 USD; 2.3e-4 ATR |
| BTC 4H | 8.0e-4 ATR | 5.5e-3 USD; 5.7e-5 ATR | 0.82 USD; 8.1e-4 ATR |
| BTC 1D | 2.9e-3 ATR | 1.06 USD; 2.9e-3 ATR | 0.96 USD; 4.9e-4 ATR |

Another order of operations moves these levels by about 1e-16 relative (one unit in the last place, row 19 of
section 4), at most about 1e-11 USD. So no arithmetic choice and no strictness reading can move a label here.

## 8. What may still differ from TradingView

1. **The bars.**
   - The house builds the 1H / 4H / 1D bars on UTC boundaries from Exness's tick archive (the bid), merging a short
     UTC day into the next.
   - TradingView's 4H and 1D bars for a broker symbol may follow the broker's session instead, and its feed may differ
     tick by tick.
   - A label can then land on another bar, most likely on 4H and 1D.
2. **The built-ins.** TradingView's `ema` and `atr` are native code; both ports follow its published reference code.
   Any difference would be in the last bits, and section 7 shows that cannot move a label on these bars. The two
   seeds TradingView might use instead (the EMA's SMA seed, rows 9 and 18) change nothing on `dv`.
3. **The history start.** TradingView starts at the chart's first loaded bar. Every warm-up effect measured here ends
   by bar 374, and `dv` starts at bar 1,096 or later; PREREG 3.5's merge check (in `DATA.md`) covers the exams.
4. **The live bar.** A label and its alert can appear and vanish before the bar closes. Closed bars never change.
5. **Signed zeros and infinities** (section 5): undocumented, and unreachable with these prices.

## 9. Readings that add to the plan (proposed entries for `DEVIATIONS.md`), and what is still to do

These are written before any PMAX rule result exists. Nothing here changes the signal of a PMAX row: PREREG 6.5 and
reading 21 are met as written (the labels are the flips, asserted on every bar; the source is hl2).

1. **`max` / `min` of two zeros (L77, L80).** The ports return +0.0 for `max` and -0.0 for `min` of two zeros,
   whatever the order (IEEE 754-2019), the rule of `st.md`'s entry. Effect: none on this study's bars; it matters only
   to a bit-for-bit comparison on prices of exactly zero.
2. **Prices that overflow a double are refused.** Both ports refuse bars whose source, true range or ZLEMA input
   overflows (prices beyond about 9e307). Effect: none on any market.
3. **Still to do** (not part of this reconciliation):
   - PREREG 5.6 asks for the reconciliation of record on `load3`'s bars once the shim exists, and on the 4H bars of
     the claim markets (EURUSDm, GBPUSDm, USDJPYm, USTECm). This one used `tradeiq2_market.load` on gold and BTC, as
     the task asked. The test's real-bar section can be pointed at `load3` unchanged.
   - PREREG 3.5's merge check for the PMAX series (W = 53) belongs to `DATA.md`.

## 10. Running the tests

From the repository root, through the lock wrapper (it waits for a free slot and 2 GB, and sets `PYTHONPATH` and
`NUMBA_CACHE_DIR`):

    heavy.sh python3 -B -m pytest tests/test_tradeiq3_ind_pmax_a.py tests/test_tradeiq3_ind_pmax_b.py \
        tests/test_tradeiq3_ind_pmax.py -q

At the reconciliation: 874 passed and 6 skipped in 79 s. Port A's file: 320 passed, 3 skipped; port B's: 94 passed;
the reconciliation: 460 passed, 3 skipped. The 6 skips are port A's TSF over one bar, which both ports refuse, in its
own file and again in the replay. The real-bar tests skip when the tick store is absent.
