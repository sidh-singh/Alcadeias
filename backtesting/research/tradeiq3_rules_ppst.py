"""
Pivot Point SuperTrend (LonesomeTheBlue) as rules (study 4, TradeIQ video 3, PREREG section 6.2): the ppst module of
the driver (``tradeiq3.py``), with ``variants(symbol)``, ``build(variant, ctx)``, ``describe(variant)``,
``warm(ctx, variants)`` and ``plan_counts(symbol)``; what the combo module reads of PPST, ``main_signal(ctx, tf)`` (its
events) and ``lines(ctx, tf)`` (TUp and TDown, XTL's levels); the series of the warm-up rule it owns (3.5, registered at
import); and the extras of the two claims whose measurement names the PPST port or the PPST episodes: claims 26 and 27
(8.2, 8.3).

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_common as C, tradeiq3_rules_ppst as P
    ctx = S.Context3(S.load3("XAUUSDm"))          # to 2026-11-13 before both freezes (3.3)
    vs = P.variants("XAUUSDm")                    # 73 rows: 68 eligible and 5 sensitivity (6.2, 6.12)
    ex = P.build(vs[0], ctx)                      # a tradeiq3_rules_common.SignalExec (a tradeiq2_market.Exec)
    res = S.run_variant3(ctx, vs[0], ex, inputs=C.score_inputs(ex))       # the shim scores it (4.1, 4.6)
    buy, sell = P.main_signal(ctx, "4H")          # PPST's flips, for the COMBO rows (6.10)
    tup, tdown = P.lines(ctx, "4H")               # XTL's levels: TUp for longs, TDown for shorts (4.5)
    rows = P.claim26(ev) + P.claim27(ev)          # ev: the driver's evidence (8.2, 8.3)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; read with ``DEVIATIONS.md``): sections 3.5 (the
series "PPST": W 53, the merge check, "events, trend, bands"; the PP-TIE series derived from it), 4.1-4.5 (execution,
the video's protocol X0 with the stop S2, costs, R and R14, the exits XT2, XT3, XBE and XTL and the stops SA and S0),
5.3-5.5 (the filters CF and the C1 extras, and how a filter applies), 6 ("What every script's section shares"), 6.2 (the
rows), 6.11 (the claim-market rows), 6.12 (the counts), 7.1-7.2 (family PPST and the statuses), 7.12 (the pairs with
ST's rows: "Does anchoring on pivots help?"), 8.1-8.3 (claims 23-27; 26 and 27 here) and reading 14 (pivot ties) of
section 10. The indicator is the reconciled port A ``tradeiq3_ind_ppst`` (equal bit for bit to port B on the study's
bars under every reading; ``porting/ppst.md``), every input the script's default: pivot period 2, ATR factor 3, ATR
period 10 (6.2). The spec is ``survey/spec_ppst.md``. The video's protocol, the ids, the statuses and the series
registry are ``tradeiq3_rules_common`` (C); the filters ``tradeiq3_filters``; the execution study 2's engine through the
shim ``tradeiq3_market``. This module loads nothing; it builds Execs, ids and words, and its claim extras execute
through the shim's ``run_exec3`` only. Nothing is tuned: every token, count and threshold below is the plan's, with its
section. The script is "Pivot Point SuperTrend" (Pine v4, MPL-2.0, (c) LonesomeTheBlue), third-party code, restated in
words and never copied.

The rows (6.2; per symbol: gold 73, BTC 73; 2 on each claim market, 6.11)
--------------------------------------------------------------------------
============================================== ======= ========== ================= =============== ===== ===== ===========
rows                                           side    TF         filters           exit            stop  count status
============================================== ======= ========== ================= =============== ===== ===== ===========
PP, the base set (C.base_set)                  LS, LO  1H 4H 1D   CF (5.4)          X0              S2    38    eligible
PP, the C1 extras (C.c1_extras), "as ST"       LS, LO  1H 4H      1H: E200-4H,      X0              S2    8     eligible
                                                                  E200-1D, F2-1D;
                                                                  4H: E200-1D
PP, the exits (C.exit_variants; K = E200)      LS, LO  4H         F0, E200          XT2 XT3 XBE XTL S2    16    eligible
PP-SAR, the script's own model                 LS, LO  1H 4H 1D   F0                X0              S0    6     eligible
PP-TIE-L, PP-TIE-R, PP-TIE-B: the other        LS      4H         F0                X0              S2    3     sensitivity
pivot-tie readings
PP with its own ATR(10) stop (C.sa_rows)       LS, LO  4H         F0                X0              SA    2     sensitivity
============================================== ======= ========== ================= =============== ===== ===== ===========

68 eligible and 5 sensitivity rows on each symbol (``C.expected_rows('ppst', symbol)``). The ids are
``symbol|tf|PPST|rule|side|filter|exit|stop`` (6): ``XAUUSDm|4H|PPST|PP|LS|E200|X0|S2`` is K3 (6.2: "K = E200 (K3)"),
``XAUUSDm|1D|PPST|PP-SAR|LO|F0|X0|S0`` a PP-SAR row, ``BTCUSDm|4H|PPST|PP-TIE-B|LS|F0|X0|S2`` a tie row. The base set,
the C1 extras, the exits and the SA rows are ``C.shared_rows``; PP-SAR and PP-TIE are this section's extras (``TABLE``
holds 6.2's table, row by row, and ``variants`` checks every count). 6.12's PPST row: 73 rows per symbol, 62 selectable,
6 not examinable on a required window (the two 1D rows with E200 and the four C1 rows with E200-1D: EMA(200) of 1D needs
461 bars, 3.5) and 5 sensitivity; which rows are examinable is the driver's (3.5, ``DATA.md``), not this module's. On
EURUSDm, GBPUSDm, USDJPYm and USTECm (6.11): V(PPST) = PP|4H|LS|F0|X0|S2 and K(PPST) = PP|4H|LS|E200|X0|S2, status
claim-market information. The video's rows (6, 8.1): V = ``XAUUSDm|4H|PPST|PP|LS|F0|X0|S2``, K = K3, V1H =
``...|1H|PPST|PP|LS|F0|X0|S2`` and VLO = ``...|4H|PPST|PP|LO|F0|X0|S2``, all rows of the base set. A transfer row (7.10,
after both freezes) is a frozen gold or BTC row moved by ``C.transfer_variant``; ``build`` accepts it on that market.
The script reads no volume (spec section 6), so PPST has no TICK row and BTC has PPST's 73 rows too.

What a row does (6.2, 4.2, 4.5, 5.5)
------------------------------------
* THE SIGNAL (6.2 "Signal"; spec section 4; reading 14). Port A with the script's defaults on the bid bars of the row's
  timeframe from the data start (5.6): pivots have 2 bars on each side with strict ties, and are known on their
  confirmation bar, 2 bars after the pivot's own bar; on that bar the centre becomes ((centre x 2) + pivot) / 3, or the
  pivot itself while the centre is na, the high winning on a bar that confirms a pivot high and a pivot low (the centre
  never moves on the pivot's own bar, spec trap 2); the bands are the centre -/+ 3 x Wilder's ATR(10), ratcheted
  against the previous close with no fallback (TUp = max(Up, TUp[t - 1]) while the previous close is strictly above
  TUp[t - 1], else Up, whatever TUp[t - 1] was, so a reset can raise it; TDown the mirror); the trend starts at +1 on
  bar 0 (spec trap 9) and is +1 when the close is strictly above the previous bar's TDown, -1 when it is strictly below
  the previous bar's TUp, and otherwise unchanged (the up test first; the test does not depend on the current trend). A
  buy event is the trend turning +1, a sell event its turning -1 (the port's ``buy`` / ``sell``); they alternate, so no
  bar holds both. The rules by their rule token:
  - PP (the base set, the C1 extras, the exits, SA): those events;
  - PP-SAR: the same events, X0 and no stop (S0);
  - PP-TIE-L, PP-TIE-R, PP-TIE-B: the events of port A under the other pivot-tie readings (6.2: "an equal value allowed
    on the older side, the newer side, both"; port A's ``ties`` = "left", "right", "both"), every other input the same.
* THE PROTOCOL (4.2, 5.5; ``tradeiq3_rules_common.signal_exec`` through ``exec_of``): a long candidate at every buy
  event and, on LS rows, a short candidate at every sell event, where the row's filter allows that side at the event
  bar's close (``tradeiq3_filters.allow``: CF, the C1 extras); the fill at the next M1 open; the stop S2 = 2 x ATR(14)
  of the signal timeframe at the decision bar from the fill (1R); no target; the opposite event exits at the next M1
  open whatever the filter says (reading 3) and reverses the position there when its own candidate is allowed. Since
  the events alternate, after a stop the next event is always of the other side (4.2 step 6). LO rows take only longs;
  a sell event only exits. A candidate without ATR(14) above 0 opens nothing.
* THE EXITS AND STOPS (4.5): XT2 / XT3 add a target at 2 x / 3 x the initial risk from the fill; XBE moves the stop to
  the fill once price has gone 1 x the initial risk in favour; XTL trails the script's own line, TUp(b) for longs and
  TDown(b) for shorts (``lines``), from the close of bar e + 1 (e the decision bar; the harness's ``_rows_after``), the
  level at bar b's close tightening the stop from the next M1 open and a level already crossed at that open a market
  exit there; SA sets the stop at 2 x the script's own ATR, its Wilder ATR(10) (port A's ``atr``), from the fill; S0
  (PP-SAR) sets no stop, and R is measured on 2 x ATR(14) at the decision bar (4.4).

The series of the warm-up rule (3.5), registered at import
----------------------------------------------------------
``tradeiq3_rules_common`` registers 3.5's table; this module attaches the computation of its row on port A, giving the
discrete values a row reads (Part 2's merge check compares them):

    "PPST"             (W 53, merge, no exact level; no volume)       buy, sell, direction (+1 / -1 where the line
                                                                      exists, else 0; AG-PPST's side)
    "PPST (PP-TIE-L)"  (derived from "PPST" on 4H: W 53, merge)       the same under ties "left"
    "PPST (PP-TIE-R)"  (the same)                                     ties "right"
    "PPST (PP-TIE-B)"  (the same)                                     ties "both"

The lines (TUp, TDown, the trailing line), the centre, the bands and the ATR carry a Wilder or exponential average, so
they never agree bit for bit between two starts and are not compared (3.5 Part 2: "Levels that carry a Wilder or
exponential average (ST's, PPST's and PMAX's lines, ...)"); Part 1's W covers them. A row's reads are ``C.reads_of(v)``:
ATR(14) of its timeframe, its ``params['series']`` (one of the four keys above) and its filter's series; XTL and SA read
the PPST series' own lines and ATR.

What is known when (no look-ahead)
----------------------------------
Every array of bar t that ``build`` hands ``signal_exec`` is final at t's close: port A's events, TUp, TDown and ATR(10)
use bars 0 .. t only (a pivot of bar c enters the centre on bar c + 2, never on bar c; the port's docstring), ATR(14)
and the filters read bars closed by t's close (higher timeframes: the last bar closed at t's close, 5.2). The trend
test of bar t reads TUp and TDown of bar t - 1, so the levels XTL uses are known one bar ahead, at the close before the
open they act at (the spec's "intrabar version of the close-based flip"). The harness fills every decision at the next
M1 open and applies exits and tightenings from the bar after the decision bar. Removing the bars after t changes no
decision up to t (``tradeiq3_rules_common.truncation_check``: tested on synthetic markets for every rule kind, and at
sampled bars of the real ones through the memory lock with ``values=False``, 7.5 item 2). Port A's look-ahead reading
(``pivot_bar="candidate"``, a pivot stored on its own bar) is never used here; the tests show the check catches it.

The claims (8.2, 8.3; the extras the driver looks up by name)
--------------------------------------------------------------
Each takes the driver's evidence ``ev`` and returns rows (one per part, market and window) on the windows
``ev.windows`` (default ``("cw",)``, the video's window, 8.1; after both freezes ``("e1",)`` gives the information
table). ``ev`` provides ``ev.symbols`` (the markets graded: gold and BTC, 8.2's "G, B"), ``ev.context(symbol)`` (the
shim's ``Context3`` from the data start) and optionally ``ev.span(window, symbol)`` (default
``tradeiq3_market.window_span3``). A row's keys are ``CLAIM_KEYS`` (claim, part, symbol, window, rows, test, class (8.1's
tolerance class), holds (True / False; None when the part cannot be tested), verdict ("holds", "does not hold" or
"cannot be tested here (reason)"), note, start and end: the first open and the last close of the bars or trades
counted, inside the window, and information: True on every window but ``cw``, reading 11) and the part's figures.
* ``claim26`` (8.2 claim 26: "One fast candle does not move the line; it moves only when the swings move"; the PPST port,
  4H, ``cw``): the share of the window's 4H bars on which the trailing line changes while no pivot is confirmed on that
  bar and the trend does not flip. C: the literal claim holds only at 0. The plan expects it not to hold, because the
  line carries an ATR term that changes every bar; its practical version is claim 23's trade ratio (the driver's).
  The window passes the shim's ``score_guard`` (a sealed window is refused before both freezes, 3.3).
* ``claim27`` (8.2 claim 27; 8.3's episodes 27(a) and 27(b)): (a) gold: V(PPST) has a long with its entry decision in
  March 2023, its fill near $1,863, held about 35 days, its exit fill near $1,995 and R about 6.3, and V(ST) has 7 +- 1
  trades with entry decisions inside that long's holding interval; (b) BTC: V(PPST) has a long with its entry decision
  in October 2026 that ends at its stop less than 24 hours after its fill. Prices within +-2%, holding times within
  +-25%, R within +-25% or +-1R, whichever is wider (8.3). Each executes V(PPST) with ``build`` through the shim's
  ``run_exec3`` at x1.0 on the window and, for (a), V(ST) with the ST module's ``video_run`` (its own ``build``
  through the same ``run_exec3``): the same runs as the results' rows.
* Claims 23, 24 and 25 (V(PPST), K(PPST), V(ST); the claim markets for 24) and the parts of claims 10, 13-22, 66 and
  67-68 that name V(PPST), K(PPST) or the AG-PPST rows read only the rows' results; they are the driver's, with no
  module code. 7.12's PPST-ST pairs are ``st_pairs(symbol)``.

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
---------------------------------------------------------------------------------
1. PP-TIE-L, PP-TIE-R and PP-TIE-B read port A with ``ties="left"`` (an equal value allowed on the older side),
   ``"right"`` (on the newer side) and ``"both"`` (on either side), the three readings of 6.2 in the plan's order and
   the port's (trap 1; reconciled bit for bit under each, ``porting/ppst.md`` section 3), every other input the
   script's default. Their series are derived from 3.5's row "PPST" (its W 53, merge check and no exact level) on the
   timeframe of their rows, 4H, as "PPST (PP-TIE-L)", "PPST (PP-TIE-R)" and "PPST (PP-TIE-B)" (reading 11 of
   ``tradeiq3_rules_common``).
2. PP-SAR ("the script's own model", 6.2; ST-SAR's words in 6.1: "always in on LS; long or flat on LO") is the main
   signal with X0 and S0: a buy event opens a long and, on LS rows, a sell event a short, each held until the opposite
   event (which reverses an LS position at the same M1 open) or the window's end, with no stop; R is measured on 2 x
   ATR(14) at the decision bar (4.4). "Always in" holds from the window's first event on: a trend already running at
   the window's start is not entered (4.1). An event whose ATR(14) is missing or not above 0 opens nothing (4.2 step 3,
   which extends to S0's risk), so the row waits for the next event there; that is possible only in the warm-up.
3. SA's ATR is port A's ``atr``: Wilder's ATR(10) of the bands (study 1's ``tradeiq_ind.atr``; 4.5: "ST, PPST, PMAX
   and VST use Wilder ATR(10)"), NaN on bars 0-8, where a candidate opens nothing (C's reading 2).
4. XTL hands the harness TUp as the long level and TDown as the short level at every bar (port A's ``tup`` and
   ``tdown``; 4.5: "PPST TUp(b) and TDown(b)"), not the plotted trailing line ``tsl``, which is TUp in an up trend and
   TDown in a down one. While a long is open the trend is +1 (its turn to -1 is a sell event, which exits the long), so
   the two give the same level on every bar but the sell event's own; that bar's level acts at the open where the sell
   exits the trade anyway, so the exit price is the same. A NaN level (the warm-up) adds no tightening.
5. The series "PPST" is computed here on port A with the plan's inputs (``PP_INPUTS``, strict ties; the same inputs as
   ``tradeiq3_filters.PPST_INPUTS``, which AG-PPST reads) and gives what the shared layer's compute gives: ``buy``,
   ``sell`` and ``direction`` (the trend where the trailing line exists, else 0; ``tradeiq3_filters.direction``'s
   convention). The centre's path memory, which 3.5 leaves to the merge check, reaches the rules only through the
   events and the trend, so these are what the merge check compares.
6. Claim 26. The bars counted are the 4H bars decided inside the window (closing after its start and filling before
   its end: 4.1's candidates, the rule the shim counts events by) on which the trailing line exists, and on the bar
   before (it is NaN only in the warm-up). "TSL changes": ``tsl[t] != tsl[t - 1]``, exactly. "No pivot is confirmed on
   that bar": the bar holds neither a pivot high nor a pivot low (port A's ``ph`` and ``pl`` are NaN there; a pivot of
   exactly 0, which v4 feeds no centre, would count as confirmed, but no price is 0 on our bars). "The trend does not
   flip": the bar holds no buy or sell event. The figure is the number of bars on which the line changes with no pivot
   and no flip, divided by the bars counted ("the share of bars"); the share among the bars with no pivot and no flip
   is shown beside it as information, with the counts. C: the part holds when the number is 0; a window with no bar
   counted cannot test it.
7. Claim 27. "Entry decision in March 2023 / October 2026": the decision bar's close in [2023-03-01, 2023-04-01) /
   [2026-10-01, 2026-11-01) UTC (8.3: "'Entry decision' is the signal bar's close"); the fill and the exit fill are the
   trade's entry and exit prices, the holding time its exit fill minus its entry fill (8.1). "V(ST) has 7 +- 1 trades
   with entry decisions inside that long's holding interval": V(ST)'s trades on the same window whose decision bar's
   close lies in [the long's entry fill, its exit fill], both ends included, number 6, 7 or 8. "Ends at its stop": the
   exit reason 'stop' or 'gap stop'; "less than 24 hours after its fill": exit fill minus entry fill strictly below 24
   hours. An episode holds when one long of its month passes every part; the closest long (the most parts held, then
   the smallest R error for (a) and the shortest holding for (b)) is reported either way. A window that does not hold
   the whole month cannot test it. V(ST) is V(PPST)'s matched Supertrend row ST|4H|LS|F0|X0|S2 (``C.matched_id``),
   built and executed by the ST module itself (``tradeiq3_rules_st.video_run``; ``st_video_exec`` is its
   ``build``), not by a copy of the ST rule here: claim 27(a) counts the trades of the results' row V(ST), and any
   change to the ST module reaches it.
8. 7.12's pairs (6.2: "pairing every PPST row with the ST row of the same symbol, timeframe, side, filter, exit and
   stop"): the rule PP pairs with ST, PP-SAR with ST-SAR (the only ST rows with S0), and PP-TIE-L, PP-TIE-R and
   PP-TIE-B (4H, LS, F0, X0, S2) with ST's main rule ST, not ST-PINE (a control that is a different algorithm, 6.1).
   Every PPST row of gold, BTC and the claim markets has its ST row in 6.1's grid (``st_pairs``).
9. ``build`` builds only the rows of ``variants`` (looked up by id, the canonical row's settings used, as study 2's
   modules did) and their transfer copies (7.10: ``C.transfer_variant`` of a gold or BTC row, found by its
   ``from_id``); anything else raises. A COMBO row with PPST's signal is the combo module's, which reads
   ``main_signal``.
10. ``main_signal`` and ``lines`` give the default computation (strict ties) on the timeframe asked: the combo module's
    rows that trade PPST's signal (PPST with AG-PMAX, HF200, FS, FR and XM2; 6.10) trade ``main_signal``.
11. Every claim row says whether it is information (8.1: "After both freezes the same table on e1 is information";
    3.1 and 7.6 list the claims on e1 as information): ``information`` is True on every window but ``cw`` and False
    on ``cw``, as the PMAX, RMI, COMBO and VST extras mark theirs, and an e1 row's note starts "information (8.1: the
    claims on e1)". Claims 26 and 27 are graded on ``cw`` only.
"""

