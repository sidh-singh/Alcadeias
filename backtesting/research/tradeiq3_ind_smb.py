"""
Smart Money Breakout Signals (AlgoAlpha), port A: the swing pivots, the armed structure levels, the break signals
with their BOS / CHoCH label, the break's range, the three targets and the stop that the script hangs on the broken
level, its own position state and the counters of its stats table, for every chart bar.

    from backtesting.research import tradeiq2_market as M2, tradeiq3_ind_smb as SMB
    mk = M2.load("XAUUSDm", end="2026-11-13")            # nothing after 2026-11-13
    b = M2.Context(mk).bars("4H")                         # 1H, 4H and 1D
    out = SMB.smb(b.o, b.h, b.l, b.c)                     # the script's defaults: horizon 25, 'Candle Close'
    out["high_broken"]   # bool per bar: the Bullish Signal, final at the bar's close
    out["low_broken"]    # bool: the Bearish Signal
    out["tp"], out["sl"] # the latest signal's far target and stop, measured from the broken level
    out["length"]        # on a signal bar: the bars from the broken swing's bar to the signal bar (>= 26)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (study 4, TradeIQ video 3: section 6.6 and reading
22). The porting specification is ``backtest_results/tradeiq_supertrend/survey/spec_smb.md``, cited as "spec 3.4"
(its section 3, step 4) and "trap 3" (its section 8). The script is "Smart Money Breakout Signals [AlgoAlpha]" (Pine
v6, MPL-2.0, (c) AlgoAlpha). Line numbers L1-290 are those of the plain-text copy of the owner's file (``textutil
-convert txt``; the sha256 of the .rtf and of that text are in the spec). The source is not in this repository and
none of it is copied here: every formula below is restated in words. The lines that compute are L13-55, L58,
L60-61, L67-68, L73-74, L76-87, L92-106, L112-121, L127-148 and L191-193 (about 75 statements, the spec's count).
The rest are inputs, lines, labels, target lines, the bar colour, the shapes, the table's layout and the alerts.

Port A (this module, the production port) and port B (``tests/tradeiq3_oracle_smb.py``) are written independently
from the script and the spec. ``tests/test_tradeiq3_ind_smb.py`` reconciles them; port A's own tests are
``tests/test_tradeiq3_ind_smb_a.py``. Reconciled on 29 Nov 2026 (``backtest_results/tradeiq_supertrend/porting/
smb.md``): bit for bit on every key, with the defaults and with every shared reading. The reconciliation changed the
alternative ``order="test_first"`` here (the span and levels of a break now come from the swing ``MS`` returns, as
in port B) and the tie rule of port B's ``replace="extreme"`` (an equal swing replaces the level, as here).

The contract (both ports)
-------------------------
``smb(o, h, l, c, v=None, *, swing_size=25, bos_conf_type="Candle Close", choch=True, **readings)`` returns a dict
with exactly the keys ``KEYS``, in that order. Each value is a numpy array of ``len(c)`` values, one per bar, oldest
first. The value at bar t is the one the script holds at the close of bar t, after all its lines ran on that bar. It
is computed from bars 0 .. t only (except under the look-ahead reading ``pivot_bar="candidate"``) and is NaN where
Pine has na. Notation: L = ``swing_size`` (the spec's L); "level" is the broken swing value of a signal (prev_high
for a bullish one, prev_low for a bearish one). The first-value column holds for any L (L = 25: bars 50 and 51).

===================== ======= ============================================================== ======================
key                   dtype   value at the close of bar t (script lines)                     first value
===================== ======= ============================================================== ======================
``piv_hi``            float64 the pivot high of L13 (``ta.pivothigh`` on the highs, L bars   NaN on other bars;
                              on each side) on its CONFIRMATION bar t: high[t - L] when it   earliest at bar 2L
                              is strictly above each of the L highs before it and each of
                              the L highs after it (bars t - 2L .. t)
``piv_lo``            float64 the pivot low of L14 (``ta.pivotlow`` on the lows, the same    the same
                              widths): low[t - L] strictly below each of its 2L neighbours
``hh``                bool    a new swing high at or above the level it replaces             false on other bars
                              (piv_hi >= prev_high before the update, L27-29). The first
                              swing high is never HH: a comparison with na is false
``lh``                bool    a new swing high that is not HH (L30-32)                       the same
``hl``                bool    a new swing low at or above the level it replaces (L37-39)     the same
``ll``                bool    a new swing low that is not HL (L40-42)                        the same
``prev_swing``        int8    the ``var`` prevSwing (L25): 2 after HH, 1 after LH, -1 after  0 until the first
                              HL, -2 after LL; the low's code on a bar with both swings.     swing
                              Nothing reads it
``prev_high``         float64 prevHigh (L15, L33): the last swing high, the level a bullish  NaN until the first
                              break tests (held between swings, kept after its break)        swing high
``prev_low``          float64 prevLow (L16, L43): the last swing low                         NaN until the first
                                                                                             swing low
``prev_high_index``   float64 prevHighIndex (L17, L35): the bar of that swing, t - L on its  as prev_high
                              confirmation bar t (an integer, stored as float for the NaN)
``prev_low_index``    float64 prevLowIndex (L18, L45)                                        as prev_low
``high_active``       bool    highActive (L19, L34, L52): the high level is armed. Each new  false until the
                              swing high arms it, its break disarms it                       first swing high
``low_active``        bool    lowActive (L20, L44, L55)                                      the same for lows
``high_broken``       bool    highBroken (L46, L50-52), the Bullish Signal (L170, L289): the false; earliest at
                              high level was armed and the break source (the close, or the   bar 2L + 1
                              high under 'Wicks') is strictly above it
``low_broken``        bool    lowBroken (L47, L53-55), the Bearish Signal (L171, L290)       the same
``high_choch``        bool    the bullish break's label reads "CHoCH" (L65): the previous    false on other bars
                              break was bearish and ``choch`` is on; "BOS" otherwise
``low_choch``         bool    the bearish break's label reads "CHoCH" (L71): the previous    false on other bars
                              break (this bar's bullish one included) was bullish and
                              ``choch`` is on
``prev_breakout_dir`` int8    the ``var`` prevBreakoutDir (L60, L67, L73): +1 after a        0 until the first
                              bullish break, -1 after a bearish one (the bearish one on a    break
                              bar with both)
``length``            int64   length (L61, L68, L74): t - prev_high_index on a bullish       0 on other bars
                              break bar, t - prev_low_index on a bearish one (the bearish
                              one on a bar with both). At least L + 1 on valid bars under
                              the defaults
``range``             float64 the script's ``v`` (L76-77): with x = max(1, length), the      from bar 0
                              highest high minus the lowest low of bars t - x + 1 .. t. On
                              a break bar: the bars after the swing bar through t (the
                              swing bar is left out); on any other bar: high - low
``dist``              float64 dist (L78): range / 3                                          from bar 0
``tp``                float64 the ``var`` TP (L84, L103, L118): the latest signal's far      0.0 (the var's start)
                              level, level + dist (bullish) or level - dist (bearish), held  until the first signal
                              until the next signal
``tp1``               float64 TP1 (L85, L104, L119): level + (dist * 2) / 3 (bullish) or     the same
                              level - (dist * 2) / 3 (bearish)
``tp2``               float64 TP2 (L86, L105, L120): level +- (dist * 1) / 3                 the same
``sl``                float64 SL (L87, L106, L121): level - dist / 1 (bullish) or            the same
                              level + dist / 1 (bearish); RR = 1 (L80)
``active``            int8    the ``var`` active (L81, L98, L113, L147-148): the script's    0 until the first
                              position, the signal's side until a later bar passes tp or sl  signal
                              (step 9), then 0
``active1``           int8    active1 (L82, L99, L114, L129-131, L138-140): the signal's     the same
                              side until a bar passes tp1, then 0 (the stop does not reset
                              it)
``active2``           int8    active2 (L83, L100, L115, L132-134, L141-143): the same for    the same
                              tp2
``total``             int64   total (L92, L102, L117): the signals so far, 2 for a bar with  0
                              both
``tp1s``              int64   tp1s (L93, L128, L137): the bars on which ``active`` was set   0
                              and the bar passed tp (at most two per signal, step 9)
``tp2s``              int64   tp2s (L94, L130, L139): the signals whose tp1 was passed       0
``tp3s``              int64   tp3s (L95, L133, L142): the signals whose tp2 was passed       0
===================== ======= ============================================================== ======================

"Passes" means strictly: high > level for a bullish signal's targets, low < sl for its stop, and the mirror for a
bearish one. ``o`` is checked (same length, finite) but not read: the script reads no open. ``v`` (volume) is accepted
for the common signature; it is not read either, and only its length is checked.

``stats(out)`` gives the table's numbers on the last bar (L179-285): "Total Signals" = total, and each rate is a
count divided by total, times 100: "TP1 Win Rate" from tp3s (L193, L244), "TP2 Win Rate" from tp2s (L192, L262),
"TP3 Win Rate" from tp1s (L191, L281), each None ("No Trades") when total is 0. The names are shifted against the
keys, as in the script.

What the script computes on each bar, in its order (spec 3)
-----------------------------------------------------------
``MS`` is called once per bar at the global scope (L58), so its ``var`` variables form one persistent set.

1. The swings (L13-14). PH(t) = high[t - L] when high[t - L] > high[j] for every j in t - 2L .. t other than t - L,
   else na; PL(t) is the mirror with low and <. Strict on both sides (trap 1). Both are na before bar 2L. A swing is
   known L bars after its own bar, and nothing reads it earlier (trap 2).
2. A new swing high (L26-35), when PH(t) is not na. Its label is HH when PH(t) >= prev_high (the level before this
   update; an equal swing counts as HH, trap 14), else LH; with no level yet the comparison is false, so the first
   swing high is LH. prev_swing becomes 2 or 1. Then prev_high = PH(t), the high side is armed and prev_high_index =
   t - L. A newer swing replaces the old level whether or not the old one was broken, even when it is lower (trap 4).
3. A new swing low (L36-45), the mirror. HL when PL(t) >= prev_low, else LL; prev_swing becomes -1 or -2. Then
   prev_low = PL(t), the low side is armed and prev_low_index = t - L.
4. The break tests (L46-55), after steps 2 and 3 (trap 3). The break source is the close under 'Candle Close' (the
   default) and the high (bullish test) or the low (bearish test) under 'Wicks'. A bullish break needs the high side
   armed and its source strictly above prev_high (trap 6). It disarms the side, which stays disarmed until the next
   swing high (trap 5). The bearish break is the mirror: the low side armed and its source strictly below prev_low.
   A comparison with na is false. So when the bar that confirms a new swing high is also the first to close above the
   OLD level, that break is lost: the test compares with the new level. With valid bars (low <= close <= high) a bar
   can never break the level it confirms. Under 'Candle Close' it cannot break both sides either; under 'Wicks' an
   outside bar can (trap 11).
5. The label and the span (L60-74). length starts at 0. On a bullish break, the label reads CHoCH when
   prev_breakout_dir is -1 and ``choch`` is on, else BOS; then prev_breakout_dir = 1 and length = t -
   prev_high_index. Then, on a bearish break, the label reads CHoCH when prev_breakout_dir is 1 (on a bar with both
   breaks, the bullish block has just set it), else BOS; prev_breakout_dir = -1 and length = t - prev_low_index
   (trap 12).
6. The range (L76-78). x = max(1, length). range = the highest high of bars t - x + 1 .. t minus the lowest low of
   the same bars (the one-argument ``ta.highest`` / ``ta.lowest`` read high and low). On a break bar these are the
   bars after the swing bar through the break bar; the swing bar is left out (trap 7). On other bars x = 1 and the
   range is high - low. dist = range / 3. On TradingView a level that stays unbroken for very long makes this
   window reach far back, which can exceed the chart's history buffer and stop the script; the port has no such
   limit (spec 6).
7. The levels (L79-125). On a bullish break: active = active1 = active2 = 1 and total grows by 1; tp = prev_high +
   dist, tp1 = prev_high + ((dist * 2) / 3), tp2 = prev_high + ((dist * 1) / 3), sl = prev_high - (dist / 1), each
   evaluated left to right (trap 8). Then, on a bearish break: active = active1 = active2 = -1 and total grows by 1;
   tp = prev_low - dist, tp1 = prev_low - ((dist * 2) / 3), tp2 = prev_low - ((dist * 1) / 3), sl = prev_low +
   (dist / 1). On a bar with both, the bearish values win and total grows by 2. Both blocks use the bar's single
   dist, which is then the bearish span's. Naming trap: tp is the FAR level (a third of the range beyond the level),
   tp1 two ninths, tp2 one ninth; the stop is a third of the range back through the level.
8. The counters (L127-143), on every bar, the signal bar included (trap 9). While active is 1, each bar whose high is
   above tp adds 1 to tp1s; active itself is not changed here. While active1 is 1, a high above tp1 adds 1 to tp2s
   and sets active1 to 0. While active2 is 1, a high above tp2 adds 1 to tp3s and sets active2 to 0. The mirrors with
   a low below tp, tp1, tp2 when the tracker is -1.
9. The end of the position (L147-148). active = 0 when active = 1 and (high > tp or low < sl), or active = -1 and
   (low < tp or high > sl). The exception is a signal bar whose previous bar had no signal (trigger is 1 on the bar
   and was 0 on the bar before, L79, L101, L116): there the position survives its own bar. On a signal bar that
   follows a signal bar the end test applies (trap 10). On bar 0 the previous bar's trigger is na, the comparison is
   false and the exception does not apply. The stop does not reset active1 / active2: they stay set until their
   target is passed or the next signal (trap 9). So tp1s can count one signal twice, on its signal bar and on the
   next bar.

Display only, not ported: the BOS / CHoCH lines and labels (L64-65, L70-71; the label sits at bar floor(t - length
/ 2)), the target lines and their fill (L107-110, L122-125, L150-166), the bar colour (L168, grey / bull / bear from
``active``), the shapes (L170-171, which are ``high_broken`` / ``low_broken``), the alerts (L66, L72, L289-290) and the
table's layout and number format (L179-285; its numbers are ``stats``).

What is known when (no look-ahead)
----------------------------------
Every value of bar t uses bars 0 .. t only and is final at the bar's close. The script has no ``request.security``,
no ``barstate`` branch that computes (the table reads only), and no ``varip``. A swing of bar c appears on bar
c + L: ``piv_hi`` / ``piv_lo`` are stored on that confirmation bar, never on bar c, and ``prev_*_index`` points back to
c. A break is decided at the close of the breaking bar with a level confirmed at least one bar earlier (step 4). The
script draws its line and label back in time, from the swing bar, but only at the break. The counters use the
signal bar's own high and low, which happen before the close that makes the signal: the stats are look-ahead biased
(trap 9); the signals and the levels are not. On TradingView's live bar ``alert()`` fires intrabar, once per bar
(trap 13); on closed bars nothing repaints. Removing the bars after t changes nothing up to t (tested), except under
``pivot_bar="candidate"``, which reads L bars into the future.

The readings (keyword arguments; each default is the script as written)
-----------------------------------------------------------------------
Every alternative the spec's trap table names is a keyword. Only the defaults are the script; the alternatives
exist for the PREREG's sensitivity counts and the reconciliation's sharpness checks. ``READINGS`` maps each keyword
to its allowed values, the default first.

================== ================== ===================================================================
keyword            default            alternatives (trap)
================== ================== ===================================================================
``ties``           ``"strict"``       (1) TradingView does not document ties. The default is strict on
                                      both sides, the repository's reading (studies 2-3; PREREG reading
                                      14). ``"left"`` lets an equal value stand on the older side,
                                      ``"right"`` on the newer side, ``"both"`` on either side
``pivot_bar``      ``"confirmation"`` (2) ``"candidate"`` stores each pivot on its own bar c = t - L and
                                      makes it the level there (prev_*_index = c), L bars before it can
                                      be known: LOOK-AHEAD, kept only to show the tests are sharp. The
                                      last L bars then have no pivot
``order``          ``"update_first"`` (3) ``"test_first"``: the script with L46-55 moved above L26 and
                                      nothing else changed. A bar that confirms a new swing can then break
                                      the previous level of that side, and the new swing is the armed
                                      level at the close. The main body reads what ``MS`` returns (L56,
                                      L58), so that break's length (L68 / L74), range and levels (L103-106
                                      / L118-121) are those of the NEW swing: length = L (the reconciled
                                      reading, ``porting/smb.md``)
``replace``        ``"always"``       (4) ``"extreme"`` (keeping the highest): a new swing high becomes the
                                      level only when the high side is not armed or the swing is at or
                                      above the armed level; a new swing low only when the low side is not
                                      armed or it is at or below. ``"when_broken"`` (keeping the unbroken
                                      one): a new swing becomes the level only when its side is not armed.
                                      A swing that is not taken still gets its label and prev_swing (both
                                      against the level, steps 2-3)
``rearm``          ``"next_swing"``   (5) ``"pullback"``: a disarmed level with a value is also re-armed at
                                      the close of a bar on which its break test fails (the source back at
                                      or through the level), after the tests, so the same level can break
                                      again from the next bar on
``break_cmp``      ``"strict"``       (6) ``"inclusive"``: a source equal to the level breaks it (>= and
                                      <=); the pullback test above is then the strict complement
``range_window``   ``"after_swing"``  (7) ``"with_swing"``: on a break bar the window also holds the swing
                                      bar (x = length + 1); other bars keep x = 1
``range_src``      ``"high_low"``     (7) ``"close"``: the highest close minus the lowest close of the same
                                      window (0 on bars without a break)
``level_arith``    ``"script"``       (8) ``"fractions"``: tp1 and tp2 from dist * (2 / 3) and dist *
                                      (1 / 3). The same numbers in real arithmetic, other last bits; tp
                                      and sl are unchanged. The addend differs in a third of the cases,
                                      but the addition to the level absorbs most of it: with ranges of
                                      1-3 % of the price about 0.1 % of tp1 and 0.07 % of tp2 values
                                      change (synthetic levels, any price scale)
``position_end``   ``"script"``       (10) ``"skip_signal_bar"``: the end test is skipped on every signal
                                      bar, also on one that follows a signal bar
``swing_eq``       ``"higher"``       (14) ``"lower"``: an equal swing counts as LH / LL (the Market
                                      Structure Dashboard's convention). It moves the labels and
                                      prev_swing only
================== ================== ===================================================================

The traps without an alternative are recorded but have no keyword. Trap 9: the counters are ported as written, so
the table's rates are biased up and are not trade win rates. Trap 11: on a bar with both breaks the bearish block
runs second, as written. Trap 12: CHoCH is label text (the ``choch`` input switches it off); the signals are the
same. Trap 13: ``alert()`` frequency, live only. Trap 15: the bars given decide which swings exist first; start at the
data start and let a few swings pass. The video's protocol (trading every signal, an ATR stop) and the PREREG's rules
belong to the harness, not to this module.

Inputs
------
``o``, ``h``, ``l``, ``c``: 1-D, the same length, finite (bars never hold na); copied, never modified. Bars are not
checked for low <= open, close <= high: the port computes whatever it is given, and the "cannot happen" remarks
above assume valid bars. ``v``: None or 1-D of the same length (not read). ``swing_size``: an integer >= 1 (the
script sets no minval; TradingView's pivots with 0 bars are not documented). An integral float such as 25.0 is
accepted, a bool or a string is refused. ``bos_conf_type``: "Candle Close" or "Wicks" (the input's options, L7).
``choch``: a bool. A reading outside its values raises ValueError, an unknown keyword raises TypeError. The inputs
and readings are keyword-only.

Arithmetic and speed
--------------------
IEEE doubles in the script's order. numpy does the pivots (comparisons only), dist (one division by 3) and the four
levels: per level at most one multiplication, one division and one addition or subtraction, evaluated left to right
(numpy never fuses a multiply and an add). Three numba loops (``cache=True``, no fastmath) do the sequential parts:
the structure (swings, arming, breaks, labels and spans: comparisons and copies only), the range (a max / min scan of
each window and one subtraction) and the position with its counters (comparisons and integer counts). A series of
60,000 bars takes a few milliseconds after the first compilation.
"""

