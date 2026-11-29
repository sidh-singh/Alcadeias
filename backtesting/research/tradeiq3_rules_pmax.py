"""
Profit Maximizer (PMax, KivancOzbilgic) as rules (study 4, TradeIQ video 3, PREREG section 6.5): the pmax module of the
driver (``tradeiq3.py``), with ``variants(symbol)``, ``build(variant, ctx)``, ``describe(variant)``, ``warm(ctx,
variants)`` and ``plan_counts(symbol)``; what other modules read of PMax: ``main_signal(ctx, tf)`` (the combo module's
rows that trade PMax's signal, 6.10), ``lines(ctx, tf)`` (XTL's levels) and ``xpx(ctx, tf)`` (XPX's exit masks); the
series of the warm-up rule it owns (3.5, attached at import); the video's rows (``video_rows``); 7.12's pairs of every
PMAX row with the ST row of the same tokens (``pairs``); 8.4's statement (``code_facts``); and the extras of the claims
whose measurement names the PMAX port or needs this module's build: claims 48 and 49 (8.2, 8.3).

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_common as C, tradeiq3_rules_pmax as P
    ctx = S.Context3(S.load3("XAUUSDm"))          # to 2026-11-13 before both freezes (3.3)
    vs = P.variants("XAUUSDm")                    # 76 rows: 68 eligible and 8 sensitivity (6.5, 6.12)
    ex = P.build(vs[0], ctx)                      # a tradeiq3_rules_common.SignalExec (a tradeiq2_market.Exec)
    res = S.run_variant3(ctx, vs[0], ex, inputs=C.score_inputs(ex))       # the shim scores it (4.1, 4.6)
    buy, sell = P.main_signal(ctx, "4H")          # PMax's events, for the COMBO rows (AG-PPST, AG-ST, HF200, C7)
    long_level, short_level = P.lines(ctx, "4H")  # XTL: the bands longStop and shortStop (4.5)
    rows = P.claim48(ev) + P.claim49(ev)          # ev: the driver's evidence (8.2, 8.3)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; read with ``DEVIATIONS.md``): sections 2.2 (the
bid bars), 3.5 (PMAX's series: W 53, the merge check, "events, direction, bands"; XPX's crossings are compared, the
bands are not), 4.1-4.5 (execution, the video's protocol X0 with the stop S2, R and R14, the exits XT2, XT3, XBE, XTL
and XPX, the stops SA and S0), 5.2-5.5 (the filters CF, the C1 extras, D50, D50B, D50C, and how a filter applies), 6
("What every script's section shares"), 6.5 (the rows), 6.11 (the claim-market rows V and K7), 6.12 (the counts),
7.1-7.2 (family and statuses), 7.12 (the PMAX / ST pairs), 8.1-8.4 (claims 43-49; 8.3's episode 49; 8.4's PMAX
statement) and readings 6 (D50), 15 (EMA seeds) and 21 (assert invariant I1; the source is hl2) of section 10. The
indicator is port A, ``tradeiq3_ind_pmax`` (reconciled bit for bit with port B on the study's bars;
``backtest_results/tradeiq_supertrend/porting/pmax.md``), on the bid bars of the shim's market from the symbol's data
start (5.6). Every row is executed by study 2's engine through ``tradeiq3_rules_common.exec_of`` (the video's protocol
for every script, ``signal_exec``) and the shim's guarded entry points (``tradeiq3_market``). This module loads
nothing; it builds Execs, ids and words, and its claim extras execute only through the shim's ``run_exec3``. Nothing is
tuned: every input is the script's default (6.5: ATR 10, Wilder; multiplier 3; moving average EMA(10) of hl2; the EMA
seeded with its first value, reading 15), and every token, count and threshold below is the plan's, with its section.
The script is "Profit Maximizer" (short title "PMax"; Pine v4, MPL-2.0, KivancOzbilgic), an indicator despite its file
name, third-party code, restated in words and never copied.

The rows (6.5; per symbol: gold 76, BTC 76; the claim markets 2 each, 6.11)
---------------------------------------------------------------------------
Ids ``symbol|tf|PMAX|rule|side|filter|exit|stop`` (6), family PMAX (7.1), the main rule token PMAX:

=================================================================== ===== =================================
rows (gold and BTC each)                                             n     status (7.2)
=================================================================== ===== =================================
PMAX, the base set: LS, LO x 1H, 4H, 1D x CF, X0, S2 (5.4)           38    eligible
PMAX, the C1 extras: LS, LO x 1H (E200-4H, E200-1D, F2-1D) and 4H     8    eligible
(E200-1D), X0, S2 ("as ST", 5.4)
PMAX, the exits: LS, LO x 4H x F0, D50 (K) x XT2, XT3, XBE, XTL, S2  16    eligible
PMAX-SAR, the script's own model: LS, LO x 1H, 4H, 1D, F0, X0, S0     6    eligible
PMAX with its own ATR(10) stop: LS, LO x 4H, F0, X0, SA               2    sensitivity
PMAX with D50 readings (b) and (c): LS, LO x 4H x D50B, D50C, X0, S2  4    sensitivity
PMAX with the hl2 / PMax price cross as an earlier exit: LS, LO x     2    sensitivity
4H, F0, XPX, S2
**Total**                                                            76    68 eligible, 8 sensitivity
=================================================================== ===== =================================

The base set, the C1 extras, the exits and the SA rows are ``tradeiq3_rules_common.shared_rows`` (PMAX is one of the
scripts with C1 extras, an XTL line and an ATR of its own, 4.5, 5.4); PMAX-SAR, the D50B / D50C rows and the XPX rows
are this section's extras. PMax reads no volume, so there is no TICK row and BTC has the same 76 rows. On EURUSDm,
GBPUSDm, USDJPYm and USTECm (6.11) the rows are V(PMAX) = ``PMAX|4H|LS|F0|X0|S2`` and K7 = ``PMAX|4H|LO|D50|X0|S2``,
status claim-market information. 6.12's PMAX line: 76 rows per symbol, 62 selectable, 6 not examinable (the rows that
read EMA(200) of 1D: the two 1D E200 rows and the four E200-1D rows of 1H and 4H; 3.5: it needs 461 1D bars) and 8 not
eligible; which rows are examinable is the driver's (3.5, ``DATA.md``), not this module's. A transfer row (7.10, after
both freezes) is a frozen gold or BTC row moved by ``tradeiq3_rules_common.transfer_variant``; ``build`` accepts it.

The video's rows (6, 6.5, 8.1; ``video_rows``): V = ``PMAX|4H|LS|F0|X0|S2``; K = K7 = ``PMAX|4H|LO|D50|X0|S2`` (6.5:
"K = D50 with LO"), which is also PMax's K10, the video's recipe (C9); K6 = ``PMAX|4H|LO|F0|X0|S2`` (= VLO, 8.1); V1H =
``PMAX|1H|LS|F0|X0|S2``. All are rows of the base set.

What a row does
---------------
* THE SIGNAL (6.5 "Signal", reading 21; spec ``survey/spec_pmax.md`` section 3). Port A with the script's defaults on
  ``ctx.bars(tf)``: MAvg = the EMA(10) of hl2 (seeded with its first value); the long band longStop = MAvg - 3 x
  ATR(10) (Wilder), replaced by the larger of it and the previous bar's final longStop while the current MAvg is
  strictly above that previous band; the short band shortStop the mirror; the fallback is this bar's raw band. The
  direction starts at +1, turns to -1 when MAvg is strictly below the previous bar's longStop and to +1 when it is
  strictly above the previous bar's shortStop; PMax is longStop while the direction is +1, else shortStop. A buy event
  is MAvg crossing over PMax and a sell event MAvg crossing under it (the port's ``buy`` / ``sell``, the "Buy" and
  "Sell" labels). Invariant I1 (reading 21) is asserted on every bar this module computes: the labels are exactly the
  direction's flips and the line lies on the trade's side of the average, so the events alternate and a same-side
  event never meets an open position (4.2 step 6). The source is hl2 for the average and for XPX's price crosses.
* THE PROTOCOL (4.2, 5.5; ``tradeiq3_rules_common.signal_exec``): a long candidate at every buy event and, on LS rows,
  a short candidate at every sell event, where the row's filter allows that side at the event bar's close
  (``tradeiq3_filters.allow``: CF, the C1 extras, D50B, D50C); the fill at the next M1 open; the stop S2 = 2 x ATR(14)
  of the signal timeframe at the decision bar from the fill (1R); no target; the opposite event exits at the next M1
  open whatever the filter says (reading 3) and reverses the position there when its own candidate is allowed. LO rows
  take only longs; a sell event only exits. A candidate without ATR(14) above 0 opens nothing (4.2 step 3).
* THE EXITS AND STOPS (4.5):
  - XT2 / XT3: a target at 2 x / 3 x the initial risk from the fill; XBE: the stop to the fill once price has gone
    1 x the initial risk in favour;
  - XTL: the script's own bands as trailing stops, longStop(b) for a long and shortStop(b) for a short (``lines``: the
    port's ``long_stop`` / ``short_stop``, the final bands after the ratchet), from the close of bar e + 1 (the
    harness's ``_rows_after``), applied at the next M1 open; a level already crossed there is a market exit;
  - XPX: also out at the close of a bar on which hl2 crosses PMax against the trade, crossunder(hl2, PMax) for a long
    and crossover(hl2, PMax) for a short (``xpx``: ``tradeiq3_rules_common.xpx_exits`` of the port's hl2 and PMax
    line, equal to the port's ``sell_price`` / ``buy_price``), at the next M1 open, OR-ed with the opposite events;
  - SA: the stop 2 x the script's own ATR(10), Wilder (the port's ``atr``, from bar 9); a candidate without it opens
    nothing;
  - S0 (PMAX-SAR, the script's own model: always in the market on LS, long or flat on LO): no stop; each event
    reverses an LS position and exits an LO long; R is measured on 2 x ATR(14) at the decision bar (4.4).

The series (3.5; ``tradeiq3_rules_common``'s registry)
------------------------------------------------------
"PMAX" (W 53: ATR(10) from bar 9, plus 44; the merge check; "events, direction, bands; also AG-PMAX"): the compute
attached here at import runs port A with the rows' inputs and returns what 3.5 Part 2 compares: ``buy`` and ``sell``
(the events), ``direction`` (the side, +1 / -1, 0 where the line does not exist yet, as ``tradeiq3_filters.direction``
reads it for AG-PMAX) and XPX's crossings ``xpx_long`` / ``xpx_short`` (crossunder / crossover of hl2 and PMax). The
bands and the line carry a Wilder and an exponential average, so they are not compared (3.5 Part 2) and no level is
exact. It reads no volume. Every PMAX row reads it (``params['series'] = ('PMAX',)``); XTL, XPX and SA read its own
bands, crossings and ATR; the filters add their series (``C.reads_of``).

What is known when (no look-ahead)
----------------------------------
Every array of bar t that ``build`` hands ``signal_exec`` is final at t's close: port A's events, bands, line,
crossings and ATR read bars 0 .. t only (the bands and direction of t read those of t - 1; the port's docstring),
ATR(14) and the filters read bars closed by t's close (5.2). The harness fills every decision at the next M1 open and
applies exits, targets and tightenings from the bar after the decision bar. Removing the bars after t changes no
decision up to t (``tradeiq3_rules_common.truncation_check``: tested on synthetic markets for every rule kind, and at
sampled bars of the real ones through the memory lock with ``values=False``, 7.5 item 2).

The claims (8.1-8.4; the extras the driver looks up by name)
------------------------------------------------------------
Each takes the driver's evidence ``ev`` and returns rows (one per part, market and window), on the windows
``ev.windows`` (default ``("cw",)``, the video's window, 8.1; after both freezes ``("e1",)`` gives the information
table). ``ev`` provides ``ev.symbols`` (the markets handed over: gold and BTC for 8.2's "G, B", and USDJPYm for claim
49's information row), ``ev.context(symbol)`` (the shim's ``Context3`` from the data start) and optionally
``ev.span(window, symbol)`` (default ``tradeiq3_market.window_span3``), as the other rule modules' extras read it. A
row's keys are ``CLAIM_KEYS`` (claim, part, symbol, window, rows, test, class: 8.1's tolerance class, holds: True /
False, or None when the part cannot be tested, verdict, note, start and end: the first open and the last close of the
bars or trades counted, inside the window, and information) and the part's figures. Nothing outside the window is
counted; the indicators read the history before it as their warm-up only. They are computed with the exam, after
both freezes (3.4); before that they run only on synthetic markets (the tests).
* ``claim48`` (8.2 claim 48: "One wild candle cannot flip it: it flips less than ST"; the PMAX and ST ports, 4H,
  ``cw``; markets G, B): D, PMAX's events per year (its buy and sell events, both sides, before any filter) strictly
  below ST's (the ST port's flips with 6.1's inputs), both counted at the window's 4H decision bars and divided by the
  window's calendar days / 365.25 (4.6's ``events_per_year``). The window passes the shim's ``score_guard``.
* ``claim49`` (8.2 claim 49, 8.3's episode "49 USDJPYm, September 2021", information): V(PMAX) on USDJPYm at x1.0 on
  each window of ``ev.windows`` that holds the episode, E: a long with its entry decision from 2021-09-01 to
  2021-10-08, its fill near 110.4, held about 35 days, its exit fill near 113.6, R about 8.2, the next trade a short
  that ends at its stop. Prices within +-0.5% (FX), holding time within +-25%, R within +-25% or +-1R, whichever is
  wider (8.3). The extra executes V(PMAX) itself (``build`` and the shim's ``run_exec3``), the same run as the results'
  row. Solana's half cannot be tested here (8.5).
* Claims 43-47 and the parts of claims 10, 13-22 and 66-68 that name V(PMAX), K7, VLO(PMAX) (= K6), V1H(PMAX) or
  PMAX's exit and AG rows read only the rows' results (their scores, trades and halves on ``cw``, ``cw-a`` and ``cw-b``
  at x1.0 and x2.0); they are the driver's, with no module code. 43 reads V(PMAX)'s and V(ST)'s ``trades``,
  ``win_rate_r``, ``pf_r``, ``r_per_year`` and ``r_per_year_x2``; 44 ``pf_r`` on BTC and gold; 45 the R of V(PMAX)'s
  shorts, ``pf_r`` on ``cw-a`` and ``cw-b`` and the R of 2025; 46 ``r_per_year`` and ``pf_r`` of VLO and V; 47
  ``pf_r`` of K7 and VLO on ``cw``, ``cw-a`` and ``cw-b``.
* ``code_facts()``: 8.4's PMAX statement ("It flips when an EMA crosses the line: true. The EMA is of hl2, not of the
  close"), with the inputs the port runs.

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
---------------------------------------------------------------------------------
1. I1 AT RUN TIME. Reading 21 asserts invariant I1 on every bar of both ports; this module asserts it again on every
   computation it makes (``pmax_of``, the series compute, ``use_pmax``): ``tradeiq3_ind_pmax.i1_violations`` must be
   False on every bar, else AssertionError, which names no bar, value or count (3.4; 11 item 9). The events are the
   port's labels (the crosses of MAvg and PMax), which I1 makes the flips.
2. PMAX-SAR is the script's own model as an event row (5.5: every rule of this study is an event rule): the main
   signal x X0 x S0, entering at each label at the next M1 open, the opposite label reversing the LS position and
   closing the LO long, no stop. So it is always in the market on LS from the first label decided inside the window
   (a direction already running at the window's start is not entered, 4.1), and long or flat on LO. R is on 2 x
   ATR(14) at the decision bar (4.4), and a label without a positive ATR(14) opens nothing (4.2 step 3).
3. XTL's levels are the port's final bands after the ratchet, ``long_stop`` for longs and ``short_stop`` for shorts,
   at every bar whatever the direction (4.5: "PMAX longStop(b) and shortStop(b)"); a NaN band (bars 0-8) adds no
   level; a band that resets lower (higher for a short) is looser and the harness ignores it (4.1).
4. XPX's crossings are Pine's (this bar strictly beyond, the previous bar at or on the other side; none where a value
   is NaN or on bar 0), of the port's hl2 (``tradeiq3_ind_pmax.source``) and PMax line, computed by
   ``tradeiq3_rules_common.xpx_exits`` and checked equal to the port's ``sell_price`` / ``buy_price``. Acted on from
   bar e + 1 (the harness), so a crossing on the decision bar itself (where the flip moves PMax to the other band) is
   not an exit. On LO rows only the long's crossunder is used.
5. SA's ATR is the port's ``atr``: Wilder's ATR(10) of the true range with the high - low of bar 0, seeded with the
   SMA of the first 10 (``changeATR`` on, the script's default); 2 x is the protocol's.
6. D50B AND D50C are ``tradeiq3_filters``' readings (b) and (c) of reading 6. By the EMA's own recursion, E[t] - E[t-1]
   = alpha x (close[t] - E[t-1]) with 0 < alpha < 1, so E[t] lies between E[t-1] and close[t]: the sign of close[t] -
   E[t] (D50B) is the sign of E[t] - E[t-1] (D50C) on every 1D bar after the first, up to rounding (a bar where E[t]
   rounds onto close[t] or onto E[t-1]). The two rows are therefore expected to trade alike; they are kept and run as
   6.5 lists them.
7. The claim markets (6.11): V(PMAX) and K7 run on each market's own bid bars; PMax reads no volume and no tick, so
   nothing else differs.
8. Claim 48: the events are the labels of the PMAX port and the flips of the ST port (6.1: ATR(10) Wilder, hl2,
   multiplier 3), both sides, before any filter, at the 4H bars decided inside the window (closing after its start,
   filling before its end: 4.1's candidates, as the shim's ``events_per_year`` counts them), per year over the window's
   calendar days / 365.25 (4.6). D holds when PMAX's figure is strictly below ST's; a window without a decided 4H bar
   cannot test it. The window goes through the shim's ``score_guard`` (a sealed window is refused before both freezes,
   3.3), and the market must hold it. Graded on ``cw``; ``e1`` (after both freezes) is information (8.1).
9. Claim 49's episode (8.3): (a) "its entry decision from 2021-09-01 to 2021-10-08" is the decision bar's close in
   [2021-09-01, 2021-10-09) UTC, both dates included (the half-open reading the SMB module gives "in June 2022"); (b)
   the fill and the exit fill are the trade's entry and exit prices, each within +-0.5% of 110.4 and 113.6 (FX); the
   holding time is its exit fill minus its entry fill, within +-25% of 35 days; R (the harness's; V(PMAX) is an S2
   row, so R is R14) within max(0.25 x 8.2, 1) = 2.05 of 8.2; (c) "the next trade" is the row's next trade in time, a
   short whose exit reason is "stop" or "gap stop"; (d) the episode holds when one long of that span passes every
   part; the closest long (the most parts held, then the smallest R error) is reported either way; (e) a window that
   does not hold the decision span cannot test it (``e1`` ends on 2021-01-01); (f) it is information (8.2: a claim
   market), and it runs only when the evidence hands over USDJPYm (``ev.symbols``).
10. ``pairs`` (7.12: "every PMAX row against the ST row of the same tokens (does the EMA cross help?)"): the ST row with
    the same symbol, timeframe, side, filter, exit and stop and the rule ST (PMAX-SAR: ST-SAR), wherever 6.1's table
    has one (``st_ids``: ST's shared rows and ST-SAR's). The D50 exit rows, D50B, D50C and XPX have no ST twin: 62
    pairs per symbol.
11. ``build`` builds only the rows of ``variants`` (looked up by id, the canonical row's settings used, as study 2's
    modules did) and their transfer copies (7.10: ``C.transfer_variant`` of a gold or BTC row, found by its
    ``from_id``); anything else raises. A COMBO row with PMax's signal is the combo module's, which reads
    ``main_signal``.
12. The context's cache holds port A's output under (MODULE, tf, {'series': 'PMAX', **PMAX_INPUTS}) and XPX's masks
    under (MODULE, tf, {'series': 'PMAX XPX', ...}). ``use_pmax`` puts a hand-made output there (tests only); it must
    have the port's keys and dtypes and keep I1.
"""

