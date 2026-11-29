"""
Our own combinations as rules (study 4, TradeIQ video 3, PREREG section 6.10): the combo module of the driver
(``tradeiq3.py``), with ``variants(symbol)``, ``build(variant, ctx)``, ``describe(variant)``, ``warm(ctx, variants)``
and ``plan_counts(symbol)``; the inputs every COMBO row reads from the eight script modules (``signal_of``: each
script's ``main_signal``; ``at_line_of``: AlphaTrend's line; ``m2_of``: study 2's Heikin Ashi M2 overlay); 7.12's pairs
of the combinations against the scripts alone (``pairs``); and the extra of the one claim whose measurement names
COMBO rows, claim 66 (``claim66_pairs``, ``claim66_grade``, ``claim66``).

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_common as C, tradeiq3_rules_combo as CB
    ctx = S.Context3(S.load3("XAUUSDm"))          # to 2026-11-13 before both freezes (3.3)
    vs = CB.variants("XAUUSDm")                   # 59 rows: 26 eligible, 2 VST information, 31 not eligible (6.10)
    ex = CB.build(vs[0], ctx)                     # XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2, a C.SignalExec
    res = S.run_variant3(ctx, vs[0], ex, inputs=C.score_inputs(ex))       # the shim scores it (4.1, 4.6)
    buy, sell = CB.signal_of(ctx, "pmax", "4H")   # = tradeiq3_rules_pmax.main_signal(ctx, "4H"), cached here
    CB.pairs("XAUUSDm")                           # 7.12: each COMBO row against its script's row(s)
    rows = CB.claim66(ev)                         # claim 66 for the driver's claims command (after both freezes)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; read with ``DEVIATIONS.md``): sections 6.10
(the COMBO rows, C1-C9, the C7 note), 4.1-4.5 (execution, the video's protocol X0 with the stop S2, R14, the exits XAT
and XM2), 5.2-5.5 (the filters AG-PPST, AG-PMAX, AG-ST, HF200, FS and FR, and how a filter applies), 6 ("What every
script's section shares": the ids, "A COMBO row carries its signal script's main rule token"), 6.1-6.8 (each script's
main signal, which its COMBO rows trade), 6.9 (Hull Suite is not tested; HF200 is ours), 6.11-6.12 (no COMBO row on a
claim market; the counts), 3.5 (the series the rows read), 7.1-7.2 (family COMBO; the statuses), 7.4 ("A COMBO row
counts as the script whose signal it trades"), 7.6 ("not a clean test" on ``e1``), 7.12 (the pairs) and 8.1-8.2 (claim
66). Every row is executed by study 2's engine through ``tradeiq3_rules_common.exec_of`` (the video's protocol,
``signal_exec``) and the shim's guarded entry points (``tradeiq3_market``). This module loads nothing; it builds Execs,
ids and words, and its claim extra executes only through the shim's ``run_exec3`` and ``metrics3``. It has no port of
its own: the signals are the script modules' (``tradeiq3_rules_<key>.main_signal``), the filters
``tradeiq3_filters.allow`` (port A of ST, PPST and PMAX for the AG filters; study 1's verified ``tradeiq_ind.hma`` for
HF200; study 2's dashboard and ribbon for FS and FR), XAT's line the AT module's ``at_line`` and XM2 study 2's overlay
through ``tradeiq3_rules_common.m2_overlay``. Nothing is tuned: every token, count and threshold below is the plan's,
with its section.

The rows (6.10; gold and BTC 59 each; none on the claim and transfer markets)
-----------------------------------------------------------------------------
Every COMBO row is on 4H with the stop S2 (6.10's table). Its id is ``symbol|4H|COMBO|rule|side|filter|exit|S2`` with
its signal script's main rule token (6: ST, PP, RMI, SNP, PMAX, SMB, VS-T, AT), e.g. ``XAUUSDm|4H|COMBO|PMAX|LS|
AG-PPST|X0|S2``; ``C.variant(symbol, "4H", "combo", C.MAIN_RULE[sig], side, filt, exit, "S2", signal=sig)`` makes it,
so its family (COMBO, 7.1) and status (7.2) follow from its tokens.

=========================================================================== ====== ===== ============================
rows (6.10's table)                                                         side   n     status (7.2)
=========================================================================== ====== ===== ============================
C3, two trend lines: PMAX with AG-PPST; PPST with AG-PMAX; ST with          LS, LO   8   eligible
AG-PMAX; PMAX with AG-ST (X0)
C3, the Hull average: every script with HF200 (ST, PPST, RMI, PS, PMAX,     LS, LO  16   eligible; VST's two are VST
SMB, VST, AT; X0)                                                                        information
C6, the AlphaTrend trail: SMB and PS with XAT (F0)                          LS, LO   4   eligible
C7, study 2's tools: the six (PPST, RMI, PS, PMAX, SMB, VST) with FS and    LS, LO  24   not eligible
with FR (X0)
C7, study 2's tools: ST and the six with XM2 (F0)                           LS       7   not eligible
**Total**                                                                          59   26 eligible, 2 VST
                                                                                         information, 31 not eligible
=========================================================================== ====== ===== ============================

``C.expected_rows("combo", symbol)`` holds these counts and ``C.check_counts`` checks them; ``plan_counts(symbol)``
gives {(COMBO, eligible): 26, (COMBO, VST information): 2, (COMBO, not eligible): 31}. Each row's params add
``combination`` (C3, C6 or C7) and a ``note`` naming it (its ``info`` is "status; note"). ``Variant.script`` is the
signal script's family token, so PMAX with AG-PPST counts as PMAX and SMB with XAT as SMB for the finalists (7.4). The
two HF200 rows with VST's signal trade VST's signal, so they are VST information (7.2): ranked with VST's rows for the
VST information champion, never COMBO's champion slot (6.10). The C7 rows are not eligible, VST's included (6.10: C7
is not clean). On EURUSDm, GBPUSDm, USDJPYm and USTECm there is no COMBO row (6.11: ST and the six with V and K only),
and a transfer row (7.10) is a frozen gold or BTC row moved by ``C.transfer_variant``, which ``build`` accepts. 6.12's
COMBO line: 59 rows per symbol, 26 selectable, 0 not examinable, the 2 VST information rows examinable, 31 not
eligible; ``DATA.md``'s counts decide which rows are examinable (3.5), not this module.

What a row does (6.10, 4.2, 4.5, 5.3, 5.5)
-------------------------------------------
* THE SIGNAL: the signal script's main rule events on the row's 4H bars, exactly as that script's own base-set rows
  trade them (6: "the main signal: each script's buy and sell events, defined in its section"): ``signal_of(ctx, sig,
  tf)`` = ``tradeiq3_rules_<sig>.main_signal(ctx, tf)``, known at each bar's close, on 2.3's volume where the script
  reads volume (RMI, PS, VST, AT: gold tick volume, BTC Binance BTCUSDT; a transfer market its own tick volume).
* THE PROTOCOL (4.2; ``C.signal_exec`` through ``C.exec_of``): a long candidate at every buy event and, on LS rows, a
  short candidate at every sell event, where the row's filter allows that side at the event bar's close; the fill at
  the next M1 open; the stop S2 = 2 x ATR(14) of 4H at the decision bar from the fill (1R); no target; the opposite
  event exits at the next M1 open whatever the filter says (reading 3) and reverses where its own candidate is
  allowed; a same-side event is ignored while a position is open, and after a stop the row is flat until the next
  event of either side (reading 2); LO rows take only longs. A candidate without ATR(14) above 0 opens nothing.
* THE FILTERS (5.3, 5.5; ``tradeiq3_filters.allow``, read at the decision close, never closing a trade):
  - AG-PPST / AG-PMAX / AG-ST: a long only while that script's direction on the same 4H bars is +1, a short only while
    it is -1 (port A's trend / dir where its line exists; before that no side). C3: a second trend line (claim 66);
  - HF200: a long only while the close is above HMA(200) of the close (``tradeiq_ind.hma(close, 200)``), a short only
    below; strict. Ours (C3; 1.4 question 2): it does not use the Hull Suite script (6.9), and it is not a trend line
    in the video's sense, so its rows are not among claim 66's;
  - FS / FR: study 2's dashboard bias (LEAN BULL or better / LEAN BEAR or worse on the 4H chart, its 4H, 1D and 1W
    rows) and study 2's ribbon trend of the last closed 1D bar, unchanged (``tradeiq2_filters.allow``). C7.
* THE EXITS (4.5):
  - XAT (SMB's and PS's entries; C6, "a slow entry with a fast trail"): X0 plus the AlphaTrend line of the same 4H
    bars (``at_line_of`` = ``tradeiq3_rules_at.at_line``: multiplier 1, period 14, the MFI on 2.3's volume) as the
    trailing stop, with XTL's timing: the level at the close of bar b, from b = e + 1 (the decision bar's own level is
    never used), tightens the stop from the next M1 open, and a used level at or beyond the bid (a long) or the ask (a
    short) at that open is a market exit there. A level at or on the wrong side of its own bar's close (AT >= close
    for a long, AT <= close for a short) is not used (4.5's reading; ``C.xat_levels``); those bars are counted
    (``wrong_side_bars``, 4.6) through ``C.score_inputs``;
  - XM2 (ST and the six, LS; C7): X0 plus study 2's Heikin Ashi M2 overlay on the row's own 4H bars (``m2_of`` =
    ``C.m2_overlay``: ``tradeiq2_rules_ha.overlay_arrays(ctx, "4H", "M2")``): at an INDECISION candle right after 2 or
    more STRONG candles of a streak of the position's colour, the stop rises to the tighter of break-even (the fill)
    and that bar's low (a long; a short: its high), through the tightening rule.

The series (3.5): what a row reads, and who registers it
--------------------------------------------------------
``C.reads_of(v)``: ATR(14) of 4H (the S2 stop and R14); the signal script's series (``params['series']``, its 3.5 row:
"ST (10, 3)", "PPST", "RMI", "PS labels", "PMAX", "SMB", "VST" or "AT", with the row's volume source where the series
reads volume); the filter's (``tradeiq3_filters.series_of``: AG-PPST "PPST", AG-PMAX "PMAX", AG-ST "ST (10, 3)" on 4H;
HF200 "HMA(200)" on 4H, W 212; FS "study 2's dashboard" on 4H, W = F; FR "study 2's ribbon" on 1D, W 76); and the
exit's second series (XAT "AT" on 4H, W 17, with the row's volume; XM2 "study 2's Heikin Ashi" on 4H, W 7). This module
owns no series: ``tradeiq3_rules_common`` registers 3.5's table with the computes of ATR(14), ST, PPST, PMAX, AT, HMA,
the ribbon, Heikin Ashi and the dashboard, and each script module attaches its own when imported; ``build`` and
``warm`` import the signal script's module (``script_module``), and the driver imports all eight.

What is known when (no look-ahead)
----------------------------------
Every array of bar t that ``build`` hands ``C.signal_exec`` is final at t's close: the script's events (each script
module's own causality, 7.5 item 2), ATR(14) of bars 0 .. t, the filter's masks (the AG directions and HMA(200) of
bars 0 .. t; FR the last 1D bar closed by t's close; FS reading 17 of ``tradeiq3_rules_common``: at gold's
week-closing bars, and after a short or missing Friday, the dashboard takes the trading schedule as known), AlphaTrend's
line of bars 0 .. t and its comparison with t's close, and the M2 overlay (Heikin Ashi of bars 0 .. t). The harness acts
on exits and tightenings from bar e + 1 and fills every decision at the next M1 open. The tests check every rule kind
with ``C.assert_causal`` on synthetic markets (the FS rows with ``skip=C.fs_calendar_bars``), and at sampled bars of
the real markets through the memory lock with ``values=False``.

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
-----------------------------------------------------------------------------------
1. The signal of a COMBO row is its script's main rule events exactly as that script's base-set rows trade them
   (``main_signal`` of its module, on 2.3's volume "auto"): the same port, inputs and volume, so a COMBO row and its
   script's row with the same side differ only in the token compared (the filter or the exit), as 7.12 pairs them.
2. Row order: the table's (the AG rows in its order, PMAX with AG-PPST, PPST with AG-PMAX, ST with AG-PMAX, PMAX with
   AG-ST; HF200 in 1.1's script order; XAT, SMB then PS; FS / FR, the six in 1.1's order, FS before FR; XM2, ST then the
   six), LS before LO.
3. XAT's line is the AT module's ``at_line`` (port A, the MFI branch on the row's volume "auto": BTC's Binance volume,
   a transfer market's tick volume), the line the AT rows' XTL and XAX read; its first 14 bars are NaN (no level, not
   counted) and it can sit at 0.0 while the start is in down mode (a long's level 0.0 is looser than S2 and changes
   nothing; for a short it is on the wrong side and counted).
4. XM2 is ``C.m2_overlay`` exactly (study 2's M2, its reading 1: a position reacts to INDECISION after STRONG candles of
   its own colour), handed to ``C.signal_exec`` as its ``m2`` input from this module's cache (``m2_of``), so that a
   hand-made overlay can be put in for the tests (``use_m2``); on the driver's markets the two are the same arrays.
5. ``signal_of``, ``at_line_of`` and ``m2_of`` cache their arrays in the context under this module's key;
   ``use_signal``, ``use_at_line`` and ``use_m2`` put hand-made arrays there (tests and diagnostics only; refused once
   computed).
6. ``build`` builds only the rows of ``variants`` (looked up by id, the canonical row's settings used) and their
   transfer copies (7.10: ``C.transfer_variant`` of a gold or BTC row, found by its ``from_id``); anything else raises.
7. 7.12's pairs (``pairs``): each AG row against its signal script's row with F0 and with K (its video filter, 6.1-6.8:
   ST, PPST, PS, VST, AT E200; RMI, SMB ADX20; PMAX D50), the same side, X0, S2; each HF200 row against the same two
   and against E200. Where K is E200 (ST, PPST, PS, VST, AT) the K pair and the E200 pair are one pair, listed once with
   both comparisons named, so that no pair counts twice in a word of 7.12. Each XAT row against its script's X0 row
   (F0, same side); each FS or FR row against its script's F0 row and each XM2 row against its script's X0 row, which
   is the same base-set row (F0, X0, S2) of that side. 89 pairs per symbol.
8. Claim 66's sets (8.2; ``claim66_pairs``): the two-trend-line rows are the 8 AG rows and the 16 base-set 4H STH rows
   of the eight scripts (ST, PPST, RMI, PS, PMAX, SMB, VST and AT: "the base set's 4H STH rows", every script's base
   set, VST's and AT's included; a claim bears on no selection), LS and LO: 24 rows. (a) pairs each with its signal
   script's F0 row of the same side (24 pairs); (b) with that script's E200, ADX20 and D50 rows of the same side (72
   pairs).
9. Claim 66's grading (``claim66_grade``): the PF is 8.1's ``pf_r`` (gross R won / gross R lost) at x1.0 on the window.
   (a) holds when PF(two-trend-line row) <= PF(its F0 row) for more than half of the 24 rows; (b) holds when the
   other-family row's PF is strictly higher in more than half of the 72 pairs. Both are counts of the M class (8.1:
   "most" of any other set is more than half), counted over every row or pair of the set: one whose PF does not exist
   (no trade with a finite R, ``pf_r`` NaN) counts as not holding, and their number is reported. An infinite PF (no
   losing trade) is compared as a number. Graded on ``cw``; ``e1`` (after both freezes) is information (8.1).
10. "Not a clean test" on ``e1`` (7.6; ``not_clean_e1``): the AG-ST rows (7.6 names them) and, by 7.6's rule ("the
    rows whose signal or filter was scored there before"; 11, item 1: Supertrend's H4 direction), the COMBO rows that
    trade ST's 4H signal (ST with AG-PMAX, with HF200 and with XM2). It is a label beside the words and changes no
    verdict.
11. The C7 rows get verdict words only on ``e0`` and the forward windows, as information (6.10: "After both freezes
    they are given the verdict words on e0 and on the forward windows only"; ``word_windows``); the other rows on
    every exam window of their symbol.

The claims and pairs (7.12, 8.2; the extras the driver looks up by name)
-----------------------------------------------------------------------
* ``pairs(symbol)``: 7.12's combination pairs (reading 7), as (the COMBO row, the row it is paired with, what is
  compared). Every paired row is a base-set row of its script's module.
* ``claim66_pairs(symbol)``: (part, the two-trend-line row, the row it is paired with), reading 8;
  ``claim66_grade(symbol, window, pf, start, end)`` grades parts (a) and (b) from a mapping row id -> PF (the driver
  can hand it ``pf_r`` of its results); ``claim66(ev)`` executes every row of the pairs itself through each row's
  module (``build``), the shim's ``run_exec3`` and ``metrics3`` (the same run as the results' row), and grades them.
  ``ev`` provides ``ev.symbols`` (the markets graded: gold and BTC), ``ev.context(symbol)`` (the shim's ``Context3``
  from the data start) and optionally ``ev.windows`` (default ``("cw",)``; ``e1`` after both freezes, information)
  and ``ev.span(window, symbol)`` (default ``tradeiq3_market.window_span3``), as the other rule modules' extras read
  it. A row's keys are ``CLAIM_KEYS`` (claim, part, symbol, window, rows, test, class, holds: True / False, verdict,
  note, start and end of the window) and the figures ``held``, ``pairs``, ``untestable`` and ``information``. It is
  computed with the exam, after both freezes (3.4); before them it runs only on synthetic markets (the tests).
* No other claim of 8.2 names a COMBO row: claims 67 and 68 read the scripts' own rows.
"""

