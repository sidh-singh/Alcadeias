"""
The oracle of ``backtesting/research/tradeiq3_ind_st.py``: PORT B of "Supertrend" (KivancOzbilgic, Pine v4), the
baseline script of TradeIQ study 4 (video 3, the Supertrend family). The specification is
``backtest_results/tradeiq_supertrend/survey/spec_st.md``; the plan will be ``backtest_results/tradeiq_supertrend/
PREREG.md``.

What this is
------------
A literal, bar-by-bar transcription of the script's logic in plain Python (the standard library and ``math``; numpy
only to take the inputs and to return the outputs), written to be obviously correct rather than fast. It was written
from the script and the specification only, without seeing port A. Line numbers ``l.N`` are those of the plain-text
copy ``textutil -convert txt -stdout "Supertrend Indicator.rtf"`` of the owner's folder (37 lines, sha256 of the RTF
678895e8...f938; third-party code: it is cited, never copied). Fourteen lines compute (l.10-20, 22, 26, 36); the
rest are inputs (l.4-9), plots, fills and alerts (l.21, 23-25, 27-35, 37), which draw or notify only.

The file also holds port B of TradingView's built-in ``ta.supertrend``, the ST-PINE control of PREREG 6.1:
``pine_supertrend`` and its call site ``Supertrend`` (the section "ta.supertrend" below).

How the transcription works. Pine runs the script once per bar, oldest bar first. The script declares no ``var``:
every variable is computed anew on each bar, and state crosses bars only through ``x[1]``, the value ``x`` ENDED the
previous bar with, after every ``:=`` of that bar. Here each such history is one Python variable, set at the end of
the bar (``up_1`` holds the previous bar's ``up``, ``trend_1`` its ``trend``, and so on). The Pine call sites that
keep state are objects, called once per EXECUTION of that call site, where the script executes it:

* ``Sma`` for the moving average of l.10. It is at the top level, so it runs on every bar.
* ``Atr`` for the ATR call of l.11. It sits in the true branch of a ternary whose test is the input ``changeATR``.
  An input is constant, so the call runs on every bar (``change_atr`` true, the default) or on none (false; the
  script's ``atr`` is then ``atr2``, and nothing else reads the call).
* ``Rma`` inside ``Atr``, and the ``Sma`` inside ``Rma``'s na branch, which runs only on the executions where the
  RMA's previous value is na: the first ``periods`` bars, which are exactly the values its seed needs.

The arithmetic of each built-in follows TradingView's published reference code (``pine_sma``, ``pine_rma``,
``pine_atr``) in its order of operations, in IEEE double: Python floats, every operation rounded once, no fused
multiply-add, no fast-math.

Pine value rules used throughout (the spec's section 3): na is NaN, and ``None`` for the trend before bar 0; arithmetic
with na gives na; v4's ``max`` / ``min`` with an na argument give na, and otherwise the greater / smaller operand,
with -0.0 below +0.0 so that the order of the operands never matters (``pmax``, ``pmin``); a comparison with na is
false, so a ternary on such a test takes its else branch (Python's float comparisons with NaN are false as well, and
``!=`` is never applied to an na here); ``nz(x, y)`` is y when x is na.

The contract (identical in both ports, compared key by key)
-----------------------------------------------------------
``st(o, h, l, c, v=None, *, periods=10, src="hl2", multiplier=3.0, change_atr=True, **readings)`` returns a dict
with exactly the keys ``KEYS``, in that order, each an array of len(c) values, one per bar, bar 0 = the first bar
given, each the value at that bar's close. The names, order and dtypes of ``KEYS`` were aligned with the contract in
port A's module docstring (its code was not read):

==========  =======  ===================================================================================================
key         dtype    value at bar t (the script's names; first value with the defaults, bars counted from 0)
==========  =======  ===================================================================================================
atr2        float64  the script's ``atr2`` (l.10): the SMA over 10 bars of v4's built-in variable ``tr``, which is
                     ``tr(false)``, na on bar 0. Computed on every bar, whatever ``change_atr``. NaN before bar 10
atr         float64  the script's ``atr`` (l.11), the ATR the bands use. With ``change_atr`` true: the ATR of l.11,
                     a Wilder RMA of the true range ``tr(true)`` seeded with the SMA of its first 10 values. NaN
                     before bar 9. With ``change_atr`` false it is ``atr2`` (NaN before bar 10)
up          float64  the lower band U(t): the script's ``up`` at the end of the bar, after the ratchet of l.14. NaN
                     before bar 9
dn          float64  the upper band D(t): the script's ``dn`` after the ratchet of l.17. NaN before bar 9
up1         float64  the script's ``up1`` (l.13), the level a close below which turns an up trend down (l.20): U(t-1),
                     or this bar's raw lower band on the first band bar. So from bar 10 on it is known at the close
                     of bar t - 1. NaN before bar 9; 0.0 on bars 0-9 under ``nz_fallback="zero"``
dn1         float64  the script's ``dn1`` (l.16), the mirror: the level a close above which turns a down trend up
trend       int8     the script's ``trend`` after l.20: +1 = up (the line under price), -1 = down. +1 from bar 0
                     (l.18-19); never na. It cannot change before the first band bar (bar 9)
line        float64  the Supertrend line the script plots (l.21, l.25): ``up`` where ``trend`` is the up value,
                     else ``dn``. NaN before bar 9
buy         bool     ``buySignal`` (l.22): the trend is up on this bar and was down on the bar before. False on bar 0
sell        bool     ``sellSignal`` (l.26): the mirror. False on bar 0
change      bool     ``changeCond`` (l.36): the trend differs from the bar before's. False on bar 0 (a comparison
                     with na)
==========  =======  ===================================================================================================

In general (any ``periods`` P): ``atr``, ``up``, ``dn``, ``up1``, ``dn1`` and ``line`` from bar P - 1, ``atr2``
from bar P (and the bands from bar P when ``change_atr`` is false), the events from bar P - 1 at the earliest. With
P = 1 the bands exist on bar 0, and the trend can turn down on bar 0 itself (a close below its own raw lower band),
with no event on that bar.

The inputs are the chart's bars, oldest first, the bid OHLC. ``o`` is read only by the sources "open" and "ohlc4";
``v`` (volume) is accepted so that every port of the study shares one signature, and never read (the script reads no
volume). Prices must be finite (Pine's handling of an na bar is not ported). The script's inputs (l.4-7):
``periods`` (l.4, an integer >= 1), ``src`` (l.5, one of ``SOURCES``; "hl2" = (high + low) / 2), ``multiplier``
(l.6, any finite number), ``change_atr`` (l.7, a bool: true = the RMA ATR, false = the SMA of l.10; the input's label
reads the other way round). The two other inputs (l.8-9) and ``study()``'s ``format`` / ``precision`` (l.2) are
display only and not accepted. ``resolution=""`` (l.2) is the chart's own timeframe: the bars given.

What is known when (no look-ahead)
----------------------------------
Every value at bar t is computed from bars 0 .. t only, so it is known at bar t's close and never changes afterwards:
no ``security`` call (``resolution`` is empty), no pivots, no offsets, no ``barstate``, no ``var`` / ``varip``. On
TradingView's live bar the script runs on every tick and a flip can appear and vanish before the close; on closed
bars, all this study uses, it is final. The level the close of bar t + 1 is tested against in l.20 (``up1`` /
``dn1`` of bar t + 1) is ``up`` / ``dn`` of bar t once bar t has a band, so it is known one bar ahead (spec section
5). ``tests/test_tradeiq3_ind_st_b.py`` checks the absence of look-ahead by truncation.

The bar loop, in the script's order (the default readings; U, D, T as in the spec)
----------------------------------------------------------------------------------
1. l.5: s(t) = (H(t) + L(t)) / 2 with the default source.
2. l.10: atr2(t) = the reference SMA of ``tr(false)``: TR(t) = max(max(H - L, |H - C(t-1)|), |L - C(t-1)|), na on
   bar 0 (C(-1) is na, and v4's max of na is na). The SMA adds TR(t - i) / P for i = 0 (this bar) .. P - 1, so the
   first full window is bars 1 .. P.
3. l.11: atr(t) = the ATR call when ``change_atr``, else atr2(t). The call's true range is ``tr(true)``: H(0) - L(0)
   on bar 0 (high[1] is na there), the formula of step 2 afterwards; its RMA has alpha = 1 / P, (1 - alpha) taken as
   1.0 - alpha, the update alpha * TR + (1 - alpha) * A(t-1), and the seed on bar P - 1: the reference SMA of TR(0 ..
   P - 1), newest first.
4. l.12-14, the lower band: raw_up = s - (M * atr) (the product rounded first); up1 = U(t-1), the previous bar's
   FINAL band, or this bar's raw_up when U(t-1) is na; U(t) = max(raw_up, up1) when C(t-1) > up1 (strict; false on
   bar 0, where C(-1) is na), else raw_up.
5. l.15-17, the upper band, the mirror: raw_dn = s + (M * atr); dn1 = D(t-1) or raw_dn; D(t) = min(raw_dn, dn1) when
   C(t-1) < dn1, else raw_dn.
6. l.18-20, the trend: T starts each bar at T(t-1), at +1 on bar 0; then it turns up when it was down and C(t) > dn1,
   turns down when it was up and C(t) < up1, else stays. Both tests are strict and read the PREVIOUS bar's final
   bands (up1, dn1), not U(t) / D(t).
7. l.21-26, l.36: the line (U(t) when up, else D(t)), the buy and sell events and the change.

Both bands run on every bar whatever the trend, and nothing resets at a flip: a flip only switches which band is
plotted. No line of the script reads the trend before l.20.

The Pine readings (each a keyword argument; the default is the script as written)
---------------------------------------------------------------------------------
``READINGS`` lists them with their values, the script's first. Numbers in brackets are the spec's traps (section 8).
The alternatives exist to measure what a misreading would change, and to check that the reconciliation catches a
misread port; none is a reading the study may choose.

1. ``sma_tr="var"`` [1]. l.10 averages v4's built-in VARIABLE ``tr``, which is ``tr(false)``: na on bar 0, so atr2
   starts on bar P. "true": ``tr(true)``, H - L on bar 0, so atr2 starts on bar P - 1 with bar 0's range in it.
2. ``atr_ma="rma"`` [2]. The ATR of l.11 is Wilder's RMA seeded with the SMA of the first P true ranges
   (``pine_atr`` / ``pine_rma``). "sma": the reference SMA of ``tr(true)`` (first value on bar P - 1); "ema": the
   reference ``pine_ema`` of ``tr(true)``, alpha = 2 / (P + 1), seeded with its first value (so from bar 0).
3. ``trend_up=1`` [3]. The value of the output ``trend`` in an uptrend: +1, the script's (l.20; the line is under
   price). -1 is the convention of ``ta.supertrend`` and of the Volume SuperTrend AI: the output is negated, nothing
   else changes.
4. ``flip_band="prev"`` [4a]. l.20 compares the close with up1 / dn1, the previous bar's final bands. "current": with
   U(t) / D(t) of this bar, already ratcheted (what ``ta.supertrend`` does).
5. ``prev_band="final"`` [5]. The previous ``up`` / ``dn`` that l.13 / l.16 read is the band the previous bar ENDED
   with, after its ratchet (Pine's history of a variable is its final value). "raw": the previous bar's raw band of
   l.12 / l.15.
6. ``nz_fallback="raw"`` [6, 4c]. When the previous band is na, l.13 / l.16 fall back to this bar's raw band. "zero":
   to 0 (``ta.supertrend``'s ``nz`` with one argument): on the first band bar the tests become C > 0 / C < 0, so no
   flip is possible there, where the script turns down when the close is below the bar's own raw lower band (which
   needs a range above 2 M ATR: 6 ATR at the defaults).
7. ``ratchet_strict=True`` [4b, 7]. l.14 / l.17 hold the band only on a strict C(t-1) > up1 / C(t-1) < dn1: a
   previous close exactly on the band resets it to its raw value. False: >= / <= (``ta.supertrend`` keeps the band).
8. ``flip_strict=True`` [7]. l.20's tests are strict: a close exactly on the band does not flip. False: >= / <=.
9. ``trend_start=1`` [8]. l.18-19: the trend is +1 on bar 0 (``nz`` of the na history gives the l.18 value). -1:
   it starts down, which can add a first flip in the warm-up.
10. ``bands="both"`` [9]. Both bands are updated on every bar, whatever the trend, and nothing resets at a flip.
    "active": a band ratchets only while it was the plotted one on the bar before (the lower band while T(t-1) is
    up, the upper while it is down) and is its raw value otherwise. "reset": both bands run, but on a flip bar the
    band that becomes the line restarts from this bar's raw value. Both are porting mistakes, made concrete here.
11. ``fused=False`` [10]. l.12 / l.15 round M * atr, then the sum: two roundings. True: one rounding (an FMA,
    computed exactly with ``fractions.Fraction`` and rounded once to the nearest double, ties to even).
12. ``precision=None`` [11]. ``precision=2`` in ``study()`` (l.2) only formats the status line: nothing is rounded. An
    integer k rounds the raw bands of l.12 / l.15 to k decimals (Python's ``round``: the exact binary value to the
    nearest, ties to even), as a port that took the display setting for a calculation would.
13. ``change_bar0=False`` [13]. On bar 0 the history of the trend is na, and l.36's comparison with na is false (as
    are l.22 / l.26's). True: ``change`` is true on bar 0, what IEEE's 1 != NaN gives a numpy port.

Trap 12 (v4's ``max`` / ``min`` return one of their operands exactly) leaves no choice: ``pmax`` / ``pmin`` return an
operand, so every band value is exactly one of the raw bands of the bars since its last reset. Which operand, when
the two are equal, matters only for the sign of a zero. "The greatest of" does not depend on the order, so of +0.0 and
-0.0 ``pmax`` gives +0.0 and ``pmin`` -0.0 whatever the order: IEEE 754-2019 ``maximum`` / ``minimum``, which is what
JavaScript's and Java's ``Math.max`` / ``Math.min`` do (the reconciliation, below).

With the other readings at their defaults, the flip test of bar t reads only the line of bar t - 1 (``up1`` when the
trend was up, ``dn1`` when it was down, the raw band of bar t before the first band value). So the two ``bands``
alternatives give the same line, trend and events on any bars. They differ only in the band that is not plotted.
What they change against the script is the line on a flip bar: the script carries the newly plotted band's ratchet
over from the other trend, and they restart it from the raw value.

What the readings change on our bars
------------------------------------
Measured on 28 Nov 2026 with this file on the study's 1H, 4H and 1D bars of both symbols, from
``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``: gold from 2016-01-03 and BTC from
2018-01-01, both to 2026-11-13 00:00 UTC. These are indicator values and event counts only; no rule was run. A
"flip" is a buy or sell bar. A flip "moves" when the other reading does not have it on the same bar and side.

* The script's flips: gold 1H 1,577, 4H 439, 1D 69; BTC 1H 1,667, 4H 441, 1D 77.
  - Per year from 2021-01-01: gold 146.5 (1H), 40.8 (4H) and 6.7 (1D); BTC 195.9, 50.3 and 9.4. On 4H that is about
    one a week, as the video says.
  - From 2021-01-01 too: the median gap between two flips is 26-38 bars, and 13-17 % of flips reverse within 12
    bars.
* No close is ever exactly on the level it is tested against, nor is a previous close exactly on its band. So
  readings 7 and 8 change nothing.
  - The closest a close comes to either band of the bar before (the levels l.20 can test) is 6.8e-5 USD (gold 1H),
    or 2.2e-5 ATR. That is millions of times the rounding of any order of operations.
  - Reading 11 (fused) changes the last bits of 68-1,150 line values per series, and no flip.
* Readings 4 (the current band) and 6 (the zero fallback) change no flip and no band on any series either. The zero
  fallback changes only ``up1`` / ``dn1`` on bars 0-9, where they become 0.
  - Readings 4, 6 and 7 are three of the differences of ``ta.supertrend`` that trap 4 lists. Taken together with
    reading 9 (start down), they move exactly one flip per series: the first one (January 2016 / January-February
    2018). Every later flip is the same.
  - ``ta.supertrend`` itself is not transcribed here. It also skips its tests on its first ATR bar, and it reads its
    previous state from a comparison of two bands.
* Reading 5 ("raw" previous band) leaves 6-18 % as many flips, and 90-97 % of the script's flips are missing.
* Reading 2 (an SMA or an EMA instead of the RMA) moves 20-44 % of the flips.
* Reading 10 ("active" or "reset") moves 0-14 flips per series, at most 1.3 %.
* Reading 12 (2 decimals) moves 2 flips of gold 1H by one or two bars, on 2018-01-09 and 2020-11-12 (both before
  2021), and none elsewhere.
* Reading 1 changes ``atr2`` on bar 9 only. With ``change_atr`` false it changes the line on bars 9-13 only, and no
  flip.
* Readings 3 and 13 change no flip by construction. Reading 9 moves the first flip only (above).
* The third opinion is ``external._supertrend`` with ``external.wilder_atr`` (spec section 9). It has the same flip
  bars as this file on all six series, and fed this file's ATR it has the same trend from bar 9 on.

Outside the contract
--------------------
``flips(r)`` is the event table of the spec's section 9: (bar, side, level) per buy (+1, at ``up``) or sell (-1, at
``dn``) bar. ``READINGS`` and ``SOURCES`` list the accepted values. ``Sma``, ``Rma``, ``Ema`` and ``Atr`` are the call
sites, usable on their own (the tests do).

ta.supertrend: the ST-PINE control (PREREG 6.1)
-----------------------------------------------
Added on 29 Nov 2026, after the plan's freeze, from TradingView's reference manual and the specs (port A was not
read). ``pine_supertrend(o, h, l, c, *, factor=3.0, atr_period=10)`` is the built-in ``ta.supertrend(factor,
atrPeriod)`` on hl2 as the manual defines it: the manual's entry gives a Pine version of the function and plots it
beside the built-in. ``Supertrend`` is that call site, and the ``Atr`` above is the call site of its ``ta.atr``
(with its ``Rma`` and the ``Sma`` of the seed). It is a different algorithm from the script's (spec trap 4,
``porting/st.md`` section 6), so ``st`` is not reused: only the ATR's call sites are shared. The manual's code is not
in the owner's folder, but the Volume SuperTrend AI script restates the same logic around another centre: l.63-83 of
the plain-text copy (``textutil -convert txt``) of ``Volume SuperTrend AI Indicator.rtf``, sha256 185e1ea6...9e6c,
which ``survey/spec_vstai.md`` describes in section 4, steps 3-8. The transcription was checked against those lines,
one by one. "VST l.N" below cites them; neither text is copied here.

The bar loop. P = atr_period and f = factor; lo and hi are the lower and upper bands, ST the line, and dir
TradingView's direction (+1 down, -1 up):

1. VST l.63: A(t) = the ATR call, ``pine_atr``: Wilder's RMA of ``tr(true)`` (H(0) - L(0) on bar 0), seeded on bar
   P - 1 with the reference SMA of the first P true ranges. These are the same call sites as the script's l.11.
2. VST l.64-65: the raw bands are hl2 + (f * A) and hl2 - (f * A), with hl2 = (H + L) / 2 and the product rounded
   first. They are na while A is.
3. VST l.66-67: pLo(t) = lo(t - 1), the band the previous bar ENDED with, or 0.0 when that is na (``nz`` with one
   argument: on bar 0, and wherever the band is na). pHi(t) is the same for hi.
4. VST l.69-70, the ratchet. lo(t) is the raw lower band when that is above pLo(t) or when C(t - 1) is below pLo(t),
   and pLo(t) otherwise. hi(t) is the raw upper band when that is below pHi(t) or when C(t - 1) is above pHi(t), and
   pHi(t) otherwise. Every test is strict. C(-1) is na, so no band resets on bar 0.
   - A previous close exactly on the previous band keeps the band. The script resets it (trap 4b).
   - In the warm-up the raw bands are na, and every comparison with them is false. So lo is 0.0 on bars 0 .. P - 2.
     hi is 0.0 on bar 0 and na on bars 1 .. P - 2, where C(t - 1) > 0 = pHi(t) (positive prices) takes the na raw
     band. Both are valid from bar P - 1.
   - With P = 1 the raw bands exist on bar 0, but hi(0) is still 0.0: C(-1) is na, and a positive raw band is not
     below 0.
5. VST l.72-81, the direction. dir(t) = +1 while A(t - 1) is na: on bars 0 .. P - 1, so the first ATR bar has no
   test. Otherwise:
   - when ST(t - 1) equals pHi(t) exactly (the previous line was the upper band: a down trend), dir(t) = -1 if
     C(t) > hi(t), else +1;
   - otherwise dir(t) = +1 if C(t) < lo(t), else -1.

   Both tests are strict and read THIS bar's final bands (trap 4a).
6. VST l.83: ST(t) = lo(t) when dir(t) = -1, else hi(t). So the line is 0.0 on bar 0, na on bars 1 .. P - 2 and
   valid from bar P - 1 (with P = 1: 0.0 on bar 0, valid from bar 1).

The outputs (``PINE_KEYS``), each the value at bar t's close, from bars 0 .. t only, never moved in time:

=====  =======  ====================================================================================================
key    dtype    value at bar t, in the plan's sign
=====  =======  ====================================================================================================
trend  int8     -dir(t): +1 up (the line is the lower band, under price), -1 down. -1 on bars 0 .. P - 1; never na
line   float64  ST(t), the built-in's line, its warm-up values included (step 6)
buy    bool     trend(t) = +1 and trend(t - 1) = -1; false on bar 0. The first event is a buy, on bar P at the
                earliest, and buys and sells alternate
sell   bool     trend(t) = -1 and trend(t - 1) = +1; false on bar 0
=====  =======  ====================================================================================================

How it differs from the script (spec trap 4; ``porting/st.md`` section 6):

a. the close is tested against this bar's band, already ratcheted, where the script tests the previous bar's band. A
   close between the two levels flips one and not the other;
b. a previous close exactly on the previous band keeps the band, where the script resets it;
c. a missing previous band is 0, where the script takes this bar's raw band: hence the warm-up values above;
d. the start: down, with the first test on bar P. The script starts up and can flip on bar P - 1;
e. the previous trend is read from the previous line and the previous upper band, not from the trend. When the
   previous bar's two bands are equal (an ATR of 0, a factor of 0, or one band ratcheted onto the other), an up bar
   reads as down, and the bar turns down unless its close is above the upper band;
f. TradingView's direction is -1 for up; ``trend`` converts it.

The readings made here, where the manual is silent or for the plan's use (to be logged in ``DEVIATIONS.md``):

1. ``trend`` is in the plan's sign, +1 = the line under price: -dir.
2. ``buy`` and ``sell`` are the trend's turns, as for the script's rows. The built-in has no signal output.
3. The line keeps the manual's warm-up values: 0.0 on bar 0, na on bars 1 .. P - 2. Nothing replaces them with na.
   No ST-PINE row reads the line (X0 and S2 only), but the reconciliation compares it.
4. The previous-trend test of step 5 is an exact float equality: +0.0 equals -0.0, and na equals nothing.
5. The ratchet chooses between two operands, as the manual's conditional expressions do. When the raw band equals
   the previous band, the previous one is kept. Only the sign of a zero could tell, with prices of exactly zero.
6. ``factor`` is any finite number (the manual's simple float) and ``atr_period`` an integer >= 1. Prices must be
   finite. ``o`` is accepted for the study's common signature and never read.

``PINE_READINGS`` lists misreadings of the call site, for the tests' sharpness checks only: ``pine_supertrend`` takes
none. They are ``flip_band="previous"`` (step 5 tests the previous bar's bands, as the script does),
``reset_strict=False`` (a previous close on the band resets it), ``fallback="raw"`` (step 3 falls back to this bar's
raw band), ``start_test="atr"`` (the first test on bar P - 1, while A(t) rather than A(t - 1) is na), ``start="up"``
(dir -1 in the warm-up), ``prev_state="direction"`` (the previous trend read from dir(t - 1)) and
``flip_strict=False`` (>= and <= in step 5). ``pine_run(site, o, h, l, c)`` runs such a call site through
``pine_supertrend``'s bar loop, and ``pine_flips(r)`` is the event table: (bar, side, level), the level being the
line. ``tests/test_tradeiq3_ind_st_b.py`` section 6 tests all of this on synthetic bars only. It has not been run on
market data here.

Reconciliation with port A (29 Nov 2026)
----------------------------------------
``tests/test_tradeiq3_ind_st.py`` runs both ports on the study's 1H / 4H / 1D bars of both symbols (gold from
2016-01-03, BTC from 2018-01-01, to 2026-11-13) and on synthetic bars. Every key is identical bit for bit, with the
defaults and under each of the eight readings both ports have; port A names them ``sma_tr0``, ``nz_fallback``,
``prev_band``, ``ratchet_strict``, ``flip_band`` ("previous" for "prev"), ``flip_strict``, ``trend0`` and
``change_bar0``. The other five switches here (``atr_ma``, ``trend_up``, ``bands``, ``fused``, ``precision``) are
misreadings that port A does not offer; four of them equal the transcription in port A's own tests bit for bit. The
arithmetic needed no change. The one mismatch was in both ports: the sign of a zero when ``pmax`` / ``pmin`` met +0.0
and -0.0. This file returned the first operand on a tie and port A the second. Both now follow the order-free rule
above. Only prices of exactly zero reach it. Notes: ``backtest_results/tradeiq_supertrend/porting/st.md``.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

import numpy as np

__all__ = [
    "KEYS", "NAN", "SOURCES", "READINGS",
    "is_na", "nz", "pmax", "pmin",
    "Sma", "Rma", "Ema", "Atr",
    "st", "flips",
    "PINE_KEYS", "PINE_READINGS", "Supertrend", "pine_run", "pine_supertrend", "pine_flips",
]

NAN = float("nan")

KEYS = ("atr2", "atr", "up", "dn", "up1", "dn1", "trend", "line", "buy", "sell", "change")

_FLOAT_KEYS = ("atr2", "atr", "up", "dn", "up1", "dn1", "line")
_BOOL_KEYS = ("buy", "sell", "change")

# l.5's source input: the built-in sources of Pine v4 (hl2 is the script's default)
SOURCES = ("hl2", "open", "high", "low", "close", "hlc3", "ohlc4")

# keyword -> its values, the script's reading first (``precision`` takes None or any integer >= 0)
READINGS: Dict[str, tuple] = {
    "sma_tr": ("var", "true"),
    "atr_ma": ("rma", "sma", "ema"),
    "trend_up": (1, -1),
    "flip_band": ("prev", "current"),
    "prev_band": ("final", "raw"),
    "nz_fallback": ("raw", "zero"),
    "ratchet_strict": (True, False),
    "flip_strict": (True, False),
    "trend_start": (1, -1),
    "bands": ("both", "active", "reset"),
    "fused": (False, True),
    "precision": (None, 2),
    "change_bar0": (False, True),
}


# ───────────────────────────── Pine values ─────────────────────────────

def is_na(x) -> bool:
    """``na(x)``: NaN (or None, the trend before bar 0) is Pine's na."""
    return x is None or x != x


