"""
Pivot Point SuperTrend (LonesomeTheBlue), port A: the swing pivots, their weighted centre line, the ATR bands around
it and their ratchet, the trend with its Buy / Sell flips, the trailing line and the pivot support / resistance, for
every chart bar.

    from backtesting.research import tradeiq2_market as M2, tradeiq3_ind_ppst as PP
    mk = M2.load("XAUUSDm", end="2026-11-13")            # nothing after 2026-11-13
    b = M2.Context(mk).bars("4H")                         # 1H, 4H and 1D
    out = PP.ppst(b.o, b.h, b.l, b.c)                     # the script's defaults: prd 2, factor 3, ATR period 10
    out["trend"]   # int8 per bar: +1 up, -1 down; +1 from bar 0 until the first flip
    out["buy"]     # bool: this bar's close turned the trend up (the script's Buy label and alert)
    out["tsl"]     # the trailing line at this bar's close: TUp in an up trend, TDown in a down trend

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (study 4, TradeIQ video 3); the porting specification
is ``backtest_results/tradeiq_supertrend/survey/spec_ppst.md``, cited as "spec 4.3" (its section 4, step 3) and
"trap 1" (its section 8). The script is "Pivot Point SuperTrend" (Pine v4, MPL-2.0, (c) LonesomeTheBlue). Line
numbers l.1-70 are those of the plain-text copy of the owner's file (``textutil -convert txt``; the sha256 of the
.rtf is in the spec). The source is not in this repository and none of it is copied here: every formula below is
restated in the spec's notation. 24 of the 70 lines compute (l.15-16, 23-30, 33-34, 37-43, 52-53, 58-61) and l.70
holds the "Trend Changed" alert condition. The other lines are inputs, plots, labels and colours.

Port A (this module, the production port) and port B (``tests/tradeiq3_oracle_ppst.py``) were written independently
from the script and the spec. ``tests/test_tradeiq3_ind_ppst.py`` reconciles them; port A's own tests are
``tests/test_tradeiq3_ind_ppst_a.py``. Reconciled on 29 Nov 2026: every key bit for bit on the real 1H / 4H / 1D bars
of gold and BTC under every reading, on synthetic bars and on both ports' hand tests. Port A needed no change; the
one mismatch (an arithmetic NaN after an overflow, which port B did not take for na) was in port B. The notes are
``backtest_results/tradeiq_supertrend/porting/ppst.md``.

The contract (both ports)
-------------------------
``ppst(o, h, l, c, v=None, *, prd=2, factor=3.0, pd=10, **readings)`` returns a dict with exactly the keys ``KEYS``,
in that order. Each value is a numpy array of ``len(c)`` values, one per bar, oldest first. The value at bar t is the
one the script holds at the close of bar t, computed from bars 0 .. t only (except under the one look-ahead reading,
``pivot_bar="candidate"``). It is NaN where Pine has na. Notation: H, L, C are the bars' high, low and close; p =
``prd``, F = ``factor``, n = ``pd``. The first-value column is for the defaults (p = 2, F = 3, n = 10), and f is the
first bar on which a pivot enters the centre.

============== ======= ======================================================================= ===================
key            dtype   value at bar t (script lines)                                           first value
============== ======= ======================================================================= ===================
``ph``         float64 ``pivothigh(p, p)`` (l.15) on its CONFIRMATION bar t: H(t - p) when it  bar 2p = 4 at the
                       is strictly above the p highs on each side of it; NaN on other bars     earliest
``pl``         float64 ``pivotlow(p, p)`` (l.16): L(t - p) strictly below its 2p neighbours     the same
``centre``     float64 the centre line (l.23-30, a ``var``): the first pivot, then             bar f; never NaN
                       (centre * 2 + pivot) / 3 on each bar with a pivot (the high when the    afterwards
                       bar has both, l.24); held on the other bars
``atr``        float64 the ATR of period n (l.33-34): Wilder's RMA of the true range, seeded   bar n - 1 = 9
                       with the SMA of the first n; study 1's ``tradeiq_ind.atr``, bit for bit
``up``         float64 Up = centre - (F * atr) (l.33)                                          max(9, f)
``dn``         float64 Dn = centre + (F * atr) (l.34)                                          max(9, f)
``tup``        float64 TUp (l.40): max(Up, TUp[t-1]) when C[t-1] > TUp[t-1], else Up. The      max(9, f)
                       level bar t+1's down test reads
``tdown``      float64 TDown (l.41): min(Dn, TDown[t-1]) when C[t-1] < TDown[t-1], else Dn.    max(9, f)
                       The level bar t+1's up test reads
``tsl``        float64 the trailing line (l.43): TUp when the trend is +1, else TDown, both    max(9, f)
                       of THIS bar
``support``    float64 the last pivot low, held (l.60); a pivot of exactly 0 is skipped       the first pivot low
``resistance`` float64 the last pivot high, held (l.61); likewise                             the first pivot high
``trend``      int8    +1 when C > TDown[t-1], else -1 when C < TUp[t-1], else the previous    bar 0 (+1); it can
                       bar's trend; +1 on bar 0 (l.42). +1 means up                            first change on bar
                                                                                               max(9, f) + 1
``buy``        bool    the trend is +1 and was -1 on the previous bar (l.52: the Buy label)    false on bar 0
``sell``       bool    the trend is -1 and was +1 on the previous bar (l.53: the Sell label)   false on bar 0
``change``     bool    the trend differs from the previous bar's (l.70, "Trend Changed"):      false on bar 0
                       always ``buy | sell``
============== ======= ======================================================================= ===================

In general the pivots exist from bar 2p, the ATR from bar n - 1, and up / dn / tup / tdown / tsl from max(n - 1, f).
f is the confirmation bar of the first pivot that is not exactly 0 (trap 4), so f >= 2p. ``o`` is checked (same
length, finite) but not read: the script reads no open. ``v`` (volume) is accepted for the common signature; it is
not read either, and only its length is checked.

What the script computes on each bar, in its order (spec 4)
-----------------------------------------------------------
1. Pivots (l.15-16). On bar t >= 2p, with candidate bar c = t - p: PH = H(c) when H(c) > H(j) for every j in
   [c - p, c + p], j != c, else na. PL is the same with L and <. Strict on both sides (trap 1). A pivot is therefore
   known p bars after its own bar, and the script never reads it earlier (trap 2). No pivot exists before bar 2p
   (trap 16).
2. The bar's new pivot (l.24): PH if it is "true", else PL if it is "true", else na. In Pine v4 a float used as a
   condition is true when it is neither na nor 0 (trap 4), so a pivot of exactly 0.0 counts as no pivot here and in
   step 8. A bar that is both a pivot high and a pivot low feeds only its high into the centre (trap 3).
3. The centre (l.23-30, ``var``, na at the start). With a new pivot P it becomes P when it is still na, otherwise
   ((centre * 2) + P) / 3: an exact doubling, one rounded addition, one rounded division (trap 5). Without a new
   pivot it is held.
4. The raw bands (l.33-34). A = ATR(n): the true range is H - L on bar 0 and max(max(H - L, |H - C[t-1]|),
   |L - C[t-1]|) after it. The RMA is seeded on bar n - 1 with the SMA of the first n true ranges, each divided by
   n and added newest first, and is then alpha * TR + (1 - alpha) * prev with alpha = 1 / n. M = F * A is rounded
   once; Up = centre - M and Dn = centre + M, both from this bar's centre (trap 6). The script calls the ATR twice,
   once for each band: one value (trap 12).
5. The ratchet (l.37-41). TUp = max(Up, TUp[t-1]) when C[t-1] > TUp[t-1], else Up. TDown = min(Dn, TDown[t-1])
   when C[t-1] < TDown[t-1], else Dn. Both tests are strict and have no ``nz``: while TUp[t-1] is na the test is false
   and TUp = Up (trap 7). Pine v4's ``max`` / ``min`` give na when either argument is na.
6. The trend (l.39, l.42). Trend = +1 when C > TDown[t-1], else -1 when C < TUp[t-1], else the previous bar's trend,
   which is +1 before bar 0 (an ``nz`` that falls back to 1, trap 9). The tests read the PREVIOUS bar's bands, are
   strict, and do not depend on the current trend. The up test comes first, so it wins when both hold, which needs
   crossed bands, TUp[t-1] > TDown[t-1] (trap 8). A comparison with na is false.
7. The trailing line (l.43): TUp when the trend is +1, else TDown, both from this bar. It therefore includes a pivot
   confirmed on bar t (trap 10).
8. Support / resistance (l.58-61): the bar's PL when it is true (step 2), else the previous bar's support. That is
   na until the first pivot low, then held; the resistance is the same with PH. Nothing else reads them.
9. Signals (l.52-53, l.70). Buy: the trend is +1 and was -1 on the previous bar; Sell is the mirror. The change is
   Trend - Trend[t-1] used as a condition, so it is na and false on bar 0 (trap 15) and the same as buy or sell
   afterwards.
Display only, not ported: the pivot marks and the support / resistance circles, drawn p bars back (their plots are
offset by -p bars, l.19-20, 64-65; trap 13). Also the line's colour, which is none on a flip bar so that the plot
shows a gap (l.46, trap 14), the centre line plot (l.49) and the labels (l.54-55, drawn at the line on the flip bar).

What is known when (no look-ahead)
----------------------------------
Every value of bar t uses bars 0 .. t only and is final at the bar's close. The script has no ``security``, no
``barstate`` and no ``varip``; on TradingView's live bar everything can change until the close. A pivot of bar c
appears on bar c + p (``ph`` / ``pl`` are stored on that bar, never on bar c), so the centre, the bands and the line
move on the confirmation bar. The trend test of bar t reads TUp / TDown of bar t - 1, so a pivot confirmed on bar t
can move a flip only from bar t + 1. The levels of the next bar's test are known one bar ahead, at bar t's close:
a stop at ``tsl[t]`` during bar t + 1 is the intrabar version of the close-based flip. Removing the bars after t
changes nothing up to t (tested), except under ``pivot_bar="candidate"``, which reads p bars into the future.

The readings (keyword arguments; each default is the script as written)
-----------------------------------------------------------------------
Every alternative the spec names (its trap table and its list of misreadings for the sharpness test, spec 9) is a
keyword. Only the defaults are the script; the alternatives exist for the PREREG's sensitivity rows and for the
reconciliation's sharpness checks. ``READINGS`` maps each keyword to its allowed values, the default first.

================== ================== =======================================================================
keyword            default            alternatives (trap)
================== ================== =======================================================================
``ties``           ``"strict"``       (1) TradingView does not document ties. The default is strict on both
                                      sides, study 2's reading (PREREG 6.2, MSD-P5, WYCKOFF-P6). ``"left"``
                                      lets an equal value stand on the older side, ``"right"`` on the newer
                                      side, ``"both"`` on either side (the candidate is then the highest of
                                      its 2p + 1 bars)
``pivot_bar``      ``"confirmation"`` (2, 13) ``"candidate"`` stores each pivot on its own bar c, p bars before
                                      it can be known: LOOK-AHEAD, kept only to show that the tests are
                                      sharp. The centre, the bands and the support / resistance move with it.
                                      The last p bars then have no pivot
``lastpp``         ``"ph"``           (3) on a bar with both pivots: ``"pl"`` lets the low win, ``"both"``
                                      feeds the high and then the low into the centre (two updates)
``centre_formula`` ``"script"``       (5) ``"step"``: centre + (P - centre) / 3; ``"weights"``: (2.0 / 3.0)
                                      * centre + P / 3. The same number in real arithmetic, other last bits
``bands_centre``   ``"current"``      (6) ``"previous"``: the bands from the previous bar's centre (a pivot
                                      then reaches the bands one bar later)
``ratchet``        ``"script"``       (7) ``"nz"``: TUp[t-1] and TDown[t-1] replaced by 0 when na in the
                                      ratchet (not in the trend test). It changes no number while Up > 0 and
                                      the closes are positive
``trend_bands``    ``"previous"``     (8) ``"current"``: the trend tests read this bar's TUp / TDown. It moves
                                      the trend only where the close lies between the previous bar's band and
                                      this bar's: rare at the defaults (124 of 500,000 random-walk bars),
                                      frequent with factor 1 or ATR 1
``trend_test``     ``"script"``       (8) ``"conditioned"``: the up test only from a -1 trend and the down
                                      test only from a +1 trend, as in Kivanc's Supertrend (its trend
                                      conditioning, not its ``nz`` fallbacks). The two differ only after
                                      crossed bands
``line_bands``     ``"current"``      (10) ``"previous"``: the line drawn from the previous bar's TUp / TDown
``start_window``   ``"full"``         (16) ``"short"``: the window is cut at bar 0, so candidates 0 .. p - 1
                                      are tested against the bars that exist (pivots from bar p)
================== ================== =======================================================================

The traps without an alternative are recorded but have no keyword. Trap 4: v4 truthiness, as written. Trap 9: the
start at +1. Trap 11: ``factor`` is the integer 3 in the script with a 0.1 step; 3 * A = 3.0 * A exactly, and a
fractional factor is accepted. Trap 12: one ATR. Traps 13 and 14: display only. Trap 15: no change on bar 0.

Inputs
------
``o``, ``h``, ``l``, ``c``: 1-D, the same length, finite (bars never hold na); copied, never modified. ``v``: None or
1-D of the same length (not read). ``prd``: an integer in [1, 50]; ``factor``: a finite number >= 1; ``pd``: an
integer >= 1. These are the script's ``minval`` / ``maxval`` (l.6-8). An integral float such as 2.0 is accepted as an
integer; a bool or a string is refused. A reading outside its values raises ValueError, and an unknown keyword raises
TypeError. The inputs and readings are keyword-only.

Arithmetic and speed
--------------------
IEEE doubles in the script's order. Vectorised numpy does the pivots, the bands (one product, then one subtraction or
addition), the line, the support / resistance and the signals. Two numba loops (``cache=True``) do the sequential
parts: the centre's fold over the pivots, and the ratchet with the trend. Neither loop multiplies and then adds,
except under ``centre_formula="weights"``. numba does not fuse a multiply and an add here (no fastmath; checked on
arm64, and the tests compare every reading against plain Python floats). A series of 60,000 bars takes about 10 ms
after the first compilation (under a second, then cached by numba).
"""