from __future__ import annotations

import math
from typing import Dict, Optional

import numpy as np
from numba import njit

__all__ = ["KEYS", "FLOAT_KEYS", "BOOL_KEYS", "INT8_KEYS", "INT64_KEYS", "DTYPES", "DEFAULTS", "BOS_CONF_TYPES",
           "READINGS", "LOOKAHEAD_READINGS", "pivots", "smb", "stats"]

NAN = math.nan

KEYS = ("piv_hi", "piv_lo", "hh", "lh", "hl", "ll", "prev_swing", "prev_high", "prev_low", "prev_high_index",
        "prev_low_index", "high_active", "low_active", "high_broken", "low_broken", "high_choch", "low_choch",
        "prev_breakout_dir", "length", "range", "dist", "tp", "tp1", "tp2", "sl", "active", "active1", "active2",
        "total", "tp1s", "tp2s", "tp3s")
FLOAT_KEYS = ("piv_hi", "piv_lo", "prev_high", "prev_low", "prev_high_index", "prev_low_index", "range", "dist", "tp",
              "tp1", "tp2", "sl")
BOOL_KEYS = ("hh", "lh", "hl", "ll", "high_active", "low_active", "high_broken", "low_broken", "high_choch",
             "low_choch")
INT8_KEYS = ("prev_swing", "prev_breakout_dir", "active", "active1", "active2")
INT64_KEYS = ("length", "total", "tp1s", "tp2s", "tp3s")
DTYPES: Dict[str, type] = {**{k: np.float64 for k in FLOAT_KEYS}, **{k: np.bool_ for k in BOOL_KEYS},
                           **{k: np.int8 for k in INT8_KEYS}, **{k: np.int64 for k in INT64_KEYS}}

