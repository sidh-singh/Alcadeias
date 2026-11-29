# Pivot Point SuperTrend (LonesomeTheBlue): how it was ported, and how the two ports were reconciled

Written 29 Nov 2026, before any rule of study 4 was run for profit or loss. This is for a reader who trades but does
not read Pine Script, TradingView's language. Everything below is about indicator values and event counts. No PPST
rule has been run and no profit or loss has been computed.

- **The code:** `backtesting/research/tradeiq3_ind_ppst.py` (port A, the production module).
- **The second port:** `tests/tradeiq3_oracle_ppst.py` (port B, kept as the oracle).
- **The tests:**
  - `tests/test_tradeiq3_ind_ppst.py`: the reconciliation;
  - `tests/test_tradeiq3_ind_ppst_a.py` and `tests/test_tradeiq3_ind_ppst_b.py`: each port's own tests.
- **The plan:** `PREREG.md` section 6.2 (the PPST rows), 5.6 (the ports), 3.1 and 3.4 (the windows, and what may be
  printed here), reading 14 (pivot ties).
- **The spec:** `survey/spec_ppst.md` ("trap N" below is a row of its section 8).
- **The script:** "Pivot Point SuperTrend", Pine v4, MPL-2.0, © LonesomeTheBlue: the owner's copy
  `Pivot Point SuperTrend Indicator.rtf` (sha256 `4ec2f847…3646`, as in the spec). Line numbers (l.N) are those of its
  plain-text conversion (`textutil -convert txt`, 70 lines). It is third-party code: cited here, never copied, and not
  in this repository.

**The bottom line.**
- Two ports were written from the script and the spec, without seeing each other's code.
- On the 1H, 4H and 1D bars of XAUUSDm and BTCUSDm, from each data start (gold 2016-01-03, BTC 2018-01-01) to
  2026-11-13, the two ports give the same numbers, bit for bit (the sign of zero included), on all 15 outputs and on
  every bar. That holds under the script's own readings and under each of the 14 alternative readings, the three
  other pivot-tie readings included. No tolerance was needed anywhere.
- They also agree on every input of both ports' own test suites (3,078 calls), on about 50,000 random synthetic
  series and on every hand-made trap of the spec.
- The reconciliation found one mismatch. It was in port B and is fixed. It can only appear when a value overflows to
  infinity (prices near 1.8e308), so it changes no number in this study (section 5).
- The test is sharp: each of 25 misreadings planted in port B makes it fail; 17 of them already fail on the real bars
  (section 3).
- Every reading the script leaves open is settled by the spec and the plan. Section 4 counts what each alternative
  would change on `dv` (2021-01-01 to 2026-11-13), the only window counted here.

## 1. What the script computes

All settings are the script's defaults (l.6-8): pivot period 2, ATR factor 3, ATR period 10. Only 24 of the 70 lines
compute anything (l.15-16, 23-30, 33-34, 37-43, 52-53, 58-61); the rest are inputs, plots, labels and alerts.

1. **Swing points (l.15-16).** A bar is a pivot high when its high is strictly above the highs of the 2 bars before
   it and the 2 bars after it. A pivot low is the mirror image with the lows.
   - The script learns of a pivot only at the close of the second bar after it (the "confirmation bar"), and stores
     it there. So a pivot is always 2 bars old when it is used.
   - There is no pivot before bar 4: the test needs 5 bars.
2. **The centre line (l.23-30).** A running average of the pivots.
   - The first pivot starts it. After that, on each confirmation bar, centre = (centre × 2 + pivot) / 3: each new
     pivot weighs one third and the old centre two thirds.
   - On a bar that confirms a pivot high and a pivot low at once (an outside bar), only the high enters (l.24).
   - Between confirmation bars the centre does not move.
3. **The bands (l.33-34).** Up = centre − 3 × ATR(10) and Dn = centre + 3 × ATR(10). The ATR is Wilder's average of
   the true range, TradingView's built-in `atr`.
4. **The ratchet (l.37-41).** The lower band TUp only rises while price holds above it: TUp = max(Up, previous TUp)
   when the previous close was above the previous TUp, else TUp = Up. The upper band TDown mirrors it.
5. **The trend (l.42).** +1 when the close is above the previous bar's TDown; −1 when it is below the previous bar's
   TUp; otherwise the trend is unchanged. It starts at +1. Unlike Kivanc's Supertrend, the test does not look at the
   current trend: it is the same test in either trend.
6. **The trailing line (l.43).** TUp in an up trend, TDown in a down trend, both of this bar. The script names it a
   trailing stop loss.
7. **The signals (l.52-53, l.68-70).** A **Buy** is the bar on which the trend turns +1, a **Sell** the bar on which it
   turns −1. "Trend Changed" is either one. Buys and sells alternate. These are the PPST rows' signals (PREREG 6.2).
8. **Support and resistance (l.58-61).** The last pivot low and the last pivot high, held until the next one. Nothing
   reads them.

**Display only, not computed by the ports:** the "H" / "L" pivot labels and the support / resistance circles, which
the chart draws 2 bars back (an offset of −prd bars, l.19-20, 64-65); the line's colour, which is none on a flip bar,
so the plot shows a gap there (l.46); the centre-line plot (l.49); the Buy / Sell labels, drawn at the line
(l.54-55).

