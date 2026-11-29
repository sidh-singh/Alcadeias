"""
The oracle of ``backtesting/research/tradeiq3_ind_rmi.py``: PORT B of "RMI Trend Sniper" (TZack88, Pine v5, MPL-2.0),
number five of TradeIQ study 4 (video 3, the Supertrend family). The specification is
``backtest_results/tradeiq_supertrend/survey/spec_rmi.md``; the plan will be ``backtest_results/tradeiq_supertrend/
PREREG.md``.

What this is
------------
A literal, bar-by-bar transcription of the script's logic in plain Python (the standard library and ``math``; numpy
only to take the inputs and to return the outputs), written to be obviously correct rather than fast. It was written
from the script and the specification only. Port A's code was not read; its module docstring was read once, after
this port and its tests were written, only to confirm that the KEYS names and dtypes agree (they did, unchanged).
The keyword ``osc`` (the RMI-R rows) was added later the same way, from the script, PREREG 5.6 and 6.3 and the
specification, with port A and its tests unopened.
Line numbers L1-L101 are those of the plain-text copy ``textutil -convert txt -stdout "RMI Trend Sniper
Indicator.rtf"`` of the owner's folder (101 lines, 3,528 characters; sha256 of the RTF 6080b700...cc4d; third-party
code: it is cited, never copied). The lines that compute are L8-L9 (the state), L19, L21-L25, L31-L37, L40-L46,
L51-L55, L58-L62, L66, L70, L81-L82, L90-L93 and L100-L101. The rest are inputs (L13-L18; L16-L18 are display only),
plots, fills and colours (L69, L71-L79, L84-L88, L95-L96).

How the transcription works
---------------------------
Pine runs the script once per bar, oldest bar first.

* The two ``var`` booleans of L8-L9 are Python variables that keep their values from bar to bar.
* Every other variable is computed anew on each bar. A history ``x[1]`` is the value x ENDED the previous bar with:
  one Python variable per history, set at the end of the bar (``rsi_mfi_1``, ``positive_1``, ``negative_1``). The
  20-bar history of L52 reads a list of the bar values of L52's ``math.min``.
* Every Pine call site that keeps state is one object, called once per EXECUTION of that call site, where the script
  executes it:
  - ``Change`` for the four ``ta.change`` calls (L21, L22, L34, L37) and the two inside ``ta.mfi``;
  - ``Rma`` for the two ``ta.rma`` of L21-L22 (and the one inside ``Atr``). Its seed is an ``Sma`` in the na branch,
    which runs only on the executions where the RMA's previous value is na: the first ``Length`` values, exactly the
    ones the seed needs;
  - ``Mfi`` for L24's ``ta.mfi`` (TradingView's ``pine_mfi``: two ``Change`` and two ``Sum`` inside);
  - ``Ema`` for the two 5-bar ``ta.ema`` of the close, L34 and L37;
  - ``Atr`` for L52's ``ta.atr(30)``, and ``Sum`` for the three ``math.sum`` of L59-L61. The user methods ``_Band``
    (L51-L52) and ``rangeMA`` (L58-L62) are called once per bar at global scope (L55, L66), so their call sites run
    on every bar.
* In Pine v5 every operand of ``and`` is evaluated on every bar (lazy ``and`` / ``or`` arrive in v6). So both EMA
  call sites run on every bar and give the same values. ``lazy_and=True`` is the v6 misreading (reading 9).

The arithmetic of each built-in follows TradingView's published reference code (``pine_sma``, ``pine_rma``,
``pine_ema``, ``pine_atr``, ``pine_mfi``) and the house order of ``math.sum`` (from 0.0, adding this bar's value first
and the oldest last), in IEEE double: Python floats, every operation rounded once, no fused multiply-add.

Pine value rules used throughout (the spec's section 3):

* na is NaN, and ``None`` for a bool history before bar 0;
* arithmetic with na gives na; ``math.max`` / ``math.min`` with an na give na (``pmax``, ``pmin``), and of two
  zeros they give +0.0 / -0.0 (IEEE 754-2019 ``maximum`` / ``minimum``; the reconciliation's one fix in this port);
  ``math.avg`` with an na is na;
* a comparison with na is false (so are Python's float comparisons with NaN). Pine v5's ``not na`` is na and an na
  condition is false, so a signal test that reads the previous bar's state is false on bar 0;
* division is IEEE (``pdiv``): x / 0 is +-inf for x != 0, and 0 / 0 is na. Python raises instead, so every division
  of the script goes through ``pdiv``.

The contract (identical in both ports, compared key by key)
-----------------------------------------------------------
``rmi(o, h, l, c, v, *, length=14, pmom=66, nmom=30, osc="rsi_mfi", **readings)`` returns a dict with exactly the keys
``KEYS``, in that order, each an array of len(c) values, one per bar, bar 0 = the first bar given, each the value at
that bar's close. The names are the spec's (section 10). Display-only keys are marked (d). ``osc`` picks the line x
that L25 defines and the tests of L31-L33 and L36 read (below): the script's average, as written, or the RSI alone
under ``osc="rsi"``. The key ``rsi_mfi`` is that line under either.

=========  =======  ====================================================================================================
key        dtype    value at bar t (the script's names; first value with the defaults, bars counted from 0)
=========  =======  ====================================================================================================
dc         float64  the 1-bar change of the close (``ta.change``, L21, L22): close[t] - close[t-1]. NaN on bar 0
up         float64  L21: Wilder's RMA (``ta.rma``, 14 bars) of the gains max(dc, 0), seeded with the SMA of the gains
                    of bars 1-14. NaN before bar 14
down       float64  L22: the same RMA of the losses -min(dc, 0). NaN before bar 14. Never -0.0 (trap 2)
rsi        float64  L23: 100 if down = 0, else 0 if up = 0, else 100 - 100 / (1 + RS), RS = up / down. NaN before bar 14
tp         float64  ``hlc3`` = (high + low + close) / 3 (L24), added left to right. Every bar
upper      float64  inside L24's ``ta.mfi`` (``pine_mfi``): ``math.sum(volume * (ta.change(tp) <= 0 ? 0 : tp), 14)``.
                    Bar 0's change is na, so its tp counts here and in ``lower``. NaN before bar 13
lower      float64  ``math.sum(volume * (ta.change(tp) >= 0 ? 0 : tp), 14)``. A zero change adds to neither. NaN
                    before bar 13
mf         float64  L24: 100 - 100 / (1 + upper / lower): 100 where lower = 0 < upper, NaN where both are 0.
                    NaN before bar 13
rsi_mfi    float64  L25: the line x, ``math.avg`` of rsi and mf = (rsi + mf) / 2. NaN before bar 14, and wherever
                    mf is NaN. Under ``osc="rsi"`` the RSI itself (rsi, bit for bit)
e          float64  L34's 5-bar ``ta.ema`` of the close: alpha = 2 / 6, seeded with the first close (the house reading).
                    From bar 0. (L37's call site computes the same values: ``rmi_trace`` returns it as ``e_sell``.)
de         float64  L34's 1-bar change of e (``ta.change``): e[t] - e[t-1]. NaN on bar 0
p_mom      bool     L31-L34: x[t-1] < 66, x > 66, x > 30 and de > 0, all strict, x being the line rsi_mfi (the RSI
                    under ``osc="rsi"``); false where any operand is na. First possible bar 15
n_mom      bool     L36-L37: x < 30 and de < 0, a LEVEL test, not a cross. First possible bar 14
positive   bool     L8, L40-L46: the state after this bar's update (false before the first event)
negative   bool     the same for the negative state. After the first event exactly one of the two is true
BUY        bool     L92, L100: positive on this bar and not on the bar before (false on bar 0, whose previous
                    state is na)
SELL       bool     L90, L101: negative on this bar and not on the bar before. After the first signal BUY and SELL
                    alternate
ATR30      float64  (d) L52: ``ta.atr(30)``: Wilder's RMA of ``ta.tr(true)`` (bar 0's true range is high - low),
                    seeded with the SMA of the first 30. NaN before bar 29
m          float64  (d) L52: min(ATR30 x 0.3, close x 0.003) (the script writes 0.3 / 100, the same double). NaN
                    before bar 29
Band       float64  (d) L52, L55: m of 20 bars back, / 2 x 8, which is exactly 4 x m[t-20]. NaN before bar 49
S          float64  (d) L59: the 20-bar ``math.sum`` of BarRange, the bar's high - low (L19). NaN before bar 19
weight     float64  (d) L59: BarRange / S, each bar divided by ITS OWN window's sum. NaN before bar 19
num        float64  (d) L60: the 20-bar sum of close x weight (the script's local ``sum``). NaN before bar 38
tw         float64  (d) L61: the 20-bar sum of the weights. NaN before bar 38
rwma       float64  (d) L62, L66: num / tw. NaN before bar 38
RWMA       float64  (d) L70: rwma - Band while positive, rwma + Band while negative, na before the first event
max        float64  (d) L81: RWMA plus Band
min        float64  (d) L82: RWMA minus Band
=========  =======  ====================================================================================================

In general (any ``length`` N and ``momentum`` k; the script's k is 1): dc from bar k; up, down and rsi from bar
N + k - 1; upper, lower and mf from bar N - 1; rsi_mfi from bar N + k - 1; n_mom from bar N + k - 1 and p_mom from
bar N + k at the earliest, under either ``osc``. ATR30, m, Band, S, weight, num, tw and rwma do not depend on the
inputs (their lengths are the constants 30, 20 and 20).

The inputs are the chart's bars, oldest first: the bid OHLC and the volume (gold: tick volume; BTC: Binance BTCUSDT
spot volume, with Exness tick volume as a sensitivity, the spec's section 7). ``o`` is not read (nothing reads
``open``; ``plotcandle`` only draws it); it is checked and accepted so that every port of the study shares one
signature. ``v`` is required: L24's ``ta.mfi`` reads ``volume``. Prices and volumes must be finite (Pine's handling of
an na bar is not ported). The script's inputs (L13-L15): ``length`` (``Length``, an integer >= 1; the RSI's two
averages and the MFI), ``pmom`` and ``nmom`` (int inputs compared as floats, trap 14; any finite number is accepted
here). ``osc`` is the study's, not the script's (below). The display inputs L16-L18 (``filleshow`` and two colours)
change no key and are not accepted: ``filleshow`` only hides the plots (L73-L76, L84-L85), and RWMA is computed either
way.

What is known when (no look-ahead)
----------------------------------
Every value at bar t is computed from bars 0 .. t only, so it is known at bar t's close and never changes afterwards:
no ``request.security``, no pivots, no offsets, no ``barstate``. The band reads values 20 bars old, a lag. The labels
are created at the signal bar itself (L90-L93). On TradingView's live bar the ``var`` state is rolled back before each
tick, so a signal can appear and vanish inside the bar; on closed bars, all this study uses, it is final.
``tests/test_tradeiq3_ind_rmi_b.py`` checks the absence of look-ahead by truncation.

The bar loop, in the script's order (the default readings)
----------------------------------------------------------
1. L19: BarRange, the bar's high minus its low.
2. L21-L22: dc = close[t] - close[t-1]; up = RMA14(max(dc, 0)); down = RMA14(-min(dc, 0)). Each RMA: na until 14
   values exist, then the reference SMA of those 14 (bars 1-14, x[i] / 14 added from the newest), then alpha x value
   + (1 - alpha) x previous, alpha = 1 / 14.
3. L23: rsi = 100 if down = 0, else 0 if up = 0, else 100 - 100 / (1 + RS) with RS = up / down.
4. L24: tp = hlc3; with dtp = tp - tp[1], the positive term is volume x (0 if dtp <= 0 else tp), the negative term is
   volume x (0 if dtp >= 0 else tp) (on bar 0 dtp is na and both are volume x tp); upper and lower are their 14-bar
   sums; mf = 100 - 100 / (1 + upper / lower).
5. L25: rsi_mfi = (rsi + mf) / 2, the line x the tests read (rsi_mfi = rsi under ``osc="rsi"``).
6. L31-L34: p_mom when x[t-1] < pmom < x[t], x[t] > nmom and de[t] > 0, with e = EMA5(close) (alpha = 2 / 6, the
   first close as seed) and de[t] = e[t] - e[t-1].
7. L36-L37: n_mom when x[t] < nmom and de[t] < 0 (the second call site's EMA, the same values).
8. L40-L46: a p_mom bar sets positive and clears negative; then an n_mom bar clears positive and sets negative.
   p_mom needs x above nmom and n_mom needs it below nmom, so they never hold together and the order never matters.
9. L51-L55: m = min(ATR30 x 0.3, close x 0.003); Band = m[t-20] / 2 x 8.
10. L58-L62, L66: S = sum20(BarRange); weight = BarRange / S; num = sum20(close x weight); tw = sum20(weight);
    rwma = num / tw.
11. L70, L81-L82: RWMA = rwma - Band while positive, rwma + Band while negative, na before the first event;
    max and min are RWMA plus and minus Band.
12. L90-L93, L100-L101: BUY when the state is positive and was not on the bar before, SELL likewise. The labels sit at
    min - Band / 2 (BUY) and max + Band / 2 (SELL) on the signal bar (``rmi_trace``).

The Pine readings (each a keyword argument; the default is the script as written)
---------------------------------------------------------------------------------
``READINGS`` lists them with their values, the script's first; ``momentum`` takes any integer >= 1. Numbers in
brackets are the spec's traps (section 9). The alternatives exist to measure what a misreading would change, and to
check that the reconciliation catches a misread port; none is a reading the study may choose.

1. ``momentum=1`` [1]. L21-L22 take 1-bar changes: the script's "RMI" is the ordinary RSI. k > 1: the classic RMI's
   changes over a momentum lookback, close - close[k] (a different indicator).
2. ``loss="neg_min"`` [2]. L22's loss series is -min(dc, 0), which is -0.0 on rising and flat bars. "max_neg": the
   house form max(-dc, 0). The RMA's sums turn every -0.0 into +0.0, so the two give the same bits on every key
   under the script's SMA seed. Under ``rma_seed="first"`` the first loss value seeds the average, so a start of
   rising closes keeps ``down`` at -0.0 ("max_neg": +0.0) until the first fall (found at the reconciliation).
3. ``rma_seed="sma"`` [3]. ``ta.rma`` is seeded with the reference SMA of its first ``length`` values (first value on
   bar 14). "first": seeded with its first value (dc's first, bar 1), so the RSI starts on bar 1 and its averages
   keep start-dependent bits for a while.
4. ``rsi_guard="script"`` [4]. L23's guards: down = 0 gives 100 before up = 0 gives 0. "reference": TradingView's
   ``pine_rsi``, 100 - 100 / (1 + RS) with RS = up / down and no guard: na when both averages are 0 (a flat 14 bars),
   and the same as the script otherwise (under IEEE division).
5. ``div0="ieee"`` [5]. Division is IEEE: in the MFI, lower = 0 < upper gives 100 and 0 / 0 gives na. "na": Pine
   turning every x / 0 into na, so a 14-bar window without a falling tp (lower = 0) has an na MFI and no event. It
   applies to every division (L23 guarded, L24, L59, L62).
6. ``buy_prev="lt"`` [6]. L31's test of the previous rsi_mfi against pmom is strict (below). "le": ``ta.crossover``'s
   previous <= pmom, so a previous value of exactly 66.0 counts.
7. ``sell_test="level"`` [7]. L36 is a level test: every bar below 30 with a falling EMA is an n_mom; only the bar
   where the state turns negative is a SELL. "cross": ``ta.crossunder(rsi_mfi, nmom)`` (previous >= nmom and current
   < nmom) and a falling EMA, which gives later SELLs (or none).
8. ``ema_seed="first"`` [8]. ``ta.ema`` is seeded with its first value (study 1 PREREG 5, the house reading). "sma":
   what TradingView's runtime appears to do, na for 4 bars and the reference SMA of the first 5 closes on bar 4 (de
   from bar 5). The gap shrinks by 2/3 a bar and falls below the last bit within about 60-100 bars.
9. ``lazy_and=False`` [9]. Pine v5 evaluates every operand of L31-L37 on every bar. True: v6's lazy ``and``, so L34's
   EMA and change run only on the bars where the first three operands of L31-L33 hold, and L37's only where L36's
   first operand holds; each call site then sees only its own executions (its ``[1]`` is its previous execution).
   ``e`` and ``de`` are L34's call site's, NaN on the bars where it does not run.
10. ``range_mean="own_sum"`` [10]. L59: each bar's range is divided by its own 20-bar range sum, and rwma is the
    weighted mean with those weights. "simple": sum(close x range) / sum(range) (the weight is the range itself and
    tw is S). The two agree, to rounding, wherever every S of the window is the same (alternating ranges 1 and 3 give
    a constant S); they differ where S varies inside the window.
11. ``band_delay="min"`` [11]. L52's 20-bar history operator binds to the result of the ``math.min``. "close": the
    delay on the close term only, min(ATR30 x 0.3, close[t-20] x 0.003); "none": no delay. Both from bar 29.
12. ``start_state="none"`` [13]. The ``var`` booleans start false: no line and red candles before the first event,
    and the first signal can be a SELL. "positive" / "negative": the state starts on that side (bar 0's signal is
    still false), so a first event of the same side changes nothing.

Trap 12 (a zero range sum: 0 / 0 is na, and its na stays 20 bars in num and tw) follows from the IEEE division and
from ``math.sum``'s na rule (na while any of the window's values is na); trap 14 (int thresholds compared as floats)
leaves no choice (an int is exact as a double); traps 15-16 concern display or features the script lacks.

The line the tests read: ``osc`` (the RMI-R rows, PREREG 6.3)
-------------------------------------------------------------
``osc`` is an input of the study's rows, not a reading of the script: it is not in ``READINGS``, and ``OSCS`` lists
its two values, the script's first. Anything else (another case, padding, None, a bool, a number) is refused.

* ``osc="rsi_mfi"`` (the default) is the script as written. Four operands read L25's average: L31 its value on the
  bar before against pmom, L32 and L33 its value against pmom and against nmom, L36 its value against nmom.
* ``osc="rsi"`` is the RSI-only reading of the RMI-R rows (PREREG 6.3: RSI(14) alone in place of x, to ask whether
  volume helps). L23's rsi takes the average's place as the line x of L25, so it is what those four operands read,
  and its history with it: L31 compares the previous bar's RSI with pmom (the line's history ``rsi_mfi_1``), not the
  previous bar's average. Nothing else changes: the levels pmom and nmom (L33's included), both EMA call sites and
  their changes, the state of L40-L46, the signals and the band. L24 still runs on every bar, so ``v`` is still
  required, and ``upper``, ``lower`` and ``mf`` hold the same values as under the default, read by nothing now. The
  key ``rsi_mfi`` is the line: the RSI, bit for bit. (This port's first draft of the keyword kept L25's average in
  ``rsi_mfi`` and fed the RSI to the four operands only; the reconciliation of record settled the key as the line,
  ``tests/test_tradeiq3_ind_rmi.py``. No event or state differs between the two.) ``rmi_trace``'s ``x`` is the line
  the tests read on each bar, ``rsi_mfi`` under either value.

What follows (``tests/test_tradeiq3_ind_rmi_b.py`` checks each, section 6, on synthetic bars only):

* Under ``osc="rsi"`` the volume moves only ``upper``, ``lower`` and ``mf``. Every other key, every signal included,
  is the same for any volume, none at all included.
* The warm-up does not move under the defaults. rsi exists from bar 14, as the average does, so n_mom can first hold
  on bar 14 and p_mom on bar 15 (PREREG 3.5 gives RMI-R the RMI's W = 77). Where both money flows are 0 (14 bars
  without volume, or without a moving typical price), mf is 0 / 0 = na, so the average is na and the script cannot
  signal; the RSI is a number there, so the RSI-only line can.
* Every reading composes with it as with the average. The readings of L21-L23 (1-5) act on the RSI-only line as they
  act on the RSI inside the average. Under ``rma_seed="first"`` that line starts on bar 1, where the average starts on
  bar 13, so a signal can come on bar 1. ``buy_prev`` and ``sell_test`` (6, 7) test the RSI on the bar before. Under
  v6's lazy ``and`` (9), each EMA call site runs where the RSI's operands before it hold.

What the readings change on our bars
------------------------------------
Measured on 29 Nov 2026 with this file on the study's 1H, 4H and 1D bars of both symbols, from
``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``: gold from 2016-01-03 with its tick
volume; BTC from 2018-01-01 with the Binance volume (``Context.volume``) and, as the sensitivity, with its Exness tick
volume; all to 2026-11-13 00:00 UTC. These are indicator values and event counts only; no rule was run. An event
"moves" when the other reading does not have it on the same bar and side.

* The script's events (BUY / SELL): gold 1H 416 / 416, 4H 118 / 119, 1D 15 / 15; BTC with the Binance volume 1H
  534 / 534, 4H 145 / 145, 1D 20 / 20; with the tick volume 1H 393 / 393, 4H 114 / 114, 1D 17 / 16. Per year: gold
  76.6, 21.8 and 2.8; BTC 120.5, 32.7 and 4.5 (Binance), 88.7, 25.7 and 3.7 (tick). The first event is a SELL on
  gold 4H and BTC 1D (Binance), a BUY elsewhere.
* No ties. rsi_mfi is never exactly 66 or 30; the closest it comes is 8.2e-5 from 66 and 1.0e-4 from 30 (BTC 1H / 4H,
  Binance). de is never exactly 0 (the smallest |de| is 8e-9 of the close). So reading 6 changes nothing, nor would
  any strictness of the tests on de, and no order of summation (rounding near 1e-13) can move an event.
* The two RSI averages are never 0 together, so reading 4 changes nothing; reading 2 changes nothing by IEEE.
* The MFI's lower sum is 0 with upper > 0 (mf = 100) on 24 bars of gold 1H, 10 of gold 4H, 18 of BTC 1H with the
  Binance volume (13 with the tick volume) and 1 of BTC 4H (Binance). Both sums are 0 (mf and rsi_mfi na, no event)
  on 19 bars of BTC 1H with the Binance volume, in its 124 hours without a kline. Reading 5 (``div0="na"``) moves
  one BUY of BTC 1H (Binance) by 25 bars (June 2025) and nothing elsewhere.
* Reading 7 (``sell_test="cross"``) removes one SELL and the BUY after it on gold 1H (January 2017) and changes no
  event elsewhere.
* Reading 8 (``ema_seed="sma"``): the two EMAs are equal bit for bit from bar 71-89; no event moves.
* Reading 3 (``rma_seed="first"``): the RSIs are equal bit for bit from bar 474-536 (by February 2016 on gold 1H, by
  June 2019 on BTC 1D). On 4H and 1D it moves the first event by 1-5 bars (on BTC 1D with the Binance volume it
  removes it), in January-February of the first year; on 1H it moves none.
* Reading 12 (``start_state``) moves the first event only, when it is of the starting side.
* Reading 9 (``lazy_and=True``) keeps 30-70 % as many events (gold 1H 312 instead of 832) and moves most of them.
* Reading 1 (``momentum=4``) is another indicator: 1.2-1.4 times as many events, most of them moved.
* Readings 10 and 11 change display keys only. The simple mean differs from rwma by up to 1.0-2.2 % of the price on
  gold and 6.1-9.3 % on BTC. The undelayed and close-only bands differ from the band by up to 1.2 % of
  the price; on BTC 1D, where the close term is always the smaller one, the close-only band equals the band from bar
  49 on.
* Display: the ATR term is the smaller one of L52's min on 99.5 % of the gold 1H bars, 96.3 % of 4H and 16.1 % of 1D;
  on BTC 72.2 %, 11.3 % and 0 %. High equals low on 90 gold 1H bars, 4 gold 4H bars and 2 BTC 1H bars, never 20 in
  a row: no range sum is 0 (trap 12 never fires).
* Study 1's helpers agree bit for bit on all nine series: rsi is ``tradeiq_ind.rsi(close, 14)``, e is
  ``tradeiq_ind.ema``, ATR30 is ``tradeiq_ind.atr`` and S is ``tradeiq_ind.math_sum``.

Outside the contract
--------------------
``events(r)`` lists (bar, side) per BUY (+1) or SELL (-1). ``rmi_trace`` returns the contract's keys and
``EXTRA_KEYS``: the gain and loss series of L21-L22 (``gain``, ``loss``), L37's call site (``e_sell``, ``de_sell``),
the label prices of L91 and L93 (``label_sell``, ``label_buy``, NaN off the signal bars) and the line the tests read
(``x``: equal to rsi_mfi, the average or, under ``osc="rsi"``, the RSI). ``Change``, ``Sma``, ``Sum``, ``Rma``,
``Ema``, ``Atr`` and ``Mfi`` are the call sites, usable on their own (the tests do).
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

import numpy as np

__all__ = [
    "KEYS", "EXTRA_KEYS", "NAN", "READINGS", "OSCS",
    "is_na", "nz", "pmax", "pmin", "pdiv",
    "Change", "Sma", "Sum", "Rma", "Ema", "Atr", "Mfi",
    "rmi", "rmi_trace", "events",
]

NAN = float("nan")

KEYS = ("dc", "up", "down", "rsi", "tp", "upper", "lower", "mf", "rsi_mfi",
        "e", "de", "p_mom", "n_mom", "positive", "negative", "BUY", "SELL",
        "ATR30", "m", "Band", "S", "weight", "num", "tw", "rwma", "RWMA", "max", "min")

_BOOL_KEYS = ("p_mom", "n_mom", "positive", "negative", "BUY", "SELL")
_FLOAT_KEYS = tuple(k for k in KEYS if k not in _BOOL_KEYS)

EXTRA_KEYS = ("gain", "loss", "e_sell", "de_sell", "label_buy", "label_sell", "x")

# the line L31-L33 and L36 read (an input of the study's RMI-R rows, PREREG 6.3; not a reading): the script's first
OSCS = ("rsi_mfi", "rsi")

# keyword -> its values, the script's reading first (``momentum``, an integer >= 1, is checked apart)
READINGS: Dict[str, tuple] = {
    "loss": ("neg_min", "max_neg"),
    "rma_seed": ("sma", "first"),
    "rsi_guard": ("script", "reference"),
    "div0": ("ieee", "na"),
    "buy_prev": ("lt", "le"),
    "sell_test": ("level", "cross"),
    "ema_seed": ("first", "sma"),
    "lazy_and": (False, True),
    "range_mean": ("own_sum", "simple"),
    "band_delay": ("min", "close", "none"),
    "start_state": ("none", "positive", "negative"),
}

# the script's constants (not inputs): L34 / L37, L52 / L55, L66
EMA_LEN = 5
ATR_LEN = 30
ATR_FACTOR = 0.3
CLOSE_PCT = 0.3
BAND_DELAY = 20
RANGE_LEN = 20


# ───────────────────────────── Pine values ─────────────────────────────

def is_na(x) -> bool:
    """``na(x)``: NaN, or None (a bool history before bar 0), is Pine's na."""
    return x is None or x != x