from __future__ import annotations

import importlib
import math
from typing import Dict, List, Mapping, Sequence, Tuple

import numpy as np

from . import tradeiq2_market as M
from . import tradeiq3_rules_common as C

__all__ = ["MODULE", "KEY", "FAMILY", "TF", "SIDES", "STOP", "THE_SIX", "AG_ROWS", "AG_OF", "HF200_SCRIPTS",
           "XAT_SCRIPTS", "C7_SCRIPTS", "C7_FILTERS", "XM2_SCRIPTS", "XM2_SIDES", "GROUPS", "COMBINATION",
           "NOTES", "SIGNAL_WORDS", "COMBINATION_WORDS", "TWO_LINE_OTHERS", "CLAIM_KEYS", "CLAIM_WINDOWS",
           "CLAIM66", "C7_WORD_WINDOWS",
           "variants", "row_of", "build", "describe", "warm", "plan_counts", "group_of", "signal_words",
           "script_module", "signal_of", "at_line_of", "m2_of", "use_signal", "use_at_line", "use_m2",
           "signal_params", "AT_LINE_PARAMS", "M2_PARAMS", "not_clean_e1", "word_windows",
           "pairs", "claim66_rows", "claim66_pairs", "claim66_grade", "claim66"]

MODULE = "tradeiq3_rules_combo"              # the Context cache's module key
KEY = "combo"                                # 1.1: the driver's modules are the eight keys and combo
FAMILY = C.COMBO                             # 7.1: COMBO
TF = "4H"                                    # 6.10's table: every COMBO row is on 4H
SIDES = C.SIDES                              # LS, LO
STOP = "S2"                                  # 6.10's table: every COMBO row has the stop S2
THE_SIX = ("ppst", "rmi", "ps", "pmax", "smb", "vst")      # 1.1: "The six are PPST, RMI, PS, PMAX, SMB and VST"
# 6.10: "PMAX with AG-PPST; PPST with AG-PMAX; ST with AG-PMAX; PMAX with AG-ST" (signal, filter), in its order
AG_ROWS: Tuple[Tuple[str, str], ...] = (("pmax", "AG-PPST"), ("ppst", "AG-PMAX"), ("st", "AG-PMAX"),
                                        ("pmax", "AG-ST"))
