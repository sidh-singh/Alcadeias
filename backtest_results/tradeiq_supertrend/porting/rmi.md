# RMI Trend Sniper (TZack88): how it was ported, and how the two ports were reconciled

Written 29 Nov 2026, before any rule of study 4 was run for profit or loss. This is for a reader who trades but does
not read Pine Script, TradingView's language. Everything below is about indicator values and event counts. No RMI
rule has been run and no profit or loss has been computed.

- **The code:** `backtesting/research/tradeiq3_ind_rmi.py` (port A, the production module).
- **The second port:** `tests/tradeiq3_oracle_rmi.py` (port B, kept as the oracle).
- **The tests:**
  - `tests/test_tradeiq3_ind_rmi.py`: the reconciliation;
  - `tests/test_tradeiq3_ind_rmi_a.py` and `tests/test_tradeiq3_ind_rmi_b.py`: each port's own tests.
- **The plan:** `PREREG.md` sections 6.3 (the RMI rows), 5.6 (the ports), 2.3 (BTC's volume), 3.1 and 3.4 (the
  windows, and what may be printed here), readings 15 and 19.
- **The spec:** `survey/spec_rmi.md` ("trap N" below is a row of its section 9, "hand test N" an item of its
  section 10).
- **The script:** "RMI Trend Sniper", Pine v5, MPL-2.0, © TZack88: the owner's copy `RMI Trend Sniper Indicator.rtf`
  (sha256 `6080b700…cc4d`, as in PREREG 1.1). Line numbers (L) are those of its plain-text conversion
  (`textutil -convert txt`, 101 lines). It is third-party code: cited here, never copied, and not in this repository.
- **The key** is `rmi`.

**The bottom line.**
- Two ports were written from the script and the spec, without seeing each other's code.
- On the 1H, 4H and 1D bars of XAUUSDm and BTCUSDm, from each data start (gold 2016-01-03, BTC 2018-01-01) to
  2026-11-13, the two ports give the same numbers, bit for bit (the sign of zero included), on all 28 outputs and on
  every bar.
  - That holds with both BTC volume sources: Binance, the study's, and Exness tick volume, the RMI-TICK row's.
  - It holds under the script's own readings and under each of the 10 alternative readings both ports have. Port B's
    4 other alternatives, which port A leaves out by design, agree with port A's own bar-by-bar transcription.
  - No tolerance was needed anywhere.
- They also agree on every input of both ports' own test suites (558 calls), on 312 random series and 23 hand-made
  ones in the test file, and on 15,000 more random cases in scratch.
- The reconciliation found four mismatches. None changes a value under the script's own readings on the study's
  bars, and none moves a signal under any reading there (section 5):
  - three in port A, all in alternative readings: the "x / 0 is na" reading now holds in every division, not in the
    MFI's alone; the simple range mean now changes the weights of L59, not the line alone; the band's close-term
    delay now sits inside `m`;
  - one in port B: `math.min` of +0.0 and -0.0 now gives -0.0 (IEEE 754-2019), as port A's numpy does and as the
    Supertrend reconciliation settled for its `max` / `min`;
  - and port A's inputs became keyword-only, as the contract says.
