"""
The oracle of ``backtesting/research/tradeiq3_ind_at.py``: PORT B of KivancOzbilgic's "AlphaTrend" (Pine v5,
MPL-2.0), a script of TradeIQ study 4 (video 3, the Supertrend family; the video itself never names it). The
specification is ``backtest_results/tradeiq_supertrend/survey/spec_alphatrend.md``; the plan is ``backtest_results/
tradeiq_supertrend/PREREG.md`` section 6.8 (this port does not depend on it).

What this is
------------
A literal, bar-by-bar transcription of the script's logic in plain Python (the standard library and ``math``; numpy only
to take the inputs and to return the outputs), written to be obviously correct rather than fast. It was written from the
script and the specification only. Port A's code was not read; its module docstring was read once, before this file was
written, to take the names and dtypes of the shared KEYS. Its contract also leaves the keys of the oscillator that does
not run NaN; this port executes only the selected call site for that reason and because it is what the script does (trap
13). The readings were designed before, and are this port's own. Line numbers L1-L56 are those of the plain-text copy
``textutil -convert txt -stdout "AlphaTrend Indicator.rtf"`` of the owner's folder (56 lines, 3,002 characters; sha256
of the RTF 4f8dc006...b395de; third-party code: it is cited, never copied). The lines that compute are L8, L12-L15 (the
line), L17 (the fill colour), L19 (the lagged line), L23-L24 (the raw signals), L27-L30 (the counters), L32 and L34 (the
labels) and the ten alert conditions L37-L41 and L45-L51. The rest are the declaration (L5), the inputs (L6-L7, L9-L11)
and the drawing (L18, L21, the shapes of L32 and L34).

How the transcription works
---------------------------
Pine runs the script once per bar, oldest bar first. The script declares no ``var``: every variable is computed anew
on each bar (L14 re-declares the line as 0.0 on every bar), and a history ``x[k]`` is the value x ENDED bar t - k with,
na before bar 0.

* The line's history is a Python list (``AT[1]``, ``AT[2]``, ``AT[3]``); every other history is one variable, set at
  the end of the bar (``close[1]``, ``low[1]``, ``high[1]`` and their ``[2]``, the raw signals' ``[1]``, ``O1[1]``,
  ``O2[1]``).
* Every Pine call site that keeps state is one object, called once per EXECUTION of that call site, where the script
  executes it:
  - ``Sma`` for L8's ``ta.sma`` (TradingView's ``pine_sma``);
  - ``Rsi`` for L15's ``ta.rsi`` (``pine_rsi``: two ``Rma``, each seeded by an ``Sma`` in its na branch, which runs
    only on the executions where the average's previous value is na);
  - ``Mfi`` for L15's ``ta.mfi`` (``pine_mfi``: two ``Change`` and two ``Sum`` inside);
  - ``BarsSince`` for the four ``ta.barssince`` of L27-L30.
  The crosses of L23-L24 and L45-L51 are functions of this bar's and the previous bar's values (``crossover``,
  ``crossunder``, ``cross``); they keep no other state.
* L15's two oscillator calls sit in the two branches of a ternary whose condition is an input, the same on every bar.
  So one call site runs on every bar and the other on none: the loop executes only the selected one, and the keys of
  the other (``rsi``, or ``upper`` / ``lower`` / ``mfi``) are NaN on every bar (the call never runs; trap 13).
* L17-L51 read only the line and the bar's close, low and high: they are the ``Signals`` stage, stepped once per bar
  inside the same loop. It can also be driven with a hand-made line (the tests do).

Pine value rules used throughout (the spec's section 3):

* na is NaN for a float, and None for a bool or an int (a history before bar 0, ``ta.barssince`` before its first
  event);
* arithmetic with na gives na; ``math.max`` / ``math.min`` / ``math.abs`` of na give na (``pmax``, ``pmin``,
  ``pabs``);
* every comparison with na is false, and a ternary whose condition is na or false takes its else branch (Python's
  float comparisons with NaN are false too; ``gt`` / ``ge`` compare the ints and their None);
* ``nz(x)`` is 0.0 when x is na;
* division is IEEE (``pdiv``): x / 0 is +-inf for x != 0, and 0 / 0 is na. Python raises instead, so every division
  of the script goes through ``pdiv``.

The arithmetic of each built-in follows TradingView's published reference code (``pine_sma``, ``pine_rma``,
``pine_rsi``, ``pine_mfi``) and the house order of ``math.sum`` (from 0.0, this bar's value first and the oldest
last), in IEEE double: Python floats, every operation rounded once, no fused multiply-add.

The contract (identical in both ports, compared key by key)
-----------------------------------------------------------
``at(o, h, l, c, v=None, *, coeff=1.0, ap=14, src="close", showsignalsk=True, novolumedata=False, **readings)``
returns a dict with exactly the keys ``KEYS``, in that order, each an array of len(c) values, one per bar, bar 0 =
the first bar given, each the value at that bar's close: float64 with NaN where Pine has na, bool, or int with
``NA_INT`` = -1 for Pine's na (a count of bars is never negative). The key names are port A's, the series are the
spec's section 10. Display-only keys are marked (d).

==================  =======  ===================================================================================
key                 dtype    value at bar t (the script's names; first value with the defaults, bars from 0)
==================  =======  ===================================================================================
tr                  float64  L8's ``ta.tr``, the built-in variable, which is ``ta.tr(false)``: max(high - low,
                             |high - close[1]|, |low - close[1]|). NaN on bar 0 (its close[1] is na)
atr                 float64  L8: the script's ATR, the 14-bar ``ta.sma`` of tr (``pine_sma``: tr[t-i] / 14 added
                             from i = 0, this bar). NaN before bar 14 (the true ranges of bars 1-14 come first)
upT                 float64  L12: the low minus atr x coeff, the product first. NaN before bar 14
downT               float64  L13: the high plus atr x coeff. NaN before bar 14
tp                  float64  L15's ``hlc3`` = (high + low + close) / 3, added left to right. Every bar
upper               float64  inside L15's ``ta.mfi`` (``pine_mfi``): the 14-bar ``math.sum`` of volume x (0 if the
                             change of tp is <= 0, else tp). Bar 0's change is na, so its tp counts here and in
                             ``lower``. NaN before bar 13; NaN on every bar with ``novolumedata``
lower               float64  the 14-bar sum of volume x (0 if the change of tp is >= 0, else tp). A zero change adds
                             to neither. NaN before bar 13; NaN on every bar with ``novolumedata``
mfi                 float64  L15: 100 - 100 / (1 + upper / lower): 100 where lower = 0 < upper, NaN where both are
                             0. NaN before bar 13; NaN on every bar with ``novolumedata``
rsi                 float64  L15's 14-bar ``ta.rsi`` of src, only with ``novolumedata``: Wilder's RMA of the gains
                             max(src - src[1], 0) and of the losses max(src[1] - src, 0), each seeded with the SMA
                             of its values of bars 1-14; 100 where the average loss is 0, else 0 where the average
                             gain is 0, else 100 - 100 / (1 + gain / loss). NaN before bar 14; NaN on every bar
                             without ``novolumedata``
up_mode             bool     L15's condition: mfi >= 50 (rsi >= 50 with ``novolumedata``); false where it is na.
                             First possible bar 13
at                  float64  L14-L15, the AlphaTrend line. With p = at[t-1], or 0.0 where that is na (``nz``): in up
                             mode p if upT < p, else upT; in down mode p if downT > p, else downT. NaN before bar
                             14; exactly 0.0 from bar 14 while the start is in down mode (the zero line)
at2                 float64  (d) L19: at[t-2], the red plot and the signals' reference. NaN before bar 16
color               int8     (d) L17, the fill: +1 (green) if at > at[2]; else -1 (dark red) if at < at[2]; else
                             +1 if at[1] > at[3]; else -1. Never 0; -1 on bars 0-15
raw_buy             bool     L23: the line crossing over its value two bars back (``ta.crossover``): at > at[2] and
                             at[1] <= at[3], all four not na. First possible bar 17
raw_sell            bool     L24: the line crossing under it (``ta.crossunder``): at < at[2] and at[1] >= at[3]
K1                  int64    L27: bars since the latest raw buy (``ta.barssince``): 0 on a raw buy bar; -1 (na) before
                             the first raw buy
K2                  int64    L28: the same for the raw sells
O1                  int64    L29: the same for the previous bar's raw buy (on bar 0 that is na, not an event): K1 of
                             the previous bar; -1 (na) up to the first raw buy's bar
O2                  int64    L30: the same for the previous bar's raw sell
BUY                 bool     L32, the BUY label: a raw buy where O1 > K2 while the show switch is on (false where a
                             counter is na)
SELL                bool     L34, the SELL label: a raw sell where O2 > K1 while the show switch is on
potential_buy       bool     L37, "Potential BUY Alarm": a raw buy with O1 > K2 (the label without the show switch)
potential_sell      bool     L38, "Potential SELL Alarm": a raw sell with O2 > K1
confirmed_buy       bool     L40, "Confirmed BUY Alarm": a raw buy on the previous bar with O1[t-1] > K2[t]
confirmed_sell      bool     L41, "Confirmed SELL Alarm": a raw sell on the previous bar with O2[t-1] > K1[t]
price_cross         bool     L45, "Price Cross Alert": the close crossing the line (``ta.cross``): (close > at) differs
                             from (close[1] > at[1]), all four not na. First possible bar 15
candle_over         bool     L46, "Candle CrossOver Alarm": the low crossing over the line (``ta.crossover``)
candle_under        bool     L47, "Candle CrossUnder Alarm": the high crossing under the line (``ta.crossunder``)
price_cross_after   bool     L49, the same "After Bar Close": the cross of the previous bar's close and line. First
                             possible bar 16
candle_over_after   bool     L50: the crossover of the previous bar's low and line
candle_under_after  bool     L51: the crossunder of the previous bar's high and line
==================  =======  ===================================================================================

In general (``ap`` = N): tr from bar 1; atr, upT, downT and at from bar N (N - 1 with ``tr0="hl"``); upper, lower and
mfi from bar N - 1; rsi from bar N; at2 from at's first bar + 2, the raw signals from + 3, the price and candle crosses
from + 1 and the "after" ones from + 2. The labels need a raw signal of each side before them, so the first possible
BUY or SELL is three raw signals in.

The closed forms of the labels and the alarms (the spec's steps 9 and 10; the tests check them on every bar):

* BUY at bar t: a raw buy at t; v = the latest raw buy BEFORE t and w = the latest raw sell UP TO t both exist; and
  w >= v + 2 (O1 = K1[t-1] = t - 1 - v, K2 = t - w). SELL mirrors it. So the first raw buy and the first raw sell are
  never labelled, a raw buy repeated without a raw sell is not, and a raw sell one bar after a raw buy does not count:
  the label stream can repeat a side (B, S, S).
* Confirmed BUY at bar t: a raw buy at t - 1; v = the latest raw buy before t - 1 exists; and either a raw sell at t
  itself and v < t - 2, or no raw sell at t, w = the latest raw sell up to t exists and w >= v + 3 (O1[1] = t - 2 - v).
  So on w = v + 2 the label shows and the Confirmed alarm stays silent; a raw sell at t fires it after an unlabelled
  raw buy at t - 1. Confirmed SELL mirrors it.

The inputs are the chart's bars, oldest first: the bid OHLC and the volume (gold: tick volume; BTC: Binance BTCUSDT
spot volume, with the Exness tick volume as a sensitivity; spec section 7). ``o`` is checked and accepted so that
every port of the study shares one signature; it is read only through ``src`` ("open", "ohlc4"). ``v`` is required
unless ``novolumedata`` is true (the MFI branch reads ``volume``; on TradingView a symbol without volume gives an na
MFI and a line pinned at 0, which is not ported: the call is refused); with ``novolumedata`` it is not read (one
given must still have one value per bar; its values are not checked). Prices must be finite and volumes finite and
>= 0 (Pine's handling of an na bar is not ported). The script's inputs (L6-L7, L9-L11), keyword-only:

* ``coeff`` ("Multiplier", L6): any finite number (no bounds in the script); default 1.0;
* ``ap`` ("Common Period", L7): an integer >= 1; default 14;
* ``src`` (L9, the RSI's source; the MFI always reads hlc3): one of Pine's built-in sources by name ("open",
  "high", "low", "close", "hl2", "hlc3", "ohlc4", "hlcc4", each added left to right) or an array; default "close";
* ``showsignalsk`` ("Show Signals?", L10): it gates the two labels only, not the alarms; default True;
* ``novolumedata`` ("Change calculation (no volume data)?", L11): the RSI instead of the MFI; default False.

L5's "Timeframe" setting is the chart's own (the bars given); nothing else of L5 changes a value (``precision=2``
formats the display only).

What is known when (no look-ahead)
----------------------------------
Every value at bar t is computed from bars 0 .. t only, so it is known at bar t's close and never changes afterwards:
no ``request.security``, no pivots, no offsets, no ``barstate``, no ``var``. The labels are drawn on the signal bar
itself (at at[t-2] x 0.9999 / x 1.0001, ``at_trace``). The Confirmed alarms of bar t confirm the raw signal of bar
t - 1 with the counters of bars t - 1 and t; the "After Bar Close" alerts of bar t report the crosses of bar t - 1.
On TradingView's live bar everything is recomputed on every tick, so the line, the raw signals and the Potential
alarms can appear and vanish inside the bar; on closed bars, all this study uses, they are final.
``tests/test_tradeiq3_ind_at_b.py`` checks the absence of look-ahead by truncation.

The data start matters (spec section 6, trap 19): the line has path memory. Two runs that start on different bars
give the same line from the first bar on which it ratchets past both runs' levels (an up-mode bar whose upT is above
both runs' previous line, or a down-mode bar whose downT is below both), once both runs' ATR and oscillator agree
(14 bars after the later start for the SMA ATR and the MFI). ``merge_bar`` measures it.

The bar loop, in the script's order (the default readings)
----------------------------------------------------------
1. L8: tr (na on bar 0); atr = SMA14(tr): na while any of the 14 values is na, then the reference sum of
   tr[t-i] / 14, i = 0 (this bar) first.
2. L12-L13: upT is the low minus atr x coeff; downT the high plus atr x coeff.
3. L15, the condition: tp = hlc3; with dtp = tp - tp[1], the positive flow is volume x (0 if dtp <= 0 else tp) and
   the negative flow volume x (0 if dtp >= 0 else tp) (on bar 0 dtp is na and both are volume x tp); upper and lower
   are their 14-bar sums; mfi = 100 - 100 / (1 + upper / lower); up_mode = mfi >= 50. With ``novolumedata``,
   up_mode = rsi >= 50 instead.
4. L14-L15, the line: p = at[t-1], or 0 where that is na (``nz``); up mode: p if upT < p else upT; down mode: p if
   downT > p else downT (the nested ternary is right-associative: condition ? (up choice) : (down choice)). So in up
   mode the line is max(upT, p) and in down mode min(downT, p); a tie gives the candidate, the same number.
5. L17: the colour. L19: at2. L23-L24: raw_buy where the line crosses over at[2], raw_sell where it crosses under.
6. L27-L30: K1, K2 = bars since the latest raw buy / sell; O1, O2 = bars since the latest bar whose PREVIOUS bar was
   a raw buy / sell.
7. L32-L41: the labels and the Potential alarms (a raw buy with O1 > K2; a raw sell with O2 > K1), the Confirmed
   alarms (a raw buy on the previous bar with O1[t-1] > K2[t]; a raw sell there with O2[t-1] > K1[t]).
8. L45-L51: the price and candle crosses of the line, and the same of the previous bar.

The Pine readings (each a keyword argument; the default is the script as written)
---------------------------------------------------------------------------------
``READINGS`` lists them with their values, the script's first. Numbers in brackets are the spec's traps (section 9).
The alternatives exist to measure what a misreading would change, and to check that the reconciliation catches a
misread port; none is a reading the study may choose. They compose (each changes only its own step).

1. ``atr_avg="sma"`` [1]. L8 averages the true range with a SIMPLE 14-bar mean. "rma": Wilder's RMA (``pine_rma``,
   seeded with the SMA of its first 14 values): another line everywhere. ``ta.atr(14)`` itself is ``atr_avg="rma"``
   with ``tr0="hl"``.
2. ``tr0="na"`` [2]. ``ta.tr`` is ``ta.tr(false)``: na on bar 0. "hl": ``ta.tr(true)``, high - low on bar 0 (the
   house ``true_range``): the ATR, the levels and the line start on bar 13, so the bar-13/14 start (the zero line or
   an upT) and everything up to the merge bar can change. From bar 14 on the SMA windows no longer hold bar 0.
3. ``sma_order="pine"`` [3]. L8's ``ta.sma`` adds x[i] / N from this bar back (``pine_sma``). "running": a running
   sum of the window (seeded with the first full window added oldest first, then (s + x[t]) - x[t-N]), divided by N:
   other last bits. It is L8's call only (the spec's trap 3): the SMA seeds inside ``ta.rsi``'s averages and inside
   the "rma" ATR keep the reference order, and with ``atr_avg="rma"`` the reading changes nothing. (Before the
   reconciliation it reached those seeds too; port A and the spec's trap 3 have L8 only. ``Sma``, ``Rma`` and ``Rsi``
   still take an order of their own when used alone.)
4. ``switch_op=">="`` [4]. L15 tests the oscillator ``>=`` 50: exactly 50 (equal flows) is up mode. ">": strict.
5. ``mfi_change="hlc3"`` [5]. The MFI's flows are signed by the change of its source, hlc3. "close": by the change of
   the close (the flows are still volume x hlc3).
6. ``mfi_bar0="both"`` [6]. On bar 0 the change of tp is na, both tests are false, and the bar's volume x tp enters
   both sums. "neither": bar 0 adds to neither (a change of 0, as a port prepending 0 to a difference would do). It
   touches upper, lower and mfi on bar 13 only (bar 0 has left every later window), which the line never reads with
   the default ``tr0``.
7. ``hlc3_order="left"`` [7]. hlc3 = ((high + low) + close) / 3. "right": (high + (low + close)) / 3: last bits of
   tp (and of ``src="hlc3"``), hence of the flows.
8. ``sum_order="pine"`` [8]. The MFI's two ``math.sum`` add from 0.0, this bar first. "running": a running sum, as
   in reading 3 without the division.
9. ``div0="ieee"`` [9]. IEEE division: lower = 0 < upper gives an MFI of 100, 0 / 0 gives na. "na": Pine turning
   every x / 0 into na, so a 14-bar window without a falling tp has an na MFI and is down mode. It applies to every
   division of the script (L8's x / N never divides by 0; the RSI divides only in its "reference" form).
10. ``at_seed="zero"`` [10]. ``nz`` makes the previous line 0 before the first value: the zero line while the start
    is in down mode. "first": where at[1] is na the line takes its own mode's candidate (upT in up mode, downT in down
    mode), so there is no zero line and the first raw signals change.
11. ``cross_prev="inclusive"`` [12]. A crossover needs the previous bar <= (a crossunder >=), and ``ta.cross``
    compares the sides of ``>``. "strict": a tie on the previous bar is no side (the spec's trap 12, "treating a tie
    on the previous bar differently"): the previous bar strictly below (above), and ``ta.cross`` also needs
    a[1] != b[1]; this bar's comparisons are unchanged. It applies to every cross (L23-L24, L45-L51); the line's flat
    stretches make ties common (step 7). (Before the reconciliation the strict ``ta.cross`` also refused a tie on
    this bar; port A and the spec's trap 12 change the previous bar only.)
12. ``bars_since="pine"`` [14]. ``ta.barssince`` is 0 on the event bar and na before the first event. "from_one": 1 on
    the event bar (every counter + 1: no label or alarm changes, since both sides of every comparison move alike);
    "zero_before": 0 instead of na before the first event (labels change near the start: a raw buy repeated before
    the first raw sell is then labelled).
13. ``label_filter="script"`` [15]. The labels and the Potential alarms need O1 > K2 (a buy) or O2 > K1 (a sell), the
    closed form w >= v + 2. "last_other": "the last raw signal was the other side", w >= v + 1 (the comparisons
    O1 >= K2 and O2 >= K1). The Confirmed alarms keep L40-L41's ``>`` (reading 14 is theirs).
14. ``confirmed="script"`` [16]. L40-L41 as written. "label_shift": the Potential alarm of the previous bar (the label
    one bar later): it differs on w = v + 2 and where a raw signal of the other side falls on bar t.
15. ``rsi_guard="house"`` (the RSI branch, spec step 4). The house RSI (study 1's ``tradeiq_ind.rsi``): 100 when the
    average loss is 0, else 0 when the average gain is 0. "reference": ``pine_rsi``'s 100 - 100 / (1 + gain / loss)
    with no guard, na when both averages are 0.

Traps 11 (the ternary's nesting: right-associative, there is no other parse), 13 (one oscillator call site runs on
every bar, the other never), 17 (labels can repeat a side: a fact the tests show, a rule's matter), 18 (two decimals
on screen only: nothing is rounded here), 19 (the data start: the caller's choice of bars; ``merge_bar`` measures it),
20 (the volume source: the caller's ``v``) and 21 (nothing else: no ``ta.atr``, no ``ta.supertrend``, no pivots) leave
no keyword.

What the readings change on our bars
------------------------------------
Measured at the reconciliation (29 Nov 2026) with both ports, which are identical on these bars: the study's 1H, 4H
and 1D bars of both symbols from ``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``, gold
with its tick volume, BTC with the Binance volume (``Context.volume``) and its tick volume, and both with the RSI
switch. Counts are on ``dv`` (2021-01-01 to 2026-11-13) only, as PREREG 3.4 asks; ``backtest_results/
tradeiq_supertrend/porting/at.md`` section 4 has every one, section 7 the labels per year. Indicator values and event
counts only; no rule was run. In short:

* Wilder's ATR (reading 1) and flows signed by the close (5) each remove 15-42 % of the labels and add about as many
  elsewhere; the strict crosses (11) remove all but 0-5 of them per series, because 99.4-100 % of the raw signals
  follow a flat stretch of the line; the na division (9) moves a few raw signals (0-7 per series) and no label.
* The Confirmed alarm is the label one bar later on every ``dv`` bar but 0-2 per series (reading 14 changes those).
* Readings 2, 6, 10 and 12's "zero_before" change nothing on ``dv`` (their differences end in the first days or
  months of the data); readings 4 and 13 change nothing on any bar: no MFI or RSI is ever exactly 50, and no two raw
  signals of opposite sides are ever one bar apart, so the labels never repeat a side on ``dv``. Reading 12's
  "from_one" and 15 change no label. The last-bit readings 3, 7 and 8 move no event.
* No close, low or high ever equals the line on ``dv``; both MFI sums are never 0 together there.

(A draft of this section, written before the reconciliation, gave counts over the whole span from the data start; the
notes' section 9 records that disclosure.)

Outside the contract
--------------------
``at_trace`` returns the contract's keys and ``EXTRA_KEYS``: ``dtp`` (the MFI's change of tp), ``flow_up`` and
``flow_dn`` (the per-bar terms of upper and lower), ``avg_gain`` and ``avg_loss`` (the RSI's two averages), ``p``
(at[t-1], 0 where na: the level the line ratchets against) and ``label_buy`` / ``label_sell`` (the plotshape levels
at[t-2] x 0.9999 and x 1.0001 of L32 and L34, NaN off the label bars). ``events(r)`` lists (bar, side) per BUY (+1) or
SELL (-1) label, ``raw_events(r)`` per raw buy / sell. ``merge_bar(a, b)`` is the first bar from which two aligned
series agree bit for bit to their end. ``Sma``, ``Sum``, ``Rma``, ``Change``, ``Rsi``, ``Mfi``, ``BarsSince`` and
``Signals`` are the call sites and the signal stage, usable on their own (the tests do).
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

import numpy as np

__all__ = [
    "KEYS", "FLOAT_KEYS", "BOOL_KEYS", "INT8_KEYS", "INT64_KEYS", "DTYPES", "EXTRA_KEYS", "NA_INT", "NAN",
    "READINGS", "DEFAULTS", "SOURCES",
    "is_na", "nz", "pmax", "pmin", "pabs", "pdiv", "gt", "ge",
    "crossover", "crossunder", "cross",
    "Sma", "Sum", "Rma", "Change", "Rsi", "Mfi", "BarsSince", "Signals",
    "at", "at_trace", "events", "raw_events", "merge_bar",
]

NAN = float("nan")
NA_INT = -1                     # an int key's na (``ta.barssince`` before its first event)

KEYS = ("tr", "atr", "upT", "downT", "tp", "upper", "lower", "mfi", "rsi", "up_mode", "at", "at2", "color",
        "raw_buy", "raw_sell", "K1", "K2", "O1", "O2", "BUY", "SELL", "potential_buy", "potential_sell",
        "confirmed_buy", "confirmed_sell", "price_cross", "candle_over", "candle_under", "price_cross_after",
        "candle_over_after", "candle_under_after")
FLOAT_KEYS = ("tr", "atr", "upT", "downT", "tp", "upper", "lower", "mfi", "rsi", "at", "at2")
INT8_KEYS = ("color",)
INT64_KEYS = ("K1", "K2", "O1", "O2")
BOOL_KEYS = tuple(k for k in KEYS if k not in FLOAT_KEYS + INT8_KEYS + INT64_KEYS)
DTYPES = {**{k: np.float64 for k in FLOAT_KEYS}, **{k: np.bool_ for k in BOOL_KEYS},
          **{k: np.int8 for k in INT8_KEYS}, **{k: np.int64 for k in INT64_KEYS}}

EXTRA_KEYS = ("dtp", "flow_up", "flow_dn", "avg_gain", "avg_loss", "p", "label_buy", "label_sell")

# keyword -> its values, the script's reading first
READINGS: Dict[str, tuple] = {
    "atr_avg": ("sma", "rma"),
    "tr0": ("na", "hl"),
    "sma_order": ("pine", "running"),
    "switch_op": (">=", ">"),
    "mfi_change": ("hlc3", "close"),
    "mfi_bar0": ("both", "neither"),
    "hlc3_order": ("left", "right"),
    "sum_order": ("pine", "running"),
    "div0": ("ieee", "na"),
    "at_seed": ("zero", "first"),
    "cross_prev": ("inclusive", "strict"),
    "bars_since": ("pine", "from_one", "zero_before"),
    "label_filter": ("script", "last_other"),
    "confirmed": ("script", "label_shift"),
    "rsi_guard": ("house", "reference"),
}

# the script's inputs (L6-L7, L9-L11) and their defaults
DEFAULTS = dict(coeff=1.0, ap=14, src="close", showsignalsk=True, novolumedata=False)

# Pine's built-in sources a source input offers (L9's source input, the close by default)
SOURCES = ("open", "high", "low", "close", "hl2", "hlc3", "ohlc4", "hlcc4")

MID = 50.0                      # L15: the oscillator's threshold (an int literal, compared as a float)
BUY_SHIFT = 0.9999              # L32: the BUY label's level, at[t-2] x 0.9999 (display)
SELL_SHIFT = 1.0001             # L34: the SELL label's level, at[t-2] x 1.0001 (display)


# ───────────────────────────── Pine values ─────────────────────────────

def is_na(x) -> bool:
    """``na(x)``: NaN, or None (a bool / int na), is Pine's na."""
    return x is None or x != x


