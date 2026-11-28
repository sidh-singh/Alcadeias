"""
Volume SuperTrend AI (Zeiierman, Pine v6), port A: the volume-weighted centre, the ATR bands after their ratchet, the
direction and the line, the two trend averages and each bar's label, the weighted k-nearest-neighbours vote and its
colour state, and the circles and triangles, for every chart bar.

    from backtesting.research import tradeiq2_market as M2, tradeiq3_ind_vst as VST
    mk = M2.load("BTCUSDm", end="2026-11-13")             # nothing after the study's development end is loaded
    ctx = M2.Context(mk)
    b = ctx.bars("4H")                                    # 1H, 4H and 1D
    out = VST.vst(b.o, b.h, b.l, b.c, ctx.volume("4H"))   # gold: tick volume; BTC: Binance BTCUSDT volume
    out["tri_up"], out["tri_dn"]  # bool per bar: the triangles (l.180-181), the video's buy / sell, known at the close
    out["dir"]                    # int8: -1 UP (the line is the lower band), +1 down: ta.supertrend's sign
    out["state"]                  # int8: the AI colour: +1 bullish (knn == 1), -1 bearish (knn == 0), 0 neutral

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (study 4, section 6.7 and reading 18; this port does not
depend on it: it ports the script as written and exposes every reading of the specification as a keyword whose
default is the script's literal behaviour). The specification is
``backtest_results/tradeiq_supertrend/survey/spec_vstai.md`` (its trap numbers are cited below). The script is "Volume
SuperTrend AI (Zeiierman)" (l.5; Pine v6, 195 lines, (c) Zeiierman, CC BY-NC-SA 4.0, so the study's rows on it are
research and information only, PREREG 6.7), the owner's copy ``Volume SuperTrend AI Indicator.rtf``. Line numbers
(l.) are those of its plain-text conversion (``textutil -convert txt -stdout``). The source itself is not in this
repository: this module restates its logic in its own code. Port A (this module, the production port) and port B
(``tests/tradeiq3_oracle_vst.py``) are written independently from the source and the specification. About 68 of the
script's lines compute (l.25, 56-61, 63-83, 87-96, 100-137, 141-142, 146, 178-181); the rest are inputs, tooltips,
plots, the cloud and alerts.

Status: reconciled with port B (``tests/test_tradeiq3_ind_vst.py``; the notes are ``backtest_results/
tradeiq_supertrend/porting/vst.md``): every key bit for bit on synthetic bars and on the real 1H / 4H / 1D bars of
gold and BTC (both BTC volumes) from each data start to 2026-11-13, under the defaults and under every shared reading.
The reconciliation's one mismatch was in port B (an overflow's na in ``ta.ema`` / ``ta.rma``); this port gained the
reading ``centre`` there (port B's reading 1, the plan's control VS-H).

The contract (both ports)
-------------------------
``vst(o, h, l, c, v=None, k=3, n_=10, knn_price_len=20, knn_st_len=100, aisignals=True, length=10, factor=3.0,
ma_src="WMA", up_col="lime", dn_col="red", ne_col="blue", **readings)`` returns a dict with exactly the keys ``KEYS``,
each an array of ``len(c)`` values, one per bar, oldest first, each the value at that bar's close (every value is
final at the close of its bar). ``v`` (the volume) is required although the shared signature gives it a default: the
centre reads it (only ``centre="hl2"``, which reads none, accepts ``v=None``, and then ``wcv`` and ``wv`` are NaN).
"First" is the first bar with a value under the defaults (bar 0 = the first bar given).

============ ======= ===== ============================================================================================
key          dtype   first value (the script's names; defaults shown)
============ ======= ===== ============================================================================================
``wcv``      float64 9     the centre's numerator: the ``maSrc`` average over ``len`` bars of close x volume (l.56-61),
                           by default its WMA (l.59)
``wv``       float64 9     the centre's denominator: the same average of the volume (the WMA by default)
``vw``       float64 9     the centre ``vwma`` = wcv / wv (l.56-61): each average finished, then one division. NaN on
                           a bar whose window holds only zero volumes (0 / 0)
``atr``      float64 9     the ATR over ``len`` bars (l.63): Wilder's RMA of the true range (bar 0: high - low),
                           seeded with the SMA of the first 10 true ranges
``lo``       float64 0     ``lowerBand`` after l.69: the raw band of l.65 (the centre minus ``factor`` x ATR), held
                           at the previous final band unless it rises above it or the previous close fell below it.
                           0.0 on bars 0-8 (the ``nz`` fallback of l.66 holds it), the band from bar 9
``hi``       float64 0     ``upperBand`` after l.70, the mirror: 0.0 on bar 0, NaN on bars 1-8 (the previous close is
                           above the 0.0 fallback, so the na raw band is taken), the band from bar 9
``dir``      int8    0     ``direction`` (l.72-81): -1 = UP (the line is the lower band), +1 = down: ``ta.supertrend``'s
                           sign, the opposite of the study's other Supertrends. +1 on bars 0-9 (the previous bar's
                           ATR is na); never na
``st``       float64 0     ``superTrend`` (l.83): ``lo`` where dir is -1, else ``hi``: 0.0 on bar 0, NaN on bars 1-8,
                           the line from bar 9
``price``    float64 19    ``price`` (l.87): the WMA of the close over ``KNN_PriceLen`` = 20 bars
``st_wma``   float64 108   ``sT`` (l.88): the WMA of the line over ``KNN_STLen`` = 100 bars, NaN while any of its 100
                           values is na (the reference WMA), so from bar 9 + 99 (bar 107 under ``wma_na="skip"`` or
                           ``"fill"``)
``lab``      int8    0     the bar's label (l.95): 1 where ``price`` is strictly above ``sT``, else 0; 0 while either
                           is na, so 0 on bars 0-107
``knn``      float64 11    ``label_`` (l.141-142), the vote of ``knn_weighted`` (l.105-137) on the current line
                           value: the distance-weighted mean label of the k = 3 nearest of the last n = 10 line
                           values, the current one included. NaN while one of the k nearest positions holds an na
                           distance (bars 0-10)
``nb1``      int8    0     the lag (bars back, 0 .. n - 1) of the 1st position after the sort (l.116-125): 0 (the bar
                           itself) wherever ``st`` is a number, under the script's tie order
``nb2``      int8    0     the lag of the 2nd position
``nb3``      int8    0     the lag of the 3rd position (-1 where the window has fewer positions, n < 3)
``tie``      bool    -     the k-th and (k+1)-th sorted distances are equal (both numbers): a tie at the vote's
                           boundary, where the tie order decides which bar votes; False where k = n
``state``    int8    0     ``col`` (l.146) as a state: +1 (``upCol``) where knn == 1 exactly, -1 (``dnCol``) where knn
                           == 0 exactly, 0 (``neCol``) otherwise, na included. 0 on bars 0-10, -1 from bar 11 until a
                           label can be 1 (bar 108)
``start_up`` bool    -     ``Start_TrendUp`` (l.178): the colour is ``upCol`` and, on the bar before, was not
                           ``upCol`` or was ``neCol``: the bullish trend-start circle (the colour turns bullish)
``start_dn`` bool    -     ``Start_TrendDn`` (l.179): the mirror; it fires on bar 11 at the defaults (a warm-up
                           artefact)
``tri_up``   bool    -     ``TrendUp`` (l.180): the direction is -1 and was +1 on the bar before, and ``label_`` is
                           exactly 1: a flip UP on a bar whose own vote is fully bullish (the video's buy); bar 110 at
                           the earliest
``tri_dn``   bool    -     ``TrendDn`` (l.181): a flip down on a bar whose vote is exactly 0; bar 11 at the earliest
============ ======= ===== ============================================================================================

The four signals are and-ed with ``aisignals`` (l.31). With finite bars and volumes the float keys hold no other NaN
than the ones above, unless a window of ``len`` zero volumes makes the centre na ("Data and zero volume"). In general,
with L = ``length`` and F = L - 1 (the ATR's first bar): the centre from F (from bar 0 with ``ma_src="EMA"`` and its
default seed), the raw bands, ``lo``, ``hi`` (for F >= 1) and ``st`` from F; ``dir`` +1 on bars 0..F and the first
possible flip on F + 1; ``price`` from ``knn_price_len - 1``; ``st_wma`` from F + ``knn_st_len`` - 1; ``knn`` from
F + k - 1 (and also on bar 0 itself when k = 1, where the line's 0.0 votes alone). For L <= 2 the line has no na at
all, so ``st_wma`` starts at ``knn_st_len`` - 1 and ``knn`` at k - 1. With L = 1, ``hi`` and ``st`` are 0.0 on bar 0
(its previous close is na, so the 0.0 fallback holds) and the bands from bar 1. ``o`` is checked (same length, finite)
but not read: the open feeds only the cloud (l.154).

What the script computes on each bar, in its order
--------------------------------------------------
Pine rules (``spec_vstai.md`` section 3): ``x[i]`` is the value i bars back, the variable's FINAL value on that bar
(after every ``:=``), na before bar 0; arithmetic with na is na and 0 / 0 is na; in v6 every comparison with na is
false (a bool is never na); ``nz(x)`` is x, or 0. The script declares no ``var``: everything, the arrays included, is
built anew on every bar.

1. n = max(k, n_) (l.25): the vote's window, 10.
2. The centre (l.56-61). The ``switch`` on ``maSrc`` runs only the matching branch and ``maSrc`` is a constant
   input, so one branch runs on every bar. ``'WMA'`` (l.59): the WMA over ``len`` bars of close x volume divided by
   the WMA over ``len`` bars of the volume: the product close x volume rounded once per bar; each ``ta.wma`` as
   TradingView's reference ``pine_wma`` (for i = 0, the current bar, to len - 1: ``weight = (len - i) * len``,
   ``norm += weight``, ``sum += x[i] * weight``; then ``sum / norm``), finished BEFORE the division (trap 2). The other
   branches (sensitivity runs only): ``'SMA'`` ``ta.sma`` as ``pine_sma`` (a rolling VWAP); ``'EMA'`` ``ta.ema``
   (seeded as ``ema_seed`` says); ``'RMA'`` ``ta.rma`` as ``pine_rma``; ``'VWMA'`` ``ta.vwma``, which the reference
   (``pine_vwma``) defines as the SMA of its source x volume over the SMA of the volume, both over ``len`` bars, so
   the bars weigh volume squared.
3. The ATR over ``len`` bars (l.63): ``ta.rma`` of the true range, bar 0's being high - low.
4. The raw bands (l.64-65): ``upperBand`` is the centre plus ``factor`` x ATR, ``lowerBand`` the centre minus it:
   the product rounded, then the sum: two roundings each, no fused multiply-add.
5. ``prevLowerBand`` and ``prevUpperBand`` (l.66-67): the previous bar's FINAL band (after its reassignment at
   l.69-70), or 0.0 when that is na (the one-argument ``nz``: bar 0, the warm-up, a band that became na). Not this
   bar's raw band, as Kivanc's Supertrend has it (trap 4).
6. The ratchet (l.69-70), with LB / UB this bar's raw bands, pL / pU the bands of step 5 and C(t-1) the previous
   close: the lower band is LB if LB > pL or C(t-1) < pL, else pL; the upper band is UB if UB < pU or C(t-1) > pU,
   else pU: the band logic of ``ta.supertrend``. Both bands run on every bar whatever the direction. With an na raw
   band the first test is false, so the band holds unless the previous close is beyond it, in which case it takes
   the na.
7. ``direction`` (an int) and ``superTrend`` (a float) are declared na, and ``prevSuperTrend`` is the previous
   bar's line (l.72-74); then (l.76-81): +1 while the PREVIOUS bar's ATR is na (bars 0-9); else, if
   ``prevSuperTrend`` equals ``prevUpperBand`` (exact equality of the stored values: the previous line was on the
   upper band), -1 when the close is strictly above ``upperBand``, else +1; otherwise +1 when the close is strictly
   below ``lowerBand``, else -1. The close is tested against THIS bar's final bands (step 6), not the previous bar's
   (trap 5).
8. The line ``superTrend`` (l.83): ``lowerBand`` where the direction is -1, else ``upperBand``.
9. ``price``, the WMA of the close over ``KNN_PriceLen`` bars, and ``sT``, the WMA of the line over ``KNN_STLen``
   bars (l.87-88). ``superTrend`` is 0.0 on bar 0 and na on bars 1-8, so under the reference arithmetic ``sT`` starts
   at bar 108 (trap 6).
10. For i = 0 .. n - 1 (l.90-96): data[i] is the line i bars back, and labels[i] is 1 where ``price`` i bars back
    is strictly above ``sT`` i bars back, else 0, so the window includes the current bar (trap 8), and a bar before
    bar 0 has the label 0 (trap 11).
11. ``knn_weighted`` (l.105-137) on the two arrays, k and the current line value x: distance i is |x - data[i]| and
    index i is i; a bubble sort: for i = 0 .. n - 2, for j = 0 .. n - i - 2, when distance j is strictly greater than
    distance j + 1, both arrays swap their entries j and j + 1 (l.116-125). The strict comparison makes it stable:
    equal distances keep their order, so the more recent bar comes first (trap 9); a comparison with na is false, so
    an na distance never moves and nothing passes it (trap 10). Then for the first k positions in sorted order, with
    d the position's distance: the weight w = 1 / (d + 1e-6), the weighted sum gains w times the position's label and
    the total weight gains w (both from 0.0); the vote is the weighted sum over the total weight (l.127-137; trap
    15). The current bar's distance is 0 and its weight 1 / 1e-6 = 1e6 exactly; nothing sorts before it.
12. The colour ``col`` (l.146): ``upCol`` where ``label_`` is exactly 1, else ``dnCol`` where it is exactly 0, else
    ``neCol``: exact equalities (trap 12).
13. ``Start_TrendUp`` (l.178): the colour is ``upCol``, the previous bar's colour was not ``upCol`` or was
    ``neCol``, and ``aisignals`` is on; ``Start_TrendDn`` the mirror with ``dnCol`` (l.179); ``TrendUp``: the
    direction is -1 and was +1 on the bar before, ``label_`` is exactly 1, and ``aisignals`` is on; ``TrendDn``:
    the direction is +1 and was -1 on the bar before, ``label_`` is exactly 0, and ``aisignals`` is on (l.180-181).
    On bar 0 the previous bar's ``col`` and ``direction`` are na, so all four are false (trap 18). The colours are
    inputs read by the logic (trap 13): ported as such, compared by equality; at the defaults they differ,
    ``start_up`` is the state turning +1 and the second alternative (the previous colour was ``neCol``) is
    redundant.
14. Display only, not ported: the line's plots and colour (l.147-150), the cloud (l.152-174; trap 17), the circles'
    and triangles' shapes and their colours ``Bullish_col`` / ``Bearish_col`` (l.32-33, l.183-186), the alerts
    (l.190-195), the tooltips (l.8-19).

How it is computed here: the averages are vectorised in the reference order (one multiply and one add per window
position over all bars at once, then one division: the same floats as a loop over bars); the ATR, SMA, EMA and RMA come
from study 1's verified helpers (``tradeiq_ind``). The band / direction recursion (steps 5-8) is one numba loop that
only compares and selects floats: its outputs are operands, bit for bit. The vote (steps 10-11) is one numba loop per
bar with the literal bubble sort (45 comparisons at n = 10); its only arithmetic is the vote's own, in the script's
order (with labels 0 / 1 the products are exact, so even a fused multiply-add could not change a bit). numba is called
with ``error_model="numpy"`` (IEEE division) and without fast-math.

Readings (``spec_vstai.md`` section 8): keywords, the default being the script as written
--------------------------------------------------------------------------------------------
* ``centre`` (trap 2, l.56-61; added at the reconciliation, port B's reading 1): ``"ratio"``: the script's centre,
  the two averages each finished, then divided. ``"hl2"``: (high + low) / 2, ``ta.supertrend``'s source, with every
  other line of the script unchanged: l.63-83 are then TradingView's reference ``pine_supertrend(3, 10)``, and the
  labels, the vote and the signals run on that line. This is the plan's control VS-H (PREREG 6.7: does the volume
  weighting help?), not a reading of the script. ``wcv`` and ``wv`` stay the script's averages of the volume given
  (NaN when ``v`` is None, which only ``"hl2"`` allows); only ``vw`` changes. The one combined sum of trap 2 stays a
  misreading (port B's ``centre="single"``; last bits only).
* ``nz_fallback`` (traps 3 and 4, l.66-67): ``"zero"``: the one-argument ``nz`` gives 0.0 when the previous final
  band is na. ``"raw"``: this bar's raw band (the two-argument fallback of Kivanc's Supertrend); it is also trap 3's
  "start the bands at na": ``lo``, ``hi`` and ``st`` are NaN on bars 0-8 and equal from bar 9, and nothing else
  changes (under the ``"skip"`` / ``"fill"`` WMA readings also S(107), which ST(0) = 0.0 enters, and through it
  possibly the votes of bars 107-116); after a zero-volume window a band that became na stays na while the centre is
  na, where the 0.0 fallback makes the lower band 0.0 (and can flip the direction, see "Data and zero volume").
* ``flip_band`` (trap 5, l.79, l.81): ``"current"``: the close is tested against this bar's final bands. ``"previous"``:
  against ``prevUpperBand`` / ``prevLowerBand`` (Kivanc-style): other flips wherever the close lies between the two.
* ``start_atr`` (trap 5, l.76): ``"previous"``: +1 while the previous bar's ATR is na. ``"current"``: while this
  bar's ATR is na: +1 on bars 0-8 only, and on bar 9 the else branch (the previous line, NaN, is not the 0.0
  fallback) gives -1 unless the close is below the lower band: a flip on bar 9. The direction and the line agree
  again from the first bar where either flips, ``sT`` 99 bars later.
* ``wma_na`` (trap 6, l.88; every ``ta.wma`` call, but only ``sT`` can see an na: close, volume and their product never
  are): ``"propagate"`` (the reference arithmetic; PREREG reading 18): na while any value of the window is na, so
  ``st_wma`` starts at bar 108 and an na line inside the series blanks it for the next ``KNN_STLen`` bars.
  ``"skip"`` (the reference manual's "na values in the source series are ignored" read as "calculates on the length
  quantity of non-na values", its words for ``ta.atr`` / ``ta.ema``): the WMA of the last ``length`` non-na values,
  carried unchanged over an na bar. ``"fill"`` (PineTS's account of TradingView's native ``ta.wma``, calibrated on
  TradingView's output: an na bar gives na, any other bar the WMA of the last ``length`` BARS with each na replaced by
  the last non-na value before it, once ``length`` non-na values have been seen). ``"skip"`` and ``"fill"`` give the
  same bits at bar 107 (the weighted mean of ST(0) = 0.0 and bars 9-107: biased low by about 0.02 %) and equal the
  reference from 108; they differ from each other only after an na inside the series. At the defaults they can move
  ``lab`` and the vote on bars 107-116 only.
* ``wma_weights`` (trap 7; every ``ta.wma``): ``"reference"``: weight ``(n - i) * n`` (``pine_wma``; study 1's
  ``tradeiq_ind.wma``). ``"plain"``: ``(n - i)``: the same average in exact arithmetic, other last bits on most bars.
  TradingView's native arithmetic is not documented (spec section 10).
* ``ties`` (trap 9, l.118; PREREG reading 18): ``"recent"``: the literal sort (equal distances keep their order: the
  more recent bar votes). ``"oldest"``: equal distances go to the older bar (sorted by distance, then by lag
  descending). The 3rd and 4th distances tie on about two bars in three of a synthetic random walk (one in four or
  five on trending and frozen stretches: the band holds one value for several bars), and the tie order moves the
  state on 1.7-4.2 % of a random walk's bars (the spec measured 1.4-2.6 %).
* ``na_distance`` (trap 10, l.118): ``"barrier"``: the literal sort (an na distance never moves; each run of numbers
  between na is sorted on its own). ``"last"``: na after every number (NumPy's way). The same ``knn`` at the defaults
  (na on bars 0-10 either way; ``nb2`` / ``nb3`` differ on bar 9); it differs with k <= 2 on bar 9, where bar 0's 0.0
  sits behind the barrier, and wherever the line is na inside the series.
* ``ema_seed`` (``ma_src="EMA"`` only, l.58): ``"first"``: ``ta.ema`` seeded with its first value (study 2's PREREG 5,
  study 4's reading 15). ``"sma"``: na for ``len - 1`` bars, then the SMA (what TradingView's runtime appears to do).

Not readings (the script is unambiguous; each is guarded by a test, no keyword): -1 means up (trap 1); the centre is
close x volume and volume averaged separately, then divided, never one combined sum (trap 2; hl2 is the control
``centre="hl2"`` above); the vote
includes the current bar (trap 8); the labels before bar 0 are 0 and can never matter, because their line values are
na, so are their distances, and an na distance among the k voters makes ``knn`` na whatever its label (trap 11);
``knn == 1`` / ``== 0`` exactly, so labels (1, 1, 0) are neutral (trap 12); the vote's arithmetic in sorted order
(trap 15); a triangle reads the flip bar's own vote (trap 16); nothing on bar 0 (trap 18); n = max(k, n_) (trap 14).

Inputs the script cannot run with: k = n_ = 1, i.e. n = 1. Then the outer loop of l.116 runs from 0 to n1 - 2 = -1
with a step of 1, and a Pine ``for`` loop whose end is below its start counts DOWN (TradingView's v6 manual, "Loops":
the direction comes from the two bounds, the step is a positive amount). It runs i = 0 and the inner loop j = 0,
whose test (l.118) reads index 1 of the one-element distances array: an out-of-bounds runtime error on bar 0, and the
indicator stops. ``vst`` refuses n = 1. Every loop range is non-empty and counts up for n >= 2 (l.93, 110, 116-117,
130). The input bounds are the script's (k and n_ 1-100, the two trend lengths 2-500, len >= 1, factor any finite
number).

What is known when (no look-ahead)
----------------------------------
Every value of bar t uses bars 0..t only and is final at the close of bar t: the centre reads the closes and volumes
of bars t - len + 1 .. t, the ATR the bars up to t, the bands the previous bar's bands and close, the direction the
close of t against the bands of t (so no flip level is known a bar ahead: a flip has no exact stop-order version; the
line of t can serve as a trailing level during bar t + 1, a different rule), the averages their windows up to t, the
vote the line and labels of bars t - n + 1 .. t (the current bar's own label at distance 0: self-inclusion, not
look-ahead). No ``request.security``, no pivots, no offsets, no ``barstate`` branch, no ``var``: nothing repaints on
closed bars (on TradingView's realtime bar the close and the volume change with every tick, so the line, the flips, the
colour and the signals can appear and vanish before the close). Removing the bars after t changes nothing up to t
(tested).

The data start matters for a while: the averages are windows of at most 100 bars, the ATR's seed fades as 0.9^k
(below 1e-16 relative after about 350 bars), the ratcheted bands of two runs from different starts join once both have
reset, and at the defaults the warm-up artefacts (the 0.0 line of bar 0, the labels forced to 0 before ``sT`` exists)
are out of the vote from bar 117 (108 + 9). Run from the data start, with at least 500 bars before the first scored
bar.

Data and zero volume
--------------------
``v`` is the volume of the chart bars: Exness tick volume for gold, Binance BTCUSDT spot volume for BTC
(``Context.volume``; an hour without a kline has volume 0), Exness BTC tick volume as a sensitivity
(``Context.volume(tf, "tick")``; a heartbeat, which makes the centre nearly a plain WMA of the close). NaN, infinite or
negative volumes are refused. A window of ``len`` zero volumes makes the centre 0 / 0 = na (spec section 4, step 2):
the raw bands are na, so each band holds its previous value unless the previous close is beyond it, in which case it
becomes na (and the line with it, if it is the active band). On a later bar of the same na stretch the 0.0 fallback
holds such a lower band at 0.0 (the line too, if it is the lower band), while an upper band takes the na raw band
again (the close is above 0.0), as in the warm-up. The line can then alternate between na and 0.0 and the direction
flip with no price move: a previous line of 0.0 equals the upper band's 0.0 fallback, which sends the next bar to the
upper-band branch, and an na line sends it to the other. The first bar with a centre restarts such a band from its
raw value. An na line blanks ``sT`` for 100 bars under the reference WMA (every label 0: no buy triangle). The port
follows that path as the script does; PREREG 6.7 asks the rules to assert that no such window exists on a series they
use: ``zero_volume_bars(v, length)`` lists the bars whose window holds only zero volumes, exactly the bars where the
WMA (default), SMA or VWMA centre is na (the EMA and RMA centres never return to 0 / 0 once a volume was positive).

Speed: about 19 ms for 78,000 bars (BTC 1H since 2018) with the defaults; the first call compiles the two numba loops
in about 1 s (then cached by numba: about 0.3 s to load in a new process).
"""