from __future__ import annotations

import math
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from . import tradeiq2_market as M
from . import tradeiq3_ind_ppst as PP
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C
from . import tradeiq3_rules_st as STR

__all__ = [
    "MODULE", "KEY", "FAMILY", "MAIN", "RULES", "SERIES", "VIDEO_FILTER", "TFS", "SIDES", "PP_INPUTS", "TIES",
    "TIE_RULES", "TIE_TFS", "TIES_OF", "SERIES_OF", "ST_RULE_OF", "TABLE", "SHARED", "EXPECTED",
    "variants", "plan_counts", "expected_counts", "row_of", "video_row", "build", "describe", "warm", "signal_words",
    "port_inputs", "port_params", "ppst_of", "events_of", "main_signal", "lines", "direction_of", "series_compute",
    "st_pairs",
    "CLAIM_KEYS", "CLAIM_WINDOWS", "CLAIM_TF", "PRICE_TOL", "HOLD_TOL", "R_TOL", "R_TOL_ABS", "EPISODES",
    "decided", "line_moves", "claim26_stats", "st_video_exec", "episode27a", "episode27b", "claim26", "claim27",
]

MODULE = "tradeiq3_rules_ppst"          # the Context cache's module key
KEY = "ppst"                            # 1.1's module key
FAMILY = C.FAMILY_OF[KEY]               # 7.1: PPST
MAIN = C.MAIN_RULE[KEY]                 # 6: the main rule token, "PP"
RULES = C.RULES[KEY]                    # 6.2's rule names: PP, PP-SAR, PP-TIE-L, PP-TIE-R, PP-TIE-B
SERIES = C.MAIN_SERIES[KEY]             # 3.5: "PPST: events, trend, bands; also AG-PPST" (W 53, merge yes)
VIDEO_FILTER = C.VIDEO_FILTER[KEY]      # 6.2: K = E200 (K3)
TFS = C.TFS                             # 5.1: 1H, 4H, 1D
SIDES = C.SIDES                         # LS, LO
PP_INPUTS: Dict[str, float] = {"prd": 2, "factor": 3.0, "pd": 10}   # 6.2: pivot period 2, ATR factor 3, ATR period 10
TIES = ("strict", "left", "right", "both")      # reading 14 and 6.2: strict (the script's), then the other three
TIE_RULES = ("PP-TIE-L", "PP-TIE-R", "PP-TIE-B")
TIE_TFS = ("4H",)                       # 6.2: the tie rows run on 4H only
# per rule: the pivot-tie reading of its events (reading 1)
TIES_OF: Dict[str, str] = {"PP": "strict", "PP-SAR": "strict", "PP-TIE-L": "left", "PP-TIE-R": "right",
                           "PP-TIE-B": "both"}
