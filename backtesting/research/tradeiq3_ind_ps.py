"""
Precision Sniper [WillyAlgoTrader] v2.3.0, port A: the script's series, its evidence, stop plan and entry gate, and
the internal model trade that decides which "Long" / "Short" labels the chart shows, for every chart bar.

    from backtesting.research import tradeiq2_market as M2, tradeiq3_ind_ps as PS
    mk = M2.load("XAUUSDm", end="2026-11-13")             # nothing after 2026-11-13 (study 4)
    ctx = M2.Context(mk)
    b = ctx.bars("4H")
    out = PS.ps(b.o, b.h, b.l, b.c, ctx.volume("4H"), t=b.t, tc=b.tc, tf_seconds=14400, mintick=mk.tick)
    out["signal"]            # int8: +1 a "Long" label, -1 a "Short" label (L675-686), 0 none
    out["signal_reentry"]    # bool: the label is a "Long RE" / "Short RE" (a re-entry, L572-581)
    out["trade_initial_stop"], out["trade_tp1"]    # the model's plan, set on the label bar
    PS.profile(14400)        # the resolved preset (Auto: 4H is "Swing"), warm-up, RSI band, required ratio

The specification is ``backtest_results/tradeiq_supertrend/survey/spec_sniper.md`` (study 4, TradeIQ video 3; its
sections are cited as "spec 7" etc., its traps as "trap 13"). The script is "Precision Sniper [WillyAlgoTrader]"
(Pine v6, version 2.3.0, by "Willy | WillyAlgoTrader"; no licence line in the copy). Line numbers (L...) are those of
the plain-text conversion of the owner's copy (``textutil -convert txt``, 1,023 lines); the source itself is not in
this repository. Port A (this module, the production port) and port B (``tests/tradeiq3_oracle_ps.py``) are written
independently from the source and the specification. About 280 of the script's lines drive the labels (L129-138,
L186-187, L199-306, L410-447, L474-501, L507-686); the rest is inputs, statistics, alerts, drawings and the dashboard.

The contract (port A)
---------------------
``ps(o, h, l, c, v=None, **inputs)`` takes one chart's bars, oldest first, all CLOSED (on historical bars every bar
is confirmed, so the script's ``barstate.isconfirmed`` blocks run on every bar): o, h, l, c finite (bid prices of the
study's bars), ``v`` the volume (finite, >= 0; ``None`` = a feed without volume: ``volume`` is na on every bar). The
keywords are the script's inputs, the readings below, and the data the script reads from the platform:

* ``t`` (required): each bar's open time (Pine ``time``), UTC seconds (int; ``datetime64`` is converted), increasing;
* ``tc``: each bar's close time (``time_close``), UTC seconds; default ``t + tf_seconds``;
* ``tf_seconds`` (required): the chart timeframe in seconds (``timeframe.in_seconds()``), or a name ("M5", "M15",
  "1H", "4H", "1D", "1W", Pine's "60", "240", "D", "W");
* ``mintick`` (required): ``syminfo.mintick``, 0.001 for XAUUSDm and 0.01 for BTCUSDm (the store's digits);
* ``htf_bars``: the higher-timeframe bars when ``htf`` is set (an object or mapping with o, h, l, c, t, tc).

It returns a dict with exactly the keys ``KEYS``, each a numpy array of ``len(c)`` values, the value of that bar at
its close; NaN where Pine has na (also for na bar indexes, stored as float64). Inputs are copied, never modified.
First values below are for the defaults with the EMA's first-value seed; ``fast``, ``slow``, ``trend``, ``rsi``,
``atr`` are the preset's lengths (``profile``), ``sw`` = ``swing_lookback`` (10), ``W`` = the warm-up bars.

========================= ======= ===================================================================================
key                       dtype   value at the bar's close (the script's variable; lines)
========================= ======= ===================================================================================
``ema_fast``              float64 EMA(source, fast) (L200); from bar 0 (seed "sma": bar fast - 1)
``ema_slow``              float64 EMA(source, slow) (L201); from bar 0
``ema_trend``             float64 EMA(source, trend) (L202); from bar 0
``atr``                   float64 ATR(atr) (L203): RMA of the true range, TR[0] = high - low; from atr - 1
``atr_mean``              float64 the 42-bar SMA of the ATR (L204); from atr + 40
``rsi``                   float64 RSI(source, rsi) (L205); from bar rsi
``hist``                  float64 MACD(source, 12, 26, 9) histogram (L206), fixed lengths; from bar 0 (seed "sma": 33)
``di_plus``, ``di_minus`` float64 +DI / -DI of DMI(14, 14) (L207), study 2's reading (``fixnan``); from bar 14
``adx``                   float64 its ADX; from bar 27
``vol_mean``              float64 SMA(volume, 20) of bar t-1 (L209): bars t-20 .. t-1; from bar 20; NaN without volume
``vwap``                  float64 the VWAP of hlc3 (L210), daily anchor (reading ``vwap_anchor``); NaN without volume
``has_volume``            bool    ``hasVolume`` (L211-213): true from the first bar with volume > 0 on, for good
``volume_ready``          bool    ``volumeReady`` (L215)
``vwap_ready``            bool    ``vwapReady`` (L216)
``vol_above``             bool    ``volAbove`` (L217): volume > 1.2 x vol_mean, strict
``htf_fast``, ``htf_slow`` float64 ``htfFast`` / ``htfSlow`` (L218): the HTF's EMA(fast) / EMA(slow) of its source,
                                  of the last HTF bar closed by the chart bar's open (reading ``htf_align``). HTF off:
                                  the request is the chart's own timeframe, so the chart's EMAs of the previous bar
``htf_ready``             bool    ``htfReady`` (L218): that HTF bar's index is at least slow x warmup_mult
``htf_bias``              int8    ``htfBias`` (L219): +1 / -1 / 0; 0 whenever the HTF is off
``warmed``                bool    ``warmed`` (L221): the bar index is at least W (counted from the first bar given)
``ready``                 bool    ``ready`` (L222)
``vol_ratio``             float64 ``volRatio`` (L223): atr / atr_mean where atr_mean > 0, else NaN
``high_vol``              bool    ``highVol`` (L224): vol_ratio > vol_threshold, strict
``bull_cross``            bool    ema_fast crosses above ema_slow (L227); from bar 1
``bear_cross``            bool    ema_fast crosses below ema_slow (L228)
``bull_resume``           bool    the close crosses above ema_fast while ema_fast > ema_slow (L230)
``bear_resume``           bool    the close crosses below ema_fast while ema_fast < ema_slow (L231)
``bull_momentum``         bool    the close above both ema_fast and ema_slow (L237)
``bear_momentum``         bool    the close below both ema_fast and ema_slow (L238)
``trend_dir``             int8    ``trendDir`` (L239): +1 / -1 / 0 (statistics and display only)
``trending``              bool    the ADX at 20 or above (L240)
``regime``                int8    ``regime`` (L241): 0 range, 1 trend, 2 mixed (statistics and display only)
``score_max``             float64 ``scoreMax`` (L243): 5 + 1 (volume) + 1 (VWAP and volume) + 1.5 (HTF soft score)
``trend_slope``           float64 ema_trend(t) - ema_trend(t - fast) (L246); from bar fast
``hist_delta``            float64 hist(t) - hist(t - 1) (L247); from bar 1
``prior_high``            float64 the highest high of the sw bars before (L248): bars t-sw .. t-1; from bar sw
``prior_low``             float64 the lowest low of the same bars (L249)
``bull_factors``          uint8   the evidence factors on for a long, bit i = factor i (L261-271; spec 6.1)
``bear_factors``          uint8   the same for a short
``bull_score``            float64 ``bullScore`` (L272-277): ``evidenceOf`` for a long, the weights of the factors on
``bear_score``            float64 ``bearScore`` (L278)
``swing_low``             float64 the lowest low of the last sw + 1 bars (L280): bars t-sw .. t, the bar itself included
``swing_high``            float64 the highest high of the same bars (L281)
``in_session``            bool    ``inSession`` (L304)
``session_allowed``       bool    ``sessionAllowed`` (L305)
``date_allowed``          bool    ``dateAllowed`` (L306): open time >= start and close time < end
``plan_e``                float64 ``makePlan``'s e: the close rounded to the tick (L284)
``plan_stop_long``        float64 ``makePlan(1)``'s stop (L283-300) at every bar: the stop of a long entered at the
                                  close; NaN while an input is na
``plan_risk_long``        float64 its risk |e - stop|
``plan_tp1_long``         float64 its targets at tp1 / tp2 / tp3 R, rounded to the tick (L295-297)
``plan_tp2_long``         float64
``plan_tp3_long``         float64
``plan_capped_long``      bool    its ``capped`` (L291)
``plan_valid_long``       bool    its ``valid`` (L298)
``plan_origin_long``      int8    its ``origin`` (L299): 0 "ATR", 1 "Structure", 2 "ATR capped"; -1 where the stop is
                                  NaN
``plan_*_short``          ...     the same eight keys for ``makePlan(-1)``
``grade_long``            int8    ``gradeOf`` (L173) of bull_score / score_max: 0 A+, 1 A, 2 B, 3 C
``grade_short``           int8    the same of bear_score / score_max
``gate_long``             int8    ``gate`` (L474-501) of a long with the long plan's valid and capped flags, at every
                                  bar: the first failing test, 1 .. 11 (spec 6.3), 0 accepted; the function's own
                                  value, before phase 2's momentum rule
``gate_short``            int8    the same for a short
``cross_accept``          int8    trap 1's alternative stream: +1 / -1 on a cross bar whose side passes the gate
                                  (``gate_* == 0``), ignoring the model trade; 0 elsewhere
``cycle_dir``             int8    ``cycleDir`` after phase 2 (L558-561): the side of the last fast / slow cross
``cycle_bar``             float64 ``cycleBar``: the bar index of that cross; NaN before the first
``reentries_used``        int8    ``reentriesUsed`` after the bar
``cand_dir``              int8    the side of the candidate decided on this bar (``pendingDir`` at L583), 0 if none
``cand_reentry``          bool    that candidate is a re-entry (``pendingReentry``)
``cand_code``             int8    its gate code after the momentum rule (L585-588); -1 where no candidate
``already_open``          bool    ``alreadyOpen`` (L591) for that candidate
``pending_dir``           int8    ``pendingDir`` after the bar (a candidate waiting; always 0 when confirm_window = 0)
``signal``                int8    ``signal`` (L582-603): +1 / -1 on a label bar, 0 elsewhere. The chart's labels
``signal_reentry``        bool    ``signalReentry``: the label is an "RE" label
``trade_active``          bool    ``trade.active`` after the bar (phases 1-3 and the entry)
``trade_dir``             int8    ``trade.dir``: the side of the open or the last trade; 0 before the first
``trade_entry_bar``       float64 ``trade.entryBar``; NaN before the first trade
``trade_entry``           float64 ``trade.entry``: the plan's e at the label bar
``trade_initial_stop``    float64 ``trade.initialStop``
``trade_stop``            float64 ``trade.stop``: the stop in force from the NEXT bar on (after phase 3's step)
``trade_risk``            float64 ``trade.risk``
``trade_tp1`` .. ``_tp3`` float64 ``trade.tp1`` .. ``tp3``
``trade_hit1`` .. ``_hit3`` bool  ``trade.hit1`` .. ``hit3``
``trade_reentry``         bool    ``trade.reentry``
``trade_grade``           int8    ``trade.grade`` (0 A+ .. 3 C); -1 before the first trade
``trade_origin``          int8    ``trade.origin`` (as ``plan_origin_*``); -1 before the first trade
``trade_ambiguous``       bool    ``trade.ambiguous`` (L521): stopped on a bar that also touched a target, no gap
``exit_reason``           int8    the reason of a full exit on this bar (L524, L544, L620, L622): 1 "SL", 2 "Step
                                  stop", 3 "TP3", 4 "Reversal", 5 "Date end"; 0 none
``exit_price``            float64 its price (the fill: min/max of open and stop, tp3, or the close); NaN elsewhere
``tp1_event`` .. ``tp3_event`` bool ``tp1Event`` .. ``tp3Event`` (L530, L535, L539)
``sl_event``              bool    ``slEvent`` (L525)
``exit_event``            bool    ``exitEvent`` (L633)
``stop_event``            bool    ``stopEvent`` (L628): the stop moved, effective next bar
``cancel_event``          bool    ``cancelEvent`` (L565, L614)
========================= ======= ===================================================================================

The model's prices (``plan_e``, the plans' stops and targets, the trade's entry, stops and targets, ``exit_price``)
are tick multiples: with ``tick_math="ticks"`` each is the float64 nearest to its decimal value (k / 10^digits). The
risks (``plan_risk_*``, ``trade_risk``) are the float difference |e - stop| as written (L294): a whole number
of ticks to within an ulp, not always the double nearest to that decimal.

The inputs (``DEFAULTS``; the script's titles, L34-82; ranges are the inputs' minval / maxval)
---------------------------------------------------------------------------------------------
``source`` "Close" (sourceChoice, L34: "Close", "HL2", "HLC3", "OHLC4"; the EMAs, RSI and MACD only);
``preset`` "Auto" (L35: "Auto", "Conservative", "Default", "Aggressive", "Scalping", "Swing", "Crypto 24/7",
"Custom"); ``htf_mode`` "Soft score" (L36: "Off", "Soft score", "Hard filter"); ``htf`` "" (L37, empty = off);
``vwap_mode`` "Auto" (L38: "Auto", "On", "Off"); ``warmup_mult`` 3 (L39, 2..10); ``start`` 1577836800 =
2020-01-01 00:00 UTC (L40; seconds, or a string / datetime); ``end`` 4102444800 = 2100-01-01 (L41); the Custom
preset's ``ema_fast`` 9 (L42, 3..50), ``ema_slow`` 21 (L43, 10..100), ``ema_trend`` 55 (L44, 20..200), ``rsi_len``
13 (L45, 5..30), ``min_score`` 5 (L46, 1..10), ``atr_len`` 14 (L56, 5..50), ``sl_mult`` 1.5 (L57, 0.5..5), all
ignored by the other presets; ``grade_filter`` "All" (L47: "All", "A+ and A", "A+ Only"); ``hide_c`` True (L48);
``vol_mode`` "Skip Signals" (L49: "Off", "Skip Signals", "Widen SL"); ``vol_threshold`` 1.3 (L50, 1.05..3);
``vol_widen`` 1.5 (L51, 1..3); ``evidence_model`` "v2 decorrelated" (L52: or "v1 legacy"); ``max_reentries`` 1
(L53, 0..3); ``confirm_window`` 0 (L54, 0..10); ``max_extension`` 0.0 (L55, 0..10, 0 = off); ``tp1_mult`` /
``tp2_mult`` / ``tp3_mult`` 1 / 2 / 3 (L58-60: 0.5..5, 1..8, 1.5..12); ``tp1_pct`` / ``tp2_pct`` 0 / 0 (L61-62,
0..99: partial closes change only the statistics, so they are only checked, L153); ``trail`` True (L63);
``full_tp3`` True (L64); ``structure`` True (L65); ``swing_lookback`` 10 (L66, 3..30); ``cap_floor_atr`` 2.0 (L67,
0..5); ``structure_policy`` "Cap and flag" (L68: or "Skip entry"); ``min_risk_ticks`` 2 (L69, 1..1000);
``positive_only`` True (L74); ``session_mode`` "Info only" (L76: "Off", "Info only", "Filter entries");
``session_hours`` "0000-0000" (L77); ``session_days`` "1234567" (L78, 1 = Sunday .. 7 = Saturday); ``session_tz``
"Etc/UTC" (L79, IANA). Option strings are the script's, exactly. The costs (L70-73), the pivots and levels (L80-82),
sizing, display and alert inputs (L83-126) change no output here and are not parameters.

The configuration checks of the first bar (L140-164) raise ``ValueError`` with a message naming the check (in the
port's own words): a tick below 1e-8, a non-positive timeframe, not fast < slow < trend, not tp1 < tp2 < tp3,
tp1_pct + tp2_pct >= 100, start >= end, an enabled HTF not strictly above the chart, session days not made of 1-7,
session hours not "HHMM-HHMM". Standard candles (L145) cannot be checked from the arrays: the caller passes the
study's ordinary bars, never Heikin Ashi.

Readings exposed as keywords (``READINGS``; the default is the reading of the spec for both ports)
---------------------------------------------------------------------------------------------------
* ``ema_seed`` "first" (trap 22): every ``ta.ema`` (the three EMAs, MACD's three, the HTF's two) starts at its first
  value (study 1's PREREG 5); "sma": na for length - 1 values, then their SMA (TradingView's apparent behaviour).
* ``vwap_anchor`` None (trap 5): the VWAP restarts on bar 0 and on each bar whose UTC day (of its open time) differs
  from the previous bar's (``timeframe.change("1D")`` on the study's UTC days); or a bool array, True where a new
  VWAP period starts (e.g. TradingView's session day for the feed: ``day_anchor(t, "America/New_York", 17)``); bar 0
  always starts one.
* ``htf_align`` "open" (trap 4): each chart bar reads the last HTF bar closed by its OPEN (``request.security`` of
  ``x[1]`` with ``lookahead_on``; the harness's ``htf_at_open``); "close": the last HTF bar closed by its close (the
  harness's ``htf_at``), which reads one HTF bar later on the last chart bar of each HTF bar.
* ``tick_math`` "ticks" (traps 13-14): the model works in exact tick multiples. ``round_to_mintick(x)`` is
  k = floor(x / tick + 0.5) (nearest, ties up) as the decimal k * tick; ``roundDown`` / ``roundUp`` (L186-187) are
  k = floor(x / tick + 1e-8) / ceil(x / tick - 1e-8), with x / tick in float64 as written; the bar prices the model
  compares with its levels (open, high, low, close in L513-520, L620-622) are read as their nearest tick, which is
  exact for the study's prices (always on the tick grid). Every tick price is the float64 nearest to its decimal,
  so the float comparisons as written (``low <= stop``, the 0.1-tick step test, the risk test against the minimum
  less 1e-6 tick) are exact decimal comparisons, as the author's note says Pine's are (L141). "float": the raw
  float64 arithmetic as written, ``round_to_mintick(x) = floor(x / tick + 0.5) * tick`` and raw bar prices:
  k * 0.001 differs from the decimal in the last bit for about 13 % of gold prices, so exact ties at stops and
  targets can fall either way.
* ``dmi_tr0`` "na" (trap 20): the DMI's ``trur`` uses ``ta.tr`` (``ta.tr(false)``: na on bar 0), study 2's reading
  of TradingView's DMI script; "hl": ``ta.tr(true)`` (high - low on bar 0).
* ``dmi_tie`` "zero" (trap 20): +DM needs up > down (a tie up == down gives 0 to both, as documented); "plus": a tie
  goes to +DM (up >= down).
The other alternatives of the spec's traps are either inputs (``preset`` for trap 2's "4H = Conservative" misreading,
``start`` for trap 3, ``v`` for trap 6, ``evidence_model`` for trap 29) or outputs (``cross_accept`` for trap 1).

Readings this module fixes (where the source or the platform leaves a choice)
------------------------------------------------------------------------------
* ``timeframe.isintraday`` is ``tf_seconds < 86400``: the VWAP factor is on for M5 .. 4H, off for 1D and above.
* ``ta.vwap``: Σ hlc3 * volume / Σ volume since the period's first bar (included), each sum added oldest to newest
  (``s = s + x``), one division; 0 / 0 (no volume since the anchor) is na. hlc3 = (high + low + close) / 3. So an
  anchor bar's VWAP is (hlc3 * v) / v, its hlc3 up to the last bit.
* A session (L302-305; used only with ``session_mode="Filter entries"``): a bar is inside when its OPEN time, in
  ``session_tz``, falls in [start, end) of the hours (an overnight session, end < start, wraps over midnight, and
  its evening part belongs to the NEXT day's session) on one of the days; "HHMM-HHMM" with start == end is 24 hours.
  The default "0000-0000" on all seven days is every bar. Not checked against TradingView.
* ``bar_index`` counts from the first bar given (trap 24): ``warmed`` and the HTF's ``htfReady`` depend on where the
  data starts; nothing else does once the series have forgotten their seeds.
* ``plan_origin_*`` is -1 where the stop is na (the script's string there rests on how Pine compares na).
Everything else follows the source literally: the order of the float operations is the script's (the ATR distance
as (atr x stop multiple) x volatility multiplier, a target as e + ((d x risk) x its multiple), the epsilon added to
the evidence before it is compared with ratio x maximum, ...) and every constant is the script's (L12-25).

The engine (spec 7; L507-686), once per bar at its close
--------------------------------------------------------
1. Phase 1, a trade entered on an earlier bar: the stop first (long: low <= stop; a gap through it is filled at
   the open: min(open, stop)), "SL" if the stop is the initial one, else "Step stop"; targets touched on that bar
   only mark it ambiguous. Else each target touched (high >= tp for a long) is hit, in order; TP3 closes all.
2. Phase 2: every fast / slow cross resets the cycle (side, bar, re-entries used), also before the warm-up and
   outside the date window. A cross inside the date window and after the warm-up creates a candidate (cancelling a
   waiting one); else, with no candidate waiting, re-entries left, inside the window and after the warm-up, a resume
   trigger of the cycle's side with the last trade closed, on the cycle's side and entered at or after the cycle's
   bar creates a re-entry candidate. A candidate takes its side's gate code, 5 whenever momentum fails; it is
   accepted when the code is 0 and no trade of its side is open (the label; a re-entry uses one), dropped when it
   was its last chance, the code is 5, a trade of its side is open or the bar is outside the window, else it waits.
3. Phase 3, a trade that survived phase 1: an opposite label closes it at the close ("Reversal"), else a close time
   >= end ("Date end"), else the step stop: after TP1 the entry, after TP2 TP1, after TP3 TP2, if it improves the
   stop by more than 0.1 tick; in force from the NEXT bar.
4. The entry: a label opens a new trade at the plan's e with its stop and targets; its bar is never checked.
Phase 4 (statistics: R, wins, drawdown, factor tables, the journal), the costs and the partial-close R are not
ported: they change no label, and the study computes no profit or loss from the script's model.

What is known when (no look-ahead)
----------------------------------
Every value of bar t uses bars 0 .. t only and is known at its close: the EMAs, ATR, RSI, MACD and DMI the bars up to
t; vol_mean and prior_high / prior_low bars before t; swing_low / swing_high t-sw .. t; the VWAP the bars of its day
up to t; the HTF values an HTF bar closed by t's open ("open") or close ("close"); the engine the bars up to t. A
label is final at its bar's close (the script runs the model only on confirmed bars, L507): no repaint. Removing the
bars after t changes nothing up to t (tested). The pivots and nearest levels (L317-330, L739-743), the dashboard and
the drawings are display only and not ported.

Speed: the series are numpy (study 1's ``tradeiq_ind`` primitives, whose EMAs / RMAs loop in Python), the VWAP and the
engine are numba loops (``cache=True``): about 0.3 s for 70,000 1H bars after the first compilation. ``profile``
gives the resolved preset; ``round_to_mintick`` / ``round_down`` / ``round_up`` the tick arithmetic; ``_model`` runs
the engine alone on per-bar arrays (the tests' hand-made cases).
"""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from typing import Dict, Tuple

