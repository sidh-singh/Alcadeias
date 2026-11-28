"""
PORT B (the oracle) of "Precision Sniper [WillyAlgoTrader]" v2.3.0 for TradeIQ study 4 (video 3, the Supertrend
family; key ``ps``): a literal, bar-by-bar transcription of the script's signal logic in plain Python.

What this is
------------
The script is an EMA-crossover entry engine whose "Long" / "Short" labels are gated by a ladder of tests and by an
INTERNAL MODEL TRADE (entry at the signal close, a structure-widened ATR stop, three R targets, a step stop, a reversal
on the next opposite label). A candidate on the side of a model trade that is still open is dropped, and one re-entry
("Long RE" / "Short RE") per crossover cycle is allowed only after the cycle's trade has closed, so the label stream is
not a function of indicator values alone: the whole model is transcribed here (spec trap 1).

Written from the owner's copy of the script and the study's porting spec only. Port A
(``backtesting/research/tradeiq3_ind_ps.py``) was not read beyond its module docstring, whose contract (the key names,
their dtypes, the keyword names) this file follows so that the two can be compared key by key; every value here is
computed from the source and the spec. Line numbers ``L..`` are those of the plain-text copy
``textutil -convert txt -stdout "Precision Sniper Indicator.rtf"`` (1,023 lines, sha256 ``b1204034...d62c``; the RTF's
sha256 is ``b20effbd...2ea2f55``). The script is third-party code: it is cited, never copied. The spec is
``backtest_results/tradeiq_supertrend/survey/spec_sniper.md`` ("trap n" is its section 12). About 280 of the 1,023
lines drive the labels (L129-L306, L410-L426, L474-L501, L507-L686); the rest are inputs, the dashboard, drawings,
alerts and statistics.

How the transcription works
---------------------------
Pine runs the script once per bar, oldest bar first; on historical bars every bar is confirmed (``barstate.
isconfirmed``), so the engine block (L507-L686) runs on every bar, at its close. ``ps`` is ONE loop over the chart's
bars. Every Pine call site that keeps state (``ta.ema``, ``ta.atr``, ``ta.sma``, ``ta.rsi``, ``ta.macd``, ``ta.dmi``,
``ta.vwap``, ``ta.highest``, ``ta.lowest`` and the ``ta.rma`` / ``ta.sma`` inside them) is one object here, called once
per bar where the script calls it (all of them are in the global scope: no conditional-memory trap). The script's
``var`` variables (the Trade object, the cycle, the pending candidate, ``hasVolume``) are plain Python variables
declared before the loop; its per-bar variables are assigned anew in the loop. Pine's na is NaN for floats and None
for the int-valued state (``entryBar``, ``cycleBar``, ``pendingBar``; NaN in the float64 outputs). Pine value rules:
arithmetic with na is na; ``math.max`` / ``math.min`` with na are na (``pmax``, ``pmin``); a comparison involving na is
false (Python's NaN comparisons are false; ``pne`` for ``!=``); a division by zero is na (``pdiv``). The arithmetic of
each built-in follows TradingView's reference ("same on pine") code in its order of operations. With a higher
timeframe set, the ``request.security`` expression (L218) runs first in its own loop over the higher bars (the security
context). The script's functions ``makePlan`` (L283-L300) and ``gate`` (L474-L501) read only the bar's series, so they
are evaluated for both sides on every bar (the ``plan_*`` and ``gate_*`` keys) and the candidate of phase 2 takes its
side's values, exactly what the script's call at L584-L585 returns.

The contract
------------
``ps(o, h, l, c, v=None, **inputs)``: o / h / l / c the chart's bars, oldest first (finite, equal lengths); ``v`` the
volume (``None``: the feed has no volume, Pine's ``volume`` is na on every bar). The data keywords:

* ``t`` (required): each bar's open time, UTC epoch seconds (or ``datetime64``), strictly increasing (Pine ``time``:
  the date window, the VWAP's day anchor, the session);
* ``tc``: each bar's close time (``time_close``; default ``t + tf_seconds``);
* ``tf_seconds`` (required): ``timeframe.in_seconds()`` of the chart, or a timeframe name ("M5", "M15", "1H", "4H",
  "1D", "1W", Pine's "60", "240", "D", "W"); intraday = below 86,400 s;
* ``mintick`` (required): ``syminfo.mintick`` (0.001 for XAUUSDm, 0.01 for BTCUSDm: the store's digits);
* ``htf_bars``: the higher timeframe's bars when ``htf`` is set: a mapping (or object) with ``t``, ``tc``, ``o``,
  ``h``, ``l``, ``c``, one value per higher bar, oldest first.

The script's inputs that can change a label, with the script's defaults (L34-L82): ``source="Close"`` (sourceChoice),
``preset="Auto"``, ``htf_mode="Soft score"``, ``htf=""`` (off; else the higher timeframe as seconds or a name),
``vwap_mode="Auto"``, ``warmup_mult=3``, ``start=1577836800`` (2020-01-01 00:00 UTC; epoch seconds, an ISO string
(UTC when naive) or a datetime), ``end=4102444800`` (2100-01-01), the Custom preset's ``ema_fast=9``, ``ema_slow=21``,
``ema_trend=55``, ``rsi_len=13``, ``min_score=5``, ``atr_len=14``, ``sl_mult=1.5`` (used only with ``preset="Custom"``,
L131-L138), ``grade_filter="All"``, ``hide_c=True``, ``vol_mode="Skip Signals"``, ``vol_threshold=1.3``,
``vol_widen=1.5``, ``evidence_model="v2 decorrelated"``, ``max_reentries=1``, ``confirm_window=0``,
``max_extension=0.0``, ``tp1_mult=1.0``, ``tp2_mult=2.0``, ``tp3_mult=3.0``, ``tp1_pct=0.0``, ``tp2_pct=0.0`` (only
checked: partial fills change the statistics, never a label), ``trail=True``, ``full_tp3=True``, ``structure=True``,
``swing_lookback=10``, ``cap_floor_atr=2.0``, ``structure_policy="Cap and flag"``, ``min_risk_ticks=2``,
``positive_only=True``, ``session_mode="Info only"``, ``session_hours="0000-0000"``, ``session_days="1234567"``,
``session_tz="Etc/UTC"``. Option strings are the script's. The settings dialog's ranges (minval / maxval) are not
enforced, so that hand tests can use short lengths; the script's run-time checks (L140-L164) are (``ValueError``).
Inputs that change only statistics, sizing, display or alerts (costs, the cost warning, the pivots and levels, the
dashboard, journal, colours, alerts) are not parameters.

The readings the spec lists, each a keyword whose default is the reading of both ports (the alternative named):

* ``ema_seed="first"``: ``ta.ema`` starts at its first value (TradingView's reference ``pine_ema``; study 1's PREREG
  5); ``"sma"``: na for length - 1 values, then their SMA (TradingView's apparent runtime; trap 22). Every EMA: the
  three of the chart, the MACD's three, the higher timeframe's two.
* ``dmi_tr0="na"``: the DMI's true range is ``ta.tr`` = ``ta.tr(false)``, na on bar 0 (the built-in DMI script, study
  2's verified reading); ``"hl"``: ``ta.tr(true)``, high - low on bar 0 (trap 20). ``dmi_tie="zero"``: +DM needs
  up > down, so a tie gives 0 to both; ``"plus"``: the tie goes to +DM (trap 20).
* ``htf_align="open"``: a chart bar reads the higher bar CLOSED by its open (``lookahead_on`` with ``[1]``: the
  harness's ``htf_at_open``); ``"close"``: the higher bar closed by its close (``htf_at``; trap 4).
* ``vwap_anchor=None``: the VWAP restarts on bar 0 and on the first bar of each UTC day of ``t`` (trap 5); or a bool
  array, True on the bars where a new VWAP period starts (bar 0 always starts one).
* ``tick_math="ticks"``: every price the model rounds (the entry, the stop, the targets) is an integer number of
  ticks, and the bar prices it compares with them (open, high, low; the close of an exit) are read as their nearest
  tick, so every comparison of tick prices is an exact comparison in integer ticks, which is what Pine's comparison of
  operands rounded to 9 decimals gives for tick-valued operands (the author's note, L141; traps 13, 14). The float of a
  tick price is the float64 nearest to its decimal: k / 10^digits for a tick of 10^-digits, and (k * m) / 10^d for a
  tick m / 10^d such as 0.25 or 0.3 (a tick that is not a decimal raises ``ValueError``; reconciliation, 29 Nov 2026).
  The bar prices must be tick multiples (within 1e-6 tick, else ``ValueError``). ``"float"``: raw float64 arithmetic as
  written, ``round_to_mintick(x)`` = floor(x / tick + 0.5) * tick, raw bar prices, raw float comparisons.
* ``rsi_band=None``: the script's band, ``min(35, max(15, 25 sqrt(14 / rsi length)))`` around 50 (L233-L235); a
  number: a fixed band (20 gives 70 / 30; trap 9's alternative).
* ``score_eps=1e-9``: the evidence test rejects when the evidence plus 1e-9 is below ratio x max (L493); 0.0
  compares without the epsilon (trap 8's alternative).
* ``engine=True``: the internal model trade runs and gates the labels (L507-L686); ``False``: trap 1's alternative as
  a label stream, every gate-accepted crossover candidate is a label (no model trade: no "already open" drop, no
  re-entry). ``cross_accept`` is the same alternative as a key, with the engine on.
* ``first_bar_index=0``: the ``bar_index`` of the first bar given (TradingView counts from its first loaded bar;
  trap 24): it moves the warm-up (``warmed``), the disabled HTF call's readiness and the bar indexes of the state.

The keys (``KEYS``; every array has one value per bar, the value at that bar's close)
-----------------------------------------------------------------------------------
``first`` values are for the given inputs; fast / slow / trend / rsi / atr are the preset's lengths, sw the
``swing_lookback``, W the warm-up bars (L220).

==================== ======= ==========================================================================================
key                  dtype   value at bar t (NaN where Pine has na)
==================== ======= ==========================================================================================
ema_fast             float64 EMA(source, fast) (L200); the source is the close by default (L199)
ema_slow             float64 EMA(source, slow) (L201)
ema_trend            float64 EMA(source, trend) (L202)
atr                  float64 ATR(atr) (L203): RMA of the true range (TR of bar 0 = high - low), seeded with the
                             SMA of the first atr ranges; first on bar atr - 1
atr_mean             float64 the 42-bar SMA of the ATR (L204); first on bar atr + 40
rsi                  float64 RSI(source, rsi) (L205); first on bar rsi
hist                 float64 the histogram of MACD(source, 12, 26, 9) (L206), fixed lengths
di_plus, di_minus    float64 the +DI / -DI of DMI(14, 14) (L207), ``fixnan``-ed; first on bar 14
adx                  float64 its ADX; first on bar 27
vol_mean             float64 SMA(volume, 20) of the PREVIOUS bar (L209): bars t-20 .. t-1; first on bar 20
vwap                 float64 the VWAP of hlc3 (L210): sum(hlc3 * volume) / sum(volume) since the anchor bar, included;
                             0 / 0 is na; na without volume
has_volume           bool    the ``var`` latch of L211-L213: true from the first bar with volume > 0 on
volume_ready         bool    L215: no volume seen yet, or (volume >= 0 and vol_mean > 0)
vwap_ready           bool    L216: the VWAP is not used (disabled, or no volume seen) or it exists
vol_above            bool    L217: volume seen (has_volume), volume_ready, and volume > 1.2 x vol_mean (strict)
htf_fast, htf_slow   float64 L218: the EMA fast / slow of the source on the higher bar the chart bar reads (trap 4);
                             with the HTF off the call runs on the chart's own timeframe: the chart's EMAs of the
                             previous bar
htf_ready            bool    L218: the bar index of the bar read >= slow x warmup_mult
htf_bias             int8    L219: +1 / -1 / 0 from htf_fast vs htf_slow when the HTF is on and ready, else 0
warmed               bool    L221: the bar index is at least W = max(trend x warmup_mult, atr + 42)
ready                bool    L222: warmed, atr > 0, atr_mean > 0, rsi, hist[1] and adx exist, volume_ready,
                             vwap_ready, and the HTF (when on) ready with both EMAs
vol_ratio            float64 L223: atr / atr_mean when atr_mean > 0, else na
high_vol             bool    L224: vol_ratio > vol_threshold (strict)
bull_cross           bool    L227: ema_fast crosses above ema_slow; from bar 1
bear_cross           bool    L228: ema_fast crosses below ema_slow
bull_resume          bool    L230: close crosses over ema_fast while ema_fast > ema_slow (the re-entry trigger)
bear_resume          bool    L231: close crosses under ema_fast while ema_fast < ema_slow
bull_momentum        bool    L237: the close above both ema_fast and ema_slow
bear_momentum        bool    L238: the close below both ema_fast and ema_slow
trend_dir            int8    L239: +1 (fast > slow, close > ema_trend), -1 (the mirror), 0. Statistics / display
trending             bool    L240: adx >= 20
regime               int8    L241: 0 range (not trending), 1 trend (trend_dir != 0), 2 mixed. Statistics / display
score_max            float64 L243: 5 + 1 (volume seen) + 1 (VWAP enabled and volume seen) + 1.5 (HTF on, Soft score)
trend_slope          float64 L246: ema_trend(t) - ema_trend(t - fast); from bar fast
hist_delta           float64 L247: hist(t) - hist(t - 1); from bar 1
prior_high           float64 L248: the max of high[t-sw .. t-1], the sw bars before; from bar sw
prior_low            float64 L249: the min of low[t-sw .. t-1]
bull_factors         uint8   the long evidence factors that are on, bit i = factor i (L261-L271; spec 6.1)
bear_factors         uint8   the same for a short
bull_score           float64 L277: the sum of the long factors' weights (1, and 1.5 for factor 7; L272-L276)
bear_score           float64 L278: the same for a short
swing_low            float64 L280: the min of low[t-sw .. t], the bar included; from bar sw
swing_high           float64 L281: the max of high[t-sw .. t]
in_session           bool    L304: the bar is inside the session spec in its timezone (reading 11)
session_allowed      bool    L305: true unless session_mode is "Filter entries" and the bar is outside the session
date_allowed         bool    L306: open time >= start and close time < end
plan_e               float64 L284: e = the close rounded to the tick
plan_stop_long       float64 ``makePlan(1)``'s stop at this bar (L283-L293): the ATR stop widened to the window
                             structure, capped, rounded down to a tick; na while an input is na
plan_risk_long       float64 L294: |e - stop|
plan_tp1_long ..     float64 L295-L297: e + d x risk x the N-th target multiple, rounded to the tick, N = 1, 2, 3
plan_tp3_long
plan_capped_long     bool    L291: the structure stop lay beyond the cap and the stop sits at the cap
plan_valid_long      bool    L298: the plan's tick / risk / target geometry is valid
plan_origin_long     int8    L299: 0 "ATR", 1 "Structure", 2 "ATR capped"; -1 where the stop is na
plan_*_short         ...     the same eight keys for ``makePlan(-1)`` (stop rounded up)
grade_long           int8    L173: the grade of bull_score / score_max: 0 A+ (>= 0.8), 1 A (>= 0.65), 2 B (>= 0.5), 3 C
grade_short          int8    the same with bear_score
gate_long            int8    L474-L501: the long's gate, given plan_valid_long and plan_capped_long: the first failing
                             test (spec 6.3: 1 not ready, 2 date, 3 session, 4 high volatility, 5 momentum, 6 RSI
                             extreme, 7 HTF, 8 evidence, 9 plan, 10 structure cap, 11 extension), 0 when all pass; the
                             function's own value (phase 2's momentum rule not applied)
gate_short           int8    the same for a short
cross_accept         int8    trap 1's alternative: +1 / -1 on a cross bar whose side's gate is 0, ignoring the model
                             trade; 0 elsewhere
cycle_dir            int8    L558-L561: the side of the last fast / slow cross (+1 / -1), 0 before the first
cycle_bar            float64 its bar index; NaN before the first cross
reentries_used       int8    the re-entries accepted in the cycle, after the bar (L561, L603)
cand_dir             int8    the side of the candidate decided on this bar (``pendingDir`` at L583); 0 when none
cand_reentry         bool    that candidate is a re-entry candidate (``pendingReentry``; L572-L581)
cand_code            int8    its code: its side's gate, 5 whenever its momentum fails (L585-L588); -1 when none
already_open         bool    L591: a model trade on the candidate's side is open (the candidate is then dropped)
pending_dir          int8    ``pendingDir`` after the bar: a candidate still waiting (only with confirm_window > 0)
signal               int8    L582-L606: +1 a "Long" label (a model trade opens at this close), -1 "Short", 0 none;
                             with ``engine=False`` every gate-accepted candidate
signal_reentry       bool    L601: the label is an " RE" label
trade_active         bool    ``trade.active`` after the bar (phases 1-3 and the entry; L410, L675-L679)
trade_dir            int8    ``trade.dir``: the side of the open or the last model trade; 0 before the first
trade_entry_bar      float64 ``trade.entryBar``; NaN before the first trade
trade_entry          float64 ``trade.entry``: the plan's e of its label bar; NaN before the first trade
trade_initial_stop   float64 ``trade.initialStop``
trade_stop           float64 ``trade.stop``: the stop in force from the next bar on (after phase 3's step)
trade_risk           float64 ``trade.risk``: the plan's risk
trade_tp1 .. tp3     float64 ``trade.tp1`` .. ``tp3``
trade_hit1 .. hit3   bool    ``trade.hit1`` .. ``hit3``: the target was touched on a bar without the stop
trade_reentry        bool    ``trade.reentry``
trade_grade          int8    ``trade.grade`` (0 A+ .. 3 C; L679); -1 before the first trade
trade_origin         int8    ``trade.origin`` (as plan_origin); -1 before the first trade
trade_ambiguous      bool    ``trade.ambiguous`` (L521): stopped on a bar that also touched a target, without a gap
exit_reason          int8    a full exit of the old trade on this bar: 1 "SL", 2 "Step stop" (L524), 3 "TP3" (L544),
                             4 "Reversal" (L620), 5 "Date end" (L622); 0 none
exit_price           float64 its fill: min(open, stop) for a long's stop, max for a short's; the TP3 level; the close;
                             NaN without an exit
tp1_event .. tp3     bool    ``tp1Event`` .. ``tp3Event`` (L530, L535, L539): the target touched on a bar without the
_event                       stop
sl_event             bool    ``slEvent`` (L525): the old trade was stopped on this bar
exit_event           bool    ``exitEvent`` (L632-L633): the old trade closed on this bar (any reason)
stop_event           bool    ``stopEvent`` (L628): the step stop moved at this close, effective from the next bar
cancel_event         bool    ``cancelEvent`` (L565, L614): a pending candidate was cancelled or dropped on this bar
==================== ======= ==========================================================================================

The Pine readings (each one a choice; the spec's trap number in brackets)
------------------------------------------------------------------------
1. The Auto preset (L129-L130) by the chart's seconds s: s <= 300 Scalping, s <= 3600 Default, s < 14400 Conservative,
   else Swing. 4H (14,400 s) and 1D are Swing, 1H Default, whatever the tooltip's "<4h" suggests [2]. The table of
   L131-L138 gives, per preset, the EMA lengths (fast, slow, trend), the RSI and ATR lengths, the minimum score
   out of 10 and the stop in ATRs.
2. EMAs, RMAs and SMAs follow ``pine_ema`` / ``pine_rma`` / ``pine_sma``: ``alpha * x + (1 - alpha) * prev`` (alpha
   2 / (n + 1), 1 / n); the RMA seeded with the SMA of its first n values; the SMA adds x[i] / n from the newest bar
   back; na while any of its n values is na. ``ta.rsi``: the RMA of max(change, 0) and of max(-change, 0) (change na
   on bar 0); 100 when the loss average is 0, else 0 when the gain average is 0, else 100 - 100 / (1 + up / down).
   ``ta.macd``: line = EMA12 - EMA26, signal = EMA9(line), hist = line - signal. The DMI(14, 14) of L207 = the
   built-in DMI script: +DM = up when up > down and up > 0, else 0 (na on bar 0); trur = RMA14 of ``ta.tr`` (na on
   bar 0); +DI = fixnan(100 * RMA14(+DM) / trur); ADX = 100 * RMA14(abs(+DI - -DI) / s), s = sum, or 1 where
   sum = 0 [20, 21, 22].
3. ``ta.highest`` / ``ta.lowest`` over the last n bars, na while bar_index < n - 1; ``[1]`` is the call's previous
   value. ``volMean`` is the 20-bar SMA of the previous bar, ``priorHigh`` / ``priorLow`` the 10 bars before the bar,
   ``swingLow`` / ``swingHigh`` the 11 bars ending at the bar [7].
4. The VWAP of hlc3 (L210), with ``ta.vwap``'s default anchor (``timeframe.change("1D")``): the sums restart on the
   first chart bar of each UTC day (by the open time) and on the first bar given; hlc3 = (high + low + close) / 3;
   the sums run oldest to newest; 0 / 0 is na [5]. Without volume the VWAP is na. ``timeframe.isintraday`` is
   tf_seconds < 86,400.
5. ``hasVolume`` latches on the first bar with volume > 0 (every historical bar is confirmed). Volume is whatever
   ``v`` is: tick volume, Binance volume, or none [6].
6. The higher timeframe (L218-L219) is off by default (``htf`` empty although the mode says "Soft score"). On: the
   higher bars' EMAs of the source on the higher bars, read through ``lookahead_on`` and ``[1]`` (the higher bar closed
   by the chart bar's open); ready when that higher bar's index >= slow x warmup_mult; the higher bars are counted from
   the first one given [4].
7. Strict comparisons where the script has them (crossovers, momentum, factors, the volatility and volume spikes);
   the RSI extreme is non-strict (rsi >= upper rejects a long) [9]; the ADX threshold is adx >= 20.
8. The evidence (L261-L278): factor i contributes 1 (1.5 for the HTF factor 7) when on; the sum runs i = 0 .. 7.
   Factor 5 (volume spike) is the same for both sides. The gate rejects when the evidence plus 1e-9 is below
   ratio x max [8].
9. The plan (L283-L300), in the written order: e = the close rounded to the tick; the ATR distance = (ATR x the
   stop multiple) x the volatility multiplier; the structure stop can only make the stop wider; the cap distance =
   max(1.5 x the ATR distance, the cap floor x ATR); capped when |e - the raw stop| exceeds the cap distance
   (strict); the stop rounded down (long) / up (short) with the 1e-8 tick nudge, x / tick in float64 as written;
   targets e + ((d x risk) x m) rounded to the tick, ties up; valid as L298 [12, 13]. The origin's string with an
   na stop rests on how Pine compares na: -1 here.
10. The engine on every bar (L507-L686): phase 1 manages a trade entered on an earlier bar (stop first on a bar that
    touches both; a gap through the stop is filled at the open; targets with >=, several on one bar, TP3 closes all);
    phase 2 resets the cycle on EVERY cross (also before the warm-up and outside the date window), creates a cross
    candidate when the date window and the warm-up allow, else a re-entry candidate (the cycle side's resume trigger,
    the last trade closed on the cycle's side and entered at or after the cycle's cross, fewer than max_reentries
    accepted re-entries in the cycle); decides it (gate, momentum override, already-open drop); phase 3 reverses on an
    opposite label, closes at the date end, or moves the step stop (TP1 -> entry, TP2 -> TP1, TP3 -> TP2), effective
    from the next bar, when it improves by more than 0.1 tick; then the entry at the close [1, 10, 11, 15-19].
11. The session (L302-L305): a bar is in session when its OPEN time, in ``session_tz``, falls in [start, end) of the
    hours on one of the session days (1 = Sunday .. 7 = Saturday); an overnight spec (start after end) wraps over
    midnight and its evening part belongs to the NEXT day's session (as an exchange's trading day). A spec whose start
    equals its end is 24 hours from that time: "0000-0000" is the calendar day, and any other start ("1700-1700", the
    FX week's day) wraps over midnight like an overnight spec, its evening part the next day's (the script's own
    session-start test, L307-L311, starts a gapless session when the clock passes its start time; reconciliation,
    29 Nov 2026). Not verified against TradingView; the default ("Info only") never filters [25].
12. Not ported: the statistics and the dashboard (phase 4's accounting, R values, MFE / MAE, costs, groups, journal;
    L346-L386, L631-L671), the display levels (session high / low, the prior day's high / low, the pivots;
    L307-L330), drawings, alerts and their texts (L387-L408, L502-L505, L688-L1023). None changes a label; the study
    computes no profit or loss from the script's model.

What is known when (no look-ahead)
----------------------------------
Every value at bar t uses bars 0 .. t only and is final at the bar's close: the indicators read the bar and earlier
bars, the higher timeframe only higher bars closed by the bar's open (or close, with ``htf_align="close"``), the engine
its state after bar t - 1 and bar t's OHLC. A label is decided at its bar's close and the model enters at that close.
Removing the bars after t changes nothing up to t (``tests/test_tradeiq3_ind_ps_b.py`` checks it).
"""

