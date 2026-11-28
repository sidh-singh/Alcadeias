"""
The oracle of ``backtesting/research/tradeiq3_ind_vst.py``: PORT B of "Volume SuperTrend AI (Zeiierman)" (Pine v6,
CC BY-NC-SA 4.0), the script the video ranks first in TradeIQ study 4 (video 3, the Supertrend family). The
specification is ``backtest_results/tradeiq_supertrend/survey/spec_vstai.md``; the plan is ``backtest_results/
tradeiq_supertrend/PREREG.md`` (section 6.7, reading 18).

What this is
------------
A literal, bar-by-bar transcription of the script's logic in plain Python (the standard library and ``math``; numpy
only to take the inputs and to return the outputs), written to be obviously correct rather than fast. It was written
from the script and the specification only, without seeing port A's code (port A's module docstring was read once
the port was done, only to align the names, order and dtypes of ``KEYS``). The reconciliation
(``tests/test_tradeiq3_ind_vst.py``, notes in ``backtest_results/tradeiq_supertrend/porting/vst.md``) changed three
things here: ``Ema`` / ``Rma`` carry an overflow's na on as study 1's helpers do (its one mismatch); the integer and
number inputs refuse strings; and reading 5 gained port A's "fill". Line numbers ``l.N`` are those of the
plain-text copy ``textutil -convert txt -stdout "Volume SuperTrend AI Indicator.rtf"`` of the owner's folder (195
newline-ended lines and a last one without a newline; sha256 of the RTF 185e1ea6...9e6c; third-party code: it is
cited, never copied). About 68 lines compute (l.25, 56-61, 63-83, 87-96, 100-137, 141-142, 146, 178-181); the rest
are inputs and tooltips (l.7-53), plots and the cloud (l.147-175, 183-186), which draw only, and alerts (l.190-195).

How the transcription works. Pine runs the script once per bar, oldest bar first. The script declares no ``var``:
every variable is computed anew on each bar, and state crosses bars only through history references ``x[i]``, the
value ``x`` ENDED bar t - i with (after every ``:=`` of that bar). Here a history of one bar is one Python variable
set at the end of the bar (``lower_1`` is the previous bar's final ``lowerBand``, ``dir_1`` its ``direction``,
``col_1`` its ``col``, and so on), and the deeper histories that the loop of l.93-96 reads (``superTrend``, ``price``
and ``sT`` i bars back, for i = 0 .. n - 1) are Python lists of every bar's final value. The Pine call sites that keep
state are objects, called once per EXECUTION of that call site, where the script executes it:

* the two averages of the ``switch`` of l.56-61. ``maSrc`` is a constant input, so exactly one branch runs, on every
  bar: two ``Wma`` (the default), ``Sma``, ``Ema``, ``Rma`` or ``Vwma`` call sites, one for close x volume and one for
  volume. A ``Vwma`` holds its own two ``Sma`` (``pine_vwma``);
* ``Atr`` for l.63, with its ``Rma``, and the ``Sma`` inside the RMA's na branch, which runs only on the executions
  where the RMA's previous value is na: the first ``len`` bars, exactly the values its seed needs;
* two ``Wma`` for l.87 and l.88. All of these are at the top level and run on every bar.

``knn_weighted`` is the script's function of l.105-137, statement by statement: Pine arrays are Python lists (an
index at or past the size is a runtime error in both; Pine v6 counts a negative index from the end, as Python does;
Python's ``IndexError`` becomes ``PineRuntimeError``), and every ``for`` loop runs through ``_pine_for``, which has
Pine's semantics: both ends included, and a loop whose end is below its start counts DOWN (the sign of ``by`` is
ignored).

The arithmetic of each built-in follows TradingView's published reference code (``pine_wma``, ``pine_sma``,
``pine_ema``, ``pine_rma``, ``pine_vwma``, ``pine_atr``) in its order of operations, in IEEE double: Python floats,
every operation rounded once, no fused multiply-add, no fast-math. One exception, settled at the reconciliation
(``tests/test_tradeiq3_ind_vst.py``): once ``Ema`` or ``Rma`` has its first value, a na that the arithmetic makes
(only an overflow can: 0 x inf with length 1) is carried on, as study 1's verified ``tradeiq_ind.ema`` / ``rma`` do
(the spec's section 3 defines the built-ins as those helpers, which port A reuses); the reference's ``na(sum[1])``
branch would restart the average there. No chart value comes within 1e300 of it.

Pine value rules used throughout (the spec's section 3): na is NaN for a float, and ``None`` for the int ``direction``
and the colour ``col`` before bar 0; arithmetic with na gives na; ``math.max`` / ``math.abs`` of na give na; a
comparison with na is false (Python's float comparisons with NaN are false as well, and this file never applies
Python's ``!=`` to an na); ``nz(x)`` is 0.0 when x is na; division is IEEE (``pdiv``): 0 / 0 is na and x / 0 is
+-inf, where Python would raise.

The contract (identical in both ports, compared key by key)
-----------------------------------------------------------
``vst(o, h, l, c, v=None, *, k=3, n_=10, knn_price_len=20, knn_st_len=100, aisignals=True, length=10, factor=3.0,
ma_src="WMA", up_col="lime", dn_col="red", ne_col="blue", **readings)`` returns a dict with exactly the keys ``KEYS``,
in that order, each an array of len(c) values, one per bar, bar 0 = the first bar given, each the value at that
bar's close. The names, order and dtypes of ``KEYS`` are those of port A's module docstring, its contract (its code
was not read); they first came from the spec's section 9 list: A is ``atr``, P ``price``, S ``st_wma``, the three
neighbours' lags ``nb1``-``nb3``, the AI state ``state``, and port A added ``tie``.

=========  =======  ===================================================================================================
key        dtype    value at bar t (first value with the defaults; bars counted from 0)
=========  =======  ===================================================================================================
wcv        float64  the numerator of the centre (l.56-61): with the default ``maSrc`` "WMA" the WMA of close x
                    volume over ``len`` bars (``pine_wma``: weight (len - i) * len, newest first, sum / norm); with
                    "SMA", "EMA", "RMA" or "VWMA" the matching built-in of close x volume. NaN before bar 9 (EMA: a
                    value from bar 0). NaN everywhere when ``v`` is None, which only ``centre="hl2"`` allows
wv         float64  the denominator: the same built-in of the volume. NaN before bar 9
vw         float64  the centre, which the script names ``vwma`` (l.56): wcv / wv, each average finished first. A window
                    whose volumes are all 0 gives 0 / 0 = na. NaN before bar 9
atr        float64  the ATR over ``len`` bars (l.63): Wilder's RMA of the true range (high - low on bar 0), seeded
                    with the SMA of the first ``len`` true ranges. NaN before bar 9
lo         float64  ``lowerBand`` as l.69 leaves it (the final lower band). 0.0 on bars 0-8 (the ``nz`` fallback of
                    l.66 holds the 0), a value from bar 9
hi         float64  ``upperBand`` as l.70 leaves it. 0.0 on bar 0, NaN on bars 1-8 (there the previous close is
                    above 0, so it takes the na raw band), a value from bar 9
dir        int8     ``direction`` (l.72-81) in the script's sign: -1 = up (the line is the lower band), +1 = down (the
                    upper band). +1 on bars 0-9; the first possible flip is on bar 10
st         float64  ``superTrend`` (l.83): lo when dir = -1, else hi. 0.0 on bar 0, NaN on bars 1-8, from bar 9
price      float64  ``price`` (l.87): the WMA of the close over ``KNN_PriceLen`` bars. NaN before bar 19
st_wma     float64  ``sT`` (l.88): the WMA of the line over ``KNN_STLen`` bars: NaN while any of the 100 values in
                    its window is na, so its first value is on bar 108 (trap 6)
lab        int8     the label of the bar, l.95 with i = 0: 1 where ``price`` is strictly above ``sT``, else 0; 0
                    while either is na (so 0 on every bar before 108)
knn        float64  ``label_`` (l.142), the distance-weighted vote of l.105-137. NaN on bars 0-10
nb1        int8     the lag (bars back, 0 = this bar) of the nearest neighbour: the original index held at position
                    0 of ``indices`` after the sort of l.116-125. 0 whenever ``st`` is a number (its own distance is
                    0 and nothing sorts before it)
nb2, nb3   int8     the lags of the 2nd and 3rd sorted neighbours (positions 1 and 2 of ``indices``); -1 where the
                    window has fewer than 2 (3) bars (n < 2, n < 3). The vote reads the first k of them
tie        bool     the k-th and (k + 1)-th sorted distances (positions k - 1 and k of ``distances`` after the sort)
                    are equal numbers: a tie at the vote's boundary, where the tie order decides which bar votes.
                    False where k = n, and where either is na
state      int8     the AI state, the colour of l.146 as a number: +1 (``upCol``) when knn == 1 exactly, -1
                    (``dnCol``) when knn == 0 exactly, 0 (``neCol``, neutral) otherwise, na included. 0 on bars 0-10
start_up   bool     ``Start_TrendUp`` (l.178), the bullish circle: the colour is ``upCol`` and the previous bar's
                    was not ``upCol`` or was ``neCol``, with ``aisignals`` on. False on bar 0
start_dn   bool     ``Start_TrendDn`` (l.179), the bearish circle. With the defaults it fires on bar 11 (the state
                    turns from neutral to bearish when the vote first exists, while every label is still 0)
tri_up     bool     ``TrendUp`` (l.180), the buy triangle: the direction is -1 and was +1 on the bar before, the
                    vote ``label_`` is exactly 1, and ``aisignals`` is on. False on bar 0
tri_dn     bool     ``TrendDn`` (l.181), the sell triangle: the direction is +1 and was -1 on the bar before, and
                    ``label_`` is exactly 0
=========  =======  ===================================================================================================

In general (``len`` L, ``KNN_PriceLen`` Lp, ``KNN_STLen`` Ls, n = max(k, n_)): wcv, wv, vw, atr and the bands from
bar L - 1 (lo 0.0 before it, hi and st 0.0 on bar 0 and NaN on bars 1 .. L - 2; with ``maSrc`` "EMA" wcv, wv and vw
from bar 0); dir +1 on bars 0 .. L - 1; price from bar Lp - 1; st_wma from bar L + Ls - 2 when L >= 3, from Ls - 1
when L <= 2 (st then has no na); knn from bar L + k - 2 when L >= 3 (the na of bar L - 2 bars the first k sorted
places until then), from bar k - 1 when L <= 2. With L = 1 the bands exist on bar 0, and hi(0) and st(0) are still
0.0 (neither test of l.70 holds on bar 0).

The inputs are the chart's bars, oldest first: the bid OHLC and the volume ``v`` (the centre is volume-weighted, so
``v`` is required; spec section 6: gold its tick volume, BTC the Binance volume, Exness tick volume as a
sensitivity). ``o`` is read only by the cloud (l.154), which is display only and not ported; it is accepted so that
every port of the study shares one signature. Prices and volumes must be finite (Pine's handling of an na bar is not
ported); a volume of 0 is allowed and follows the na path of the spec's step 2. The script's inputs (l.23-42):
``k`` (l.23, the number of neighbours, an integer 1-100), ``n_`` (l.24, the number of data points, 1-100; the
window is n = max(k, n_), l.25), ``knn_price_len`` (l.29, the price trend length, 2-500; its step of 10 only moves the
input's arrows), ``knn_st_len`` (l.30, the prediction trend length, 2-500), ``aisignals`` (l.31, a bool and-ed into
the four signals), ``length`` (l.37, the script's ``len``, an integer >= 1), ``factor`` (l.38, any finite number),
``ma_src`` (l.39, one of ``MA_SOURCES``), and the colours ``up_col``, ``dn_col``, ``ne_col`` (l.40-42; any values
compared by ``==``), which the signal logic reads (trap 13): only whether they are equal matters, and at the defaults
they are distinct. The display-only inputs (l.32-33 and the cloud's l.46-52) are not accepted.

What is known when (no look-ahead)
----------------------------------
Every value at bar t is computed from bars 0 .. t only, so it is known at bar t's close and never changes afterwards:
no ``request.security``, no pivots, no offsets, no ``barstate``, no ``var`` / ``varip``. The vote is "trained" on the
last n bars including bar t itself (its own label, at distance 0): self-inclusion, not look-ahead. Unlike the two
other Supertrends of the study, the flip of l.79 / l.81 compares close(t) with the bands of bar t itself, so no flip
level is known a bar ahead (spec section 5); st(t) is known at bar t's close. On TradingView's live bar the script
runs on every tick, and the line, flips, colour and signals can appear and vanish before the close; on closed bars,
all this study uses, they are final. ``tests/test_tradeiq3_ind_vst_b.py`` checks the absence of look-ahead by
truncation.

The bar loop, in the script's order (the default readings; the spec's names)
-----------------------------------------------------------------------------
1. l.56-61: cv = close x volume; Wcv = WMA_len(cv), Wv = WMA_len(volume) (two call sites); vw = Wcv / Wv.
2. l.63: A = ATR_len.
3. l.64-65: hi_raw = vw + (factor * A), lo_raw = vw - (factor * A): the product rounded first.
4. l.66-67: pLo = lo(t-1) and pHi = hi(t-1), the previous bar's FINAL bands, each 0.0 where na.
5. l.69-70: lo = lo_raw when lo_raw > pLo or close(t-1) < pLo, else pLo; hi = hi_raw when hi_raw < pHi or close(t-1) >
   pHi, else pHi (``ta.supertrend``'s band logic; every comparison with na false, close(-1) na).
6. l.72-81: dir = +1 while A(t-1) is na; else, when st(t-1) == pHi exactly (the previous line was the upper band),
   dir = -1 if close > hi else +1; else dir = +1 if close < lo else -1. Both tests read THIS bar's final bands.
7. l.83: st = lo when dir = -1, else hi.
8. l.87-88: P = WMA_Lp(close), S = WMA_Ls(st), each over a window whose any na makes it na (``pine_wma``).
9. l.90-96: for i = 0 .. n - 1, data[i] = st(t - i) (na before bar 0) and labels[i] = 1 if P(t - i) > S(t - i), else
   0 (0 before bar 0: the comparison is false).
10. l.105-137, l.142: the distances |st(t) - data[i]|; the bubble sort of l.116-125, which swaps only on a strict
    ``>`` (false with na): a STABLE sort, so equal distances keep the more recent bar first, and an na distance never
    moves and nothing passes it; then for the first k sorted places, in order, w = 1 / (d + 1e-6), ws = ws + w * label,
    tw = tw + w (both from 0.0); knn = ws / tw.
11. l.146: the colour: upCol when knn == 1, dnCol when knn == 0, neCol otherwise.
12. l.178-181: the circles (colour starts) and the triangles (a flip of dir with the bar's own vote exactly 1 / 0),
    each and-ed with ``aisignals``.

The Pine readings (each a keyword argument; the default is the script as written)
---------------------------------------------------------------------------------
``READINGS`` lists them with their values, the script's first. Numbers in brackets are the spec's traps (section 8);
"[9s]" marks a misreading of the spec's sharpness list (section 9). The alternatives exist to measure what a
misreading would change, to give the controls of the plan their line (``centre="hl2"`` is VS-H), and to check that
the reconciliation catches a misread port; none is a reading the study may choose.

1. ``centre="ratio"`` [2]. l.56-61 as written: each average finished (sum / norm) before the division. "single": one
   WMA of the close weighted by volume in a single sum, sum(w * cv) / sum(w * v) (``ma_src`` "WMA" only), equal in
   exact arithmetic and other in the last bits. "hl2": the centre is (high + low) / 2, ``ta.supertrend``'s source:
   l.63-83 are TradingView's reference ``pine_supertrend`` with the centre replaced, so this is the plan's VS-H
   pipeline, ``ta.supertrend(3, 10)`` of hl2 under the same vote. The keys wcv and wv stay the script's averages (NaN
   without ``v``); only vw changes.
2. ``nz_fallback="zero"`` [3, 4]. l.66-67's ``nz`` with one argument: an na previous band falls back to 0.0, so the
   exported warm-up is lo = 0.0, hi = 0.0 / na, st(0) = 0.0. "raw": to this bar's raw band (Kivanc's two-argument
   fallback), which is also what a port that starts the bands at na gives (trap 3): the bands and st are na on bars
   0-8 and the same from bar 9.
3. ``flip_band="current"`` [5, 9s]. l.79 / l.81 test the close against this bar's final bands. "prev": against the
   previous bar's final bands pHi / pLo (Kivanc-style).
4. ``dir_atr="prev"`` [5]. l.76 tests whether the PREVIOUS bar's ATR is na: dir = +1 through bar 9 and the first
   flip can come on bar 10. "current": whether this bar's ATR is na, so the tests start on bar 9.
5. ``wma_na="propagate"`` [6, 9s]. ``pine_wma``'s arithmetic: an na anywhere in the window makes the WMA na, so S
   starts on bar 108, and an na st inside the series (only after a window of zero volume) blanks S for the next
   ``KNN_STLen`` bars. "skip": TradingView's remark that na values are "ignored": every WMA call site averages the last
   ``length`` non-na values it has seen (na until it has seen that many; on a bar whose own value is na, the window
   of the bars before). Only S can see an na: S(107) then includes st(0) = 0.0, and an na st blanks nothing.
   "fill" (added at the reconciliation; port A's third value, PineTS's account of TradingView's native ``ta.wma``): na
   on a bar whose own value is na; otherwise the last ``length`` bars with each na replaced by the last non-na value
   before it, once ``length`` non-na values have been seen. It gives the same S(107) as "skip" and differs from it only
   after an na inside the series.
6. ``wma_weights="ref"`` [7, 9s]. ``pine_wma``'s weights (length - i) * length. "plain": weights (length - i): equal
   in exact arithmetic, other in the last bits.
7. ``self_vote=True`` [8, 9s]. l.93-94 put st(t) itself (lag 0) in the data, so the current bar always votes. False:
   the data are lags 1 .. n (a "true" prediction of bar t from earlier bars); ``nb1``-``nb3`` are then 1 .. n.
8. ``ties="recent"`` [9, 9s]. The strict ``>`` of l.118 keeps equal distances in their original order: the more
   recent bar first. "oldest": the older bar first.
9. ``sort="bubble"`` [9, 9s]. l.116-125's bubble sort. "selection": a selection sort (swap the smallest remaining
   distance into place), the textbook unstable sort: equal distances can change order.
10. ``na_dist="barrier"`` [10]. An na distance never moves and nothing passes it (no swap when either side is na).
    "last": na distances sort to the end (NumPy's way).
11. ``lab_before="zero"`` [11]. A label before bar 0 is 0 (the comparison of ``price`` with ``sT`` there is false
    with na). "na": na. It can change nothing, whatever the inputs: such a label belongs to a data value before bar
    0, which is na, so its distance is na and travels with it through the sort, and its weight 1 / (na + 1e-6)
    already makes the vote na wherever it is read (the spec's "it matters only with other inputs" does not hold).
12. ``knn_rule="exact"`` [12, 9s]. l.146 and l.180-181 test whether ``label_`` is exactly 1 / exactly 0. "half": a
    threshold, up when knn >= 0.5 and down when knn < 0.5 (na neither), in the colour and in the triangles.
13. ``lab_strict=True`` [9s]. l.95's comparison of ``price`` with ``sT`` is strict (>). False: ``>=``.
14. ``tri_vote="current"`` [16]. l.180-181 read the flip bar's own vote. "prev": the vote of the bar before.
15. ``circle_bar0=False`` [18]. On bar 0 the previous colour is na, and l.178-179's test that it differs from
    ``upCol`` is false (a comparison with na), so no circle can print there. True: ``!=`` with na is true (IEEE's
    1 != NaN), so with k = 1, whose vote exists on bar 0, a circle prints on bar 0.
16. ``dir_up=-1`` [1, 9s]. The value of the output ``dir`` when the line is up: -1, the script's (``ta.supertrend``'s
    convention, the opposite of the study's two other Supertrends). +1: the output is negated; nothing else changes.
17. ``ema_seed="first"`` (PREREG reading 15; read only with ``ma_src="EMA"``). ``pine_ema`` starts on its first value.
    "sma": na for len - 1 values, then their reference SMA (what TradingView's runtime appears to do).
18. ``loops="pine"`` (no trap; found while porting). A Pine loop from 0 to -1 with a step of 1 counts down (i = 0,
    then -1). So with k = n_ = 1 (n = 1) the bubble sort's inner loop (l.117, j from 0 to n1 - i - 2) runs j = 0 and
    l.118 reads index 1 of the one-element distances array: a runtime error on bar 0, and the script shows nothing.
    ``vst`` raises ``PineRuntimeError`` there. "up": Python's empty range, so with n = 1 nothing is sorted and the
    vote is the bar's own label (what a port that reads the loop as empty computes). With n >= 2 every loop of the
    script counts up and the two are the same.

Trap 14 (n = max(k, n_)) and trap 15 (the vote's arithmetic) leave no choice; trap 17 (the cloud) is not ported; trap
19 (the volume source) is the caller's ``v``.

What the readings change on our bars
------------------------------------
Measured on 29 Nov 2026 with this file on the study's 1H, 4H and 1D bars of both symbols, from
``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``: gold from 2016-01-03 with its tick
volume, BTC from 2018-01-01 with the Binance volume (``Context.volume``) and with its Exness tick volume, all to
2026-11-13 00:00 UTC. Values were compared on every bar; event counts are from ``dv`` only (bars that open on or after
2021-01-01 and close by 2026-11-13; PREREG 3.4). Indicator values and event counts only; no rule was run.

* No value sits on a tie the script's tests could break:
  - no close equals its bar's final band, and no previous close equals the previous band (the closest a close comes
    to a band from bar 10: 1.3e-4 USD on BTC 1H with the tick volume, 3.0e-4 USD on gold 1H);
  - price never equals sT (the closest: 1.0e-4 USD, gold 1H);
  - a mixed vote never comes within 9.0e-11 of 0 or 1 (BTC 4H; gold at least 3.5e-9), against a rounding error near
    1e-16, so knn == 1 and knn == 0 say exactly "the three labels agree".
  The 3rd and 4th distances tie (``tie``) on 56-58 % of the dv bars of every series, as the spec found on walks.
* Zero volume. Gold's and BTC's tick volumes have no 10-bar window without volume. BTC's Binance volume has three,
  all on 1H and all before dv: the runs 2018-02-08 01:00 to 2018-02-09 08:00 (32 hours, bar open times), 2018-06-26
  02:00 to 11:00 and 2019-05-15 03:00 to 12:00 (10 hours each; the last one is inside ``e1``). So vw is na on 25
  bars (909-931, 4201, 11949), and **PREREG 6.7's assertion fails on BTC 1H with the Binance volume** (the spec's
  section 6 expected no such window). The line survived each run:
  - in February 2018 it was on the lower band; the close of bar 909 was above the frozen upper band, which took its
    na raw value on bar 910 and kept it for 22 bars;
  - the lower band held, st was never na and nothing flipped;
  - on bar 932 both bands restarted from their raw values.
  BTC 4H's Binance volume has 16 bars without volume, never 10 in a row; 1D has none.
* Events on dv with the script's readings (triangles: buy + sell; the shares of the bars in each AI state):

  ==================  =====  ======  =========  ========  =======  ===================
  series              flips  a year  triangles  per flip  circles  bull / bear / neutral
  ==================  =====  ======  =========  ========  =======  ===================
  gold 1H               719   122.6    66 + 55     0.168      527  50.7 / 46.1 / 3.2 %
  gold 4H               191    32.6    17 + 18     0.183      127  51.4 / 45.7 / 2.9 %
  gold 1D                24     4.1      2 + 3     0.208       18  58.0 / 39.7 / 2.4 %
  BTC 1H, Binance       941   160.5    81 + 77     0.168      694  48.4 / 48.7 / 2.9 %
  BTC 1H, tick          923   157.4    82 + 73     0.168      690  48.2 / 48.9 / 2.9 %
  BTC 4H, Binance       247    42.1    26 + 25     0.206      157  47.8 / 49.7 / 2.5 %
  BTC 4H, tick          247    42.1    26 + 27     0.215      158  48.7 / 48.7 / 2.6 %
  BTC 1D, Binance        39     6.7      3 + 5     0.205       26  52.1 / 45.4 / 2.4 %
  BTC 1D, tick           37     6.3      3 + 3     0.162       29  52.6 / 44.6 / 2.8 %
  ==================  =====  ======  =========  ========  =======  ===================

  Every triangle is also a VS-G event (the vote includes the bar's own label): VS-G has 147 / 41 / 5 events on gold
  1H / 4H / 1D and 190 / 55 / 8 on BTC with the Binance volume. Binance against tick volume on BTC: the line
  differs on every bar; on dv 821 of the 941 / 923 flips are common on 1H, 218 of 247 / 247 on 4H and 33 of 39 / 37 on
  1D, and 130 of the 158 / 155 triangles, 43 of 51 / 53 and 6 of 8 / 6.
* The readings. None of them moves a flip of dv.
  - No value changes on any of the nine series with ``flip_band="prev"`` (no close lies between its bar's final
    band and the previous bar's), ``lab_before="na"`` (never, on any bars: trap 11), ``lab_strict=False`` (price
    never equals sT), ``circle_bar0=True`` (k = 3 has no vote on bar 0), ``ema_seed="sma"`` (the WMA centre reads no
    EMA) or ``loops="up"`` (n = 10).
  - The warm-up only, no event of dv, and every key the same from the bar given: ``nz_fallback="raw"`` (lo, hi, st of
    bars 0-8; from bar 9), ``na_dist="last"`` (nb2 and nb3 of bar 9; from bar 10), ``wma_na="skip"`` and "fill" (the
    same here, st being never na after bar 8: S(107) and the votes of bars 107-110; from bar 111),
    ``dir_atr="current"`` (a first flip on bar 9, after which the line differs
    until bar 135 at the latest; from bar 136; on BTC 1D it moves one sell triangle of 2018).
  - The last bits only, with no dir, lab, state, circle or triangle changed: ``centre="single"`` (vw on 34-37 % of the
    bars) and ``wma_weights="plain"`` (price on 72-73 %, vw on 56-74 %).
  - ``sort="selection"`` changes nb3 on 0-12 bars per series and nothing else (the neighbours it swaps had equal
    labels).
  - States and triangles move with ``ties="oldest"`` (the state on 1.1-2.2 % of the dv bars; 0-17 triangles per
    series, 8 of gold 1H's 121 and 17 of BTC 1H's 158: the tie order is load-bearing), ``knn_rule="half"`` (the
    neutral 2.4-3.2 % turn bullish or bearish; 0-35 triangles), ``self_vote=False`` (the state on 2.4-3.2 %; 0-3
    triangles) and ``tri_vote="prev"`` (0-6 triangles). ``dir_up=1`` negates dir and moves no event.
  - The plan's sensitivity inputs give other lines: the symmetric difference of the dv flip sets, as a share of the
    script's flips, is 26-92 % with ``ma_src`` "SMA", 43-75 % with "EMA", 21-83 % with "VWMA", 95-138 % with "RMA",
    and 107-213 % for VS-H (``centre="hl2"``).

Outside the contract
--------------------
``flips(r)``, ``triangles(r)`` and ``circles(r)`` are the event tables of the spec's section 9: (bar, side, st) per
flip of ``dir`` (side = the new dir, in the output's sign), per triangle (+1 buy, -1 sell) and per circle (+1 / -1).
``zero_volume_bars(v, length)`` lists the bars whose ``length``-bar window has no volume, for the plan's assertion
(PREREG 6.7: no such window on a series the rules use). ``knn_weighted`` (l.105-137) and the call sites ``Wma``,
``Sma``, ``Ema``, ``Rma``, ``Vwma``, ``VolWma`` (the "single" centre) and ``Atr`` work on their own (the tests use
them). ``READINGS``, ``DEFAULTS`` and ``MA_SOURCES`` list the accepted values.
"""