import numpy as np
from numba import njit
from numpy.lib.stride_tricks import sliding_window_view

from . import tradeiq_ind as I

__all__ = ["KEYS", "DEFAULTS", "READINGS", "PRESETS", "REASONS", "ORIGINS", "GRADES", "ps", "profile",
           "round_to_mintick", "round_down", "round_up", "day_anchor"]

NAN = math.nan

# ───────────────────────────── the script's constants (L12-25) ─────────────────────────────

ADX_TREND = 20              # L12
ATR_MEAN_LEN = 42           # L13
VOLUME_MEAN_LEN = 20        # L14
VOLUME_SPIKE = 1.2          # L15
STRUCTURE_BUFFER = 0.2      # L16
STRUCTURE_CAP = 1.5         # L17
RSI_BAND = 25.0             # L18
FACTOR_COUNT = 8            # L19
DMI_LEN = 14                # L207: the DMI's two lengths, 14 and 14
MACD_LENS = (12, 26, 9)     # L206
DEFAULT_START = 1577836800  # L40: 2020-01-01 00:00 UTC, in seconds
DEFAULT_END = 4102444800    # L41: 2100-01-01 00:00 UTC

# L131-138: per preset the fast / slow / trend EMA lengths, the RSI and ATR lengths, the minimum score, the stop x ATR
PRESETS: Dict[str, Tuple[int, int, int, int, int, int, float]] = {
    "Scalping": (5, 13, 34, 8, 10, 4, 0.8),
    "Aggressive": (8, 18, 50, 11, 12, 3, 1.2),
    "Default": (9, 21, 55, 13, 14, 5, 1.5),
    "Conservative": (12, 26, 89, 14, 14, 7, 2.0),
    "Swing": (13, 34, 89, 21, 20, 6, 2.5),
    "Crypto 24/7": (9, 21, 55, 14, 20, 5, 2.0),
}
REASONS = {0: "", 1: "SL", 2: "Step stop", 3: "TP3", 4: "Reversal", 5: "Date end"}     # exit_reason codes
ORIGINS = {-1: "", 0: "ATR", 1: "Structure", 2: "ATR capped (inside structure possible)"}    # L299
GRADES = {-1: "", 0: "A+", 1: "A", 2: "B", 3: "C"}                                           # L173

