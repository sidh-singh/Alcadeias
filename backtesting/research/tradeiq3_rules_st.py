"""
Supertrend (KivancOzbilgic, Pine v4) as rules (study 4, TradeIQ video 3, PREREG section 6.1): the st module of the
driver (``tradeiq3.py``), with ``variants(symbol)``, ``build(variant, ctx)``, ``describe(variant)``, ``warm(ctx,
variants)`` and ``plan_counts(symbol)``; what the combo module and the other rule modules read of Supertrend:
``main_signal(ctx, tf)`` (its events), ``lines(ctx, tf)`` (XTL's levels: U for longs, D for shorts) and
``video_run`` (V(ST)'s run, for the episodes of other scripts' claims); the series of the warm-up rule it owns (3.5,
attached at import); and the extras of the claims whose measurement names Supertrend (8.2-8.4).

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_common as C, tradeiq3_rules_st as ST
    ctx = S.Context3(S.load3("XAUUSDm"))          # the shim's guarded market, from the data start to 2026-11-13
    vs = ST.variants("XAUUSDm")                   # 76 rows: 74 eligible, 2 sensitivity (6.1); 2 on a claim market
    ex = ST.build(vs[0], ctx)                     # a C.SignalExec (a tradeiq2_market Exec): 1H|ST|ST|LS|F0|X0|S2
    res = S.run_variant3(ctx, vs[0], ex, inputs=C.score_inputs(ex))      # the shim scores it (4.1, 4.6)
    buy, sell = ST.main_signal(ctx, "4H")         # Supertrend's flips, for the combo module's ST rows (6.10)
    up, dn = ST.lines(ctx, "4H")                  # XTL's levels (4.5): U(b) for longs, D(b) for shorts
    rows = ST.claim12(ev)                         # ev: the driver's claims evidence (8.2 claim 12, 8.3's episodes)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; read with ``DEVIATIONS.md``): 6.1 (the rows,
their tokens, statuses and counts; ``external._supertrend`` as the third opinion), 6's shared part (the base set, the
C1 extras of 5.4, the exit variants, the video's rows V, K = K1 and V1H = K2, the SA rows, the ids, eligibility),
6.11 (the claim-market rows), 6.12 (the counts), 3.5 (the series "ST (10, 3)" and "ST-PINE": W 53, merge check yes),
4.1-4.5 (execution, the video's protocol X0 with the stop S2, costs, R and R14, the exit and stop tokens XT2, XT3, XBE,
XTL, SA and S0), 5.3-5.5 (the filters CF and the C1 extras, and how a filter applies), 7.1-7.2 (family ST, the
statuses), 7.6 (every row's matched Supertrend row is a row of this module), 7.12 (the pairs), 8.1-8.4 (claims 12,
48 and 67, 8.3's episodes, 8.4's statement) and readings 1-3 and 7 of section 10. The indicator is the reconciled
port A ``tradeiq3_ind_st`` (equal bit for bit to port B on the study's bars; ``porting/st.md``) with the script's
defaults (6.1: ATR period 10 with Wilder's ATR, ``changeATR`` true, source hl2, multiplier 3), and for ST-PINE the
same port's ``pine_supertrend`` (TradingView's ``ta.supertrend``; 5.6 puts that built-in in the ST port, and its
reconciliation with port B is the port's, 5.6). The video's
protocol, the ids, the statuses and the series registry are ``tradeiq3_rules_common`` (C); the filters
``tradeiq3_filters``; the execution study 2's engine through the shim ``tradeiq3_market``. This module loads nothing;
it builds Execs, ids and words, and its claim extras execute through the shim's ``run_exec3`` only. Nothing is tuned:
every number is the plan's, with its section. The script is third-party code, restated in words and never copied
(its lines l.N are those of its plain-text copy, as in ``porting/st.md``).

The rows (6.1; per symbol: gold 76, BTC 76; on each claim market V and K, 6.11)
-------------------------------------------------------------------------------
=========================================== ====== ========== ================= =========== ==== ===== ===========
rows                                        side   TF         filters           exit        stop count status
=========================================== ====== ========== ================= =========== ==== ===== ===========
ST, the base set (C.base_set)               LS, LO 1H 4H 1D   CF (5.4)          X0          S2   38    eligible
ST, the C1 extras (C.c1_extras)             LS, LO 1H 4H      1H: E200-4H,      X0          S2   8     eligible
                                                              E200-1D, F2-1D;
                                                              4H: E200-1D
ST, the exits (C.exit_variants; K = E200)   LS, LO 4H         F0, E200          XT2 XT3 XBE S2   16    eligible
                                                                                XTL
ST-SAR, the script's own model              LS, LO 1H 4H 1D   F0                X0          S0   6     eligible
ST-PINE, a control: ta.supertrend(3, 10)    LS, LO 1H 4H 1D   F0                X0          S2   6     eligible
ST with its own ATR(10) stop (C.sa_rows)    LS, LO 4H         F0                X0          SA   2     sensitivity
=========================================== ====== ========== ================= =========== ==== ===== ===========

76 rows, 74 eligible and 2 sensitivity on each symbol (``C.expected_rows('st', symbol)``). The ids are
``symbol|tf|ST|rule|side|filter|exit|stop`` (6): K1 = ``XAUUSDm|4H|ST|ST|LS|E200|X0|S2`` (6.1: "K = E200 (K1)"), K2 =
V1H(ST) = ``XAUUSDm|1H|ST|ST|LS|F0|X0|S2`` (6.1: "V1H(ST) is K2"), V(ST) = ``XAUUSDm|4H|ST|ST|LS|F0|X0|S2``. On
EURUSDm, GBPUSDm, USDJPYm and USTECm (6.11) the rows are V(ST) and K(ST), status claim-market information. Every row
of every script has its matched Supertrend row ST|tf|side|F0|X0|S2 (7.6) here, in the base set. 6.12 expects 6 of the
74 eligible rows not examinable on a required window on each symbol, the rows that read EMA(200) of 1D (461 bars,
3.5): the two 1D rows with E200 and the four with E200-1D (1H and 4H): 68 selectable. ``DATA.md``'s counts decide
that, not this module. A transfer row (7.10, after both freezes) is a frozen gold or BTC row moved by
``C.transfer_variant``; ``build`` accepts it on that market.

What a row does (6.1, 4.2, 4.5, 5.5)
------------------------------------
* THE SIGNAL (6.1 "Signal", spec section 4 steps 1-7): port A on the bid bars of the row's timeframe from the data
  start, the script's inputs (``ST_INPUTS``). The lower band U = hl2 - 3 x ATR(10) ratchets up (the greater of its raw
  value and the previous final U) while the previous close is strictly above the previous final U, and otherwise
  resets to its raw value; where the previous final band is na (the warm-up) the fallback is this bar's raw band. The
  upper band D is the mirror. Both bands run on every bar whatever the trend. The trend starts at +1 on bar 0; it
  flips to -1 on a close strictly below the previous bar's final U and to +1 on a close strictly above the previous
  bar's final D. A buy event is the trend turning +1, a sell event the trend turning -1; they alternate. The rules by
  their rule token:
  - ST (the base set, the C1 extras, the exits, SA, the claim-market rows): those events;
  - ST-SAR (6.1: "the script's own model (always in on LS; long or flat on LO)"): the same events with no stop (S0;
    R on 2 x ATR(14), 4.4): on LS a sell reverses a long and a buy a short, so the row is always in once its first
    event inside the window has filled; on LO a sell only closes the long, so the row is long or flat;
  - ST-PINE (6.1: "a control: TradingView's ``ta.supertrend(3, 10)`` on hl2. It flips against the current band; it
    is a different algorithm (spec trap 4)"): the buy and sell events of port A's ``pine_supertrend`` (factor 3, ATR
    period 10), which the port defines.
* THE PROTOCOL (4.2, 5.5; ``C.signal_exec`` through ``C.exec_of``): a long candidate at every buy event and, on LS
  rows, a short one at every sell event, decided at the bar's close and filled at the next M1 open; the filter allows
  the side at that close (5.5) or there is no candidate; stop S2 = 2 x ATR(14) of the signal timeframe at the decision
  bar from the fill (1R; a candidate without a positive ATR(14) opens nothing); no target; the opposite event exits
  at the next M1 open whatever the filter says (reading 3) and reverses where its own candidate is allowed; LO rows
  take no short. Since Supertrend's events alternate, a same-side event never arrives while a position is open, and
  after a stop the next event is of the other side (4.2 step 6). The exit and stop tokens add (4.5):
  - XT2, XT3: a target at 2 x / 3 x the initial risk from the fill; XBE: the stop to the fill after 1 x the risk in
    favour;
  - XTL: the script's own line as the trailing stop, U(b) (port A's ``up``) for longs and D(b) (``dn``) for shorts
    (4.5), from the close of bar e + 1 (the harness's ``_rows_after``): the level at the close of bar b tightens the
    stop from the next M1 open, and a level at or beyond the bid (a long) or the ask (a short) there is a market exit;
  - SA: the stop 2 x the script's own ATR, Wilder's ATR(10) (port A's ``atr``, na on bars 0-8: a candidate there opens
    nothing);
  - S0 (ST-SAR): no stop; R and R14 on 2 x ATR(14) at the decision bar (4.4).

The series of the warm-up rule (3.5), registered at import
----------------------------------------------------------
``tradeiq3_rules_common`` registers 3.5's table and attaches the compute of "ST (10, 3)" (port A: buy, sell and the
direction where the line exists). This module attaches the compute of "ST-PINE" (the same table row: W 53, merge
check yes): buy, sell and the direction where ``pine_supertrend``'s line exists. Both give discrete values only: the
bands carry a Wilder average and are not compared (3.5 Part 2). A row's reads are ``C.reads_of(v)``: ATR(14) of its
timeframe, "ST (10, 3)" (ST, ST-SAR) or "ST-PINE", and its filter's series; XTL and SA read the "ST (10, 3)" series'
own bands and ATR. No row reads volume.

What is known when (no look-ahead)
----------------------------------
Every array of bar t that ``build`` hands ``C.signal_exec`` is final at t's close: port A's events, bands and ATR(10)
read bars 0 .. t only (its docstring: no ``security`` call, no pivot, no offset), ATR(14) and the filters read bars
closed by t's close (5.2; the higher timeframes the last bar closed by then). The harness fills each decision at the
next M1 open and acts on exits and tightenings from bar e + 1, so a row is causal when its events and lines are: the
tests check it with ``C.assert_causal`` on synthetic markets and, through the memory lock with ``values=False``, at
sampled bars of the real ones (7.5 item 2).

The claims (8.2-8.4; the extras the driver looks up by name)
------------------------------------------------------------
Each extra takes the driver's evidence ``ev``, as the other rule modules' extras read it: ``ev.symbols`` (the markets
of the claim; a claim market's row is information), ``ev.context(symbol)`` (the shim's ``Context3`` from the data
start), ``ev.windows`` (default ``("cw",)``, the video's window, 8.1; after both freezes ``("e1",)`` gives the
information table) and optionally ``ev.span(window, symbol)`` (default ``tradeiq3_market.window_span3``). A row's keys
are ``CLAIM_KEYS`` (claim, part, symbol, window, rows, test, class, holds: True / False / None when the part cannot be
tested, verdict, note, start and end of the trades counted, information: reading 12) and the part's figures. The
extras are computed with the exam, after both freezes (3.4); before them they run only on synthetic markets (the
tests).
* ``claim12(ev)`` (8.2 claim 12, 8.3's episodes; V(ST) at x1.0, executed by the extra itself through ``build`` and the
  shim's ``run_exec3``, the same run as the results' row): (a) BTC, January 2023: a long decided on 2023-01-01 to
  2023-01-15, its fill near $16,860, held about 26 days, its exit fill near $22,800, R about 30; (b) gold, March 2023:
  a long decided in March 2023 with R about 6.8, the trades decided within the 35 days after it (the long excluded)
  6 +- 1, none with R > 0, and the summed R of the long and those trades about 1.6; (c) BTC, June 2022: the trades
  decided in June 2022 number 5 +- 1, all with R < 0, summing to about -3.7R; (d) USDJPYm, 2021-09-01 to 2021-10-13
  (information; computed when USDJPYm is among ``ev.symbols``): 6 +- 1 trades, at least 4 with R < 0, summing to
  about -2R. Prices within +-2% (gold, BTC) or +-0.5% (FX), holding times within +-25%, R within +-25% or +-1R,
  whichever is wider (8.3). XRP 2022, BNB 2023, ETH 2025 and BNB 2025 cannot be tested here (8.2, 8.5): no row.
* ``event_count(ctx, tf, start, end)``: Supertrend's events (flips) at the bars decided inside a window and per year
  of the window: claim 48's ST side ("the PMAX and ST ports, 4H, cw: events per year"), which the PMAX module's
  ``claim48_counts`` reads (no copy of it there) and grades. It equals the ``events_per_year`` column of every ST row
  on that window (4.6; they share the events).
* ``video_run(ctx, start, end, cost)`` and ``decision_times(trades, bars)``: V(ST)'s run and its trades' decision
  times, for the episodes of other scripts that count V(ST)'s trades (8.3's 27(a): "V(ST) has 7 +- 1 trades with
  entry decisions inside that long's holding interval", which the PPST module's ``claim27`` runs with ``video_run``
  and grades).
* ``claim67_pairs(symbol)``: claim 67's ST pairs (4H, F0, LS and LO: X0 against XT2 and XT3); X0 wins a pair when its
  R14 per year is strictly higher.
* ``pairs(symbol)``: 7.12's pair that only this script has: ST-PINE against ST with the same tokens (the control
  against the script's main rule, reading 9).
* ``code_facts()``: 8.4's ST statement, settled by the code ("A line 3 ATR from the candle middle that only rises in
  an uptrend and flips on a close through it: true"), with the port's inputs and readings.
* Claims 1-11 and the parts of claims 13-15, 22, 23, 34, 37, 38, 43, 50, 61, 66 and 67 that name V(ST), K(ST), V1H(ST)
  or ST's 4H STH rows read only the rows' results (their scores and trades on ``cw`` and its halves at x1.0 and x2.0)
  and are the driver's, with no module code. Claim 55's ST whipsaw stretches are the SMB module's (it reads port A
  itself).

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
-----------------------------------------------------------------------------------
1. ST-SAR is the main signal under the video's protocol with S0 (6.1's tokens F0, X0, S0): 4.2 with no stop, so the
   opposite event is the only exit (and the window's end). "Always in on LS" then follows from the alternation of
   the events. A window starts flat (4.1), so the first trade is the first event decided inside the window, and a
   candidate without a positive ATR(14) opens nothing (4.2 step 3 extends the rule to S0's risk); both touch only the
   window's start and the data start.
2. ST-PINE's events are the ``buy`` and ``sell`` keys of ``tradeiq3_ind_st.pine_supertrend(o, h, l, c, factor=3.0,
   atr_period=10)`` on the bid bars (5.6: the ``ta.supertrend`` built-in belongs to the ST port; its ``trend`` is in
   the plan's sign, +1 up). Its rows are kept and run as 6.1 lists them, although ``porting/st.md`` section 9 found
   that on the real bars of ``dv`` ``ta.supertrend(3, 10)`` flips on the same bars as the script (its proposed
   DEVIATIONS entry is the plan owner's). Its series "ST-PINE" gives buy, sell and the direction where the built-in's
   line exists, from bar F = atr_period - 1 = 9 on (0 elsewhere; the port's warm-up line, 0.0 on bar 0 and NaN on
   bars 1-8, is the reference's artefact and no rule reads it), as C does for "ST (10, 3)".
3. XTL hands the harness port A's ``up`` as ``tighten_long`` and ``dn`` as ``tighten_short`` on every bar, the bands
   as they are (both run on every bar, spec trap 9; a NaN band, bars 0-8, adds no level). A long is open only
   between a buy and the next sell, while the trend is up, so its level is the plotted line; at the flip bar the sell
   event exits it at the same open. LO rows have no short level.
4. SA passes port A's ``atr``: Wilder's ATR(10) of the script (``changeATR`` true, 4.5: "ST, PPST, PMAX and VST use
   Wilder ATR(10)"); 2 x is the protocol's.
5. The port's inputs are 6.1's, ``ST_INPUTS`` (period 10, hl2, multiplier 3, Wilder's ATR), the port's defaults and
   the same Supertrend the filters STH and AG-ST read (``tradeiq3_filters.ST_INPUTS``); every reading of the port is
   the script as written (``tradeiq3_ind_st.READINGS``).
6. Claim 12's episodes (8.3): "entry decision" is the decision bar's close (8.3), in [first day, last day + 1) UTC for
   a range of days ("on 2023-01-01 to 2023-01-15": [2023-01-01, 2023-01-16); "in March 2023": [2023-03-01,
   2023-04-01); "from 2021-09-01 to 2021-10-13": [2021-09-01, 2021-10-14)); "within the 35 days after that long's
   entry decision" is a decision in (d, d + 35 days]; the fill and the exit fill are the trade's entry and exit prices,
   the holding time its exit fill minus its entry fill (8.1); a count "n +- 1" holds in [n - 1, n + 1]; a summed R
   ("summing to about -3.7R") takes R's tolerance (+-25% or +-1R, whichever is wider). An episode of one trade holds
   when one candidate passes every part, and the closest candidate (the most parts, then the smallest R error) is
   reported either way. The trades are V(ST)'s on the window at x1.0 (both sides; R is the harness's, R14 for an S2
   row). An episode whose days do not lie inside the window (for (b) its 35 days after included) cannot be tested on
   that window.
7. ``event_count``: the events at the bars decided inside [start, end) (closing after its start, filling before its
   end: 4.1's candidates, the shim's ``events_per_year`` reading), over the window's calendar days / 365.25 (4.6).
8. Claim 67's ST pairs are X0 against XT2 and against XT3, 4H, F0, LS and LO (4 pairs): XBE and XTL are not targets
   ("no target beats a target", 8.2 claim 67).
9. 7.12 pairs "the controls against their script's main rule with the same tokens"; its list does not name 6.1's
   control ST-PINE, which is paired with the ST row of the same symbol, timeframe, side and tokens (6 pairs), with
   7.12's wins and words, for information like every pair (no comparison feeds a selection).
10. ``build`` builds only the rows of ``variants`` (looked up by id, the canonical row's settings used, as the AT
    module does) and their transfer copies (7.10: ``C.transfer_variant`` of a gold or BTC row, found by its
    ``from_id``); anything else raises.
11. 8.4's statement is settled by the code (``code_facts``): the line is hl2 -/+ 3 x Wilder's ATR(10); the lower band
    is raised to the previous final band while the previous close stays strictly above it, so in an uptrend the line
    only rises except on the bar after a close at or below its own band (a bar wider than 6 ATR closing near its low,
    or an exact tie: ``porting/st.md`` section 4 finds no tie on the study's bars); the trend flips on a close strictly
    through the previous bar's final band.
12. Every claim-12 row says whether it is information: ``information`` is True for 12(d) (USDJPYm, a claim market,
    8.2) and on every window but ``cw`` (8.1: "After both freezes the same table on e1 is information"; 3.1 and 7.6
    list the claims on e1 as information), as the PMAX, RMI, COMBO and VST extras mark theirs, so 12(a)-(c) are
    graded on ``cw`` only.
"""