from __future__ import annotations

import math
import numbers
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

__all__ = [
    "KEYS", "FLOAT_KEYS", "INT8_KEYS", "BOOL_KEYS", "NAN", "EPS", "MA_SOURCES", "READINGS", "DEFAULTS",
    "PineRuntimeError", "is_na", "nz", "pmax", "pdiv",
    "Sma", "Ema", "Rma", "Wma", "Vwma", "VolWma", "Atr", "knn_weighted",
    "vst", "flips", "triangles", "circles", "zero_volume_bars",
]

NAN = float("nan")
EPS = 1e-6                                          # l.133: each voter's weight is 1 / (its distance + 1e-6)

KEYS = ("wcv", "wv", "vw", "atr", "lo", "hi", "dir", "st", "price", "st_wma", "lab", "knn",
        "nb1", "nb2", "nb3", "tie", "state", "start_up", "start_dn", "tri_up", "tri_dn")
FLOAT_KEYS = ("wcv", "wv", "vw", "atr", "lo", "hi", "st", "price", "st_wma", "knn")
INT8_KEYS = ("dir", "lab", "nb1", "nb2", "nb3", "state")
BOOL_KEYS = ("tie", "start_up", "start_dn", "tri_up", "tri_dn")

# l.39: the options of maSrc ("WMA" is the script's default)
MA_SOURCES = ("SMA", "EMA", "WMA", "RMA", "VWMA")