DEFAULTS: Dict[str, object] = {
    # data the script reads from the platform
    "t": None, "tc": None, "tf_seconds": None, "mintick": None, "htf_bars": None,
    # Main / data (L34-41)
    "source": "Close", "preset": "Auto", "htf_mode": "Soft score", "htf": "", "vwap_mode": "Auto",
    "warmup_mult": 3, "start": DEFAULT_START, "end": DEFAULT_END,
    # Entry engine (L42-55)
    "ema_fast": 9, "ema_slow": 21, "ema_trend": 55, "rsi_len": 13, "min_score": 5, "grade_filter": "All",
    "hide_c": True, "vol_mode": "Skip Signals", "vol_threshold": 1.3, "vol_widen": 1.5,
    "evidence_model": "v2 decorrelated", "max_reentries": 1, "confirm_window": 0, "max_extension": 0.0,
    # Risk / execution model (L56-74)
    "atr_len": 14, "sl_mult": 1.5, "tp1_mult": 1.0, "tp2_mult": 2.0, "tp3_mult": 3.0, "tp1_pct": 0.0,
    "tp2_pct": 0.0, "trail": True, "full_tp3": True, "structure": True, "swing_lookback": 10,
    "cap_floor_atr": 2.0, "structure_policy": "Cap and flag", "min_risk_ticks": 2, "positive_only": True,
    # Context / session (L76-79)
    "session_mode": "Info only", "session_hours": "0000-0000", "session_days": "1234567", "session_tz": "Etc/UTC",
    # readings (module docstring)
    "ema_seed": "first", "vwap_anchor": None, "htf_align": "open", "tick_math": "ticks", "dmi_tr0": "na",
    "dmi_tie": "zero",
}

READINGS = ("ema_seed", "vwap_anchor", "htf_align", "tick_math", "dmi_tr0", "dmi_tie")

_OPTIONS = {
    "source": ("Close", "HL2", "HLC3", "OHLC4"),
    "preset": ("Auto", "Conservative", "Default", "Aggressive", "Scalping", "Swing", "Crypto 24/7", "Custom"),
    "htf_mode": ("Off", "Soft score", "Hard filter"),
    "vwap_mode": ("Auto", "On", "Off"),
    "grade_filter": ("All", "A+ and A", "A+ Only"),
    "vol_mode": ("Off", "Skip Signals", "Widen SL"),
    "evidence_model": ("v2 decorrelated", "v1 legacy"),
    "structure_policy": ("Cap and flag", "Skip entry"),
    "session_mode": ("Off", "Info only", "Filter entries"),
    "ema_seed": ("first", "sma"),
    "htf_align": ("open", "close"),
    "tick_math": ("ticks", "float"),
    "dmi_tr0": ("na", "hl"),
    "dmi_tie": ("zero", "plus"),
}
_INT_RANGES = {"warmup_mult": (2, 10), "ema_fast": (3, 50), "ema_slow": (10, 100), "ema_trend": (20, 200),
               "rsi_len": (5, 30), "min_score": (1, 10), "max_reentries": (0, 3), "confirm_window": (0, 10),
               "atr_len": (5, 50), "swing_lookback": (3, 30), "min_risk_ticks": (1, 1000)}
_FLOAT_RANGES = {"vol_threshold": (1.05, 3.0), "vol_widen": (1.0, 3.0), "max_extension": (0.0, 10.0),
                 "sl_mult": (0.5, 5.0), "tp1_mult": (0.5, 5.0), "tp2_mult": (1.0, 8.0), "tp3_mult": (1.5, 12.0),
                 "tp1_pct": (0.0, 99.0), "tp2_pct": (0.0, 99.0), "cap_floor_atr": (0.0, 5.0)}
_BOOLS = ("hide_c", "trail", "full_tp3", "structure", "positive_only")
_TF_NAMES = {"M1": 60, "M5": 300, "M15": 900, "M30": 1800, "1H": 3600, "H1": 3600, "2H": 7200, "4H": 14400,
             "H4": 14400, "1D": 86400, "D1": 86400, "D": 86400, "1W": 604800, "W1": 604800, "W": 604800}
_SESSION_RE = re.compile(r"^(\d{2})(\d{2})-(\d{2})(\d{2})$")
_DAY = 86400

KEYS = (
    "ema_fast", "ema_slow", "ema_trend", "atr", "atr_mean", "rsi", "hist", "di_plus", "di_minus", "adx",
    "vol_mean", "vwap", "has_volume", "volume_ready", "vwap_ready", "vol_above",
    "htf_fast", "htf_slow", "htf_ready", "htf_bias", "warmed", "ready", "vol_ratio", "high_vol",
    "bull_cross", "bear_cross", "bull_resume", "bear_resume", "bull_momentum", "bear_momentum",
    "trend_dir", "trending", "regime", "score_max", "trend_slope", "hist_delta", "prior_high", "prior_low",
    "bull_factors", "bear_factors", "bull_score", "bear_score", "swing_low", "swing_high",
    "in_session", "session_allowed", "date_allowed",
    "plan_e",
    "plan_stop_long", "plan_risk_long", "plan_tp1_long", "plan_tp2_long", "plan_tp3_long", "plan_capped_long",
    "plan_valid_long", "plan_origin_long",
    "plan_stop_short", "plan_risk_short", "plan_tp1_short", "plan_tp2_short", "plan_tp3_short", "plan_capped_short",
    "plan_valid_short", "plan_origin_short",
    "grade_long", "grade_short", "gate_long", "gate_short", "cross_accept",
    "cycle_dir", "cycle_bar", "reentries_used", "cand_dir", "cand_reentry", "cand_code", "already_open",
    "pending_dir", "signal", "signal_reentry",
    "trade_active", "trade_dir", "trade_entry_bar", "trade_entry", "trade_initial_stop", "trade_stop", "trade_risk",
    "trade_tp1", "trade_tp2", "trade_tp3", "trade_hit1", "trade_hit2", "trade_hit3", "trade_reentry",
    "trade_grade", "trade_origin", "trade_ambiguous", "exit_reason", "exit_price",
    "tp1_event", "tp2_event", "tp3_event", "sl_event", "exit_event", "stop_event", "cancel_event",
)


