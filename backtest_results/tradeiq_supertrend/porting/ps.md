# Precision Sniper (WillyAlgoTrader): how it was ported, and how the two ports were reconciled

Written 29 Nov 2026, before any rule of study 4 was run for profit or loss. This is for a reader who trades but does
not read Pine Script, TradingView's language. Everything below is about indicator values and event counts. No
Precision Sniper rule has been run, no trade list has been made, and no profit or loss has been computed. The
script's own model trade is ported because it decides which labels appear (section 1), but its outcomes (its exits,
its targets, its R) are neither counted nor printed here (PREREG 3.4).

- **The code:** `backtesting/research/tradeiq3_ind_ps.py` (port A, the production module).
- **The second port:** `tests/tradeiq3_oracle_ps.py` (port B, kept as the oracle).
- **The tests:**
  - `tests/test_tradeiq3_ind_ps.py`: the reconciliation;
  - `tests/test_tradeiq3_ind_ps_a.py` and `tests/test_tradeiq3_ind_ps_b.py`: each port's own tests.
- **The plan:** `PREREG.md` sections 6.4 (the PS rows), 5.6 (the ports), 3.1 and 3.4 (the windows, and what may be
  printed here), 2.3 (volume) and 4.1 (which decisions belong to a window).
- **The spec:** `survey/spec_sniper.md` ("trap N" below is a row of its section 12, "H1" .. "H13" its section 13).
- **The script:** "Precision Sniper [WillyAlgoTrader]", version 2.3.0, Pine v6, by "Willy | WillyAlgoTrader"; the copy
  has no licence line. It is the owner's copy `Precision Sniper Indicator.rtf` (sha256 `b20effbd...2ea2f55`, as in the
  spec). Line numbers (L...) are those of its plain-text conversion (`textutil -convert txt`, 1,023 lines, sha256
  `b1204034...d62c`). It is third-party code: cited here, never copied, and not in this repository.
- **The key** is `ps`. The spec proposed `sniper`.

**The bottom line.**
- Two ports were written from the script and the spec, without seeing each other's code.
- On the 1H, 4H and 1D bars of XAUUSDm and BTCUSDm, from each data start (gold 2016-01-03, BTC 2018-01-01) to
  2026-11-13, the two ports give the same numbers, bit for bit (the sign of zero included), on all 105 outputs and on
  every bar. No tolerance was needed anywhere. That holds:
  - with the PREREG's start date (the data start) and with the script's own (2020-01-01);
  - with gold's tick volume, BTC's Binance volume, BTC's Exness tick volume, and no volume at all;
  - under each of the 6 alternative readings both ports expose (where it applies), and under the input rows of
    PREREG 6.4 (evidence v1,
    the two grade filters, the 17:00 New York VWAP day, the 4H "Conservative" misreading, and the higher-timeframe
    filter switched on in both modes and both alignments). That is 83 runs compared on all keys.
- They also agree on 624 synthetic runs in the test (and 4,280 more in scratch): hand-made paths full of exact ties,
  random inputs inside the script's ranges, ten tick sizes, series cut to 0-200 bars.
- The reconciliation found three mismatches. None can occur with the study's settings, so they change no number here
  (section 5):
  1. a 24-hour session that does not start at midnight (port B was wrong);
  2. the float of a tick price when 1 / tick is not a whole number, for example a tick of 0.3 (port B was wrong);
  3. the sign of a zero price in a short's stop (port A was wrong).
- The test is sharp: 58 of 61 misreadings planted one at a time (30 in port A, 31 in port B) make it fail. The other
  3 change conditions the script never needs, so they cannot change any output (section 3).
- On `dv` (2021-01-01 to 2026-11-13) the script prints 177.7 / 13.3 / 2.0 labels a year on gold (1H / 4H / 1D) and
  247.3 / 27.3 / 3.6 on BTC, "RE" re-entry labels included (section 6). On 4H that is one label every 3.9 weeks on gold
  and one every 1.9 weeks on BTC.
- **Findings for the plan** (section 8):
  - **The start date changes no label on `dv`** on any series. PREREG 6.4 asked for this count: it is 0.
  - **SNP-NY on 4H is identical to SNP.** On UTC 4H bars the 17:00 New York day starts on exactly the same bars as the
    UTC day, so the VWAP is the same on every bar. Only 1H would differ (35 labels on gold 1H).
  - **SNP-AA on 4H and 1D is identical to SNP.** The "A+ and A" grade filter asks for the same number of factors as
    the Swing preset already does. Only 1H differs.

## 1. What the script computes

All settings are the script's defaults (L34-L126); nothing is tuned. Roughly 280 of the 1,023 lines compute anything
that decides a label; the rest are inputs, statistics, alerts, drawings and the dashboard.

1. **The profile (L129-L138).** The preset "Auto" picks the lengths by the chart's timeframe: up to 5 minutes
   "Scalping", up to 1 hour "Default", below 4 hours "Conservative", otherwise "Swing".
   - **1H is Default:** EMAs 9 / 21 / 55, RSI 13, ATR 14, a minimum score of 5 out of 10, a stop of 1.5 ATR.
   - **4H and 1D are Swing:** EMAs 13 / 34 / 89, RSI 21, ATR 20, a minimum score of 6 out of 10, a stop of 2.5 ATR.
     The tooltip's shorthand "<4h" for Conservative could be misread as covering 4H; the code says Swing (trap 2).
2. **The series (L199-L281), on every bar.**
   - Three EMAs of the close (fast, slow, trend), Wilder's ATR and its 42-bar mean, the RSI, the MACD histogram
     (12 / 26 / 9, whatever the preset) and the DMI (+DI, -DI and the ADX, 14 / 14).
   - The volume's 20-bar mean of the bars before (so a spike does not dilute itself), and a VWAP of (high + low +
     close) / 3 that restarts each UTC day.
   - The highest high and lowest low of the 10 bars before the bar ("prior" structure), and of the 11 bars ending at
     the bar ("swing" structure, for the stop).
3. **Readiness (L220-L222).** No label before the warm-up: max(trend EMA x 3, ATR + 42) bars, 165 on 1H and 267 on
   4H and 1D. Every series must also exist, and once volume has been seen its mean must be above 0.
4. **The crosses (L227-L231).** A "bull cross" is the fast EMA crossing above the slow EMA; a "bear cross" the
   reverse. A "resume" is the close crossing back over the fast EMA while the fast EMA stays on its side of the slow
   one (the re-entry trigger).
5. **The evidence (L250-L278).** Up to eight factors, each worth 1 point (the higher-timeframe one 1.5):
   - the close on the trend EMA's side; the trend EMA rising (falling) over the fast length; the close above the
     previous 10-bar high (below the low); the MACD histogram rising (falling); the ADX at 20 or more with the DI on
     the side;
   - a volume spike (above 1.2 x the mean; it counts for both sides), and the close on the VWAP's side (intraday
     charts with volume only); the higher-timeframe bias (off by default).
   - With volume the maximum is 7 on 1H and 4H and 6 on 1D (no VWAP on a daily chart). The required evidence is the
     maximum times the larger of the minimum score / 10, 0.5 ("Hide C grade") and the grade filter's ratio: 4 of 7
     factors on 1H, 5 of 7 on 4H, 4 of 6 on 1D.