# the script's inputs (l.23-42) as this file names them
DEFAULTS: Dict[str, object] = {
    "k": 3, "n_": 10, "knn_price_len": 20, "knn_st_len": 100, "aisignals": True, "length": 10, "factor": 3.0,
    "ma_src": "WMA", "up_col": "lime", "dn_col": "red", "ne_col": "blue",
}

# keyword -> its values, the script's reading first
READINGS: Dict[str, tuple] = {
    "centre": ("ratio", "single", "hl2"),
    "nz_fallback": ("zero", "raw"),
    "flip_band": ("current", "prev"),
    "dir_atr": ("prev", "current"),
    "wma_na": ("propagate", "skip", "fill"),
    "wma_weights": ("ref", "plain"),
    "self_vote": (True, False),
    "ties": ("recent", "oldest"),
    "sort": ("bubble", "selection"),
    "na_dist": ("barrier", "last"),
    "lab_before": ("zero", "na"),
    "knn_rule": ("exact", "half"),
    "lab_strict": (True, False),
    "tri_vote": ("current", "prev"),
    "circle_bar0": (False, True),
    "dir_up": (-1, 1),
    "ema_seed": ("first", "sma"),
    "loops": ("pine", "up"),
}


class PineRuntimeError(RuntimeError):
    """A Pine runtime error: the script stops and the chart shows no value (here, an array index out of bounds)."""