from __future__ import annotations

import math
import numbers
from typing import Dict, Tuple

import numpy as np
from numba import njit
from numpy.lib.stride_tricks import sliding_window_view

from . import tradeiq_ind as I

__all__ = ["KEYS", "FLOAT_KEYS", "INT_KEYS", "BOOL_KEYS", "DTYPES", "DEFAULTS", "READINGS", "CHOICES", "BOUNDS",
           "MA_SOURCES", "EPS", "wma", "vwma", "centre", "bands", "vote", "zero_volume_bars", "vst"]

NAN = math.nan
EPS = 1e-6                         # l.133: each voter's weight is 1 / (its distance + 1e-6)

KEYS = ("wcv", "wv", "vw", "atr", "lo", "hi", "dir", "st", "price", "st_wma", "lab", "knn", "nb1", "nb2", "nb3", "tie",
        "state", "start_up", "start_dn", "tri_up", "tri_dn")
FLOAT_KEYS = ("wcv", "wv", "vw", "atr", "lo", "hi", "st", "price", "st_wma", "knn")
INT_KEYS = ("dir", "lab", "nb1", "nb2", "nb3", "state")
BOOL_KEYS = ("tie", "start_up", "start_dn", "tri_up", "tri_dn")
DTYPES = {**{k: np.float64 for k in FLOAT_KEYS}, **{k: np.int8 for k in INT_KEYS}, **{k: np.bool_ for k in BOOL_KEYS}}