AG_OF = {"AG-PPST": "ppst", "AG-PMAX": "pmax", "AG-ST": "st"}     # 5.3: the script whose direction each one reads
HF200_SCRIPTS = C.SCRIPTS                    # 6.10: "every script with HF200 (ST, PPST, RMI, PS, PMAX, SMB, VST, AT)"
XAT_SCRIPTS = ("smb", "ps")                  # 6.10: "SMB and PS with the AlphaTrend trail"
C7_SCRIPTS = THE_SIX                         # 6.10: "the six with FS and with FR"
C7_FILTERS = ("FS", "FR")
XM2_SCRIPTS = ("st",) + THE_SIX              # 6.10: "ST and the six with XM2"
XM2_SIDES = ("LS",)                          # 6.10's table: the XM2 rows are LS only
C7_WORD_WINDOWS = ("e0", "fwd", "fwd-1", "fwd-2")   # 6.10 C7: words "on e0 and on the forward windows only"

# 6.10's table, row by row: (group, combination, what, rows per symbol, status)
GROUPS: Tuple[Tuple[str, str, str, int, str], ...] = (
    ("AG", "C3", "two trend lines: PMAX with AG-PPST; PPST with AG-PMAX; ST with AG-PMAX; PMAX with AG-ST", 8,
     "eligible"),
    ("HF200", "C3", "every script with HF200 (ST, PPST, RMI, PS, PMAX, SMB, VST, AT)", 16,
     "eligible; VST's two are VST information"),
    ("XAT", "C6", "SMB and PS with the AlphaTrend trail", 4, "eligible"),
    ("FS/FR", "C7", "the six with FS and with FR", 24, "not eligible (C7)"),
    ("XM2", "C7", "ST and the six with XM2", 7, "not eligible (C7)"),
)
COMBINATION = {"AG": "C3", "HF200": "C3", "XAT": "C6", "FS/FR": "C7", "XM2": "C7"}       # 6.10's first table
NOTES = {"AG": "C3: a second trend line (claim 66)", "HF200": "C3: the Hull average HF200 as a filter (ours)",
         "XAT": "C6: the AlphaTrend line as the trail", "FS/FR": "C7: study 2's tools as partners, not clean",
         "XM2": "C7: study 2's tools as partners, not clean"}


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _check_signal(signal: str) -> str:
    if signal not in C.SCRIPTS:
        raise ValueError(f"{signal!r}: a COMBO row trades one of the eight scripts' signals ({', '.join(C.SCRIPTS)}; "
                         "PREREG 1.1)")
    return signal


