# AlphaTrend (KivancOzbilgic): how it was ported, and how the two ports were reconciled

Written 29 Nov 2026, before any rule of study 4 was run for profit or loss. This is for a reader who trades but does
not read Pine Script, TradingView's language. Everything below is about indicator values and event counts. No AlphaTrend
rule has been run and no profit or loss has been computed. Event counts are given for `dv` (2021-01-01 to 2026-11-13)
only, as PREREG 3.4 asks; outside it only dates, bar counts of the warm-up and merge bars are given.

- **The code:** `backtesting/research/tradeiq3_ind_at.py` (port A, the production module).
- **The second port:** `tests/tradeiq3_oracle_at.py` (port B, kept as the oracle).
- **The tests:**
  - `tests/test_tradeiq3_ind_at.py`: the reconciliation;
  - `tests/test_tradeiq3_ind_at_a.py` and `tests/test_tradeiq3_ind_at_b.py`: each port's own tests.
- **The plan:** `PREREG.md` sections 6.8 (the AT rows), 5.6 (the ports), 2.3 (volume), 3.1 and 3.4 (the windows, and
  what may be printed here) and 3.5 (the warm-up rule and its merge check).
- **The spec:** `survey/spec_alphatrend.md` ("trap N" below is a row of its section 9, "step N" a step of its section
  4).
- **The script:** "AlphaTrend", Pine v5, by KivancOzbilgic (MPL-2.0), 56 lines. It is the owner's copy
  `AlphaTrend Indicator.rtf` (sha256 `4f8dc006...b395de`, as in the spec). Line numbers (L.N) are those of its
  plain-text conversion (`textutil -convert txt`). It is third-party code: cited here, never copied, and not in this
  repository.
- **The key** is `at`.

**The bottom line.**
- Two ports were written from the script and the spec, without seeing each other's code (port B read port A's
  docstring once, for the names and types of the outputs).
- On the 1H, 4H and 1D bars of XAUUSDm and BTCUSDm, from each data start (gold 2016-01-03, BTC 2018-01-01) to
  2026-11-13, the two ports give the same numbers, bit for bit (the sign of zero included), on all 31 outputs and on
  every bar.
  - That holds on 15 series: gold with its tick volume and with the RSI switch; BTC with its Binance volume, with its
    tick volume and with the RSI switch.
  - It holds under the script's own readings and under each of the 15 alternative readings both ports have (the 10
    that the RSI switch can meet, with it).
  - No tolerance was needed anywhere.
- They also agree on 3,535 synthetic runs in the test (and about 37,700 more in scratch): random series, every pair of
  readings, series cut to 0-30 bars, exact ties of the price and the line, prices crossing zero, magnitudes from 1e-310
  to 8e307, and the hand-made paths of both ports' own tests.
- The reconciliation found seven mismatches, all fixed (section 5). Port B was wrong in five, port A in two.
  - None of them changes a number under the script's own readings on these bars. Each needed an alternative reading,
    prices of exactly zero or beyond 1e307, or a bad input.
- The test is sharp: each of 38 misreadings planted in port B, and each of 21 planted in port A, makes it fail
  (section 3).
- On `dv` the script draws 143.7 / 41.1 / 5.3 labels a year on gold (1H / 4H / 1D) and 184.0 / 52.0 / 9.0 on BTC
  (Binance volume). On 4H that is 0.8 and 1.0 labels a week (section 7).
- **Findings for the plan** (section 9).
  - On `dv` the labels never repeat a side, on any of the 15 series. So AT-ALT ("a repeated same-side label is not a
    signal", PREREG 6.8) trades exactly AT's signals there, and the spec's trap 15 changes nothing.
  - The "Confirmed" alarm is the label one bar later on every `dv` bar but 0-2 per series. So AT-C is AT delayed by
    one bar, almost exactly.
  - No MFI and no RSI is ever exactly 50, no price ever sits exactly on the line, and both MFI sums are never 0
    together on `dv`. So several of the spec's traps cannot bite there (section 4).

## 1. What the script computes

All settings are the script's defaults (L.6-L.11): multiplier 1, "common period" 14, source close (read only by the RSI
switch), signals shown, and the MFI (volume) switch. 12 statements compute the line and the labels (L.8, L.12-L.15,
L.23-L.24, L.27-L.30, L.32, L.34), one the fill colour (L.17) and ten the alerts (L.37-L.41, L.45-L.51); the rest are
inputs, plots and the fill.

1. **The ATR (L.8).** The 14-bar SIMPLE average of the true range, not Wilder's.
   - The true range of bar 0 has no value: the built-in variable `ta.tr` is `ta.tr(false)`, which needs the previous
     close. So the first ATR is on bar 14, the mean of the true ranges of bars 1-14.
2. **Two candidate levels (L.12-L.13).** The low minus one ATR, and the high plus one ATR.
3. **The mode (L.15).** "Up" when the 14-bar Money Flow Index of the typical price is at least 50, and "down"
   otherwise (also when it has no value).
   - A bar's money flow is its volume times its typical price, (high + low + close) / 3. It counts as a rising flow if
     the typical price rose from the bar before, as a falling flow if it fell, and as neither if it did not move.
   - The MFI is 100 - 100 / (1 + rising / falling) over the last 14 bars. It is 100 when nothing fell, 0 when nothing
     rose, and has no value when nothing moved (or the volume was 0 on all 14 bars).
   - With the "no volume data" switch (L.11) the mode reads the 14-bar RSI of the close instead.
4. **The line (L.14-L.15).** In up mode, the higher of the low-minus-ATR level and the previous line. In down mode, the
   lower of the high-plus-ATR level and the previous line.
   - **It is a ratchet.** In up mode the line can only rise, in down mode only fall. After a change of mode it keeps
     its old level until price clears it by one ATR.
   - **The zero line.** Before the line has a value, "the previous line" counts as 0. A start in down mode therefore
     sits at exactly 0 until the first up-mode bar, where the line jumps to the low minus one ATR.
5. **Raw signals (L.23-L.24).** A raw buy is the line rising above its own value of two bars back, after being at or
   below it on the bar before; a raw sell is the mirror.
   - The line moves in steps after flat stretches, so almost every new step is a raw signal, and most raw signals
     repeat the side of the one before.