# ───────────────────────────── Pine values ─────────────────────────────

def is_na(x) -> bool:
    """``na(x)``: NaN (or None, an int / colour history before bar 0) is Pine's na."""
    return x is None or x != x


def nz(x, y=0.0):
    """``nz(x, y)``: y when x is na (``nz(x)`` is ``nz(x, 0.0)`` for a float)."""
    return y if is_na(x) else x


def pmax(a, b):
    """``math.max(a, b)``: na when either is na, else one of the two operands, exactly."""
    if is_na(a) or is_na(b):
        return NAN
    return a if a >= b else b


def pdiv(a, b):
    """``a / b`` in IEEE double: na when either is na; 0 / 0 = na; x / 0 = +-inf for x != 0 (the sign of the zero
    counts). Python raises instead, so every division the script makes goes through here."""
    if is_na(a) or is_na(b):
        return NAN
    if b == 0.0:
        if a == 0.0:
            return NAN
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
    return a / b


def _back(values: List[float], i: int) -> float:
    """``x[i]`` of a series whose values (oldest first) end with the current bar's: na before its first value."""
    j = len(values) - 1 - i
    return values[j] if j >= 0 else NAN


def _pine_for(a: int, b: int) -> range:
    """``for i = a to b by 1``: both ends included; Pine counts DOWN when b < a (the sign of ``by`` is ignored), so
    ``0 to -1`` runs i = 0 and then i = -1 (reading 18, ``loops="pine"``)."""
    return range(a, b + 1) if a <= b else range(a, b - 1, -1)


