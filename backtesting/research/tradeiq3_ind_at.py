"""
AlphaTrend (KivancOzbilgic, Pine v5), port A: the script's ATR (an SMA of the true range), the two candidate levels,
the MFI (or RSI) switch, the AlphaTrend line, its raw crosses of its own value two bars back, the ``ta.barssince``
counters, the BUY / SELL labels and every alert of the script, for every chart bar.

    from backtesting.research import tradeiq2_market as M2, tradeiq3_ind_at as AT
    mk = M2.load("BTCUSDm", end="2026-11-13")             # nothing after the study's development end is loaded
    ctx = M2.Context(mk)
    b = ctx.bars("4H")                                    # 1H, 4H and 1D
    out = AT.at(b.o, b.h, b.l, b.c, ctx.volume("4H"))     # gold: tick volume; BTC: Binance BTCUSDT volume
    out["BUY"], out["SELL"]   # bool per bar: the labels (L32, L34), known at the bar's close; they can repeat a side
    out["at"]                 # float64: the AlphaTrend line (L15), NaN on bars 0-13, possibly 0.0 from bar 14
    AT.at(b.o, b.h, b.l, b.c, novolumedata=True)          # AT-R: the script's RSI switch (L11); no volume is read

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (study 4, section 6.8; this port does not depend on it:
it ports the script as written and exposes every reading of the specification as a keyword whose default is the
script's literal behaviour). The specification is ``backtest_results/tradeiq_supertrend/survey/spec_alphatrend.md``
(its step and trap numbers are cited below). The script is "AlphaTrend" (L5, short title "AT"; Pine v5, MPL-2.0,
(c) KivancOzbilgic), the owner's copy ``AlphaTrend Indicator.rtf``. Line numbers (L) are those of its plain-text
conversion (``textutil -convert txt -stdout``, L1-L56). The source itself is not in this repository. Port A (this
module, the production port) and port B (``tests/tradeiq3_oracle_at.py``) are written independently from the source
and the specification. About 12 statements compute the line and the labels (L8, L12-L15, L23-L24, L27-L30, L32,
L34), one more the fill colour (L17) and ten the alerts (L37-L41, L45-L51); the rest are inputs, plots and the fill.

Status: reconciled with port B on 29 Nov 2026 (``tests/test_tradeiq3_ind_at.py``; the notes are
``backtest_results/tradeiq_supertrend/porting/at.md``). Every key is identical bit for bit on the study's 1H / 4H / 1D
bars of gold and BTC to 2026-11-13 (gold's tick volume, BTC's Binance and tick volumes, both switches, every shared
reading) and on synthetic bars. The reconciliation changed this port in three places, none of which changes a value
under the script's readings on positive prices inside the double range (the notes' section 5): ``mfi_div0="na"``
covers both divisions of ``ta.mfi``, ``mfi_bar0`` reads bar 0 only, and the true range's ``max`` of two zeros is +0.0
whatever numpy's platform rule. Port A's own tests are ``tests/test_tradeiq3_ind_at_a.py`` (synthetic bars only).

The contract (both ports)
-------------------------
``at(o, h, l, c, v=None, coeff=1.0, ap=14, src="close", showsignalsk=True, novolumedata=False, **readings)`` returns
a dict with exactly the keys ``KEYS``, each an array of ``len(c)`` values, one per bar, oldest first, each the value
at that bar's close. ``v`` (the volume) is required with the default MFI switch although the shared signature gives
it a default (``v=None`` raises ``ValueError``); with ``novolumedata=True`` it is not read. "First" is the first bar
with a value under the defaults (bar 0 = the first bar given; for a bool, the first bar where it can be True; ">="
marks a bound that needs earlier raw signals); "known" is the close at which the value is final.

====================== ======= ===== ======= ==========================================================================
key                    dtype   first known   value (the script's names; defaults shown)
====================== ======= ===== ======= ==========================================================================
``tr``                 float64 1     close t ``ta.tr`` (L8), the built-in VARIABLE = ``ta.tr(false)``: ``max(high -
                                             low, abs(high - close[1]), abs(low - close[1]))``; NaN on bar 0
``atr``                float64 14    close t the script's ATR (L8): the simple average (``ta.sma``) of ``ta.tr`` over
                                             AP bars, the ``pine_sma`` of the true ranges of bars t-13..t (bars 1-14
                                             first). NOT Wilder's
``upT``                float64 14    close t the low minus the ATR times ``coeff`` (L12)
``downT``              float64 14    close t the high plus the ATR times ``coeff`` (L13)
``tp``                 float64 0     close t ``hlc3`` = ``(high + low + close) / 3``, added left to right (L15, the
                                             MFI's source; never ``src``)
``upper``              float64 13    close t ``math.sum(volume * (ta.change(hlc3) <= 0 ? 0 : hlc3), 14)`` inside
                                             ``ta.mfi`` (``pine_mfi``): the flow of the bars whose hlc3 rose; on bar 0
                                             the change is na and the term counts. NaN on every bar with
                                             ``novolumedata`` (the call never runs)
``lower``              float64 13    close t ``math.sum(volume * (ta.change(hlc3) >= 0 ? 0 : hlc3), 14)``: the bars
                                             whose hlc3 fell; a zero change adds to neither sum. NaN with
                                             ``novolumedata``
``mfi``                float64 13    close t the 14-bar MFI of hlc3 (L15, ``ta.mfi``) = ``100 - (100 / (1 + upper /
                                             lower))``, IEEE division: 100 where lower = 0 < upper, NaN where upper =
                                             lower = 0. NaN on every bar with ``novolumedata``
``rsi``                float64 14    close t the 14-bar RSI of ``src`` (L15, ``ta.rsi``), only with ``novolumedata``
                                             (study 1's ``tradeiq_ind.rsi``); NaN on every bar without it (the call
                                             never runs)
``up_mode``            bool    13    close t the switch (L15's first ternary): ``mfi >= 50`` (``rsi >= 50`` with
                                             ``novolumedata``); False wherever the oscillator is na
``at``                 float64 14    close t the AlphaTrend line (L14-L15). With p the previous bar's line, 0 where
                                             that is na (``nz``): up mode p if upT < p, else upT; down mode p if
                                             downT > p, else downT. 0.0 from bar 14 while the start is in down mode
                                             (the zero line, step 5b)
``at2``                float64 16    close t the line two bars back (L19, the red plot and the signals' reference)
``color``              int8    -     close t ``color1`` (L17): +1 green where the line is above its value two bars
                                             back, -1 dark red where below; on a tie or an na +1 if at[t-1] >
                                             at[t-3], else -1. Never 0; -1 on bars 0-15. Display (the fill, L21)
``raw_buy``            bool    17    close t ``buySignalk`` (L23), the line crossing over its value two bars back
                                             (``ta.crossover``): ``at > at2`` and ``at[1] <= at[3]``
``raw_sell``           bool    17    close t ``sellSignalk`` (L24), the line crossing under it (``ta.crossunder``):
                                             ``at < at2`` and ``at[1] >= at[3]``
``K1``                 int64   >=17  close t the bars since the latest raw buy (L27, ``ta.barssince``): 0 on a raw
                                             buy bar, ``NA_INT`` (-1, Pine's na) before the first raw buy
``K2``                 int64   >=17  close t the same for the raw sells (L28)
``O1``                 int64   >=18  close t the same for the previous bar's raw buy (L29) = ``K1[t-1]`` (``NA_INT``
                                             on bar 0)
``O2``                 int64   >=18  close t the same for the previous bar's raw sell (L30) = ``K2[t-1]``
``BUY``                bool    >=20  close t the BUY label (L32): a raw buy where O1 > K2 while ``showsignalsk`` is
                                             true. Closed form: the latest raw buy v before t and the latest raw sell
                                             w up to t both exist and w >= v + 2 (step 9)
``SELL``               bool    >=20  close t the SELL label (L34): a raw sell where O2 > K1 while ``showsignalsk`` is
                                             true
``potential_buy``      bool    >=20  close t "Potential BUY Alarm" (L37): a raw buy with O1 > K2 (the label without
                                             ``showsignalsk``)
``potential_sell``     bool    >=20  close t "Potential SELL Alarm" (L38): a raw sell with O2 > K1
``confirmed_buy``      bool    >=20  close t "Confirmed BUY Alarm" (L40): a raw buy on t-1 with O1[t-1] > K2[t]: the
                                             raw buy of bar t-1, confirmed at the close of t. Closed form (step 10): a
                                             raw buy on t-1, v = the latest raw buy before t-1 and w = the latest raw
                                             sell up to t exist and w >= v + 3. NOT the label one bar later
``confirmed_sell``     bool    >=20  close t "Confirmed SELL Alarm" (L41): a raw sell on t-1 with O2[t-1] > K1[t]
``price_cross``        bool    15    close t "Price Cross Alert" (L45): the close crossing the line (``ta.cross``)
``candle_over``        bool    15    close t "Candle CrossOver Alarm" (L46): the low crossing over the line
                                             (``ta.crossover``)
``candle_under``       bool    15    close t "Candle CrossUnder Alarm" (L47): the high crossing under the line
                                             (``ta.crossunder``)
``price_cross_after``  bool    16    close t "Price Cross Alert After Bar Close" (L49): the cross of the previous
                                             bar's close and line: ``price_cross`` of bar t-1, reported at t
``candle_over_after``  bool    16    close t "Candle CrossOver Alarm After Bar Close" (L50): the crossover of the
                                             previous bar's low and line
``candle_under_after`` bool    16    close t "Candle CrossUnder Alarm After Bar Close" (L51): the crossunder of the
                                             previous bar's high and line
====================== ======= ===== ======= ==========================================================================

``KEYS`` are the series of the specification's shared contract (``spec_alphatrend.md`` section 10). The integer keys
use ``NA_INT`` = -1 for Pine's na (a count is never negative); the float keys are NaN where Pine has na. With finite
bars and the default readings every float key is NaN before its first value and finite from it on, with two
exceptions only the bars decide: ``mfi`` is NaN on a bar whose 14-bar window has no flow (zero volume or an unchanged
hlc3 on each of its bars: ``up_mode`` is then False), and ``upper`` / ``lower`` / ``mfi`` / ``rsi`` are NaN on every
bar of the branch that does not run. In general (AP = ``ap``, F = the ATR's first bar): F = AP (AP - 1 with
``tr0="hl"``), ``upT``, ``downT`` and ``at`` from F, ``at2`` from F + 2, the raw signals from F + 3, the price and
candle crosses from F + 1 and their "after" copies from F + 2; ``upper`` / ``lower`` / ``mfi`` from AP - 1 (AP with
``mfi_bar0="na"``), ``rsi`` from AP. ``o`` is checked (same length, finite) but read only when ``src`` reads it
(``"open"``, ``"ohlc4"``), and only by the RSI branch.

What the script computes on each bar, in its order
--------------------------------------------------
Pine rules (``spec_alphatrend.md`` section 3; study 1's ``tradeiq_ind`` conventions): ``x[k]`` is the value k bars
back, na on the first k bars; arithmetic with na is na; every comparison with na is false, so ``cond ? a : b`` gives
``b``; ``nz(x)`` is 0 when x is na. Division is IEEE (x / 0 = +inf for x > 0, 0 / 0 = na). The arithmetic order is
that of TradingView's "same on pine" reference code, as in the house helpers: ``ta.sma`` adds ``x[i] / length`` from
this bar back, ``math.sum`` adds from this bar back. The script declares no ``var``: L14 declares the line anew on
every bar, as 0.0, so the line's one-bar history (read by L15) is the value the previous bar ENDED with (after L15's
reassignment, ``:=``), and na on bar 0.

1. The ATR, the simple average of the true range over AP bars (L8; step 1-2, traps 1-3). L8 reads ``ta.tr`` without
   parentheses, the built-in variable, ``ta.tr(false)``: na on bar 0, where ``close[1]`` is missing (``ta.atr`` uses
   ``ta.tr(true)``, high - low there: not this script). ``pine_sma``: ``sum := sum + x[i] / AP`` for i = 0 (this bar)
   .. AP - 1, na while the window holds an na: the first value is on bar 14, the mean of the true ranges of bars 1-14.
2. The candidate levels (L12-L13; step 3): upT is the low minus, downT the high plus, the ATR times ``coeff``: the
   product first, rounded, then the sum. ``coeff`` is a float input whose default is 1 (L6), so the product is exact
   with the default.
3. The switch (L15's first ternary; step 4): with ``novolumedata`` the RSI of ``src``, otherwise the MFI of hlc3, each
   over AP bars and compared ``>= 50``. ``novolumedata`` is an input, constant on every bar, so one call runs on every
   bar and the other never (trap 13). The MFI call is TradingView's reference ``pine_mfi``: ``upper =
   math.sum(volume * (ta.change(src) <= 0.0 ? 0.0 : src), length)``, ``lower = math.sum(volume * (ta.change(src) >=
   0.0 ? 0.0 : src), length)``, ``100.0 - (100.0 / (1.0 + upper / lower))`` (traps 5-9). On bar 0 the change is na,
   both comparisons are false and both terms are ``volume * hlc3`` (it reaches only ``mfi[13]``; the line starts at
   bar 14). The RSI call is study 1's ``tradeiq_ind.rsi``: Wilder averages seeded with the SMA of the first AP
   changes, 100 when the average loss is 0, 0 when the average gain is 0. ``>= 50`` (trap 4): MFI = 50 exactly
   (upper == lower) is up mode; an na oscillator is down mode.
4. The line (L15's nested ternaries, right-associative, trap 11; step 5): the switch picks the up choice or the down
   choice; with p the previous bar's line, 0 where it is na (``nz``, trap 10), the up choice is p if upT < p and upT
   otherwise, the down choice p if downT > p and downT otherwise. So up mode is ``max(upT, p)``, down mode ``min(downT,
   p)``; a tie gives the candidate, the same number.
   (a) While the ATR is na the tests are false and the line takes the na candidate: NaN on bars 0-13. (b) On bar 14,
   p = 0: up mode gives upT, down mode gives 0 (downT > 0): the zero line, kept until the first up-mode bar, where the
   line jumps to upT. (c) The ratchet: up mode never lowers the line, down mode never raises it; after a change of
   mode the line keeps its level until price clears it by one ATR (low - ATR > p, or high + ATR < p).
5. ``color1`` (L17; step 6) and the line two bars back (L19), display: the fill between the two plots (L18-L21).
6. The raw signals ``buySignalk`` / ``sellSignalk``, the line crossing over / under its value two bars back
   (``ta.crossover`` / ``ta.crossunder``; L23-L24; step 7, trap 12): ``at > at2 and at[1] <= at[3]`` / ``at < at2 and
   at[1] >= at[3]``, all four values non-na, so not before bar 17. Never both on one bar. A line flat on bars t-3..t-1
   lets a raw buy follow a raw buy with no raw sell in between.
7. The counters (L27-L30; step 8, trap 14), four ``ta.barssince``: K1 counts the bars since the latest raw buy, K2
   since the latest raw sell, O1 and O2 the same for the previous bar's raw buy and raw sell. Each is 0 on the event
   bar and na before the first event; on bar 0 the previous bar's raw buy is na, not an event. So ``O1 = K1[t-1]`` and
   ``O2 = K2[t-1]``.
8. The labels (L32, L34; step 9, traps 15 and 17) and the Potential alarms (L37-L38): a raw buy with O1 > K2; a raw
   sell with O2 > K1 (the labels also need ``showsignalsk``). Since ``O1 = K1[t-1]``: with v the latest raw
   buy BEFORE t and w the latest raw sell UP TO t, a BUY is ``(t - 1 - v) > (t - w)``, i.e. w >= v + 2, both
   existing (a comparison with na is false): the first raw buy and the first raw sell are never labelled, a raw buy
   repeated without a raw sell is not labelled, and a raw sell ONE bar after a raw buy does not count, so the label
   stream can repeat a side (B, S, S). The labels are drawn on bar t at the line of two bars back times 0.9999 (BUY)
   or 1.0001 (SELL) (display; not ported).
9. The Confirmed alarms (L40-L41; step 10, trap 16): a raw buy on the previous bar with that bar's O1 above this bar's
   K2, i.e. a raw buy on t-1 and ``K1[t-2] > K2[t]``: w >= v + 3 with v the latest raw buy before t-1 and w the latest
   raw sell up to t (a raw sell on t itself counts). On w = v + 2 the label shows and the Confirmed alarm stays silent;
   a raw sell on t fires it after an unlabelled raw buy on t-1.
10. The cross alerts (L45-L51; trap 12) as study 1's helpers: ``ta.cross(a, b)`` is "``a > b`` differs from the
    previous bar's ``a > b``", ``ta.crossover(a, b)`` is ``a > b and a[1] <= b[1]``, ``ta.crossunder`` ``a < b and
    a[1] >= b[1]``, all four values non-na. The three "After Bar Close" alerts apply the same tests to the values of
    bars t-1 and t-2.
11. Display only, not ported: the plots, their colours and widths (L18-L19), the fill (L21), the label shapes, texts
    and positions (L32, L34), the alert messages, ``showsignalsk``'s effect on the drawing (it gates the label keys
    only), ``precision=2`` (L5: formats the status line, rounds nothing; trap 18) and ``timeframe=''`` (L5: the chart's
    timeframe, no ``request.security``).

How it is computed here: every step is a numpy operation over all bars at once, one Pine operation at a time in the
script's order (one rounding per operation, no fused multiply-add). The true range, the SMA, the RSI, the 14-bar
sums, the history operator and the crosses are study 1's verified helpers (``tradeiq_ind.true_range`` with bar 0 set
to na and +0.0 added to bars 1.. so that ``max(-0.0, +0.0)`` is +0.0 on every platform, ``sma``, ``rma``, ``rsi``,
``math_sum``, ``hist``, ``crossover`` / ``crossunder`` / ``cross``), which follow the reference order. Outside the
contract: bars whose hlc3, ranges or sums exceed the double range put an na inside a series, which study 1's helpers
refuse (ValueError); port B follows Pine's na rules there (the reconciliation's notes, section 3). The line's
recursion (step 4) is one numba loop (``_line_nb``) that only compares and selects floats: it does no arithmetic, so
it returns operands bit for bit. ``ta.barssince`` is a running index of the latest event
(``barssince``); the labels and alarms are integer comparisons with na masked (``labels``).

Readings (``spec_alphatrend.md`` section 9): keywords, the default being the script as written
-----------------------------------------------------------------------------------------------
* ``atr_ma`` (trap 1, L8): ``"sma"``: L8's simple average as written. ``"rma"``: Wilder's average of the same true
  ranges (``pine_rma``, seeded with the ``pine_sma`` of the first AP values); with ``tr0="hl"`` this is ``ta.atr(AP)``
  exactly. Another ATR on every bar, hence another line.
* ``tr0`` (trap 2, L8): ``"na"``: the variable ``ta.tr`` is ``ta.tr(false)``, na on bar 0. ``"hl"``: high - low on
  bar 0 (``ta.tr(true)``, the house ``true_range``): the ATR, the levels and the line start one bar earlier (bar 13),
  so the zero-line state and every value up to the merge bar of two starts can change (an up mode on bar 13 replaces
  the zero line by that bar's upT); from bar AP on the SMA windows no longer hold bar 0.
* ``sma_order`` (trap 3, L8): ``"pine"``: ``pine_sma``'s order (each value divided by AP, then added from this bar
  back). ``"running"``: a running sum, seeded with the first full window added oldest first, then ``(s + x[t]) -
  x[t-AP]`` on each later bar, divided by AP: last-bit differences (about 1e-16 relative), which can flip an exact
  ``upT < p`` test only where the two numbers agree to the last bit. Only with ``atr_ma="sma"``.
* ``switch_strict`` (trap 4, L15): ``False``: ``>= 50``. ``True``: ``> 50``: changes only the bars whose oscillator is
  exactly 50 (upper == lower, or an RSI of exactly 50).
* ``mfi_change`` (trap 5, L15): ``"hlc3"``: the flow's side is the sign of ``ta.change(hlc3)`` (``pine_mfi`` with
  ``src = hlc3``). ``"close"``: the sign of ``ta.change(close)``; the flow itself stays ``volume * hlc3``. Other flows
  wherever the close and hlc3 move in different directions (or one of them not at all).
* ``mfi_bar0`` (trap 6): bar 0, where the change is na: ``"both"``: both comparisons are false, so both sums get
  ``volume * hlc3`` (``pine_mfi``). ``"neither"``: the term goes to neither sum (as a zero change). ``"na"``: the
  terms are na, so the sums and the MFI start at bar AP. It touches only the windows that hold bar 0 (``mfi`` on bar
  AP - 1), which the line reads only with ``tr0="hl"``. Bar 0 only: a change that is na on a later bar (hlc3 beyond
  the double range, inf - inf) is Pine's na there under every value (before the reconciliation the reading reached
  those bars too; port B and the spec's trap 6 have bar 0 only).
* ``tp_order`` (trap 7): ``"ltr"``: Pine's ``hlc3`` = ``(high + low + close) / 3`` added left to right. ``"rtl"``:
  ``(high + (low + close)) / 3``: last bits of ``tp`` (and of ``src="hlc3"``), hence of the flows.
* ``sum_order`` (trap 8): ``"pine"``: ``math.sum`` added from this bar back (``tradeiq_ind.math_sum``). ``"running"``:
  the running sum of ``sma_order`` (without the division): last bits of ``upper`` and ``lower``.
* ``mfi_div0`` (trap 9): ``"ieee"``: ``upper / lower`` with lower = 0 < upper is +inf and the MFI is 100 (up mode).
  ``"na"``: every division by zero gives na (Pine turning x / 0 into na): such bars become down mode. 0 / 0 is na under
  both. It covers both divisions of the formula: ``100 / (1 + upper / lower)`` divides by 0 only when the sums have
  opposite signs (the running sums' rounding residues can give that; the MFI is then -inf under IEEE and na here,
  down mode either way). Before the reconciliation only the inner division was covered (port B has both).
* ``nz_prev`` (trap 10, L15): ``"zero"``: ``nz`` makes the previous line 0 where it is na, so the line can
  sit at 0 from bar 14. ``"level"``: this bar's own level of its mode (upT in up mode, downT in down mode): the line
  starts at its first candidate, no zero line, other first raw signals.
* ``cross_prev_strict`` (trap 12; L23-L24, L45-L51): ``False``: the previous bar's test of a crossover is ``a[1] <=
  b[1]`` (``>=`` for a crossunder) and ``ta.cross`` compares the sides of ``>``. ``True``: a tie on the previous bar is
  no side: ``a[1] < b[1]`` / ``a[1] > b[1]``, and ``ta.cross`` also needs ``a[1] != b[1]``. Moves raw signals after a
  flat stretch of the line (common, step 7), and crosses after a bar whose price equals the line.
* ``barssince_base`` (trap 14, L27-L30): ``0``: ``ta.barssince`` is 0 on the event bar. ``1``: counting from 1. It
  shifts K1, K2, O1 and O2 alike, so it changes no label or alarm (a test shows it). Counting the O's alone from 1 is
  the ``label_filter="alternate"`` reading.
* ``barssince_none`` (trap 14): ``"na"``: na before the first event. ``"zero"``: 0 before it: other labels near the
  start (a raw buy repeated before the first raw sell is then labelled).
* ``label_filter`` (trap 15, L32, L34, L37-L38): ``"script"``: ``O1 > K2`` / ``O2 > K1`` (w >= v + 2). ``"alternate"``:
  ``O1 >= K2`` / ``O2 >= K1``, i.e. "the last raw signal before this one was of the other side" (w >= v + 1): it
  differs whenever a raw signal comes exactly one bar after one of the other side. The Confirmed alarms keep L40-L41's
  ``>`` (they are ``confirmed``'s).
* ``confirmed`` (trap 16, L40-L41): ``"script"``: as written. ``"label_lag"``: the Potential alarm of the previous bar
  (the label shifted by one bar): it differs on w = v + 2 and where a raw signal of the other side falls on bar t.

The readings compose (each keyword changes only its own step).

Not readings (the script is unambiguous; each is guarded by a test, no keyword): the right-associative ternaries
(trap 11); only the chosen oscillator runs, and computing both would be harmless (trap 13); no rounding to
``precision=2`` (trap 18); labels repeat a side (trap 17, a rule's matter); the volume source (trap 20, the caller's
``v``); the data start (trap 19, the caller's first bar). The RSI branch is study 1's verified ``tradeiq_ind.rsi`` (the
SMA seed and its 100 / 0 guard), as the specification states; the script calls no ``ta.atr``, ``ta.supertrend``,
pivot or ``request.security`` (trap 21).

What is known when (no look-ahead)
----------------------------------
Every value of bar t uses bars 0..t only and is final at the close of bar t: the true range reads the high, low and
close of t and the close of t - 1, the ATR the true ranges of t-13..t, the MFI the hlc3 and volumes of t-13..t (and
the hlc3 of t-14), the line its own previous value, the signals the line of t-3..t, the counters the signals up to t.
The Confirmed alarms of bar t confirm the raw signal of bar t-1; the "After Bar Close" alerts of bar t report the
crosses of bar t-1. No ``request.security``, no pivots, no offsets, no ``barstate`` branch, no ``var``: nothing
repaints on closed bars (on TradingView's realtime bar the line, the raw signals and the Potential alarms can appear
and vanish before the close; ``ta.barssince``'s repaint warning concerns that bar only). Removing the bars after t
changes nothing up to t (tested).

The data start matters for a while (spec section 6, trap 19): the ATR and the MFI are exact 14-bar windows, the same
for two starts from the 14th bar of the later one on, but the line has path memory: two starts give the same line from
the first bar on which it ratchets past both runs' levels (an up-mode bar whose upT is above both, or a down-mode bar
whose downT is below both), and the labels once both runs have seen the same latest raw buy and raw sell. The RSI
branch's averages forget their seed as (13/14)^k. Run from the data start; the merge bar of two starts is measured in
the porting notes.

Data: ``v`` is the volume of the chart bars: Exness tick volume for gold, Binance BTCUSDT spot volume for BTC
(``Context.volume``; an hour without a kline has volume 0 and adds nothing to either sum), Exness BTC tick volume as a
sensitivity (``Context.volume(tf, "tick")``). NaN, infinite or negative volumes are refused (TradingView's na volume of
a symbol without volume, which pins the line at 0, is what ``novolumedata`` is for).

``ta.mfi`` and ``ta.barssince`` have no verified house port yet (PREREG 5.6 plans them in ``tradeiq3_ind_common.py``,
which does not exist when this is written): they are this module's ``mfi`` and ``barssince``, public so that a common
module can take them over unchanged.

Speed: about 15 ms for 77,000 bars (BTC 1H since 2018) with the MFI switch, about 25 ms with the RSI switch (study 1's
``rma`` is a Python loop); the numba loop takes about 0.3 ms after a first compilation of about 0.5 s (then cached by
numba).
"""