from __future__ import annotations

import math
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from . import tradeiq2_market as M
from . import tradeiq3_ind_st as STP
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C

__all__ = [
    "MODULE", "KEY", "FAMILY", "MAIN", "RULES", "TFS", "SIDES", "SERIES", "PINE_SERIES", "ST_INPUTS", "PINE_INPUTS",
    "PINE_KEYS", "VIDEO_FILTER", "TABLE", "EXTRA_TABLE", "EXPECTED", "SIGNAL_WORDS",
    "variants", "plan_counts", "expected_counts", "row_of", "video_ids", "video_variant",
    "has_pine", "port_params", "st_of", "pine_of", "use_series", "events_of", "main_signal", "lines", "atr10",
    "build", "describe", "signal_words", "warm",
    "CLAIM_KEYS", "CLAIM_WINDOWS", "EPISODES", "PRICE_TOL", "HOLD_TOL", "R_TOL", "R_TOL_ABS",
    "decided", "decision_times", "r_near", "price_near", "hold_near", "episode_trade", "episode_cluster",
    "episode_count", "episode12", "video_run", "event_count", "claim12", "claim67_pairs", "pairs", "code_facts",
]

MODULE = "tradeiq3_rules_st"                 # the Context cache's module key
KEY = "st"                                   # 1.1's module key
FAMILY = C.FAMILY_OF[KEY]                    # 7.1: ST
MAIN = C.MAIN_RULE[KEY]                      # 6: the main rule token, "ST"
RULES = C.RULES[KEY]                         # 6.1's rule names: ST, ST-SAR, ST-PINE
TFS = C.TFS                                  # 5.1: 1H, 4H, 1D
SIDES = C.SIDES                              # LS, LO
SERIES = C.MAIN_SERIES[KEY]                  # 3.5: "ST (10, 3): events, direction, bands" (W 53, merge yes)
PINE_SERIES = C.RULE_SERIES["ST-PINE"]       # 3.5: ST-PINE, the same table row (W 53, merge yes)
ST_INPUTS = {"periods": 10, "src": "hl2", "multiplier": 3.0, "change_atr": True}   # 6.1: ATR 10 (Wilder), hl2, x3
PINE_INPUTS = {"factor": 3.0, "atr_period": 10}             # 6.1 ST-PINE: ta.supertrend(3, 10) on hl2
PINE_KEYS = ("trend", "line", "buy", "sell")                # what ST-PINE reads of port A's pine_supertrend
VIDEO_FILTER = C.VIDEO_FILTER[KEY]           # 6.1: K = E200 (K1)
NAN = math.nan
DAY = 86400