# per rule: the registry key of its series (3.5; reading 1)
SERIES_OF: Dict[str, str] = {"PP": SERIES, "PP-SAR": SERIES, **{r: f"{SERIES} ({r})" for r in TIE_RULES}}
# 7.12's pairs: the ST rule a PPST rule is paired with (reading 8)
ST_RULE_OF: Dict[str, str] = {"PP": "ST", "PP-SAR": "ST-SAR", **{r: "ST" for r in TIE_RULES}}
NAN = math.nan

# PREREG 6.2's table, row by row: (rows, rules, sides, timeframes, filters, exits, stop, count, status). "CF" is 5.4's
# common filter set and "C1" the C1 extras (5.4) of the row's timeframe; the rows of SHARED are section 6's shared part
# (``tradeiq3_rules_common.shared_rows``), the others this section's extras
TABLE: Tuple[Tuple[str, Tuple[str, ...], Tuple[str, ...], Tuple[str, ...], object, Tuple[str, ...], str, int, str],
             ...] = (
    ("PP, the base set", (MAIN,), SIDES, TFS, "CF", ("X0",), "S2", 38, "eligible"),
    ("PP, the C1 extras", (MAIN,), SIDES, ("1H", "4H"), "C1", ("X0",), "S2", 8, "eligible"),
    ("PP, the exits", (MAIN,), SIDES, ("4H",), ("F0", VIDEO_FILTER), ("XT2", "XT3", "XBE", "XTL"), "S2", 16,
     "eligible"),
    ("PP-SAR, the script's own model", ("PP-SAR",), SIDES, TFS, ("F0",), ("X0",), "S0", 6, "eligible"),
    ("PP-TIE-L, PP-TIE-R, PP-TIE-B: the other pivot-tie readings", TIE_RULES, ("LS",), TIE_TFS, ("F0",), ("X0",),
     "S2", 3, "sensitivity"),
    ("PP with its own ATR(10) stop", (MAIN,), SIDES, ("4H",), ("F0",), ("X0",), "SA", 2, "sensitivity"),
)
SHARED = ("PP, the base set", "PP, the C1 extras", "PP, the exits", "PP with its own ATR(10) stop")
# 6.2's total and 6.11: (family, status) -> rows per symbol
EXPECTED: Dict[str, Dict[Tuple[str, str], int]] = {
    **{s: {(FAMILY, "eligible"): 68, (FAMILY, "sensitivity"): 5} for s in C.SYMBOLS},
    **{s: {(FAMILY, "claim-market information"): 2} for s in C.CLAIM_SYMBOLS},
}


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _check_ties(ties: str) -> None:
    if not isinstance(ties, str) or ties not in TIES:
        raise ValueError(f"ties {ties!r}: one of {', '.join(TIES)} (PREREG 6.2, reading 14)")