DEFAULTS: Dict[str, object] = {        # the script's inputs (line of each input)
    "swing_size": 25,                  # L6 "Market Structure Time-Horizon" (no minval)
    "bos_conf_type": "Candle Close",   # L7 "BOS Confirmation Type", options 'Candle Close' / 'Wicks'
    "choch": True,                     # L8 "Show CHoCH" (label text only)
}
BOS_CONF_TYPES = ("Candle Close", "Wicks")

READINGS: Dict[str, tuple] = {         # keyword -> its values; the first is the script as written (the default)
    "ties": ("strict", "left", "right", "both"),               # trap 1
    "pivot_bar": ("confirmation", "candidate"),                # trap 2 ("candidate" is look-ahead)
    "order": ("update_first", "test_first"),                   # trap 3
    "replace": ("always", "extreme", "when_broken"),           # trap 4
    "rearm": ("next_swing", "pullback"),                       # trap 5
    "break_cmp": ("strict", "inclusive"),                      # trap 6
    "range_window": ("after_swing", "with_swing"),             # trap 7
    "range_src": ("high_low", "close"),                        # trap 7
    "level_arith": ("script", "fractions"),                    # trap 8
    "position_end": ("script", "skip_signal_bar"),             # trap 10
    "swing_eq": ("higher", "lower"),                           # trap 14
}
LOOKAHEAD_READINGS: Dict[str, str] = {"pivot_bar": "candidate"}   # the readings that read bars after t

