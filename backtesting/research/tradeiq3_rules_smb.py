"""
Smart Money Breakout Signals (AlgoAlpha) as rules (study 4, TradeIQ video 3, PREREG section 6.6): the SMB module's rows
for the driver (``tradeiq3.py``), ``variants(symbol)``, ``build(variant, ctx)``, ``describe``, ``warm``,
``plan_counts`` and ``main_signal`` (which the combo module imports), the two series of the warm-up rule it owns
(3.5, registered at import), and the extras of the claims that read the SMB port or need this module's build: claims
55, 56 and 57 (8.2, 8.3).

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_common as C, tradeiq3_rules_smb as R
    ctx = S.Context3(S.load3("XAUUSDm"))          # to 2026-11-13 before both freezes (3.3)
    vs = R.variants("XAUUSDm")                    # 71 rows: 68 eligible and 3 sensitivity (6.6, 6.12)
    ex = R.build(vs[0], ctx)                      # a tradeiq3_rules_common.SignalExec (a tradeiq2_market.Exec)
    res = S.run_variant3(ctx, vs[0], ex, inputs=C.score_inputs(ex))       # the shim scores it (4.1, 4.6)
    buy, sell = R.main_signal(ctx, "4H")          # SMB's events, for the COMBO rows (6.10: HF200, XAT)
    rows = R.claim55(ev) + R.claim56(ev) + R.claim57(ev)                  # ev: the driver's evidence (8.2)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; read with ``DEVIATIONS.md``): sections 3.5
(SMB's series: W 50, merge check, "events, state, levels"; SMB-CH's: W 51, no merge check), 4.1-4.5 (execution, the
video's protocol X0 with the stop S2, R and R14, the exits XT2, XT3 and XBE and the script's plan XP with its stop
SP), 5.3-5.5 (the filters CF, ADX20, ADX20GE and VOL, and how a filter applies), 6 ("What every script's section
shares"), 6.6 (the rows), 6.11 (the claim-market rows), 6.12 (the counts), 7.1-7.2 (family and statuses) and
8.1-8.3 (claims 50-57). The signals are port A, ``tradeiq3_ind_smb`` (reconciled bit for bit with port B,
``backtest_results/tradeiq_supertrend/porting/smb.md``), on the bid bars of the shim's market from the symbol's data
start (5.6). Every row is executed by study 2's engine through ``tradeiq3_rules_common.exec_of`` (the video's protocol
for every script, ``signal_exec``) and the shim's guarded entry points (``tradeiq3_market``). This module loads
nothing; it builds Execs, ids and words, and its claim extras execute through the shim's ``run_exec3`` only. Nothing is
tuned: every input is the script's default (6.6: time horizon 25, break confirmation "Candle Close"), and every token,
count and threshold below is the plan's, with its section. The script is "Smart Money Breakout Signals [AlgoAlpha]"
(Pine v6, MPL-2.0, (c) AlgoAlpha), third-party code, restated in words and never copied.

The rows (6.6; 6.11 on the claim markets)
-----------------------------------------
Ids ``symbol|tf|SMB|rule|side|filter|exit|stop`` (6), family SMB (7.1), the main rule token SMB:

=================================================================== ===== =================================
rows (gold and BTC each)                                             n     status (7.2)
=================================================================== ===== =================================
SMB, the base set: LS, LO x 1H, 4H, 1D x CF, X0, S2 (5.4)            38    eligible
SMB, the exits: LS, LO x 4H x F0, ADX20 (K8) x XT2, XT3, XBE, S2     12    eligible
SMB-X1, the script's own levels: LS, LO x 1H, 4H, 1D, F0, XP, SP      6    eligible
SMB-CH, a plain channel break (the control): LS, LO x 1H, 4H, 1D,     6    eligible
F0, X0, S2
SMB with VOL (C5): LS, LO x 1H, 4H, 1D, VOL, X0, S2                   6    eligible
SMB-X3, three legs at TP2, TP1 and TP: LS, LO x 4H, F0, XP, SP        2    sensitivity
SMB with ADX >= 20: LS x 4H, ADX20GE, X0, S2                          1    sensitivity
**Total**                                                            71    68 eligible, 3 sensitivity
=================================================================== ===== =================================

On EURUSDm, GBPUSDm, USDJPYm and USTECm (6.11): V(SMB) = SMB|4H|LS|F0|X0|S2 and K(SMB) = SMB|4H|LS|ADX20|X0|S2, status
claim-market information. The video's rows (6, 8.1): V = ``XAUUSDm|4H|SMB|SMB|LS|F0|X0|S2``, K = K8 =
``...|SMB|SMB|LS|ADX20|X0|S2``, V1H = ``...|1H|SMB|SMB|LS|F0|X0|S2``, VLO = ``...|4H|SMB|SMB|LO|F0|X0|S2``, all rows of
the base set. The base set and the exits are ``tradeiq3_rules_common.shared_rows`` (SMB has no ATR of its own, so no SA
rows, 4.5, and no C1 extras, 5.4); the other 21 are this section's extras. There is no TICK row: the script reads no
volume and 6.6 gives none (its VOL rows read BTC's Binance volume, 2.3), so BTC has SMB's 71 rows too. 6.12's SMB row:
71 rows per symbol, 66 selectable, 2 not examinable (the two 1D E200 rows: EMA(200) of 1D needs 461 bars, 3.5) and 3
sensitivity; which rows are examinable is the driver's (3.5, ``DATA.md``), not this module's. A transfer row (7.10,
after both freezes) is a frozen gold or BTC row moved by ``tradeiq3_rules_common.transfer_variant``; ``build`` accepts
it on that market.

What a row does
---------------
* THE SIGNAL (6.6 "Signal", reading 22; spec ``survey/spec_smb.md`` section 3). Port A with the script's defaults on
  ``ctx.bars(tf)``: swing highs and lows are pivots of 25 bars on each side with strict ties (reading 14), known on
  their confirmation bar, 25 bars late. The last confirmed swing high is the armed level; a newer swing replaces an
  unbroken older one and re-arms it, and on a bar that confirms a swing the update runs before the break test. A
  bullish event (the port's ``high_broken``) is the first close strictly above the armed high, after which the level
  is disarmed; a bearish event (``low_broken``) is the mirror. BOS and CHoCH count alike, and two events of one side in
  a row are possible. Under "Candle Close" no bar holds both events (porting/smb.md section 1; ``signal_exec`` refuses
  one).
* THE PROTOCOL (4.2, 5.5; ``tradeiq3_rules_common.signal_exec``): a long candidate at every bullish event and, on LS
  rows, a short candidate at every bearish one, where the row's filter allows that side at the event bar's close
  (``tradeiq3_filters.allow``: CF, ADX20, ADX20GE, VOL); the fill at the next M1 open; the stop S2 = 2 x ATR(14) of the
  signal timeframe at the decision bar from the fill (1R); no target; the opposite event exits at the next M1 open
  whatever the filter says (reading 3) and reverses the position there when its own candidate is allowed; same-side
  events are ignored while a position is open, and after a stop the next event of either side enters (reading 2). LO
  rows take only longs; a bearish event only exits. A candidate without ATR(14) above 0 opens nothing.
* THE EXITS (4.5): XT2 / XT3 add a target at 2 x / 3 x the initial risk from the fill; XBE moves the stop to the fill
  once price has gone 1 x the initial risk in favour.
* THE PLAN'S LEVELS (6.6 "The plan's levels (SMB-X)"; XP with SP, 4.5). At an event with the broken level L, the range
  v is the highest high minus the lowest low of the bars after the swing bar through the event bar (the swing bar
  left out), dist = v / 3; for a long TP = L + dist, TP1 = L + (dist x 2) / 3, TP2 = L + (dist x 1) / 3, SL = L - dist /
  1, in this order; shorts mirror them. They are the port's ``tp``, ``tp1``, ``tp2`` and ``sl`` on the event bar.
  SMB-X1: ``Plan(stop=SL, target=TP)``, an absolute stop and target (4.1: each a distance |fill - level| from the actual
  fill; an entry whose fill is at or beyond either is dropped), also out at the opposite event. SMB-X3: three equal
  legs of one third with the targets TP2, TP1 and TP, the stop SL, also out at the opposite event; an entry whose fill
  is at or beyond any of the three targets is dropped (4.1). Live it needs 0.03 lot per unit (6.6). R of an SP row is
  measured on |fill - SL| (4.4: SMB-X1's risk is (fill - L) + v / 3); R14 on 2 x ATR(14) (4.4).
* SMB-CH (6.6): a bullish event at bar t when close[t] is strictly above the highest high of bars t - 50 .. t - 1 and
  that did not hold at t - 1; a bearish event the mirror with the lowest low (``channel_events``). Executed as the base
  set's F0 row.
* SMB WITH VOL (C5, 5.3): the bar's volume strictly above the SMA(20) of volume, the bar included, allows both sides;
  gold (and the claim markets) on tick volume, BTC on Binance BTCUSDT volume (2.3), as ``tradeiq3_filters``.

The series (3.5; ``tradeiq3_rules_common``'s registry)
------------------------------------------------------
* "SMB" (W 50: the first confirmable swing, pivots 25 / 25; merge check yes; "events, state, levels"): the compute
  attached here returns ``buy`` and ``sell`` (the events), ``state`` (the side of the last event: +1, -1, 0 before the
  first; the port's ``prev_breakout_dir``) and the exact levels ``tp``, ``tp1``, ``tp2`` and ``sl`` (the latest event's,
  0.0 before the first, as the port holds them; 3.5 Part 2: "SMB's levels (SMB-X1 and SMB-X3 read them)" are
  compared bit for bit). The base set, the exits, SMB-X1, SMB-X3, VOL and ADX20GE read it.
* "SMB-CH" (W 51: the previous bar's 50-bar channel; no merge check): ``buy`` and ``sell``.
Both read no volume. The VOL rows also read "SMA(20) of volume" (``tradeiq3_filters.series_of``) with the volume of 2.3.
Each also gives ``valid``, F's flag for DATA.md part 2 (2.4: "Each series' first valid bar F on the real bars"; the
data module's reading 7 reads it and leaves it out of the merge check), the porting specification's F as 3.5 gives it:
SMB's from bar 50, the first bar that can know a swing (pivots of 25 bars on each side, known 25 bars late), and
SMB-CH's from bar 51, the first bar whose channel test and its test at t - 1 both have their 50 earlier bars (reading
3). Neither depends on the bars' values: which swings exist is the merge check's (3.5 Part 2), not F's.

What is known when (no look-ahead)
----------------------------------
Every array of bar t that ``build`` hands ``signal_exec`` is final at t's close: the port's events and levels read bars
0 .. t (a swing of bar c is used from bar c + 25 on, porting/smb.md section 1), the channel reads bars t - 51 .. t,
ATR(14) and the filters read bars closed by t's close (``tradeiq3_filters``). The harness fills every decision at the
next M1 open and applies exits and targets from the bar after the decision bar. Removing the bars after t changes no
decision up to t (``tradeiq3_rules_common.truncation_check``: tested on synthetic markets for every rule kind, and at
sampled bars of the real ones through the memory lock with ``values=False``, 7.5 item 2).

The claims (8.2, 8.3; the extras the driver looks up by name)
--------------------------------------------------------------
Each takes the driver's evidence ``ev`` and returns rows (one per part, market and window), on the windows
``ev.windows`` (default ``("cw",)``, the video's window, 8.1; after both freezes ``("e1",)`` gives the information
table). ``ev`` provides ``ev.symbols`` (the markets graded: gold and BTC, 8.2's "G, B"), ``ev.context(symbol)`` (the
shim's ``Context3`` from the data start) and optionally ``ev.span(window, symbol)`` (default
``tradeiq3_market.window_span3``). A row's keys: claim, part, symbol, window, rows, test, class (8.1's tolerance
class), holds (True / False; None when the part cannot be tested), verdict ("holds", "does not hold" or "cannot be
tested here (reason)"), note, start and end (the first open and the last close of the bars counted, inside the
window), information (True on every window but ``cw``, reading 9) and the part's figures. Nothing outside the window
is counted; the indicators read the history before it as their warm-up only. Every window that an extra counts or
executes on passes the shim's ``score_guard``: claim 55's counts call it first (``claim55_stats``) and claim 56
executes through ``run_exec3``, which calls it, so before both freezes a window outside [2021-01-01, 2026-11-13)
(``e0``, ``e1``, ``e2``, the forward windows) raises ``SealedError`` (3.3). Claim 57 executes (through ``run_exec3``
too) only on a window that holds its episode's month, June 2022, which no sealed window does: elsewhere nothing is
executed, and its row says that it cannot be tested there, from the dates alone.
* ``claim55`` (8.2 claim 55; the ST and SMB ports, 4H). (a) A whipsaw stretch is a run of 20 consecutive 4H bars that
  holds 3 or more ST (10, 3) events (flips); overlapping runs are merged into one stretch. The part holds (M: "most" of
  a set other than the six is more than half, 8.1) when SMB prints no event in more than half of the stretches. (b) C,
  settled by the code: the median number of 4H bars from the broken swing's bar to the event bar (the port's
  ``length``) over V(SMB)'s events is at least 25; the median, the minimum and the maximum are reported (the minimum is
  26 by construction: a swing is confirmed 25 bars after it and cannot break on its own confirmation bar).
* ``claim56`` (claim 56; V(SMB)). (a) B: the five best trades (by R) carry more than half of total R; it cannot be
  tested where total R is not above 0 (8.1, "a share with no positive denominator"). (b) B: in 1,000 random-skip draws,
  each event kept with probability 0.5 and seeded with ``numpy.random.default_rng([20261128, crc32(row id), draw])``
  (``zlib.crc32`` of the row id's UTF-8 bytes), each executed by the harness at x1.0, more than 5% of the draws end with
  total R <= 0. A skip gates the entry only: a skipped event still closes an open position of the other side, as a
  filter does (reading 3; ``signal_exec``'s ``gate``).
* ``claim57`` (claim 57; 8.3's episode, BTC): V(SMB) has a short with its entry decision in June 2022, its fill near
  $27,550, held about 26 days, its exit fill near $22,130 and R about 4.5, and the next trade is a long that ends at
  its stop. Prices within +-2% (gold, BTC; +-0.5% FX), holding time within +-25%, R within +-25% or +-1R, whichever is
  wider (8.3).
* Claims 50-54 and the parts of claims 10, 13-22, 52 and 66-68 that name V(SMB), K(SMB) or SMB-X1 read only the rows'
  results (their scores, trades and halves); they are the driver's, with no module code. So are SMB's pairs: claim
  67's (4H, F0, LS and LO: X0 against XT2, XT3 and SMB-X1|XP|SP) and 7.12's (SMB-CH against SMB with the same tokens,
  "does smart money beat a channel?", and SMB-X1 against SMB|F0|X0|S2 of the same timeframe and side, C6). This module
  gives no ``claim67_pairs`` or ``pairs``: the drivers form every pair from the plan's text and the grid's ids
  (``tradeiq3_claims.claim67_pairs``; ``tradeiq3_secondary.pairs_of``). This module has no ``code_facts`` either: the
  claims driver states 8.4's SMB statement from the plan's text, which the porting notes confirm (``porting/smb.md``
  section 1).

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
---------------------------------------------------------------------------------
1. SMB's "state" (3.5's "events, state, levels") is the side of the last event (+1 after a bullish event, -1 after a
   bearish one, 0 before the first): the "side or state (+1, -1, 0)" that 3.5 Part 2 compares. The armed flags, the
   swings, the swing labels and the script's own position and counters are not compared: no rule reads them. The
   levels are compared as the port holds them (the latest event's, 0.0 before the first).
2. SMB-X1's and SMB-X3's levels are the event's own, taken at its decision bar. A same-side event while the position
   is open is ignored (6.6, reading 2) and does not replace the open trade's levels: 6.6 gives SMB no rule like
   SNP-M's "the newer label's plan drives the step stops" (6.4), so the trade keeps the plan of the event it entered
   on. The plan arrays handed to ``Plan`` hold the levels on event bars only (NaN elsewhere).
3. SMB-CH's "that did not hold at t - 1" is the same test at t - 1 with its own window (the close of t - 1 against the
   highest high of bars t - 51 .. t - 2). Where a window of 50 earlier bars does not exist (t < 50), the test does not
   hold (5.2: a value that does not exist allows nothing; Pine: a comparison with na is false), so the first possible
   event is bar 50 and the first one decided on a complete history is bar 51 (3.5's W = 51). Both comparisons are
   strict (5.2); the highs, lows and closes are the bid's (2.2). On valid bars a bar cannot hold both events.
4. Claim 55's bars are the 4H bars decided inside the window: closing after its start and filling before its end
   (4.1's candidates; the shim's reading for ``events_per_year``, 4.6). A run is 20 consecutive bars of that series
   (bars, not hours: a weekend or a hole between two bars does not break a run) lying wholly inside the window; runs
   that share a bar are merged into one stretch, runs that only touch are not. ST's events are the ST port's flips
   (buy or sell, 6.1, with the plan's inputs); SMB's events are V(SMB)'s, both sides, before any filter. A window
   without a stretch cannot test part (a).
5. Claim 56's draws: per draw (0 .. 999), one uniform draw per event of V(SMB)'s series (both sides, before the
   filter), in bar order from the data start, ``rng.random(number of events) < 0.5`` keeping the event, so that an
   event's draw does not depend on the window and a market cut later gives the same draws. Total R is the sum of the
   finite R of the draw's trades on the window at x1.0 (the harness's R; V(SMB) is an S2 row, so R is R14, 4.4).
   Part (a) reads the row's own run on the same window at x1.0; with fewer than five trades, all its trades.
6. Claim 57's "entry decision in June 2022" is the decision bar's close in [2022-06-01, 2022-07-01) UTC; the fill and
   the exit fill are the trade's entry and exit prices, the holding time its exit fill minus its entry fill (8.1);
   "the next trade" is the row's next trade in time; "ends at its stop" is the exit reason 'stop' or 'gap stop'. The
   episode holds when one short of the month passes every part; the closest short is reported either way.
7. The claim extras execute V(SMB) themselves (``build`` and the shim's ``run_exec3`` at x1.0 on the window), the same
   run as the results' row, so that part (a), the draws of (b) and the episode read one run.
8. ``build`` accepts the rows of ``variants`` exactly (and, on a transfer market, a transfer row whose frozen row,
   ``params['from_id']``, is one of them with the same tokens): a COMBO row with SMB's signal is the combo module's,
   which reads ``main_signal``.
9. Every claim row says whether it is information (8.1: "After both freezes the same table on e1 is information";
   3.1 and 7.6 list the claims on e1 as information): ``information`` is True on every window but ``cw`` and False on
   ``cw``, as the ST, PPST, PMAX, RMI, COMBO and VST extras mark theirs, and an e1 row's note starts "information (8.1:
   the claims on e1)". Claims 55-57 are graded on ``cw`` only.
"""