from __future__ import annotations

import math
import numbers
from typing import Dict, Tuple

import numpy as np
from numba import njit

from . import tradeiq_ind as I

__all__ = ["KEYS", "FLOAT_KEYS", "INT_KEYS", "BOOL_KEYS", "NA_INT", "DEFAULTS", "READINGS", "CHOICES", "SOURCES",
           "source", "true_range", "mfi", "barssince", "alpha_line", "labels", "at"]

NAN = math.nan
NA_INT = -1                        # Pine's na in the integer keys (ta.barssince never returns a negative count)

KEYS = ("tr", "atr", "upT", "downT", "tp", "upper", "lower", "mfi", "rsi", "up_mode", "at", "at2", "color",
        "raw_buy", "raw_sell", "K1", "K2", "O1", "O2", "BUY", "SELL", "potential_buy", "potential_sell",
        "confirmed_buy", "confirmed_sell", "price_cross", "candle_over", "candle_under", "price_cross_after",
        "candle_over_after", "candle_under_after")
FLOAT_KEYS = ("tr", "atr", "upT", "downT", "tp", "upper", "lower", "mfi", "rsi", "at", "at2")
INT_KEYS = ("K1", "K2", "O1", "O2")                                    # int64, NA_INT for na
BOOL_KEYS = tuple(k for k in KEYS if k not in FLOAT_KEYS + INT_KEYS + ("color",))     # "color" is int8