def nz(x, y=0.0):
    """``nz(x, y)``: y when x is na."""
    return y if is_na(x) else x


def pmax(a, b):
    """v4's ``max(a, b)``: na when either is na, else the greater of the two operands, exactly. Of two zeros +0.0 is
    the greater, whatever the order (IEEE 754-2019 ``maximum``; JavaScript's and Java's ``Math.max``): "the greatest
    of" does not depend on the order of the operands."""
    if is_na(a) or is_na(b):
        return NAN
    if a > b:
        return a
    if b > a:
        return b
    return b if math.copysign(1.0, a) < 0.0 else a


def pmin(a, b):
    """v4's ``min(a, b)``: na when either is na, else the smaller of the two operands, exactly. Of two zeros -0.0 is
    the smaller, whatever the order."""
    if is_na(a) or is_na(b):
        return NAN
    if a < b:
        return a
    if b < a:
        return b
    return b if math.copysign(1.0, a) > 0.0 else a


def _back(values: List[float], i: int) -> float:
    """``x[i]`` of a call site's argument whose values (oldest first) end with the current execution's: na before the
    call site's first execution."""
    j = len(values) - 1 - i
    return values[j] if j >= 0 else NAN


# ───────────────────────────── argument checks ─────────────────────────────

def _is_number(x) -> bool:
    """A Python or numpy int or float; not a bool, not a string."""
    return isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, (bool, np.bool_))