from __future__ import annotations

import math
from typing import Dict, Optional

import numpy as np
from numba import njit

from . import tradeiq_ind as I

__all__ = ["KEYS", "FLOAT_KEYS", "DTYPES", "DEFAULTS", "READINGS", "LOOKAHEAD_READINGS", "truthy", "pivots", "ppst",
           "pivot_events", "flip_events"]

NAN = math.nan

KEYS = ("ph", "pl", "centre", "atr", "up", "dn", "tup", "tdown", "tsl", "support", "resistance", "trend", "buy",
        "sell", "change")
FLOAT_KEYS = KEYS[:11]
DTYPES: Dict[str, type] = {**{k: np.float64 for k in FLOAT_KEYS}, "trend": np.int8, "buy": np.bool_,
                           "sell": np.bool_, "change": np.bool_}

DEFAULTS: Dict[str, float] = {     # the script's inputs (line of each input)
    "prd": 2,                      # l.6 "Pivot Point Period": from 1 to 50
    "factor": 3.0,                 # l.7 "ATR Factor": at least 1, in steps of 0.1 (written as the integer 3: trap 11)
    "pd": 10,                      # l.8 "ATR Period": at least 1
}

READINGS: Dict[str, tuple] = {     # keyword -> its values; the first is the script as written (the default)
    "ties": ("strict", "left", "right", "both"),                # trap 1
    "pivot_bar": ("confirmation", "candidate"),                 # traps 2 and 13 ("candidate" is look-ahead)
    "lastpp": ("ph", "pl", "both"),                             # trap 3
    "centre_formula": ("script", "step", "weights"),            # trap 5
    "bands_centre": ("current", "previous"),                    # trap 6
    "ratchet": ("script", "nz"),                                # trap 7
    "trend_bands": ("previous", "current"),                     # trap 8
    "trend_test": ("script", "conditioned"),                    # trap 8
    "line_bands": ("current", "previous"),                      # trap 10
    "start_window": ("full", "short"),                          # trap 16
}
LOOKAHEAD_READINGS: Dict[str, str] = {"pivot_bar": "candidate"}  # the readings that read bars after t