DEFAULTS = {                       # the script's inputs that compute (line of each input)
    "coeff": 1.0,                  # L6 "Multiplier" (a float input, default 1, step 0.1, no bounds)
    "ap": 14,                      # L7 "Common Period": the SMA of the true range and the MFI / RSI length
    "src": "close",                # L9, default close: the RSI's source input (the RSI branch only; the MFI reads hlc3)
    "showsignalsk": True,          # L10 "Show Signals?": gates the BUY / SELL labels only (not the alerts)
    "novolumedata": False,         # L11 "Change calculation (no volume data)?": False = MFI, True = RSI
}
# L5's timeframe='' is the chart's timeframe (no request.security); the script has no other input.

READINGS = {                       # spec_alphatrend.md section 9; the default is the script as written
    "atr_ma": "sma",               # trap 1: ta.sma of the true range ("sma") or Wilder's rma ("rma")
    "tr0": "na",                   # trap 2: ta.tr on bar 0 is na ("na", ta.tr(false)) or high - low ("hl")
    "sma_order": "pine",           # trap 3: pine_sma's order ("pine") or a running sum ("running")
    "switch_strict": False,        # trap 4: mfi >= 50 (False) or > 50 (True)
    "mfi_change": "hlc3",          # trap 5: the flow's side from ta.change(hlc3) ("hlc3") or ta.change(close)
    "mfi_bar0": "both",            # trap 6: bar 0's na change puts the term in both sums, "neither", or "na"
    "tp_order": "ltr",             # trap 7: hlc3 = ((h + l) + c) / 3 ("ltr") or (h + (l + c)) / 3 ("rtl")
    "sum_order": "pine",           # trap 8: math.sum from this bar back ("pine") or a running sum ("running")
    "mfi_div0": "ieee",            # trap 9: upper / 0 = +inf ("ieee") or na ("na")
    "nz_prev": "zero",             # trap 10: an na previous line is 0 ("zero", nz) or this bar's own level ("level")
    "cross_prev_strict": False,    # trap 12: a[1] <= b[1] in a crossover (False) or a[1] < b[1] (True)
    "barssince_base": 0,           # trap 14: ta.barssince is 0 on the event bar (0) or 1 (1)
    "barssince_none": "na",        # trap 14: na before the first event ("na") or 0 ("zero")
    "label_filter": "script",      # trap 15: O1 > K2 ("script", w >= v + 2) or O1 >= K2 ("alternate", w >= v + 1)
    "confirmed": "script",         # trap 16: L40-L41 as written ("script") or the Potential alarm one bar later
}