# ───────────────────────────── input checks ─────────────────────────────

def _series(x, name: str, n: int = -1) -> np.ndarray:
    a = np.array(x, dtype=np.float64)              # a copy: the caller's array is never modified
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D series is expected, got shape {a.shape}")
    if n >= 0 and len(a) != n:
        raise ValueError(f"{name}: {len(a)} values against {n} bars")
    return a


def _finite(a: np.ndarray, name: str) -> None:
    if not np.isfinite(a).all():
        raise ValueError(f"{name}: na or an infinite value at bar {int(np.argmax(~np.isfinite(a)))}; bars are "
                         "expected to be complete")


def _int_in(x, name: str, lo: int, hi: int) -> int:
    if isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: an integer is expected, got {x!r}")
    try:
        f = float(x)
    except (TypeError, ValueError):
        raise ValueError(f"{name}: an integer is expected, got {x!r}") from None
    if not (f.is_integer() and lo <= f <= hi):
        raise ValueError(f"{name}: an integer in {lo}..{hi} is expected (the input's minval / maxval), got {x!r}")
    return int(f)


def _float_in(x, name: str, lo: float, hi: float) -> float:
    if isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: a number is expected, got {x!r}")
    try:
        f = float(x)
    except (TypeError, ValueError):
        raise ValueError(f"{name}: a number is expected, got {x!r}") from None
    if not (math.isfinite(f) and lo <= f <= hi):
        raise ValueError(f"{name}: a number in {lo}..{hi} is expected (the input's minval / maxval), got {x!r}")
    return f


def _bool(x, name: str) -> bool:
    if not isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: True or False is expected, got {x!r}")
    return bool(x)


def _option(x, name: str) -> str:
    if not (isinstance(x, str) and x in _OPTIONS[name]):
        raise ValueError(f"{name}: one of {', '.join(repr(s) for s in _OPTIONS[name])} is expected, got {x!r}")
    return x


def _tf(x, name: str) -> float:
    """A timeframe in seconds (``timeframe.in_seconds``): a positive number, or a name of ``_TF_NAMES``, or Pine's
    minutes as digits ("60", "240")."""
    if isinstance(x, str):
        s = x.strip()
        if s in _TF_NAMES:
            return float(_TF_NAMES[s])
        if s.isdigit() and int(s) > 0:
            return float(int(s) * 60)
        raise ValueError(f"{name}: an unknown timeframe {x!r}")
    if x is None:
        raise ValueError(f"{name}: the timeframe in seconds is required (time-based charts only)")
    if isinstance(x, (bool, np.bool_)):
        raise ValueError("the timeframe must be a positive number of seconds (a time-based chart)")
    f = float(x)
    if not (math.isfinite(f) and f > 0):                  # L147-148
        raise ValueError("the timeframe must be a positive number of seconds (a time-based chart)")
    return f