MA_SOURCES = ("SMA", "EMA", "WMA", "RMA", "VWMA")   # l.39's options

DEFAULTS = {                       # the script's inputs that compute (line of each input)
    "k": 3,                        # l.23: the number of neighbours that vote (1-100)
    "n_": 10,                      # l.24: the number of data points (1-100); the window is n = max(k, n_) (l.25)
    "knn_price_len": 20,           # l.29: the price trend length (2-500): WMA length of the close for the labels
    "knn_st_len": 100,             # l.30: the prediction trend length (2-500): WMA length of the line for the labels
    "aisignals": True,             # l.31: the signals' switch: False switches the four signals off
    "length": 10,                  # l.37: the length (min 1): the centre's averages and the ATR (the script's ``len``)
    "factor": 3.0,                 # l.38 (step 0.1, no bounds)
    "ma_src": "WMA",               # l.39: the centre's moving average
    "up_col": "lime",              # l.40: the bullish colour, read by the colour state's circles (l.146, l.178-179)
    "dn_col": "red",               # l.41: the bearish colour
    "ne_col": "blue",              # l.42: the neutral colour
}

READINGS = {                       # spec_vstai.md section 8; the default is the script as written
    "centre": "ratio",             # trap 2: the script's centre ("ratio") or hl2 ("hl2": the plan's control VS-H)
    "nz_fallback": "zero",         # traps 3-4: an na previous band falls back to 0.0 ("zero") or the raw band ("raw")
    "flip_band": "current",        # trap 5: the close against this bar's bands ("current") or the previous ones
    "start_atr": "previous",       # trap 5: +1 while the previous ATR is na ("previous") or the current one ("current")
    "wma_na": "propagate",         # trap 6: ta.wma with an na in the window: na ("propagate"), "skip" or "fill"
    "wma_weights": "reference",    # trap 7: weights (n - i) * n ("reference") or (n - i) ("plain")
    "ties": "recent",              # trap 9: equal distances keep their order, the recent bar first ("recent")
    "na_distance": "barrier",      # trap 10: an na distance never moves ("barrier") or sorts last ("last")
    "ema_seed": "first",           # ma_src="EMA" only: ta.ema seeded with its first value ("first") or an SMA
}