6. **The BUY / SELL labels (L.27-L.34).** A raw buy is labelled BUY only if the latest raw sell came at least two bars
   after the raw buy before it (the script's `ta.barssince` counters; spec step 9). SELL is the mirror.
   - In practice a label is the first raw signal of each run of one side.
   - The first raw buy and the first raw sell are never labelled.
   - A raw sell exactly one bar after a raw buy does not count, so the labels can repeat a side. That never happens on
     `dv` (section 4, traps 15 and 17).
7. **The alarms (L.37-L.51).**
   - "Potential" BUY / SELL (L.37-L.38): the labels without the show switch.
   - "Confirmed" BUY / SELL (L.40-L.41): the raw signal of the bar before, with that bar's counter (spec step 10). It
     is the label one bar later, with two exceptions. When the other side's raw signal that made the label possible came
     exactly two bars after the raw signal before it (w = v + 2), the label shows and the Confirmed alarm stays silent.
     And a raw signal of the other side on the confirming bar itself fires it even after an unlabelled raw signal.
   - The price and candle crosses of the line (L.45-L.47): the close crossing it, the low crossing over it, the high
     crossing under it; and the same three one bar later (L.49-L.51, "After Bar Close").

**Display only, not computed by the ports:**
- the two plots and the fill (L.18-L.21; the fill's colour rule, L.17, is an output for reference);
- the label shapes, texts and positions (L.32, L.34: at the line of two bars back, x 0.9999 or x 1.0001);
- the alert messages;
- `precision=2` (L.5), which formats the status line and rounds nothing.

`timeframe=''` (L.5) is the chart's own timeframe; there is no `request.security`.

**Timing.**
- Every value of bar t uses bars 0 to t only and is final at bar t's close. Nothing repaints on closed bars. Removing
  later bars changes no earlier value (tested on the real bars too).
- On TradingView's live bar the line, the raw signals and the Potential alarms can appear and vanish before the close.
  That is what the Confirmed alarms, one bar later, are for. The study uses closed bars only.
- The line has path memory: two runs that start on different bars agree only from the bar where the line ratchets
  past both runs' levels, and the labels once both have the same latest raw buy and raw sell (section 6).

## 2. The contract

`at(o, h, l, c, v=None, coeff=1.0, ap=14, src="close", showsignalsk=True, novolumedata=False, **readings)` returns a
dict with exactly these 31 keys. Each holds one value per bar, oldest first: the value at that bar's close, or NaN
where Pine has no value. "First" is the first bar with a value under the defaults, counting the data start as bar 0
("from" a bar: the first bar where an event is possible).

| Key | Type | First | Script | Value |
|---|---|---|---|---|
| `tr` | float | 1 | L.8 | the true range, `ta.tr(false)`: no value on bar 0 |
| `atr` | float | 14 | L.8 | the SMA(14) of `tr` |
| `upT`, `downT` | float | 14 | L.12-L.13 | low - ATR x multiplier, high + ATR x multiplier |
| `tp` | float | 0 | L.15 | hlc3 = (high + low + close) / 3, the MFI's source |
| `upper`, `lower` | float | 13 | L.15 | the MFI's rising and falling 14-bar sums (bar 0's flow is in both); NaN with the RSI switch |
| `mfi` | float | 13 | L.15 | the MFI; NaN with the RSI switch |
| `rsi` | float | 14 | L.15 | the RSI(14) of `src`, only with the RSI switch (NaN otherwise) |
| `up_mode` | bool | 13 | L.15 | MFI (RSI) >= 50; false where it has no value |
| `at` | float | 14 | L.14-L.15 | the AlphaTrend line |
| `at2` | float | 16 | L.19 | the line two bars back |
| `color` | int8 | - | L.17 | the fill: +1 green, -1 dark red; never 0 (display) |
| `raw_buy`, `raw_sell` | bool | from 17 | L.23-L.24 | the line crossing its value of two bars back |
| `K1`, `K2` | int64 | from 17 | L.27-L.28 | bars since the latest raw buy / sell; -1 before the first |
| `O1`, `O2` | int64 | from 18 | L.29-L.30 | the same one bar back |
| `BUY`, `SELL` | bool | from 20 | L.32, L.34 | the labels |
| `potential_buy`, `potential_sell` | bool | from 20 | L.37-L.38 | the labels without the show switch |
| `confirmed_buy`, `confirmed_sell` | bool | from 20 | L.40-L.41 | the Confirmed alarms |
| `price_cross`, `candle_over`, `candle_under` | bool | from 15 | L.45-L.47 | the close crossing the line; the low crossing over it; the high crossing under it |
| `price_cross_after`, `candle_over_after`, `candle_under_after` | bool | from 16 | L.49-L.51 | the same one bar later |

- `v` (volume) is required with the MFI switch. Both ports refuse no volume there, and a NaN, infinite or negative
  volume. With the RSI switch the volume is not read; a volume given must still have one value per bar.
- Prices must be finite. Both ports refuse unequal lengths, 2-D input, NaN or infinite prices, a length that is not an
  integer >= 1 (including infinity), a non-finite multiplier, an unknown source and an unknown reading value. Port A
  also takes the script's inputs by position after `v`; port B by keyword only.
- `o` (the open) is read only by the sources "open" and "ohlc4", with the RSI switch.

**The readings, under both ports' names.** Each defaults to the script as written. They exist only to measure what a
misreading would change; none is a choice the study may make.

| Trap | Port A | Port B | The script's reading | The alternative |
|---|---|---|---|---|
| 1 | `atr_ma="sma"` | `atr_avg="sma"` | SMA(14) of the true range | `"rma"`: Wilder's (with `tr0="hl"`, `ta.atr(14)` itself) |
| 2 | `tr0="na"` | the same | the true range has no value on bar 0 | `"hl"`: high - low there |
| 3 | `sma_order="pine"` | the same | L.8's SMA adds x / 14 from this bar back (TradingView's reference order) | `"running"`: a running sum, divided by 14. L.8's SMA only |
| 4 | `switch_strict=False` | `switch_op=">="` | MFI (RSI) >= 50 | `>` 50 |
| 5 | `mfi_change="hlc3"` | the same | the flow's side is the change of hlc3 | `"close"`: the change of the close |
| 6 | `mfi_bar0="both"` | the same | bar 0's flow (its change has no value) goes into both sums | `"neither"`; port A also `"na"` (the sums start a bar later) |
| 7 | `tp_order="ltr"` | `hlc3_order="left"` | ((high + low) + close) / 3 | `(high + (low + close)) / 3` |
| 8 | `sum_order="pine"` | the same | the MFI's sums add from this bar back | `"running"`: a running sum |
| 9 | `mfi_div0="ieee"` | `div0="ieee"` | IEEE division: no falling flow gives an MFI of 100, nothing moving gives no value | `"na"`: every division by zero has no value (both divisions of the MFI) |
| 10 | `nz_prev="zero"` | `at_seed="zero"` | a missing previous line counts as 0 (the zero line) | this bar's own level: no zero line |
| 12 | `cross_prev_strict=False` | `cross_prev="inclusive"` | a cross needs the previous bar at or below (above) | strict: a tie on the previous bar is no side |
| 14 | `barssince_base=0`, `barssince_none="na"` | `bars_since="pine"` | the counters are 0 on the event bar and have no value before the first event | count from 1 (`"from_one"`); 0 before the first event (`"zero_before"`) |
| 15 | `label_filter="script"` | the same | `O1 > K2`: w >= v + 2 | `"alternate"` / `"last_other"`: the last raw signal was the other side, w >= v + 1 |
| 16 | `confirmed="script"` | the same | L.40-L.41 as written | `"label_lag"` / `"label_shift"`: the label one bar later |

Port B also has `rsi_guard="reference"` (the RSI without its 100 / 0 guard, as TradingView's reference `pine_rsi`)
and takes an array as `src`; port A has `mfi_bar0="na"` and the combination of its two counter keywords
(`barssince_base=1` with `barssince_none="zero"`). These are each port's own and are not compared.

## 3. What was compared, and how

- **The bars.** The study's 1H, 4H and 1D bars, from `tradeiq2_market.load(symbol, end="2026-11-13")` and
  `Context(mk).bars(tf)`.
  - Gold starts on 2016-01-03 (with the 2016 warm-up months) and BTC on 2018-01-01. Both end at 2026-11-13 00:00 UTC.
  - Nothing at or after that instant was loaded. The last M1 bar is 2026-11-12 23:59. Every bar is complete.
  - Volume: gold's tick volume; BTC's Binance BTCUSDT spot volume (`Context.volume`, PREREG 2.3) and, as row
    AT-TICK, its Exness tick volume.
  - The shim `tradeiq3_market.py` (`load3`) does not exist yet, so these runs used study 2's loader, as the other
    drafts did (PREREG 3.3 and 5.6: the reconciliation of record runs again on `load3`'s bars).
- **What had to agree.**
  - All 31 outputs on every bar, compared by their 64 bits: the same bits for every number (so +0.0 and -0.0 differ),
    and NaN on the same bars with the same bits. Integers and yes/no flags were compared exactly.
  - The runs compared, on each of the six symbol-timeframe pairs:
    - the defaults, with gold's tick volume, BTC's Binance volume and BTC's tick volume;
    - the RSI switch (row AT-R);
    - each of the 15 alternative readings both ports have, with the MFI switch;
    - the 10 of them that the RSI switch's path can meet, with the RSI switch.
  - The `dv` counts of section 7, recorded in the test for both ports.
  - Two later starts (7 and 182 days, PREREG 3.5 Part 2) and a cut at 2021-01-01 (section 6).
- **Synthetic bars** (in the test file; 3,535 runs, all compared bit for bit):
  - the hand paths of both ports' own tests, each under every reading and both switches: the zero line, the ratchet,
    an MFI of exactly 50, a whipsaw with raw signals one and two bars apart (the w = v + 1 and w = v + 2 cases), and
    port B's 156-bar `scenario_w`;
  - 1,000 random series with random inputs and readings: walks, trends, flat runs with zero ranges, gaps, and bars
    built so that the close, the low or the high sits exactly on the line; price grids from 0.01 to 1; 0 to 1,200
    bars; lengths 1-30; multipliers from -1 to 2.5 including 0; every source; both switches;
  - every pair of readings, on four series;
  - every series of 0-30 bars, under nine sets of inputs and readings;
  - volumes with zeros, runs of zeros long enough to empty the MFI window, integer tick counts and a constant
    heartbeat, and NaN or other volumes with the RSI switch (never read);
  - 480 series of prices crossing zero, with zeros of both signs (mismatch 5);
  - magnitudes from 1e-310 to 8e307, where the flows and the sums overflow to infinity.

  A test checks that each of the 15 readings changes some output on at least one of these paths, so a port that misread
  it could not pass.
- **Scratch runs before the test** added 1,500 random series, all 8,192 combinations of the 13 two-valued readings on
  three series, 1,200 zero-crossing series, 240 at extreme magnitudes and 3,000 beyond the double range; after it,
  10,000 more random cases of the test's kind with fresh seeds. After the fixes of section 5, every run inside the
  double range agrees.
- **Beyond the double range** (prices near 1e308, where hlc3, a range or a sum overflows to infinity and inf - inf has
  no value), the ports part. Port A refuses: study 1's helpers raise an error on a missing value after a series' first
  value ("Pine's handling of an na inside the series is not ported"). Port B follows Pine's rules for missing values
  bar by bar, and its Wilder average re-seeds where TradingView's reference `pine_rma` does. No chart comes near this,
  and the test pins the boundary with one example.
- **Is the test sharp?** It was rerun with one misreading planted at a time (a pytest plugin in scratch).
  - **38 in port B**, as text mutations of the oracle. They include the spec's six (section 10): Wilder's ATR, high -
    low on bar 0, `>` at 50, the first level for `nz`, the w >= v + 1 filter, and the Confirmed alarm as the label one
    bar later. The other 32 are the ten other readings misread, port B's five mismatches of section 5 put back (seven
    mutations), and 15 misreadings that are not readings: rounding to 2 decimals, a fused multiply-add, the line's
    previous value read as the previous candidate or as L.14's 0.0, the MFI fed `src`, the two levels swapped, a tie
    giving the previous line (visible only with signed zeros), the colour's tie rule, O1 read as K1, the price cross of
    the wrong bar, the candle cross on the high, the SMA divided at the end, the sums added oldest first, the RSI on
    the close, and the Confirmed alarm with this bar's counter.
  - **21 in port A**, patched in memory: each of the 15 readings with its default and its alternative swapped, both of
    port A's mismatches put back, the true range with a maximum that keeps the first of two equal operands (and
    without the +0.0 that guards against it), `>` at 50 through the constant, and the tie giving the previous line.
  - Each one fails the synthetic part: between 1 and 41 of its 44 tests. The unplanted control passes all 44.