def _check_tf(tf: str) -> str:
    if tf not in C.TFS:
        raise ValueError(f"{tf}: one of {', '.join(C.TFS)} (PREREG 5.1)")
    return tf


# ───────────────────────────── the rows (6.10) ─────────────────────────────

def _row(symbol: str, signal: str, side: str, filt: str, exit: str, group: str) -> M.Variant:
    return C.variant(symbol, TF, KEY, C.MAIN_RULE[signal], side, filt, exit, STOP, signal=signal,
                     note=NOTES[group], combination=COMBINATION[group])


def variants(symbol: str) -> List[M.Variant]:
    """
    EXACTLY the COMBO rows of PREREG 6.10 for ``symbol`` (the module docstring's table, in its order; reading 2): on
    gold and BTC 59 rows (26 eligible, 2 VST information, 31 not eligible); none on a claim market (6.11: ST and the
    six only) or a transfer market (7.10 moves the frozen champions there with ``C.transfer_variant``). Raises for a
    symbol that is not the study's.
    """
    if symbol not in C.ALL_SYMBOLS:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(C.ALL_SYMBOLS)}; PREREG 2.1)")
    if symbol not in C.SYMBOLS:
        return []
    out: List[M.Variant] = []
    for sig, filt in AG_ROWS:                                         # C3: two trend lines, 8
        out += [_row(symbol, sig, side, filt, "X0", "AG") for side in SIDES]
    for sig in HF200_SCRIPTS:                                         # C3: the Hull average, 16
        out += [_row(symbol, sig, side, "HF200", "X0", "HF200") for side in SIDES]
    for sig in XAT_SCRIPTS:                                           # C6: the AlphaTrend trail, 4
        out += [_row(symbol, sig, side, "F0", "XAT", "XAT") for side in SIDES]
    for sig in C7_SCRIPTS:                                            # C7: FS and FR, 24
        for filt in C7_FILTERS:
            out += [_row(symbol, sig, side, filt, "X0", "FS/FR") for side in SIDES]
    for sig in XM2_SCRIPTS:                                           # C7: XM2, 7
        out += [_row(symbol, sig, side, "F0", "XM2", "XM2") for side in XM2_SIDES]
    return out


_CANON: Dict[str, Dict[str, M.Variant]] = {}


def _canonical(symbol: str) -> Dict[str, M.Variant]:
    if symbol not in _CANON:
        vs = variants(symbol)
        table = {v.id: v for v in vs}
        if len(table) != len(vs):
            raise AssertionError("duplicate ids in the COMBO grid")
        _CANON[symbol] = table
    return _CANON[symbol]


def row_of(variant: M.Variant) -> M.Variant:
    """
    The canonical row of ``variant``: the row of ``variants(symbol)`` with its id (its settings, not the caller's), or
    for a transfer row (7.10) ``C.transfer_variant`` of the gold or BTC row its ``params['from_id']`` names. Raises
    ValueError for anything that is not a COMBO row of PREREG 6.10 (reading 6).
    """
    if not isinstance(variant, M.Variant):
        raise TypeError("a tradeiq2_market.Variant (tradeiq3_rules_combo.variants)")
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
        if tv is None or tv.id != variant.id or (tv.tf, tv.family, tv.script) != (variant.tf, variant.family,
                                                                                  variant.script):
            raise ValueError(f"{variant.id}: not a transfer copy of a COMBO row of PREREG 6.10 (from_id {src!r})")
        return tv
    v = _canonical(variant.symbol).get(variant.id) if variant.symbol in C.SYMBOLS else None
    if v is None or (v.tf, v.family, v.script) != (variant.tf, variant.family, variant.script):
        raise ValueError(f"{variant.id}: not a COMBO row of PREREG 6.10 (tradeiq3_rules_combo.variants)")
    return v


def plan_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """The rows ``variants(symbol)`` gives per (family, status), for the grid's check (6.12): gold and BTC {(COMBO,
    eligible): 26, (COMBO, VST information): 2, (COMBO, not eligible): 31}; {} on the claim and transfer markets."""
    return C.plan_counts(variants(symbol))


def group_of(variant: M.Variant) -> str:
    """The row's group of 6.10's table (``GROUPS``): AG, HF200, XAT, FS/FR or XM2."""
    p = row_of(variant).params
    if p["filter"] in AG_OF:
        return "AG"
    if p["filter"] == "HF200":
        return "HF200"
    if p["exit"] == "XAT":
        return "XAT"
    if p["exit"] == "XM2":
        return "XM2"
    return "FS/FR"


def not_clean_e1(variant: M.Variant) -> bool:
    """7.6's label "not a clean test" on ``e1`` for a COMBO row (reading 10): the AG-ST rows (7.6 names them) and the
    rows that trade ST's 4H signal (its H4 direction was scored there before, 11 item 1). A label beside the words;
    it changes no verdict."""
    p = row_of(variant).params
    return p["filter"] == "AG-ST" or p["signal"] == "st"