def nz(x, y=0.0):
    """``nz(x, y)``: y when x is na."""
    return y if is_na(x) else x


def pmax(a, b):
    """``math.max(a, b)``: na when either is na, else the greater operand, whatever the order: of +0.0 and -0.0 it is
    +0.0 (IEEE 754-2019's ``maximum``, the study's reading since the Supertrend reconciliation, ``porting/st.md``
    section 5). Before the AlphaTrend reconciliation a tie returned the first operand, so ``max(-0.0, +0.0)`` was
    -0.0 (``ta.tr`` of a bar with high -0.0 and low +0.0)."""
    if is_na(a) or is_na(b):
        return NAN
    if a == b:                                  # one number; two zeros may still differ in sign
        return b if math.copysign(1.0, a) < 0.0 else a
    return a if a > b else b


def pmin(a, b):
    """``math.min(a, b)``: na when either is na, else the smaller operand, whatever the order: of +0.0 and -0.0 it is
    -0.0 (IEEE 754-2019's ``minimum``)."""
    if is_na(a) or is_na(b):
        return NAN
    if a == b:
        return a if math.copysign(1.0, a) < 0.0 else b
    return a if a < b else b


def pabs(a):
    """``math.abs(a)``: na when a is na."""
    return NAN if is_na(a) else abs(a)


