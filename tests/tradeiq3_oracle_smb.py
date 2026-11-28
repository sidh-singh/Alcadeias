"""
The oracle of ``backtesting/research/tradeiq3_ind_smb.py``: PORT B of "Smart Money Breakout Signals [AlgoAlpha]"
(AlgoAlpha, Pine v6, MPL-2.0), script #2 of TradeIQ study 4 (video 3, the Supertrend family). The specification is
``backtest_results/tradeiq_supertrend/survey/spec_smb.md``; the plan is ``backtest_results/tradeiq_supertrend/
PREREG.md`` (section 6.6; reading 22 of its list of readings, and reading 14 for the pivot ties).

What this is
------------
A literal, bar-by-bar transcription of the script's logic in plain Python (the standard library and ``math``; numpy
only to take the inputs and to return the outputs), written to be obviously correct rather than fast. It was written
from the script and the specification only, without seeing port A. Line numbers ``L..`` are those of the plain-text
copy ``textutil -convert txt -stdout "AlgoAlpha Smart Money Breakout Indicator.rtf"`` of the owner's folder (290
lines; sha256 of the RTF 84b4b47f...d981; third-party code: it is cited, never copied). The lines that compute are
L12-L58 (the function ``MS``: swings, levels, breaks), L60-L63, L67-L69, L73-L87, L92-L106, L112-L121 and L127-L148
(the break's span and range, the script's levels, its position and the table's counters), and the three ratios of
L191-L193. The rest are inputs (L6-L10), drawings (the lines and labels of L64-L65 and L70-L71, the target lines and
fills of L107-L110 and L122-L125, the line arrays of L88-L90 and L150-L166, the bar colour of L168, the shapes of
L170-L171), the table's cells (L179-L285) and alerts (L66, L72, L289-L290).

How the transcription works. Pine runs the script once per bar, oldest bar first. A ``var`` variable keeps its value
from bar to bar; every other variable is declared anew on each bar. The function ``MS`` is called exactly once per
bar, at the top level (L58), so its ``var`` variables (L15-L20, L25) form one persistent set, and its two pivot calls
(L13-L14) run on every bar. The Pine call sites that keep state are objects here, called once per execution:

* ``Pivot`` for the pivot-high call of L13 (``ta.pivothigh`` on src_high, the highs, with swingSize bars on each
  side) and the pivot-low call of L14 (``ta.pivotlow`` on src_low, the lows, with the same widths);
* ``Extreme`` for the one-argument forms of ``ta.highest`` and ``ta.lowest`` at L77 (the length ``x`` alone). They
  read ``high`` and ``low``, and their length ``x`` changes from bar to bar. They sit at the top level, so they run
  on every bar and see every bar's value.

The only use of the history operator that computes is trigger one bar back (L147; active one bar back at L151 and
the colour history of L168 are display). It is one Python variable, set at the end of each bar to the value
``trigger`` ENDED that bar with.

Pine value rules used throughout (the spec's section 2): na is ``None`` in the bar loop and NaN in the outputs; a
comparison with na is false (``gt``, ``ge``, ``lt``, ``le``); in v6 a bool is never na; ``nz(x, y)`` is y when x is
na. The script's integers stay Python ints and its floats Python floats (IEEE double, every operation rounded once,
no fused multiply-add), computed in the script's order: L104 multiplies dist by 2 and divides by 3 with no
parentheses, which is (dist * 2) / 3, as Pine reads it.

The contract (identical in both ports, compared key by key)
-----------------------------------------------------------
``smb(o, h, l, c, v=None, *, swing_size=25, bos_conf_type="Candle Close", choch=True, **readings)`` returns a dict
with exactly the keys ``KEYS``, in that order, each an array of len(c) values, one per bar, bar 0 = the first bar
given, each the value at that bar's close. The names (the script's variable names in snake case), order and dtypes
of ``KEYS`` were aligned with the contract in port A's module docstring; its code was not read. Port A appeared
after this file's bar loop and tests were written. The alignment renamed the script's ``v`` to ``range``, reordered
the levels before the position, and dropped two series that follow from other keys: ``x`` (L76) = max(1, length) and
``trigger`` (L79, L101, L116) = 1 where ``high_broken`` or ``low_broken``, else 0. For an int series that can be na
(the two swing indexes), float64 with NaN is used:

=================  =======  ===================================================================================
key                dtype    value at bar t (the script's names; first possible value with the defaults)
=================  =======  ===================================================================================
piv_hi             float64  ``pivHi`` (L13): the pivot high of the highs with 25 bars on each side, i.e. the high of
                            bar t - 25 on the bar that confirms it as a swing high (strictly above the 25 highs on
                            each side), NaN elsewhere. NaN before bar 50
piv_lo             float64  ``pivLo`` (L14): the mirror with the lows (strictly below)
hh, lh             bool     ``hh`` / ``lh`` (L21-L32): a swing high is confirmed on this bar and labelled HH
                            (pivHi at or above the previous level prevHigh) or LH (otherwise; also the first
                            swing high, prevHigh being na). Computed, returned by ``MS``, never read (trap 14)
hl, ll             bool     ``hl`` / ``ll`` (L23-L42): the mirror for swing lows: HL when pivLo is at or above
                            the previous level prevLow, else LL (also the first swing low)
prev_swing         int8     ``prevSwing`` (L25-L42): 2 HH, 1 LH, -1 HL, -2 LL, the last label set (the low's when
                            both sides confirm on one bar); 0 before the first swing. Never read
prev_high          float64  ``prevHigh`` (L15, L33): the level, i.e. the last confirmed swing high, at the close.
                            NaN before the first (bar 50 at the earliest)
prev_low           float64  ``prevLow`` (L16, L43): the mirror
prev_high_index    float64  ``prevHighIndex`` (L17, L35): the bar index of that swing (its confirmation bar's
                            index minus swingSize), an exact integer; NaN before the first swing high
prev_low_index     float64  ``prevLowIndex`` (L18, L45): the mirror
high_active        bool     ``highActive`` (L19, L34, L52) at the close: the level is armed (not broken yet)
low_active         bool     ``lowActive`` (L20, L44, L55)
high_broken        bool     ``highBroken`` (L46, L50-L51): the BULLISH SIGNAL (the shape of L170, the alert
                            condition of L289): the close (high, with 'Wicks') is strictly above the armed level
low_broken         bool     ``lowBroken`` (L47, L53-L54): the BEARISH SIGNAL (L171, L290)
high_choch         bool     on a ``highBroken`` bar, the label of L65 reads "CHoCH": the previous break was bearish
                            and ``choch`` is on. False elsewhere, and on break bars whose label reads "BOS"
low_choch          bool     the mirror (L71): the previous break was bullish. On a bar with both breaks it is
                            true whenever ``choch`` is on (the bullish block of L63-L68 runs first)
prev_breakout_dir  int8     ``prevBreakoutDir`` (L60, L67, L73) at the close: +1 / -1, the side of the last break;
                            0 before the first. -1 after a bar with both breaks
length             int64    ``length`` (L61, L68, L74): on a break bar, t minus the broken swing's index (the
                            bearish one on a bar with both); 0 on every other bar. At least 26 on a break bar
range              float64  the script's ``v`` (L76-L77): with x = max(1, length), the one-argument highest of
                            length x minus the one-argument lowest of length x, i.e. the highest high minus the
                            lowest low of bars t - x + 1 .. t. On a break bar these are the bars after the swing
                            bar, through t (the swing bar itself is left out). On every other bar x = 1 and it is
                            high - low
dist               float64  ``dist`` (L78): range / 3, on every bar
tp, tp1, tp2, sl   float64  ``TP``, ``TP1``, ``TP2``, ``SL`` (L84-L87, L103-L106, L118-L121): the levels of the
                            latest signal. They are 0.0 before the first signal (the ``var`` initial value, not na)
active             int8     ``active`` (L81, L98, L113, L148) at the close: the script's position, +1 long, -1
                            short, 0 none (the bar colour of L168)
active1, active2   int8     ``active1`` / ``active2`` (L82-L83, L99-L100, L114-L115, L131, L134, L140, L143): the
                            trackers of TP1 and TP2: +1 / -1 while not hit, 0 once hit (or before the first signal).
                            The end of the position does not reset them (trap 9)
total              int64    ``total`` (L92, L102, L117): the number of signals so far (+2 on a bar with both)
tp1s, tp2s, tp3s   int64    the table's hit counters (L93-L95, L127-L143) so far: of TP (the far level), of TP1
                            and of TP2
=================  =======  ===================================================================================

In general (any ``swing_size`` S): the pivots, levels and labels from bar 2 S, a break from bar 2 S + 1, with a
``length`` of at least S + 1 (the confirmation bar cannot break its own swing, see trap 3 below).

The inputs are the chart's bars, oldest first, the bid OHLC. ``o`` is never read (nothing in the script reads
``open``), and ``v`` (volume) is never read either. Both are accepted so that every port of the study shares one
signature; ``v`` is checked for its shape only. Prices must be finite (Pine's handling of an na bar is not ported).
The script's inputs: ``swing_size`` (L6, ``swingSize``, an integer >= 1, an integral float accepted; the script sets
no minimum),
``bos_conf_type`` (L7, ``bosConfType``, one of ``BOS_TYPES``), and ``choch`` (L8, a bool; it changes only the label
text, i.e. ``high_choch`` / ``low_choch``). The two colour inputs (L9-L10) are display only and not accepted.

What is known when (no look-ahead)
----------------------------------
Every value at bar t is computed from bars 0 .. t only, so it is known at bar t's close and never changes afterwards.
There is no ``request.security``, no ``barstate`` branch outside the last-bar table, and no ``varip``. A swing is
used only from its confirmation bar on: the swing of bar s is known on bar s + S, its index is s, and its level can
break from bar s + S + 1 on. On TradingView the lines and labels are drawn back in time, from the swing bar and at
the midpoint, but only at the moment of the break (display). The ``alert()`` calls (L66, L72) fire intrabar on the
realtime bar; the signals of closed bars, all this study uses, are final. The counters do use the signal bar's own
high and low, which come before the close that made the signal (trap 9); that is the script's own bookkeeping, not a
look-ahead of the signals. ``tests/test_tradeiq3_ind_smb_b.py`` checks the absence of look-ahead by truncation.

The bar loop, in the script's order (the default readings)
----------------------------------------------------------
1. L13-L14: pivHi, pivLo of this bar (the swings of bar t - S, or na).
2. L26-L35: when pivHi is not na, it is labelled hh if it is at or above the previous level prevHigh (never while
   prevHigh is na), else lh; then it becomes the level prevHigh, the side is armed (highActive true) and
   prevHighIndex becomes t - S. A newer swing REPLACES the level even if the old one was never broken and even if it
   is lower, and re-arms the side.
3. L36-L45: the mirror for pivLo (hl if it is at or above the previous level prevLow, else ll).
4. L46-L55, AFTER steps 2-3: the break sources highSrc and lowSrc are both the close ('Candle Close'), or the high
   and the low ('Wicks'). highBroken holds when highSrc is strictly above prevHigh and the side is armed
   (highActive), which then becomes false; lowBroken likewise, with lowSrc strictly below prevLow and lowActive. So a
   level breaks once, and on a bar that confirms a new swing the test is against the new level: a first close above
   the OLD level on that bar is lost (trap 3).
5. L61-L74: length starts at 0 on every bar; on a bullish break the label text (CHoCH when prevBreakoutDir is -1
   and ``choch`` is on), then prevBreakoutDir becomes 1 and length becomes t minus prevHighIndex; then on a bearish
   break the mirror (it runs second).
6. L76-L78: x = max(1, length); v, the key ``range``, is the highest high of the last x bars minus the lowest low of
   the last x bars; dist is a third of v.
7. L79-L121: trigger starts at 0 on every bar. On a bullish break the three trackers active, active1 and active2
   become 1, trigger becomes 1 and total grows by one; with level = prevHigh: TP = level + dist, TP1 = level +
   (dist * 2) / 3, TP2 = level + (dist * 1) / 3, SL = level - dist / 1 (RR is 1, L80). On a bearish break the mirror
   (-1; level = prevLow, TP = level - dist, ..., SL = level + dist / 1); it runs second and wins.
8. L127-L143, on every bar, the signal bar included: while active is 1, a high above TP adds one to tp1s (active
   stays); while active1 is 1, a high above TP1 adds one to tp2s and sets active1 to 0; while active2 is 1, a high
   above TP2 adds one to tp3s and sets active2 to 0; then the mirrors for -1, with a low below TP, TP1, TP2.
9. L147-L148: active becomes 0 when it is 1 and the high is above TP or the low below SL, or when it is -1 and the
   low is below TP or the high above SL, unless trigger is nonzero on this bar and was 0 on the bar before (a signal
   bar after a bar without one). On bar 0 the previous bar's trigger is na, the comparison is false and the
   exception does not apply (moot: no signal is possible before bar 2 S + 1).

The Pine readings (each a keyword argument; the default is the script as written)
---------------------------------------------------------------------------------
``READINGS`` lists them with their values, the script's first. The numbers in brackets are the spec's traps
(section 8). The alternatives exist to measure what a misreading would change, and to check that the reconciliation
catches a misread port. None of them is a reading the study may choose.

1. ``ties="strict"`` [1]. TradingView does not document how ``ta.pivothigh`` / ``ta.pivotlow`` treat ties. The house
   reading (studies 2-3; PREREG reading 14) is strict on both sides: the candidate must beat all 2 S neighbours.
   "left": an equal value passes on the older side; "right": on the newer side; "both": on both sides. The same rule
   applies to highs and lows.
2. ``pivot_at="confirmation"`` [2]. The swing of bar s exists from bar s + S on, with the index s. "pivot": the swing
   is installed on its own bar s, with the index s. That reads bars s + 1 .. s + S before they close: it is a
   LOOK-AHEAD of S bars, kept only to show that the truncation test catches it. With it, the last S bars can hold no
   swing.
3. ``order="update"`` [3]. The swing blocks (L26-L45) run before the break tests (L46-L55). "test": the break tests
   run first, against the level as the previous bar left it, and the swing blocks after them. This is the script with
   L46-L55 moved above L26 and nothing else changed. So on a bar that both breaks the old level and confirms a new
   swing, the break's line, span and levels (steps 5-7) use the NEW swing's level and index, which the main body
   reads from ``MS``'s return values.
4. ``replace="always"`` [4]. Every confirmed swing replaces the level of its side and re-arms it. "extreme": an armed
   level is replaced only by a swing at or beyond it (``>=`` for a high, ``<=`` for a low), and a broken level by any
   swing; only a swing that would make the armed level less extreme is refused, and an equal one replaces it as in
   the script (L33-L35, L43-L45). This tie rule is the reconciled one (``porting/smb.md``); the first draft kept the
   older level on a tie. "first": an armed level is never replaced; a new swing replaces only a broken level (or the
   initial na). The HH / LH (HL / LL) labels are computed for every confirmed swing under every value.
5. ``rearm=False`` [5]. A broken level stays disarmed until the next swing of its side. True: it re-arms at the close
   of any later bar on which its break condition fails (for the bullish side with 'Candle Close': a close back at or
   below the level), so a later close beyond it is a new signal.
6. ``break_strict=True`` [6]. The break tests of L50 and L53 are strict (highSrc above prevHigh, lowSrc below
   prevLow): a close exactly on the level does not break it. False: ``>=`` and ``<=``.
7. ``window="after_swing"`` [7]. x = t - swing index, so the window t - x + 1 .. t leaves out the swing bar.
   "with_swing": on a break bar x = length + 1, so the window starts at the swing bar (off the break bars, x = 1 as
   in the script). For a bullish break the swing bar's high is the broken level, below the breaking bar's high, so
   only the swing bar's low can change the range (and its high for a bearish break).
8. ``range_src="high_low"`` [7]. The one-argument ``ta.highest`` / ``ta.lowest`` read ``high`` and ``low``. "close":
   both read ``close``.
9. ``level_ops="script"`` [8]. TP1 = level +- (dist * 2) / 3, TP2 = level +- (dist * 1) / 3, SL = level -+ dist / 1,
   in the script's order of operations. "factor": TP1 = level +- dist * (2 / 3), TP2 = level +- dist * (1 / 3) (the
   constants rounded first), SL = level -+ dist. It differs in the last bit on some signals.
10. ``stats="script"`` [9]. The counters run on every bar, the signal bar included (its high and low come before the
    close that made the signal), tp1s can count twice for one signal (on the signal bar and on the bar that ends the
    position), and the end of the position (step 9) leaves active1 / active2 armed. "trade": the table read as trade
    win rates. The counters (step 8) are skipped on signal bars, and the end of the position also sets active1 and
    active2 to 0. Within a bar the script's order is kept: the targets are counted before the end test.
11. ``end_test="script"`` [10]. Step 9 is skipped on a signal bar whose previous bar had no signal, and runs on a
    signal bar right after another signal bar. "always_skip": it is skipped on every signal bar.
12. ``equal_label="higher"`` [14]. An equal swing counts as HH / HL (``>=``, L27, L37). "lower": as LH / LL, the
    Market Structure Dashboard's convention (studies 2-3). It changes only hh, lh, hl, ll and prev_swing.

The spec's other traps leave no choice. With both breaks on one bar (possible with 'Wicks' only) the bullish block
runs, then the bearish block overrides active, the levels, length and prevBreakoutDir, and total grows by 2 [11].
CHoCH is label text only [12]. ``alert()`` fires intrabar in real time and is irrelevant on history [13]. Where the
data start decides which swings exist first [15]: the bars given are the chart.

What the readings change on our bars
------------------------------------
Measured on 29 Nov 2026 with this file on the study's 1H, 4H and 1D bars of both symbols, from
``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``. Gold has 63,998 / 17,297 / 2,796 bars
from 2016-01-03, and BTC 77,495 / 19,390 / 3,233 bars from 2018-01-01, all to 2026-11-13 00:00 UTC. These are
indicator values and event counts only; no rule was run. An "event" is a ``high_broken`` or ``low_broken`` bar
(bar, side). An event "moves" when the other reading does not have it on the same bar and side.

* The script's events, bullish + bearish: gold 1H 372 + 336 = 708, 4H 107 + 74 = 181, 1D 19 + 15 = 34; BTC 1H
  456 + 416 = 872, 4H 122 + 102 = 224, 1D 18 + 15 = 33.
  - Per year from 2021-01-01: gold 65.5 (1H), 17.6 (4H) and 3.1 (1D); BTC 97.2, 26.6 and 4.3.
  - 43-50 % of them are labelled CHoCH.
  - The span from the swing bar to the event bar is at least 26 bars on every series (S + 1, by construction). The
    median is 41.5-49 bars: on 4H, 47 (gold) and 49 (BTC), or 46 and 49.5 for the events from 2021. The longest
    span is 121-254 bars.
* Facts that hold on all six series:
  - With 'Candle Close' no bar breaks both sides.
  - No signal bar follows another signal bar, so the exception of L147 never has to tell two signals apart.
  - No two events of one side fall on adjacent bars.
  - No close is ever exactly on an armed level. The closest is 0.009 USD (gold 4H, 2.8e-6 of the price), so reading
    6 changes nothing.
  - No swing equals the previous level of its side, so reading 12 changes nothing.
* Reading 1 (ties). The six series hold one tie: two equal gold 1H lows (1570.919 at 2020-01-31 01:00 and 02:00
  UTC).
  - "right" makes the first of them a swing low, "left" the second, "both" both.
  - Each alternative moves one bearish event from 2020-02-04 13:00 to 08:00 UTC. Nothing else changes on any series.
* Reading 2 ("pivot", the look-ahead) removes events and adds none: gold 74 of 708 (1H), 21 of 181 (4H), 1 of 34
  (1D); BTC 117 of 872, 27 of 224, 4 of 33. A swing replaces its side's level S bars earlier, which cancels the old
  level's breaks in those bars. The events both readings share keep their levels.
* Reading 3 ("test") adds one event on each 1H series, the swallowed breaks, and none on 4H or 1D:
  - gold, 2018-08-10 14:00 UTC: a close of 1216.332 above the old level 1216.098, on the bar that confirmed a swing
    high of 1217.244;
  - BTC, 2024-03-28 14:00 UTC: a close of 71497.23 above 71488.21, on the bar that confirmed 71656.94.
* Under reading 4 there are only 5-39 % as many events as in the script:
  - "extreme": gold 68 / 37 / 12 events (1H / 4H / 1D), BTC 45 / 24 / 13;
  - "first": gold 68 / 37 / 13, BTC 46 / 24 / 13;
  - each also adds 3-31 events the script does not have;
  - on gold 4H there is no bearish event at all, because the first swing low (January 2016) stays armed to the end.
* Reading 5 (re-arm) gives 1.8-2.4 times as many events (gold 1,412 / 329 / 80, BTC 1,767 / 443 / 64), the
  script's included.
* Readings 7 and 8 move no event; they change only the range and the four levels:
  - "with_swing" changes 0-24 events per series (gold 9 / 1 / 0, BTC 24 / 8 / 1): those whose swing bar's own low
    (for a bullish break) or high (bearish) is the extreme of the window;
  - "close" changes every event.
* Reading 9 ("factor") changes TP1 of 3 BTC 4H events in the last bit, and nothing else on any series.
* Reading 10 ("trade") changes only the counters and the trackers. On 4H, gold's tp1s / tp2s / tp3s become 113 / 141 /
  165 instead of 119 / 155 / 176, and BTC's 153 / 177 / 205 instead of 172 / 186 / 214.
* Readings 6, 11 and 12 change nothing (see above).
* The input 'Wicks' (an input, not a reading) gives gold 805 / 202 / 37 events and BTC 1,027 / 254 / 37. The only bars
  that break both sides are 2 on each 1H series (none on 4H or 1D).
* The script's table on the last bar (biased up by trap 9; not trade results):
  - 4H: "TP1 / TP2 / TP3 Win Rate" 97.2 / 85.6 / 65.7 % of 181 signals on gold, 95.5 / 83.0 / 76.8 % of 224 on BTC;
  - read as trade win rates (``stats="trade"``): 91.2 / 77.9 / 62.4 % and 91.5 / 79.0 / 68.3 %;
  - on BTC 1D the far target's rate (87.9 %) is above the middle one's (81.8 %), because tp1s counts some signals
    twice.

Outside the contract
--------------------
``breaks(r)`` is the event table: (bar, side, level, swing index, span, label) per break, the bullish one first on a
bar with both. ``stats_table(r)`` is the table of L179-L285 as the last bar shows it (the three rates of L191-L193
under the script's shifted names). ``READINGS``, ``BOS_TYPES`` and ``DEFAULTS`` list the accepted values.
``Pivot``, ``pivot_test`` and ``Extreme`` are the call sites, usable on their own (the tests do). The script's
``x`` and ``trigger`` are computed in the bar loop (trigger one bar back decides L147) but are not keys (see the
contract).

Port A's docstring names its readings differently (only the keys were aligned). Port A calls them ``pivot_bar``,
``order`` "update_first" / "test_first", ``replace`` "when_broken", ``rearm`` "next_swing" / "pullback",
``break_cmp``, ``range_window``, ``level_arith`` "fractions", ``position_end`` and ``swing_eq``; it has no ``stats``
reading (``stats="trade"`` is outside the shared contract). The reconciliation (``tests/test_tradeiq3_ind_smb.py``,
``porting/smb.md``) pairs the names and settled the two alternatives the drafts read differently:
- "extreme" on a tie: an equal swing replaces the armed level (port A's draft; this file was changed);
- "test" / "test_first": the break's span, range and levels come from the new swing, as moving L46-L55 above L26
  does literally (this file's draft; port A was changed).
"""