CHOICES = {
    "atr_ma": ("sma", "rma"),
    "tr0": ("na", "hl"),
    "sma_order": ("pine", "running"),
    "mfi_change": ("hlc3", "close"),
    "mfi_bar0": ("both", "neither", "na"),
    "tp_order": ("ltr", "rtl"),
    "sum_order": ("pine", "running"),
    "mfi_div0": ("ieee", "na"),
    "nz_prev": ("zero", "level"),
    "barssince_base": (0, 1),
    "barssince_none": ("na", "zero"),
    "label_filter": ("script", "alternate"),
    "confirmed": ("script", "label_lag"),
}

SOURCES = ("open", "high", "low", "close", "hl2", "hlc3", "ohlc4", "hlcc4")    # Pine v5's built-in price sources

SWITCH_LEVEL = 50.0                # L15: ... >= 50 (a constant, not an input)


# ───────────────────────────── input checks ─────────────────────────────

def _series(x, name: str) -> np.ndarray:
    a = np.array(x, dtype=np.float64)              # a copy: the caller's array is never modified
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D series is expected, got shape {a.shape}")
    return a


def _int(n, name: str) -> int:
    """An ``input.int`` used as a length: an integer >= 1 (an integral float such as 14.0 is accepted, a bool is
    not)."""
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, numbers.Real):
        raise ValueError(f"{name}: an integer >= 1 is expected, got {n!r}")
    f = float(n)
    if not (math.isfinite(f) and f >= 1.0 and f.is_integer()):
        raise ValueError(f"{name}: an integer >= 1 is expected, got {n!r}")
    return int(f)