_REPLACE = {"always": 0, "extreme": 1, "when_broken": 2}


# ───────────────────────────── input checks ─────────────────────────────

def _series(x, name: str) -> np.ndarray:
    a = np.array(x, dtype=np.float64)              # a copy: the caller's array is never modified
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D series is expected, got shape {a.shape}")
    return a


def _int_min(x, name: str, lo: int) -> int:
    """An integer input >= lo (an integral float such as 25.0 is accepted, a bool or a string is not)."""
    if isinstance(x, (bool, np.bool_, str, bytes)):
        raise ValueError(f"{name}: a number is expected, got {x!r}")
    try:
        f = float(x)
    except (TypeError, ValueError):
        raise ValueError(f"{name}: a number is expected, got {x!r}") from None
    if not (math.isfinite(f) and f.is_integer() and f >= lo):
        raise ValueError(f"{name}: an integer >= {lo} is expected, got {x!r}")
    return int(f)


def _bool(x, name: str) -> bool:
    if not isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: a bool is expected, got {x!r}")
    return bool(x)


def _reading(name: str, value) -> str:
    allowed = READINGS[name]
    if not (isinstance(value, str) and value in allowed):
        raise ValueError(f"{name}: one of {', '.join(map(repr, allowed))} is expected, got {value!r}")
    return value