def _length(n, name: str) -> int:
    """An integer >= 1 (an integral float is accepted, a bool or a string is not)."""
    if not (_is_number(n) and math.isfinite(float(n)) and float(n) >= 1.0 and float(n).is_integer()):
        raise ValueError(f"{name}: an integer >= 1 is expected, got {n!r}")
    return int(n)


def _real(x, name: str) -> float:
    """A finite number (a bool or a string is not)."""
    if not _is_number(x) or not math.isfinite(float(x)):
        raise ValueError(f"{name}: a finite number is expected, got {x!r}")
    return float(x)


def _flag(x, name: str) -> bool:
    if not isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: True or False is expected, got {x!r}")
    return bool(x)


def _reading(name: str, value):
    """One of READINGS[name], matched by kind as well as by value (True does not pass for 1, nor 1 for True)."""
    allowed = READINGS[name]
    is_bool = isinstance(value, (bool, np.bool_))
    for a in allowed:
        if isinstance(a, bool):
            ok = is_bool and bool(value) == a
        elif isinstance(a, str):
            ok = isinstance(value, str) and value == a
        else:
            ok = isinstance(value, (int, np.integer)) and not is_bool and int(value) == a
        if ok:
            return a
    raise ValueError(f"{name}: one of {allowed!r} is expected, got {value!r}")