def _up_for(a: int, b: int) -> range:
    """Reading 18's alternative (``loops="up"``): a loop whose end is below its start runs no iteration."""
    return range(a, b + 1)


def _out_of_bounds(err: IndexError, what: str) -> PineRuntimeError:
    """The runtime error a Pine array access past its bounds raises (``array.get`` / ``array.set``; Pine v6 counts a
    negative index from the end, as Python does, so only an index outside [-size, size) fails)."""
    return PineRuntimeError(
        f"{what}: an array index is out of bounds ({err}). With n = max(k, n_) = 1 Pine's inner sort loop (l.117, j "
        f"from 0 to n1 - i - 2 with a step of 1) counts down from 0 to -1, so l.118 reads index 1 of the one-element "
        f"distances array and the script stops on its first bar (reading 18; loops='up' reads the loop as empty)")


# ───────────────────────────── Pine call sites ─────────────────────────────
# One object per call site; each call is one execution of that call site and passes the argument's current value.

class Sma:
    """``ta.sma(x, length)``, the reference ``pine_sma``: ``sum := sum + x[i] / length`` for i = 0 (the newest value)
    .. length - 1, from 0.0; na until the call site has seen ``length`` values (an na ``x[i]`` makes the sum na)."""

    def __init__(self, length: int):
        self.n = int(length)
        self.x: List[float] = []

    def __call__(self, x: float) -> float:
        xs = self.x
        xs.append(x)
        y, m = self.n, len(xs)
        if m < y:                                       # x[i] is na before the first value: the sum is na
            return NAN
        total = 0.0
        for i in range(y):
            total = total + xs[m - 1 - i] / y
        return total


class Ema:
    """``ta.ema(x, length)``, the reference ``pine_ema``: alpha = 2 / (length + 1); ``sum := na(sum[1]) ? src :
    alpha * src + (1 - alpha) * nz(sum[1])``, so it starts on its first value (``seed="first"``, PREREG reading 15).
    ``seed="sma"``: ``na(sum[1]) ? ta.sma(src, length) : ...``, the SMA call site running only while the EMA's
    previous value is na: na for length - 1 values, then their SMA (reading 17).

    Once the average has its first value, the update reads ``sum[1]`` as it is, so a na that the arithmetic makes
    (only an overflow can: 0 x inf when length is 1, alpha = 1) is carried on, as study 1's ``tradeiq_ind.ema`` does;
    the reference's ``na(sum[1])`` would restart the average from the source there. The spec (section 3) defines the
    built-ins as study 1's verified helpers, which port A reuses (PREREG 5.6). This was the reconciliation's one
    mismatch (``tests/test_tradeiq3_ind_vst.py``); no chart value comes near an overflow."""

    def __init__(self, length: int, seed: str = "first"):
        if seed not in READINGS["ema_seed"]:
            raise ValueError(f"ema_seed: one of {READINGS['ema_seed']!r} is expected, got {seed!r}")
        self.alpha = 2 / (int(length) + 1)
        self.seed = seed
        self.sma = Sma(length)
        self.prev = NAN                                 # sum[1]
        self.started = False                            # the first value exists (the seed branch is done)

    def __call__(self, x: float) -> float:
        if not self.started:                            # na(sum[1]) before the first value: the seed branch
            v = x if self.seed == "first" else self.sma(x)
            self.started = not is_na(v)
        else:                                           # sum[1] as it is (an overflow's na is carried on)
            v = self.alpha * x + (1 - self.alpha) * self.prev
        self.prev = v
        return v


class Rma:
    """``ta.rma(x, length)``, the reference ``pine_rma``: alpha = 1 / length; ``sum := na(sum[1]) ? ta.sma(src,
    length) : alpha * src + (1 - alpha) * nz(sum[1])``. The ``ta.sma`` is a call site in the ternary's first branch: it
    runs only on the executions where ``sum[1]`` is na, which are exactly the first ``length`` (the seed). As in
    ``Ema``, a na the arithmetic makes after the seed (an overflow with length 1) is carried on, as study 1's
    ``tradeiq_ind.rma`` does, where the reference would seed the average again."""

    def __init__(self, length: int):
        self.alpha = 1 / int(length)
        self.sma = Sma(length)
        self.prev = NAN                                 # sum[1]
        self.started = False                            # the seed exists

    def __call__(self, x: float) -> float:
        if not self.started:                            # na(sum[1]) before the seed: the SMA call site runs
            v = self.sma(x)
            self.started = not is_na(v)
        else:                                           # sum[1] as it is (an overflow's na is carried on)
            v = self.alpha * x + (1 - self.alpha) * self.prev
        self.prev = v
        return v