from __future__ import annotations

import math
from typing import Dict, List, Sequence, Tuple

import numpy as np

__all__ = [
    "KEYS", "FLOAT_KEYS", "BOOL_KEYS", "INT8_KEYS", "INT64_KEYS", "DTYPES",
    "NAN", "DEFAULTS", "BOS_TYPES", "READINGS",
    "is_na", "nz", "gt", "ge", "lt", "le",
    "pivot_test", "Pivot", "Extreme",
    "smb", "breaks", "stats_table",
]

NAN = float("nan")

KEYS = ("piv_hi", "piv_lo", "hh", "lh", "hl", "ll", "prev_swing",
        "prev_high", "prev_low", "prev_high_index", "prev_low_index", "high_active", "low_active",
        "high_broken", "low_broken", "high_choch", "low_choch", "prev_breakout_dir",
        "length", "range", "dist", "tp", "tp1", "tp2", "sl", "active", "active1", "active2",
        "total", "tp1s", "tp2s", "tp3s")

FLOAT_KEYS = ("piv_hi", "piv_lo", "prev_high", "prev_low", "prev_high_index", "prev_low_index", "range", "dist",
              "tp", "tp1", "tp2", "sl")
BOOL_KEYS = ("hh", "lh", "hl", "ll", "high_active", "low_active", "high_broken", "low_broken", "high_choch",
             "low_choch")