from __future__ import annotations

import math
import zlib
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from . import tradeiq2_market as M
from . import tradeiq3_filters as F3
from . import tradeiq3_ind_smb as A
from . import tradeiq3_ind_st as STP
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C

__all__ = [
    "MODULE", "KEY", "FAMILY", "MAIN", "RULES", "SERIES", "CH_SERIES", "SMB_INPUTS", "CH_LEN", "X3_WEIGHT",
    "VIDEO_FILTER", "EXPECTED", "TABLE", "SIGNAL_WORDS",
    "variants", "plan_counts", "expected_counts", "row_of", "build", "describe", "warm", "main_signal",
    "series", "use_series", "channel", "channel_events", "plan_levels", "event_table",
    "CLAIM_WINDOWS", "STRETCH_BARS", "STRETCH_EVENTS", "DELAY_BARS", "SKIP_DRAWS", "SKIP_KEEP", "SKIP_SEED",
    "SKIP_SHARE", "BEST_TRADES", "BEST_SHARE", "EPISODES", "PRICE_TOL", "HOLD_TOL", "R_TOL", "R_TOL_ABS",
    "decided", "whipsaw_stretches", "claim55_stats", "skip_gate", "total_r", "claim56_stats", "episode_check",
    "claim55", "claim56", "claim57",
]

