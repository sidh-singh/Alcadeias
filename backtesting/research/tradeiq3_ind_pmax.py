"""
Profit Maximizer (PMax; KivancOzbilgic, Pine v4), port A: the ATR, the moving average, both bands after their ratchet,
the direction, the PMax line and the average / PMax and price / PMax crossing events, for every chart bar.

    from backtesting.research import tradeiq2_market as M2, tradeiq3_ind_pmax as PM
    mk = M2.load("BTCUSDm", end="2026-11-13")             # nothing after the study's development end is loaded
    b = M2.Context(mk).bars("4H")                         # 1H, 4H and 1D
    out = PM.pmax(b.o, b.h, b.l, b.c)                     # the defaults: EMA(10) of hl2, Wilder ATR(10), x3.0
    out["buy"], out["sell"]   # bool per bar: the "Buy" / "Sell" labels (L93-L96), final at the bar's close
    out["dir"]                # int8: +1 up (PMax under the average), -1 down; +1 from bar 0
    out["pmax"]               # float64: the PMax line, the long band while dir is +1, the short band while it is -1

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (study 4). This port does not depend on it: it ports the
script as written and exposes every reading of the specification as a keyword whose default is the script's literal
behaviour. The specification is ``backtest_results/tradeiq_supertrend/survey/spec_pmax.md``; its trap numbers (section
8), its invariant I1 (section 3) and its hand tests H1-H5 (section 9) are cited below. The script is "Profit Maximizer"
(short title "PMax"; KivancOzbilgic, MPL-2.0, Pine v4, L1-L105), the owner's copy ``Profit Maximizer Strategy.rtf``:
despite the file name a study (an indicator) with no orders. Line numbers (L) are those of its plain-text conversion
(``textutil -convert txt -stdout``). The source itself is not in this repository, and nothing of it is copied here:
the code below is written from the logic. Port A (this module, the production port) and port B
(``tests/tradeiq3_oracle_pmax.py``) are written independently from the source and the specification. About 45 of the
105 lines compute anything with all eight average types (L8-L14, L19-L84, L87-L99), about 15 at the defaults (L19-L20,
the EMA branch of getMA, L75-L84, L93-L99); the rest are display inputs, plots, labels, fills and alert texts.

Reconciled with port B on 29 Nov 2026 (``tests/test_tradeiq3_ind_pmax.py``; the porting notes are
``backtest_results/tradeiq_supertrend/porting/pmax.md``): on the 1H, 4H and 1D bars of both symbols from each data
start to 2026-11-13, every key is identical bit for bit, with the defaults and under each of the 14 alternative
readings, and so on synthetic bars (random walks, grids with ties, zero ranges, gaps, signed zeros, short series,
every input and reading) and in every call of both ports' own tests. Two mismatches were found, both outside any
chart's prices. (1) The sign of a zero when L77's ``max`` or L80's ``min`` meets +0.0 and -0.0: this port returned
the second operand, port B the first; both now follow the order-free rule (``_max`` / ``_min``). (2) Finite prices
whose source, true range or ZLEMA input overflows a double: this port refused only the source and let study 1's
helpers carry an na, port B re-seeded the average; both now refuse them (``_no_overflow``).

The contract (both ports)
-------------------------
``pmax(o, h, l, c, v=None, src="hl2", periods=10, multiplier=3.0, mav="EMA", length=10, change_atr=True,
normalize=False, **readings)`` returns a dict with exactly the keys ``KEYS``, each an array of ``len(c)`` values, one
per bar, oldest first, each the value at that bar's close. "First" is the first bar with a value under the defaults
(for a bool: the first bar where it can be true; bar 0 = the first bar given); "known" is the close at which the value
is final. P = ``periods``, L = ``length``, M = ``multiplier``.

=================== ======= ===== ========= ============================================================================
key                 dtype   first known     value (the script's names; defaults shown)
=================== ======= ===== ========= ============================================================================
``atr2``            float64 10    close t   ``atr2`` (L19): the SMA over P bars of v4's built-in variable ``tr``, which
                                            is ``tr(false)``, na on bar 0; computed on every bar, the ATR in use only
                                            with ``change_atr=False``
``atr``             float64 9     close t   ``atr`` (L20): with ``change_atr`` (the default) v4's ``atr(P)``, Wilder's
                                            RMA of ``tr(true)`` (bar 0: high - low) seeded with the SMA of the first P
                                            true ranges; else a copy of ``atr2`` (first value at bar 10)
``mavg``            float64 0     close t   ``MAvg`` (L39-L74): the average of type ``mav`` of ``src`` over L bars; at
                                            the defaults the EMA(10) of hl2, seeded with its first value (bar 0 = hl2 of
                                            bar 0)
``long_stop``       float64 9     close t   ``longStop`` after its ratchet (L75, L77): the raw band MAvg - (M * atr),
                                            replaced by the larger of it and ``long_stop_prev`` when MAvg is above
                                            ``long_stop_prev`` (strictly)
``short_stop``      float64 9     close t   ``shortStop`` after its ratchet (L78, L80): the raw band MAvg + (M * atr),
                                            replaced by the smaller of it and ``short_stop_prev`` when MAvg is below
                                            ``short_stop_prev`` (strictly)
``long_stop_prev``  float64 9     close t-1 ``longStopPrev`` (L76): the previous bar's final ``long_stop``, or this
                                            bar's raw long band where that is na (the first bar with bands, known at its
                                            own close). An average below it turns an up direction down (L83)
``short_stop_prev`` float64 9     close t-1 ``shortStopPrev`` (L79): the mirror; an average above it turns a down
                                            direction up
``dir``             int8    0     close t   ``dir`` (L81-L83): +1 up, -1 down. +1 on bar 0 and through the warm-up;
                                            never na. +1 is up (NOT ``ta.supertrend``'s sign, where -1 is up)
``pmax``            float64 9     close t   ``PMax`` (L84), the plotted line (L86): ``long_stop`` where ``dir`` is +1,
                                            else ``short_stop``; NaN in the warm-up
``buy``             bool    10    close t   ``buySignalk`` (L93): MAvg crosses above PMax; the "Buy" label (L94) and
                                            the alert on that crossover (L88). Never on the first PMax bar (PMax of
                                            the bar before is na)
``sell``            bool    10    close t   ``sellSignallk`` (L95): MAvg crosses below PMax; the "Sell" label (L96)
                                            and the alert on that crossunder (L89)
``cross``           bool    10    close t   the alert on either cross of MAvg and PMax (L87): ``buy or sell``
``buy_price``       bool    10    close t   ``buySignalc`` (L97): src crosses above PMax; the hidden price "Buy" (L98,
                                            off by default) and the alert on that price crossover (L91); src is hl2,
                                            not the close
``sell_price``      bool    10    close t   ``sellSignallc`` (L99): src crosses below PMax (L100, L92)
``cross_price``     bool    10    close t   the alert on either cross of src and PMax (L90): ``buy_price or
                                            sell_price``
``flip``            int8    10    close t   +1 where ``dir`` turns from -1 to +1, -1 where it turns from +1 to -1, else
                                            0 (0 on bar 0). Not a script variable: the direction's flips, the signal the
                                            specification recommends (trap 5). Equal to the labels wherever I1 holds
=================== ======= ===== ========= ============================================================================

With finite bars and the default readings every float key is NaN before its first value and finite from it on. In
general: the ATR from bar P - 1 (``change_atr``; P with ``atr_tr0="na"``), ``atr2`` from bar P (P - 1 with
``sma_tr0="hl"``); the average from bar 0 (EMA with its first-value seed, VAR, WWMA), from L - 1 (SMA, WMA, TMA, TSF,
the EMA with ``ema_seed="sma"``; TMA under ``int_division`` with an odd L: L - 2), or from floor(L / 2) (ZLEMA;
floor(L / 2) + L - 1 with the SMA seed); the four bands and ``pmax`` from F = the later of the ATR's and the
average's first bars. ``dir`` keeps its start value up to F (every test compares with na before F, and at F the
fallback band is the raw one, which the average is not below when M * atr >= 0), so with a positive multiplier no
flip and no cross is possible before F + 1. ``o`` is checked (same length, finite) but read only when ``src`` reads it
(``"open"``, ``"ohlc4"``); ``v`` (volume) is accepted for the study's common call signature, checked for its length,
and never read: the script reads no volume. Finite prices whose source, true range or ZLEMA input overflows a double
(magnitudes beyond about 9e307) are refused (ValueError), as port B refuses them: Pine's handling of an infinity, and
of the na that 0 * inf or inf - inf then makes inside a Wilder or exponential average, is not ported. Overflows that
feed no such average (M * atr, the bands) are computed: bands of +-inf, or na where inf - inf.

What the script computes on each bar, in its order
--------------------------------------------------
Pine rules (``spec_pmax.md`` section 2; study 1's ``tradeiq_ind`` conventions): ``x[1]`` is the previous bar's FINAL
value of ``x`` (after every reassignment of that bar) and na on bar 0; arithmetic with na is na; every comparison with
na is false, so a ternary takes its else branch; v4's ``max`` / ``min`` with an na argument give na; ``nz(x, y)`` is
``y`` when ``x`` is na and ``nz(x)`` is 0. The script declares no ``var``: state carries over only through ``x[1]``.

1. ``src`` (L8): hl2 = (high + low) / 2 by default (one of Pine v4's built-in sources, ``SOURCES``).
2. ``atr2`` (L19): the SMA of v4's variable ``tr`` = ``tr(false)``: max(max(high - low, abs(high - close[1])),
   abs(low - close[1])), na on bar 0. The SMA is TradingView's reference ``pine_sma``: the sum of x[i] / P for i = 0
   (this bar) .. P - 1, na while the window holds an na. The first window without bar 0 is bars 1..P: bar 10.
3. ``atr`` (L20): ``changeATR`` (constant) picks ``atr(P)``, the RMA of ``tr(true)`` (bar 0: high - low) as
   ``pine_rma``: na until P values exist, then their ``pine_sma`` (bar 9), then alpha * tr + (1 - alpha) * prev with
   alpha = 1 / P. Otherwise ``atr2``.
4. L21-L38 compute the VAR, WWMA, ZLEMA and TSF series on every bar, whatever ``mav``; none of them feeds anything but
   ``getMA``, so only the chosen one is computed here (the values are the same). getMA (L39-L72) starts from 0.0 and
   reassigns it in the branch of the chosen type; ``mav`` is a constant input, so each branch's built-ins run on every
   bar or never (trap 12). ``MAvg`` (L74):
   - SMA: ``pine_sma`` of src over L bars. WMA: TradingView's ``pine_wma``: weight (L - i) * L on x[i], weights and
     products added from this bar back, then one division (study 1's ``tradeiq_ind.wma``).
   - EMA: alpha = 2 / (L + 1); the first value of the source starts it (``pine_ema``; trap 7), then alpha * src +
     (1 - alpha) * prev.
   - TMA: the SMA over floor(L / 2) + 1 bars of the SMA over ceil(L / 2) bars of src: SMA(SMA(src, 5), 6) at L = 10.
   - VAR (L21-L28), a VIDYA: up(t) = src(t) - src(t-1) when src(t) > src(t-1), else 0; down(t) = src(t-1) - src(t)
     when src(t) < src(t-1), else 0 (both 0 on bar 0, where the comparison is with na); vUD, vDD = their sums over 9
     bars (a fixed 9, not L; na until bar 8); with U = vUD and D = vDD, CMO = (U - D) / (U + D), read as 0 where it
     is na, so 0 while the sums are na and when both are 0 (0 / 0); k = (2 / (L + 1)) * |CMO|; VAR(t) = k * src(t) +
     (1 - k) * VAR(t-1), the product read as 0 where it is na and VAR(t-1) as 0 on bar 0: it starts from 0, not from
     price, and stays 0.0 on bars 0-7.
   - WWMA (L29-L31): w = 1 / L; WWMA(t) = w * src(t) + (1 - w) * WWMA(t-1), WWMA(t-1) read as 0 on bar 0: also from 0
     (bar 0: 0.1 * src).
   - ZLEMA (L32-L34): lag = L / 2 when that is a whole number, else (L - 1) / 2: floor(L / 2) (5 at L = 10); the EMA
     over L bars of src(t) + (src(t) - src(t-lag)), na on bars 0 .. lag - 1, so it starts at bar lag.
   - TSF (L35-L38): lrc and lrc1 are the least-squares line of src over the last L values (``linreg``) at offsets 0
     and 1, and TSF = lrc + (lrc - lrc1): the line evaluated one bar ahead. ``linreg`` below.
5. The bands (L75-L80), the long one first, in this order: the raw long band = MAvg - (M * atr) (or, with
   ``Normalize``, MAvg - ((M * atr) / close)); ``longStopPrev`` = the previous bar's final long band, or this raw band
   where that is na; the final long band = max(raw, longStopPrev) when the average is strictly above longStopPrev,
   else the raw band. Then the short band, mirrored (MAvg + ..., min, the average strictly below shortStopPrev). The
   ratchet tests the CURRENT average against the PREVIOUS final band (the classic Supertrend tests the previous
   close). Both bands are updated on every bar, whatever the direction; nothing resets at a flip.
6. The direction (L81-L83): declared 1 on every bar, then replaced by its previous value (nz: bar 0 keeps the 1),
   then: if it is -1 and the average is above shortStopPrev, it becomes +1; otherwise, if it is +1 and the average is
   below longStopPrev, -1; otherwise it is unchanged. Both tests are strict and use the PREVIOUS bands (longStopPrev /
   shortStopPrev), not this bar's ratcheted ones.
7. ``PMax`` (L84): the long band where dir is +1, else the short band.
8. Signals (L87-L99): ``crossover(a, b)`` = a > b on this bar and a <= b on the previous one, ``crossunder`` the
   mirror, false where any of the four values is na; ``cross`` = either (``spec_pmax.md`` section 2). The labels
   (L93, L95) are the crosses of MAvg and PMax; the hidden price labels (L97, L99) the crosses of src (hl2) and PMax.
9. Display only, not ported: the plots (L85-L86), the label positions, PMax times 0.995 / 1.005 (L94-L100), the
   fills between PMax and an invisible ohlc4 plot (L101-L105), the display inputs (L15-L18), the declared precision
   of 2 (L7), which formats the status line and rounds nothing, and the declared empty resolution (L7), which adds a
   timeframe setting that is the chart's at its default: no ``security`` call.

How it is computed here
-----------------------
Every arithmetic step is a numpy operation in the script's order with one rounding per operation and no fused
multiply-add: the product M * atr first, then (with ``normalize``) its division by the close, then the subtraction
from / addition to the average. The ATRs and the SMA / WMA / EMA averages are study 1's verified helpers
(``tradeiq_ind.true_range``, ``sma``, ``rma``, ``wma``, ``ema``, ``math_sum``, ``hist``), which follow TradingView's
reference code in that order; their recursions are plain Python float loops. VAR and WWMA precompute their two
per-bar coefficients in numpy and run the recursion y = p + q * nz(y[1]) in a Python float loop. ``linreg`` is
vectorised over the bars with the sums taken in a fixed order (below). The recursion of steps 5-6 is one numba loop
(``_band_loop``) that only compares and selects floats: it does no arithmetic, so it returns its operands bit for bit
(max / min give one of their arguments: the greater / smaller, and of two zeros +0.0 / -0.0 whatever the order, IEEE
754-2019 ``maximum`` / ``minimum`` as JavaScript's and Java's ``Math.max`` / ``Math.min``; ``_max``, ``_min``). The
events are numpy comparisons of its output. The true range is study 1's ``true_range``, whose numpy ``maximum``
follows the same rule on this machine (arm64); its sign of a zero reaches no output (the ATR's sums start at +0.0).

``linreg(x, n, offset)`` (TradingView documents intercept + slope * (n - 1 - offset) of the least-squares line over
the last n values, with no reference code): x = j for j = 0 (the oldest value of the window) .. n - 1 (this bar);
the sums Sx, Sxx, Sy, Sxy are added over j ascending (oldest first), slope = (n * Sxy - Sx * Sy) / (n * Sxx -
Sx * Sx), intercept = (Sy - slope * Sx) / n. The order of the sums is this port's choice (it moves only the last bits
of TSF). A length below 2 has no least-squares slope: refused for TSF.

Readings (``spec_pmax.md`` section 8): keywords, the default being the script as written
-------------------------------------------------------------------------------------------
* ``prev_band`` (trap 1, L76, L79): ``"final"``: longStopPrev is the previous bar's FINAL band, after its ratchet
  (Pine's history). ``"raw"``: the previous bar's raw band, a misreading: the ratchet then holds for one bar at most,
  and a flip needs the average to fall (rise) by M * atr in one bar, so on random walks the direction never flips.
* ``ratchet_test`` (trap 2, L77, L80): ``"mavg"``: the current average against the previous band. ``"mavg_prev"``:
  the previous bar's average, which holds the band one bar longer after the average falls through it (on random
  walks a quarter of the long bands differ, the flips do not). ``"close_prev"``: the previous close (the classic
  Supertrend's test), which holds the band while the closes stay above it and resets it as soon as a close does
  not, before the lagging average can reach it: on random walks the direction then never flips.
* ``ratchet_strict`` (section 3 step 5): ``True``: the average strictly above longStopPrev / below shortStopPrev, so
  an average exactly on the band resets it. ``False``: >= / <=; the band then keeps its level at equality, where it
  equals the average.
* ``flip_band`` (trap 3, L83): ``"previous"``: the average is tested against longStopPrev / shortStopPrev.
  ``"current"``: against this bar's final bands, a misreading. With M * atr > 0 the average is never below its own
  final long band nor above its own final short band, so the direction never changes at all: H1's sell on bar 3
  (where the average lies between the two levels) is missed, and so is every other flip.
* ``flip_strict`` (trap 3): ``True``: the average strictly below longStopPrev / above shortStopPrev. ``False``: <= / >=.
* ``dir0`` (trap 4, L81-L82): ``1``: the literal start. ``-1``: the other start, a different first flip, in the
  warm-up only. ``0``: the misreading "starts at 0 / na": no test can then fire, the direction never changes and PMax
  is the short band on every bar.
* ``cross_na`` (traps 4-5, L93-L99): ``"pine"``: a cross needs all four values (a comparison with na is false), so
  no label on the first PMax bar. ``"ieee"``: the previous bar's test written as a negation (not above / not below),
  true where the previous value is na: a label on the first PMax bar, and on bar 0 when PMax exists there.
* ``ema_seed`` (trap 7; the EMA and the ZLEMA's EMA): ``"first"``: ``pine_ema``, the first non-na value starts it
  (study 1's PREREG 5). ``"sma"``: na for L - 1 values, then their SMA (what TradingView's runtime appears to do).
  The gap fades as ((L - 1) / (L + 1))^k: 9/11 per bar, below 1e-8 of the initial gap after about 92 bars.
* ``atr_tr0`` (trap 8, L20): ``"hl"``: ``atr(P)`` averages ``tr(true)``, bar 0's true range high - low (first ATR at
  P - 1). ``"na"``: the misreading that feeds it v4's variable ``tr`` (na on bar 0): first ATR at bar P.
* ``sma_tr0`` (trap 8, L19): ``"na"``: ``atr2`` averages v4's variable ``tr``, na on bar 0 (first value at P).
  ``"hl"``: bar 0's true range is high - low (first value at P - 1, equal to the RMA's seed).
* ``int_division`` (trap 10, L21, L29, L32, L54): ``False``: input integers divide as floats (only two literals would
  truncate): 2 / (L + 1) = 2 / 11, 1 / L = 0.1, TMA's ceil(L / 2) and floor(L / 2) + 1. ``True``: integer division,
  a misreading: VAR and WWMA collapse to 0 (for L >= 2) and an odd L changes the TMA's inner length (11: 6 -> 5).
  ZLEMA's lag is floor(L / 2) under both.
* ``var_wwma_start`` (trap 11, L28, L31): ``"zero"``: the previous VAR and the previous WWMA are read as 0 where they
  are na (bar 0), as written. ``"price"``: that previous value is the bar's source instead (VAR then starts at src[0]).

The readings compose (each keyword changes only its own step). The script's inputs ``src``, ``periods``,
``multiplier``, ``mav``, ``length``, ``change_atr`` and ``normalize`` are keywords too (``DEFAULTS``); its display
inputs (L15-L18) compute nothing and are not accepted.

Not readings (the script is unambiguous; each is guarded by a test, no keyword): the source is hl2 for the average AND
for the price crosses (trap 6); with ``normalize`` the offset is (M * atr) / close, a distance of a few thousandths
of a price unit, so the bands sit almost on the average: the script's literal arithmetic, not "fixed" into a
percentage of price (trap 9); VAR's sums are over a fixed 9 bars; no rounding to the declared precision of 2 (trap 13);
+1 means up and no Supertrend helper is reused, because PMax's ratchet and flip tests differ (trap 14); no other
timeframe (trap 15); the arithmetic order, one rounding per operation.

Invariant I1 (``spec_pmax.md`` section 3; ``i1_violations``)
-----------------------------------------------------------
With M * atr > 0 (and the literal ratchet): dir = +1 implies PMax < MAvg strictly (the raw long band is below the
average, and the ratchet takes longStopPrev only when the average is above it), dir = -1 implies PMax > MAvg strictly.
Hence ``buy`` holds exactly where dir turns from -1 to +1 and ``sell`` exactly where it turns from +1 to -1: the
labels are the flips, ``buy == (flip == 1)`` and ``sell == (flip == -1)`` on every bar, and the first PMax bar
(bar 9) has dir = +1 and no label. The indicator is always in the market and its labels alternate. I1 can fail only
where M * atr <= 0 (a flat stretch with ATR 0, a zero or negative multiplier) or where M * atr is below half an ulp
of the average (never on real prices), and under the misreadings ``ratchet_test`` != "mavg", ``ratchet_strict=False``
(a band held exactly on the average), ``dir0=0`` (no direction at all) and ``cross_na="ieee"`` (a label on the first
PMax bar that is no flip).

What is known when (no look-ahead)
----------------------------------
Every value of bar t uses bars 0..t only and is final at the close of bar t: the true range reads the high, low and
close of t and the close of t - 1, the average the sources up to t, the bands and the direction the previous bar's
bands and direction. ``long_stop_prev`` / ``short_stop_prev`` of bar t are the final bands of bar t - 1, known one bar
ahead, except on the first bar with bands, where they are that bar's own raw bands (known at its close). The PMax
line of bar t - 1 is therefore a level known before bar t opens (a stop order resting at it is not look-ahead, but it
is a different rule from the script's close-based labels). No ``security`` call, no pivots, no offsets, no
``barstate`` branch: nothing repaints on closed bars (on TradingView's realtime bar a label can appear and vanish
before the close). Removing the bars after t changes nothing up to t (tested).

The data start matters for a while: the EMA's first-value seed fades as (9/11)^k, the ATR's seed as 0.9^k (below
1e-16 relative after about 350 bars), VAR and WWMA's zero start much more slowly (WWMA 0.9^k; VAR by
1 - (2 / 11) * |CMO| per bar, hundreds to thousands of bars), and two runs from different starts share their bands once
both have reset each band, and their direction from the next flip on. Run from the data start, with at least 500
bars before the first scored bar.

Speed: about 16 ms for 77,000 bars (the size of BTC 1H since 2018) at the defaults, 14 ms of it study 1's ``rma``
and ``ema`` (Python loops); the numba loop takes under 1 ms, after a first compilation of about a second (then
cached by numba). 10-22 ms with the other average types (VAR and WWMA are the slowest: one more Python loop).
"""