_LASTPP = {"ph": 0, "pl": 1, "both": 2}
_FORMULA = {"script": 0, "step": 1, "weights": 2}


# ───────────────────────────── input checks ─────────────────────────────

def _series(x, name: str) -> np.ndarray:
    a = np.array(x, dtype=np.float64)              # a copy: the caller's array is never modified
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D series is expected, got shape {a.shape}")
    return a


def _int_in(x, name: str, lo: int, hi: Optional[int] = None) -> int:
    """An integer input in [lo, hi] (an integral float such as 2.0 is accepted, a bool or a string is not)."""
    if isinstance(x, (bool, np.bool_, str, bytes)):
        raise ValueError(f"{name}: a number is expected, got {x!r}")
    try:
        f = float(x)
    except (TypeError, ValueError):
        raise ValueError(f"{name}: a number is expected, got {x!r}") from None
    if not (math.isfinite(f) and f.is_integer() and f >= lo and (hi is None or f <= hi)):
        raise ValueError(f"{name}: an integer in [{lo}, {'inf' if hi is None else hi}] is expected, got {x!r}")
    return int(f)


def _num_min(x, name: str, lo: float) -> float:
    """A float input with its ``minval`` (finite; a bool or a string is refused)."""
    if isinstance(x, (bool, np.bool_, str, bytes)):
        raise ValueError(f"{name}: a number is expected, got {x!r}")
    try:
        f = float(x)
    except (TypeError, ValueError):
        raise ValueError(f"{name}: a number is expected, got {x!r}") from None
    if not (math.isfinite(f) and f >= lo):
        raise ValueError(f"{name}: a finite number >= {lo} is expected (the script's minval), got {x!r}")
    return f