class Wma:
    """``ta.wma(x, length)``, the reference ``pine_wma``::

        norm = 0.0
        sum = 0.0
        for i = 0 to y - 1
            weight = (y - i) * y
            norm := norm + weight
            sum := sum + x[i] * weight
        sum / norm

    i = 0 is the newest value; na until the call site has seen ``length`` values, and na whenever a value in the
    window is na (``na_mode="propagate"``, the reference's arithmetic, trap 6). ``na_mode="skip"``: the window is the
    last ``length`` NON-na values the call site has seen (TradingView's "ignored" remark, reading 5).
    ``na_mode="fill"`` (reading 5's third value, PineTS's account of the native ``ta.wma``, added at the
    reconciliation so that port A's reading of that name has a counterpart): na on an execution whose value is na;
    otherwise the window is the last ``length`` EXECUTIONS with each na replaced by the last non-na value before it,
    once the call site has seen ``length`` non-na values. ``weights="plain"`` weighs by (y - i) (reading 6)."""

    def __init__(self, length: int, weights: str = "ref", na_mode: str = "propagate"):
        if weights not in READINGS["wma_weights"]:
            raise ValueError(f"wma_weights: one of {READINGS['wma_weights']!r} is expected, got {weights!r}")
        if na_mode not in READINGS["wma_na"]:
            raise ValueError(f"wma_na: one of {READINGS['wma_na']!r} is expected, got {na_mode!r}")
        self.n = y = int(length)
        self.skip = na_mode == "skip"
        self.fill = na_mode == "fill"
        # weight = (y - i) * y, an exact integer (as a float it multiplies exactly as the int does)
        self.w = [float((y - i) if weights == "plain" else (y - i) * y) for i in range(y)]
        self.x: List[float] = []
        self.last = NAN                                 # "fill": the last non-na value seen (na before any)
        self.seen = 0                                   # "fill": the non-na values seen

    def __call__(self, x: float) -> float:
        xs = self.x
        if self.fill:
            if is_na(x):
                xs.append(self.last)                    # the na stands for the last non-na value before it
                return NAN                              # ... and an na execution gives na
            self.last = x
            self.seen += 1
            xs.append(x)
            if self.seen < self.n:
                return NAN
        elif not (self.skip and is_na(x)):
            xs.append(x)
        y, m, w = self.n, len(xs), self.w
        if m < y:                                       # x[i] is na before the first value: the sum is na
            return NAN
        norm = 0.0
        total = 0.0
        for i in range(y):
            weight = w[i]
            norm = norm + weight
            total = total + xs[m - 1 - i] * weight
        return total / norm


class Vwma:
    """``ta.vwma(x, length)``, the reference ``pine_vwma``: the SMA of x x volume over the SMA of the volume, two SMA
    call sites of its own (so the VWMA of the volume, l.61's denominator, weighs every bar by its volume squared)."""

    def __init__(self, length: int):
        self.num = Sma(length)
        self.den = Sma(length)

    def __call__(self, x: float, volume: float) -> float:
        return pdiv(self.num(x * volume), self.den(volume))


class VolWma:
    """Reading 1's "single" centre: ONE weighted average of the close weighted by volume, ``sum(w_i * cv[i]) /
    sum(w_i * v[i])`` with ``pine_wma``'s weights (or reading 6's), i = 0 the newest, both sums from 0.0; na until
    ``length`` values; 0 / 0 is na."""

    def __init__(self, length: int, weights: str = "ref"):
        self.n = int(length)
        self.plain = weights == "plain"
        self.cv: List[float] = []
        self.v: List[float] = []

    def __call__(self, cv: float, volume: float) -> float:
        self.cv.append(cv)
        self.v.append(volume)
        y, m = self.n, len(self.v)
        if m < y:
            return NAN
        num = 0.0
        den = 0.0
        for i in range(y):
            weight = (y - i) if self.plain else (y - i) * y
            num = num + self.cv[m - 1 - i] * weight
            den = den + self.v[m - 1 - i] * weight
        return pdiv(num, den)


class Atr:
    """``ta.atr(length)``, the reference ``pine_atr``: ``trueRange = na(high[1]) ? high - low : math.max(math.max(high
    - low, math.abs(high - close[1])), math.abs(low - close[1]))``; ``ta.rma(trueRange, length)``."""

    def __init__(self, length: int):
        self.rma = Rma(length)
        self.h1 = NAN                                   # the previous high
        self.c1 = NAN                                   # the previous close
        self.tr = NAN                                   # the last true range (for the tests)

    def __call__(self, high: float, low: float, close: float) -> float:
        if is_na(self.h1):
            tr = high - low
        else:
            tr = pmax(pmax(high - low, abs(high - self.c1)), abs(low - self.c1))
        self.h1, self.c1, self.tr = high, close, tr
        return self.rma(tr)


# ───────────────────────────── the kNN function (l.100-137) ─────────────────────────────

def _distance(x1: float, x2: float) -> float:
    """l.100-101: the absolute difference |x1 - x2|; na when either is na."""
    return abs(x1 - x2)


def _comparator(ties: str, na_dist: str) -> Callable[[float, int, float, int], bool]:
    """The test of l.118 (the distance at j strictly greater than the one at j + 1), under readings 8 and 10: should
    the pair (distance a, original index ia) go AFTER (distance b, index ib)? A smaller index is a more recent bar."""
    oldest = ties == "oldest"
    if na_dist == "barrier":
        if not oldest:
            return lambda a, ia, b, ib: a > b                           # the script: strict, false with na
        return lambda a, ia, b, ib: a > b or (a == b and ia < ib)

    def na_last(a, ia, b, ib):
        a_na, b_na = a != a, b != b
        if a_na or b_na:
            if a_na and b_na:
                return oldest and ia < ib
            return a_na
        return a > b or (oldest and a == b and ia < ib)
    return na_last


def knn_weighted(data: Sequence[float], labels: Sequence, k: int, x: float, *, ties: str = "recent",
                 sort: str = "bubble", na_dist: str = "barrier",
                 loops: str = "pine") -> Tuple[float, List[int], List[float]]:
    """The script's function ``knn_weighted`` (l.105-137) of the two arrays, k and the query x, statement by
    statement: the vote (``label_``), the original indices in sorted order and the sorted distances (``indices`` and
    ``distances`` after l.116-125). ``data`` and ``labels`` are the arrays of l.90-96 (index i = lag i); a label is
    0 / 1 (or NaN under ``lab_before="na"``). The keywords are readings 8, 9, 10 and 18."""
    pfor = _pine_for if loops == "pine" else _up_for
    data, labels = list(data), list(labels)
    after = _comparator(ties, na_dist)
    try:                                                                # a Pine array index past the bounds stops
        n1 = len(data)                                                  # l.106: the size of data
        distances: List[float] = [NAN] * n1                             # l.107: a float array of n1 values
        indices: List[Optional[int]] = [None] * n1                      # l.108: an int array of n1 values
        for i in pfor(0, n1 - 1):                                       # l.110
            x_i = data[i]                                               # l.111
            dist = _distance(x, x_i)                                    # l.112
            distances[i] = dist                                         # l.113
            indices[i] = i                                              # l.114
        if sort == "bubble":
            for i in pfor(0, n1 - 2):                                   # l.116
                for j in pfor(0, n1 - i - 2):                           # l.117
                    if after(distances[j], indices[j], distances[j + 1], indices[j + 1]):   # l.118
                        temp_dist = distances[j]                        # l.119
                        distances[j] = distances[j + 1]                 # l.120
                        distances[j + 1] = temp_dist                    # l.121
                        temp_index = indices[j]                         # l.123
                        indices[j] = indices[j + 1]                     # l.124
                        indices[j + 1] = temp_index                     # l.125
        else:                                                           # reading 9: a selection sort (unstable)
            for i in range(n1 - 1):
                m = i
                for j in range(i + 1, n1):
                    if after(distances[m], indices[m], distances[j], indices[j]):
                        m = j
                if m != i:
                    distances[i], distances[m] = distances[m], distances[i]
                    indices[i], indices[m] = indices[m], indices[i]
        weighted_sum = 0.0                                              # l.127
        total_weight = 0.0                                              # l.128
        for i in pfor(0, k - 1):                                        # l.130
            index = indices[i]                                          # l.131
            label_i = labels[index]                                     # l.132
            weight_i = pdiv(1, distances[i] + EPS)                      # l.133
            weighted_sum = weighted_sum + weight_i * label_i            # l.134
            total_weight = total_weight + weight_i                      # l.135
    except IndexError as e:
        raise _out_of_bounds(e, "knn_weighted (l.105-137)") from None
    return pdiv(weighted_sum, total_weight), indices, distances         # l.137


# ───────────────────────────── argument checks ─────────────────────────────