def _num(x, name: str) -> float:
    """An ``input.float`` without bounds (the script sets none): any finite number."""
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, numbers.Real):
        raise ValueError(f"{name}: a finite number is expected, got {x!r}")
    f = float(x)
    if not math.isfinite(f):
        raise ValueError(f"{name}: a finite number is expected, got {x!r}")
    return f


def _flag(x, name: str) -> bool:
    if not isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: True or False is expected, got {x!r}")
    return bool(x)


def _choice(x, name: str):
    """One of ``CHOICES[name]``: a string, or for ``barssince_base`` an integer 0 or 1 (a bool is refused)."""
    opts = CHOICES[name]
    if name == "barssince_base":
        ok = isinstance(x, numbers.Integral) and not isinstance(x, (bool, np.bool_)) and int(x) in opts
    else:
        ok = isinstance(x, str) and x in opts
    if not ok:
        raise ValueError(f"{name}: one of {opts} is expected, got {x!r}")
    return int(x) if name == "barssince_base" else x


def _bool_series(x, name: str) -> np.ndarray:
    a = np.array(x)
    if a.ndim != 1 or (a.size and a.dtype != np.bool_):
        raise ValueError(f"{name}: a 1-D bool series is expected, got dtype {a.dtype} and shape {a.shape}")
    return a.astype(np.bool_)


# ───────────────────────────── Pine primitives ─────────────────────────────

