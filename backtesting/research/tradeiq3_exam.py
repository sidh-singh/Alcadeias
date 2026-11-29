"""
TradeIQ video 3 (the Supertrend family) on gold and BTC (study 4): the exam, its base rate, its look-ahead rechecks and
the forward re-scores (PREREG 3.1, 3.5-3.7, 4.3, 7.5 item 2, 7.6-7.8).

    python -B -m backtesting.research.tradeiq3_exam exam    [--study-dir DIR] [--workers {1,2}] [--no-base-rate]
                                                            [--no-recheck] [--allow-code-change]
    python -B -m backtesting.research.tradeiq3_exam rescore {fwd-1,fwd-2} [--study-dir DIR] [--workers {1,2}]
                                                            [--no-base-rate] [--no-recheck] [--allow-code-change]
    python -B -m backtesting.research.tradeiq3_exam exam-md [--study-dir DIR]          # EXAM.md again from its files

``tradeiq3.py`` is to hand ``exam``, ``rescore`` and ``exam-md`` to ``main`` here with the command's name first, as it
hands ``select`` and ``freeze`` to ``tradeiq3_select``. The plan is ``backtest_results/tradeiq_supertrend/PREREG.md``
(frozen; its sha256 is in ``PREREG.md.sha256``), read with ``DEVIATIONS.md``. Everything here loads and scores through
the shim's guarded entry points (``tradeiq3_market``: ``load3``, ``Context3``, ``run_runs3``, ``scores_runs3``,
``scores3``, ``run_variant3``, ``buy_and_hold_runs3``, ``spread_diagnostic3``, ``binance_check3``, ``flagged_bars``),
and nothing runs before both freezes (``require_both_frozen``, PREREG 3.3 and 3.6).

What it implements
------------------
* 3.6, 3.3: ``exam``, ``base_rate`` and ``rescore`` refuse until this study's FINALISTS.md and round 2's are both
  frozen; they write only into the study folder the guard reads (``tradeiq3_market.STUDY_DIR``).
* 7.5 item 3: the exam refuses result code, versions and inputs other than FINALISTS.md records (its blob, env and
  sha256 lines, and the data served to 2026-11-13 against ``run_info.csv``: ``tradeiq3.data_check``), unless
  ``--allow-code-change``; then every difference is written in ``exam_info.csv`` and ``EXAM.md``. The champions it
  examines are FINALISTS.md's, which must be the selection the frozen files give now (``tradeiq3_select.selection``).
  A forward re-score takes one difference as FINALISTS.md's code: the shim's pinned data ends, which 2.1 moves by a
  logged entry (``DATA_END`` and ``LAST_TICK``; ``data_end_moves``: the shim's text outside those two assignments must
  be the frozen blob's, read from git's objects); the entries moved are written in its info, checks and report.
* 3.1, 3.7: every exam window is scored on the runs DATA.md's data rule leaves (``data_runs.csv``: each maximal
  stretch of kept quarters is one run that starts flat); its figures are the runs' together (``scores_runs3``: net and
  R summed, the trades pooled, the drawdown on the runs' marks end to end, R per year over the runs' length), and so
  are the matched Supertrend row's and buy-and-hold's (``buy_and_hold_runs3``). ``fwd`` is one run (3.1).
* 3.5: a row sits a window only where DATA.md part 2 makes it examinable (``data_rows.csv``: its series, its matched
  row and the data rule); elsewhere it gets the word "not examinable (warm-up)", "(matched row's warm-up)" or
  "(data)", and it is left out of that window's base rate. ``fwd`` is not a window of DATA.md (``tradeiq3_data``'s
  windows stop at the forward re-scores), so its examinability is read here (``forward_examinability``).
* 4.3: every row at x1.0, x1.5 and x2.0 on every window it is scored on; the champions' (and their matched rows')
  exam windows also gross of spread, x0 (``costed(0)``), as information.
* 7.5 item 2 (``recheck``): before any exam row is used, each champion's exam rows again on markets cut at the end of
  each of the window's runs (``tradeiq3_rules_common.cut_market``: a slice of the market already loaded) and its d, v
  and dv rows again on the data to the data end, the same text in every column; unless ``--no-recheck``, the same for
  every row of the base rate. A champion that fails any of these, or whose matched row does, is "void (look-ahead)";
  in the base rate so is every row whose recheck failed or whose matched row's did (``lookahead_ok`` False on all
  their lines, exam.csv's matched rows included).
* 7.6: the two legs at x1.0 (absolute: net > 0 and P/DD >= 0.5, a P/DD that does not exist failing; relative: R14 per
  year at least the matched Supertrend row's on the same window, a window with no trades at 0), the four words, the
  exam rule (gold "passes" on e1 and e2, BTC on e1; e0 and the forward re-scores information-weighted, fwd
  information; a required window not examinable (data) cannot be passed, 3.7: "passes the windows that remain", or
  "no required window remains (not examinable (data))" when none does), and the labels: "not a clean test" and "soft
  leak (idea)" on e1, "thin", the window's length, gross of spread, and the data (each verdict also without the
  trades across a hole or holding a flagged bar).
* 7.7: buy-and-hold of 0.01 lot beside every verdict (its net, max drawdown and P/DD over the same runs, the
  exposure-matched buy-and-hold, whether the champion's P/DD is above it) and the base rate (``base_rate``): the same
  legs and words for every gold and BTC row on every exam window it is examinable on, the share of each word among
  all rows, the selectable, VST information, not-eligible rows, the qualifiers, the champions (the VST information
  champion included) and the finalists, and buy-and-hold's absolute leg; and the test of the selection: the
  selectable qualifiers' pass share against the selectable non-qualifiers'.
  Its windows are the exam's (e1, e2, e0 and fwd, 9.2 step 12), and each re-score's window at that re-score; C7's
  rows get their words on e0 and the forward windows only (6.10).
* 7.8: what an exam can show: the plan's power table, each champion's trades and the standard error of its R14 per
  trade on each window, and the passes against the null rate (about one window in four; one gold champion in twenty
  for both of gold's windows).
* 3.1, 2.3, 2.4 (``rescore``): fwd-1 and fwd-2 at their fixed dates, refused before then (the date, the data served,
  a DEVIATIONS.md entry that names the re-score, DATA.md's counts of the window), with the klines' check of 2.3 for
  BTC's rows that read volume; the champions' words, buy-and-hold and the same cut recheck; a finalist's adverse
  word ("fails" or "beats Supertrend, but loses") first in its report (7.6). The data end it needs is moved in the
  shim by its logged entry (2.1), and that move alone is not other code (reading 24).

Files (the study folder)
------------------------
``exam``:      exam.csv (one line per champion, the VST information champion and their matched Supertrend rows, and
               window: the scores at x1.0 and with ``_x15``, ``_x2``, ``_x0``, the matched row's figures, the legs, the
               word, the labels, buy-and-hold, the figures without hole and flagged trades, the exam verdict),
               exam_trades.csv.gz (their trades at every cost, with the run), exam_buy_and_hold.csv (each symbol's
               windows' runs at every cost), exam_runs.csv (the runs scored), exam_checks.csv (inputs, code, data,
               the look-ahead rechecks), exam_info.csv (the markets served, the code and versions, the changes
               allowed), exam_spread.csv (2.4's spread diagnostic of the sealed windows), EXAM.md.
``base_rate``: results_exam.csv (every gold and BTC row on every exam window of its symbol, fwd included: its
               scores where it is examinable, the word everywhere), trades_exam_<window>.csv.gz,
               results_<w>.csv (its scored lines of one window, results_run.csv's columns first), results_recheck_run
               .csv (d, v, dv again on the data to the data end) and results_recheck_cut.csv (the exam runs again on
               the cut markets), base_rate.csv; exam_checks.csv and EXAM.md again.
``rescore``:   rescore_<w>.csv, rescore_<w>_trades.csv.gz, rescore_<w>_buy_and_hold.csv, rescore_<w>_checks.csv,
               rescore_<w>_info.csv, and (every row) rescore_<w>_results.csv, results_<w>.csv,
               rescore_<w>_base_rate.csv, rescore_<w>_trades_all.csv.gz, rescore_<w>_recheck_run.csv,
               rescore_<w>_recheck_cut.csv;
               RESCORE_<w>.md.
Each row's computation is a part under ``run_parts/`` (study 2's part helpers and fork pool, as ``run``), so a stopped
command resumes where it stopped.

How the plan is read where it is silent: ``READINGS`` below (to be logged in DEVIATIONS.md before the exam runs).
"""

from __future__ import annotations

import argparse
import ast
import gc
import hashlib
import math
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from . import tradeiq2 as D2
from . import tradeiq3 as D
from . import tradeiq3_data as DATA
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C
from . import tradeiq3_select as SEL

__all__ = [
    "SYMBOLS", "COSTS", "GROSS", "FOCUS_COSTS", "REQUIRED", "EXAM_WINDOWS", "BASE_WINDOWS", "CUT_WINDOWS",
    "RECHECK_WINDOWS", "RESCORE_WINDOWS", "EXAM_MIN_PDD", "PASSES", "BEATS", "MAKES", "FAILS", "WORDS", "VOID",
    "EXAM_PASS", "EXAM_FAIL", "EXAM_REMAIN", "EXAM_NONE", "NOT_CLEAN", "BASELINE_KNOWN", "SOFT_LEAK", "THIN",
    "SHORT", "WEAK_MERGE", "C7_WORD", "NOT_RESCORED", "DV_YEARS", "NULL_WINDOW", "NULL_GOLD_BOTH", "GOLD_BOTH_EDGE",
    "POWER", "MC_PASS", "SHIM_NAME", "PINNED", "READINGS", "FILES", "window_file", "klines_check", "examinability",
    "runs_table", "window_runs", "ExamError", "LookAheadError", "RescoreError", "Focus", "absolute_leg",
    "relative_leg", "word_of", "exam_verdict", "weight_of", "thin_minimum", "labels_of", "is_c7", "focus_rows",
    "forward_examinability", "score_window", "clean_figures", "recheck", "base_rate_table", "git_blob_id",
    "data_end_moves", "exam", "base_rate", "rescore", "exam_md", "rescore_md", "main",
]

GOLD, BTC = S.GOLD, S.BTC
SYMBOLS = S.SYMBOLS                                  # 1.4 question 3: the champions' markets
COSTS = tuple(float(c) for c in S.COSTS)             # 4.3: x1.0, x1.5 (the house stress), x2.0 (his fifth check)
GROSS = float(S.GROSS_COST)                          # 4.3: x0, the champions' exam windows gross of spread
FOCUS_COSTS = COSTS + (GROSS,)                       # the champions and their matched rows: the three costs and x0
REQUIRED: Dict[str, Tuple[str, ...]] = {s: tuple(w) for s, w in DATA.REQUIRED.items()}   # 7.6: gold e1, e2; BTC e1
EXAM_WINDOWS: Dict[str, Tuple[str, ...]] = {GOLD: ("e1", "e2", "e0", "fwd"), BTC: ("e1", "e0", "fwd")}   # 7.6, 3.1
BASE_WINDOWS: Dict[str, Tuple[str, ...]] = dict(EXAM_WINDOWS)  # 7.7 "every exam window" (9.2 step 12: e1, e2, e0, fwd)
CUT_WINDOWS = ("e1", "e2", "e0")                     # 7.5 item 2: cut at the end of each of their runs
RECHECK_WINDOWS = ("d", "v", "dv")                   # 7.5 item 2: again on the data to the data end
RESCORE_WINDOWS = tuple(S.RESCORE_WINDOWS)           # 3.1: fwd-1, fwd-2, at the first refresh past their ends
INFO_WEIGHTED = ("e0", "fwd-1", "fwd-2")             # 3.1: they get the words, and never turn a pass into a fail
INFORMATION = ("fwd",)                               # 3.1: fwd before its re-scores bears on no verdict
EXAM_MIN_PDD = 0.5                                   # 7.6 the absolute leg: net > 0 and P/DD >= 0.5 (study 2's rule)
PASSES = "passes"                                    # 7.6: both legs hold
BEATS = "beats Supertrend, but loses"                # 7.6: the relative leg only
MAKES = "makes money, but no better than Supertrend"  # 7.6: the absolute leg only
FAILS = "fails"                                      # 7.6: neither
WORDS = (PASSES, BEATS, MAKES, FAILS)
VOID = SEL.VOID                                      # 7.5 item 2: "void (look-ahead)"
EXAM_PASS = "passes the exam"                        # 7.6: "passes" on every window its symbol must pass
EXAM_FAIL = "fails the exam"
EXAM_REMAIN = "passes the windows that remain"       # 3.7: a required window not examinable (data) cannot be passed
EXAM_NONE = "no required window remains (not examinable (data))"   # 3.7: every required one so: nothing is passed
NOT_CLEAN = "not a clean test"                       # 7.6 labels, e1 (11, item 1)
BASELINE_KNOWN = "matched row not clean"             # 7.6: every 4H row's relative leg on e1 compares with ST's 4H row
SOFT_LEAK = "soft leak (idea)"                       # 7.6 labels, e1 (11, item 11)
THIN = "thin"                                        # 7.6: a pass on fewer trades than the pro-rated minimum
SHORT = "short window"                               # 7.6: the window's length beside the words (P/DD not scaled)
WEAK_MERGE = "the weaker merge check (7 days)"       # 3.5 Part 2: only 7 days fits e0, "said wherever e0 is reported"
C7_WORD = "no word (C7 is not clean: words on e0 and the forward windows only, 6.10)"
NOT_RESCORED = "not re-scored (the klines' check of 2.3 failed)"
NOT_CLEAN_WINDOWS = ("e1",)                          # 7.6: "Not a clean test" and "Soft leak (idea)" are e1's labels
SOFT_LEAK_BTC_FILTERS = ("F1", "F2-4H", "F2-1D", "E200-4H", "E200-1D", "STH")   # 7.6: C1 and C2 on BTC
SHORT_WINDOWS = ("e0", "fwd", "fwd-1", "fwd-2")      # 7.6: e0 (0.62-0.75 years) and fwd-1 (0.25); fwd, fwd-2 (reading)
C7_WINDOWS = ("e0", "fwd", "fwd-1", "fwd-2")         # 6.10: C7 rows get the words on e0 and the forward windows only
KLINE_CHECK_FROM = "2026-11-26"                      # 2.3: "BTC's volume after 2026-11-26 is not zero"
YEAR_DAYS = 365.25                                   # 4.6: years = calendar days / 365.25
DAY = 86400
_DV = S.WINDOWS["dv"][GOLD]
DV_YEARS = (S.s_of(_DV[1]) - S.s_of(_DV[0])) / DAY / YEAR_DAYS     # 7.6 "thin": dv's 5.86 years
MIN_TRADES = dict(S.MIN_TRADES)                      # 7.3 rule 2 / 7.6 "thin": 30 on 1H and 4H, 15 on 1D, on dv
NULL_WINDOW = 0.25                                   # 7.8: "about one window in four" passes with no edge at all
NULL_GOLD_BOTH = 0.05                                # 7.8: "about one gold champion in twenty" for e1 and e2
GOLD_BOTH_EDGE = (0.15, 0.26)                        # 7.8: gold's e1 and e2 together with the video's edge
# 7.8's table: script -> (his trades a year, dv, e1, e2 gold, e0 gold, e0 BTC, his mean R per trade, the SE in e1)
POWER: Dict[str, Tuple[float, ...]] = {
    "ST": (47, 276, 101, 88, 35, 29, 0.11, 0.15), "PPST": (30, 177, 64, 56, 23, 19, 0.23, 0.24),
    "RMI": (28, 167, 61, 53, 21, 18, 0.26, 0.27), "PS": (31, 182, 66, 58, 23, 19, 0.29, 0.25),
    "PMAX": (21, 125, 46, 40, 16, 13, 0.37, 0.34), "SMB": (15, 88, 32, 28, 11, 9, 0.47, 0.52),
    "VST": (5, 31, 11, 10, 4, 3, 1.38, 1.52)}
# 7.8's Monte Carlo: script -> (e1 with the video's edge, e1 with no edge, e2 with the video's edge)
MC_PASS: Dict[str, Tuple[float, float, float]] = {
    "ST": (0.39, 0.23, 0.38), "PPST": (0.45, 0.23, 0.45), "RMI": (0.47, 0.23, 0.46), "PS": (0.52, 0.24, 0.50),
    "PMAX": (0.49, 0.22, 0.48), "SMB": (0.44, 0.24, 0.43)}
ROLE_MATCHED = "matched row"                         # exam.csv: a matched Supertrend row that is no champion
UNCLEAN_SIGNAL = "st"                                # 7.6 / 11 item 1: ST's 4H signal was scored on e1 before
SHIM_NAME = "tradeiq3_market.py"                     # 7.5 item 3's shim, the file that pins the data ends (2.1)
PINNED = ("DATA_END", "LAST_TICK")                   # 2.1: the shim's pinned data ends a forward re-score moves
EXAM_FILE = "backtesting/research/tradeiq3_exam.py"
NAME = D.NAME
# DATA.md's files a forward re-score's counts rewrite (2.4: part 1 and part 2 again with --end): their sha256 is
# FINALISTS.md's, but a re-score checks the selection they give instead (reading 23)
DATA_FILES = tuple(DATA.FILES.values())
FILES = {"exam": "exam.csv", "trades": "exam_trades.csv.gz", "bh": "exam_buy_and_hold.csv", "runs": "exam_runs.csv",
         "checks": "exam_checks.csv", "info": "exam_info.csv", "spread": "exam_spread.csv", "md": "EXAM.md",
         "results": "results_exam.csv", "recheck_run": "results_recheck_run.csv",
         "recheck_cut": "results_recheck_cut.csv", "base": "base_rate.csv"}
JOB_EXAM, JOB_BASE = "exam", "exam_base"