- **Arithmetic.** Both ports follow the order of TradingView's reference code, so nothing had to be aligned.
  - `pine_sma` adds the newest value first, each term divided before it is added; `math.sum` adds from this bar back.
  - Each level rounds the product ATR x multiplier first, then the sum.
  - Port A takes the true range, the SMA, the RSI, the sums and the crosses from study 1's verified helpers
    (`tradeiq_ind`); port B computes them itself, with one object per Pine call site. Both equal those helpers bit for
    bit.
  - The line itself only compares and selects numbers, so it returns its operands bit for bit.
- **Running it.** All three test files pass together: 294 tests in 125 s, at a peak of 1.8 GB of memory. That is 181
  in port A's file, 51 in port B's and 62 in the reconciliation; none is skipped on this machine. The reconciliation's
  real-bar part loads each symbol once; its slowest test runs every reading through port B on the real bars (66 s).

## 4. The readings, with what each alternative changes on `dv`

**How to read the counts.**
- The window is `dv`: the harness's decision bars from 2021-01-01 to 2026-11-13 (section 7).
- "Missing" counts the script's events that the alternative does not have on the same bar and side; "extra" counts
  the alternative's events that the script does not have.
- Rows list gold 1H / 4H / 1D, then BTC 1H / 4H / 1D, with the MFI switch (gold's tick volume, BTC's Binance volume)
  unless they say otherwise. The script has 843 / 241 / 31 and 1,079 / 305 / 53 labels on `dv`, and 2,726 / 803 / 115
  and 3,841 / 1,038 / 174 raw signals.
- Counts only.

| # | Item (lines) | Reading used | Evidence | The alternative, and what it changes on `dv` |
|---|---|---|---|---|
| 1 | The ATR (L.8) | SMA(14) of the true range | As written: a simple average (`ta.sma`) of `ta.tr` over the common period | Wilder's ATR: the line differs on every bar. Labels missing / extra: 183 / 147, 36 / 34, 7 / 7 and 283 / 259, 63 / 53, 14 / 18. Raw signals: 565 / 484, 122 / 99, 21 / 21 and 864 / 802, 221 / 201, 37 / 29. Wilder's ATR is a median 8.6 / 5.3 / 5.6 % and 8.3 / 7.5 / 6.5 % away from the script's on `dv` (99th percentile 24-50 %) |
| 2 | The true range of bar 0 (L.8) | No value: the built-in variable `ta.tr` is `ta.tr(false)` | Pine v5 reference; the spec's step 1 | High - low on bar 0 (`ta.tr(true)`): the ATR starts on bar 13. **Nothing on `dv`.** It differs on a few bars of the first days of the data only |
| 3 | The order of L.8's SMA | TradingView's reference order (each value divided by 14, added from this bar back) | Study 1's verified `sma`; the spec's section 3 | A running sum: the ATR's last bits on 16,176 / 4,341 / 689 and 23,910 / 6,160 / 1,282 bars, and the line's on 392 / 157 / 38 and 912 / 142 / 105 bars (where it takes a new level). **No event and no counter moves** |
| 4 | The switch (L.15) | At least 50 | As written (`>= 50`) | `>` 50: **nothing on any bar.** No MFI and no RSI is ever exactly 50. On `dv` the MFI comes no closer than 1.8e-3 / 1.3e-3 / 1.1e-2 and 1.9e-4 / 8.4e-5 / 7.7e-3 (3.3e-5 on BTC 1H with the tick volume); the RSI no closer than 3.2e-4 / 3.9e-4 / 1.9e-3 and 2.7e-4 / 1.6e-4 / 1.6e-3 |
| 5 | The MFI's side (L.15) | The change of hlc3; an unchanged hlc3 adds to neither sum | TradingView's `pine_mfi` with `src = hlc3` | The change of the close: the MFI differs on 94-97 % of the bars and the mode on 7,058 / 1,795 / 395 and 11,019 / 2,601 / 520. Labels missing / extra: 199 / 171, 68 / 74, 13 / 11 and 265 / 233, 70 / 58, 15 / 17 (with BTC's tick volume 301 / 267, 90 / 76, 16 / 18) |
| 6 | The MFI on bar 0 | Bar 0's change has no value, so both comparisons are false and its flow goes into both sums | `pine_mfi`: a comparison with no value is false | Neither sum, or no value: **nothing on `dv`.** Only the MFI of bar 13 changes (the first window), which the line never reads |
| 7 | hlc3 (L.15) | ((high + low) + close) / 3 | Pine's `hlc3` | Added from the right: hlc3's last bits on 6,982 / 1,924 / 325 and 10,178 / 2,566 / 418 bars, the MFI's on 4,236 / 1,192 / 184 and 6,205 / 1,594 / 266. The mode differs on 2 bars of gold 1H: on one bar hlc3 rises by one unit in the last place (4.5e-13) under the script's order and not at all under the other, so its flow enters the rising sum under one order only, and two later bars of its window have an MFI of 52.5 / 52.4 against 49.2 / 49.1. The line ignores both. **No event moves** |
| 8 | The MFI's sums | Added from this bar back | Study 1's `math_sum` | A running sum: the MFI's last bits on 33,725 / 9,198 / 1,473 and 50,887 / 12,377 / 2,054 bars. **Nothing else moves** |
| 9 | Division by zero in the MFI (L.15) | IEEE: no falling flow in 14 bars gives an MFI of 100 (up mode); nothing moving gives no value (down mode) | Study 1's reading of `pine_rsi`; the spec's section 3 | Every division by zero has no value: the 15 / 6 / 0 and 8 / 0 / 0 bars with an MFI of 100 become down mode. The line differs on 22 / 32 / 0 and 66 / 0 / 0 bars; raw signals missing / extra 3 / 4, 2 / 4, 0 / 0 and 0 / 2, 0 / 0, 0 / 0; price crosses 0 / 2 / 0 and 2 / 0 / 0. **No label and no Confirmed alarm moves.** Both sums are never 0 together on `dv` |
| 10 | The previous line through `nz` (L.15) | 0 before the first value: the zero line while the start is in down mode | Pine's `nz` | This bar's own level: **nothing on `dv`.** Gold starts in up mode on every timeframe, and so does BTC 4H. BTC 1H and 1D start in down mode, on the zero line, for some hours (1H) or weeks (1D) of the warm-up; only there, and on the first raw signals after it, does the alternative change anything |
| 11 | The nested ternary (L.15) | Right-associative: switch ? (up choice) : (down choice) | Pine's grammar | None possible |
| 12 | Ties in the crosses (L.23-L.24, L.45-L.51) | A crossover needs the previous bar at or below, a crossunder at or above; `ta.cross` compares the side of `>` | Study 1's helpers; the Pine reference | Strict (a tie on the previous bar is no side): 2,716 / 802 / 115 and 3,834 / 1,037 / 173 raw signals missing, none extra, so **842 of 843 labels / 241 of 241 / 31 of 31 and 1,077 of 1,079 / 305 of 305 / 53 of 53 vanish**. 99.4-100 % of the raw signals follow a flat stretch (the line equal to its value two bars back). No price cross moves: no close, low or high ever equals the line on `dv` (the close comes no closer than 2.1e-4 USD on gold 1H and 1.4e-3 USD on BTC 1H; the low no closer than 3.2e-6 ATR) |
| 13 | RSI / MFI in a ternary (L.15) | Only the chosen call runs, on every bar | Pine's warning about calls in branches; the switch is an input | None; the other oscillator's outputs are NaN on every bar |
| 14 | `ta.barssince` (L.27-L.30) | 0 on the event bar; no value before the first event | Pine v5 reference | Counting from 1: every counter + 1, **no label and no alarm moves**. 0 before the first event: **nothing on `dv`**; it changes the counters (and can change a label) in the first days or months of the data only |
| 15 | The label filter (L.32, L.34, L.37-L.38) | w >= v + 2 (the closed form of `O1 > K2`) | Derived, and brute-forced by both ports | "The last raw signal was the other side" (w >= v + 1): **nothing on any bar.** No raw signal ever follows one of the other side by one bar (by two bars: 7 / 1 / 0 and 3 / 0 / 0 times on `dv`) |
| 16 | The Confirmed alarm (L.40-L.41) | As written: the raw signal of the bar before, with that bar's counter | Derived | The label one bar later: 0 missing; extra 2 / 1 / 0 and 0 / 0 / 0 (1 on BTC 1H with the tick volume; with the RSI switch 1 / 1 / 0 and 0 / 1 / 0) |
| 17 | Labels repeat a side | Possible (the spec's step 9) | Derived; both ports' hand tests show it | **Never on `dv`**, on any of the 15 series |
| 18 | `precision=2` (L.5) | Display only | `format.price`, precision 2 | Not ported |
| 19 | The data start | The first bar of the study's data | PREREG 5.6 | Another start changes values until the merge bar: within 14-144 bars, all in 2016 or 2018 (section 6) |
| 20 | Volume | Gold: tick volume; BTC: Binance volume | PREREG 2.3 | BTC's tick volume (row AT-TICK): labels missing / extra 140 / 120, 34 / 34, 10 / 10; 939 of 1,079, 271 of 305 and 43 of 53 labels are the same (87 / 89 / 81 %) |
| 21 | Not used here | No `ta.atr`, no `ta.supertrend`, no pivots, no `request.security` | L.1-L.56 read | None |
| - | `math.max` of two zeros (L.8's `ta.tr`) | +0.0, whatever the order (IEEE 754-2019's `maximum`, as the Supertrend notes decided) | "The greatest of" does not depend on the order | The first (or second) operand on a tie: only the sign of `tr` on a bar of high -0.0 and low +0.0. **0 changes on every bar** (section 5) |
| - | The RSI's guard (port B's `rsi_guard`) | 100 when the average loss is 0, else 0 when the average gain is 0 (study 1's `rsi`) | The spec's step 4 | `pine_rsi` without the guard: **nothing on any bar** of the RSI switch |

**The readings that change nothing on `dv`** (asserted by the reconciliation): traps 2, 4, 6, 10, 14 (0 before the
first event) and 15, and port B's RSI guard. Traps 4 and 15 change nothing on any bar at all. The last-bit readings
(traps 3, 7 and 8) move no event and no counter on `dv`.

## 5. Mismatches found, and how each was resolved

The first comparison, 1,500 random synthetic cases, differed in 36, from three causes (mismatches 1-3). The
extreme-magnitude runs found two more (4 and 6), a direct probe of the true range the fifth (5), and a reading of the
two ports' input checks the refusals (7). The real bars were first compared after the fixes, and there every series
agreed, under the script's readings and under every reading.
- Under the script's own readings none of the seven can change a number on positive prices inside the double range.
- Under the alternative readings, mismatch 1 would have shown on the real bars too (the RSI's last bits, with the RSI
  switch and the running order). Mismatch 2 needs a close exactly on the line, which never happens on `dv`; mismatch
  3 needs sums of opposite signs; 4 and 6 need prices beyond 1e307, 5 prices of exactly zero, 7 a bad input.

**1. The scope of `sma_order` (trap 3, L.8). Port B was wrong.**
- **What differed.** Port B gave the running order to every SMA it computes: L.8's, but also the SMA seeds inside
  `ta.rsi`'s two averages (the RSI switch) and inside the Wilder ATR of trap 1's alternative. Port A gave it to L.8's
  SMA only. 13 of the 1,500 random cases differed. With the RSI switch the RSI's last bits differed (16 bars of one
  3,000-bar walk in the test), and with Wilder's ATR its last bits (37 bars of another).
- **Who was right.** The script calls `ta.sma` once, at L.8; the seeds belong to the built-ins `ta.rsi` and `ta.rma`.
  The spec's trap 3 is "SMA order (L8)", and its step 4 says the RSI is study 1's `rsi()`, whose seeds are in the
  reference order.
- **The fix.** Port B's L.8 call site takes the order; its RSI and its Wilder ATR keep the reference order (its `Sma`,
  `Rma` and `Rsi` objects still take an order when used on their own).

