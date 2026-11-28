"""
Supertrend (KivancOzbilgic, Pine v4), port A: the ATR, both bands after their ratchet, the trend, the plotted line and
the Buy / Sell / direction-change events, for every chart bar.

    from backtesting.research import tradeiq2_market as M2, tradeiq3_ind_st as ST
    mk = M2.load("XAUUSDm", end="2026-11-13")             # nothing after the study's development end is loaded
    b = M2.Context(mk).bars("4H")                         # 1H, 4H and 1D
    out = ST.st(b.o, b.h, b.l, b.c)                       # the script's defaults: ATR(10) Wilder, x3.0, hl2
    out["buy"], out["sell"]   # bool per bar: the flip bars (the "Buy" / "Sell" labels, l.22-28), known at the close
    out["trend"]              # int8: +1 up (the line under price), -1 down; +1 from bar 0
    out["line"]               # float64: the plotted Supertrend, the lower band in an up trend, the upper in a down one

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (study 4; this port does not depend on it: it ports the
script as written and exposes every reading of the specification as a keyword whose default is the script's literal
behaviour). The specification is ``backtest_results/tradeiq_supertrend/survey/spec_st.md`` (its trap numbers are
cited below). The script is "Supertrend" (l.2; Pine v4, 37 lines; the copy names no author and no licence, the video
credits KivancOzbilgic), the owner's copy ``Supertrend Indicator.rtf``. Line numbers (l.) are those of its plain-text
conversion (``textutil -convert txt -stdout``). The source itself is not in this repository. Port A (this module, the
production port) and port B (``tests/tradeiq3_oracle_st.py``) are written independently from the source and the
specification. 14 of the 37 lines compute anything (l.10-20, 22, 26, 36); the rest are inputs, plots, fills and alerts.

Reconciled with port B on 29 Nov 2026 (``tests/test_tradeiq3_ind_st.py``; the porting notes are
``backtest_results/tradeiq_supertrend/porting/st.md``): on the 1H, 4H and 1D bars of both symbols from each data start
to 2026-11-13, every key is identical bit for bit, with the defaults and under every reading, and so on synthetic bars
(random walks, ties, zero ranges, gaps, short series, every combination of the readings). The one mismatch was in
both ports: the sign of a zero when l.14's ``max`` or l.17's ``min`` meets +0.0 and -0.0. Each port returned the
operand in a fixed position, and the two positions differed. Both now follow the order-free rule (``_max`` /
``_min``). It needs prices of exactly zero, so it never occurs on the study's bars.

The contract (both ports)
-------------------------
``st(o, h, l, c, v=None, periods=10, src="hl2", multiplier=3.0, change_atr=True, **readings)`` returns a dict with
exactly the keys ``KEYS``, each an array of ``len(c)`` values, one per bar, oldest first, each the value at that bar's
close. "First" is the first bar with a value under the defaults (bar 0 = the first bar given); "known" is the close
at which the value is final.

=========== ======= ===== ========= ===============================================================================
key         dtype   first known     value (the script's names; defaults shown)
=========== ======= ===== ========= ===============================================================================
``atr2``    float64 10    close t   ``atr2`` (l.10): the 10-bar SMA of v4's built-in variable ``tr``, which is
                                    ``tr(false)``, na on bar 0; computed on every bar, whatever ``change_atr``
``atr``     float64 9     close t   ``atr`` (l.11): with ``changeATR`` true the built-in ATR of 10 bars, Wilder's RMA
                                    of ``tr(true)`` (bar 0: high - low) seeded with the SMA of the first 10 true
                                    ranges; with ``change_atr=False`` a copy of ``atr2`` (first value at bar 10)
``up``      float64 9     close t   the lower band after its ratchet (l.12, l.14): the raw band, the source minus the
                                    multiplier times ``atr``, replaced by the greater of the raw band and ``up1``
                                    when the previous close is strictly above ``up1``
``dn``      float64 9     close t   the upper band after its ratchet (l.15, l.17): the raw band, the source plus the
                                    multiplier times ``atr``, replaced by the smaller of the raw band and ``dn1``
                                    when the previous close is strictly below ``dn1``
``up1``     float64 9     close t-1 ``up1`` (l.13): the previous bar's final lower band, the level a close below
                                    which flips an up trend (l.20). On the first bar with a value it is that bar's
                                    own raw band (the ``nz`` fallback), known only at that bar's close
``dn1``     float64 9     close t-1 ``dn1`` (l.16): the mirror; a close above it flips a down trend
``trend``   int8    0     close t   ``trend`` (l.18-20): +1 up (the line under price), -1 down. +1 on bar 0 and
                                    through the warm-up; never na. NOT ``ta.supertrend``'s sign (there -1 is up)
``line``    float64 9     close t   the plotted Supertrend (l.21, l.25): ``up`` where ``trend`` is +1, else ``dn``;
                                    NaN in the warm-up (drawn with breaks)
``buy``     bool    -     close t   ``buySignal`` (l.22): the trend is +1 on this bar and was -1 on the bar before, a
                                    flip up. The "Buy" label and circle sit at ``up`` of the same bar (l.23-24).
                                    False on bar 0
``sell``    bool    -     close t   ``sellSignal`` (l.26): the trend is -1 on this bar and was +1 on the bar before, a
                                    flip down, at ``dn`` (l.27-28). False on bar 0
``change``  bool    -     close t   ``changeCond`` (l.36): the trend differs from the bar before's, i.e. ``buy or
                                    sell``. False on bar 0
=========== ======= ===== ========= ===============================================================================

With finite bars and the default readings every float key is NaN before its first value and finite from it on (the
reading ``nz_fallback="zero"`` puts 0.0 in ``up1`` / ``dn1`` on the warm-up bars). In general (P = ``periods``,
F = the first bar of the ATR in use): the RMA from bar P - 1, ``atr2`` from bar P (P - 1 with ``sma_tr0="hl"``), so
F = P - 1 with ``change_atr`` and F = ``atr2``'s first bar without it; ``up``, ``dn``, ``line``, ``up1`` and ``dn1``
from F. No flip is possible before F (every test compares with na); on F a flip down needs a close below this bar's
own raw lower band, i.e. a bar range above ``2 * multiplier`` ATR (6 ATR). ``o`` is checked (same length, finite) but
read only when ``src`` reads it (``"open"``, ``"ohlc4"``); ``v`` (volume) is accepted for the study's common call
signature, checked for its length, and never read: the script reads no volume.

What the script computes on each bar, in its order
--------------------------------------------------
Pine rules (``spec_st.md`` section 3; study 1's ``tradeiq_ind`` conventions): ``x[1]`` is the previous bar's FINAL
value of ``x`` (after every ``:=`` of that bar) and na on bar 0; arithmetic with na is na; every comparison with na is
false, so ``cond ? a : b`` gives ``b``; v4's ``max`` / ``min`` with an na argument give na; ``nz(x, y)`` is ``y`` when
``x`` is na. The script declares no ``var``: state carries over only through ``x[1]``.

In the steps, s(t) is the source, M the multiplier, P the period and C(t) the close of bar t.

1. The source (l.5), ``hl2`` by default: s(t) = ``(high + low) / 2``.
2. ``atr2`` (l.10): the SMA over P bars of v4's variable ``tr``, which is ``tr(false)``: ``max(max(high - low,
   abs(high - close[1])), abs(low - close[1]))``, na on bar 0. ``sma`` as TradingView's reference ``pine_sma``:
   ``sum := sum + x[i] / length`` for i = 0 (this bar) .. length - 1, na while the window holds an na. The first
   window without bar 0 is bars 1..10: ``atr2`` starts at bar 10. Computed on every bar; used only with
   ``change_atr=False``.
3. ``atr`` (l.11): the built-in ATR of P bars when the input ``changeATR`` is true, else ``atr2``. ``atr(n)`` = RMA
   of ``tr(true)`` (bar 0: high - low), as ``pine_rma``: na until n values exist, then their ``pine_sma`` (bar 9:
   ``TR(9)/10 + TR(8)/10 + ... + TR(0)/10`` added in that order), then ``alpha * tr + (1 - alpha) * prev`` with
   ``alpha = 1.0 / n``. The call sits in a ternary, but ``changeATR`` is a constant input, so the RMA runs on every
   bar or never.
4. The lower band. l.12: the raw band s(t) - (M * atr(t)). l.13: ``up1`` is the previous bar's final band, or, when
   that is na (the warm-up and the first bar with an ATR), THIS bar's raw band. l.14: the band is max(raw band,
   ``up1``) when C(t-1) > ``up1``, else the raw band: the band only rises while the previous close stays strictly
   above it, and a previous close at or below it resets it to the raw value. On bar 0 the previous close is na: no
   ratchet.
5. The upper band (l.15-17), the mirror: the raw band s(t) + (M * atr(t)); ``dn1`` the previous bar's final band, or
   this bar's raw band when that is na; min(raw band, ``dn1``) when C(t-1) < ``dn1``, else the raw band. Both bands
   run on every bar whatever the trend; nothing resets at a flip.
6. The trend (l.18-20): set to 1 (l.18), then to the previous bar's final trend when there is one (l.19); then (l.20)
   a trend of -1 turns to +1 when C(t) > ``dn1``, otherwise a trend of +1 turns to -1 when C(t) < ``up1``, otherwise
   it stays. The close is compared with ``up1`` / ``dn1``, the PREVIOUS bar's final bands (not this bar's ratcheted
   ``up`` / ``dn``), strictly.
7. ``buySignal``, ``sellSignal`` (l.22, l.26) and ``changeCond`` (l.36). All three are false on bar 0, where the
   previous bar's trend is na.
8. Display only, not ported: the plots and their colours (l.21, l.25, l.29), the labels and circles (l.23-24,
   l.27-28), the fills (l.30-33), the alerts (l.34-35, l.37), ``showsignals`` and ``highlighting`` (l.8-9), and
   ``precision=2`` (l.2), which formats the status line and rounds nothing. ``resolution=""`` (l.2) adds a timeframe
   setting that is the chart's at its default: no ``security`` call.

How it is computed here: the source, the product ``multiplier * atr`` and the two raw bands are numpy operations, one
at a time in the script's order (the product rounded, then the sum: two roundings per raw band, no fused
multiply-add). The ATRs come from study 1's verified helpers (``tradeiq_ind.true_range``, ``sma``, ``rma``), which
follow ``pine_sma`` / ``pine_rma`` in that order. The recursion of steps 4-6 is one numba loop (``_bands_trend``) that
only compares and selects floats: it does no arithmetic, so it returns operands bit for bit (``max`` / ``min`` give
one of their arguments: the greater / smaller, and of two zeros +0.0 / -0.0 whatever the order, IEEE 754-2019
``maximum`` / ``minimum`` as JavaScript's and Java's ``Math.max`` / ``Math.min``; ``_max``, ``_min``). The events and
the line are numpy selections of the loop's output.

Readings (``spec_st.md`` section 8): keywords, the default being the script as written
-----------------------------------------------------------------------------------------
* ``sma_tr0`` (trap 1, l.10): ``"na"``: ``atr2`` averages v4's variable ``tr`` = ``tr(false)``, na on bar 0.
  ``"hl"``: bar 0's true range is high - low (``tr(true)``, what ``atr()`` uses). It adds one value, ``atr2`` at bar
  P - 1 (equal to the RMA's seed); from bar P on both readings are equal. It moves the bands' start only with
  ``change_atr=False``.
* ``nz_fallback`` (traps 4c and 6, l.13, l.16): ``"raw"``: where the previous band is na, ``up1`` / ``dn1`` fall
  back to this bar's raw band. ``"zero"``: to 0 (``ta.supertrend`` reads a missing previous band as 0): ``up1`` / ``dn1`` are
  0.0 on bars 0..F, ``up`` at F is ``max(raw, 0)`` (after a previous close above 0), and the tests on F compare the
  close with 0, so no flip down is possible there. Warm-up only.
* ``prev_band`` (trap 5, l.13, l.16): ``"final"``: the previous band these lines read is the previous bar's final
  band, after its ratchet (Pine's history). ``"raw"``: the previous bar's raw band, a misreading: the ratchet then
  holds for one bar at most; other bands and flips everywhere.
* ``ratchet_strict`` (traps 4b and 7, l.14, l.17): ``True``: the previous close must be strictly above ``up1`` /
  strictly below ``dn1``, so a previous close exactly on the band resets it. ``False``: ``>=`` / ``<=``, the band
  keeps its level at equality (what ``ta.supertrend`` does). Differs only after an exact equality.
* ``flip_band`` (trap 4a, l.20): ``"previous"``: the close is tested against ``up1`` / ``dn1``. ``"current"``: against
  this bar's ``up`` / ``dn`` after the ratchet (``ta.supertrend``'s way). Moves flips where the close lies between the
  two levels.
* ``flip_strict`` (trap 7, l.20): ``True``: the close must be strictly above ``dn1`` / strictly below ``up1``, so a
  close exactly on the level does not flip. ``False``: ``>=`` / ``<=``.
* ``trend0`` (trap 8, l.18-19): ``1``: the literal start value 1 of l.18, so +1 on bar 0. ``-1``: the other start; a
  different first flip, in the warm-up only.
* ``change_bar0`` (trap 13, l.36): ``False``: on bar 0 the previous trend is na, so l.36's inequality is false (every
  comparison with na is false). ``True``: the IEEE reading (na differs from everything): ``change`` on bar 0 only.
  ``buy`` and ``sell`` are false on bar 0 under both (they test whether the previous trend is -1 / +1).

The readings compose (each keyword changes only its own step), so the band and flip logic of ``ta.supertrend`` is
approached with ``nz_fallback="zero", ratchet_strict=False, flip_band="current"``, but NOT reproduced: its direction
rule, its start (direction 1, which means down there, while ``atr[1]`` is na) and its sign convention differ. The
built-in control belongs to the rules, not to this port.

Not readings (the script is unambiguous; each is guarded by a test, no keyword): both bands are updated on every bar
whatever the trend and nothing resets at a flip (trap 9); the arithmetic order (the product of M and the ATR first,
then the difference from the source), one rounding per operation (trap 10); no rounding to ``precision=2`` (trap
11); ``max`` / ``min`` return an operand, and their result does not depend on the order of the operands, signed zeros
included (trap 12); +1 means up (trap 3). The ATR's seed is ``pine_rma``'s (the SMA of the first P true ranges);
TradingView's native ``atr`` seeds at the chart's first loaded bar, which only the data start decides.

What is known when (no look-ahead)
----------------------------------
Every value of bar t uses bars 0..t only and is final at the close of bar t: the true range reads the high, low and
close of t and the close of t - 1, the bands the previous bar's bands and close. ``up1`` / ``dn1`` of bar t are
``up`` / ``dn`` of bar t - 1, known one bar ahead, except on the first bar with a value, where they are that bar's own
raw bands (known at its close). A stop order resting at ``up1`` during bar t is therefore not look-ahead after the
warm-up, but it is a different rule from the script's close-based flip (``spec_st.md`` section 7). No ``security``
call, no pivots, no offsets, no ``barstate`` branch: nothing repaints on closed bars (on TradingView's realtime bar a
flip can appear and vanish before the close). Removing the bars after t changes nothing up to t (tested).

The data start matters for a while: the ATR's seed fades as ``(1 - 1/P)^k`` (0.9^k: below 1e-16 relative after about
350 bars), and two runs from different starts share their bands once both have reset each band, and their trend from
the next flip on. Run from the data start, with at least 500 bars before the first scored bar.

Speed: about 9 ms for 77,000 bars (BTC 1H since 2018), 7 ms of it study 1's ``rma`` (a Python loop); the numba loop
takes under 1 ms, after a first compilation of about 0.5 s (then cached by numba).
"""