READINGS = (
    "the exam's folder is the one the guard reads (tradeiq3_market.STUDY_DIR), as study 2's exam was; it refuses "
    "before both freezes (require_both_frozen, 3.6) and when FINALISTS.md's champions are not the selection the frozen "
    "files give now (tradeiq3_select.selection)",
    "7.5 item 3's 'other inputs': the files FINALISTS.md records by sha256, the data served to 2026-11-13 against "
    "run_info.csv (tradeiq3.data_check, gold and BTC) and the store's spans (tradeiq3_select.store_span_changes); with "
    "the result code and the versions (FINALISTS.md's blob and env lines) they are refused unless --allow-code-change, "
    "and then recorded in exam_info.csv and EXAM.md; an exam of record is never overwritten by other code (study 2's "
    "rule; this module's own blob counts)",
    "the examined rows are FINALISTS.md's champions, finalists and VST information champion, and the matched "
    "Supertrend row of each (ST|tf|side|F0|X0|S2, a grid row): exam.csv gives a matched row that is no champion the "
    "role 'matched row' and the word of its absolute leg alone (it is its own matched row)",
    "each exam window's runs are DATA.md's (data_runs.csv: the kept runs of the window and whether it is examinable "
    "(data)); fwd is one run from 2026-11-13 to the data end (3.1: the data rule covers e1, e2, e0, fwd-1, fwd-2 and "
    "tr); a window that DATA.md leaves out for a symbol (or makes not examinable (data)) gives every row there the "
    "word 'not examinable (data)'",
    "a row's examinability on e1, e2 and e0 is DATA.md part 2's (data_rows.csv); on fwd, which no DATA.md table holds, "
    "it is its examinability on v (DATA.md: the warm-up rule, its matched row, the data rule) and 3.5 Part 3 on fwd's "
    "span (from W bars before 2026-11-13 to the data end: a counted zero-volume run of a series it reads, by "
    "tradeiq3_data.counted_runs, makes it 'not examinable (data)'), and for BTC's rows that read the Binance volume "
    "the klines' check of 2.3 (tradeiq3_market.binance_check3) must pass",
    "the rows scored: an examinable row on each examinable window only (its scores need its warm-up and its runs); a "
    "row not examinable there has the word and no score; C7's rows (FS, FR, XM2) are not scored on e1 and e2, where "
    "6.10 gives them no word, and are left out of those windows' base rate; they are scored on e0 and the forward "
    "windows",
    "the base rate's windows are 'every exam window': e1, e2 (gold), e0 and fwd (9.2 step 12 lists fwd among the "
    "exam's windows, and 6.10 gives C7's rows their words on the forward windows); fwd's words are information; each "
    "re-score computes every row's words on its window too (with --no-base-rate to leave them out)",
    "a window's scores are scores_runs3 of its runs (one run gives scores3 of it exactly); each run's own scores "
    "(scores3) are kept for the cut recheck; x2_same compares the x2.0 runs with the x1.0 runs of the same spans",
    "7.5 item 2's cut markets are slices of the market loaded to the data end (tradeiq3_rules_common.cut_market: the "
    "M1 bars before the cut and, for BTC, the klines of the hours that end by it), cut at the end of each run of e1, "
    "e2 and e0, and each run's scores there must have the text of its scores on the full market, every column, every "
    "cost (x0 included for the champions); fwd is not cut (its end is the data end)",
    "7.5 item 2's recheck on the data to the data end: d, v and dv by run_variant3 at the three costs on the exam's "
    "market, compared with results_run.csv's text in every column (the driver's own rows, tradeiq3._row_of); the "
    "champions' always, every row's unless --no-recheck",
    "a champion whose recheck fails, or whose matched row's does, is 'void (look-ahead)': its words stay in exam.csv, "
    "its verdict is void; every exam.csv line of a void champion and of a row whose own recheck failed (a matched "
    "row's included) has lookahead_ok False; a base-rate row whose recheck fails (its own every-row recheck, or the "
    "champions' rechecks when it is a champion or a matched row) gets the word 'void (look-ahead)' and is left out of "
    "the shares, and a row whose matched Supertrend row's recheck failed is void too, as a champion is (its relative "
    "leg reads that row); the exam writes every file and then stops with LookAheadError naming the void champions",
    "the legs: the absolute leg needs a net above 0 and a P/DD (net / max drawdown) of at least 0.5 at x1.0, a P/DD "
    "that is not finite (no drawdown) failing; the relative leg needs R14 per year at least the matched row's on the "
    "same runs, a missing R14 per year (no trades) read as 0; a row that is its own matched row has no relative leg",
    "the exam verdict: 'passes the exam' with 'passes' on every required window (gold e1 and e2, BTC e1), 'fails the "
    "exam' when a required window with a word does not pass, 'passes the windows that remain' when the data rule "
    "leaves a required window not examinable (data) and every other required window passes; when it leaves every "
    "required window so (BTC's e1, or both of gold's), 'no required window remains (not examinable (data))', which is "
    "no pass (3.7: such a window 'cannot be passed', and none remains to be passed; tradeiq3_data's reading 15 waives "
    "the window for every row's selectability, not for the exam); gold's e2 uses both legs (1.4 question 10: no other "
    "rule was logged before run)",
    "the labels: 'not a clean test' on e1 for every 4H row of the ST family, every 4H row that trades ST's signal (the "
    "COMBO rows ST with AG-PMAX, with HF200 and with XM2: 7.6's 'rows whose signal or filter was scored there before', "
    "11 item 1's H4 Supertrend direction, as tradeiq3_rules_combo.not_clean_e1 reads it, its reading 10), every 1H row "
    "with STH and the AG-ST rows; "
    "'matched row not clean' on e1 for every other 4H row (its relative leg compares with ST's own 4H row); 'soft leak "
    "(idea)' on e1 for BTC's rows with F1, F2-4H, F2-1D, E200-4H, E200-1D or STH and gold's LO rows; 'thin' for a pass "
    "with fewer trades than the qualification minimum (30, 15 on 1D) x the years scored / dv's years; 'short window' "
    "beside e0 and every forward window (the plan names e0 and fwd-1; fwd and fwd-2 are shorter than a year too); "
    "'the weaker merge check (7 days)' beside every e0 word (3.5 Part 2: 'that is said wherever e0 ... is reported')",
    "the data, as information (3.7, 7.6): the trades whose holding spans a hole longer than an hour (entry before its "
    "end, exit after its start; DATA.md's holes.csv, and on fwd the holes tradeiq3_data.holes finds after 2026-11-13) "
    "or holds a flagged bar (tradeiq3_market.flagged_bars) are left out by executing the row again with only the other "
    "trades' entries (the kept trades are then the same trades, which is checked), at x1.0; the word without them uses "
    "the matched row's figures without its own such trades",
    "buy-and-hold beside every verdict: 0.01 lot over the same runs (buy_and_hold_runs3) at every cost; the "
    "exposure-matched buy-and-hold is the row's time in the market x buy-and-hold's net; 'edge over buy-and-hold' is a "
    "pass whose P/DD is strictly above buy-and-hold's (7.7)",
    "the base rate's sets: every gold and BTC row with a word on the window (examinable, not void, C7 on e0 only); the "
    "selectable, VST information, not-eligible (sensitivities included) rows by DATA.md's status of 7.2; the "
    "qualifiers, champions and finalists by qualification.csv, the champions with the VST information champion (7.6: "
    "'Every champion, the VST information champion included, takes the exam'; 7.8 counts it among the champions that "
    "sit e1), as EXAM.md's and the report's champion counts are; gold also over 'e1 and e2' (rows with a word on "
    "both); buy-and-hold by its absolute leg on the window's runs; the test of the selection sets the selectable "
    "qualifiers against the selectable rows that do not qualify",
    "the spread diagnostic of the sealed windows (2.4): tradeiq3_market.spread_diagnostic3 on 4H over each of e1, e2 "
    "and e0, printed with the exam",
    "7.8 is reported, not tested: the plan's tables, each champion's trades and the standard error of its R14 per "
    "trade (sample standard deviation / sqrt(trades)), the passes per window against 0.25 x the champions examined, "
    "and gold's passes of both windows against 0.05 x gold's champions",
    "the forward re-score of fwd-1 or fwd-2 runs only after its date (its end, UTC), with a DEVIATIONS.md heading that "
    "names it (3.1: 'each logged in DEVIATIONS.md before it runs'), with DATA.md's runs and examinability of the "
    "window (2.4: part 1 and part 2 again with --end) and on a market served at least to the window's end",
    "at a re-score the klines' check of 2.3 (binance_check3 passes, and every BTC 1H bar from 2026-11-26 to the "
    "window's end has Binance volume above 0) gates BTC's rows that read the Binance volume: when it fails they are "
    "'not re-scored', and that is logged",
    "a re-score examines the champions and their matched rows (their words, buy-and-hold, gross and clean words) and "
    "then every row's words on the window (C7's included, 6.10), with the cut recheck at the window's end and the d, "
    "v, dv recheck on its data end, as the exam's 7.5 item 2 (--no-recheck: the champions' only)",
    "at a re-score DATA.md's files (data_*.csv, holes.csv) are not compared by sha256 (2.4 rewrites them with the "
    "window's counts); the selection they give must still be FINALISTS.md's; every other input FINALISTS.md records "
    "must be unchanged",
    "a re-score's moved data end (2.1: the code pins each data end as a constant, and the forward re-scores move them "
    "by a logged entry, the shim's DATA_END and LAST_TICK) is not other code: when the shim's blob is not "
    "FINALISTS.md's, its frozen text is read from this repository's git objects (git cat-file, read-only) and the "
    "shim passes as FINALISTS.md's when its text outside the two top-level assignments is the same, line for line "
    "(comments included), and its code the same but for the instants of the two dicts (their keys and their order "
    "unchanged, every value a string instant); the entries moved are written in the re-score's info, checks and "
    "RESCORE_<w>.md. Any other difference, or a frozen blob git does not hold, is other code (refused unless "
    "--allow-code-change). The exam and the base rate never take a moved data end (fwd ends there)",
)


class ExamError(RuntimeError):
    """The exam (or a re-score) refuses: a folder other than the guard's, a step out of order, other inputs."""


class LookAheadError(ExamError):
    """7.5 item 2: a row changed on a market cut at a window's end, or on the data to the data end (after writing)."""


class RescoreError(ExamError):
    """3.1: a forward re-score before its date, before its data, or before its DEVIATIONS.md entry."""


# ───────────────────────────── the rule of 7.6 ─────────────────────────────

def _f(x) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def absolute_leg(net, profit_dd) -> bool:
    """7.6's absolute leg: net > 0 and P/DD >= 0.5 over the window (study 2's rule); a P/DD that does not exist (no
    drawdown: not finite) fails the leg, as it fails qualification rule 3."""
    n, p = _f(net), _f(profit_dd)
    return bool(math.isfinite(n) and n > 0 and math.isfinite(p) and p >= EXAM_MIN_PDD)


def _r14y(x) -> float:
    """R14 per year, a window with no trades (no value) at 0 (7.6)."""
    v = _f(x)
    return v if math.isfinite(v) else 0.0


def relative_leg(r14_per_year, matched_r14_per_year) -> bool:
    """7.6's relative leg: the row's R14 per year at least that of its matched Supertrend row on the same window."""
    return bool(_r14y(r14_per_year) >= _r14y(matched_r14_per_year))


def word_of(absolute: bool, relative: Optional[bool]) -> str:
    """7.6's four words; ``relative`` None: the row is its own matched row, so its words are 'passes' or 'fails' by
    the absolute leg alone."""
    if relative is None:
        return PASSES if absolute else FAILS
    if absolute and relative:
        return PASSES
    if relative:
        return BEATS
    return MAKES if absolute else FAILS


def exam_verdict(symbol: str, words: Mapping[str, str], void: bool = False) -> str:
    """7.6: gold passes the exam with 'passes' on e1 and on e2, BTC with 'passes' on e1. A required window the data
    rule leaves 'not examinable (data)' cannot be passed (3.7: "the champions of that symbol can at most 'pass the
    windows that remain'"; tradeiq3_data's reading 15 waives it for every row of the symbol), so every other required
    window passing gives 'passes the windows that remain'. When the data rule leaves every required window so (BTC's
    e1, or both of gold's), none remains to be passed: 'no required window remains (not examinable (data))', which is
    no pass (reading 13). Any other required window without a word, or one that does not pass, 'fails the exam';
    'void (look-ahead)' for a champion that failed a recheck, or whose matched row did (7.5 item 2)."""
    if void:
        return VOID
    got = [str(words.get(w, "")) for w in REQUIRED[symbol]]
    open_ = [w for w in got if w in WORDS]
    shut = [w for w in got if w not in WORDS]
    if shut:
        data_only = all(w.startswith("not examinable (data)") for w in shut)
        if data_only and not open_:
            return EXAM_NONE
        return EXAM_REMAIN if data_only and all(w == PASSES for w in open_) else EXAM_FAIL
    return EXAM_PASS if all(w == PASSES for w in got) else EXAM_FAIL


def weight_of(symbol: str, window: str) -> str:
    """3.1's weight of a window: 'required' (gold e1 and e2, BTC e1), 'information-weighted' (e0, fwd-1, fwd-2: words
    that never turn a pass into a fail) or 'information' (fwd before its re-scores)."""
    if window in REQUIRED.get(symbol, ()):
        return "required"
    if window in INFO_WEIGHTED:
        return "information-weighted"
    return "information"


def thin_minimum(tf: str, years: float) -> float:
    """7.6 "thin": the qualification minimum (30 trades, 15 on 1D, over dv) pro-rated to the window's length: x the
    window's years / dv's 5.86 years (10.9 trades on e1, 9.5 on e2, 3.9 on gold's e0, 3.2 on BTC's, 1.3 on fwd-1)."""
    return float(MIN_TRADES[tf]) * float(years) / DV_YEARS


def is_c7(params: Mapping[str, object]) -> bool:
    """6.10 C7: study 2's tools as partners (FS, FR, XM2)."""
    return str(params.get("filter")) in C.C7_FILTERS or str(params.get("exit")) in C.C7_EXITS


def labels_of(symbol: str, tf: str, family: str, side: str, filt: str, window: str, word: str, trades,
              years, signal: str = "") -> List[str]:
    """7.6's labels beside the words (none changes a word): on e1 'not a clean test' (7.6: "the rows whose signal or
    filter was scored there before", 11 item 1's H4 Supertrend direction: every 4H row of the ST family, ST-SAR and
    ST-PINE included, and every 4H row that trades ST's signal, ``signal`` 'st': the COMBO rows ST with AG-PMAX, with
    HF200 and with XM2; every 1H row with STH; the AG-ST rows; reading 14), 'matched row not clean' (every other 4H
    row: its baseline is ST's own 4H row) and 'soft leak (idea)' (BTC: F1, F2-4H, F2-1D, E200-4H, E200-1D, STH; gold:
    LO); 'thin' for a pass on fewer trades than ``thin_minimum``; 'short window' on e0 and the forward windows; and on
    e0 'the weaker merge check (7 days)' (3.5 Part 2: only 7 days fits e0, and that is said wherever e0 is
    reported). ``signal``: the row's ``params['signal']`` (the script whose signal it trades)."""
    out = []
    if window in NOT_CLEAN_WINDOWS:
        unclean = (tf == "4H" and (family == "ST" or str(signal) == UNCLEAN_SIGNAL)) or (tf == "1H" and filt == "STH") \
            or filt == "AG-ST"
        if unclean:
            out.append(NOT_CLEAN)
        elif tf == "4H":
            out.append(BASELINE_KNOWN)
        if (symbol == BTC and filt in SOFT_LEAK_BTC_FILTERS) or (symbol == GOLD and side == "LO"):
            out.append(SOFT_LEAK)
    if word == PASSES and math.isfinite(_f(trades)) and math.isfinite(_f(years)) and \
            _f(trades) < thin_minimum(tf, _f(years)):
        out.append(THIN)
    if window in SHORT_WINDOWS:
        out.append(SHORT)
    if window == "e0":
        out.append(WEAK_MERGE)
    return out


# ───────────────────────────── the rows examined (7.4, 7.6) ─────────────────────────────

@dataclass(frozen=True)
class Focus:
    """A row the exam examines: a champion, finalist or the VST information champion of FINALISTS.md (``role``), or
    the matched Supertrend row of one (role 'matched row', ``matched_of`` the champions it is compared with)."""
    vid: str
    key: str
    v: object
    role: str
    matched: str
    matched_of: Tuple[str, ...] = ()


def focus_rows(roles: Sequence[Tuple[str, str]], vmap: Mapping[str, Tuple[str, object]]) -> List[Focus]:
    """FINALISTS.md's rows in its order, then each one's matched Supertrend row (7.6) that is not itself among them."""
    out: Dict[str, Focus] = {}
    need: Dict[str, List[str]] = {}
    for role, vid in roles:
        if vid not in vmap:
            raise ExamError(f"FINALISTS.md names {vid}, which is not a row of the grid")
        key, v = vmap[vid]
        out[vid] = Focus(vid, key, v, role, C.matched_id(v))
    for role, vid in roles:
        mid = out[vid].matched
        if mid != vid:
            need.setdefault(mid, []).append(vid)
    for mid, champs in need.items():
        if mid not in vmap:
            raise ExamError(f"{champs[0]}'s matched Supertrend row {mid} is not a row of the grid (7.6)")
        if mid in out:
            out[mid] = replace(out[mid], matched_of=tuple(champs))
        else:
            key, v = vmap[mid]
            out[mid] = Focus(mid, key, v, ROLE_MATCHED, mid, tuple(champs))
    return list(out.values())


# ───────────────────────────── DATA.md's runs and examinability (3.5, 3.7) ─────────────────────────────

def _truthy(x) -> bool:
    return str(x).strip().lower() in ("true", "1", "yes")


def _data_table(study_dir: Path, name: str) -> pd.DataFrame:
    try:
        return DATA.read_table(name, out=study_dir)
    except FileNotFoundError as e:
        raise D.DataOrderError(f"{e}: the exam reads DATA.md's {DATA.FILES[name]} (PREREG 2.4, 3.5, 3.7)") from e


def examinability(study_dir: Path) -> Dict[Tuple[str, str], Tuple[bool, str]]:
    """{(row id, window): (examinable, word)} of DATA.md part 2 (``data_rows.csv``; the word '' when examinable)."""
    rows = _data_table(study_dir, "rows")
    return {(str(v), str(w)): (_truthy(e), str(x)) for v, w, e, x in
            zip(rows["vid"], rows["window"], rows["examinable"], rows["word"])}


def runs_table(study_dir: Path) -> Dict[Tuple[str, str], Tuple[List[Tuple[str, str]], bool, str]]:
    """{(symbol, window): (its kept runs as (start, end) ISO, examinable (data), how)} of DATA.md part 1
    (``data_runs.csv``, 3.7)."""
    r = _data_table(study_dir, "runs")
    out: Dict[Tuple[str, str], Tuple[List[Tuple[str, str]], bool, str]] = {}
    for (s, w), g in r.groupby(["symbol", "window"], sort=False):
        runs = [(str(a), str(z)) for a, z in zip(g["start"], g["end"]) if str(a).strip()]
        out[(str(s), str(w))] = (runs, _truthy(g["examinable_data"].iloc[0]), str(g["rule"].iloc[0]))
    return out