def _reading(name: str, value) -> str:
    allowed = READINGS[name]
    if not (isinstance(value, str) and value in allowed):
        raise ValueError(f"{name}: one of {', '.join(map(repr, allowed))} is expected, got {value!r}")
    return value


# ───────────────────────────── Pine v4 pieces ─────────────────────────────

def truthy(x) -> np.ndarray:
    """A float used as a condition in Pine v4 (``x ? a : b``, ``if x``): true when it is neither na nor 0 (trap 4)."""
    a = np.asarray(x, dtype=np.float64)
    return ~np.isnan(a) & (a != 0.0)


def pivots(x, prd: int, high: bool = True, ties: str = "strict", start_window: str = "full") -> np.ndarray:
    """
    ``pivothigh`` (``high``) or ``pivotlow`` of x, prd bars on each side, stored on the confirmation bar. On bar t, with
    c = t - prd, the value is x[c] when x[c] beats each of x[c - prd .. c - 1] (older) and x[c + 1 .. c + prd] (newer:
    up to the current bar t), else NaN. "Beats" is ``>`` for a high and ``<`` for a low; ``ties`` relaxes it to
    ``>=`` / ``<=`` on the older side (``"left"``), the newer side (``"right"``) or both (``"both"``). With
    ``start_window="full"`` there is no value before bar 2 prd, where the window first holds 2 prd + 1 bars.
    ``"short"`` also tests candidates 0 .. prd - 1 against the older bars that exist (a candidate on bar 0 has none),
    on bars prd .. 2 prd - 1. ``x`` must be finite.
    """
    a = _series(x, "x")
    if not np.isfinite(a).all():
        raise ValueError("x: na or an infinite value; pivots are taken on complete bars")
    p = _int_in(prd, "prd", 1)
    ties = _reading("ties", ties)
    start_window = _reading("start_window", start_window)
    eq_old = ties in ("left", "both")
    eq_new = ties in ("right", "both")
    n = len(a)
    out = np.full(n, NAN)

    def beats(cen, other, eq):
        if high:
            return cen >= other if eq else cen > other
        return cen <= other if eq else cen < other

    if n >= 2 * p + 1:                               # candidates c = p .. n-1-p, confirmed on t = c + p = 2p .. n-1
        cen = a[p:n - p]
        ok = np.ones(n - 2 * p, dtype=bool)
        for k in range(1, p + 1):
            ok &= beats(cen, a[p - k:n - p - k], eq_old)       # x[c - k]
            ok &= beats(cen, a[p + k:n - p + k], eq_new)       # x[c + k]
        out[2 * p:] = np.where(ok, cen, NAN)
    if start_window == "short":                      # candidates c = 0 .. p-1 on bars t = p .. 2p-1
        for t in range(p, min(2 * p, n)):
            ci = t - p
            v = a[ci]
            if bool(np.all(beats(v, a[:ci], eq_old))) and bool(np.all(beats(v, a[ci + 1:t + 1], eq_new))):
                out[t] = v
    return out