from __future__ import annotations

import math
import numbers
from typing import Dict, Tuple

import numpy as np
from numba import njit

from . import tradeiq_ind as I

__all__ = ["KEYS", "FLOAT_KEYS", "BAND_KEYS", "DEFAULTS", "READINGS", "CHOICES", "SOURCES", "MA_TYPES", "source",
           "linreg", "get_ma", "bands", "pmax", "i1_violations"]

NAN = math.nan

KEYS = ("atr2", "atr", "mavg", "long_stop", "short_stop", "long_stop_prev", "short_stop_prev", "dir", "pmax",
        "buy", "sell", "cross", "buy_price", "sell_price", "cross_price", "flip")
FLOAT_KEYS = ("atr2", "atr", "mavg", "long_stop", "short_stop", "long_stop_prev", "short_stop_prev", "pmax")
BAND_KEYS = ("long_stop", "short_stop", "long_stop_prev", "short_stop_prev", "dir", "pmax", "buy", "sell", "cross",
             "flip")                                   # what ``bands`` returns (steps 5-8, the MAvg / PMax crosses)

SOURCES = ("open", "high", "low", "close", "hl2", "hlc3", "ohlc4")     # Pine v4's built-in price sources
MA_TYPES = ("SMA", "EMA", "WMA", "TMA", "VAR", "WWMA", "ZLEMA", "TSF")  # L11's options, in its order