def word_windows(variant: M.Variant, symbol_windows: Sequence[str]) -> Tuple[str, ...]:
    """The exam windows of ``symbol_windows`` on which the row gets verdict words (reading 11): the C7 rows only
    ``e0`` and the forward windows, as information (6.10); every other row all of them (7.6, 7.7)."""
    v = row_of(variant)
    if v.params["combination"] == "C7":
        return tuple(w for w in symbol_windows if w in C7_WORD_WINDOWS)
    return tuple(symbol_windows)


# ───────────────────────────── what the rows read, cached in the Context ─────────────────────────────

def script_module(signal: str):
    """The rule module of a script (``tradeiq3_rules_<key>``), imported when first asked: its ``main_signal`` is a
    COMBO row's signal, and importing it attaches its series to the warm-up registry (3.5)."""
    return importlib.import_module(f"{__package__}.tradeiq3_rules_{_check_signal(signal)}")


def signal_params(signal: str) -> Dict[str, str]:
    """The cache key of a script's signal in the Context (with ``MODULE`` and the timeframe): reading 5."""
    return {"series": "signal", "signal": _check_signal(signal), "volume": "auto"}


AT_LINE_PARAMS: Dict[str, str] = {"series": "AT line", "volume": "auto"}    # reading 3; the cache key of XAT's line
M2_PARAMS: Dict[str, str] = {"series": "XM2", "overlay": "M2"}              # reading 4; the cache key of XM2's overlay


def _events(buy, sell, n: int, what: str) -> Tuple[np.ndarray, np.ndarray]:
    out = []
    for name, x in (("buy", buy), ("sell", sell)):
        a = np.asarray(x)
        if a.shape != (n,):
            raise ValueError(f"{what} {name}: shape {a.shape}, the bars {n}")
        if a.dtype.kind != "b" and (a.dtype.kind not in "iu" or not np.isin(a, (0, 1)).all()):
            raise ValueError(f"{what} {name}: True / False per bar")
        out.append(_ro(np.array(a, dtype=bool)))
    if (out[0] & out[1]).any():
        raise ValueError(f"{what}: a buy and a sell event on bar {int(np.flatnonzero(out[0] & out[1])[0])}")
    return out[0], out[1]


def signal_of(ctx: M.Context, signal: str, tf: str = TF) -> Tuple[np.ndarray, np.ndarray]:
    """
    (buy, sell) per bar of ``ctx.bars(tf)``: the main rule events of script ``signal`` (one of 1.1's keys), each known
    at its bar's close, from its rule module's ``main_signal(ctx, tf)`` (6: the main signal; reading 1), read-only
    copies, cached under (MODULE, tf, ``signal_params(signal)``).
    """
    _check_tf(tf)

    def make():
        mod = script_module(signal)
        try:
            fn = mod.main_signal
        except AttributeError:
            raise AttributeError(f"tradeiq3_rules_{signal} has no main_signal(ctx, tf): the COMBO rows that trade "
                                 f"{signal}'s signal need it (PREREG 6.10)") from None
        buy, sell = fn(ctx, tf)
        return _events(buy, sell, len(ctx.bars(tf)), f"{signal}'s main signal")
    return ctx.get(MODULE, tf, signal_params(signal), make)


def at_line_of(ctx: M.Context, tf: str = TF) -> np.ndarray:
    """XAT's level per bar of ``ctx.bars(tf)`` (4.5; reading 3): AlphaTrend's line, the AT module's ``at_line(ctx,
    tf)`` (port A, the MFI on 2.3's volume), a read-only float copy, cached under (MODULE, tf, ``AT_LINE_PARAMS``)."""
    _check_tf(tf)

    def make():
        line = np.array(script_module("at").at_line(ctx, tf), dtype=np.float64)
        if line.shape != (len(ctx.bars(tf)),):
            raise ValueError(f"AlphaTrend's line: shape {line.shape}, the bars {len(ctx.bars(tf))}")
        if np.isinf(line).any():
            raise ValueError("AlphaTrend's line must be finite or NaN")
        return _ro(line)
    return ctx.get(MODULE, tf, AT_LINE_PARAMS, make)


def m2_of(ctx: M.Context, tf: str = TF) -> Dict[str, np.ndarray]:
    """XM2's arrays per bar of ``ctx.bars(tf)`` (4.5; reading 4): ``C.m2_overlay(ctx, tf)`` (study 2's M2:
    ``tighten_long``, ``tighten_short``, ``tighten_be``), cached under (MODULE, tf, ``M2_PARAMS``)."""
    _check_tf(tf)
    return ctx.get(MODULE, tf, M2_PARAMS, lambda: {k: _ro(x) for k, x in C.m2_overlay(ctx, tf).items()})


def _use(ctx: M.Context, tf: str, params: Mapping[str, str], value, what: str):
    if ctx.get(MODULE, tf, params, lambda: value) is not value:
        raise ValueError(f"the {tf} {what} of this context is already computed (use a fresh context)")
    return value


def use_signal(ctx: M.Context, signal: str, buy, sell, tf: str = TF) -> Tuple[np.ndarray, np.ndarray]:
    """Put hand-made events in the context's cache as script ``signal``'s main signal on ``tf`` (tests and diagnostics
    only; reading 5). Refuses when it is already there."""
    _check_tf(tf)
    ev = _events(buy, sell, len(ctx.bars(tf)), f"{signal}'s events")
    return _use(ctx, tf, signal_params(signal), ev, f"{signal} signal")


def use_at_line(ctx: M.Context, line, tf: str = TF) -> np.ndarray:
    """Put a hand-made AlphaTrend line in the context's cache as XAT's level on ``tf`` (tests only; reading 5)."""
    _check_tf(tf)
    a = np.array(line, dtype=np.float64)
    if a.shape != (len(ctx.bars(tf)),) or np.isinf(a).any():
        raise ValueError("an AlphaTrend line: one finite or NaN level per bar")
    return _use(ctx, tf, AT_LINE_PARAMS, _ro(a), "AlphaTrend line")


def use_m2(ctx: M.Context, tighten_long, tighten_short, tighten_be, tf: str = TF) -> Dict[str, np.ndarray]:
    """Put a hand-made M2 overlay in the context's cache as XM2's arrays on ``tf`` (tests only; reading 5)."""
    _check_tf(tf)
    n = len(ctx.bars(tf))
    ov = {"tighten_long": _ro(np.array(tighten_long, np.float64)),
          "tighten_short": _ro(np.array(tighten_short, np.float64)), "tighten_be": _ro(np.array(tighten_be, bool))}
    if any(x.shape != (n,) for x in ov.values()):
        raise ValueError("an M2 overlay: one value per bar")
    return _use(ctx, tf, M2_PARAMS, ov, "M2 overlay")


# ───────────────────────────── build, warm, words ─────────────────────────────