def _to_candidate(x: np.ndarray, p: int) -> np.ndarray:
    """The look-ahead reading: the value of confirmation bar t moved to its candidate bar t - p (NaN on the last p)."""
    out = np.full(len(x), NAN)
    if len(x) > p:
        out[:len(x) - p] = x[p:]
    return out


def _held_truthy(x: np.ndarray) -> np.ndarray:
    """l.60-61: the value on each bar where it is true (not na, not 0), else the previous bar's; na before the first."""
    n = len(x)
    idx = np.where(truthy(x), np.arange(n), -1)
    last = np.maximum.accumulate(idx) if n else idx
    return np.where(last >= 0, x[np.maximum(last, 0)], NAN)


# ───────────────────────────── the sequential parts (numba) ─────────────────────────────

@njit(cache=True)
def _pmax(a, b):
    """v4 ``max(a, b)``: na when either is na."""
    if a != a or b != b:
        return np.nan
    return a if a > b else b


@njit(cache=True)
def _pmin(a, b):
    if a != a or b != b:
        return np.nan
    return a if a < b else b


@njit(cache=True)
def _update(centre, v, formula):
    """l.26-30: the first pivot starts the centre; then the weighted step (``formula``: 0 the script's, 1 step,
    2 weights; trap 5)."""
    if centre != centre:
        return v
    if formula == 0:
        return (centre * 2.0 + v) / 3.0
    if formula == 1:
        return centre + (v - centre) / 3.0
    return (2.0 / 3.0) * centre + v / 3.0