def pdiv(a, b, div0: str = "ieee"):
    """``a / b`` in IEEE double: na when either is na; x / 0 = +-inf for x != 0 (the sign of the zero counts) and
    0 / 0 = na. ``div0="na"``: any division by zero is na (reading 9)."""
    if is_na(a) or is_na(b):
        return NAN
    if b == 0.0:
        if div0 == "na" or a == 0.0:
            return NAN
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
    return a / b


def gt(a, b) -> bool:
    """``a > b`` for two ints that may be na (None): false when either is na."""
    if a is None or b is None:
        return False
    return a > b


def ge(a, b) -> bool:
    """``a >= b`` for two ints that may be na (None): false when either is na."""
    if a is None or b is None:
        return False
    return a >= b


def _back(values: List[float], i: int) -> float:
    """``x[i]`` of a series whose values (oldest first) end with the current one: na before its first value."""
    j = len(values) - 1 - i
    return values[j] if j >= 0 else NAN


def _length(n, name: str) -> int:
    """A Pine length: an integer >= 1 (an integral float is accepted, a bool is not)."""
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, (int, float, np.integer, np.floating)):
        raise ValueError(f"{name}: an integer >= 1 is expected, got {n!r}")
    f = float(n)
    if not (math.isfinite(f) and f >= 1.0 and f == math.floor(f)):
        raise ValueError(f"{name}: an integer >= 1 is expected, got {n!r}")
    return int(f)