6. **The stop plan (L283-L300).** For each side on every bar:
   - the entry is the close rounded to the tick;
   - the ATR stop is the entry -/+ ATR x the preset's multiple; the structure stop is the 11-bar low - 0.2 ATR (high
     + 0.2 ATR); the wider of the two is taken;
   - it is capped at max(1.5 x the ATR distance, 2 ATR): 2.25 ATR on 1H, 3.75 ATR on 4H and 1D. "Cap and flag" keeps
     a capped plan;
   - the stop is rounded down (long) or up (short) to the tick, with a 1e-8 tick nudge so that a level a hair below a
     tick keeps it; the risk is the entry-to-stop distance; the targets are 1R, 2R and 3R, rounded to the tick;
   - the plan is valid when the risk is at least 2 ticks and the levels are in order and positive.
7. **The gate (L474-L501).** The first test that fails gives the code: 1 not ready, 2 outside the date window, 3
   outside the session, 4 high volatility (the ATR above 1.3 x its mean), 5 no momentum (the close not beyond both
   EMAs), 6 RSI extreme (at or above 75.94 / at or below 24.06 on 1H, 70.41 / 29.59 on 4H and 1D), 7 the
   higher-timeframe filter, 8 not enough evidence, 9 an invalid plan, 10 a capped plan under "Skip entry", 11 too far
   from the fast EMA. Code 0 passes.
8. **The model trade (L507-L686), once per bar at its close.**
   - **Phase 1:** a trade entered on an earlier bar checks its stop first (a gap through it fills at the open), then
     its targets in order; the third target closes it.
   - **Phase 2:** every cross resets the "cycle" (its side, its bar, its re-entries). A cross inside the date window
     and after the warm-up makes a candidate. Otherwise, a resume on the cycle's side makes a re-entry candidate, but
     only when the cycle's own trade has already closed, and at most once per cycle. The candidate is accepted when the
     gate passes and no trade of its side is open. **That is a label.**
   - **Phase 3:** an accepted opposite label closes the old trade at the close ("Reversal"). Otherwise the step stop
     moves, from the next bar on: to the entry after the first target, to the first target after the second.
   - **The entry:** a label opens a new trade at its close with the plan's stop and targets.
9. **The labels** read "Long" or "Short", with " RE" for a re-entry and the grade (A+, A, B or C).

**Why the model trade matters (trap 1).** A candidate on the side of a trade that is still open is dropped, and a
re-entry needs the cycle's trade to have closed. So which labels print depends on whether the script's own stops and
targets were reached: the label stream is not a function of the indicators alone, and both ports port the whole model.

**Timing.** The model runs only on confirmed bars (L507): a label is known at its bar's close and never repaints.
The higher-timeframe request uses the previous higher bar with `lookahead_on`, the standard non-repainting form.

## 2. The contract

`ps(o, h, l, c, v=None, **inputs)` returns a dict with exactly the 105 keys of `KEYS` (the same tuple in both
ports), each a numpy array with one value per bar: the value at that bar's close, NaN where Pine has na. 45 are
float64, 38 bool, 20 int8 and 2 uint8 (the factor bits). Port A's module docstring defines each key.

- **The groups of keys.**
  - The series of section 1 (the EMAs, ATR and its mean, RSI, histogram, DMI, volume mean, VWAP, the volume and
    readiness flags, the higher-timeframe values, the crosses and resumes, momentum, regime, the evidence factors as
    bits and as scores, the structure, the session and date flags).
  - Both sides' plans on every bar (`plan_e`, `plan_stop_*`, `plan_risk_*`, `plan_tp1_*` .. `plan_tp3_*`,
    `plan_capped_*`, `plan_valid_*`, `plan_origin_*`), the grades and the gate codes of both sides, and
    `cross_accept`, trap 1's alternative stream.
  - The model's state after the bar: the cycle, the candidate and its code, `signal` (+1 a "Long" label, -1 a
    "Short" label, 0 none), `signal_reentry`, the trade's fields, the exit reason and price, and the event flags.
- **The data keywords:** `t` (each bar's open time, UTC seconds, required), `tc` (close time; default `t` +
  `tf_seconds`), `tf_seconds` (seconds or a name such as "4H", required), `mintick` (0.001 for gold, 0.01 for BTC,
  required) and `htf_bars` (the higher bars when the higher timeframe is on).
- **The script's inputs** that can change a label, under one set of names, each defaulting to the script (L34-L82).
- **Prices.** Every price the model rounds is a whole number of ticks, given as the float nearest to its decimal
  (k / 10^digits). The risks are the float difference entry - stop as written (L294).

**The readings, under one set of names in both ports.** Each defaults to the script as written, as the spec reads
it. They exist to measure what a misreading would change.

| Trap | Keyword | The script's reading | The alternative |
|---|---|---|---|
| 22 | `ema_seed="first"` | every `ta.ema` starts at its first value | `"sma"`: na for length - 1 bars, then their mean |
| 5 | `vwap_anchor=None` | the VWAP restarts on each new UTC day of the bar's open time | a bool array of period starts (the 17:00 New York day, for example) |
| 4 | `htf_align="open"` | a chart bar reads the last higher bar closed by its open | `"close"`: closed by its close |
| 13, 14 | `tick_math="ticks"` | integer ticks; prices the float nearest their decimal | `"float"`: raw float64 as written |
| 20 | `dmi_tr0="na"` | the DMI's true range has no value on bar 0 | `"hl"`: high - low on bar 0 |
| 20 | `dmi_tie="zero"` | +DM needs the up move above the down move | `"plus"`: a tie goes to +DM |

Port B also has four keywords that port A does not offer, each defaulting to the script: `rsi_band` (a fixed RSI
band, trap 9), `score_eps` (the evidence epsilon, trap 8), `engine` (`False`: every gate-accepted cross is a label,
trap 1) and `first_bar_index` (the bar index of the first bar, trap 24). The other traps' alternatives are inputs
(`preset`, `start`, `v`, `evidence_model`, `grade_filter`) or the output `cross_accept`.

**What both ports refuse** (ValueError; the test checks them all): unequal lengths, 2-D input, an na or infinite
price or volume, missing or misshapen times, times that do not increase, a missing or non-positive timeframe, a
missing tick or one below 1e-8 (L143-L144), the first bar's configuration checks (L149-L162: the EMA order, the
target order, the partial fractions, start before end, a higher timeframe not strictly higher or without its bars,
the session's days and hours), an unknown option or reading, and a VWAP anchor of the wrong kind. An unknown keyword
is a TypeError.

## 3. What was compared, and how

