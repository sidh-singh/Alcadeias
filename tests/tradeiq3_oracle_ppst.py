"""
Pivot Point SuperTrend (LonesomeTheBlue, Pine v4), PORT B: the oracle of ``backtesting/research/tradeiq3_ind_ppst.py``
(TradeIQ study 4, video 3: the Supertrend family). The plan is ``backtest_results/tradeiq_supertrend/PREREG.md``; the
porting spec is ``backtest_results/tradeiq_supertrend/survey/spec_ppst.md`` (cited below as "spec", its traps as
"trap N").

What this is
------------
A literal, bar-by-bar transcription of the script's logic in plain Python. There is one loop over the bars, oldest
first. The script's variables are Python variables, and Pine's na is ``None`` inside the loop (NaN only in the arrays
returned). A float NaN that the arithmetic itself produces is na too (``na``), as in Pine, whose float na is NaN; that
happens only when a value overflows to infinity (inf - inf), never on the study's bars. Each Pine built-in that keeps
state across bars (``pivothigh``, ``pivotlow``, ``atr`` and the ``rma`` / ``sma`` inside it) is one object per call
site, called once per bar exactly where the script calls it. Only the standard library and ``math`` compute; numpy
only carries the inputs and the outputs. It is written to be obviously right, not fast. It was written from the
script and the spec alone. Port A's code was not read; its docstring was read afterwards only to check that the keys
and dtypes below are the same (they were, so nothing changed). Reconciled with port A on 29 Nov 2026
(``tests/test_tradeiq3_ind_ppst.py``; the notes are ``backtest_results/tradeiq_supertrend/porting/ppst.md``):
identical bit for bit. The one change it needed is the ``na`` rule (a NaN from the arithmetic is na), which no bar of
the study reaches.

The script: "Pivot Point SuperTrend" (c) LonesomeTheBlue, Mozilla Public License 2.0, Pine v4, 70 lines, the owner's
copy "Pivot Point SuperTrend Indicator.rtf" of the study's source folder (sha256 4ec2f847...3646, as in the spec).
Line numbers ``l.N`` are those of ``textutil -convert txt -stdout`` of that file. It is third-party code: it is cited
here, never copied. The lines that compute are l.15-16, 23-30, 33-34, 37-43, 52-53, 58-61 and 70; the rest are inputs,
plots and alerts.

The contract
------------
``ppst(o, h, l, c, v=None, *, prd=2, factor=3, pd=10, <readings>)`` returns a dict with exactly the keys ``KEYS``, in
that order. Each is a numpy array of ``len(c)`` values, one per bar, oldest first; index t holds the value at bar t's
close. NaN where Pine has na.

==============  =======  ===================================================================================
key             dtype    value at bar t (the script's names; "first" = the first bar with a value, defaults)
==============  =======  ===================================================================================
``ph``          float64  ``ph`` (l.15), Pine's ``pivothigh`` with ``prd`` bars on each side: high[t - 2] when bar
                         t - 2 is a pivot high, else NaN. It is set on the CONFIRMATION bar t, 2 bars after the
                         pivot bar. First: bar 4
``pl``          float64  ``pl`` (l.16), ``pivotlow`` likewise: low[t - 2]. First: bar 4
``centre``      float64  ``center`` (l.23-30), a ``var``: NaN until the first pivot's confirmation bar, then the
                         weighted centre after this bar's update; never NaN again
``atr``         float64  the ATR of period ``Pd`` (l.33-34): Wilder's RMA of the true range. First: bar 9 (pd - 1)
``up``          float64  ``Up`` (l.33): the centre minus ``factor`` times the ATR. First: max(9, the first
                         confirmation bar)
``dn``          float64  ``Dn`` (l.34): the centre plus ``factor`` times the ATR. First: the same
``tup``         float64  ``TUp`` (l.40): the lower band, ratcheted up while the previous close stays above it
``tdown``       float64  ``TDown`` (l.41): the upper band, ratcheted down while the previous close stays below it
``tsl``         float64  ``Trailingsl`` (l.43): TUp when the trend is +1, else TDown (this bar's bands)
``support``     float64  ``support`` (l.60): the value of the last pivot low, NaN before the first
``resistance``  float64  ``resistance`` (l.61): the value of the last pivot high, NaN before the first
``trend``       int8     ``Trend`` (l.42): +1 up, -1 down. +1 from bar 0 (l.42 falls back to 1 when there is no
                         previous trend); never 0
``buy``         bool     ``bsignal`` (l.52): the trend is +1 on this bar and was -1 on the previous one (false on
                         bar 0)
``sell``        bool     ``ssignal`` (l.53): the trend is -1 on this bar and was +1 on the previous one (false on
                         bar 0)
``change``      bool     the change of ``Trend``, the "Trend Changed" alert's condition (l.70); false on bar 0.
                         Since the trend is never 0 or na, ``change == buy | sell``
==============  =======  ===================================================================================

Inputs: the bid OHLC of the chart's bars, 1-D, finite, of equal length. ``o`` is checked but not read (the script
reads high, low and close only). ``v`` (the study's uniform signature) is not read; when given, its length is
checked. The script's inputs, with their ranges (l.6-8): ``prd`` an integer 1-50 ("Pivot Point Period"),
``factor`` a number >= 1 ("ATR Factor": written as the integer 3 with a step of 0.1; 3 and 3.0 give the same bits,
trap 11), ``pd`` an integer >= 1 ("ATR Period"). The display inputs (l.9-12) change no number and are not ported.
An integral float (2.0) is accepted for an integer; anything else outside the ranges raises ``ValueError``.

The script, bar by bar (the default readings)
---------------------------------------------
1. ``ph`` and ``pl`` (l.15-16) are Pine's ``pivothigh`` and ``pivotlow`` with ``prd`` bars on each side (their default
   sources, high and low). The candidate is the bar ``prd`` bars back, c = t - prd. Its high must be STRICTLY above the
   ``prd`` highs before it (the older side, c - prd .. c - 1) and the ``prd`` highs after it (the newer side, c + 1 ..
   t); the value is high[c] on bar t, na otherwise. There is no value before bar 2 * prd: the window needs 2 * prd + 1
   bars. Lows mirror this with ``<``.
2. ``lastpp`` (l.24) is ``ph`` when ``ph`` is true as a condition, else ``pl`` when ``pl`` is, else na. When ``lastpp``
   is true (l.25), it starts the centre if the centre is still na (l.26-27); otherwise the centre becomes
   (centre * 2 + pivot) / 3, the pivot being ``lastpp`` (l.30). ``center`` is a ``var`` (l.23): it keeps its value
   between bars. On a bar with both pivots only the high enters the centre. The arithmetic is the doubling (exact),
   one rounded addition, one rounded division.
3. Up = centre - (factor * ATR) and Dn = centre + (factor * ATR) (l.33-34), from this bar's centre (after step 2).
   Each of the two lines calls the ATR of period ``Pd``: two call sites; both are run, and they give the same value
   (trap 12).
4. TUp(t) = max(Up(t), TUp(t-1)) when close(t-1) > TUp(t-1), else Up(t); TDown(t) = min(Dn(t), TDown(t-1)) when
   close(t-1) < TDown(t-1), else Dn(t) (l.37-41). Both are declared na and recomputed on every bar, so they carry state
   only through ``[1]``, the previous bar's final value. There is no ``nz``: while TUp(t-1) is na the test is false
   and TUp = Up.
5. Trend(t) = +1 when close(t) > TDown(t-1), else -1 when close(t) < TUp(t-1), else Trend(t-1), taken as +1 when
   there is no previous bar (l.39, l.42). The previous bar's bands, strict comparisons, the up-test first, no
   condition on the current trend; +1 on bar 0.
6. ``Trailingsl`` is TUp(t) when Trend(t) is +1, else TDown(t) (l.43); ``bsignal``, ``ssignal`` (l.52-53); ``support``
   is ``pl`` when ``pl`` is true as a condition, else support(t-1), and ``resistance`` likewise with ``ph``
   (l.58-61); the change of the trend (l.70).

Pine v4 rules used throughout (spec section 3): arithmetic with na gives na; every comparison with na is false;
v4's ``max`` / ``min`` with na give na; ``nz(x, y)`` is y when x is na; a float NaN is na (``na``: ``None`` or NaN). A
NUMBER USED AS A CONDITION (``ph`` and ``pl`` in l.24 and l.60-61, ``lastpp`` in l.25) is true when it is neither na
nor 0 (``truthy``): a pivot whose price is exactly 0.0 counts as no pivot for the centre and for support /
resistance, although ``pivotlow`` returns 0.0 (prices are never 0 on the study's bars; trap 4). IEEE doubles in the
order written, no fused multiply-add.

The ATR of l.33-34 follows TradingView's reference code (``pine_atr``, ``pine_rma``, ``pine_sma``): the true range
of bar 0 is high - low (``na(high[1])``), later ``max(max(high - low, abs(high - close[1])), abs(low - close[1]))``;
``sum := na(sum[1]) ? sma(tr, Pd) : alpha * tr + (1 - alpha) * nz(sum[1])`` with ``alpha = 1 / Pd``. The ``sma`` is a
call site in the ternary's first branch, so it runs only while ``sum[1]`` is na: the seed, on bar Pd - 1, is
``sum := sum + tr[i] / Pd`` over i = 0 (this bar) .. Pd - 1. This is study 1's ``tradeiq_ind.atr`` bit for bit
(tested).

The readings (keyword arguments; each default is the script as written, the spec's reading)
-------------------------------------------------------------------------------------------
Every alternative exists only to measure a trap or to show that a test is sharp (spec section 9, "Is the test
sharp?"). ``READINGS`` lists the allowed values, the default first.

* ``ties`` (trap 1; TradingView does not document pivot ties): "strict" (default, the house reading of study 2: the
  candidate beats all 2 * prd neighbours), "left" (an equal value passes on the older side), "right" (on the newer
  side), "both" (on both sides). The same rule applies to highs and lows.
* ``pivot_at`` (trap 2): "confirmation" (default: the value on bar c + prd) or "pivot": the value on the pivot bar
  c itself. "pivot" READS bars c + 1 .. c + prd before they close: it is a LOOK-AHEAD of prd bars on every pivot, kept
  only to show that a test catches it. With it the last prd bars can have no pivot.
* ``pivot_window`` (trap 16): "full" (default: no pivot before bar 2 * prd) or "short": at the start, a candidate with
  fewer than prd older bars is tested against the bars that exist (extra pivots on bars prd .. 2 * prd - 1 only).
* ``both_pivots`` (trap 3, l.24): what enters the centre on a bar with both pivots. "ph" (default, l.24 as written:
  ``ph`` if it is true, else ``pl`` if it is true, else na; the high only), "pl" (the mirror: ``pl`` first, then
  ``ph``), "ph_pl" (both in turn, the high first), "pl_ph" (both, the low first). Support and resistance take both
  pivots under every reading.
* ``centre_formula`` (trap 5, l.30): "script" (default: (centre * 2 + pivot) / 3), "step"
  (centre + (pivot - centre) / 3), "weights" ((2 / 3) * centre + pivot / 3). The same number in exact arithmetic; the
  last bits differ on most pivots.
* ``band_centre`` (trap 6): "current" (default: the bands from the centre after this bar's update) or "previous"
  (from ``center[1]``, the centre before it).
* ``ratchet_nz`` (trap 7): False (default, as written) or True: TUp(t-1) and TDown(t-1) passed through ``nz`` (na
  becomes 0) in l.40-41, not in the trend test. At positive closes it changes something only when Up < 0 on the first
  bar with bands: TUp is then ``max(Up, 0)`` = 0 there, and the ratchet carries the difference on.
* ``trend_bands`` (trap 8): "previous" (default: l.42 reads TDown(t-1) / TUp(t-1)) or "current" (this bar's bands).
* ``trend_rule`` (trap 8): "script" (default: the tests do not depend on the trend) or "conditioned" (Kivanc's
  Supertrend rule: up only from -1 and when close(t) > TDown(t-1), down only from +1 and when close(t) < TUp(t-1)).
  The two differ only with crossed bands (TUp(t-1) > TDown(t-1)).
* ``tsl_bands`` (trap 10): "current" (default: TSL(t) from TUp(t) / TDown(t)) or "previous" (from TUp(t-1) /
  TDown(t-1); the line lags one bar).

What is known when (no look-ahead with the default readings)
-------------------------------------------------------------
Every value of bar t is computed from bars 0 .. t, so it is known at bar t's close and never changes afterwards.
There is no ``security`` call, no ``lookahead`` and no ``barstate`` branch. ``ph`` / ``pl`` on bar t describe bar t - 2:
a pivot is known 2 bars after its bar, and the centre, the bands and support / resistance move only then. The trend
test of bar t + 1 reads TUp(t) and TDown(t), known at bar t's close. The script draws the pivot marks and the S/R
circles 2 bars back (a plot offset of -prd bars, l.19-20, l.64-65): display only, never applied to the data here
(trap 13). The line's colour gap on flip bars (l.46) is display only (trap 14). ``tests/test_tradeiq3_ind_ppst_b.py``
checks the causality by truncation; ``pivot_at="pivot"`` fails that check by design.

What the readings change on our bars
------------------------------------
Measured on 28 Nov 2026 with this file on the study's 1H / 4H / 1D bars, from the data start (gold 2016-01-03, BTC
2018-01-01) to 2026-11-13. These are event counts only: no rule was run.

* Pivots (highs and lows), "strict": gold 17,432 / 4,997 / 739 and BTC 22,111 / 5,610 / 891 (1H / 4H / 1D). "left",
  "right" and "both" add 16, 15 and 31 on gold 1H, 2, 2 and 4 on gold 4H, 7, 6 and 13 on BTC 1H, and none on the
  other three series. Bars with both pivots (trap 3): gold 344 / 287 / 19, BTC 496 / 178 / 33. No bar of any series
  has crossed bands (TUp > TDown).
* Flips: gold 1,041 / 281 / 39, BTC 1,143 / 297 / 49. The flips (bar and side) that a reading does not share with the
  default, in the order gold 1H, 4H, 1D, BTC 1H, 4H, 1D:

  ======================================  ===================================
  reading                                 flips not shared
  ======================================  ===================================
  ``ties`` "left" / "right" / "both"      4 / 6 / 8 on gold 1H; 0 elsewhere
  ``pivot_at="pivot"`` (look-ahead)       306, 82, 2, 304, 84, 12
  ``pivot_window="short"``                0, 0, 0, 0, 0, 2
  ``both_pivots`` "pl"                    124, 92, 8, 118, 34, 8
  ``both_pivots`` "ph_pl"                 92, 74, 4, 84, 24, 6
  ``both_pivots`` "pl_ph"                 56, 56, 4, 46, 16, 2
  ``band_centre="previous"``              214, 84, 0, 196, 78, 2
  ``trend_bands="current"``               12, 2, 2, 4, 2, 0
  ``centre_formula``, ``tsl_bands``       0 (they move the line only)
  ``ratchet_nz``, ``trend_rule``          0 (they change no value at all)
  ======================================  ===================================

  The line changes on many more bars. The two ``centre_formula`` alternatives change its last bits on 26,122 and
  43,071 of gold's 63,998 1H bars, and ``tsl_bands="previous"`` changes it on 20,862. So every reading shows on
  these bars except ``ratchet_nz`` (no band is negative) and ``trend_rule="conditioned"`` (no bands cross). Those
  two show only in the hand tests (traps 7 and 8).

Outside the contract
--------------------
``pivot_events`` and ``flip_events`` list the spec's event tables (section 9) from an output: every pivot with its
pivot bar and its confirmation bar, every flip with its side and its trailing line. ``pivot_test``, ``PivotSite``,
``Sma``, ``Rma`` and ``Atr`` are the call sites, public for the tests.
"""