# ───────────────────────────── the crosses (no state beyond the previous bar) ─────────────────────────────

def crossover(a, b, a1, b1, strict: bool = False) -> bool:
    """``ta.crossover(a, b)``: a > b on this bar and a[1] <= b[1] on the previous one; false when any is na.
    ``strict`` (reading 11): a[1] < b[1]."""
    if is_na(a) or is_na(b) or is_na(a1) or is_na(b1):
        return False
    return a > b and (a1 < b1 if strict else a1 <= b1)


def crossunder(a, b, a1, b1, strict: bool = False) -> bool:
    """``ta.crossunder(a, b)``: a < b on this bar and a[1] >= b[1]; false when any is na. ``strict``: a[1] > b[1]."""
    if is_na(a) or is_na(b) or is_na(a1) or is_na(b1):
        return False
    return a < b and (a1 > b1 if strict else a1 >= b1)


def cross(a, b, a1, b1, strict: bool = False) -> bool:
    """``ta.cross(a, b)``, "the two series have crossed each other": (a > b) differs from (a[1] > b[1]), all four
    not na (the house reading). ``strict`` (reading 11): a tie on the PREVIOUS bar is no side, so a[1] != b[1] is also
    needed; this bar's tie still counts as "not above", as in the house reading (a close that falls from above onto
    the line crosses it)."""
    if is_na(a) or is_na(b) or is_na(a1) or is_na(b1):
        return False
    if strict:
        return (a > b) != (a1 > b1) and a1 != b1
    return (a > b) != (a1 > b1)