MODULE = "tradeiq3_rules_smb"          # the Context cache's module key
KEY = "smb"                            # 1.1's module key
FAMILY = "SMB"                         # 7.1: SMB's family
MAIN = C.MAIN_RULE[KEY]                # 6: the main rule token, "SMB"
RULES = C.RULES[KEY]                   # 6.6's rule names: SMB, SMB-X1, SMB-CH, SMB-X3
SERIES = C.MAIN_SERIES[KEY]            # 3.5: "SMB: events, state, levels" (W 50, merge yes)
CH_SERIES = C.RULE_SERIES["SMB-CH"]    # 3.5: "SMB-CH" (W 51, merge no)
SMB_INPUTS = {"swing_size": 25, "bos_conf_type": "Candle Close"}   # 6.6: time horizon 25, "Candle Close"
CH_LEN = 50                            # 6.6 SMB-CH: the highest high / lowest low of bars t - 50 .. t - 1
X3_WEIGHT = 1.0 / 3.0                  # 6.6 SMB-X3: three equal legs of one third
VIDEO_FILTER = C.VIDEO_FILTER[KEY]     # 6.6: K = ADX20 (K8)
NAN = math.nan

# PREREG 6.6's table, row by row: (rows, rule, sides, timeframes, filters, exits, stop, count, status). The first two
# are section 6's shared part (tradeiq3_rules_common.shared_rows: the base set reads CF, 5.4)
TABLE: Tuple[Tuple[str, str, Tuple[str, ...], Tuple[str, ...], object, Tuple[str, ...], str, int, str], ...] = (
    ("SMB, the base set", "SMB", C.SIDES, C.TFS, "CF", ("X0",), "S2", 38, "eligible"),
    ("SMB, the exits", "SMB", C.SIDES, ("4H",), ("F0", VIDEO_FILTER), ("XT2", "XT3", "XBE"), "S2", 12, "eligible"),
    ("SMB-X1, the script's own levels", "SMB-X1", C.SIDES, C.TFS, ("F0",), ("XP",), "SP", 6, "eligible"),
    ("SMB-CH, a control: a plain channel break", "SMB-CH", C.SIDES, C.TFS, ("F0",), ("X0",), "S2", 6, "eligible"),
    ("SMB with VOL (C5)", "SMB", C.SIDES, C.TFS, ("VOL",), ("X0",), "S2", 6, "eligible"),
    ("SMB-X3: three equal legs at TP2, TP1 and TP", "SMB-X3", C.SIDES, ("4H",), ("F0",), ("XP",), "SP", 2,
     "sensitivity"),
    ("SMB with ADX >= 20", "SMB", ("LS",), ("4H",), ("ADX20GE",), ("X0",), "S2", 1, "sensitivity"),
)
# 6.6's total and 6.11: (family, status) -> rows per symbol
EXPECTED: Dict[str, Dict[Tuple[str, str], int]] = {
    **{s: {(FAMILY, "eligible"): 68, (FAMILY, "sensitivity"): 3} for s in C.SYMBOLS},
    **{s: {(FAMILY, "claim-market information"): 2} for s in C.CLAIM_SYMBOLS},
}


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _check_tf(tf: str) -> None:
    if tf not in C.TFS:
        raise ValueError(f"{tf}: SMB's rows run on {', '.join(C.TFS)} (PREREG 5.1)")