def window_runs(table: Mapping[Tuple[str, str], Tuple[List[Tuple[str, str]], bool, str]], symbol: str, window: str
                ) -> Tuple[List[Tuple[str, str]], bool, str]:
    """The runs a window is scored on (3.7) and whether it is examinable (data): DATA.md's, or fwd's one run (3.1)."""
    if window == "fwd":
        a, z = S.window_span3("fwd", symbol)
        return [(a, z)], True, "one continuous run (3.1)"
    if (symbol, window) not in table:
        raise D.DataOrderError(f"{symbol} {window}: not in DATA.md's {DATA.FILES['runs']} (run tradeiq3_data part1"
                               f"{' with --end past the window' if window in RESCORE_WINDOWS else ''}; PREREG 2.4)")
    return table[(symbol, window)]


def _zero_inside(ctx, read, a_s: int, z_s: int) -> bool:
    """3.5 Part 3 on [a, z): a zero-volume run the series counts (``tradeiq3_data.counted_runs``) with a bar inside
    its span, from W bars before the window's start (W of 3.5's table; F counts as 0) to the window's last bar."""
    spec = C.get(read.key)
    if not (spec.volume and read.volume):
        return False
    b = ctx.bars(read.tf)
    runs = DATA.counted_runs(spec, read.tf, DATA.volume_of(ctx, read.tf, read.volume), b)
    if not runs:
        return False
    at = DATA.closed_bars(b, a_s)
    w = C.warmup(read) or 0
    span0, span1 = max(at - int(w), 0), DATA.segments(b, [(a_s, z_s)])[-1][1]
    return any(r1 >= span0 and r0 <= span1 for r0, r1 in runs)


def forward_examinability(ctx, variants: Sequence, start, end, base: Mapping[str, Tuple[bool, str]],
                          klines_ok: Optional[bool] = None) -> Dict[str, Tuple[bool, str]]:
    """
    3.5 on ``fwd`` (no DATA.md table holds it; reading 5): per row, its examinability ``base`` (DATA.md's on v: the
    warm-up rule, its matched row, the data rule), then Part 3 on fwd's span (a counted zero-volume run of a series
    the row reads: "not examinable (data)"; of one its matched row reads: "(matched row's warm-up)", as DATA.md words
    it), then, on BTC, the klines' check of 2.3 (``klines_ok`` False: a row reading the Binance volume is "not
    examinable (data)"). Returns {row id: (examinable, word)}.
    """
    a_s, z_s = S.s_of(start), S.s_of(end)
    seen: Dict[object, bool] = {}

    def bad(read) -> bool:
        if read not in seen:
            seen[read] = _zero_inside(ctx, read, a_s, z_s)
        return seen[read]

    out = {}
    for v in variants:
        ok, word = base[v.id]
        if not ok:
            out[v.id] = (False, word or "not examinable (warm-up)")
            continue
        own = list(C.reads_of(v))
        mine = [] if C.matched_id(v) == v.id else list(C.reads_of(C.matched_variant(v)))
        binance = [r for r in own + mine if C.get(r.key).volume and r.volume == "auto"]
        if any(bad(r) for r in own) or (ctx.symbol == BTC and binance and klines_ok is False):
            out[v.id] = (False, "not examinable (data)")
        elif any(bad(r) for r in mine):
            out[v.id] = (False, "not examinable (matched row's warm-up)")
        else:
            out[v.id] = (True, "")
    return out


def klines_check(ctx, until=None) -> Dict[str, object]:
    """2.3's check of BTC's klines on the market served (``binance_check3``: bar times, gaps, closes, lag 0, no Exness
    hour after 2026-11-13 without a kline), and, to ``until``, that every 1H bar from 2026-11-26 on has Binance volume
    above 0 ("BTC's volume after 2026-11-26 is not zero"). Counts and pass or fail only."""
    chk = S.binance_check3(ctx.mk)
    b = ctx.bars("1H")
    z = S.s_of(until) if until is not None else int(ctx.mk.end_s)
    sel = (np.asarray(b.t, np.int64) >= S.s_of(KLINE_CHECK_FROM)) & (np.asarray(b.tc, np.int64) <= z)
    vol = np.asarray(DATA.volume_of(ctx, "1H", "auto"), np.float64)[sel]
    late_zero = int(np.sum(vol <= 0))
    return {"passes": bool(chk["passes"]) and late_zero == 0, "binance_check_passes": bool(chk["passes"]),
            "hours_after_cut_without_kline": int(chk["hours_after_cut_without_kline"]),
            "hours_from_2026_11_26": int(sel.sum()), "zero_volume_hours_from_2026_11_26": late_zero}


# ───────────────────────────── scoring a window (3.7, 4.3) ─────────────────────────────

def _runs_text(runs: Sequence[Tuple[str, str]]) -> str:
    return "; ".join(f"{a} .. {z}" for a, z in runs)


def _years(runs: Sequence[Tuple[str, str]]) -> float:
    return sum(S.s_of(z) - S.s_of(a) for a, z in runs) / DAY / YEAR_DAYS


def score_window(mk, ex, runs: Sequence[Tuple[str, str]], costs: Sequence[float], inputs, pooled: bool = True,
                 per_run: bool = True):
    """
    One row on one window's runs (3.7) at each cost (4.3), through the shim: ``run_runs3`` per cost, the window's
    figures by ``scores_runs3`` (x2_same from the x1.0 runs of the same spans) and each run's own by ``scores3``.
    Returns (the window's scores with the cost suffixes, one dict per run, {cost: the runs}).
    """
    out: Dict[str, object] = {}
    per: List[Dict[str, object]] = [dict() for _ in runs]
    kept: Dict[float, list] = {}
    x1 = None
    for cost in costs:
        c = float(cost)
        rs = S.run_runs3(mk, ex, runs, c)
        if pooled:
            sc = S.scores_runs3(rs, x1_runs=x1 if c == 2.0 else None, inputs=inputs)
            out.update({k + S.suffix(c): x for k, x in sc.items()})
        if per_run:
            for k, r in enumerate(rs):
                s3 = S.scores3(r, x1=x1[k] if (x1 is not None and c == 2.0) else None, inputs=inputs)
                per[k].update({kk + S.suffix(c): x for kk, x in s3.items()})
        if c == 1.0:
            x1 = rs
        kept[c] = rs
    return out, per, kept


def _secs(col: pd.Series) -> np.ndarray:
    """UTC epoch seconds of a trades time column."""
    return col.to_numpy(dtype="datetime64[ns]").astype(np.int64) // 1_000_000_000


def _across_holes(et: np.ndarray, xt: np.ndarray, holes) -> np.ndarray:
    """Per trade, whether its holding spans a hole longer than an hour (entry before the hole's end, exit after its
    start; 3.7 and the shim's hole_trades)."""
    H = np.zeros((0, 2), np.int64) if holes is None else np.asarray(holes, np.int64).reshape(-1, 2)
    if not len(et) or not len(H):
        return np.zeros(len(et), bool)
    H = H[np.argsort(H[:, 0], kind="stable")]
    end_max = np.maximum.accumulate(H[:, 1])
    j = np.searchsorted(end_max, et, side="right")
    jj = np.minimum(j, len(H) - 1)
    return (j < len(H)) & (H[jj, 0] < xt)


def _holding_flagged(e: np.ndarray, x: np.ndarray, flagged: np.ndarray) -> np.ndarray:
    """Per trade, whether its holding (entry to exit M1 bar) holds a flagged M1 bar (3.7)."""
    if not len(e) or not len(flagged):
        return np.zeros(len(e), bool)
    j = np.searchsorted(flagged, e, side="left")
    jj = np.minimum(j, len(flagged) - 1)
    return (j < len(flagged)) & (flagged[jj] <= x)


def _take_leg(g, keep: np.ndarray, n: int):
    arrays = {"target_level": g.target_level, "target_dist": g.target_dist, "target_r": g.target_r,
              "buy_target": g.buy_target, "sell_target": g.sell_target, "be_r": g.be_r}
    ch = {k: np.asarray(x)[keep] for k, x in arrays.items() if x is not None and np.ndim(x) > 0 and len(x) == n}
    return replace(g, **ch) if ch else g


def _with_entries(ex, keep: np.ndarray):
    """The Exec with only the entries ``keep`` (and each leg's per-entry targets with them)."""
    n = len(ex.entries)
    return replace(ex, entries=ex.entries.take(keep), legs=tuple(_take_leg(g, keep, n) for g in ex.legs))


CLEAN_KEYS = ("trades", "net", "max_dd", "profit_dd", "r14_per_trade", "r14_per_year", "years")


def clean_figures(mk, ex, runs: Sequence[Tuple[str, str]], rs1: Sequence, holes, scores1: Mapping[str, object]
                  ) -> Dict[str, object]:
    """
    3.7 and 7.6 (the data, as information): the window's x1.0 figures without the trades whose holding spans a hole
    longer than an hour or holds a flagged bar. Those trades' entries are left out of the Exec and the rest is executed
    again on the same runs (one position at a time: the other trades are then the same trades, which is checked:
    ``reproduced_clean``). The keys carry the suffix ``_clean``, as the costs carry theirs. ``rs1``: the window's
    x1.0 runs; ``scores1``: their scores (unsuffixed keys).
    """
    flagged = np.asarray(S.flagged_bars(mk)["m1_ix"], np.int64)
    n_hole = n_flag = 0
    keep_keys, kept_rows = set(), []
    for r in rs1:
        tr = r.trades
        if not len(tr):
            continue
        hole = _across_holes(_secs(tr.entry_time), _secs(tr.exit_time), holes)
        flag = _holding_flagged(tr.entry_ix.to_numpy(np.int64), tr.exit_ix.to_numpy(np.int64), flagged)
        n_hole += int(hole.sum())
        n_flag += int((flag & ~hole).sum())
        ok = ~(hole | flag)
        keep_keys |= set(zip(tr.bar.to_numpy(np.int64)[ok].tolist(), tr.side.to_numpy(np.int64)[ok].tolist()))
        kept_rows.append(tr[ok])
    out: Dict[str, object] = {"dropped_clean": n_hole + n_flag, "dropped_hole_clean": n_hole,
                              "dropped_flagged_clean": n_flag}
    if n_hole + n_flag == 0:
        out.update({f"{k}_clean": scores1[k] for k in CLEAN_KEYS})
        out["reproduced_clean"] = True
        return out
    E = ex.entries
    keep = np.asarray([(int(b), int(s)) in keep_keys for b, s in zip(E.bar, E.side)], bool)
    ex2 = _with_entries(ex, keep)
    rs2 = S.run_runs3(mk, ex2, runs, 1.0)
    sc = S.scores_runs3(rs2, inputs=C.score_inputs(ex2, holes=holes))
    out.update({f"{k}_clean": sc[k] for k in CLEAN_KEYS})
    cols = ["entry_time", "exit_time", "side", "pnl"]
    a = pd.concat(kept_rows, ignore_index=True)[cols] if kept_rows else pd.DataFrame(columns=cols)
    b = pd.concat([r.trades[cols] for r in rs2], ignore_index=True)
    out["reproduced_clean"] = bool(a.shape == b.shape and (a.astype(str).values == b.astype(str).values).all())
    return out


def _exec_of(w, v):
    ex = D2._build(w, v)
    if not isinstance(ex, C.SignalExec):
        raise TypeError(f"{w.key}.build({v.id}) returned {type(ex).__name__}, not a tradeiq3_rules_common.SignalExec "
                        "(signal_exec / exec_of: the video's protocol, PREREG 4.2)")
    return ex


def _trades_of(vid: str, window: str, kept: Mapping[float, Sequence], holes, flagged: np.ndarray
               ) -> List[pd.DataFrame]:
    """The trades of every run at every cost, with the run and, per trade, whether its holding spans a hole longer
    than an hour or holds a flagged bar (3.7: such trades are listed)."""
    out = []
    for c, rs in kept.items():
        for k, r in enumerate(rs, 1):
            if len(r.trades):
                t0 = r.trades
                hole = _across_holes(_secs(t0.entry_time), _secs(t0.exit_time), holes)
                flag = _holding_flagged(t0.entry_ix.to_numpy(np.int64), t0.exit_ix.to_numpy(np.int64), flagged)
                tr = t0.drop(columns=["entry_ix", "exit_ix"])
                tr.insert(0, "cost", c)
                tr.insert(0, "window", window)
                tr.insert(0, "vid", vid)
                tr["run"] = k
                tr["across_hole"] = hole
                tr["holds_flagged"] = flag
                out.append(tr)
    return out


def _compute_rows(w, v, stamp: dict) -> dict:
    """One row's part on the exam's market (the data end): every window of the stamp on its runs at its costs (the
    window's scores, each run's for the cut recheck, the trades), the figures without hole and flagged trades
    (``clean``), and d, v and dv again (``recheck``: 7.5 item 2)."""
    ex = _exec_of(w, v)
    mk = w.ctx.mk
    inputs = C.score_inputs(ex, holes=w.holes)
    costs = tuple(float(c) for c in stamp["costs"])
    ident = v.ident()
    flagged = np.asarray(S.flagged_bars(mk)["m1_ix"], np.int64)
    rows, run_rows, trades, clean = [], [], [], []
    for item in stamp["windows"]:
        win = item["window"]
        runs = [(str(a), str(z)) for a, z in item["runs"]]
        pooled, per, kept = score_window(mk, ex, runs, costs, inputs, per_run=bool(item["per_run"]))
        rows.append({**ident, "window": win, "start": item["start"], "end": item["end"], "runs": _runs_text(runs),
                     "n_runs": len(runs), **pooled})
        if item["per_run"]:
            run_rows += [{"vid": v.id, "window": win, "run": k, "start": a, "end": z, **pr}
                         for k, ((a, z), pr) in enumerate(zip(runs, per), 1)]
        trades += _trades_of(v.id, win, kept, w.holes, flagged)
        if stamp["clean"]:
            base = {k: pooled[k] for k in CLEAN_KEYS}
            clean.append({"vid": v.id, "window": win, **clean_figures(mk, ex, runs, kept[1.0], w.holes, base)})
        del kept
    recheck_rows = []
    if stamp["recheck"]:
        res = S.run_variant3(w.ctx, v, ex, windows=tuple(stamp["recheck_windows"]), costs=COSTS, trades_windows=(),
                             inputs=inputs)
        recheck_rows = [D._row_of(w.key, r, D2.exec_shape(ex)) for r in res.rows]
    tr = pd.concat(trades, ignore_index=True) if trades else pd.DataFrame(columns=list(EXAM_TRADE_COLS))
    return {"rows": rows, "run_rows": run_rows, "trades": tr, "clean": clean, "recheck": recheck_rows,
            "kind": ex.kind, **D2.exec_shape(ex)}


def _compute_cut(w, v, stamp: dict) -> dict:
    """One row's part on a market cut at a run's end (7.5 item 2): that run's own scores at the stamp's costs."""
    ex = _exec_of(w, v)
    inputs = C.score_inputs(ex, holes=w.holes)
    runs = [(str(stamp["start"]), str(stamp["end"]))]
    _, per, _ = score_window(w.ctx.mk, ex, runs, tuple(float(c) for c in stamp["costs"]), inputs, pooled=False)
    return {"run_rows": [{"vid": v.id, "window": stamp["window"], "run": int(stamp["run"]), "start": runs[0][0],
                          "end": runs[0][1], **per[0]}]}


EXAM_TRADE_COLS = tuple(D.TRADE_COLS) + ("run", "across_hole", "holds_flagged")


# ───────────────────────────── the jobs (resumable parts, study 2's fork pool) ─────────────────────────────

@dataclass
class Pre:
    """What every command checks before it computes (3.3, 3.6, 7.5 item 3)."""
    study_dir: Path
    modules: Dict[str, object]
    counts: Optional[Sequence]
    fz: object
    sel: object
    snap: object
    exam_blob: Dict[str, str]
    changes: Dict[str, List[str]]
    allow_code_change: bool
    hz: Optional[Dict[str, np.ndarray]]
    holes_source: str
    loader: Optional[Callable]
    workers: int
    log: Callable[[str], None] = print
    focus: List[Focus] = field(default_factory=list)


def _job(pre: Pre, job: str, ctx, plan: Sequence[Tuple[str, object, dict]], compute, holes, data: Mapping,
         before_warm: Optional[Callable[[str, object, list], None]] = None) -> Dict[str, Tuple[str, Path, dict]]:
    """Every row of ``plan`` ((module key, row, what it computes)) on ``ctx``'s market whose part is not complete for
    its stamp (its identity, what, the code's blob ids, this module's, the versions, the data served, the holes):
    ``compute(work, row, stamp)`` in study 2's fork pool, one module at a time, the code hashed before and after each
    batch (a change marks the batch incomplete and stops). Returns {row id: (key, part, stamp)}."""
    root = D.parts_root(pre.study_dir)
    D2._clean_tmp(root / job)
    sym = ctx.symbol
    hid = D.holes_id(holes)
    out: Dict[str, Tuple[str, Path, dict]] = {}
    for key in D.MODULE_KEYS:
        items = [(v, what) for k, v, what in plan if k == key]
        if not items:
            continue
        vs = [v for v, _ in items]
        stamps = [D2._stamp(job, v, pre.snap.run_blobs(key), data, pre.snap.env, holes=hid, exam=pre.exam_blob, **what)
                  for v, what in items]
        paths = [D2.part_path(pre.study_dir, job, key, sym, v.id) for v in vs]
        for v, p, st in zip(vs, paths, stamps):
            out[v.id] = (key, p, st)
        todo = [i for i in range(len(vs)) if not D2.part_ok(paths[i], stamps[i])]
        if not todo:
            continue
        pre.snap.check(f" (before {job} {sym} {key})")
        if before_warm is not None:                  # after the cache clear of the module before (see below)
            before_warm(key, ctx, [vs[i] for i in todo])
        D._warm(ctx, pre.modules[key], [vs[i] for i in todo])
        if any(GROSS in stamps[i]["costs"] for i in todo):
            ctx.mk.costed(GROSS)
        err: Optional[BaseException] = None
        try:
            D2._pool(D._Work(job, key, pre.modules[key], ctx, vs, paths, stamps, compute, holes), todo, pre.workers,
                     pre.log)
        except BaseException as e:  # noqa: BLE001 - re-raised below, after the code check
            err = e
        try:
            pre.snap.check(f" (while {job} {sym} {key} ran)")
        except D.CodeChangedError:
            for i in todo:
                D2._drop_part(paths[i])
            raise
        if err is not None:
            raise err
        ctx.cache.clear()
    return out