def nz(x, y=0.0):
    """``nz(x, y)``: y when x is na."""
    return y if is_na(x) else x


def pmax(a, b):
    """``math.max(a, b)``: na when either is na, else the larger operand; of two zeros +0.0 (IEEE 754-2019's
    ``maximum``, which orders -0.0 below +0.0, as Java's and JavaScript's ``Math.max`` and numpy's ``maximum`` do)."""
    if is_na(a) or is_na(b):
        return NAN
    if a == b:
        return a if math.copysign(1.0, a) > 0.0 else b
    return a if a > b else b


def pmin(a, b):
    """``math.min(a, b)``: na when either is na, else the smaller operand; of two zeros -0.0 (IEEE 754-2019's
    ``minimum``, as ``Math.min`` and numpy's ``minimum``)."""
    if is_na(a) or is_na(b):
        return NAN
    if a == b:
        return a if math.copysign(1.0, a) < 0.0 else b
    return a if a < b else b


def pdiv(a, b, div0: str = "ieee"):
    """``a / b`` in IEEE double: na when either is na; x / 0 = +-inf for x != 0 (the sign of the zero counts) and
    0 / 0 = na. ``div0="na"``: any division by zero is na (reading 5)."""
    if is_na(a) or is_na(b):
        return NAN
    if b == 0.0:
        if div0 == "na" or a == 0.0:
            return NAN
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
    return a / b