**2. The strict `ta.cross` (trap 12, L.45, L.49). Port B was wrong.**
- **What differed.** Under the strict reading port B's `ta.cross` was a strict crossover or crossunder, which also
  refused a tie on the current bar. Port A's changes the previous bar only: a tie there is no side. So a close that
  falls from above onto the line (close equal to the line, the close before above it) was a cross for port A and none
  for port B. 22 of the 1,500 random cases differed, only in `price_cross` and `price_cross_after`.
- **Who was right.** The script's `ta.cross` is study 1's "`a > b` differs from the previous bar's `a > b`" (the spec's
  section 5), under which a tie on the current bar counts as "not above". The spec's alternative is "treating a tie on
  the PREVIOUS bar differently", so this bar's comparison stays.
- **The fix.** Port B's strict `ta.cross` is now "the side of `>` changes, and the previous bar is not a tie". Its own
  tests' hand case moved from [20] to [17, 20, 22].
- The crossovers and crossunders of L.23-L.24 and L.46-L.47 always agreed: their current bar is strict under both
  readings.

**3. The division by zero in `ta.mfi` (trap 9, L.15). Port A was wrong.**
- **What differed.** The alternative reads Pine as turning every division by zero into "no value". The MFI divides
  twice: rising / falling, and 100 / (1 + rising / falling). Port A applied the reading to the first division only;
  port B to both. The second divides by zero when the two sums have opposite signs, which needs negative prices or the
  rounding residues of the running sums (one random case: an MFI of minus infinity in port A, no value in port B; down
  mode either way).
- **Who was right.** "Every division by zero" covers both divisions. The RMI port's MFI, written for another script
  of the study, also covers both.
- **The fix.** Port A's `mfi` with `div0="na"` gives no value where 1 + rising / falling is 0; its own test
  transcription does the same.

**4. The bar-0 reading of the MFI (trap 6). Port A was wrong.**
- **What differed.** Port A applied `mfi_bar0` to every bar whose change of hlc3 has no value; port B to bar 0 only.
  With finite prices that is bar 0 alone. But when hlc3 itself overflows to infinity (prices near 1e308), its change
  is inf - inf, which has no value, on every bar. There port A put every bar's flow in neither sum under "neither", and
  port B only bar 0's.
- **Who was right.** The trap is "the MFI on bar 0"; elsewhere Pine's rule (a comparison with no value is false, so
  the flow counts in both sums) applies.
- **The fix.** Port A's reading now touches bar 0 only; its own test transcription does the same.

**5. `math.max` of two zeros in the true range (L.8). Port B was wrong; port A depended on the platform.**
- **What differed.** A bar of high -0.0 and low +0.0 gives high - low = -0.0, next to two absolute values of +0.0.
  Port B kept the first of two equal operands, so its true range was -0.0. Port A took numpy's `maximum`, which gives
  +0.0 on this machine (arm64), but not on every platform.
- **How it was found.** A direct probe with such a bar; the zero-crossing series of the first scratch run never built
  one.
- **Who was right.** Pine's `math.max` is "the greatest of" its arguments, which does not depend on their order. The
  only order-free rule that returns an operand is IEEE 754-2019's `maximum`, where -0.0 counts as below +0.0. The
  Supertrend reconciliation adopted it for the study (`porting/st.md` section 5). TradingView documents nothing about
  signed zeros.
- **The fix.** Port B's `pmax` / `pmin` follow that rule. Port A adds +0.0 to the true range of bars 1 onward: that
  turns -0.0 into +0.0 and changes no other number, so it no longer depends on numpy. Bar 0 under `tr0="hl"` is high -
  low itself, with no maximum, and keeps its sign in both. Port A's own test transcription has the same rule.