from __future__ import annotations

import math
import re
from collections import deque
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

__all__ = [
    "KEYS", "FLOAT_KEYS", "BOOL_KEYS", "INT8_KEYS", "UINT8_KEYS", "DTYPES", "NAN", "PRESETS", "START_DEFAULT",
    "END_DEFAULT", "EXIT_NONE", "EXIT_SL", "EXIT_STEP", "EXIT_TP3", "EXIT_REVERSAL", "EXIT_DATE_END",
    "ORIGIN_ATR", "ORIGIN_STRUCTURE", "ORIGIN_CAPPED", "GRADES",
    "is_na", "pmax", "pmin", "pdiv", "pne",
    "Sma", "Ema", "Rma", "Atr", "Rsi", "Macd", "Dmi", "Extreme", "Vwap",
    "preset_of", "profile", "rsi_band_of", "required_ratio_of", "grade_of", "TickPrices", "FloatPrices",
    "make_plan", "gate_code", "parse_time", "parse_tf_seconds", "session_checker",
    "ps",
]

NAN = float("nan")

_PLAN = ("stop", "risk", "tp1", "tp2", "tp3", "capped", "valid", "origin")
KEYS = (
    "ema_fast", "ema_slow", "ema_trend", "atr", "atr_mean", "rsi", "hist", "di_plus", "di_minus", "adx",
    "vol_mean", "vwap", "has_volume", "volume_ready", "vwap_ready", "vol_above",
    "htf_fast", "htf_slow", "htf_ready", "htf_bias", "warmed", "ready", "vol_ratio", "high_vol",
    "bull_cross", "bear_cross", "bull_resume", "bear_resume", "bull_momentum", "bear_momentum",
    "trend_dir", "trending", "regime", "score_max", "trend_slope", "hist_delta", "prior_high", "prior_low",
    "bull_factors", "bear_factors", "bull_score", "bear_score", "swing_low", "swing_high",
    "in_session", "session_allowed", "date_allowed",
    "plan_e",
    *(f"plan_{k}_long" for k in _PLAN),
    *(f"plan_{k}_short" for k in _PLAN),
    "grade_long", "grade_short", "gate_long", "gate_short", "cross_accept",
    "cycle_dir", "cycle_bar", "reentries_used", "cand_dir", "cand_reentry", "cand_code", "already_open",
    "pending_dir", "signal", "signal_reentry",
    "trade_active", "trade_dir", "trade_entry_bar", "trade_entry", "trade_initial_stop", "trade_stop", "trade_risk",
    "trade_tp1", "trade_tp2", "trade_tp3", "trade_hit1", "trade_hit2", "trade_hit3", "trade_reentry",
    "trade_grade", "trade_origin", "trade_ambiguous",
    "exit_reason", "exit_price", "tp1_event", "tp2_event", "tp3_event", "sl_event", "exit_event", "stop_event",
    "cancel_event",
)