# ───────────────────────────── Pine call sites ─────────────────────────────
# One object per call site; each call is one execution of that call site and passes the argument's current value.

class _Window:
    """The values one call site has seen (oldest first), with the running sum of reading 3 / 8."""

    def __init__(self, length, order: str, name: str):
        if order not in ("pine", "running"):
            raise ValueError(f"{name} order: 'pine' or 'running', got {order!r}")
        self.n = _length(length, name)
        self.order = order
        self.x: List[float] = []
        self.run: Optional[float] = None    # the running sum of the current window (order "running"); None: none yet

    def _running(self) -> float:
        """The running sum of the last n values: the first complete window is added oldest first, every later one is
        (s + x[t]) - x[t-n]; na while the window holds an na (and the sum restarts after it). A sum that turned na by
        itself (inf - inf after an overflow) stays na, as the rule says (before the reconciliation it restarted;
        port A keeps it)."""
        n, xs = self.n, self.x
        if len(xs) < n or any(is_na(v) for v in xs[-n:]):
            self.run = None
            return NAN
        if self.run is None:
            s = 0.0
            for v in xs[-n:]:
                s = s + v
        else:
            s = (self.run + xs[-1]) - xs[-1 - n]
        self.run = s
        return s


class Sma(_Window):
    """``ta.sma(x, length)``, the reference ``pine_sma``: ``sum := sum + x[i] / length`` for i = 0 .. length - 1
    (i = 0 the newest value); na until the call site has seen ``length`` values, and while one of them is na.
    ``order="running"`` is reading 3."""

    def __init__(self, length, order: str = "pine"):
        super().__init__(length, order, "sma length")

    def __call__(self, x: float) -> float:
        self.x.append(x)
        if self.order == "running":
            return pdiv(self._running(), float(self.n))
        total = 0.0
        for i in range(self.n):
            total = total + _back(self.x, i) / self.n
        return total