- **The bars.** The study's 1H, 4H and 1D bars, from `tradeiq2_market.load(symbol, end="2026-11-13")` and
  `Context(mk).bars(tf)`.
  - Gold starts on 2016-01-03 (with the 2016 warm-up months) and BTC on 2018-01-01. Both end at 2026-11-13 00:00 UTC;
    nothing at or after that instant was loaded. Every bar is complete.
  - Every price is exactly k / 10^digits, as the store keeps it (the test checks it).
  - Volume: gold's tick volume and BTC's Binance BTCUSDT volume (`Context.volume`, PREREG 2.3), and BTC's Exness tick
    volume as the second reading (row SNP-TICK).
- **What had to agree.**
  - All 105 outputs on every bar, compared by their 64 bits: the same bits for every number (so +0.0 and -0.0
    differ), NaN on the same bars. Integers and yes/no flags were compared exactly.
  - The 83 real-bar runs: on each series the PREREG's inputs, the 2020 start date, no volume, BTC's tick volume, the
    6 readings of section 2 that change something in principle (`ema_seed`, `tick_math`, `dmi_tr0`, `dmi_tie`, the
    17:00 New York VWAP day on gold 1H and 4H, and, with the higher timeframe on, `htf_align`), evidence v1, the two
    grade filters, "Conservative" on 4H, and the higher-timeframe filter (1H reading 4H, 4H reading 1D) in "Soft score"
    and "Hard filter".
  - The `dv` counts of section 6, recorded in the test for both ports, with a digest of each label table.
  - What each alternative changes on `dv` (section 4), recorded in the test.
  - Port B's four extra keywords were counted; `engine=False` equals port A's `cross_accept` on every bar.
  - The findings of section 8, on every bar: on 4H the 17:00 New York day starts on exactly the UTC day's bars, for
    both symbols; with it gold 4H gives every key as the base, and so does "A+ and A" on 4H and 1D.