from __future__ import annotations

import math
import numbers
from typing import Dict

import numpy as np
from numba import njit

from . import tradeiq_ind as I

__all__ = ["KEYS", "FLOAT_KEYS", "DEFAULTS", "READINGS", "CHOICES", "SOURCES", "source", "st"]

NAN = math.nan

KEYS = ("atr2", "atr", "up", "dn", "up1", "dn1", "trend", "line", "buy", "sell", "change")
FLOAT_KEYS = ("atr2", "atr", "up", "dn", "up1", "dn1", "line")

DEFAULTS = {                       # the script's inputs that compute (line of each input)
    "periods": 10,                 # l.4: the ATR period
    "src": "hl2",                  # l.5: the price source
    "multiplier": 3.0,             # l.6: the ATR multiplier (step 0.1, no bounds)
    "change_atr": True,            # l.7, labelled as a change of method: True = atr() (Wilder), False = atr2 (SMA)
}

READINGS = {                       # spec_st.md section 8; the default is the script as written
    "sma_tr0": "na",               # trap 1: bar 0's true range inside atr2 ("na" = v4's variable tr, "hl")
    "nz_fallback": "raw",          # traps 4c, 6: an na previous band falls back to the raw band ("raw") or 0 ("zero")
    "prev_band": "final",          # trap 5: the previous bar's band is its final band ("final") or its raw one ("raw")
    "ratchet_strict": True,        # traps 4b, 7: the previous close strictly above up1 (True) or >= (False)
    "flip_band": "previous",       # trap 4a: the flip tests up1 / dn1 ("previous") or this bar's up / dn ("current")
    "flip_strict": True,           # trap 7: the close strictly below up1 (True) or <= (False)
    "trend0": 1,                   # trap 8: the trend on bar 0, 1 as written (1) or -1
    "change_bar0": False,          # trap 13: the change on bar 0, where the previous trend is na: False or True
}