def _int_input(x, name: str, lo: int, hi: Optional[int] = None) -> int:
    """An ``input.int`` value: an integer (an integral float is accepted) inside the input's [minval, maxval]. A real
    number (``numbers.Real``: ints, floats, numpy scalars, fractions), never a bool or a string (the reconciliation
    found that ``float("3")`` let a string through; port A refuses it too)."""
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, numbers.Real):
        raise ValueError(f"{name}: an integer is expected, got {x!r}")
    try:
        f = float(x)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"{name}: an integer is expected, got {x!r}") from None
    if not (math.isfinite(f) and f == math.floor(f)):
        raise ValueError(f"{name}: an integer is expected, got {x!r}")
    if f < lo or (hi is not None and f > hi):
        rng = f">= {lo}" if hi is None else f"in {lo} .. {hi}"
        raise ValueError(f"{name}: the script's input range is {rng}, got {x!r}")
    return int(f)


def _reading(name: str, value):
    allowed = READINGS[name]
    for a in allowed:
        if type(a) is bool:
            if isinstance(value, (bool, np.bool_)) and bool(value) == a:
                return a
        elif not isinstance(value, (bool, np.bool_)) and type(value) in (type(a), np.int64, np.int32) \
                and value == a:
            return a
    raise ValueError(f"{name}: one of {allowed!r} is expected, got {value!r}")