def source(o, h, l, c, src: str = "close", tp_order: str = "ltr") -> np.ndarray:
    """
    The price source ``src`` (L9: a source input, the close by default) as Pine v5's built-ins: ``hl2 = (high + low) /
    2``, ``hlc3 = (high + low + close) / 3``, ``ohlc4 = (open + high + low + close) / 4``, ``hlcc4 = (high + low + close
    + close) / 4`` (added left to right, then one division), or one of the four prices. ``tp_order="rtl"`` (trap 7)
    computes ``hlc3`` as ``(high + (low + close)) / 3`` instead. The bars are taken as given (no checks beyond
    ``at``'s).
    """
    if not isinstance(src, str) or src not in SOURCES:
        raise ValueError(f"src: one of {SOURCES} is expected, got {src!r}")
    if tp_order not in CHOICES["tp_order"]:
        raise ValueError(f"tp_order: one of {CHOICES['tp_order']} is expected, got {tp_order!r}")
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    if src == "hl2":
        return (h + l) / 2.0
    if src == "hlc3":
        return ((h + l) + c) / 3.0 if tp_order == "ltr" else (h + (l + c)) / 3.0
    if src == "ohlc4":
        return (o + h + l + c) / 4.0
    if src == "hlcc4":
        return (h + l + c + c) / 4.0
    return {"open": o, "high": h, "low": l, "close": c}[src].copy()


def true_range(h, l, c, tr0: str = "na") -> np.ndarray:
    """``ta.tr`` (L8): the built-in variable is ``ta.tr(false)``, ``max(high - low, abs(high - close[1]), abs(low -
    close[1]))`` and na on bar 0 (``tr0="na"``); ``tr0="hl"`` gives ``ta.tr(true)``, high - low on bar 0 (trap 2).
    Study 1's ``tradeiq_ind.true_range`` (``ta.tr(true)``) with bar 0 blanked."""
    if tr0 not in CHOICES["tr0"]:
        raise ValueError(f"tr0: one of {CHOICES['tr0']} is expected, got {tr0!r}")
    tr = I.true_range(h, l, c)
    # math.max of +0.0 and -0.0 is +0.0 whatever the order (IEEE 754-2019's maximum; the study's reading, porting/
    # st.md section 5). numpy's maximum does that on arm64 but not on every platform, and the max of bar t >= 1 can
    # only be -0.0 as max(-0.0, +0.0, +0.0) (high -0.0, low +0.0: the abs terms are never -0.0), so adding +0.0 there
    # gives the rule everywhere; it changes no other value. Bar 0 ("hl") is high - low itself, no max.
    tr[1:] += 0.0
    if len(tr) and tr0 == "na":
        tr[0] = NAN
    return tr


@njit(cache=True)
def _running_sum_nb(x, n, f):
    """The running sum of ``x`` over ``n`` values, ``x`` valid from index ``f`` on: the first full window added oldest
    first (``s = 0.0; s = s + x[j]`` for j = f .. f + n - 1, its value at f + n - 1), then ``s = s + x[t]`` and ``s =
    s - x[t - n]`` on each later bar; NaN before f + n - 1."""
    m = x.shape[0]
    out = np.empty(m)
    out[:] = np.nan
    if f + n - 1 < m:
        s = 0.0
        for j in range(f, f + n):
            s = s + x[j]
        out[f + n - 1] = s
        for t in range(f + n, m):
            s = s + x[t]
            s = s - x[t - n]
            out[t] = s
    return out


def _window_sum(x: np.ndarray, n: int, order: str) -> np.ndarray:
    """``math.sum(x, n)``: ``"pine"`` = ``tradeiq_ind.math_sum`` (added from this bar back, na until n values exist);
    ``"running"`` = ``_running_sum_nb``. Leading na only (raises otherwise, as the house helpers do)."""
    if order == "pine":
        return I.math_sum(x, n)
    a = np.asarray(x, np.float64)
    ok = np.flatnonzero(~np.isnan(a))
    f = int(ok[0]) if ok.size else len(a)
    if f < len(a) and np.isnan(a[f:]).any():
        raise ValueError("a running sum over a series with an na after its first value is not ported")
    return _running_sum_nb(a, n, f)


def mfi(tp, volume, length: int = 14, change=None, bar0: str = "both", sum_order: str = "pine",
        div0: str = "ieee") -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    ``ta.mfi(tp, length)`` with the chart's ``volume``, as TradingView's reference ``pine_mfi``:

        upper = math.sum(volume * (ta.change(src) <= 0.0 ? 0.0 : src), length)
        lower = math.sum(volume * (ta.change(src) >= 0.0 ? 0.0 : src), length)
        mfi   = 100.0 - (100.0 / (1.0 + upper / lower))

    Returns ``(upper, lower, mfi)``, float64 arrays of ``len(tp)``. ``change`` is the series whose sign sorts the flows
    (default ``ta.change(tp)``; the reading ``mfi_change="close"`` passes ``ta.change(close)``); a zero change adds to
    neither sum. Where the change is na both comparisons are false and both terms are ``volume * tp``; ``bar0`` is
    the reading of trap 6 for bar 0's na change: ``"both"`` (that rule), ``"neither"`` puts 0 in both, ``"na"`` makes
    both terms na (the sums then start one bar later). A later na change (an overflowed ``tp``) keeps the rule.
    ``sum_order`` is ``_window_sum``'s; ``div0="ieee"``: lower = 0 < upper gives +inf and 100, 0 / 0 gives NaN;
    ``div0="na"``: every division by zero gives NaN (trap 9), the inner ``upper / lower`` and the outer ``100 / (1 +
    upper / lower)`` alike (the outer one divides by 0 only when the sums have opposite signs, which the running sums'
    rounding residues can give). The volume is taken as given (``at`` checks it).
    """
    s = _series(tp, "tp")
    vol = _series(volume, "volume")
    if len(vol) != len(s):
        raise ValueError(f"volume: {len(vol)} values against {len(s)}")
    n = _int(length, "length")
    for x, k in ((bar0, "mfi_bar0"), (sum_order, "sum_order"), (div0, "mfi_div0")):
        if x not in CHOICES[k]:
            raise ValueError(f"{k}: one of {CHOICES[k]} is expected, got {x!r}")
    d = s - I.hist(s, 1) if change is None else _series(change, "change")
    if len(d) != len(s):
        raise ValueError(f"change: {len(d)} values against {len(s)}")
    with np.errstate(invalid="ignore"):
        pos = vol * np.where(d <= 0.0, 0.0, s)                     # na <= 0 is false: the term counts
        neg = vol * np.where(d >= 0.0, 0.0, s)
    if bar0 != "both" and len(d) and np.isnan(d[0]):              # trap 6 is bar 0's na change only
        pos[0] = 0.0 if bar0 == "neither" else NAN
        neg[0] = 0.0 if bar0 == "neither" else NAN
    upper = _window_sum(pos, n, sum_order)
    lower = _window_sum(neg, n, sum_order)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = upper / lower
        if div0 == "na":                                           # every x / 0 is na: both divisions
            ratio = np.where(lower == 0.0, NAN, ratio)
        den = 1.0 + ratio
        if div0 == "na":
            den = np.where(den == 0.0, NAN, den)
        mf = 100.0 - (100.0 / den)
    return upper, lower, mf


def barssince(cond, base: int = 0, none: str = "na") -> np.ndarray:
    """``ta.barssince(cond)`` (trap 14): the number of bars since the latest bar where ``cond`` was true, 0 on that bar
    (``base`` added: 1 counts from 1), ``NA_INT`` before the first such bar (``none="zero"``: 0). int64."""
    c = _bool_series(cond, "cond")
    base = _choice(base, "barssince_base")
    none = _choice(none, "barssince_none")
    n = len(c)
    idx = np.arange(n, dtype=np.int64)
    last = np.maximum.accumulate(np.where(c, idx, -1)) if n else idx
    return np.where(last >= 0, idx - last + base, NA_INT if none == "na" else 0).astype(np.int64)


def _hist_bool(x: np.ndarray) -> np.ndarray:
    """``x[1]`` of a bool series: the previous bar's value, false on bar 0 (not an event)."""
    out = np.zeros(len(x), np.bool_)
    out[1:] = x[:-1]
    return out