UINT8_KEYS = ("bull_factors", "bear_factors")
INT8_KEYS = ("htf_bias", "trend_dir", "regime", "plan_origin_long", "plan_origin_short", "grade_long", "grade_short",
             "gate_long", "gate_short", "cross_accept", "cycle_dir", "reentries_used", "cand_dir", "cand_code",
             "pending_dir", "signal", "trade_dir", "trade_grade", "trade_origin", "exit_reason")
BOOL_KEYS = ("has_volume", "volume_ready", "vwap_ready", "vol_above", "htf_ready", "warmed", "ready", "high_vol",
             "bull_cross", "bear_cross", "bull_resume", "bear_resume", "bull_momentum", "bear_momentum", "trending",
             "in_session", "session_allowed", "date_allowed", "plan_capped_long", "plan_valid_long",
             "plan_capped_short", "plan_valid_short", "cand_reentry", "already_open", "signal_reentry",
             "trade_active", "trade_hit1", "trade_hit2", "trade_hit3", "trade_reentry", "trade_ambiguous",
             "tp1_event", "tp2_event", "tp3_event", "sl_event", "exit_event", "stop_event", "cancel_event")
FLOAT_KEYS = tuple(k for k in KEYS if k not in UINT8_KEYS and k not in INT8_KEYS and k not in BOOL_KEYS)
DTYPES = {**{k: np.float64 for k in FLOAT_KEYS}, **{k: np.int8 for k in INT8_KEYS},
          **{k: np.uint8 for k in UINT8_KEYS}, **{k: np.bool_ for k in BOOL_KEYS}}

# the script's constants (L12-L25)
ADX_TREND = 20
ATR_MEAN_LEN = 42
VOLUME_MEAN_LEN = 20
VOLUME_SPIKE = 1.2
STRUCTURE_BUFFER = 0.2
STRUCTURE_CAP = 1.5
RSI_BAND = 25.0
FACTOR_COUNT = 8

START_DEFAULT = 1577836800          # L40: 2020-01-01 00:00 UTC, in seconds
END_DEFAULT = 4102444800            # L41: 2100-01-01 00:00 UTC

EXIT_NONE, EXIT_SL, EXIT_STEP, EXIT_TP3, EXIT_REVERSAL, EXIT_DATE_END = 0, 1, 2, 3, 4, 5
ORIGIN_ATR, ORIGIN_STRUCTURE, ORIGIN_CAPPED = 0, 1, 2
GRADES = ("A+", "A", "B", "C")

# L131-L138: per preset, the EMA lengths (fast, slow, trend), RSI and ATR lengths, minimum score / 10, stop x ATR
PRESETS: Dict[str, Tuple[int, int, int, int, int, int, float]] = {
    "Scalping": (5, 13, 34, 8, 10, 4, 0.8),
    "Aggressive": (8, 18, 50, 11, 12, 3, 1.2),
    "Default": (9, 21, 55, 13, 14, 5, 1.5),
    "Conservative": (12, 26, 89, 14, 14, 7, 2.0),
    "Swing": (13, 34, 89, 21, 20, 6, 2.5),
    "Crypto 24/7": (9, 21, 55, 14, 20, 5, 2.0),
}
PRESET_OPTIONS = ("Auto", "Conservative", "Default", "Aggressive", "Scalping", "Swing", "Crypto 24/7", "Custom")
SOURCE_OPTIONS = ("Close", "HL2", "HLC3", "OHLC4")
HTF_MODES = ("Off", "Soft score", "Hard filter")
VWAP_MODES = ("Auto", "On", "Off")
GRADE_FILTERS = ("All", "A+ and A", "A+ Only")
VOL_MODES = ("Off", "Skip Signals", "Widen SL")
EVIDENCE_MODELS = ("v2 decorrelated", "v1 legacy")
STRUCTURE_POLICIES = ("Cap and flag", "Skip entry")
SESSION_MODES = ("Off", "Info only", "Filter entries")


# ───────────────────────────── Pine values ─────────────────────────────

def is_na(x) -> bool:
    """``na(x)``: None (an int-valued na) or NaN."""
    return x is None or x != x


def pmax(a, b):
    """``math.max(a, b)``: na when either is na."""
    if is_na(a) or is_na(b):
        return NAN
    return a if a >= b else b


def pmin(a, b):
    """``math.min(a, b)``: na when either is na."""
    if is_na(a) or is_na(b):
        return NAN
    return a if a <= b else b


def pdiv(a, b):
    """Pine's ``a / b``: na when an operand is na or the divisor is 0."""
    if is_na(a) or is_na(b) or b == 0:
        return NAN
    return a / b


def pne(a, b) -> bool:
    """``a != b``: false when either is na (a comparison involving na is false)."""
    if is_na(a) or is_na(b):
        return False
    return a != b


# ───────────────────────────── Pine call sites (one object per call site, called once per bar) ─────────────────────