from __future__ import annotations

import math
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from . import tradeiq2_market as M
from . import tradeiq3_filters as F3
from . import tradeiq3_ind_pmax as PM
from . import tradeiq3_ind_st as STP
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C

__all__ = [
    "MODULE", "KEY", "FAMILY", "MAIN", "SAR", "RULES", "SERIES", "TFS", "SIDES", "VIDEO_FILTER", "VIDEO_SIDE",
    "PMAX_INPUTS", "SRC", "EXTRA_TF", "TABLE", "EXPECTED", "SIGNAL_WORDS", "CLAIM_KEYS",
    "variants", "plan_counts", "expected_counts", "row_of", "build", "describe", "signal_words", "warm",
    "pmax_of", "use_pmax", "hl2_of", "main_signal", "lines", "xpx", "sa_atr", "assert_i1",
    "video_rows", "st_ids", "pairs", "code_facts",
    "CLAIM_WINDOWS", "CLAIM_WINDOWS_OK", "CLAIM48_TF", "EPISODE49", "PRICE_TOL", "HOLD_TOL", "R_TOL", "R_TOL_ABS",
    "decided", "claim48_counts", "claim48", "episode_check", "claim49",
]

MODULE = "tradeiq3_rules_pmax"         # the Context cache's module key
KEY = "pmax"                           # 1.1's module key
FAMILY = C.FAMILY_OF[KEY]              # 7.1: PMAX
MAIN = C.MAIN_RULE[KEY]                # 6: the main rule token, "PMAX"
SAR = "PMAX-SAR"                       # 6.5: the script's own model
RULES = C.RULES[KEY]                   # 6.5's rule names: PMAX, PMAX-SAR
SERIES = C.MAIN_SERIES[KEY]            # 3.5: "PMAX: events, direction, bands" (W 53, merge yes)
TFS = C.TFS                            # 5.1: 1H, 4H, 1D
SIDES = C.SIDES                        # LS, LO
VIDEO_FILTER = C.VIDEO_FILTER[KEY]     # 6.5: K = D50 ...
VIDEO_SIDE = C.VIDEO_SIDE[KEY]         # ... with LO: K7 = PMAX|4H|LO|D50
EXTRA_TF = "4H"                        # 6.5: the SA, D50B / D50C and XPX rows run on 4H
SRC = "hl2"                            # reading 21: the source is hl2 (the average and XPX's price crosses)
# 6.5's defaults (ATR 10 Wilder, multiplier 3, EMA(10) of hl2) and reading 15 (the EMA seeded with its first value),
# as port A's keywords; the same as tradeiq3_filters.PMAX_INPUTS, which AG-PMAX's direction reads
PMAX_INPUTS: Dict[str, object] = {"src": SRC, "periods": 10, "multiplier": 3.0, "mav": "EMA", "length": 10,
                                  "change_atr": True, "ema_seed": "first"}