def _precision(x) -> Optional[int]:
    if x is None:
        return None
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, (int, np.integer)) or int(x) < 0:
        raise ValueError(f"precision: None or an integer >= 0 is expected, got {x!r}")
    return int(x)


def _prices(o, h, l, c, v):
    arrs = []
    for name, x in (("o", o), ("h", h), ("l", l), ("c", c)):
        a = np.asarray(x, dtype=np.float64)
        if a.ndim != 1:
            raise ValueError(f"{name}: a 1-D array is expected, got shape {a.shape}")
        if not np.all(np.isfinite(a)):
            raise ValueError(f"{name}: every price must be finite (Pine's handling of an na bar is not ported)")
        arrs.append(a)
    if len({a.size for a in arrs}) != 1:
        raise ValueError("o, h, l, c: equal lengths are expected")
    if v is not None:
        vv = np.asarray(v, dtype=np.float64)
        if vv.ndim != 1 or vv.size != arrs[0].size:
            raise ValueError("v: None or a 1-D array as long as the prices is expected (it is not read)")
    return arrs


def _source(name):
    """l.5: the source input, as a function of one bar's (open, high, low, close)."""
    if not isinstance(name, str) or name not in SOURCES:
        raise ValueError(f"src: one of {SOURCES} is expected, got {name!r}")
    return {
        "hl2": lambda o, h, l, c: (h + l) / 2,
        "open": lambda o, h, l, c: o,
        "high": lambda o, h, l, c: h,
        "low": lambda o, h, l, c: l,
        "close": lambda o, h, l, c: c,
        "hlc3": lambda o, h, l, c: (h + l + c) / 3,
        "ohlc4": lambda o, h, l, c: (o + h + l + c) / 4,
    }[name]