# ───────────────────────────── the grid (6, 6.6, 6.11) ─────────────────────────────

def variants(symbol: str) -> List[M.Variant]:
    """
    EXACTLY 6.6's rows of ``symbol`` (the module docstring's table): on XAUUSDm and BTCUSDm 71 rows, 68 eligible and 3
    sensitivity, in the table's order (the base set by timeframe, side and CF; the exits by side, filter and exit;
    then SMB-X1, SMB-CH and VOL by timeframe and side, SMB-X3 by side, and the ADX >= 20 row); on EURUSDm, GBPUSDm,
    USDJPYm and USTECm the two claim-market rows V(SMB) and K(SMB) (6.11); none on a transfer market (7.10 moves
    frozen rows there). Raises for a symbol that is not the study's.
    """
    out = C.shared_rows(symbol, KEY)                  # the base set and the exit variants; V and K on a claim market
    if symbol not in C.SYMBOLS:
        return out
    shared = sum(n for *_, n, _ in TABLE[:2])
    if len(out) != shared:
        raise AssertionError(f"{symbol}: section 6's shared rows of SMB are {shared} (6.6), not {len(out)}")
    for what, rule, sides, tfs, filters, exits, stop, n, status in TABLE[2:]:
        rows = [C.variant(symbol, tf, KEY, rule, side, f, x, stop, status=None if status == "eligible" else status)
                for tf in tfs for side in sides for f in filters for x in exits]
        if len(rows) != n:
            raise AssertionError(f"{what}: {len(rows)} rows, 6.6 gives {n}")
        out += rows
    return out


def plan_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """The rows ``variants(symbol)`` gives per (family, status), for the grid's check (6.12)."""
    return C.plan_counts(variants(symbol))


def expected_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """6.6's and 6.11's rows per (family, status) on ``symbol`` (none on a transfer market)."""
    if symbol not in C.ALL_SYMBOLS:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(C.ALL_SYMBOLS)})")
    return dict(EXPECTED.get(symbol, {}))


_CANON: Dict[str, Dict[str, M.Variant]] = {}


def _canonical(symbol: str) -> Dict[str, M.Variant]:
    if symbol not in _CANON:
        _CANON[symbol] = {v.id: v for v in variants(symbol)}
    return _CANON[symbol]


def _same_row(v: M.Variant, base: M.Variant, transfer: bool) -> bool:
    drop = ("status", "from_id") if transfer else ()
    pv = {k: x for k, x in dict(v.params).items() if k not in drop}
    pb = {k: x for k, x in dict(base.params).items() if k not in drop}
    return (pv == pb and (v.tf, v.script, v.family) == (base.tf, base.script, base.family)
            and (transfer or (v.eligible, v.info) == (base.eligible, base.info)))


def row_of(v: M.Variant) -> M.Variant:
    """The canonical row of ``v``: a row of ``variants(v.symbol)`` (looked up by its id, its fields and params the
    same), or, on a transfer market (7.10), the frozen gold or BTC row it was moved from (``params['from_id']``) with
    the same tokens and params. Raises otherwise (a COMBO row with SMB's signal is the combo module's, reading 8)."""
    if not isinstance(v, M.Variant):
        raise TypeError("a tradeiq2_market.Variant of this module (variants(symbol))")
    r = C.tokens(v)
    if v.params.get("module") != KEY or r.family != FAMILY:
        raise ValueError(f"{v.id}: not a row of the smb module (PREREG 6.6; COMBO rows are the combo module's)")
    if v.symbol in C.TRANSFER_SYMBOLS:
        origin = str(v.params.get("from_id", ""))
        base = _canonical(C.parse_id(origin).symbol).get(origin)
        if base is None or C.tokens(base)[1:] != r[1:] or not _same_row(v, base, True) or \
                v.params.get("status") != "transfer information":
            raise ValueError(f"{v.id}: not a frozen SMB row moved to {v.symbol} (PREREG 7.10)")
        return base
    base = _canonical(v.symbol).get(v.id)
    if base is None or not _same_row(v, base, False):
        raise ValueError(f"{v.id}: not a row of PREREG 6.6 / 6.11 (tradeiq3_rules_smb.variants)")
    return base


# ───────────────────────────── the series (port A; the channel) ─────────────────────────────

def _pack(out: Mapping[str, object], n: int) -> Dict[str, np.ndarray]:
    """The port's output (``tradeiq3_ind_smb.KEYS``) as read-only arrays of its dtypes, plus what the rules read:
    ``buy`` / ``sell`` (the events), ``level`` (the broken level on an event bar, NaN elsewhere) and the plan's levels
    on event bars only (``plan_tp``, ``plan_tp1``, ``plan_tp2``, ``plan_sl``; reading 2)."""
    if set(out) != set(A.KEYS):
        raise ValueError(f"an SMB series has exactly the port's keys {A.KEYS}")
    p: Dict[str, np.ndarray] = {}
    for k in A.KEYS:
        a = np.array(out[k], dtype=A.DTYPES[k])
        if a.shape != (n,):
            raise ValueError(f"{k}: one value per bar ({n}) is expected, got shape {a.shape}")
        p[k] = _ro(a)
    buy, sell = p["high_broken"], p["low_broken"]
    if bool((buy & sell).any()):
        raise ValueError("a bar with a bullish and a bearish event: not under 'Candle Close' (PREREG 6.6)")
    ev = buy | sell
    p["buy"], p["sell"] = buy, sell
    p["level"] = _ro(np.where(buy, p["prev_high"], np.where(sell, p["prev_low"], NAN)))
    for k in ("tp", "tp1", "tp2", "sl"):
        p[f"plan_{k}"] = _ro(np.where(ev, p[k], NAN))
    return p


def _series_key() -> Dict[str, object]:
    return {"series": SERIES, **SMB_INPUTS}


def series(ctx: M.Context, tf: str) -> Dict[str, np.ndarray]:
    """
    ``tradeiq3_ind_smb.smb`` (port A) with the plan's inputs (6.6: horizon 25, "Candle Close"; strict pivot ties,
    reading 14; the script's other readings) on ``ctx.bars(tf)``'s bid OHLC from the first bar the market holds:
    every key of the port, plus ``buy``, ``sell``, ``level`` and the plan's levels on event bars (``_pack``).
    Read-only, cached as (MODULE, symbol, tf, {'series': 'SMB', ...}). The script reads no volume.
    """
    _check_tf(tf)

    def make():
        b = ctx.bars(tf)
        return _pack(A.smb(b.o, b.h, b.l, b.c, **SMB_INPUTS), len(b))
    return ctx.get(MODULE, tf, _series_key(), make)