DEFAULTS = {                       # the script's inputs that compute (line of each input)
    "src": "hl2",                  # L8, the price source
    "periods": 10,                 # L9, the ATR's length
    "multiplier": 3.0,             # L10, the ATR's multiplier (step 0.1, no bounds)
    "mav": "EMA",                  # L11, the moving average's type
    "length": 10,                  # L12, the moving average's length (minimum 1)
    "change_atr": True,            # L13, the ATR method switch: True = atr() (Wilder), False = atr2 (SMA)
    "normalize": False,            # L14, the ATR normalisation switch
}

READINGS = {                       # spec_pmax.md section 8; the default is the script as written
    "prev_band": "final",          # trap 1: the previous longStop is its final band ("final") or its raw band ("raw")
    "ratchet_test": "mavg",        # trap 2: the ratchet tests MAvg ("mavg"), MAvg[1] ("mavg_prev") or close[1]
    "ratchet_strict": True,        # step 5: the average strictly above longStopPrev (True) or at or above (False)
    "flip_band": "previous",       # trap 3: the flip tests longStopPrev ("previous") or this bar's longStop ("current")
    "flip_strict": True,           # trap 3: the average strictly below longStopPrev (True) or at or below (False)
    "dir0": 1,                     # trap 4: the direction's start: 1, -1 or 0
    "cross_na": "pine",            # traps 4-5: a cross needs all four values ("pine") or not-above-before ("ieee")
    "ema_seed": "first",           # trap 7: the EMA starts at its first value ("first") or at an SMA ("sma")
    "atr_tr0": "hl",               # trap 8: atr()'s bar-0 true range: high - low ("hl") or na ("na")
    "sma_tr0": "na",               # trap 8: atr2's bar-0 true range: na ("na", v4's variable tr) or high - low ("hl")
    "int_division": False,         # trap 10: input integers divide as floats (False) or truncate (True)
    "var_wwma_start": "zero",      # trap 11: an na previous VAR / WWMA is 0 ("zero") or the bar's source ("price")
}