# PREREG 6.1's table, row by row: (rows, rule, sides, timeframes, filters, exits, stop, count, status). The first four
# are section 6's shared part (tradeiq3_rules_common.shared_rows: the base set reads CF, 5.4; the C1 extras C1_FILTERS)
TABLE: Tuple[Tuple[str, str, Tuple[str, ...], Tuple[str, ...], object, Tuple[str, ...], str, int, str], ...] = (
    ("ST, the base set", MAIN, SIDES, TFS, "CF", ("X0",), "S2", 38, "eligible"),
    ("ST, the C1 extras", MAIN, SIDES, ("1H", "4H"), "C1", ("X0",), "S2", 8, "eligible"),
    ("ST, the exits", MAIN, SIDES, ("4H",), ("F0", VIDEO_FILTER), ("XT2", "XT3", "XBE", "XTL"), "S2", 16, "eligible"),
    ("ST with its own ATR(10) stop", MAIN, SIDES, ("4H",), ("F0",), ("X0",), "SA", 2, "sensitivity"),
    ("ST-SAR, the script's own model (always in on LS; long or flat on LO)", "ST-SAR", SIDES, TFS, ("F0",), ("X0",),
     "S0", 6, "eligible"),
    ("ST-PINE, a control: TradingView's ta.supertrend(3, 10) on hl2", "ST-PINE", SIDES, TFS, ("F0",), ("X0",), "S2", 6,
     "eligible"),
)
EXTRA_TABLE = TABLE[4:]                      # the rows of 6.1 beyond section 6's shared part
# 6.1's total and 6.11: (family, status) -> rows per symbol
EXPECTED: Dict[str, Dict[Tuple[str, str], int]] = {
    **{s: {(FAMILY, "eligible"): 74, (FAMILY, "sensitivity"): 2} for s in C.SYMBOLS},
    **{s: {(FAMILY, "claim-market information"): 2} for s in C.CLAIM_SYMBOLS},
}


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _check_tf(tf: str) -> None:
    if tf not in TFS:
        raise ValueError(f"{tf}: Supertrend's rows run on {', '.join(TFS)} (PREREG 5.1)")