# ───────────────────────────── the pivots ─────────────────────────────

def pivots(x, length: int, high: bool = True, ties: str = "strict") -> np.ndarray:
    """
    ``ta.pivothigh(x, length, length)`` (``high``) or ``ta.pivotlow(x, length, length)``, stored on the confirmation
    bar. On bar t >= 2 length, with c = t - length, the value is x[c] when x[c] beats each of x[c - length .. c - 1]
    (older) and x[c + 1 .. t] (newer), else NaN; NaN on bars 0 .. 2 length - 1. "Beats" is ``>`` for a high and ``<``
    for a low. ``ties`` relaxes it to ``>=`` / ``<=`` on the older side (``"left"``), the newer side (``"right"``) or
    both (``"both"``). ``x`` must be finite.
    """
    a = _series(x, "x")
    if not np.isfinite(a).all():
        raise ValueError("x: na or an infinite value; pivots are taken on complete bars")
    p = _int_min(length, "length", 1)
    ties = _reading("ties", ties)
    eq_old = ties in ("left", "both")
    eq_new = ties in ("right", "both")
    n = len(a)
    out = np.full(n, NAN)
    if n >= 2 * p + 1:                               # candidates c = p .. n-1-p, confirmed on t = c + p = 2p .. n-1
        cen = a[p:n - p]
        ok = np.ones(n - 2 * p, dtype=bool)
        for k in range(1, p + 1):
            old = a[p - k:n - p - k]                 # x[c - k]
            new = a[p + k:n - p + k]                 # x[c + k]
            if high:
                ok &= (cen >= old) if eq_old else (cen > old)
                ok &= (cen >= new) if eq_new else (cen > new)
            else:
                ok &= (cen <= old) if eq_old else (cen < old)
                ok &= (cen <= new) if eq_new else (cen < new)
        out[2 * p:] = np.where(ok, cen, NAN)
    return out