# ───────────────────────────── Pine call sites ─────────────────────────────
# One object per call site; each call is one execution of that call site and passes the argument's current value.

class Sma:
    """``sma(x, length)`` at one call site, the reference ``pine_sma``: a sum that starts at 0.0 and adds x[i] / length
    for i = 0 (the newest value) .. length - 1. It is na until the call site has seen ``length`` values, and na while
    any of its last ``length`` values is na."""

    def __init__(self, length):
        self.n = _length(length, "sma length")
        self.x: List[float] = []

    def __call__(self, x: float) -> float:
        self.x.append(x)
        total = 0.0
        for i in range(self.n):
            total = total + _back(self.x, i) / self.n
        return total


class Rma:
    """``rma(x, length)`` at one call site, the reference ``pine_rma``: alpha = 1 / length; the value is the call
    site's ``sma`` of x while its own previous value is na, else alpha * x + (1 - alpha) * nz(previous). The ``sma``
    is a call site in that na branch, so it runs only on those executions."""

    def __init__(self, length):
        n = _length(length, "rma length")
        self.alpha = 1.0 / n
        self.prev = NAN                              # the call's own value on its previous execution
        self.sma = Sma(n)

    def __call__(self, x: float) -> float:
        if is_na(self.prev):
            v = self.sma(x)
        else:
            v = self.alpha * x + (1.0 - self.alpha) * nz(self.prev)
        self.prev = v
        return v