class Sum(_Window):
    """``math.sum(x, length)``: 0.0 plus x[0] (this bar), x[1], .. x[length - 1] in that order; na until the call site
    has seen ``length`` values. ``order="running"`` is reading 8."""

    def __init__(self, length, order: str = "pine"):
        super().__init__(length, order, "math.sum length")

    def __call__(self, x: float) -> float:
        self.x.append(x)
        if self.order == "running":
            return self._running()
        total = 0.0
        for i in range(self.n):
            total = total + _back(self.x, i)
        return total


class Rma:
    """``ta.rma(src, length)``, the reference ``pine_rma``: ``sum := na(sum[1]) ? ta.sma(src, length) : alpha * src +
    (1 - alpha) * nz(sum[1])``, alpha = 1 / length. The ``ta.sma`` is a call site in the ternary's first branch: it
    runs only on the executions where ``sum[1]`` is na, which are the first ``length`` values and the leading na."""

    def __init__(self, length, sma_order: str = "pine"):
        n = _length(length, "rma length")
        self.alpha = 1 / n
        self.prev = NAN                             # sum[1]
        self.sma = Sma(n, sma_order)

    def __call__(self, x: float) -> float:
        if is_na(self.prev):
            v = self.sma(x)
        else:
            v = self.alpha * x + (1 - self.alpha) * nz(self.prev)
        self.prev = v
        return v


class Change:
    """``ta.change(x)`` = x - x[1] at one call site: na on its first execution."""

    def __init__(self):
        self.prev = NAN

    def __call__(self, x: float) -> float:
        d = x - self.prev
        self.prev = x
        return d


class Rsi:
    """``ta.rsi(x, length)``, the reference ``pine_rsi``: u = max(x - x[1], 0), d = max(x[1] - x, 0), each averaged by
    ``ta.rma``; ``guard="house"`` (reading 15, study 1's ``tradeiq_ind.rsi`` and TradingView's RSI script): 100 when
    the average loss is 0, else 0 when the average gain is 0, else 100 - 100 / (1 + gain / loss); ``"reference"``:
    100 - 100 / (1 + gain / loss) with no guard (na when both averages are 0)."""

    def __init__(self, length, guard: str = "house", div0: str = "ieee", sma_order: str = "pine"):
        self.up = Rma(length, sma_order)
        self.down = Rma(length, sma_order)
        self.guard = guard
        self.div0 = div0
        self.x1 = NAN                               # x[1]
        self.avg_gain = NAN
        self.avg_loss = NAN

    def __call__(self, x: float) -> float:
        u = pmax(x - self.x1, 0.0)                  # math.max(x - x[1], 0)
        d = pmax(self.x1 - x, 0.0)                  # math.max(x[1] - x, 0)
        self.x1 = x
        up = self.up(u)
        down = self.down(d)
        self.avg_gain, self.avg_loss = up, down
        if self.guard == "house":
            if down == 0:
                return 100.0
            if up == 0:
                return 0.0
        return 100.0 - pdiv(100.0, 1.0 + pdiv(up, down, self.div0), self.div0)


class Mfi:
    """``ta.mfi(src, length)``, the reference ``pine_mfi``::

        upper = math.sum(volume * (ta.change(src) <= 0.0 ? 0.0 : src), length)
        lower = math.sum(volume * (ta.change(src) >= 0.0 ? 0.0 : src), length)
        100.0 - (100.0 / (1.0 + upper / lower))

    Two ``ta.change`` call sites (they see the same values) and two ``math.sum``. ``change_of`` (reading 5) passes
    another series whose change signs the flows; ``bar0="neither"`` (reading 6) gives the first execution's na change
    the value 0; ``div0`` and ``sum_order`` are readings 9 and 8. After a call, ``upper``, ``lower``, ``dtp``,
    ``flow_up`` and ``flow_dn`` hold this execution's values."""

    def __init__(self, length, div0: str = "ieee", sum_order: str = "pine", bar0: str = "both"):
        self.sum_up = Sum(length, sum_order)
        self.sum_dn = Sum(length, sum_order)
        self.change_up = Change()
        self.change_dn = Change()
        self.div0 = div0
        self.bar0 = bar0
        self.first = True
        self.upper = self.lower = self.dtp = self.flow_up = self.flow_dn = NAN

    def __call__(self, src: float, volume: float, change_of: Optional[float] = None) -> float:
        x = src if change_of is None else change_of
        d_up = self.change_up(x)                    # ta.change(src) in upper
        d_dn = self.change_dn(x)                    # ta.change(src) in lower
        self.dtp = d_up
        if self.first and self.bar0 == "neither":
            d_up = d_dn = 0.0
        self.first = False
        self.flow_up = volume * (0.0 if d_up <= 0.0 else src)
        self.flow_dn = volume * (0.0 if d_dn >= 0.0 else src)
        self.upper = self.sum_up(self.flow_up)
        self.lower = self.sum_dn(self.flow_dn)
        return 100.0 - pdiv(100.0, 1.0 + pdiv(self.upper, self.lower, self.div0), self.div0)


class BarsSince:
    """``ta.barssince(condition)`` at one call site: the number of bars since the condition was last true, 0 on a bar
    where it is true, na (None) before the first such bar; an na condition is not true. ``mode`` is reading 12:
    "from_one" counts 1 on the event bar, "zero_before" gives 0 instead of na before the first event."""

    def __init__(self, mode: str = "pine"):
        self.mode = mode
        self.last: Optional[int] = None             # bar_index of the latest true condition

    def __call__(self, condition, bar_index: int) -> Optional[int]:
        if condition is True:
            self.last = bar_index
        if self.last is None:
            return 0 if self.mode == "zero_before" else None
        k = bar_index - self.last
        return k + 1 if self.mode == "from_one" else k