def _back(values: List[float], i: int) -> float:
    """``x[i]`` of a series whose values (oldest first) end with the current one: na before its first value."""
    j = len(values) - 1 - i
    return values[j] if j >= 0 else NAN


# ───────────────────────────── argument checks ─────────────────────────────

def _is_number(x) -> bool:
    """A Python or numpy int or float; not a bool, not a string."""
    return isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, (bool, np.bool_))


def _length(n, name: str) -> int:
    """An integer >= 1 (an integral float is accepted; a bool or a string is not)."""
    if not (_is_number(n) and math.isfinite(float(n)) and float(n) >= 1.0 and float(n).is_integer()):
        raise ValueError(f"{name}: an integer >= 1 is expected, got {n!r}")
    return int(n)


def _real(x, name: str) -> float:
    """A finite number (a bool or a string is not)."""
    if not _is_number(x) or not math.isfinite(float(x)):
        raise ValueError(f"{name}: a finite number is expected, got {x!r}")
    return float(x)


def _reading(name: str, value):
    """One of READINGS[name], matched by kind as well as value (1 does not pass for True, nor "True" for True)."""
    for allowed in READINGS[name]:
        if isinstance(allowed, bool):
            if isinstance(value, (bool, np.bool_)) and bool(value) == allowed:
                return allowed
        elif isinstance(value, str) and value == allowed:
            return allowed
    raise ValueError(f"{name}: one of {READINGS[name]!r} is expected, got {value!r}")