CHOICES = {
    "sma_tr0": ("na", "hl"),
    "nz_fallback": ("raw", "zero"),
    "prev_band": ("final", "raw"),
    "flip_band": ("previous", "current"),
    "trend0": (1, -1),
}

SOURCES = ("open", "high", "low", "close", "hl2", "hlc3", "ohlc4")     # Pine v4's built-in price sources


# ───────────────────────────── input checks ─────────────────────────────

def _series(x, name: str) -> np.ndarray:
    a = np.array(x, dtype=np.float64)              # a copy: the caller's array is never modified
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D series is expected, got shape {a.shape}")
    return a


def _int(n, name: str) -> int:
    """An ``input.integer`` used as a length: an integer >= 1 (an integral float such as 10.0 is accepted)."""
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
    """One of ``CHOICES[name]``: a string, or for ``trend0`` an integer (a bool is refused)."""
    opts = CHOICES[name]
    if name == "trend0":
        ok = isinstance(x, numbers.Integral) and not isinstance(x, (bool, np.bool_)) and int(x) in opts
    else:
        ok = isinstance(x, str) and x in opts
    if not ok:
        raise ValueError(f"{name}: one of {opts} is expected, got {x!r}")
    return int(x) if name == "trend0" else x


# ───────────────────────────── the source (l.5) ─────────────────────────────