from __future__ import annotations

import math
import numbers
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

__all__ = [
    "KEYS", "FLOAT_KEYS", "DEFAULTS", "READINGS", "NAN",
    "na", "truthy", "nz", "vmax", "vmin",
    "Sma", "Rma", "Atr", "pivot_test", "PivotSite",
    "ppst", "pivot_events", "flip_events",
]

NAN = float("nan")

KEYS = ("ph", "pl", "centre", "atr", "up", "dn", "tup", "tdown", "tsl", "support", "resistance", "trend", "buy",
        "sell", "change")
FLOAT_KEYS = ("ph", "pl", "centre", "atr", "up", "dn", "tup", "tdown", "tsl", "support", "resistance")
BOOL_KEYS = ("buy", "sell", "change")

DEFAULTS = {"prd": 2, "factor": 3, "pd": 10}            # l.6-8

READINGS = {                                            # the default (the script as written) first
    "ties": ("strict", "left", "right", "both"),
    "pivot_at": ("confirmation", "pivot"),
    "pivot_window": ("full", "short"),
    "both_pivots": ("ph", "pl", "ph_pl", "pl_ph"),
    "centre_formula": ("script", "step", "weights"),
    "band_centre": ("current", "previous"),
    "ratchet_nz": (False, True),
    "trend_bands": ("previous", "current"),
    "trend_rule": ("script", "conditioned"),
    "tsl_bands": ("current", "previous"),
}