NAN = math.nan
_INT_KEYS = ("dir", "flip")            # port A's int8 outputs; FLOAT_KEYS are float64, the rest bool

# PREREG 6.5's table, row by row: (rows, rule, sides, timeframes, filters, exits, stop, count, status, shared). The
# filters "CF" are 5.4's set of each timeframe, "C1" its C1 extras ("as ST"). The shared rows are section 6's
# (tradeiq3_rules_common.shared_rows); the others are this section's extras
TABLE: Tuple[Tuple[str, str, Tuple[str, ...], Tuple[str, ...], object, Tuple[str, ...], str, int, str, bool], ...] = (
    ("PMAX, the base set", MAIN, SIDES, TFS, "CF", ("X0",), "S2", 38, "eligible", True),
    ("PMAX, the C1 extras", MAIN, SIDES, ("1H", "4H"), "C1", ("X0",), "S2", 8, "eligible", True),
    ("PMAX, the exits", MAIN, SIDES, ("4H",), ("F0", VIDEO_FILTER), ("XT2", "XT3", "XBE", "XTL"), "S2", 16,
     "eligible", True),
    ("PMAX-SAR, the script's own model", SAR, SIDES, TFS, ("F0",), ("X0",), "S0", 6, "eligible", False),
    ("PMAX with its own ATR(10) stop", MAIN, SIDES, (EXTRA_TF,), ("F0",), ("X0",), "SA", 2, "sensitivity", True),
    ("PMAX with D50 readings (b) and (c)", MAIN, SIDES, (EXTRA_TF,), ("D50B", "D50C"), ("X0",), "S2", 4,
     "sensitivity", False),
    ("PMAX with the hl2 / PMax price cross as an earlier exit", MAIN, SIDES, (EXTRA_TF,), ("F0",), ("XPX",), "S2", 2,
     "sensitivity", False),
)
# 6.5's total and 6.11: (family, status) -> rows per symbol
EXPECTED: Dict[str, Dict[Tuple[str, str], int]] = {
    **{s: {(FAMILY, "eligible"): 68, (FAMILY, "sensitivity"): 8} for s in C.SYMBOLS},
    **{s: {(FAMILY, "claim-market information"): 2} for s in C.CLAIM_SYMBOLS},
}


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _check_tf(tf: str) -> None:
    if tf not in TFS:
        raise ValueError(f"{tf}: PMax's rows run on {', '.join(TFS)} (PREREG 5.1)")