def _check(tf: str, ties: str = "strict") -> None:
    if tf not in TFS:
        raise ValueError(f"{tf}: Pivot Point SuperTrend's rows run on {', '.join(TFS)} (PREREG 5.1)")
    _check_ties(ties)


# ───────────────────────────── the grid (6, 6.2, 6.11) ─────────────────────────────

def _filters(spec, tf: str) -> Tuple[str, ...]:
    if spec == "CF":
        return tuple(C.CF[tf])
    if spec == "C1":
        return tuple(C.C1_FILTERS.get(tf, ()))
    return tuple(spec)


def _table_rows(symbol: str, entry) -> List[M.Variant]:
    """The rows of one line of ``TABLE`` on ``symbol``, in the order rule, timeframe, side, filter, exit (the shared
    builders' order), each counted against the table."""
    what, rules, sides, tfs, filters, exits, stop, n, status = entry
    rows = [C.variant(symbol, tf, KEY, rule, side, f, x, stop, status=None if status == "eligible" else status,
                      series=(SERIES_OF[rule],))
            for rule in rules for tf in tfs for side in sides for f in _filters(filters, tf) for x in exits]
    if len(rows) != n:
        raise AssertionError(f"{what}: {len(rows)} rows, PREREG 6.2 gives {n}")
    return rows


def variants(symbol: str) -> List[M.Variant]:
    """
    EXACTLY 6.2's rows of ``symbol`` (the module docstring's table): on XAUUSDm and BTCUSDm 73 rows, 68 eligible and 5
    sensitivity: section 6's shared part (``C.shared_rows``: the base set by timeframe, side and CF; the C1 extras; the
    exits by side, filter and exit; the SA rows), checked against ``TABLE``, then PP-SAR by timeframe and side and the
    three tie rows. On EURUSDm, GBPUSDm, USDJPYm and USTECm the two claim-market rows V(PPST) and K(PPST) (6.11); none
    on a transfer market (7.10 moves frozen rows there). Raises for a symbol that is not the study's.
    """
    out = C.shared_rows(symbol, KEY)              # the base set, C1, the exits, SA; V and K on a claim market
    if symbol not in C.SYMBOLS:
        return out

    def key(v: M.Variant) -> tuple:
        return v.id, v.params["status"], tuple(v.params["series"])
    shared = [key(v) for e in TABLE if e[0] in SHARED for v in _table_rows(symbol, e)]
    if [key(v) for v in out] != shared:
        raise AssertionError(f"{symbol}: section 6's shared rows of PPST are not 6.2's table")
    for e in TABLE:
        if e[0] not in SHARED:
            out += _table_rows(symbol, e)
    return out


def plan_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """The rows ``variants(symbol)`` gives per (family, status), for the grid's check (6.12)."""
    return C.plan_counts(variants(symbol))


def expected_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """6.2's and 6.11's rows per (family, status) on ``symbol`` (none on a transfer market)."""
    if symbol not in C.ALL_SYMBOLS:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(C.ALL_SYMBOLS)})")
    return dict(EXPECTED.get(symbol, {}))


_CANON: Dict[str, Dict[str, M.Variant]] = {}


def _canonical(symbol: str) -> Dict[str, M.Variant]:
    if symbol not in _CANON:
        vs = variants(symbol)
        table = {v.id: v for v in vs}
        if len(table) != len(vs):
            raise AssertionError("duplicate ids in the PPST grid")
        _CANON[symbol] = table
    return _CANON[symbol]