def source(o, h, l, c, src: str = "hl2") -> np.ndarray:
    """
    The price source ``src`` (l.5, default ``hl2``) as Pine v4's built-ins: ``hl2 = (high + low) / 2``, ``hlc3 =
    (high + low + close) / 3``, ``ohlc4 = (open + high + low + close) / 4`` (added left to right, then one division),
    or one of the four prices. The bars are taken as given (no checks beyond ``st``'s).
    """
    if src not in SOURCES:
        raise ValueError(f"src: one of {SOURCES} is expected, got {src!r}")
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    if src == "hl2":
        return (h + l) / 2.0
    if src == "hlc3":
        return (h + l + c) / 3.0
    if src == "ohlc4":
        return (o + h + l + c) / 4.0
    return {"open": o, "high": h, "low": l, "close": c}[src].copy()


# ───────────────────────────── the band and trend loop (numba) ─────────────────────────────

@njit(cache=True)
def _max(a, b):
    """v4's ``max(a, b)`` (l.14): na when either is na, else the greater operand, exactly. Of two zeros +0.0 is the
    greater, whatever the order (IEEE 754-2019 ``maximum``; JavaScript's and Java's ``Math.max``): "the greatest of"
    does not depend on the order of the operands."""
    if a != a or b != b:
        return np.nan
    if a > b:
        return a
    if b > a:
        return b
    return b if math.copysign(1.0, a) < 0.0 else a