@njit(cache=True)
def _centre_kernel(ph, pl, order, formula):
    """l.23-30 on every bar: ``order`` 0 = the high wins (l.24), 1 = the low wins, 2 = the high and then the low. A
    pivot enters only when it is true (not na, not 0: trap 4)."""
    n = ph.shape[0]
    out = np.empty(n)
    centre = np.nan
    for t in range(n):
        a = ph[t]
        b = pl[t]
        ta = a == a and a != 0.0
        tb = b == b and b != 0.0
        if order == 0:
            if ta:
                centre = _update(centre, a, formula)
            elif tb:
                centre = _update(centre, b, formula)
        elif order == 1:
            if tb:
                centre = _update(centre, b, formula)
            elif ta:
                centre = _update(centre, a, formula)
        else:
            if ta:
                centre = _update(centre, a, formula)
            if tb:
                centre = _update(centre, b, formula)
        out[t] = centre
    return out


@njit(cache=True)
def _band_kernel(c, up, dn, nz_ratchet, current_bands, conditioned):
    """
    l.37-42 on every bar: the ratchet of TUp / TDown, then the trend. ``nz_ratchet``: na replaced by 0 in the ratchet
    (trap 7). ``current_bands``: the trend reads this bar's bands (trap 8). ``conditioned``: the up test only from
    -1, the down test only from +1 (trap 8). Comparisons with na (NaN) are false, as in Pine.
    """
    n = c.shape[0]
    tup = np.empty(n)
    tdn = np.empty(n)
    trend = np.empty(n, np.int8)
    tu1 = np.nan                                   # TUp[t-1]
    td1 = np.nan                                   # TDown[t-1]
    c1 = np.nan                                    # C[t-1]
    tr1 = 1                                        # Trend[t-1], taken as +1 before bar 0 (l.42, trap 9)
    for t in range(n):
        ru = tu1
        rd = td1
        if nz_ratchet:
            if ru != ru:
                ru = 0.0
            if rd != rd:
                rd = 0.0
        if c1 > ru:
            tu = _pmax(up[t], ru)
        else:
            tu = up[t]
        if c1 < rd:
            td = _pmin(dn[t], rd)
        else:
            td = dn[t]
        if current_bands:
            bu = tu
            bd = td
        else:
            bu = tu1
            bd = td1
        x = c[t]
        if conditioned:
            if tr1 == -1 and x > bd:
                tr = 1
            elif tr1 == 1 and x < bu:
                tr = -1
            else:
                tr = tr1
        else:
            if x > bd:
                tr = 1
            elif x < bu:
                tr = -1
            else:
                tr = tr1
        tup[t] = tu
        tdn[t] = td
        trend[t] = tr
        tu1 = tu
        td1 = td
        c1 = x
        tr1 = tr
    return tup, tdn, trend