- **Synthetic bars** (in the test file; all compared bit for bit):
  - eight hand-made paths, each under five volumes (random, none, all zero, zero for the first half, sparse zeros) and
    six input sets (the defaults; short lengths with an open gate; with a confirmation window, three re-entries,
    "Skip entry" and a maximum extension; with four readings' alternatives (the SMA seed, raw floats and both DMI
    ones); with 1-tick risks; with the volatility "Widen SL" mode, evidence v1, a grade filter and a session filter):
    - a flat path (zero ranges: the ATR is 0 and nothing is ever ready);
    - a step (the EMAs tie on the flats; the RSI sits at 100, then 0);
    - whole-tick stairs, a zigzag, outside bars (DMI ties), one-tick moves (1-tick risks and 1-tick step stops),
      opening gaps (bars opening exactly at the stop), and runs of zero-range bars.

    A test checks that these paths reach what they are for: a low or high exactly at the stop or a target, an open
    exactly at the stop, EMA and DMI ties, zero ranges, 1-tick steps, every exit reason, waiting candidates and gate
    code 2.
  - An RSI exactly on its band (75.0 with an RSI length of 14) on 37 bars after the warm-up, where only the
    non-strict reading rejects (trap 9's strictness; no real bar comes within 1.4e-4 of the band).
  - 240 random input sets inside the script's ranges (L34-L82): every preset, source, option and reading, both tick
    models, a higher timeframe with its bars, VWAP anchors, sessions (including overnight and 24-hour ones), date
    windows, gaps, merged bars, zero volume, no volume, ten ticks (from 0.0001 to 1, and 0.3, 0.75, 0.03), 0 to 2,500
    bars. Every exit reason and every gate code but 2 is reached; code 2 needs a candidate still waiting when the end
    date arrives, and has a hand case.
  - 33 lengths from 0 to 200 bars, around every series' first value and both warm-ups, with and without volume.
  - The three mismatches by hand (section 5).
- **Scratch runs before the test** added 4,000 random input sets: 1,000, then 1,500 with both tick models and
  irregular close times, both before the fixes and without the 24-hour sessions; then 1,500 with every session after
  the fixes. They also ran 280 runs on seven ticks whose inverse is not a whole number. After the fixes of section 5
  all of them agree.
- **Is the test sharp?** It was rerun with one misreading planted at a time, in a mutated in-memory copy of one port.
  - **30 in port A and 31 in port B.** They include the spec's traps (the 4H preset, the EMA seed, the DMI's tie and
    first true range, the windows of the volume mean, the prior high and the swing low, the VWAP anchor, the
    structure only widening, the cap, the nudge, the rounding of ties, the targets' rounding, stop-first, the gap
    fill, the step stop's threshold and levels, the re-entry allowance, the cycle reset on every cross, momentum as
    terminal, the "already open" side, the volume latch, the VWAP point without volume, the date window, the session's
    evening, the higher-timeframe alignment, the warm-up, the RSI band's strictness), other orders of arithmetic, and
    the three mismatches.
  - **58 fail the test.** The other three cannot change any output, because they change a condition the script never
    needs:
    - L510's test that the bar comes after the trade's entry bar: phase 1 always runs before the entry of the same
      bar, so an active trade was always entered on an earlier bar (one plant in port A);
    - L575's test that the closed trade is on the cycle's side: a trade entered at or after the cycle's bar is always
      on the cycle's side, since the opposite side needs a cross, which starts a new cycle (one plant in each port).
- **Arithmetic.** Both ports follow the order of TradingView's reference code and of the script, so nothing had to be
  aligned: `pine_sma` adds the newest value first, each term divided before it is added; `pine_ema` / `pine_rma`
  compute `alpha * x + (1 - alpha) * previous`; the plan's operations run in the written order. Port A takes the EMA,
  RMA, SMA, ATR and RSI from study 1's verified helpers (`tradeiq_ind`), port B computes them itself.
- **Running it.** All three test files pass together: 243 tests in 3.8 minutes, at a peak of 1.6 GB of memory. That
  is 161 in port A's file, 44 in port B's and 38 in the reconciliation (12 on the real bars, about 3 of the 4
  minutes, mostly port B on the 1H bars); none is skipped on this machine.

## 4. The readings, with what each alternative changes on `dv`

**How to read the counts.**
- The window is `dv`: the harness's decision bars from 2021-01-01 to 2026-11-13 (section 6). The base is the PREREG's
  configuration: the data start, gold's tick volume, BTC's Binance volume, the script's defaults otherwise.
- "Labels" counts the `dv` bars whose label differs (a label added, lost or of the other side). Every row lists gold
  1H / 4H / 1D, then BTC 1H / 4H / 1D. The base has 1,042 / 78 / 12 and 1,450 / 160 / 21 labels on `dv`.
- Both ports give the same counts (the test asserts them); port B's own keywords are marked "B".

| # | Item (lines) | Reading used | Evidence | The alternative, and what it changes on `dv` |
|---|---|---|---|---|
| 1 | The Auto preset (L130, trap 2) | 4H (14,400 s) is Swing | As written: below 14,400 s Conservative, else Swing (a strict test) | "4H = Conservative" (the tooltip's "<4h" read inclusively): 120 and 181 labels on 4H; other timeframes are not affected |
| 2 | The start date (L40, L306, trap 3) | The PREREG's: the data start, a declared deviation (6.4) | PREREG 1.4, question 8 | The script's 2020-01-01: **0 labels on every series.** Every output is the same on `dv` from its first label on; before it, only on gold 1D, the last closed trade's fields differ (a different old trade; neither run holds one) until the first `dv` label on 2021-06-18 |
| 3 | The higher timeframe (L218-L219, trap 4) | Off: the timeframe input is empty, although the mode reads "Soft score" | As written; L139 | When it is switched on (1H reading 4H, 4H reading 1D), the bar read is the last higher bar closed by the chart bar's open (`request.security` of `x[1]` with `lookahead_on`, the harness's `htf_at_open`). Reading it at the close instead: 9 / 0 labels (gold 1H / 4H) and 8 / 0 (BTC) under "Soft score", 15 / 0 and 17 / 2 under "Hard filter"; the bias differs on 345 / 39 and 564 / 54 bars. Switching it on at all changes 394 / 67 and 545 / 111 labels ("Soft score"), 580 / 44 and 843 / 82 ("Hard filter") |
| 4 | The VWAP's day (L210, trap 5) | The UTC day of the bar's open time; gold's Sunday stub is a day of its own | `ta.vwap`'s default anchor is `timeframe.change("1D")`; PREREG 6.4 | The 17:00 New York day (row SNP-NY): gold 1H 35 labels (the VWAP differs on 33,925 bars, factor 6 on 1,968). **Gold 4H: nothing at all**, the VWAP is the same on every bar (section 8). 1D has no VWAP |
| 5 | Volume (L209-L217, L243, trap 6) | Gold tick volume, BTC Binance volume | PREREG 2.3 | BTC's tick volume (row SNP-TICK): 156 / 45 / 8 labels. No volume (two factors fewer, a maximum of 5): 177 / 87 / 10 and 274 / 96 / 15 |
| 6 | The EMA's start (trap 22) | The first value | Study 1's PREREG 5 (`pine_ema`) | The SMA of the first values: **0 labels.** Only the 1D trend EMA (and its slope) still differs in the last bits on 140 / 478 bars (gold / BTC), by at most 6.1e-15 / 2.8e-12 relative; every 1H and 4H value on `dv` is identical |
| 7 | Tick arithmetic (L186-L187, L284-L298, L513-L520, L625, traps 13-14) | Integer ticks; each price the float nearest its decimal; the bar prices compared as their ticks | The author's note (L141): Pine compares floats after rounding them to 9 decimals | Raw float64 as written: **0 labels and 0 decisions of the model** (exits, target touches, step stops, plan validity, candidate codes). The plan's and the trade's prices differ in the last bit on 31,044 / 8,368 / 1,436 and 44,982 / 10,928 / 1,684 bars |
| 8 | The DMI's first true range (L207, trap 20) | No value on bar 0 (`ta.tr`, as in TradingView's DMI script; study 2's reading) | Study 2's verified DMI | High - low on bar 0: **nothing on `dv`**; the ADX and both DIs are identical bit for bit |
| 9 | The DMI's tie (L207, trap 20) | +DM needs up > down; a tie gives 0 to both | TradingView's DMI script | A tie to +DM: gold 1H's ADX differs on 478 bars, by up to 1.34 points, but never across 20, so no factor and no label moves. Nothing on the other series |
| 10 | The evidence model (L52, L264-L265, trap 29) | v2 (the default) | As written | v1 (row SNP-V1, the video's spoken list): 673 / 124 / 20 and 975 / 152 / 26 labels |
| 11 | The grade filter (L47, L279) | "All" | As written | "A+ Only" (row SNP-A): 884 / 54 / 8 and 1,143 / 102 / 18 labels. "A+ and A" (row SNP-AA): 576 / 0 / 0 and 734 / 0 / 0. **On 4H and 1D it changes nothing** (section 8) |
| 12 | The labels depend on the model trade (L575, L591, L609, trap 1) | The whole model is ported: the labels are the chart's | As written | Every gate-accepted cross a label (`cross_accept`; port B's `engine=False`): 98 labels added and 195 lost on gold 1H, 19 / 11 on 4H, 3 / 1 on 1D; 199 / 261, 18 / 25 and 2 / 3 on BTC. The lost ones are the "RE" labels; the added ones are crosses dropped as "already open" |
| 13 | The evidence epsilon (L493, trap 8) | rejects when the evidence plus 1e-9 is below ratio x max | As written | Without the epsilon (B): **0 labels.** At every candidate the evidence is at least 0.5 (1H), 0.2 (4H) or 0.4 (1D) from the requirement |
| 14 | The RSI band (L233-L235, L489, trap 9) | 25 x sqrt(14 / length), kept within 15-35, around 50; a long is rejected at or above the upper line | As written | A fixed 70 / 30 (B): 33 / 0 / 0 and 45 / 0 / 0 labels (code 6 differs on 2,821 / 53 / 8 and 2,805 / 58 / 5 bars). The strictness: no `dv` RSI lies on its band (the closest is 1.4e-4 RSI points away, gold 1H), so a strict test would change nothing; a hand case covers it |
| 15 | A candidate's lifetime (L585-L590, traps 10-11) | Decided on its own bar (`confirmWindow` 0); a candidate without momentum is terminal | As written | Nothing to change at the default: no candidate waits, and a cross cannot lack momentum (with the close as the source, in exact arithmetic the close is beyond both EMAs whenever the fast one crosses the slow one); code 5 never occurs on `dv` |
| 16 | Bar counting (L221, trap 24) | `bar_index` counts from the first bar given | Pine counts from the chart's first bar | Counting 5,000 bars earlier (B): **0 labels**; on `dv` only the bar-index outputs move |
| 17 | The session (L302-L305, trap 25) | "Info only", 24 hours, every day: every bar is in session | As written | Matters only with "Filter entries". Overnight and 24-hour sessions not starting at midnight give their evening part to the next day's session (mismatch 1). Not verified on TradingView |
| 18 | Fixed by both, and covered by the planted misreadings | The windows (trap 7), the stop plan (trap 12), stop-first (trap 15), the step stop from the next bar (trap 16), the reversal (trap 17), the re-entries (trap 18), the cycle reset on every cross (trap 19), the fixed MACD (trap 21), the preset's ATR (trap 23), `timeframe.isintraday` = below 1 day (no VWAP on 1D), the volume latch (L211-L213) | As written, and the spec | Section 3 |

## 5. Mismatches found, and how each was resolved

**1. A 24-hour session that does not start at midnight (L302-L304, L307-L311).**
- **What differed.** `in_session`, for a session such as "1700-1700" on days 2-6 (Monday to Friday), and with "Filter
  entries" the gate (code 3) and everything after it.
  - Both ports give an overnight session's evening part (for example 17:00-24:00 of "1700-0900") to the next day's
    session, as an exchange's trading day works.
  - For a session whose start equals its end, port A did the same when the start is not midnight. Port B took the
    calendar day.
- **How it was found.** Random sessions: 14 of the first 200 random sets differed, all with "0800-0800" or
  "1700-1700" on some days only.
- **Who was right.** Port A.
  - With port B's reading the start time of a 24-hour session would have no effect at all: "1700-1700" would equal
    "0000-0000" on every bar.
  - The script's own session-start test (L307-L311, display only) starts a gapless session once the clock of the
    session's time zone passes the start time: the author's session runs from 17:00 to 17:00.
  - "1700-1700" on days 2-6 is how the FX week is written: Sunday 17:00 to Friday 17:00 New York. Port B's reading
    put Friday's evening in and Sunday's evening out.
  - Neither reading can be checked without TradingView.
- **The fix.** Port B's `session_checker` gives the evening part of such a session to the next day.
- **The tests.** The reconciliation has the FX week by hand: two weeks of 1H bars, in session from Sunday 22:00 to
  Friday 22:00 UTC (17:00 New York in winter). The old reading differs on 28 bars (7 on each of two Sundays and two
  Fridays). Port B's own test gained the case.
- **Effect on the study: none.** The default session is "Info only", 24 hours, every day: every bar is in session.

**2. The float of a tick price when 1 / tick is not a whole number (L186-L187, L284, L295-L297; trap 13).**
- **What differed.** With `tick_math="ticks"` both ports compute every rounded price as a whole number of ticks. Its
  float was the double nearest to its decimal in port A. Port B used k / (1 / tick) when 1 / tick is a whole number,
  but k x tick otherwise: with a tick of 0.3, 6,704 ticks came out as 2011.1999999999998 instead of 2011.2.
- **How it was found.** Random ticks: all 40 runs on each of 0.3, 0.03, 0.003, 0.15, 0.06 and 0.007 differed, in the
  plan's prices and the trade's.
- **Who was right.** Port A. Trap 13's reading is that the prices are exact decimals represented by their nearest
  doubles; k x tick carries the float error of the tick itself, which is exactly the error the reading exists to
  remove ("k x 0.001 differs from k / 1000 in the last bit for about 13 % of gold prices", the spec).
- **The fix.** Port B's `TickPrices` finds the tick's exact decimal m / 10^d and divides k x m by 10^d (one correctly
  rounded division, as port A does). Both ports refuse a tick that is not a decimal of at most 12 digits.
- **The tests.** The reconciliation checks four such ticks by hand against exact fractions, bit for bit; port B's own
  test gained the case.
- **Effect on the study: none.** Gold's 0.001 and BTC's 0.01 are 10^-digits, where the two ways were always equal
  (as for every market of PREREG 6.4).

**3. The sign of a zero price in a short's stop (L187).**
- **What differed.** A short's stop that rounds up to the price 0 was -0.0 in port A and +0.0 in port B.
- **How it was found.** A random walk through zero with a tick of 0.75; one bar differed, in `plan_stop_short` only.
- **Who was right.** Port B. `roundUp(x)` (L187) takes k = ceil(x / tick - 1e-8) and rounds k ticks to the tick.
  Pine's `math.ceil` returns an integer, and an integer has no sign, so the stop is 0 ticks rounded to the tick:
  +0.0. Port A's numpy ceil of a value between -1 and 0 is -0.0, and its tick price kept that sign.
- **The fix.** Port A's `_Ticks.canon` adds 0.0, which turns -0.0 into +0.0 and leaves every other value as it is.
- **The tests.** The reconciliation has the case by hand: bars at -2 with a high of -1, a low of -3, a tick of 1 and a
  stop of 0.5 ATR put the short's stop at 0 from bar 10. Port A's own test gained it, with every rounding function at
  and around zero.
- **Effect on the study: none.** It needs a price of zero; gold and BTC never trade there.

**No other mismatch.** Every real series, every reading, every input row and every synthetic case agreed bit for bit,
NaN included, before and after the fixes. No arithmetic needed aligning.

**Differences that are not mismatches** (outside the shared contract; both ports' docstrings say so):
- **Input ranges.** Port A refuses inputs outside the settings dialog's minimum and maximum (L39-L69) and a negative
  volume. Port B keeps its ranges open, so that its hand tests can use short lengths, and computes.
- **Off-grid prices.** With `tick_math="ticks"` port B refuses bar prices that are not tick multiples; port A reads
  them as their nearest tick. The study's prices are always on the grid.
- **An unknown session time zone** is a ValueError in port A and zoneinfo's KeyError in port B.
- **Port B's four extra keywords** (section 2).
- **Timeframe names.** Each port accepts a few names the other does not (port A "H1", port B "M" for a month). Seconds
  and the study's names ("1H", "4H", "1D", "M5", "M15", "1W") work in both.

**Corrections to the ports' own notes.**
- Port B's docstring said the float of a tick price is "k x tick for a tick that is not 10^-digits", while its code
  used k / (1 / tick) for ticks such as 0.25 or 0.05. Both now say and do the same: the nearest double to the
  decimal.
- Port B's report and its own real-bar test counted labels from 2020-01-01 over the whole span. PREREG 3.4 allows
  event counts here from `dv` only; section 6 replaces them.

## 6. Event counts per symbol and timeframe on `dv` (2021-01-01 to 2026-11-13)

**The data.**
- The study's bars, and the values of port A and port B, which are identical.
- The PREREG's configuration: the data start, gold's tick volume, BTC's Binance volume; the BTC rows "(tick)" use
  Exness tick volume (row SNP-TICK). Every bar of `dv` is ready (warmed up, every series present).
- The window is `dv` (PREREG 3.1), counted as the harness counts a decision (PREREG 4.1):
  - a bar counts if it closes after 2021-01-01 00:00 UTC and its fill (the first M1 bar at or after its close) comes
    before 2026-11-13 00:00;
  - that leaves out the last bar of each series, which closes at 2026-11-13 00:00.
- The window is 5.86 years long. The 2026 column ends on 13 November. A label counts in the UTC year in which its bar
  closes (a close at exactly 00:00 on 1 January counts for the year before).
- Counts only: no rule was run, no profit or loss was computed, and the model trade's exits and targets are not
  counted (PREREG 3.4). The "RE" labels and the "already open" drops depend on whether the model's stops and targets
  were reached; the plan lists them as outcome-adjacent (disclosure 11.9), and prints them from `dv` only.

**The labels, long / short (of which "RE").**

| Series | Bars | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | `dv` | A year |
|---|---|---|---|---|---|---|---|---|---|
| Gold 1H | 34,626 | 96 / 90 (39) | 79 / 91 (29) | 103 / 90 (34) | 86 / 90 (37) | 95 / 74 (31) | 73 / 75 (25) | 532 / 510 (195) | 177.7 |
| Gold 4H | 9,368 | 8 / 12 (3) | 8 / 6 (2) | 10 / 3 (2) | 7 / 4 (1) | 5 / 2 (1) | 6 / 7 (2) | 44 / 34 (11) | 13.3 |
| Gold 1D | 1,512 | 0 / 2 (0) | 1 / 1 (0) | 3 / 0 (1) | 1 / 1 (0) | 1 / 0 (0) | 1 / 1 (0) | 7 / 5 (1) | 2.0 |
| BTC 1H | 51,235 | 123 / 142 (46) | 111 / 132 (35) | 154 / 116 (63) | 121 / 102 (41) | 123 / 128 (46) | 94 / 104 (30) | 726 / 724 (261) | 247.3 |
| BTC 4H | 12,815 | 14 / 14 (3) | 17 / 13 (4) | 15 / 9 (6) | 13 / 8 (3) | 16 / 15 (6) | 13 / 13 (3) | 88 / 72 (25) | 27.3 |
| BTC 1D | 2,136 | 2 / 2 (0) | 1 / 3 (0) | 1 / 0 (0) | 3 / 1 (1) | 2 / 1 (0) | 2 / 3 (2) | 11 / 10 (3) | 3.6 |
| BTC 1H (tick) | 51,235 | 121 / 132 (46) | 97 / 128 (33) | 133 / 94 (51) | 117 / 98 (37) | 121 / 114 (43) | 91 / 96 (30) | 680 / 662 (240) | 228.8 |
| BTC 4H (tick) | 12,815 | 8 / 9 (2) | 16 / 13 (4) | 13 / 5 (4) | 10 / 8 (2) | 8 / 12 (4) | 10 / 9 (2) | 65 / 56 (18) | 20.6 |
| BTC 1D (tick) | 2,136 | 2 / 1 (0) | 0 / 2 (0) | 1 / 0 (0) | 1 / 1 (0) | 1 / 0 (0) | 2 / 2 (2) | 7 / 6 (2) | 2.2 |

**The candidates and the gate.**

| Series | Crosses up / down | Candidates (of which re-entry) | Passed the gate | Labels | Dropped: already open | Rejected: high volatility / RSI / evidence | `cross_accept` long / short | Stop at the label: ATR / structure / capped |
|---|---|---|---|---|---|---|---|---|
| Gold 1H | 771 / 772 | 1,799 (256) | 1,140 | 1,042 | 114 | 120 / 2 / 537 | 479 / 466 | 57 / 220 / 765 |
| Gold 4H | 133 / 134 | 287 (20) | 97 | 78 | 33 | 11 / 0 / 179 | 44 / 42 | 13 / 29 / 36 |
| Gold 1D | 19 / 20 | 44 (5) | 15 | 12 | 7 | 0 / 0 / 29 | 7 / 7 | 2 / 3 / 7 |
| BTC 1H | 1,165 / 1,166 | 2,787 (456) | 1,649 | 1,450 | 234 | 307 / 2 / 829 | 702 / 686 | 106 / 327 / 1,017 |
| BTC 4H | 193 / 194 | 435 (48) | 178 | 160 | 32 | 19 / 1 / 237 | 86 / 67 | 37 / 62 / 61 |
| BTC 1D | 27 / 28 | 60 (5) | 23 | 21 | 4 | 3 / 0 / 34 | 9 / 11 | 2 / 11 / 8 |
| BTC 1H (tick) | 1,165 / 1,166 | 2,752 (421) | 1,553 | 1,342 | 248 | 298 / 2 / 899 | 671 / 642 | not counted |
| BTC 4H (tick) | 193 / 194 | 422 (35) | 134 | 121 | 35 | 16 / 1 / 271 | 65 / 51 | not counted |
| BTC 1D (tick) | 27 / 28 | 58 (3) | 16 | 13 | 4 | 2 / 0 / 40 | 6 / 8 | not counted |

**The columns.**
- **Candidates:** the crosses inside the window and the re-entry candidates; each is decided on its own bar.
- **Passed the gate:** code 0. It is a label unless a trade of its side is open; "Dropped: already open" also counts
  the drops whose code was not 0.
- **Rejected:** codes 4 (the ATR above 1.3 x its mean), 6 (RSI extreme) and 8 (not enough evidence). No candidate on
  `dv` fails readiness, the date window, the session, momentum, the plan or the extension (codes 1-3, 5, 7, 9-11).
- **`cross_accept`:** the crosses whose side passes the gate, ignoring the model trade (trap 1's alternative stream).
- **Stop at the label:** where the label's stop comes from (L299): the ATR stop, the 11-bar structure, or the cap
  (structure beyond the cap, "Cap and flag").

**Notes on the counts.**
- **Evidence is the main filter.** Of the candidates, 30 / 62 / 66 % (gold 1H / 4H / 1D) and 30 / 54 / 57 % (BTC) fail
  on evidence; the 4H bar needs 5 of its 7 factors.
- **Most stops sit at the cap.** On 1H, 73 % of gold's labels and 70 % of BTC's have the stop at the cap of 2.25 ATR:
  the 11-bar structure lies farther away.
- **4H is thin on gold**: 78 labels in almost six years, 13.3 a year. The video reports 1,987 trades on 11 markets
  over about the same span on 4H, some 180 a market; it traded the labels one position at a time, so its trades are at
  most its labels. Its feed and bars are TradingView's, not these.
- **1D is very thin**: 12 labels on gold and 21 on BTC on `dv`.
- **BTC's tick volume** gives 7 / 24 / 38 % fewer labels (1H / 4H / 1D) than Binance volume.
- **The reconciliation test records** every count above (both volumes on BTC), the labels per year, and a digest of
  each series' `dv` label table (open time, side, "RE"), for both ports.

## 7. What may still differ from TradingView

1. **The bars.**
   - The house builds the 1H / 4H / 1D bars on UTC boundaries from Exness's tick archive (the bid), merging a short
     UTC day into the next.
   - TradingView's 4H and 1D bars for a broker symbol may follow the broker's session, and its feed may differ tick by
     tick. A cross, and so a label, can then land on another bar, most likely on 4H and 1D.
2. **The VWAP's day.** Our day is the UTC day of the bar's open time, with gold's Sunday stub a day of its own
   (PREREG 6.4). TradingView's session day for Exness gold may start at 17:00 New York (row SNP-NY). On 1H that moves
   35 gold labels on `dv`; on 4H nothing (section 8).
3. **Volume.** TradingView's Exness feed shows tick volume for BTC too (row SNP-TICK); the PREREG's base reads Binance
   volume.
4. **The built-ins.** TradingView's `ta.ema`, `ta.rma`, `ta.dmi` and `ta.vwap` are native code; both ports follow the
   reference code and the studies' verified readings. Any difference would be in the last bits: the tick model and
   the EMA's start, which change many last bits, move no label (section 4).
5. **The history start.** TradingView counts `bar_index` from the chart's first loaded bar, and seeds its EMAs there.
   The warm-up (165-267 bars) ends long before `dv`. Every label on `dv` is the same with the entries starting at the
   data start or at 2020-01-01, with `bar_index` counted 5,000 bars earlier, and with the EMAs seeded by their SMA
   (section 4, rows 2, 6 and 16).
6. **Sessions.** The day an overnight or 24-hour session belongs to (mismatch 1) is unverified; it matters only with
   "Filter entries".
7. **The label budget.** A chart keeps at most 500 labels (L8), entries and exits together, so only the latest ~250
   trades are visible: a visual check against TradingView must look at recent bars.
8. **The live bar.** The model runs on confirmed bars only, so labels never repaint; the dashboard's candidate status
   is evaluated live and is information only.

## 8. Readings and findings that add to the plan (proposed entries for `DEVIATIONS.md`)

These are written before any PS rule result exists. Nothing here changes the signal of an eligible PS row.

1. **The start date (PREREG 6.4: "the porting notes count, on `dv`, the labels that differ").**
   - **The count: 0** on all six series, with both BTC volumes. Every output is the same on `dv` from the first `dv`
     label on, and every label is the same.
   - **So.** On the selection windows (`d`, `v`, `dv`) row SNP-2020 trades the same labels as SNP 4H. The two still
     differ on the exams: with the 2020 start there is no label before 2020.
2. **SNP-NY on 4H is identical to SNP.**
   - **What.** On UTC 4H bars the 17:00 New York day starts on exactly the bars where the UTC day starts: 17:00 New
     York is 21:00 or 22:00 UTC, inside the 20:00-24:00 bar, so the bar at 20:00 still belongs to the old day and the
     bar at 00:00 begins the new one, in winter and in summer. The two days start on the same bars on every 4H bar of
     both symbols, from the data start on; the VWAP is the same on every gold 4H bar, bit for bit, and so is every
     output. (On 1H they start on different bars: about 5,000 of gold's and 6,400 of BTC's.)
   - **Every window is affected,** since this is a property of the bars, not of the data.
   - **So.** SNP-NY's two rows (LS / LO, 4H, gold) would trade the same signals as SNP 4H. The plan can keep them,
     drop them, or move the sensitivity to 1H, where the 17:00 day changes 35 gold labels on `dv`. This note proposes
     only that the duplication be recorded before any result exists.
3. **SNP-AA on 4H and 1D is identical to SNP.**
   - **What.** The required evidence is the maximum times the largest of the minimum score / 10, 0.5 and the grade
     filter's ratio (L279). On 4H, "A+ and A" asks for 0.65 x 7 = 4.55 and the Swing preset for 0.6 x 7 = 4.2: both mean
     5 of 7 factors. On 1D, 0.65 x 6 = 3.9 and 0.6 x 6 = 3.6: both mean 4 of 6. On 1H (the Default preset's 0.5) it
     raises the requirement from 4 to 5 of 7 and changes 576 gold and 734 BTC labels.
   - **So.** SNP-AA's 4H and 1D rows (LS / LO) trade the same signals as SNP's on every window. "A+ Only" (0.8: 6 of 7,
     5 of 6) differs on every timeframe.
4. **The two unverified conventions of section 5** (the day of an overnight or 24-hour session; the float of a tick
   that is not a power of ten) concern no row of the plan: every row keeps the "Info only" session, and every market's
   tick is 10^-digits.

## 9. Disclosure: what the reconciliation's scratch runs printed

The reconciliation's scratch runs (outside the repository, in the session's scratchpad) loaded the same bars to
2026-11-13 and printed, beyond the counts above:
- per series, the whole span's label totals (long, short, "RE") for both start dates, both BTC volumes and no volume:
  the exam windows included, as port B's report had already printed from 2020;
- for the two start dates, the bar of each series where their outputs last differ (in January-April 2020, inside
  `e1`, on five series; on gold 1D the 2021 date of section 4);
- on `dv` only, the model trade's exits by reason, its target touches and its step stops. They are the script's own
  statistics, so they are not reproduced here (PREREG 3.4).

No rule was run, no trade list was made, and no profit or loss was computed. No reading of either port was chosen on
these counts: every reading is the spec's.

## 10. Reconciliation of record (load3)

Written 29 Nov 2026, once the shim existed (PREREG 3.3, 5.6), before any rule of study 4 was run for profit or loss.
As in section 6, every count here comes from `dv`. A check that reads the whole span, the bars before 2021-01-01
included, is reported as passed or failed only (PREREG 3.4, 11 item 9): no value, count or date of those bars is
given here, in the tests or in their output.

**What changed.**
- **The bars come from the shim.** The real-bar fixtures of the reconciliation (`tests/test_tradeiq3_ind_ps.py`) and
  of port B's own test (`tests/test_tradeiq3_ind_ps_b.py`) use `tradeiq3_market.load3(symbol)` and
  `Context3(mk).bars(tf)`. `load3` loads each market from its data start (`DATA_START`, its store's first month;
  PREREG 2.1, 5.6) to 2026-11-13 00:00 UTC.
  - Study 2's `load(symbol, end="2026-11-13")` and `Context` are no longer called, so the static scan
    (`tests/test_tradeiq3_static.py`) gives `ps` no draft exemption.
  - Port A's own test (`tests/test_tradeiq3_ind_ps_a.py`) reads synthetic bars only and is unchanged.
- **Volume.** Gold and the claim markets read their tick volume (`Context3.volume`). BTC reads the Binance BTCUSDT
  volume of the 1h klines that `load3` sets on the market (PREREG 2.3), and its Exness tick volume through
  `Context3.volume(tf, source="tick")` (row SNP-TICK). The test checks that BTC's klines were set by `load3`, with
  the shim's `last_day`.
- **Four more series:** the 4H bars of EURUSDm, GBPUSDm, USDJPYm and USTECm (PREREG 5.6, 6.11). Each has its own tick,
  10^-digits: 0.00001, 0.00001, 0.001 and 0.01 (6.4).
- **What a failure prints.**
  - Assertion rewriting is off in the reconciliation module (`PYTEST_DONT_REWRITE`), so pytest prints no array of a
    failed check, only the check's own message.
  - Those messages name `dv` bars only (`why_dv`: the first `dv` bars where a key differs, and only whether any bar
    outside `dv` differs).
  - An error raised on the real bars (by a port, the shim or numpy) is reported by its type only (`real_check`).
  - Port B's real-bar test reports only the name of the step that failed (`real_step`).
- **Nothing else.** No port changed. No constant recorded for gold or BTC changed.

**What was compared.** Port A against port B, as in section 3: all 105 outputs on every bar, from each market's data
start to 2026-11-13, by their 64 bits, with NaN on the same bars.
- **Gold and BTC, 1H / 4H / 1D: the 83 runs of section 3.**
  - The PREREG's inputs, the 2020 start date, no volume and BTC's tick volume.
  - The six readings of section 2, evidence v1, both grade filters, the 17:00 New York VWAP day (gold 1H and 4H),
    "Conservative" on 4H, and the higher-timeframe filter in both modes and both alignments.
  - Port B's four extra keywords were run against port A's base.
- **The four claim markets, 4H: 4 runs.** Each has its data start, its tick and its tick volume, with the PREREG's
  inputs otherwise. Those are the only inputs their rows V(PS) and K(PS) read (6.11).
- **The `dv` counts, from both ports:**
  - for gold and BTC, section 6's counts, section 4's counts of what each alternative changes, and port B's keyword
    counts;
  - for the claim markets, the new counts below.

**The result: every check passed.**
- **All 87 runs are identical in the two ports**, on every key and every bar.
- **The checks over the whole span pass on all six markets:**
  - nothing at or after 2026-11-13 00:00 UTC is in memory;
  - each market's data start and tick are the plan's;
  - every bar is complete, and every price is exactly k / 10^digits;
  - every volume is finite and at least 0, and the PREREG's volume of every market but BTC is its tick volume.
- **Port B's own real-bar test passes on `load3`'s bars:** the contract, the engine's invariants, a cut at one T, and
  BTC's tick volume.
- **Gold and BTC: every count recorded on study 2's loader's bars holds unchanged on `load3`'s bars.** That covers:
  - section 6's tables, both BTC volumes included, with the labels per year and the digests of the label tables;
  - section 4's counts of what each alternative changes, labels and series;
  - port B's keyword counts;
  - section 8's findings: the start date changes no label on `dv`, SNP-NY 4H gives every key as SNP, and so does
    SNP-AA on 4H and 1D.
- **The run.** The three test files pass together through the study's memory lock: 255 tests in 4.3 minutes, at a
  maximum resident set of 1.9 GB, none skipped. That is 161 in port A's file, 44 in port B's and 50 in the
  reconciliation, 24 of them on the real bars.

**The claim markets on `dv`.**
- `dv` here is gold's and BTC's span, 2021-01-01 to 2026-11-13, with the same decision bars: a bar counts if it closes
  after 2021-01-01 00:00 UTC and its fill comes before 2026-11-13 00:00 (PREREG 4.1).
- The claim rows are scored on `cw` (to 2026-11-01), which lies inside this span.
- The counts are of labels and candidates only, as in section 6.

**The labels, long / short (of which "RE").**

| Series | Bars | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | `dv` | A year |
|---|---|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 9,419 | 4 / 9 (1) | 9 / 10 (2) | 9 / 5 (1) | 8 / 8 (1) | 7 / 8 (3) | 7 / 8 (2) | 44 / 48 (10) | 15.7 |
| GBPUSDm 4H | 9,434 | 7 / 12 (5) | 6 / 10 (2) | 14 / 10 (4) | 5 / 9 (0) | 11 / 7 (1) | 8 / 13 (3) | 51 / 61 (15) | 19.1 |
| USDJPYm 4H | 9,431 | 16 / 13 (5) | 7 / 5 (1) | 10 / 9 (4) | 8 / 5 (3) | 7 / 6 (1) | 8 / 5 (0) | 56 / 43 (14) | 16.9 |
| USTECm 4H | 9,191 | 9 / 8 (3) | 8 / 11 (2) | 13 / 8 (3) | 17 / 12 (5) | 10 / 8 (4) | 5 / 11 (3) | 62 / 58 (20) | 20.5 |

**The candidates and the gate.**

| Series | Crosses up / down | Candidates (of which re-entry) | Passed the gate | Labels | Dropped: already open | Rejected: high volatility / RSI / evidence | `cross_accept` long / short |
|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 137 / 138 | 297 (22) | 106 | 92 | 28 | 11 / 0 / 180 | 44 / 52 |
| GBPUSDm 4H | 139 / 140 | 308 (29) | 127 | 112 | 28 | 5 / 0 / 176 | 55 / 57 |
| USDJPYm 4H | 146 / 145 | 322 (31) | 116 | 99 | 30 | 18 / 0 / 188 | 58 / 44 |
| USTECm 4H | 133 / 133 | 301 (35) | 134 | 120 | 27 | 12 / 1 / 154 | 63 / 51 |

**Notes on the counts.**
- **The columns are section 6's.** The stop's origin at the label was not counted on these series.
- **Every `dv` bar is ready,** and the score's maximum is 7 on every one of them (volume on, the VWAP on 4H).
- **Only gate codes 0, 4, 6 and 8 occur, as on gold and BTC.** No candidate on `dv` fails readiness, the date window,
  the session, momentum, the plan or the extension (codes 1-3, 5, 7 and 9-11).
- **Evidence is again the main filter.** 61 / 57 / 58 / 51 % of the candidates fail on it (EURUSDm / GBPUSDm /
  USDJPYm / USTECm), against 62 % on gold 4H and 54 % on BTC 4H.
- **4H gives 15.7 to 20.5 labels a year here,** between gold's 13.3 and BTC's 27.3.
- **Outcome-adjacent counts.** The "RE" labels and the "already open" drops depend on the model trade's stops and
  targets (disclosure 11.9). They are given from `dv` only.
- **The test records** every count above, with a digest of each series' `dv` label table, for both ports
  (`_RECORDED`, volume "auto").

**Readings made here** (proposed entries for `DEVIATIONS.md`, written before any PS rule result exists):
1. **The claim markets' `dv`.**
   - The shim's `WINDOWS["dv"]` names gold and BTC only.
   - The counts above use the same span and decision bars on the claim markets. The claim rows' own windows (`cw`
     and its halves) lie inside that span.
2. **The claim markets' volume and tick.**
   - Volume: each market's tick volume (PREREG 2.3, `Context3.volume`).
   - Tick: 10^-digits of the shim's `CONTRACTS`, which the test checks against 6.4's list.
3. **The claim markets' start.**
   - Each market starts at its `DATA_START` (5.6: "the claim markets their first month").
   - The script's entry start date is the first bar's open time. That is 6.4's declared deviation, applied to these
     markets as to gold and BTC, since 6.11 runs PS's rows there with 6.4's settings.
4. **The claim markets' inputs.**
   - Only the PREREG's inputs are reconciled there.
   - The alternative readings, the input rows of 6.4 and port B's keywords are reconciled on gold and BTC only, since
     no claim row reads them (5.6: "every input value a row uses").
5. **The VWAP day on the claim markets** is the UTC day of the bar's open time (6.4), as on gold. Bars on a Sunday
   evening, where the week opens, form a day of their own, as gold's Sunday stub does.
6. **Reporting, not a reading of the plan.**
   - Failures of the real-bar checks print `dv` bars only, and errors print their type only, as above.
   - A missing store or kline folder skips the real-bar tests, as the shim's own real-bar tests do. The variable
     `ALCADEIAS_STORE_DIR` is removed while loading, so the repository's own store is read.

**Disclosure: what this work printed.**
- A scratch script outside the repository reused the test's `real_bars` to record the counts above. Per claim market,
  it printed whether the two ports agree on every bar (they do), the tick, and the `dv` counts above.
- The test runs printed their pass and skip summaries only.
- Nothing about a bar before 2021-01-01 was printed or recorded.
- The port drafts' scratch logs were not opened.
- No rule was run, no trade list was made, and no profit or loss was computed.