@njit(cache=True)
def _min(a, b):
    """v4's ``min(a, b)`` (l.17): the mirror of ``_max``; of two zeros -0.0 is the smaller, whatever the order."""
    if a != a or b != b:
        return np.nan
    if a < b:
        return a
    if b < a:
        return b
    return b if math.copysign(1.0, a) > 0.0 else a


@njit(cache=True)
def _bands_trend(raw_up, raw_dn, close, nz_raw, prev_final, ratchet_strict, flip_prev, flip_strict, trend0):
    """
    l.13-14, l.16-17 and l.18-20 per bar, given the raw bands of l.12 / l.15 (NaN while the ATR is na). Only
    comparisons and selections: every output float is one of the inputs or 0.0, bit for bit. The switches are the
    readings of ``st`` (all True / ``trend0`` = 1: the script as written).
    """
    n = close.shape[0]
    up = np.empty(n)
    dn = np.empty(n)
    up1 = np.empty(n)
    dn1 = np.empty(n)
    trend = np.empty(n, np.int8)
    hu = np.nan                    # the previous bar's up: the lower band at the end of that bar (na on bar 0)
    hd = np.nan                    # the previous bar's dn
    c1 = np.nan                    # the previous close
    tp = trend0                    # l.18-19: the start value (1 as written) on bar 0, the previous final trend after
    for t in range(n):
        ru = raw_up[t]
        rd = raw_dn[t]
        # l.13, l.16: up1 / dn1 = the previous bar's band, or where that is na this bar's raw band
        if hu == hu:
            u1 = hu
        elif nz_raw:
            u1 = ru
        else:
            u1 = 0.0
        if hd == hd:
            d1 = hd
        elif nz_raw:
            d1 = rd
        else:
            d1 = 0.0
        # l.14: max(raw, up1) if the previous close > up1, else raw     (a comparison with na is false; max of na is na)
        if (c1 > u1) if ratchet_strict else (c1 >= u1):
            u = _max(ru, u1)
        else:
            u = ru
        # l.17: min(raw, dn1) if the previous close < dn1, else raw
        if (c1 < d1) if ratchet_strict else (c1 <= d1):
            d = _min(rd, d1)
        else:
            d = rd
        # l.20: -1 turns to +1 on a close above dn1, else +1 turns to -1 on a close below up1, else no change
        lu = u1 if flip_prev else u
        ld = d1 if flip_prev else d
        ct = close[t]
        tr = tp
        if tr == -1 and ((ct > ld) if flip_strict else (ct >= ld)):
            tr = 1
        elif tr == 1 and ((ct < lu) if flip_strict else (ct <= lu)):
            tr = -1
        up[t] = u
        dn[t] = d
        up1[t] = u1
        dn1[t] = d1
        trend[t] = tr
        if prev_final:             # the history of up / dn: the bar's final value (Pine), or its raw band
            hu = u
            hd = d
        else:
            hu = ru
            hd = rd
        c1 = ct
        tp = tr
    return up, dn, up1, dn1, trend