def row_of(variant: M.Variant) -> M.Variant:
    """
    The canonical row of ``variant``: the row of ``variants(symbol)`` with its id (its settings, not the caller's), or
    for a transfer row (7.10) ``C.transfer_variant`` of the gold or BTC row its ``params['from_id']`` names. Raises
    ValueError for anything that is not a row of PREREG 6.2 or 6.11 (a COMBO row with PPST's signal is the combo
    module's; reading 9), TypeError for anything that is not a Variant.
    """
    if not isinstance(variant, M.Variant):
        raise TypeError("a tradeiq2_market.Variant (tradeiq3_rules_ppst.variants)")
    if variant.symbol in C.TRANSFER_SYMBOLS:
        src = str((variant.params or {}).get("from_id", ""))
        try:
            origin = C.parse_id(src)
        except ValueError:
            origin = None
        frozen = _canonical(origin.symbol).get(src) if origin is not None and origin.symbol in C.SYMBOLS else None
        tv = None if frozen is None else C.transfer_variant(frozen, variant.symbol)
        if tv is None or tv.id != variant.id or (tv.tf, tv.family, tv.script) != (variant.tf, variant.family,
                                                                                 variant.script):
            raise ValueError(f"{variant.id}: not a transfer copy of a row of PREREG 6.2 (from_id {src!r})")
        return tv
    v = _canonical(variant.symbol).get(variant.id) if variant.symbol in C.GRID_SYMBOLS else None
    if v is None or (v.tf, v.family, v.script) != (variant.tf, variant.family, variant.script):
        raise ValueError(f"{variant.id}: not a row of PREREG 6.2 / 6.11 (tradeiq3_rules_ppst.variants)")
    return v


def video_row(symbol: str) -> M.Variant:
    """V(PPST) of a symbol of the grid (6, 8.1): PP|4H|LS|F0|X0|S2, the canonical row."""
    return _canonical(symbol)[C.video_ids(symbol, KEY)["V"]]


# ───────────────────────────── the indicator, cached in the Context ─────────────────────────────

def port_inputs(ties: str = "strict") -> Dict[str, object]:
    """Port A's inputs (6.2: the script's defaults) under a pivot-tie reading (reading 14; reading 1)."""
    _check_ties(ties)
    return {**PP_INPUTS, "ties": ties}


def port_params(ties: str = "strict") -> Dict[str, object]:
    """The cache key of port A's output in the Context (with ``MODULE`` and the timeframe)."""
    return {"series": SERIES, **port_inputs(ties)}


def ppst_of(ctx: M.Context, tf: str, ties: str = "strict") -> Mapping[str, np.ndarray]:
    """
    Port A (``tradeiq3_ind_ppst.ppst``) on the bid bars ``ctx.bars(tf)`` from the first bar the market holds, with the
    script's defaults (``port_inputs``: pivot period 2, ATR factor 3, ATR period 10, the tie reading ``ties``), every
    key of ``tradeiq3_ind_ppst.KEYS`` read-only, cached under (MODULE, tf, ``port_params(ties)``). Every value of bar
    t is known at its close (the port's docstring). The script reads no volume.
    """
    _check(tf, ties)

    def make():
        b = ctx.bars(tf)
        out = PP.ppst(b.o, b.h, b.l, b.c, **port_inputs(ties))
        if tuple(out) != PP.KEYS or any(len(x) != len(b) for x in out.values()):
            raise AssertionError("PPST port A's contract changed (tradeiq3_ind_ppst.KEYS)")
        return {k: _ro(x) for k, x in out.items()}
    return ctx.get(MODULE, tf, port_params(ties), make)


def events_of(ctx: M.Context, variant: M.Variant) -> Tuple[Mapping[str, np.ndarray], np.ndarray, np.ndarray]:
    """(port A's output, buy, sell) of a row on ``ctx.bars(v.tf)``: PP and PP-SAR the script's events, PP-TIE-L / R /
    B those of their tie reading (6.2; reading 1)."""
    v = row_of(variant)
    o = ppst_of(ctx, v.tf, TIES_OF[str(v.params["rule"])])
    return o, o["buy"], o["sell"]