CHOICES = {
    "ma_src": MA_SOURCES,
    "centre": ("ratio", "hl2"),
    "nz_fallback": ("zero", "raw"),
    "flip_band": ("current", "previous"),
    "start_atr": ("previous", "current"),
    "wma_na": ("propagate", "skip", "fill"),
    "wma_weights": ("reference", "plain"),
    "ties": ("recent", "oldest"),
    "na_distance": ("barrier", "last"),
    "ema_seed": ("first", "sma"),
}

BOUNDS = {                         # the input.int bounds (minval, maxval; None = no bound)
    "k": (1, 100),
    "n_": (1, 100),
    "knn_price_len": (2, 500),
    "knn_st_len": (2, 500),
    "length": (1, None),
}


# ───────────────────────────── input checks ─────────────────────────────

def _series(x, name: str) -> np.ndarray:
    a = np.array(x, dtype=np.float64)              # a copy: the caller's array is never modified
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D series is expected, got shape {a.shape}")
    return a


def _int(x, name: str) -> int:
    """An ``input.int``: an integer inside the script's bounds (an integral float such as 10.0 is accepted)."""
    lo, hi = BOUNDS[name]
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, numbers.Real):
        raise ValueError(f"{name}: an integer is expected, got {x!r}")
    f = float(x)
    if not (math.isfinite(f) and f.is_integer() and f >= lo and (hi is None or f <= hi)):
        span = f">= {lo}" if hi is None else f"in {lo}..{hi}"
        raise ValueError(f"{name}: an integer {span} is expected (the script's input bounds), got {x!r}")
    return int(f)


