# Supertrend (KivancOzbilgic): how it was ported, and how the two ports were reconciled

Written 29 Nov 2026, before any rule of study 4 was run for profit or loss. This is for a reader who trades but does
not read Pine Script, TradingView's language. Everything below is about indicator values and event counts. No
Supertrend rule has been run and no profit or loss has been computed.

- **The code:** `backtesting/research/tradeiq3_ind_st.py` (port A, the production module).
- **The second port:** `tests/tradeiq3_oracle_st.py` (port B, kept as the oracle).
- **The tests:**
  - `tests/test_tradeiq3_ind_st.py`: the reconciliation;
  - `tests/test_tradeiq3_ind_st_a.py` and `tests/test_tradeiq3_ind_st_b.py`: each port's own tests.
- **The plan:** `PREREG.md` sections 6.1 (the ST rows), 5.6 (the ports), 3.1 and 3.4 (the windows, and what may be
  printed here) and 3.5 (the warm-up rule).
- **The spec:** `survey/spec_st.md` ("trap N" below is a row of its section 8).
- **The script:** "Supertrend", Pine v4, 37 lines. The copy names no author and no licence; the video credits
  KivancOzbilgic. It is the owner's copy `Supertrend Indicator.rtf` (sha256 `678895e8...f938`, as in the spec). Line
  numbers (l.N) are those of its plain-text conversion (`textutil -convert txt`). It is third-party code: cited here,
  never copied, and not in this repository.
- **The key** is `st`. The spec and `survey/infra.md` proposed `supertrend`.

**The bottom line.**
- Two ports were written from the script and the spec, without seeing each other's code.
- On the 1H, 4H and 1D bars of XAUUSDm and BTCUSDm, from each data start (gold 2016-01-03, BTC 2018-01-01) to
  2026-11-13, the two ports give the same numbers, bit for bit (the sign of zero included), on all 11 outputs and on
  every bar.
  - That holds under the script's own readings and under each of the 8 alternative readings both ports have.
  - It also holds under a combination of four of them that comes close to `ta.supertrend`, and with the SMA ATR
    (`change_atr=False`).
  - No tolerance was needed anywhere.
- They also agree on about 3,600 synthetic runs in the test (and 11,000 more in scratch): random series, every
  combination of the 8 readings, series cut to 0-30 bars, and hand-made paths that exercise every reading.
- The reconciliation found one mismatch, and both ports had it, in mirror cases. It is the sign of a zero when `max`
  (l.14) or `min` (l.17) compares +0.0 with -0.0.
  - It needs prices of exactly zero, so it changes no number in this study (section 5).
  - Both ports now follow one rule that does not depend on the order of the operands.
- The test is sharp: each of 30 misreadings planted in port B, and each of 26 planted in port A, makes it fail
  (section 3).
- On `dv` (2021-01-01 to 2026-11-13) the script flips 146.5 / 40.8 / 6.7 times a year on gold (1H / 4H / 1D) and
  195.9 / 50.3 / 9.4 times on BTC. On 4H that is 0.8 and 1.0 flips a week (section 7).
- **A finding for the plan.**
  - On these bars no close ever sits exactly on a level the script compares it with.
  - No close falls between the two levels where this script and TradingView's `ta.supertrend` differ.
  - So `ta.supertrend(3, 10)`, the control of row ST-PINE in PREREG 6.1, gives the same flip bars as the script on all
    of `dv` on all six series. This rests on a scratch transcription (section 6).
  - On these bars ST-PINE is therefore not a distinct control (section 9).

## 1. What the script computes