class Sma:
    """``ta.sma(x, n)``, the reference ``pine_sma``: for i = 0 (this bar) .. n - 1, ``sum + x[i] / n``; na while fewer
    than n values exist or any of the last n is na."""

    def __init__(self, n: int):
        self.n = n
        self.x: deque = deque(maxlen=n)

    def __call__(self, x: float) -> float:
        self.x.append(x)
        if len(self.x) < self.n:
            return NAN
        total = 0.0
        for i in range(self.n):
            v = self.x[-1 - i]
            if is_na(v):
                return NAN
            total = total + v / self.n
        return total


class Ema:
    """``ta.ema(x, n)``, alpha = 2 / (n + 1). ``seed="first"``: the reference ``pine_ema`` (the first non-na value
    starts it, then ``alpha * x + (1 - alpha) * prev``). ``seed="sma"``: na until n values exist, then their SMA, then
    the same update (the measured alternative, trap 22)."""

    def __init__(self, n: int, seed: str = "first"):
        if seed not in ("first", "sma"):
            raise ValueError(f"ema_seed: 'first' or 'sma', got {seed!r}")
        self.n = n
        self.alpha = 2 / (n + 1)
        self.seed = seed
        self.prev = NAN                                 # the call's value on the previous bar (sum[1])
        self.sma = Sma(n) if seed == "sma" else None

    def __call__(self, x: float) -> float:
        if self.seed == "first":
            v = x if is_na(self.prev) else self.alpha * x + (1 - self.alpha) * self.prev
        else:
            s = self.sma(x)
            v = s if is_na(self.prev) else self.alpha * x + (1 - self.alpha) * self.prev
        self.prev = v
        return v


class Rma:
    """``ta.rma(x, n)``, the reference ``pine_rma``: alpha = 1 / n; while the previous value is na, the ``ta.sma(x, n)``
    of the ternary's first branch (it runs only then, and it has seen every value until then); afterwards
    ``alpha * x + (1 - alpha) * prev``."""

    def __init__(self, n: int):
        self.alpha = 1 / n
        self.sma = Sma(n)
        self.prev = NAN

    def __call__(self, x: float) -> float:
        if is_na(self.prev):
            v = self.sma(x)
        else:
            v = self.alpha * x + (1 - self.alpha) * self.prev
        self.prev = v
        return v


class Atr:
    """``ta.atr(n)``, the reference ``pine_atr``: the true range is high - low on bar 0 (high[1] na), later
    max(max(high - low, abs(high - close[1])), abs(low - close[1])); its ``ta.rma``."""

    def __init__(self, n: int):
        self.rma = Rma(n)
        self.h1 = NAN
        self.c1 = NAN

    def __call__(self, high: float, low: float, close: float) -> float:
        if is_na(self.h1):
            tr = high - low
        else:
            tr = pmax(pmax(high - low, abs(high - self.c1)), abs(low - self.c1))
        self.h1, self.c1 = high, close
        return self.rma(tr)


class Rsi:
    """``ta.rsi(x, n)``: the RMA of max(x - x[1], 0) and of max(x[1] - x, 0) (na on bar 0, so the first value is on
    bar n); 100 when the loss average is 0, else 0 when the gain average is 0, else 100 - 100 / (1 + up / down)."""

    def __init__(self, n: int):
        self.up = Rma(n)
        self.down = Rma(n)
        self.prev = NAN

    def __call__(self, x: float) -> float:
        u = pmax(x - self.prev, 0.0)
        d = pmax(self.prev - x, 0.0)
        self.prev = x
        up = self.up(u)
        down = self.down(d)
        if down == 0:
            return 100.0
        if up == 0:
            return 0.0
        return 100 - 100 / (1 + up / down)


class Macd:
    """``ta.macd(x, fast, slow, signal)``: line = EMA(x, fast) - EMA(x, slow); signal = EMA(line, signal);
    hist = line - signal. Returns the histogram (the only output the script reads, L206)."""

    def __init__(self, fast: int = 12, slow: int = 26, signal: int = 9, seed: str = "first"):
        self.fast = Ema(fast, seed)
        self.slow = Ema(slow, seed)
        self.signal = Ema(signal, seed)

    def __call__(self, x: float) -> float:
        line = self.fast(x) - self.slow(x)
        return line - self.signal(line)


class Dmi:
    """``ta.dmi(di_len, adx_len)`` as TradingView's built-in DMI script (study 2's verified reading; trap 20). Returns
    (+DI, -DI, ADX). ``tr_handle_na``: the true range as ``ta.tr(true)`` (high - low on bar 0) instead of the script's
    ``ta.tr`` (na on bar 0); ``tie_to_plus``: an up move equal to the down move counts for +DM."""

    def __init__(self, di_len: int = 14, adx_len: int = 14, tr_handle_na: bool = False, tie_to_plus: bool = False):
        self.h1 = NAN                                   # high[1]
        self.l1 = NAN                                   # low[1]
        self.c1 = NAN                                   # close[1]
        self.tr_handle_na = bool(tr_handle_na)
        self.tie_to_plus = bool(tie_to_plus)
        self.trur = Rma(di_len)
        self.plus_rma = Rma(di_len)
        self.minus_rma = Rma(di_len)
        self.adx_rma = Rma(adx_len)
        self.plus_last = NAN                            # fixnan's memory
        self.minus_last = NAN

    def __call__(self, high: float, low: float, close: float) -> Tuple[float, float, float]:
        up = high - self.h1                             # the change of high: na on bar 0
        down = -(low - self.l1)                         # minus the change of low
        if is_na(up):
            plus_dm = NAN
        elif (up >= down if self.tie_to_plus else up > down) and up > 0:
            plus_dm = up
        else:
            plus_dm = 0.0
        if is_na(down):
            minus_dm = NAN
        elif down > up and down > 0:
            minus_dm = down
        else:
            minus_dm = 0.0
        if is_na(self.c1):
            tr = (high - low) if self.tr_handle_na else NAN
        else:
            tr = pmax(pmax(high - low, abs(high - self.c1)), abs(low - self.c1))
        self.h1, self.l1, self.c1 = high, low, close
        trur = self.trur(tr)
        plus = pdiv(100 * self.plus_rma(plus_dm), trur)
        if is_na(plus):                                 # fixnan
            plus = self.plus_last
        else:
            self.plus_last = plus
        minus = pdiv(100 * self.minus_rma(minus_dm), trur)
        if is_na(minus):
            minus = self.minus_last
        else:
            self.minus_last = minus
        s = plus + minus
        adx = 100 * self.adx_rma(pdiv(abs(plus - minus), 1 if s == 0 else s))
        return plus, minus, adx


class Extreme:
    """``ta.highest(x, n)`` (``mode="max"``) / ``ta.lowest(x, n)`` (``mode="min"``) at one call site that runs on
    every bar: the max / min of the last n values, na while fewer than n bars exist (bar_index < n - 1). ``prev`` is
    the call's value on the previous bar (``[1]``)."""

    def __init__(self, n: int, mode: str):
        if mode not in ("max", "min"):
            raise ValueError(mode)
        self.n = n
        self.mode = mode
        self.x: deque = deque(maxlen=n)
        self.prev = NAN
        self.last = NAN

    def __call__(self, x: float) -> float:
        self.x.append(x)
        self.prev = self.last
        if len(self.x) < self.n:
            r = NAN
        else:
            r = self.x[0]
            for v in self.x:
                if is_na(v):
                    r = NAN
                    break
                if (v > r) if self.mode == "max" else (v < r):
                    r = v
        self.last = r
        return r


class Vwap:
    """``ta.vwap(src)`` with an explicit anchor flag per bar (reading 4): on an anchor bar (and on the first bar
    given) the sums restart with this bar's src * volume and volume; otherwise this bar's terms are added; the value
    is sum(src * volume) / sum(volume), na when the volume sum is 0 or na."""

    def __init__(self):
        self.sv = NAN
        self.vol = NAN
        self.started = False

    def __call__(self, src: float, volume: float, anchor: bool) -> float:
        if anchor or not self.started:
            self.sv = src * volume
            self.vol = volume
            self.started = True
        else:
            self.sv = self.sv + src * volume
            self.vol = self.vol + volume
        return pdiv(self.sv, self.vol)


# ───────────────────────────── the script's user functions and profiles ─────────────────────────────

def preset_of(preset: str, tf_seconds: float) -> str:
    """L129-L130: the Auto preset by the chart's seconds; any other input is the preset itself."""
    if preset not in PRESET_OPTIONS:
        raise ValueError(f"preset: one of {PRESET_OPTIONS}, got {preset!r}")
    if preset != "Auto":
        return preset
    if tf_seconds <= 300:
        return "Scalping"
    if tf_seconds <= 3600:
        return "Default"
    if tf_seconds < 14400:
        return "Conservative"
    return "Swing"


def profile(preset: str, ema_fast=9, ema_slow=21, ema_trend=55, rsi_len=13, atr_len=14, min_score=5,
            sl_mult=1.5) -> Tuple[int, int, int, int, int, int, float]:
    """L131-L138: (fast, slow, trend, rsi, atr, minimum score / 10, stop x ATR) of a resolved preset; "Custom" (the
    switch's default branch) takes the Custom inputs."""
    if preset in PRESETS:
        return PRESETS[preset]
    if preset != "Custom":
        raise ValueError(f"preset: {preset!r}")
    return (_int(ema_fast, "ema_fast"), _int(ema_slow, "ema_slow"), _int(ema_trend, "ema_trend"),
            _int(rsi_len, "rsi_len"), _int(atr_len, "atr_len"), _int(min_score, "min_score", minimum=0),
            float(sl_mult))


def rsi_band_of(rsi_len: int) -> float:
    """L233: how far the RSI extremes lie from 50: 25 * sqrt(14 / length), kept within 15 .. 35."""
    return min(35.0, max(15.0, RSI_BAND * math.sqrt(14.0 / rsi_len)))


def required_ratio_of(min_score: float, hide_c: bool, grade_filter: str) -> float:
    """L279: max(min score / 10, max(0.5 if Hide C, 0.8 for "A+ Only" / 0.65 for "A+ and A" / 0))."""
    g = 0.8 if grade_filter == "A+ Only" else (0.65 if grade_filter == "A+ and A" else 0.0)
    return max(min_score / 10.0, max(0.5 if hide_c else 0.0, g))


def grade_of(ratio: float) -> int:
    """L173: the grade index of an evidence ratio: 0 A+ (>= 0.8), 1 A (>= 0.65), 2 B (>= 0.5), 3 C."""
    if ratio >= 0.8:
        return 0
    if ratio >= 0.65:
        return 1
    if ratio >= 0.5:
        return 2
    return 3