def _osc(value) -> str:
    """One of ``OSCS``, a string equal to it ("RSI", "rsi " or None do not pass)."""
    if isinstance(value, str) and value in OSCS:
        return OSCS[OSCS.index(value)]
    raise ValueError(f"osc: one of {OSCS!r} is expected, got {value!r}")


def _arrays(o, h, l, c, v):
    """The bars as float64 arrays of one length, every value finite; the volume is required."""
    if v is None:
        raise ValueError("v: the script reads volume (L24's ta.mfi); an array as long as the prices is expected")
    arrs = []
    for name, x in (("o", o), ("h", h), ("l", l), ("c", c), ("v", v)):
        a = np.asarray(x, dtype=np.float64)
        if a.ndim != 1:
            raise ValueError(f"{name}: a 1-D array is expected, got shape {a.shape}")
        if not np.all(np.isfinite(a)):
            raise ValueError(f"{name}: every value must be finite (Pine's handling of an na bar is not ported)")
        arrs.append(a)
    if len({a.size for a in arrs}) != 1:
        raise ValueError("o, h, l, c, v: equal lengths are expected")
    return arrs


# ───────────────────────────── Pine call sites ─────────────────────────────
# One object per call site; each call is one execution of that call site and passes the argument's current value.

class Change:
    """``ta.change(x, length)`` at one call site: x - x[length], where x[length] is the argument ``length``
    executions back (na before that)."""

    def __init__(self, length=1):
        self.n = _length(length, "change length")
        self.x: List[float] = []

    def __call__(self, x: float) -> float:
        self.x.append(x)
        return x - _back(self.x, self.n)