def use_series(ctx: M.Context, tf: str, out: Mapping[str, object]) -> None:
    """Put ``out`` (a dict with exactly the port's keys, one value per bar of ``ctx.bars(tf)``) in the context's cache
    as SMB's series of ``tf`` (hand-made tests and diagnostics only). Refuses when one is already there."""
    _check_tf(tf)
    mine = _pack(out, len(ctx.bars(tf)))
    if ctx.get(MODULE, tf, _series_key(), lambda: mine) is not mine:
        raise ValueError(f"the {tf} SMB series of this context is already computed (use a fresh context)")


def channel_events(h, l, c, length: int = CH_LEN) -> Dict[str, np.ndarray]:
    """
    SMB-CH (6.6; reading 3) on one series of bars: ``hi`` / ``lo`` = the highest high / lowest low of bars t - length
    .. t - 1 (NaN for t < length), ``up`` = close[t] > hi[t], ``dn`` = close[t] < lo[t] (strict; False where the channel
    does not exist), and the events ``buy`` = up[t] and not up[t - 1], ``sell`` = dn[t] and not dn[t - 1] (bar 0: the
    test at t - 1 does not hold). The rule reads ``length`` = 50 (``CH_LEN``); other lengths serve the hand tests.
    Plain arrays, so it can be checked on hand-made bars.
    """
    h, l, c = (np.asarray(x, np.float64) for x in (h, l, c))
    n = len(c)
    if not (h.ndim == 1 and h.shape == l.shape == c.shape):
        raise ValueError("h, l and c: 1-D series of one length")
    if isinstance(length, (bool, np.bool_)) or not isinstance(length, (int, np.integer)) or int(length) < 1:
        raise ValueError(f"length {length!r}: a number of bars >= 1 (SMB-CH's channel is {CH_LEN}, PREREG 6.6)")
    k = int(length)
    hi, lo = np.full(n, NAN), np.full(n, NAN)
    if n > k:
        hi[k:] = np.lib.stride_tricks.sliding_window_view(h, k).max(axis=1)[:-1]
        lo[k:] = np.lib.stride_tricks.sliding_window_view(l, k).min(axis=1)[:-1]
    with np.errstate(invalid="ignore"):
        up, dn = c > hi, c < lo
    prev_up = np.concatenate(([False], up[:-1])) if n else up
    prev_dn = np.concatenate(([False], dn[:-1])) if n else dn
    return {"hi": hi, "lo": lo, "up": up, "dn": dn, "buy": up & ~prev_up, "sell": dn & ~prev_dn}


def channel(ctx: M.Context, tf: str) -> Dict[str, np.ndarray]:
    """``channel_events`` on ``ctx.bars(tf)`` (SMB-CH's events and its channel), read-only, cached as (MODULE, symbol,
    tf, {'series': 'SMB-CH', 'length': 50})."""
    _check_tf(tf)

    def make():
        b = ctx.bars(tf)
        return {k: _ro(x) for k, x in channel_events(b.h, b.l, b.c).items()}
    return ctx.get(MODULE, tf, {"series": CH_SERIES, "length": CH_LEN}, make)


def plan_levels(ctx: M.Context, tf: str, rule: str) -> C.Plan:
    """XP / SP's plan of SMB-X1 (stop SL, target TP) or SMB-X3 (stop SL; legs of one third at TP2, TP1 and TP), the
    levels of the event decided at each bar (6.6; reading 2)."""
    s = series(ctx, tf)
    if rule == "SMB-X1":
        return C.Plan(stop=s["plan_sl"], target=s["plan_tp"])
    if rule == "SMB-X3":
        return C.Plan(stop=s["plan_sl"], legs=((X3_WEIGHT, s["plan_tp2"]), (X3_WEIGHT, s["plan_tp1"]),
                                               (X3_WEIGHT, s["plan_tp"])))
    raise ValueError(f"{rule}: the plan rows are SMB-X1 and SMB-X3 (PREREG 6.6)")