CHOICES = {
    "src": SOURCES,
    "mav": MA_TYPES,
    "prev_band": ("final", "raw"),
    "ratchet_test": ("mavg", "mavg_prev", "close_prev"),
    "flip_band": ("previous", "current"),
    "dir0": (1, -1, 0),
    "cross_na": ("pine", "ieee"),
    "ema_seed": ("first", "sma"),
    "atr_tr0": ("hl", "na"),
    "sma_tr0": ("na", "hl"),
    "var_wwma_start": ("zero", "price"),
}

VAR_SUM_LEN = 9                    # L24-L25: VAR's sums run over a fixed 9 bars, whatever the length


# ───────────────────────────── input checks ─────────────────────────────

def _series(x, name: str) -> np.ndarray:
    a = np.array(x, dtype=np.float64)              # a copy: the caller's array is never modified
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D series is expected, got shape {a.shape}")
    return a


def _int(n, name: str, lo: int = 1) -> int:
    """An ``input.integer`` used as a length: an integer >= ``lo`` (an integral float such as 10.0 is accepted)."""
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, numbers.Real):
        raise ValueError(f"{name}: an integer >= {lo} is expected, got {n!r}")
    f = float(n)
    if not (math.isfinite(f) and f >= lo and f.is_integer()):
        raise ValueError(f"{name}: an integer >= {lo} is expected, got {n!r}")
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
    """One of ``CHOICES[name]``: a string, or for ``dir0`` an integer (a bool is refused)."""
    opts = CHOICES[name]
    if name == "dir0":
        ok = isinstance(x, numbers.Integral) and not isinstance(x, (bool, np.bool_)) and int(x) in opts
    else:
        ok = isinstance(x, str) and x in opts
    if not ok:
        raise ValueError(f"{name}: one of {opts} is expected, got {x!r}")
    return int(x) if name == "dir0" else x