INT8_KEYS = ("prev_swing", "prev_breakout_dir", "active", "active1", "active2")
INT64_KEYS = ("length", "total", "tp1s", "tp2s", "tp3s")
DTYPES = {**{k: np.float64 for k in FLOAT_KEYS}, **{k: np.bool_ for k in BOOL_KEYS},
          **{k: np.int8 for k in INT8_KEYS}, **{k: np.int64 for k in INT64_KEYS}}

DEFAULTS = {"swing_size": 25, "bos_conf_type": "Candle Close", "choch": True}     # L6-L8

BOS_TYPES = ("Candle Close", "Wicks")                                             # L7's options

# keyword -> its values, the script's reading first
READINGS: Dict[str, tuple] = {
    "ties": ("strict", "left", "right", "both"),
    "pivot_at": ("confirmation", "pivot"),
    "order": ("update", "test"),
    "replace": ("always", "extreme", "first"),
    "rearm": (False, True),
    "break_strict": (True, False),
    "window": ("after_swing", "with_swing"),
    "range_src": ("high_low", "close"),
    "level_ops": ("script", "factor"),
    "stats": ("script", "trade"),
    "end_test": ("script", "always_skip"),
    "equal_label": ("higher", "lower"),
}


# ───────────────────────────── Pine values (na is None) ─────────────────────────────