class Ema:
    """``ema(x, length)`` at one call site, the reference ``pine_ema``: alpha = 2 / (length + 1); the value is x while
    the previous value is na (the seed is the first value), else alpha * x + (1 - alpha) * nz(previous). Only for the
    ``atr_ma="ema"`` misreading."""

    def __init__(self, length):
        n = _length(length, "ema length")
        self.alpha = 2.0 / (n + 1)
        self.prev = NAN

    def __call__(self, x: float) -> float:
        if is_na(self.prev):
            v = x
        else:
            v = self.alpha * x + (1.0 - self.alpha) * nz(self.prev)
        self.prev = v
        return v


class Atr:
    """The ATR call of l.11 at its call site, the reference ``pine_atr``: the true range is high - low when high[1]
    is na (bar 0), else max(max(high - low, |high - close[1]|), |low - close[1]|) (that is ``tr(true)``), and the
    result is its ``rma`` over ``length``. ``high[1]`` and ``close[1]`` are the chart's built-in series (the previous
    chart bar), handed in by the bar loop. ``ma`` "sma" / "ema" replace the rma (the ``atr_ma`` misreadings)."""

    def __init__(self, length, ma: str = "rma"):
        n = _length(length, "atr length")
        self.avg = {"rma": Rma, "sma": Sma, "ema": Ema}[ma](n)
        self.tr = NAN                                # the last true range (for the tests)

    def __call__(self, high: float, low: float, high_1: float, close_1: float) -> float:
        if is_na(high_1):
            tr = high - low
        else:
            tr = pmax(pmax(high - low, abs(high - close_1)), abs(low - close_1))
        self.tr = tr
        return self.avg(tr)


# ───────────────────────────── the script ─────────────────────────────

def _band(s: float, sign: int, m: float, a: float, fused: bool, precision: Optional[int]) -> float:
    """l.12 (sign -1) and l.15 (sign +1): the source minus / plus the multiplier times the ATR, the product rounded
    first. ``fused`` and ``precision`` are readings 11 and 12."""
    if is_na(a):
        return NAN
    if fused:
        x = float(Fraction(s) + sign * (Fraction(m) * Fraction(a)))     # exact, then one rounding
    elif sign < 0:
        x = s - (m * a)
    else:
        x = s + (m * a)
    if precision is not None:
        x = round(x, precision)
    return x