def _num(x, name: str) -> float:
    """An ``input.float`` without bounds (``factor``, l.38): any finite number."""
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


def _choice(x, name: str) -> str:
    opts = CHOICES[name]
    if not (isinstance(x, str) and x in opts):
        raise ValueError(f"{name}: one of {opts} is expected, got {x!r}")
    return x


def _colour(x, name: str) -> str:
    """An ``input.color`` (l.40-42): a string naming the colour; two colours are the same colour when equal."""
    if not isinstance(x, str):
        raise ValueError(f"{name}: a colour name (a string) is expected, got {x!r}")
    return x


def _volume(v, n: int) -> np.ndarray:
    if v is None:
        raise ValueError("v: the volume is required: the centre (l.56-61) is volume-weighted (gold: tick volume; BTC: "
                         "Binance BTCUSDT volume)")
    vol = _series(v, "v")
    if len(vol) != n:
        raise ValueError(f"v: {len(vol)} values against {n} bars")
    if not np.isfinite(vol).all():
        raise ValueError(f"v: na or an infinite volume at bar {int(np.argmax(~np.isfinite(vol)))}; an hour without "
                         "a kline has volume 0")
    if (vol < 0.0).any():
        raise ValueError(f"v: a negative volume at bar {int(np.argmax(vol < 0.0))}")
    return vol