All settings are the script's defaults (l.4-7): ATR period 10, source hl2 = (high + low) / 2, multiplier 3, and
`changeATR` true (Wilder's ATR). 14 of the 37 lines compute anything (l.10-20, l.22, l.26, l.36); the rest are inputs,
plots, fills and alerts.

1. **The ATR (l.10-11).** Wilder's ATR(10), the average true range.
   - It is seeded on bar 9 with the plain mean of the first 10 true ranges. After that, each bar takes a tenth of the
     new true range plus nine tenths of the previous ATR.
   - The true range of bar 0 is its high - low.
   - With `changeATR` false the script uses `atr2` instead: the plain 10-bar mean of the true range, which starts on
     bar 10 (v4's built-in variable `tr` has no value on bar 0). The input's label reads the wrong way round: "change"
     switched on is the standard ATR.
   - `atr2` is computed on every bar either way. Only `changeATR` false uses it.
2. **The two bands (l.12-17).** A lower band 3 ATR below hl2 and an upper band 3 ATR above it.
   - **The lower band only rises while closes hold above it.** If the previous close was above the previous bar's
     lower band, the band is the higher of its new raw value and that previous band. After a close at or below it,
     the band resets to its raw value.
   - **The upper band only falls**: the mirror.
   - Both bands run on every bar, whatever the trend. A flip resets nothing; it only changes which band is drawn.
3. **The trend (l.18-20).** It starts up (+1) on the first bar.
   - In an up trend it turns down when the close is below the lower band of the bar **before** (not this bar's).
   - In a down trend it turns up when the close is above the previous bar's upper band.
   - Both tests are strict: a close exactly on the level does not flip.
4. **The signals (l.22, l.26, l.36).** "Buy" on the bar the trend turns up, "Sell" on the bar it turns down, and the
   direction-change alert on either. Buys and sells alternate.
5. **The line (l.21, l.25).** The lower band in an up trend, the upper band in a down trend. The Buy label sits at the
   buy bar's lower band, the Sell label at the sell bar's upper band.

**Display only, not computed by the ports:**
- the labels and circles (l.23-24, l.27-28);
- the ohlc4 helper plot and the fills (l.29-33);
- the alerts' messages (l.34-35, l.37);
- `showsignals` and `highlighting` (l.8-9);
- `precision=2` (l.2), which formats the status line and rounds nothing.

`resolution=""` (l.2) means the chart's own timeframe.

**Timing.**
- Every value of bar t uses bars 0 to t only and is final at bar t's close. Nothing repaints on closed bars. Removing
  later bars changes no earlier value (tested on the real bars too).
- The level a close is tested against (the previous bar's band) is known one bar ahead. A stop resting at that level
  inside the bar would be a different rule from the script's close-based flip (spec section 7).
- On TradingView's live bar a flip can appear and vanish before the close. The study uses closed bars only.

## 2. The contract

`st(o, h, l, c, v=None, periods=10, src="hl2", multiplier=3.0, change_atr=True, **readings)` returns a dict with
exactly these keys. Each holds one value per bar, oldest first: the value at that bar's close, or NaN where Pine has
no value. "First bar" is the first with a value under the defaults, counting the data start as bar 0.

| Key | Type | First bar | Script | Value |
|---|---|---|---|---|
| `atr2` | float | 10 | l.10 | the SMA of v4's variable `tr` (no value on bar 0) |
| `atr` | float | 9 | l.11 | the ATR in use: Wilder's, or `atr2` with `change_atr=False` (then from bar 10) |
| `up` | float | 9 | l.12, l.14 | the lower band after its ratchet |
| `dn` | float | 9 | l.15, l.17 | the upper band after its ratchet |
| `up1` | float | 9 | l.13 | the previous bar's final lower band: the level a close must fall below to turn an up trend down. On bar 9 it is that bar's own raw band |
| `dn1` | float | 9 | l.16 | the mirror |
| `trend` | int8 | 0 | l.18-20 | +1 up (the line under price), -1 down; never missing. Not `ta.supertrend`'s sign, where -1 is up |
| `line` | float | 9 | l.21, l.25 | `up` in an up trend, `dn` in a down trend |
| `buy` | bool | - | l.22 | the trend turned up on this bar |
| `sell` | bool | - | l.26 | the trend turned down on this bar |
| `change` | bool | - | l.36 | either one; false on bar 0 |

- `v` (volume) is part of the study's common signature. The script reads no volume; both ports check its length and
  never read it. This was tested with tick volume, BTC's Binance volume, NaN, zeros and None.
- `o` (the open) is read only by the sources "open" and "ohlc4".
- Prices must be finite. Both ports refuse:
  - unequal lengths, 2-D input, and NaN or infinite prices;
  - a volume of another length;
  - a non-integer or non-positive period, and a non-finite multiplier;
  - an unknown source or reading value, and the display-only inputs.

**The readings, under both ports' names.** Each defaults to the script as written. They exist only to measure what a
misreading would change; none is a choice the study may make.

| Trap | Port A | Port B | The script's reading | The alternative |
|---|---|---|---|---|
| 1 | `sma_tr0="na"` | `sma_tr="var"` | `atr2` averages `tr(false)`, which has no value on bar 0 | `"hl"` / `"true"`: bar 0's high - low inside it |
| 4c, 6 | `nz_fallback="raw"` | the same | when the previous band has no value, l.13 / l.16 fall back to this bar's raw band | `"zero"`: to 0 |
| 5 | `prev_band="final"` | the same | the previous band l.13 / l.16 read is the previous bar's band after its ratchet | `"raw"`: its raw band |
| 4b, 7 | `ratchet_strict=True` | the same | the band holds only on a previous close strictly above `up1` | `False`: `>=` |
| 4a | `flip_band="previous"` | `flip_band="prev"` | the close is tested against `up1` / `dn1` | `"current"`: against this bar's ratcheted band |
| 7 | `flip_strict=True` | the same | an up trend turns down only on a close strictly below `up1` | `False`: `<=` |
| 8 | `trend0=1` | `trend_start=1` | +1 on bar 0 | -1 |
| 13 | `change_bar0=False` | the same | no change on bar 0 (a comparison with na is false) | `True` |

Port B also has five switches that port A does not offer, because the script is unambiguous there:
- `atr_ma`: an SMA or an EMA in place of Wilder's ATR (trap 2);
- `trend_up`: -1 means up (trap 3);
- `bands`: only the drawn band ratchets, or the new band restarts at a flip (trap 9);
- `fused`: one rounding instead of two (trap 10);
- `precision`: bands rounded to 2 decimals (trap 11).

The transcription in port A's own tests (`PineScript`) models four of the same misreadings. On synthetic bars and on
all six real series, port B's switches and that transcription agree bit for bit.

## 3. What was compared, and how

- **The bars.** The study's 1H, 4H and 1D bars, from `tradeiq2_market.load(symbol, end="2026-11-13")` and
  `Context(mk).bars(tf)`.
  - Gold starts on 2016-01-03 (with the 2016 warm-up months) and BTC on 2018-01-01. Both end at 2026-11-13 00:00 UTC.
  - Nothing at or after that instant was loaded. The last M1 bar is 2026-11-12 23:59, and the Binance loader opens no
    file of 13 November or later.
  - Every bar is complete.
- **What had to agree.**
  - All 11 outputs on every bar, compared by their 64 bits: the same bits for every number (so +0.0 and -0.0
    differ), and NaN on the same bars with the same bits. Integers and yes/no flags were compared exactly.
  - The runs compared:
    - the defaults;
    - each of the 8 alternative readings;
    - four of them together (the fallback 0, the `>=` ratchet, the current band and the start down), which come close
      to `ta.supertrend`;
    - `change_atr=False`, alone and with trap 1's alternative.
  - The flip event table: bar, open and close time, side, close, the line, and the level the close crossed.
  - The `dv` counts of section 7, recorded in the test for both ports.
  - The outputs with no volume, with tick volume and (BTC) with Binance volume.
  - The bars up to 2021-01-01 alone give the same values as the full run: no look-ahead.
- **Synthetic bars** (in the test file; all compared bit for bit):
  - hand paths that exercise every reading, each run under every reading:
    - a close between the two levels of l.20;
    - a first band bar 7 ATR wide;
    - flat runs with zero ranges, where the ATR is exactly 0 and both bands sit on the price;
    - a walk of exact ties.

    A test checks that each of the 8 readings changes some output on at least one of these paths, so a port that
    misread it could not pass.
  - 1,000 random series with random inputs and random readings:
    - the series: walks, trends, flat runs and gaps, on price grids from 0.01 to 1, with 0 to 1,500 bars;
    - the inputs: periods 1-100, every source, multipliers from -3 to 10 including 0, and both ATRs;
  - the 256 combinations of the 8 readings, on four series;
  - every series of 0-30 bars, under six input sets;
  - 480 series of prices crossing zero, with zeros of both signs (the mismatch of section 5);
  - prices near 1e-300 and 1e300, where sums overflow to infinity and some bands become NaN.
- **Scratch runs before the test** added 4,000 random series, the 3,072 combinations of readings and input sets,
  3,000 zero-crossing series and 1,000 series at extreme magnitudes. After the fix of section 5, all of them agree.
- **Is the test sharp?** It was rerun with one misreading planted at a time.
  - **30 in port B**, in a mutated copy of the oracle. They include the spec's six: the flip against the current band,
    `>=` in the ratchet, the fallback to 0, the SMA ATR from bar 9, the sign flipped, and the raw previous band. The
    other 24 include:
    - other ATRs and other orders of arithmetic;
    - the start down, the drawn band alone ratcheting, and a reset at a flip;
    - a fused or rounded band;
    - the wrong band or the wrong close in a test;
    - the old tie rule of section 5.

    Each one fails the synthetic part.
  - **26 in port A**, patched in memory. Each one fails the synthetic part.
  - **On the real bars alone,** 5 of the 7 port B misreadings tried fail. The `>=` ratchet and the old tie rule do not,
    and cannot: these bars hold no exact tie and no zero price. That is why the synthetic part is needed.
- **Arithmetic.** Both ports follow the order of TradingView's reference code, so nothing had to be aligned.
  - `pine_sma` adds the newest value first, each term divided before it is added.
  - `pine_rma` computes `alpha * x + (1 - alpha) * previous`, seeded with that SMA.
  - Each band rounds the product `3 * atr` first, then the sum.
  - Port A takes the ATRs from study 1's verified helpers (`tradeiq_ind`); port B computes them itself. Both equal
    those helpers bit for bit.
- **Running it.** All three test files pass together: 214 tests in 32 s, at a peak of 1.6 GB of memory. That is 112
  in port A's file, 50 in port B's and 52 in the reconciliation; none is skipped on this machine.

## 4. The readings, with what each alternative changes on `dv`

**How to read the counts.**
- The window is `dv`: the harness's decision bars from 2021-01-01 to 2026-11-13 (section 7).
- "Missing" counts the script's flips that the alternative does not have on the same bar and side. "Extra" counts the
  alternative's flips that the script does not have.
- Every row lists gold 1H / 4H / 1D, then BTC 1H / 4H / 1D. The script has 859 / 239 / 39 and 1,149 / 295 / 55 flips
  on `dv`.
- Counts only.

| # | Item (lines) | Reading used | Evidence | The alternative, and what it changes on `dv` |
|---|---|---|---|---|
| 1 | The SMA option's true range (l.10, trap 1) | v4's variable `tr` = `tr(false)`: no value on bar 0, so `atr2` starts on bar 10 | v4: the variable `tr` is `tr(false)`; `atr()` uses `tr(true)` | Bar 0's high - low inside it: `atr2` gains one value on bar 9, equal to the ATR's seed. **Nothing on `dv`.** With `change_atr=False` the bands also start on bar 9 and differ on 1-11 warm-up bars; no flip moves |
| 2 | The ATR (l.11, trap 2) | Wilder's RMA, seeded with the mean of the first 10 true ranges; bar 0's true range is high - low | `pine_atr` / `pine_rma`; equal bit for bit to study 1's `tradeiq_ind.atr` | An SMA of the true range: 338 / 81 / 10 and 399 / 106 / 24 flips missing, 446 / 97 / 10 and 473 / 128 / 26 extra. These are the same counts as with `change_atr=False`, whose SMA differs only on bar 9. An EMA: 292 / 65 / 11 and 366 / 108 / 23 missing, 332 / 69 / 9 and 352 / 116 / 19 extra |
| 3 | The ATR call inside a conditional (l.11) | `changeATR` is a constant input, so the ATR runs on every bar, or on none | Pine runs a call in a branch only on the bars where that branch is taken, and an input never changes | None possible with a constant input |
| 4 | The sign (l.20, trap 3) | +1 = up, the line under price | As written | -1 = up (`ta.supertrend`'s and the Volume SuperTrend AI's convention): the sign of every trend value changes; no flip moves |
| 5 | Which band the flip tests (l.20, trap 4a) | The previous bar's final band (`up1` / `dn1`) | As written: l.20 reads `up1` and `dn1` | This bar's ratcheted band (`ta.supertrend`'s way): **0 changes on every bar.** It can differ only when a close lies between the two levels. That needs a bar wider than 6 ATR closing beyond its own raw band, which never happened on the six series |
| 6 | Ratchet strictness (l.14, l.17, traps 4b, 7) | Strict: a previous close exactly on the band resets it | As written (`>`, `<`) | `>=` / `<=`: **0 changes on every bar.** No previous close ever equals the band |
| 7 | Flip strictness (l.20, trap 7) | Strict: a close exactly on the level does not flip | As written | `<=` / `>=`: **0 changes on every bar.** No close ever equals the level |
| 8 | The fallback when the previous band is missing (l.13, l.16, traps 4c, 6) | This bar's raw band | As written: the second argument of `nz` | 0 (`ta.supertrend` reads a missing previous band as 0): `up1` / `dn1` become 0.0 on bars 0-9, and nothing else changes on any bar. It could move a flip only on bar 9, the first band bar, and only for a bar wider than 6 ATR |
| 9 | Which "previous band" (l.13-17, trap 5) | The previous bar's band after its ratchet (Pine's history of a variable is its final value on that bar) | Pine's `x[1]` semantics | The previous bar's raw band, so the ratchet holds for one bar at most: 793 / 219 / 39 and 1,063 / 273 / 54 of the script's flips missing (92-100 %), 70 / 19 / 1 and 89 / 29 / 3 extra. The trend differs on 44 / 43 / 66 % and 40 / 43 / 44 % of the bars |
| 10 | The start (l.18-19, trap 8) | +1 on bar 0 | As written: l.18 sets the trend to 1 | -1: **nothing on `dv`.** On each series one event differs, at or before the script's first flip. It is an extra buy at bar 15 / 17 / 20 and 24 / 13; on BTC 1D the script's first flip (a sell at bar 31) disappears instead. Everything is identical from the script's first flip on |
| 11 | Both bands on every bar (l.12-17, trap 9) | Both bands update on every bar, whatever the trend; a flip resets nothing | As written: no line reads the trend before l.20 | Only the drawn band ratchets, or the new band restarts at a flip (these two give the same line, trend and events): 10 / 2 / 0 and 8 / 3 / 1 flips missing, 10 / 2 / 0 and 2 / 3 / 1 extra. The line differs on 913 / 106 / 1 and 958 / 233 / 85 bars |
| 12 | Order of arithmetic (l.12, l.15, trap 10) | The source minus the product `3 * atr`: the product rounded, then the difference | As written; IEEE double, no fused multiply-add | One rounding (a fused multiply-add): the last bit of 220 / 61 / 53 and 749 / 363 / 123 line values changes; no flip moves |
| 13 | `precision=2` (l.2, trap 11) | Display only: nothing is rounded | The `study()` argument formats the status line | Bands rounded to 2 decimals: every line value changes, but no flip on `dv`. Two gold 1H flips move by one or two bars before 2021, on 2018-01-09 and 2020-11-12 |
| 14 | `max` / `min` (l.14, l.17, trap 12) | They return one of their operands. Of +0.0 and -0.0, `max` gives +0.0 and `min` gives -0.0, whatever the order | "The greatest / least of" does not depend on the order; this is IEEE 754-2019's `maximum` / `minimum`, as in JavaScript's and Java's `Math.max` / `Math.min` | Returning the first (or the second) operand on a tie changes only the sign of a zero, and only with prices of exactly zero. **0 changes on every bar** (section 5) |
| 15 | Bar 0's events (l.22, l.26, l.36, trap 13) | False: the previous bar's trend has no value, and a comparison with no value is false | Pine's na rules | `change` true on bar 0 (the IEEE reading of "1 is not na"): bar 0 only |
| 16 | Where the history starts | The first bar of the study's data (gold 2016-01-03, BTC 2018-01-01) | PREREG 5.6 | TradingView seeds the ATR at the chart's first loaded bar. The seed fades as 0.9^k (below 1e-16 after about 350 bars), and each band forgets it at its next reset. `dv` starts at least 1,096 bars after the data start on every series (BTC 1D). The warm-up rule's merge check (PREREG 3.5, in `DATA.md`) covers the exams |

**How close the data come to the tests.** On `dv`, no close comes closer to either band of the bar before (the
levels of l.14, l.17 and l.20) than 3.4e-4 USD on gold 1H (9.4e-5 ATR). From the data start, the closest is 6.8e-5
USD (2.2e-5 ATR). Another order of operations moves these levels by about 1e-16 relative, so no arithmetic choice
can move a flip. Section 7 has every series.

## 5. Mismatches found, and how each was resolved

**One mismatch: the sign of a zero in `max` and `min` (l.14, l.17).**
- **What differed.**
  - When the raw band and the previous band are equal, the `max` of l.14 has two equal operands. Their bits can still
    differ in one case: +0.0 and -0.0.
  - Port A returned the second operand on a tie (`up > up1 ? up : up1`), port B the first (`up >= up1 ? up : up1`).
  - So with a raw band of +0.0 and a previous band of -0.0, port A gave -0.0 and port B gave +0.0. With the operands
    the other way round, it was the reverse.
  - `min` in l.17 had the mirror difference.
- **How it was found.** Random walks through zero on a 0.5 grid, where `np.round` produces zeros of both signs. 21 of
  3,000 such series differed. Each time only the sign of a zero differed, in the bands, `up1` / `dn1` and the line:
  a signed zero compares equal to the other zero, so no trend and no event can differ.
- **Who was right.** Neither: each port was wrong in one of the two cases.
  - Pine's `max` / `min` return "the greatest / least of" their arguments, which does not depend on the order.
  - The only rule that returns an operand and does not depend on the order is IEEE 754-2019's `maximum` / `minimum`,
    where -0.0 counts as below +0.0. JavaScript's and Java's `Math.max` / `Math.min` do the same.
  - TradingView documents nothing about signed zeros, and no chart can show the difference.
- **The fix.** Both ports now return the greater (smaller) operand, and on a tie of two zeros +0.0 for `max` and -0.0
  for `min`. In port A these are the new `_max` / `_min` (numba); in port B, `pmax` / `pmin`.
- **The tests.**
  - The reconciliation has the case by hand. With period 1, multiplier 0 and the source `low`, the lows are -0.0,
    +0.0, -0.0, -0.0 under closes of 1. The lower band is then -0.0, +0.0, +0.0, +0.0. Port A had -0.0 on bar 1, port
    B on bar 2. The upper band mirrors this with a multiplier of -0.0 and the source `high`.
  - Both ports' own tests gained the case (`trap12b`). Port A's test transcription follows the same rule.
  - The test's 480 zero-crossing series, and the 3,000 in scratch, now agree.
- **Effect on the study: none.** It needs a price of exactly zero, and gold and BTC never trade there. The flips, the
  trend and every band value away from zero are unchanged.

**No other mismatch.** Every real series, every reading, every random case and every hand path agreed bit for bit,
NaN included, both before and after the fix. No arithmetic needed aligning.

**Differences that are not mismatches** (outside the shared contract):
- **Names.** The readings have different names in the two ports (section 2); the test maps them.
- **Port B's five extra switches** (section 2).
  - The transcription in port A's own tests gives the same bits for four of them.
  - The fifth, `bands="reset"`, has no counterpart there. Port B's own tests show it gives the same line, trend and
    events as `"active"`.
- **The signature.** Port B takes the script's inputs by keyword only; port A also takes them by position after `v`.
  A call by keyword works in both.

**Corrections to the ports' own notes** (measured again here; the docstrings are updated):
- Port B's docstring said that rounding to 2 decimals moves two gold 1H flips "both in 2018". One is on 2018-01-09 and
  the other on 2020-11-12, both before `dv`.
- The spec (trap 4) expected `ta.supertrend` to move flips: "one extra flip and 28 bars on the other side" on 2,500
  random-walk bars. On the real bars it moves none after the warm-up (section 6).
- The spec (section 9) expected a 0.5 price grid to produce exact ties. It does not, because the ATR leaves the grid;
  port B found this too. The test's tie walk keeps every true range at exactly 1 instead.
- Both ports' docstrings now record the reconciliation.

## 6. A third opinion, and `ta.supertrend`

**`external._supertrend`**, with its own `external.wilder_atr` (spec section 9). This is the classic Supertrend that
FINAL10, the ladder study and the silver study used.
- It gives the same flip bars as the two ports from bar 10 on, on all six series.
- Fed port A's ATR, it gives the same trend on every bar from bar 9 on. Before that it gives 0 (its known
  difference 2).
- Its own ATR is seeded with numpy's mean and updated in another order (spec section 9), so it can differ in the
  last bits. No flip moves.

The spec's list of known differences explains everything else; there is no finding.

**TradingView's `ta.supertrend(3, 10)`**, row ST-PINE of PREREG 6.1.
- Neither port transcribes it; PREREG 5.6 puts its reviewed port in `tradeiq3_ind_common.py`.
- For this note, a scratch transcription of TradingView's published reference code was run on the same bars. It is
  unreviewed and used for information only.
- **What it shows.**
  - On every series exactly one flip differs, at or before the script's first flip. `ta.supertrend` starts down on
    its first ATR bar, so it adds a buy at bar 15 / 17 / 20 (gold 1H / 4H / 1D) and 24 / 13 (BTC 1H / 4H). On BTC 1D
    it has no flip at the script's first sell (bar 31). All six bars come before the hard floors of PREREG 3.3 (gold
    2016-04-01, BTC 2018-04-01).
  - From the script's first flip on, the direction is the same on every bar of all six series. On `dv`, no flip bar
    differs.
- **The ports agree.** Their own readings say the same. The combination of the fallback 0, the `>=` ratchet, the
  current band and the start down (roughly `ta.supertrend`'s ways) changes exactly that one event per series, and
  nothing from the script's first flip on. The reconciliation asserts this for both ports.
- **Why.** The three ways `ta.supertrend` differs (spec trap 4) each need a rare event:
  - a close exactly on a band;
  - a close between the two levels, which needs a bar wider than 6 ATR;
  - the first band bar, bar 9.

  None occurs on these bars after the warm-up. Its other difference is how it tells the trend: it compares the
  previous line with the previous upper band. That matters only when the two bands are equal, which needs an ATR of
  0, and that never happens either.

## 7. Event counts per symbol and timeframe on `dv` (2021-01-01 to 2026-11-13)

**The data.**
- The study's bars, and the values of port A and port B, which are identical.
- The window is `dv` (PREREG 3.1), counted as the harness counts a decision:
  - a bar counts if it closes after 2021-01-01 00:00 UTC and its fill (the first M1 bar at or after its close) comes
    before 2026-11-13 00:00;
  - that leaves out the last bar of each series, which closes at 2026-11-13 00:00; no flip falls on it.
- Port B's docstring counted bars that open on or after 2021-01-01 and close by 2026-11-13. The flips are the same.
- The window is 5.86 years long. The 2026 column ends on 13 November.
- Counts only: no rule was run and no profit or loss was computed.

**The flips.**

| Series | Bars | Buys / sells | Flips a year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Median gap (bars) | Reversed within 12 bars | Trend up |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold 1H | 34,626 | 429 / 430 | 146.5 | 150 | 148 | 149 | 145 | 143 | 124 | 32 | 12.9 % | 51.4 % |
| Gold 4H | 9,368 | 119 / 120 | 40.8 | 46 | 48 | 39 | 38 | 40 | 28 | 29.5 | 16.0 % | 52.8 % |
| Gold 1D | 1,512 | 19 / 20 | 6.7 | 7 | 7 | 10 | 8 | 4 | 3 | 26 | 15.8 % | 55.2 % |
| BTC 1H | 51,235 | 574 / 575 | 195.9 | 181 | 201 | 178 | 197 | 218 | 174 | 34 | 17.1 % | 49.6 % |
| BTC 4H | 12,815 | 147 / 148 | 50.3 | 41 | 54 | 50 | 50 | 50 | 50 | 36 | 15.0 % | 49.2 % |
| BTC 1D | 2,136 | 27 / 28 | 9.4 | 9 | 10 | 7 | 11 | 10 | 8 | 38 | 13.0 % | 50.1 % |

**The columns.**
- **Bars:** the `dv` decision bars.
- **The year columns:** the flips whose bar closes in that UTC year (a close at exactly 00:00 on 1 January counts for
  the year before; no flip falls on one).
- **Median gap:** the bars between two consecutive flips inside `dv`.
- **Reversed within 12 bars:** the share of those gaps that are 12 bars or less (on 4H, two days).
- **Trend up:** the share of `dv` bars with the trend at +1.

**Notes on the counts.**
- **About one flip a week on 4H**: 0.78 on gold and 0.96 on BTC, as the video says.
- **1D is thin**: 19 gold buys and 27 BTC buys in almost six years.
- **The whole series.**
  - From the data start to 2026-11-13 there are 1,577 / 439 / 69 flips on gold (1H / 4H / 1D) and 1,667 / 441 / 77
    on BTC.
  - The first flip is always a sell, because the script starts up. Gold's comes at bar 104 (1H, closing 2016-01-08
    08:00 UTC), bar 41 (4H, 2016-01-12 16:00) and bar 94 (1D, 2016-05-25). BTC's comes at bar 80 (1H, 2018-01-04
    09:00), bar 45 (4H, 2018-01-08 16:00) and bar 31 (1D, 2018-02-02).
  - The reconciliation test records all these counts as constants, for both ports.

**How close the data come to the tests:** the smallest distance from a close to either band of the bar before (the
levels l.14, l.17 and l.20 compare it with). The smallest in USD and the smallest in ATR are given separately, and are
not always on the same bar.

| Series | On `dv` | From the data start |
|---|---|---|
| Gold 1H | 3.4e-4 USD; 9.4e-5 ATR | 6.8e-5 USD; 2.2e-5 ATR |
| Gold 4H | 1.6e-3 USD; 1.0e-4 ATR | the same |
| Gold 1D | 0.093 USD; 3.1e-3 ATR | 0.075 USD; 3.1e-3 ATR |
| BTC 1H | 0.042 USD; 1.4e-4 ATR | 0.020 USD; 1.4e-4 ATR |
| BTC 4H | 0.024 USD; 4.8e-5 ATR | the same |
| BTC 1D | 4.05 USD; 2.0e-3 ATR | 0.069 USD; 5.0e-4 ATR |

Another order of operations moves these levels by about 1e-16 relative, which is at most 1e-11 USD. So no
arithmetic choice can move a flip, and no close sits exactly on a level.

## 8. What may still differ from TradingView

1. **The bars.**
   - The house builds the 1H / 4H / 1D bars on UTC boundaries from Exness's tick archive (the bid), merging a short
     UTC day into the next.
   - TradingView's 4H and 1D bars for a broker symbol may follow the broker's session instead, and its feed may differ
     tick by tick.
   - A flip can then land on another bar, most likely on 4H and 1D.
2. **The ATR.** TradingView's `atr` is native code; both ports follow its published reference code. Any difference
   would be in the last bits, and section 7 shows that cannot move a flip on these bars.
3. **The history start.** TradingView seeds the ATR at the chart's first loaded bar.
   - The seed fades as 0.9^k, and each band forgets it at its next reset.
   - `dv` starts at least 1,096 bars after the data start on every series.
4. **The live bar.** A flip and its alert can appear and vanish before the bar closes. Closed bars never change.
5. **Signed zeros** (section 5): undocumented, and unreachable with positive prices.

## 9. Readings that add to the plan (proposed entries for `DEVIATIONS.md`)

These are written before any ST rule result exists. Nothing here changes the signal of an ST row.

1. **`max` / `min` of two zeros (l.14, l.17).**
   - **What.** Trap 12 says `max` / `min` return one of their operands, but not which one on a tie. The ports return
     +0.0 for `max` and -0.0 for `min` of two zeros, whatever the order (IEEE 754-2019).
   - **Why.** "The greatest of" does not depend on the order, and JavaScript and Java do the same.
   - **Effect.** None on this study's bars, whose prices are positive. It matters only to a bit-for-bit comparison on
     prices of exactly zero.
2. **ST-PINE is not a distinct control on these bars** (information for PREREG 6.1).
   - **What.** A scratch transcription of `ta.supertrend(3, 10)`'s reference code gives the same flip bars as the
     script on all of `dv`, on all six series (section 6). So does the ports' combination of `ta.supertrend`'s
     readings, which the test asserts.
   - **Every window is affected.** The only differences fall before the hard floors of PREREG 3.3, so they are the
     same on the exam windows too.
   - **So.** The six ST-PINE rows (LS / LO on 1H / 4H / 1D, with F0, X0 and S2) would trade the same signals as the ST
     base rows with F0, X0 and S2.
   - **The decision belongs to the plan.** It can keep them, drop them, or mark them as duplicates (they add a row to
     the multiple-testing count without adding information). This note proposes only two things:
     - that the duplication be recorded before any result exists;
     - that the reviewed `ta.supertrend` port of `tradeiq3_ind_common.py` confirm it on the same bars.

## 10. Reconciliation of record (load3)

Written 29 Nov 2026, after the plan's freeze, as PREREG 3.3 and 5.6 require: the reconciliation of record runs on the
bars of study 4's shim. **This section says nothing about bars before 2021-01-01.** Every count in it comes from `dv`
(2021-01-01 to 2026-11-13). Every statement about the whole series (from the data start) is a check, reported as pass
or fail. No rule was run, and no profit or loss was computed.

**What changed in the tests.**
- **The bars come from the shim.** The real-bar fixtures of `tests/test_tradeiq3_ind_st.py` and
  `tests/test_tradeiq3_ind_st_b.py` now load with `tradeiq3_market.load3(symbol, end="2026-11-13")`, which is load3's
  own end before both freezes, and build the bars with `Context3(mk).bars(tf)`.
  - The volume is what `Context3` serves: the tick volume, and for BTC the Binance volume from the klines `load3` sets
    (PREREG 2.3).
  - `tests/test_tradeiq3_ind_st_a.py` loads no market data and needed no change.
  - None of the three files calls study 2's loader any more. The static scan (`tests/test_tradeiq3_static.py`) finds
    nothing in them, and it tolerates no draft load for this script: the reconciliation uses `load3`.
- **Recorded constants come from `dv` only.** The first reconciliation also recorded three whole-series facts per
  series: the bar count from the data start, the bar of the first flip and the number of flips (section 7). They are
  no longer recorded or checked. The `dv` counts recorded then are kept, and they hold unchanged on load3's bars.
- **Real-bar checks report pass or fail only.** A failed check names the series and the check, never a value, a bar
  or a count. A bare `assert` would have let pytest print arrays from the data start.
- **New: TradingView's `ta.supertrend`, the control ST-PINE (PREREG 6.1).** Both ports gained it on 29 Nov 2026,
  written independently: port A's `pine_supertrend` in `tradeiq3_ind_st.py` (PREREG 5.6 puts this built-in in the ST
  port, so there is no common module), and port B's in the oracle (`pine_supertrend`, with its call site
  `Supertrend`). Both take `(o, h, l, c, *, factor=3.0, atr_period=10)` and return `trend` (+1 up, the plan's sign),
  `line`, `buy` and `sell`.
  - This supersedes section 6's "Neither port transcribes it" and its mention of `tradeiq3_ind_common.py`.
  - It answers the second proposal of section 9: the reviewed port confirms the finding on the same bars (below).

**The series.** Ten series, from each market's data start to 2026-11-13 00:00 UTC; nothing at or after that instant
was loaded.
- XAUUSDm and BTCUSDm at 1H, 4H and 1D, from gold's 2016-01-03 and BTC's 2018-01-01.
- The 4H bars of the claim markets EURUSDm, GBPUSDm, USDJPYm and USTECm (PREREG 6.11), from their first store month.

**What was compared on the real bars, and the result.** Every check passed, on all ten series.

| What | Runs | Result |
|---|---|---|
| The script (`st`), all 11 outputs on every bar from the data start | the defaults; each of the 8 readings; their `ta.supertrend`-like combination; `change_atr=False`, alone and with trap 1's alternative (12 runs per series and port) | identical, bit for bit |
| `st` with each volume source (none, tick volume, BTC's Binance volume) | both ports | the same bits: no volume is read |
| ST-PINE (`pine_supertrend`), all 4 outputs on every bar | the defaults (factor 3, ATR 10: the inputs of every ST-PINE row) | identical, bit for bit |
| The event tables of both functions | bar, open and close time, side, close, line; for the script also the level the close crossed | identical. Each alternates from its start's side: a sell for the script, which starts up, and a buy for ST-PINE, which starts down |
| Truncation | the bars cut at 2021-01-01, 2024-01-01 and 2026-11-01 (PREREG 7.5's look-ahead cuts) | both functions, both ports: the full run's values on every bar before the cut |
| The third opinion `external._supertrend` | its own Wilder ATR, and fed port A's ATR | the same flip bars from bar 10 on; the same trend from bar 9 on |
| ST-PINE against the script's port under its `ta.supertrend`-like readings | port A's documented relation (its docstring) | holds on every bar: same trend and events, same line from bar 1 on |
| Gold and BTC: the readings that change nothing (section 4) | the `>=` ratchet and flip, the current band, the zero fallback, the start down | as section 4 says, on every bar |
| Port B's own real-bar test (gold and BTC) | the script's invariants as before; ST-PINE's: study 1's ATR, the manual's steps in a vectorised form, the warm-up map, the events, a cut | all hold |

**What was compared on synthetic bars (ST-PINE).** All identical, bit for bit:
- **The contract.** The same keys, dtypes, signature and defaults in both ports. The same inputs are refused (bad bars,
  bad periods and factors, bools, strings, extra keywords) and the same are accepted.
- **Both ports' own tests, replayed.** Every case of each port's own ST-PINE tests (`test_pine*`: 59 in port A's file,
  36 in port B's) runs as written. Meanwhile each of its calls is also made in the other port and compared. That is 729
  calls from port A's tests and 1,671 from port B's, so the hand paths of both are checked in both.
- **Random series.** 1,500 of them, of six kinds: walks, trends, flat runs, gaps, exact ties and prices through zero.
  `atr_period` runs from 1 to 100, and `factor` from -3 to 10, with 0 and -0.0 included.
- **Built for the exact cases.** Tie walks, on which closes sit exactly on the bands on hundreds of bars and the two
  bands meet. Flat runs. A wide first ATR bar. Frozen stretches, where ST-PINE parts from the script's
  `ta.supertrend`-like readings.
- **Short series and truncation.** Every series of 0-30 bars under six input sets. Cuts in the warm-up, at the first
  events and at the end, with changed bars after the cut.
- **Magnitudes beyond any chart.** 120 series at 1e-310 to 8e307, with factors of ±1e300 so that the bands overflow.

**Is it sharp?** One misreading at a time was planted in memory, and the synthetic ST-PINE part was run against it.
- Port B's seven alternatives (`PINE_READINGS`): the flip against the previous band, a reset at a tie, the raw
  fallback, the start test on this bar's ATR, the start up, the previous trend from the direction, and `>=` in the
  flip.
- Ten misreadings of port A, through its own test transcription (`PineReference`): the same seven, plus the order-free
  `max` / `min` of the script, an SMA ATR and the built-in's sign.
- Each of the 17 is caught: 4 to 125 of the 131 synthetic ST-PINE tests fail. Unplanted, all 131 pass.

**The counts on `dv`** (the harness's decision bars: they close after 2021-01-01 00:00 and fill before 2026-11-13
00:00). Gold's and BTC's are those of section 7, unchanged on load3's bars. The claim markets' are new, and recorded in
the test for both ports. Counts only.

| Series | Bars | Buys / sells | Flips a year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 9,419 | 127 / 127 | 43.3 | 41 | 44 | 55 | 36 | 43 | 35 |
| GBPUSDm 4H | 9,434 | 133 / 134 | 45.5 | 50 | 35 | 48 | 45 | 44 | 45 |
| USDJPYm 4H | 9,431 | 127 / 126 | 43.1 | 45 | 43 | 54 | 34 | 42 | 35 |
| USTECm 4H | 9,191 | 143 / 143 | 48.8 | 49 | 54 | 54 | 46 | 42 | 41 |

- About 0.8 to 0.9 flips a week on 4H, as on gold and BTC.
- USTECm 4H has one bar that closes inside the span but has no M1 bar between its close and the cut. Its fill would
  come after the cut, so it is not a `dv` bar. No other series has one.

**ST-PINE against the script on `dv`.**

| Series | `dv` bars where the flips differ | where the trend differs | where the line differs (by its bits) |
|---|---|---|---|
| each of the ten series | 0 | 0 | 0 |

- ST-PINE's buys, sells and yearly counts on `dv` are therefore the script's, on every series: the tables above and in
  section 7.
- On `dv`, ST-PINE is the script, bar for bar. This confirms with the reviewed ports what section 6 found with a
  scratch transcription, and the check now runs in the test for both ports.
- Nothing is said here about windows outside `dv`.

**The one divergence: an infinite true range.**
- **Where.** It is in the ATR, which both functions share. A true range is a difference of two prices, so it is finite
  unless two prices of opposite signs lie more than about 1.8e308 apart. If it is infinite, Wilder's average can turn
  NaN:
  - with `atr_period` 1, its update is 1 × TR + 0 × the previous value, and 0 × ∞ is NaN;
  - inf - inf can arise only if the first bar's high lies below its low by that much (only the first bar's true
    range, its high - low, can be negative) and a later true range is infinite.
- **How the ports part.** From the next bar study 1's `tradeiq_ind.rma` keeps the NaN for good. Port B's call site
  instead takes the branch the reference `pine_rma` takes when its previous value is missing (the SMA of its own call
  site), and recovers.
- **Not fixed.** PREREG 5.6 makes the verified `tradeiq_ind.atr` port A's ATR, and that file is frozen. Port B's call
  sites are shared with `st`, whose `atr` output parts the same way. The test
  `test_pine_the_one_divergence_an_infinite_true_range` pins the case by hand.
- **No effect on the study.** Its prices are positive, so its true ranges are finite. The first reconciliation's tests
  of extreme magnitudes used positive prices only, which is why they could not meet the case.
- **No other mismatch.** Apart from it, nothing compared differs between the ports: not on synthetic bars, not on
  the ten real series, and not under any reading. Nothing needed fixing, so neither port file changed.

**What it means for the plan.**
- On `dv`, on gold and on BTC, ST-PINE's six rows (LS and LO on 1H, 4H and 1D, with F0, X0 and S2) read the same events
  as the ST base rows with F0, X0 and S2.
- So on every window inside `dv` (`d`, `v`, `dv`, `cw`, `cw-a`, `cw-b`) they would trade the same signals.
- The decision on the rows belongs to the plan's owner (section 9, item 2).

**Readings made here** (proposed for `DEVIATIONS.md`, before `run`):
1. **The span of the claim markets' counts.** PREREG 3.1 defines `dv` for gold and BTC. The claim markets' counts use
   the same span (2021-01-01 to 2026-11-13) with the same decision-bar rule.
2. **The comparison with the script.** "ST-PINE against ST on `dv`" counts the `dv` decision bars on which a buy or a
   sell is on one and not the same on the other. The trend and the line (by its bits) are compared on the same bars.
3. **The ATR's domain.** The bit-for-bit agreement holds for bars whose true ranges keep Wilder's average out of NaN:
   no infinite true range with `atr_period` 1, and no first bar whose high lies 1.8e308 below its low. The study's
   bars are inside it.
4. **Input types.** Port A accepts any real number type as `factor` and `atr_period` (a `fractions.Fraction`, for
   example), while port B accepts Python and numpy ints and floats only. This holds for `st`'s inputs too. No value is
   affected, since the study passes floats and ints. It is not changed here: these helpers belong to `st`, which was
   reconciled earlier.
5. **More checks on more series.** The third opinion and the truncation check now run on the claim markets too, with
   the truncation check at three cuts. They report pass or fail only.
6. **The load's end.** The fixtures give `load3` the end 2026-11-13 explicitly. That is its own default before both
   freezes, and it keeps the reconciliation on PREREG 5.6's span after them too.
7. **The volume.** `st` is run with the PREREG's volume (BTC's Binance volume from load3's klines, the others' tick
   volume), and compared with the other source and with none. The script reads no volume, so this only shows that
   (PREREG 5.6: "with both BTC volume sources where volume is read"). `pine_supertrend` takes no volume.
8. **The store.** The fixtures clear `ALCADEIAS_STORE_DIR` while they load, so the repository's own store is read, as
   in the PPST reconciliation.

**Not changed by this work** (the port files change only to fix a mismatch, and there was none):
- Two docstrings are now out of date. Port A's module docstring still says that ST-PINE's reconciliation with port B
  "is still to come". Port B's still says its ST-PINE "has not been run on market data here".
- Port B's docstring still names study 2's loader as the source of its measurements and of the first reconciliation.
- Port B's section "What the readings change on our bars" still holds the whole-series counts that PREREG 11, item 9,
  lists, and so does section 7 of this note. They stay as written (PREREG 11, item 9).

**Running it.** All three test files pass together through the study's memory lock: 478 tests in 52 s, at a peak of
1.8 GB of memory, none skipped.
- That is 221 in the reconciliation (56 of them on the real bars), 171 in port A's file and 86 in port B's (2 on the
  real bars).
- Without the real bars (`-k "not real_bars"`), 420 pass in 18 s.
- The static scan passes as well: 168 tests, none skipped.