**Timing.**
- Every value of bar t is final at bar t's close and uses bars 0 .. t only.
- A pivot moves the centre, the bands and the line on its confirmation bar. It can move the trend only from the next
  bar, because the trend test reads the previous bar's bands.
- So the level that the next bar's trend test uses is known one bar ahead: a stop at the line during bar t + 1 is the
  intrabar version of the close-based flip (the plan's XTL exit).
- On an old TradingView chart the pivot labels and circles sit on the pivot bar, 2 bars before they existed: a visual
  look-ahead only. The ports never shift any data.
- On TradingView's live, still-forming bar every value can change until the close. Closed bars never change.

## 2. The contract

`ppst(o, h, l, c, v=None, *, prd=2, factor=3, pd=10, <readings>)` returns a dict with exactly these keys, in this
order. Each value is a numpy array with one value per bar, oldest first: the value at that bar's close, NaN where
Pine has na. "First" is the first bar with a value under the defaults; f is the confirmation bar of the first pivot.

| Key | Dtype | Value at bar t (script lines) | First |
|---|---|---|---|
| `ph` | float64 | the pivot high confirmed on bar t: the high of bar t − 2 (l.15) | bar 4 at the earliest |
| `pl` | float64 | the pivot low confirmed on bar t (l.16) | bar 4 at the earliest |
| `centre` | float64 | the centre line after this bar's update (l.23-30) | f; never NaN after it |
| `atr` | float64 | ATR(10), Wilder's RMA seeded with the mean of the first 10 true ranges; study 1's `tradeiq_ind.atr` bit for bit (l.33-34) | bar 9 |
| `up`, `dn` | float64 | centre ∓ 3 × ATR (l.33-34) | max(9, f) |
| `tup`, `tdown` | float64 | the ratcheted bands (l.40-41) | max(9, f) |
| `tsl` | float64 | the trailing line (l.43) | max(9, f) |
| `support`, `resistance` | float64 | the last pivot low / high, held (l.60-61) | the first pivot of each kind |
| `trend` | int8 | +1 up, −1 down (l.42) | bar 0 (+1); the first change at max(9, f) + 1 at the earliest |
| `buy`, `sell` | bool | the trend turned +1 / −1 on this bar (l.52-53) | false on bar 0 |
| `change` | bool | the trend changed on this bar (l.70): always `buy` or `sell` | false on bar 0 |

- **Inputs** (the script's `minval` / `maxval`, l.6-8): `prd` an integer from 1 to 50, `factor` a finite number of at
  least 1 (the script writes the integer 3 with a step of 0.1; 3 and 3.0 give the same bits), `pd` an integer of at
  least 1. An integral float such as 2.0 is accepted for an integer; a bool or a string is refused.
- **Bars:** 1-D, equal lengths, finite (Pine's na bars are not ported). The script reads no open and no volume: `o`
  and `v` are checked but not read.
- **The readings.** Every alternative the spec names is a keyword whose default is the script as written. The two
  ports chose different names (only the keys were aligned in advance); the reconciliation maps them:

| Trap | Port A | Port B | Meaning of the alternatives |
|---|---|---|---|
| 1 | `ties`: strict, left, right, both | `ties`: the same | an equal neighbour allowed on the older side, the newer side, or both |
| 2, 13 | `pivot_bar`: confirmation, candidate | `pivot_at`: confirmation, pivot | the pivot stored on its own bar: a 2-bar look-ahead |
| 3 | `lastpp`: ph, pl, both | `both_pivots`: ph, pl, ph_pl, pl_ph | on an outside bar: the low wins; both enter in turn (port B also has the low first) |
| 5 | `centre_formula`: script, step, weights | the same | centre + (pivot − centre) / 3; (2/3) × centre + pivot / 3 |
| 6 | `bands_centre`: current, previous | `band_centre`: the same | the bands from the previous bar's centre |
| 7 | `ratchet`: script, nz | `ratchet_nz`: False, True | a missing previous band replaced by 0 in the ratchet |
| 8 | `trend_bands`: previous, current | the same | the trend test against this bar's bands |
| 8 | `trend_test`: script, conditioned | `trend_rule`: the same | Kivanc's rule: the up test only from −1, the down test only from +1 |
| 10 | `line_bands`: current, previous | `tsl_bands`: the same | the line drawn from the previous bar's bands |
| 16 | `start_window`: full, short | `pivot_window`: the same | a pivot window cut short at bar 0 |

## 3. What was compared, and how

- **The bars.**
  - `tradeiq2_market.load(symbol, end="2026-11-13")`, whose end is exclusive, then `Context(mk).bars(tf)`. The last
    M1 bar read is 2026-11-12 23:59; nothing at or after 2026-11-13 00:00 UTC was loaded (PREREG 3.3).
  - Gold from 2016-01-03 23:00 (its 2016 warm-up months), BTC from 2018-01-01 00:00: 63,998 / 17,297 / 2,796 gold and
    77,495 / 19,390 / 3,233 BTC bars (1H / 4H / 1D), all complete.
  - The script reads no volume, so the Binance klines were not loaded. The tick volume, passed as `v`, changes no bit.
- **What had to agree.**
  - All 15 outputs on every bar: floats by their 64 bits (so 0.0 and −0.0 differ) with NaN on the same bars; the
    trend and the signals exactly.
  - This under the script's readings and again under each of the 14 alternatives (PREREG 5.6 asks for the tie
    readings; the others are the spec's traps).
  - The event tables of spec 9: every pivot (high or low, its bar, its confirmation bar, its value) and every flip
    (bar, side, the line on that bar), each port's own table function on its own output.
  - The `dv` counts of section 6, recorded in the test as constants for both ports, and the tie readings' counts.
- **Every input of both ports' own tests.** Each own test runs as written, while each of its calls to `ppst` is also
  made in the other port, with the reading keywords mapped, and compared bit for bit: 832 calls in port A's 103 test
  cases and 2,246 in port B's 67. The 82 calls with port B's `both_pivots="pl_ph"` have no port A counterpart. This
  covers every hand-made trap of both ports, including the exact ties at the ratchet and the trend test, crossed
  bands, negative bands, pivots of exactly 0 and the short window at the start. (One port A test drives port A's
  ratchet loop directly, without `ppst`; its end-to-end twin on bars is compared.)
- **Synthetic bars** in the test file:
  - 352 random series of eleven kinds (gold-like walks; BTC-like walks on a 0.01 grid; 0.5 and whole-number grids,
    where equal neighbours are common; flat runs with zero ranges; constant markets; gaps between close and open;
    outside bars; long wicks; prices near 1, where the lower band is negative; prices crossing 0, with pivots of
    exactly 0 and −0.0 from rounding), with random inputs inside the script's ranges and random readings, each also
    cut to a random length;
  - the 26 hand-made series of both ports' tests (and a few more) under every reading, three input sets each;
  - closes set exactly onto the level the trend test or the ratchet compares them with, and one float either side
    (more than 500 ties per seed);
  - crossed bands: 90 spikes with factor 1 or 1.5 and a long ATR, 46 of them with crossed bands;
  - series of 0 to 20 bars, inputs at their bounds (prd 50, pd 500, factors from 1 to 1e300), volume that is NaN.
- **In scratch, at the reconciliation** (not part of the test file): 47,638 more random cases (17,638 with a close
  forced onto a compared level, 627 with crossed bands) before and after the fix of section 5, and 3,000 overflowing
  cases: all equal after the fix.
- **Is the test sharp?** Port B was misread on purpose, one misreading at a time (a text change to a scratch copy),
  and the reconciliation file was run against each copy. Every one of the 25 fails it:

| Misreading of port B | Fails on the real bars? | Fails on the synthetic, hand-made and replayed inputs? |
|---|---|---|
| ties left / right / both (trap 1) | yes, all three | yes |
| the low first on an outside bar; both pivots in turn (trap 3) | yes | yes |
| centre + (p − c) / 3; (2/3) c + p / 3 (trap 5) | yes (the values; no flip moves) | yes |
| the bands from the previous centre (trap 6) | yes | yes |
| `nz` in the ratchet (trap 7) | no: no band is negative | yes |
| the trend test against this bar's bands (trap 8) | yes | yes |
| Kivanc's trend-conditioned test (trap 8) | no: the bands never cross | yes |
| the down test before the up test (trap 8) | no: the bands never cross | yes |
| the line from the previous bands (trap 10) | yes | yes |
| a pivot used on its own bar (traps 2, 13) | yes | yes |
| a shortened window at the start (trap 16) | yes | yes |
| the up test with ≥; the down test with ≤; the ratchet with ≥ | no: no exact tie occurs | yes |
| the trend starting at −1 (trap 9) | yes | yes |
| a pivot of 0 counted as a pivot (trap 4) | yes (through `change`, which uses the same rule) | yes |
| the ATR's average seeded with its first value; an EMA's weight in it | yes | yes |
| the support taken from the highs | yes | yes |
| no pivot on bar 2p (a window off by one) | no | yes |
| max(na, x) = x again (the mismatch of section 5) | no | yes (the overflow tests) |

- **Running it.** All three test files pass together: 418 tests (103 of port A's, 69 of port B's, 246 of the
  reconciliation) in about 60 s, at a peak of 1.6 GB of memory. The reconciliation alone takes about 50 s.

## 4. The readings, with what each alternative changes on `dv`

The counts are on the `dv` bars (section 6) of the study's bars, port A and port B being identical. "Flips not
shared" counts the flips (bar and side) found by one reading and not the other. The six numbers are gold 1H / 4H /
1D, then BTC 1H / 4H / 1D. Counts only: never a profit or a loss.

| # | Item (lines) | Reading used | Evidence | The alternative, and what it changes on `dv` |
|---|---|---|---|---|
| 1 | **Pivot ties** (l.15-16; trap 1) | Strict on both sides: the pivot must beat all 4 neighbours | PREREG reading 14, study 2's reading (MSD-P5, WYCKOFF-P6). TradingView does not document ties | Equal values allowed on the older / newer / both sides add 7 / 7 / 14 pivots on gold 1H and 2 / 1 / 3 on BTC 1H, none on the other four series. Flips not shared: 0 / 2 / 2 on gold 1H (35 trend bars), none anywhere else. The line moves on 1,782 / 2,038 / 2,353 gold 1H bars and 503 / 247 / 505 BTC 1H bars |
| 2 | Confirmation delay (l.15-16; traps 2, 13) | The pivot is stored on its confirmation bar, 2 bars after the pivot bar, with the pivot bar's value | Pine's `pivothigh`, with prd bars on each side, returns its value prd bars late | Storing it on the pivot bar reads 2 bars of the future. Flips not shared: 168 / 46 / 2 and 214 / 58 / 12 |
| 3 | Pivot high and low on one bar (l.24; trap 3) | Only the high enters the centre; both update support and resistance | l.24 takes the pivot high when the bar has one, and the pivot low only otherwise | Such bars: 182 / 173 / 10 and 276 / 105 / 23. The low first: flips not shared 60 / 46 / 6 and 82 / 22 / 6. Both in turn, the high first: 38 / 38 / 2 and 60 / 16 / 4; the low first (port B only): 28 / 24 / 2 and 36 / 12 / 2 |
| 4 | A number used as a condition (l.24-25, 60-61; trap 4) | Pine v4: true when it is neither na nor 0, so a pivot of exactly 0.0 counts as no pivot | Pine v4's rule for numbers in conditions | No pivot is 0 on these bars (prices are never 0): no change |
| 5 | Centre arithmetic (l.23-30; trap 5) | `var`, na until the first pivot; then ((centre × 2) + pivot) / 3: an exact doubling, one rounded addition, one rounded division | As written; no fused multiply-add (checked in both ports) | The same number written as centre + (pivot − centre) / 3 changes the last bits of the centre on 15,065 / 3,960 / 706 and 21,295 / 5,469 / 851 bars; as (2/3) × centre + pivot / 3 on 26,043 / 6,875 / 1,023 and 34,598 / 8,709 / 1,396. Not one flip moves |
| 6 | Order within a bar (l.23-34; trap 6) | The centre first, then the bands from this bar's centre, then the trend | Statement order | Bands from the previous bar's centre: flips not shared 120 / 44 / 0 and 140 / 58 / 2 |
| 7 | No fallback in the ratchet (l.40-41; trap 7) | While the previous band is na the test is false and TUp = Up; v4's `max` / `min` with na give na | As written: no `nz` | An `nz` to 0 changes nothing at all: no band is negative on these bars |
| 8 | The trend test (l.42; trap 8) | The previous bar's bands; strict; the up test first; no condition on the current trend | As written | This bar's bands: flips not shared 10 / 0 / 0 and 4 / 2 / 0 (31 / 0 / 0 and 2 / 40 / 0 trend bars). Kivanc's trend-conditioned test differs only after crossed bands: there are none on `dv`, so no change |
| 9 | The start (l.42; trap 9) | +1 on bar 0 (l.42 falls back to 1 when there is no previous trend) | As written | A −1 start lasts only until the first close beyond a band (January 2016 for gold, January 2018 for BTC): no change on `dv` |
| 10 | Which bands the line shows (l.43; trap 10) | This bar's TUp / TDown | As written | The previous bar's bands: the line moves on 11,404 / 2,805 / 462 and 16,113 / 3,864 / 663 bars (it lags by one bar); no flip moves |
| 11 | The factor (l.7; trap 11) | The integer 3, accepted as any number ≥ 1 | 3 × A and 3.0 × A are the same double | None at the default |
| 12 | The ATR called twice (l.33-34; trap 12) | One value | Both calls are the same function of the same bars | None |
| 13 | Display offsets (l.19-20, 64-65; trap 13) | Never applied to the data | Display only | As reading 2 |
| 14 | The colour gap on flip bars (l.46; trap 14) | The line has a value on every bar | Display only | None |
| 15 | The change of the trend on bar 0 (l.70; trap 15) | na, so false | Pine: `change` of the first bar is na | Bar 0 is not in `dv`: none |
| 16 | The window at the start (l.15-16; trap 16) | No pivot before bar 2p = 4 | The window needs 2p + 1 bars | A window cut at bar 0 adds pivots on bars 2-3 only: no change on `dv` |
| 17 | The ATR (l.33-34) | Wilder's RMA of the true range (bar 0: high − low), seeded on bar 9 with the mean of the first 10 true ranges, each divided by 10 and added newest first; then α × TR + (1 − α) × previous, α = 1/10 | TradingView's reference `pine_atr` / `pine_rma`; study 1's `tradeiq_ind.atr`, which both ports equal bit for bit (spec 3.5) | Seeded with the first true range instead: the last difference is in 2016-2018; none on `dv` |
| 18 | Where the history starts | Each data start: gold 2016-01-03, BTC 2018-01-01 | Spec 4: "run from the data start, with at least 500 bars of warm-up"; PREREG 5.6 | A chart starting on 2019-01-01 gives the same bits on every `dv` bar of all six series. Starting on 2020-07-01 changes values (never a flip) on up to 197 gold 1D bars, to 2021-10-08, and up to 197 BTC 1D bars, to 2021-07-20. Starting on 2020-12-01 changes values on gold 4H (to 2021-02-16), BTC 4H (to 2021-01-27), BTC 1D (to 2021-10-17) and gold 1D (to 2022-03-24, with 1 flip not shared) |
| 19 | A NaN made by the arithmetic (l.26, 33, 40-41) | It is na: Pine's float na is NaN | The Pine v4 reference describes `na(x)` as a test for NaN and `nz` as the replacement of NaN values | Only an overflow to infinity makes one (prices near 1.8e308): no bar of the study reaches it (section 5) |

**How close the data come to the tests.** On `dv` no close ever equals the band it is compared with, in the trend
test or in the ratchet. The nearest is 3.1e-7 of the price (gold 1H), more than a billion times the rounding error of
a double. So no order of the float operations, here or in TradingView's native code, could move a flip; the centre
formulas of reading 5 show it in practice, changing tens of thousands of last bits and no flip.

## 5. Mismatches found, and how each was resolved

**One mismatch: a NaN made by the arithmetic was not na in port B (l.26, l.33, l.40-41).**
- **What happens.** A NaN can come out of finite bars only through an overflow: when the centre doubles past the
  largest double (about 1.8e308) and 3 × ATR overflows too, Up = inf − inf = NaN (l.33). In Pine a float na is
  NaN, so this Up is na, and the larger of Up and the previous TUp (l.40) is na (v4's `max` with na is na, spec 3.2).
- **Port A** tests for NaN in its loops, so it returned na.
- **Port B** represents na as Python's `None` and tested only for `None`. Its `max` returned the other argument for a
  NaN (`a if a >= b else b` takes b when a is NaN), so TUp and the line were 7.5e307 where Pine has na. The same hole
  affected three more places:
  - `nz` left a NaN as it was (in the `nz` ratchet reading);
  - the centre's na test (l.26) did not restart a NaN centre (inf − inf under the "step" formula) at the next
    pivot (l.27);
  - its check that its two ATR call sites (l.33-34) agree raised an error, since NaN != NaN.
- **Who was right.** Port A. By l.40-41 the larger (smaller) of an na band and a number is na, and by l.26-27 an
  na centre is restarted by the next pivot; Pine's float na is NaN.
- **The fix.** Port B has an `na(x)` test (`None` or NaN), used by its `max`, `min`, `nz`, truthiness, the centre's
  na test and the call-site check. Its ATR was left as it was on purpose. After an overflow with an ATR period
  of 1, the average carries a NaN on (0 × inf), as study 1's `tradeiq_ind.rma` does, which both ports must equal
  bit for bit (spec 3.5). TradingView's `pine_rma` would restart it instead (section 7).
- **How it was found.** By probing values at the edge of the doubles (prices of 1e306 to 1.7e308) in scratch.
  Before the fix, 570 of 3,000 random overflowing cases differed and 427 raised an error in port B; after it, none.
- **The tests.**
  - The reconciliation has the two hand-computed cases: four bars where TUp(3) must be na, and ten bars where the
    "step" centre turns NaN on bar 6 and restarts at 9e307 on bar 8. It also compares 240 random overflowing cases.
  - Port B's own tests gained the same two cases (`test_a_nan_made_by_the_arithmetic_is_na`).
- **Effect on the study: none.** No market price comes near 1e307. On the real bars every output of port B is the
  same before and after the fix, and equal to port A's.

**No other mismatch.** Every real-bar series, every reading, every random case and every own-test input agreed bit
for bit from the first run. None of the arithmetic needed aligning: both ports follow the script's order of
operations and TradingView's reference code for the ATR.

**Differences that are not mismatches** (outside the shared contract):
- **Port B's extra reading.** `both_pivots="pl_ph"` (both pivots of an outside bar in turn, the low first) has no
  port A counterpart. It is no row's input; on `dv` it would change the flips as row 3 of section 4 shows.
- **Input types.** Port A also takes a `Decimal` or a 0-d numpy array for a number (it converts with `float`); port B
  asks for a real number and refuses them. Every input a caller passes (int, float, numpy scalars, `Fraction`) is
  taken alike, and both refuse the same bad inputs (tested).
- **Signed zeros inside the true range.** On a tie between −0.0 and +0.0, port B's `max` keeps its first argument and
  numpy's keeps +0.0. That can only happen with prices of exactly 0, and it never reaches an output: the ATR's sums
  turn either zero into +0.0 (tested on bars with −0.0 prices).
- **The ports' own notes.** Port B's docstring gives its event counts over the full span, from each data start.
  PREREG 3.4 lets this file print counts from `dv` only, so they are not repeated here. Port A's docstring now records
  the reconciliation.

## 6. Event counts per symbol and timeframe on `dv` (2021-01-01 to 2026-11-13)

**The data.**
- The study's bars; values from port A and port B, which are identical.
- `dv` is PREREG 3.1's window. A bar counts when it closes after 2021-01-01 00:00 UTC and its fill (the first M1 bar
  at or after its close) comes before 2026-11-13 00:00. That is the harness's rule for decision bars; on these bars
  it is exactly the bars closing inside that span.
- A bar counts in the year its period ends in (its close minus one second); 2026 ends on 13 November. The window is
  2,142 days, 5.86 years.
- Counts only: no rule was run and no profit or loss was computed.

**The columns.**
- **Flips:** buys / sells, and both per year.
- **Gaps:** bars between consecutive flips, p25 / median / p75.
- **Pivots a year:** highs and lows together; **both:** bars that confirm a pivot high and a pivot low at once.
- **Centre step:** the median move of the centre at a pivot, in ATR.
- **Crossed:** bars whose previous TUp is above their previous TDown.
- **Supertrend:** the flips a year of Kivanc's Supertrend (ATR 10, factor 3) on the same bars, for comparison
  (spec 9). They come from study 4's Supertrend port A, `tradeiq3_ind_st.py` (its own reconciliation was under way
  when this was written); `external._supertrend` gives the same counts.

| Series | Bars | Flips (buys / sells) | Flips a year | Gaps | Trend up | Pivots a year | Both | Centre step | Crossed | Supertrend flips a year |
|---|---|---|---|---|---|---|---|---|---|---|
| Gold 1H | 34,626 | 281 / 282 | 96.0 | 28 / 47 / 83 | 52.9% | 1,588 | 182 | 0.50 ATR | 0 | 146.5 |
| Gold 4H | 9,368 | 74 / 75 | 25.4 | 25.75 / 50 / 82 | 55.4% | 461 | 173 | 0.52 ATR | 0 | 40.8 |
| Gold 1D | 1,512 | 10 / 10 | 3.4 | 39.5 / 51 / 86 | 64.0% | 68 | 10 | 0.48 ATR | 0 | 6.7 |
| BTC 1H | 51,235 | 396 / 397 | 135.2 | 26 / 49 / 82 | 50.0% | 2,463 | 276 | 0.45 ATR | 0 | 195.9 |
| BTC 4H | 12,815 | 99 / 100 | 33.9 | 27 / 52 / 83 | 50.9% | 624 | 105 | 0.47 ATR | 0 | 50.3 |
| BTC 1D | 2,136 | 17 / 18 | 6.0 | 22.25 / 56.5 / 76.75 | 55.7% | 101 | 23 | 0.49 ATR | 0 | 9.4 |

**The signals per year** (buys / sells; the 2026 column ends on 13 November):

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | All |
|---|---|---|---|---|---|---|---|
| Gold 1H | 45 / 45 | 51 / 51 | 49 / 50 | 49 / 48 | 45 / 46 | 42 / 42 | 281 / 282 |
| Gold 4H | 11 / 11 | 16 / 16 | 11 / 11 | 13 / 14 | 12 / 12 | 11 / 11 | 74 / 75 |
| Gold 1D | 3 / 2 | 2 / 2 | 3 / 3 | 0 / 1 | 1 / 0 | 1 / 2 | 10 / 10 |
| BTC 1H | 59 / 60 | 63 / 63 | 73 / 72 | 69 / 69 | 74 / 74 | 58 / 59 | 396 / 397 |
| BTC 4H | 17 / 18 | 15 / 15 | 16 / 16 | 17 / 17 | 21 / 20 | 13 / 14 | 99 / 100 |
| BTC 1D | 2 / 3 | 3 / 3 | 4 / 3 | 3 / 3 | 2 / 3 | 3 / 3 | 17 / 18 |

**Pivots on `dv`** (highs / lows; the tie readings of PREREG reading 14):

| Series | Strict (the script's) | Left | Right | Both |
|---|---|---|---|---|
| Gold 1H | 4,631 / 4,683 | 4,634 / 4,687 | 4,635 / 4,686 | 4,638 / 4,690 |
| Gold 4H | 1,349 / 1,357 | the same | the same | the same |
| Gold 1D | 202 / 198 | the same | the same | the same |
| BTC 1H | 7,233 / 7,210 | 7,234 / 7,211 | 7,234 / 7,210 | 7,235 / 7,211 |
| BTC 4H | 1,842 / 1,818 | the same | the same | the same |
| BTC 1D | 295 / 299 | the same | the same | the same |

- **1D is thin.** Gold has 10 buys in almost six years (none in 2024) and BTC 17.
- **The gold 1D trend is up on 64% of the bars**, the most of the six series.
- **The tie readings hardly matter here**, unlike on the spec's synthetic 0.5 grid: real highs and lows are rarely
  exactly equal within 5 bars, and on 4H and 1D never on `dv`.

## 7. What may still differ from TradingView

1. **Pivot ties.** TradingView does not document whether an equal neighbour breaks a pivot. The strict reading is the
   plan's (reading 14). On `dv` the other readings move 2 flips of gold 1H and nothing else (section 4, row 1). One
   chart on TradingView with two equal highs side by side would settle it.
2. **The bars themselves.**
   - TradingView's Exness charts are assumed to show the bid, as the plan does.
   - Our bars are built from Exness's tick archive on UTC boundaries, a short UTC day merged into the next.
   - TradingView's 4H and 1D bars for a broker symbol may follow the broker's session instead, and its feed may differ
     tick by tick. So a pivot or a flip can fall on another bar than on a TradingView chart, most likely on 4H and 1D.
3. **The ATR's last bits.** `atr` is native code on TradingView; the ports follow its published reference code. Any
   difference would be in the last bits, and section 4 shows that the closes never come within rounding of a test.
4. **The history start.** It is forgotten in time: a chart starting two years before `dv` gives the same bits on
   every `dv` bar (section 4, row 18). The ports start at the data start, years earlier.
5. **The live bar.** TradingView recomputes the forming bar on every tick, so a Buy or a Sell, and its alert, can
   appear and vanish before the close. Closed bars never change.
6. **Overflowing values** (no market reaches them). After an overflow with an ATR period of 1, the ports' ATR carries
   a NaN on, where TradingView's reference `pine_rma` would restart its average. Both ports and study 1 do the same,
   as the spec requires.

## 8. Readings that add to the plan (proposed entries for `DEVIATIONS.md`)

These change no number of the study. They are written before any PPST result exists.

1. **PPST: a NaN made by the arithmetic is na.**
   - **What.** Spec 3.2 states Pine's na rules but not that a float NaN from the arithmetic (inf − inf) is na. Port A
     always treated it as na; port B now does too, in `max`, `min`, `nz`, conditions and the centre's na test.
   - **Why.** Pine's float na is NaN. This was the reconciliation's one mismatch (section 5).
   - **Affects:** nothing on the study's bars; only values that overflow to infinity.
2. **PPST: the ATR after an overflow.**
   - **What.** With an ATR period of 1 and a true range that overflows, the next ATR is NaN (0 × inf) and stays NaN.
     TradingView's `pine_rma` would restart its average from the next true range.
   - **Why.** Spec 3.5 requires study 1's `tradeiq_ind.atr` bit for bit, and that function carries the NaN on.
   - **Affects:** nothing; no row uses an ATR period of 1, and no market overflows.

## 9. Reconciliation of record (load3)

Written 29 Nov 2026, after the plan's freeze and before any rule of study 4 was run. This is the reconciliation the
plan requires on the shim's bars (PREREG 3.3, 5.6; 9.2, step 5). Sections 1-8 above describe the draft
reconciliation on study 2's loader bars and stay as written. Everything below is about indicator values and event
counts: no PPST rule was run and no profit or loss was computed. Counts come from `dv` only. Every check over the
whole span is reported as pass or fail only.

**What changed in the tests.**
- The real-bar fixtures of `tests/test_tradeiq3_ind_ppst.py` (the reconciliation) and
  `tests/test_tradeiq3_ind_ppst_b.py` (port B's own tests) load their bars through study 4's shim:
  `tradeiq3_market.load3(symbol, end="2026-11-13")`, then `Context3(mk).bars(tf)`.
  - The end is exclusive. It is `load3`'s own default before both freezes, written out so that the tests read the
    same bars after the freezes.
  - The last M1 bar read ends by 2026-11-13 00:00 UTC.
- The volumes are the ones `Context3` serves: every market's tick volume and, for BTC, the Binance volume of the
  klines that `load3` sets (PREREG 2.3).
- Port A's own tests (`tests/test_tradeiq3_ind_ppst_a.py`) use synthetic bars only, so there was nothing to move.
- No PPST test calls study 2's loader any more. `tests/test_tradeiq3_static.py` finds nothing in the three files and
  tolerates no draft load for `ppst`.
- Each real-bar check now reports pass or fail only.
  - A failure names the series, the reading and the keys that differ (for the recorded counts, the `dv` counts).
  - It prints no array, value, bar or count outside `dv`. A plain `assert` on an expression holding arrays would
    let pytest print them, from the data start.

**The series: ten.**
- Gold and BTC at 1H, 4H and 1D, from each data start of PREREG 2.1 (gold 2016-01-03, BTC 2018-01-01).
- The 4H bars of the four claim markets (PREREG 5.6, 6.11). EURUSDm, GBPUSDm and USDJPYm start in their first store
  month (2017-11), USTECm in its own (2020-06).
- All of them run to 2026-11-13 00:00 UTC, exclusive.

**What was compared, and the result.** Port A was compared with port B on every bar from each series' data start:
floats by their 64 bits with NaN on the same bars, the trend and the signals exactly.

| Check | Series | Result |
|---|---|---|
| All 15 keys under the script's readings | all ten | pass |
| The same under each of the 14 alternative readings, the three other tie readings included | all ten | pass |
| Each volume source as `v`, both ports: the tick volume, and on BTC also the Binance volume of `load3`'s klines | all ten | pass: no bit changes |
| The event tables: every pivot (kind, bar, confirmation bar, value) and every flip (bar, side, line) | all ten | pass |
| Truncation (5.6), both ports: each series cut after its last bar closing at or before 2024-01-01, and again at 2026-11-01 (PREREG 7.5's cuts) | all ten | pass |
| The recorded `dv` counts, both ports | all ten | pass. Gold and BTC are unchanged from section 6 |
| The `dv` counts of the three other tie readings, both ports | the six gold and BTC series | pass, unchanged from section 6 |
| No crossed bands and no pivot of exactly 0 on `dv` | all ten | pass |
| The bars themselves | all ten | pass: they start at the data start, nothing is at or after the cut, they are complete and finite, BTC's klines (and only BTC's) are set by `load3`, and every volume is finite |
| Port B's own real-bar checks: study 1's `tradeiq_ind.atr` bit for bit, the test file's independent formulation, the first values, the nesting of the tie readings, a cut inside `dv` | all ten | pass |

- **Identical.** Every comparison passed on the first run. No mismatch was found, nothing was fixed, and no tolerance
  was used.
- The synthetic, hand-made, overflow and own-test parts of the reconciliation (sections 2-5 of the test file) read no
  market bars. They were rerun with it and pass.
- **Running it.** All three files together ran 448 tests (272 in the reconciliation, 103 in port A's file, 73 in port
  B's). None was skipped. They took 86 s at a peak of 1.8 GB, through the agents' memory lock.

**Is the new test sharp?** Four misreadings were planted in copies of port B, each as a changed default. The copies
were kept in scratch, outside the repository. Only the real-bar tests were run against each copy:

| Misreading of port B | Caught on |
|---|---|
| Ties: an equal neighbour allowed on the older side (trap 1) | five of the six markets. On USTECm 4H the bars give this reading nothing to act on |
| The line drawn from the previous bar's bands (trap 10) | all six markets |
| The bands taken from the previous bar's centre (trap 6) | all six markets |
| A pivot used on its own bar, a look-ahead (traps 2, 13) | all six markets. The truncation check alone catches it on gold, BTC, GBPUSDm and USTECm |

**`dv` on the claim markets.**
- PREREG 3.1 defines `dv` for gold and BTC. On the claim markets the counts use the same span and the same rule: a
  bar counts when it closes after 2021-01-01 00:00 and its fill (the first M1 bar at or after its close) comes before
  2026-11-13 00:00.
- On nine of the ten series these are exactly the bars that close inside the span. On USTECm 4H one such bar is left
  out:
  - the store holds no USTECm M1 bar from 2026-11-12 00:00 to the cut;
  - so the 4H bar that opens on 2026-11-11 at 20:00 closes at 2026-11-12 00:00, and it would fill only after
    2026-11-13 00:00;
  - the test records this one bar (`_DV_EDGE`).

**The `dv` counts.**
- **Gold and BTC.** Section 6's tables hold on `load3`'s bars for both ports, unchanged: the flips and signals per
  year, the pivots, the bars with both pivots, and the pivots and flips under the tie readings.
- **The claim markets, 4H.** Both ports give the same counts, which are counted as in section 6. The window is 2,142
  days (5.86 years).

| Series | Bars | Flips (buys / sells) | Flips a year | Trend up | Pivots (highs / lows) | Pivots a year | Both | Crossed |
|---|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 9,419 | 78 / 79 | 26.8 | 46.7% | 1,306 / 1,321 | 448 | 105 | 0 |
| GBPUSDm 4H | 9,434 | 78 / 79 | 26.8 | 48.5% | 1,304 / 1,332 | 449 | 79 | 0 |
| USDJPYm 4H | 9,431 | 82 / 81 | 27.8 | 61.0% | 1,321 / 1,316 | 450 | 116 | 0 |
| USTECm 4H | 9,191 | 90 / 90 | 30.7 | 54.3% | 1,280 / 1,285 | 437 | 129 | 0 |

**The claim markets' signals per year** (buys / sells; the 2026 column ends on 13 November):

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | All |
|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 12 / 12 | 12 / 12 | 15 / 15 | 12 / 13 | 15 / 14 | 12 / 13 | 78 / 79 |
| GBPUSDm 4H | 12 / 12 | 11 / 12 | 15 / 14 | 13 / 14 | 16 / 15 | 11 / 12 | 78 / 79 |
| USDJPYm 4H | 16 / 15 | 12 / 13 | 14 / 14 | 13 / 13 | 16 / 15 | 11 / 11 | 82 / 81 |
| USTECm 4H | 16 / 16 | 14 / 15 | 17 / 16 | 17 / 18 | 14 / 14 | 12 / 11 | 90 / 90 |

- No bar of the claim markets' `dv` has crossed bands or a pivot of exactly 0. So the readings that act only there
  (traps 4 and 8) cannot act on these bars either.
- Their rows (6.11) are information only, and they read the script's readings alone.

**Readings this pass made** (proposed for `DEVIATIONS.md`; none changes a number of the study):
1. **`dv` on the claim markets.** PREREG 3.1 names only gold and BTC, so its span and rule are applied to the claim
   markets as they stand. The USTECm 4H edge bar falls out by that rule.
2. **Every alternative reading on the claim markets.** They are compared there too, although the claim rows read
   only the script's readings (6.11).
3. **"Both BTC volume sources where volume is read" (5.6).** PPST reads no volume. Both sources are passed to both
   ports to show that no bit changes.
4. **5.6's truncation check on the real bars.** Each series is cut after its last bar closing at or before each of
   7.5's cuts (2024-01-01, 2026-11-01), under the script's readings, for both ports.
5. **The load end is written out** as 2026-11-13, which is `load3`'s default before both freezes. So these tests read
   the same bars once both freezes exist.
6. **When a fixture skips.** It skips when the store lacks the series' first month or 2026-11, or when `load3` raises
   `FileNotFoundError` (the store or the klines are incomplete). The run of record had no skip.
7. **Real-bar checks report pass or fail only**, as described above.

**Open.**
- Section 3's table of 25 misreadings was run on study 2's loader bars. Four of those misreadings were planted again
  here, on `load3`'s bars.
- `DATA.md` part 1 (2.4, 3.7) has the job of listing USTECm's empty 2026-11-12 among the holes longer than an hour.