def _hist_int(x: np.ndarray) -> np.ndarray:
    """``x[1]`` of an integer series: ``NA_INT`` on bar 0 (Pine's history before the first bar is na)."""
    out = np.full(len(x), NA_INT, np.int64)
    out[1:] = x[:-1]
    return out


def _above(x: np.ndarray, y: np.ndarray, ge: bool = False) -> np.ndarray:
    """``x > y`` (``x >= y`` with ``ge``) on counts, false where either is na (``NA_INT``)."""
    ok = (x != NA_INT) & (y != NA_INT)
    return ok & ((x >= y) if ge else (x > y))


def labels(raw_buy, raw_sell, showsignalsk: bool = True, barssince_base: int = 0, barssince_none: str = "na",
           label_filter: str = "script", confirmed: str = "script") -> Dict[str, np.ndarray]:
    """
    L27-L41 on given raw signals: the counters ``K1``, ``K2``, ``O1``, ``O2`` (int64, ``NA_INT`` for na), the labels
    ``BUY`` / ``SELL``, the Potential and the Confirmed alarms (bool), under the readings of ``at`` (traps 14-16). The
    raw signals are the script's ``buySignalk`` / ``sellSignalk``: bool series of one length (the script never has
    both on one bar; nothing here needs that).
    """
    b = _bool_series(raw_buy, "raw_buy")
    s = _bool_series(raw_sell, "raw_sell")
    if len(b) != len(s):
        raise ValueError(f"raw_buy, raw_sell: {len(b)} values against {len(s)}")
    show = _flag(showsignalsk, "showsignalsk")
    base = _choice(barssince_base, "barssince_base")
    none = _choice(barssince_none, "barssince_none")
    label_filter = _choice(label_filter, "label_filter")
    confirmed = _choice(confirmed, "confirmed")
    k1 = barssince(b, base, none)                                      # L27
    k2 = barssince(s, base, none)                                      # L28
    b1, s1 = _hist_bool(b), _hist_bool(s)                              # the previous bar's raw buy and raw sell
    o1 = barssince(b1, base, none)                                     # L29
    o2 = barssince(s1, base, none)                                     # L30
    ge = label_filter == "alternate"
    pot_buy = b & _above(o1, k2, ge)                                   # L37 (L32 without showsignalsk)
    pot_sell = s & _above(o2, k1, ge)                                  # L38
    if confirmed == "script":
        conf_buy = b1 & _above(_hist_int(o1), k2)                      # L40: the raw buy of t-1, O1[t-1] > K2[t]
        conf_sell = s1 & _above(_hist_int(o2), k1)                     # L41
    else:
        conf_buy, conf_sell = _hist_bool(pot_buy), _hist_bool(pot_sell)
    return {
        "K1": k1, "K2": k2, "O1": o1, "O2": o2,
        "BUY": pot_buy & show, "SELL": pot_sell & show,                # L32, L34
        "potential_buy": pot_buy, "potential_sell": pot_sell,
        "confirmed_buy": conf_buy, "confirmed_sell": conf_sell,
    }


# ───────────────────────────── the line (L15) ─────────────────────────────

@njit(cache=True)
def _line_nb(up_mode, up_t, down_t, nz_level):
    """
    L15 per bar: p is the previous bar's line, or 0 where that is na (``nz``; ``nz_level``: this bar's own level of
    its mode instead of 0); then up mode gives p if upT < p, else upT, and down mode p if downT > p, else downT (a
    comparison with na is false, so an na candidate is taken). Only comparisons and selections: every output is an
    input or 0.0, bit for bit.
    """
    n = up_t.shape[0]
    out = np.empty(n)
    prev = np.nan                  # the previous bar's line: na on bar 0
    for t in range(n):
        if prev == prev:
            p = prev
        elif nz_level:
            p = up_t[t] if up_mode[t] else down_t[t]
        else:
            p = 0.0
        if up_mode[t]:
            x = up_t[t]
            a = p if x < p else x
        else:
            x = down_t[t]
            a = p if x > p else x
        out[t] = a
        prev = a
    return out


def alpha_line(up_mode, up_t, down_t, nz_prev: str = "zero") -> np.ndarray:
    """The AlphaTrend line (L14-L15) from the switch and the two candidate levels; ``nz_prev`` as in ``at`` (trap
    10). float64."""
    m = _bool_series(up_mode, "up_mode")
    u, d = _series(up_t, "up_t"), _series(down_t, "down_t")
    if not len(m) == len(u) == len(d):
        raise ValueError(f"up_mode, up_t, down_t: {len(m)}, {len(u)}, {len(d)} values")
    nz_prev = _choice(nz_prev, "nz_prev")
    return _line_nb(m, u, d, nz_prev == "level")


# ───────────────────────────── crosses (L23-L24, L45-L51) ─────────────────────────────

def _crossover(a: np.ndarray, b: np.ndarray, strict: bool) -> np.ndarray:
    """``ta.crossover(a, b)``: study 1's helper (``a > b and a[1] <= b[1]``); ``strict``: ``a[1] < b[1]``."""
    if not strict:
        return I.crossover(a, b)
    a1, b1 = I.hist(a, 1), I.hist(b, 1)
    with np.errstate(invalid="ignore"):
        return (a > b) & (a1 < b1)


def _crossunder(a: np.ndarray, b: np.ndarray, strict: bool) -> np.ndarray:
    """``ta.crossunder(a, b)``: study 1's helper (``a < b and a[1] >= b[1]``); ``strict``: ``a[1] > b[1]``."""
    if not strict:
        return I.crossunder(a, b)
    a1, b1 = I.hist(a, 1), I.hist(b, 1)
    with np.errstate(invalid="ignore"):
        return (a < b) & (a1 > b1)


def _cross(a: np.ndarray, b: np.ndarray, strict: bool) -> np.ndarray:
    """``ta.cross(a, b)``: study 1's helper (``a > b`` differs from ``a[1] > b[1]``, all four non-na); ``strict``: and
    ``a[1] != b[1]`` (a tie on the previous bar is no side)."""
    if not strict:
        return I.cross(a, b)
    a1, b1 = I.hist(a, 1), I.hist(b, 1)
    ok = ~(np.isnan(a) | np.isnan(b) | np.isnan(a1) | np.isnan(b1))
    with np.errstate(invalid="ignore"):
        return ok & ((a > b) != (a1 > b1)) & (a1 != b1)