def is_na(x) -> bool:
    """``na(x)``: None (or NaN) is Pine's na."""
    return x is None or x != x


def nz(x, y=0):
    """``nz(x, y)``: y when x is na."""
    return y if is_na(x) else x


def gt(a, b) -> bool:
    """``a > b``; false when either is na."""
    return not (is_na(a) or is_na(b)) and a > b


def ge(a, b) -> bool:
    """``a >= b``; false when either is na."""
    return not (is_na(a) or is_na(b)) and a >= b


def lt(a, b) -> bool:
    """``a < b``; false when either is na."""
    return not (is_na(a) or is_na(b)) and a < b


def le(a, b) -> bool:
    """``a <= b``; false when either is na."""
    return not (is_na(a) or is_na(b)) and a <= b


def _eq(a, b) -> bool:
    """``a == b``; false when either is na (L147's test of the previous bar's trigger against 0, on bar 0)."""
    return not (is_na(a) or is_na(b)) and a == b


def _beyond(src, level, side: int, strict: bool) -> bool:
    """The comparison of L50 (side +1: highSrc strictly above prevHigh) or L53 (side -1: lowSrc strictly below
    prevLow); ``>=`` / ``<=`` when not ``strict`` (reading 6). False while the level is na."""
    if side == 1:
        return gt(src, level) if strict else ge(src, level)
    return lt(src, level) if strict else le(src, level)