def _finite(x: np.ndarray, name: str) -> None:
    if not np.isfinite(x).all():
        raise ValueError(f"{name}: na or an infinite value at bar {int(np.argmax(~np.isfinite(x)))}; complete values "
                         "are expected")


def _no_overflow(x: np.ndarray, name: str, first: int = 0) -> None:
    """Finite prices whose source, true range or ZLEMA input overflows a double (magnitudes beyond about 9e307) are
    refused, by both ports alike (the reconciliation): Pine's handling of an infinity, and of the na that 0 * inf or
    inf - inf then makes inside a Wilder or exponential average, is not ported (the rule study 1's helpers apply to an
    na inside a series). ``x[k]`` is bar ``first + k``."""
    if not np.isfinite(x).all():
        raise ValueError(f"{name}: not finite at bar {first + int(np.argmax(~np.isfinite(x)))}: the prices overflow a "
                         "double; Pine's handling of an infinity is not ported")


# ───────────────────────────── the source (L8) ─────────────────────────────

def source(o, h, l, c, src: str = "hl2") -> np.ndarray:
    """
    The price source ``src`` (L8, default ``hl2``) as Pine v4's built-ins: hl2 = (high + low) / 2, hlc3 = (high + low
    + close) / 3, ohlc4 = (open + high + low + close) / 4 (added left to right, then one division), or one of the four
    prices (a copy). The bars are taken as given (no checks beyond ``pmax``'s).
    """
    src = _choice(src, "src")
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    if src == "hl2":
        return (h + l) / 2.0
    if src == "hlc3":
        return (h + l + c) / 3.0
    if src == "ohlc4":
        return (o + h + l + c) / 4.0
    return {"open": o, "high": h, "low": l, "close": c}[src].copy()


# ───────────────────────────── Pine v4's division of input integers (trap 10) ─────────────────────────────

def _div(a: int, b: int, int_division: bool) -> float:
    """``a / b`` for two positive integers: the float quotient (an input integer divides as a float), or, under the
    misreading ``int_division``, the truncated quotient."""
    return float(a // b) if int_division else a / b


def _tma_lengths(length: int, int_division: bool) -> Tuple[int, int]:
    """TMA's inner and outer lengths (L54): half the length rounded up, and half the length rounded down plus 1 (5
    and 6 at 10; 6 and 6 at 11, 5 and 6 under integer division)."""
    half = _div(length, 2, int_division)
    inner, outer = int(math.ceil(half)), int(math.floor(half)) + 1
    if inner < 1:
        raise ValueError(f"mav='TMA' with length {length} under int_division: the inner SMA's length would be 0")
    return inner, outer


def _zx_lag(length: int, int_division: bool) -> int:
    """ZLEMA's lag (L32): half the length when that half equals its rounded value, else half of one less than the
    length; Pine's ``round`` rounds to the nearest integer with ties up (NOT Python's ``round``, which rounds ties to
    even), and the history operator floors a float offset. The length halved and rounded down under both division
    readings."""
    half = _div(length, 2, int_division)
    rounded = math.floor(half + 0.5)
    lag = half if half == rounded else _div(length - 1, 2, int_division)
    return int(math.floor(lag))


# ───────────────────────────── the averages of getMA (L21-L74) ─────────────────────────────

def linreg(x, length: int, offset: int = 0) -> np.ndarray:
    """
    ``linreg(x, length, offset)``: intercept + slope * (length - 1 - offset) of the least-squares line through the
    last ``length`` values, x = j for j = 0 (the oldest value of the window) .. length - 1 (this bar). The sums are
    taken over j ascending: Sx, Sxx (Python floats), Sy, Sxy (one numpy pass per j over all bars); slope = (length *
    Sxy - Sx * Sy) / (length * Sxx - Sx * Sx); intercept = (Sy - slope * Sx) / length. na until ``length`` values
    exist; an na inside the window gives na (arithmetic with na). ``length`` >= 2 (one value has no slope).
    """
    a = _series(x, "x")
    n = _int(length, "length")
    if n < 2:
        raise ValueError(f"linreg: a length >= 2 is expected (one value has no least-squares slope), got {length!r}")
    off = _int(offset, "offset", 0)
    out = np.full(len(a), NAN)
    k = len(a) - n + 1                             # bars with a full window: n - 1 .. len - 1
    if k > 0:
        sx = 0.0
        sxx = 0.0
        sy = np.zeros(k)
        sxy = np.zeros(k)
        for j in range(n):                         # the value at x = j of bar t's window is a[t - (n - 1) + j]
            xj = float(j)
            y = a[j:j + k]
            sx = sx + xj
            sxx = sxx + xj * xj
            sy = sy + y
            sxy = sxy + xj * y
        slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)
        intercept = (sy - slope * sx) / n
        out[n - 1:] = intercept + slope * float(n - 1 - off)
    return out