# ───────────────────────────── the averages ─────────────────────────────

def _wma_full(a: np.ndarray, n: int, reference: bool) -> np.ndarray:
    """``pine_wma`` on every bar with ``n`` values back, NaN before: for i = 0 (this bar) .. n - 1 one multiply and one
    add over all bars at once (``sum := sum + x[i] * weight``, from 0.0), then ``sum / norm``. An na in a window makes
    that bar NaN (arithmetic with na)."""
    out = np.full(len(a), NAN)
    m = len(a) - n + 1                             # bars with a full window: n - 1 .. len - 1
    if m > 0:
        norm = 0.0
        acc = np.zeros(m)
        for i in range(n):
            weight = float((n - i) * n) if reference else float(n - i)
            norm = norm + weight
            acc = acc + a[n - 1 - i:len(a) - i] * weight
        out[n - 1:] = acc / norm
    return out


def wma(x, length, weights: str = "reference", na: str = "propagate") -> np.ndarray:
    """
    ``ta.wma(x, length)``. ``weights="reference"`` is TradingView's ``pine_wma``: ``weight = (length - i) * length``
    for the value i bars back (i = 0 the current bar), ``norm += weight``, ``sum += x[i] * weight`` in that order, then
    ``sum / norm`` (study 1's ``tradeiq_ind.wma``, bit for bit); ``"plain"`` uses ``length - i``. An na in the series:

    * ``na="propagate"``: the reference arithmetic: NaN while any value of the window is na;
    * ``na="skip"``: the WMA of the last ``length`` non-na values, carried unchanged over an na bar;
    * ``na="fill"``: NaN on an na bar; elsewhere the WMA of the last ``length`` bars with each na replaced by the last
      non-na value before it, once ``length`` non-na values have been seen (PineTS's account of TradingView).

    The three are equal on a series without na, or with na only before its first value.
    """
    a = _series(x, "x")
    if isinstance(length, (bool, np.bool_)) or not isinstance(length, numbers.Integral) or int(length) < 1:
        raise ValueError(f"length: an integer >= 1 is expected, got {length!r}")
    n = int(length)
    if weights not in CHOICES["wma_weights"]:
        raise ValueError(f"weights: one of {CHOICES['wma_weights']} is expected, got {weights!r}")
    if na not in CHOICES["wma_na"]:
        raise ValueError(f"na: one of {CHOICES['wma_na']} is expected, got {na!r}")
    reference = weights == "reference"
    ok = ~np.isnan(a)
    if na == "propagate" or ok.all():
        return _wma_full(a, n, reference)
    seen = np.cumsum(ok)                           # non-na values up to and including each bar
    if na == "skip":
        out = np.full(len(a), NAN)
        w = _wma_full(a[ok], n, reference)         # the series with its na removed
        have = seen >= n
        out[have] = w[seen[have] - 1]
        return out
    last = np.maximum.accumulate(np.where(ok, np.arange(len(a)), -1))
    filled = np.where(last >= 0, a[np.maximum(last, 0)], NAN)
    w = _wma_full(filled, n, reference)
    return np.where(ok & (seen >= n), w, NAN)


def vwma(x, volume, length) -> np.ndarray:
    """``ta.vwma(x, length)`` with the chart's ``volume``: the SMA of x x volume over the SMA of the volume, both over
    ``length`` bars (the reference's ``pine_vwma``); 0 / 0 (a window of zero volumes) is NaN."""
    a, vol = _series(x, "x"), _series(volume, "volume")
    if len(a) != len(vol):
        raise ValueError(f"volume: {len(vol)} values against {len(a)}")
    with np.errstate(divide="ignore", invalid="ignore"):
        return I.sma(a * vol, length) / I.sma(vol, length)