# ───────────────────────────── the grid (6, 6.5, 6.11) ─────────────────────────────

def _filters_of(filters, tf: str) -> Tuple[str, ...]:
    if filters == "CF":
        return C.CF[tf]
    if filters == "C1":
        return C.C1_FILTERS[tf]
    return tuple(filters)


def _table_rows(symbol: str, entry) -> List[M.Variant]:
    what, rule, sides, tfs, filters, exits, stop, n, status, _ = entry
    rows = [C.variant(symbol, tf, KEY, rule, side, f, x, stop, status=None if status == "eligible" else status)
            for tf in tfs for side in sides for f in _filters_of(filters, tf) for x in exits]
    if len(rows) != n:
        raise AssertionError(f"{what}: {len(rows)} rows, PREREG 6.5 gives {n}")
    return rows


def variants(symbol: str) -> List[M.Variant]:
    """
    EXACTLY 6.5's rows of ``symbol`` (the module docstring's table): on XAUUSDm and BTCUSDm 76 rows, 68 eligible and 8
    sensitivity: section 6's shared rows first (``tradeiq3_rules_common.shared_rows``: the base set by timeframe, side
    and CF; the C1 extras; the exits by side, filter and exit; the SA rows), checked against 6.5's table, then
    PMAX-SAR by timeframe and side, the D50B / D50C rows by side and filter, and the XPX rows by side; on EURUSDm,
    GBPUSDm, USDJPYm and USTECm the two claim-market rows V(PMAX) and K7 (6.11); none on a transfer market (7.10 moves
    frozen rows there). Raises for a symbol that is not the study's.
    """
    out = C.shared_rows(symbol, KEY)
    if symbol not in C.SYMBOLS:
        return out
    shared = [v.id for e in TABLE if e[9] for v in _table_rows(symbol, e)]
    if sorted(v.id for v in out) != sorted(shared):
        raise AssertionError(f"{symbol}: section 6's shared rows of PMAX are not 6.5's base set, C1 extras, exits and "
                             "SA rows")
    for e in TABLE:
        if not e[9]:
            out += _table_rows(symbol, e)
    return out


def plan_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """The rows ``variants(symbol)`` gives per (family, status), for the grid's check (6.12)."""
    return C.plan_counts(variants(symbol))


def expected_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """6.5's and 6.11's rows per (family, status) on ``symbol`` (none on a transfer market)."""
    if symbol not in C.ALL_SYMBOLS:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(C.ALL_SYMBOLS)})")
    return dict(EXPECTED.get(symbol, {}))