def build(variant: M.Variant, ctx: M.Context) -> C.SignalExec:
    """
    The EVENTS Exec of one row of ``variants`` (or its transfer copy, ``row_of``): its signal script's events
    (``signal_of``) under the video's protocol with the row's side, filter, exit and stop (``C.exec_of``; the filter is
    ``tradeiq3_filters.allow`` inside it), handing the exit tokens exactly what they read (4.5): XAT AlphaTrend's line
    (``at_line_of``), XM2 study 2's overlay (``m2_of``). The Exec's label is the row's id.
    """
    v = row_of(variant)
    if v.symbol != ctx.symbol:
        raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
    p = v.params
    buy, sell = signal_of(ctx, str(p["signal"]), v.tf)
    kw: Dict[str, object] = {}
    if p["exit"] == "XAT":
        kw["at_line"] = at_line_of(ctx, v.tf)
    elif p["exit"] == "XM2":
        kw["m2"] = m2_of(ctx, v.tf)
    return C.exec_of(ctx, v, buy, sell, **kw)


def warm(ctx: M.Context, variants_: Sequence[M.Variant]) -> None:
    """Compute in the parent, before the driver forks its workers, every array the given rows read: the signal
    script's events (its port, cached by its own module), what ``signal_exec`` reads (``C.warm_row``: ATR(14), the
    filter's masks, XM2's overlay), AlphaTrend's line (XAT) and the M2 overlay (XM2)."""
    for variant in variants_:
        v = row_of(variant)
        if v.symbol != ctx.symbol:
            raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
        signal_of(ctx, str(v.params["signal"]), v.tf)
        C.warm_row(ctx, v)
        if v.params["exit"] == "XAT":
            at_line_of(ctx, v.tf)
        elif v.params["exit"] == "XM2":
            m2_of(ctx, v.tf)


def _volume_words(symbol: str) -> str:
    if symbol == C.BTC:
        return "Binance BTCUSDT spot volume (PREREG 2.3)"
    return "gold's tick volume" if symbol == C.GOLD else "the market's own tick volume"


# each script's main rule events in words (6.1-6.8's "Signal"; {volume}: 2.3's volume of the row's market)
SIGNAL_WORDS: Dict[str, str] = {
    "st": ("Supertrend (10, 3)'s flips (6.1; ATR period 10, Wilder; source hl2; multiplier 3): the lower band hl2 - 3 "
           "x ATR(10) takes the larger of its raw value and the previous bar's final band while the previous close is "
           "above that band, and otherwise its raw value (the upper band is the mirror; this bar's raw band while the "
           "previous one is na); the trend starts at +1, turns down on a close strictly below the previous bar's "
           "final lower band and up on a close strictly above the previous bar's final upper band; a buy event is the "
           "trend turning up, a sell event the trend turning down, and they alternate"),
    "ppst": ("Pivot Point SuperTrend's trend changes (6.2; LonesomeTheBlue; pivot period 2, ATR factor 3, ATR period "
             "10): pivots of 2 bars on each side with strict ties, known on their confirmation bar 2 bars later, move "
             "a centre to (2 x centre + pivot) / 3 (the pivot itself while the centre is na; a bar confirming both, "
             "the high), and the bands centre -/+ 3 x ATR(10) ratchet against the previous close; the trend turns up "
             "on a close above the previous bar's upper band and down on a close below the previous bar's lower band "
             "(the up test first), and a buy or sell event is a change of the trend; they alternate"),
    "rmi": ("RMI Trend Sniper's BUY and SELL events (6.3; TZack88; length 14, levels 66 and 30): on the line x = "
            "(RSI(14) of the close + MFI(14) of hlc3) / 2, the MFI on {volume}, the state turns positive on a bar "
            "where x crosses above 66 (the bar before strictly below 66, this bar strictly above 66 and above 30) "
            "while the EMA(5) of the close rises (seeded with the first close), and negative on any bar where x is "
            "below 30 while the EMA(5) falls; a BUY is the state turning positive, a SELL the state turning negative"),
    "ps": ("Precision Sniper 2.3.0's \"Long\" and \"Short\" chart labels, the \"RE\" re-entry labels included (6.4; "
           "WillyAlgoTrader; the script's full gate and its internal model trade, ported whole): the Auto preset by "
           "chart seconds (4H: Swing, EMAs 13 / 34 / 89, RSI 21, ATR 20, minimum score 6 of 10, stop 2.5 ATR), "
           "evidence model v2, volume on ({volume}), the session VWAP on the calendar UTC day of the bar's open, the "
           "higher-timeframe filter off, grade filter All with Hide C, volatility mode Skip Signals (1.3), one "
           "re-entry per crossover cycle, the market's tick for the plan's rounding, and entries from the data start "
           "(a declared deviation from the script's 2020-01-01, PREREG 1.4 question 8)"),
    "pmax": ("Profit Maximizer's labels (6.5; KivancOzbilgic; ATR 10, Wilder; multiplier 3; EMA(10) of hl2): MAvg = "
             "EMA(10) of hl2 crossing over PMax is a buy event and crossing under it a sell event, which are exactly "
             "the direction's flips (invariant I1): longStop = MAvg - 3 x ATR(10) ratchets up while MAvg is above the "
             "previous final longStop (shortStop the mirror), and the direction, starting at +1, turns down when MAvg "
             "is strictly below the previous longStop and up when it is strictly above the previous shortStop"),
    "smb": ("Smart Money Breakout Signals' breaks (6.6; AlgoAlpha; time horizon 25, break confirmation 'Candle "
            "Close'): swing highs and lows are pivots of 25 bars on each side (strict ties), known 25 bars late; the "
            "last confirmed swing high is the armed level (a newer swing replaces it and re-arms it, the update "
            "before the break test), and a bullish event is the first close strictly above it, after which it is "
            "disarmed; a bearish event is the mirror with the swing lows; BOS and CHoCH alike, so two events of one "
            "side in a row are possible"),
    "vst": ("Volume SuperTrend AI's triangles (6.7; Zeiierman; neighbours 3, data 10, price trend WMA 20, prediction "
            "trend WMA 100, length 10, factor 3, centre WMA): a Supertrend on the centre WMA10(close x volume) / "
            "WMA10(volume), the volume {volume}, with the bands centre -/+ 3 x ATR(10) of ta.supertrend's logic; a "
            "buy triangle is a flip up on a bar whose kNN vote (the 3 nearest of the last 10 line values, "
            "distance-weighted, on the labels WMA20(close) > WMA100(line)) is exactly 1, a sell triangle a flip down "
            "with a vote of exactly 0"),
    "at": ("AlphaTrend's BUY and SELL labels (6.8; KivancOzbilgic; multiplier 1, common period 14, the MFI branch on "
           "{volume}): ATR = the SMA(14) of the true range (na on bar 0); in up mode (MFI(14) of hlc3 at least 50) "
           "the line is the larger of low - ATR and its previous value, in down mode the smaller of high + ATR and "
           "its previous value (0 while that is na); a raw buy is the line crossing over its value two bars back and "
           "a raw sell crossing under it, and a label is a raw cross that the script's barssince filter keeps (its "
           "closed form); labels can repeat a side"),
}
_SHORT = {"st": "Supertrend", "ppst": "Pivot Point SuperTrend", "rmi": "RMI Trend Sniper", "ps": "Precision Sniper",
          "pmax": "Profit Maximizer", "smb": "Smart Money Breakout Signals", "vst": "Volume SuperTrend AI",
          "at": "AlphaTrend"}