# ───────────────────────────── argument checks ─────────────────────────────

def _is_int(x) -> bool:
    return isinstance(x, (int, np.integer)) and not isinstance(x, (bool, np.bool_))


def _length(n, name: str) -> int:
    """An integer >= 1. An integral float is accepted (the house convention of studies 2-4); a bool, a fractional
    float or a string is not."""
    ok = _is_int(n) or (isinstance(n, (float, np.floating)) and math.isfinite(float(n)) and float(n).is_integer())
    if not (ok and int(n) >= 1):
        raise ValueError(f"{name}: an integer >= 1 is expected, got {n!r}")
    return int(n)


def _flag(x, name: str) -> bool:
    if not isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: True or False is expected, got {x!r}")
    return bool(x)


def _reading(name: str, value):
    """One of READINGS[name], matched by kind as well as by value (1 does not pass for True)."""
    allowed = READINGS[name]
    is_bool = isinstance(value, (bool, np.bool_))
    for a in allowed:
        if isinstance(a, bool):
            ok = is_bool and bool(value) == a
        else:
            ok = isinstance(value, str) and value == a
        if ok:
            return a
    raise ValueError(f"{name}: one of {allowed!r} is expected, got {value!r}")


def _prices(o, h, l, c, v):
    arrs = []
    for name, x in (("o", o), ("h", h), ("l", l), ("c", c)):
        a = np.asarray(x, dtype=np.float64)
        if a.ndim != 1:
            raise ValueError(f"{name}: a 1-D array is expected, got shape {a.shape}")
        if not np.all(np.isfinite(a)):
            raise ValueError(f"{name}: every price must be finite (Pine's handling of an na bar is not ported)")
        arrs.append(a)
    if len({a.size for a in arrs}) != 1:
        raise ValueError("o, h, l, c: equal lengths are expected")
    if v is not None:
        vv = np.asarray(v, dtype=np.float64)
        if vv.ndim != 1 or vv.size != arrs[0].size:
            raise ValueError("v: None or a 1-D array as long as the prices is expected (it is not read)")
    return arrs


# ───────────────────────────── Pine call sites ─────────────────────────────

def _beats(x: float, y: float, mode: str, equal_ok: bool) -> bool:
    if mode == "high":
        return x > y or (equal_ok and x == y)
    return x < y or (equal_ok and x == y)