# ───────────────────────────── Pine v4 values (na is None) ─────────────────────────────

def na(x) -> bool:
    """``na(x)``: x is na, that is ``None`` or a float NaN. Pine's float na is NaN, so a NaN the arithmetic produces
    (inf - inf after an overflow; the only way one can arise from finite bars) is na as well. Reconciliation:
    port B first tested only ``is None``, so after an overflow the max of Up = NaN and the previous TUp (l.33, l.40)
    gave the previous TUp instead of na; see ``tests/test_tradeiq3_ind_ppst.py``."""
    return x is None or x != x


def truthy(x) -> bool:
    """A v4 number used as a condition (``x ? a : b``, ``if x``): true when it is neither na nor 0 (spec 3.3)."""
    return not na(x) and x != 0


def nz(x, y=0.0):
    """``nz(x, y)``: y when x is na."""
    return y if na(x) else x


def _gt(a, b) -> bool:
    """``a > b``: false when either is na."""
    return a is not None and b is not None and a > b


def _lt(a, b) -> bool:
    """``a < b``: false when either is na."""
    return a is not None and b is not None and a < b


def _eq(a, b) -> bool:
    """``a == b``: false when either is na."""
    return a is not None and b is not None and a == b


def _add(a, b):
    return None if a is None or b is None else a + b