def _epoch(x, name: str) -> int:
    """A time input (``input.time``): UTC seconds, or a string / datetime / datetime64 (naive = UTC)."""
    if isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: a time is expected, got {x!r}")
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        if not (math.isfinite(float(x)) and float(x).is_integer()):
            raise ValueError(f"{name}: whole UTC seconds are expected, got {x!r}")
        return int(x)
    import pandas as pd
    ts = pd.Timestamp(x)
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
    return int(ts.value // 1_000_000_000)


def _times(x, name: str, n: int) -> np.ndarray:
    a = np.asarray(x)
    if np.issubdtype(a.dtype, np.datetime64):
        a = a.astype("datetime64[s]").astype(np.int64)
    else:
        f = np.asarray(a, np.float64)
        if f.ndim == 1 and not (np.isfinite(f).all() and np.all(f == np.floor(f))):
            raise ValueError(f"{name}: whole UTC seconds are expected")
        a = f.astype(np.int64)
    if a.ndim != 1 or len(a) != n:
        raise ValueError(f"{name}: {n} times (one per bar, 1-D) are expected, got shape {a.shape}")
    if n and np.abs(a).max() >= 10 ** 11:
        raise ValueError(f"{name}: times look like milliseconds; UTC seconds are expected")
    return a


def _tick_scale(tick: float) -> Tuple[int, int]:
    """(m, d) with tick = m / 10^d, m a positive integer: the exact decimal of the tick."""
    for d in range(0, 13):
        m = tick * 10 ** d
        mr = round(m)
        if mr >= 1 and abs(m - mr) <= 1e-9 * mr:
            return int(mr), d
    raise ValueError(f"mintick: {tick!r} is not a decimal tick")


class _P:
    """The validated inputs and the resolved profile (L129-139, L214, L220, L233-235, L279)."""

    def __init__(self, inputs: dict):
        unknown = sorted(set(inputs) - set(DEFAULTS))
        if unknown:
            raise TypeError(f"unknown input(s): {', '.join(unknown)}")
        kw = dict(DEFAULTS)
        kw.update(inputs)
        for k in _OPTIONS:
            setattr(self, k, _option(kw[k], k))
        for k, (lo, hi) in _INT_RANGES.items():
            setattr(self, k, _int_in(kw[k], k, lo, hi))
        for k, (lo, hi) in _FLOAT_RANGES.items():
            setattr(self, k, _float_in(kw[k], k, lo, hi))
        for k in _BOOLS:
            setattr(self, k, _bool(kw[k], k))
        self.tf_seconds = _tf(kw["tf_seconds"], "tf_seconds")
        self.start = _epoch(kw["start"], "start")
        self.end = _epoch(kw["end"], "end")
        htf = kw["htf"]
        if htf is None or (isinstance(htf, str) and htf.strip() == ""):
            self.htf_seconds = None
        else:
            self.htf_seconds = _tf(htf, "htf")
        self.session_hours = kw["session_hours"]
        self.session_days = kw["session_days"]
        self.session_tz = kw["session_tz"]
        # L130-138: the profile
        s = self.tf_seconds
        if self.preset == "Auto":
            name = "Scalping" if s <= 300 else "Default" if s <= 3600 else "Conservative" if s < 14400 else "Swing"
        else:
            name = self.preset
        self.preset_name = name
        if name == "Custom":
            prof = (self.ema_fast, self.ema_slow, self.ema_trend, self.rsi_len, self.atr_len, self.min_score,
                    self.sl_mult)
        else:
            prof = PRESETS[name]
        (self.fast_len, self.slow_len, self.trend_len, self.rsi_len_p, self.atr_len_p, self.min_score_p,
         self.sl_mult_p) = prof
        self.htf_enabled = self.htf_mode != "Off" and self.htf_seconds is not None       # L139
        self.htf_soft = self.htf_enabled and self.htf_mode == "Soft score"
        self.htf_hard = self.htf_enabled and self.htf_mode == "Hard filter"
        # L140-164: the first bar's configuration checks (the data-dependent tick check is in ps)
        if not (self.fast_len < self.slow_len and self.slow_len < self.trend_len):
            raise ValueError("the EMA lengths must rise (Fast < Slow < Trend)")
        if not (self.tp1_mult < self.tp2_mult and self.tp2_mult < self.tp3_mult):
            raise ValueError("the target multiples must rise (TP1 < TP2 < TP3)")
        if self.tp1_pct + self.tp2_pct >= 100:
            raise ValueError("the TP1 and TP2 partial closes must add up to less than 100%")
        if self.start >= self.end:
            raise ValueError("the date window is empty: start has to precede end")
        if self.htf_enabled and self.htf_seconds <= s:
            raise ValueError("an HTF that is on must be a strictly higher timeframe; empty or Off turns it off")
        if not (isinstance(self.session_days, str) and re.match(r"^[1-7]+$", self.session_days)):
            raise ValueError("Session days: only the digits 1 to 7 (Sunday .. Saturday) may appear")
        m = _SESSION_RE.match(self.session_hours) if isinstance(self.session_hours, str) else None
        if m is None or int(m.group(1)) > 23 or int(m.group(3)) > 23 or int(m.group(2)) > 59 or int(m.group(4)) > 59:
            raise ValueError("Session hours: HHMM-HHMM is expected, such as 0930-1600")
        self.session_start_min = int(m.group(1)) * 60 + int(m.group(2))
        self.session_end_min = int(m.group(3)) * 60 + int(m.group(4))
        if not isinstance(self.session_tz, str):
            raise ValueError(f"session_tz: an IANA time zone name is expected, got {self.session_tz!r}")
        try:
            from zoneinfo import ZoneInfo
            ZoneInfo(self.session_tz)
        except Exception:
            raise ValueError(f"session_tz: unknown time zone {self.session_tz!r}") from None
        # L214, L220, L233-235, L279
        self.intraday = s < _DAY
        self.vwap_enabled = self.intraday and (self.vwap_mode == "On" or (self.vwap_mode == "Auto" and
                                                                         name != "Crypto 24/7"))
        self.warmup_bars = max(self.trend_len * self.warmup_mult, self.atr_len_p + ATR_MEAN_LEN)
        self.rsi_band = min(35.0, max(15.0, RSI_BAND * math.sqrt(14.0 / self.rsi_len_p)))
        self.rsi_upper = 50 + self.rsi_band
        self.rsi_lower = 50 - self.rsi_band
        self.required_ratio = max(self.min_score_p / 10.0,
                                  max(0.5 if self.hide_c else 0,
                                      0.8 if self.grade_filter == "A+ Only" else
                                      0.65 if self.grade_filter == "A+ and A" else 0))
        self.legacy = self.evidence_model == "v1 legacy"


def profile(tf_seconds, **inputs) -> Dict[str, object]:
    """
    The profile the script resolves for a chart timeframe (L129-139, L214, L220, L233-235, L279), with the same
    inputs as ``ps`` (validated the same way; the data keywords are not needed): the preset (Auto: <= 300 s
    "Scalping", <= 3600 "Default", < 14400 "Conservative", else "Swing", so 4H is "Swing"), its lengths, minimum
    score and stop multiplier, the warm-up bars, the RSI band, the required evidence ratio, whether the chart is
    intraday and the VWAP factor on, and whether the HTF is on.
    """
    P = _P(dict(inputs, tf_seconds=tf_seconds))
    return {"preset": P.preset_name, "fast_len": P.fast_len, "slow_len": P.slow_len, "trend_len": P.trend_len,
            "rsi_len": P.rsi_len_p, "atr_len": P.atr_len_p, "min_score": P.min_score_p, "sl_mult": P.sl_mult_p,
            "warmup_bars": P.warmup_bars, "rsi_band": P.rsi_band, "rsi_upper": P.rsi_upper,
            "rsi_lower": P.rsi_lower, "required_ratio": P.required_ratio, "intraday": P.intraday,
            "vwap_enabled": P.vwap_enabled, "htf_enabled": P.htf_enabled, "tf_seconds": P.tf_seconds}


# ───────────────────────────── tick arithmetic (L186-187, L284-298; traps 13-14) ─────────────────────────────

class _Ticks:
    """The tick model of ``tick_math`` (module docstring). ``rtm`` is ``math.round_to_mintick``."""

    def __init__(self, tick: float, mode: str):
        if not tick * 1e9 >= 10:                                       # L143-144
            raise ValueError("mintick: ticks below 1e-8 are not supported "
                             "(they would need another precision model)")
        self.tick = float(tick)
        self.mode = mode
        self.m, self.d = _tick_scale(self.tick)
        self.den = float(10 ** self.d)

    def canon(self, k):
        """The decimal k * tick as its nearest float64: (k * m) / 10^d, both exact, one correctly rounded division.
        k is an integer (Pine's ``math.floor`` / ``math.ceil`` return int, L186-187), so the zero price is +0.0:
        ``+ 0.0`` turns the -0.0 of ``np.ceil`` on (-1, 0) into +0.0 and leaves every other value as it is."""
        return (k * self.m) / self.den + 0.0

    def rtm(self, x):
        k = np.floor(x / self.tick + 0.5)
        return self.canon(k) if self.mode == "ticks" else k * self.tick

    def down(self, x):
        k = np.floor(x / self.tick + 1e-8)
        return self.canon(k) if self.mode == "ticks" else self.rtm(k * self.tick)

    def up(self, x):
        k = np.ceil(x / self.tick - 1e-8)
        return self.canon(k) if self.mode == "ticks" else self.rtm(k * self.tick)

    def bar_price(self, x):
        """A bar price as the model compares it: its nearest tick ("ticks"), or as given ("float")."""
        return self.rtm(x) if self.mode == "ticks" else x


def round_to_mintick(x, mintick: float, tick_math: str = "ticks"):
    """``math.round_to_mintick(x)``: the nearest multiple of the tick, ties up (see ``tick_math``)."""
    return _Ticks(float(mintick), _option(tick_math, "tick_math")).rtm(np.asarray(x, np.float64))


def round_down(x, mintick: float, tick_math: str = "ticks"):
    """The script's ``roundDown(x)`` (L186): k = floor(x / mintick + 1e-8), then k * mintick rounded to the tick."""
    return _Ticks(float(mintick), _option(tick_math, "tick_math")).down(np.asarray(x, np.float64))


def round_up(x, mintick: float, tick_math: str = "ticks"):
    """The script's ``roundUp(x)`` (L187): k = ceil(x / mintick - 1e-8), then k * mintick rounded to the tick."""
    return _Ticks(float(mintick), _option(tick_math, "tick_math")).up(np.asarray(x, np.float64))


def day_anchor(t, tz: str = "UTC", hour: int = 0, minute: int = 0) -> np.ndarray:
    """
    A ``vwap_anchor`` array for the bars' open times ``t`` (UTC seconds): True on bar 0 and on each bar whose trading
    day differs from the previous bar's, a trading day running from ``hour:minute`` local wall-clock time in ``tz``
    (daylight saving included). ``day_anchor(t)`` is the module's own default (the UTC day);
    ``day_anchor(t, "America/New_York", 17)`` is the 17:00 New York day (PREREG 6.4's SNP-NY row).
    """
    import pandas as pd
    a = _times(t, "t", len(np.asarray(t)))
    if not (isinstance(hour, (int, np.integer)) and 0 <= hour <= 23 and isinstance(minute, (int, np.integer))
            and 0 <= minute <= 59):
        raise ValueError(f"hour / minute: a time of day is expected, got {hour!r}:{minute!r}")
    wall = pd.to_datetime(a, unit="s", utc=True).tz_convert(tz).tz_localize(None)
    key = np.asarray((wall - pd.Timedelta(hours=int(hour), minutes=int(minute))).normalize().asi8)
    out = np.ones(len(a), np.bool_)
    out[1:] = key[1:] != key[:-1]
    return out


# ───────────────────────────── Pine primitives not in tradeiq_ind ─────────────────────────────

def _extreme(x: np.ndarray, n: int, low: bool) -> np.ndarray:
    """``ta.lowest(x, n)`` / ``ta.highest(x, n)`` called on every bar: the bar itself and the n - 1 before it; na
    until n values exist. The series has no na (bar prices)."""
    out = np.full(len(x), NAN)
    if len(x) >= n:
        win = sliding_window_view(x, n)
        out[n - 1:] = win.min(axis=1) if low else win.max(axis=1)
    return out


def _fixnan(x: np.ndarray) -> np.ndarray:
    """``fixnan(x)``: every na replaced by the last non-na value before it; na while there is none."""
    ok = ~np.isnan(x)
    last = np.maximum.accumulate(np.where(ok, np.arange(len(x)), -1)) if len(x) else np.zeros(0, np.int64)
    return np.where(last >= 0, x[np.maximum(last, 0)], NAN)


def _dmi(h: np.ndarray, l: np.ndarray, c: np.ndarray, tr0: str = "na", tie: str = "zero"):
    """L207's +DI, -DI and ADX (the DMI with DI length 14 and ADX smoothing 14), step by step as TradingView's built-in
    DMI script (study 2's reading, ``tradeiq2_ind_coil``'s step 8), in plain notation (bar t; RMA14 is the 14-bar RMA):

        up = high(t) - high(t - 1), down = low(t - 1) - low(t): both na on bar 0
        +DM = up when up > down and up > 0, else 0; -DM = down when down > up and down > 0, else 0; na where the
              move is na
        trur = RMA14 of the true range ``ta.tr`` (``ta.tr(false)``): na on bar 0
        +DI = 100 * RMA14(+DM) / trur with every na replaced by the last value (``fixnan``); -DI likewise
        sum = +DI + -DI
        ADX = 100 * RMA14(|+DI - -DI| / s), s = sum, or 1 where sum = 0

    ``tr0="hl"`` takes ``ta.tr(true)`` (high - low on bar 0); ``tie="plus"`` gives a tie up == down > 0 to +DM."""
    up = I.change(h)
    down = -I.change(l)
    with np.errstate(invalid="ignore"):
        plus_ok = (up >= down) if tie == "plus" else (up > down)
        plus_dm = np.where(np.isnan(up), NAN, np.where(plus_ok & (up > 0.0), up, 0.0))
        minus_dm = np.where(np.isnan(down), NAN, np.where((down > up) & (down > 0.0), down, 0.0))
    if tr0 == "hl":
        tr = I.true_range(h, l, c)
    else:
        c1 = I.hist(c, 1)
        tr = np.maximum(np.maximum(h - l, np.abs(h - c1)), np.abs(l - c1))
    trur = I.rma(tr, DMI_LEN)
    with np.errstate(divide="ignore", invalid="ignore"):
        plus = _fixnan(100.0 * I.rma(plus_dm, DMI_LEN) / trur)
        minus = _fixnan(100.0 * I.rma(minus_dm, DMI_LEN) / trur)
        s = plus + minus
        dx = np.abs(plus - minus) / np.where(s == 0.0, 1.0, s)
    return plus, minus, 100.0 * I.rma(dx, DMI_LEN)


@njit(cache=True)
def _vwap_kernel(src, vol, anchor):
    """``ta.vwap(src, anchor)``: Σ src * volume / Σ volume since the last anchor bar (included), the sums added in bar
    order; 0 / 0 is na. Bar 0 always starts a period."""
    n = src.shape[0]
    out = np.empty(n)
    spv = 0.0
    sv = 0.0
    for i in range(n):
        if i == 0 or anchor[i]:
            spv = src[i] * vol[i]
            sv = vol[i]
        else:
            spv = spv + src[i] * vol[i]
            sv = sv + vol[i]
        out[i] = spv / sv if sv != 0.0 else np.nan
    return out


def _in_session(t: np.ndarray, P: _P) -> np.ndarray:
    """L302-304: a bar is in session when Pine's ``time`` of the chart's timeframe, given the spec "hours:days" in the
    session's time zone, is not na; see the module docstring for the reading. The default (24 hours on all seven
    days) is every bar."""
    n = len(t)
    a, b = P.session_start_min, P.session_end_min
    days = sorted(set(int(ch) for ch in P.session_days))
    if a == b and days == [1, 2, 3, 4, 5, 6, 7]:
        return np.ones(n, np.bool_)
    import pandas as pd
    ts = pd.to_datetime(t, unit="s", utc=True).tz_convert(P.session_tz)
    minute = np.asarray(ts.hour * 60 + ts.minute, np.int64)
    dow = (np.asarray(ts.dayofweek, np.int64) + 1) % 7 + 1          # Pine dayofweek: 1 = Sunday .. 7 = Saturday
    nxt = dow % 7 + 1
    if a == b:
        inside = np.ones(n, np.bool_)
        day = dow if a == 0 else np.where(minute >= a, nxt, dow)
    elif a < b:
        inside = (minute >= a) & (minute < b)
        day = dow
    else:                                                             # overnight: the evening part is the next day's
        evening = minute >= a
        inside = evening | (minute < b)
        day = np.where(evening, nxt, dow)
    return inside & np.isin(day, days)


# ───────────────────────────── the plan and the gate (L283-300, L474-501) ─────────────────────────────

def _plan(d: int, e, atr, swing_low, swing_high, stop_mult, P: _P, T: _Ticks) -> dict:
    """``makePlan(d)`` (L283-300) on every bar at once, each operation as written and in its order."""
    with np.errstate(invalid="ignore"):
        atr_dist = atr * P.sl_mult_p * stop_mult                                   # L285
        atr_stop = e - d * atr_dist                                                # L286
        struct_stop = swing_low - atr * STRUCTURE_BUFFER if d == 1 else swing_high + atr * STRUCTURE_BUFFER   # L287
        if P.structure:                                                            # L289; math.min of na is na
            raw = np.minimum(atr_stop, struct_stop) if d == 1 else np.maximum(atr_stop, struct_stop)
        else:
            raw = atr_stop
        cap_dist = np.maximum(atr_dist * STRUCTURE_CAP, atr * P.cap_floor_atr)    # L290
        capped = P.structure & (np.abs(e - raw) > cap_dist)                        # L291
        bounded = np.where(capped, e - d * cap_dist, raw)                         # L292
        stop = T.down(bounded) if d == 1 else T.up(bounded)                        # L293
        risk = np.abs(e - stop)                                                    # L294
        p1 = T.rtm(e + d * risk * P.tp1_mult)                                      # L295-297
        p2 = T.rtm(e + d * risk * P.tp2_mult)
        p3 = T.rtm(e + d * risk * P.tp3_mult)
        tick = T.tick
        valid = (~np.isnan(risk) & (risk >= P.min_risk_ticks * tick - tick * 1e-6) & (d * (e - stop) > 0)
                 & (d * (p1 - e) > 0) & (d * (p2 - p1) > 0) & (d * (p3 - p2) > 0))            # L298
        if P.positive_only:
            valid &= np.minimum(np.minimum(e, stop), np.minimum(p1, np.minimum(p2, p3))) > 0
        if P.structure:                                                            # L299
            origin = np.where(capped, 2, np.where(raw != atr_stop, 1, 0))
        else:
            origin = np.zeros(len(e), np.int64)
        origin = np.where(np.isnan(stop), -1, origin).astype(np.int8)
    return {"stop": stop, "risk": risk, "tp1": p1, "tp2": p2, "tp3": p3, "capped": np.asarray(capped, np.bool_),
            "valid": np.asarray(valid, np.bool_), "origin": origin}


def _gate(d: int, s: dict, plan: dict, evidence: np.ndarray, P: _P) -> np.ndarray:
    """The script's ``gate`` (L474-501) for side d with the plan's validity and cap flag: the first failing test
    (1 .. 11), else 0; without phase 2's momentum rule."""
    c = s["c"]
    with np.errstate(invalid="ignore", divide="ignore"):
        rsi_extreme = (s["rsi"] >= P.rsi_upper) if d == 1 else (s["rsi"] <= P.rsi_lower)      # non-strict
        if P.max_extension > 0:
            far = np.abs(c - s["ema_fast"]) / s["atr"] > P.max_extension
        else:
            far = np.zeros(len(c), np.bool_)
        conds = [
            ~s["ready"],                                                           # 1
            ~s["date_allowed"],                                                    # 2
            ~s["session_allowed"],                                                 # 3
            (P.vol_mode == "Skip Signals") & s["high_vol"],                       # 4
            ~(s["bull_momentum"] if d == 1 else s["bear_momentum"]),               # 5
            rsi_extreme,                                                           # 6
            P.htf_hard & (s["htf_bias"] != d),                                     # 7
            evidence + 1e-9 < P.required_ratio * s["score_max"],                   # 8
            ~plan["valid"],                                                        # 9
            (P.structure_policy == "Skip entry") & plan["capped"],                 # 10
            far,                                                                   # 11
        ]
    conds = [np.broadcast_to(np.asarray(x, np.bool_), c.shape) for x in conds]
    return np.select(conds, list(range(1, 12)), 0).astype(np.int8)


def _grade(score: np.ndarray, score_max: np.ndarray) -> np.ndarray:
    """The script's ``gradeOf`` (L173) of score / score max: 0 A+ (>= 0.8), 1 A (>= 0.65), 2 B (>= 0.5), 3 C."""
    r = score / score_max
    return np.where(r >= 0.8, 0, np.where(r >= 0.65, 1, np.where(r >= 0.5, 2, 3))).astype(np.int8)


# ───────────────────────────── the engine (L507-686) ─────────────────────────────

@njit(cache=True)
def _engine(O, H, L, C, end_hit, date_ok, warmed, bull_x, bear_x, bull_r, bear_r, mom_l, mom_s, gate_l, gate_s,
            e, stop_l, stop_s, risk_l, risk_s, tp_l, tp_s, orig_l, orig_s, grade_l, grade_s,
            max_re, confirm, trail, full_tp3, tick,
            o_cyc, o_cyc_bar, o_re_used, o_cand, o_cand_re, o_code, o_open, o_pend, o_sig, o_sig_re,
            o_active, o_dir, o_ebar, o_px, o_hit, o_t_re, o_grade, o_origin, o_amb, o_exit, o_exit_px, o_ev):
    """Phases 1-3 and the entry, bar by bar (module docstring). o_px columns: entry, initial stop, stop, risk, tp1,
    tp2, tp3; o_hit: hit1..3; o_ev: tp1, tp2, tp3, sl, exit, stop, cancel events."""
    n = C.shape[0]
    active = False
    tdir = 0
    ebar = -1                       # trade.entryBar (na = -1)
    entry = np.nan
    init = np.nan
    stop = np.nan
    risk = np.nan
    tp1 = np.nan
    tp2 = np.nan
    tp3 = np.nan
    hit1 = False
    hit2 = False
    hit3 = False
    t_re = False
    t_grade = -1
    t_origin = -1
    amb = False
    cyc = 0
    cyc_bar = -1                    # cycleBar (na = -1)
    re_used = 0
    pend = 0
    pend_bar = -1
    pend_re = False
    for t in range(n):
        ev_tp1 = False
        ev_tp2 = False
        ev_tp3 = False
        ev_sl = False
        ev_exit = False
        ev_stop = False
        ev_cancel = False
        reason = 0
        exit_px = np.nan
        # Phase 1 (L510-546): the stop, then the targets, of the trade entered on an earlier bar
        managed = active and t > ebar
        if managed:
            old = stop
            if tdir == 1:
                stopped = L[t] <= old
                touch1 = (not hit1) and H[t] >= tp1
                touch2 = (not hit2) and H[t] >= tp2
                touch3 = (not hit3) and H[t] >= tp3
            else:
                stopped = H[t] >= old
                touch1 = (not hit1) and L[t] <= tp1
                touch2 = (not hit2) and L[t] <= tp2
                touch3 = (not hit3) and L[t] <= tp3
            if stopped:
                if tdir == 1:
                    fill = min(O[t], old)
                    gap = O[t] <= old
                else:
                    fill = max(O[t], old)
                    gap = O[t] >= old
                amb = amb or ((not gap) and (touch1 or touch2 or touch3))
                active = False
                exit_px = fill
                reason = 1 if old == init else 2
                ev_sl = True
            else:
                if touch1:
                    hit1 = True
                    ev_tp1 = True
                if touch2:
                    hit2 = True
                    ev_tp2 = True
                if touch3:
                    hit3 = True
                    ev_tp3 = True
                    if full_tp3:
                        active = False
                        exit_px = tp3
                        reason = 3
        # Phase 2 (L550-615): candidates
        cross = 1 if bull_x[t] else (-1 if bear_x[t] else 0)
        if cross != 0:
            cyc = cross
            cyc_bar = t
            re_used = 0
        if cross != 0 and date_ok[t] and warmed[t]:
            if pend != 0:
                ev_cancel = True
            pend = cross
            pend_bar = t
            pend_re = False
        elif pend == 0 and re_used < max_re and date_ok[t] and warmed[t]:
            if cyc == 1:
                resume = bull_r[t]
            elif cyc == -1:
                resume = bear_r[t]
            else:
                resume = False
            closed_in_cycle = (not active) and tdir == cyc and ebar >= 0 and cyc_bar >= 0 and ebar >= cyc_bar
            if resume and closed_in_cycle:
                pend = cyc
                pend_bar = t
                pend_re = True
        signal = 0
        sig_re = False
        cand = 0
        cand_re = False
        code = -1
        already = False
        if pend != 0:
            if pend == 1:
                code = gate_l[t]
                mom = mom_l[t]
            else:
                code = gate_s[t]
                mom = mom_s[t]
            if not mom:
                code = 5
            last_chance = t - pend_bar >= confirm
            already = active and tdir == pend
            cand = pend
            cand_re = pend_re
            if code == 0 and not already:
                signal = pend
                sig_re = pend_re
                if pend_re:
                    re_used += 1
                pend = 0
            else:
                if last_chance or code == 5 or already or not date_ok[t]:
                    ev_cancel = True
                    pend = 0
        # Phase 3 (L618-629): the close's actions on a trade still open after phase 1
        if managed and active:
            if signal == -tdir:
                active = False
                exit_px = C[t]
                reason = 4
            elif end_hit[t]:
                active = False
                exit_px = C[t]
                reason = 5
            elif trail:
                if hit3:
                    nxt = tp2
                elif hit2:
                    nxt = tp1
                elif hit1:
                    nxt = entry
                else:
                    nxt = stop
                if tdir * (nxt - stop) > tick * 0.1:
                    stop = nxt
                    ev_stop = True
        # Phase 4 (L632-633): only the event; the statistics are not ported
        if managed and not active:
            ev_exit = True
        # The entry (L675-686)
        if signal != 0 and not active:
            active = True
            tdir = signal
            ebar = t
            entry = e[t]
            if signal == 1:
                init = stop_l[t]
                risk = risk_l[t]
                tp1 = tp_l[t, 0]
                tp2 = tp_l[t, 1]
                tp3 = tp_l[t, 2]
                t_grade = grade_l[t]
                t_origin = orig_l[t]
            else:
                init = stop_s[t]
                risk = risk_s[t]
                tp1 = tp_s[t, 0]
                tp2 = tp_s[t, 1]
                tp3 = tp_s[t, 2]
                t_grade = grade_s[t]
                t_origin = orig_s[t]
            stop = init
            hit1 = False
            hit2 = False
            hit3 = False
            t_re = sig_re
            amb = False
        # the bar's values at its close
        o_cyc[t] = cyc
        o_cyc_bar[t] = cyc_bar if cyc_bar >= 0 else np.nan
        o_re_used[t] = re_used
        o_cand[t] = cand
        o_cand_re[t] = cand_re
        o_code[t] = code
        o_open[t] = already
        o_pend[t] = pend
        o_sig[t] = signal
        o_sig_re[t] = sig_re
        o_active[t] = active
        o_dir[t] = tdir
        o_ebar[t] = ebar if ebar >= 0 else np.nan
        o_px[t, 0] = entry
        o_px[t, 1] = init
        o_px[t, 2] = stop
        o_px[t, 3] = risk
        o_px[t, 4] = tp1
        o_px[t, 5] = tp2
        o_px[t, 6] = tp3
        o_hit[t, 0] = hit1
        o_hit[t, 1] = hit2
        o_hit[t, 2] = hit3
        o_t_re[t] = t_re
        o_grade[t] = t_grade
        o_origin[t] = t_origin
        o_amb[t] = amb
        o_exit[t] = reason
        o_exit_px[t] = exit_px
        o_ev[t, 0] = ev_tp1
        o_ev[t, 1] = ev_tp2
        o_ev[t, 2] = ev_tp3
        o_ev[t, 3] = ev_sl
        o_ev[t, 4] = ev_exit
        o_ev[t, 5] = ev_stop
        o_ev[t, 6] = ev_cancel


# ───────────────────────────── the series (L199-306) ─────────────────────────────

def _source(o, h, l, c, choice: str) -> np.ndarray:
    """L199: close, hl2 = (high + low) / 2, hlc3 = (high + low + close) / 3, ohlc4 = (open + high + low + close) / 4."""
    if choice == "HL2":
        return (h + l) / 2.0
    if choice == "HLC3":
        return (h + l + c) / 3.0
    if choice == "OHLC4":
        return (o + h + l + c) / 4.0
    return c


def _htf_values(P: _P, htf_bars, t: np.ndarray, tc: np.ndarray, ema_fast: np.ndarray, ema_slow: np.ndarray):
    """L218's htfFast, htfSlow and htfReady per chart bar (module docstring, ``htf_align``)."""
    n = len(t)
    if not P.htf_enabled:
        # the request is the chart's own timeframe (L218): the chart's EMAs and bar_index of the previous bar
        return I.hist(ema_fast, 1), I.hist(ema_slow, 1), (np.arange(n) - 1) >= P.slow_len * P.warmup_mult
    if htf_bars is None:
        raise ValueError("htf_bars: the higher-timeframe bars are needed when the HTF is on (htf set, htf_mode not "
                         "'Off')")

    def get(k):
        return htf_bars[k] if isinstance(htf_bars, Mapping) else getattr(htf_bars, k)

    ho, hh, hl, hc = (_series(get(k), "htf_bars." + k) for k in ("o", "h", "l", "c"))
    m = len(hc)
    if not len(ho) == len(hh) == len(hl) == m:
        raise ValueError("htf_bars: o, h, l, c of equal length are expected")
    for x, k in ((ho, "o"), (hh, "h"), (hl, "l"), (hc, "c")):
        _finite(x, "htf_bars." + k)
    ht = _times(get("t"), "htf_bars.t", m)
    htc = _times(get("tc"), "htf_bars.tc", m)
    if m > 1 and not (np.all(np.diff(ht) > 0) and np.all(np.diff(htc) > 0)):
        raise ValueError("htf_bars: times must increase")
    if m and not np.all(htc > ht):
        raise ValueError("htf_bars: each close time must follow its open time")
    hs = _source(ho, hh, hl, hc, P.source)
    hf = I.ema(hs, P.fast_len, P.ema_seed)
    hsl = I.ema(hs, P.slow_len, P.ema_seed)
    at = t if P.htf_align == "open" else tc
    idx = np.searchsorted(htc, at, side="right") - 1          # the last HTF bar closed at or before `at`
    ok = idx >= 0
    j = np.maximum(idx, 0)
    if m == 0:
        return np.full(n, NAN), np.full(n, NAN), np.zeros(n, np.bool_)
    return (np.where(ok, hf[j], NAN), np.where(ok, hsl[j], NAN), ok & (idx >= P.slow_len * P.warmup_mult))


def _factors(d: int, s: dict, P: _P):
    """``factorOn(d, i)`` for i = 0 .. 7 (L261-271) on every bar, and ``evidenceOf(d)`` (L272-276)."""
    c = s["c"]
    with np.errstate(invalid="ignore"):
        f = [d * (c - s["ema_trend"]) > 0]                                                     # 0 trend side
        if P.legacy:                                                                           # 1
            f.append(((s["rsi"] > 50) & (s["rsi"] < P.rsi_upper)) if d == 1 else
                     ((s["rsi"] < 50) & (s["rsi"] > P.rsi_lower)))
            f.append(d * s["hist"] > 0)                                                        # 2 (v1)
        else:
            f.append(d * s["trend_slope"] > 0)
            f.append((c > s["prior_high"]) if d == 1 else (c < s["prior_low"]))                # 2 (v2)
        f.append(d * s["hist_delta"] > 0)                                                      # 3 MACD accel
        f.append(s["trending"] & (d * (s["di_plus"] - s["di_minus"]) > 0))                     # 4 ADX / DI
        f.append(s["vol_above"])                                                               # 5 volume spike
        f.append(P.vwap_enabled & s["has_volume"] & (d * (c - s["vwap"]) > 0))                  # 6 VWAP side
        f.append(P.htf_soft & (s["htf_bias"] == d))                                            # 7 HTF bias
    n = len(c)
    mask = np.zeros(n, np.uint8)
    score = np.zeros(n)
    for i, fi in enumerate(f):
        fi = np.broadcast_to(np.asarray(fi, np.bool_), (n,))
        mask |= (fi.astype(np.uint8) << np.uint8(i))
        score = score + np.where(fi, 1.5 if i == 7 else 1.0, 0.0)
    return mask, score


def ps(o, h, l, c, v=None, **inputs) -> Dict[str, np.ndarray]:
    """
    Precision Sniper on one chart's bars (oldest first, closed, finite), with the script's defaults: a dict with the
    keys ``KEYS`` (the module docstring has each one's definition, the inputs, the readings and the engine).
    ``t``, ``tf_seconds`` and ``mintick`` are required keywords; ``v=None`` is a feed without volume.
    """
    P = _P(inputs)
    o, h, l, c = (_series(x, k) for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")))
    n = len(c)
    if not len(o) == len(h) == len(l) == n:
        raise ValueError(f"o, h, l, c: series of equal length are expected, got {len(o)}, {len(h)}, {len(l)}, {n}")
    for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")):
        _finite(x, k)
    if inputs.get("t") is None:
        raise ValueError("t: the bars' open times (UTC seconds) are required")
    if inputs.get("mintick") is None:
        raise ValueError("mintick: the symbol's tick (syminfo.mintick) is required")
    t = _times(inputs["t"], "t", n)
    if n > 1 and not np.all(np.diff(t) > 0):
        raise ValueError("t: open times must increase")
    if inputs.get("tc") is None:
        tc = t + int(round(P.tf_seconds))
    else:
        tc = _times(inputs["tc"], "tc", n)
        if not np.all(tc > t):
            raise ValueError("tc: each close time must follow its open time")
    if isinstance(inputs["mintick"], (bool, np.bool_)):
        raise ValueError("mintick: a number is expected")
    tick = float(inputs["mintick"])
    if not math.isfinite(tick):
        raise ValueError("mintick: a finite number is expected")
    T = _Ticks(tick, P.tick_math)
    if v is None:
        vol = np.full(n, NAN)                                     # na on every bar
    else:
        vol = _series(v, "v", n)
        _finite(vol, "v")
        if (vol < 0).any():
            raise ValueError(f"v: a negative volume at bar {int(np.argmax(vol < 0))}")
    anchor_in = inputs.get("vwap_anchor")
    if anchor_in is None:
        day = t // _DAY
        anchor = np.ones(n, np.bool_)
        anchor[1:] = day[1:] != day[:-1]
    else:
        anchor = np.asarray(anchor_in)
        if anchor.dtype != np.bool_ or anchor.shape != (n,):
            raise ValueError(f"vwap_anchor: None or a bool array of {n} values is expected")
        anchor = anchor.copy()

    s: Dict[str, np.ndarray] = {"c": c}
    src = _source(o, h, l, c, P.source)                                               # L199
    s["ema_fast"] = I.ema(src, P.fast_len, P.ema_seed)                                # L200-202
    s["ema_slow"] = I.ema(src, P.slow_len, P.ema_seed)
    s["ema_trend"] = I.ema(src, P.trend_len, P.ema_seed)
    s["atr"] = I.atr(h, l, c, P.atr_len_p)                                            # L203
    s["atr_mean"] = I.sma(s["atr"], ATR_MEAN_LEN)                                     # L204
    s["rsi"] = I.rsi(src, P.rsi_len_p)                                                # L205
    line = I.ema(src, MACD_LENS[0], P.ema_seed) - I.ema(src, MACD_LENS[1], P.ema_seed)
    s["hist"] = line - I.ema(line, MACD_LENS[2], P.ema_seed)                          # L206
    s["di_plus"], s["di_minus"], s["adx"] = _dmi(h, l, c, P.dmi_tr0, P.dmi_tie)       # L207
    with np.errstate(invalid="ignore"):
        if v is None:
            s["vol_mean"] = np.full(n, NAN)
            s["vwap"] = np.full(n, NAN)
            has_vol = np.zeros(n, np.bool_)
        else:
            s["vol_mean"] = I.hist(I.sma(vol, VOLUME_MEAN_LEN), 1)                    # L209
            s["vwap"] = _vwap_kernel((h + l + c) / 3.0, vol, anchor)                  # L210
            has_vol = np.logical_or.accumulate(vol > 0) if n else np.zeros(0, np.bool_)    # L211-213
        s["has_volume"] = has_vol
        vm = s["vol_mean"]
        s["volume_ready"] = ~has_vol | (~np.isnan(vol) & (vol >= 0) & ~np.isnan(vm) & (vm > 0))     # L215
        s["vwap_ready"] = ~(P.vwap_enabled & has_vol) | ~np.isnan(s["vwap"])                         # L216
        s["vol_above"] = has_vol & s["volume_ready"] & (vol > vm * VOLUME_SPIKE)                     # L217
    hf, hsl, hready = _htf_values(P, inputs.get("htf_bars"), t, tc, s["ema_fast"], s["ema_slow"])      # L218
    s["htf_fast"], s["htf_slow"], s["htf_ready"] = hf, hsl, np.asarray(hready, np.bool_)
    with np.errstate(invalid="ignore", divide="ignore"):
        if P.htf_enabled:                                                             # L219
            bias = np.where(s["htf_ready"], np.where(hf > hsl, 1, np.where(hf < hsl, -1, 0)), 0)
        else:
            bias = np.zeros(n)
        s["htf_bias"] = bias.astype(np.int8)
        bar = np.arange(n)
        s["warmed"] = bar >= P.warmup_bars                                            # L220-221
        htf_ok = (s["htf_ready"] & ~np.isnan(hf) & ~np.isnan(hsl)) if P.htf_enabled else np.ones(n, np.bool_)
        s["ready"] = (s["warmed"] & (s["atr"] > 0) & (s["atr_mean"] > 0) & ~np.isnan(s["rsi"])
                      & ~np.isnan(I.hist(s["hist"], 1)) & ~np.isnan(s["adx"]) & s["volume_ready"]
                      & s["vwap_ready"] & htf_ok)                                     # L222
        s["vol_ratio"] = np.where(s["atr_mean"] > 0, s["atr"] / s["atr_mean"], NAN)   # L223
        s["high_vol"] = s["vol_ratio"] > P.vol_threshold                              # L224
        stop_mult = np.where((P.vol_mode == "Widen SL") & s["high_vol"], P.vol_widen, 1.0)   # L226
        ef, es, et = s["ema_fast"], s["ema_slow"], s["ema_trend"]
        s["bull_cross"] = I.crossover(ef, es)                                         # L227-231
        s["bear_cross"] = I.crossunder(ef, es)
        s["bull_resume"] = I.crossover(c, ef) & (ef > es)
        s["bear_resume"] = I.crossunder(c, ef) & (ef < es)
        s["bull_momentum"] = (c > ef) & (c > es)                                      # L237-238
        s["bear_momentum"] = (c < ef) & (c < es)
        s["trend_dir"] = np.where((ef > es) & (c > et), 1, np.where((ef < es) & (c < et), -1, 0)).astype(np.int8)
        s["trending"] = s["adx"] >= ADX_TREND                                         # L240
        s["regime"] = np.where(~s["trending"], 0, np.where(s["trend_dir"] != 0, 1, 2)).astype(np.int8)    # L241
        s["score_max"] = (5.0 + np.where(has_vol, 1.0, 0.0) + np.where(P.vwap_enabled & has_vol, 1.0, 0.0)
                          + (1.5 if P.htf_soft else 0.0))                             # L243
        s["trend_slope"] = et - I.hist(et, P.fast_len)                                # L246
        s["hist_delta"] = s["hist"] - I.hist(s["hist"], 1)                            # L247
        s["prior_high"] = I.hist(_extreme(h, P.swing_lookback, False), 1)             # L248-249
        s["prior_low"] = I.hist(_extreme(l, P.swing_lookback, True), 1)
    s["bull_factors"], s["bull_score"] = _factors(1, s, P)                            # L277-278
    s["bear_factors"], s["bear_score"] = _factors(-1, s, P)
    s["swing_low"] = _extreme(l, P.swing_lookback + 1, True)                          # L280-281
    s["swing_high"] = _extreme(h, P.swing_lookback + 1, False)
    s["in_session"] = _in_session(t, P)                                               # L302-306
    s["session_allowed"] = (P.session_mode != "Filter entries") | s["in_session"]
    s["date_allowed"] = (t >= P.start) & (tc < P.end)

    e = T.rtm(c)                                                                      # L284
    s["plan_e"] = e
    plans = {}
    for d, side in ((1, "long"), (-1, "short")):
        pl = _plan(d, e, s["atr"], s["swing_low"], s["swing_high"], stop_mult, P, T)
        plans[side] = pl
        for k in ("stop", "risk", "tp1", "tp2", "tp3", "capped", "valid", "origin"):
            s[f"plan_{k}_{side}"] = pl[k]
    with np.errstate(invalid="ignore", divide="ignore"):
        s["grade_long"] = _grade(s["bull_score"], s["score_max"])
        s["grade_short"] = _grade(s["bear_score"], s["score_max"])
    s["gate_long"] = _gate(1, s, plans["long"], s["bull_score"], P)
    s["gate_short"] = _gate(-1, s, plans["short"], s["bear_score"], P)
    s["cross_accept"] = np.where(s["bull_cross"] & (s["gate_long"] == 0), 1,
                                 np.where(s["bear_cross"] & (s["gate_short"] == 0), -1, 0)).astype(np.int8)

    s.update(_model(T.bar_price(o), T.bar_price(h), T.bar_price(l), T.bar_price(c), e, plans["long"],
                    plans["short"], s["gate_long"], s["gate_short"], s["bull_momentum"], s["bear_momentum"],
                    s["bull_cross"], s["bear_cross"], s["bull_resume"], s["bear_resume"], s["date_allowed"],
                    s["warmed"], tc >= P.end, s["grade_long"], s["grade_short"], P.max_reentries,
                    P.confirm_window, P.trail, P.full_tp3, T.tick))
    return {k: np.ascontiguousarray(s[k]) for k in KEYS}


MODEL_KEYS = ("cycle_dir", "cycle_bar", "reentries_used", "cand_dir", "cand_reentry", "cand_code", "already_open",
              "pending_dir", "signal", "signal_reentry", "trade_active", "trade_dir", "trade_entry_bar",
              "trade_entry", "trade_initial_stop", "trade_stop", "trade_risk", "trade_tp1", "trade_tp2", "trade_tp3",
              "trade_hit1", "trade_hit2", "trade_hit3", "trade_reentry", "trade_grade", "trade_origin",
              "trade_ambiguous", "exit_reason", "exit_price", "tp1_event", "tp2_event", "tp3_event", "sl_event",
              "exit_event", "stop_event", "cancel_event")


def _model(O, H, L, C, e, plan_long: dict, plan_short: dict, gate_long, gate_short, mom_long, mom_short, bull_cross,
           bear_cross, bull_resume, bear_resume, date_allowed, warmed, end_hit, grade_long, grade_short,
           max_reentries: int, confirm_window: int, trail: bool, full_tp3: bool, tick: float) -> dict:
    """
    The engine (phases 1-3 and the entry, L507-686) on per-bar arrays: the bar prices as the model compares them
    (``_Ticks.bar_price``), the plans of both sides (dicts with stop, risk, tp1, tp2, tp3, origin), the raw gate codes
    (``_gate``), momentum, crosses, resume triggers, the date window, ``warmed``, the date-end test (close time >= end)
    and the grades. Returns the keys ``MODEL_KEYS``. ``ps`` calls it; the tests drive it with hand-made arrays.
    """
    n = len(C)
    f64 = lambda x: np.ascontiguousarray(x, np.float64)          # noqa: E731
    b1 = lambda x: np.ascontiguousarray(np.broadcast_to(np.asarray(x, np.bool_), (n,)))   # noqa: E731
    i8 = lambda x: np.ascontiguousarray(np.broadcast_to(np.asarray(x, np.int8), (n,)))    # noqa: E731
    out_i8 = {k: np.zeros(n, np.int8) for k in ("cycle_dir", "reentries_used", "cand_dir", "cand_code",
                                                 "pending_dir", "signal", "trade_dir", "trade_grade",
                                                 "trade_origin", "exit_reason")}
    out_b = {k: np.zeros(n, np.bool_) for k in ("cand_reentry", "already_open", "signal_reentry", "trade_active",
                                                 "trade_reentry", "trade_ambiguous")}
    cyc_bar = np.empty(n)
    ebar = np.empty(n)
    exit_px = np.empty(n)
    px = np.empty((n, 7))
    hits = np.zeros((n, 3), np.bool_)
    ev = np.zeros((n, 7), np.bool_)
    tp_l = np.ascontiguousarray(np.stack([f64(plan_long[k]) for k in ("tp1", "tp2", "tp3")], axis=1).reshape(n, 3))
    tp_s = np.ascontiguousarray(np.stack([f64(plan_short[k]) for k in ("tp1", "tp2", "tp3")], axis=1).reshape(n, 3))
    _engine(f64(O), f64(H), f64(L), f64(C), b1(end_hit), b1(date_allowed), b1(warmed), b1(bull_cross),
            b1(bear_cross), b1(bull_resume), b1(bear_resume), b1(mom_long), b1(mom_short), i8(gate_long),
            i8(gate_short), f64(e), f64(plan_long["stop"]), f64(plan_short["stop"]), f64(plan_long["risk"]),
            f64(plan_short["risk"]), tp_l, tp_s, i8(plan_long["origin"]), i8(plan_short["origin"]),
            i8(grade_long), i8(grade_short), np.int64(max_reentries), np.int64(confirm_window), np.bool_(trail),
            np.bool_(full_tp3), np.float64(tick),
            out_i8["cycle_dir"], cyc_bar, out_i8["reentries_used"], out_i8["cand_dir"], out_b["cand_reentry"],
            out_i8["cand_code"], out_b["already_open"], out_i8["pending_dir"], out_i8["signal"],
            out_b["signal_reentry"], out_b["trade_active"], out_i8["trade_dir"], ebar, px, hits,
            out_b["trade_reentry"], out_i8["trade_grade"], out_i8["trade_origin"], out_b["trade_ambiguous"],
            out_i8["exit_reason"], exit_px, ev)
    m = dict(out_i8)
    m.update(out_b)
    m["cycle_bar"] = cyc_bar
    m["trade_entry_bar"] = ebar
    for j, k in enumerate(("trade_entry", "trade_initial_stop", "trade_stop", "trade_risk", "trade_tp1",
                           "trade_tp2", "trade_tp3")):
        m[k] = np.ascontiguousarray(px[:, j])
    for j, k in enumerate(("trade_hit1", "trade_hit2", "trade_hit3")):
        m[k] = np.ascontiguousarray(hits[:, j])
    m["exit_price"] = exit_px
    for j, k in enumerate(("tp1_event", "tp2_event", "tp3_event", "sl_event", "exit_event", "stop_event",
                           "cancel_event")):
        m[k] = np.ascontiguousarray(ev[:, j])
    return m