class TickPrices:
    """``tick_math="ticks"`` (traps 13, 14): a model price is an int number of ticks (None is na). ``data`` reads a
    bar price (a tick multiple) as its tick, ``rtm`` is ``math.round_to_mintick`` (the nearest tick, ties up: floor of
    x / tick + 0.5), ``fl`` the float value (the double nearest to the decimal k * m / 10^d of a tick m / 10^d),
    ``round_down`` / ``round_up`` the script's helpers (L186-L187). ``step`` is 0.1 tick in these units (L625)."""

    def __init__(self, tick: float):
        self.tick = tick
        # the tick's exact decimal m / 10^d (0.001 = 1 / 10^3, 0.25 = 25 / 10^2, 0.3 = 3 / 10^1): the float of k ticks
        # is the decimal k * m / 10^d as its nearest float64, one correctly rounded int / int division (``fl``)
        self.m = self.p10 = None
        for d in range(13):
            q = tick * 10 ** d
            if round(q) >= 1 and abs(q - round(q)) <= 1e-9 * round(q):
                self.m, self.p10 = int(round(q)), 10 ** d
                break
        if self.m is None:
            raise ValueError(f"mintick: {tick!r} is not a decimal tick (tick_math='ticks')")
        self.step = 0.1
        self.na = None

    def data(self, x: float) -> int:
        return int(math.floor(x / self.tick + 0.5))

    def rtm(self, x: float) -> Optional[int]:
        if is_na(x):
            return None
        return int(math.floor(x / self.tick + 0.5))

    def fl(self, k: Optional[int]) -> float:
        if k is None:
            return NAN
        return (k * self.m) / self.p10

    def round_down(self, x: float) -> Optional[int]:
        if is_na(x):
            return None
        return self.rtm(math.floor(x / self.tick + 1e-8) * self.tick)

    def round_up(self, x: float) -> Optional[int]:
        if is_na(x):
            return None
        return self.rtm(math.ceil(x / self.tick - 1e-8) * self.tick)


class FloatPrices:
    """``tick_math="float"``: the same interface on raw float64 prices (NaN is na); ``rtm(x)`` = floor(x / tick + 0.5)
    * tick; comparisons on raw floats; ``step`` = 0.1 tick."""

    def __init__(self, tick: float):
        self.tick = tick
        self.step = tick * 0.1
        self.na = NAN

    def data(self, x: float) -> float:
        return x

    def rtm(self, x: float) -> float:
        if is_na(x):
            return NAN
        return math.floor(x / self.tick + 0.5) * self.tick

    def fl(self, p: float) -> float:
        return p

    def round_down(self, x: float) -> float:
        if is_na(x):
            return NAN
        return self.rtm(math.floor(x / self.tick + 1e-8) * self.tick)

    def round_up(self, x: float) -> float:
        if is_na(x):
            return NAN
        return self.rtm(math.ceil(x / self.tick - 1e-8) * self.tick)


def make_plan(d: int, close: float, atr: float, swing_low: float, swing_high: float, sl_mult: float,
              stop_multiplier: float, structure: bool, cap_floor_atr: float, tp_mults: Sequence[float],
              min_risk_ticks: float, positive_only: bool, px) -> dict:
    """``makePlan(d)`` (L283-L300) for side d (+1 long, -1 short), in the written order. ``px`` is a ``TickPrices`` or
    ``FloatPrices``; the returned prices ``e``, ``stop``, ``p1``-``p3`` are in its representation, ``risk`` is a float,
    ``origin`` one of ``ORIGIN_*`` (-1 when the stop is na)."""
    tick = px.tick
    e = px.rtm(close)                                                       # L284
    e_f = px.fl(e)
    atr_distance = atr * sl_mult * stop_multiplier                          # L285
    atr_stop = e_f - d * atr_distance                                       # L286
    if d == 1:                                                              # L287
        struct_stop = swing_low - atr * STRUCTURE_BUFFER
    else:
        struct_stop = swing_high + atr * STRUCTURE_BUFFER
    if structure:                                                           # L289: the wider of the two stops
        raw_stop = pmin(atr_stop, struct_stop) if d == 1 else pmax(atr_stop, struct_stop)
    else:
        raw_stop = atr_stop
    cap_distance = pmax(atr_distance * STRUCTURE_CAP, atr * cap_floor_atr)  # L290
    capped = bool(structure) and abs(e_f - raw_stop) > cap_distance         # L291 (na: false)
    bounded = e_f - d * cap_distance if capped else raw_stop                # L292
    stop = px.round_down(bounded) if d == 1 else px.round_up(bounded)       # L293
    stop_f = px.fl(stop)
    risk = abs(e_f - stop_f)                                                # L294
    p1 = px.rtm(e_f + d * risk * tp_mults[0])                               # L295
    p2 = px.rtm(e_f + d * risk * tp_mults[1])                               # L296
    p3 = px.rtm(e_f + d * risk * tp_mults[2])                               # L297
    valid = (not is_na(risk)                                                # L298
             and risk >= min_risk_ticks * tick - tick * 1e-6
             and d * (e - stop) > 0
             and d * (p1 - e) > 0
             and d * (p2 - p1) > 0
             and d * (p3 - p2) > 0
             and (not positive_only or min(min(e, stop), min(p1, min(p2, p3))) > 0))
    if is_na(stop):                                                         # L299 (na: reading 9)
        origin = -1
    elif not structure:
        origin = ORIGIN_ATR
    elif capped:
        origin = ORIGIN_CAPPED
    elif pne(raw_stop, atr_stop):
        origin = ORIGIN_STRUCTURE
    else:
        origin = ORIGIN_ATR
    return {"e": e, "stop": stop, "risk": risk, "p1": p1, "p2": p2, "p3": p3, "capped": bool(capped),
            "valid": bool(valid), "origin": origin, "atr_stop": atr_stop, "struct_stop": struct_stop,
            "raw_stop": raw_stop, "cap_distance": cap_distance, "bounded": bounded}


def gate_code(d: int, *, ready: bool, date_allowed: bool, session_allowed: bool, vol_mode: str, high_vol: bool,
              momentum: bool, rsi: float, rsi_upper: float, rsi_lower: float, htf_enabled: bool, htf_mode: str,
              htf_bias: int, evidence: float, required_ratio: float, score_max: float, plan_valid: bool,
              structure_policy: str, capped: bool, max_extension: float, close: float, ema_fast: float, atr: float,
              score_eps: float = 1e-9) -> int:
    """The script's ``gate`` (L474-L501) for side d, with the plan's validity and cap flag: the first failing test
    gives the code (spec 6.3), 0 when all pass."""
    if not ready:
        return 1
    if not date_allowed:
        return 2
    if not session_allowed:
        return 3
    if vol_mode == "Skip Signals" and high_vol:
        return 4
    if not momentum:
        return 5
    if (rsi >= rsi_upper) if d == 1 else (rsi <= rsi_lower):
        return 6
    if htf_enabled and htf_mode == "Hard filter" and htf_bias != d:
        return 7
    if evidence + score_eps < required_ratio * score_max:
        return 8
    if not plan_valid:
        return 9
    if structure_policy == "Skip entry" and capped:
        return 10
    if max_extension > 0 and abs(close - ema_fast) / atr > max_extension:
        return 11
    return 0


# ───────────────────────────── inputs, times, sessions ─────────────────────────────

def _int(x, name: str, minimum: int = 1) -> int:
    if isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: an integer is expected, got {x!r}")
    f = float(x)
    if not (f == math.floor(f) and f >= minimum):
        raise ValueError(f"{name}: an integer >= {minimum} is expected, got {x!r}")
    return int(f)


def _choice(x, options: Sequence[str], name: str) -> str:
    if x not in options:
        raise ValueError(f"{name}: one of {tuple(options)}, got {x!r}")
    return x


def parse_time(x, name: str = "time") -> int:
    """An instant as UTC epoch seconds: an int / float (seconds), an ISO string or a datetime (UTC when naive), or a
    ``numpy.datetime64``."""
    if isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: a time is expected, got {x!r}")
    if isinstance(x, np.datetime64):
        return int(x.astype("datetime64[s]").astype(np.int64))
    if isinstance(x, datetime):
        d = x if x.tzinfo is not None else x.replace(tzinfo=timezone.utc)
        return int(d.timestamp())
    if isinstance(x, (int, float, np.integer, np.floating)):
        if not math.isfinite(float(x)):
            raise ValueError(f"{name}: a finite time is expected, got {x!r}")
        return int(x)
    if isinstance(x, str):
        return parse_time(datetime.fromisoformat(x.strip()), name)
    raise ValueError(f"{name}: epoch seconds, an ISO string or a datetime, got {x!r}")


def parse_tf_seconds(x, name: str = "timeframe") -> int:
    """A timeframe in seconds: an int, or a name: "M5" / "M15" (minutes, the study's names), digits = minutes (Pine's
    "60", "240"), "<n>S", "<n>H" ("1H", "4H"), "<n>D" / "D", "<n>W" / "W", "<n>M" / "M" (a month is 2,628,003 s, as
    ``timeframe.in_seconds``)."""
    if isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: a timeframe is expected, got {x!r}")
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        if math.isfinite(float(x)) and float(x) == math.floor(float(x)):
            return int(x)
        raise ValueError(f"{name}: a whole number of seconds is expected, got {x!r}")
    if not isinstance(x, str):
        raise ValueError(f"{name}: a timeframe is expected, got {x!r}")
    s = x.strip().upper()
    m = re.fullmatch(r"M(\d+)", s)
    if m:
        return int(m.group(1)) * 60
    m = re.fullmatch(r"(\d*)([SHDWM]?)", s)
    if not m or (m.group(1) == "" and m.group(2) == ""):
        raise ValueError(f"{name}: not a timeframe: {x!r}")
    k = int(m.group(1)) if m.group(1) else 1
    unit = {"": 60, "S": 1, "H": 3600, "D": 86400, "W": 604800, "M": 2628003}[m.group(2)]
    return k * unit


def session_checker(hours: str, days: str, tz: str) -> Callable[[int], bool]:
    """L302-L304 (reading 11): a function of a bar's open time (UTC s) that says whether the bar is in the session
    ``hours:days`` of timezone ``tz``. The script's checks (L159-L162) are applied: days made of the digits 1-7 and
    hours starting with HHMM; the spec must be HHMM-HHMM."""
    if not isinstance(days, str) or not re.fullmatch(r"[1-7]+", days):
        raise ValueError("Session days: only the digits 1 to 7 (Sunday .. Saturday) may appear")  # L159-L160
    if not isinstance(hours, str) or not re.match(r"\d{4}", hours):
        raise ValueError("Session hours: the spec has to begin with HHMM, such as 0930-1600")    # L161-L162
    m = re.fullmatch(r"(\d\d)(\d\d)-(\d\d)(\d\d)", hours)
    if not m:
        raise ValueError(f"session_hours: HHMM-HHMM is expected, got {hours!r}")
    sh, sm, eh, em = (int(g) for g in m.groups())
    if not (sh < 24 and eh < 24 and sm < 60 and em < 60):
        raise ValueError(f"session_hours: not a valid time range, got {hours!r}")
    start, end = sh * 60 + sm, eh * 60 + em
    allowed = {int(ch) for ch in days}
    if start == end and allowed == set(range(1, 8)):
        return lambda t_open: True                                          # "0000-0000" on every day: always
    if tz in ("Etc/UTC", "UTC", "Etc/GMT", "GMT"):
        zone = timezone.utc
    else:
        from zoneinfo import ZoneInfo
        zone = ZoneInfo(tz)

    def inside(t_open: int) -> bool:
        local = datetime.fromtimestamp(int(t_open), zone)
        weekday = (local.weekday() + 1) % 7 + 1                             # Pine: 1 = Sunday .. 7 = Saturday
        minute = local.hour * 60 + local.minute
        if start == end:                                                    # 24 hours from the start time: for
            if start != 0 and minute >= start:                              # 0000-0000 the calendar day, else it
                return weekday % 7 + 1 in allowed                           # wraps over midnight and its evening
            return weekday in allowed                                       # part is the next day's (as below)
        if start < end:
            return weekday in allowed and start <= minute < end
        if minute >= start:                                                 # an overnight session's evening part:
            return weekday % 7 + 1 in allowed                               # the next day's session
        return minute < end and weekday in allowed

    return inside