_CANON: Dict[str, Dict[str, M.Variant]] = {}


def _canonical(symbol: str) -> Dict[str, M.Variant]:
    if symbol not in _CANON:
        _CANON[symbol] = {v.id: v for v in variants(symbol)}
    return _CANON[symbol]


def row_of(variant: M.Variant) -> M.Variant:
    """
    The canonical row of ``variant``: the row of ``variants(symbol)`` with its id (its settings, not the caller's), or
    for a transfer row (7.10) ``C.transfer_variant`` of the gold or BTC row its ``params['from_id']`` names. Raises
    ValueError for anything that is not a row of PREREG 6.5 / 6.11 (reading 11).
    """
    if not isinstance(variant, M.Variant):
        raise TypeError("a tradeiq2_market.Variant (tradeiq3_rules_pmax.variants)")
    if variant.symbol in C.TRANSFER_SYMBOLS:
        src = str((variant.params or {}).get("from_id", ""))
        frozen = None
        try:
            origin = C.parse_id(src)
        except ValueError:
            origin = None
        if origin is not None and origin.symbol in C.SYMBOLS:
            frozen = _canonical(origin.symbol).get(src)
        tv = None if frozen is None else C.transfer_variant(frozen, variant.symbol)
        if tv is None or tv.id != variant.id or (tv.tf, tv.family) != (variant.tf, variant.family):
            raise ValueError(f"{variant.id}: not a transfer copy of a row of PREREG 6.5 (from_id {src!r})")
        return tv
    v = _canonical(variant.symbol).get(variant.id) if variant.symbol in C.GRID_SYMBOLS else None
    if v is None or (v.tf, v.family) != (variant.tf, variant.family):
        raise ValueError(f"{variant.id}: not a row of PREREG 6.5 / 6.11 (tradeiq3_rules_pmax.variants)")
    return v


def video_rows(symbol: str) -> Dict[str, str]:
    """The video's rows of PMax on ``symbol`` (6, 6.5, 8.1): V, K (= K7 = K10, LO with D50), and on gold and BTC also
    K6 (= VLO, LO with F0) and V1H; each a row of ``variants(symbol)``."""
    ids = C.video_ids(symbol, KEY)
    out = {"V": ids["V"], "K": ids["K"], "K7": ids["K"], "K10": ids["K"]}
    if symbol in C.SYMBOLS:
        out.update({"K6": ids["VLO"], "VLO": ids["VLO"], "V1H": ids["V1H"]})
    known = _canonical(symbol)
    if not all(x in known for x in out.values()):
        raise AssertionError(f"{symbol}: the video's rows are rows of the grid (PREREG 6)")
    return out


# ───────────────────────────── the indicator, cached in the Context ─────────────────────────────

def assert_i1(out: Mapping[str, np.ndarray]) -> None:
    """Reading 21: invariant I1 on every bar of a port A output (``tradeiq3_ind_pmax.i1_violations``: the labels are
    the direction's flips; where the ATR is above 0 and the average and the line exist, the line lies below the
    average while the direction is up and above it while down). Raises AssertionError naming no bar, value or count
    (3.4; 11 item 9)."""
    if bool(np.asarray(PM.i1_violations(out), bool).any()):
        raise AssertionError("PMAX: invariant I1 fails (PREREG 6.5, reading 21: the labels are the direction's flips "
                             "and the line lies on the trade's side of the average); nothing more is printed "
                             "(PREREG 3.4)")


def _port(o, h, l, c) -> Dict[str, np.ndarray]:
    """Port A on one timeframe's bid bars with the rows' inputs, its contract and I1 checked."""
    out = PM.pmax(o, h, l, c, **PMAX_INPUTS)
    if tuple(out) != PM.KEYS or any(np.shape(x) != (len(c),) for x in out.values()):
        raise AssertionError("PMax port A's contract changed (tradeiq3_ind_pmax.KEYS)")
    assert_i1(out)
    return out


def _key() -> Dict[str, object]:
    return {"series": SERIES, **PMAX_INPUTS}


def pmax_of(ctx: M.Context, tf: str) -> Mapping[str, np.ndarray]:
    """
    Port A (``tradeiq3_ind_pmax.pmax``) on the bid bars ``ctx.bars(tf)`` from the first bar the market holds, with
    6.5's inputs (``PMAX_INPUTS``), every key of ``tradeiq3_ind_pmax.KEYS`` read-only, I1 asserted (reading 21),
    cached under (MODULE, tf, {'series': 'PMAX', ...}). Every value of bar t is known at its close.
    """
    _check_tf(tf)

    def make():
        b = ctx.bars(tf)
        return {k: _ro(x) for k, x in _port(b.o, b.h, b.l, b.c).items()}
    return ctx.get(MODULE, tf, _key(), make)


def _pack(out: Mapping[str, object], n: int) -> Dict[str, np.ndarray]:
    """A hand-made output as port A's (its keys and dtypes, one value per bar), read-only, I1 asserted."""
    if set(out) != set(PM.KEYS):
        raise ValueError(f"a PMax output has exactly port A's keys {PM.KEYS}")
    p: Dict[str, np.ndarray] = {}
    for k in PM.KEYS:
        dt = np.float64 if k in PM.FLOAT_KEYS else (np.int8 if k in _INT_KEYS else bool)
        a = np.array(out[k], dtype=dt)
        if a.shape != (n,):
            raise ValueError(f"{k}: one value per bar ({n}) is expected, got shape {a.shape}")
        p[k] = _ro(a)
    assert_i1(p)
    return p


def use_pmax(ctx: M.Context, tf: str, out: Mapping[str, object]) -> Mapping[str, np.ndarray]:
    """Put ``out`` (a dict with exactly port A's keys, one value per bar of ``ctx.bars(tf)``, keeping I1) in the
    context's cache as PMax's output on ``tf`` (hand-made tests and diagnostics only; reading 12). Refuses when one is
    already there."""
    _check_tf(tf)
    mine = _pack(out, len(ctx.bars(tf)))
    if ctx.get(MODULE, tf, _key(), lambda: mine) is not mine:
        raise ValueError(f"the {tf} PMax output of this context is already computed (use a fresh context)")
    return mine


def hl2_of(ctx: M.Context, tf: str) -> np.ndarray:
    """hl2 of ``ctx.bars(tf)``, the port's source (reading 21: (high + low) / 2), read-only."""
    _check_tf(tf)
    b = ctx.bars(tf)
    return _ro(PM.source(b.o, b.h, b.l, b.c, SRC))