def _sub(a, b):
    return None if a is None or b is None else a - b


def _mul(a, b):
    return None if a is None or b is None else a * b


def vmax(a, b):
    """v4 ``max(a, b)``: na when either is na."""
    if na(a) or na(b):
        return None
    return a if a >= b else b


def vmin(a, b):
    """v4 ``min(a, b)``: na when either is na."""
    if na(a) or na(b):
        return None
    return a if a <= b else b


# ───────────────────────────── the call sites ─────────────────────────────
# One object per call site; each call is one execution of that call site, with the argument's current value.

class Sma:
    """``sma(x, length)`` at one call site, as TradingView's reference ``pine_sma``: ``sum := sum + x[i] / length`` for
    i = 0 (this execution) .. length - 1; na while the call site holds fewer than ``length`` values (``x[i]`` is na)."""

    def __init__(self, length: int):
        self.length = length
        self.x: List[Optional[float]] = []

    def __call__(self, x: Optional[float]) -> Optional[float]:
        self.x.append(x)
        if len(self.x) < self.length:
            return None
        total = 0.0
        for i in range(self.length):
            xi = self.x[-1 - i]                             # x[i]
            if xi is None:
                return None
            total = total + xi / self.length
        return total


class Rma:
    """``rma(src, length)``, the reference ``pine_rma``: ``alpha = 1/length``; ``sum := na(sum[1]) ? sma(src, length) :
    alpha * src + (1 - alpha) * nz(sum[1])``. The ``sma`` sits in the ternary's first branch, so it runs only while
    ``sum[1]`` is na: on the first ``length`` executions. The ``nz`` is dead code in the second branch (``sum[1]`` is
    not na there) and is left out. A NaN after an overflow (``0 * inf`` when ``length`` is 1) is carried on, as study
    1's ``tradeiq_ind.rma`` carries it (spec 3.5: the ATR is study 1's bit for bit), not re-seeded as ``pine_rma``
    would; no finite bar of the study comes near it."""

    def __init__(self, length: int):
        self.alpha = 1 / length
        self.sum_1: Optional[float] = None                 # sum[1]
        self.sma = Sma(length)

    def __call__(self, src: Optional[float]) -> Optional[float]:
        if self.sum_1 is None:
            s = self.sma(src)
        else:
            s = _add(_mul(self.alpha, src), _mul(1 - self.alpha, self.sum_1))
        self.sum_1 = s
        return s