def _affine(p: np.ndarray, q: np.ndarray, s: np.ndarray, start: str) -> np.ndarray:
    """y[t] = nz(p[t]) + q[t] * nz(y[t - 1]), the na previous value (bar 0) being 0 (``start="zero"``, as written) or
    the bar's source (``"price"``). One rounding per operation, in that order (Python floats)."""
    n = len(p)
    out = np.empty(n)
    pl, ql, sl = p.tolist(), q.tolist(), s.tolist()
    zero = start == "zero"
    prev = NAN
    res = []
    for i in range(n):
        pi = pl[i]
        if pi != pi:
            pi = 0.0
        if prev != prev:
            prev = 0.0 if zero else sl[i]
        prev = pi + ql[i] * prev
        res.append(prev)
    out[:] = res
    return out


def _var(s: np.ndarray, length: int, int_division: bool, start: str) -> np.ndarray:
    """VAR (L21-L28), a VIDYA on a 9-bar Chande momentum oscillator; see the module docstring, step 4."""
    valpha = _div(2, length + 1, int_division)                         # L21
    prev = I.hist(s, 1)
    with np.errstate(invalid="ignore"):
        up = np.where(s > prev, s - prev, 0.0)                         # L22: 0 on bar 0 (the previous src is na)
        down = np.where(s < prev, prev - s, 0.0)                       # L23
    v_up = I.math_sum(up, VAR_SUM_LEN)                                 # L24: na on bars 0-7
    v_down = I.math_sum(down, VAR_SUM_LEN)                             # L25
    with np.errstate(invalid="ignore", divide="ignore"):
        cmo = (v_up - v_down) / (v_up + v_down)                        # L26: na while the sums are, 0 / 0 is na
    cmo = np.where(np.isnan(cmo), 0.0, cmo)                            # nz()
    k = valpha * np.abs(cmo)
    return _affine(k * s, 1.0 - k, s, start)                           # L28


def _wwma(s: np.ndarray, length: int, int_division: bool, start: str) -> np.ndarray:
    """WWMA (L29-L31): w * src(t) + (1 - w) * WWMA(t-1), an na WWMA(t-1) read as 0, w = 1 / length."""
    w = _div(1, length, int_division)                                  # L29
    return _affine(w * s, np.full(len(s), 1.0 - w), s, start)          # L31


def _zlema(s: np.ndarray, length: int, ema_seed: str, int_division: bool) -> np.ndarray:
    """ZLEMA (L32-L34): the EMA of src(t) + (src(t) - src(t - lag)), lag = the length halved and rounded down."""
    lag = _zx_lag(length, int_division)
    with np.errstate(over="ignore", invalid="ignore"):
        data = s + (s - I.hist(s, lag))                                # L33: na on bars 0 .. lag - 1
    _no_overflow(data[lag:], "ZLEMA's input (src plus its change over the lag)", lag)
    return I.ema(data, length, seed=ema_seed)                          # L34


def _tsf(s: np.ndarray, length: int) -> np.ndarray:
    """TSF (L35-L38): lrc + (lrc - lrc1), the regression line one bar ahead."""
    lrc = linreg(s, length, 0)                                         # L35 (and L38's second call: the same values)
    lrc1 = linreg(s, length, 1)                                        # L36
    lrs = lrc - lrc1                                                   # L37
    return lrc + lrs                                                   # L38


def get_ma(x, mav: str = "EMA", length: int = 10, ema_seed: str = "first", int_division: bool = False,
           var_wwma_start: str = "zero") -> np.ndarray:
    """
    The script's ``getMA`` (L39-L74) of a complete series ``x`` (no na): the average of type ``mav`` (``MA_TYPES``),
    with the readings ``ema_seed`` (EMA and ZLEMA), ``int_division`` (TMA, VAR, WWMA) and ``var_wwma_start`` (VAR,
    WWMA). The module docstring, step 4, has each type's definition.
    """
    a = _series(x, "x")
    _finite(a, "x")
    mav = _choice(mav, "mav")
    n = _int(length, "length")
    ema_seed = _choice(ema_seed, "ema_seed")
    int_division = _flag(int_division, "int_division")
    var_wwma_start = _choice(var_wwma_start, "var_wwma_start")
    if mav == "SMA":
        return I.sma(a, n)                                             # L42
    if mav == "EMA":
        return I.ema(a, n, seed=ema_seed)                              # L46
    if mav == "WMA":
        return I.wma(a, n)                                             # L50
    if mav == "TMA":
        inner, outer = _tma_lengths(n, int_division)
        return I.sma(I.sma(a, inner), outer)                           # L54
    if mav == "VAR":
        return _var(a, n, int_division, var_wwma_start)                # L58
    if mav == "WWMA":
        return _wwma(a, n, int_division, var_wwma_start)               # L62
    if mav == "ZLEMA":
        return _zlema(a, n, ema_seed, int_division)                    # L66
    if n < 2:
        raise ValueError("mav='TSF' needs a length >= 2: linreg over one value has no slope (TradingView's answer "
                         "is not documented)")
    return _tsf(a, n)                                                  # L70


# ───────────────────────────── bands, direction, PMax (L75-L84) ─────────────────────────────