def main_signal(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """PMax's main rule events (buy, sell) per bar of ``ctx.bars(tf)``, known at each bar's close (6.5): the labels,
    MAvg crossing over / under PMax, which I1 makes the direction's flips. The arrays every PMAX row reads, and the
    combo module's rows that trade PMax's signal (6.10)."""
    o = pmax_of(ctx, tf)
    return o["buy"], o["sell"]


def lines(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """XTL's levels (4.5; reading 3): (longStop for longs, shortStop for shorts) per bar, the port's final bands after
    the ratchet (``long_stop``, ``short_stop``), NaN on bars 0-8."""
    o = pmax_of(ctx, tf)
    return o["long_stop"], o["short_stop"]


def xpx(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """XPX's exit masks (4.5; reading 4): (crossunder(hl2, PMax), crossover(hl2, PMax)) per bar, a long's and a short's,
    ``tradeiq3_rules_common.xpx_exits`` of hl2 and the port's PMax line, read-only, cached."""
    _check_tf(tf)
    o = pmax_of(ctx, tf)

    def make():
        dn, up = C.xpx_exits(hl2_of(ctx, tf), o["pmax"])
        return _ro(np.array(dn, bool)), _ro(np.array(up, bool))
    return ctx.get(MODULE, tf, {"series": "PMAX XPX", **PMAX_INPUTS}, make)


def sa_atr(ctx: M.Context, tf: str) -> np.ndarray:
    """SA's ATR (4.5; reading 5): the script's own Wilder ATR(10), the port's ``atr`` (from bar 9)."""
    return pmax_of(ctx, tf)["atr"]


# the series this module owns in the warm-up registry (3.5): what the merge check compares

def _direction(out: Mapping[str, np.ndarray]) -> np.ndarray:
    return np.where(np.isfinite(np.asarray(out["pmax"], np.float64)), np.asarray(out["dir"], np.int64),
                    0).astype(np.int8)


def _c_pmax(o, h, l, c, v, t, **_):
    out = _port(o, h, l, c)
    dn, up = C.xpx_exits(PM.source(o, h, l, c, SRC), out["pmax"])
    return {"buy": out["buy"], "sell": out["sell"], "direction": _direction(out), "xpx_long": np.array(dn, bool),
            "xpx_short": np.array(up, bool)}


C.attach(SERIES, _c_pmax)


# ───────────────────────────── build, warm, words ─────────────────────────────

def build(variant: M.Variant, ctx: M.Context) -> C.SignalExec:
    """
    The EVENTS Exec of one row of ``variants`` (or its transfer copy, ``row_of``): PMax's events (``main_signal``;
    PMAX and PMAX-SAR alike) under the video's protocol with the row's side, filter, exit and stop
    (``tradeiq3_rules_common.exec_of``), handing the exit and stop tokens exactly what they read (4.5): XTL the bands
    (``lines``), XPX the price crossings (``xpx``), SA the script's ATR(10) (``sa_atr``). The Exec's label is the
    row's id.
    """
    v = row_of(variant)
    if v.symbol != ctx.symbol:
        raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
    p = v.params
    buy, sell = main_signal(ctx, v.tf)
    kw: Dict[str, object] = {}
    if p["exit"] == "XTL":
        kw["lines"] = lines(ctx, v.tf)
    elif p["exit"] == "XPX":
        kw["exit_long"], kw["exit_short"] = xpx(ctx, v.tf)
    if p["stop"] == "SA":
        kw["sa_atr"] = sa_atr(ctx, v.tf)
    return C.exec_of(ctx, v, buy, sell, **kw)


def warm(ctx: M.Context, variants_: Sequence[M.Variant]) -> None:
    """Compute in the parent, before the driver forks its workers, every array the given rows read: port A's output on
    each row's timeframe, XPX's masks, and what ``signal_exec`` reads (``tradeiq3_rules_common.warm_row``: ATR(14),
    the filter)."""
    for v in variants_:
        v = row_of(v)
        if v.symbol != ctx.symbol:
            raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
        pmax_of(ctx, v.tf)
        if v.params["exit"] == "XPX":
            xpx(ctx, v.tf)
        C.warm_row(ctx, v)


_SIGNAL = ("Profit Maximizer's events (PMax, KivancOzbilgic; ATR 10 Wilder, multiplier 3, moving average EMA(10) of hl2 "
           "seeded with its first value): the long band is the average minus 3 x ATR(10), raised to the previous "
           "bar's long band while the average stays strictly above that band (else reset to its raw value), the short "
           "band the mirror; the direction starts up, turns down when the average falls strictly below the previous "
           "bar's long band and up when it rises strictly above the previous bar's short band; the PMax line is the "
           "long band while up and the short band while down; a buy (sell) event is the average crossing over (under) "
           "the PMax line, which is exactly a flip of the direction (invariant I1), so the events alternate")
SIGNAL_WORDS: Dict[str, str] = {
    MAIN: _SIGNAL,
    SAR: (f"the script's own model, always in the market on LS (each event reverses the position) and long or flat on "
          f"LO, on {_SIGNAL}"),
}


def signal_words(variant: M.Variant) -> str:
    """The row's events in words (the signal part of ``describe``)."""
    return SIGNAL_WORDS[str(row_of(variant).params["rule"])]


def describe(variant: M.Variant) -> str:
    """The row in words (the driver's FINALISTS.md): the signal, then ``tradeiq3_rules_common.describe_row``'s side,
    execution, stop, exit and filter, the levels XTL trails and the ATR SA reads, and the status of a row that is not
    eligible."""
    v = row_of(variant)
    p = v.params
    text = C.describe_row(v, signal_words(v))
    if p["exit"] == "XTL":
        text += (". The trailing levels: the long band (longStop) for a long and the short band (shortStop) for a "
                 "short, each as the script computes it at the bar's close after its ratchet")
    if p["exit"] == "XPX":
        text += ". hl2 is (high + low) / 2 of the bar, the script's source"
    if p["stop"] == "SA":
        text += ". The script's own ATR: Wilder's ATR(10) of the true range"
    status = str(p["status"])
    if status != "eligible":
        text += f". Status: {C.words('status', status)}"
    return text


# ───────────────────────────── 7.12's pairs and 8.4's statement ─────────────────────────────

def st_ids(symbol: str) -> set:
    """The ids of 6.1's ST rows a PMAX row can share its tokens with (reading 10): ST's shared rows (the base set, the C1
    extras, the exits with F0 and E200, the SA rows) and ST-SAR's six (F0, X0, S0); ST-PINE has no PMAX twin."""
    if symbol not in C.SYMBOLS:
        return set()
    ids = {v.id for v in C.shared_rows(symbol, "st")}
    ids |= {C.make_id(symbol, tf, "ST", "ST-SAR", side, "F0", "X0", "S0") for tf in TFS for side in SIDES}
    return ids


def pairs(symbol: str) -> List[Tuple[str, str, str]]:
    """7.12's pairs that this script has (6.5: '"Does crossing with an EMA help?" is answered by pairing every PMAX row
    with the ST row of the same tokens'): (the PMAX row, the ST row with the same symbol, timeframe, side, filter, exit
    and stop, what is compared), for every PMAX row of gold or BTC whose ST twin 6.1 has (reading 10)."""
    if symbol not in C.SYMBOLS:
        return []
    st = st_ids(symbol)
    out = []
    for v in variants(symbol):
        r = C.tokens(v)
        sid = C.make_id(symbol, r.tf, "ST", "ST-SAR" if r.rule == SAR else "ST", r.side, r.filter, r.exit, r.stop)
        if sid in st:
            out.append((v.id, sid, "PMAX against ST with the same tokens: does crossing with an EMA help? (6.5, 7.12)"))
    return out


def code_facts() -> List[Dict[str, object]]:
    """8.4's PMAX statement, settled by the code ("It flips when an EMA crosses the line: true. The EMA is of hl2, not
    of the close"; ``porting/pmax.md`` section 1 confirms it): each row the statement, what the port runs, and whether
    it holds by the rows' inputs and the port's defaults."""
    d = PM.DEFAULTS
    return [
        {"statement": "it flips when an EMA crosses the line",
         "code": (f"the events are the average crossing the PMax line (L93, L95), the average {PMAX_INPUTS['mav']}"
                  f"({PMAX_INPUTS['length']}); invariant I1 makes them the direction's flips, asserted on every bar "
                  "this module computes (reading 21)"),
         "holds": PMAX_INPUTS["mav"] == d["mav"] == "EMA" and PMAX_INPUTS["length"] == d["length"] == 10},
        {"statement": "the EMA is of hl2, not of the close",
         "code": f"src = {PMAX_INPUTS['src']} (L8), for the average and for the price crosses",
         "holds": PMAX_INPUTS["src"] == d["src"] == "hl2"},
    ]


# ───────────────────────────── the claims (8.1-8.3) ─────────────────────────────

CLAIM_WINDOWS = ("cw",)                # 8.1: the video's window (after both freezes, e1 as information)
CLAIM_WINDOWS_OK = ("cw", "e1")        # the windows a claim of this module is computed on
CLAIM48_TF = "4H"                      # 8.2 claim 48: the PMAX and ST ports, 4H
PRICE_TOL = {C.GOLD: 0.02, C.BTC: 0.02, "EURUSDm": 0.005, "GBPUSDm": 0.005, "USDJPYm": 0.005}   # 8.3
HOLD_TOL = 0.25                        # 8.3: holding times within +-25%
R_TOL, R_TOL_ABS = 0.25, 1.0           # 8.3: R within +-25% or +-1R, whichever is wider
EPISODE49: Dict[str, object] = {       # 8.3's PMAX episode (information)
    "symbol": "USDJPYm", "tf": "4H", "side": 1, "decided": ("2021-09-01", "2021-10-09"), "fill": 110.4,
    "hold_days": 35.0, "exit": 113.6, "r": 8.2, "next_side": -1, "next_stop": True,
    "text": ("a long with its entry decision from 2021-09-01 to 2021-10-08, its fill near 110.4, held about 35 days, "
             "its exit fill near 113.6, R about 8.2; the next trade is a short that ends at its stop"),
}
CLAIM_KEYS = ("claim", "part", "symbol", "window", "rows", "test", "class", "holds", "verdict", "note", "start", "end",
              "information")
_STOP_REASONS = ("stop", "gap stop")


def decided(bars, start, end) -> np.ndarray:
    """The bars decided inside [start, end): closing after its start and filling before its end (4.1's candidates;
    reading 8)."""
    a_s, z_s = M.s_of(start), M.s_of(end)
    tc, jx = np.asarray(bars.tc, np.int64), np.asarray(bars.ex, np.int64)
    m1 = np.asarray(bars.m1_t, np.int64)
    fill = np.where(jx < len(m1), m1[np.minimum(jx, len(m1) - 1)], np.iinfo(np.int64).max)
    return (tc > a_s) & (fill < z_s)


def _span(ev, window: str, symbol: str) -> Tuple[str, str]:
    fn = getattr(ev, "span", None)
    return tuple(fn(window, symbol)) if callable(fn) else S.window_span3(window, symbol)


def _windows(ev) -> Tuple[str, ...]:
    w = getattr(ev, "windows", None) or CLAIM_WINDOWS
    w = (w,) if isinstance(w, str) else tuple(w)
    bad = [x for x in w if x not in CLAIM_WINDOWS_OK]
    if bad:
        raise ValueError(f"claims 48 and 49 are computed on cw, and after both freezes shown on e1 (PREREG 8.1); not "
                         f"{bad}")
    return w


def _markets(ev) -> List[str]:
    return list(getattr(ev, "symbols", C.SYMBOLS))


def _row(claim: int, part: str, symbol: str, window: str, rows: str, test: str, cls: str, holds: Optional[bool],
         note: str, start: str, end: str, why: str = "", information: bool = False, **figures) -> Dict[str, object]:
    verdict = ("holds" if holds else "does not hold") if holds is not None else f"cannot be tested here ({why})"
    return {"claim": claim, "part": part, "symbol": symbol, "window": window, "rows": rows, "test": test,
            "class": cls, "holds": holds, "verdict": verdict, "note": note, "start": start, "end": end,
            "information": bool(information), **figures}


def _st_events(ctx: M.Context, tf: str) -> np.ndarray:
    """The ST port's flips (buy or sell) on ``ctx.bars(tf)`` with 6.1's inputs, read-only, cached."""
    def make():
        b = ctx.bars(tf)
        o = STP.st(b.o, b.h, b.l, b.c, **F3.ST_INPUTS)
        return _ro(np.asarray(o["buy"], bool) | np.asarray(o["sell"], bool))
    return ctx.get(MODULE, tf, {"series": "ST (10, 3) events", **F3.ST_INPUTS}, make)


def claim48_counts(ctx: M.Context, window: str = "cw", span=None) -> Dict[str, object]:
    """
    Claim 48's counts on ``ctx``'s 4H bars (8.2: "the PMAX and ST ports, 4H, cw"; reading 8): the PMAX port's events
    and the ST port's flips, both sides, at the window's decision bars (``decided``), their number per year over the
    window's calendar days / 365.25 (4.6), and the first open and the last close of the bars counted. The window
    (``span``, default the shim's 3.1 window) goes through the shim's ``score_guard`` (a sealed window is refused
    before both freezes, 3.3), and the market must hold it. Counts only, no profit or loss.
    """
    a, z = (str(span[0]), str(span[1])) if span is not None else S.window_span3(window, ctx.symbol)
    S.score_guard(ctx.symbol, a, z, f"claim 48 ({ctx.symbol} {CLAIM48_TF}, {window})")
    a_s, z_s = M.s_of(a), M.s_of(z)
    if int(ctx.mk.t[0]) > a_s or int(ctx.mk.end_s) < z_s:
        raise ValueError(f"claim 48: the market does not hold {window} ({a} .. {z})")
    b = ctx.bars(CLAIM48_TF)
    m = decided(b, a_s, z_s)
    buy, sell = main_signal(ctx, CLAIM48_TF)
    pm = int(((np.asarray(buy, bool) | np.asarray(sell, bool)) & m).sum())
    st = int((_st_events(ctx, CLAIM48_TF) & m).sum())
    years = (z_s - a_s) / S.DAY / S.YEAR_DAYS
    idx = np.flatnonzero(m)
    return {"symbol": ctx.symbol, "window": window, "bars": int(m.sum()), "pmax_events": pm, "st_events": st,
            "years": years, "pmax_per_year": pm / years, "st_per_year": st / years,
            "start": str(M.utc(int(b.t[idx[0]]))) if len(idx) else "",
            "end": str(M.utc(int(b.tc[idx[-1]]))) if len(idx) else ""}


def claim48(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-48 extra (8.2 claim 48: "One wild candle cannot flip it: it flips less than ST"), per market of
    gold and BTC among ``ev.symbols`` and window of ``ev.windows`` (default ``("cw",)``; ``e1`` after both freezes,
    information): D, PMAX's events per year strictly below ST's on the two ports' 4H bars (``claim48_counts``;
    reading 8). One row per market and window, with the counts and the figures per year.
    """
    out = []
    windows = _windows(ev)
    for s in [x for x in _markets(ev) if x in C.SYMBOLS]:
        ctx = ev.context(s)
        for w in windows:
            x = claim48_counts(ctx, w, _span(ev, w, s))
            n = x["bars"]
            holds = (x["pmax_per_year"] < x["st_per_year"]) if n else None
            out.append(_row(
                48, "PMAX flips less than ST: its events per year are fewer than ST's", s, w,
                "the PMAX and ST ports, 4H",
                "events per year (buy and sell, both sides, before any filter) at the window's 4H decision bars: "
                "PMAX's < ST's", "D", holds,
                f"PMAX {x['pmax_events']} events ({x['pmax_per_year']:.2f} a year), ST {x['st_events']} "
                f"({x['st_per_year']:.2f} a year), on {n} 4H bars over {x['years']:.3f} years",
                x["start"], x["end"], "no 4H bar decided in the window", information=w != "cw",
                bars=n, years=x["years"], pmax_events=x["pmax_events"], st_events=x["st_events"],
                pmax_per_year=x["pmax_per_year"], st_per_year=x["st_per_year"]))
    return out


def episode_check(trades: pd.DataFrame, tc, spec: Mapping[str, object], symbol: str) -> Dict[str, object]:
    """
    8.3's check of one episode on a row's trades (the harness's trades with ``bar``, the decision bar, ``side``,
    ``entry``, ``exit``, ``hold_h``, ``r`` and ``reason``; ``tc``: the signal bars' close times): every trade of the
    side ``spec['side']`` whose decision bar closes in ``spec['decided']`` = [start, end), its parts (the fill, the
    holding time, the exit fill, R, the next trade's side and stop exit) and whether it passes all (reading 9).
    Returns the number of candidates, ``holds`` and the best candidate (the most parts held, then the smallest R
    error).
    """
    a_s, z_s = (M.s_of(x) for x in spec["decided"])
    tc = np.asarray(tc, np.int64)
    tol = PRICE_TOL.get(symbol, 0.02)
    out: Dict[str, object] = {"candidates": 0, "holds": False, "best": None}
    if len(trades) == 0:
        return out
    bar = trades["bar"].to_numpy(np.int64)
    dec = tc[np.clip(bar, 0, len(tc) - 1)]
    side = trades["side"].to_numpy(np.int64)
    cand = np.flatnonzero((side == int(spec["side"])) & (dec >= a_s) & (dec < z_s))
    out["candidates"] = int(len(cand))
    r_tol = max(R_TOL * abs(float(spec["r"])), R_TOL_ABS)
    best_key = None
    for i in cand.tolist():
        t = trades.iloc[i]
        nxt = trades.iloc[i + 1] if i + 1 < len(trades) else None
        r = float(t["r"])
        parts = {
            "fill": abs(float(t["entry"]) / float(spec["fill"]) - 1.0) <= tol,
            "hold": abs(float(t["hold_h"]) / 24.0 / float(spec["hold_days"]) - 1.0) <= HOLD_TOL,
            "exit": abs(float(t["exit"]) / float(spec["exit"]) - 1.0) <= tol,
            "r": bool(np.isfinite(r) and abs(r - float(spec["r"])) <= r_tol),
            "next": bool(nxt is not None and int(nxt["side"]) == int(spec["next_side"])
                         and (not spec["next_stop"] or str(nxt["reason"]) in _STOP_REASONS)),
        }
        key = (sum(parts.values()), -abs(r - float(spec["r"])) if np.isfinite(r) else -1e300)
        if best_key is None or key > best_key:
            best_key = key
            out["best"] = {"trade": i, "decided": str(M.utc(int(dec[i]))), "entry": float(t["entry"]),
                           "exit": float(t["exit"]), "hold_days": float(t["hold_h"]) / 24.0, "r": r,
                           "next_side": None if nxt is None else int(nxt["side"]),
                           "next_reason": None if nxt is None else str(nxt["reason"]), "parts": parts}
        if all(parts.values()):
            out["holds"] = True
    return out


def claim49(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-49 extra (8.2 claim 49, 8.3's episode "49 USDJPYm, September 2021", information): V(PMAX) on
    USDJPYm at x1.0 on each window of ``ev.windows`` that holds the episode's decision span, E: a long decided from
    2021-09-01 to 2021-10-08 near 110.4, held about 35 days, out near 113.6 with R about 8.2, followed by a short that
    ends at its stop (reading 9). Runs only when ``ev.symbols`` hands over USDJPYm; a window without the decision span
    cannot test it; Solana's half cannot be tested here (8.5).
    """
    spec = EPISODE49
    s = str(spec["symbol"])
    windows = _windows(ev)
    if s not in _markets(ev):
        return []
    ctx = ev.context(s)
    v = _canonical(s)[video_rows(s)["V"]]
    b = ctx.bars(str(spec["tf"]))
    part = "the USDJPY September 2021 long (8.3)"
    out = []
    for w in windows:
        a, z = _span(ev, w, s)
        d0, d1 = (M.s_of(x) for x in spec["decided"])
        if not (M.s_of(a) <= d0 and d1 <= M.s_of(z)):
            out.append(_row(49, part, s, w, v.id, str(spec["text"]), "E", None, "", "", "",
                            "the episode lies outside the window", information=True))
            continue
        r = S.run_exec3(ctx.mk, build(v, ctx), a, z, 1.0)
        x = episode_check(r.trades, b.tc, spec, s)
        best = x["best"]
        note = f"information (8.2: a claim market); {x['candidates']} long(s) decided from 2021-09-01 to 2021-10-08"
        if best:
            nxt = {1: "a long", -1: "a short"}.get(best["next_side"], "none")
            note += (f"; the closest: decided {best['decided']}, fill {best['entry']:.3f}, out {best['exit']:.3f} after "
                     f"{best['hold_days']:.1f} days, R {best['r']:.2f}, the next trade {nxt}"
                     f"{'' if best['next_reason'] is None else ' out at ' + best['next_reason']}; parts held: "
                     f"{', '.join(k for k, ok in best['parts'].items() if ok) or 'none'}")
        tr = r.trades
        out.append(_row(49, part, s, w, v.id, str(spec["text"]), "E", bool(x["holds"]), note,
                        str(tr.entry_time.min()) if len(tr) else "", str(tr.exit_time.max()) if len(tr) else "",
                        information=True, candidates=x["candidates"]))
    return out