class Atr:
    """``atr(length)`` = ``rma(tr(true), length)``, the reference ``pine_atr``: ``trueRange = na(high[1]) ? high - low :
    max(max(high - low, abs(high - close[1])), abs(low - close[1]))``. ``tr`` keeps the last true range (tests)."""

    def __init__(self, length: int):
        self.rma = Rma(length)
        self.high_1: Optional[float] = None                # high[1]
        self.close_1: Optional[float] = None               # close[1]
        self.tr: Optional[float] = None

    def __call__(self, high: float, low: float, close: float) -> Optional[float]:
        if self.high_1 is None:
            tr = high - low
        else:
            tr = vmax(vmax(high - low, abs(high - self.close_1)), abs(low - self.close_1))
        self.high_1, self.close_1, self.tr = high, close, tr
        return self.rma(tr)


def _beats(x: float, y: float, mode: str, equal_passes: bool) -> bool:
    if mode == "high":
        return x > y or (equal_passes and x == y)
    return x < y or (equal_passes and x == y)


def pivot_test(src: Sequence[float], c: int, left: int, right: int, mode: str, ties: str = "strict",
               short: bool = False) -> Optional[float]:
    """
    The pivot rule for candidate bar ``c`` of ``src`` (values indexed by bar): ``src[c]`` when it beats each of the
    ``left`` values before it (the OLDER side, bars c - left .. c - 1) and each of the ``right`` values after it (the
    NEWER side, bars c + 1 .. c + right); else None. "Beats" is ``>`` for mode "high", ``<`` for mode "low"; ``ties``
    lets an equal value pass on the older side ("left"), the newer side ("right"), both ("both") or neither
    ("strict"). A window that does not fit in ``src`` gives None, except that ``short`` lets the older side be cut at
    bar 0 (trap 16).
    """
    if c < 0 or c + right > len(src) - 1:
        return None
    if c - left < 0 and not short:
        return None
    x = src[c]
    older_equal = ties in ("left", "both")
    newer_equal = ties in ("right", "both")
    for j in range(max(0, c - left), c):
        if not _beats(x, src[j], mode, older_equal):
            return None
    for j in range(c + 1, c + right + 1):
        if not _beats(x, src[j], mode, newer_equal):
            return None
    return x