@njit(cache=True)
def _max(a, b):
    """v4's ``max(a, b)`` (L77): na when either is na, else the greater operand, exactly. Of two zeros +0.0 is the
    greater, whatever the order (IEEE 754-2019 ``maximum``; JavaScript's and Java's ``Math.max``): "the greatest of"
    does not depend on the order of the operands (the reconciliation; before it this loop returned the second
    operand on a tie)."""
    if a != a or b != b:
        return np.nan
    if a > b:
        return a
    if b > a:
        return b
    return b if math.copysign(1.0, a) < 0.0 else a


@njit(cache=True)
def _min(a, b):
    """v4's ``min(a, b)`` (L80): the mirror of ``_max``; of two zeros -0.0 is the smaller, whatever the order."""
    if a != a or b != b:
        return np.nan
    if a < b:
        return a
    if b < a:
        return b
    return b if math.copysign(1.0, a) > 0.0 else a


@njit(cache=True)
def _band_loop(mavg, long_raw, short_raw, ref, prev_final, ratchet_strict, flip_prev, flip_strict, dir0):
    """
    Steps 5-6 bar by bar: comparisons and selections only (no arithmetic). ``ref`` is what the ratchet tests (MAvg,
    or a misreading's MAvg[1] / close[1]); ``prev_final`` picks the previous final band (else the previous raw band)
    as the previous longStop; ``flip_prev`` makes the direction test the previous bands (else this bar's final ones).
    Returns the final long / short bands, longStopPrev / shortStopPrev and the direction.
    """
    n = mavg.shape[0]
    long_stop = np.empty(n)
    short_stop = np.empty(n)
    long_prev = np.empty(n)
    short_prev = np.empty(n)
    d = np.empty(n, np.int8)
    l_hist = np.nan                                  # the previous longStop: na on bar 0
    s_hist = np.nan
    d_hist = dir0                                    # L82 on bar 0, where the previous dir is na: the declared start
    for t in range(n):
        lr = long_raw[t]
        sr = short_raw[t]
        lp = l_hist if l_hist == l_hist else lr      # L76: the previous final band, else the raw one
        sp = s_hist if s_hist == s_hist else sr      # L79
        r = ref[t]
        if ratchet_strict:
            up_ok = r > lp
            dn_ok = r < sp
        else:
            up_ok = r >= lp
            dn_ok = r <= sp
        ls = lr                                      # L77: the max of the raw band and longStopPrev when the test holds
        if up_ok:
            ls = _max(lr, lp)                        # na with an na argument; of two zeros +0.0
        ss = sr                                      # L80: the min of the raw band and shortStopPrev
        if dn_ok:
            ss = _min(sr, sp)                        # of two zeros -0.0
        m = mavg[t]
        up_level = sp if flip_prev else ss
        dn_level = lp if flip_prev else ls
        if flip_strict:
            go_up = m > up_level
            go_dn = m < dn_level
        else:
            go_up = m >= up_level
            go_dn = m <= dn_level
        dv = d_hist                                  # L83
        if d_hist == -1 and go_up:
            dv = 1
        elif d_hist == 1 and go_dn:
            dv = -1
        long_stop[t] = ls
        short_stop[t] = ss
        long_prev[t] = lp
        short_prev[t] = sp
        d[t] = dv
        if prev_final:
            l_hist = ls
            s_hist = ss
        else:
            l_hist = lr
            s_hist = sr
        d_hist = dv
    return long_stop, short_stop, long_prev, short_prev, d


def _crosses(a: np.ndarray, b: np.ndarray, ieee: bool):
    """``crossover(a, b)`` and ``crossunder(a, b)`` per bar. Pine (``ieee`` false): a > b now and a <= b on the previous
    bar (a < b and a >= b for the under), false where any of the four values is na and on bar 0. ``ieee`` (a
    misreading): the previous bar's test as a negation, not (a > b) / not (a < b), true where a previous value is na,
    the bar before bar 0 included."""
    n = len(a)
    over = np.zeros(n, np.bool_)
    under = np.zeros(n, np.bool_)
    if n == 0:
        return over, under
    with np.errstate(invalid="ignore"):
        gt = a > b
        lt = a < b
        if ieee:
            over[0], under[0] = gt[0], lt[0]
            over[1:] = gt[1:] & ~gt[:-1]
            under[1:] = lt[1:] & ~lt[:-1]
        else:
            over[1:] = gt[1:] & (a[:-1] <= b[:-1])
            under[1:] = lt[1:] & (a[:-1] >= b[:-1])
    return over, under


def _flips(d: np.ndarray) -> np.ndarray:
    """+1 where the direction turns from -1 to +1, -1 where it turns from +1 to -1, 0 elsewhere (and on bar 0)."""
    f = np.zeros(len(d), np.int8)
    if len(d) > 1:
        f[1:][(d[1:] == 1) & (d[:-1] == -1)] = 1
        f[1:][(d[1:] == -1) & (d[:-1] == 1)] = -1
    return f


def bands(mavg, atr, multiplier: float = 3.0, normalize: bool = False, close=None, prev_band: str = "final",
          ratchet_test: str = "mavg", ratchet_strict: bool = True, flip_band: str = "previous",
          flip_strict: bool = True, dir0: int = 1, cross_na: str = "pine") -> Dict[str, np.ndarray]:
    """
    Steps 5-8 of the module docstring given the average and the ATR (the specification's hand test H1 feeds them
    directly): a dict with the keys ``BAND_KEYS``. ``mavg`` and ``atr`` may hold na anywhere (Pine's na rules apply:
    comparisons with na are false, max / min of na are na). ``close`` is needed with ``normalize`` (no close of 0:
    Pine's division by zero is not ported) and with ``ratchet_test="close_prev"``; it is read nowhere else.
    """
    m = _series(mavg, "mavg")
    a = _series(atr, "atr")
    n = len(m)
    if len(a) != n:
        raise ValueError(f"mavg, atr: series of equal length are expected, got {n}, {len(a)}")
    mult = _num(multiplier, "multiplier")
    normalize = _flag(normalize, "normalize")
    prev_band, ratchet_test, flip_band, dir0, cross_na = (
        _choice(x, k) for x, k in ((prev_band, "prev_band"), (ratchet_test, "ratchet_test"),
                                   (flip_band, "flip_band"), (dir0, "dir0"), (cross_na, "cross_na")))
    ratchet_strict = _flag(ratchet_strict, "ratchet_strict")
    flip_strict = _flag(flip_strict, "flip_strict")
    cl = None
    if close is not None:
        cl = _series(close, "close")
        if len(cl) != n:
            raise ValueError(f"close: {len(cl)} values against {n}")
    if (normalize or ratchet_test == "close_prev") and cl is None:
        raise ValueError("close: needed with normalize=True and with ratchet_test='close_prev'")
    if normalize and np.any(cl == 0.0):
        raise ValueError(f"close: 0 at bar {int(np.argmax(cl == 0.0))} with normalize=True; Pine's division by zero "
                         "is not ported")

    with np.errstate(over="ignore", invalid="ignore"):                 # an overflow here is computed, as in Pine
        prod = mult * a                                                # M * atr (na while the ATR is)
        off = prod / cl if normalize else prod                         # L75 / L78: (M * atr) / close with Normalize
        long_raw = m - off                                             # L75
        short_raw = m + off                                            # L78
    if ratchet_test == "mavg":
        ref = m
    elif ratchet_test == "mavg_prev":
        ref = I.hist(m, 1)
    else:
        ref = I.hist(cl, 1)
    ls, ss, lp, sp, d = _band_loop(m, long_raw, short_raw, ref, prev_band == "final", ratchet_strict,
                                   flip_band == "previous", flip_strict, int(dir0))
    pm = np.where(d == 1, ls, ss)                                      # L84
    buy, sell = _crosses(m, pm, cross_na == "ieee")                    # L93, L95
    return {
        "long_stop": ls, "short_stop": ss, "long_stop_prev": lp, "short_stop_prev": sp,
        "dir": d, "pmax": pm, "buy": buy, "sell": sell, "cross": buy | sell, "flip": _flips(d),
    }