def _bodies(entries: Mapping[object, Tuple[str, Path, dict]], sink: Optional[Callable[[pd.DataFrame], None]] = None
            ) -> Dict[object, dict]:
    """The parts of ``entries``, read (each must be complete for its stamp). ``sink``: each part's trades are handed
    to it and dropped from the part, so that memory holds one part's trades at a time."""
    out = {}
    for k, (key, path, stamp) in entries.items():
        if not D2.part_ok(path, stamp):
            raise D.RunError(f"{k}: its part is not complete (run the command again)")
        try:
            body = D2.read_part(path)
        except D.PartError:
            D2._drop_part(path)
            raise
        if sink is not None and "trades" in body:
            if len(body["trades"]):
                sink(body["trades"])
            body["trades"] = pd.DataFrame(columns=list(EXAM_TRADE_COLS))
        out[k] = body
    return out


def _exam_holes(hz: Optional[Mapping[str, np.ndarray]], mk) -> Optional[np.ndarray]:
    """The holes ``hole_trades`` counts on the exam's market (3.7): DATA.md's (holes.csv, to its load end) and, past
    2026-11-13, those tradeiq3_data.holes finds on the market served (the same rule), longer than an hour."""
    h = D._holes_served(hz, mk)
    if h is None:
        return None
    end_s = int(mk.end_s)
    if end_s <= S.PREFREEZE_END_S:
        return h
    fresh = DATA.holes(mk.symbol, mk.t, S.PREFREEZE_END_S, end_s)
    fresh = fresh[fresh["seconds"] > D.HOLE_MIN_S]
    extra = np.asarray(list(zip(fresh["start_s"], fresh["end_s"])), np.int64).reshape(-1, 2)
    allh = np.unique(np.concatenate([np.asarray(h, np.int64).reshape(-1, 2), extra]), axis=0)
    allh = allh[np.argsort(allh[:, 0], kind="stable")]
    allh.setflags(write=False)
    return allh


# ───────────────────────────── the checks before anything is computed (3.3, 3.6, 7.5 item 3) ─────────────────────────

def frozen_inputs_check(study_dir: Path, fz, skip: Iterable[str] = ()) -> List[str]:
    """The files FINALISTS.md was frozen from against the sha256 it records (``skip``: names not compared): the
    problems, by file name (none: an empty list)."""
    if not fz.inputs:
        return ["FINALISTS.md records no sha256 of its inputs"]
    skip = set(skip)
    out = []
    for name, sha in fz.inputs.items():
        if name in skip:
            continue
        p = Path(study_dir) / name
        if not p.exists():
            out.append(f"{name} is missing")
        elif SEL._sha256(p) != sha:
            out.append(f"{name} differs from the file FINALISTS.md was frozen from")
    return out


def _exam_of_record(study_dir: Path, info_name: str, snap, exam_blob: Mapping[str, str]) -> None:
    """An exam (or re-score) of record is never overwritten by other code (study 2's rule): the result code and this
    module's blob against its info file's."""
    p = Path(study_dir) / info_name
    if not p.exists() or p.stat().st_size <= 1:
        return
    inf = pd.read_csv(p, dtype=str, keep_default_na=False)
    if not len(inf):
        return
    rec = {c: str(inf[c].iloc[0]) for c in inf.columns if c.startswith("blob ")}
    keys = list(snap.result_keys()) + list(exam_blob)
    now = {**snap.blobs, **exam_blob}
    diff = sorted(k[5:] for k in keys if rec.get(k) is not None and rec.get(k) != now.get(k))
    if diff:
        raise FileExistsError(f"{info_name}: computed with other code ({', '.join(diff)}): the exam of record is never "
                              "overwritten. Move its files aside to compute it again")


def git_blob_id(body: bytes) -> str:
    """The git blob id of ``body`` (what ``git hash-object`` prints; the code identity of 7.5 item 3)."""
    return hashlib.sha1(b"blob %d\0" % len(body) + body).hexdigest()


def _git_object(blob: str) -> Optional[bytes]:
    """The content of the git blob ``blob`` from this repository's objects (``git cat-file blob``, read-only), checked
    against its id; None without git, or when the repository does not hold it."""
    if not re.fullmatch(r"[0-9a-f]{40}", str(blob)):
        return None
    try:
        body = subprocess.run(["git", "cat-file", "blob", str(blob)], cwd=D.REPO_ROOT, capture_output=True,
                              check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    return body if git_blob_id(body) == blob else None


def _instant(x) -> bool:
    try:
        S.s_of(x)
    except (ValueError, TypeError, OverflowError):
        return False
    return True


def _str_names(tree: ast.Module) -> Dict[str, str]:
    """The module's top-level names bound to a string constant (``GOLD, BTC = "XAUUSDm", "BTCUSDm"``), to label the
    pinned dicts' keys (labels only: the comparison is of the code itself)."""
    out: Dict[str, str] = {}
    for node in tree.body:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1):
            continue
        t, v = node.targets[0], node.value
        pairs = list(zip(t.elts, v.elts)) if isinstance(t, ast.Tuple) and isinstance(v, ast.Tuple) else [(t, v)]
        for a, b in pairs:
            if isinstance(a, ast.Name) and isinstance(b, ast.Constant) and isinstance(b.value, str):
                out[a.id] = b.value
    return out


def _label(key: ast.AST, names: Mapping[str, str]) -> str:
    if isinstance(key, ast.Constant):
        return str(key.value)
    if isinstance(key, ast.Name):
        return names.get(key.id, key.id)
    return ast.unparse(key)