class Signals:
    """L17-L51 on one bar at a time: ``step(at, close, low, high)`` reads this bar's line and prices and returns this
    bar's colour, at2, raw signals, counters, labels, alarms and crosses (and the label levels), keeping the histories
    the script reads (at[1..3], close / low / high [1..2], the raw signals' [1], O1[1], O2[1])."""

    def __init__(self, showsignalsk: bool = True, cross_prev: str = "inclusive", bars_since: str = "pine",
                 label_filter: str = "script", confirmed: str = "script"):
        self.show = bool(showsignalsk)
        self.strict = cross_prev == "strict"
        self.label_ge = label_filter == "last_other"
        self.shift = confirmed == "label_shift"
        self.k1 = BarsSince(bars_since)             # L27  bars since the latest raw buy
        self.k2 = BarsSince(bars_since)             # L28  bars since the latest raw sell
        self.o1 = BarsSince(bars_since)             # L29  the same for the previous bar's raw buy
        self.o2 = BarsSince(bars_since)             # L30  the same for the previous bar's raw sell
        self.line: List[float] = []                 # the AlphaTrend series, oldest first
        self.c1 = self.c2 = self.l1 = self.l2 = self.h1 = self.h2 = NAN
        self.buy1: Optional[bool] = None            # the previous bar's raw buy: na before bar 0
        self.sell1: Optional[bool] = None
        self.o1_1: Optional[int] = None             # O1 of the previous bar
        self.o2_1: Optional[int] = None             # O2 of the previous bar
        self.pot_buy1 = False                       # the previous bar's Potential alarms (reading 14)
        self.pot_sell1 = False
        self.t = -1

    def step(self, at: float, close: float, low: float, high: float) -> Dict[str, object]:
        self.t += 1
        t = self.t
        self.line.append(at)
        a0 = at
        a1 = _back(self.line, 1)
        a2 = _back(self.line, 2)
        a3 = _back(self.line, 3)
        # L17  the fill colour: green, else dark red, by the line against its value two bars back
        if a0 > a2:
            color = 1
        elif a0 < a2:
            color = -1
        elif a1 > a3:
            color = 1
        else:
            color = -1
        # L23-L24
        buy = crossover(a0, a2, a1, a3, self.strict)
        sell = crossunder(a0, a2, a1, a3, self.strict)
        # L27-L30
        K1 = self.k1(buy, t)
        K2 = self.k2(sell, t)
        O1 = self.o1(self.buy1, t)
        O2 = self.o2(self.sell1, t)
        # L32, L34, L37, L38: the label filter
        cmp = ge if self.label_ge else gt
        pot_buy = buy and cmp(O1, K2)
        pot_sell = sell and cmp(O2, K1)
        BUY = buy and self.show and cmp(O1, K2)
        SELL = sell and self.show and cmp(O2, K1)
        # L40-L41
        if self.shift:
            conf_buy, conf_sell = self.pot_buy1, self.pot_sell1
        else:
            conf_buy = self.buy1 is True and gt(self.o1_1, K2)
            conf_sell = self.sell1 is True and gt(self.o2_1, K1)
        # L45-L47 (this bar) and L49-L51 (the previous bar: close[1], at[1] against close[2], at[2])
        out = {
            "at2": a2, "color": color, "raw_buy": buy, "raw_sell": sell, "K1": K1, "K2": K2, "O1": O1, "O2": O2,
            "BUY": BUY, "SELL": SELL, "potential_buy": pot_buy, "potential_sell": pot_sell,
            "confirmed_buy": conf_buy, "confirmed_sell": conf_sell,
            "price_cross": cross(close, a0, self.c1, a1, self.strict),
            "candle_over": crossover(low, a0, self.l1, a1, self.strict),
            "candle_under": crossunder(high, a0, self.h1, a1, self.strict),
            "price_cross_after": cross(self.c1, a1, self.c2, a2, self.strict),
            "candle_over_after": crossover(self.l1, a1, self.l2, a2, self.strict),
            "candle_under_after": crossunder(self.h1, a1, self.h2, a2, self.strict),
            "label_buy": a2 * BUY_SHIFT if BUY else NAN,        # L32's plotshape level (display)
            "label_sell": a2 * SELL_SHIFT if SELL else NAN,     # L34's
        }
        # the histories the next bar reads
        self.c2, self.c1 = self.c1, close
        self.l2, self.l1 = self.l1, low
        self.h2, self.h1 = self.h1, high
        self.buy1, self.sell1 = buy, sell
        self.o1_1, self.o2_1 = O1, O2
        self.pot_buy1, self.pot_sell1 = pot_buy, pot_sell
        return out


# ───────────────────────────── the script ─────────────────────────────