# ───────────────────────────── the grid (6, 6.1, 6.11) ─────────────────────────────

def variants(symbol: str) -> List[M.Variant]:
    """
    EXACTLY 6.1's rows of ``symbol`` (the module docstring's table): on XAUUSDm and BTCUSDm 76 rows, 74 eligible and 2
    sensitivity: section 6's shared part (``C.shared_rows``: the base set by timeframe, side and CF; the C1 extras;
    the exits by side, filter and exit; the SA rows), then ST-SAR and ST-PINE by timeframe and side; on EURUSDm,
    GBPUSDm, USDJPYm and USTECm V(ST) and K(ST) (6.11); none on a transfer market (7.10 moves frozen rows there with
    ``C.transfer_variant``). Raises for a symbol that is not the study's.
    """
    out = C.shared_rows(symbol, KEY)
    if symbol not in C.SYMBOLS:
        return out
    shared = sum(n for *_, n, _ in TABLE[:4])
    if len(out) != shared:
        raise AssertionError(f"{symbol}: section 6's shared rows of ST are {shared} (6.1), not {len(out)}")
    for what, rule, sides, tfs, filters, exits, stop, n, status in EXTRA_TABLE:
        rows = [C.variant(symbol, tf, KEY, rule, side, f, x, stop, status=None if status == "eligible" else status)
                for tf in tfs for side in sides for f in filters for x in exits]
        if len(rows) != n:
            raise AssertionError(f"{what}: {len(rows)} rows, 6.1 gives {n}")
        out += rows
    return out


def plan_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """The rows ``variants(symbol)`` gives per (family, status), for the grid's check (6.12): gold and BTC {(ST,
    eligible): 74, (ST, sensitivity): 2}, a claim market {(ST, claim-market information): 2}."""
    return C.plan_counts(variants(symbol))


def expected_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """6.1's and 6.11's rows per (family, status) on ``symbol`` (none on a transfer market)."""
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
    The canonical row of ``variant``: the row of ``variants(symbol)`` with its id (its settings, not the caller's;
    its timeframe and family must agree), or for a transfer row (7.10) ``C.transfer_variant`` of the gold or BTC row
    its ``params['from_id']`` names (reading 10). Raises ValueError for anything that is not a row of PREREG 6.1 or
    6.11 (a COMBO row with Supertrend's signal is the combo module's).
    """
    if not isinstance(variant, M.Variant):
        raise TypeError("a tradeiq2_market.Variant (tradeiq3_rules_st.variants)")
    if variant.symbol in C.TRANSFER_SYMBOLS:
        src = str((variant.params or {}).get("from_id", ""))
        try:
            origin = C.parse_id(src)
        except ValueError:
            origin = None
        frozen = _canonical(origin.symbol).get(src) if origin is not None and origin.symbol in C.SYMBOLS else None
        tv = None if frozen is None else C.transfer_variant(frozen, variant.symbol)
        if tv is None or tv.id != variant.id or (tv.tf, tv.family) != (variant.tf, variant.family):
            raise ValueError(f"{variant.id}: not a transfer copy of a row of PREREG 6.1 (from_id {src!r})")
        return tv
    v = _canonical(variant.symbol).get(variant.id) if variant.symbol in C.GRID_SYMBOLS else None
    if v is None or (v.tf, v.family) != (variant.tf, variant.family):
        raise ValueError(f"{variant.id}: not a row of PREREG 6.1 / 6.11 (tradeiq3_rules_st.variants)")
    return v


def video_ids(symbol: str) -> Dict[str, str]:
    """The video's rows of Supertrend (6, 6.1, 8.1): V = ST|4H|LS|F0|X0|S2, K = K1 = ST|4H|LS|E200|X0|S2 (6.1: "K =
    E200 (K1)"), V1H = K2 = ST|1H|LS|F0|X0|S2 (6.1: "V1H(ST) is K2") and VLO = ST|4H|LO|F0|X0|S2. On a claim market only
    V and K are rows (6.11), so only V, K and K1 (= K) are named there."""
    ids = C.video_ids(symbol, KEY)
    out = {**ids, "K1": ids["K"]}
    if "V1H" in ids:                      # 6.1 "V1H(ST) is K2": a row of gold and BTC only (6.11)
        out["K2"] = ids["V1H"]
    return out


def video_variant(symbol: str) -> M.Variant:
    """V(ST) of ``symbol`` (gold, BTC or a claim market), the canonical row."""
    return _canonical(symbol)[video_ids(symbol)["V"]]


# ───────────────────────────── the indicator, cached in the Context ─────────────────────────────

def has_pine() -> bool:
    """Whether port A gives ``pine_supertrend``, TradingView's ``ta.supertrend``, which the ST-PINE rows read."""
    return callable(getattr(STP, "pine_supertrend", None))


def _pine_port():
    fn = getattr(STP, "pine_supertrend", None)
    if not callable(fn):
        raise RuntimeError("ST-PINE reads tradeiq3_ind_st.pine_supertrend (port A's ta.supertrend; PREREG 5.6, 6.1), "
                           "which the port does not have yet")
    return fn


def port_params(series: str = SERIES) -> Dict[str, object]:
    """The cache key of a port output in the Context (with ``MODULE`` and the timeframe): "ST (10, 3)" with 6.1's
    inputs, or "ST-PINE" with ``ta.supertrend``'s (3, 10)."""
    if series == SERIES:
        return {"series": SERIES, **ST_INPUTS}
    if series == PINE_SERIES:
        return {"series": PINE_SERIES, **PINE_INPUTS}
    raise ValueError(f"{series!r}: Supertrend's series are {SERIES!r} and {PINE_SERIES!r} (PREREG 3.5)")