# ───────────────────────────── the indicator ─────────────────────────────

def st(o, h, l, c, v=None, periods=10, src="hl2", multiplier=3.0, change_atr=True, sma_tr0="na",
       nz_fallback="raw", prev_band="final", ratchet_strict=True, flip_band="previous", flip_strict=True,
       trend0=1, change_bar0=False) -> Dict[str, np.ndarray]:
    """
    The Supertrend on one chart's bars (bid OHLC, oldest first, no na), with the script's defaults: a dict with the
    keys ``KEYS`` (the module docstring has each one's definition, first value, source lines and the time it is
    known). ``periods``, ``src``, ``multiplier`` and ``change_atr`` are the script's inputs (l.4-7); the other
    keywords are the readings of the module docstring, each defaulting to the script as written. Inputs are copied,
    never modified; ``v`` is not read.
    """
    o, h, l, c = (_series(x, k) for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")))
    n = len(c)
    if not len(o) == len(h) == len(l) == n:
        raise ValueError(f"o, h, l, c: series of equal length are expected, got {len(o)}, {len(h)}, {len(l)}, {n}")
    for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")):
        if not np.isfinite(x).all():
            raise ValueError(f"{k}: na or an infinite value at bar {int(np.argmax(~np.isfinite(x)))}; bars are "
                             "expected to be complete")
    if v is not None and np.shape(v) != (n,):
        raise ValueError(f"v: a 1-D series of {n} values is expected (it is not read), got shape {np.shape(v)}")
    p = _int(periods, "periods")
    m = _num(multiplier, "multiplier")
    change_atr = _flag(change_atr, "change_atr")
    if not isinstance(src, str) or src not in SOURCES:
        raise ValueError(f"src: one of {SOURCES} is expected, got {src!r}")
    sma_tr0, nz_fallback, prev_band, flip_band, trend0 = (
        _choice(x, k) for x, k in ((sma_tr0, "sma_tr0"), (nz_fallback, "nz_fallback"), (prev_band, "prev_band"),
                                   (flip_band, "flip_band"), (trend0, "trend0")))
    ratchet_strict, flip_strict, change_bar0 = (
        _flag(x, k) for x, k in ((ratchet_strict, "ratchet_strict"), (flip_strict, "flip_strict"),
                                 (change_bar0, "change_bar0")))

    s = source(o, h, l, c, src)                                        # l.5
    tr_true = I.true_range(h, l, c)                                    # tr(true): high - low on bar 0
    tr_var = tr_true.copy()                                            # v4's variable tr = tr(false): na on bar 0
    if n and sma_tr0 == "na":
        tr_var[0] = NAN
    atr2 = I.sma(tr_var, p)                                            # l.10
    atr = I.rma(tr_true, p) if change_atr else atr2.copy()            # l.11: the built-in ATR = rma(tr(true), p)
    prod = m * atr                                                     # the multiplier times the ATR (na while it is)
    raw_up = s - prod                                                  # l.12
    raw_dn = s + prod                                                  # l.15
    up, dn, up1, dn1, trend = _bands_trend(raw_up, raw_dn, c, nz_fallback == "raw", prev_band == "final",
                                           ratchet_strict, flip_band == "previous", flip_strict, int(trend0))

    line = np.where(trend == 1, up, dn)                                # l.21, l.25
    buy = np.zeros(n, np.bool_)
    sell = np.zeros(n, np.bool_)
    change = np.zeros(n, np.bool_)
    if n > 1:
        buy[1:] = (trend[1:] == 1) & (trend[:-1] == -1)               # l.22
        sell[1:] = (trend[1:] == -1) & (trend[:-1] == 1)              # l.26
        change[1:] = trend[1:] != trend[:-1]                          # l.36
    if n and change_bar0:
        change[0] = True                                               # the test with na read as IEEE (not the default)
    return {
        "atr2": atr2, "atr": atr, "up": up, "dn": dn, "up1": up1, "dn1": dn1,
        "trend": trend, "line": line, "buy": buy, "sell": sell, "change": change,
    }