def main_signal(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """SMB's main rule events (buy, sell) per bar of ``ctx.bars(tf)``, known at each bar's close (6.6): the arrays the
    base set reads, for the combo module's rows that trade SMB's signal (6.10: SMB with HF200, SMB with XAT)."""
    s = series(ctx, tf)
    return s["buy"], s["sell"]


def event_table(ctx: M.Context, tf: str) -> pd.DataFrame:
    """One row per SMB event of ``tf`` (no profit or loss): bar, open and close time, side, close, the broken level,
    its swing bar and the span (the port's ``length``), the range and the plan's four levels."""
    s = series(ctx, tf)
    b = ctx.bars(tf)
    ix = np.flatnonzero(s["buy"] | s["sell"])
    side = np.where(s["buy"][ix], 1, -1)
    swing = np.where(side == 1, s["prev_high_index"][ix], s["prev_low_index"][ix])
    return pd.DataFrame({"bar": ix, "t": b.t[ix], "tc": b.tc[ix], "side": side, "close": b.c[ix],
                         "level": s["level"][ix], "swing_bar": swing, "span": s["length"][ix],
                         "range": s["range"][ix], "tp": s["tp"][ix], "tp1": s["tp1"][ix], "tp2": s["tp2"][ix],
                         "sl": s["sl"][ix]})


# the series this module owns in the warm-up registry (3.5): what the merge check compares (reading 1)

def _c_smb(o, h, l, c, v, t, **_):
    out = A.smb(o, h, l, c, **SMB_INPUTS)
    n = len(np.asarray(c))
    return {"buy": out["high_broken"], "sell": out["low_broken"], "state": out["prev_breakout_dir"],
            "tp": out["tp"], "tp1": out["tp1"], "tp2": out["tp2"], "sl": out["sl"],
            "valid": np.arange(n) >= 2 * int(SMB_INPUTS["swing_size"])}


def _c_ch(o, h, l, c, v, t, **_):
    out = channel_events(h, l, c)
    return {"buy": out["buy"], "sell": out["sell"], "valid": np.arange(len(np.asarray(c))) >= CH_LEN + 1}


C.attach(SERIES, _c_smb)
C.attach(CH_SERIES, _c_ch)


# ───────────────────────────── build, warm, words ─────────────────────────────

def build(variant: M.Variant, ctx: M.Context, *, gate: Optional[Tuple[object, object]] = None) -> C.SignalExec:
    """
    The EVENTS Exec of one row of ``variants`` (``row_of``): SMB's events (SMB, SMB-X1, SMB-X3) or the channel's
    (SMB-CH) through ``tradeiq3_rules_common.exec_of`` with the row's timeframe, side, filter, exit and stop; SMB-X1 and
    SMB-X3 with their plan (``plan_levels``). ``gate``: claim 56's random skips (an extra (allow_long, allow_short)
    AND-ed at the decision close; the entries only). Label: the row id.
    """
    row_of(variant)
    if variant.symbol != ctx.symbol:
        raise ValueError(f"{variant.id}: not a row of {ctx.symbol}")
    tf, rule = variant.tf, str(variant.params["rule"])
    kw: Dict[str, object] = {} if gate is None else {"gate": gate}
    if rule == "SMB-CH":
        e = channel(ctx, tf)
        return C.exec_of(ctx, variant, e["buy"], e["sell"], **kw)
    s = series(ctx, tf)
    if rule in ("SMB-X1", "SMB-X3"):
        kw["plan"] = plan_levels(ctx, tf, rule)
    return C.exec_of(ctx, variant, s["buy"], s["sell"], **kw)


def warm(ctx: M.Context, variants_: Sequence[M.Variant]) -> None:
    """Compute in the parent, before the driver forks its workers, every array the given rows read: SMB's series or
    the channel, ATR(14) and the filter's masks (``tradeiq3_rules_common.warm_row``)."""
    for v in variants_:
        if v.symbol != ctx.symbol:
            continue
        row_of(v)
        C.warm_row(ctx, v)
        if v.params["rule"] == "SMB-CH":
            channel(ctx, v.tf)
        else:
            series(ctx, v.tf)


_SIGNAL = ("Smart Money Breakout Signals [AlgoAlpha] (time horizon 25, break confirmation 'Candle Close'): swing "
           "highs and lows are pivots of 25 bars on each side (strict ties), known on their confirmation bar 25 bars "
           "late; the last confirmed swing high is the armed level (a newer swing replaces it and re-arms it, the "
           "update before the break test), and a bullish event is the first close strictly above it, after which it "
           "is disarmed; a bearish event is the mirror with the swing lows; BOS and CHoCH alike, so two events of one "
           "side in a row are possible")
_LEVELS = ("at each event, L is the broken level and v the highest high minus the lowest low of the bars after the "
           "swing bar through the event bar (the swing bar left out); for a long TP = L + v / 3, TP1 = L + 2v / 9, "
           "TP2 = L + v / 9 and SL = L - v / 3 (a short: the mirror), the event's own levels for the whole trade (a "
           "later event of the same side is ignored while the trade is open)")
SIGNAL_WORDS: Dict[str, str] = {
    "SMB": _SIGNAL,
    "SMB-X1": (f"{_SIGNAL}; the script's own levels: {_LEVELS}; the stop at SL and the target at TP, absolute levels "
               "(an entry whose fill is at or beyond either is dropped)"),
    "SMB-X3": (f"{_SIGNAL}; the script's own levels: {_LEVELS}; three equal legs of one third with the targets TP2, "
               "TP1 and TP and the stop SL, absolute levels (an entry whose fill is at or beyond any of them is "
               "dropped); live it needs 0.03 lot per unit"),
    "SMB-CH": ("a plain channel break (the control of Smart Money Breakout Signals): a bullish event at a bar whose "
               "close is strictly above the highest high of the 50 bars before it, when the bar before did not close "
               "above its own 50-bar high; a bearish event the mirror with the lowest low"),
}
_VOLUME_WORDS = {C.GOLD: "gold's tick volume", C.BTC: "Binance BTCUSDT spot volume"}


def describe(variant: M.Variant) -> str:
    """The row in words (the driver's FINALISTS.md): the signal, then ``tradeiq3_rules_common.describe_row``'s side,
    execution, stop, exit and filter, the volume of a VOL row (2.3: on a transfer market its own tick volume) and the
    status of a row that is not eligible."""
    row_of(variant)
    p = variant.params
    text = C.describe_row(variant, SIGNAL_WORDS[str(p["rule"])])
    if p["filter"] == "VOL":
        text += f". Volume: {_VOLUME_WORDS.get(variant.symbol, variant.symbol + ' tick volume')} (PREREG 2.3)"
    status = str(p["status"])
    if status != "eligible":
        text += f". Status: {C.words('status', status)}"
    return text


# ───────────────────────────── the claims (8.1-8.3) ─────────────────────────────

CLAIM_WINDOWS = ("cw",)            # 8.1: the video's window (after both freezes, e1 as information)
_E1_NOTE = "information (8.1: the claims on e1)"    # an e1 row's note (reading 9)
STRETCH_BARS = 20                  # claim 55 (a): a run of 20 consecutive 4H bars ...
STRETCH_EVENTS = 3                 # ... that holds 3 or more ST events
DELAY_BARS = 25                    # claim 55 (b): the median delay >= 25 bars
SKIP_DRAWS = 1000                  # claim 56 (b): 1,000 random-skip draws
SKIP_KEEP = 0.5                    # each event kept with probability 0.5
SKIP_SEED = 20261128               # numpy.random.default_rng([20261128, crc32(row id), draw])
SKIP_SHARE = 0.05                  # more than 5% of the draws end with total R <= 0
BEST_TRADES = 5                    # claim 56 (a): the five best trades ...
BEST_SHARE = 0.5                   # ... carry more than half of total R
PRICE_TOL = {C.GOLD: 0.02, C.BTC: 0.02, "EURUSDm": 0.005, "GBPUSDm": 0.005, "USDJPYm": 0.005}   # 8.3
HOLD_TOL = 0.25                    # 8.3: holding times within +-25%
R_TOL, R_TOL_ABS = 0.25, 1.0       # 8.3: R within +-25% or +-1R, whichever is wider
EPISODES: Dict[int, Dict[str, object]] = {     # 8.3's SMB episode
    57: {"symbol": C.BTC, "tf": "4H", "side": -1, "decided": ("2022-06-01", "2022-07-01"), "fill": 27550.0,
         "hold_days": 26.0, "exit": 22130.0, "r": 4.5, "next_side": 1, "next_stop": True,
         "text": ("a short with its entry decision in June 2022, its fill near $27,550, held about 26 days, its exit "
                  "fill near $22,130, R about 4.5; the next trade is a long that ends at its stop")},
}
_STOP_REASONS = ("stop", "gap stop")


def decided(bars, start, end) -> np.ndarray:
    """The bars decided inside [start, end): closing after its start and filling before its end (4.1's candidates;
    reading 4)."""
    a_s, z_s = M.s_of(start), M.s_of(end)
    tc, jx = np.asarray(bars.tc, np.int64), np.asarray(bars.ex, np.int64)
    m1 = np.asarray(bars.m1_t, np.int64)
    fill = np.where(jx < len(m1), m1[np.minimum(jx, len(m1) - 1)], np.iinfo(np.int64).max)
    return (tc > a_s) & (fill < z_s)


def whipsaw_stretches(events, mask, run: int = STRETCH_BARS, k: int = STRETCH_EVENTS) -> np.ndarray:
    """Claim 55 (a): the whipsaw stretches as (first bar, last bar) rows. A run is ``run`` consecutive bars of
    ``mask`` (a contiguous span of bars) holding ``k`` or more ``events``; runs that share a bar are merged into one
    stretch (reading 4)."""
    ev = np.asarray(events, bool)
    m = np.asarray(mask, bool)
    if ev.shape != m.shape or ev.ndim != 1:
        raise ValueError("events and mask: one value per bar")
    idx = np.flatnonzero(m)
    if len(idx) and not np.all(np.diff(idx) == 1):
        raise ValueError("the window's bars are not contiguous")
    if len(idx) < run:
        return np.zeros((0, 2), np.int64)
    cs = np.concatenate(([0], np.cumsum(ev[idx].astype(np.int64))))
    j = np.arange(len(idx) - run + 1)
    starts = j[(cs[j + run] - cs[j]) >= k]
    out: List[List[int]] = []
    for s in starts.tolist():
        if out and s <= out[-1][1]:                       # shares a bar with the stretch so far
            out[-1][1] = s + run - 1
        else:
            out.append([s, s + run - 1])
    return np.asarray([[idx[a], idx[z]] for a, z in out], np.int64).reshape(-1, 2)


def _span(ev, window: str, symbol: str) -> Tuple[str, str]:
    fn = getattr(ev, "span", None)
    return tuple(fn(window, symbol)) if fn is not None else S.window_span3(window, symbol)


def _windows(ev) -> Tuple[str, ...]:
    return tuple(getattr(ev, "windows", None) or CLAIM_WINDOWS)


def _symbols(ev) -> List[str]:
    return [s for s in getattr(ev, "symbols", C.SYMBOLS) if s in C.SYMBOLS]


def _video_row(symbol: str) -> M.Variant:
    vid = C.video_ids(symbol, KEY)["V"]
    return _canonical(symbol)[vid]


def claim55_stats(ctx: M.Context, start, end) -> Dict[str, object]:
    """Claim 55 on the 4H bars decided inside [start, end): (a) ST's whipsaw stretches and those in which SMB prints no
    event; (b) the spans of V(SMB)'s events (the port's ``length``). Counts only, no profit or loss. The window passes
    the shim's ``score_guard`` first, before any bar or series is read (a sealed window is refused before both
    freezes, 3.3), as every figure of a window does."""
    S.score_guard(ctx.symbol, start, end, f"claim 55 ({ctx.symbol} 4H)")
    tf = "4H"
    b = ctx.bars(tf)
    mask = decided(b, start, end)
    st = STP.st(b.o, b.h, b.l, b.c, **F3.ST_INPUTS)
    st_ev = np.asarray(st["buy"], bool) | np.asarray(st["sell"], bool)
    s = series(ctx, tf)
    smb_ev = np.asarray(s["buy"] | s["sell"], bool)
    st_ = whipsaw_stretches(st_ev, mask)
    cs = np.concatenate(([0], np.cumsum(smb_ev.astype(np.int64))))
    quiet = (cs[st_[:, 1] + 1] - cs[st_[:, 0]]) == 0 if len(st_) else np.zeros(0, bool)
    ev_bars = np.flatnonzero(smb_ev & mask)
    spans = np.asarray(s["length"], np.int64)[ev_bars]
    idx = np.flatnonzero(mask)
    return {"bars": int(mask.sum()), "st_events": int((st_ev & mask).sum()), "smb_events": int(len(ev_bars)),
            "stretches": int(len(st_)), "quiet": int(quiet.sum()), "stretch_bars": st_,
            "span_median": float(np.median(spans)) if len(spans) else NAN,
            "span_min": int(spans.min()) if len(spans) else -1, "span_max": int(spans.max()) if len(spans) else -1,
            "first": int(idx[0]) if len(idx) else -1, "last": int(idx[-1]) if len(idx) else -1}


def skip_gate(row_id: str, buy, sell, draw: int, keep: float = SKIP_KEEP,
              seed: int = SKIP_SEED) -> Tuple[np.ndarray, np.ndarray]:
    """Claim 56 (b)'s draw ``draw`` of the row ``row_id``: one uniform per event (buy or sell, in bar order from bar 0)
    from ``numpy.random.default_rng([seed, crc32(row id), draw])``, the event kept where it is below ``keep``
    (reading 5). Returns the gate (allow_long, allow_short) per bar: True at kept events (and at bars without an
    event, which no candidate reads), False at skipped ones. It gates the entries only (``signal_exec``)."""
    b, s = np.asarray(buy, bool), np.asarray(sell, bool)
    if b.shape != s.shape or b.ndim != 1:
        raise ValueError("buy and sell: one value per bar")
    if isinstance(draw, (bool, np.bool_)) or not isinstance(draw, (int, np.integer)) or int(draw) < 0:
        raise ValueError(f"draw {draw!r}: a draw number 0, 1, 2, ...")
    rng = np.random.default_rng([int(seed), zlib.crc32(str(row_id).encode("utf-8")), int(draw)])
    ev = np.flatnonzero(b | s)
    g = np.ones(len(b), bool)
    g[ev[~(rng.random(len(ev)) < float(keep))]] = False
    return _ro(g), _ro(g.copy())


def total_r(r) -> float:
    """The sum of the finite R of a run's trades (the harness's R; 8.1: verdict statistics count finite R only)."""
    R = r.trades["r"].to_numpy(np.float64) if len(r.trades) else np.zeros(0)
    return float(R[np.isfinite(R)].sum())


def claim56_stats(ctx: S.Context3, v: M.Variant, start, end, draws: int = SKIP_DRAWS) -> Dict[str, object]:
    """Claim 56 on row ``v`` (V(SMB)) over [start, end) at x1.0, executed by the harness (``run_exec3``): (a) the share
    of total R carried by the five best trades; (b) the total R of ``draws`` random-skip draws (``skip_gate``) and the
    share of them at or below 0."""
    ex = build(v, ctx)
    r0 = S.run_exec3(ctx.mk, ex, start, end, 1.0)
    R = r0.trades["r"].to_numpy(np.float64) if len(r0.trades) else np.zeros(0)
    R = R[np.isfinite(R)]
    tot = float(R.sum())
    best = float(np.sort(R)[::-1][:BEST_TRADES].sum())
    totals = np.full(int(draws), NAN)
    for d in range(int(draws)):
        g = skip_gate(v.id, ex.buy, ex.sell, d)
        totals[d] = total_r(S.run_exec3(ctx.mk, build(v, ctx, gate=g), start, end, 1.0))
    le0 = int(np.sum(totals <= 0.0))
    tr = r0.trades
    return {"trades": int(len(R)), "total_r": tot, "best5_r": best,
            "best5_share": best / tot if tot > 0 else NAN, "draws": int(draws), "draws_le0": le0,
            "share_le0": le0 / int(draws) if draws else NAN, "draw_totals": totals,
            "draw_median": float(np.median(totals)) if draws else NAN,
            "first": str(tr.entry_time.min()) if len(tr) else "", "last": str(tr.exit_time.max()) if len(tr) else "",
            "run": r0}


def episode_check(trades: pd.DataFrame, tc, spec: Mapping[str, object], symbol: str) -> Dict[str, object]:
    """8.3's check of one episode on a row's trades (the harness's trades with ``bar``, the decision bar; ``tc``: the
    signal bars' close times): every trade of the side ``spec['side']`` decided in ``spec['decided']``, its parts (the
    fill, the holding time, the exit fill, R, the next trade's side and stop exit) and whether it passes all (reading
    6). Returns the best candidate (the most parts held, then the smallest R error) and ``holds``."""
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
    best_key = None
    r_tol = max(R_TOL * abs(float(spec["r"])), R_TOL_ABS)
    for i in cand.tolist():
        t = trades.iloc[i]
        nxt = trades.iloc[i + 1] if i + 1 < len(trades) else None
        parts = {
            "fill": abs(float(t["entry"]) / float(spec["fill"]) - 1.0) <= tol,
            "hold": abs(float(t["hold_h"]) / 24.0 / float(spec["hold_days"]) - 1.0) <= HOLD_TOL,
            "exit": abs(float(t["exit"]) / float(spec["exit"]) - 1.0) <= tol,
            "r": bool(np.isfinite(float(t["r"])) and abs(float(t["r"]) - float(spec["r"])) <= r_tol),
            "next": bool(nxt is not None and int(nxt["side"]) == int(spec["next_side"])
                         and (not spec["next_stop"] or str(nxt["reason"]) in _STOP_REASONS)),
        }
        key = (sum(parts.values()), -abs(float(t["r"]) - float(spec["r"])) if np.isfinite(float(t["r"])) else -1e300)
        if best_key is None or key > best_key:
            best_key = key
            out["best"] = {"trade": i, "decided": str(M.utc(int(dec[i]))), "entry": float(t["entry"]),
                           "exit": float(t["exit"]), "hold_days": float(t["hold_h"]) / 24.0, "r": float(t["r"]),
                           "next_side": None if nxt is None else int(nxt["side"]),
                           "next_reason": None if nxt is None else str(nxt["reason"]), "parts": parts}
        if all(parts.values()):
            out["holds"] = True
    return out


def _row(claim: int, part: str, symbol: str, window: str, rows: str, test: str, cls: str, holds: Optional[bool],
         note: str, start: str, end: str, why: str = "", **figures) -> Dict[str, object]:
    """One claim row. ``information``: every window but ``cw`` (8.1: "After both freezes the same table on e1 is
    information"; reading 9), and an e1 row's note says so."""
    verdict = ("holds" if holds else "does not hold") if holds is not None else f"cannot be tested here ({why})"
    if window == "e1":
        note = f"{_E1_NOTE}; {note}" if note else _E1_NOTE
    return {"claim": claim, "part": part, "symbol": symbol, "window": window, "rows": rows, "test": test,
            "class": cls, "holds": holds, "verdict": verdict, "note": note, "start": start, "end": end,
            "information": window != "cw", **figures}


def _bar_span(b, first: int, last: int) -> Tuple[str, str]:
    if first < 0:
        return "", ""
    return str(M.utc(int(b.t[first]))), str(M.utc(int(b.tc[last])))


def claim55(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-55 extra (8.2 claim 55: "Inside a range it prints nothing where ST flips; its signals come
    about four days late"): per market of ``ev.symbols`` and window of ``ev.windows``, (a) M: SMB prints no event in
    more than half of ST's whipsaw stretches (runs of 20 consecutive 4H bars with 3 or more ST events, overlapping runs
    merged); (b) C: the median number of 4H bars from the broken swing's bar to V(SMB)'s event bar is at least 25, with
    the median, minimum and maximum. Bars decided inside the window only (reading 4).
    """
    out = []
    for s in _symbols(ev):
        ctx = ev.context(s)
        b = ctx.bars("4H")
        for w in _windows(ev):
            a, z = _span(ev, w, s)
            x = claim55_stats(ctx, a, z)
            start, end = _bar_span(b, x["first"], x["last"])
            n, q = x["stretches"], x["quiet"]
            out.append(_row(
                55, "(a) SMB prints no event in more than half of ST's whipsaw stretches", s, w,
                "the ST and SMB ports, 4H (V(SMB)'s events)",
                "a stretch: a run of 20 consecutive 4H bars holding 3 or more ST (10, 3) events, overlapping runs "
                "merged; holds when SMB has no event in more than half of the stretches", "M",
                (q > n / 2) if n else None,
                f"{q} of {n} stretches without an SMB event; {x['st_events']} ST and {x['smb_events']} SMB events "
                f"on {x['bars']} bars", start, end, "no whipsaw stretch in the window", stretches=n, quiet=q,
                share=q / n if n else NAN))
            m = x["smb_events"]
            out.append(_row(
                55, "(b) its signals come late: the median delay from the broken swing's bar to the event bar is at "
                "least 25 bars", s, w, "V(SMB) (the SMB port, 4H)",
                "the median of the port's span (bars from the broken swing's bar to the event bar) >= 25; settled by "
                "the code (the delay is at least 26)", "C", (x["span_median"] >= DELAY_BARS) if m else None,
                (f"median {x['span_median']:g} bars over {m} events (min {x['span_min']}, max {x['span_max']})"
                 if m else "no SMB event"), start, end, "no SMB event in the window", events=m,
                span_median=x["span_median"], span_min=x["span_min"], span_max=x["span_max"]))
    return out


def claim56(ev, draws: int = SKIP_DRAWS) -> List[Dict[str, object]]:
    """
    The driver's claim-56 extra (8.2 claim 56: '"Take every signal": you cannot know which one will be the big one'),
    on V(SMB) per market and window at x1.0: (a) B: the five best trades carry more than half of total R (cannot be
    tested where total R is not above 0); (b) B: of ``draws`` (1,000) random-skip draws, executed by the harness, more
    than 5% end with total R <= 0 (``skip_gate``; reading 5).
    """
    out = []
    for s in _symbols(ev):
        ctx = ev.context(s)
        v = _video_row(s)
        for w in _windows(ev):
            a, z = _span(ev, w, s)
            x = claim56_stats(ctx, v, a, z, draws)
            tot = x["total_r"]
            out.append(_row(
                56, "(a) the five best trades carry more than half of total R", s, w, v.id,
                "the R of the five best trades / total R > 0.5", "B", (x["best5_share"] > BEST_SHARE) if tot > 0 else
                None, f"{x['trades']} trades; total R {tot:.2f}, the five best {x['best5_r']:.2f}", x["first"],
                x["last"], "denominator not above 0: total R is not above 0", trades=x["trades"], total_r=tot,
                best5_r=x["best5_r"], share=x["best5_share"]))
            out.append(_row(
                56, f"(b) in {x['draws']} random-skip draws more than 5% end with total R <= 0", s, w, v.id,
                "each event kept with probability 0.5 (numpy.random.default_rng([20261128, crc32(row id), draw])), "
                "every draw executed by the harness at x1.0; holds when the share of draws with total R <= 0 is above "
                "0.05", "B", (x["share_le0"] > SKIP_SHARE) if x["draws"] else None,
                f"{x['draws_le0']} of {x['draws']} draws at or below 0 R; median total R {x['draw_median']:.2f} "
                f"(the row itself {tot:.2f})", x["first"], x["last"], "no draw", draws=x["draws"],
                draws_le0=x["draws_le0"], share=x["share_le0"], draw_median=x["draw_median"]))
    return out


def claim57(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-57 extra (8.2 claim 57, 8.3's episode "57 BTC, June 2022"): V(SMB) on BTC at x1.0 on each window
    of ``ev.windows`` that holds June 2022, E: a short decided in June 2022 near $27,550, held about 26 days, out near
    $22,130 with R about 4.5, followed by a long that ends at its stop (reading 6). A window without June 2022 cannot
    test it.
    """
    spec = EPISODES[57]
    s = str(spec["symbol"])
    if s not in _symbols(ev):
        return []
    ctx = ev.context(s)
    v = _video_row(s)
    b = ctx.bars(str(spec["tf"]))
    out = []
    for w in _windows(ev):
        a, z = _span(ev, w, s)
        d0, d1 = (M.s_of(x) for x in spec["decided"])
        if not (M.s_of(a) <= d0 and d1 <= M.s_of(z)):
            out.append(_row(57, "the June 2022 short (8.3)", s, w, v.id, str(spec["text"]), "E", None, "", "", "",
                            "the episode lies outside the window"))
            continue
        r = S.run_exec3(ctx.mk, build(v, ctx), a, z, 1.0)
        x = episode_check(r.trades, b.tc, spec, s)
        best = x["best"]
        note = (f"{x['candidates']} short(s) decided in June 2022" + (
            f"; the closest: decided {best['decided']}, fill {best['entry']:.2f}, out {best['exit']:.2f} after "
            f"{best['hold_days']:.1f} days, R {best['r']:.2f}, the next trade "
            f"{'a long' if best['next_side'] == 1 else 'a short' if best['next_side'] == -1 else 'none'}"
            f"{'' if best['next_reason'] is None else ' out at ' + best['next_reason']}; parts held: "
            f"{', '.join(k for k, ok in best['parts'].items() if ok) or 'none'}" if best else ""))
        tr = r.trades
        out.append(_row(57, "the June 2022 short (8.3)", s, w, v.id, str(spec["text"]), "E", bool(x["holds"]), note,
                        str(tr.entry_time.min()) if len(tr) else "", str(tr.exit_time.max()) if len(tr) else "",
                        candidates=x["candidates"]))
    return out