def pivot_test(src: Sequence[float], cand: int, left: int, right: int, mode: str, ties: str = "strict"):
    """
    The test of ``ta.pivothigh(src, left, right)`` (``mode="high"``) or ``ta.pivotlow`` (``mode="low"``) for the
    candidate ``src[cand]``: its value if it beats each of the ``left`` values before it (``src[cand - left ..
    cand - 1]``, the OLDER side) and each of the ``right`` values after it (``src[cand + 1 .. cand + right]``, the
    NEWER side), else None (na). "Beats" is ``>`` for "high" and ``<`` for "low"; ``ties`` lets an equal value pass
    on the older side ("left"), the newer side ("right") or both ("both"). None when the window leaves ``src``.
    """
    if cand - left < 0 or cand + right > len(src) - 1:
        return None
    x = src[cand]
    older_ok = ties in ("left", "both")
    newer_ok = ties in ("right", "both")
    for i in range(1, left + 1):
        if not _beats(x, src[cand - i], mode, older_ok):
            return None
    for j in range(1, right + 1):
        if not _beats(x, src[cand + j], mode, newer_ok):
            return None
    return x


class Pivot:
    """
    ``ta.pivothigh(source, left, right)`` (``mode="high"``) or ``ta.pivotlow`` (``mode="low"``) at ONE call site. Each
    call passes the source's value of the current bar; the result is the value of the bar ``right`` executions back
    if it passes ``pivot_test`` against its neighbours, else None. None while the call site has seen fewer than
    left + right + 1 values (bar_index < left + right for a call that runs on every bar).
    """

    def __init__(self, left: int, right: int, mode: str, ties: str = "strict"):
        if mode not in ("high", "low"):
            raise ValueError(f"mode: 'high' or 'low', got {mode!r}")
        if ties not in READINGS["ties"]:
            raise ValueError(f"ties: one of {READINGS['ties']!r}, got {ties!r}")
        self.left = _length(left, "left")
        self.right = _length(right, "right")
        self.mode, self.ties = mode, ties
        self.src: List[float] = []

    def __call__(self, x: float):
        self.src.append(x)
        return pivot_test(self.src, len(self.src) - 1 - self.right, self.left, self.right, self.mode, self.ties)


class Extreme:
    """
    The one-argument ``ta.highest(length)`` (``mode="max"``; its source is ``high``) or ``ta.lowest(length)``
    (``mode="min"``; ``low``) at ONE call site, with a length that may change from one execution to the next. Each call
    passes the source's current value and this execution's length; the result is the max (min) of the last ``length``
    values the call site has seen, the current one included (bars t - length + 1 .. t for a call that runs on every
    bar), or None when it has seen fewer than ``length`` values.
    """

    def __init__(self, mode: str):
        if mode not in ("max", "min"):
            raise ValueError(f"mode: 'max' or 'min', got {mode!r}")
        self.mode = mode
        self.src: List[float] = []

    def __call__(self, x: float, length: int):
        self.src.append(x)
        n = _length(length, "length")
        if n > len(self.src):
            return None
        r = self.src[len(self.src) - n]
        for y in self.src[len(self.src) - n + 1:]:
            if (y > r) if self.mode == "max" else (y < r):
                r = y
        return r


# ───────────────────────────── the script ─────────────────────────────