class Sma:
    """``ta.sma(x, length)`` at one call site, the reference ``pine_sma``: from 0.0, add x[i] / length for i = 0 (the
    newest value) .. length - 1. na until the call site has ``length`` values, and while any of them is na."""

    def __init__(self, length):
        self.n = _length(length, "sma length")
        self.x: List[float] = []

    def __call__(self, x: float) -> float:
        self.x.append(x)
        total = 0.0
        for i in range(self.n):
            total = total + _back(self.x, i) / self.n
        return total


class Sum:
    """``math.sum(x, length)`` at one call site, in the house order: from 0.0, add x[i] for i = 0 (the newest value)
    .. length - 1. na until the call site has ``length`` values, and while any of them is na."""

    def __init__(self, length):
        self.n = _length(length, "sum length")
        self.x: List[float] = []

    def __call__(self, x: float) -> float:
        self.x.append(x)
        total = 0.0
        for i in range(self.n):
            total = total + _back(self.x, i)
        return total


class Rma:
    """``ta.rma(x, length)`` at one call site, the reference ``pine_rma``: alpha = 1 / length; while the call's own
    previous value is na, the value is its ``Sma`` of x (a call site in that na branch, so it runs only then), else
    alpha * x + (1 - alpha) * nz(previous). ``seed="first"`` (reading 3): x itself instead of the SMA."""

    def __init__(self, length, seed: str = "sma"):
        n = _length(length, "rma length")
        if seed not in ("sma", "first"):
            raise ValueError(f"rma seed: 'sma' or 'first', got {seed!r}")
        self.alpha = 1.0 / n
        self.seed = seed
        self.prev = NAN                              # the call's own value on its previous execution
        self.sma = Sma(n)

    def __call__(self, x: float) -> float:
        if is_na(self.prev):
            v = self.sma(x) if self.seed == "sma" else x
        else:
            v = self.alpha * x + (1.0 - self.alpha) * nz(self.prev)
        self.prev = v
        return v