def _events_of_trend(trend: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    n = len(trend)
    buy, sell = np.zeros(n, bool), np.zeros(n, bool)
    if n > 1:
        buy[1:] = (trend[1:] == 1) & (trend[:-1] == -1)
        sell[1:] = (trend[1:] == -1) & (trend[:-1] == 1)
    return buy, sell


def _pack_st(out: Mapping[str, object], n: int) -> Dict[str, np.ndarray]:
    """Port A's output (``tradeiq3_ind_st.KEYS``) as read-only arrays, checked against its contract: exactly its keys,
    one value per bar, its dtypes (floats, the int8 trend, the bool events), a trend of +1 / -1, and the buy and sell
    events the trend's flips (l.22, l.26), so they alternate and never share a bar."""
    if set(out) != set(STP.KEYS):
        raise ValueError(f"a Supertrend series has exactly port A's keys {STP.KEYS}")
    p: Dict[str, np.ndarray] = {}
    for k in STP.KEYS:
        dtype = np.float64 if k in STP.FLOAT_KEYS else (np.int8 if k == "trend" else bool)
        a = np.array(out[k], dtype=dtype)
        if a.shape != (n,):
            raise ValueError(f"{k}: one value per bar ({n}) is expected, got shape {a.shape}")
        p[k] = _ro(a)
    if not np.isin(p["trend"], (-1, 1)).all():
        raise ValueError("trend: +1 (up) or -1 (down) on every bar (port A's contract)")
    buy, sell = _events_of_trend(p["trend"])
    if not (np.array_equal(buy, p["buy"]) and np.array_equal(sell, p["sell"])):
        raise ValueError("buy and sell: the trend's flips (port A's contract, l.22 and l.26)")
    return p


def _pack_pine(out: Mapping[str, object], n: int) -> Dict[str, np.ndarray]:
    """``pine_supertrend``'s output as read-only arrays: every key it gives, with at least ``PINE_KEYS``, one value per
    bar; the events bool and never on one bar (a direction turns one way at a time); the trend +1 / -1 (or 0)."""
    missing = [k for k in PINE_KEYS if k not in out]
    if missing:
        raise ValueError(f"pine_supertrend gives {', '.join(PINE_KEYS)} (PREREG 6.1 ST-PINE); {missing} missing")
    p: Dict[str, np.ndarray] = {}
    for k, x in out.items():
        a = np.array(x)
        if a.shape != (n,):
            raise ValueError(f"{k}: one value per bar ({n}) is expected, got shape {a.shape}")
        p[str(k)] = _ro(a)
    for k in ("buy", "sell"):
        if p[k].dtype.kind != "b":
            raise ValueError(f"{k}: True / False per bar")
    if bool((p["buy"] & p["sell"]).any()):
        raise ValueError("ta.supertrend's buy and sell on one bar")
    if not np.isin(np.asarray(p["trend"], np.float64), (-1.0, 0.0, 1.0)).all():
        raise ValueError("trend: +1 / -1 per bar")
    p["line"] = _ro(np.array(p["line"], dtype=np.float64))
    return p


def st_of(ctx: M.Context, tf: str) -> Mapping[str, np.ndarray]:
    """
    Port A (``tradeiq3_ind_st.st``) on the bid bars ``ctx.bars(tf)`` from the first bar the market holds, with 6.1's
    inputs (``ST_INPUTS``, the script's defaults; every reading the script as written): every key of
    ``tradeiq3_ind_st.KEYS`` read-only, cached under (MODULE, tf, ``port_params(SERIES)``). Every value of bar t is
    known at its close (the port's docstring).
    """
    _check_tf(tf)

    def make():
        b = ctx.bars(tf)
        return _pack_st(STP.st(b.o, b.h, b.l, b.c, **ST_INPUTS), len(b))
    return ctx.get(MODULE, tf, port_params(SERIES), make)


def pine_of(ctx: M.Context, tf: str) -> Mapping[str, np.ndarray]:
    """``tradeiq3_ind_st.pine_supertrend`` (TradingView's ``ta.supertrend(3, 10)`` on hl2; ``PINE_INPUTS``) on the bid
    bars ``ctx.bars(tf)``: every key it gives, read-only, cached under (MODULE, tf, ``port_params(PINE_SERIES)``).
    Raises when port A does not give it (``has_pine``)."""
    _check_tf(tf)

    def make():
        fn = _pine_port()
        b = ctx.bars(tf)
        return _pack_pine(fn(b.o, b.h, b.l, b.c, **PINE_INPUTS), len(b))
    return ctx.get(MODULE, tf, port_params(PINE_SERIES), make)


def use_series(ctx: M.Context, tf: str, out: Mapping[str, object], series: str = SERIES) -> None:
    """Put ``out`` in the context's cache as the series ``series`` of ``tf`` ("ST (10, 3)": exactly port A's keys and
    contract; "ST-PINE": at least ``PINE_KEYS``), one value per bar of ``ctx.bars(tf)`` (hand-made tests and
    diagnostics only). Refuses when one is already there."""
    _check_tf(tf)
    n = len(ctx.bars(tf))
    mine = _pack_st(out, n) if series == SERIES else _pack_pine(out, n)
    if ctx.get(MODULE, tf, port_params(series), lambda: mine) is not mine:
        raise ValueError(f"the {tf} {series} series of this context is already computed (use a fresh context)")


def events_of(ctx: M.Context, variant: M.Variant) -> Tuple[Mapping[str, np.ndarray], np.ndarray, np.ndarray]:
    """(the port output, buy, sell) of a row on ``ctx.bars(v.tf)``: ST and ST-SAR port A's flips, ST-PINE
    ``pine_supertrend``'s (6.1)."""
    v = row_of(variant)
    o = pine_of(ctx, v.tf) if v.params["rule"] == "ST-PINE" else st_of(ctx, v.tf)
    return o, o["buy"], o["sell"]


def main_signal(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """Supertrend's main rule events (6: the main signal): the buy and sell flips of port A per bar of
    ``ctx.bars(tf)``, known at each bar's close (6.1). The combo module's ST rows (ST with AG-PMAX, HF200, XM2; 6.10)
    trade these."""
    o = st_of(ctx, tf)
    return o["buy"], o["sell"]


def lines(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """XTL's levels (4.5: "ST U(b) for longs and D(b) for shorts"): (port A's lower band ``up``, its upper band ``dn``)
    per bar of ``ctx.bars(tf)``, after their ratchet, NaN on bars 0-8 (reading 3)."""
    o = st_of(ctx, tf)
    return o["up"], o["dn"]


def atr10(ctx: M.Context, tf: str) -> np.ndarray:
    """SA's ATR (4.5): the script's own Wilder ATR(10) per bar of ``ctx.bars(tf)`` (port A's ``atr``, NaN on bars
    0-8)."""
    return st_of(ctx, tf)["atr"]


# ───────────────────────────── the series of the warm-up rule (3.5) ─────────────────────────────

def _c_pine(o, h, l, c, v, t, **_):
    """3.5's "ST-PINE" (the row "ST (10, 3): events, direction, bands; also ... ST-PINE": W 53, merge yes): the
    built-in's buy and sell events and its direction where its line exists, from bar F = atr_period - 1 on (the
    port's first bar with an ATR; its warm-up line, 0.0 on bar 0 and NaN on bars 1 .. F - 1, is the reference's
    artefact), 0 elsewhere, as C gives "ST (10, 3)"'s (reading 2)."""
    out = _pack_pine(_pine_port()(o, h, l, c, **PINE_INPUTS), len(c))
    line = np.asarray(out["line"], np.float64)
    exists = np.isfinite(line) & (np.arange(len(line)) >= int(PINE_INPUTS["atr_period"]) - 1)
    direction = np.where(exists, np.asarray(out["trend"], np.float64), 0.0).astype(np.int8)
    return {"buy": np.array(out["buy"], bool), "sell": np.array(out["sell"], bool), "direction": direction}


C.attach(PINE_SERIES, _c_pine)


# ───────────────────────────── build, warm, words ─────────────────────────────

def build(variant: M.Variant, ctx: M.Context) -> C.SignalExec:
    """
    The EVENTS Exec of one row of ``variants`` (or its transfer copy): its events (``events_of``) under the video's
    protocol with the row's timeframe, side, filter, exit and stop (``C.exec_of``), handing the exit and stop tokens
    exactly what they read (4.5): XTL the bands (``up`` for longs, ``dn`` for shorts), SA the script's ATR(10). S0
    (ST-SAR) and S2 read only ATR(14), which ``C.signal_exec`` takes itself. The Exec's label is the row's id.
    """
    v = row_of(variant)
    if v.symbol != ctx.symbol:
        raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
    p = v.params
    o, buy, sell = events_of(ctx, v)
    kw: Dict[str, object] = {}
    if p["exit"] == "XTL":
        kw["lines"] = (o["up"], o["dn"])
    if p["stop"] == "SA":
        kw["sa_atr"] = o["atr"]
    return C.exec_of(ctx, v, buy, sell, **kw)


def warm(ctx: M.Context, variants_: Sequence[M.Variant]) -> None:
    """Compute in the parent, before the driver forks its workers, every array the given rows read: port A's output
    (or ``pine_supertrend``'s for ST-PINE) on each row's timeframe, and what ``signal_exec`` reads (``C.warm_row``:
    ATR(14), the filter's masks with their higher timeframes)."""
    for v in variants_:
        v = row_of(v)
        if v.symbol != ctx.symbol:
            raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
        events_of(ctx, v)
        C.warm_row(ctx, v)


_ST_WORDS = ("Supertrend (10, 3), KivancOzbilgic's script (Pine v4; ATR period 10 with Wilder's ATR, source hl2, "
             "multiplier 3): the lower band U = hl2 - 3 x ATR(10) is raised to the previous bar's final U while the "
             "previous close is strictly above it, and otherwise reset to its raw value; the upper band D = hl2 + 3 x "
             "ATR(10) is the mirror (both bands run on every bar); the trend starts up, turns down on a close "
             "strictly below the previous bar's final U and up on a close strictly above the previous bar's final D; "
             "a buy event is the trend turning up, a sell event the trend turning down (they alternate)")
SIGNAL_WORDS: Dict[str, str] = {
    "ST": _ST_WORDS,
    "ST-SAR": (f"{_ST_WORDS}; the script's own model: no stop; on LS a sell reverses a long and a buy a short, so the "
               "row is always in the market once its first event has filled; on LO a sell only closes the long, so the "
               "row is long or flat"),
    "ST-PINE": ("TradingView's built-in ta.supertrend(3, 10) on hl2, a control (Wilder's ATR(10), factor 3, as the "
                "Pine reference manual defines it): its lower band keeps its previous level unless its raw value is "
                "higher or the previous close fell below that level (a missing previous band read as 0), the upper "
                "band the mirror; its direction is down until the previous bar's ATR exists and then tests the close "
                "against the current bar's band, already ratcheted, so it is a different algorithm from the script's "
                "(spec trap 4); a buy event is its direction turning up, a sell event its direction turning down"),
}


def signal_words(variant: M.Variant) -> str:
    """The row's events in words (the signal part of ``describe``), with XTL's levels and SA's ATR where the row
    reads them."""
    v = row_of(variant)
    p = v.params
    text = SIGNAL_WORDS[str(p["rule"])]
    if p["exit"] == "XTL":
        text += ("; the trailing levels are the script's own bands, U of each bar for a long and D of each bar for a "
                 "short")
    if p["stop"] == "SA":
        text += "; the stop is 2 x the script's own Wilder ATR(10)"
    return text


def describe(variant: M.Variant) -> str:
    """The row in words (FINALISTS.md): ``C.describe_row`` with the row's events in words, then the status of a row
    that is not eligible."""
    v = row_of(variant)
    text = C.describe_row(v, signal_words(v))
    status = str(v.params["status"])
    if status != "eligible":
        text += f". Status: {C.words('status', status)}"
    return text


# ───────────────────────────── the claims (8.1-8.4) ─────────────────────────────

CLAIM_KEYS = ("claim", "part", "symbol", "window", "rows", "test", "class", "holds", "verdict", "note", "start",
              "end", "information")
CLAIM_WINDOWS = ("cw",)                      # 8.1: the video's window (after both freezes, e1 as information)
PRICE_TOL = {C.GOLD: 0.02, C.BTC: 0.02, "EURUSDm": 0.005, "GBPUSDm": 0.005, "USDJPYm": 0.005}   # 8.3: +-2%, +-0.5% FX
HOLD_TOL = 0.25                              # 8.3: holding times within +-25%
R_TOL, R_TOL_ABS = 0.25, 1.0                 # 8.3: R within +-25% or +-1R, whichever is wider
# 8.3's Supertrend episodes (claim 12; V(ST) on 4H). "decided": the decision bar's close in [start, end) (reading 6)
EPISODES: Dict[str, Dict[str, object]] = {
    "12(a)": {"symbol": C.BTC, "tf": "4H", "kind": "trade", "side": 1, "decided": ("2023-01-01", "2023-01-16"),
              "fill": 16860.0, "hold_days": 26.0, "exit": 22800.0, "r": 30.0, "after_days": 0, "information": False,
              "part": "(a) BTC, January 2023",
              "text": ("a long with its entry decision on 2023-01-01 to 2023-01-15, its fill near $16,860, held about "
                       "26 days, its exit fill near $22,800, R about 30 (8.3)")},
    "12(b)": {"symbol": C.GOLD, "tf": "4H", "kind": "cluster", "side": 1, "decided": ("2023-03-01", "2023-04-01"),
              "r": 6.8, "after_days": 35, "after_n": (5, 7), "sum_r": 1.6, "information": False,
              "part": "(b) gold, March 2023",
              "text": ("a long with its entry decision in March 2023 and R about 6.8; the trades whose entry decision "
                       "falls within the 35 days after that long's entry decision, the long excluded, number 6 +- 1, "
                       "none with R > 0; the summed R of that long and those trades is about 1.6 (8.3)")},
    "12(c)": {"symbol": C.BTC, "tf": "4H", "kind": "count", "decided": ("2022-06-01", "2022-07-01"), "n": (4, 6),
              "negative": "all", "sum_r": -3.7, "after_days": 0, "information": False,
              "part": "(c) BTC, June 2022",
              "text": ("the trades with entry decisions in June 2022 number 5 +- 1, all with R < 0, summing to about "
                       "-3.7R (8.3)")},
    "12(d)": {"symbol": "USDJPYm", "tf": "4H", "kind": "count", "decided": ("2021-09-01", "2021-10-14"), "n": (5, 7),
              "negative": 4, "sum_r": -2.0, "after_days": 0, "information": True,
              "part": "(d) USDJPYm, September 2021 (information)",
              "text": ("the trades with entry decisions from 2021-09-01 to 2021-10-13 number 6 +- 1, at least 4 with R "
                       "< 0, summing to about -2R (8.3; information)")},
}


def decided(bars, start, end) -> np.ndarray:
    """The bars decided inside [start, end): closing after its start and filling before its end (4.1's candidates;
    the shim's reading for ``events_per_year``, reading 7)."""
    a_s, z_s = M.s_of(start), M.s_of(end)
    tc, jx = np.asarray(bars.tc, np.int64), np.asarray(bars.ex, np.int64)
    m1 = np.asarray(bars.m1_t, np.int64)
    fill = np.where(jx < len(m1), m1[np.minimum(jx, len(m1) - 1)], np.iinfo(np.int64).max)
    return (tc > a_s) & (fill < z_s)


def decision_times(trades: pd.DataFrame, bars) -> np.ndarray:
    """The entry decision of each trade (8.3: "the signal bar's close"): the close time (UTC s) of its decision bar
    ``trades['bar']`` among ``bars`` (the row's signal bars, or their close times)."""
    tc = np.asarray(getattr(bars, "tc", bars), np.int64)
    bar = trades["bar"].to_numpy(np.int64) if len(trades) else np.zeros(0, np.int64)
    if len(bar) and (bar.min() < 0 or bar.max() >= len(tc)):
        raise ValueError("a trade's decision bar is not one of the bars given")
    return tc[bar]


def r_near(ours: float, video: float) -> bool:
    """8.3: R (or a summed R) within +-25% of the video's or +-1R, whichever is wider."""
    x = float(ours)
    return bool(np.isfinite(x) and abs(x - float(video)) <= max(R_TOL * abs(float(video)), R_TOL_ABS))


def price_near(ours: float, video: float, symbol: str) -> bool:
    """8.3: a price within +-2% (gold, BTC) or +-0.5% (FX) of the video's."""
    if symbol not in PRICE_TOL:
        raise ValueError(f"{symbol}: 8.3 gives price tolerances for gold, BTC and the FX pairs only")
    return bool(abs(float(ours) / float(video) - 1.0) <= PRICE_TOL[symbol])


def hold_near(hours: float, days: float) -> bool:
    """8.3: a holding time (exit fill - entry fill, 8.1) within +-25% of the video's."""
    return bool(abs(float(hours) / 24.0 / float(days) - 1.0) <= HOLD_TOL)


def _span_s(spec: Mapping[str, object]) -> Tuple[int, int]:
    return M.s_of(spec["decided"][0]), M.s_of(spec["decided"][1])


def episode_trade(trades: pd.DataFrame, tc, spec: Mapping[str, object], symbol: str) -> Dict[str, object]:
    """
    8.3's one-trade episode (12(a)) on a row's trades (the harness's: ``side``, ``bar`` the decision bar, ``entry``,
    ``exit``, ``hold_h``, ``r``; ``tc``: the signal bars' close times): every trade of the side ``spec['side']``
    decided in ``spec['decided']`` (``candidates``), its parts (the fill, the holding time, the exit fill, R) and
    whether one passes them all (``holds``); ``best``: the candidate with the most parts, then the smallest R error.
    """
    out: Dict[str, object] = {"kind": "trade", "candidates": 0, "holds": False, "best": None}
    if len(trades) == 0:
        return out
    dec = decision_times(trades, tc)
    a, z = _span_s(spec)
    side = trades["side"].to_numpy(np.int64)
    cand = np.flatnonzero((side == int(spec["side"])) & (dec >= a) & (dec < z))
    out["candidates"] = int(len(cand))
    best_key = None
    for i in cand.tolist():
        t = trades.iloc[i]
        r = float(t["r"])
        parts = {"fill": price_near(t["entry"], spec["fill"], symbol),
                 "hold": hold_near(t["hold_h"], spec["hold_days"]),
                 "exit": price_near(t["exit"], spec["exit"], symbol),
                 "r": r_near(r, spec["r"])}
        key = (sum(parts.values()), -abs(r - float(spec["r"])) if np.isfinite(r) else -math.inf)
        if best_key is None or key > best_key:
            best_key = key
            out["best"] = {"trade": i, "decided": str(M.utc(int(dec[i]))), "entry": float(t["entry"]),
                           "exit": float(t["exit"]), "hold_days": float(t["hold_h"]) / 24.0, "r": r, "parts": parts}
        if all(parts.values()):
            out["holds"] = True
    return out


def episode_cluster(trades: pd.DataFrame, tc, spec: Mapping[str, object], symbol: str) -> Dict[str, object]:
    """
    8.3's 12(b): every trade of the side ``spec['side']`` decided in ``spec['decided']`` (``candidates``), and for each
    its parts: R about ``spec['r']``; the trades decided within the ``spec['after_days']`` days after it (reading 6:
    in (d, d + 35 days]) number ``spec['after_n']`` (inclusive), none with R > 0; the summed R of the trade and those
    trades about ``spec['sum_r']``. ``holds``: one candidate passes them all; ``best`` as ``episode_trade``'s.
    """
    out: Dict[str, object] = {"kind": "cluster", "candidates": 0, "holds": False, "best": None}
    if len(trades) == 0:
        return out
    dec = decision_times(trades, tc)
    a, z = _span_s(spec)
    side = trades["side"].to_numpy(np.int64)
    R = trades["r"].to_numpy(np.float64)
    lo, hi = spec["after_n"]
    after_s = int(spec["after_days"]) * DAY
    cand = np.flatnonzero((side == int(spec["side"])) & (dec >= a) & (dec < z))
    out["candidates"] = int(len(cand))
    best_key = None
    for i in cand.tolist():
        nxt = np.flatnonzero((dec > dec[i]) & (dec <= dec[i] + after_s))
        rn = R[nxt]
        total = float(R[i] + rn.sum())
        parts = {"r": r_near(R[i], spec["r"]), "count": bool(lo <= len(nxt) <= hi),
                 "none_positive": bool(not np.any(rn > 0.0)), "sum": r_near(total, spec["sum_r"])}
        key = (sum(parts.values()), -abs(float(R[i]) - float(spec["r"])) if np.isfinite(R[i]) else -math.inf)
        if best_key is None or key > best_key:
            best_key = key
            out["best"] = {"trade": i, "decided": str(M.utc(int(dec[i]))), "r": float(R[i]), "after": int(len(nxt)),
                           "after_positive": int(np.sum(rn > 0.0)), "sum_r": total, "parts": parts}
        if all(parts.values()):
            out["holds"] = True
    return out


def episode_count(trades: pd.DataFrame, tc, spec: Mapping[str, object], symbol: str) -> Dict[str, object]:
    """
    8.3's 12(c) and 12(d): the trades decided in ``spec['decided']``, both sides (``candidates``); the parts: their
    number in ``spec['n']`` (inclusive), all with R < 0 (``spec['negative'] == 'all'``) or at least that many with R <
    0, and their summed R about ``spec['sum_r']``. ``holds``: every part holds.
    """
    out: Dict[str, object] = {"kind": "count", "candidates": 0, "holds": False, "best": None}
    dec = decision_times(trades, tc)
    a, z = _span_s(spec)
    sel = np.flatnonzero((dec >= a) & (dec < z))
    R = trades["r"].to_numpy(np.float64)[sel] if len(trades) else np.zeros(0)
    lo, hi = spec["n"]
    neg = int(np.sum(R < 0.0))
    want = spec["negative"]
    total = float(R.sum())
    parts = {"count": bool(lo <= len(sel) <= hi),
             "negative": bool(neg == len(sel)) if want == "all" else bool(neg >= int(want)),
             "sum": r_near(total, spec["sum_r"])}
    out.update(candidates=int(len(sel)), holds=bool(all(parts.values())),
               best={"trades": int(len(sel)), "negative": neg, "sum_r": total, "parts": parts})
    return out


_CHECKS = {"trade": episode_trade, "cluster": episode_cluster, "count": episode_count}


def episode12(trades: pd.DataFrame, tc, key: str) -> Dict[str, object]:
    """Claim 12's episode ``key`` ('12(a)' .. '12(d)', ``EPISODES``) on V(ST)'s trades of its market (8.3)."""
    if key not in EPISODES:
        raise ValueError(f"{key}: claim 12's episodes are {', '.join(EPISODES)} (PREREG 8.3)")
    spec = EPISODES[key]
    return _CHECKS[str(spec["kind"])](trades, tc, spec, str(spec["symbol"]))


def video_run(ctx: S.Context3, start, end, cost: float = 1.0) -> S.Run3:
    """V(ST) (``video_variant``: ST|4H|LS|F0|X0|S2) of the context's market executed over [start, end) at ``cost`` by
    the shim's ``run_exec3`` (its guard applies): the run the episodes count (claim 12 here; 8.3's 27(a) in the PPST
    module). Its trades' decision times are ``decision_times(run.trades, ctx.bars('4H'))``."""
    v = video_variant(ctx.symbol)
    return S.run_exec3(ctx.mk, build(v, ctx), start, end, cost)


def event_count(ctx: M.Context, tf: str, start, end) -> Dict[str, object]:
    """
    Supertrend's events on ``tf`` (port A's buy and sell flips) at the bars decided inside [start, end) (reading 7),
    and per year of the window (its calendar days / 365.25, 4.6): claim 48's ST side ("the PMAX and ST ports, 4H, cw:
    events per year"). Counts only, no profit or loss; the shim's score guard applies to the window, as to any figure
    of a window. Equal to the ``events`` and ``events_per_year`` columns of every ST row (4.6).
    """
    _check_tf(tf)
    S.score_guard(ctx.symbol, start, end, f"Supertrend's events ({ctx.symbol} {tf})")
    o = st_of(ctx, tf)
    b = ctx.bars(tf)
    m = decided(b, start, end)
    buys, sells = int(np.sum(o["buy"] & m)), int(np.sum(o["sell"] & m))
    years = (M.s_of(end) - M.s_of(start)) / DAY / S.YEAR_DAYS
    idx = np.flatnonzero(m)
    return {"events": buys + sells, "buys": buys, "sells": sells, "years": years, "per_year": (buys + sells) / years,
            "bars": int(m.sum()), "first": str(M.utc(int(b.t[idx[0]]))) if len(idx) else "",
            "last": str(M.utc(int(b.tc[idx[-1]]))) if len(idx) else ""}


def _span(ev, window: str, symbol: str) -> Tuple[str, str]:
    fn = getattr(ev, "span", None)
    return tuple(fn(window, symbol)) if fn is not None else S.window_span3(window, symbol)


def _windows(ev) -> Tuple[str, ...]:
    return tuple(getattr(ev, "windows", None) or CLAIM_WINDOWS)


def _claim_row(claim: int, part: str, symbol: str, window: str, rows: str, test: str, cls: str, holds: Optional[bool],
               note: str, start: str, end: str, why: str = "", **figures) -> Dict[str, object]:
    verdict = ("holds" if holds else "does not hold") if holds is not None else f"cannot be tested here ({why})"
    return {"claim": claim, "part": part, "symbol": symbol, "window": window, "rows": rows, "test": test,
            "class": cls, "holds": holds, "verdict": verdict, "note": note, "start": start, "end": end, **figures}


def _episode_note(key: str, x: Mapping[str, object]) -> str:
    best = x["best"]
    kind = x["kind"]
    if kind == "count":
        return (f"{best['trades']} trade(s) decided in the episode's days, {best['negative']} with R < 0, summed R "
                f"{best['sum_r']:.2f}; parts held: {', '.join(k for k, ok in best['parts'].items() if ok) or 'none'}")
    side = "long(s)" if int(EPISODES[key]["side"]) == 1 else "short(s)"
    note = f"{x['candidates']} {side} decided in the episode's days"
    if best is None:
        return note
    held = ", ".join(k for k, ok in best["parts"].items() if ok) or "none"
    if kind == "trade":
        return (f"{note}; the closest: decided {best['decided']}, fill {best['entry']:.5g}, out {best['exit']:.5g} "
                f"after {best['hold_days']:.1f} days, R {best['r']:.2f}; parts held: {held}")
    return (f"{note}; the closest: decided {best['decided']}, R {best['r']:.2f}, {best['after']} trade(s) in the "
            f"{EPISODES[key]['after_days']} days after it ({best['after_positive']} with R > 0), summed R "
            f"{best['sum_r']:.2f}; parts held: {held}")


def claim12(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-12 extra (8.2 claim 12, "The video's example episodes"; 8.3): V(ST) at x1.0 on each window of
    ``ev.windows``, one row per episode (class E) of a market among ``ev.symbols``: (a) BTC, January 2023; (b) gold,
    March 2023; (c) BTC, June 2022; (d) USDJPYm, September 2021, as information (reading 6). The extra executes V(ST)
    itself (``video_run``), the same run as the results' row. A window that does not hold the episode's days cannot
    test it.
    """
    symbols = [s for s in getattr(ev, "symbols", C.SYMBOLS) if s in C.GRID_SYMBOLS]
    out: List[Dict[str, object]] = []
    for key, spec in EPISODES.items():
        s = str(spec["symbol"])
        if s not in symbols:
            continue
        ctx = ev.context(s)
        v = video_variant(s)
        b = ctx.bars(str(spec["tf"]))
        d0, d1 = _span_s(spec)
        need = d1 + int(spec["after_days"]) * DAY
        for w in _windows(ev):
            info = bool(spec["information"]) or w != "cw"       # 12(d), and every window but cw (8.1; reading 12)
            try:
                a, z = _span(ev, w, s)
            except ValueError:
                out.append(_claim_row(12, str(spec["part"]), s, w, v.id, str(spec["text"]), "E", None, "", "", "",
                                      f"the window {w} is not {s}'s", information=info))
                continue
            if not (M.s_of(a) <= d0 and need <= M.s_of(z)):
                out.append(_claim_row(12, str(spec["part"]), s, w, v.id, str(spec["text"]), "E", None, "", "", "",
                                      "the episode lies outside the window", information=info))
                continue
            r = video_run(ctx, a, z, 1.0)
            x = episode12(r.trades, b.tc, key)
            tr = r.trades
            out.append(_claim_row(12, str(spec["part"]), s, w, v.id, str(spec["text"]), "E", bool(x["holds"]),
                                  _episode_note(key, x), str(tr.entry_time.min()) if len(tr) else "",
                                  str(tr.exit_time.max()) if len(tr) else "", candidates=x["candidates"],
                                  information=info, parts=dict(x["best"]["parts"]) if x["best"] else {}))
    return out


def claim67_pairs(symbol: str) -> List[Tuple[str, str]]:
    """Claim 67's ST pairs on gold or BTC (8.2: 4H, F0, LS and LO; X0 against XT2 and XT3; reading 8): (the X0 row's id,
    the other row's id). X0 wins a pair when its R14 per year is strictly higher. None on another market."""
    if symbol not in C.SYMBOLS:
        return []
    out = []
    for side in SIDES:
        x0 = C.make_id(symbol, "4H", FAMILY, MAIN, side, "F0", "X0", "S2")
        out += [(x0, C.make_id(symbol, "4H", FAMILY, MAIN, side, "F0", x, "S2")) for x in ("XT2", "XT3")]
    ids = set(_canonical(symbol))
    if not all(a in ids and b in ids for a, b in out):
        raise AssertionError("claim 67's ST pairs are rows of the grid")
    return out


def pairs(symbol: str) -> List[Tuple[str, str, str]]:
    """7.12's pair that only this script has, on gold or BTC (reading 9): ST-PINE against the ST row of the same
    timeframe, side and tokens (F0, X0, S2), as (the row, the row it is paired with, what is compared). Every other
    pair of 7.12 that holds an ST row swaps one shared token (filter, exit, side) or pairs another script's row with
    ST's (PPST's and PMAX's, given by their modules), and needs no code here. The other scripts' own pairs that change
    the rule token (7.12: RMI-R, AT-R and VS-H against their main rules, SNP-X, SMB-CH, SNP-M and SMB-X1) are not
    ST's."""
    if symbol not in C.SYMBOLS:
        return []
    out = []
    for tf in TFS:
        for side in SIDES:
            out.append((C.make_id(symbol, tf, FAMILY, "ST-PINE", side, "F0", "X0", "S2"),
                        C.make_id(symbol, tf, FAMILY, MAIN, side, "F0", "X0", "S2"),
                        "ST-PINE against ST: TradingView's ta.supertrend(3, 10) against the script (6.1's control)"))
    ids = set(_canonical(symbol))
    if not all(a in ids and b in ids for a, b, _ in out):
        raise AssertionError("7.12's ST pairs are rows of the grid")
    return out


def code_facts() -> List[Dict[str, object]]:
    """8.4's ST statement, settled by the code ("A line 3 ATR from the candle middle that only rises in an uptrend and
    flips on a close through it: true"; ``porting/st.md`` sections 1 and 4 confirm it), part by part (reading 11):
    the statement, what the port gives (its inputs and readings, the script as written) and whether it holds by
    them."""
    d, r = STP.DEFAULTS, STP.READINGS
    return [
        {"statement": "a line 3 ATR from the candle middle",
         "code": (f"the bands are {d['src']} -/+ {d['multiplier']:g} x ATR({d['periods']}), "
                  f"{'Wilder' if d['change_atr'] else 'an SMA'} (l.4-7, l.11-12, l.15)"),
         "holds": ((d["src"], float(d["multiplier"]), int(d["periods"]), bool(d["change_atr"]))
                   == ("hl2", 3.0, 10, True) and dict(ST_INPUTS) == {k: d[k] for k in ST_INPUTS})},
        {"statement": "that only rises in an uptrend",
         "code": ("the lower band is the greater of its raw value and the previous bar's final band while the previous "
                  "close is strictly above that band (l.13-14), else its raw value: in an uptrend the line only rises, "
                  "except on the bar after a close at or below its own band (a bar wider than 6 ATR, or an exact tie)"),
         "holds": r["prev_band"] == "final" and r["ratchet_strict"] is True and r["nz_fallback"] == "raw"},
        {"statement": "and flips on a close through it",
         "code": ("the trend turns down on a close strictly below the previous bar's final lower band and up on a "
                  "close strictly above the previous bar's final upper band (l.18-20)"),
         "holds": (r["flip_band"], r["flip_strict"], int(r["trend0"])) == ("previous", True, 1)},
    ]