def smb(o, h, l, c, v=None, *, swing_size=25, bos_conf_type="Candle Close", choch=True,
        ties="strict", pivot_at="confirmation", order="update", replace="always", rearm=False, break_strict=True,
        window="after_swing", range_src="high_low", level_ops="script", stats="script", end_test="script",
        equal_label="higher") -> Dict[str, np.ndarray]:
    """Smart Money Breakout Signals [AlgoAlpha] on the bars (o, h, l, c), oldest first: the contract of the module
    docstring, a dict with the keys ``KEYS``, every array of len(c). The keywords after ``choch`` are the readings of
    ``READINGS`` (the defaults are the script as written). Each statement cites the Pine line it transcribes."""
    _, H, Lo, C = _prices(o, h, l, c, v)
    n = C.size
    S = _length(swing_size, "swing_size")
    if not (isinstance(bos_conf_type, str) and bos_conf_type in BOS_TYPES):
        raise ValueError(f"bos_conf_type: one of {BOS_TYPES!r} is expected, got {bos_conf_type!r}")
    show_choch = _flag(choch, "choch")
    ties = _reading("ties", ties)
    pivot_at = _reading("pivot_at", pivot_at)
    order = _reading("order", order)
    replace = _reading("replace", replace)
    rearm = _reading("rearm", rearm)
    break_strict = _reading("break_strict", break_strict)
    window = _reading("window", window)
    range_src = _reading("range_src", range_src)
    level_ops = _reading("level_ops", level_ops)
    stats = _reading("stats", stats)
    end_test = _reading("end_test", end_test)
    equal_label = _reading("equal_label", equal_label)

    highs = [float(x) for x in H]
    lows = [float(x) for x in Lo]
    closes = [float(x) for x in C]

    ph_site = Pivot(S, S, "high", ties)                     # L13: pivot high of src_high with swingSize bars a side
    pl_site = Pivot(S, S, "low", ties)                      # L14: pivot low of src_low, the same widths
    hi_site = Extreme("max")                                # L77: the one-argument highest, which reads high
    lo_site = Extreme("min")                                # L77: the one-argument lowest, which reads low

    # MS's var state (L15-L20, L25): one persistent set, MS being called once per bar (L58)
    prev_high = None                                        # L15: prevHigh, a persistent float, na at first
    prev_low = None                                         # L16: prevLow, the same
    prev_high_index = None                                  # L17: prevHighIndex, a persistent int, na at first
    prev_low_index = None                                   # L18: prevLowIndex, the same
    high_active = False                                     # L19: highActive, a persistent bool, false at first
    low_active = False                                      # L20: lowActive, the same
    prev_swing = 0                                          # L25: prevSwing, a persistent int, 0 at first
    # the main body's var state
    prev_breakout_dir = 0                                   # L60: prevBreakoutDir, a persistent int, 0 at first
    active = 0                                              # L81: active, persistent, 0 at first
    active1 = 0                                             # L82
    active2 = 0                                             # L83
    TP = 0.0                                                # L84: TP, persistent, 0.0 at first
    TP1 = 0.0                                               # L85
    TP2 = 0.0                                               # L86
    SL = 0.0                                                # L87
    total = 0                                               # L92: total, persistent, 0 at first
    tp1s = 0                                                # L93
    tp2s = 0                                                # L94
    tp3s = 0                                                # L95
    trigger_1 = None                                        # trigger one bar back (L147): na on bar 0

    out = {k: np.zeros(n, dtype=DTYPES[k]) for k in KEYS}
    for k in FLOAT_KEYS:
        out[k][:] = np.nan

    candle_close = bos_conf_type == "Candle Close"

    for t in range(n):
        bar_index = t
        high, low, close = highs[t], lows[t], closes[t]

        # ── MS (L12-L56), called at L58 with swingSize, the bar index, bosConfType, enms on, the close, high and low ──
        if pivot_at == "confirmation":
            piv_hi = ph_site(high)                          # L13
            piv_lo = pl_site(low)                           # L14
            swing_index = bar_index - S                     # L35 / L45: src_BI (the bar index) minus swingSize
        else:                                               # LOOK-AHEAD reading: the swing on its own bar
            piv_hi = pivot_test(highs, t, S, S, "high", ties)
            piv_lo = pivot_test(lows, t, S, S, "low", ties)
            swing_index = bar_index
        hh = False                                          # L21
        lh = False                                          # L22
        hl = False                                          # L23
        ll = False                                          # L24
        high_broken = False                                 # L46
        low_broken = False                                  # L47
        high_src = close if candle_close else high          # L48
        low_src = close if candle_close else low            # L49

        if order == "test":                                 # reading 3: L46-L55 moved above L26
            if _beyond(high_src, prev_high, 1, break_strict) and high_active:
                high_broken = True                          # L51
                high_active = False                         # L52
            if _beyond(low_src, prev_low, -1, break_strict) and low_active:
                low_broken = True                           # L54
                low_active = False                          # L55

        if not is_na(piv_hi):                               # L26: pivHi not na, and enms (true at L58)
            if ge(piv_hi, prev_high) if equal_label == "higher" else gt(piv_hi, prev_high):   # L27
                hh = True                                   # L28
                prev_swing = 2                              # L29
            else:                                           # L30
                lh = True                                   # L31
                prev_swing = 1                              # L32
            if (replace == "always" or not high_active
                    or (replace == "extreme" and ge(piv_hi, prev_high))):   # reading 4 (always true by default)
                prev_high = piv_hi                          # L33
                high_active = True                          # L34
                prev_high_index = swing_index               # L35
        if not is_na(piv_lo):                               # L36
            if ge(piv_lo, prev_low) if equal_label == "higher" else gt(piv_lo, prev_low):     # L37
                hl = True                                   # L38
                prev_swing = -1                             # L39
            else:                                           # L40
                ll = True                                   # L41
                prev_swing = -2                             # L42
            if (replace == "always" or not low_active
                    or (replace == "extreme" and le(piv_lo, prev_low))):
                prev_low = piv_lo                           # L43
                low_active = True                           # L44
                prev_low_index = swing_index                # L45

        if order == "update":                               # L50-L55, after the swing blocks
            if _beyond(high_src, prev_high, 1, break_strict) and high_active:    # L50; its enms term is true
                high_broken = True                          # L51
                high_active = False                         # L52
            if _beyond(low_src, prev_low, -1, break_strict) and low_active:      # L53
                low_broken = True                           # L54
                low_active = False                          # L55

        if rearm:                                           # reading 5: re-arm when the break condition fails
            if (not high_active and not high_broken and not is_na(prev_high)
                    and not _beyond(high_src, prev_high, 1, break_strict)):
                high_active = True
            if (not low_active and not low_broken and not is_na(prev_low)
                    and not _beyond(low_src, prev_low, -1, break_strict)):
                low_active = True
        # L56 returns twelve values: the four labels (hh, ll, lh, hl, in that order), then the two break flags, the
        # two swing indexes, the two pivots and the two levels, each pair high first; L58 binds them to the globals
        # of the same names.

        # ── the break's label and span (L60-L74) ──
        length = 0                                          # L61
        high_choch = False
        low_choch = False
        if high_broken:                                     # L63
            high_choch = prev_breakout_dir == -1 and show_choch     # L65: the label reads CHoCH, else BOS
            prev_breakout_dir = 1                           # L67
            length = bar_index - prev_high_index            # L68
        if low_broken:                                      # L69
            low_choch = prev_breakout_dir == 1 and show_choch       # L71
            prev_breakout_dir = -1                          # L73
            length = bar_index - prev_low_index             # L74

        # ── the range (L76-L78) ──
        x = max(1, nz(length))                              # L76: the larger of 1 and length (na as 0)
        if window == "with_swing" and (high_broken or low_broken):
            x = length + 1                                  # reading 7: the window starts at the swing bar
        hv = hi_site(close if range_src == "close" else high, x)    # L77: the highest of the last x bars
        lv = lo_site(close if range_src == "close" else low, x)     # L77: the lowest of the last x bars
        v_ = None if is_na(hv) or is_na(lv) else hv - lv    # L77: v, the highest minus the lowest
        dist = None if is_na(v_) else v_ / 3                # L78: dist, a third of v
        trigger = 0                                         # L79
        RR = 1                                              # L80

        # ── the script's levels (L97-L125) ──
        if high_broken:                                     # L97
            active = 1                                      # L98
            active1 = 1                                     # L99
            active2 = 1                                     # L100
            trigger = 1                                     # L101
            total += 1                                      # L102
            TP = prev_high + dist                           # L103
            if level_ops == "script":
                TP1 = prev_high + (dist * 2) / 3            # L104, no parentheses there: the product first
                TP2 = prev_high + (dist * 1) / 3            # L105, likewise
                SL = prev_high - dist / RR                  # L106
            else:                                           # reading 9
                TP1 = prev_high + dist * (2 / 3)
                TP2 = prev_high + dist * (1 / 3)
                SL = prev_high - dist
        if low_broken:                                      # L112
            active = -1                                     # L113
            active1 = -1                                    # L114
            active2 = -1                                    # L115
            trigger = 1                                     # L116
            total += 1                                      # L117
            TP = prev_low - dist                            # L118
            if level_ops == "script":
                TP1 = prev_low - (dist * 2) / 3             # L119
                TP2 = prev_low - (dist * 1) / 3             # L120
                SL = prev_low + dist / RR                   # L121
            else:
                TP1 = prev_low - dist * (2 / 3)
                TP2 = prev_low - dist * (1 / 3)
                SL = prev_low + dist

        # ── the table's counters (L127-L143), on every bar ──
        if stats == "script" or trigger == 0:               # reading 10 ("trade": not on a signal bar)
            if active == 1 and high > TP:                   # L127
                tp1s += 1                                   # L128
            if active1 == 1 and high > TP1:                 # L129
                tp2s += 1                                   # L130
                active1 = 0                                 # L131
            if active2 == 1 and high > TP2:                 # L132
                tp3s += 1                                   # L133
                active2 = 0                                 # L134
            if active == -1 and low < TP:                   # L136
                tp1s += 1                                   # L137
            if active1 == -1 and low < TP1:                 # L138
                tp2s += 1                                   # L139
                active1 = 0                                 # L140
            if active2 == -1 and low < TP2:                 # L141
                tp3s += 1                                   # L142
                active2 = 0                                 # L143

        # ── the end of the script's position (L147-L148) ──
        hit = ((active == 1 and high > TP) or (active == 1 and low < SL)
               or (active == -1 and low < TP) or (active == -1 and high > SL))
        if end_test == "script":
            exempt = trigger != 0 and _eq(trigger_1, 0)     # L147: trigger nonzero now and 0 on the bar before
        else:                                               # reading 11
            exempt = trigger != 0
        if hit and not exempt:
            active = 0                                      # L148
            if stats == "trade":                            # reading 10: the trackers end with the position
                active1 = 0
                active2 = 0

        trigger_1 = trigger                                 # the next bar's trigger one bar back

        out["piv_hi"][t] = nz(piv_hi, NAN)
        out["piv_lo"][t] = nz(piv_lo, NAN)
        out["hh"][t] = hh
        out["lh"][t] = lh
        out["hl"][t] = hl
        out["ll"][t] = ll
        out["prev_swing"][t] = prev_swing
        out["prev_high"][t] = nz(prev_high, NAN)
        out["prev_low"][t] = nz(prev_low, NAN)
        out["prev_high_index"][t] = NAN if is_na(prev_high_index) else float(prev_high_index)
        out["prev_low_index"][t] = NAN if is_na(prev_low_index) else float(prev_low_index)
        out["high_active"][t] = high_active
        out["low_active"][t] = low_active
        out["high_broken"][t] = high_broken
        out["low_broken"][t] = low_broken
        out["high_choch"][t] = high_choch
        out["low_choch"][t] = low_choch
        out["prev_breakout_dir"][t] = prev_breakout_dir
        out["length"][t] = length
        out["range"][t] = nz(v_, NAN)                       # the script's v
        out["dist"][t] = nz(dist, NAN)
        out["tp"][t] = TP
        out["tp1"][t] = TP1
        out["tp2"][t] = TP2
        out["sl"][t] = SL
        out["active"][t] = active
        out["active1"][t] = active1
        out["active2"][t] = active2
        out["total"][t] = total
        out["tp1s"][t] = tp1s
        out["tp2s"][t] = tp2s
        out["tp3s"][t] = tp3s
    return {k: out[k] for k in KEYS}