# ───────────────────────────── the indicator ─────────────────────────────

def pmax(o, h, l, c, v=None, src="hl2", periods=10, multiplier=3.0, mav="EMA", length=10, change_atr=True,
         normalize=False, prev_band="final", ratchet_test="mavg", ratchet_strict=True, flip_band="previous",
         flip_strict=True, dir0=1, cross_na="pine", ema_seed="first", atr_tr0="hl", sma_tr0="na",
         int_division=False, var_wwma_start="zero") -> Dict[str, np.ndarray]:
    """
    PMax on one chart's bars (bid OHLC, oldest first, no na), with the script's defaults: a dict with the keys
    ``KEYS`` (the module docstring has each one's definition, first value, source lines and the time it is known).
    ``src``, ``periods``, ``multiplier``, ``mav``, ``length``, ``change_atr`` and ``normalize`` are the script's inputs
    (L8-L14); the other keywords are the readings of the module docstring, each defaulting to the script as written.
    Inputs are copied, never modified; ``v`` is not read.
    """
    o, h, l, c = (_series(x, k) for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")))
    n = len(c)
    if not len(o) == len(h) == len(l) == n:
        raise ValueError(f"o, h, l, c: series of equal length are expected, got {len(o)}, {len(h)}, {len(l)}, {n}")
    for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")):
        _finite(x, k)
    if v is not None and np.shape(v) != (n,):
        raise ValueError(f"v: a 1-D series of {n} values is expected (it is not read), got shape {np.shape(v)}")
    src = _choice(src, "src")
    p = _int(periods, "periods")
    mult = _num(multiplier, "multiplier")
    change_atr = _flag(change_atr, "change_atr")
    normalize = _flag(normalize, "normalize")
    atr_tr0 = _choice(atr_tr0, "atr_tr0")
    sma_tr0 = _choice(sma_tr0, "sma_tr0")

    with np.errstate(over="ignore", invalid="ignore"):
        s = source(o, h, l, c, src)                                    # L8
        tr_true = I.true_range(h, l, c)                                # tr(true): high - low on bar 0
    _no_overflow(s, f"src ({src})")
    _no_overflow(tr_true, "the true range")
    tr_var = tr_true.copy()                                            # v4's variable tr = tr(false): na on bar 0
    if n:
        tr_var[0] = NAN
    atr2 = I.sma(tr_var if sma_tr0 == "na" else tr_true, p)            # L19
    if change_atr:                                                     # L20: the built-in ATR, tr(true)'s RMA over P
        atr = I.rma(tr_true if atr_tr0 == "hl" else tr_var, p)
    else:
        atr = atr2.copy()
    mavg = get_ma(s, mav, length, ema_seed=ema_seed, int_division=int_division,
                  var_wwma_start=var_wwma_start)                       # L39-L74
    b = bands(mavg, atr, mult, normalize, c, prev_band=prev_band, ratchet_test=ratchet_test,
              ratchet_strict=ratchet_strict, flip_band=flip_band, flip_strict=flip_strict, dir0=dir0,
              cross_na=cross_na)                                       # L75-L84, L87-L89, L93-L96
    buy_price, sell_price = _crosses(s, b["pmax"], cross_na == "ieee")  # L90-L92, L97-L100
    return {
        "atr2": atr2, "atr": atr, "mavg": mavg,
        "long_stop": b["long_stop"], "short_stop": b["short_stop"],
        "long_stop_prev": b["long_stop_prev"], "short_stop_prev": b["short_stop_prev"],
        "dir": b["dir"], "pmax": b["pmax"], "buy": b["buy"], "sell": b["sell"], "cross": b["cross"],
        "buy_price": buy_price, "sell_price": sell_price, "cross_price": buy_price | sell_price,
        "flip": b["flip"],
    }


def i1_violations(out, mavg=None, atr=None) -> np.ndarray:
    """
    The bars where invariant I1 (module docstring) fails, as a bool array: where the ATR is above 0 and the average
    and PMax are known, dir = +1 without PMax < MAvg or dir = -1 without PMax > MAvg (or dir neither); and on every
    bar a label that is not the flip of its side (``buy != (flip == 1)`` or ``sell != (flip == -1)``). ``out`` is the
    dict of ``pmax`` (or of ``bands``, with ``mavg`` and ``atr`` given). All False with the script's defaults on
    complete bars whose ATR is above 0 from its first value on.
    """
    m = np.asarray(out["mavg"] if mavg is None else mavg, np.float64)
    a = np.asarray(out["atr"] if atr is None else atr, np.float64)
    pm = np.asarray(out["pmax"], np.float64)
    d = np.asarray(out["dir"])
    f = np.asarray(out["flip"])
    with np.errstate(invalid="ignore"):
        applies = (a > 0.0) & ~np.isnan(pm) & ~np.isnan(m)
        side_ok = np.where(d == 1, pm < m, np.where(d == -1, pm > m, False))
    bad = applies & ~side_ok
    bad |= np.asarray(out["buy"], bool) != (f == 1)
    bad |= np.asarray(out["sell"], bool) != (f == -1)
    return bad