class Ema:
    """``ta.ema(x, length)`` at one call site, the reference ``pine_ema``: alpha = 2 / (length + 1); while the previous
    value is na, the value is x (the seed is the first value), else alpha * x + (1 - alpha) * nz(previous).
    ``seed="sma"`` (reading 8): the call's ``Sma`` of x while the previous value is na (na for length - 1 values,
    then the mean of the first ``length``)."""

    def __init__(self, length, seed: str = "first"):
        n = _length(length, "ema length")
        if seed not in ("first", "sma"):
            raise ValueError(f"ema seed: 'first' or 'sma', got {seed!r}")
        self.alpha = 2.0 / (n + 1)
        self.seed = seed
        self.prev = NAN
        self.sma = Sma(n)

    def __call__(self, x: float) -> float:
        if is_na(self.prev):
            v = x if self.seed == "first" else self.sma(x)
        else:
            v = self.alpha * x + (1.0 - self.alpha) * nz(self.prev)
        self.prev = v
        return v


class Atr:
    """``ta.atr(length)`` at one call site, the reference ``pine_atr``: the true range is high - low when high[1] is
    na (bar 0), else max(max(high - low, |high - close[1]|), |low - close[1]|) (``ta.tr(true)``); the result is its
    ``Rma`` (SMA seed). ``high[1]`` and ``close[1]`` are the chart's built-in series, handed in by the bar loop."""

    def __init__(self, length):
        self.rma = Rma(length, "sma")
        self.tr = NAN                                # the last true range (for the tests)

    def __call__(self, high: float, low: float, high_1: float, close_1: float) -> float:
        if is_na(high_1):
            tr = high - low
        else:
            tr = pmax(pmax(high - low, abs(high - close_1)), abs(low - close_1))
        self.tr = tr
        return self.rma(tr)


class Mfi:
    """``ta.mfi(src, length)`` at one call site, TradingView's reference ``pine_mfi``::

        upper = math.sum(volume * (ta.change(src) <= 0.0 ? 0.0 : src), length)
        lower = math.sum(volume * (ta.change(src) >= 0.0 ? 0.0 : src), length)
        mfi   = 100.0 - (100.0 / (1.0 + upper / lower))

    Each ``ta.change`` and ``math.sum`` is its own call site. On the first execution the change is na, both tests are
    false, and the term is volume * src on both sides. ``upper`` and ``lower`` keep the last execution's sums."""

    def __init__(self, length, div0: str = "ieee"):
        n = _length(length, "mfi length")
        if div0 not in READINGS["div0"]:
            raise ValueError(f"div0: one of {READINGS['div0']!r} is expected, got {div0!r}")
        self.div0 = div0
        self.change_upper = Change(1)
        self.change_lower = Change(1)
        self.sum_upper = Sum(n)
        self.sum_lower = Sum(n)
        self.upper = NAN
        self.lower = NAN

    def __call__(self, src: float, volume: float) -> float:
        term_upper = volume * (0.0 if self.change_upper(src) <= 0.0 else src)
        term_lower = volume * (0.0 if self.change_lower(src) >= 0.0 else src)
        self.upper = self.sum_upper(term_upper)
        self.lower = self.sum_lower(term_lower)
        return 100.0 - pdiv(100.0, 1.0 + pdiv(self.upper, self.lower, self.div0), self.div0)