# ───────────────────────────── the indicator ─────────────────────────────

def ppst(o, h, l, c, v=None, *, prd=2, factor=3.0, pd=10, ties="strict", pivot_bar="confirmation", lastpp="ph",
         centre_formula="script", bands_centre="current", ratchet="script", trend_bands="previous",
         trend_test="script", line_bands="current", start_window="full") -> Dict[str, np.ndarray]:
    """
    Pivot Point SuperTrend on one chart's bars (bid OHLC, oldest first, no na), with the script's defaults: a dict
    with the keys ``KEYS``. The module docstring gives each key's definition, script lines and first value, and the
    readings. Inputs are copied, never modified.
    """
    o, h, l, c = (_series(x, k) for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")))
    n = len(c)
    if not len(o) == len(h) == len(l) == n:
        raise ValueError(f"o, h, l, c: series of equal length are expected, got {len(o)}, {len(h)}, {len(l)}, {n}")
    for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")):
        if not np.isfinite(x).all():
            raise ValueError(f"{k}: na or an infinite value at bar {int(np.argmax(~np.isfinite(x)))}; bars are "
                             "expected to be complete")
    if v is not None:
        vv = _series(v, "v")
        if len(vv) != n:
            raise ValueError(f"v: {len(vv)} values against {n} bars")
    p = _int_in(prd, "prd", 1, 50)
    fac = _num_min(factor, "factor", 1.0)
    n_atr = _int_in(pd, "pd", 1)
    ties, pivot_bar, lastpp, centre_formula, bands_centre, ratchet, trend_bands, trend_test, line_bands, \
        start_window = (_reading(k, val) for k, val in (
            ("ties", ties), ("pivot_bar", pivot_bar), ("lastpp", lastpp), ("centre_formula", centre_formula),
            ("bands_centre", bands_centre), ("ratchet", ratchet), ("trend_bands", trend_bands),
            ("trend_test", trend_test), ("line_bands", line_bands), ("start_window", start_window)))

    ph = pivots(h, p, True, ties, start_window)                              # l.15
    pl = pivots(l, p, False, ties, start_window)                             # l.16
    if pivot_bar == "candidate":                                             # look-ahead (traps 2, 13)
        ph, pl = _to_candidate(ph, p), _to_candidate(pl, p)
    centre = _centre_kernel(ph, pl, _LASTPP[lastpp], _FORMULA[centre_formula])   # l.23-30
    atr = I.atr(h, l, c, n_atr)                                              # l.33-34 (one value: trap 12)
    base = centre if bands_centre == "current" else I.hist(centre, 1)
    m = fac * atr
    up = base - m                                                            # l.33
    dn = base + m                                                            # l.34
    tup, tdown, trend = _band_kernel(c, up, dn, ratchet == "nz", trend_bands == "current",
                                     trend_test == "conditioned")            # l.37-42
    if line_bands == "current":                                              # l.43
        tsl = np.where(trend == 1, tup, tdown)
    else:
        tsl = np.where(trend == 1, I.hist(tup, 1), I.hist(tdown, 1))
    buy = np.zeros(n, dtype=bool)                                            # l.52-53, l.70: false on bar 0
    sell = np.zeros(n, dtype=bool)
    change = np.zeros(n, dtype=bool)
    if n > 1:
        buy[1:] = (trend[1:] == 1) & (trend[:-1] == -1)
        sell[1:] = (trend[1:] == -1) & (trend[:-1] == 1)
        change[1:] = trend[1:] != trend[:-1]
    support = _held_truthy(pl)                                               # l.60
    resistance = _held_truthy(ph)                                            # l.61
    return {
        "ph": ph, "pl": pl, "centre": centre, "atr": atr, "up": up, "dn": dn, "tup": tup, "tdown": tdown,
        "tsl": tsl, "support": support, "resistance": resistance, "trend": trend, "buy": buy, "sell": sell,
        "change": change,
    }


# ───────────────────────────── event tables ─────────────────────────────

def pivot_events(out: Dict[str, np.ndarray], prd: int, pivot_bar: str = "confirmation") -> Dict[str, np.ndarray]:
    """
    The pivots of an output of ``ppst`` (run with this ``prd`` and ``pivot_bar``), one row per pivot that exists (a
    pivot of exactly 0 included), by confirmation bar, a high before a low of the same bar: ``side`` (int8, +1 high,
    -1 low), ``bar`` (the candidate bar c, where the pivot is), ``confirm_bar`` (c + prd, the bar whose close makes it
    known) and ``value`` (H(c) or L(c)).
    """
    p = _int_in(prd, "prd", 1, 50)
    at = _reading("pivot_bar", pivot_bar)
    ph = np.asarray(out["ph"], np.float64)
    pl = np.asarray(out["pl"], np.float64)
    bh, bl = np.flatnonzero(~np.isnan(ph)), np.flatnonzero(~np.isnan(pl))
    rows = np.concatenate((bh, bl)).astype(np.int64)
    side = np.concatenate((np.ones(len(bh), np.int8), np.full(len(bl), -1, np.int8)))
    value = np.concatenate((ph[bh], pl[bl]))
    order = np.lexsort((-side, rows))
    rows, side, value = rows[order], side[order], value[order]
    if at == "confirmation":
        return {"side": side, "bar": rows - p, "confirm_bar": rows, "value": value}
    return {"side": side, "bar": rows, "confirm_bar": rows + p, "value": value}


def flip_events(out: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
    """The flips of an output of ``ppst``: ``bar``, ``side`` (int8, +1 Buy, -1 Sell) and ``tsl`` (the trailing line on
    the flip bar, where the script draws the label, l.54-55)."""
    buy = np.asarray(out["buy"], bool)
    sell = np.asarray(out["sell"], bool)
    bars = np.flatnonzero(buy | sell).astype(np.int64)
    side = np.where(buy[bars], 1, -1).astype(np.int8)
    return {"bar": bars, "side": side, "tsl": np.asarray(out["tsl"], np.float64)[bars]}