# ───────────────────────────── the indicator ─────────────────────────────

def at(o, h, l, c, v=None, coeff=1.0, ap=14, src="close", showsignalsk=True, novolumedata=False, atr_ma="sma",
       tr0="na", sma_order="pine", switch_strict=False, mfi_change="hlc3", mfi_bar0="both", tp_order="ltr",
       sum_order="pine", mfi_div0="ieee", nz_prev="zero", cross_prev_strict=False, barssince_base=0,
       barssince_none="na", label_filter="script", confirmed="script") -> Dict[str, np.ndarray]:
    """
    AlphaTrend on one chart's bars (bid OHLC, oldest first, no na) and their volume ``v``, with the script's defaults:
    a dict with the keys ``KEYS`` (the module docstring has each one's definition, first value, source lines and the
    time it is known). ``coeff``, ``ap``, ``src``, ``showsignalsk`` and ``novolumedata`` are the script's inputs
    (L6-L11); the other keywords are the readings of the module docstring, each defaulting to the script as written.
    ``v`` is read only by the MFI switch (``novolumedata=False``), where it is required. Inputs are copied, never
    modified.
    """
    o, h, l, c = (_series(x, k) for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")))
    n = len(c)
    if not len(o) == len(h) == len(l) == n:
        raise ValueError(f"o, h, l, c: series of equal length are expected, got {len(o)}, {len(h)}, {len(l)}, {n}")
    for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")):
        if not np.isfinite(x).all():
            raise ValueError(f"{k}: na or an infinite value at bar {int(np.argmax(~np.isfinite(x)))}; bars are "
                             "expected to be complete")
    coeff = _num(coeff, "coeff")
    ap = _int(ap, "ap")
    if not isinstance(src, str) or src not in SOURCES:
        raise ValueError(f"src: one of {SOURCES} is expected, got {src!r}")
    showsignalsk = _flag(showsignalsk, "showsignalsk")
    novolumedata = _flag(novolumedata, "novolumedata")
    atr_ma, tr0, sma_order, mfi_change, mfi_bar0, tp_order, sum_order, mfi_div0, nz_prev = (
        _choice(x, k) for x, k in ((atr_ma, "atr_ma"), (tr0, "tr0"), (sma_order, "sma_order"),
                                   (mfi_change, "mfi_change"), (mfi_bar0, "mfi_bar0"), (tp_order, "tp_order"),
                                   (sum_order, "sum_order"), (mfi_div0, "mfi_div0"), (nz_prev, "nz_prev")))
    switch_strict = _flag(switch_strict, "switch_strict")
    cross_prev_strict = _flag(cross_prev_strict, "cross_prev_strict")
    barssince_base = _choice(barssince_base, "barssince_base")
    barssince_none, label_filter, confirmed = (
        _choice(x, k) for x, k in ((barssince_none, "barssince_none"), (label_filter, "label_filter"),
                                   (confirmed, "confirmed")))
    if novolumedata:
        if v is not None and np.shape(v) != (n,):
            raise ValueError(f"v: a 1-D series of {n} values is expected (it is not read with novolumedata), got "
                             f"shape {np.shape(v)}")
        vol = None
    else:
        if v is None:
            raise ValueError("v: the volume is required by the MFI switch (L15); pass novolumedata=True for the "
                             "script's RSI switch")
        vol = _series(v, "v")
        if len(vol) != n:
            raise ValueError(f"v: {len(vol)} values against {n} bars")
        if not (np.isfinite(vol).all() and (vol >= 0.0).all()):
            bad = int(np.argmax(~(np.isfinite(vol) & (vol >= 0.0))))
            raise ValueError(f"v: a finite volume >= 0 is expected on every bar, got {vol[bad]!r} at bar {bad}")

    # L8: the ATR, the simple AP-bar average of the true range
    tr = true_range(h, l, c, tr0)
    if atr_ma == "rma":
        atr = I.rma(tr, ap)
    elif sma_order == "pine":
        atr = I.sma(tr, ap)
    else:
        atr = _window_sum(tr, ap, "running") / ap
    # L12-L13: the candidate levels, the product first
    prod = atr * coeff
    up_t = l - prod
    down_t = h + prod
    # L15, the switch: the RSI of src (novolumedata) or the MFI of hlc3, over AP bars, >= 50 (one call runs, trap 13)
    tp = source(o, h, l, c, "hlc3", tp_order)
    if novolumedata:
        rsi = I.rsi(source(o, h, l, c, src, tp_order), ap)
        upper, lower, mf = np.full(n, NAN), np.full(n, NAN), np.full(n, NAN)
        osc = rsi
    else:
        ch = None if mfi_change == "hlc3" else c - I.hist(c, 1)
        upper, lower, mf = mfi(tp, vol, ap, ch, mfi_bar0, sum_order, mfi_div0)
        rsi = np.full(n, NAN)
        osc = mf
    with np.errstate(invalid="ignore"):
        up_mode = (osc > SWITCH_LEVEL) if switch_strict else (osc >= SWITCH_LEVEL)
    # L14-L15: the line
    line = _line_nb(up_mode, up_t, down_t, nz_prev == "level")
    # L17, L19: the lagged line and the fill colour (display)
    line1, line2, line3 = I.hist(line, 1), I.hist(line, 2), I.hist(line, 3)
    with np.errstate(invalid="ignore"):
        color = np.where(line > line2, 1, np.where(line < line2, -1, np.where(line1 > line3, 1, -1))).astype(np.int8)
    # L23-L24: the raw signals
    raw_buy = _crossover(line, line2, cross_prev_strict)
    raw_sell = _crossunder(line, line2, cross_prev_strict)
    # L27-L41: the counters, the labels and the alarms
    lab = labels(raw_buy, raw_sell, showsignalsk, barssince_base, barssince_none, label_filter, confirmed)
    # L45-L51: the price and candle crosses, and their "After Bar Close" copies on bars t-1 and t-2
    c1, l1, h1 = I.hist(c, 1), I.hist(l, 1), I.hist(h, 1)
    out = {
        "tr": tr, "atr": atr, "upT": up_t, "downT": down_t, "tp": tp, "upper": upper, "lower": lower, "mfi": mf,
        "rsi": rsi, "up_mode": up_mode, "at": line, "at2": line2, "color": color,
        "raw_buy": raw_buy, "raw_sell": raw_sell,
    }
    out.update(lab)
    out.update({
        "price_cross": _cross(c, line, cross_prev_strict),                     # L45
        "candle_over": _crossover(l, line, cross_prev_strict),                 # L46
        "candle_under": _crossunder(h, line, cross_prev_strict),               # L47
        "price_cross_after": _cross(c1, line1, cross_prev_strict),             # L49
        "candle_over_after": _crossover(l1, line1, cross_prev_strict),         # L50
        "candle_under_after": _crossunder(h1, line1, cross_prev_strict),       # L51
    })
    return {k: out[k] for k in KEYS}