def _to_candidate(x: np.ndarray, p: int) -> np.ndarray:
    """The look-ahead reading: the value of confirmation bar t moved to its candidate bar t - p (NaN on the last p)."""
    out = np.full(len(x), NAN)
    if len(x) > p:
        out[:len(x) - p] = x[p:]
    return out


# ───────────────────────────── the sequential parts (numba) ─────────────────────────────

@njit(cache=True)
def _structure_kernel(hs, ls, ph, pl, off, test_first, replace, pullback, inclusive, swing_lower, choch):
    """
    L13-74 on every bar: the swing updates (L26-45) and the break tests (L46-55) in the order of ``test_first``, the
    pullback re-arm, then the labels and the span (L60-74). ``hs`` / ``ls``: the break sources; ``ph`` / ``pl``: the
    pivots on the bars where they become levels; ``off``: the bars from that bar back to the swing's own bar (L, or 0
    under the candidate reading); ``replace``: 0 always, 1 extreme, 2 when_broken. A comparison with na (NaN) is
    false, as in Pine. The span and ``level`` read the state at the end of ``MS`` (L56, L58), whatever the order: under
    ``test_first`` a new swing confirmed on the break bar is the one they read. Also returns ``level``: prev_high or
    prev_low at that point, the level whose targets the script keeps (the bearish one on a bar with both breaks), NaN
    on bars without a break.
    """
    n = hs.shape[0]
    hh = np.zeros(n, np.bool_)
    lh = np.zeros(n, np.bool_)
    hl = np.zeros(n, np.bool_)
    ll = np.zeros(n, np.bool_)
    prev_swing = np.zeros(n, np.int8)
    prev_high = np.empty(n)
    prev_low = np.empty(n)
    prev_high_index = np.empty(n)
    prev_low_index = np.empty(n)
    high_active = np.zeros(n, np.bool_)
    low_active = np.zeros(n, np.bool_)
    high_broken = np.zeros(n, np.bool_)
    low_broken = np.zeros(n, np.bool_)
    high_choch = np.zeros(n, np.bool_)
    low_choch = np.zeros(n, np.bool_)
    breakout_dir = np.zeros(n, np.int8)
    length = np.zeros(n, np.int64)
    level = np.empty(n)
    p_hi = np.nan                                  # prevHigh, prevLow, prevHighIndex, prevLowIndex (var, na)
    p_lo = np.nan
    i_hi = np.nan
    i_lo = np.nan
    a_hi = False                                   # highActive, lowActive (var, false)
    a_lo = False
    swing = 0                                      # prevSwing (var, 0)
    dirn = 0                                       # prevBreakoutDir (var, 0)
    for t in range(n):
        hb = False
        lb = False
        for phase in range(2):
            if (phase == 1) == test_first:
                # L26-35: a new swing high
                x = ph[t]
                if x == x:
                    if swing_lower:
                        up = x > p_hi
                    else:
                        up = x >= p_hi
                    if up:
                        hh[t] = True
                        swing = 2
                    else:
                        lh[t] = True
                        swing = 1
                    if replace == 0:
                        take = True
                    elif replace == 1:
                        take = (not a_hi) or x >= p_hi
                    else:
                        take = not a_hi
                    if take:
                        p_hi = x
                        a_hi = True
                        i_hi = float(t - off)
                # L36-45: a new swing low
                x = pl[t]
                if x == x:
                    if swing_lower:
                        up = x > p_lo
                    else:
                        up = x >= p_lo
                    if up:
                        hl[t] = True
                        swing = -1
                    else:
                        ll[t] = True
                        swing = -2
                    if replace == 0:
                        take = True
                    elif replace == 1:
                        take = (not a_lo) or x <= p_lo
                    else:
                        take = not a_lo
                    if take:
                        p_lo = x
                        a_lo = True
                        i_lo = float(t - off)
            else:
                # L50-55: the break tests
                x = hs[t]
                if inclusive:
                    beyond = x >= p_hi
                else:
                    beyond = x > p_hi
                if beyond and a_hi:
                    hb = True
                    a_hi = False
                x = ls[t]
                if inclusive:
                    beyond = x <= p_lo
                else:
                    beyond = x < p_lo
                if beyond and a_lo:
                    lb = True
                    a_lo = False
        if pullback:                               # trap 5's alternative: re-armed where the break test fails
            if (not a_hi) and p_hi == p_hi:
                x = hs[t]
                if inclusive:
                    beyond = x >= p_hi
                else:
                    beyond = x > p_hi
                if not beyond:
                    a_hi = True
            if (not a_lo) and p_lo == p_lo:
                x = ls[t]
                if inclusive:
                    beyond = x <= p_lo
                else:
                    beyond = x < p_lo
                if not beyond:
                    a_lo = True
        # L60-74: the label text, the direction of the last break and the span, from what MS returns (L56, L58)
        lt = 0
        if hb:
            if dirn == -1 and choch:
                high_choch[t] = True
            dirn = 1
            lt = t - int(i_hi)
        if lb:
            if dirn == 1 and choch:
                low_choch[t] = True
            dirn = -1
            lt = t - int(i_lo)
        if lb:
            level[t] = p_lo
        elif hb:
            level[t] = p_hi
        else:
            level[t] = np.nan
        prev_swing[t] = swing
        prev_high[t] = p_hi
        prev_low[t] = p_lo
        prev_high_index[t] = i_hi
        prev_low_index[t] = i_lo
        high_active[t] = a_hi
        low_active[t] = a_lo
        high_broken[t] = hb
        low_broken[t] = lb
        breakout_dir[t] = dirn
        length[t] = lt
    return (hh, lh, hl, ll, prev_swing, prev_high, prev_low, prev_high_index, prev_low_index, high_active,
            low_active, high_broken, low_broken, high_choch, low_choch, breakout_dir, length, level)