def _array(x, name: str, n: Optional[int]) -> np.ndarray:
    a = np.asarray(x, dtype=np.float64)
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D array is expected, got shape {a.shape}")
    if n is not None and a.size != n:
        raise ValueError(f"{name}: {a.size} values for {n} bars")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name}: every value must be finite (Pine's handling of an na bar is not ported)")
    return a


def _inputs(o, h, l, c, v, need_volume: bool):
    C = _array(c, "c", None)
    n = C.size
    O_, H, L = _array(o, "o", n), _array(h, "h", n), _array(l, "l", n)
    V = None
    if v is None:
        if need_volume:
            raise ValueError("v: the MFI switch (novolumedata=False) reads the volume (L15's ta.mfi)")
    elif need_volume:
        V = _array(v, "v", n)
        if np.any(V < 0):
            raise ValueError("v: volumes must be >= 0")
    elif np.shape(v) != (n,):
        # not read with novolumedata, but a volume given must still be one value per bar (as in port A)
        raise ValueError(f"v: one value per bar is expected, got shape {np.shape(v)} for {n} bars")
    return O_, H, L, C, V


def _source(src, O_, H, L, C, hlc3_order: str) -> np.ndarray:
    """L9's source: a built-in source by name, each added left to right (``hlc3`` in the order of reading 7), or an
    array of one value per bar."""
    if isinstance(src, str):
        if src not in SOURCES:
            raise ValueError(f"src: one of {', '.join(SOURCES)}, or an array; got {src!r}")
        if src in ("open", "high", "low", "close"):
            return {"open": O_, "high": H, "low": L, "close": C}[src]
        out = np.empty(C.size)
        for t in range(C.size):
            o, h, l, c = float(O_[t]), float(H[t]), float(L[t]), float(C[t])
            if src == "hl2":
                out[t] = (h + l) / 2
            elif src == "hlc3":
                out[t] = _hlc3(h, l, c, hlc3_order)
            elif src == "ohlc4":
                out[t] = (((o + h) + l) + c) / 4
            else:
                out[t] = (((h + l) + c) + c) / 4
        return out
    if isinstance(src, (bool, np.bool_)) or np.isscalar(src) or src is None:
        raise ValueError(f"src: one of {', '.join(SOURCES)}, or an array; got {src!r}")
    return _array(src, "src", C.size)


def _hlc3(h: float, l: float, c: float, order: str) -> float:
    """``hlc3`` = (high + low + close) / 3, added left to right; ``order="right"`` is reading 7."""
    if order == "right":
        return (h + (l + c)) / 3
    return ((h + l) + c) / 3


def _check_inputs(coeff, ap, showsignalsk, novolumedata, readings) -> Tuple[float, int]:
    if isinstance(coeff, (bool, np.bool_)) or not isinstance(coeff, (int, float, np.integer, np.floating)) \
            or not math.isfinite(float(coeff)):
        raise ValueError(f"coeff: a finite number is expected, got {coeff!r}")
    n = _length(ap, "ap")
    for name, flag in (("showsignalsk", showsignalsk), ("novolumedata", novolumedata)):
        if not isinstance(flag, (bool, np.bool_)):
            raise ValueError(f"{name}: True or False is expected, got {flag!r}")
    for k, val in readings.items():
        allowed = READINGS[k]
        if not any(type(val) is type(a) and val == a for a in allowed):
            raise ValueError(f"{k}: one of {allowed}, got {val!r}")
    return float(coeff), n


def _at_vm(o, h, l, c, v, coeff, ap, src, showsignalsk, novolumedata, readings) -> Dict[str, np.ndarray]:
    """The bar loop; returns the contract's keys and ``EXTRA_KEYS``. Each statement cites the Pine line it
    transcribes."""
    coeff, N = _check_inputs(coeff, ap, showsignalsk, novolumedata, readings)
    rd = readings
    O_, H, L, C, V = _inputs(o, h, l, c, v, need_volume=not novolumedata)
    n = C.size
    S = _source(src, O_, H, L, C, rd["hlc3_order"])                    # checked always, read only by the RSI

    # reading 3 is L8's ta.sma only (spec trap 3): the seeds inside ta.rma and ta.rsi keep the reference order
    if rd["atr_avg"] == "sma":                                      # L8  the ATR: the AP-bar SMA of the true range
        atr_site = Sma(N, rd["sma_order"])
    else:
        atr_site = Rma(N)
    rsi_site = Rsi(N, rd["rsi_guard"], rd["div0"]) if novolumedata else None     # L15  ta.rsi
    mfi_site = None if novolumedata else Mfi(N, rd["div0"], rd["sum_order"], rd["mfi_bar0"])     # L15  ta.mfi
    sig = Signals(showsignalsk, rd["cross_prev"], rd["bars_since"], rd["label_filter"], rd["confirmed"])
    strict_switch = rd["switch_op"] == ">"
    seed_first = rd["at_seed"] == "first"

    cols: Dict[str, list] = {k: [] for k in KEYS + EXTRA_KEYS}
    close_1 = NAN                                                   # close[1]
    at_1 = NAN                                                      # the previous bar's line
    for t in range(n):
        high, low, close = float(H[t]), float(L[t]), float(C[t])
        # L8  ta.tr = ta.tr(false): na where close[1] is na (bar 0); ta.tr(true) gives high - low there (reading 2)
        if is_na(close_1):
            tr = NAN if rd["tr0"] == "na" else high - low
        else:
            tr = pmax(pmax(high - low, pabs(high - close_1)), pabs(low - close_1))
        atr = atr_site(tr)
        # L12-L13
        up_t = low - atr * coeff
        down_t = high + atr * coeff
        # L15  the switch: only the selected call site runs (the input is the same on every bar)
        tp = _hlc3(high, low, close, rd["hlc3_order"])
        upper = lower = mfi = rsi = NAN
        dtp = flow_up = flow_dn = avg_gain = avg_loss = NAN
        if novolumedata:
            rsi = rsi_site(float(S[t]))
            avg_gain, avg_loss = rsi_site.avg_gain, rsi_site.avg_loss
            osc = rsi
        else:
            mfi = mfi_site(tp, float(V[t]), close if rd["mfi_change"] == "close" else None)
            upper, lower = mfi_site.upper, mfi_site.lower
            dtp, flow_up, flow_dn = mfi_site.dtp, mfi_site.flow_up, mfi_site.flow_dn
            osc = mfi
        up_mode = osc > MID if strict_switch else osc >= MID       # false while the oscillator is na
        # L14-L15  the line, declared 0.0 on every bar, then set: up mode p if upT < p else upT, down mode p if
        # downT > p else downT
        p = nz(at_1)
        if seed_first and is_na(at_1):                              # reading 10: no zero line
            line = up_t if up_mode else down_t
        elif up_mode:
            line = p if up_t < p else up_t
        else:
            line = p if down_t > p else down_t
        # L17-L51
        ev = sig.step(line, close, low, high)

        for k, val in (("tr", tr), ("atr", atr), ("upT", up_t), ("downT", down_t), ("tp", tp), ("upper", upper),
                       ("lower", lower), ("mfi", mfi), ("rsi", rsi), ("up_mode", up_mode), ("at", line),
                       ("dtp", dtp), ("flow_up", flow_up), ("flow_dn", flow_dn), ("avg_gain", avg_gain),
                       ("avg_loss", avg_loss), ("p", p)):
            cols[k].append(val)
        for k, val in ev.items():
            cols[k].append(val)
        close_1 = close
        at_1 = line

    out: Dict[str, np.ndarray] = {}
    for k in KEYS:
        if k in INT64_KEYS:
            out[k] = np.array([NA_INT if x is None else x for x in cols[k]], dtype=np.int64)
        else:
            out[k] = np.array(cols[k], dtype=DTYPES[k])
    for k in EXTRA_KEYS:
        out[k] = np.array(cols[k], dtype=np.float64)
    return out


def _readings(kw) -> Dict[str, object]:
    unknown = set(kw) - set(READINGS)
    if unknown:
        raise TypeError(f"unknown keyword(s): {', '.join(sorted(unknown))}")
    rd = {k: vals[0] for k, vals in READINGS.items()}
    rd.update(kw)
    return rd


def at(o, h, l, c, v=None, *, coeff=1.0, ap=14, src="close", showsignalsk=True, novolumedata=False,
       **readings) -> Dict[str, np.ndarray]:
    """KivancOzbilgic's AlphaTrend on the bars (o, h, l, c) and volumes v, oldest first: the contract of the module
    docstring, a dict with the keys ``KEYS``, every array of len(bars). ``readings`` are the keywords of ``READINGS``
    (the defaults are the script's)."""
    r = _at_vm(o, h, l, c, v, coeff, ap, src, showsignalsk, novolumedata, _readings(readings))
    return {k: r[k] for k in KEYS}


def at_trace(o, h, l, c, v=None, *, coeff=1.0, ap=14, src="close", showsignalsk=True, novolumedata=False,
             **readings) -> Dict[str, np.ndarray]:
    """``at`` and ``EXTRA_KEYS`` (outside the contract; see the module docstring)."""
    return _at_vm(o, h, l, c, v, coeff, ap, src, showsignalsk, novolumedata, _readings(readings))


def events(r) -> List[Tuple[int, int]]:
    """(bar, +1) per BUY label and (bar, -1) per SELL label, in bar order."""
    b = np.flatnonzero(np.asarray(r["BUY"]) | np.asarray(r["SELL"]))
    return [(int(t), 1 if r["BUY"][t] else -1) for t in b]


def raw_events(r) -> List[Tuple[int, int]]:
    """(bar, +1) per raw buy and (bar, -1) per raw sell, in bar order."""
    b = np.flatnonzero(np.asarray(r["raw_buy"]) | np.asarray(r["raw_sell"]))
    return [(int(t), 1 if r["raw_buy"][t] else -1) for t in b]


def merge_bar(a, b) -> int:
    """The first index m from which two aligned series agree to their end (equal values, NaN equal to NaN); len(a)
    when their last values differ."""
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape or a.ndim != 1:
        raise ValueError("merge_bar: two 1-D series of one length are expected")
    if a.dtype.kind == "f":
        eq = (a == b) | (np.isnan(a) & np.isnan(b))
    else:
        eq = a == b
    bad = np.flatnonzero(~eq)
    return int(bad[-1]) + 1 if bad.size else 0