# ───────────────────────────── the script ─────────────────────────────

def _run(o, h, l, c, v, length, pmom, nmom, osc, momentum, loss, rma_seed, rsi_guard, div0, buy_prev, sell_test,
         ema_seed, lazy_and, range_mean, band_delay, start_state) -> Tuple[Dict[str, np.ndarray],
                                                                            Dict[str, np.ndarray]]:
    """The bar loop: (the contract's arrays, the EXTRA_KEYS arrays). Each statement cites the line it transcribes."""
    _, H, L, C, V = _arrays(o, h, l, c, v)
    n = C.size
    length = _length(length, "length")
    pm = _real(pmom, "pmom")
    nm = _real(nmom, "nmom")
    osc = _osc(osc)
    momentum = _length(momentum, "momentum")
    loss = _reading("loss", loss)
    rma_seed = _reading("rma_seed", rma_seed)
    rsi_guard = _reading("rsi_guard", rsi_guard)
    div0 = _reading("div0", div0)
    buy_prev = _reading("buy_prev", buy_prev)
    sell_test = _reading("sell_test", sell_test)
    ema_seed = _reading("ema_seed", ema_seed)
    lazy_and = _reading("lazy_and", lazy_and)
    range_mean = _reading("range_mean", range_mean)
    band_delay = _reading("band_delay", band_delay)
    start_state = _reading("start_state", start_state)

    change_21 = Change(momentum)                     # L21  the change of the close
    rma_21 = Rma(length, rma_seed)                   # L21  ta.rma over Length bars
    change_22 = Change(momentum)                     # L22  the change of the close
    rma_22 = Rma(length, rma_seed)                   # L22  ta.rma over Length bars
    mfi_24 = Mfi(length, div0)                       # L24  ta.mfi of hlc3 over Length bars
    ema_34 = Ema(EMA_LEN, ema_seed)                  # L34  the 5-bar ta.ema of the close
    change_34 = Change(1)                            # L34  the ta.change of that EMA
    ema_37 = Ema(EMA_LEN, ema_seed)                  # L37  the 5-bar ta.ema of the close
    change_37 = Change(1)                            # L37  the ta.change of that EMA
    atr_52 = Atr(ATR_LEN)                            # L52  the method's ta.atr, its len 30 (L55)
    sum_59 = Sum(RANGE_LEN)                          # L59  math.sum of the ranges (Prd = 20, L66)
    sum_60 = Sum(RANGE_LEN)                          # L60  math.sum of close x weight
    sum_61 = Sum(RANGE_LEN)                          # L61  math.sum of the weights

    out = {k: np.full(n, np.nan) for k in _FLOAT_KEYS}
    for k in _BOOL_KEYS:
        out[k] = np.zeros(n, dtype=bool)
    extra = {k: np.full(n, np.nan) for k in EXTRA_KEYS}

    positive = start_state == "positive"             # L8   the state positive (a var), false at the start
    negative = start_state == "negative"             # L9   the state negative (a var), likewise
    positive_1 = None                                # positive one bar back: na on bar 0
    negative_1 = None                                # negative one bar back
    rsi_mfi_1 = NAN                                  # rsi_mfi one bar back (the line's history: L31)
    high_1 = NAN                                     # high[1] (for ta.atr)
    close_1 = NAN                                    # close[1]
    closes: List[float] = []                         # the series close (for band_delay="close")
    m_series: List[float] = []                       # the series of L52's math.min (for its 20-bar history)
    for t in range(n):
        high, low, close, volume = float(H[t]), float(L[t]), float(C[t]), float(V[t])

        bar_range = high - low                                               # L19  the bar's range

        dc = change_21(close)                                                # L21  the change of the close
        gain = pmax(dc, 0.0)                                                 # L21  the gain, max(dc, 0)
        up = rma_21(gain)                                                    # L21  up
        dc_22 = change_22(close)                                             # L22  the change of the close
        if loss == "neg_min":
            loss_term = -pmin(dc_22, 0.0)                                    # L22  the loss, -min(dc, 0)
        else:
            loss_term = pmax(-dc_22, 0.0)                                    #      (reading 2: max(-dc, 0))
        down = rma_22(loss_term)                                             # L22  down

        if rsi_guard == "script":                                            # L23
            if down == 0:
                rsi = 100.0
            elif up == 0:
                rsi = 0.0
            else:
                rsi = 100.0 - pdiv(100.0, 1.0 + pdiv(up, down, div0), div0)
        else:                                                                # (reading 4: pine_rsi, no guard)
            rsi = 100.0 - pdiv(100.0, 1.0 + pdiv(up, down, div0), div0)

        tp = (high + low + close) / 3                                        # L24  hlc3
        mf = mfi_24(tp, volume)                                              # L24  mf
        if osc == "rsi_mfi":
            rsi_mfi = (rsi + mf) / 2                                         # L25  math.avg of rsi and mf
        else:
            rsi_mfi = rsi                                                    # (RMI-R: L23's rsi in place of x)

        # the line the four operands of L31-L33 and L36 read, with its history (L31's bar before)
        x, x_1 = rsi_mfi, rsi_mfi_1

        # L31-L34  p_mom: the previous x under pmom, this one over pmom and over nmom, the 5-bar EMA rising
        prev_ok = (x_1 < pm) if buy_prev == "lt" else (x_1 <= pm)            # L31 (reading 6: <=)
        over_p = x > pm                                                      # L32
        over_n = x > nm                                                      # L33
        if lazy_and and not (prev_ok and over_p and over_n):                 # (reading 9: v6 skips the call)
            e, de = NAN, NAN
        else:
            e = ema_34(close)                                                # L34  the 5-bar EMA of the close
            de = change_34(e)                                                # L34  its 1-bar change
        p_mom = prev_ok and over_p and over_n and de > 0                     # L31-L34

        # L36-L37  n_mom: x under nmom and the 5-bar EMA falling
        if sell_test == "level":
            below = x < nm                                                   # L36
        else:
            below = x_1 >= nm and x < nm                                     # (reading 7: ta.crossunder)
        if lazy_and and not below:
            e_s, de_s = NAN, NAN
        else:
            e_s = ema_37(close)                                              # L37  the 5-bar EMA of the close
            de_s = change_37(e_s)                                            # L37  its 1-bar change
        n_mom = below and de_s < 0                                           # L36-L37

        if p_mom:                                                            # L40
            positive = True                                                  # L41
            negative = False                                                 # L42
        if n_mom:                                                            # L44
            positive = False                                                 # L45
            negative = True                                                  # L46

        atr = atr_52(high, low, high_1, close_1)                             # L52  the method's ta.atr
        closes.append(close)
        if band_delay == "close":                                            # (reading 11: close[20] only)
            m = pmin(atr * ATR_FACTOR, _back(closes, BAND_DELAY) * (CLOSE_PCT / 100))
        else:
            m = pmin(atr * ATR_FACTOR, close * (CLOSE_PCT / 100))            # L52  the smaller of the two terms
        m_series.append(m)
        if band_delay == "min":
            band = _back(m_series, BAND_DELAY) / 2 * 8                       # L52  m of 20 bars back; L55 Band
        else:
            band = m / 2 * 8                                                 # (reading 11: no delay on the min)

        s = sum_59(bar_range)                                                # L59  S
        if range_mean == "own_sum":
            weight = pdiv(bar_range, s, div0)                                # L59  the range over its window sum
        else:
            weight = bar_range                                               # (reading 10: the simple mean)
        num = sum_60(close * weight)                                         # L60  num (the script's local sum)
        tw = sum_61(weight)                                                  # L61  tw
        rwma = pdiv(num, tw, div0)                                           # L62, L66  rwma

        if positive:                                                         # L70
            rwma_line = rwma - band
        elif negative:
            rwma_line = rwma + band
        else:
            rwma_line = NAN
        top = rwma_line + band                                               # L81  max, the top edge
        bottom = rwma_line - band                                            # L82  min, the bottom edge

        # L90 / L101 and L92 / L100: the state turned on at this bar (the previous state is na on bar 0: false)
        sell = negative and negative_1 is not None and not negative_1
        buy = positive and positive_1 is not None and not positive_1

        out["dc"][t] = dc
        out["up"][t] = up
        out["down"][t] = down
        out["rsi"][t] = rsi
        out["tp"][t] = tp
        out["upper"][t] = mfi_24.upper
        out["lower"][t] = mfi_24.lower
        out["mf"][t] = mf
        out["rsi_mfi"][t] = rsi_mfi
        out["e"][t] = e
        out["de"][t] = de
        out["p_mom"][t] = p_mom
        out["n_mom"][t] = n_mom
        out["positive"][t] = positive
        out["negative"][t] = negative
        out["BUY"][t] = buy
        out["SELL"][t] = sell
        out["ATR30"][t] = atr
        out["m"][t] = m
        out["Band"][t] = band
        out["S"][t] = s
        out["weight"][t] = weight
        out["num"][t] = num
        out["tw"][t] = tw
        out["rwma"][t] = rwma
        out["RWMA"][t] = rwma_line
        out["max"][t] = top
        out["min"][t] = bottom
        extra["gain"][t] = gain
        extra["loss"][t] = loss_term
        extra["e_sell"][t] = e_s
        extra["de_sell"][t] = de_s
        if buy:
            extra["label_buy"][t] = bottom - (band / 2)                      # L93  half a band under min
        if sell:
            extra["label_sell"][t] = top + (band / 2)                        # L91  half a band over max
        extra["x"][t] = x

        rsi_mfi_1 = rsi_mfi                                                  # the histories of the next bar
        positive_1, negative_1 = positive, negative
        high_1, close_1 = high, close
    return {k: out[k] for k in KEYS}, extra