@njit(cache=True)
def _range_kernel(hr, lr, length, with_swing):
    """L76-77: x = max(1, length) (plus the swing bar under ``with_swing`` on break bars), then the highest of ``hr``
    minus the lowest of ``lr`` over bars t - x + 1 .. t. A window reaching before bar 0 (impossible: length <= t) would
    be na."""
    n = hr.shape[0]
    out = np.empty(n)
    for t in range(n):
        x = length[t]
        if with_swing and x > 0:
            x = x + 1
        if x < 1:
            x = 1
        s = t - x + 1
        if s < 0:
            out[t] = np.nan
            continue
        hi = hr[s]
        lo = lr[s]
        for j in range(s + 1, t + 1):
            if hr[j] > hi:
                hi = hr[j]
            if lr[j] < lo:
                lo = lr[j]
        out[t] = hi - lo
    return out


@njit(cache=True)
def _position_kernel(h, l, nsig, side, tp_new, tp1_new, tp2_new, sl_new, skip_every):
    """
    L79-148 without the drawings: a signal bar (``nsig`` 1 or 2, ``side`` the kept block's) sets the three trackers,
    the levels and the count; then the six target tests (L127-143) and the end test (L147-148), whose exception is a
    signal bar after a bar without one (every signal bar under ``skip_every``). Comparisons and integer counts only.
    """
    n = h.shape[0]
    tp_o = np.empty(n)
    tp1_o = np.empty(n)
    tp2_o = np.empty(n)
    sl_o = np.empty(n)
    act_o = np.empty(n, np.int8)
    act1_o = np.empty(n, np.int8)
    act2_o = np.empty(n, np.int8)
    total_o = np.empty(n, np.int64)
    s1_o = np.empty(n, np.int64)
    s2_o = np.empty(n, np.int64)
    s3_o = np.empty(n, np.int64)
    TP = 0.0                                       # TP, TP1, TP2, SL: persistent (var), 0.0 at first
    TP1 = 0.0
    TP2 = 0.0
    SL = 0.0
    a = 0                                          # active, active1, active2: persistent (var), 0 at first
    a1 = 0
    a2 = 0
    total = 0                                      # total, tp1s, tp2s, tp3s: persistent (var), 0 at first
    s1 = 0
    s2 = 0
    s3 = 0
    trig_prev = 0
    for t in range(n):
        trig = 0
        if nsig[t] > 0:
            d = side[t]
            a = d
            a1 = d
            a2 = d
            trig = 1
            total += nsig[t]
            TP = tp_new[t]
            TP1 = tp1_new[t]
            TP2 = tp2_new[t]
            SL = sl_new[t]
        hi = h[t]
        lo = l[t]
        if a == 1 and hi > TP:
            s1 += 1
        if a1 == 1 and hi > TP1:
            s2 += 1
            a1 = 0
        if a2 == 1 and hi > TP2:
            s3 += 1
            a2 = 0
        if a == -1 and lo < TP:
            s1 += 1
        if a1 == -1 and lo < TP1:
            s2 += 1
            a1 = 0
        if a2 == -1 and lo < TP2:
            s3 += 1
            a2 = 0
        hit = (a == 1 and (hi > TP or lo < SL)) or (a == -1 and (lo < TP or hi > SL))
        if skip_every:
            keep = trig != 0
        else:
            keep = trig != 0 and t > 0 and trig_prev == 0     # the previous bar's trigger is na on bar 0: false
        if hit and not keep:
            a = 0
        trig_prev = trig
        tp_o[t] = TP
        tp1_o[t] = TP1
        tp2_o[t] = TP2
        sl_o[t] = SL
        act_o[t] = a
        act1_o[t] = a1
        act2_o[t] = a2
        total_o[t] = total
        s1_o[t] = s1
        s2_o[t] = s2
        s3_o[t] = s3
    return tp_o, tp1_o, tp2_o, sl_o, act_o, act1_o, act2_o, total_o, s1_o, s2_o, s3_o


# ───────────────────────────── the indicator ─────────────────────────────