- A correction, not a mismatch: the spec calls the -0.0 of L22 harmless (trap 2). That holds under the script's SMA
  seed. Under the first-value seed (trap 3's alternative) a start of rising closes keeps `down` at -0.0.
- The test is sharp: each of 29 misreadings planted in port B makes it fail, and 21 of them already fail on the real
  bars. Three more changes that give the same doubles pass, as they must (section 3).
- On `dv` (2021-01-01 to 2026-11-13), the only window counted here, the script signals (BUY plus SELL) 81.3 / 23.0 /
  2.7 times a year on gold (1H / 4H / 1D), and 124.0 / 35.0 / 4.1 times on BTC with the Binance volume (96.0 / 28.1
  / 3.8 with the tick volume). Section 6 has the years.
- What the readings change on `dv` (section 4):
  - no alternative of traps 2, 3, 4, 6, 8, 12 or 13 changes any value or any signal there;
  - the "x / 0 is na" reading moves one BTC 1H BUY by 25 bars;
  - the crossing SELL changes the SELL condition on most of its bars, but no signal;
  - the display readings change display outputs only;
  - the classic RMI's lookback and Pine v6's lazy `and` are other indicators;
  - the tick volume moves most of BTC's signals.

## 1. What the script computes

All settings are the script's defaults (L13-L15): length 14, levels 66 and 30. The EMA length 5 and the band's
constants are written into the script. About 20 statements compute anything (the spec's section 11: 9 drive the
signals, about 10 more draw the band), on L8-L9, L19, L21-L25, L31-L46, L51-L62, L66, L70, L81-L82, L90-L93 and
L100-L101. The rest of the 101 lines are inputs, plots, colours, labels and alerts.

1. **The line (L21-L25).** Despite its name, the script computes no Relative Momentum Index (trap 1). Its line x is
   the average of two oscillators:
   - **the RSI(14) of the close:** Wilder's averages of the 1-bar gains and losses (L21-L22), then 100 − 100 / (1 +
     gains / losses) (L23). It is 100 when there is no loss and 0 when there is no gain. This is exactly study 1's
     house RSI;
   - **the MFI(14) of the typical price** (high + low + close) / 3 (L24, TradingView's `ta.mfi`). It weighs each bar's
     typical price by its volume, and compares the bars whose typical price rose with those whose typical price fell,
     over 14 bars. A bar whose typical price did not change counts on neither side. It is 100 when no typical price
     fell in 14 bars;
   - **x = (RSI + MFI) / 2** (L25), between 0 and 100.
2. **The direction filter (L34, L37).** The 5-bar EMA of the close, and whether it rose or fell on this bar.
3. **The state (L8-L9, L40-L46).** Two switches that keep their value from bar to bar.
   - It turns **positive** on a bar where x crosses above 66 while the EMA rises (L31-L34): the bar before strictly
     below 66, this bar strictly above 66 (and above 30).
   - It turns **negative** on any bar where x is below 30 while the EMA falls (L36-L37). That is a level, not a cross:
     a long stay below 30 keeps confirming it (trap 7).
   - Before the first such bar the state is neither (trap 13).
4. **The signals (L90-L93, L100-L101).** **BUY** is the bar where the state turns positive, **SELL** the bar where it
   turns negative.
   - They are the script's two alerts and its labels, and the RMI rows' signals (PREREG 6.3).
   - After the first they alternate. The first can be of either side.
   - A BUY condition while already positive, or a SELL condition while already negative, is no signal.
5. **Display only (L51-L87).** A band around a range-weighted average of the close. Nothing in the signals reads it.
   - The average (L58-L62) weighs each close by its bar's range divided by that bar's own 20-bar range sum. That is
     not the textbook sum(close × range) / sum(range) (trap 10).
   - The band (L51-L55) is 4 × min(0.3 × ATR(30), 0.3 % of the close), taken 20 bars back (trap 11).
   - The plotted line is the average minus the band while positive, plus the band while negative, and nothing before
     the first signal (L70). Then come the band edges and fills (L81-L87), and green candles while positive, red
     otherwise (L88, L95-L96).

**Timing.**
- Every value of bar t is final at bar t's close and uses bars 0 .. t only. There is no higher timeframe, no pivot and
  no offset.
- The band uses values 20 bars old: a lag, not a look-ahead.
- On TradingView's live, still-forming bar the state is rolled back before each tick. So a signal, and an alert set to
  fire intrabar, can appear and vanish before the close. Closed bars never change.

## 2. The contract

`rmi(o, h, l, c, v=None, *, length=14, pmom=66, nmom=30, **readings)`, in both ports, returns a dict of 28 arrays:
one value per bar, oldest first, each the value at that bar's close, NaN where Pine has na.

- **The inputs.**
  - The bid OHLC of the chart and its volume. `v` is required although the signature gives it a default: the MFI
    reads it. The open is checked but not read (only the candles draw it).
  - The volume: gold's Exness tick volume; BTC's Binance BTCUSDT spot volume (`Context.volume`, PREREG 2.3), where an
    hour without a kline has volume 0 and adds to neither money flow; BTC's Exness tick volume for the RMI-TICK row.
  - The script's inputs `length`, `pmom` and `nmom` (L13-L15) are integers and keyword-only. The display inputs
    (L16-L18) are not taken.
- **The outputs** (the spec's section 10, under its names):

| Outputs | What | First bar (defaults) |
|---|---|---|
| `dc`, `up`, `down`, `rsi` | the 1-bar change of the close, its two Wilder averages, the RSI (L21-L23) | 1; 14, 14, 14 |
| `tp`, `upper`, `lower`, `mf` | the typical price, the MFI's two 14-bar money flows, the MFI (L24) | 0; 13, 13, 13 |
| `rsi_mfi` | the line x (L25) | 14 |
| `e`, `de` | the 5-bar EMA of the close, seeded with the first close, and its change (L34, L37) | 0, 1 |
| `p_mom`, `n_mom` | the BUY and SELL conditions (L31-L37) | possible from 15 and 14 |
| `positive`, `negative`, `BUY`, `SELL` | the state and its changes (L8-L9, L40-L46, L90-L93, L100-L101) | the first event |
| `ATR30`, `m`, `Band` | display: ATR(30), min(0.3 × ATR30, 0.003 × close), 4 × m of 20 bars back (L51-L55) | 29, 29, 49 |
| `S`, `weight`, `num`, `tw`, `rwma` | display: the range average's sums, weights and value (L58-L62, L66) | 19, 19, 38, 38, 38 |
| `RWMA`, `max`, `min` | display: the plotted line and the band's edges (L70, L81-L82) | 49, or the first event if later |

- **Gaps the bars can cause.** `mf` (and x with it) is na where both money flows are 0 (14 bars without volume or
  without a moving typical price). `weight` and the sums after it are na for 20 bars after 20 bars of zero ranges
  (trap 12). Neither happens on `dv` (section 6).
- **Under an alternative reading, each output is the value of its script expression as the script read that way
  computes it** (section 5, mismatches 2 and 3).
- **The readings.** Each keyword's default is the script as written. The ports chose their own names for most of
  them; the reconciliation maps them.

| Trap | Port A | Port B | Values (the script's first; port A / port B where the names differ) |
|---|---|---|---|
| 1 | `momentum` | `momentum` | 1; any integer (the classic RMI's lookback is 4 or 5) |
| 3 | `rma_seed` | `rma_seed` | "sma"; "first" |
| 4 | `rsi_formula` | `rsi_guard` | "script"; "pine_rsi" / "reference" |
| 5 | `mfi_div0` | `div0` | "ieee"; "na" |
| 6 | `buy_prev_strict` | `buy_prev` | True / "lt"; False / "le" |
| 7 | `sell_test` | `sell_test` | "level"; "cross" |
| 8 | `ema_seed` | `ema_seed` | "first"; "sma" |
| 10 | `range_ma` | `range_mean` | "script" / "own_sum"; "simple" |
| 11 | `band_delay` | `band_delay` | "min"; "close"; "none" |
| 2 | none | `loss` | "neg_min"; "max_neg" |
| 9 | none | `lazy_and` | False; True |
| 13 | none | `start_state` | "none"; "positive"; "negative" |

- **Port A leaves traps 2, 9 and 13 out by design.** The script is unambiguous there and no row reads them. Port A's
  own tests hold the three as switches of their bar-by-bar transcription (`loss_form`, `lazy_and`, `state0`), and
  port B's three readings were compared with that transcription.
- **What both refuse, the same way:** bars that are not finite or not of one length, no volume, a length below 1, a
  bool or a string for a number, a reading outside its values (ValueError); inputs by position and the display input
  `filleshow` (TypeError).
- **Outside the shared contract, by design.** Port A also takes a `Fraction` for a number. Port B also takes a
  fractional threshold (its own tests use one to probe the strict comparison) and a negative volume. The script's
  inputs are integers and no market has a negative volume, so no caller passes any of them.
- **Speed.** BTC 1H (77,495 bars): port A about 0.04 s, port B about 1.4 s.

## 3. What was compared, and how

- **The bars.**
  - `tradeiq2_market.load(symbol, end="2026-11-13")`, whose end is exclusive, then `Context(mk).bars(tf)`. The last M1
    bar read ends by 2026-11-13 00:00 UTC, and nothing at or after that instant was loaded (PREREG 3.3; the test
    asserts it). BTC's Binance klines are read to the market's end (`load_binance(end=mk.end_s)`), the same instant.
  - Gold from 2016-01-03 23:00, BTC from 2018-01-01 00:00: 63,998 / 17,297 / 2,796 gold bars and 77,495 / 19,390 /
    3,233 BTC bars (1H / 4H / 1D), all complete.
- **What had to agree.**
  - All 28 outputs on every bar: floats by their 64 bits (so 0.0 and −0.0 differ) with NaN on the same bars, and the
    six yes / no outputs exactly.
  - This under the script's readings with every volume source (nine series), and under each of the 10 alternatives
    of the table above with the study's volume (60 more runs).
  - Port B's 4 own alternatives against port A's transcription on the same bars (24 runs). Under the lazy `and` every
    output is compared except `e` and `de`: there the two EMA calls of L34 and L37 differ, and port B reports L34's
    while port A's transcription reports the every-bar EMA.
  - The signal lists (bar, side), each port's own function on its own output; that the signals alternate; that each
    BUY is a BUY-condition bar and each SELL a SELL-condition bar.
  - The `dv` counts of sections 4 and 6, recorded in the test as constants for both ports.
- **Every input of both ports' own tests.**
  - Each own test runs as written, while each of its calls to `rmi` (and port B's `rmi_trace`) is also made in the
    other port, with the readings mapped, and compared bit for bit: 367 calls in port A's 75 test cases and 191 in
    port B's 43.
  - 9 of port B's calls use its own readings and have no counterpart. Port A refuses 2: a fractional threshold.
  - This covers every hand test of the spec and every trap test of both ports: x of exactly 66.0 on the bar before a
    cross (each port built one), five SELL conditions in a row, a first signal that is a SELL, the band, the range
    weights, an EMA that stops moving, zero range sums and bars without volume.
- **Synthetic bars** in the test file:
  - 312 random series of thirteen kinds, with random inputs and readings, each also cut to a random length. The kinds:
    gold-like and BTC-like walks; 0.5, 0.01 and whole-number grids; flat runs with zero ranges; constant markets at
    100, 0.0 and −0.0; monotone trends, where one RSI average or one money flow stays 0; gaps; stretches of 10-40 bars
    without volume; prices crossing 0; bars wide enough for the band's close term to be the smaller; regime series;
  - the 23 hand-made series of both ports' tests (and a few more) under every reading, with five input sets each;
  - the levels set exactly on the values x takes on six of them (66.0, 50.0, 0.0, 100.0): every pair of levels from
    0, 30, 50, 66 and 100, under both BUY tests and both SELL tests;
  - every series of 0 to 52 bars of each kind; inputs at their bounds (lengths 1, 2 and 500; momentum 50; levels 0,
    100, −5 and 101, and the lower level above the upper; integral floats and numpy integers).
- **In scratch, at the reconciliation** (not part of the test file): 12,000 more random cases of port A against port
  B (a fifth of them with every reading set at once) and 3,000 of port B's own readings against port A's
  transcription. All equal after the fixes of section 5.
- **Is the test sharp?** Port B was misread on purpose, one misreading at a time (a text change to a scratch copy).
  The reconciliation file was run against each copy: its synthetic part, and its real-bar comparison under the
  script's readings.
  - Every misreading fails it. The three changes that give the same doubles pass, as they must.
  - The real bars alone catch 21 of the 29. The other 8 need an exact tie, a zero, or an input other than the
    default, which the real bars do not hold. That is why the synthetic part is there.

| Misreading of port B | Fails on the real bars? | Fails on the synthetic, hand-made and replayed inputs? |
|---|---|---|
| the classic RMI's 4-bar changes (trap 1) | yes, all nine series | yes |
| the loss as max(−dc, 0) (trap 2) | no: the SMA seed washes the sign out | yes: under the first-value seed (section 5) |
| the RSI's averages seeded with the first change (trap 3) | yes, in the first 474-535 bars of each series | yes |
| Wilder's update as prev + (x − prev) / 14; the SMA seed added oldest first | yes (the second on 8 of 9 series) | yes |
| the reference RSI without the guard (trap 4) | no: the two averages are never both 0 | yes |
| x / 0 is na in every division (trap 5) | yes, 5 of 9 series | yes |
| an unchanged typical price counted as a rise; bar 0's money flow na (trap 5) | yes (3 of 9; all 9, on bar 13 only) | yes |
| the sums added oldest first; the typical price as h / 3 + l / 3 + c / 3 | yes | yes |
| `<=` on the previous bar, i.e. `ta.crossover` (trap 6) | no: x is never exactly 66.0 | yes |
| `>=` on the current bar; L33 (x above 30) left out | no | yes (L33 only with the lower level above the upper) |
| a crossing SELL (trap 7) | yes | yes |
| `<=` in the SELL level | no: x is never exactly 30.0 | yes |
| the EMA seeded with the SMA of five closes (trap 8) | yes, in the first 72-90 bars | yes |
| the EMA as prev + α (x − prev) | yes | yes |
| `>=` / `<=` for the EMA's direction | no: the EMA never stops moving | yes |
| Pine v6's lazy `and` (trap 9) | yes | yes |
| the simple range mean (trap 10) | yes | yes |
| the delay on the close term only; no delay (trap 11) | yes, both | yes |
| the first true range na (ATR30 one bar later) | yes | yes |
| a start in the positive state; in the negative state (trap 13) | yes, both | yes |
| a SELL on every SELL-condition bar, not on the state's change | yes | yes |
| the line on the wrong side of the average (L70) | yes | yes |
| `math.min` of two zeros by the first operand (mismatch 4) | no: no price is zero | yes |
| controls, the same doubles: rsi / 2 + mf / 2; the band as 4 × m[20]; the two state updates in the other order | no | no, as they must |

- **Running it.** All three test files pass together through the study's lock wrapper, with warnings as errors: 314
  tests (75 of port A's, 45 of port B's, 194 of the reconciliation's) in 139 s.

## 4. The readings, with what each alternative changes on `dv`

The counts are on the `dv` decision bars of section 6, with the study's volume (gold: tick; BTC: Binance). Each cell
gives gold 1H / 4H / 1D, then BTC 1H / 4H / 1D.
- **Bars** counts the `dv` bars where any of the 28 outputs differs.
- **Moved** counts the signals (bar and side) found on `dv` in only one of the two lists.
- Under the script's readings the `dv` signals number 477 / 135 / 16 on gold and 727 / 205 / 24 on BTC.
- Counts only: no profit or loss.

| # | Item (lines) | Reading used | Evidence | The alternative, and what it changes on `dv` |
|---|---|---|---|---|
| 1 | The name (L21-L23) | The RSI of 1-bar changes (`ta.change` of the close), not the classic RMI's changes over a lookback | As written. Equal bit for bit to study 1's `tradeiq_ind.rsi(close, 14)` | A 4-bar lookback (`momentum=4`) is another indicator. Every bar changes. Signals 613 / 159 / 22 and 911 / 247 / 35; moved 632 / 162 / 22 and 878 / 258 / 29 |
| 2 | The loss series (L22) | The negated min(dc, 0), which is −0.0 on a rising or flat bar | IEEE: 0.0 + −0.0 is +0.0, so the SMA seed washes the sign out | max(−dc, 0) (port B's `loss`): **0 bars, 0 moved** on every series. Under trap 3's first-value seed the sign does show in `down` at the start (section 5) |
| 3 | The RSI's seed (L21-L22) | `pine_rma`: the SMA of changes 1-14, first value on bar 14 | `pine_rma`; house `rma` | Seeded with the first change: the RSI's averages agree bit for bit from bar 474-535 of each series, by 2019-06 at the latest. **0 bars, 0 moved** |
| 4 | The RSI's guard (L23) | down = 0 gives 100 before up = 0 gives 0 | As written; house `_rsi_formula` | TradingView's reference formula without the guard gives na where both averages are 0. They never are after the warm-up, on any series. **0 bars, 0 moved** |
| 5 | The MFI (L24) | `pine_mfi`: an unchanged typical price adds to neither flow; bar 0 adds to both; sums from this bar back; IEEE division, so lower = 0 < upper gives 100 | TradingView's reference; the house order | Pine turning every x / 0 into na makes the MFI na on the bars where it is 100 for that reason (15 / 6 / 0 and 8 / 0 / 0). Bars 15 / 6 / 0 and 32 / 0 / 0. Moved 0, except on BTC 1H: 2. The BUY at the close of 2025-06-06 11:00 UTC falls on such a bar; under this reading it comes 25 bars later, at 2025-06-07 12:00, and the state differs in between |
| 6 | The BUY cross (L31-L32) | The bar before strictly below 66, this bar strictly above | As written (`ta.crossover` would allow the bar before at 66.0) | `ta.crossover`: x is never exactly 66.0 on `dv` (the closest is 8.2e-5 away, BTC 1H). **0 bars, 0 moved** |
| 7 | The SELL test (L36) | A level: x below 30 with a falling EMA, on every such bar. Only the first bar of a run turns the state | As written | `ta.crossunder`, the bar before at or above 30. The SELL condition then holds on 582 / 164 / 17 and 959 / 240 / 32 bars instead of 2,196 / 658 / 50 and 3,608 / 912 / 117 (bars 1,614 / 494 / 33 and 2,649 / 672 / 85). **0 signals move**: every SELL on `dv` falls on a crossing bar |
| 8 | The EMA's seed (L34, L37) | The first close | Study 1's PREREG 5; PREREG readings 15 and 19 | The SMA of the first five closes, which TradingView's runtime appears to use: the EMAs agree bit for bit from bar 72-90 of each series. **0 bars, 0 moved** |
| 9 | `and` (L31-L37) | Pine v5 evaluates every operand on every bar, so both EMA calls run on every bar | Pine v5. The lazy `and` arrived with v6 | v6's lazy `and` (port B's `lazy_and`): each EMA runs only where the conditions before it hold, so it averages other closes. Another indicator: every bar changes. Signals 177 / 51 / 10 and 263 / 69 / 12; moved 576 / 168 / 18 and 872 / 242 / 32 |
| 10 | The range weights (L58-L62) | Each bar's range over its own 20-bar range sum, then the weighted mean with those weights | As written | The simple mean sum(close × range) / sum(range). Display only. Every bar changes (the weights and the line). The average moves by up to 0.91 / 2.20 / 1.08 % of the price on gold and 2.50 / 3.57 / 4.37 % on BTC; the median move is 0.010 / 0.015 / 0.046 % and 0.025 / 0.061 / 0.120 %. **0 moved** |
| 11 | The band's delay (L52) | The 20-bar history operator binds to the `math.min` result: 4 × min(0.3 ATR30, 0.003 close), 20 bars back; ATR30 with `ta.tr(true)` | Pine's precedence; `pine_atr` | Display only, **0 moved**. **The delay on the close term only:** every bar changes `m` or the band. The band itself differs on all but 175 / 371 / 1,452 and 10,329 / 10,602 / 2,136 bars, by up to 0.52 / 0.51 / 0.18 % of the price on gold and 0.62 / 0.59 / 0 % on BTC. On BTC 1D the close term is always the smaller, so the band stays the script's and only `m` differs. **No delay:** the band differs on every bar, by up to 0.49 / 0.51 / 0.26 % and 0.61 / 0.63 / 0.82 % |
| 12 | A zero range sum (L59) | 0 / 0 is na, and the na stays 20 bars in the sums | IEEE | No `dv` bar has high = low, so no range sum is 0. **0 bars** |
| 13 | The first state (L8-L9) | Both false: no line before the first signal, which can be a SELL | The `var` initial values | Starting positive or negative (port B's `start_state`) changes only the first signal of each series, years before `dv`. **0 bars, 0 moved** |
| 14 | The levels (L14-L15) | Integer inputs compared as floats (66.0, 30.0) | Pine's casting | None |
| 15 | The labels (L5, L90-L93) | On the signal bar; a chart keeps the newest 500 | The label limit in L5's `indicator` call | None for the ports. A visual count on TradingView undercounts |
| 16 | Not used here | No `ta.supertrend`, pivot, `request.security` or higher timeframe | L1-L101 | None |
| − | BTC's volume (spec 7; PREREG 2.3) | Binance BTCUSDT spot volume | PREREG 2.3 | Exness tick volume (RMI-TICK): every bar changes. Signals 563 / 165 / 22; moved 794 / 204 / 18. Only 248 / 83 / 14 signals are common to the two lists |
| − | `math.min` / `math.max` of two zeros (L52) | −0.0 below +0.0 (IEEE 754-2019), whatever the order | Section 5 | Returning the first operand on a tie: unreachable with positive prices. **0 bars** |

## 5. Mismatches found, and how each was resolved

None of the four changes a value under the script's own readings. Three fixes touch only an alternative reading, and
the fourth only a tie of +0.0 and −0.0, which positive prices never produce; port A's restructured divisions give the
same IEEE results. So under the script's readings the two ports were equal bit for bit on the real bars before the
fixes too.

**1. The "x / 0 is na" reading holds in every division (trap 5; L23, L24, L59, L62).**
- **The difference.** Port A applied its `mfi_div0="na"` to the MFI's two divisions (L24) only. Port B applied its
  `div0="na"` to every division of the script.
- **Where they met.** A reading of L23 can divide by zero: `rsi_formula="pine_rsi"`, TradingView's reference RSI
  without L23's guard. On rising closes down = 0 < up from bar 14. Port A gave 100 there (IEEE: up / 0 = +inf), port
  B na.
- **Who was right.** Port B. The alternative is "Pine turning x / 0 into na" (spec trap 5; the AlphaTrend spec's
  trap 9 says "every x / 0"). That is a rule of the platform, and a platform rule cannot stop at one built-in.
- **The fix.** Port A now divides through one helper that applies the rule in L23, L24, L59 and L62.
- **Effect: none on the study's bars.**
  - The script's own L23 never divides by zero: its guard tests down = 0 first.
  - On those rising bars the MFI is na under both versions (its lower flow is 0 too), so x was na either way.
  - On real bars up and down are never 0 after the warm-up, and a range sum is 0 only when the range itself is 0.
- **The test.** `test_mismatch_1` has the case by hand, and also a range of −1 beside one of +1. No market makes that,
  but it gives a 20-bar range sum of 0 under a range of 1: +inf in IEEE, na under the na rule, in both ports.

**2. The simple range mean takes L59's weight as the range itself (trap 10; L58-L62).**
- **The difference.** Port B read the alternative as L59's weight being the range itself, with L60-L62 as written. So
  `weight` is the range, `num` its close-weighted sum, `tw` its sum, and `rwma = num / tw`. Port A kept the script's
  `weight`, `num` and `tw` and replaced only `rwma` by the simple ratio. Under its reading, `rwma` was not
  `num / tw`, the one thing L62 says. The line itself was the same in both.
- **Who was right.** Port B. The trap's item is "rangeMA weights (L58-L62)", and only port B's reading changes the
  weights and keeps L60-L62 as written.
- **The fix.** Port A now reads L59 that way. Under the reading `weight` starts on bar 0, and `num`, `tw` and `rwma` on
  bar 19.
- **Effect.** Display only, and only under the alternative.
- **The test.** `test_mismatch_2`: closes 100 + t, ranges 1 on bars 0-29 and 3 from bar 30. The simple mean at bar 49
  is 139.5, and `tw` equals the script's range sum `S` bit for bit.

**3. The band's close-term delay sits inside `m` (trap 11; L52).**
- **The difference.** The alternative reads L52's 20-bar delay on the close term: the smaller of ATR30 × 0.3 and
  close[t−20] × 0.003, with nothing delayed after the min. Port B's `m`, the output for L52's `math.min`, was that
  min. Port A's `m` stayed the script's undelayed min, a value the script read that way never computes. The band was
  the same in both.
- **Who was right.** Port B, by the rule of mismatch 2: every output is its expression under the reading.
- **The fix.** Port A now computes `m` with the delayed close term under that reading.
- **Effect.** Display only, and only under the alternative.
- **The test.** `test_mismatch_3`, on port A's band bars: at bar 250 the reading's `m` is 0.003 × close[230] and the
  script's is 0.003 × close[250].

**4. `math.min` of +0.0 and −0.0 (L52).**
- **The difference.** On a constant market at −0.0 the true ranges are +0.0, so ATR30 is +0.0, and the close term is
  −0.0 × 0.003 = −0.0. Port A (numpy's `minimum`) gave `m` = −0.0. Port B's `pmin` returned its first operand on a tie
  and gave +0.0. The band followed.
- **Who was right.** Port A. Pine's `math.min` and `math.max` return one of their operands, and "the least of" does
  not depend on the order. The only rule that does neither is IEEE 754-2019's `minimum` / `maximum`, which put −0.0
  below +0.0, as Java's and JavaScript's `Math.min` / `Math.max` and numpy do. The Supertrend reconciliation
  (`porting/st.md`, section 5) settled the same rule for its `max` / `min`.
- **The fix.** Port B's `pmin` and `pmax` now follow it. Port A's own-test transcription does too.
- **Effect: none.** Only `m` and the band can show it (the true range and the gains, port B's other two uses, are
  washed to +0.0 by their averages), and only at a price of exactly −0.0.
- **The test.** `test_mismatch_4`; port B's own `test_math_min_and_max_of_two_zeros`.

**5. The signature.** The contract is `rmi(o, h, l, c, v=None, **inputs)`. Port B's inputs were keyword-only; port A's
could also be given by position. Port A is now keyword-only too. No caller passed them by position.

**A correction to both ports' notes and to the spec (trap 2).**
- The spec says the −0.0 of L22's loss, the negated min(dc, 0), is harmless, because "the sums and averages give
  +0.0". That holds under the script's SMA seed: 0.0 + −0.0 is +0.0.
- Under `rma_seed="first"` (trap 3's alternative) the first loss value is the seed. So a start of rising closes keeps
  `down` at −0.0 until the first fall, where max(−dc, 0) would give +0.0. L23's test down = 0 holds either way, so no
  other output moves.
- Both ports compute −0.0 there and agree. The sharpness check found it: a copy of port B with the loss written as
  max(−dc, 0) fails the reconciliation.
- Both ports' docstrings now say so; the reconciliation has the case by hand (`test_finding_...`).

**No other difference.**
- The real bars, the replayed own tests and the random cases showed nothing else, under any reading both ports have.
- None of the arithmetic needed aligning. Both ports follow TradingView's reference code ("same on Pine") and the
  house order: `ta.sma` and `math.sum` added from this bar back, Wilder's and the EMA's update as α × x + (1 − α) ×
  previous, one rounding per operation.

## 6. Event counts per symbol and timeframe on `dv` (2021-01-01 to 2026-11-13)

**The data.**
- The study's bars, and the values of port A and port B, which are identical.
- The window is `dv` (PREREG 3.1), counted as the harness counts a decision: a bar counts if it closes after
  2021-01-01 00:00 UTC and its fill (the first M1 bar at or after its close) comes before 2026-11-13 00:00. On these
  bars that is exactly the bars closing inside that span (the test asserts it).
- The window is 5.86 years long. The 2026 column ends on 13 November.
- Counts only: no rule was run and no profit or loss was computed.

**The signals.**

| Series | Volume | Bars | BUY / SELL | Signals a year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Median gap (bars) | Positive |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold 1H | tick | 34,626 | 238 / 239 | 81.3 | 72 | 88 | 79 | 81 | 83 | 74 | 47 | 62.3 % |
| Gold 4H | tick | 9,368 | 67 / 68 | 23.0 | 28 | 24 | 18 | 24 | 21 | 20 | 55 | 62.4 % |
| Gold 1D | tick | 1,512 | 8 / 8 | 2.7 | 7 | 2 | 4 | 0 | 0 | 3 | 65 | 65.4 % |
| BTC 1H | Binance | 51,235 | 363 / 364 | 124.0 | 117 | 114 | 112 | 125 | 148 | 111 | 52 | 58.5 % |
| BTC 4H | Binance | 12,815 | 102 / 103 | 35.0 | 31 | 32 | 34 | 33 | 46 | 29 | 47.5 | 60.6 % |
| BTC 1D | Binance | 2,136 | 12 / 12 | 4.1 | 2 | 5 | 5 | 4 | 3 | 5 | 56 | 67.8 % |
| BTC 1H | tick | 51,235 | 281 / 282 | 96.0 | 93 | 92 | 84 | 91 | 104 | 99 | | |
| BTC 4H | tick | 12,815 | 82 / 83 | 28.1 | 25 | 24 | 30 | 26 | 37 | 23 | | |
| BTC 1D | tick | 2,136 | 11 / 11 | 3.8 | 2 | 3 | 5 | 4 | 3 | 5 | | |

**The columns.**
- **Bars:** the `dv` decision bars.
- **Signals a year:** BUY plus SELL, over 5.86 years.
- **The year columns:** BUY plus SELL whose bar closes in that UTC year (a close at exactly 00:00 on 1 January counts
  for the year before).
- **Median gap:** the bars between two consecutive signals inside `dv`.
- **Positive:** the share of `dv` bars with the state positive. The rest are negative: the state is never empty on
  `dv`.

**Notes on the counts.**
- **The state leans positive.** It is positive on 58-68 % of the bars. The SELL level (30) lies further from the
  middle than the BUY level (66), so the state turns negative later: "the sell comes late", in the video's words
  (the spec's section 8).
- **1D is thin.** Gold has 8 BUY signals in almost six years and none in 2024 or 2025; BTC has 12.
- **The volume source matters on BTC.** With the tick volume BTC has 23 % fewer signals on 1H (563 against 727), and
  only 248 of them fall on the same bar and side as with the Binance volume (section 4). Exness BTC tick volume is a
  near-constant heartbeat (study 2's PREREG 2), so with it the MFI is close to the share of rising typical prices.
- **The conditions behind the signals:** the BUY condition holds on 980 / 288 / 41 gold and 1,329 / 348 / 53 BTC bars,
  and the SELL condition on 2,196 / 658 / 50 and 3,608 / 912 / 117, mostly while the state is already on that side.
- **The band (display).** The ATR term is the smaller one of L52's min on 99.4 % / 94.6 % / 2.4 % of gold's bars
  (1H / 4H / 1D) and on 76.3 % / 12.8 % / 0 % of BTC's.
- The reconciliation test records the signal counts as constants, for both ports and both BTC volume sources.

**Bars where a reading could bite** (recorded in the test, for both ports):
- **The MFI at 100 because no typical price fell in 14 bars** (lower = 0 < upper): 15 / 6 / 0 gold bars and 8 / 0 / 0
  BTC bars (with either volume). These are the bars the "x / 0 is na" reading changes.
- **Both money flows 0** (the MFI na, no signal possible): none.
- **Bars without volume:** BTC 1H has 16 bars of volume 0 with the Binance volume, 14 of them hours without a kline.
  No 14-bar window is without volume, so the MFI is never empty on `dv`. No 4H or 1D bar has volume 0.
- **Exact ties:** x, or x on the bar before, is never exactly 66.0 or 30.0, and the EMA never stops moving.
- **Trap 4 and trap 12:** the two RSI averages are never both 0, and no bar has high = low.

**How close the data come to the tests.** The smallest distance from x to each level, and the smallest move of the
EMA relative to its value, on `dv`:

| Series | x to 66 | x to 30 | The EMA's move |
|---|---|---|---|
| Gold 1H | 1.6e-3 | 3.1e-3 | 8.0e-9 |
| Gold 4H | 6.5e-3 | 2.0e-3 | 4.5e-8 |
| Gold 1D | 2.0e-2 | 2.3e-2 | 1.8e-6 |
| BTC 1H (Binance; tick) | 8.2e-5; 1.2e-4 | 8.5e-4; 5.8e-4 | 9.3e-9 |
| BTC 4H (Binance; tick) | 3.0e-4; 3.6e-3 | 5.1e-3; 1.7e-2 | 2.8e-7 |
| BTC 1D (Binance; tick) | 5.3e-3; 5.4e-3 | 6.9e-3; 2.6e-2 | 9.5e-6 |

Another order of operations moves x by about 1e-13. So no arithmetic choice can move a signal on these bars, and no
strictness choice of traps 6 and 7 or of the EMA's test can either.

## 7. What may still differ from TradingView

1. **The bars.**
   - The house builds the 1H / 4H / 1D bars on UTC boundaries from Exness's tick archive (the bid), merging a short UTC
     day into the next.
   - TradingView's 4H and 1D bars for a broker symbol may follow the broker's session instead, and its feed may differ
     tick by tick. A signal can then land on another bar, most likely on 4H and 1D.
2. **The volume.**
   - TradingView's Exness chart shows Exness's own tick volume. The study's BTC volume is Binance's (PREREG 2.3 and 11,
     item 7), and on BTC the two give different signals (section 6).
   - On gold both use tick volume, but TradingView's counts may differ from the archive's.
3. **The built-ins.**
   - `ta.rma`, `ta.mfi`, `ta.ema` and `ta.atr` are native code on TradingView. The ports follow TradingView's published
     reference code instead.
   - Any difference would be in the last bits. Section 6 shows that cannot move a signal on these bars.
4. **The EMA's seed.** The house reading is the first value. TradingView's runtime appears to use the SMA of the first
   five closes. The two agree bit for bit from bar 72-90, long before `dv`.
5. **The history start.** TradingView starts the script at its chart's first loaded bar. The RSI's averages forget
   their start within about 500 bars, the EMA within about 90, ATR(30) (display only) within about 1,100; the sums are
   exact windows. The state is set by the latest signal, so two starts give the same signals once both are warm.
6. **The live bar.** A signal, and an alert set to fire intrabar, can appear and vanish before the bar closes. Closed
   bars never change.
7. **The labels.** A chart keeps only the newest 500 (L5), so a visual count over a long history undercounts.
8. **Signed zeros** (section 5): undocumented, and unreachable with positive prices.

## 8. Readings that add to the plan (proposed entries for `DEVIATIONS.md`)

These are written before any RMI rule result exists. Nothing here changes the signal of an RMI row.

1. **`math.min` / `math.max` of two zeros (L52; also L21-L22).**
   - **What.** The ports return the smaller (larger) operand, and of two zeros −0.0 for `min` and +0.0 for `max`,
     whatever the order (IEEE 754-2019), as the Supertrend ports do.
   - **Why.** "The least of" does not depend on the order; Java, JavaScript and numpy do the same.
   - **Effect.** None on this study's bars, whose prices are positive. It matters only to a bit-for-bit comparison at
     a price of exactly −0.0.
2. **The scope of the "x / 0 is na" alternative (trap 5).**
   - **What.** The spec states the alternative for the MFI's division. The ports apply it, as a rule of the platform,
     to every division of the script (L23 under the reference RSI, L24, L59, L62).
   - **Effect.** None on the script's readings. Alone on the study's bars it changes only the MFI (section 4).
3. **The outputs under an alternative reading (traps 10 and 11).**
   - **What.** Each output is the value of its script expression as the script read that way computes it. Under the
     simple range mean, L59's weight is the range itself; under the close-term delay, `m` holds the delayed close term.
   - **Effect.** Display outputs only; no row reads them.
4. **Trap 2 is harmless only under the SMA seed** (information, section 5). Under the first-value seed of trap 3, `down`
   keeps −0.0 at the start; no signal can differ.
5. **Not a reading, but open before the reconciliation of record: RMI-R's RSI-only line.**
   - **What.** PREREG 5.6 asks the reconciliation to cover "RMI's RSI-only reading", which the RMI-R rows use (PREREG
     6.3: RSI(14) alone in place of x).
   - **Where it stands.** Neither port has an input for it yet. These ports follow the script and the spec, which do
     not have it.
   - **What it needs.** An input in both ports that puts the RSI in place of x in L31-L37 (the levels unchanged), and
     its reconciliation, bit for bit, on the real bars.
   - **Also open.** PREREG 5.6 runs the reconciliation of record on `load3`'s bars, after the shim exists. This
     reconciliation used study 2's `load`, as its task said. Its recorded constants should hold there if the bars are
     the same; if they differ, the test says where.

## 9. Reconciliation of record (load3)

Written 29 Nov 2026, after the plan's freeze and before any rule of study 4 was run. This is the reconciliation the
plan requires on the shim's bars (PREREG 3.3, 5.6; 9.2, step 5), with RMI-R's RSI-only line (PREREG 5.6, 6.3).
Sections 1-8 above describe the draft reconciliation on study 2's loader bars and stay as written; section 8's item 5
(RMI-R's line, open then) is settled here. Everything below is about indicator values and event counts: no RMI rule was
run and no profit or loss was computed. Every count comes from `dv`. Every check over the whole span is reported as
pass or fail only.

**What changed in the tests.**
- The real-bar fixtures of `tests/test_tradeiq3_ind_rmi.py` (the reconciliation) and `tests/test_tradeiq3_ind_rmi_b.py`
  (port B's own tests) load their bars through study 4's shim: `tradeiq3_market.load3(symbol, end="2026-11-13")`,
  then `Context3(mk).bars(tf)`.
  - The end is exclusive. It is `load3`'s own default before both freezes, written out so that the tests read the
    same bars after the freezes.
  - The last M1 bar read ends by 2026-11-13 00:00 UTC, and nothing at or after that instant is loaded, M1 bars and
    klines alike.
- The volumes are the ones `Context3` serves: every market's tick volume and, for BTC, the Binance volume of the
  klines that `load3` sets (PREREG 2.3). RMI-R's line is also run with the constant volume of 1 that the RMI rule
  module hands port A (`tradeiq3_rules_rmi.RSI_ONLY_VOLUME`): that is its production call.
- Port A's own tests (`tests/test_tradeiq3_ind_rmi_a.py`) use synthetic bars only. There was nothing to move, and the
  file is unchanged.
- No RMI test calls study 2's loader any more. `tests/test_tradeiq3_static.py` finds nothing in the five RMI files
  (the two ports and the three test files) and tolerates no draft load for `rmi`.
- Each real-bar check reports pass or fail only.
  - A failure names the series, the reading and the outputs that differ (for a recorded count, the `dv` counts).
  - An exception is reported by its type only, because an error message can name a bar or a value.
  - Nothing prints an array, a value, a bar or a count outside `dv`. A plain `assert` on an expression holding arrays
    would let pytest print them, from the data start.

**The new input: RMI-R's line (`osc`).**
- Both ports gained the input after the draft reconciliation, each without the other's code. `osc="rsi_mfi"` is the
  script as written. `osc="rsi"` is RMI-R's line, "RSI(14) alone in place of x" (PREREG 6.3).
  - Port A lists it among its readings, port B as an input of the rows. The name and the values are the same, so the
    reconciliation maps it one to one.
- Both ports put the RSI in the four places that read x: the bar before and this bar against 66 (L31-L32), this bar
  against 30 (L33), and the SELL level (L36). The levels, the strict tests, the EMA's direction and the state are
  unchanged.
- **One mismatch: what the output `rsi_mfi` holds under `osc="rsi"`.**
  - **The difference.** Port A made it the line itself, the RSI. Port B kept L25's average there, computed but read by
    no test, and kept the line in its trace only.
  - They agreed on every event, every state and every other output: on 300 random series, `rsi_mfi` was the only
    output that differed.
  - **Who was right: port A.**
    - The plan replaces x itself, and the contract's output for x is `rsi_mfi` (section 2: "the line x (L25)").
    - By the rule of mismatches 2 and 3, each output is the value of its script expression as the script read that
      way computes it. Read as RMI-R, the script computes x = RSI(14) at L25.
    - The events stay a function of `rsi_mfi` and the EMA under every input. The average would move with the volume
      although RMI-R reads none. Under the rule module's constant volume of 1 it would be a value no market has.
    - The RMI rule module and its tests already read `rsi_mfi` as RMI-R's line.
  - **The fix.** Port B's L25 is the RSI under `osc="rsi"`. Its trace's `x` is unchanged. Port A is unchanged.
  - **Effect.** Only `rsi_mfi` under `osc="rsi"`. No event or state moved under any reading.
  - **The test.** `test_mismatch_6`, by hand, on port B's hand test 1 with a close of 1202 from bar 15. The average is
    exactly 66.0 on bar 14 and the RSI 36.0. The RSI line BUYs on bar 15; the script's line does not.
- **Under `osc="rsi"` no event reads the volume.** Zero-volume runs, windows with both money flows 0 and the BTC volume
  source move no RMI-R event: on the real bars the events and the state are the same with every source and with the
  constant volume (below).

**The default is unchanged.** Under `osc="rsi_mfi"`, given or left out, both ports give the same bits as the committed
ports (commit 14e705a), on every output and on port B's trace. This is a scratch check, not part of the test files:
- on synthetic bars: 2,028 runs, under every reading of each port;
- on `load3`'s bars, on every series below with every volume source: port A under each of its 11 reading sets, port B
  under the script's readings and its own three.

So round 2's RMI rows, which read port A's state under the default line, read the same values as before (PREREG 3.6).

**The series: ten.**
- Gold and BTC at 1H, 4H and 1D, from each data start of PREREG 2.1 (gold 2016-01-03, BTC 2018-01-01).
- The 4H bars of the four claim markets (PREREG 5.6, 6.11). EURUSDm, GBPUSDm and USDJPYm start in their first store
  month (2017-11), USTECm in its own (2020-06).
- All of them run to 2026-11-13 00:00 UTC, exclusive.

**What was compared, and the result.** Port A was compared with port B on every bar from each series' data start:
floats by their 64 bits (so 0.0 and −0.0 differ) with NaN on the same bars, the yes / no outputs exactly.

| Check | Series | Result |
|---|---|---|
| All 28 outputs under the script's readings, with every volume source `Context3` serves (BTC: Binance and tick) | all ten | pass |
| The same under each of port A's 11 alternative readings (RMI-R's line, `osc="rsi"`, included), with the study's volume | all ten | pass |
| Port B's 4 own readings against port A's transcription | all ten | pass |
| RMI-R's line with every volume source and with the rule module's constant volume of 1 | all ten | pass. The line is study 1's `tradeiq_ind.rsi(close, 14)` bit for bit; the conditions, the state and the signals are port A's closed form on that line; every output outside the line and what reads it is the script's; no volume moves anything but the MFI's three outputs |
| RMI-R's line composed with each of port A's 10 other alternatives, and with port B's 4 own readings against port A's transcription | all ten | pass |
| The event tables, each port's own, both lines, every volume (under RMI-R also the constant one) | all ten | pass. The signals alternate and each sits on its condition |
| Truncation (5.6), both ports, both lines: each series cut after its last bar closing at or before 2024-01-01, and again at 2026-11-01 (PREREG 7.5's cuts) | all ten | pass |
| The recorded `dv` counts, both ports: the signals per year with every volume source, the degenerate bars, and on gold and BTC what each reading changes | all ten | pass. Every count of sections 4 and 6 is unchanged; what RMI-R's line changes is new (below) |
| RMI-R's recorded `dv` counts: the signals per year and the ties of the RSI at the levels | the six gold and BTC series | pass |
| The bars themselves | all ten | pass: they start at the data start, nothing is at or after the cut, they are complete and finite, BTC's klines (and only BTC's) are set by `load3`, an hour without a kline has volume 0, and every volume is finite and not negative |
| Port B's own real-bar checks, under both lines: the vectorised formulation bit for bit, the state machine's invariants, the first values, a cut inside `dv`, and its docstring's claims (no tie at a level, no flat EMA, the two RSI averages never both 0, the −0.0 of the loss and the EMA's SMA seed moving nothing) | all ten | pass |

- **Identical.** With port B's `rsi_mfi` fixed, every comparison passed. No other mismatch was found, and no tolerance
  was used.
- **The rest of the reconciliation** (sections 2-5 of the test file) reads no market bars, and it covers `osc` too.
  - The replay of both ports' own tests: 793 calls in port A's 100 test cases and 354 in port B's 74. 25 of port B's
    calls use its own readings and have no counterpart; port A refuses 2 (a fractional threshold), as before.
  - Random series with `osc` among the random readings; the hand-made series and the exact ties under both lines (the
    RSI at exactly 66.0 and 30.0 included); every short series; inputs at their bounds.
  - All of it passes.
- **Running it.** All three files together ran 490 tests: 310 in the reconciliation, 100 in port A's file and 80 in
  port B's, 66 of them on real bars. None was skipped. They took 318 s at a peak of 1.7 GB, through the agents' memory
  lock.

**Is the new test sharp?** Twelve misreadings were planted in copies of port B, kept in scratch outside the
repository: six of RMI-R's line, and six of the script's readings as changed defaults (the spec's deliberate breaks of
its section 10, and the "x / 0 is na" rule). Two more changes give the same doubles, as controls.
- The reconciliation's real-bar tests ran against each copy as written, on `load3`'s bars of all ten series, with
  port A unchanged. Seven of the ten ran: every output, the event tables, the recorded counts, every reading, the
  degenerate bars, RMI-R's line and the truncation. The other three were left out: the bar checks read no port, and
  port B's own readings and the compositions with RMI-R's line are the slowest and read the same outputs.
- Port B as it is in the repository passed all seven first.

| Misreading of port B | Caught on the real bars? | Caught by |
|---|---|---|
| Under RMI-R, `rsi_mfi` keeps L25's average (port B's first draft) | yes, on all six markets | every reading; RMI-R's line. No event moves |
| `osc` ignored: the script's line under both values | yes, all six | the event tables; every reading; RMI-R's line |
| Under RMI-R, L31's bar before read from the average | yes, all six | the same three |
| Under RMI-R, L32 (this bar against 66) on the average | yes, all six | the same three |
| Under RMI-R, L36 (the SELL level) on the average | yes, all six | the same three |
| Under RMI-R, L33 (this bar against 30) on the average | no: with the levels 66 and 30 it can act only where the average is na (both money flows 0), and it changes nothing on these bars | the synthetic part: 31 cases fail |
| `<=` on the previous bar of the BUY, i.e. `ta.crossover` (trap 6) | no: it needs the line at exactly 66.0 on the bar before, and it changes nothing on these bars | the synthetic part: 29 cases fail |
| A crossing SELL (trap 7) | yes, all six | every output; the event tables; every reading; RMI-R's line |
| x / 0 is na in every division (trap 5) | yes, all six | the same four |
| The EMA seeded with the SMA of five closes (trap 8) | yes, all six | every output; every reading; RMI-R's line |
| The simple range mean (trap 10) | yes, all six | the same three |
| The band's delay on the close term only (trap 11) | yes, all six | the same three |
| Controls, the same doubles: the average as rsi / 2 + mf / 2; RMI-R's line as rsi × 1.0 | no, as they must | none: both also pass the whole synthetic part (250 tests) |

**`dv` on the claim markets.**
- PREREG 3.1 defines `dv` for gold and BTC. On the claim markets the counts use the same span and the same rule: a
  bar counts when it closes after 2021-01-01 00:00 and its fill (the first M1 bar at or after its close) comes before
  2026-11-13 00:00.
- On nine of the ten series these are exactly the bars that close inside the span. On USTECm 4H one such bar is left
  out. The store holds no USTECm M1 bar from 2026-11-12 00:00 to the cut, so the 4H bar that opens on
  2026-11-11 at 20:00 closes at 2026-11-12 00:00 and would fill only after 2026-11-13 00:00. (`porting/ppst.md`
  section 9 found the same bar.)
- The test records this one bar (`_DV_EDGE`).

**The `dv` counts.**
- **Gold and BTC.** Sections 4 and 6 hold on `load3`'s bars for both ports, unchanged: the signals per year with both
  BTC volume sources, what each reading changes, and the degenerate bars.
- **The claim markets, 4H** (tick volume; counted as in section 6; the window is 5.86 years):

| Series | Bars | BUY / SELL | Signals a year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Median gap (bars) | Positive |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EURUSDm 4H | 9,419 | 68 / 69 | 23.4 | 26 | 30 | 20 | 24 | 25 | 12 | 42 | 57.2 % |
| GBPUSDm 4H | 9,434 | 63 / 64 | 21.7 | 24 | 19 | 23 | 18 | 20 | 23 | 53 | 59.0 % |
| USDJPYm 4H | 9,431 | 69 / 68 | 23.4 | 25 | 21 | 22 | 17 | 34 | 18 | 43.5 | 68.3 % |
| USTECm 4H | 9,191 | 77 / 77 | 26.3 | 26 | 29 | 19 | 29 | 27 | 24 | 40 | 64.0 % |

- Under the script's line the state is never empty on `dv`, on any of the ten series.
- **Bars where a reading could bite**, on the claim markets' `dv`: the MFI at 100 because no typical price fell in 14
  bars (lower = 0 < upper) on 0 / 3 / 6 / 10 bars (EURUSDm / GBPUSDm / USDJPYm / USTECm). There are no bars with both
  money flows 0, no bars of zero volume, no exact ties of x (or of x on the bar before) at 66 or 30, no flat EMA, no
  bars with both RSI averages 0 and no zero range sums.
- **How close the data come to the tests** on the claim markets' `dv`:

| Series | x to 66 | x to 30 | The EMA's move |
|---|---|---|---|
| EURUSDm 4H | 2.8e-3 | 2.6e-3 | 2.4e-9 |
| GBPUSDm 4H | 8.8e-3 | 1.4e-4 | 2.9e-8 |
| USDJPYm 4H | 4.1e-4 | 4.9e-3 | 3.0e-7 |
| USTECm 4H | 5.2e-3 | 7.3e-3 | 2.0e-7 |

- **RMI-R on `dv`** (gold and BTC; the test records the bars, the signals per year and the ties, `_DV_RSI_ONLY`). The
  same with every volume source and with the constant volume. "Moved" counts the signals (bar and side) found on `dv`
  in only one of RMI-R's list and the script's; "shared" those in both.

| Series | BUY / SELL | Signals a year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Moved | Shared | Median gap (bars) | Positive |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold 1H | 167 / 168 | 57.1 | 52 | 58 | 60 | 58 | 47 | 60 | 662 | 75 | 73.5 | 63.2 % |
| Gold 4H | 44 / 45 | 15.2 | 16 | 14 | 16 | 17 | 12 | 14 | 198 | 13 | 70.5 | 64.3 % |
| Gold 1D | 6 / 6 | 2.0 | 5 | 2 | 2 | 0 | 0 | 3 | 20 | 4 | 91 | 73.9 % |
| BTC 1H | 238 / 239 | 81.3 | 77 | 86 | 79 | 82 | 80 | 73 | 926 | 139 | 75 | 60.6 % |
| BTC 4H | 66 / 67 | 22.7 | 19 | 24 | 25 | 19 | 31 | 15 | 274 | 32 | 74 | 57.0 % |
| BTC 1D | 11 / 11 | 3.8 | 2 | 3 | 5 | 4 | 3 | 5 | 28 | 9 | 57 | 62.8 % |

- RMI-R signals less often than the script: 30 % fewer on gold 1H, 34 % on 4H and 25 % on 1D, and 34-35 % fewer on
  BTC 1H and 4H and 8 % on 1D (against the script with the Binance volume). Only 15-41 % of its signals fall on the
  script's bar and side.
- The RSI line is never exactly 66.0 or 30.0 on `dv`, nor on the bar before. Its closest approach to each level is:

| Series | The RSI to 66 | The RSI to 30 |
|---|---|---|
| Gold 1H | 1.3e-3 | 1.1e-3 |
| Gold 4H | 9.8e-3 | 1.5e-3 |
| Gold 1D | 5.7e-4 | 2.1e-2 |
| BTC 1H | 1.7e-3 | 1.3e-3 |
| BTC 4H | 6.3e-3 | 2.2e-2 |
| BTC 1D | 2.1e-2 | 7.8e-2 |

  So, as for the script's line (section 6), no strictness choice of traps 6 and 7 and no order of operations can move
  an RMI-R signal on these bars.

**Readings this pass made** (proposed for `DEVIATIONS.md`; the first is the mismatch above, and none changes an event
of a row):
1. **RMI-R's line is the output `rsi_mfi`** (the mismatch above). Under `osc="rsi"`, `rsi_mfi` holds the RSI, a copy
   of `rsi`, and no output holds L25's average. This is port A's reading; port B's first draft is withdrawn.
2. **What `osc="rsi"` replaces.** The RSI takes x's place in all four operands that read it, the bar before's (L31)
   included. The levels 66 and 30, the strictness of both tests (traps 6 and 7, with their alternatives), the EMA's
   direction (L34, L37) and the state (L40-L46) are unchanged. Both ports read it so.
3. **The volume under `osc="rsi"`.** It is still required (a missing volume is refused), and L24's MFI is still
   computed: `tp`, `upper`, `lower` and `mf` are the script's, read by nothing. Both ports read it so.
   - The consequence: no RMI-R event reads the volume. PREREG 3.5's zero-volume rule has nothing to decide for
     RMI-R's events, and BTC's RMI-R rows need no klines (the rule module hands port A a constant volume of 1).
4. **Which RSI.** L23's guarded RSI on the script's length. Under the defaults it is `tradeiq_ind.rsi(close, 14)` bit
   for bit, checked on all ten series. Under the readings of traps 1-5 it is whatever they give.
5. **RMI-R's warm-up.** Under the defaults the line starts on bar 14, as the average does, so PREREG 3.5's W = 77 for
   RMI-R is unchanged. Under trap 3's first-value seed it starts on bar 1. No row uses that.
6. **`osc` in the two ports' tables.** Port A lists it with its readings, port B as an input of the rows. The
   reconciliation maps it one to one, by name and by value.
7. **`dv` on the claim markets.** PREREG 3.1 names only gold and BTC, so its span and rule are applied to the claim
   markets as they stand. The USTECm 4H edge bar falls out by that rule.
8. **Every alternative reading on the claim markets, and RMI-R's line there.** They are compared there too, although
   the claim rows read only the script's line and readings (6.11). RMI-R's `dv` counts are recorded for gold and BTC
   only, the markets of its rows.
9. **"Both BTC volume sources where volume is read" (5.6), for RMI-R.** Its events read no volume. It is compared with
   the Binance volume, the tick volume and the rule module's constant volume of 1, and its events and state are the
   same with all three.
10. **5.6's truncation check on the real bars.** Each series is cut after its last bar closing at or before each of
    7.5's cuts (2024-01-01, 2026-11-01), under both lines, with the study's volume, for both ports. Port B's own test
    also keeps its cut at 2021-06-15 12:00, now under both lines.
11. **The load end is written out** as 2026-11-13, which is `load3`'s default before both freezes. So these tests read
    the same bars once both freezes exist.
12. **When a fixture skips.** It skips when the store lacks the series' first month or 2026-11, or when `load3` raises
    `FileNotFoundError` (the store or the klines are incomplete). The run of record had no skip.
13. **Real-bar checks report pass or fail only**, and an exception by its type only, as described above.

**Open.**
- Port B's docstring section "What the readings change on our bars" still gives the draft's measurements on study 2's
  loader bars, whole-span counts included (PREREG 11, item 9). It stays as written. On `dv` the counts on `load3`'s
  bars are the same (above).
- Port A's docstring says that the earlier reconciliation ran on study 2's loader bars and that `osc` "is reconciled
  with port B in the reconciliation of record". Both statements now hold. Port A had no mismatch, so it was not
  edited; its owner may want to name this section there.
- Port B's trace key `x` now always equals `rsi_mfi`. It is kept, outside the contract.
- The RMI rule module's tests (`tests/test_tradeiq3_rules_rmi.py`) were not run in this pass. They read `rsi_mfi` under
  `osc="rsi"` as the RSI, the reading settled here, and port A did not change.
- Section 3's table of 29 misreadings ran on study 2's loader bars. On `load3`'s bars the 12 misreadings above were
  planted again, with two controls.
- The readings above, the mismatch and its fix go to `DEVIATIONS.md` before `run`.