def st(o, h, l, c, v=None, *, periods=10, src="hl2", multiplier=3.0, change_atr=True,
       sma_tr="var", atr_ma="rma", trend_up=1, flip_band="prev", prev_band="final", nz_fallback="raw",
       ratchet_strict=True, flip_strict=True, trend_start=1, bands="both", fused=False, precision=None,
       change_bar0=False) -> Dict[str, np.ndarray]:
    """
    KivancOzbilgic's Supertrend on the bars (o, h, l, c), oldest first: the contract of the module docstring, a dict
    with the keys ``KEYS``, every array of len(c). ``periods``, ``src``, ``multiplier`` and ``change_atr`` are the
    script's inputs (l.4-7); the other keywords are the readings of the module docstring, every default the script's.
    Each statement of the bar loop cites the line it transcribes.
    """
    O, H, L, C = _prices(o, h, l, c, v)
    n = C.size
    p = _length(periods, "periods")
    m = _real(multiplier, "multiplier")
    use_atr = _flag(change_atr, "change_atr")
    source = _source(src)
    sma_tr = _reading("sma_tr", sma_tr)
    atr_ma = _reading("atr_ma", atr_ma)
    trend_up = _reading("trend_up", trend_up)
    flip_band = _reading("flip_band", flip_band)
    prev_band = _reading("prev_band", prev_band)
    nz_fallback = _reading("nz_fallback", nz_fallback)
    ratchet_strict = _reading("ratchet_strict", ratchet_strict)
    flip_strict = _reading("flip_strict", flip_strict)
    trend_start = _reading("trend_start", trend_start)
    bands = _reading("bands", bands)
    fused = _reading("fused", fused)
    precision = _precision(precision)
    change_bar0 = _reading("change_bar0", change_bar0)

    def above(x, ref):                               # x > ref (x >= ref when the test is read inclusively)
        return x > ref

    def above_eq(x, ref):
        return x >= ref

    def below(x, ref):
        return x < ref

    def below_eq(x, ref):
        return x <= ref

    hold_up_test = above if ratchet_strict else above_eq      # l.14: C(t-1) > up1
    hold_dn_test = below if ratchet_strict else below_eq      # l.17: C(t-1) < dn1
    flip_up_test = above if flip_strict else above_eq         # l.20: C(t) > dn1
    flip_dn_test = below if flip_strict else below_eq         # l.20: C(t) < up1

    sma_site = Sma(p)                                # l.10  the sma of the variable tr
    atr_site = Atr(p, atr_ma)                        # l.11  the ATR call, executed only when changeATR is true

    out = {k: np.full(n, np.nan) for k in _FLOAT_KEYS}
    out["trend"] = np.zeros(n, dtype=np.int8)
    for k in _BOOL_KEYS:
        out[k] = np.zeros(n, dtype=bool)

    high_1 = NAN                                     # high[1]
    close_1 = NAN                                    # close[1]
    up_1 = NAN                                       # the lower band the previous bar ended with (its up)
    dn_1 = NAN                                       # the upper band the previous bar ended with (its dn)
    raw_up_1 = NAN                                   # the previous bar's raw l.12 value (prev_band="raw" only)
    raw_dn_1 = NAN                                   # the previous bar's raw l.15 value
    trend_1: Optional[int] = None                    # the previous bar's trend: na before bar 0
    for t in range(n):
        open_, high, low, close = float(O[t]), float(H[t]), float(L[t]), float(C[t])
        s = source(open_, high, low, close)                              # l.5   the source (hl2)

        # l.10  atr2: the SMA of v4's variable tr = tr(false), na on bar 0 (close[1] is na, max of na is na)
        if sma_tr == "var":
            tr_var = pmax(pmax(high - low, abs(high - close_1)), abs(low - close_1))
        else:                                                            # reading 1's "true": tr(true)
            tr_var = high - low if is_na(high_1) else pmax(pmax(high - low, abs(high - close_1)),
                                                           abs(low - close_1))
        atr2 = sma_site(tr_var)

        # l.11  the ATR in use: the call when changeATR (its branch runs), else atr2
        if use_atr:
            atr = atr_site(high, low, high_1, close_1)
        else:
            atr = atr2

        # l.12  the raw lower band
        raw_up = _band(s, -1, m, atr, fused, precision)
        # l.13  up1: the previous bar's final band (or raw band, reading 5), else this bar's raw band (or 0, reading 6)
        prev_up = up_1 if prev_band == "final" else raw_up_1
        up1 = nz(prev_up, raw_up if nz_fallback == "raw" else 0.0)
        # l.14  the ratchet: hold the higher of the two when the previous close was above up1, else the raw band
        hold = hold_up_test(close_1, up1)
        if bands == "active":
            hold = hold and trend_1 == 1                                 # reading 10's "active"
        up = pmax(raw_up, up1) if hold else raw_up

        # l.15  the raw upper band
        raw_dn = _band(s, +1, m, atr, fused, precision)
        # l.16  dn1
        prev_dn = dn_1 if prev_band == "final" else raw_dn_1
        dn1 = nz(prev_dn, raw_dn if nz_fallback == "raw" else 0.0)
        # l.17  the ratchet, mirrored
        hold = hold_dn_test(close_1, dn1)
        if bands == "active":
            hold = hold and trend_1 == -1
        dn = pmin(raw_dn, dn1) if hold else raw_dn

        # l.18  the trend's initial value on each bar
        trend = trend_start
        # l.19  ... replaced by the previous bar's final trend when there is one
        trend = trend if trend_1 is None else trend_1
        # l.20  the flip: up when down and the close is above dn1; down when up and the close is below up1
        ref_dn = dn1 if flip_band == "prev" else dn
        ref_up = up1 if flip_band == "prev" else up
        if trend == -1 and flip_up_test(close, ref_dn):
            trend = 1
        elif trend == 1 and flip_dn_test(close, ref_up):
            trend = -1

        if bands == "reset" and trend_1 is not None and trend != trend_1:   # reading 10's "reset"
            if trend == 1:
                up = raw_up
            else:
                dn = raw_dn

        line = up if trend == 1 else dn                                  # l.21 / l.25  the plotted line
        buy = trend == 1 and trend_1 == -1                               # l.22  buySignal (false if trend_1 is na)
        sell = trend == -1 and trend_1 == 1                              # l.26  sellSignal
        if trend_1 is None:                                              # l.36  a comparison with na: false
            change = bool(change_bar0)
        else:
            change = trend != trend_1

        out["atr2"][t] = atr2
        out["atr"][t] = atr
        out["up"][t] = up
        out["dn"][t] = dn
        out["up1"][t] = up1
        out["dn1"][t] = dn1
        out["line"][t] = line
        out["trend"][t] = trend if trend_up == 1 else -trend
        out["buy"][t] = buy
        out["sell"][t] = sell
        out["change"][t] = change

        high_1, close_1 = high, close
        up_1, dn_1 = up, dn
        raw_up_1, raw_dn_1 = raw_up, raw_dn
        trend_1 = trend
    return {k: out[k] for k in KEYS}


def flips(r: Dict[str, np.ndarray]) -> List[Tuple[int, int, float]]:
    """The event table of the spec's section 9, from ``st``'s output: (bar, side, level) for every buy (+1, the level
    ``up``, where the script draws its Buy label, l.23-24) and sell (-1, the level ``dn``, l.27-28), in bar order."""
    rows = []
    for t in np.flatnonzero(np.asarray(r["buy"]) | np.asarray(r["sell"])):
        t = int(t)
        if r["buy"][t]:
            rows.append((t, 1, float(r["up"][t])))
        else:
            rows.append((t, -1, float(r["dn"][t])))
    return rows


# ───────────────────────────── ta.supertrend: the ST-PINE control ─────────────────────────────
# The module docstring's section "ta.supertrend" has the steps, the outputs, the differences and the readings.
# "VST l.N" is a line of the Volume SuperTrend AI script's plain-text copy, which restates the manual's logic.

PINE_KEYS = ("trend", "line", "buy", "sell")

# the call site's keyword -> its values, the reference manual's reading first (misreadings, for the tests only)
PINE_READINGS: Dict[str, tuple] = {
    "flip_band": ("current", "previous"),
    "reset_strict": (True, False),
    "fallback": ("zero", "raw"),
    "start_test": ("previous_atr", "atr"),
    "start": ("down", "up"),
    "prev_state": ("line", "direction"),
    "flip_strict": (True, False),
}


def _pine_reading(name: str, value):
    """One of PINE_READINGS[name], matched by kind as well as by value (1 does not pass for True)."""
    allowed = PINE_READINGS[name]
    is_bool = isinstance(value, (bool, np.bool_))
    for a in allowed:
        ok = (is_bool and bool(value) == a) if isinstance(a, bool) else (isinstance(value, str) and value == a)
        if ok:
            return a
    raise ValueError(f"{name}: one of {allowed!r} is expected, got {value!r}")