# ───────────────────────────── outside the contract ─────────────────────────────

def breaks(r: Dict[str, np.ndarray]) -> List[Tuple[int, int, float, int, int, str]]:
    """
    The event table: one (bar, side, level, swing_index, span, label) per break, in the script's order (on a bar with
    both, the bullish one first). side is +1 for ``high_broken`` (level ``prev_high``, index ``prev_high_index``) and
    -1 for ``low_broken`` (``prev_low``, ``prev_low_index``); span = bar - swing_index; label is "CHoCH" or "BOS"
    (``high_choch`` / ``low_choch``). The level and index are the script's variables at the bar's close: under
    ``order="test"``, on a bar that also confirms a new swing of that side, they are the new swing's.
    """
    rows = []
    for t in range(len(r["high_broken"])):
        for side, flag, lvl, idx, lab in ((1, "high_broken", "prev_high", "prev_high_index", "high_choch"),
                                          (-1, "low_broken", "prev_low", "prev_low_index", "low_choch")):
            if bool(r[flag][t]):
                i = int(r[idx][t])
                rows.append((t, side, float(r[lvl][t]), i, t - i, "CHoCH" if bool(r[lab][t]) else "BOS"))
    return rows


def stats_table(r: Dict[str, np.ndarray]) -> Dict[str, float]:
    """
    The statistics table of L179-L285 as it stands on the last bar given: "Total Signals" = total (L226);
    each rate a count divided by total, times 100: "TP1 Win Rate" from tp3s (the 1/9 level, L193 shown at L244),
    "TP2 Win Rate" from tp2s (L192, L262), "TP3 Win Rate" from tp1s (the far level, L191, L281): the script's shifted
    names. A rate is NaN when total is 0 (the cell then reads "No Trades"). The text format (at most two decimals,
    then a percent sign) is display and is not ported. An empty input gives total 0.
    """
    if len(r["total"]) == 0:
        total, tp1s, tp2s, tp3s = 0, 0, 0, 0
    else:
        total, tp1s, tp2s, tp3s = (int(r[k][-1]) for k in ("total", "tp1s", "tp2s", "tp3s"))
    t1_rate = (tp1s / total) * 100.0 if total > 0 else NAN          # L191
    t2_rate = (tp2s / total) * 100.0 if total > 0 else NAN          # L192
    t3_rate = (tp3s / total) * 100.0 if total > 0 else NAN          # L193
    return {"Total Signals": float(total), "TP1 Win Rate": t3_rate, "TP2 Win Rate": t2_rate, "TP3 Win Rate": t1_rate}