class PivotSite:
    """``pivothigh(left, right)`` (mode "high", source high) or ``pivotlow(left, right)`` (mode "low", source low) at
    one call site, Pine v4. Each execution appends the source's current value; the candidate is ``source[right]``,
    tested against ``source[0 .. right - 1]`` (newer) and ``source[right + 1 .. right + left]`` (older). The window
    ends at the current bar, so nothing later is read."""

    def __init__(self, left: int, right: int, mode: str, ties: str = "strict", short: bool = False):
        self.left, self.right, self.mode, self.ties, self.short = left, right, mode, ties, short
        self.src: List[float] = []

    def __call__(self, x: float) -> Optional[float]:
        self.src.append(x)
        return pivot_test(self.src, len(self.src) - 1 - self.right, self.left, self.right, self.mode, self.ties,
                          self.short)


# ───────────────────────────── inputs ─────────────────────────────

def _series(x, name: str) -> List[float]:
    a = np.asarray(x, dtype=np.float64)
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D series is expected, got shape {a.shape}")
    return a.tolist()                                       # Python floats: the loop computes in plain Python


def _inputs(o, h, l, c, v) -> Tuple[List[float], List[float], List[float]]:
    cols = {}
    for name, x in (("o", o), ("h", h), ("l", l), ("c", c)):
        vals = _series(x, name)
        if not all(math.isfinite(z) for z in vals):
            raise ValueError(f"{name}: every price must be finite (Pine's handling of an na bar is not ported)")
        cols[name] = vals
    if len({len(z) for z in cols.values()}) != 1:
        raise ValueError("o, h, l, c: series of equal length are expected")
    if v is not None and len(_series(v, "v")) != len(cols["c"]):
        raise ValueError("v: the same length as the prices is expected (it is not read)")
    return cols["h"], cols["l"], cols["c"]


def _number(x) -> bool:
    return isinstance(x, numbers.Real) and not isinstance(x, (bool, np.bool_))


def _integer(x, name: str, lo: int, hi: Optional[int]) -> int:
    if not _number(x):
        raise ValueError(f"{name}: an integer is expected, got {x!r}")
    f = float(x)
    if not (math.isfinite(f) and f == math.floor(f) and f >= lo and (hi is None or f <= hi)):
        span = f"{lo} .. {hi}" if hi is not None else f">= {lo}"
        raise ValueError(f"{name}: an integer {span} is expected (the script's input range), got {x!r}")
    return int(f)


def _factor(x) -> float:
    if not _number(x):
        raise ValueError(f"factor: a number is expected, got {x!r}")
    f = float(x)
    if not (math.isfinite(f) and f >= 1.0):
        raise ValueError(f"factor: a number >= 1 is expected (the minimum of l.7), got {x!r}")
    return f