def _pinned(source: str) -> Optional[Tuple[List[str], str, Dict[str, List[Tuple[str, str]]]]]:
    """The shim's source without its pinned data ends: (its lines outside the top-level assignments of ``PINNED``,
    its AST with the instants of those dicts blanked, their (market, instant) entries in order); None when it does
    not parse, a name of ``PINNED`` is not bound once at the top level, or its value is not a dict display whose
    every value is a string instant."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    names = _str_names(tree)
    cut, values = set(), {}
    for node in tree.body:
        name = None
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
            name = node.target.id
        if name not in PINNED:
            continue
        d = node.value
        if name in values or not isinstance(d, ast.Dict) or any(k is None for k in d.keys):
            return None
        entries = []
        for k, x in zip(d.keys, d.values):
            if not (isinstance(x, ast.Constant) and isinstance(x.value, str) and _instant(x.value)):
                return None
            entries.append((_label(k, names), x.value))
            x.value = None                              # only the instants may differ
        values[name] = entries
        cut.update(range(node.lineno - 1, node.end_lineno))
    if set(values) != set(PINNED):
        return None
    rest = [x for i, x in enumerate(source.split("\n")) if i not in cut]
    return rest, ast.dump(tree), values


def data_end_moves(frozen: str, now: str) -> Optional[List[str]]:
    """
    PREREG 2.1 and 3.1 (reading 24): what a forward re-score moved in the shim. ``now`` (the shim's source) must be
    ``frozen`` (FINALISTS.md's blob of it) but for the instants of its two top-level dicts of ``PINNED`` (DATA_END,
    LAST_TICK): the same text outside those two assignments, line for line (comments included), and the same code,
    the dicts' keys and their order included; every value a string instant. Returns the entries moved ('DATA_END
    XAUUSDm 2026-11-26 -> 2027-02-14'; none: an empty list); None when anything else differs.
    """
    a, b = _pinned(frozen), _pinned(now)
    if a is None or b is None or a[0] != b[0] or a[1] != b[1]:
        return None
    out = []
    for name in PINNED:
        out += [f"{name} {k} {x} -> {y}" for (k, x), (_k, y) in zip(a[2][name], b[2][name]) if x != y]
    return out


def _shim_moves(fz, snap) -> Tuple[Optional[List[str]], str]:
    """A re-score's shim against FINALISTS.md's blob (reading 24): (the data ends it moved, '') when it differs only
    in DATA_END and LAST_TICK (``data_end_moves``; its frozen text from git's objects); (None, why) otherwise."""
    key = "blob " + SHIM_NAME
    was, now = fz.blobs.get(key), snap.blobs.get(key)
    files = list(dict.fromkeys(f for fs in snap.files.values() for f in fs if Path(f).name == SHIM_NAME))
    if not was or not now or len(files) != 1:
        return None, "FINALISTS.md or the code snapshot holds no single blob of it"
    p = Path(files[0]) if Path(files[0]).is_absolute() else Path(D.REPO_ROOT) / files[0]
    body = p.read_bytes()
    if git_blob_id(body) != now:
        return None, "it changed after the code snapshot was taken"
    old = _git_object(was)
    if old is None:
        return None, (f"FINALISTS.md's blob {was} is not in this repository's git objects (git cat-file), so a moved "
                      "data end cannot be told from other code")
    try:
        moved = data_end_moves(old.decode("utf-8"), body.decode("utf-8"))
    except UnicodeDecodeError:
        moved = None
    if moved is None:
        return None, ("it differs from FINALISTS.md's blob outside the instants of DATA_END and LAST_TICK (every other "
                      "line, their keys and their order must be the frozen blob's, and every value a string instant)")
    return (moved or ["DATA_END, LAST_TICK: their layout only (no entry moved)"]), ""


def _preflight(study_dir: Optional[Path], modules, counts, loader, holes, allow_code_change: bool, workers: int,
               what: str, log, rescore: bool = False) -> Pre:
    """3.6, 3.3 and 7.5 item 3, before anything is computed: both freezes, the guard's folder, the test options on the
    study folder, FINALISTS.md's inputs, code and versions, its champions as the selection the files give, and the
    data served to 2026-11-13. Differences refuse unless ``allow_code_change``; they are kept in ``changes``. A
    re-score (``rescore``) takes the shim's moved data ends as FINALISTS.md's code (2.1, reading 24), kept in
    ``changes['data_end']``."""
    S.require_both_frozen(what)
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    if study_dir.resolve() != Path(S.STUDY_DIR).resolve():
        raise ExamError(f"{what}: {study_dir}: the exam is written only to the study folder the guard reads "
                        f"({S.STUDY_DIR})")
    modules = D.find_modules() if modules is None else dict(modules)
    D._refuse_test_options(study_dir, what, modules, counts, loader, holes)
    workers = D.check_workers(workers)
    fz = SEL.read_frozen(study_dir)
    changes: Dict[str, List[str]] = {}
    changes["inputs"] = frozen_inputs_check(study_dir, fz, DATA_FILES if rescore else ())
    snap = D.CodeSnapshot.take(modules)
    changes["code"] = D.code_changes(fz.blobs, snap.blobs, snap.result_keys())
    changes["env"] = sorted(k[4:] for k, v in snap.env.items() if fz.env.get(k) != v)
    why = ""
    if rescore:
        changes["data_end"] = []
        if SHIM_NAME in changes["code"]:
            moved, why = _shim_moves(fz, snap)
            if moved is not None:
                changes["code"] = [c for c in changes["code"] if c != SHIM_NAME]
                changes["data_end"] = moved
    if changes["inputs"] and not allow_code_change:
        raise D2.FrozenInputsError(f"{what}: " + "; ".join(changes["inputs"]) + " (FINALISTS.md's sha256): restore the "
                                   "frozen files, or pass --allow-code-change to record the differences")
    if (changes["code"] or changes["env"]) and not allow_code_change:
        raise D.CodeChangedError(f"{what}: {', '.join(changes['code'] + changes['env'])} differ from the code and "
                                 "versions FINALISTS.md records"
                                 + (f" ({SHIM_NAME}: {why}; a re-score takes a shim that differs only in its pinned "
                                    "data ends, DATA_END and LAST_TICK, 2.1)" if why else "")
                                 + ". Restore them, or pass --allow-code-change to compute with these (recorded in the "
                                 "info file and the report)")
    sel = SEL.selection(study_dir, modules, counts)
    if [tuple(x) for x in sel.roles] != [tuple(x) for x in fz.roles]:
        raise ExamError(f"{what}: FINALISTS.md's champions are not the selection run's files give now "
                        "(tradeiq3_select.selection): nothing is examined")
    info = D.read_run_info(study_dir)
    moved = [] if rescore else SEL.store_span_changes(info)
    moved += D.data_check(study_dir, symbols=SYMBOLS, loader=loader, holes=holes, log=log)
    changes["data"] = moved
    if moved and not allow_code_change:
        raise ExamError(f"{what}: the data served to 2026-11-13 differ from run_info.csv ({'; '.join(moved)}): the "
                        "exam reads the data the selection was made on (7.5 item 3)")
    hz, source = D.holes_for(study_dir, holes)
    blob = D2.blobs_of([EXAM_FILE])
    pre = Pre(study_dir, modules, counts, fz, sel, snap, blob, changes, bool(allow_code_change), hz, source, loader,
              workers, log)
    pre.focus = focus_rows(fz.roles, sel.vmap)
    return pre


# ───────────────────────────── 7.5 item 2: the rechecks ─────────────────────────────

CHECK_COLUMNS = ("check", "scope", "vid", "window", "run", "cut", "result", "differs")
CUT_CHECK = "the run again on the market cut at its end equals its scores on the full market, every column (7.5 item 2)"
END_CHECK = "d, v and dv again on the data to the data end equal results_run.csv's text, every column (7.5 item 2)"
DATA_END_CHECK = ("the shim is FINALISTS.md's but for the data ends a forward re-score moves (DATA_END, LAST_TICK; "
                  "2.1, 3.1)")


def _text_of(rows: Sequence[Mapping[str, object]], columns: Sequence[str]) -> pd.DataFrame:
    return D2._as_str_frame(pd.DataFrame(list(rows)), columns)


def recheck(full: Mapping[str, dict], cut: Mapping[Tuple[str, str, int], dict], ref: Optional[pd.DataFrame],
            scope: Mapping[str, str]) -> pd.DataFrame:
    """
    7.5 item 2's comparisons: each run of each row on its market cut at the run's end (``cut``: {(row, window, run):
    the cut job's part}) against the same run on the full market (``full``: {row: the exam job's part}), and each row's
    d, v and dv again on the data to the data end (its part's ``recheck``) against ``ref`` (results_run.csv read as
    text, indexed by row id and window). The same text in every column; ``scope`` {row: 'champion', 'matched row' or
    'every row'}. One line per comparison (``CHECK_COLUMNS``).
    """
    out = []
    for (vid, win, k), body in cut.items():
        mine = [r for r in full[vid]["run_rows"] if r["window"] == win and int(r["run"]) == int(k)]
        theirs = body["run_rows"]
        cols = list(dict.fromkeys([c for r in mine + theirs for c in r]))
        if not mine:
            out.append(dict(zip(CHECK_COLUMNS, (CUT_CHECK, scope.get(vid, ""), vid, win, k, "", False,
                                                "no run on the full market"))))
            continue
        a, b = _text_of(mine, cols), _text_of(theirs, cols)
        differs = [c for c in cols if c not in ("vid", "window", "run") and not (a[c].values == b[c].values).all()]
        out.append(dict(zip(CHECK_COLUMNS, (CUT_CHECK, scope.get(vid, ""), vid, win, int(k), str(theirs[0]["end"]),
                                            not differs, ", ".join(differs)))))
    if ref is not None:
        cols = list(ref.columns)
        idx = ref.set_index(["vid", "window"])
        for vid, body in full.items():
            rows = body.get("recheck") or []
            if not rows:
                continue
            again = _text_of(rows, cols).set_index("window", drop=False)
            for w in again.index:
                if (vid, w) not in idx.index:
                    out.append(dict(zip(CHECK_COLUMNS, (END_CHECK, scope.get(vid, ""), vid, w, "", "data end", False,
                                                        f"{D.RESULTS_FILE} has no row {w}"))))
                    continue
                want, got = idx.loc[(vid, w)], again.loc[w]
                differs = [c for c in cols if c not in ("vid", "window") and str(got[c]) != str(want[c])]
                out.append(dict(zip(CHECK_COLUMNS, (END_CHECK, scope.get(vid, ""), vid, w, "", "data end",
                                                    not differs, ", ".join(differs)))))
    return pd.DataFrame(out, columns=list(CHECK_COLUMNS))


def _ref_text(study_dir: Path) -> pd.DataFrame:
    return pd.read_csv(Path(study_dir) / D.RESULTS_FILE, dtype=str, keep_default_na=False)


# ───────────────────────────── one symbol's market: the rows on their windows ─────────────────────────────

@dataclass
class WindowPlan:
    """One symbol's windows (their runs, examinable (data), how) and each row's examinability on them."""
    windows: Dict[str, Tuple[List[Tuple[str, str]], bool, str]]
    exm: Dict[Tuple[str, str], Tuple[bool, str]]


def _plan_of(pre: Pre, ctx, rows: Sequence[Tuple[str, object]], windows: Sequence[str], tables, kline: Optional[dict]
             ) -> WindowPlan:
    """The runs of ``windows`` and every row's examinability there: DATA.md's, fwd's by ``forward_examinability``,
    C7's rows without a word on e1 and e2 (6.10), and every row of a window the data rule leaves not examinable."""
    runs_tab, ex_map = tables
    sym = ctx.symbol
    wins = {w: window_runs(runs_tab, sym, w) for w in windows}
    exm: Dict[Tuple[str, str], Tuple[bool, str]] = {}
    for w in windows:
        runs, data_ok, _ = wins[w]
        if w == "fwd":
            base = {}
            for _k, v in rows:
                if (v.id, "v") not in ex_map:
                    raise D.DataOrderError(f"{v.id}: no examinability on v in DATA.md's {DATA.FILES['rows']}")
                base[v.id] = ex_map[(v.id, "v")]
            got = forward_examinability(ctx, [v for _k, v in rows], runs[0][0], runs[-1][1], base,
                                        None if kline is None else bool(kline["passes"]))
            exm.update({(vid, w): x for vid, x in got.items()})
            continue
        for _k, v in rows:
            if (v.id, w) not in ex_map:
                raise D.DataOrderError(f"{v.id} {w}: not in DATA.md's {DATA.FILES['rows']} (run tradeiq3_data part2"
                                       f"{' with --end' if w in RESCORE_WINDOWS else ''}; PREREG 2.4)")
            ok, word = ex_map[(v.id, w)]
            if not data_ok or not runs:
                ok, word = False, "not examinable (data)"
            if ok and is_c7(v.params) and w not in C7_WINDOWS:
                ok, word = False, C7_WORD
            exm[(v.id, w)] = (bool(ok), str(word) if not ok else "")
    return WindowPlan(wins, exm)


def _gated(plan: WindowPlan, rows: Sequence[Tuple[str, object]], kline: Optional[dict], window: str) -> None:
    """A re-score's 2.3 gate: BTC's rows that read the Binance volume are not re-scored when the klines' check fails."""
    if kline is None or kline["passes"]:
        return
    for _k, v in rows:
        if any(C.get(r.key).volume and r.volume == "auto" for r in C.reads_of(v)):
            plan.exm[(v.id, window)] = (False, NOT_RESCORED)


def _windows_what(plan: WindowPlan, vid: str, windows: Sequence[str], cut: Sequence[str]) -> List[dict]:
    out = []
    for w in windows:
        runs, _ok, _how = plan.windows[w]
        if not plan.exm[(vid, w)][0]:
            continue
        out.append({"window": w, "start": runs[0][0], "end": runs[-1][1], "runs": [list(x) for x in runs],
                    "per_run": w in cut})
    return out


def _span(symbol: str, window: str) -> Tuple[str, str]:
    return S.window_span3(window, symbol)


def _market(pre: Pre, symbol: str):
    loader_fn = pre.loader or D._load_default
    mk = loader_fn(symbol, None)
    if not isinstance(mk, S.TMarket3) or mk.symbol != symbol:
        raise TypeError(f"the loader gave {mk!r} for {symbol} (a tradeiq3_market.TMarket3 is needed)")
    return mk


def _give_placebo_rates(full_ctx, cut_ctx, rows) -> None:
    """VS-P (PREREG 6.7) keeps each flip with p = triangles / flips of its symbol, timeframe and side on ``dv``. A
    market cut at an exam window's end (7.5 item 2) does not hold all of ``dv``, so ``tradeiq3_rules_vst`` refuses to
    compute those rates there and asks for the full market's (``use_placebo_rates``, its reading V6 (f)). Give the cut
    Context the full market's rates for every (timeframe, volume) a VS-P row of ``rows`` reads; other rows read
    nothing of this. The rates are dv's by definition, so the recheck compares the same row."""
    from . import tradeiq3_rules_vst as RV
    done = set()
    for key, v in rows:
        p = dict(getattr(v, "params", None) or {})
        if key != "vst" or p.get("rule") != "VS-P":
            continue
        tf, volume = v.tf, p.get("volume", "auto")
        if (tf, volume) in done:
            continue
        done.add((tf, volume))
        RV.use_placebo_rates(cut_ctx, tf, RV.placebo_rates(full_ctx, tf, volume), volume)


def _placebo_hook(full_ctx) -> Callable[[str, object, list], None]:
    """The ``before_warm`` hook of a cut job: ``_job`` clears the Context's cache after every module, so VS-P's rates
    are given to the cut Context right before each module's warm, not once before the job (entry 12)."""
    def hook(key: str, cut_ctx, rows: list) -> None:
        _give_placebo_rates(full_ctx, cut_ctx, [(key, v) for v in rows])
    return hook


def _symbol_pass(pre: Pre, symbol: str, rows: Sequence[Tuple[str, object]], windows: Sequence[str],
                 cut_windows: Sequence[str], costs: Sequence[float], clean: bool, recheck_rows: bool, job: str,
                 tables, rescore_window: Optional[str] = None, extra=None) -> dict:
    """One symbol: its market to the data end, the plan of its windows, the job of ``rows`` on it, the cut jobs (each
    run of ``cut_windows`` on a market cut at its end), buy-and-hold on each window's runs, and what the market served
    (its identity, the klines' check)."""
    t0 = time.time()
    mk = _market(pre, symbol)
    if rescore_window is not None and int(mk.end_s) < S.s_of(_span(symbol, rescore_window)[1]):
        raise RescoreError(f"rescore {rescore_window}: {symbol}'s market is served to {S.utc(mk.end_s)}, before the "
                           f"window's end {_span(symbol, rescore_window)[1]} (PREREG 3.1)")
    ctx = S.Context3(mk)
    kline = klines_check(ctx, until=_span(symbol, rescore_window)[1] if rescore_window else None) \
        if symbol == BTC else None
    plan = _plan_of(pre, ctx, rows, windows, tables, kline)
    if rescore_window is not None:
        _gated(plan, rows, kline, rescore_window)
    holes = _exam_holes(pre.hz, mk)
    data = D.data_identity(mk, real=pre.loader is None)
    what = []
    for key, v in rows:
        ws = _windows_what(plan, v.id, windows, cut_windows if recheck_rows else ())
        what.append((key, v, {"windows": ws, "costs": [float(c) for c in costs], "clean": bool(clean),
                              "recheck": bool(recheck_rows), "recheck_windows": list(RECHECK_WINDOWS)}))
    full = _job(pre, job, ctx, what, _compute_rows, holes, data)
    cut: Dict[Tuple[str, str, int], Tuple[str, Path, dict]] = {}
    if recheck_rows:
        for w in cut_windows:
            if w not in plan.windows:
                continue
            runs, _ok, _how = plan.windows[w]
            todo = [(k, v) for k, v in rows if plan.exm[(v.id, w)][0]]
            if not todo:
                continue
            for n, (a, z) in enumerate(runs, 1):
                if S.s_of(z) >= int(mk.end_s):
                    continue                                    # the market ends there: nothing to cut
                cm = C.cut_market(mk, z)
                cctx = S.Context3(cm)
                chold = _exam_holes(pre.hz, cm)                 # the same rule as the full market's, to the cut
                plan_c = [(k, v, {"window": w, "run": n, "start": a, "end": z, "costs": [float(c) for c in costs]})
                          for k, v in todo]
                got = _job(pre, f"{job}_cut_{w}_{n}", cctx, plan_c, _compute_cut, chold,
                           D.data_identity(cm, real=False), before_warm=_placebo_hook(ctx))
                cut.update({(vid, w, n): e for vid, e in got.items()})
                del cctx, cm
                gc.collect()
    bh = []
    for w in windows:
        runs, ok, how = plan.windows[w]
        if not runs:
            continue
        for c in costs:
            bh.append({"symbol": symbol, "window": w, "start": runs[0][0], "end": runs[-1][1], "cost": float(c),
                       **S.buy_and_hold_runs3(mk, runs, float(c)), "runs": _runs_text(runs)})
    spread = []
    if extra == "spread":
        for w in CUT_WINDOWS:
            if symbol in S.WINDOWS.get(w, {}):
                a, z = _span(symbol, w)
                spread.append(S.spread_diagnostic3(mk, a, z, "4H"))
    runs_rows = [{"symbol": symbol, "window": w, "run": n, "start": a, "end": z, "years": _years([(a, z)]),
                  "examinable_data": bool(plan.windows[w][1]), "rule": plan.windows[w][2]}
                 for w in windows for n, (a, z) in enumerate(plan.windows[w][0], 1)]
    info = {**data, "klines_check": "" if kline is None else ("pass" if kline["passes"] else "fail"),
            **({} if kline is None else {f"klines_{k}": x for k, x in kline.items() if k != "passes"}),
            "rows": len(rows), "holes_n": "" if holes is None else int(len(holes)),
            "seconds": round(time.time() - t0, 1)}
    del ctx, mk
    gc.collect()
    return {"plan": plan, "full": full, "cut": cut, "bh": bh, "spread": spread, "runs": runs_rows, "info": info,
            "kline": kline}


# ───────────────────────────── the exam's rows: words, labels, buy-and-hold (7.6, 7.7) ─────────────────────────────

def _bh_index(bh: Sequence[Mapping[str, object]]) -> Dict[Tuple[str, str, float], Mapping[str, object]]:
    return {(str(r["symbol"]), str(r["window"]), float(r["cost"])): r for r in bh}


def _row_frame(pre: Pre, focus: Sequence[Focus], windows_of: Callable[[str], Sequence[str]],
               passes: Mapping[str, dict], void: Iterable[str], failed: Iterable[str] = ()) -> pd.DataFrame:
    """exam.csv (or rescore_<w>.csv): one line per examined row and window, with the matched row's figures, the legs
    and words at x1.0, at x0 and without hole and flagged trades, the labels, buy-and-hold and the exam verdict.
    ``void``: the void champions; ``failed``: the rows whose own recheck failed (a matched row's included). The lines
    of both have lookahead_ok False (reading 11)."""
    void, failed = set(void), set(failed)
    qual = pre.sel.qual.set_index("vid")
    bodies, plans, bh = {}, {}, {}
    for s, got in passes.items():
        bodies.update(got["bodies"])
        plans[s] = got["plan"]
        bh.update(_bh_index(got["bh"]))
    pooled = {(vid, r["window"]): r for vid, b in bodies.items() for r in b["rows"]}
    cleans = {(vid, r["window"]): r for vid, b in bodies.items() for r in b["clean"]}
    out = []
    words: Dict[str, Dict[str, str]] = {}
    for f in focus:
        v, s = f.v, f.v.symbol
        p = v.params
        if s not in plans:
            continue
        plan = plans[s]
        for w in windows_of(s):
            runs, _ok, _how = plan.windows[w]
            a, z = (runs[0][0], runs[-1][1]) if runs else _span(s, w)
            ok, xword = plan.exm[(f.vid, w)]
            base = {**v.ident(), "window": w, "start": a, "end": z, "runs": _runs_text(runs), "n_runs": len(runs)}
            row = dict(pooled.get((f.vid, w), base)) if ok else base
            rec = D._row_of(f.key, row, bodies[f.vid] if f.vid in bodies else {"legs": 1, "lanes": 0})
            q = qual.loc[f.vid] if f.vid in qual.index else None
            rec.update({"role": f.role, "champion_rank": "" if q is None else q.champion_rank,
                        "rank": "" if q is None else q["rank"], "vst_rank": "" if q is None else q.vst_rank,
                        "matched_of": " ".join(f.matched_of), "weight": weight_of(s, w),
                        "required": w in REQUIRED[s], "years": _years(runs) if runs else math.nan,
                        "examinable": bool(ok)})
            own = f.matched == f.vid
            m = pooled.get((f.matched, w))
            mc = cleans.get((f.matched, w))
            if ok and m is None and not own:
                raise ExamError(f"{f.vid} {w}: its matched row {f.matched} was not scored there (it must be "
                                "examinable wherever the row is, 3.5)")
            mrow = row if own else m
            rec.update({"matched_net": _f(mrow.get("net")) if ok else math.nan,
                        "matched_profit_dd": _f(mrow.get("profit_dd")) if ok else math.nan,
                        "matched_trades": _f(mrow.get("trades")) if ok else math.nan,
                        "matched_r14_per_trade": _f(mrow.get("r14_per_trade")) if ok else math.nan,
                        "matched_r14_per_year": _f(mrow.get("r14_per_year")) if ok else math.nan,
                        "matched_r14_per_year_x0": _f(mrow.get("r14_per_year_x0", math.nan)) if ok else math.nan})
            if ok:
                al = absolute_leg(row["net"], row["profit_dd"])
                rl = None if own else relative_leg(row["r14_per_year"], m["r14_per_year"])
                word = word_of(al, rl)
                if "net_x0" in row:
                    al0 = absolute_leg(row["net_x0"], row["profit_dd_x0"])
                    rl0 = None if own else relative_leg(row["r14_per_year_x0"], m.get("r14_per_year_x0"))
                    word0 = word_of(al0, rl0)
                else:
                    al0, rl0, word0 = "", "", ""
                c = cleans.get((f.vid, w))
                if c is not None:
                    cm = c if own else mc
                    cal = absolute_leg(c["net_clean"], c["profit_dd_clean"])
                    crl = None if own else relative_leg(c["r14_per_year_clean"],
                                                        (cm or {}).get("r14_per_year_clean", m["r14_per_year"]))
                    cword = word_of(cal, crl)
                else:
                    cal, crl, cword = "", "", ""
            else:
                al = rl = al0 = rl0 = cal = crl = ""
                word = word0 = cword = xword
                c = None
            rec.update({"absolute_leg": al, "relative_leg": "" if rl is None else rl, "word": word,
                        "absolute_leg_x0": al0, "relative_leg_x0": "" if rl0 is None else rl0, "word_x0": word0})
            for k in ("dropped_clean", "dropped_hole_clean", "dropped_flagged_clean", "reproduced_clean",
                      *(f"{x}_clean" for x in CLEAN_KEYS)):
                rec[k] = (c or {}).get(k, "")
            rec.update({"absolute_leg_clean": cal, "relative_leg_clean": "" if crl is None else crl,
                        "word_clean": cword})
            b = bh.get((s, w, 1.0))
            if ok and b is not None:
                tim = _f(row.get("time_in_mkt"))
                bm = tim * _f(b["bh_net"])
                rec.update({"bh_net": _f(b["bh_net"]), "bh_max_dd": _f(b["bh_max_dd"]),
                            "bh_profit_dd": _f(b["bh_profit_dd"]),
                            "bh_absolute_leg": absolute_leg(b["bh_net"], b["bh_profit_dd"]),
                            "bh_exposure_matched_net": bm,
                            "net_above_exposure_matched": bool(math.isfinite(bm) and _f(row["net"]) > bm),
                            "pdd_above_bh": bool(math.isfinite(_f(row["profit_dd"])) and
                                                 math.isfinite(_f(b["bh_profit_dd"])) and
                                                 _f(row["profit_dd"]) > _f(b["bh_profit_dd"]))})
                rec["edge_over_bh"] = bool(word == PASSES and rec["pdd_above_bh"])
            else:
                rec.update({k: "" for k in ("bh_net", "bh_max_dd", "bh_profit_dd", "bh_absolute_leg",
                                            "bh_exposure_matched_net", "net_above_exposure_matched", "pdd_above_bh",
                                            "edge_over_bh")})
            trades = row.get("trades") if ok else math.nan
            labs = labels_of(s, v.tf, v.family, str(p.get("side")), str(p.get("filter")), w, word, trades,
                             rec["years"], signal=str(p.get("signal", "")))
            rec.update({"not_clean": NOT_CLEAN in labs, "soft_leak": SOFT_LEAK in labs, "thin": THIN in labs,
                        "thin_minimum": thin_minimum(v.tf, rec["years"]) if ok else math.nan,
                        "short_window": SHORT in labs, "labels": "; ".join(labs)})
            r14 = _r14_of(bodies.get(f.vid), w) if ok else np.zeros(0)
            rec["r14_se"] = float(np.std(r14, ddof=1) / math.sqrt(len(r14))) if len(r14) > 1 else math.nan
            words.setdefault(f.vid, {})[w] = word
            out.append(rec)
    for rec in out:
        f_void = rec["vid"] in void
        rec["lookahead_ok"] = not (f_void or rec["vid"] in failed)
        rec["verdict"] = "" if rec["role"] == ROLE_MATCHED else exam_verdict(rec["symbol"], words[rec["vid"]], f_void)
    df = pd.DataFrame(out)
    if not len(df):
        return df
    lead = (list(D.IDENT_COLS) + ["status", "matched", "role", "champion_rank", "rank", "vst_rank", "matched_of",
                                  "window", "weight", "required", "start", "end", "runs", "n_runs", "years",
                                  "examinable", "word", "verdict", "lookahead_ok", "absolute_leg", "relative_leg",
                                  "labels", "net", "profit_dd", "max_dd", "trades", "r14_per_year", "r14_per_trade",
                                  "matched_r14_per_year", "matched_r14_per_trade", "bh_net", "bh_profit_dd",
                                  "edge_over_bh"])
    lead = [c for c in lead if c in df.columns]
    return df[lead + [c for c in df.columns if c not in lead]]


def _r14_of(body: Optional[dict], window: str) -> np.ndarray:
    if body is None or not len(body["trades"]):
        return np.zeros(0)
    t = body["trades"]
    x = t[(t.window == window) & (t.cost.astype(float) == 1.0)]["r14"].to_numpy(np.float64)
    return x[np.isfinite(x)]


# ───────────────────────────── the exam (7.6) ─────────────────────────────

def _scope(focus: Sequence[Focus]) -> Dict[str, str]:
    return {f.vid: ("matched row" if f.role == ROLE_MATCHED else "champion") for f in focus}


def _voids(checks: pd.DataFrame, focus: Sequence[Focus]) -> List[str]:
    """7.5 item 2: the champions that failed a recheck, or whose matched row did (reading 11)."""
    bad = {str(v) for v, ok in zip(checks.vid, checks.result) if not _truthy(ok)}
    out = []
    for f in focus:
        if f.role == ROLE_MATCHED:
            continue
        if f.vid in bad or f.matched in bad:
            out.append(f.vid)
    return out


def _void_rows(pre: Pre, failed: Iterable[str]) -> List[str]:
    """The base rate's void rows (reading 11): those whose recheck failed (``failed``) and every gold and BTC row
    whose matched Supertrend row is among them (its relative leg reads that row), as a champion's rule has it."""
    failed = {str(v) for v in failed}
    spread = {v.id for _k, v in pre.sel.pairs if v.symbol in SYMBOLS and C.matched_id(v) in failed}
    return sorted(failed | spread)


def _lookahead_text(failed: Iterable[str], void: Sequence[str], checks: str, what: str) -> str:
    """LookAheadError's message: the rows whose rechecks failed and the champions they make void."""
    return (f"look-ahead: the rechecks of {', '.join(sorted(set(failed)))} failed ({checks}: a run changed on a market "
            f"cut at its end, or d / v / dv on the data to the data end): {what} of {', '.join(void)} are {VOID}")


def _info_frame(pre: Pre, infos: Sequence[Mapping[str, object]], what: str, extra: Mapping[str, object]
                ) -> pd.DataFrame:
    inf = pd.DataFrame(list(infos))
    inf["written_utc"] = D._now()
    inf["command"] = what
    inf["finalists_sha256"] = SEL._sha256(pre.study_dir / D.FINALISTS_MD)
    r2 = Path(S.ROUND2_DIR) / D.FINALISTS_MD
    inf["round2_finalists_sha256"] = SEL._sha256(r2) if r2.exists() else "(round 2 abandoned)"
    for k, v in extra.items():
        inf[k] = v
    for k in ("inputs", "code", "env", "data") + (("data_end",) if "data_end" in pre.changes else ()):
        inf[f"{k}_changed"] = "; ".join(pre.changes.get(k, []))
    inf["code_as_frozen"] = not (pre.changes.get("code") or pre.changes.get("env"))
    if "data_end" in pre.changes:                       # a re-score: the shim's data ends moved (2.1, reading 24)
        inf["data_end_moved"] = bool(pre.changes["data_end"])
    inf["allow_code_change"] = pre.allow_code_change
    inf["holes"] = pre.holes_source
    for k, v in {**pre.snap.env, **pre.snap.blobs, **pre.exam_blob}.items():
        inf[k] = v
    return inf


def _general_checks(pre: Pre) -> List[dict]:
    rows = [dict(zip(CHECK_COLUMNS, ("both FINALISTS.md frozen (3.3, 3.6)", "inputs", "", "", "", "", True, ""))),
            dict(zip(CHECK_COLUMNS, ("FINALISTS.md's champions are the selection the frozen files give (7.4)",
                                     "inputs", "", "", "", "", True, "")))]
    for k, what in (("inputs", "the files FINALISTS.md records equal their sha256 (7.5 item 3)"),
                    ("code", "the result code is FINALISTS.md's (7.5 item 3)"),
                    ("env", "the versions are FINALISTS.md's (7.5 item 3)"),
                    ("data", "the data served to 2026-11-13 equal run_info.csv's (7.5 item 3)")):
        got = pre.changes.get(k, [])
        rows.append(dict(zip(CHECK_COLUMNS, (what, "inputs", "", "", "", "", not got,
                                             ("allowed: " if got and pre.allow_code_change else "") + "; ".join(got)))))
    if "data_end" in pre.changes:                       # a re-score: the shim's data ends it moved (2.1, reading 24)
        moved = pre.changes["data_end"]
        rows.append(dict(zip(CHECK_COLUMNS, (DATA_END_CHECK, "inputs", "", "", "", "", True,
                                             ("moved: " + "; ".join(moved)) if moved else ""))))
    return rows


def _write(df: pd.DataFrame, path: Path, columns: Optional[Sequence[str]] = None) -> None:
    D.write_csv(df if columns is None or len(df) else pd.DataFrame(columns=list(columns)), path)


def exam(study_dir: Optional[Path] = None, modules: Optional[Mapping[str, object]] = None, counts=None,
         workers: int = 2, loader=None, holes=None, do_base_rate: bool = True, recheck_every_row: bool = True,
         allow_code_change: bool = False, log=print) -> Dict[str, pd.DataFrame]:
    """
    PREREG 7.6's exam, after both freezes (3.6), with FINALISTS.md's inputs, code and versions (7.5 item 3; other ones
    only with ``allow_code_change``, recorded). Every champion, finalist and the VST information champion, with its
    matched Supertrend row, on every exam window of its symbol it is examinable on (e1, e2 for gold, e0, fwd; 3.5), on
    the window's runs (3.7), at x1.0, x1.5, x2.0 and x0 (4.3); 7.5 item 2's rechecks first (the runs on markets cut at
    their ends, d / v / dv on the data to the data end; a champion that fails is void); the legs, words, exam verdicts
    and labels (7.6), buy-and-hold beside each (7.7) -> exam.csv, exam_trades.csv.gz, exam_buy_and_hold.csv,
    exam_runs.csv, exam_checks.csv, exam_info.csv, exam_spread.csv. Then, unless ``do_base_rate`` is False, the base
    rate (``base_rate``, 7.7; ``recheck_every_row``: every row's rechecks too). EXAM.md last. Raises LookAheadError
    after writing when a champion is void.
    """
    pre = _preflight(study_dir, modules, counts, loader, holes, allow_code_change, workers, "exam", log)
    _exam_of_record(pre.study_dir, FILES["info"], pre.snap, pre.exam_blob)
    d = pre.study_dir
    tables = (runs_table(d), examinability(d))
    passes, infos, checks = {}, [], []
    for s in SYMBOLS:
        mine = [f for f in pre.focus if f.v.symbol == s]
        if not mine:
            continue
        got = _symbol_pass(pre, s, [(f.key, f.v) for f in mine], EXAM_WINDOWS[s], CUT_WINDOWS, FOCUS_COSTS, True,
                           True, JOB_EXAM, tables, extra="spread")
        got["bodies"] = _bodies(got["full"])
        got["cut_bodies"] = _bodies(got["cut"])
        passes[s] = got
        infos.append({"symbol": s, **got["info"]})
        log(f"  exam {s}: {len(mine)} rows examined ({got['info']['seconds']:.0f} s)")
    pre.snap.check(" (during the exam)")
    ref = _ref_text(d)
    scope = _scope(pre.focus)
    rc = [recheck(g["bodies"], g["cut_bodies"], ref, scope) for g in passes.values()]
    chk = pd.concat(rc, ignore_index=True) if rc else pd.DataFrame(columns=list(CHECK_COLUMNS))
    void = _voids(chk, pre.focus)
    failed = _failed(chk, ("champion", "matched row"))
    ex = _row_frame(pre, pre.focus, lambda s: EXAM_WINDOWS[s], passes, void, failed)
    general = pd.DataFrame(_general_checks(pre), columns=list(CHECK_COLUMNS))
    allchk = pd.concat([general, chk], ignore_index=True)
    trades = [b["trades"] for g in passes.values() for b in g["bodies"].values() if len(b["trades"])]
    _write(ex, d / FILES["exam"])
    D.write_csv(pd.concat(trades, ignore_index=True).reindex(columns=list(EXAM_TRADE_COLS)) if trades else
                pd.DataFrame(columns=list(EXAM_TRADE_COLS)), d / FILES["trades"])
    D.write_csv(pd.DataFrame([r for g in passes.values() for r in g["bh"]], columns=list(BH_EXAM_COLS)),
                d / FILES["bh"])
    D.write_csv(pd.DataFrame([r for g in passes.values() for r in g["runs"]], columns=list(RUNS_COLS)),
                d / FILES["runs"])
    D.write_csv(allchk, d / FILES["checks"])
    D.write_csv(pd.DataFrame([r for g in passes.values() for r in g["spread"]]), d / FILES["spread"])
    D.write_csv(_info_frame(pre, infos, "exam", {"base_rate": do_base_rate, "recheck_every_row": recheck_every_row}),
                d / FILES["info"])
    D.write_text(exam_md(d), d / FILES["md"])
    log(f"exam: {len([f for f in pre.focus if f.role != ROLE_MATCHED])} champions examined, {len(void)} void -> "
        f"{d / FILES['exam']}")
    out = {"exam": ex, "checks": allchk}
    if do_base_rate:
        out.update(_base_rate(pre, recheck_every_row, tables))
    D.write_text(exam_md(d), d / FILES["md"])
    if void:
        raise LookAheadError(_lookahead_text(failed, void, FILES["checks"], "the verdicts"))
    return out


BH_EXAM_COLS = ("symbol", "window", "start", "end", "cost", "bh_net", "bh_max_dd", "bh_profit_dd", "bh_runs", "runs")
RUNS_COLS = ("symbol", "window", "run", "start", "end", "years", "examinable_data", "rule")


# ───────────────────────────── the base rate (7.7) ─────────────────────────────

BASE_SETS = ("all rows", "selectable rows", "VST information rows", "not-eligible rows", "qualifiers", "champions",
             "finalists", "selectable qualifiers", "selectable non-qualifiers")
BASE_COLUMNS = ("symbol", "window", "rows", "n", "void", "passes", "beats", "makes_money", "fails", "passes_share",
                "beats_share", "makes_money_share", "fails_share", "null_share")


def _base_rows(pre: Pre, passes: Mapping[str, dict], void: Iterable[str],
               windows_of: Mapping[str, Sequence[str]]) -> pd.DataFrame:
    """results_exam.csv (or a re-score's results): every gold and BTC row on every window of ``windows_of`` (7.7):
    its scores where it is examinable, the legs (the relative one in R14 against its matched row on the same runs)
    and the word; the word alone where it is not examinable ('not examinable (...)', C7's no word); 'void
    (look-ahead)' for a row of ``void`` (its recheck failed, or its matched row's did: ``_void_rows``, reading 11)."""
    void = set(void)
    out = []
    for s, got in passes.items():
        bodies = got["bodies"]
        plan = got["plan"]
        pooled = {(vid, r["window"]): r for vid, b in bodies.items() for r in b["rows"]}
        for key, v in got["rows"]:
            p = v.params
            mid = C.matched_id(v)
            for w in windows_of[s]:
                runs, _ok, _how = plan.windows[w]
                ok, xword = plan.exm[(v.id, w)]
                a, z = (runs[0][0], runs[-1][1]) if runs else _span(s, w)
                base = {**v.ident(), "window": w, "start": a, "end": z, "runs": _runs_text(runs), "n_runs": len(runs)}
                row = dict(pooled.get((v.id, w), base)) if ok else base
                rec = D._row_of(key, row, bodies.get(v.id, {"legs": 1, "lanes": 0}))
                rec["weight"] = weight_of(s, w)
                rec["years"] = _years(runs) if runs else math.nan
                rec["examinable"] = bool(ok)
                if ok:
                    own = mid == v.id
                    m = row if own else pooled.get((mid, w))
                    if m is None:
                        raise ExamError(f"{v.id} {w}: its matched row {mid} was not scored there (3.5)")
                    al = absolute_leg(row["net"], row["profit_dd"])
                    rl = None if own else relative_leg(row["r14_per_year"], m["r14_per_year"])
                    word = VOID if v.id in void else word_of(al, rl)
                    rec.update({"matched_r14_per_year": _f(m["r14_per_year"]), "absolute_leg": al,
                                "relative_leg": "" if rl is None else rl, "word": word})
                else:
                    rec.update({"matched_r14_per_year": math.nan, "absolute_leg": "", "relative_leg": "",
                                "word": xword})
                labs = labels_of(s, v.tf, v.family, str(p.get("side")), str(p.get("filter")), w, rec["word"],
                                 row.get("trades") if ok else math.nan, rec["years"], signal=str(p.get("signal", "")))
                rec.update({"labels": "; ".join(labs), "lookahead_ok": v.id not in void})
                out.append(rec)
    df = pd.DataFrame(out)
    if not len(df):
        return df
    lead = list(D.IDENT_COLS) + ["status", "matched", "window", "weight", "start", "end", "runs", "n_runs", "years",
                                 "examinable", "word", "absolute_leg", "relative_leg", "matched_r14_per_year",
                                 "labels", "lookahead_ok"]
    return df[lead + [c for c in df.columns if c not in lead]]


NOT_SCORES = set(D.IDENT_COLS) | {"vid", "window", "weight", "start", "end", "runs", "n_runs", "years", "examinable",
                                  "word", "absolute_leg", "relative_leg", "matched_r14_per_year", "labels",
                                  "lookahead_ok", "legs", "lanes", "status", "matched"}


def _same_value(a, b) -> bool:
    """Two cells of the CSV files the same: the same text, or the same number (both empty or NaN counts as the
    same)."""
    sa, sb = str(a), str(b)
    if sa == sb:
        return True
    try:
        fa, fb = float(sa), float(sb)
    except ValueError:
        return False
    return (math.isnan(fa) and math.isnan(fb)) or fa == fb


def _counts(words: Sequence[str]) -> Dict[str, object]:
    n = len(words)
    k = {w: sum(1 for x in words if x == w) for w in WORDS}
    out = {"n": n, "passes": k[PASSES], "beats": k[BEATS], "makes_money": k[MAKES], "fails": k[FAILS]}
    for c, w in (("passes_share", PASSES), ("beats_share", BEATS), ("makes_money_share", MAKES),
                 ("fails_share", FAILS)):
        out[c] = k[w] / n if n else math.nan
    return out


def base_rate_table(results: pd.DataFrame, qual: pd.DataFrame, bh: pd.DataFrame,
                    windows_of: Mapping[str, Sequence[str]] = None) -> pd.DataFrame:
    """
    7.7's base rate (information): per symbol and window of ``windows_of`` (default ``BASE_WINDOWS``: the exam's
    e1, e2, e0 and fwd; gold also 'e1 and e2', the rows with a word on both), the count and share of each word among
    the rows with a word there (``BASE_SETS``: all rows, the selectable, VST information and not-eligible rows by 7.2's
    status, the qualifiers, champions (the VST information champion included, 7.6, 7.8; reading 17) and finalists of
    qualification.csv, and the test of the selection: the selectable qualifiers against the selectable rows that do not
    qualify), and buy-and-hold by its absolute leg on the window's runs. ``void``: the rows left out because a recheck
    failed (theirs or their matched row's). ``null_share``: 7.8's rate with no edge.
    """
    windows_of = BASE_WINDOWS if windows_of is None else windows_of
    q = qual.set_index("vid")
    rows = []
    b1 = bh[bh.cost.astype(float) == 1.0] if len(bh) else bh
    for s in SYMBOLS:
        r = results[results.symbol == s] if len(results) else results
        if not len(r):
            continue
        by_w = {w: r[r.window == w].set_index("vid") for w in windows_of[s]}
        wins = list(windows_of[s]) + (["e1 and e2"] if s == GOLD and {"e1", "e2"} <= set(by_w) else [])
        for w in wins:
            if w == "e1 and e2":
                a, b = by_w["e1"].word, by_w["e2"].word
                ids = [v for v in a.index if v in b.index and a[v] in WORDS and b[v] in WORDS]
                word = {v: PASSES if (a[v] == PASSES and b[v] == PASSES) else FAILS for v in ids}
                nvoid = sum(1 for v in a.index if a[v] == VOID or (v in b.index and b[v] == VOID))
            else:
                g = by_w[w]
                word = {v: x for v, x in g.word.items() if x in WORDS}
                nvoid = int((g.word == VOID).sum())
            st = {v: str(q.status_7_2.get(v, "")) for v in word}
            qu = {v: _truthy(q.qualifies.get(v, False)) for v in word}
            sets = {
                "all rows": list(word),
                "selectable rows": [v for v in word if st[v] == SEL.SELECTABLE],
                "VST information rows": [v for v in word if st[v] == SEL.VST_INFO],
                "not-eligible rows": [v for v in word if st[v] == SEL.NOT_ELIGIBLE],
                "qualifiers": [v for v in word if qu[v]],
                "champions": [v for v in word if _truthy(q.champion.get(v, False))
                              or _truthy(q.vst_champion.get(v, False))],
                "finalists": [v for v in word if _truthy(q.finalist.get(v, False))],
                "selectable qualifiers": [v for v in word if st[v] == SEL.SELECTABLE and qu[v]],
                "selectable non-qualifiers": [v for v in word if st[v] == SEL.SELECTABLE and not qu[v]],
            }
            null = NULL_GOLD_BOTH if w == "e1 and e2" else NULL_WINDOW
            for name in BASE_SETS:
                rows.append({"symbol": s, "window": w, "rows": name, "void": nvoid if name == "all rows" else "",
                             **_counts([word[v] for v in sets[name]]), "null_share": null})
            if w == "e1 and e2":
                legs = []
                for ww in ("e1", "e2"):
                    x = b1[(b1.symbol == s) & (b1.window == ww)] if len(b1) else b1
                    legs.append(bool(len(x)) and absolute_leg(x.bh_net.iloc[0], x.bh_profit_dd.iloc[0]))
                bw = [PASSES if all(legs) else FAILS]
            else:
                x = b1[(b1.symbol == s) & (b1.window == w)] if len(b1) else b1
                bw = [PASSES if absolute_leg(x.bh_net.iloc[0], x.bh_profit_dd.iloc[0]) else FAILS] if len(x) else []
            rows.append({"symbol": s, "window": w, "rows": "buy-and-hold (its absolute leg)", "void": "",
                         **_counts(bw), "null_share": ""})
    return pd.DataFrame(rows, columns=list(BASE_COLUMNS))


def _every_row(pre: Pre, windows_of: Mapping[str, Sequence[str]], cut_windows: Sequence[str],
               recheck_every_row: bool, job: str, tables, trades_name: Callable[[str], str],
               rescore_window: Optional[str] = None) -> Tuple[Dict[str, dict], pd.DataFrame]:
    """Every gold and BTC row of the grid on the windows of ``windows_of`` it is examinable on, at the three costs
    (``job``'s parts), and with ``recheck_every_row`` 7.5 item 2's rechecks of every row (each run of
    ``cut_windows`` on a market cut at its end; d, v and dv on the data to the data end). The trades go to one file
    per window (``trades_name``), written part by part. Returns the passes per symbol and the recheck lines (scope
    'every row')."""
    passes = {}
    wins = list(dict.fromkeys(w for s in SYMBOLS for w in windows_of.get(s, ())))
    streams = {w: D._CsvStream(pre.study_dir / trades_name(w), EXAM_TRADE_COLS) for w in wins}

    def sink(tr: pd.DataFrame) -> None:
        for w, st in streams.items():
            st.add(tr[tr.window == w].reindex(columns=list(EXAM_TRADE_COLS)))
    try:
        for s in SYMBOLS:
            rows = [(k, v) for k, v in pre.sel.pairs if v.symbol == s]
            if not rows:
                continue
            got = _symbol_pass(pre, s, rows, windows_of[s], cut_windows, COSTS, False, recheck_every_row, job,
                               tables, rescore_window=rescore_window)
            got["bodies"] = _bodies(got["full"], sink)
            got["cut_bodies"] = _bodies(got["cut"])
            got["rows"] = rows
            passes[s] = got
            pre.log(f"  {job} {s}: {len(rows)} rows ({got['info']['seconds']:.0f} s)")
        for st in streams.values():
            st.close()
    except BaseException:
        for st in streams.values():
            st.abort()
        raise
    pre.snap.check(f" (during {job})")
    if not recheck_every_row:
        return passes, pd.DataFrame(columns=list(CHECK_COLUMNS))
    ref = _ref_text(pre.study_dir)
    rc = [recheck(g["bodies"], g["cut_bodies"], ref, {k: "every row" for k in g["bodies"]}) for g in passes.values()]
    return passes, (pd.concat(rc, ignore_index=True) if rc else pd.DataFrame(columns=list(CHECK_COLUMNS)))


def _failed(chk: pd.DataFrame, scopes: Sequence[str]) -> set:
    """The rows whose look-ahead recheck failed among the lines of ``scopes``."""
    if not len(chk):
        return set()
    x = chk[chk.check.isin([CUT_CHECK, END_CHECK]) & chk.scope.isin(list(scopes))]
    return {str(v) for v, ok in zip(x.vid, x.result) if not _truthy(ok)}


def _same_as_focus(res: pd.DataFrame, focus_path: Path) -> List[str]:
    """The champions' (and matched rows') lines of the every-row results against their focus file's (exam.csv or
    rescore_<w>.csv): every score column both hold, by value (lines without scores make pandas write an integer
    column as floats, so the text alone could differ). Returns the differences (none: an empty list)."""
    ex = pd.read_csv(focus_path, dtype=str, keep_default_na=False)
    if not len(ex) or not len(res):
        return []
    rr = D2._as_str_frame(res, list(res.columns))
    keys = [c for c in rr.columns if c in ex.columns and c not in NOT_SCORES]
    ex_i = ex.set_index(["vid", "window"])
    out = []
    for (vid, w), r in rr.set_index(["vid", "window"]).iterrows():
        if (vid, w) in ex_i.index and _truthy(ex_i.loc[(vid, w), "examinable"]):
            bad = [c for c in keys if not _same_value(r[c], ex_i.loc[(vid, w), c])]
            if bad:
                out.append(f"{vid} {w}: {', '.join(bad[:5])}")
    return out


def window_file(window: str) -> str:
    """``results_<window>.csv``: every gold and BTC row's scored line on one exam or re-score window."""
    return f"results_{window}.csv"


def _write_windows(d: Path, res: pd.DataFrame, windows: Sequence[str]) -> None:
    """``results_<w>.csv`` per window: the lines of ``res`` that hold scores (the row examinable there), in
    results_run.csv's column order first (its identity, window, start, end, scores, legs, lanes, status, matched),
    then the exam's own columns (the runs, the weight, the legs and the word)."""
    ref = list(pd.read_csv(Path(d) / D.RESULTS_FILE, nrows=0).columns)
    for w in windows:
        g = res[(res.window == w) & res.examinable.astype(bool)] if len(res) else res
        cols = [c for c in ref if c in res.columns] + [c for c in res.columns if c not in ref]
        _write(g.reindex(columns=cols), Path(d) / window_file(w), cols)


def _write_every_row(d: Path, passes: Mapping[str, dict], recheck_run: str, recheck_cut: str) -> None:
    """The every-row pass's d / v / dv again and its runs on the cut markets (its trades are written as its parts are
    read, ``_every_row``)."""
    again = [r for g in passes.values() for b in g["bodies"].values() for r in (b.get("recheck") or [])]
    if again:
        D.write_csv(_text_of(again, list(_ref_text(d).columns)), d / recheck_run)
    cut_rows = [r for g in passes.values() for b in g["cut_bodies"].values() for r in b["run_rows"]]
    if cut_rows:
        D.write_csv(pd.DataFrame(cut_rows), d / recheck_cut)


def _every_row_checks(old: pd.DataFrame, chk: pd.DataFrame, differs: Sequence[str], recheck_every_row: bool,
                      focus_name: str) -> pd.DataFrame:
    """The check lines after an every-row pass: the earlier lines but every-row ones, the consistency line, the
    switch, the every-row rechecks."""
    old = old[old.scope.astype(str) != "every row"] if len(old) else pd.DataFrame(columns=list(CHECK_COLUMNS))
    new = [dict(zip(CHECK_COLUMNS, (f"the champions' rows of every row's results equal {focus_name}'s (the same scores "
                                    "at x1.0, x1.5 and x2.0)", "every row", "", "", "", "", not differs,
                                    "; ".join(differs))))]
    if not recheck_every_row:
        new.append(dict(zip(CHECK_COLUMNS, ("every row's rechecks of 7.5 item 2 (switched off: --no-recheck)",
                                            "every row", "", "", "", "", True, "not run"))))
    return pd.concat([old, pd.DataFrame(new, columns=list(CHECK_COLUMNS)), chk], ignore_index=True)


def _base_rate(pre: Pre, recheck_every_row: bool, tables) -> Dict[str, pd.DataFrame]:
    """The base rate after the verdicts (7.7): every gold and BTC row (``exam_base`` parts) on every exam window it is
    examinable on (e1, e2, e0 and fwd), at the three costs; with ``recheck_every_row`` 7.5 item 2's rechecks for every
    row; a row the champions' rechecks found looking ahead is void too, and so is every row whose matched Supertrend
    row is void (reading 11); the champions' rows here must equal exam.csv's."""
    d = pre.study_dir
    if not (d / FILES["exam"]).exists():
        raise ExamError("the base rate comes after the verdicts (7.7): run `exam` first")
    passes, chk = _every_row(pre, BASE_WINDOWS, CUT_WINDOWS, recheck_every_row, JOB_BASE, tables,
                             lambda w: f"trades_exam_{w}.csv.gz")
    old = pd.read_csv(d / FILES["checks"], dtype=str, keep_default_na=False) if (d / FILES["checks"]).exists() \
        else pd.DataFrame(columns=list(CHECK_COLUMNS))
    void = _void_rows(pre, _failed(chk, ("every row",)) | _failed(old, ("champion", "matched row")))
    res = _base_rows(pre, passes, void, BASE_WINDOWS)
    _write(res, d / FILES["results"])
    _write_windows(d, res, EXAM_WINDOWS[GOLD])
    _write_every_row(d, passes, FILES["recheck_run"], FILES["recheck_cut"])
    bh = pd.DataFrame([r for g in passes.values() for r in g["bh"]], columns=list(BH_EXAM_COLS))
    br = base_rate_table(res, pre.sel.qual, bh, BASE_WINDOWS)
    D.write_csv(br, d / FILES["base"])
    differs = _same_as_focus(res, d / FILES["exam"])
    D.write_csv(_every_row_checks(old, chk, differs, recheck_every_row, FILES["exam"]), d / FILES["checks"])
    pre.log(f"base rate: {len(res)} lines, {len(void)} rows void -> {d / FILES['base']}")
    if differs:
        raise ExamError("the champions' rows of results_exam.csv differ from exam.csv's (exam_checks.csv)")
    return {"results_exam": res, "base_rate": br, "base_checks": chk}


def base_rate(study_dir: Optional[Path] = None, modules: Optional[Mapping[str, object]] = None, counts=None,
              workers: int = 2, loader=None, holes=None, recheck_every_row: bool = True,
              allow_code_change: bool = False, log=print) -> Dict[str, pd.DataFrame]:
    """PREREG 7.7's base rate on its own (after ``exam``, which writes the verdicts first): every gold and BTC row on
    every exam window it is examinable on, the same legs and words, the shares per set, and (unless
    ``recheck_every_row`` is False) every row's rechecks of 7.5 item 2. Resumes from the parts; EXAM.md again."""
    pre = _preflight(study_dir, modules, counts, loader, holes, allow_code_change, workers, "base rate", log)
    _exam_of_record(pre.study_dir, FILES["info"], pre.snap, pre.exam_blob)
    out = _base_rate(pre, recheck_every_row, (runs_table(pre.study_dir), examinability(pre.study_dir)))
    D.write_text(exam_md(pre.study_dir), pre.study_dir / FILES["md"])
    return out


# ───────────────────────────── the forward re-scores (3.1) ─────────────────────────────

def _rescore_files(window: str) -> Dict[str, str]:
    return {"rows": f"rescore_{window}.csv", "trades": f"rescore_{window}_trades.csv.gz",
            "bh": f"rescore_{window}_buy_and_hold.csv", "checks": f"rescore_{window}_checks.csv",
            "info": f"rescore_{window}_info.csv", "md": f"RESCORE_{window}.md",
            "results": f"rescore_{window}_results.csv", "base": f"rescore_{window}_base_rate.csv",
            "trades_all": f"rescore_{window}_trades_all.csv.gz",
            "recheck_run": f"rescore_{window}_recheck_run.csv", "recheck_cut": f"rescore_{window}_recheck_cut.csv"}


def _logged(study_dir: Path, window: str) -> bool:
    """3.1: the re-score is logged in DEVIATIONS.md before it runs: a heading of it names the window."""
    p = Path(study_dir) / "DEVIATIONS.md"
    if not p.exists():
        return False
    pat = re.compile(r"^#+ .*(?<![\w-])" + re.escape(window) + r"(?![\w-])", re.MULTILINE)
    return bool(pat.search(p.read_text(encoding="utf-8")))


def rescore(window: str, study_dir: Optional[Path] = None, modules: Optional[Mapping[str, object]] = None,
            counts=None, workers: int = 2, loader=None, holes=None, do_base_rate: bool = True,
            recheck_every_row: bool = True, allow_code_change: bool = False, now=None, log=print) -> pd.DataFrame:
    """
    PREREG 3.1's forward re-score of ``window`` (fwd-1 or fwd-2) at its fixed date, information-weighted (7.6):
    refused before its end (``now``, UTC), on a market served short of it, without a DEVIATIONS.md heading that names
    it, and without DATA.md's runs and examinability of the window (2.4: part 1 and 2 again with --end). The klines'
    check of 2.3 gates BTC's rows that read the Binance volume. FINALISTS.md's rows and their matched rows on the
    window's runs at x1.0, x1.5, x2.0 and x0, with the cut recheck at the window's end and d / v / dv on the new data
    end, the words, labels and buy-and-hold -> rescore_<w>.csv and its siblings; then (``do_base_rate``) every row's
    words there (C7's included, 6.10), the shares of 7.7 and (``recheck_every_row``) every row's rechecks ->
    rescore_<w>_results.csv, rescore_<w>_base_rate.csv; RESCORE_<w>.md last. Raises LookAheadError after writing.
    The shim's data ends moved by the re-score's logged entry (2.1: DATA_END and LAST_TICK, its only difference from
    FINALISTS.md's blob) are FINALISTS.md's code, recorded as moved (reading 24); any other code change needs
    ``allow_code_change``.
    """
    if window not in RESCORE_WINDOWS:
        raise ValueError(f"{window}: a forward re-score is one of {', '.join(RESCORE_WINDOWS)} (PREREG 3.1)")
    what = f"rescore {window}"
    S.require_both_frozen(what)
    end = max(S.s_of(_span(s, window)[1]) for s in SYMBOLS)
    t_now = pd.Timestamp.now(tz="UTC") if now is None else pd.Timestamp(now)
    t_now = t_now.tz_localize("UTC") if t_now.tzinfo is None else t_now
    if int(t_now.value // 1_000_000_000) < end:
        raise RescoreError(f"{what}: refused before {S.utc(end)}, the window's end (PREREG 3.1: it is scored at the "
                           "first store refresh whose data end is at or after its end)")
    d = Path(S.STUDY_DIR if study_dir is None else study_dir)
    if not _logged(d, window):
        raise RescoreError(f"{what}: DEVIATIONS.md has no heading that names {window}: each forward re-score is logged "
                           "there before it runs (PREREG 3.1, 2.1)")
    if loader is None:
        short = [s for s in SYMBOLS if S.data_end_s(s) < S.s_of(_span(s, window)[1])]
        if short:
            raise RescoreError(f"{what}: the data end of {', '.join(short)} (tradeiq3_market.DATA_END) is before the "
                               "window's end: refresh the store and move the data end by a logged entry first (2.1)")
    pre = _preflight(study_dir, modules, counts, loader, holes, allow_code_change, workers, what, log, rescore=True)
    files = _rescore_files(window)
    _exam_of_record(pre.study_dir, files["info"], pre.snap, pre.exam_blob)
    tables = (runs_table(pre.study_dir), examinability(pre.study_dir))
    passes, infos = {}, []
    for s in SYMBOLS:
        mine = [f for f in pre.focus if f.v.symbol == s]
        if not mine:
            continue
        got = _symbol_pass(pre, s, [(f.key, f.v) for f in mine], (window,), (window,), FOCUS_COSTS, True, True,
                           f"rescore_{window}", tables, rescore_window=window)
        got["bodies"] = _bodies(got["full"])
        got["cut_bodies"] = _bodies(got["cut"])
        passes[s] = got
        infos.append({"symbol": s, **got["info"]})
    pre.snap.check(f" (during {what})")
    chk = pd.concat([recheck(g["bodies"], g["cut_bodies"], _ref_text(pre.study_dir), _scope(pre.focus))
                     for g in passes.values()], ignore_index=True) if passes else \
        pd.DataFrame(columns=list(CHECK_COLUMNS))
    void = _voids(chk, pre.focus)
    failed = _failed(chk, ("champion", "matched row"))
    rows = _row_frame(pre, pre.focus, lambda s: (window,), passes, void, failed)
    if len(rows):
        rows["verdict"] = ""                       # 3.1, 7.6: information-weighted words, no exam verdict
    dd = pre.study_dir
    _write(rows, dd / files["rows"])
    trades = [b["trades"] for g in passes.values() for b in g["bodies"].values() if len(b["trades"])]
    D.write_csv(pd.concat(trades, ignore_index=True).reindex(columns=list(EXAM_TRADE_COLS)) if trades else
                pd.DataFrame(columns=list(EXAM_TRADE_COLS)), dd / files["trades"])
    D.write_csv(pd.DataFrame([r for g in passes.values() for r in g["bh"]], columns=list(BH_EXAM_COLS)),
                dd / files["bh"])
    allchk = pd.concat([pd.DataFrame(_general_checks(pre), columns=list(CHECK_COLUMNS)), chk], ignore_index=True)
    D.write_csv(allchk, dd / files["checks"])
    D.write_csv(_info_frame(pre, infos, what, {"now": str(t_now), "base_rate": do_base_rate,
                                               "recheck_every_row": recheck_every_row}), dd / files["info"])
    D.write_text(rescore_md(dd, window), dd / files["md"])
    log(f"{what}: {len([f for f in pre.focus if f.role != ROLE_MATCHED])} champions -> {dd / files['rows']}")
    if do_base_rate:
        wins = {s: (window,) for s in SYMBOLS}
        every, echk = _every_row(pre, wins, (window,), recheck_every_row, f"rescore_{window}_base", tables,
                                 lambda w: files["trades_all"], rescore_window=window)
        bad = _void_rows(pre, _failed(echk, ("every row",)) | failed)
        res = _base_rows(pre, every, bad, wins)
        _write(res, dd / files["results"])
        _write_windows(dd, res, (window,))
        _write_every_row(dd, every, files["recheck_run"], files["recheck_cut"])
        bh = pd.DataFrame([r for g in every.values() for r in g["bh"]], columns=list(BH_EXAM_COLS))
        D.write_csv(base_rate_table(res, pre.sel.qual, bh, wins), dd / files["base"])
        differs = _same_as_focus(res, dd / files["rows"])
        D.write_csv(_every_row_checks(allchk, echk, differs, recheck_every_row, files["rows"]), dd / files["checks"])
        D.write_text(rescore_md(dd, window), dd / files["md"])
        if differs:
            raise ExamError(f"the champions' rows of {files['results']} differ from {files['rows']}'s")
    if void:
        raise LookAheadError(_lookahead_text(failed, void, files["checks"], f"the {window} words"))
    return rows


# ───────────────────────────── EXAM.md and RESCORE_<w>.md ─────────────────────────────

_usd, _num, _int, _pct, _md, _code = SEL._usd, SEL._num, SEL._int, SEL._pct, SEL._md, SEL._code


def _read(path: Path, **kw) -> pd.DataFrame:
    if not path.exists() or path.stat().st_size <= 1:
        return pd.DataFrame()
    return pd.read_csv(path, keep_default_na=False, **kw)


def _yes(x) -> str:
    return "yes" if _truthy(x) else "no"


def _info_lines(inf: pd.DataFrame, command: str) -> List[str]:
    if not len(inf):
        return []
    i0 = inf.iloc[0]
    changed = [f"{k}: {i0.get(f'{k}_changed')}" for k in ("code", "env", "inputs", "data")
               if str(i0.get(f"{k}_changed", ""))]
    moved = str(i0.get("data_end_changed", ""))
    return [f"Computed by `python -B -m backtesting.research.tradeiq3 {command}` on {i0.written_utc} (UTC), after both "
            f"freezes: this study's FINALISTS.md (sha256 `{i0.finalists_sha256}`) and round 2's "
            f"(`{i0.round2_finalists_sha256}`) (PREREG 3.3, 3.6). "
            + ("The result code, the versions and the inputs are FINALISTS.md's." if not changed else
               "**Not FINALISTS.md's** (`--allow-code-change`, recorded in the info file): " + "; ".join(changed)
               + ".")
            + (f" The shim's pinned data ends were moved by the re-score's logged entry (PREREG 2.1, 3.1): {moved}. "
               f"Outside its two assignments `DATA_END` and `LAST_TICK` the shim is FINALISTS.md's blob, line for line "
               "(its frozen text read from git's objects)." if moved else "")
            + " Per 0.01 lot after Exness costs (the spread at every fill, one extra spread on every stop fill; no "
              "swap). Each window is scored on the runs DATA.md's data rule leaves (3.7), each a continuous run that "
              "starts flat; its figures are the runs' together.", ""]


def _rule_lines() -> List[str]:
    return ["## The rule (PREREG 7.6)", "",
            f"- **The absolute leg:** net > 0 and P/DD >= {EXAM_MIN_PDD} over the window at x1.0 (a P/DD that does "
            "not exist, no drawdown, fails).",
            "- **The relative leg:** R14 per year at least that of the row's **matched Supertrend row** "
            "(ST|tf|side|F0|X0|S2) on the same runs; a window with no trades has R14 per year 0. R14 = P/L / (k x 2 x "
            "ATR(14) of the signal timeframe at the decision bar), the one unit across rows (4.4).",
            f"- **The words:** '{PASSES}' (both legs), '{BEATS}' (the relative leg only), '{MAKES}' (the absolute leg "
            f"only), '{FAILS}' (neither). A row that is its own matched row passes or fails by the absolute leg alone.",
            "- **What must pass:** a gold champion passes the exam with 'passes' on `e1` and on `e2` (both legs on "
            "`e2` too: no other rule was chosen before `run`, 1.4 question 10); a BTC champion with 'passes' on `e1`. "
            "`e0`, `fwd-1` and `fwd-2` are information-weighted, `fwd` information: their words never turn a pass into "
            "a fail. A required window the data rule makes not examinable cannot be passed (3.7): the champion can at "
            f"most '{EXAM_REMAIN}', and when no required window remains its verdict is '{EXAM_NONE}', which is no "
            "pass.",
            "- **The labels** (none changes a word): 'not a clean test' on `e1` (every 4H row of the ST family and "
            "every 4H row that trades ST's signal, every 1H row with STH, the AG-ST rows; a BTC pass by an ST-family "
            "row rests on an unclean window); 'matched row "
            "not clean' on `e1` (every other 4H row: its baseline is ST's own 4H row); 'soft leak (idea)' on `e1` "
            "(BTC: F1, F2-4H, F2-1D, E200-4H, E200-1D, STH; gold: LO); 'thin' (a pass on fewer trades than 30, 15 on "
            "1D, x the years scored / dv's 5.86); 'short window' (P/DD >= 0.5 is not scaled by length); 'the weaker "
            "merge check (7 days)' on `e0` (3.5 Part 2: only the 7-day offset fits before it); and, as information, "
            "the word gross of spread (x0) and without the trades across a hole or holding a flagged bar.", ""]


def exam_md(study_dir: Path) -> str:
    """EXAM.md from exam.csv, exam_buy_and_hold.csv, exam_checks.csv, exam_info.csv, exam_spread.csv and, once they
    exist, results_exam.csv and base_rate.csv."""
    d = Path(study_dir)
    ex = _read(d / FILES["exam"])
    inf = _read(d / FILES["info"])
    chk = _read(d / FILES["checks"])
    out = ["# TradeIQ video 3 (the Supertrend family): the exam (PREREG 7.6-7.8)", ""]
    out += _info_lines(inf, "exam")
    out += _rule_lines()
    champs = ex[ex.role != ROLE_MATCHED] if len(ex) else ex
    out += ["## The look-ahead checks (PREREG 7.5 item 2)", ""]
    if len(chk):
        la = chk[chk.check.isin([CUT_CHECK, END_CHECK])]
        for scope in ("champion", "matched row", "every row"):
            g = la[la.scope == scope]
            if len(g):
                bad = g[~g.result.map(_truthy)]
                out.append(f"- {scope}: {len(g) - len(bad)} of {len(g)} comparisons the same"
                           + (f"; **different**: {', '.join(sorted(set(bad.vid)))}" if len(bad) else "") + ".")
        skipped = chk[chk.check.str.contains("switched off")]
        if len(skipped):
            out.append("- every row: not run (`--no-recheck`); the champions' are always run.")
        out.append("")
    if len(champs):
        void = sorted(set(champs[champs.verdict == VOID].vid))
        if void:
            out += [f"**Void (look-ahead):** {', '.join(_code(v) for v in void)}: their verdicts are '{VOID}'.", ""]
    out += ["## The verdicts", ""]
    if not len(champs):
        out += ["No champion: no exam.", ""]
    else:
        for s in SYMBOLS:
            g = champs[champs.symbol == s]
            if not len(g):
                continue
            wins = list(EXAM_WINDOWS[s])
            rows = []
            for vid, x in g.groupby("vid", sort=False):
                w = dict(zip(x.window, x.word))
                first = x.iloc[0]
                labs = sorted({lab for v in x.labels for lab in str(v).split("; ") if lab})
                rows.append([first.role, first.family, _code(vid), *[w.get(k, "-") for k in wins], first.verdict,
                             ", ".join(labs) or "-"])
            out += [f"### {NAME.get(s, s)}", "",
                    _md(["Role", "Family", "Row", *wins, "Exam verdict", "Labels"], rows), ""]
            counts = g.drop_duplicates("vid").verdict.value_counts()
            out += [f"{len(g.vid.unique())} rows examined: " + ", ".join(f"{k}: {int(v)}" for k, v in counts.items())
                    + ".", ""]
        rows = []
        for _, r in ex[ex.examinable.map(_truthy)].iterrows():
            rows.append([NAME.get(r.symbol, r.symbol), r.role, _code(r.vid), r.window, r.weight, _int(r.n_runs),
                         _int(r.trades), _usd(r.net), _usd(r.max_dd), _num(r.profit_dd), _num(r.r14_per_year),
                         _num(r.matched_r14_per_year), r.word, r.word_x0 or "-", r.word_clean or "-",
                         _usd(r.bh_net), _num(r.bh_profit_dd), _usd(r.bh_exposure_matched_net),
                         _yes(r.edge_over_bh), r.labels or "-"])
        out += ["## Per window (x1.0; the matched rows included)", "",
                _md(["Symbol", "Role", "Row", "Window", "Weight", "Runs", "Trades", "Net", "Max DD", "P/DD",
                     "R14 / year", "Matched R14 / year", "Word", "Word x0", "Word without hole / flagged trades",
                     "B&H net", "B&H P/DD", "B&H exposure-matched", "Edge over B&H", "Labels"], rows), "",
                "Buy-and-hold beside every verdict (PREREG 7.7): 0.01 lot over the same runs. A pass is evidence of an "
                "edge over holding the market only if the row's P/DD is also above buy-and-hold's ('Edge over B&H'); "
                "otherwise the pass does not tell the two apart. The exposure-matched buy-and-hold is the row's time "
                "in the market x buy-and-hold's net.", ""]
        nx = ex[~ex.examinable.map(_truthy)]
        if len(nx):
            out += ["Not examinable (3.5, 3.7; left out of the base rate): " + "; ".join(
                f"{_code(r.vid)} on {r.window}: {r.word}" for _, r in nx.iterrows()) + ".", ""]
    out += _data_lines(d, champs)
    out += _power_lines(champs)
    out += _base_lines(d)
    sp = _read(d / FILES["spread"])
    if len(sp):
        out += ["## The spread of the sealed windows (PREREG 2.4)", "",
                _md(["Symbol", "Window start", "End", "4H bars", "Median spread / (2 x ATR(14))"],
                    [[r.symbol, str(r.start)[:10], str(r.end)[:10], _int(r.bars), _num(r.median_spread_share, 4)]
                     for _, r in sp.iterrows()]), ""]
    if len(chk):
        gen = chk[chk.scope == "inputs"]
        out += ["## The checks before the exam (PREREG 3.3, 3.6, 7.5 item 3)", "",
                _md(["Check", "Result", "Differs"], [[r.check, _yes(r.result), r.differs or "-"]
                                                     for _, r in gen.iterrows()]), ""]
    out += ["## Files", "",
            f"`{FILES['exam']}`, `{FILES['trades']}`, `{FILES['bh']}`, `{FILES['runs']}`, `{FILES['checks']}`, "
            f"`{FILES['info']}`, `{FILES['spread']}`; the base rate's `{FILES['results']}`, `trades_exam_<window>.csv"
            f".gz`, `{FILES['recheck_run']}`, `{FILES['recheck_cut']}`, `{FILES['base']}`. Scores carry the suffixes "
            "`_x15` (x1.5), `_x2` (x2.0) and `_x0` (gross of spread).", ""]
    return "\n".join(out)


def _data_lines(d: Path, champs: pd.DataFrame) -> List[str]:
    """3.7, as information: per champion and window, the trades across a hole longer than an hour and those that
    hold a flagged bar (listed), and the word without them."""
    if not len(champs):
        return []
    ok = champs[champs.examinable.map(_truthy)]
    rows = [[_code(r.vid), r.window, _int(r.hole_trades), _int(r.flagged_trades), _int(r.dropped_clean),
             _usd(r.net_clean), _num(r.profit_dd_clean), r.word, r.word_clean or "-",
             "yes" if _truthy(r.reproduced_clean) else "no"] for _, r in ok.iterrows()]
    out = ["## The data (PREREG 3.7, information)", "",
           "The trades whose holding spans a hole longer than an hour or holds a flagged bar, and each window's "
           "figures and word without them (the row executed again with the other trades' entries only; 'same trades' "
           "checks that the other trades are unchanged):", "",
           _md(["Champion", "Window", "Across a hole", "Holding a flagged bar", "Left out", "Net without",
                "P/DD without", "Word", "Word without", "Same trades"], rows), ""]
    tr = _read(d / FILES["trades"])
    if len(tr) and "holds_flagged" in tr.columns:
        f = tr[tr.holds_flagged.map(_truthy) & (tr.cost.astype(float) == 1.0) & tr.vid.isin(set(ok.vid))]
        if len(f):
            out += ["The champions' trades that hold a flagged bar (x1.0): " + "; ".join(
                f"{_code(r.vid)} {r.window} {str(r.entry_time)[:16]} to {str(r.exit_time)[:16]}"
                for _, r in f.iterrows()) + ".", ""]
        else:
            out += ["No champion's trade holds a flagged bar.", ""]
    return out


def _power_lines(champs: pd.DataFrame) -> List[str]:
    out = ["## What an exam can show (PREREG 7.8)", "",
           "The plan's expected 4H trades per symbol, from the video's pooled rates, and the standard error of the "
           "mean R per trade in `e1`:", "",
           _md(["Script", "His trades / year", "dv", "e1", "e2 (gold)", "e0 gold / BTC", "His R / trade",
                "SE in e1, at least"],
               [[k, *[_int(x) for x in v[:4]], f"{_int(v[4])} / {_int(v[5])}", _num(v[6]), _num(v[7])]
                for k, v in POWER.items()]), "",
           "**The exam can catch a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R.** With no edge at "
           f"all a window passes about one time in four ({NULL_WINDOW:.0%}), and gold's two windows together about one "
           f"time in twenty ({NULL_GOLD_BOTH:.0%}; {GOLD_BOTH_EDGE[0]:.0%}-{GOLD_BOTH_EDGE[1]:.0%} with the video's "
           "edge). A single pass is weak evidence; the base rate's comparison of the qualifiers with the selectable "
           "rows that do not qualify is the test this exam can make.", ""]
    if not len(champs):
        return out
    rows = []
    for _, r in champs[champs.examinable.map(_truthy)].iterrows():
        rows.append([_code(r.vid), r.window, _int(r.trades), _num(r.r14_per_trade, 3), _num(r.r14_se, 3),
                     _num(r.thin_minimum, 1), _yes(r.thin)])
    out += [_md(["Champion", "Window", "Trades", "R14 / trade", "Its standard error", "Thin below", "Thin"], rows), ""]
    lines = []
    for s in SYMBOLS:
        g = champs[(champs.symbol == s) & (champs.verdict != VOID)]            # a void champion's figures do not count
        for w in EXAM_WINDOWS[s]:
            x = g[(g.window == w) & g.word.isin(WORDS)]
            if len(x):
                lines.append(f"{NAME.get(s, s)} {w}: {int((x.word == PASSES).sum())} of {len(x)} champions pass "
                             f"(about {NULL_WINDOW * len(x):.1f} expected with no edge; void champions left out)")
        if s == GOLD and len(g):
            both = [v for v, x in g.groupby("vid") if dict(zip(x.window, x.word)).get("e1") == PASSES
                    and dict(zip(x.window, x.word)).get("e2") == PASSES]
            n = len([v for v, x in g.groupby("vid") if set(REQUIRED[GOLD]) <= set(x[x.word.isin(WORDS)].window)])
            if n:
                lines.append(f"{NAME[GOLD]} e1 and e2: {len(both)} of {n} champions pass both (about "
                             f"{NULL_GOLD_BOTH * n:.2f} expected with no edge)")
    out += [f"- {x}." for x in lines] + [""]
    return out


def _base_lines(d: Path, name: str = FILES["base"], window: str = "") -> List[str]:
    br = _read(d / name)
    if not len(br):
        return []
    where = f"on `{window}`" if window else "on every exam window it is examinable on"
    out = ["## The base rate (PREREG 7.7, information)", "",
           f"The same legs and words for every gold and BTC row {where} (the relative leg in R14 against its matched "
           "row), the share of each word over the rows with a word there:", ""]
    rows = []
    for _, r in br.iterrows():
        rows.append([NAME.get(r.symbol, r.symbol), r.window, r.rows, _int(r.n), _pct(r.passes_share),
                     _pct(r.beats_share), _pct(r.makes_money_share), _pct(r.fails_share),
                     _int(r.void) if str(r.void) else "-"])
    out += [_md(["Symbol", "Window", "Rows", "N", PASSES, BEATS, MAKES, FAILS, "Void"], rows), ""]
    lines = []
    for (s, w), g in br.groupby(["symbol", "window"], sort=False):
        a = g[g.rows == "selectable qualifiers"]
        b = g[g.rows == "selectable non-qualifiers"]
        if len(a) and len(b):
            lines.append(f"{NAME.get(s, s)} {w}: the selectable qualifiers pass {_pct(a.passes_share.iloc[0])} "
                         f"({_int(a.passes.iloc[0])} of {_int(a.n.iloc[0])}), the selectable rows that do not qualify "
                         f"{_pct(b.passes_share.iloc[0])} ({_int(b.passes.iloc[0])} of {_int(b.n.iloc[0])}); with no "
                         f"edge about {_pct(a.null_share.iloc[0])}")
    out += ["**Does the selection carry out of sample?** (7.7: this comparison, not any single champion's pass, is the "
            "test.)", ""] + [f"- {x}." for x in lines] + [""]
    return out


def rescore_md(study_dir: Path, window: str) -> str:
    """RESCORE_<w>.md: a forward re-score's words (information-weighted, 3.1), a finalist's adverse word first
    (7.6: 'fails' or 'beats Supertrend, but loses': the only clean test went against it)."""
    d = Path(study_dir)
    f = _rescore_files(window)
    rows = _read(d / f["rows"])
    inf = _read(d / f["info"])
    chk = _read(d / f["checks"])
    out = [f"# TradeIQ video 3 (the Supertrend family): the forward re-score `{window}` (PREREG 3.1, 7.6)", ""]
    out += _info_lines(inf, f"rescore {window}")
    champs = rows[rows.role != ROLE_MATCHED] if len(rows) else rows
    adverse = champs[(champs.role == SEL.ROLE_FINALIST) & champs.word.isin([FAILS, BEATS])] if len(champs) else champs
    if len(adverse):
        out += ["## First: the only fully clean test went against these finalists (7.6)", ""]
        out += [f"- {_code(r.vid)} ({NAME.get(r.symbol, r.symbol)}): **{r.word}**." for _, r in adverse.iterrows()]
        out += [""]
    out += [f"`{window}` is information-weighted: its words never turn a pass into a fail, but they bear on the demo "
            "recommendation (3.1, 7.6).", ""]
    if len(rows):
        body = [[NAME.get(r.symbol, r.symbol), r.role, _code(r.vid), _int(r.trades) if str(r.trades) else "-",
                 _usd(r.net) if str(r.net) else "-", _num(r.profit_dd), _num(r.r14_per_year),
                 _num(r.matched_r14_per_year), r.word, r.word_x0 or "-", _usd(r.bh_net), _num(r.bh_profit_dd),
                 r.labels or "-"] for _, r in rows.iterrows()]
        out += [_md(["Symbol", "Role", "Row", "Trades", "Net", "P/DD", "R14 / year", "Matched R14 / year", "Word",
                     "Word x0", "B&H net", "B&H P/DD", "Labels"], body), ""]
    out += _base_lines(d, f["base"], window)
    if len(chk):
        g = chk[chk.check.isin([CUT_CHECK, END_CHECK]) & ~chk.result.map(_truthy)]
        rest = chk[~chk.check.isin([CUT_CHECK, END_CHECK])]
        out += ["## Checks", "", _md(["Check", "Scope", "Row", "Result", "Differs"],
                                     [[r.check, r.scope, _code(r.vid) if r.vid else "-", _yes(r.result),
                                       r.differs or "-"] for _, r in pd.concat([rest, g]).iterrows()]), "",
                f"{int(chk.check.isin([CUT_CHECK, END_CHECK]).sum())} look-ahead comparisons in `{f['checks']}`, "
                f"{len(g)} different (listed above).", ""]
    return "\n".join(out)


# ───────────────────────────── command line ─────────────────────────────

ERRORS = (D.GridError, D.StudyFolderError, D.DataOrderError, D.CodeChangedError, FileExistsError, S.SealedError,
          SEL.SelectError, D2.FrozenInputsError, ExamError)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """``exam``, ``rescore`` and ``exam-md`` (``tradeiq3.py`` is to hand them here with the command's name first)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog="python -B -m backtesting.research.tradeiq3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = {"exam": sub.add_parser("exam", help="PREREG 7.6-7.8: the champions' exam, the base rate, the rechecks -> "
                                             "EXAM.md"),
         "rescore": sub.add_parser("rescore", help="PREREG 3.1: a forward re-score at its fixed date"),
         "exam-md": sub.add_parser("exam-md", help="EXAM.md again from the exam's files")}
    for c in p.values():
        c.add_argument("--study-dir", type=Path, default=None, help="default backtest_results/tradeiq_supertrend")
    for c in (p["exam"], p["rescore"]):
        c.add_argument("--rules", default=None, help="a module (or .py) whose MODULES replaces the rule modules "
                                                     "(tests only)")
        c.add_argument("--workers", type=int, choices=range(1, D.MAX_WORKERS + 1), default=2)
        c.add_argument("--allow-code-change", action="store_true",
                       help="compute with other result code, versions or inputs than FINALISTS.md's (recorded)")
    for c in (p["exam"], p["rescore"]):
        c.add_argument("--no-base-rate", action="store_true", help="the champions only (7.7's base rate later)")
        c.add_argument("--no-recheck", action="store_true",
                       help="no rechecks of 7.5 item 2 for every row (the champions' always run)")
    p["rescore"].add_argument("window", choices=RESCORE_WINDOWS)
    a = ap.parse_args(argv)
    if getattr(a, "rules", None) and (a.study_dir is None or D._is_real(a.study_dir)):
        print(f"StudyFolderError: --rules is for tests: give --study-dir, a folder other than {D.REAL_STUDY_DIR}",
              file=sys.stderr)
        return 2
    study_dir = Path(S.STUDY_DIR if a.study_dir is None else a.study_dir)
    try:
        if a.cmd == "exam-md":
            S.require_both_frozen("exam-md")              # 3.4: it prints the sealed windows' results
            D.write_text(exam_md(study_dir), study_dir / FILES["md"])
            return 0
        modules, counts, loader, holes = D.load_rules(a.rules) if a.rules else (D.find_modules(), None, None, None)
        if a.cmd == "exam":
            exam(study_dir, modules, counts, workers=a.workers, loader=loader, holes=holes,
                 do_base_rate=not a.no_base_rate, recheck_every_row=not a.no_recheck,
                 allow_code_change=a.allow_code_change)
        else:
            rescore(a.window, study_dir, modules, counts, workers=a.workers, loader=loader, holes=holes,
                    do_base_rate=not a.no_base_rate, recheck_every_row=not a.no_recheck,
                    allow_code_change=a.allow_code_change)
    except ERRORS as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