def _prices(arrays, names) -> List[List[float]]:
    out = []
    n = None
    for name, x in zip(names, arrays):
        a = np.asarray(x, dtype=np.float64)
        if a.ndim != 1:
            raise ValueError(f"{name}: a 1-D array is expected, got shape {a.shape}")
        if n is None:
            n = a.size
        elif a.size != n:
            raise ValueError(f"{name}: {a.size} values, expected {n} (equal lengths)")
        if not np.all(np.isfinite(a)):
            raise ValueError(f"{name}: every value must be finite (Pine's handling of an na bar is not ported)")
        out.append(a.tolist())
    return out


def _times(x, n: int, name: str) -> List[int]:
    a = np.asarray(x)
    if a.ndim != 1 or a.size != n:
        raise ValueError(f"{name}: {n} times expected")
    if a.dtype.kind == "M":
        a = a.astype("datetime64[s]").astype(np.int64)
    if a.size and not np.all(np.isfinite(a.astype(np.float64))):
        raise ValueError(f"{name}: finite times expected")
    return [int(v) for v in a.tolist()]


def _field(obj, key: str):
    if isinstance(obj, dict):
        return obj[key]
    return getattr(obj, key)


# ───────────────────────────── the higher timeframe (L218): the security context ─────────────────────────────

def _security(htf_bars, source: str, fast_len: int, slow_len: int, ema_seed: str):
    """The expression of L218 evaluated on the higher bars, one loop over them: the EMA fast / slow of the source on
    each higher bar (its own call sites), with the higher bars' close times. Returns (fast, slow, tc) lists."""
    ho, hh, hl, hc = _prices([_field(htf_bars, k) for k in ("o", "h", "l", "c")], ("htf o", "htf h", "htf l", "htf c"))
    m = len(hc)
    htc = _times(_field(htf_bars, "tc"), m, "htf tc")
    hto = _times(_field(htf_bars, "t"), m, "htf t")
    if any(b <= a for a, b in zip(hto, hto[1:])):
        raise ValueError("htf t: strictly increasing open times expected")
    ef, es = Ema(fast_len, ema_seed), Ema(slow_len, ema_seed)
    fast: List[float] = []
    slow: List[float] = []
    for j in range(m):
        src = _source(source, ho[j], hh[j], hl[j], hc[j])
        fast.append(ef(src))
        slow.append(es(src))
    return fast, slow, htc


def _source(choice: str, o: float, h: float, l: float, c: float) -> float:
    """L199: the price source of the EMAs, the RSI and the MACD (hl2, hlc3, ohlc4 in Pine's order of addition)."""
    if choice == "HL2":
        return (h + l) / 2
    if choice == "HLC3":
        return (h + l + c) / 3
    if choice == "OHLC4":
        return (o + h + l + c) / 4
    return c


# ───────────────────────────── the script ─────────────────────────────