- Only the `tr` output can show it: the SMA adds from 0.0, which drops the sign.

**6. A running sum that overflowed (traps 3 and 8, the "running" alternative). Port B was wrong.**
- **What differed.** Both ports define the running sum the same way: the first full window added oldest first, then
  (sum + new value) - value leaving the window. A flow that overflows to infinity makes a later step inf - inf, which
  has no value, and the rule keeps it so. Port B restarted the sum from a fresh window, because it used "no value" as
  its marker for "no sum yet". Port A keeps the rule.
- **Who was right.** The rule both docstrings state; port B's own docstring said the same.
- **The fix.** Port B marks "no sum yet" separately. Prices near 1e300 with a volume of 1e10 only.

**7. Two refusals. Port B was wrong.**
- A volume of the wrong length with the RSI switch: port A refused it (as both Supertrend ports refuse one, though they
  never read it); port B ignored it. Port B now refuses it, and still accepts any values there, NaN included.
- An infinite length: port B raised Python's OverflowError instead of the contract's ValueError. Now ValueError.

**The tests.** The reconciliation has each mismatch by hand (`test_mismatch_1` .. `_7`), with what the old code did
where it can be shown. The ports' own tests were updated where they encoded the old behaviour (port B: the strict
cross, the refusals and the zero-sign rule; port A's transcription: mismatches 3, 4 and 5).

**Differences that are not mismatches** (outside the shared contract):
- **Names.** The readings have different names in the two ports (section 2); the test maps them.
- **Each port's own readings** (section 2).
- **Port B's extras.** `at_trace` returns eight more series (the MFI's change and flows, the RSI's averages, the level
  the line ratchets against, the label levels), and `events`, `raw_events` and `merge_bar` help the tests.
- **Beyond the double range** (section 3): port A refuses, port B computes.

**Corrections to the ports' own notes** (the docstrings are updated):
- Port B's docstring gave counts over the whole span from the data start, the exam windows included (labels, raw
  signals, what each reading moves, the merge of a start one year later). From this plan's freeze on, such counts come
  from `dv` only (PREREG 3.4, 5.6). The section now gives `dv` facts and points here. PREREG 11 item 9 lists, by
  kind, what the drafts printed by the freeze, AlphaTrend's included; section 9 lists what this note adds.
- Port B's docstring described opposite raw signals one bar apart over the whole span. On `dv` they never occur.
- Both ports' docstrings now record the reconciliation and the readings' scopes.

## 6. A third opinion, and two starts

**The RMI port's `ta.mfi`** (`tradeiq3_ind_rmi.mfi`). `ta.mfi` has no frozen house port yet (`tradeiq3_ind_common.py`
does not exist). The RMI port, written independently for another script of this study, gives the same rising sum,
falling sum and MFI as both ports, bit for bit, on all nine MFI series (gold's tick volume, BTC's two volumes, three
timeframes). The test asserts it.