def main_signal(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """PPST's main rule events (6: the main signal) per bar of ``ctx.bars(tf)``, known at each bar's close: the Buy and
    Sell flips with the script's defaults (strict ties). The combo module's rows that trade PPST's signal read these
    (6.10; reading 10)."""
    o = ppst_of(ctx, tf)
    return o["buy"], o["sell"]


def lines(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """XTL's levels (4.5: "PPST TUp(b) and TDown(b)"): (TUp for longs, TDown for shorts) per bar of ``ctx.bars(tf)``,
    each the ratcheted band at the bar's close (NaN in the warm-up; reading 4)."""
    o = ppst_of(ctx, tf)
    return o["tup"], o["tdown"]


def direction_of(out: Mapping[str, np.ndarray]) -> np.ndarray:
    """The trend of a port output where its trailing line exists, else 0 (int8): the side the merge check compares
    (3.5 Part 2) and AG-PPST reads (``tradeiq3_filters.direction``, NaN there for 0; reading 5)."""
    tsl = np.asarray(out["tsl"], np.float64)
    return np.where(np.isfinite(tsl), np.asarray(out["trend"], np.int64), 0).astype(np.int8)


# ───────────────────────────── the series of the warm-up rule (3.5) ─────────────────────────────

def series_compute(ties: str = "strict"):
    """The compute of a PPST series (3.5's protocol, one timeframe's bars): port A with ``port_inputs(ties)``, giving
    ``buy``, ``sell`` and ``direction`` (reading 5). The levels carry Wilder's ATR and are not compared (3.5 Part 2)."""
    inputs = port_inputs(ties)

    def compute(o, h, l, c, v, t, **_) -> Dict[str, np.ndarray]:
        out = PP.ppst(o, h, l, c, **inputs)
        return {"buy": np.array(out["buy"]), "sell": np.array(out["sell"]), "direction": direction_of(out)}
    compute.__name__ = f"ppst_compute_{ties}"
    return compute


def _register() -> None:
    """3.5's series of this script: the compute of "PPST" (registered by the shared layer, re-attached on this
    module's inputs, reading 5) and the tie rows' series derived from "PPST"'s row (its W, merge flag and no exact
    level) on the timeframe of their rows, 4H (reading 1)."""
    C.attach(SERIES, series_compute("strict"))
    base = C.get(SERIES)
    for rule in TIE_RULES:
        C.derive(SERIES, SERIES_OF[rule], series_compute(TIES_OF[rule]), tfs=TIE_TFS,
                 w={t: base.w[t] for t in TIE_TFS}, how=f"{base.how}; {rule}: pivot ties '{TIES_OF[rule]}'")


_register()


# ───────────────────────────── build, warm, words ─────────────────────────────

def build(variant: M.Variant, ctx: M.Context) -> C.SignalExec:
    """
    The Exec of one row of ``variants`` (or its transfer copy): its events (``events_of``) under the video's protocol
    with the row's side, filter, exit and stop (``C.exec_of``), handing the exit and stop tokens exactly what they read
    (4.5): XTL the lines TUp for longs and TDown for shorts (``lines``; reading 4), SA the script's Wilder ATR(10)
    (port A's ``atr``; reading 3). The Exec's label is the row's id.
    """
    v = row_of(variant)
    if v.symbol != ctx.symbol:
        raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
    p = v.params
    o, buy, sell = events_of(ctx, v)
    kw: Dict[str, object] = {}
    if p["exit"] == "XTL":
        kw["lines"] = (o["tup"], o["tdown"])
    if p["stop"] == "SA":
        kw["sa_atr"] = o["atr"]
    return C.exec_of(ctx, v, buy, sell, **kw)


def warm(ctx: M.Context, variants_: Sequence[M.Variant]) -> None:
    """Compute in the parent, before the driver forks its workers, every array the given rows read: port A's output on
    each row's timeframe and tie reading, and what ``signal_exec`` reads (``C.warm_row``: ATR(14), the filter)."""
    for variant in variants_:
        v = row_of(variant)
        if v.symbol != ctx.symbol:
            raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
        events_of(ctx, v)
        C.warm_row(ctx, v)


_TIE_WORDS: Dict[str, str] = {
    "strict": "strict ties (a pivot is strictly above, or below, all four neighbours)",
    "left": ("an equal value allowed on the older side (the pivot-tie reading 'left', a sensitivity; the script's own "
             "reading is strict)"),
    "right": ("an equal value allowed on the newer side (the pivot-tie reading 'right', a sensitivity; the script's own "
              "reading is strict)"),
    "both": ("an equal value allowed on either side (the pivot-tie reading 'both', a sensitivity; the script's own "
             "reading is strict)"),
}


def signal_words(variant: M.Variant) -> str:
    """The row's events in words (the signal part of ``describe``)."""
    v = row_of(variant)
    p = v.params
    rule = str(p["rule"])
    text = ("Pivot Point SuperTrend's Buy and Sell flips (LonesomeTheBlue; pivot period 2, ATR factor 3, ATR period "
            f"10): swing highs and lows are pivots of 2 bars on each side with {_TIE_WORDS[TIES_OF[rule]]}, known on "
            "their confirmation bar, 2 bars after the pivot's own bar; on that bar the centre becomes (2 x centre + "
            "pivot) / 3 (the first pivot starts it; a bar that confirms a pivot high and a pivot low feeds only the "
            "high); the bands are the centre minus and plus 3 x Wilder's ATR(10), ratcheted against the previous "
            "close (TUp, the lower band, is the greater of this bar's raw lower band, the centre minus 3 x ATR(10), "
            "and the previous bar's TUp while the previous close is strictly above the previous TUp, and otherwise "
            "the raw lower band; TDown, the upper band, is the smaller of the raw upper band and the previous TDown "
            "while the previous close is strictly below the previous TDown, and otherwise the raw upper band; no "
            "fallback: while the previous bar has no TUp or TDown, in the warm-up, its test fails and the band is its "
            "raw value); the trend starts at +1 and turns +1 on a close strictly above the previous bar's TDown and "
            "-1 on a close strictly below the previous bar's TUp (no turn while the previous bar has no bands; the up "
            "test first, whatever the current trend); a buy (sell) event is the trend turning +1 (-1), so the events "
            "alternate")
    if rule == "PP-SAR":
        text += ("; the script's own model: always in the market on LS (each flip reverses the position), long or "
                 "flat on LO, with no stop")
    if p["exit"] == "XTL":
        text += "; XTL's trailing level is TUp for a long and TDown for a short"
    if p["stop"] == "SA":
        text += "; the script's own ATR is its Wilder ATR(10)"
    return text


def describe(variant: M.Variant) -> str:
    """The row in words (FINALISTS.md): ``C.describe_row`` with the row's events in words, and the status of a row that
    is not eligible."""
    v = row_of(variant)
    text = C.describe_row(v, signal_words(v))
    status = str(v.params["status"])
    if status != "eligible":
        text += f". Status: {C.words('status', status)}"
    return text


def st_pairs(symbol: str) -> List[Tuple[str, str, str]]:
    """7.12's pairs of this script (6.2: "Does anchoring on pivots help?"): (the PPST row's id, the ST row of the same
    symbol, timeframe, side, filter, exit and stop, what is compared), one per row of ``variants(symbol)`` (reading
    8: PP with ST, PP-SAR with ST-SAR, the tie rows with ST)."""
    out = []
    for v in variants(symbol):
        r = C.tokens(v)
        st = C.make_id(r.symbol, r.tf, C.FAMILY_OF["st"], ST_RULE_OF[r.rule], r.side, r.filter, r.exit, r.stop)
        out.append((v.id, st, f"{r.rule} against {ST_RULE_OF[r.rule]}: does anchoring on pivots help?"))
    return out


# ───────────────────────────── the claims (8.1-8.3) ─────────────────────────────

CLAIM_KEYS = ("claim", "part", "symbol", "window", "rows", "test", "class", "holds", "verdict", "note", "start",
              "end", "information")
CLAIM_WINDOWS = ("cw",)                 # 8.1: the video's window (after both freezes, e1 as information)
_E1_NOTE = "information (8.1: the claims on e1)"
CLAIM_TF = "4H"                         # 8.2 claims 26 and 27: the PPST port and V(PPST), 4H
PRICE_TOL: Dict[str, float] = {C.GOLD: 0.02, C.BTC: 0.02}          # 8.3: prices within +-2% (gold, BTC)
HOLD_TOL = 0.25                         # 8.3: holding times within +-25%
R_TOL, R_TOL_ABS = 0.25, 1.0            # 8.3: R within +-25% or +-1R, whichever is wider
_STOP_REASONS = ("stop", "gap stop")
EPISODES: Dict[str, Dict[str, object]] = {     # 8.3's PPST episodes
    "27(a)": {"symbol": C.GOLD, "side": 1, "decided": ("2023-03-01", "2023-04-01"), "fill": 1863.0,
              "hold_days": 35.0, "exit": 1995.0, "r": 6.3, "st_trades": 7, "st_tol": 1,
              "part": "27(a) gold, March 2023: one buy, no flip, +6.3R while ST took seven trades (8.3)",
              "text": ("a long with its entry decision in March 2023, its fill near $1,863, held about 35 days, its "
                       "exit fill near $1,995, R about 6.3; V(ST) has 7 +- 1 trades with entry decisions inside "
                       "that long's holding interval")},
    "27(b)": {"symbol": C.BTC, "side": 1, "decided": ("2026-10-01", "2026-11-01"), "within_h": 24.0,
              "part": "27(b) BTC, October 2026: a buy stopped within a day (8.3)",
              "text": ("a long with its entry decision in October 2026 that ends at its stop less than 24 hours "
                       "after its fill")},
}


def _span(ev, window: str, symbol: str) -> Tuple[str, str]:
    fn = getattr(ev, "span", None)
    return tuple(fn(window, symbol)) if callable(fn) else S.window_span3(window, symbol)


def _windows(ev) -> Tuple[str, ...]:
    return tuple(getattr(ev, "windows", None) or CLAIM_WINDOWS)


def _symbols(ev) -> List[str]:
    return [s for s in getattr(ev, "symbols", C.SYMBOLS) if s in C.SYMBOLS]


def _claim_row(claim: int, part: str, symbol: str, window: str, rows: str, test: str, cls: str,
               holds: Optional[bool], note: str, start: str, end: str, why: str = "", **figures) -> Dict[str, object]:
    """One claim row (``CLAIM_KEYS``). ``information``: every window but ``cw`` (8.1: "After both freezes the same table
    on e1 is information"; reading 11), and an e1 row's note says so."""
    verdict = ("holds" if holds else "does not hold") if holds is not None else f"cannot be tested here ({why})"
    if window == "e1":
        note = f"{_E1_NOTE}; {note}" if note else _E1_NOTE
    return {"claim": claim, "part": part, "symbol": symbol, "window": window, "rows": rows, "test": test,
            "class": cls, "holds": holds, "verdict": verdict, "note": note, "start": start, "end": end,
            "information": window != "cw", **figures}


def _secs(col: pd.Series) -> np.ndarray:
    """UTC epoch seconds of a trades time column."""
    return col.to_numpy(dtype="datetime64[ns]").astype(np.int64) // 1_000_000_000


def _bar_span(b, first: int, last: int) -> Tuple[str, str]:
    if first < 0:
        return "", ""
    return str(S.utc(int(b.t[first]))), str(S.utc(int(b.tc[last])))


def _trade_span(tr: pd.DataFrame) -> Tuple[str, str]:
    return (str(tr.entry_time.min()), str(tr.exit_time.max())) if len(tr) else ("", "")


def decided(bars, start, end) -> np.ndarray:
    """The bars decided inside [start, end): closing after its start and filling before its end (4.1's candidates;
    reading 6)."""
    a_s, z_s = S.s_of(start), S.s_of(end)
    tc, jx = np.asarray(bars.tc, np.int64), np.asarray(bars.ex, np.int64)
    m1 = np.asarray(bars.m1_t, np.int64)
    fill = np.where(jx < len(m1), m1[np.minimum(jx, len(m1) - 1)], np.iinfo(np.int64).max)
    return (tc > a_s) & (fill < z_s)


def line_moves(out: Mapping[str, np.ndarray], mask) -> Dict[str, object]:
    """
    Claim 26 on a port output (``tradeiq3_ind_ppst.KEYS``) over the bars of ``mask`` (reading 6): the bars counted
    (``bars``: in the mask, the trailing line existing there and on the bar before), those on which the line changes
    (``moved``), confirms a pivot (``pivot_bars``) or flips (``flip_bars``), those with no pivot and no flip
    (``quiet``) and among them those on which the line changes (``moved_quiet``, the claim's count), its share of the
    bars counted (``share``, the plan's figure) and of the quiet bars (``share_quiet``, information), and the first and
    last bar counted (-1 when none). Counts only, no profit or loss.
    """
    tsl = np.asarray(out["tsl"], np.float64)
    n = len(tsl)
    m = np.asarray(mask, bool)
    if m.shape != (n,):
        raise ValueError(f"mask: one value per bar ({n})")
    prev = np.concatenate(([NAN], tsl[:-1])) if n else tsl
    has = m & np.isfinite(tsl) & np.isfinite(prev)
    moved = has & (tsl != prev)
    pivot = np.isfinite(np.asarray(out["ph"], np.float64)) | np.isfinite(np.asarray(out["pl"], np.float64))
    flip = np.asarray(out["buy"], bool) | np.asarray(out["sell"], bool)
    quiet = has & ~pivot & ~flip
    k = moved & quiet
    nb, nq, nk = int(has.sum()), int(quiet.sum()), int(k.sum())
    idx = np.flatnonzero(has)
    return {"bars": nb, "moved": int(moved.sum()), "pivot_bars": int((has & pivot).sum()),
            "flip_bars": int((has & flip).sum()), "quiet": nq, "moved_quiet": nk,
            "share": nk / nb if nb else NAN, "share_quiet": nk / nq if nq else NAN,
            "first": int(idx[0]) if len(idx) else -1, "last": int(idx[-1]) if len(idx) else -1}


def claim26_stats(ctx: M.Context, start, end) -> Dict[str, object]:
    """Claim 26 on ``ctx``'s 4H bars decided inside [start, end) (8.2: "the PPST port, 4H, cw"): ``line_moves`` of the
    script's defaults. The window passes the shim's ``score_guard`` first (a sealed window is refused before both
    freezes, 3.3)."""
    S.score_guard(ctx.symbol, start, end, f"claim 26 ({ctx.symbol} {CLAIM_TF})")
    b = ctx.bars(CLAIM_TF)
    return line_moves(ppst_of(ctx, CLAIM_TF), decided(b, start, end))


def st_video_exec(ctx: M.Context) -> C.SignalExec:
    """V(ST) on ``ctx`` (reading 7): the ST module's own Exec of its row V(ST) = ST|4H|LS|F0|X0|S2
    (``tradeiq3_rules_st.build`` of ``tradeiq3_rules_st.video_variant``), which is V(PPST)'s matched Supertrend row
    (``C.matched_id``; checked). No copy of the ST rule is kept here, so what claim 27(a) counts is the results' row."""
    v = STR.video_variant(ctx.symbol)
    if v.id != C.matched_id(video_row(ctx.symbol)):
        raise AssertionError(f"{v.id}: V(ST) is V(PPST)'s matched Supertrend row (PREREG 7.6, 8.3)")
    return STR.build(v, ctx)


def _candidates(trades: pd.DataFrame, tc, spec: Mapping[str, object]) -> Tuple[np.ndarray, np.ndarray]:
    """The trades of ``spec``'s side whose decision bar closes in ``spec['decided']`` (reading 7), and every trade's
    decision close."""
    tc = np.asarray(tc, np.int64)
    if len(trades) == 0 or len(tc) == 0:
        return np.zeros(0, np.int64), np.zeros(len(trades), np.int64)
    a_s, z_s = (S.s_of(x) for x in spec["decided"])
    bar = trades["bar"].to_numpy(np.int64)
    ok = (bar >= 0) & (bar < len(tc))
    dec = np.where(ok, tc[np.clip(bar, 0, len(tc) - 1)], -1)
    side = trades["side"].to_numpy(np.int64)
    return np.flatnonzero(ok & (side == int(spec["side"])) & (dec >= a_s) & (dec < z_s)), dec


def episode27a(trades: pd.DataFrame, st_trades: pd.DataFrame, tc, spec: Mapping[str, object] = EPISODES["27(a)"],
               symbol: str = C.GOLD) -> Dict[str, object]:
    """
    8.3's episode 27(a) on V(PPST)'s trades (the harness's trades with ``bar``, the decision bar) and V(ST)'s on the
    same 4H bars (``tc``: their close times): every long of V(PPST) decided in March 2023, its parts (the fill near
    $1,863, about 35 days held, the exit fill near $1,995, R about 6.3, and 7 +- 1 V(ST) trades with entry decisions
    inside its holding interval) and whether one passes them all (reading 7). Returns ``candidates``, ``holds`` and
    ``best`` (the most parts held, then the smallest R error).
    """
    out: Dict[str, object] = {"candidates": 0, "holds": False, "best": None}
    cand, _ = _candidates(trades, tc, spec)
    out["candidates"] = int(len(cand))
    if not len(cand):
        return out
    tc = np.asarray(tc, np.int64)
    if len(st_trades):
        sb = st_trades["bar"].to_numpy(np.int64)
        st_dec = tc[sb[(sb >= 0) & (sb < len(tc))]]
    else:
        st_dec = np.zeros(0, np.int64)
    entry_s, exit_s = _secs(trades["entry_time"]), _secs(trades["exit_time"])
    tol = PRICE_TOL.get(symbol, 0.02)
    r_want = float(spec["r"])
    r_tol = max(R_TOL * abs(r_want), R_TOL_ABS)
    best_key = None
    for i in cand.tolist():
        t = trades.iloc[i]
        r = float(t["r"])
        n_st = int(((st_dec >= entry_s[i]) & (st_dec <= exit_s[i])).sum())
        parts = {
            "fill": abs(float(t["entry"]) / float(spec["fill"]) - 1.0) <= tol,
            "hold": abs(float(t["hold_h"]) / 24.0 / float(spec["hold_days"]) - 1.0) <= HOLD_TOL,
            "exit": abs(float(t["exit"]) / float(spec["exit"]) - 1.0) <= tol,
            "r": bool(np.isfinite(r) and abs(r - r_want) <= r_tol),
            "st_trades": abs(n_st - int(spec["st_trades"])) <= int(spec["st_tol"]),
        }
        key = (sum(parts.values()), -abs(r - r_want) if np.isfinite(r) else -math.inf)
        if best_key is None or key > best_key:
            best_key = key
            out["best"] = {"trade": i, "decided": str(S.utc(int(tc[int(t["bar"])]))), "entry": float(t["entry"]),
                           "exit": float(t["exit"]), "hold_days": float(t["hold_h"]) / 24.0, "r": r,
                           "st_trades": n_st, "reason": str(t["reason"]), "parts": parts}
        if all(parts.values()):
            out["holds"] = True
    return out


def episode27b(trades: pd.DataFrame, tc, spec: Mapping[str, object] = EPISODES["27(b)"]) -> Dict[str, object]:
    """8.3's episode 27(b) on V(PPST)'s trades (``tc``: the 4H bars' close times): every long decided in October 2026,
    whether it ends at its stop ('stop' or 'gap stop') and less than 24 hours after its fill, and whether one does both
    (reading 7). Returns ``candidates``, ``holds`` and ``best`` (the most parts held, then the shortest holding)."""
    out: Dict[str, object] = {"candidates": 0, "holds": False, "best": None}
    cand, _ = _candidates(trades, tc, spec)
    out["candidates"] = int(len(cand))
    tc = np.asarray(tc, np.int64)
    best_key = None
    for i in cand.tolist():
        t = trades.iloc[i]
        hold = float(t["hold_h"])
        parts = {"stop": str(t["reason"]) in _STOP_REASONS, "within": hold < float(spec["within_h"])}
        key = (sum(parts.values()), -hold)
        if best_key is None or key > best_key:
            best_key = key
            out["best"] = {"trade": i, "decided": str(S.utc(int(tc[int(t["bar"])]))), "entry": float(t["entry"]),
                           "exit": float(t["exit"]), "hold_h": hold, "reason": str(t["reason"]), "r": float(t["r"]),
                           "parts": parts}
        if all(parts.values()):
            out["holds"] = True
    return out


def claim26(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-26 extra (8.2 claim 26: "One fast candle does not move the line; it moves only when the swings
    move"; the PPST port, 4H, ``cw``): per market of ``ev.symbols`` (gold and BTC) and window of ``ev.windows``, C: the
    share of the 4H bars on which the trailing line changes while no pivot is confirmed on that bar and the trend does
    not flip; the literal claim holds only at 0 (reading 6). The share among the bars with no pivot and no flip, and
    the counts, are information.
    """
    out = []
    for s in _symbols(ev):
        ctx = ev.context(s)
        b = ctx.bars(CLAIM_TF)
        for w in _windows(ev):
            a, z = _span(ev, w, s)
            x = claim26_stats(ctx, a, z)
            start, end = _bar_span(b, x["first"], x["last"])
            n, k = x["bars"], x["moved_quiet"]
            note = (f"{k} of {n} 4H bars ({100.0 * x['share']:.1f}%) move the line with no pivot confirmed and no "
                    f"flip ({x['quiet']} such bars, {100.0 * x['share_quiet']:.1f}% of them move it); the line moves "
                    f"on {x['moved']} bars, {x['pivot_bars']} bars confirm a pivot and {x['flip_bars']} flip. The plan "
                    "expects the claim not to hold: the line carries an ATR term that changes every bar; its "
                    "practical version is claim 23's trade ratio" if n else "no 4H bar of the window")
            out.append(_claim_row(
                26, "the line moves only when the swings move (one fast candle does not move it)", s, w,
                f"the PPST port, {CLAIM_TF} (pivot period 2, ATR factor 3, ATR period 10)",
                "the share of bars on which TSL changes while no pivot is confirmed on that bar and the trend does not "
                "flip; the literal claim holds only at 0", "C", (k == 0) if n else None, note, start, end,
                "no 4H bar of the window", bars=n, moved=x["moved"], pivot_bars=x["pivot_bars"],
                flip_bars=x["flip_bars"], quiet=x["quiet"], moved_quiet=k, share=x["share"],
                share_quiet=x["share_quiet"]))
    return out


def _holds_window(a, z, decided_: Tuple[str, str]) -> bool:
    return S.s_of(a) <= S.s_of(decided_[0]) and S.s_of(decided_[1]) <= S.s_of(z)


def claim27(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-27 extra (8.2 claim 27, 8.3's episodes): "Gold 4H, March 2023: one buy, no flip, +6.3R while ST
    took seven trades. BTC, October 2026: a buy stopped within a day". Per window of ``ev.windows`` that holds the
    episode's month, E: (a) on gold V(PPST)'s March 2023 long and V(ST)'s trades inside it; (b) on BTC V(PPST)'s
    October 2026 long stopped within a day (reading 7). Each executes V(PPST) (``build``) through the shim's
    ``run_exec3`` at x1.0 on the window and, for (a), V(ST) through the ST module's ``video_run`` (the same
    ``run_exec3`` of ``tradeiq3_rules_st.build``). A window without the month cannot test it; a market not in
    ``ev.symbols`` gives no row.
    """
    out = []
    syms = _symbols(ev)
    for name, spec in EPISODES.items():
        s = str(spec["symbol"])
        if s not in syms:
            continue
        ctx = ev.context(s)
        v = video_row(s)
        b = ctx.bars(CLAIM_TF)
        rows = f"V(PPST) {v.id}" + (f"; V(ST) {C.matched_id(v)}" if name == "27(a)" else "")
        for w in _windows(ev):
            a, z = _span(ev, w, s)
            if not _holds_window(a, z, spec["decided"]):
                out.append(_claim_row(27, str(spec["part"]), s, w, rows, str(spec["text"]), "E", None, "", "", "",
                                      "the episode lies outside the window", candidates=0))
                continue
            r = S.run_exec3(ctx.mk, build(v, ctx), a, z, 1.0)
            if name == "27(a)":
                rs = STR.video_run(ctx, a, z, 1.0)                  # V(ST), executed by the ST module (reading 7)
                x = episode27a(r.trades, rs.trades, b.tc, spec, s)
                best = x["best"]
                note = f"{x['candidates']} long(s) of V(PPST) decided in March 2023" + (
                    f"; the closest: decided {best['decided']}, fill {best['entry']:.2f}, out {best['exit']:.2f} "
                    f"({best['reason']}) after {best['hold_days']:.1f} days, R {best['r']:.2f}, {best['st_trades']} "
                    f"V(ST) trades decided inside it; parts held: "
                    f"{', '.join(k for k, ok in best['parts'].items() if ok) or 'none'}" if best else "")
                start, end = _trade_span(pd.concat([r.trades, rs.trades], ignore_index=True))
            else:
                x = episode27b(r.trades, b.tc, spec)
                best = x["best"]
                note = f"{x['candidates']} long(s) of V(PPST) decided in October 2026" + (
                    f"; the closest: decided {best['decided']}, out ({best['reason']}) {best['hold_h']:.1f} hours "
                    f"after its fill; parts held: {', '.join(k for k, ok in best['parts'].items() if ok) or 'none'}"
                    if best else "")
                start, end = _trade_span(r.trades)
            out.append(_claim_row(27, str(spec["part"]), s, w, rows, str(spec["text"]), "E", bool(x["holds"]), note,
                                  start, end, candidates=x["candidates"]))
    return out