def smb(o, h, l, c, v=None, *, swing_size=25, bos_conf_type="Candle Close", choch=True, ties="strict",
        pivot_bar="confirmation", order="update_first", replace="always", rearm="next_swing", break_cmp="strict",
        range_window="after_swing", range_src="high_low", level_arith="script", position_end="script",
        swing_eq="higher") -> Dict[str, np.ndarray]:
    """
    Smart Money Breakout Signals on one chart's bars (bid OHLC, oldest first, no na), with the script's defaults: a
    dict with the keys ``KEYS``. The module docstring gives each key's definition, script lines and first value, and
    the readings. Inputs are copied, never modified.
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
    p = _int_min(swing_size, "swing_size", 1)
    if not (isinstance(bos_conf_type, str) and bos_conf_type in BOS_CONF_TYPES):
        raise ValueError(f"bos_conf_type: 'Candle Close' or 'Wicks' is expected, got {bos_conf_type!r}")
    show_choch = _bool(choch, "choch")
    ties, pivot_bar, order, replace, rearm, break_cmp, range_window, range_src, level_arith, position_end, \
        swing_eq = (_reading(k, val) for k, val in (
            ("ties", ties), ("pivot_bar", pivot_bar), ("order", order), ("replace", replace), ("rearm", rearm),
            ("break_cmp", break_cmp), ("range_window", range_window), ("range_src", range_src),
            ("level_arith", level_arith), ("position_end", position_end), ("swing_eq", swing_eq)))

    piv_hi = pivots(h, p, True, ties)                                        # L13
    piv_lo = pivots(l, p, False, ties)                                       # L14
    off = p                                                                  # prevHighIndex: bar index minus swingSize
    if pivot_bar == "candidate":                                             # look-ahead (trap 2)
        piv_hi, piv_lo = _to_candidate(piv_hi, p), _to_candidate(piv_lo, p)
        off = 0
    wicks = bos_conf_type == "Wicks"                                         # L48-49
    hs = h if wicks else c
    ls = l if wicks else c
    (hh, lh, hl, ll, prev_swing, prev_high, prev_low, prev_high_index, prev_low_index, high_active, low_active,
     high_broken, low_broken, high_choch, low_choch, breakout_dir, length, level) = _structure_kernel(
        hs, ls, piv_hi, piv_lo, off, order == "test_first", _REPLACE[replace], rearm == "pullback",
        break_cmp == "inclusive", swing_eq == "lower", show_choch)          # L15-74

    hr, lr = (h, l) if range_src == "high_low" else (c, c)
    rng = _range_kernel(hr, lr, length, range_window == "with_swing")       # L76-77
    dist = rng / 3                                                           # L78

    side = np.where(low_broken, -1, np.where(high_broken, 1, 0)).astype(np.int8)   # the block that runs last
    nsig = high_broken.astype(np.int64) + low_broken.astype(np.int64)
    if level_arith == "script":                                              # L104-105, L119-120: left to right
        two = dist * 2 / 3
        one = dist * 1 / 3
    else:
        two = dist * (2 / 3)
        one = dist * (1 / 3)
    stop = dist / 1                                                          # L106, L121: dist over RR, RR being 1
    up, dn = side == 1, side == -1
    tp_new = np.where(up, level + dist, np.where(dn, level - dist, NAN))    # L103, L118
    tp1_new = np.where(up, level + two, np.where(dn, level - two, NAN))     # L104, L119
    tp2_new = np.where(up, level + one, np.where(dn, level - one, NAN))     # L105, L120
    sl_new = np.where(up, level - stop, np.where(dn, level + stop, NAN))    # L106, L121
    tp, tp1, tp2, sl, active, active1, active2, total, tp1s, tp2s, tp3s = _position_kernel(
        h, l, nsig, side, tp_new, tp1_new, tp2_new, sl_new, position_end == "skip_signal_bar")   # L79-148

    return {
        "piv_hi": piv_hi, "piv_lo": piv_lo, "hh": hh, "lh": lh, "hl": hl, "ll": ll, "prev_swing": prev_swing,
        "prev_high": prev_high, "prev_low": prev_low, "prev_high_index": prev_high_index,
        "prev_low_index": prev_low_index, "high_active": high_active, "low_active": low_active,
        "high_broken": high_broken, "low_broken": low_broken, "high_choch": high_choch, "low_choch": low_choch,
        "prev_breakout_dir": breakout_dir, "length": length, "range": rng, "dist": dist, "tp": tp, "tp1": tp1,
        "tp2": tp2, "sl": sl, "active": active, "active1": active1, "active2": active2, "total": total,
        "tp1s": tp1s, "tp2s": tp2s, "tp3s": tp3s,
    }


def stats(out: Dict[str, np.ndarray]) -> Dict[str, Optional[float]]:
    """
    The stats table of an output of ``smb`` on its last bar (L179-285): "Total Signals" (an int) and the three "win
    rates" under the script's shifted names, each the count divided by total, then times 100.0, or None
    ("No Trades") when total is 0: "TP1 Win Rate" from tp3s (the one-ninth level), "TP2 Win Rate" from tp2s,
    "TP3 Win Rate" from tp1s (the far level). They count target passes from the signal bar on, the signal bar's own
    high or low included, so they are not trade win rates (trap 9). An empty series has no last bar: total 0 and None.
    """
    total = np.asarray(out["total"])
    if len(total) == 0:
        return {"Total Signals": 0, "TP1 Win Rate": None, "TP2 Win Rate": None, "TP3 Win Rate": None}
    tot = int(total[-1])
    s1, s2, s3 = (int(np.asarray(out[k])[-1]) for k in ("tp1s", "tp2s", "tp3s"))

    def rate(k: int) -> Optional[float]:
        return (k / tot) * 100.0 if tot > 0 else None           # L191-193

    return {"Total Signals": tot, "TP1 Win Rate": rate(s3), "TP2 Win Rate": rate(s2), "TP3 Win Rate": rate(s1)}