def _series(x, name: str, n: Optional[int]) -> List[float]:
    a = np.asarray(x, dtype=np.float64)
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D array is expected, got shape {a.shape}")
    if n is not None and a.size != n:
        raise ValueError(f"o, h, l, c, v: equal lengths are expected ({name} has {a.size}, c has {n})")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name}: every value must be finite (Pine's handling of an na bar is not ported)")
    return a.tolist()


# ───────────────────────────── the script ─────────────────────────────

def vst(o, h, l, c, v=None, *, k=3, n_=10, knn_price_len=20, knn_st_len=100, aisignals=True, length=10,
        factor=3.0, ma_src="WMA", up_col="lime", dn_col="red", ne_col="blue",
        centre="ratio", nz_fallback="zero", flip_band="current", dir_atr="prev", wma_na="propagate",
        wma_weights="ref", self_vote=True, ties="recent", sort="bubble", na_dist="barrier", lab_before="zero",
        knn_rule="exact", lab_strict=True, tri_vote="current", circle_bar0=False, dir_up=-1, ema_seed="first",
        loops="pine") -> Dict[str, np.ndarray]:
    """
    Zeiierman's Volume SuperTrend AI on the bars (o, h, l, c) with volume ``v``, oldest first: the contract of the
    module docstring, a dict with the keys ``KEYS``, every array of len(c). ``k`` .. ``ne_col`` are the script's
    inputs (l.23-42); the keywords from ``centre`` on are the readings of ``READINGS`` (the defaults are the script as
    written). Each statement cites the Pine line it transcribes. Raises ``PineRuntimeError`` where the script stops
    (k = n_ = 1 under ``loops="pine"``, reading 18).
    """
    # ── inputs (l.23-42) ──
    k = _int_input(k, "k", 1, 100)                                      # l.23
    n_ = _int_input(n_, "n_", 1, 100)                                   # l.24
    n = max(k, n_)                                                      # l.25: the vote's window, max(k, n_)
    knn_price_len = _int_input(knn_price_len, "knn_price_len", 2, 500)  # l.29
    knn_st_len = _int_input(knn_st_len, "knn_st_len", 2, 500)           # l.30
    if not isinstance(aisignals, (bool, np.bool_)):                     # l.31
        raise ValueError(f"aisignals: a bool is expected, got {aisignals!r}")
    aisignals = bool(aisignals)
    length = _int_input(length, "length", 1)                            # l.37  len
    if isinstance(factor, (bool, np.bool_)) or not isinstance(factor, numbers.Real) \
            or not math.isfinite(float(factor)):
        raise ValueError(f"factor: a finite number is expected, got {factor!r}")
    factor = float(factor)                                              # l.38
    if ma_src not in MA_SOURCES:                                        # l.39
        raise ValueError(f"ma_src: one of {MA_SOURCES!r} is expected, got {ma_src!r}")
    for name, col in (("up_col", up_col), ("dn_col", dn_col), ("ne_col", ne_col)):   # l.40-42
        if col is None:
            raise ValueError(f"{name}: a colour is expected (any value compared by ==), got None")
    centre = _reading("centre", centre)
    nz_fallback = _reading("nz_fallback", nz_fallback)
    flip_band = _reading("flip_band", flip_band)
    dir_atr = _reading("dir_atr", dir_atr)
    wma_na = _reading("wma_na", wma_na)
    wma_weights = _reading("wma_weights", wma_weights)
    self_vote = _reading("self_vote", self_vote)
    ties = _reading("ties", ties)
    sort = _reading("sort", sort)
    na_dist = _reading("na_dist", na_dist)
    lab_before = _reading("lab_before", lab_before)
    knn_rule = _reading("knn_rule", knn_rule)
    lab_strict = _reading("lab_strict", lab_strict)
    tri_vote = _reading("tri_vote", tri_vote)
    circle_bar0 = _reading("circle_bar0", circle_bar0)
    dir_up = _reading("dir_up", dir_up)
    ema_seed = _reading("ema_seed", ema_seed)
    loops = _reading("loops", loops)
    if centre == "single" and ma_src != "WMA":
        raise ValueError("centre='single' is the single-sum reading of the WMA centre: ma_src must be 'WMA'")

    # ── the bars ──
    C = _series(c, "c", None)
    N = len(C)
    _series(o, "o", N)                                                  # read only by the cloud (l.154)
    H = _series(h, "h", N)
    L = _series(l, "l", N)
    if v is None:
        if centre != "hl2":
            raise ValueError("v: the centre is volume-weighted (l.56-61), so the volume is required "
                             "(only centre='hl2', the VS-H control, reads no volume)")
        V = None
    else:
        V = _series(v, "v", N)

    # ── the call sites ──
    if ma_src == "SMA":                                                 # l.57
        num_site, den_site = Sma(length), Sma(length)
    elif ma_src == "EMA":                                               # l.58
        num_site, den_site = Ema(length, ema_seed), Ema(length, ema_seed)
    elif ma_src == "WMA":                                               # l.59
        num_site, den_site = Wma(length, wma_weights, wma_na), Wma(length, wma_weights, wma_na)
    elif ma_src == "RMA":                                               # l.60
        num_site, den_site = Rma(length), Rma(length)
    else:                                                               # l.61
        num_site, den_site = Vwma(length), Vwma(length)
    single_site = VolWma(length, wma_weights) if centre == "single" else None
    atr_site = Atr(length)                                              # l.63
    price_site = Wma(knn_price_len, wma_weights, wma_na)                # l.87
    st_site = Wma(knn_st_len, wma_weights, wma_na)                      # l.88
    pfor = _pine_for if loops == "pine" else _up_for
    up_vote = (lambda x: x == 1) if knn_rule == "exact" else (lambda x: x >= 0.5)     # l.146, l.180
    dn_vote = (lambda x: x == 0) if knn_rule == "exact" else (lambda x: x < 0.5)      # l.146, l.181

    def col_eq(a, b) -> bool:                                           # a colour ==: false with na
        return False if (a is None or b is None) else a == b

    def col_ne(a, b) -> bool:                                           # a colour !=: false with na (reading 15)
        return circle_bar0 if (a is None or b is None) else a != b

    out = {key: np.full(N, np.nan) for key in FLOAT_KEYS}
    for key in INT8_KEYS:
        out[key] = np.zeros(N, dtype=np.int8)
    for key in BOOL_KEYS:
        out[key] = np.zeros(N, dtype=bool)

    st_hist: List[float] = []                                           # superTrend, every bar's final value
    price_hist: List[float] = []                                        # price
    sT_hist: List[float] = []                                           # sT
    lower_1 = NAN                                                       # the previous bar's final lowerBand
    upper_1 = NAN                                                       # the previous bar's final upperBand
    close_1 = NAN                                                       # the previous close
    atr_1 = NAN                                                         # the previous bar's ATR
    st_1 = NAN                                                          # the previous bar's superTrend
    dir_1: Optional[int] = None                                         # the previous bar's direction
    col_1 = None                                                        # the previous bar's col
    knn_1 = NAN                                                         # the previous bar's label_ (reading 14 only)

    for t in range(N):
        high, low, close = H[t], L[t], C[t]
        # l.56-61: the centre, the maSrc average of close x volume over that of the volume
        if V is not None:
            volume = V[t]
            cv = close * volume
            if ma_src == "VWMA":
                num, den = num_site(cv, volume), den_site(volume, volume)
            else:
                num, den = num_site(cv), den_site(volume)
            vwma = pdiv(num, den)
        else:
            volume = cv = num = den = vwma = NAN
        if centre == "single":                                          # reading 1
            vwma = single_site(cv, volume)
        elif centre == "hl2":                                           # reading 1: ta.supertrend's hl2
            vwma = (high + low) / 2
        atr = atr_site(high, low, close)                                # l.63: the ATR over len bars
        upper_band = vwma + factor * atr                                # l.64
        lower_band = vwma - factor * atr                                # l.65
        if nz_fallback == "zero":
            prev_lower = nz(lower_1)                                    # l.66: previous final lower band, or 0.0
            prev_upper = nz(upper_1)                                    # l.67: the same for the upper band
        else:                                                           # reading 2: this bar's raw band
            prev_lower = nz(lower_1, lower_band)
            prev_upper = nz(upper_1, upper_band)
        lower_band = lower_band if (lower_band > prev_lower or close_1 < prev_lower) else prev_lower   # l.69
        upper_band = upper_band if (upper_band < prev_upper or close_1 > prev_upper) else prev_upper   # l.70
        prev_super_trend = st_1                                         # l.74: the previous bar's line
        atr_test = atr_1 if dir_atr == "prev" else atr                  # reading 4
        if is_na(atr_test):                                             # l.76: the previous bar's ATR is na
            direction = 1                                               # l.77
        elif prev_super_trend == prev_upper:                            # l.78
            ub = upper_band if flip_band == "current" else prev_upper   # reading 3
            direction = -1 if close > ub else 1                         # l.79
        else:
            lb = lower_band if flip_band == "current" else prev_lower
            direction = 1 if close < lb else -1                         # l.81
        super_trend = lower_band if direction == -1 else upper_band     # l.83

        price = price_site(close)                                       # l.87: the close's WMA over KNN_PriceLen bars
        s_t = st_site(super_trend)                                      # l.88: the line's WMA over KNN_STLen bars
        st_hist.append(super_trend)
        price_hist.append(price)
        sT_hist.append(s_t)

        data: List[float] = [NAN] * n                                   # l.90: a float array of n values
        labels: List = [None] * n                                       # l.91: an int array of n values
        for i in pfor(0, n - 1):                                        # l.93
            lag = i if self_vote else i + 1                             # reading 7
            data[i] = _back(st_hist, lag)                               # l.94: the line i bars back
            if lab_before == "na" and lag > t:                          # reading 11
                label_i = NAN
            else:
                p_i, s_i = _back(price_hist, lag), _back(sT_hist, lag)
                label_i = 1 if ((p_i > s_i) if lab_strict else (p_i >= s_i)) else 0   # l.95
            labels[i] = label_i                                         # l.96
        current_super_trend = super_trend                               # l.141
        label_, indices, distances = knn_weighted(data, labels, k, current_super_trend,   # l.142
                                                  ties=ties, sort=sort, na_dist=na_dist, loops=loops)
        tie = k < n and distances[k - 1] == distances[k]                # false with na (a comparison)

        # l.146: upCol where label_ is exactly 1, else dnCol where it is exactly 0, else neCol
        if up_vote(label_):
            col, state = up_col, 1
        elif dn_vote(label_):
            col, state = dn_col, -1
        else:
            col, state = ne_col, 0
        # l.178-181
        start_trend_up = col_eq(col, up_col) and (col_ne(col_1, up_col) or col_eq(col_1, ne_col)) and aisignals
        start_trend_dn = col_eq(col, dn_col) and (col_ne(col_1, dn_col) or col_eq(col_1, ne_col)) and aisignals
        vote = label_ if tri_vote == "current" else knn_1               # reading 14
        trend_up = direction == -1 and dir_1 == 1 and up_vote(vote) and aisignals
        trend_dn = direction == 1 and dir_1 == -1 and dn_vote(vote) and aisignals

        out["wcv"][t] = num
        out["wv"][t] = den
        out["vw"][t] = vwma
        out["atr"][t] = atr
        out["lo"][t] = lower_band
        out["hi"][t] = upper_band
        out["st"][t] = super_trend
        out["price"][t] = price
        out["st_wma"][t] = s_t
        out["knn"][t] = label_
        out["dir"][t] = direction if dir_up == -1 else -direction       # reading 16
        out["lab"][t] = 1 if ((price > s_t) if lab_strict else (price >= s_t)) else 0   # l.95 with i = 0
        for pos, key in enumerate(("nb1", "nb2", "nb3")):
            out[key][t] = (indices[pos] if self_vote else indices[pos] + 1) if pos < n else -1
        out["tie"][t] = tie
        out["state"][t] = state
        out["start_up"][t] = start_trend_up
        out["start_dn"][t] = start_trend_dn
        out["tri_up"][t] = trend_up
        out["tri_dn"][t] = trend_dn

        lower_1, upper_1, close_1, atr_1 = lower_band, upper_band, close, atr
        st_1, dir_1, col_1, knn_1 = super_trend, direction, col, label_
    return {key: out[key] for key in KEYS}


# ───────────────────────────── outside the contract ─────────────────────────────

def flips(r: Dict[str, np.ndarray]) -> List[Tuple[int, int, float]]:
    """The flips of the line: (bar, the new dir in the output's sign, st) for every bar t >= 1 whose dir differs
    from bar t - 1's."""
    d = r["dir"]
    return [(t, int(d[t]), float(r["st"][t])) for t in range(1, d.size) if d[t] != d[t - 1]]


def triangles(r: Dict[str, np.ndarray]) -> List[Tuple[int, int, float]]:
    """The triangles: (bar, +1 for a buy ``tri_up`` / -1 for a sell ``tri_dn``, st), drawn at st on the flip bar."""
    up, dn = r["tri_up"], r["tri_dn"]
    return [(t, 1 if up[t] else -1, float(r["st"][t])) for t in range(up.size) if up[t] or dn[t]]


def circles(r: Dict[str, np.ndarray]) -> List[Tuple[int, int]]:
    """The circles (the colour turning fully bullish / bearish): (bar, +1 / -1)."""
    up, dn = r["start_up"], r["start_dn"]
    return [(t, 1 if up[t] else -1) for t in range(up.size) if up[t] or dn[t]]


def zero_volume_bars(v, length: int = 10) -> List[int]:
    """The bars t >= length - 1 whose window of ``length`` bars (t - length + 1 .. t) has no volume at all: there
    the centre is 0 / 0 = na (spec step 2). PREREG 6.7 asserts that a series the rules use has none."""
    vol = _series(v, "v", None)
    n = _int_input(length, "length", 1)
    out: List[int] = []
    run = 0
    for t, x in enumerate(vol):
        run = run + 1 if x == 0.0 else 0
        if run >= n:
            out.append(t)
    return out