def centre(c, v, length: int = 10, ma_src: str = "WMA", wma_weights: str = "reference", wma_na: str = "propagate",
           ema_seed: str = "first") -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    The centre ``vwma`` of l.56-61: ``(num, den, num / den)`` with ``num`` the ``ma_src`` average of close x volume
    and ``den`` that of ``volume`` (each finished before the division; 0 / 0 is NaN). The bars and volumes are taken
    as given (``vst`` checks them).
    """
    c, vol = np.asarray(c, np.float64), np.asarray(v, np.float64)
    cv = c * vol                                                       # close x volume
    if ma_src == "WMA":                                                # l.59
        num, den = wma(cv, length, wma_weights, wma_na), wma(vol, length, wma_weights, wma_na)
    elif ma_src == "SMA":                                              # l.57
        num, den = I.sma(cv, length), I.sma(vol, length)
    elif ma_src == "EMA":                                              # l.58
        num, den = I.ema(cv, length, seed=ema_seed), I.ema(vol, length, seed=ema_seed)
    elif ma_src == "RMA":                                              # l.60
        num, den = I.rma(cv, length), I.rma(vol, length)
    elif ma_src == "VWMA":                                             # l.61: VWMA of close x volume / VWMA of volume
        num, den = vwma(cv, vol, length), vwma(vol, vol, length)
    else:
        raise ValueError(f"ma_src: one of {MA_SOURCES} is expected, got {ma_src!r}")
    with np.errstate(divide="ignore", invalid="ignore"):
        return num, den, num / den


_centre = centre                   # vst's keyword ``centre`` (a reading) shadows the function inside vst


# ───────────────────────────── the bands, the direction and the line (numba) ─────────────────────────────

@njit(cache=True, error_model="numpy")
def _bands(lo_raw, hi_raw, close, gate, zero_fallback, flip_current):
    """
    l.66-83 per bar, given the raw bands of l.64-65 (NaN while the centre or the ATR is na) and ``gate``, the ATR whose
    na-ness keeps the direction at +1 (the previous bar's ATR, as written). Only comparisons and selections: every
    output float is one of the inputs or 0.0, bit for bit.
    """
    m = close.shape[0]
    lo = np.empty(m)
    hi = np.empty(m)
    d = np.empty(m, np.int8)
    st = np.empty(m)
    lo1 = np.nan                   # the previous bar's final lowerBand (na on bar 0)
    hi1 = np.nan                   # the previous bar's final upperBand
    st1 = np.nan                   # the previous bar's superTrend
    c1 = np.nan                    # the previous close
    for t in range(m):
        rl = lo_raw[t]
        rh = hi_raw[t]
        # l.66-67: prevLowerBand / prevUpperBand, the previous final band, or 0.0 where it is na
        if lo1 == lo1:
            pl = lo1
        elif zero_fallback:
            pl = 0.0
        else:
            pl = rl
        if hi1 == hi1:
            ph = hi1
        elif zero_fallback:
            ph = 0.0
        else:
            ph = rh
        # l.69-70 (a comparison with na is false)
        if rl > pl or c1 < pl:
            lb = rl
        else:
            lb = pl
        if rh < ph or c1 > ph:
            ub = rh
        else:
            ub = ph
        # l.76-81: the close against this bar's final bands (or, read otherwise, the previous ones)
        tl = lb if flip_current else pl
        tu = ub if flip_current else ph
        g = gate[t]
        if g != g:                 # the previous bar's ATR is na
            dd = 1
        elif st1 == ph:            # prevSuperTrend equals prevUpperBand
            dd = -1 if close[t] > tu else 1
        else:
            dd = 1 if close[t] < tl else -1
        s = lb if dd == -1 else ub                     # l.83
        lo[t] = lb
        hi[t] = ub
        d[t] = dd
        st[t] = s
        lo1 = lb
        hi1 = ub
        st1 = s
        c1 = close[t]
    return lo, hi, d, st


def bands(lo_raw, hi_raw, close, atr, nz_fallback: str = "zero", flip_band: str = "current",
          start_atr: str = "previous") -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Steps 5-8 (l.66-83): ``(lo, hi, dir, st)`` from the raw bands of l.64-65, the closes and the ATR, under the
    readings of the module docstring."""
    lo_raw, hi_raw, close, atr = (np.asarray(x, np.float64) for x in (lo_raw, hi_raw, close, atr))
    gate = I.hist(atr, 1) if start_atr == "previous" else atr
    return _bands(lo_raw, hi_raw, close, gate, nz_fallback == "zero", flip_band == "current")


# ───────────────────────────── the vote (numba) ─────────────────────────────

@njit(cache=True, error_model="numpy")
def _vote(st, lab, n, k, ties_recent, na_barrier):
    """
    l.90-142 per bar: the window x_i = st[t - i] (na before bar 0), y_i = lab[t - i] (0 before bar 0), the distances
    |st[t] - x_i|, the bubble sort of l.116-125 on (distance, lag), and the first k sorted positions' weighted vote.
    The switches are the readings ``ties`` and ``na_distance`` (True, True: the script as written).
    """
    m = st.shape[0]
    knn = np.empty(m)
    nb1 = np.full(m, -1, np.int8)
    nb2 = np.full(m, -1, np.int8)
    nb3 = np.full(m, -1, np.int8)
    tie = np.zeros(m, np.bool_)
    dist = np.empty(n)
    lag = np.empty(n, np.int64)
    for t in range(m):
        q = st[t]
        for i in range(n):                             # l.93-94, l.110-114
            x = st[t - i] if t - i >= 0 else np.nan
            dist[i] = abs(q - x)
            lag[i] = i
        for i in range(n - 1):                         # l.116-117: i from 0 to n1 - 2, then j from 0 to n1 - i - 2
            for j in range(n - i - 1):
                a = dist[j]
                b = dist[j + 1]
                if a > b:                              # l.118
                    swap = True
                elif a == b:
                    swap = (not ties_recent) and lag[j] < lag[j + 1]
                elif na_barrier:                       # a comparison with na is false: no swap
                    swap = False
                elif a != a:                           # na sorted last: it moves past a number
                    swap = (b == b) or ((not ties_recent) and lag[j] < lag[j + 1])
                else:
                    swap = False
                if swap:                               # l.119-125
                    dist[j] = b
                    dist[j + 1] = a
                    tmp = lag[j]
                    lag[j] = lag[j + 1]
                    lag[j + 1] = tmp
        ws = 0.0                                       # l.127-137
        tw = 0.0
        for i in range(k):
            p = lag[i]
            y = lab[t - p] if t - p >= 0 else 0
            w = 1.0 / (dist[i] + EPS)
            ws = ws + w * y
            tw = tw + w
        knn[t] = ws / tw
        nb1[t] = lag[0]
        if n > 1:
            nb2[t] = lag[1]
        if n > 2:
            nb3[t] = lag[2]
        if k < n:
            tie[t] = dist[k - 1] == dist[k]
    return knn, nb1, nb2, nb3, tie


def vote(st, lab, n: int = 10, k: int = 3, ties: str = "recent", na_distance: str = "barrier") -> Dict[str, np.ndarray]:
    """Steps 10-11 (l.90-142) on a line ``st`` and its labels ``lab`` (0 / 1): ``knn``, ``nb1``-``nb3`` and ``tie``
    as in ``KEYS``. ``n`` >= 2 and 1 <= k <= n (``vst`` checks its inputs; see "Inputs the script cannot run with")."""
    s = np.asarray(st, np.float64)
    y = np.asarray(lab, np.int8)
    if not (2 <= int(n) <= 127 and 1 <= int(k) <= int(n)) or len(y) != len(s):
        raise ValueError(f"vote: 2 <= n <= 127, 1 <= k <= n and a label per bar are expected, got n={n!r}, k={k!r}")
    knn, nb1, nb2, nb3, tie = _vote(s, y, int(n), int(k), ties == "recent", na_distance == "barrier")
    return {"knn": knn, "nb1": nb1, "nb2": nb2, "nb3": nb3, "tie": tie}


def zero_volume_bars(v, length: int = 10) -> np.ndarray:
    """The bars t >= length - 1 whose window of ``length`` volumes (t - length + 1 .. t) holds only zeros: where the
    WMA, SMA or VWMA centre is 0 / 0 = na. PREREG 6.7: a series with any such bar drops its VST rows."""
    vol = _series(v, "v")
    if isinstance(length, (bool, np.bool_)) or not isinstance(length, numbers.Integral) or int(length) < 1:
        raise ValueError(f"length: an integer >= 1 is expected, got {length!r}")
    n = int(length)
    if len(vol) < n:
        return np.zeros(0, np.int64)
    return np.flatnonzero(sliding_window_view(vol, n).max(axis=1) == 0.0) + (n - 1)


# ───────────────────────────── the indicator ─────────────────────────────

def vst(o, h, l, c, v=None, k=3, n_=10, knn_price_len=20, knn_st_len=100, aisignals=True, length=10, factor=3.0,
        ma_src="WMA", up_col="lime", dn_col="red", ne_col="blue", centre="ratio", nz_fallback="zero",
        flip_band="current", start_atr="previous", wma_na="propagate", wma_weights="reference", ties="recent",
        na_distance="barrier", ema_seed="first") -> Dict[str, np.ndarray]:
    """
    The Volume SuperTrend AI on one chart's bars (bid OHLC and the volume, oldest first, no na), with the script's
    defaults: a dict with the keys ``KEYS`` (the module docstring has each one's definition, first value and source
    lines). ``k`` .. ``ne_col`` are the script's inputs that compute (l.23-42; ``length`` is its ``len``); the other
    keywords are the readings of the module docstring, each defaulting to the script as written. ``v`` is required
    (finite, >= 0), except with ``centre="hl2"`` (VS-H), which reads no volume. Inputs are copied, never modified;
    ``o`` is not read.
    """
    o, h, l, c = (_series(x, name) for x, name in ((o, "o"), (h, "h"), (l, "l"), (c, "c")))
    m = len(c)
    if not len(o) == len(h) == len(l) == m:
        raise ValueError(f"o, h, l, c: series of equal length are expected, got {len(o)}, {len(h)}, {len(l)}, {m}")
    for x, name in ((o, "o"), (h, "h"), (l, "l"), (c, "c")):
        if not np.isfinite(x).all():
            raise ValueError(f"{name}: na or an infinite value at bar {int(np.argmax(~np.isfinite(x)))}; bars are "
                             "expected to be complete")
    centre = _choice(centre, "centre")
    vol = None if (v is None and centre == "hl2") else _volume(v, m)
    k, n_, lp, ls, L = (_int(x, name) for x, name in ((k, "k"), (n_, "n_"), (knn_price_len, "knn_price_len"),
                                                      (knn_st_len, "knn_st_len"), (length, "length")))
    f = _num(factor, "factor")
    aisignals = _flag(aisignals, "aisignals")
    up_col, dn_col, ne_col = (_colour(x, name) for x, name in ((up_col, "up_col"), (dn_col, "dn_col"),
                                                               (ne_col, "ne_col")))
    ma_src, nz_fallback, flip_band, start_atr, wma_na, wma_weights, ties, na_distance, ema_seed = (
        _choice(x, name) for x, name in ((ma_src, "ma_src"), (nz_fallback, "nz_fallback"), (flip_band, "flip_band"),
                                         (start_atr, "start_atr"), (wma_na, "wma_na"), (wma_weights, "wma_weights"),
                                         (ties, "ties"), (na_distance, "na_distance"), (ema_seed, "ema_seed")))
    n = max(k, n_)                                                     # l.25
    if n < 2:
        raise ValueError("k = n_ = 1 (n = 1): the script's outer sort loop (l.116, from 0 to n1 - 2) counts down from "
                         "0 to -1 in Pine and then reads index 1 of the one-element distances array (l.118), a runtime "
                         "error on bar 0")

    if vol is None:                                                    # VS-H without a volume: no averages
        wcv, wv = np.full(m, NAN), np.full(m, NAN)
    else:
        wcv, wv, vw = _centre(c, vol, L, ma_src, wma_weights, wma_na, ema_seed)   # l.56-61
    if centre == "hl2":                                                # VS-H: ta.supertrend's source (reading)
        vw = (h + l) / 2.0
    atr = I.atr(h, l, c, L)                                            # l.63
    prod = f * atr                                                     # factor x ATR (na while the ATR is)
    hi_raw = vw + prod                                                 # l.64
    lo_raw = vw - prod                                                 # l.65
    lo, hi, d, st = bands(lo_raw, hi_raw, c, atr, nz_fallback, flip_band, start_atr)   # l.66-83
    price = wma(c, lp, wma_weights, wma_na)                            # l.87
    st_wma = wma(st, ls, wma_weights, wma_na)                          # l.88
    with np.errstate(invalid="ignore"):
        lab = (price > st_wma).astype(np.int8)                         # l.95: na > x is false
    vt = vote(st, lab, n, k, ties, na_distance)                        # l.90-142
    knn = vt["knn"]

    bull = knn == 1.0                                                  # l.146: label_ exactly 1 (na: false)
    bear = knn == 0.0                                                  # label_ exactly 0
    state = np.where(bull, 1, np.where(bear, -1, 0)).astype(np.int8)
    # the colour of each bar as the input it picks (0 upCol, 1 dnCol, 2 neCol) and the equalities l.178-179 test
    pick = np.where(bull, 0, np.where(bear, 1, 2))
    cols = (up_col, dn_col, ne_col)
    is_up = np.array([x == up_col for x in cols])[pick]               # the colour equals upCol
    is_dn = np.array([x == dn_col for x in cols])[pick]               # the colour equals dnCol
    is_ne = np.array([x == ne_col for x in cols])[pick]               # the colour equals neCol
    start_up = np.zeros(m, np.bool_)
    start_dn = np.zeros(m, np.bool_)
    tri_up = np.zeros(m, np.bool_)
    tri_dn = np.zeros(m, np.bool_)
    if aisignals and m > 1:                                            # bar 0: previous col / direction na -> false
        start_up[1:] = is_up[1:] & (~is_up[:-1] | is_ne[:-1])          # l.178
        start_dn[1:] = is_dn[1:] & (~is_dn[:-1] | is_ne[:-1])          # l.179
        tri_up[1:] = (d[1:] == -1) & (d[:-1] == 1) & bull[1:]          # l.180
        tri_dn[1:] = (d[1:] == 1) & (d[:-1] == -1) & bear[1:]          # l.181
    return {
        "wcv": wcv, "wv": wv, "vw": vw, "atr": atr, "lo": lo, "hi": hi, "dir": d, "st": st,
        "price": price, "st_wma": st_wma, "lab": lab, "knn": knn,
        "nb1": vt["nb1"], "nb2": vt["nb2"], "nb3": vt["nb3"], "tie": vt["tie"],
        "state": state, "start_up": start_up, "start_dn": start_dn, "tri_up": tri_up, "tri_dn": tri_dn,
    }