def ps(o, h, l, c, v=None, *, t=None, tc=None, tf_seconds=None, mintick=None, htf_bars=None,
       source="Close", preset="Auto", htf_mode="Soft score", htf="", vwap_mode="Auto", warmup_mult=3,
       start=START_DEFAULT, end=END_DEFAULT, ema_fast=9, ema_slow=21, ema_trend=55, rsi_len=13, min_score=5,
       atr_len=14, sl_mult=1.5, grade_filter="All", hide_c=True, vol_mode="Skip Signals", vol_threshold=1.3,
       vol_widen=1.5, evidence_model="v2 decorrelated", max_reentries=1, confirm_window=0, max_extension=0.0,
       tp1_mult=1.0, tp2_mult=2.0, tp3_mult=3.0, tp1_pct=0.0, tp2_pct=0.0, trail=True, full_tp3=True,
       structure=True, swing_lookback=10, cap_floor_atr=2.0, structure_policy="Cap and flag", min_risk_ticks=2,
       positive_only=True, session_mode="Info only", session_hours="0000-0000", session_days="1234567",
       session_tz="Etc/UTC",
       ema_seed="first", dmi_tr0="na", dmi_tie="zero", htf_align="open", vwap_anchor=None, tick_math="ticks",
       rsi_band=None, score_eps=1e-9, engine=True, first_bar_index=0) -> Dict[str, np.ndarray]:
    """Precision Sniper on the bars (o, h, l, c, v), oldest first: the contract of the module docstring, a dict with
    the keys ``KEYS``, every array of len(bars). Each statement cites the line it transcribes."""
    O, H, L, C = _prices((o, h, l, c), ("o", "h", "l", "c"))
    n = len(C)
    if v is None:
        V = None                                                            # Pine: volume is na on every bar
    else:
        V = _prices((v,), ("v",))[0]
        if len(V) != n:
            raise ValueError(f"v: {len(V)} values, expected {n}")
    if t is None:
        raise ValueError("t: the bars' open times are required (the date window, the VWAP anchor, the session)")
    T = _times(t, n, "t")
    if any(b <= a for a, b in zip(T, T[1:])):
        raise ValueError("t: strictly increasing open times expected")
    if tf_seconds is None:
        raise ValueError("tf_seconds: the chart timeframe in seconds is required (L129)")
    tf_s = float(parse_tf_seconds(tf_seconds, "tf_seconds"))
    if not math.isfinite(tf_s) or tf_s <= 0:                                # L147-L148
        raise ValueError("the timeframe must be a positive number of seconds (a time-based chart)")
    TC = [x + int(tf_s) for x in T] if tc is None else _times(tc, n, "tc")
    if mintick is None:
        raise ValueError("mintick: syminfo.mintick is required")
    tick = float(mintick)
    if not (math.isfinite(tick) and tick > 0) or tick * 1e9 < 10:            # L143-L144
        raise ValueError("mintick: ticks below 1e-8 are not supported")

    # inputs (L34-L82) and the resolved profile (L129-L139)
    source_choice = _choice(source, SOURCE_OPTIONS, "source")
    htf_mode = _choice(htf_mode, HTF_MODES, "htf_mode")
    vwap_mode = _choice(vwap_mode, VWAP_MODES, "vwap_mode")
    grade_filter = _choice(grade_filter, GRADE_FILTERS, "grade_filter")
    vol_mode = _choice(vol_mode, VOL_MODES, "vol_mode")
    evidence_model = _choice(evidence_model, EVIDENCE_MODELS, "evidence_model")
    structure_policy = _choice(structure_policy, STRUCTURE_POLICIES, "structure_policy")
    session_mode = _choice(session_mode, SESSION_MODES, "session_mode")
    ema_seed = _choice(ema_seed, ("first", "sma"), "ema_seed")
    dmi_tr0 = _choice(dmi_tr0, ("na", "hl"), "dmi_tr0")
    dmi_tie = _choice(dmi_tie, ("zero", "plus"), "dmi_tie")
    htf_align = _choice(htf_align, ("open", "close"), "htf_align")
    tick_math = _choice(tick_math, ("ticks", "float"), "tick_math")
    warmup_mult = _int(warmup_mult, "warmup_mult")
    max_reentries = _int(max_reentries, "max_reentries", minimum=0)
    confirm_window = _int(confirm_window, "confirm_window", minimum=0)
    swing_lookback = _int(swing_lookback, "swing_lookback")
    first_bar_index = _int(first_bar_index, "first_bar_index", minimum=0)
    vol_threshold, vol_widen, max_extension = float(vol_threshold), float(vol_widen), float(max_extension)
    tp_mults = (float(tp1_mult), float(tp2_mult), float(tp3_mult))
    cap_floor_atr, min_risk_ticks, score_eps = float(cap_floor_atr), float(min_risk_ticks), float(score_eps)
    structure, trail, full_tp3, positive_only = bool(structure), bool(trail), bool(full_tp3), bool(positive_only)
    preset_name = preset_of(preset, tf_s)                                   # L130
    fast_len, slow_len, trend_len, rsi_n, atr_n, score_min, stop_mult = profile(
        preset_name, ema_fast, ema_slow, ema_trend, rsi_len, atr_len, min_score, sl_mult)      # L131-L138
    htf_set = not (htf is None or htf == "")
    htf_enabled = htf_mode != "Off" and htf_set                             # L139
    start_s, end_s = parse_time(start, "start"), parse_time(end, "end")
    if not (fast_len < slow_len and slow_len < trend_len):                  # L149-L150
        raise ValueError("the EMA lengths must rise (Fast < Slow < Trend)")
    if not (tp_mults[0] < tp_mults[1] and tp_mults[1] < tp_mults[2]):       # L151-L152
        raise ValueError("the target multiples must rise (TP1 < TP2 < TP3)")
    if float(tp1_pct) + float(tp2_pct) >= 100:                              # L153-L154
        raise ValueError("the TP1 and TP2 partial closes must add up to less than 100%")
    if start_s >= end_s:                                                    # L155-L156
        raise ValueError("the date window is empty: start has to precede end")
    htf_series = None
    if htf_enabled:
        if parse_tf_seconds(htf, "htf") <= tf_s:                            # L157-L158
            raise ValueError("an HTF that is on must be a strictly higher timeframe; empty or Off turns it off")
        if htf_bars is None:
            raise ValueError("htf_bars: the higher timeframe's bars are required when htf is set")
        htf_series = _security(htf_bars, source_choice, fast_len, slow_len, ema_seed)
    in_session_of = session_checker(session_hours, session_days, session_tz)    # L159-L162, L302-L304
    if vwap_anchor is not None:
        anchors = np.asarray(vwap_anchor)
        if anchors.ndim != 1 or anchors.size != n or anchors.dtype != np.bool_:
            raise ValueError(f"vwap_anchor: a bool array of {n} values expected")
        anchors = anchors.tolist()
    else:
        anchors = [i == 0 or T[i] // 86400 != T[i - 1] // 86400 for i in range(n)]
    px = TickPrices(tick) if tick_math == "ticks" else FloatPrices(tick)
    if tick_math == "ticks":
        for name, arr in (("o", O), ("h", H), ("l", L), ("c", C)):
            for x in arr:
                q = x / tick
                if abs(q - math.floor(q + 0.5)) > 1e-6:
                    raise ValueError(f"{name}: {x!r} is not a multiple of the tick {tick!r} (tick_math='ticks')")

    intraday = tf_s < 86400                                                 # timeframe.isintraday
    vwap_enabled = intraday and (vwap_mode == "On" or (vwap_mode == "Auto" and preset_name != "Crypto 24/7"))  # L214
    warmup_bars = max(trend_len * warmup_mult, atr_n + ATR_MEAN_LEN)        # L220
    band = rsi_band_of(rsi_n) if rsi_band is None else float(rsi_band)      # L233
    rsi_upper = 50 + band                                                   # L234
    rsi_lower = 50 - band                                                   # L235
    legacy = evidence_model == "v1 legacy"                                  # L245
    required_ratio = required_ratio_of(score_min, bool(hide_c), grade_filter)   # L279
    soft_htf = htf_enabled and htf_mode == "Soft score"

    # the call sites (L200-L210, L248-L249, L280-L281)
    s_ema_fast, s_ema_slow, s_ema_trend = Ema(fast_len, ema_seed), Ema(slow_len, ema_seed), Ema(trend_len, ema_seed)
    s_atr = Atr(atr_n)
    s_atr_mean = Sma(ATR_MEAN_LEN)
    s_rsi = Rsi(rsi_n)
    s_macd = Macd(12, 26, 9, ema_seed)
    s_dmi = Dmi(14, 14, tr_handle_na=dmi_tr0 == "hl", tie_to_plus=dmi_tie == "plus")
    s_vol_sma = Sma(VOLUME_MEAN_LEN)
    s_vwap = Vwap()
    s_prior_high, s_prior_low = Extreme(swing_lookback, "max"), Extreme(swing_lookback, "min")
    s_swing_low, s_swing_high = Extreme(swing_lookback + 1, "min"), Extreme(swing_lookback + 1, "max")
    # the security call on the chart's own timeframe when the HTF is off (L218): the previous bar's EMAs
    s_sec_fast, s_sec_slow = Ema(fast_len, ema_seed), Ema(slow_len, ema_seed)
    sec_prev = (NAN, NAN, None)                                             # prior bar: fast EMA, slow EMA, bar index
    htf_j = -1                                                              # the last higher bar read

    # var state (L211, L410, L419-L426): the Trade object's fields (L333-L368; Trade.new() defaults), the cycle,
    # the candidate
    has_volume = False
    tr_active, tr_dir = False, 0
    tr_entry_bar: Optional[int] = None
    tr_entry = tr_initial_stop = tr_stop = px.na
    tr_risk = NAN
    tr_tp1 = tr_tp2 = tr_tp3 = px.na
    tr_hit1 = tr_hit2 = tr_hit3 = False
    tr_reentry, tr_grade, tr_origin, tr_ambiguous = False, -1, -1, False
    cycle_dir = 0
    cycle_bar: Optional[int] = None
    reentries_used = 0
    pending_reentry = False
    pending_dir = 0
    pending_bar: Optional[int] = None

    # the history of the series read with [k]
    ema_fast_1 = ema_slow_1 = close_1 = NAN
    trend_hist: deque = deque(maxlen=fast_len + 1)
    hist_1 = NAN
    vol_sma_1 = NAN

    rec: Dict[str, list] = {k: [] for k in KEYS}
    for i in range(n):
        bar_index = first_bar_index + i
        open_, high, low, close = O[i], H[i], L[i], C[i]
        volume = NAN if V is None else V[i]
        time_, time_close = T[i], TC[i]

        src = _source(source_choice, open_, high, low, close)               # L199
        e_fast = s_ema_fast(src)                                            # L200
        e_slow = s_ema_slow(src)                                            # L201
        e_trend = s_ema_trend(src)                                          # L202
        atr = s_atr(high, low, close)                                       # L203
        atr_mean = s_atr_mean(atr)                                          # L204
        rsi = s_rsi(src)                                                    # L205
        hist = s_macd(src)                                                  # L206
        di_plus, di_minus, adx = s_dmi(high, low, close)                    # L207
        vol_sma = s_vol_sma(volume)                                         # L209: the call runs on every bar ...
        vol_mean = vol_sma_1                                                # ... and [1] is its previous value
        vol_sma_1 = vol_sma
        hlc3 = (high + low + close) / 3
        vwap = s_vwap(hlc3, volume, bool(anchors[i]))                       # L210
        if not is_na(volume) and volume > 0:                                # L212-L213 (confirmed bars)
            has_volume = True
        volume_ready = (not has_volume) or (not is_na(volume) and volume >= 0 and not is_na(vol_mean)
                                            and vol_mean > 0)               # L215
        vwap_ready = (not (vwap_enabled and has_volume)) or not is_na(vwap)     # L216
        vol_above = has_volume and volume_ready and volume > vol_mean * VOLUME_SPIKE   # L217

        # L218: the security call reads the previous bar's fast and slow EMA, close time and warm-up test, look-ahead on
        sec_fast_now, sec_slow_now = s_sec_fast(src), s_sec_slow(src)
        if htf_series is None:                                              # the chart's own timeframe
            htf_fast, htf_slow, prev_index = sec_prev
            htf_ready = prev_index is not None and prev_index >= slow_len * warmup_mult
            sec_prev = (sec_fast_now, sec_slow_now, bar_index)
        else:
            h_fast, h_slow, h_tc = htf_series
            limit = time_ if htf_align == "open" else time_close
            while htf_j + 1 < len(h_tc) and h_tc[htf_j + 1] <= limit:
                htf_j += 1
            if htf_j >= 0:
                htf_fast, htf_slow = h_fast[htf_j], h_slow[htf_j]
                htf_ready = htf_j >= slow_len * warmup_mult
            else:
                htf_fast, htf_slow, htf_ready = NAN, NAN, False
        if htf_enabled and htf_ready:                                       # L219
            htf_bias = 1 if htf_fast > htf_slow else (-1 if htf_fast < htf_slow else 0)
        else:
            htf_bias = 0

        warmed = bar_index >= warmup_bars                                   # L221
        ready = (warmed and not is_na(atr) and atr > 0 and not is_na(atr_mean) and atr_mean > 0
                 and not is_na(rsi) and not is_na(hist_1) and not is_na(adx) and volume_ready and vwap_ready
                 and (not htf_enabled or (htf_ready and not is_na(htf_fast) and not is_na(htf_slow))))   # L222
        vol_ratio = atr / atr_mean if atr_mean > 0 else NAN                 # L223
        high_vol = not is_na(vol_ratio) and vol_ratio > vol_threshold      # L224
        stop_multiplier = vol_widen if (vol_mode == "Widen SL" and high_vol) else 1   # L226
        bull_cross = e_fast > e_slow and ema_fast_1 <= ema_slow_1           # L227: ta.crossover
        bear_cross = e_fast < e_slow and ema_fast_1 >= ema_slow_1           # L228: ta.crossunder
        bull_resume = (close > e_fast and close_1 <= ema_fast_1) and e_fast > e_slow      # L230
        bear_resume = (close < e_fast and close_1 >= ema_fast_1) and e_fast < e_slow      # L231
        bull_momentum = close > e_fast and close > e_slow                   # L237
        bear_momentum = close < e_fast and close < e_slow                   # L238
        if e_fast > e_slow and close > e_trend:                             # L239
            trend_dir = 1
        elif e_fast < e_slow and close < e_trend:
            trend_dir = -1
        else:
            trend_dir = 0
        trending = adx >= ADX_TREND                                         # L240
        regime = 0 if not trending else (1 if trend_dir != 0 else 2)        # L241
        score_max = (5 + (1 if has_volume else 0) + (1 if (vwap_enabled and has_volume) else 0)
                     + (1.5 if soft_htf else 0))                           # L243
        trend_hist.append(e_trend)
        trend_k = trend_hist[0] if len(trend_hist) == fast_len + 1 else NAN     # ema_trend fast-length bars back
        trend_slope = e_trend - trend_k                                     # L246
        hist_delta = hist - hist_1                                          # L247
        s_prior_high(high)                                                  # L248: the call on every bar ...
        prior_high = s_prior_high.prev                                      # ... [1]
        s_prior_low(low)                                                    # L249
        prior_low = s_prior_low.prev

        def factor_on(d: int, k: int) -> bool:                              # L261-L271
            if k == 0:
                return d * (close - e_trend) > 0
            if k == 1:
                if legacy:
                    return (rsi > 50 and rsi < rsi_upper) if d == 1 else (rsi < 50 and rsi > rsi_lower)
                return d * trend_slope > 0
            if k == 2:
                if legacy:
                    return d * hist > 0
                return (close > prior_high) if d == 1 else (close < prior_low)
            if k == 3:
                return d * hist_delta > 0
            if k == 4:
                return trending and d * (di_plus - di_minus) > 0
            if k == 5:
                return vol_above
            if k == 6:
                return vwap_enabled and has_volume and d * (close - vwap) > 0
            if k == 7:
                return soft_htf and htf_bias == d
            return False

        def evidence_of(d: int) -> Tuple[float, int]:                       # L272-L276 (and the factor bits)
            total, bits = 0.0, 0
            for k in range(FACTOR_COUNT):
                on = factor_on(d, k)
                total += (1.5 if k == 7 else 1.0) if on else 0.0
                bits |= (1 << k) if on else 0
            return total, bits

        bull_score, bull_bits = evidence_of(1)                              # L277
        bear_score, bear_bits = evidence_of(-1)                             # L278
        swing_low = s_swing_low(low)                                        # L280
        swing_high = s_swing_high(high)                                     # L281
        in_session = bool(in_session_of(time_))                             # L304
        session_allowed = session_mode != "Filter entries" or in_session    # L305
        date_allowed = time_ >= start_s and time_close < end_s              # L306

        # makePlan and gate of both sides (pure functions of the bar's series; L283-L300, L474-L501)
        plans = {}
        gates = {}
        for d in (1, -1):
            pl = make_plan(d, close, atr, swing_low, swing_high, stop_mult, stop_multiplier, structure,
                           cap_floor_atr, tp_mults, min_risk_ticks, positive_only, px)
            plans[d] = pl
            gates[d] = gate_code(d, ready=ready, date_allowed=date_allowed, session_allowed=session_allowed,
                                 vol_mode=vol_mode, high_vol=high_vol,
                                 momentum=bull_momentum if d == 1 else bear_momentum, rsi=rsi, rsi_upper=rsi_upper,
                                 rsi_lower=rsi_lower, htf_enabled=htf_enabled, htf_mode=htf_mode, htf_bias=htf_bias,
                                 evidence=bull_score if d == 1 else bear_score, required_ratio=required_ratio,
                                 score_max=score_max, plan_valid=pl["valid"], structure_policy=structure_policy,
                                 capped=pl["capped"], max_extension=max_extension, close=close, ema_fast=e_fast,
                                 atr=atr, score_eps=score_eps)
        if bull_cross and gates[1] == 0:                                    # trap 1's alternative stream
            cross_accept = 1
        elif bear_cross and gates[-1] == 0:
            cross_accept = -1
        else:
            cross_accept = 0

        # ── the engine (L507-L686): every historical bar is confirmed ──
        p_open, p_high, p_low = px.data(open_), px.data(high), px.data(low)
        exit_reason, exit_price = EXIT_NONE, NAN
        tp1_event = tp2_event = tp3_event = sl_event = exit_event = stop_event = cancel_event = False

        # Phase 1 (L510-L546): the stop, then the targets, of a trade entered on an earlier bar
        managed = engine and tr_active and bar_index > tr_entry_bar        # L510
        if managed:
            old_stop = tr_stop                                              # L512
            stopped = (p_low <= old_stop) if tr_dir == 1 else (p_high >= old_stop)                     # L513
            touch1 = not tr_hit1 and ((p_high >= tr_tp1) if tr_dir == 1 else (p_low <= tr_tp1))        # L514
            touch2 = not tr_hit2 and ((p_high >= tr_tp2) if tr_dir == 1 else (p_low <= tr_tp2))        # L515
            touch3 = not tr_hit3 and ((p_high >= tr_tp3) if tr_dir == 1 else (p_low <= tr_tp3))        # L516
            if stopped:                                                     # L517
                fill = min(p_open, old_stop) if tr_dir == 1 else max(p_open, old_stop)                 # L518
                gap_through = (p_open <= old_stop) if tr_dir == 1 else (p_open >= old_stop)            # L520
                tr_ambiguous = tr_ambiguous or (not gap_through and (touch1 or touch2 or touch3))      # L521
                tr_active = False                                           # L524: the trade finishes at the fill
                exit_reason = EXIT_SL if old_stop == tr_initial_stop else EXIT_STEP
                exit_price = px.fl(fill)
                sl_event = True                                             # L525
            else:
                if touch1:                                                  # L527-L531
                    tr_hit1 = True
                    tp1_event = True
                if touch2:                                                  # L532-L536
                    tr_hit2 = True
                    tp2_event = True
                if touch3:                                                  # L537-L544
                    tr_hit3 = True
                    tp3_event = True
                    if full_tp3:
                        tr_active = False
                        exit_reason = EXIT_TP3
                        exit_price = px.fl(tr_tp3)

        # Phase 2 (L550-L615): the candidate
        e = st = t1 = t2 = t3 = px.na                                       # L550-L555
        r_plan = NAN
        origin = -1
        signal_reentry = False                                              # L557
        cross = bull_cross or bear_cross
        if cross:                                                           # L558-L561
            cycle_dir = 1 if bull_cross else -1
            cycle_bar = bar_index
            reentries_used = 0
        if cross and date_allowed and warmed:                               # L562
            if pending_dir != 0:                                            # L563-L566: an opposite crossover
                cancel_event = True
            pending_dir = 1 if bull_cross else -1                           # L567
            pending_bar = bar_index                                         # L568
            pending_reentry = False                                         # L570
        elif pending_dir == 0 and reentries_used < max_reentries and date_allowed and warmed:   # L572
            if cycle_dir == 1:                                              # L574
                resume = bull_resume
            elif cycle_dir == -1:
                resume = bear_resume
            else:
                resume = False
            closed_in_cycle = (not tr_active and tr_dir == cycle_dir and tr_entry_bar is not None
                               and cycle_bar is not None and tr_entry_bar >= cycle_bar)    # L575
            if resume and closed_in_cycle:                                  # L576-L581
                pending_dir = cycle_dir
                pending_bar = bar_index
                pending_reentry = True
        signal = 0                                                          # L582
        cand_dir, cand_reentry, cand_code, already_open = 0, False, -1, False
        if pending_dir != 0:                                                # L583
            cand_dir, cand_reentry = pending_dir, pending_reentry
            plan = plans[pending_dir]                                       # L584: the plan of the candidate's side
            code = gates[pending_dir]                                       # L585: that side's gate code
            if not (bull_momentum if pending_dir == 1 else bear_momentum):  # L587-L588
                code = 5
            cand_code = code
            last_chance = bar_index - pending_bar >= confirm_window         # L590
            already_open = tr_active and tr_dir == pending_dir              # L591
            if code == 0 and not already_open:                              # L592-L606
                signal = pending_dir
                e, st, r_plan = plan["e"], plan["stop"], plan["risk"]
                t1, t2, t3 = plan["p1"], plan["p2"], plan["p3"]
                origin = plan["origin"]
                signal_reentry = pending_reentry
                if pending_reentry:
                    reentries_used += 1
                pending_dir = 0
            else:                                                           # L607-L615
                terminal = last_chance or code == 5 or already_open or not date_allowed
                if terminal:
                    cancel_event = True
                    pending_dir = 0

        # Phase 3 (L618-L629): the close's actions on a trade still open after phase 1
        if managed and tr_active:
            if signal == -tr_dir:                                           # L619-L620
                tr_active = False
                exit_reason, exit_price = EXIT_REVERSAL, px.fl(px.data(close))
            elif time_close >= end_s:                                       # L621-L622
                tr_active = False
                exit_reason, exit_price = EXIT_DATE_END, px.fl(px.data(close))
            elif trail:                                                     # L623-L629
                if tr_hit3:
                    next_stop = tr_tp2
                elif tr_hit2:
                    next_stop = tr_tp1
                elif tr_hit1:
                    next_stop = tr_entry
                else:
                    next_stop = tr_stop
                if tr_dir * (next_stop - tr_stop) > px.step:
                    tr_stop = next_stop
                    stop_event = True

        # Phase 4 (L632-L673) is the statistics (not ported) but for its flag:
        if managed and not tr_active:                                       # L632-L633
            exit_event = True

        # The entry (L675-L686): a new Trade object
        if engine and signal != 0 and not tr_active:
            tr_active, tr_dir, tr_entry_bar = True, signal, bar_index
            tr_entry, tr_initial_stop, tr_stop, tr_risk = e, st, st, r_plan
            tr_tp1, tr_tp2, tr_tp3 = t1, t2, t3
            tr_hit1 = tr_hit2 = tr_hit3 = False
            tr_reentry = signal_reentry
            tr_grade = grade_of((bull_score if signal == 1 else bear_score) / score_max)   # L679
            tr_origin = origin
            tr_ambiguous = False

        # the record of the bar's close
        r = rec
        r["ema_fast"].append(e_fast)
        r["ema_slow"].append(e_slow)
        r["ema_trend"].append(e_trend)
        r["atr"].append(atr)
        r["atr_mean"].append(atr_mean)
        r["rsi"].append(rsi)
        r["hist"].append(hist)
        r["di_plus"].append(di_plus)
        r["di_minus"].append(di_minus)
        r["adx"].append(adx)
        r["vol_mean"].append(vol_mean)
        r["vwap"].append(vwap)
        r["has_volume"].append(has_volume)
        r["volume_ready"].append(bool(volume_ready))
        r["vwap_ready"].append(bool(vwap_ready))
        r["vol_above"].append(bool(vol_above))
        r["htf_fast"].append(htf_fast)
        r["htf_slow"].append(htf_slow)
        r["htf_ready"].append(bool(htf_ready))
        r["htf_bias"].append(htf_bias)
        r["warmed"].append(bool(warmed))
        r["ready"].append(bool(ready))
        r["vol_ratio"].append(vol_ratio)
        r["high_vol"].append(bool(high_vol))
        r["bull_cross"].append(bool(bull_cross))
        r["bear_cross"].append(bool(bear_cross))
        r["bull_resume"].append(bool(bull_resume))
        r["bear_resume"].append(bool(bear_resume))
        r["bull_momentum"].append(bool(bull_momentum))
        r["bear_momentum"].append(bool(bear_momentum))
        r["trend_dir"].append(trend_dir)
        r["trending"].append(bool(trending))
        r["regime"].append(regime)
        r["score_max"].append(float(score_max))
        r["trend_slope"].append(trend_slope)
        r["hist_delta"].append(hist_delta)
        r["prior_high"].append(prior_high)
        r["prior_low"].append(prior_low)
        r["bull_factors"].append(bull_bits)
        r["bear_factors"].append(bear_bits)
        r["bull_score"].append(bull_score)
        r["bear_score"].append(bear_score)
        r["swing_low"].append(swing_low)
        r["swing_high"].append(swing_high)
        r["in_session"].append(in_session)
        r["session_allowed"].append(bool(session_allowed))
        r["date_allowed"].append(bool(date_allowed))
        r["plan_e"].append(px.fl(plans[1]["e"]))
        for d, side in ((1, "long"), (-1, "short")):
            pl = plans[d]
            r[f"plan_stop_{side}"].append(px.fl(pl["stop"]))
            r[f"plan_risk_{side}"].append(pl["risk"])
            r[f"plan_tp1_{side}"].append(px.fl(pl["p1"]))
            r[f"plan_tp2_{side}"].append(px.fl(pl["p2"]))
            r[f"plan_tp3_{side}"].append(px.fl(pl["p3"]))
            r[f"plan_capped_{side}"].append(pl["capped"])
            r[f"plan_valid_{side}"].append(pl["valid"])
            r[f"plan_origin_{side}"].append(pl["origin"])
        r["grade_long"].append(grade_of(bull_score / score_max))
        r["grade_short"].append(grade_of(bear_score / score_max))
        r["gate_long"].append(gates[1])
        r["gate_short"].append(gates[-1])
        r["cross_accept"].append(cross_accept)
        r["cycle_dir"].append(cycle_dir)
        r["cycle_bar"].append(NAN if cycle_bar is None else float(cycle_bar))
        r["reentries_used"].append(reentries_used)
        r["cand_dir"].append(cand_dir)
        r["cand_reentry"].append(bool(cand_reentry))
        r["cand_code"].append(cand_code)
        r["already_open"].append(bool(already_open))
        r["pending_dir"].append(pending_dir)
        r["signal"].append(signal)
        r["signal_reentry"].append(bool(signal_reentry))
        r["trade_active"].append(bool(tr_active))
        r["trade_dir"].append(tr_dir)
        r["trade_entry_bar"].append(NAN if tr_entry_bar is None else float(tr_entry_bar))
        r["trade_entry"].append(px.fl(tr_entry))
        r["trade_initial_stop"].append(px.fl(tr_initial_stop))
        r["trade_stop"].append(px.fl(tr_stop))
        r["trade_risk"].append(tr_risk)
        r["trade_tp1"].append(px.fl(tr_tp1))
        r["trade_tp2"].append(px.fl(tr_tp2))
        r["trade_tp3"].append(px.fl(tr_tp3))
        r["trade_hit1"].append(tr_hit1)
        r["trade_hit2"].append(tr_hit2)
        r["trade_hit3"].append(tr_hit3)
        r["trade_reentry"].append(bool(tr_reentry))
        r["trade_grade"].append(tr_grade)
        r["trade_origin"].append(tr_origin)
        r["trade_ambiguous"].append(bool(tr_ambiguous))
        r["exit_reason"].append(exit_reason)
        r["exit_price"].append(exit_price)
        r["tp1_event"].append(tp1_event)
        r["tp2_event"].append(tp2_event)
        r["tp3_event"].append(tp3_event)
        r["sl_event"].append(sl_event)
        r["exit_event"].append(exit_event)
        r["stop_event"].append(stop_event)
        r["cancel_event"].append(cancel_event)

        # the history for the next bar's [1] / [k]
        ema_fast_1, ema_slow_1, close_1, hist_1 = e_fast, e_slow, close, hist

    return {k: np.array(rec[k], dtype=DTYPES[k]) if n else np.zeros(0, dtype=DTYPES[k]) for k in KEYS}