COMBINATION_WORDS: Dict[str, str] = {
    "AG": ("C3, two trend lines (claim 66): {script}'s signal with {other}'s direction on the same 4H bars as its "
           "filter, a second trend line; a COMBO row (7.1), counted as {script} for the finalists (7.4)"),
    "HF200": ("C3, the Hull average as a filter: {script}'s signal with the side of the 200-bar Hull average (ours; "
              "study 1's tradeiq_ind.hma, nothing of the Hull Suite script, 6.9), another 200-bar average like E200 "
              "and not one of claim 66's trend lines; a COMBO row (7.1), counted as {script} for the finalists (7.4)"),
    "XAT": ("C6, a slow entry with a fast trail: {script}'s entries trailed by AlphaTrend's line (multiplier 1, period "
            "14, the MFI on {volume}) of the same 4H bars; a COMBO row (7.1), counted as {script} for the finalists "
            "(7.4)"),
    "FS/FR": ("C7, study 2's tools as partners: {script}'s signal with study 2's {tool}; not a clean test (C7's "
              "partners were picked knowing results on e1 and e2): scored on d, v and dv and never selected, and "
              "after both freezes given the verdict words on e0 and on the forward windows only, as information "
              "(6.10)"),
    "XM2": ("C7, study 2's tools as partners: {script}'s signal managed by study 2's Heikin Ashi M2 overlay; not a "
            "clean test (C7's partners were picked knowing results on e1 and e2): scored on d, v and dv and never "
            "selected, and after both freezes given the verdict words on e0 and on the forward windows only, as "
            "information (6.10)"),
}
_TOOL = {"FS": "Market Structure Dashboard bias (FS)", "FR": "Trend Target Ribbon trend (FR)"}


def signal_words(variant: M.Variant) -> str:
    """The row's events in words (the signal part of ``describe``): its signal script's main rule events."""
    v = row_of(variant)
    return SIGNAL_WORDS[str(v.params["signal"])].format(volume=_volume_words(v.symbol))


def describe(variant: M.Variant) -> str:
    """The row in words (FINALISTS.md): ``C.describe_row`` with the signal script's events in words, then the
    combination of 6.10 it belongs to and its status (7.2)."""
    v = row_of(variant)
    p = v.params
    g = group_of(v)
    sig = str(p["signal"])
    other = _SHORT[AG_OF[p["filter"]]] if g == "AG" else ""
    comb = COMBINATION_WORDS[g].format(script=_SHORT[sig], other=other, volume=_volume_words(v.symbol),
                                       tool=_TOOL.get(str(p["filter"]), ""))
    status = str(p["status"])
    st = C.words("status", status)
    if status == "VST information":
        st += ("; it trades VST's signal (CC BY-NC-SA 4.0: research and information only, PREREG 1.4 question 5), so "
               "it is ranked with VST's rows for the VST information champion and never takes COMBO's champion slot "
               "(6.10)")
    return f"{C.describe_row(v, signal_words(v))}. Combination: {comb}. Status: {st}"


# ───────────────────────────── 7.12's pairs ─────────────────────────────

def _base_id(symbol: str, signal: str, side: str, filt: str = "F0") -> str:
    """A base-set row of the signal script on 4H (6: main rule x X0 x S2 x CF)."""
    return C.make_id(symbol, TF, C.FAMILY_OF[signal], C.MAIN_RULE[signal], side, filt, "X0", STOP)


def _base_ids(symbol: str) -> set:
    return {v.id for k in C.SCRIPTS for v in C.base_set(symbol, k) if v.tf == TF}


def pairs(symbol: str) -> List[Tuple[str, str, str]]:
    """
    7.12's pairs of the combinations against the scripts alone on a symbol (reading 7), as (the COMBO row, the row it
    is paired with, what is compared): each AG or HF200 row against its signal script's 4H row with F0 and with K (its
    video filter) of the same side, each HF200 row also against the row with E200 (one pair where K is E200); each XAT
    row against its script's X0 row; each C7 row against its script's F0 row (FS, FR) or X0 row (XM2). Gold and BTC:
    89 pairs each; none elsewhere. Every paired row is a base-set row of its script.
    """
    if symbol not in C.SYMBOLS:
        return []
    out: List[Tuple[str, str, str]] = []
    for v in variants(symbol):
        p = v.params
        sig, side, filt, g = str(p["signal"]), str(p["side"]), str(p["filter"]), group_of(v)
        k = C.VIDEO_FILTER[sig]
        f0 = _base_id(symbol, sig, side)
        if g in ("AG", "HF200"):
            out.append((v.id, f0, f"{filt} against no filter (F0): {_SHORT[sig]} alone (7.12)"))
            if g == "HF200" and k == "E200":
                out.append((v.id, _base_id(symbol, sig, side, k),
                            "HF200 against E200: the script's video filter K and another 200-bar average (C3; 7.12)"))
            else:
                out.append((v.id, _base_id(symbol, sig, side, k),
                            f"{filt} against the script's video filter K = {k} (7.12)"))
                if g == "HF200":
                    out.append((v.id, _base_id(symbol, sig, side, "E200"),
                                "HF200 against E200: another 200-bar average (C3; 7.12)"))
        elif g == "XAT":
            out.append((v.id, f0, "XAT against X0: AlphaTrend's trail against the video's exit (C6; 7.12)"))
        elif g == "FS/FR":
            out.append((v.id, f0, f"{filt} against no filter (F0): a C7 partner against the script alone (7.12)"))
        else:
            out.append((v.id, f0, "XM2 against X0: study 2's M2 overlay against the video's exit (C7; 7.12)"))
    base = _base_ids(symbol)
    if not all(b in base for _, b, _ in out):
        raise AssertionError("7.12's COMBO pairs are base-set rows of their scripts")
    return out


# ───────────────────────────── the claim (8.2: claim 66) ─────────────────────────────

CLAIM_KEYS = ("claim", "part", "symbol", "window", "rows", "test", "class", "holds", "verdict", "note", "start",
              "end")