class Supertrend:
    """``ta.supertrend(factor, atrPeriod)`` at one call site: TradingView's built-in as its reference manual defines
    it, in TradingView's own sign (direction +1 = down, the line is the upper band; -1 = up, the lower band). Each call
    is one execution, on one bar, and returns (line, direction). ``high[1]`` and ``close[1]`` are the chart's series
    (the previous chart bar), handed in by the bar loop. Inside, ``atr_site`` is the call site of the function's
    ``ta.atr``. The keywords are the misreadings of ``PINE_READINGS``; every default is the manual's.

    After a call, ``atr``, ``lower``, ``upper``, ``value`` and ``direction`` hold that execution's ATR, final bands,
    line and direction (for the tests); ``calls`` counts the executions."""

    def __init__(self, factor, atr_period, *, flip_band="current", reset_strict=True, fallback="zero",
                 start_test="previous_atr", start="down", prev_state="line", flip_strict=True):
        self.factor = _real(factor, "factor")
        self.atr_site = Atr(_length(atr_period, "atr_period"))    # VST l.63: the ATR call inside the function
        self.flip_band = _pine_reading("flip_band", flip_band)
        self.reset_strict = _pine_reading("reset_strict", reset_strict)
        self.fallback = _pine_reading("fallback", fallback)
        self.start_test = _pine_reading("start_test", start_test)
        self.start = _pine_reading("start", start)
        self.prev_state = _pine_reading("prev_state", prev_state)
        self.flip_strict = _pine_reading("flip_strict", flip_strict)
        self.calls = 0
        # the histories: the values the previous execution ENDED with (na before the first execution)
        self.atr_1 = NAN                                 # the ATR's history (its value one bar back)
        self.lower_1 = NAN                               # lo(t - 1), after its ratchet
        self.upper_1 = NAN                               # hi(t - 1)
        self.value_1 = NAN                               # ST(t - 1), the previous line
        self.direction_1: Optional[int] = None           # dir(t - 1) (read by prev_state="direction" only)
        # this execution's values
        self.atr = NAN
        self.lower = NAN
        self.upper = NAN
        self.value = NAN
        self.direction: Optional[int] = None

    def __call__(self, high: float, low: float, close: float, high_1: float, close_1: float) -> Tuple[float, int]:
        f = self.factor
        src = (high + low) / 2                                           # the source: hl2
        atr = self.atr_site(high, low, high_1, close_1)                  # VST l.63
        raw_upper = src + (f * atr)                                      # VST l.64: the product rounded first
        raw_lower = src - (f * atr)                                      # VST l.65
        # VST l.66-67: the previous final bands, 0.0 when na (one-argument nz); "raw": this bar's raw band
        prev_lower = nz(self.lower_1, 0.0 if self.fallback == "zero" else raw_lower)
        prev_upper = nz(self.upper_1, 0.0 if self.fallback == "zero" else raw_upper)
        # VST l.69-70, the ratchet. The raw band is taken when it moves inward past the previous band, or when the
        # previous close was beyond the previous band (a reset); otherwise the previous band is kept. Comparisons with
        # na are false: C(-1) on bar 0, and the raw bands in the warm-up.
        if self.reset_strict:
            reset_lower, reset_upper = close_1 < prev_lower, close_1 > prev_upper
        else:                                                            # reset on equality too (misreading)
            reset_lower, reset_upper = close_1 <= prev_lower, close_1 >= prev_upper
        lower = raw_lower if (raw_lower > prev_lower or reset_lower) else prev_lower
        upper = raw_upper if (raw_upper < prev_upper or reset_upper) else prev_upper
        # VST l.72-81, the direction: no test while the previous ATR is na; then the previous trend is read from the
        # previous line (down when it equals the previous upper band, exactly), and the close is tested against THIS
        # bar's final band, strictly
        test_lower = lower if self.flip_band == "current" else prev_lower
        test_upper = upper if self.flip_band == "current" else prev_upper
        if self.flip_strict:
            above, below = close > test_upper, close < test_lower
        else:
            above, below = close >= test_upper, close <= test_lower
        warm = is_na(self.atr_1) if self.start_test == "previous_atr" else is_na(atr)
        if self.prev_state == "line":
            was_down = self.value_1 == prev_upper                        # false while the previous line is na
        else:
            was_down = self.direction_1 == 1
        if warm:
            direction = 1 if self.start == "down" else -1
        elif was_down:
            direction = -1 if above else 1
        else:
            direction = 1 if below else -1
        value = lower if direction == -1 else upper                      # VST l.83: the line
        self.calls += 1
        self.atr, self.lower, self.upper, self.value, self.direction = atr, lower, upper, value, direction
        self.atr_1, self.lower_1, self.upper_1, self.value_1, self.direction_1 = atr, lower, upper, value, direction
        return value, direction


def pine_run(site: Supertrend, o, h, l, c) -> Dict[str, np.ndarray]:
    """``pine_supertrend``'s bar loop for a call site that has not run yet (the tests hand it one built with a
    misreading): a dict with the keys ``PINE_KEYS``, every array of len(c), the trend in the plan's sign."""
    if not isinstance(site, Supertrend) or site.calls:
        raise ValueError("site: a Supertrend call site that has not run yet is expected")
    _, H, L, C = _prices(o, h, l, c, None)
    n = C.size
    out = {"trend": np.zeros(n, dtype=np.int8), "line": np.full(n, np.nan),
           "buy": np.zeros(n, dtype=bool), "sell": np.zeros(n, dtype=bool)}
    high_1 = NAN                                     # high[1]
    close_1 = NAN                                    # close[1]
    trend_1: Optional[int] = None                    # the previous bar's trend: na before bar 0
    for t in range(n):
        high, low, close = float(H[t]), float(L[t]), float(C[t])
        line, direction = site(high, low, close, high_1, close_1)
        trend = -direction                           # the plan's sign: +1 up, the line (the lower band) under price
        out["trend"][t] = trend
        out["line"][t] = line
        out["buy"][t] = trend == 1 and trend_1 == -1             # false on bar 0 (trend_1 is na)
        out["sell"][t] = trend == -1 and trend_1 == 1
        high_1, close_1, trend_1 = high, close, trend
    return {k: out[k] for k in PINE_KEYS}


def pine_supertrend(o, h, l, c, *, factor=3.0, atr_period=10) -> Dict[str, np.ndarray]:
    """
    TradingView's ``ta.supertrend(factor, atr_period)`` on hl2, as its reference manual defines it, on the bars
    (o, h, l, c), oldest first: the ST-PINE control of PREREG 6.1. A dict with the keys ``PINE_KEYS`` (trend, line,
    buy, sell), every array of len(c), as the module docstring's section "ta.supertrend" defines them: ``trend`` +1
    up (the line under price) and -1 down, in the plan's sign; ``line`` the built-in's line; ``buy`` / ``sell`` the
    trend turning +1 / -1. ``o`` is accepted for the study's common signature and never read.
    """
    return pine_run(Supertrend(factor, atr_period), o, h, l, c)


def pine_flips(r: Dict[str, np.ndarray]) -> List[Tuple[int, int, float]]:
    """The event table of ``pine_supertrend``'s output: (bar, side, level) for every buy (+1) and sell (-1), in bar
    order; the level is the line on that bar (the lower band on a buy, the upper band on a sell)."""
    rows = []
    for t in np.flatnonzero(np.asarray(r["buy"]) | np.asarray(r["sell"])):
        t = int(t)
        rows.append((t, 1 if r["buy"][t] else -1, float(r["line"][t])))
    return rows