def _reading(name: str, value):
    allowed = READINGS[name]
    if name == "ratchet_nz":
        if not isinstance(value, (bool, np.bool_)):
            raise ValueError(f"ratchet_nz: True or False, got {value!r}")
        return bool(value)
    if not isinstance(value, str) or value not in allowed:
        raise ValueError(f"{name}: one of {allowed}, got {value!r}")
    return value


# ───────────────────────────── the script ─────────────────────────────

def ppst(o, h, l, c, v=None, *, prd=2, factor=3, pd=10, ties="strict", pivot_at="confirmation",
         pivot_window="full", both_pivots="ph", centre_formula="script", band_centre="current", ratchet_nz=False,
         trend_bands="previous", trend_rule="script", tsl_bands="current") -> Dict[str, np.ndarray]:
    """LonesomeTheBlue's Pivot Point SuperTrend on the bars (o, h, l, c), oldest first: the contract of the module
    docstring, a dict with the keys ``KEYS``, every array of len(bars). Each statement cites the line it transcribes;
    the keyword arguments after ``pd`` are the readings (module docstring; the defaults are the script)."""
    highs, lows, closes = _inputs(o, h, l, c, v)
    prd = _integer(prd, "prd", 1, 50)                       # l.6   default 2, from 1 to 50
    Factor = _factor(factor)                                # l.7   default 3, at least 1, in steps of 0.1
    Pd = _integer(pd, "pd", 1, None)                        # l.8   default 10, at least 1
    ties = _reading("ties", ties)
    pivot_at = _reading("pivot_at", pivot_at)
    short = _reading("pivot_window", pivot_window) == "short"
    both_pivots = _reading("both_pivots", both_pivots)
    centre_formula = _reading("centre_formula", centre_formula)
    band_centre = _reading("band_centre", band_centre)
    ratchet_nz = _reading("ratchet_nz", ratchet_nz)
    trend_bands = _reading("trend_bands", trend_bands)
    trend_rule = _reading("trend_rule", trend_rule)
    tsl_bands = _reading("tsl_bands", tsl_bands)

    ph_site = PivotSite(prd, prd, "high", ties, short)      # l.15  the pivot high, prd bars on each side
    pl_site = PivotSite(prd, prd, "low", ties, short)       # l.16  the pivot low, likewise
    atr_site_33 = Atr(Pd)                                   # l.33  the ATR of period Pd
    atr_site_34 = Atr(Pd)                                   # l.34  the same ATR: a second call site, the same value

    cols: Dict[str, list] = {k: [] for k in KEYS}

    center = None                                           # l.23  a var: na at the start, kept from bar to bar
    # x[1]: each variable's final value on the previous bar (na on bar 0)
    close_1 = None
    TUp_1 = None
    TDown_1 = None
    Trend_1 = None
    support_1 = None
    resistance_1 = None

    for t in range(len(closes)):
        high, low, close = highs[t], lows[t], closes[t]

        # l.15-16  the pivots of the bar prd bars back, confirmed now
        if pivot_at == "confirmation":
            ph = ph_site(high)
            pl = pl_site(low)
        else:                                               # MISREADING (look-ahead): bar t's own pivot, read now
            ph = pivot_test(highs, t, prd, prd, "high", ties, short)
            pl = pivot_test(lows, t, prd, prd, "low", ties, short)

        # l.23-30  the centre
        center_1 = center                                   # center[1]: the var before this bar's update
        if both_pivots == "ph":
            lastpp = ph if truthy(ph) else (pl if truthy(pl) else None)         # l.24
            entering = [lastpp]
        elif both_pivots == "pl":
            lastpp = pl if truthy(pl) else (ph if truthy(ph) else None)
            entering = [lastpp]
        elif both_pivots == "ph_pl":
            entering = [ph, pl]
        else:
            entering = [pl, ph]
        for lastpp in entering:
            if truthy(lastpp):                              # l.25  lastpp true as a condition
                if na(center):                              # l.26  the centre still na
                    center = lastpp                         # l.27
                elif centre_formula == "script":
                    center = (center * 2 + lastpp) / 3      # l.30
                elif centre_formula == "step":
                    center = center + (lastpp - center) / 3
                else:
                    center = (2 / 3) * center + lastpp / 3

        # l.33-34  the raw bands
        atr_33 = atr_site_33(high, low, close)
        atr_34 = atr_site_34(high, low, close)
        if not (atr_33 == atr_34 or (na(atr_33) and na(atr_34))):            # na on both sites is agreement
            raise AssertionError(f"bar {t}: the two ATR call sites (l.33, l.34) disagree ({atr_33!r}, {atr_34!r})")
        base = center if band_centre == "current" else center_1
        Up = _sub(base, _mul(Factor, atr_33))               # l.33  the centre minus factor times the ATR
        Dn = _add(base, _mul(Factor, atr_34))               # l.34  the centre plus factor times the ATR

        # l.37-41  the ratcheted bands
        TUp = None                                          # l.37  declared na on every bar
        TDown = None                                        # l.38  declared na on every bar
        Trend = 0                                           # l.39  declared 0 on every bar
        tup_1 = nz(TUp_1) if ratchet_nz else TUp_1
        tdown_1 = nz(TDown_1) if ratchet_nz else TDown_1
        TUp = vmax(Up, tup_1) if _gt(close_1, tup_1) else Up                    # l.40
        TDown = vmin(Dn, tdown_1) if _lt(close_1, tdown_1) else Dn              # l.41

        # l.42  the trend
        if trend_bands == "previous":
            up_level, down_level = TDown_1, TUp_1
        else:
            up_level, down_level = TDown, TUp
        if trend_rule == "script":
            Trend = 1 if _gt(close, up_level) else (-1 if _lt(close, down_level) else nz(Trend_1, 1))
        else:
            before = nz(Trend_1, 1)
            if before == -1 and _gt(close, up_level):
                Trend = 1
            elif before == 1 and _lt(close, down_level):
                Trend = -1
            else:
                Trend = before

        # l.43  the trailing line
        if tsl_bands == "current":
            Trailingsl = TUp if Trend == 1 else TDown
        else:
            Trailingsl = TUp_1 if Trend == 1 else TDown_1

        # l.52-53  the signals
        bsignal = Trend == 1 and _eq(Trend_1, -1)
        ssignal = Trend == -1 and _eq(Trend_1, 1)

        # l.58-61  support / resistance
        resistance = None                                   # l.58  declared na on every bar
        support = None                                      # l.59  declared na on every bar
        support = pl if truthy(pl) else support_1           # l.60
        resistance = ph if truthy(ph) else resistance_1     # l.61

        # l.70  the change of the trend, the alert's condition
        changed = truthy(_sub(Trend, Trend_1))

        for k, x in (("ph", ph), ("pl", pl), ("centre", center), ("atr", atr_33), ("up", Up), ("dn", Dn),
                     ("tup", TUp), ("tdown", TDown), ("tsl", Trailingsl), ("support", support),
                     ("resistance", resistance), ("trend", Trend), ("buy", bsignal), ("sell", ssignal),
                     ("change", changed)):
            cols[k].append(x)

        close_1, TUp_1, TDown_1, Trend_1 = close, TUp, TDown, Trend
        support_1, resistance_1 = support, resistance

    out: Dict[str, np.ndarray] = {}
    for k in FLOAT_KEYS:
        out[k] = np.array([NAN if x is None else x for x in cols[k]], dtype=np.float64)
    out["trend"] = np.array(cols["trend"], dtype=np.int8)
    for k in BOOL_KEYS:
        out[k] = np.array(cols[k], dtype=np.bool_)
    return {k: out[k] for k in KEYS}


# ───────────────────────────── event tables (outside the contract) ─────────────────────────────

def pivot_events(r: Dict[str, np.ndarray], prd: int = 2) -> List[Tuple[str, int, int, float]]:
    """The pivots of an output ``r`` of ``ppst`` (``pivot_at="confirmation"``): ``(kind, pivot_bar, confirmation_bar,
    value)`` with kind "H" or "L", ordered by confirmation bar, "H" before "L" on one bar."""
    rows = []
    for t in range(len(r["ph"])):
        for kind, key in (("H", "ph"), ("L", "pl")):
            x = float(r[key][t])
            if x == x:
                rows.append((kind, t - prd, t, x))
    return rows


def flip_events(r: Dict[str, np.ndarray]) -> List[Tuple[int, int, float]]:
    """The flips of an output ``r`` of ``ppst``: ``(bar, side, tsl)``, side +1 on a Buy bar and -1 on a Sell bar, with
    the trailing line of that bar (where the script draws the label, l.54-55)."""
    rows = []
    for t in range(len(r["trend"])):
        if bool(r["buy"][t]):
            rows.append((t, 1, float(r["tsl"][t])))
        elif bool(r["sell"][t]):
            rows.append((t, -1, float(r["tsl"][t])))
    return rows