CLAIM_WINDOWS = ("cw", "e1")          # 8.1: the claims on cw; after both freezes the same table on e1, information
TWO_LINE_OTHERS = ("E200", "ADX20", "D50")   # 8.2 claim 66: "its E200, ADX20 and D50 rows of the same side"
# 8.2 claim 66: "Pair one script with one filter from another family; a second trend line adds nothing"
CLAIM66 = {
    "tf": TF, "sides": SIDES, "share": 0.5,
    "a": ("\"adds nothing\": a two-trend-line row's PF is at most its F0 row's PF, for more than half of the "
          "two-trend-line rows"),
    "b": ("\"another family is better\": over every pair of a two-trend-line row with one of the same script's E200, "
          "ADX20 and D50 rows, the other-family row has the higher PF in more than half of the pairs"),
}


def claim66_rows(symbol: str) -> List[str]:
    """Claim 66's two-trend-line rows on gold or BTC (8.2; reading 8): the AG rows and the base set's 4H STH rows of
    every script, LS and LO (8 + 16 = 24). None on another market (8.2: G, B)."""
    if symbol not in C.SYMBOLS:
        return []
    ag = [v.id for v in variants(symbol) if v.params["filter"] in AG_OF]
    sth = [_base_id(symbol, k, side, "STH") for k in C.SCRIPTS for side in SIDES]
    return ag + sth


def claim66_pairs(symbol: str) -> List[Tuple[str, str, str]]:
    """
    Claim 66's pairs on gold or BTC (8.2; reading 8): (part, the two-trend-line row, the row it is paired with). Part
    "a": each two-trend-line row with its signal script's F0 row of the same side (24 pairs); part "b": with that
    script's E200, ADX20 and D50 rows of the same side (72 pairs). None on another market.
    """
    out: List[Tuple[str, str, str]] = []
    for vid in claim66_rows(symbol):
        r = C.parse_id(vid)
        sig = str(_signal_of_id(vid))
        out.append(("a", vid, _base_id(symbol, sig, r.side)))
        out += [("b", vid, _base_id(symbol, sig, r.side, f)) for f in TWO_LINE_OTHERS]
    return out


_KEY_OF = {fam: k for k, fam in C.FAMILY_OF.items()}          # 7.1: a script's family token -> its module key


def _signal_of_id(vid: str) -> str:
    """The signal script of a row id: a COMBO row's ``params['signal']``, a script row's own key."""
    r = C.parse_id(vid)
    if r.family == FAMILY:
        return str(_canonical(r.symbol)[vid].params["signal"])
    return _KEY_OF[r.family]


def claim66_grade(symbol: str, window: str, pf: Mapping[str, float], start: str = "", end: str = ""
                  ) -> List[Dict[str, object]]:
    """
    Claim 66's two parts on one market and window (reading 9), from ``pf``: row id -> PF (8.1's ``pf_r`` at x1.0 on the
    window) for every row of ``claim66_pairs(symbol)``. (a) holds when PF(two-trend-line row) <= PF(its F0 row) for
    more than half of the two-trend-line rows; (b) when the other-family row's PF is strictly higher in more than half
    of the pairs. A pair whose PF does not exist (NaN) counts as not holding (their number is reported); an infinite PF
    compares as a number. Graded on ``cw``; ``e1`` is information (8.1).
    """
    prs = claim66_pairs(symbol)
    missing = sorted({x for _, a, b in prs for x in (a, b) if x not in pf})
    if missing:
        raise KeyError(f"claim 66 on {symbol} {window}: no PF for {', '.join(missing[:3])}"
                       f"{' ...' if len(missing) > 3 else ''}")
    info = window != "cw"
    out: List[Dict[str, object]] = []
    for part, name, what in (("a", "adds nothing", "two-trend-line rows"), ("b", "another family is better",
                                                                            "pairs")):
        rows = [(a, b) for p, a, b in prs if p == part]
        held = untestable = 0
        for a, b in rows:
            pa, pb = float(pf[a]), float(pf[b])
            if math.isnan(pa) or math.isnan(pb):
                untestable += 1
                continue
            held += bool(pa <= pb) if part == "a" else bool(pb > pa)
        n = len(rows)
        holds = held > CLAIM66["share"] * n
        note = "information (8.1: the claims on e1)" if info else "graded (8.1)"
        note += f"; {held} of {n} {what} hold"
        if untestable:
            note += f"; {untestable} cannot be compared (a PF that does not exist) and count as not holding"
        out.append({"claim": 66, "part": f"({part}) {name}", "symbol": symbol, "window": window,
                    "rows": "; ".join(f"{a} against {b}" for a, b in rows), "test": CLAIM66[part], "class": "M",
                    "holds": bool(holds), "verdict": "holds" if holds else "does not hold", "note": note,
                    "start": str(start), "end": str(end), "held": int(held), "pairs": int(n),
                    "untestable": int(untestable), "information": info})
    return out


def _span(ev, window: str, symbol: str) -> Tuple[str, str]:
    fn = getattr(ev, "span", None)
    if callable(fn):
        return tuple(fn(window, symbol))
    from . import tradeiq3_market as S
    return S.window_span3(window, symbol)


def _windows(ev) -> Tuple[str, ...]:
    w = getattr(ev, "windows", None)
    out = ((w,) if isinstance(w, str) else tuple(w)) if w else ("cw",)
    bad = [x for x in out if x not in CLAIM_WINDOWS]
    if bad:
        raise ValueError(f"claim 66 is graded on cw, and after both freezes shown on e1 (PREREG 8.1); not {bad}")
    return out


def _row_build(vid: str):
    """(the build function, the row) of a claim-66 row id: this module's for a COMBO row, its script module's for a
    base-set row (built by that module as the driver builds it)."""
    r = C.parse_id(vid)
    if r.family == FAMILY:
        return build, _canonical(r.symbol)[vid]
    key = _signal_of_id(vid)
    return script_module(key).build, C.variant(r.symbol, r.tf, key, r.rule, r.side, r.filter, r.exit, r.stop)


def claim66(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-66 extra (8.2 claim 66: "Pair one script with one filter from another family; a second trend
    line adds nothing"): per market of ``ev.symbols`` (gold, BTC) and window of ``ev.windows`` (``cw`` graded; ``e1``
    information, after both freezes), every row of ``claim66_pairs`` executed at x1.0 on the window through its own
    module's ``build``, the shim's ``run_exec3`` and ``metrics3``'s ``pf_r`` (the same run as the results' row), then
    graded by ``claim66_grade`` (reading 9).
    """
    from . import tradeiq3_market as S
    out: List[Dict[str, object]] = []
    windows = _windows(ev)
    for s in [x for x in getattr(ev, "symbols", C.SYMBOLS) if x in C.SYMBOLS]:
        ctx = ev.context(s)
        ids = sorted({x for _, a, b in claim66_pairs(s) for x in (a, b)})
        for w in windows:
            a, z = _span(ev, w, s)
            pf: Dict[str, float] = {}
            for vid in ids:
                make, v = _row_build(vid)
                pf[vid] = float(S.metrics3(S.run_exec3(ctx.mk, make(v, ctx), a, z, 1.0))["pf_r"])
            out += claim66_grade(s, w, pf, a, z)
    return out