def rmi(o, h, l, c, v=None, *, length=14, pmom=66, nmom=30, osc="rsi_mfi",
        momentum=1, loss="neg_min", rma_seed="sma", rsi_guard="script", div0="ieee", buy_prev="lt",
        sell_test="level", ema_seed="first", lazy_and=False, range_mean="own_sum", band_delay="min",
        start_state="none") -> Dict[str, np.ndarray]:
    """
    TZack88's RMI Trend Sniper on the bars (o, h, l, c) with volume ``v``, oldest first: the contract of the module
    docstring, a dict with the keys ``KEYS``, every array of len(c). ``length``, ``pmom`` and ``nmom`` are the
    script's inputs (L13-L15); ``osc`` is the line the tests read, the script's average or, for the RMI-R rows, the
    RSI alone (one of ``OSCS``); the other keywords are the readings of the module docstring, every default the
    script's.
    """
    out, _ = _run(o, h, l, c, v, length, pmom, nmom, osc, momentum, loss, rma_seed, rsi_guard, div0, buy_prev,
                  sell_test, ema_seed, lazy_and, range_mean, band_delay, start_state)
    return out


def rmi_trace(o, h, l, c, v=None, **kw) -> Dict[str, np.ndarray]:
    """``rmi``'s keys followed by ``EXTRA_KEYS`` (outside the contract; the keywords are ``rmi``'s)."""
    params = dict(length=14, pmom=66, nmom=30, osc="rsi_mfi", momentum=1, loss="neg_min", rma_seed="sma",
                  rsi_guard="script", div0="ieee", buy_prev="lt", sell_test="level", ema_seed="first",
                  lazy_and=False, range_mean="own_sum", band_delay="min", start_state="none")
    unknown = set(kw) - set(params)
    if unknown:
        raise TypeError(f"rmi_trace: unexpected keyword(s) {sorted(unknown)}")
    params.update(kw)
    out, extra = _run(o, h, l, c, v, **params)
    return {**out, **extra}


def events(r) -> List[Tuple[int, int]]:
    """(bar, side) per signal of ``rmi``'s output, oldest first: +1 for a BUY, -1 for a SELL (never both on a bar:
    the two states exclude each other)."""
    buy, sell = np.asarray(r["BUY"]), np.asarray(r["SELL"])
    return [(int(t), 1 if buy[t] else -1) for t in np.flatnonzero(buy | sell)]