**Two starts** (PREREG 3.5 Part 2; spec section 6). The line has path memory, so two runs that start on different bars
agree only from the bar where the line ratchets past both runs' levels, and the labels once both runs have the same
latest raw buy and raw sell. Run B starts at the first bar that opens at least 7 or 182 days after the series' first
bar (gold 2016-01-10 and 2016-07-03; BTC 2018-01-08 and 2018-07-02). PREREG 3.5 counts from the data start instead,
which is the same for BTC and two days earlier for gold (2016-01-01; gold's first bar opens on 2016-01-03); `DATA.md`
runs the official checks.
- On every `dv` bar, every output but the RSI is identical between the two runs, on all 15 series and for both
  offsets. The test asserts it.
- The merge bar is the first bar from which the line, the mode, the raw signals, the labels, the Confirmed alarms,
  the price cross and the four counters agree for good. Counted in bars after run B's start:

| Series | +7 days: bars | date | +182 days: bars | date |
|---|---|---|---|---|
| Gold 1H | 106 | 2016-01-15 | 40 | 2016-07-05 |
| Gold 4H | 144 | 2016-02-15 | 88 | 2016-07-22 |
| Gold 1D | 37 | 2016-03-05 | 88 | 2016-11-04 |
| Gold 1H / 4H / 1D, RSI switch | 106 / 144 / 63 | 2016-01-15 / 2016-02-15 / 2016-04-19 | 40 / 43 / 88 | 2016-07-05 / 2016-07-13 / 2016-11-04 |
| BTC 1H (Binance; tick) | 73 | 2018-01-11 | 49; 51 | 2018-07-04 |
| BTC 4H (both volumes) | 77 | 2018-01-21 | 53 | 2018-07-11 |
| BTC 1D (both volumes) | 14 | 2018-01-23 | 36 | 2018-08-08 |
| BTC 1H / 4H / 1D, RSI switch | 122 / 84 / 62 | 2018-01-13 / 2018-01-22 / 2018-03-12 | 49 / 53 / 36 | 2018-07-04 / 2018-07-11 / 2018-08-08 |

- The line merges first (14-72 bars after run B's start); the labels and the counters need the next raw signals of
  both sides.
- The RSI (two Wilder averages) also merged bit for bit, 459-535 bars after run B's start on every series: the
  difference of the seeds shrinks below the last bit and then vanishes. PREREG 3.5 expects such levels never to agree
  bit for bit; here they did (information only: Part 1's formula, 77 bars, governs AT-R).
- One merge falls inside an exam window: gold 1D with the RSI switch, 7-day offset, on 2016-04-19, inside gold's `e0`
  (from 2016-04-01). Gold examines no 1D row on `e0` (PREREG 3.5), so it decides nothing. `DATA.md` prints the
  official merge checks.
- **The zero-volume run** (PREREG 3.5 Part 3). BTC's Binance volume on 1H has one run of 14 or more bars of volume 0:
  32 hours from 2018-02-08 01:00, as PREREG 2.3 expects; the 4H and 1D bars have none (the longest is 7 bars, on 4H).
  Run from the first bar after it, the series merges 31 bars later (the bar closing 2018-02-10 18:00) and is identical
  on every `dv` bar. On `dv` BTC 1H has 16 bars of volume 0, in no run of 14.

**No look-ahead.** Both ports on the bars up to the last one closing by 2021-01-01 give the full run's values on every
bar, on all 15 series.

## 7. Event counts per symbol and timeframe on `dv` (2021-01-01 to 2026-11-13)

**The data.**
- The study's bars, and the values of port A and port B, which are identical.
- The window is `dv` (PREREG 3.1), counted as the harness counts a decision: a bar counts if it closes after
  2021-01-01 00:00 UTC and its fill (the first M1 bar at or after its close) comes before 2026-11-13 00:00. That leaves
  out the last bar of each series, which closes at 2026-11-13 00:00.
- The window is 5.864 years long. The 2026 column ends on 13 November.
- Counts only: no rule was run and no profit or loss was computed.

**The labels (BUY + SELL) and the other events.**

| Series | Bars | Raw buys / sells | BUY / SELL | Labels a year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Confirmed BUY / SELL | Price crosses | Candle over / under | Median gap (bars) | Within 12 bars | Up mode |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold 1H | 34,626 | 1,456 / 1,270 | 421 / 422 | 143.7 | 142 | 152 | 141 | 145 | 145 | 118 | 419 / 422 | 3,975 | 1,861 / 1,705 | 32 | 12.8 % | 50.7 % |
| Gold 4H | 9,368 | 434 / 369 | 120 / 121 | 41.1 | 44 | 42 | 41 | 44 | 36 | 34 | 119 / 121 | 1,039 | 556 / 518 | 31 | 11.7 % | 50.3 % |
| Gold 1D | 1,512 | 69 / 46 | 15 / 16 | 5.3 | 7 | 7 | 8 | 4 | 2 | 3 | 15 / 16 | 175 | 77 / 86 | 27 | 6.7 % | 55.2 % |
| BTC 1H | 51,235 | 1,945 / 1,896 | 539 / 540 | 184.0 | 181 | 178 | 173 | 179 | 206 | 162 | 539 / 540 | 5,845 | 2,619 / 2,428 | 37 | 11.0 % | 49.8 % |
| BTC 4H | 12,815 | 523 / 515 | 152 / 153 | 52.0 | 53 | 56 | 44 | 46 | 50 | 56 | 152 / 153 | 1,397 | 641 / 660 | 32.5 | 13.2 % | 49.7 % |
| BTC 1D | 2,136 | 85 / 89 | 26 / 27 | 9.0 | 7 | 10 | 7 | 13 | 8 | 8 | 26 / 27 | 233 | 111 / 107 | 29.5 | 15.4 % | 50.3 % |
| BTC 1H, tick volume (AT-TICK) | 51,235 | 1,923 / 1,850 | 529 / 530 | 180.6 | 179 | 176 | 169 | 175 | 198 | 162 | 529 / 529 | 5,745 | 2,614 / 2,424 | 37 | 10.3 % | 51.1 % |
| BTC 4H, tick volume | 12,815 | 520 / 499 | 152 / 153 | 52.0 | 51 | 58 | 44 | 46 | 50 | 56 | 152 / 153 | 1,383 | 644 / 651 | 33 | 12.2 % | 51.7 % |
| BTC 1D, tick volume | 2,136 | 87 / 89 | 26 / 27 | 9.0 | 5 | 12 | 7 | 13 | 8 | 8 | 26 / 27 | 233 | 111 / 107 | 29 | 13.5 % | 50.6 % |
| Gold 1H, RSI switch (AT-R) | 34,626 | 1,504 / 1,309 | 431 / 432 | 147.2 | 144 | 154 | 147 | 145 | 149 | 124 | 430 / 432 | 4,015 | 1,869 / 1,737 | 31 | 14.4 % | 53.5 % |
| Gold 4H, RSI switch | 9,368 | 453 / 385 | 127 / 128 | 43.5 | 48 | 44 | 43 | 46 | 36 | 38 | 126 / 128 | 1,049 | 556 / 523 | 29.5 | 16.9 % | 54.5 % |
| Gold 1D, RSI switch | 1,512 | 73 / 49 | 16 / 17 | 5.6 | 7 | 7 | 8 | 6 | 2 | 3 | 16 / 17 | 171 | 77 / 87 | 27 | 9.4 % | 56.8 % |
| BTC 1H, RSI switch | 51,235 | 2,007 / 1,956 | 551 / 552 | 188.1 | 181 | 186 | 173 | 183 | 210 | 170 | 551 / 552 | 5,893 | 2,638 / 2,447 | 37 | 12.2 % | 51.3 % |
| BTC 4H, RSI switch | 12,815 | 547 / 530 | 156 / 157 | 53.4 | 53 | 58 | 48 | 46 | 52 | 56 | 155 / 157 | 1,393 | 654 / 671 | 32.5 | 13.5 % | 50.6 % |
| BTC 1D, RSI switch | 2,136 | 91 / 92 | 27 / 28 | 9.4 | 7 | 12 | 7 | 13 | 8 | 8 | 27 / 28 | 233 | 115 / 107 | 29.5 | 20.4 % | 51.7 % |

**The columns.**
- **Bars:** the `dv` decision bars.
- **The year columns:** the labels whose bar closes in that UTC year (a close at exactly 00:00 on 1 January counts for
  the year before).
- **Confirmed:** the Confirmed alarms (L.40-L.41), on the bar after the raw signal they confirm.
- **Price crosses:** L.45's cross of the close and the line (`ta.cross`), which the AT-X rows' exit reads; candle over
  / under: L.46 and L.47.
- **Median gap:** the bars between two consecutive labels inside `dv`; **within 12 bars:** the share of those gaps of
  12 bars or less (on 4H, two days).
- **Up mode:** the share of `dv` bars in up mode (MFI, or RSI, at least 50).

**Notes on the counts.**
- **About one label a week on 4H**: 0.79 on gold and 1.00 on BTC.
- **1D is thin**: 31 gold labels and 53 BTC labels in almost six years; gold had 2 in 2025 and 3 in 2026.
- **The labels alternate on every series** (section 4, trap 17), so BUY and SELL differ by at most one.
- **Raw signals come in runs.** There are 3.2 raw signals per label on gold 1H and 3.6 on BTC 1H: the line steps on,
  and each step after a flat stretch is a raw signal of the same side.
- **The RSI switch (AT-R)** gives 2-7 % more labels than the MFI on every series.
- **The reconciliation test records** the bars, the `dv` bars, the nine event counts and the labels per year of all 15
  series as constants, for both ports.

## 8. What may still differ from TradingView

1. **The bars.**
   - The house builds the 1H / 4H / 1D bars on UTC boundaries from Exness's tick archive (the bid), merging a short
     UTC day into the next.
   - TradingView's 4H and 1D bars for a broker symbol may follow the broker's session instead, and its feed may differ
     tick by tick. A label can then land on another bar, most likely on 4H and 1D.
2. **The volume.** On TradingView the MFI reads the chart symbol's own volume. Gold's is a tick volume like ours, but
   from another feed. BTC's here is Binance's spot volume (PREREG 2.3), not the feed's; the tick volume is row AT-TICK.
3. **The built-ins.** TradingView's `ta.sma`, `math.sum`, `ta.mfi` and `ta.rsi` are native code; both ports follow
   the published reference code. A difference would be in the last bits. On `dv` no MFI comes within 3.3e-5 of 50 and
   no close, low or high within 3.2e-6 ATR of the line, while another order of operations moves these values by about
   1e-16 relative; and the last-bit readings (traps 3, 7, 8) moved no event.
4. **The history start.** TradingView starts the script at the chart's first loaded bar. The line forgets the start
   within 14-144 bars (section 6), long before `dv`.
5. **The live bar.** The line, the raw signals, the labels and the Potential alarms can appear and vanish before the bar
   closes. Closed bars never change.
6. **Signed zeros** (section 5): undocumented, and unreachable with positive prices.

## 9. Readings and facts that add to the plan (proposed entries for `DEVIATIONS.md`)

These are written before any AT rule result exists. Nothing here changes the signal of an AT row.

1. **The scopes of four readings, fixed at the reconciliation** (section 5, mismatches 1-4).
   - **What.** Trap 3's running order is L.8's SMA only. Trap 12's strict cross changes the previous bar's tie only.
     Trap 9's "na" division covers both divisions of the MFI. Trap 6 is bar 0 only.
   - **Why.** Each follows the spec's wording of its trap and the script's call sites.
   - **Effect.** None on the script's own readings: these are the alternatives used to count what a misreading would
     change (section 4).
2. **`math.max` of two zeros** in L.8's true range: +0.0 whatever the order (IEEE 754-2019), as for the Supertrend.
   No effect on positive prices.
3. **AT-ALT trades AT's signals on `dv`** (information for PREREG 6.8).
   - **What.** The labels never repeat a side on `dv`, on any of the 15 series, because no raw signal ever follows one
     of the other side by one bar there. So "a repeated same-side label is not a signal" removes nothing, and the two
     AT-ALT rows (4H, F0, X0, S2; LS and LO) would trade the same signals as the AT rows `symbol|4H|AT|AT|LS|F0|X0|S2`
     and `...|LO|F0|X0|S2`.
   - **The decision belongs to the plan.** It can keep them, drop them, or mark them as duplicates (they add a row to
     the multiple-testing count without adding information on `dv`). This note proposes only that the duplication be
     recorded before any result exists. The exam windows were not counted (PREREG 3.4), so whether AT-ALT differs
     there is not known.
4. **AT-C is AT one bar later, almost exactly** (information). The Confirmed alarm differs from the label shifted by
   one bar on 2 / 1 / 0 alarms of gold and 0 / 0 / 0 of BTC on `dv` (1 on BTC 1H with the tick volume; with the RSI
   switch 1 / 1 / 0 and 0 / 1 / 0). Each is a w = v + 2 case: the label shows, and the Confirmed alarm stays silent.
5. **AT-TICK** (information for PREREG 6.8 and 2.3). With BTC's tick volume, 87 / 89 / 81 % of the labels (1H / 4H /
   1D) are the same bar and side as with the Binance volume on `dv` (939 of 1,079, 271 of 305, 43 of 53). For
   comparison, the RSI switch (AT-R, no volume) keeps 89 / 91 / 87 % of them (955, 279 and 46), and 85 / 80 / 94 % of
   gold's (715 of 843, 193 of 241, 29 of 31).
6. **The traps that cannot bite on `dv`.** No MFI or RSI is ever exactly 50 (trap 4), no close, low or high ever
   equals the line (the ties of L.45-L.51, trap 12's price crosses), both MFI sums are never 0 together (trap 9's na
   MFI), and no two raw signals of opposite sides are one bar apart (trap 15). The rows' signals therefore do not
   depend on these readings there.
7. **What this work printed about bars outside `dv`** (for the after-the-freeze list of PREREG 11 item 9; written
   after about 02:20 IST on 29 Nov 2026). No value of the script is given. By kind:
   - in this note: the merge bars of two later starts, with their dates (section 6; most in the warm-up, several inside
     `e0`), and whether each series is identical on `dv`; the dates and length of BTC 1H's zero-volume run of February
     2018 and its merge bar (section 6, as PREREG 2.3 has them); that BTC 1H and 1D start on the zero line for hours or
     weeks of the warm-up; and statements that hold on every bar (the two ports agree; no MFI or RSI is ever exactly
     50; no raw signal follows one of the other side by one bar; the readings of traps 4 and 15 change nothing);
   - in the reconciliation test: the same merge bars (`MERGE`), the bar counts from the data start (`RECORDED`), and
     checks that print only whether they passed;
   - in the scratch logs and the console output of the reconciliation (`real.log`, `real.json`, `real2.log`,
     `real2.json`): the same kinds as the drafts' (11 item 9), per series over the whole span: event counts, what each
     reading alternative changes with the first and last bar it changes, the first raw signal and label with their
     dates, the zero line's last bar, the zero-volume runs, and the merge bars of each key; and one failing run of the
     test (`pytest_recon_real.log`, a threshold since corrected) printed gold 1D's label count from the data start;
   - port B's docstring now gives `dv` facts only.

## 10. Reconciliation of record (load3)

Written 29 Nov 2026, after the plan's freeze, once the shim existed (PREREG 3.3, 5.6), and before any rule of study 4
was run for profit or loss. Sections 1-9 describe the draft reconciliation on study 2's loader bars and stay as written.
Everything below is about indicator values and event counts: no AT rule was run, no trade list was made and no profit
or loss was computed. Every count here comes from `dv`. Every check that reads the bars before 2021-01-01 is reported
as passed or failed only: no value, count or date of those bars is given here, in the tests or in their output
(PREREG 3.4; 11, item 9).

**What changed in the tests.**
- **The bars come from the shim.** The real-bar fixtures of the reconciliation (`tests/test_tradeiq3_ind_at.py`) and
  of port B's own test (`tests/test_tradeiq3_ind_at_b.py`) load each symbol with
  `tradeiq3_market.load3(symbol, end="2026-11-13")` and build its bars with `Context3(mk).bars(tf)`.
  - The end is exclusive. It is `load3`'s own default before both freezes, written out so that the tests read the
    same bars after the freezes.
  - Study 2's `load` and `Context` are no longer called. The static scan (`tests/test_tradeiq3_static.py`) finds
    nothing in the three test files and gives `at` no draft tolerance.
  - Port A's own test (`tests/test_tradeiq3_ind_at_a.py`) reads synthetic bars only. Nothing in it had to move, and
    it is unchanged.
- **Volume.** Gold reads its tick volume. BTC reads the Binance BTCUSDT volume of the 1h klines that `load3` sets on
  the market (`Context3.volume(tf)`, PREREG 2.3), and its Exness tick volume (`Context3.volume(tf, source="tick")`,
  row AT-TICK). The test checks that BTC's klines were set by `load3`, with PREREG 2.3's last day.
- **What a failure prints.**
  - Every real-bar check goes through `check`. A failure names the series, the reading, the check and the keys that
    differ; for the recorded counts it also gives the `dv` counts.
  - Each real-bar test is wrapped (`real_bar_test`). Any other error, from an assert inside a helper, a port, numpy or
    the shim, is reported by its type alone.
  - So no array, value, bar, date or count from outside `dv` can be printed. A plain `assert` on an expression that
    holds arrays would let pytest print them, from the data start. A scratch probe on synthetic arrays confirmed that
    the wrapped failures print the message only.
- **Every constant the tests record now comes from `dv`.**
  - `RECORDED` no longer holds each series' bar count from the data start. It keeps the `dv` decision bars, the nine
    `dv` event counts and the `dv` labels per year.
  - `MERGE`, the merge bars of two later starts, is gone. The test now checks, pass or fail, that both later starts
    give every key but the RSI on every `dv` bar, and that the line and the discrete keys merge before `dv`.
  - The bit-for-bit test's floor on the labels counts them on `dv`: more than 30 (gold 1D has the fewest, 31).
  - In port B's real-bar test, the labels a year, the share of raw signals after a flat stretch, the alternation of
    the labels and the bars with both MFI sums 0 are now taken on `dv`. The last is 0 on every series. The draft's
    count of such bars from the data start is gone, and so are its bounds, in bars, on the merge of a start one year
    later. That start is now checked, pass or fail, as the two later starts are.
- **Two checks were extended or redefined.**
  - PREREG 5.6's truncation check runs at three cuts: 2021-01-01, as in the draft, and PREREG 7.5's 2024-01-01 and
    2026-11-01. Each cut is checked for both ports and every series. The draft compared port A's cut run with the full
    run; now each port's cut run is compared with its full run, and the two cut runs with each other.
  - The two later starts begin at the first bar of the timeframe that opens at or after the data start plus 7 or 182
    days, as PREREG 3.5 Part 2 defines run B. The data start is the market's first M1 bar, as `DATA.md`'s module
    (`tradeiq3_data.py`, its reading 5) reads 3.5's "gold's data start plus 182 days is 2016-07-03". The draft
    started them at the timeframe's first bar plus the offset (section 6).

**The series: fifteen**, as in section 3.
- Gold 1H, 4H and 1D, with its tick volume and with the RSI switch (AT-R).
- BTC 1H, 4H and 1D, with its Binance volume, with its tick volume (AT-TICK) and with the RSI switch.
- Each runs from its data start (gold 2016-01-03, BTC 2018-01-01) to 2026-11-13 00:00 UTC, exclusive.
- No claim market. AT has no claim-market rows (PREREG 6.11 names ST and the six), and no row reads AT's line on one.

**What was compared, and the result.** Port A was compared with port B on every bar from each data start: all 31 keys,
floats by their 64 bits with NaN on the same bars, the integers and flags exactly.

| Check | Series | Result |
|---|---|---|
| The bars: `load3`'s, from the data start (each timeframe's first bar, and the first M1 bar, on 5.6's day), complete and finite, nothing at or after 2026-11-13 00:00 UTC; BTC's klines set by `load3` with 2.3's last day, and no klines on gold; every volume finite and at least 0, BTC's two sources different; `dv` exactly the bars that close inside its span | gold and BTC, 1H / 4H / 1D | pass |
| All 31 keys under the script's readings, port A against port B; one side per bar; more than 30 labels on `dv` | all 15 | pass |
| The same under each of the 15 alternative readings both ports share, with the MFI switch; and under the 10 the RSI switch can meet, with it | the 6 MFI series (gold's tick volume, BTC's Binance volume); the 6 RSI series | pass |
| The recorded `dv` counts (`RECORDED`), both ports | all 15 | pass: section 7's counts, unchanged |
| What never happens on `dv`: no MFI or RSI of exactly 50; no close, low or high on the line; no opposite raw signals one bar apart; no label repeating a side; no bar with both MFI sums 0 (the MFI series). And more than 99 % of the raw signals follow a flat stretch of the line | all 15 | pass |
| The readings that change nothing on `dv` change nothing there (`>` at 50 and the w >= v + 1 filter on no bar at all); the last-bit readings move their last bits but no event and no counter on `dv`; the Confirmed alarm is the label one bar later on every `dv` bar but the recorded 0-2; port B's RSI guard changes nothing | all 15 (the guard: BTC's 3 RSI series) | pass, unchanged |
| The third opinion: the RMI port's `ta.mfi` gives both ports' sums and MFI | the 9 MFI series (both BTC volumes) | pass |
| Two later starts, run B from the first M1 bar + 7 and + 182 days: every key but the RSI on every `dv` bar, and the merge before `dv` | all 15 | pass |
| Truncation (5.6): cuts at 2021-01-01, 2024-01-01 and 2026-11-01, each port's cut run against its full run, and the two cut runs against each other | all 15 | pass |
| Port B's own real-bar test: the vectorised formulation and the invariants on every bar, the first values, a cut inside `dv`, a start one year later (every key but the RSI on `dv`, the merge before `dv`), `from_one` moving the four counters only; on `dv` the labels a year inside the sanity band, their alternation, the flat stretches, and both MFI sums never 0 | all 15 | pass |

- **Identical.** Every comparison passed on the first run of these tests on `load3`'s bars. No mismatch was found,
  nothing was fixed in either port, and no tolerance was used.
- The synthetic, hand-made, overflow and extreme-magnitude parts (sections 0-2 of the reconciliation) and the two
  ports' own synthetic tests read no market bars. They were rerun with the rest and pass.
- **Running it.** The three files together ran 294 tests: 62 in the reconciliation, 181 in port A's file and 51 in
  port B's, 20 of them on the real bars. None was skipped. They took 134 s at a maximum resident set of 1.85 GB,
  through the agents' memory lock.

**The `dv` counts on `load3`'s bars.** Both ports give these counts, and they are section 7's, unchanged. The window
is `dv` as section 7 counts it: the decision bars that close after 2021-01-01 00:00 and fill before 2026-11-13 00:00.
On gold and BTC these are exactly the bars that close inside the span (the test checks it). The 2026 column ends on
13 November. The last column counts the Confirmed alarms that are not the label one bar later (section 9, item 4).

| Series | `dv` bars | Raw buys / sells | BUY / SELL | Confirmed BUY / SELL | Price crosses | Candle over / under | Labels 2021 / 2022 / 2023 / 2024 / 2025 / 2026 | Confirmed, not the label one bar later |
|---|---|---|---|---|---|---|---|---|
| Gold 1H | 34,626 | 1,456 / 1,270 | 421 / 422 | 419 / 422 | 3,975 | 1,861 / 1,705 | 142 / 152 / 141 / 145 / 145 / 118 | 2 |
| Gold 4H | 9,368 | 434 / 369 | 120 / 121 | 119 / 121 | 1,039 | 556 / 518 | 44 / 42 / 41 / 44 / 36 / 34 | 1 |
| Gold 1D | 1,512 | 69 / 46 | 15 / 16 | 15 / 16 | 175 | 77 / 86 | 7 / 7 / 8 / 4 / 2 / 3 | 0 |
| Gold 1H, RSI switch (AT-R) | 34,626 | 1,504 / 1,309 | 431 / 432 | 430 / 432 | 4,015 | 1,869 / 1,737 | 144 / 154 / 147 / 145 / 149 / 124 | 1 |
| Gold 4H, RSI switch (AT-R) | 9,368 | 453 / 385 | 127 / 128 | 126 / 128 | 1,049 | 556 / 523 | 48 / 44 / 43 / 46 / 36 / 38 | 1 |
| Gold 1D, RSI switch (AT-R) | 1,512 | 73 / 49 | 16 / 17 | 16 / 17 | 171 | 77 / 87 | 7 / 7 / 8 / 6 / 2 / 3 | 0 |
| BTC 1H, Binance volume | 51,235 | 1,945 / 1,896 | 539 / 540 | 539 / 540 | 5,845 | 2,619 / 2,428 | 181 / 178 / 173 / 179 / 206 / 162 | 0 |
| BTC 4H, Binance volume | 12,815 | 523 / 515 | 152 / 153 | 152 / 153 | 1,397 | 641 / 660 | 53 / 56 / 44 / 46 / 50 / 56 | 0 |
| BTC 1D, Binance volume | 2,136 | 85 / 89 | 26 / 27 | 26 / 27 | 233 | 111 / 107 | 7 / 10 / 7 / 13 / 8 / 8 | 0 |
| BTC 1H, tick volume (AT-TICK) | 51,235 | 1,923 / 1,850 | 529 / 530 | 529 / 529 | 5,745 | 2,614 / 2,424 | 179 / 176 / 169 / 175 / 198 / 162 | 1 |
| BTC 4H, tick volume (AT-TICK) | 12,815 | 520 / 499 | 152 / 153 | 152 / 153 | 1,383 | 644 / 651 | 51 / 58 / 44 / 46 / 50 / 56 | 0 |
| BTC 1D, tick volume (AT-TICK) | 2,136 | 87 / 89 | 26 / 27 | 26 / 27 | 233 | 111 / 107 | 5 / 12 / 7 / 13 / 8 / 8 | 0 |
| BTC 1H, RSI switch (AT-R) | 51,235 | 2,007 / 1,956 | 551 / 552 | 551 / 552 | 5,893 | 2,638 / 2,447 | 181 / 186 / 173 / 183 / 210 / 170 | 0 |
| BTC 4H, RSI switch (AT-R) | 12,815 | 547 / 530 | 156 / 157 | 155 / 157 | 1,393 | 654 / 671 | 53 / 58 / 48 / 46 / 52 / 56 | 1 |
| BTC 1D, RSI switch (AT-R) | 2,136 | 91 / 92 | 27 / 28 | 27 / 28 | 233 | 115 / 107 | 7 / 12 / 7 / 13 / 8 / 8 | 0 |

**Is the new test sharp?** The spec's six deliberate misreadings of port B (its section 10) were planted one at a time
as changed defaults of port B, by scratch code outside the repository; port A was not touched.
- **On `load3`'s bars.** The bars were loaded once, and the reconciliation's own real-bar test functions were run
  against each planted port B: every key, the `dv` counts, the readings that change nothing on `dv`, and truncation.
  With nothing planted, all of them pass.

| Misreading of port B | Caught by the real-bar tests |
|---|---|
| Wilder's ATR (trap 1) | on both symbols: every key, the `dv` counts and truncation |
| High - low on bar 0 (trap 2) | on both symbols, by the comparisons over the whole span (every key, truncation). The `dv` counts do not move |
| `>` at 50 (trap 4) | no. It changes nothing on any real bar (section 4) |
| The first level for `nz` (trap 10) | on BTC, by the comparisons over the whole span. The `dv` counts do not move |
| The w >= v + 1 label filter (trap 15) | no. It changes nothing on any real bar (section 4) |
| The Confirmed alarm as the label one bar later (trap 16) | on both symbols: every key, the `dv` counts and truncation |

- **The synthetic part catches all six.** That is the reconciliation's and port B's 93 tests that read no market bars.
  Between 23 and 57 of them fail for each misreading, and with nothing planted all 93 pass. The two that the real bars
  cannot show (traps 4 and 15) are caught there, as in section 3.

**Readings this pass made** (proposed for `DEVIATIONS.md`; none changes a number of the study).
1. **The load end is written out** as 2026-11-13, which is `load3`'s default before both freezes. So these tests read
   the span of record (PREREG 5.6: from the data start to 2026-11-13) once both freezes exist as well.
2. **No claim market for AT.** PREREG 5.6 asks for agreement on the 4H bars of the claim markets too, for "every
   series a rule reads". No AT row is a claim-market row: 6.11's are ST's and the six's, and AT is not one of the six
   (1.2). Nor does any row read AT's line (XTL, XAT, XAX) on a claim market. So AT's reconciliation of record covers
   gold and BTC only.
3. **"Both BTC volume sources where volume is read"** (5.6) are the Binance volume of `load3`'s klines
   (`Context3.volume(tf)`) and the tick volume (`Context3.volume(tf, source="tick")`).
4. **5.6's truncation check on the real bars** cuts each series after its last bar that closes at or before
   2021-01-01, 2024-01-01 and 2026-11-01, under the script's readings, for both ports and every series. Port B's own
   test keeps its cut inside `dv`, after the bar that closes at or before 2021-06-15 12:00.
5. **Run B of the two later starts** counts its offset from the market's first M1 bar, PREREG 3.5's data start as
   `tradeiq3_data.py` reads it, and no longer from the timeframe's first bar as in the draft. The check is pass or
   fail only; the merge checks of record are `DATA.md`'s.
6. **Constants from `dv` only.** What the draft's tests recorded or bounded about the bars before 2021-01-01 was
   dropped: `RECORDED`'s bar counts from the data start, `MERGE`, the floor on the labels counted from the data
   start, and port B's count of bars with both MFI sums 0 and its bounds on the merge of a start one year later. Their
   checks were replaced by pass-or-fail checks, or by the same count on `dv`. Port B's labels a year, flat stretches
   and alternation of the labels now read `dv` too. The dropped values are not repeated here; PREREG 11 item 9 lists
   their kinds.
7. **Real-bar checks report pass or fail only**, as described above. A `dv` count may be shown in a failure message.
8. **When a fixture skips.** It skips when the store lacks the symbol's first month or 2026-11, or when `load3`
   raises `FileNotFoundError` (a store month or a kline file is missing). Any other error of `load3` fails the test.
   The run of record had no skip.
9. **Claims about every bar that are not counts stay over the whole span, as pass or fail.** They are: the
   vectorised formulation, the invariants, the first values, `from_one`, and no MFI or RSI exactly 50 on any bar (the
   claim of port B's docstring) in port B's test; `>` at 50 and the w >= v + 1 filter changing nothing on any bar, and
   the last-bit readings moving some bit, in the reconciliation.

**Open.**
- Port A's module docstring (`backtesting/research/tradeiq3_ind_at.py`, its usage example) and port B's docstring
  (`tests/tradeiq3_oracle_at.py`, "What the readings change on our bars") still name study 2's loader. That was the
  loader of the draft reconciliation. Both are strings, which the static scan does not flag, and neither file was
  part of this pass.
- `DATA.md` (PREREG 2.4, 3.5) prints the merge checks of record: Part 2's two starts and Part 3's zero-volume run on
  BTC 1H. This pass checks only that the two later starts merge before `dv`.
- The readings above, and section 9's, are proposed entries. Logging them in `DEVIATIONS.md` before `run` (PREREG 5.6)
  is not part of this pass.
