"""
TradeIQ video 3 (the Supertrend family) on gold and BTC (study 4): the secondary checks. Multiple testing (PREREG
7.9), the placebo entries and the transfer check (7.10), and the comparison tables of 9.1 (the pairs, wins and words of
7.12 behind questions 1-3 of 1.3).

    python -B -m backtesting.research.tradeiq3_secondary multiple-testing [--study-dir DIR] [--rules STUB.py]
    python -B -m backtesting.research.tradeiq3_secondary compare  [--study-dir DIR] [--rules STUB.py] [--exam-results F]
    python -B -m backtesting.research.tradeiq3_secondary placebo  [--study-dir DIR] [--rules STUB.py] [--windows W ..]
                                                                   [--allow-code-change]
    python -B -m backtesting.research.tradeiq3_secondary transfer [--study-dir DIR] [--rules STUB.py]
                                                                   [--allow-code-change]
    python -B -m backtesting.research.tradeiq3_secondary md       [--study-dir DIR]           # SECONDARY.md again

``main`` takes the command's name first, as ``tradeiq3_select.main`` does, so the driver can hand these commands over
(``tradeiq3.HANDOVER``) the way it hands over ``select`` and ``freeze``. The plan is
``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; its sha256 is in ``PREREG.md.sha256``), read with
``DEVIATIONS.md`` (entry 5: duplicates are counted once by multiple testing). The sections this module implements:

* 7.9, multiple testing, per symbol, on the weekly P/L of the ``dv`` runs at x1.0 (weeks from Saturday 00:00 UTC;
  ``weekly_run.csv.gz``'s ``pnl``): Hansen's SPA p-value with White's Reality Check from the same resamples
  (``tradeiq.bootstrap_pvalues``, which reproduces ``silver.spa_test``: studentised, stationary bootstrap, a mean block
  of 8 weeks, 5,000 resamples, seed 20261128, the benchmark flat), over every row run on the symbol and, for
  information, over the selectable rows; the same SPA on each row's weekly P/L minus its matched Supertrend row's
  (information); the deflated Sharpe ratio (the raw weekly Sharpe, study 1's DEVIATIONS 26) of the row with the highest
  ``dv`` weekly Sharpe and of each finalist, with N = every row run on the symbol and the variance (ddof 1) of their raw
  weekly Sharpe ratios, the null variance 1 / (T - 1) beside it, the row's own skewness and kurtosis
  (``multiple_testing``). A duplicate (DEVIATIONS 5; ``qualification.csv``'s ``mt_once`` False) is counted once: it is
  left out of every SPA, Reality Check and deflated Sharpe ratio (N and the variance). The cumulative count of the rows
  and designs run on XAUUSDm and BTCUSDm, each read from its study's own files (studies 1-3, the ladder, FINAL10, this
  study, round 2), a lower bound, with the searches that are not counted row by row listed, and the deflated Sharpe of
  this study's best row at that N with the null variance (``cumulative_count``).
* 7.10, the placebo entries: for every champion (the VST information champion included), on ``dv`` and on each exam
  window it sits (on the window's runs, 3.7), 1,000 placebo sets of one placebo trade per real trade: a decision bar
  drawn uniformly from the bars at which the row could have entered (the next M1 open inside the run, ATR(14) above 0),
  the real trade's side, the stop of the row's stop rule (S2: 2 x ATR(14) of the drawn bar; S0: none; SP: the real
  trade's initial risk in ATR(14) of its decision bar times the drawn bar's ATR(14)), and an exit after the real
  trade's holding in signal bars (``close_gap`` False), at its stop or at the window's end; each executed alone by the
  harness, overlaps allowed; the statistic total R14 at x1.0; p = (1 + #sets with total R14 >= the row's) / 1,001
  (``placebo_p``: a set equal to the row's counts); the draws seeded with ``numpy.random.default_rng([20261128,
  crc32(row id), crc32(window)])``. It runs after the exam (9.2 step 12): the real total R14 is set beside
  results_run.csv's on ``dv`` and beside the exam's own (exam.csv; a re-score's rescore_<w>.csv) on the exam windows,
  and a champion the exam made "void (look-ahead)" is computed all the same and noted so. A call replaces the lines of
  the (row, window) pairs it computes and keeps the others (``placebo``).
* 7.10, the transfer check: after both freezes and the exam, every champion (the VST information champion included)
  unchanged on XAGUSDm, AUDUSDm, NZDUSDm, USDCADm, USDCHFm and US30m over ``tr`` at x1.0 and x2.0, in R; the window
  starts at the first calendar-quarter start at which the row's warm-up fits (3.5) when it does not fit by 2021-01-01;
  the data rule (3.7) applies, on DATA.md part 1's quarters of the market (checked against part 1's own runs); the
  matched Supertrend row's R14 per year beside; "generalises" when the total R is above 0 at x1.0 and at x2.0 on at
  least 4 of the markets examined (6, or 5 where US30m cannot be examined); each market also without the trades that
  hold a flagged bar (information); an ST-family champion's silver row marked "not a clean test"; a champion the exam
  made "void (look-ahead)" noted so (``transfer``).
* 9.1 and 1.3, the comparison tables, with 7.12's pairs, wins and words (``pairs_of``, ``compare_pairs``,
  ``words_table``, ``comparisons``): each script against Supertrend (every row of PPST, RMI, PS, PMAX, SMB, VST and AT
  against the ST row of the same tokens; 7.12 names PPST's and PMAX's), the filters against F0 (the video's, STH, ADX20
  and D50 cross-applied), the EMA against the SMA (C1), the controls (RMI-R, AT-R, VS-H, SNP-X, SMB-CH), volume on
  breakouts (C5), the exits (C6), the two-trend-line test (claim 66's rows: the AG rows and the base set's 4H STH rows,
  against their script's F0 row and its E200, ADX20 and D50 rows), our combinations against the scripts alone (C3, C6,
  C7: each AG or HF200 row against its script's F0 row and against its row with K, one comparison "against K" whatever
  the script's video filter) and long only (C8). A win is strictly more net at x1.0, and separately a strictly higher
  P/DD (a P/DD that does not exist leaves the pair out of that score), counted in ``d`` and in ``v``; the words (study
  1's DEVIATIONS 30): "helps" when the first row's token wins more than half of its pairs on both scores in both halves,
  "does not help" when it wins at most half on both in both, otherwise "mixed" (C1: "the EMA does better than the
  SMA"), per symbol, per timeframe and per script; ``dv`` beside them, and after both freezes ``e1`` and gold's ``e2``,
  as information (a row the exam made void there left out).

The guard (PREREG 3.3, 3.6). ``placebo`` and ``transfer`` score sealed windows and transfer markets: they call
``tradeiq3_market.require_both_frozen`` first and refuse unless this study's folder holds a frozen ``FINALISTS.md``;
they load through ``tradeiq3_market.load3`` only (or a test's loader) and score through the shim's guarded entry
points only (``run_exec3``, ``run_runs3``, ``scores_runs3``), whose own guard refuses every sealed window before both
freezes. ``multiple_testing`` and ``comparisons`` read ``run``'s files (``d``, ``v``, ``dv``: inside the open span) and
compute no profit or loss; the comparisons' ``e1`` and ``e2`` counts are read only after both freezes. Nothing here
calls a loader or a scorer of studies 1-2 or assigns to their modules (``tests/test_tradeiq3_static.py``). ``silver``
is closed to study 4 code (it registers a symbol in the engine's table on import), so its deflated Sharpe functions are
transcribed here verbatim (``expected_max_sr``, ``dsr``; the test compares their syntax trees with silver's).

The code's identity (7.5 item 3). ``placebo`` and ``transfer`` compute results of the frozen rows: as ``exam`` does
(``tradeiq3_exam._preflight``) they refuse result code and versions (Python, numpy, pandas, numba) other than
``FINALISTS.md``'s blob and env lines, a version it does not record counting as other, unless ``allow_code_change``
(then both are recorded in ``secondary_info.csv`` and, for the placebo, on each line). The code is hashed again after
each symbol or market and before the files are written: a file edited while the command runs stops it
(``CodeChangedError``) and nothing is written. Every command that reads ``run``'s or ``select``'s files once
``FINALISTS.md`` exists checks them against the sha256 lines it records, and refuses a ``FINALISTS.md`` that records
none (``frozen_inputs_check``, as the exam's).

Outputs (the study folder)
--------------------------
``multiple-testing``: multiple_testing.csv (per symbol: the SPA and Reality Check rows of both universes and both
                      benchmarks; the deflated Sharpe rows), cumulative_count.csv. They are the one computation of
                      7.9: ``tradeiq3_report`` prints them and checks them against 7.9's settings and the study's own
                      files, and computes none of it (``MT_SPA``, ``MT_DSR``, ``MT_BEST``, ``CUM_THIS``,
                      ``CUM_TOTAL`` and ``CUM_BOTH`` are the words it reads them by).
``placebo``:   placebo.csv (per champion and window: examinable, runs, real trades, total R14 beside results_run.csv's
               (dv) or the exam's (its windows), the pool, p, the placebo totals' median and 5th / 95th percentiles,
               the note 'void (look-ahead)', when the line was written and the code differences allowed then),
               placebo_sets.csv.gz (per set: its trades and total R14). Both are merged: a call replaces the lines of
               the (row, window) pairs it computes and keeps the others.
``transfer``:  transfer_examinable.csv (per champion and market: the start of ``tr`` its warm-up allows, the data rule,
               the reason), transfer.csv (per champion, market, row and cost: the start, the runs, trades, R, R per
               year, R14 per year, the same without the trades that hold a flagged bar, the label and the note),
               transfer_verdicts.csv (per champion: the verdict and the note), and results_tr.csv (the transfer rows in
               results_run.csv's layout: window ``tr``, every score at x1.0 and with ``_x2``, ``r_total_noflag`` /
               ``r_total_noflag_x2``, ``params`` holding ``from_id``; one line per row, ``from_id`` and start).
               ``tradeiq3_report`` reads transfer.csv, transfer_verdicts.csv and placebo.csv (not results_tr.csv).
``compare``:   comparisons.csv (per pair: the two rows' net, P/DD, R14 per year and trades in each window, the wins;
               ``against_filter``, the K of a pair against K), comparisons_words.csv (per kind, token, against and
               level: the counts and the words; ``against_filters``, the Ks a group pools), comparisons_unmatched.csv
               (a row a kind pairs whose counterpart is not in the grid). ``tradeiq3_report`` reads all three.
Every command: secondary_info.csv (what it ran with) and SECONDARY.md (the tables RESULTS.md reads; ``md``).

The API at a glance
-------------------
    multiple_testing(study_dir, B_=5000) -> frame; cumulative_count(study_dir, results_root, mt) -> frame
    spa_pvalues(D, B_, block, seed), weekly_dv(weekly, vids), expected_max_sr(var, N), dsr(sr, T, skew, kurt, sr0)
    placebo(study_dir, modules, counts, loader, windows, n_sets) -> frame; placebo_window(mk, ex, v, window, runs, ...)
    hold_bars(bars, bar, exit_ix, reason), placebo_pool(bars, atr, m1_t, runs), placebo_draws(vid, window, n, m, k)
    placebo_k(totals, real), placebo_p(totals, real, n_sets); exam_record(study_dir, what, windows)
    transfer(study_dir, modules, counts, loader, markets) -> {examinable, transfer, verdicts}; generalises(frame)
    pairs_of(grid) -> (pairs, unmatched); compare_pairs(pairs, res, windows); words_table(cmp, windows); comparisons()
    frozen_champions(study_dir, modules, counts), frozen_inputs_check(study_dir, fz), secondary_md(study_dir), main()

How the plan is read where it is silent: ``READINGS`` below. ``LOG_BEFORE`` says when each must be in DEVIATIONS.md
(the plan's header: before the result it could affect exists): 7.9's, 7.12's and 7.5 item 3's before ``run``, 7.10's
before ``transfer`` and ``placebo`` run.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import re
import sys
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from ..config import REPO_ROOT
from . import tradeiq as T1
from . import tradeiq3 as D
from . import tradeiq3_data as DATA
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C
from . import tradeiq3_select as SEL

__all__ = [
    "SYMBOLS", "TRANSFER_SYMBOLS", "MT_WINDOW", "MT_COST", "SPA_RESAMPLES", "SPA_BLOCK", "SPA_SEED", "UNIVERSES",
    "BENCHMARKS", "PLACEBO_SETS", "PLACEBO_SEED", "PLACEBO_COST", "PLACEBO_EXAMS", "TRANSFER_WINDOW",
    "TRANSFER_COSTS", "GENERALISE_MIN", "COMPARE_WINDOWS", "INFO_WINDOWS", "EXAM_INFO_WINDOWS", "KINDS", "K_AGAINST",
    "MT_FILE", "CUMULATIVE_FILE", "MT_SPA", "MT_DSR", "MT_BEST", "CUM_THIS", "CUM_TOTAL", "CUM_BOTH", "NOT_COUNTED",
    "READINGS", "LOG_BEFORE", "SecondaryError", "Champion", "ExamRecord", "expected_max_sr", "dsr", "spa_pvalues",
    "weekly_dv", "multiple_testing", "cumulative_count", "hold_bars", "placebo_pool", "placebo_draws", "placebo_lanes",
    "placebo_k", "placebo_p", "placebo_window", "placebo", "exam_record", "transfer_starts", "transfer",
    "generalises", "pairs_of", "compare_pairs", "words_table", "comparisons", "frozen_champions",
    "frozen_inputs_check", "secondary_md", "main",
]

GOLD, BTC = S.GOLD, S.BTC
SYMBOLS = S.SYMBOLS                                  # 1.4 question 3: the eligible markets
TRANSFER_SYMBOLS = S.TRANSFER_SYMBOLS               # 7.10: XAGUSDm, AUDUSDm, NZDUSDm, USDCADm, USDCHFm, US30m
NAME = {**D.NAME, "XAGUSDm": "Silver (XAGUSDm)", "AUDUSDm": "AUDUSD (AUDUSDm)", "NZDUSDm": "NZDUSD (NZDUSDm)",
        "USDCADm": "USDCAD (USDCADm)", "USDCHFm": "USDCHF (USDCHFm)", "US30m": "Dow (US30m)"}

# ───────────────────────────── the plan's numbers (7.9, 7.10, 7.12) ─────────────────────────────

MT_WINDOW = "dv"                 # 7.9: "on the weekly P/L of the dv runs"
MT_COST = 1.0                    # 7.9: "at x1.0" (weekly_run.csv.gz's pnl)
SPA_RESAMPLES = 5000             # 7.9: "5,000 resamples"
SPA_BLOCK = 8.0                  # 7.9: "a mean block of 8 weeks"
SPA_SEED = 20261128              # 7.9: "seed 20261128"
# 7.9: "over every row run on the symbol ... Both are repeated over the selectable rows only, for information"
UNIVERSES = (("every row run on the symbol", False), ("the selectable rows (information)", True))
# 7.9: "the benchmark flat"; "SPA against Supertrend (information) ... minus its matched Supertrend row's"
BENCHMARKS = ("flat", "the matched Supertrend row (information)")
PLACEBO_SETS = 1000              # 7.10: "1,000 placebo sets are drawn"; p = (1 + k) / 1,001
PLACEBO_SEED = 20261128          # 7.10: default_rng([20261128, crc32(row id), crc32(window)])
PLACEBO_COST = 1.0               # 7.10: "The statistic is total R14 at x1.0"
PLACEBO_EXAMS = ("e1", "e2", "e0")   # 7.10 "each exam window it sits": 3.1's exams 1, 2 and 3
PLACEBO_STOPS = ("S2", "S0", "SP")   # 7.10: the stop rules a champion can have, each mirrored
TRANSFER_WINDOW = "tr"           # 3.1, 7.10: 2021-01-01 to 2026-11-13 on each transfer market
TRANSFER_COSTS = (1.0, 2.0)      # 7.10: "at x1.0 and x2.0, in R"
GENERALISE_MIN = 4               # 7.10: "on at least 4 of the 6 markets (4 of 5 where US30m cannot be examined)"
SILVER = "XAGUSDm"               # 7.10, 11 item 1: "Silver is also not a clean test for the classic Supertrend"
NOT_CLEAN = "not a clean test"
COMPARE_WINDOWS = ("d", "v")     # 7.12: "Each is counted in d and in v separately" (the words)
INFO_WINDOWS = ("dv",)           # 7.12: "dv is shown for information"
EXAM_INFO_WINDOWS = ("e1", "e2")  # 7.12: "After both freezes, the same counts on e1 and on gold's e2 are information"
STOP_ATR = C.STOP_ATR            # 4.2 step 3: S2 = 2 x ATR(14) of the signal timeframe
R14_MULT = C.R14_MULT            # 4.4: R14 = P/L / (k x 2 x ATR(14)); S0's risk is the same 2 x ATR(14)
AT_OPEN = ("signal", "gap stop", "gap target")       # exits filled at an M1 open (the harness's REASONS)
WORDS = ("helps", "does not help", "mixed")          # 7.12 (study 1's DEVIATIONS 30)
C1_WORDS = ("the EMA does better than the SMA", "does not help", "mixed")   # 7.12 renames only "helps" (DEVIATIONS 13)
LEVELS = (("symbol",), ("symbol", "tf"), ("symbol", "script"))   # 7.12: "per symbol, per timeframe and per script"

# the files (the study folder)
MT_FILE = "multiple_testing.csv"
CUMULATIVE_FILE = "cumulative_count.csv"
# 7.9's words in those two files (the one computation of 7.9: tradeiq3_report prints and checks them by these words,
# its test pins them here)
MT_SPA, MT_DSR = "SPA and Reality Check", "deflated Sharpe"          # multiple_testing.csv's tests
MT_BEST = "the highest dv weekly Sharpe"                             # the deflated Sharpe's first row (7.9)
CUM_THIS, CUM_TOTAL, CUM_BOTH = "study 4 (this study)", "total (a lower bound)", "both"    # cumulative_count.csv
PLACEBO_FILE = "placebo.csv"
PLACEBO_SETS_FILE = "placebo_sets.csv.gz"
TRANSFER_EXAMINABLE_FILE = "transfer_examinable.csv"
TRANSFER_FILE = "transfer.csv"
TRANSFER_VERDICTS_FILE = "transfer_verdicts.csv"
TRANSFER_RESULTS_FILE = "results_tr.csv"   # the transfer rows in results_run.csv's layout (window tr; x1.0 and _x2)
PAIRS_FILE = "comparisons.csv"
WORDS_FILE = "comparisons_words.csv"
UNMATCHED_FILE = "comparisons_unmatched.csv"
INFO_FILE = "secondary_info.csv"
MD_FILE = "SECONDARY.md"
EXAM_MD = "EXAM.md"                      # 9.1: the exam's report; the transfer check runs after the exam (7.10)
EXAM_RESULTS_FILE = "results_exam.csv"   # every row's exam windows in results_run.csv's layout (the exam step's)
EXAM_CSV = "exam.csv"                    # tradeiq3_exam.FILES['exam']: the champions' and matched rows' exam lines
VOID = SEL.VOID                          # 7.5 item 2: "void (look-ahead)", the exam's word for a champion that fails
ROLE_MATCHED = "matched row"             # tradeiq3_exam.ROLE_MATCHED: exam.csv's role of a matched row (no champion)


def rescore_csv(window: str) -> str:
    """tradeiq3_exam's re-score of ``window`` (fwd-1, fwd-2): its champions' lines, exam.csv's layout on that window."""
    return f"rescore_{window}.csv"


PLACEBO_SETS_COLUMNS = ("vid", "window", "set", "trades", "r14_total")
# 7.5 item 3: run's and select's files, which nothing rewrites after the freeze (DATA.md's files can grow after it:
# part 1 for the transfer markets and the forward re-scores)
FROZEN_INPUTS = (D.GRID_FILE, D.RESULTS_FILE, D.WEEKLY_FILE, D.QUARTERS_FILE, D.BH_FILE, D.INFO_FILE,
                 *(D.trades_file(w) for w in D.RUN_WINDOWS), SEL.QUAL_FILE, SEL.CHAMPS_FILE)

# where the plan is silent the code reads it so (each names what it can move). The plan's header: a reading is logged in
# DEVIATIONS.md before the result it could affect exists; LOG_BEFORE (below the groups) says when
READINGS_7_9 = (
    "7.9: the rows of a symbol are qualification.csv's gold or BTC rows; 'counted once' is its mt_once (DEVIATIONS 5: "
    "a duplicate is left out of every SPA, Reality Check and deflated Sharpe, N and the variance included); the "
    "selectable rows are its status_7_2 'selectable' (DATA.md part 2's)",
    "7.9: the weekly P/L is weekly_run.csv.gz's pnl (x1.0) of window dv, pivoted by week start (tradeiq.weekly_matrix); "
    "the raw weekly Sharpe, skewness and kurtosis (Pearson) are results_run.csv's sr_w_raw, skew_w and kurt_w on dv at "
    "x1.0, checked against the weekly file (rtol 1e-9, as study 1's multiple_testing); T is the number of weeks",
    "7.9: SPA and the Reality Check are tradeiq.bootstrap_pvalues(D, 5000, 8.0, 20261128); a column with no spread "
    "(a row without a trade, a row equal to its matched row) is dropped by the bootstrap itself and counted in "
    "n_in_bootstrap; with fewer than 3 weeks or no column with a spread the p-values are NaN",
    "7.9: SPA against Supertrend compares every row of the universe that is not its own matched row "
    "(ST|tf|side|F0|X0|S2) with that row's weekly P/L, whatever the matched row's status",
    "7.9: the row with the highest dv weekly Sharpe is the first, in grid order, of the highest raw weekly Sharpe "
    "among the rows counted once; the finalists are FINALISTS.md's once it is frozen, else qualification.csv's "
    "would-be finalists (labelled so); the deflated Sharpe needs N >= 2 (silver's E[max] has no value for N = 1)",
    "7.9: silver.dsr and silver.expected_max_sr (with silver._phi, _phinv and EULER) are transcribed verbatim, because "
    "the static scan closes silver to study 4 code (importing it registers XAGUSDm in the engine's symbol table); the "
    "test compares the syntax trees with silver's source",
    "7.9, the cumulative count, each read from its study's own files: study 1 multiple_testing.csv's N per symbol; "
    "study 2 multiple_testing.csv's N_all ('all variants run') per symbol; study 3 multiple_testing.csv's N per design "
    "(xau_* gold, btc_* BTC), summed per symbol; FINAL10 selection.json's pool_size per symbol; the ladder its "
    "SEARCH_<symbol>.md's N on the line of Var[SR] (its haircut's trials); this study grid.csv's rows per symbol with "
    "qualification.csv's duplicates counted once (N of 7.9); round 2 its dev_*.csv's variants (kind single, pair or "
    "exit; the bases and the identity filter are not variants), per symbol. The total per symbol and over both "
    "symbols is a lower bound; improve/, balke/, optimise/, sweeps/, levers/, robustness/ and candidates/ are listed as "
    "not counted; the deflated Sharpe at that N uses the null variance 1 / (T - 1) and the best row of 7.9 per symbol",
)
READINGS_7_12 = (
    "7.12: pairs are of gold and BTC rows (the claim markets have no d or v), whatever their status; a pair is two rows "
    "of one symbol, timeframe and side; each kind gives its first row and its counterpart; a counterpart that is not in "
    "the grid is listed in comparisons_unmatched.csv",
    "7.12 / 9.1 'each script against Supertrend': every row of PPST, RMI, PS, PMAX, SMB, VST and AT ('every PPST row "
    "against the ST row of the same tokens') against the ST row of the same symbol, timeframe, side, filter, exit and "
    "stop: the one with ST's main rule, else ST's one row with those tokens (ST-SAR for S0); a row without one (XAX, "
    "XCOL, XPX, XP, a K filter ST does not run) is listed as unmatched; 7.12's questions for PPST (pivots) and PMAX "
    "(the EMA cross), 9.1's for the others",
    "7.12: the filters against F0 are every non-COMBO row with a filter (the video's, STH, ADX20 and D50 cross-applied, "
    "the C1 grid, O50, VOL, ADX20GE, D50B, D50C) against the row with F0; COMBO rows are paired as combinations",
    "7.12: the exits pair XT2, XT3, XBE and XTL (not XAX, XCOL, XPX or SMB-X3, which 7.12 does not list) with the X0 row "
    "of the same filter and stop; SNP-M and SMB-X1 with their script's F0 x X0 x S2 row",
    "7.12: the two-trend-line test is claim 66's set (the AG rows and the base set's 4H STH rows; HF200 is not among "
    "them) with 7.12's wins and words: against the signal script's F0 row, and against its E200, ADX20 and D50 rows of "
    "the same side ('one filter, never two trend lines' holds where the two-trend-line row does not help)",
    "7.12: 'each AG or HF200 row against ... its row with K (the script's video filter)' is one comparison: its pairs "
    "have against 'K' whatever the script's K (tradeiq3_rules_common.VIDEO_FILTER: E200 for ST, PPST, PS, VST and AT, "
    "ADX20 for RMI and SMB, D50 for PMAX), so the words per symbol and per timeframe pool every script's K pairs (one "
    "word 'HF200 against K', as tradeiq3_report.pair_rows labels it); the K itself is the pair's against_filter, and "
    "comparisons_words.csv lists the Ks a group pools (against_filters); an HF200 row whose script's K is E200 is "
    "paired against its E200 row both as its K and as C3's other 200-bar average",
    "7.12: a combination's question names no script (a group's question is its first pair's, and the words per symbol "
    "and per timeframe pool the scripts)",
    "7.12: a win needs both rows' window rows (x1.0: net, profit_dd); 'more than half' is tradeiq._most (nothing to "
    "count is no majority, so a score with no countable pair is 'at most half'); the summary's R14 per year beside the "
    "counts is the median over the pairs of each side; 7.12 renames only C1's first word, so its other two are 'does not help' and 'mixed' (DEVIATIONS.md entry 13)",
    "7.12: the e1 and e2 counts read results_exam.csv (the exam step's: results_run.csv's layout, every row's exam "
    "windows) and keep the pairs whose two rows are examinable there (its examinable column, else data_rows.csv), are "
    "not void (look-ahead) there (its lookahead_ok False, else its word 'void (look-ahead)', leaves a row out, as the "
    "exam leaves it out of the base rate's shares) and have scores, after both freezes only; C7's rows are left out "
    "there (6.10: their words come on e0 and the forward windows only)",
)
READINGS_CODE = (
    "7.5 item 3 (placebo, transfer): as the exam (tradeiq3_exam._preflight), result code and versions (Python, numpy, "
    "pandas, numba) other than FINALISTS.md's blob and env lines are refused unless allow_code_change, a version "
    "FINALISTS.md does not record counting as other; when allowed, both are recorded in secondary_info.csv (and on "
    "each placebo line); the code is hashed again after each symbol (placebo) or market (transfer) and before the "
    "files are written, so a file edited while the command runs stops it (CodeChangedError) and nothing is written",
    "7.5 item 3 (every command that reads run's or select's files once FINALISTS.md exists): the files FINALISTS.md "
    "records by sha256 among run's and select's (grid, results, weekly, quarters, buy-and-hold, run_info, the run "
    "windows' trades, qualification, champions) must be unchanged, and a FINALISTS.md that records no sha256 at all is "
    "refused, as the exam refuses it; DATA.md's files are not compared (part 1 grows for tr and the forward re-scores)",
)
READINGS_PLACEBO = (
    "7.10 placebo: 'every champion' is FINALISTS.md's every role (finalist, champion, vst-information-champion), as in "
    "7.6 and the transfer bullet; its windows are dv and the exams of 3.1 its symbol has (e1, e2 for gold, e0) where "
    "DATA.md part 2 makes the row examinable (data_rows.csv: the row, its matched row and the data rule); fwd before "
    "its re-scores gets none; fwd-1 and fwd-2 only when named at their re-scores",
    "7.10 placebo: the real trades are the champion's Exec (its rule module's build on the market loaded to the data "
    "end, load3) run by the shim on the window's runs (DATA.md part 1's data_runs.csv; dv is one run) at x1.0, pooled "
    "in time order; their total R14 is set beside results_run.csv's r14_total on dv (matches_run) and beside the "
    "exam's own r14_total of the row and window on e1, e2 and e0 (exam.csv) and on fwd-1 and fwd-2 (rescore_<w>.csv; "
    "matches_exam), each the same within 1e-9 x max(1, |the other total|) (the shim's scores sum the R14 with numpy, "
    "the placebo with math.fsum); a difference is reported, not refused (the placebo is information-weighted)",
    "7.10 placebo: the bars at which the row could have entered are, per run, the bars that close after the run's "
    "start and fill (bars.ex) before its end with ATR(14) above 0 (the harness's candidates, 4.2 step 3; the plan's "
    "parenthesis defines them, so the row's filter is not applied: the placebo keeps the real trade's side); the draws "
    "are rng.integers(0, len(pool), size=(1000, n_real)) of default_rng([20261128, crc32(row id), crc32(window)]): row "
    "k is set k, column j the placebo of real trade j (the real trades in time order); a drawn bar keeps its run",
    "7.10 placebo: the holding is study 2's hold_bars (D7 of its Wyckoff placebo): from the decision bar to the bar that "
    "holds the real trade's last exposed M1 bar (the M1 bar before an exit at an open), at least 1; the placebo's own "
    "exit is the close of bar b + hold (exit_bar; none when that bar is not in the data), close_gap False",
    "7.10 placebo: S2 stop_dist 2 x ATR(14)[b]; S0 no stop and risk 2 x ATR(14)[b]; SP stop_dist (the real trade's "
    "risk / ATR(14) at its decision bar) x ATR(14)[b]; any other stop of a champion is refused (no SA row is "
    "selectable); targets, break-even, trailing lines and the plan's step stops are not mirrored",
    "7.10 placebo: 'executed alone, overlaps allowed': placebo trades that cannot overlap share an Exec (study 2's "
    "lanes: a lane's next fill comes strictly after its previous trade's latest exit, the time exit's open or the "
    "run's end), each lane run by run_exec3 over its run, every trade taken (checked); totals are math.fsum of the "
    "finite R14 (order-free, the same arithmetic for the real trades and each set); p = (1 + k) / (n_sets + 1), k the "
    "sets whose total is at or above the real total, a set equal to it counted among them (7.10's '>='; placebo_p)",
    "7.10 placebo: it runs after the exam (9.2 step 12: exam, accounts, claims, transfer, the placebo checks): it "
    "refuses without exam.csv, and for fwd-1 or fwd-2 without that re-score's rescore_<w>.csv; a champion the exam "
    "made void (exam.csv: its verdict 'void (look-ahead)' or lookahead_ok False, on every window; at a re-score, its "
    "lookahead_ok False on that window) is computed all the same and its lines get the note 'void (look-ahead)', as "
    "the exam keeps a void champion's words beside its verdict",
    "7.10 placebo: placebo.csv and placebo_sets.csv.gz are merged, not overwritten: a call replaces the lines of the "
    "(row, window) pairs it computes and keeps the others (a re-score's placebo --windows fwd-1 keeps dv, e1, e2 and "
    "e0), in FINALISTS.md's order of the rows and the windows' order (dv, e1, e2, e0, fwd-1, fwd-2); each line records "
    "when it was written and the code and version differences allowed then; secondary_info.csv's placebo line names "
    "the windows of its call",
)
READINGS_TRANSFER = (
    "7.10 transfer: the rows are FINALISTS.md's every role on gold and BTC, moved by tradeiq3_rules_common."
    "transfer_variant (status 'transfer information', params from_id) with their matched Supertrend row "
    "(matched_variant), built by their rule modules on the transfer market loaded by load3 to its data end",
    "7.10 transfer: the data rule's runs of tr are DATA.md part 1's for the transfer market (data_quarters.csv and "
    "data_runs.csv, both required; part 1 is run for the six after both freezes, before this check): the window's "
    "deficient quarters are data_quarters.csv's, which must hold exactly the window's quarters, and the runs and the "
    "examinability that kept_runs3 and examinable_data3 give on them from 2021-01-01 must be data_runs.csv's "
    "(DataOrderError otherwise); a later start keeps the window's deficient quarters (kept_runs3 and examinable_data3 "
    "from that quarter start)",
    "7.10 transfer: the warm-up fits at a quarter start q when every series the row and its matched row read is "
    "examinable at the first run's start (tradeiq3_data.series_checks, DATA.md part 2's code: W, both merge offsets "
    "where 182 days fits, zero volume); only the warm-up moves the start (2021-01-01, then each quarter start to "
    "2026-10-01); the data rule then decides 'not examinable (data)' on the window from that start",
    "7.10 transfer: 'generalises' needs at least 4 markets with total R (the row's own R, finite trades) above 0 at "
    "x1.0 and at x2.0 among the markets examined; 4 of 6, or 4 of 5 when one cannot be examined (US30m, the plan's "
    "case); fewer than 4 examined cannot generalise; the same count without the trades that hold a flagged bar is "
    "information. The matched row's verdict is not counted",
    "7.10 transfer: a trade holds a flagged bar when a flagged M1 bar (tradeiq3_market.flagged_bars) lies in "
    "[entry_ix, exit_ix]; 'not a clean test' marks the silver row of a champion of the ST family (7.1: ST, ST-SAR, "
    "ST-PINE rows); the R columns are in R (no conversion), the net in the market's quote currency",
    "7.10 transfer: it runs only once EXAM.md and exam.csv exist ('after both freezes and the exam'); a champion the "
    "exam made void (exam.csv's verdict 'void (look-ahead)' or lookahead_ok False) is transferred all the same, and "
    "its champion lines in transfer.csv and its verdict get the note 'void (look-ahead)'",
    "7.10 transfer: results_tr.csv holds one line per transferred row and start of its tr (tradeiq3._row_of: "
    "results_run.csv's layout, window tr, the scores at x1.0 and with _x2, r_total_noflag and r_total_noflag_x2), "
    "keyed by its id, from_id and start: gold's and BTC's rows can share an id on a transfer market, and a matched row "
    "two champions share runs from each champion's start (US30m: ST|F0 from 2021-01-01, ST|E200 from 2021-04-01), so "
    "it has a line per start, each the transfer.csv row of that span; a champion that is its own matched row and a "
    "matched row two champions share from the same start have one line",
    "7.10 (placebo, transfer) and 3.4: both load the store's markets only after both freezes (require_both_frozen), "
    "when 3.4 sets no limit on what may be printed about bars outside dv, so an exception of theirs keeps its message "
    "(tradeiq3.withheld is for what runs on the store's markets before both freezes); multiple-testing and compare "
    "load no market",
)
# when each group is logged in DEVIATIONS.md at the latest (the plan's header): 7.9's and 7.12's before `run` (9.2 step
# 8: every reading before run; 7.12: its pairs, wins and words "are fixed before any result"; multiple-testing and
# compare read run's files right after select), with 7.5 item 3's; 7.10's before `transfer` and `placebo` run
LOG_BEFORE: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("run", READINGS_7_9 + READINGS_7_12 + READINGS_CODE),
    ("transfer and placebo", READINGS_PLACEBO + READINGS_TRANSFER),
)
READINGS = tuple(r for _step, group in LOG_BEFORE for r in group)


class SecondaryError(RuntimeError):
    """The secondary checks' inputs are not what they need (run's or select's files, FINALISTS.md, the frozen rows)."""


def _truthy(x) -> bool:
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    return str(x).strip().lower() in ("true", "1", "yes")


def _finite(x) -> bool:
    try:
        return math.isfinite(float(x))
    except (TypeError, ValueError):
        return False


def _now() -> str:
    return str(pd.Timestamp.now(tz="UTC").floor("s"))


def _crc(text: str) -> int:
    """``zlib.crc32`` of the UTF-8 bytes (7.10's seeds)."""
    return int(zlib.crc32(str(text).encode("utf-8")))


# ───────────────────────────── silver's deflated Sharpe, transcribed verbatim (7.9) ─────────────────────────────
# silver.py is closed to study 4 code (importing it registers XAGUSDm in the engine's symbol table). These four are its
# lines 1316-1337 exactly; tests/test_tradeiq3_secondary.py compares their syntax trees with silver's source.

def _phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _phinv(p):
    from statistics import NormalDist
    return NormalDist().inv_cdf(p)


EULER = 0.5772156649015329


def expected_max_sr(var_sr: float, N: int) -> float:
    """Bailey & Lopez de Prado: E[max] of N trial Sharpe ratios with variance var_sr and true mean 0."""
    return math.sqrt(var_sr) * ((1 - EULER) * _phinv(1 - 1.0 / N) + EULER * _phinv(1 - 1.0 / (N * math.e)))


def dsr(sr: float, T: int, skew: float, kurt: float, sr0: float) -> float:
    den = 1.0 - skew * sr + (kurt - 1.0) / 4.0 * sr * sr
    if T < 3 or den <= 0:
        return np.nan
    return _phi((sr - sr0) * math.sqrt(T - 1) / math.sqrt(den))


def _sr0(var: float, N: int) -> float:
    """E[max] where it has a value: N >= 2 and a finite variance (NaN otherwise)."""
    return expected_max_sr(var, N) if N >= 2 and _finite(var) and var >= 0 else np.nan


def _dsr(sr, T, skew, kurt, sr0) -> float:
    return dsr(float(sr), int(T), float(skew), float(kurt), float(sr0)) if _finite(sr0) else np.nan


# ───────────────────────────── the frozen study: FINALISTS.md, its inputs, its code ─────────────────────────────

@dataclass(frozen=True)
class Champion:
    """A row FINALISTS.md names (7.5 item 4): its role (finalist, champion, vst-information-champion), its id, its rule
    module's key and the Variant the rule modules give for it now."""
    role: str
    vid: str
    key: str
    variant: object


def _is_frozen(study_dir: Path) -> bool:
    return S.frozen(Path(study_dir))


def frozen_inputs_check(study_dir: Path, fz: SEL.Frozen, names: Sequence[str] = FROZEN_INPUTS) -> List[str]:
    """7.5 item 3: the problems with the files of ``names`` that FINALISTS.md records against its sha256 lines (none:
    an empty list). A FINALISTS.md that records no sha256 at all is a problem, as the exam reads it
    (``tradeiq3_exam.frozen_inputs_check``). Only run's and select's files are compared: DATA.md's may grow after the
    freeze (part 1 for ``tr``, the forward re-scores)."""
    if not fz.inputs:
        return ["FINALISTS.md records no sha256 of its inputs"]
    out = []
    for name in names:
        sha = fz.inputs.get(name)
        if sha is None:
            continue
        p = Path(study_dir) / name
        if not p.exists():
            out.append(f"{name} is missing")
        elif SEL._sha256(p) != sha:
            out.append(f"{name} differs from the file FINALISTS.md was frozen from")
    return out


def _check_inputs(study_dir: Path, what: str) -> Optional[SEL.Frozen]:
    """FINALISTS.md (when it exists, frozen or not) and the inputs it records: SecondaryError when they differ."""
    p = Path(study_dir) / SEL.FINALISTS_MD
    if not p.exists():
        return None
    fz = SEL.read_frozen(study_dir)
    bad = frozen_inputs_check(study_dir, fz)
    if bad:
        raise SecondaryError(f"{what}: {'; '.join(bad)} (PREREG 7.5 item 3): the tables would describe other inputs "
                             "than the frozen selection's")
    return fz


def _require_sealed_open(study_dir: Path, what: str) -> SEL.Frozen:
    """PREREG 3.6 for what scores a sealed window or a transfer market: both freezes (the guard's folders) and this
    study folder's own FINALISTS.md frozen (its sha256 matches)."""
    S.require_both_frozen(what)
    if not _is_frozen(study_dir):
        raise S.SealedError(f"{what}: {Path(study_dir) / SEL.FINALISTS_MD} with a matching sha256 does not exist "
                            "(PREREG 7.5, 3.6)")
    fz = _check_inputs(study_dir, what)
    if fz is None or not fz.roles:
        raise SecondaryError(f"{what}: FINALISTS.md names no row (its ```text block of roles)")
    return fz


def frozen_champions(study_dir: Path, modules: Mapping[str, object], counts=None,
                     fz: Optional[SEL.Frozen] = None) -> List[Champion]:
    """Every row FINALISTS.md names (gold first, its order), with its rule module and Variant from the rule modules'
    checked grid now, which must be grid.csv's (``tradeiq3.checked_grid``)."""
    fz = fz or SEL.read_frozen(study_dir)
    now, pairs = D.checked_grid(modules, counts)
    if (Path(study_dir) / D.GRID_FILE).exists() and not D._grid_matches(D.read_grid(study_dir), now):
        raise D.GridError("grid.csv is not the rule modules' grid now: FINALISTS.md's rows would be built from other "
                          "rows (PREREG 7.5)")
    vm = {v.id: (k, v) for k, v in pairs}
    lack = [vid for _r, vid in fz.roles if vid not in vm]
    if lack:
        raise SecondaryError(f"FINALISTS.md names rows that are not in the grid: {lack[:3]}")
    return [Champion(role, vid, vm[vid][0], vm[vid][1]) for role, vid in fz.roles]


def _code_check(fz: SEL.Frozen, modules: Mapping[str, object], allow_code_change: bool, what: str,
                log=print) -> Tuple[D.CodeSnapshot, List[str], List[str]]:
    """7.5 item 3 as the exam applies it (``tradeiq3_exam._preflight``): the result code against FINALISTS.md's blob
    lines and the versions (Python, numpy, pandas, numba) against its env lines, a version FINALISTS.md does not record
    counting as other. Either difference raises CodeChangedError unless ``allow_code_change``; then both are recorded.
    Returns the snapshot (``check`` it again before anything is written: an edit while the command runs stops it) and
    the two lists of differences (file names, version names)."""
    snap = D.CodeSnapshot.take(modules)
    changed = D.code_changes(fz.blobs, snap.blobs, snap.result_keys())
    env_changed = sorted(k[4:] for k, v in snap.env.items() if fz.env.get(k) != v)
    if (changed or env_changed) and not allow_code_change:
        raise D.CodeChangedError(f"{what}: {', '.join(changed + env_changed)} differ from the code and versions "
                                 "FINALISTS.md records (PREREG 7.5 item 3). Restore them, or pass --allow-code-change "
                                 f"to compute with these (recorded in {INFO_FILE})")
    if changed or env_changed:
        log(f"WARNING: {what} with code or versions other than FINALISTS.md's ({', '.join(changed + env_changed)}), "
            "as allowed")
    return snap, changed, env_changed


def _write_info(study_dir: Path, command: str, **fields) -> None:
    """secondary_info.csv: one line per command, the latest run's (what it ran with)."""
    p = Path(study_dir) / INFO_FILE
    row = {"command": command, "written_utc": _now(), "study4_frozen": _is_frozen(study_dir),
           "both_frozen": S.both_frozen(), **{k: (";".join(v) if isinstance(v, (list, tuple)) else v)
                                              for k, v in fields.items()}}
    old = pd.read_csv(p, dtype=str, keep_default_na=False) if p.exists() else pd.DataFrame()
    if len(old) and "command" in old.columns:
        old = old[old.command != command]
    D.write_csv(pd.concat([old, pd.DataFrame([row]).astype(str)], ignore_index=True), p)


def _load_default(symbol: str):
    """The market of ``symbol`` from its data start to its data end (``tradeiq3_market.load3``; after both freezes)."""
    return S.load3(symbol)


def _void_mask(f: pd.DataFrame) -> np.ndarray:
    """The lines of an exam file (exam.csv, rescore_<w>.csv, results_exam.csv) that the exam made void (look-ahead):
    lookahead_ok written False, or the verdict or word 'void (look-ahead)' (7.5 item 2). A blank lookahead_ok is no
    word either way."""
    bad = np.zeros(len(f), bool)
    if "lookahead_ok" in f.columns:
        la = f["lookahead_ok"].astype(str).str.strip().str.lower()
        bad |= la.isin(["false", "0", "no"]).to_numpy()
    for col in ("verdict", "word"):
        if col in f.columns:
            bad |= (f[col].astype(str) == VOID).to_numpy()
    return bad


@dataclass
class ExamRecord:
    """What the exam's own files say of the rows FINALISTS.md names (tradeiq3_exam: exam.csv, and rescore_<w>.csv at
    a forward re-score): the rows it made void (look-ahead), on every window ('') or on one re-score window, and per
    row and window where it scored the row, its total R14 at x1.0 (``r14_total``)."""
    void: Dict[str, set] = field(default_factory=dict)
    r14: Dict[Tuple[str, str], float] = field(default_factory=dict)

    def is_void(self, vid: str, window: str = "") -> bool:
        return vid in self.void.get("", set()) or (bool(window) and vid in self.void.get(window, set()))

    def note(self, vid: str, window: str = "") -> str:
        """7.10's lines of a void champion: 'void (look-ahead)', else ''."""
        return VOID if self.is_void(vid, window) else ""


def _read_focus(path: Path, rec: ExamRecord, every_window: bool) -> None:
    """One exam file into ``rec``: its void rows (exam.csv's on every window: the exam's verdict is the row's; a
    re-score's on its window), read on the lines of the rows FINALISTS.md names (a 'matched row' line is a matched
    Supertrend row that is no champion: its own recheck makes its champions void, not itself), and the total R14 of
    each line it scored (examinable)."""
    f = pd.read_csv(path, dtype=str, keep_default_na=False)
    lack = sorted({"vid", "window"} - set(f.columns))
    if lack:
        raise SecondaryError(f"{path.name} has no {', '.join(lack)} column (tradeiq3_exam's layout)")
    bad = _void_mask(f)
    if "role" in f.columns:
        bad &= (f["role"].astype(str) != ROLE_MATCHED).to_numpy()
    for vid, w in zip(f.vid[bad], f.window[bad]):
        rec.void.setdefault("" if every_window else str(w), set()).add(str(vid))
    ok = f.examinable.map(_truthy) if "examinable" in f.columns else pd.Series(True, index=f.index)
    if "r14_total" in f.columns:
        for vid, w, x in zip(f.vid[ok], f.window[ok], f.r14_total[ok]):
            if _finite(x):
                rec.r14[(str(vid), str(w))] = float(x)


def exam_record(study_dir: Path, what: str, windows: Iterable[str] = ()) -> ExamRecord:
    """9.2 step 12 and 7.10: the placebo checks and the transfer check run after the exam, so its exam.csv must exist
    (and, for a forward re-score window among ``windows``, that re-score's rescore_<w>.csv); DataOrderError otherwise.
    Returns what they say (``ExamRecord``)."""
    p = Path(study_dir) / EXAM_CSV
    if not p.exists():
        raise D.DataOrderError(f"{what}: {p} does not exist: it runs after the exam (PREREG 9.2 step 12: exam, "
                               "accounts, claims, transfer, the placebo checks; 7.10: 'after both freezes and the "
                               "exam')")
    rec = ExamRecord()
    _read_focus(p, rec, every_window=True)
    for w in dict.fromkeys(w for w in windows if w in S.RESCORE_WINDOWS):
        q = Path(study_dir) / rescore_csv(w)
        if not q.exists():
            raise D.DataOrderError(f"{what}: {q} does not exist: {w} is computed only at its re-score, after it "
                                   "(PREREG 3.1, 7.10)")
        _read_focus(q, rec, every_window=False)
    return rec


def _same_total(a, b) -> bool:
    """Two totals of R14 the same within 1e-9 x max(1, |b|): relative above 1, absolute below it (both finite)."""
    return bool(_finite(a) and _finite(b) and abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(b))))


def _as_text(df: pd.DataFrame, columns: Sequence[str]) -> pd.DataFrame:
    """The CSV text of ``df`` in ``columns``, read back as strings: what the file holds for these lines (so that lines
    kept from an earlier file and new ones are written alike)."""
    text = df.reindex(columns=list(columns)).to_csv(index=False)
    return pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)


def _merge_lines(path: Path, new: pd.DataFrame, columns: Sequence[str], done: set, order) -> pd.DataFrame:
    """The lines of the file at ``path`` whose (vid, window) is not in ``done`` (the pairs this call computed), then
    the lines of ``new``, as text in ``columns``, sorted (stably) by ``order(vid, window)``."""
    old = pd.read_csv(path, dtype=str, keep_default_na=False) if Path(path).exists() else pd.DataFrame()
    if len(old) and {"vid", "window"} <= set(old.columns):
        old = old[[(str(v), str(w)) not in done for v, w in zip(old.vid, old.window)]]
    both = pd.concat([_as_text(old, columns), _as_text(new, columns)], ignore_index=True)
    if not len(both):
        return both
    key = [order(str(v), str(w)) for v, w in zip(both.vid, both.window)]
    pos = sorted(range(len(both)), key=lambda i: key[i])
    return both.iloc[pos].reset_index(drop=True)


def _read_qualification(study_dir: Path) -> pd.DataFrame:
    p = Path(study_dir) / SEL.QUAL_FILE
    if not p.exists():
        raise D.DataOrderError(f"{p} does not exist: multiple testing counts the rows select marks (mt_once, the "
                               "duplicate rule; PREREG 9.2 step 9)")
    q = pd.read_csv(p, dtype=str, keep_default_na=False)
    for c in ("qualifies", "ranked", "champion", "finalist", "vst_champion", "mt_once"):
        if c in q.columns:
            q[c] = q[c].map(_truthy)
    return q


# ───────────────────────────── 7.9: multiple testing ─────────────────────────────

def spa_pvalues(D_: np.ndarray, B_: int = SPA_RESAMPLES, block: float = SPA_BLOCK, seed: int = SPA_SEED
                ) -> Dict[str, object]:
    """7.9's SPA and Reality Check on ``D_`` (weeks x rows of weekly P/L, the benchmark flat): ``tradeiq.bootstrap
    _pvalues`` with the plan's settings (it reproduces ``silver.spa_test``'s resamples, in its order). NaN where the
    bootstrap has no value: fewer than 3 weeks, or no column with a spread."""
    D_ = np.asarray(D_, np.float64)
    if D_.ndim != 2 or D_.shape[0] < 3 or D_.shape[1] == 0 or not bool((D_.std(axis=0) > 0).any()):
        return {"spa_p": np.nan, "spa_best": -1, "rc_p": np.nan, "rc_best": -1, "n_used": 0}
    return T1.bootstrap_pvalues(D_, B_=int(B_), block=float(block), seed=int(seed))


def weekly_dv(weekly: pd.DataFrame, vids: Sequence[str]) -> np.ndarray:
    """The weeks x rows matrix of the rows' weekly P/L on dv at x1.0 (``tradeiq.weekly_matrix``: pivoted by week
    start, in the order of ``vids``)."""
    w = weekly[(weekly.window.astype(str) == MT_WINDOW) & weekly.vid.isin(list(vids))]
    lack = sorted(set(vids) - set(w.vid))
    if lack:
        raise SecondaryError(f"{D.WEEKLY_FILE} has no dv weeks for {len(lack)} rows, e.g. {lack[:3]}: run `run` first")
    return T1.weekly_matrix(w, list(vids), window=MT_WINDOW, col="pnl")


def _sharpe_of(W: np.ndarray) -> np.ndarray:
    """The raw weekly Sharpe per column as study 1's metrics computes it (ddof 1; 0 without a spread or weeks)."""
    if W.shape[0] <= 2:
        return np.zeros(W.shape[1])
    sd = W.std(axis=0, ddof=1)
    return np.where(sd > 0, W.mean(axis=0) / np.where(sd > 0, sd, np.inf), 0.0)


def _finalists(study_dir: Path, qual: pd.DataFrame, symbol: str) -> List[Tuple[str, str]]:
    """(label, id) of the symbol's finalists: FINALISTS.md's once it is frozen, else the would-be finalists."""
    if _is_frozen(study_dir):
        roles = SEL.read_frozen(study_dir).roles
        mine = set(qual[qual.symbol == symbol].vid)
        return [(f"finalist {j}", vid) for j, vid in enumerate([v for r, v in roles if r == "finalist" and v in mine],
                                                                1)]
    q = qual[(qual.symbol == symbol) & qual.finalist]
    q = q.assign(_k=pd.to_numeric(q.champion_rank, errors="coerce")).sort_values("_k", kind="stable")
    return [(f"would-be finalist {j}", vid) for j, vid in enumerate(q.vid, 1)]


MT_COLUMNS = ("symbol", "test", "universe", "benchmark", "role", "vid", "rows", "duplicates", "N", "T_weeks", "B",
              "block", "seed", "spa_p", "spa_best_vid", "rc_p", "rc_best_vid", "n_in_bootstrap", "sr_w_raw", "sharpe_w",
              "skew_w", "kurt_w", "var_sr_trials", "var_sr_null", "e_max_sr", "e_max_sr_null", "e_max_sr_ann",
              "e_max_sr_null_ann", "dsr", "dsr_null")


def multiple_testing(study_dir: Optional[Path] = None, B_: int = SPA_RESAMPLES, log=print) -> pd.DataFrame:
    """
    PREREG 7.9 per symbol on run's files (results_run.csv, weekly_run.csv.gz, qualification.csv): SPA and the Reality
    Check over every row run on the symbol and over the selectable rows (information), each against the flat benchmark
    and against the matched Supertrend row (information); the deflated Sharpe ratio of the row with the highest dv
    weekly Sharpe and of each finalist (N = every row counted once, the variance of their raw weekly Sharpe ratios,
    ddof 1; the null variance 1 / (T - 1) beside it). Duplicates (mt_once False) are left out of all of it.
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    _check_inputs(study_dir, "multiple testing")
    res = D.read_results(study_dir)
    qual = _read_qualification(study_dir)
    weekly = D.read_weekly(study_dir, windows=[MT_WINDOW])
    rows = []
    for symbol in [s for s in SYMBOLS if s in set(qual.symbol)]:
        q = qual[qual.symbol == symbol].reset_index(drop=True)
        once = q[q.mt_once].reset_index(drop=True)
        n_rows, n_dup = int(len(q)), int((~q.mt_once).sum())
        d = res[(res.window == MT_WINDOW) & (res.symbol == symbol)].set_index("vid")
        lack = [v for v in q.vid if v not in d.index]
        if lack:
            raise SecondaryError(f"{D.RESULTS_FILE} has no dv row for {len(lack)} rows of {symbol}, e.g. {lack[:3]}")
        W_all = weekly_dv(weekly, list(q.vid))
        col = {v: j for j, v in enumerate(q.vid)}
        sr = d.loc[list(once.vid), "sr_w_raw"].to_numpy(np.float64)
        Wo = W_all[:, [col[v] for v in once.vid]]
        if not np.allclose(_sharpe_of(Wo), sr, rtol=1e-9, atol=1e-12):
            raise SecondaryError(f"{symbol}: {D.WEEKLY_FILE} and {D.RESULTS_FILE} disagree on the dv weekly Sharpe")
        T, N = Wo.shape
        base = {"symbol": symbol, "rows": n_rows, "duplicates": n_dup, "T_weeks": int(T), "B": int(B_),
                "block": SPA_BLOCK, "seed": SPA_SEED}
        for universe, selectable in UNIVERSES:
            u = once[once.status_7_2 == SEL.SELECTABLE] if selectable else once
            vids = list(u.vid)
            for benchmark in BENCHMARKS:
                if benchmark == BENCHMARKS[0]:
                    ids = vids
                    Dm = W_all[:, [col[v] for v in ids]] if ids else np.zeros((T, 0))
                else:
                    ids = [v for v in vids if C.matched_id(v) != v]
                    miss = [C.matched_id(v) for v in ids if C.matched_id(v) not in col]
                    if miss:
                        raise SecondaryError(f"{symbol}: matched Supertrend rows without dv weeks: {miss[:3]}")
                    Dm = (W_all[:, [col[v] for v in ids]] - W_all[:, [col[C.matched_id(v)] for v in ids]]) if ids \
                        else np.zeros((T, 0))
                bp = spa_pvalues(Dm, B_=B_)
                rows.append({**base, "test": MT_SPA, "universe": universe, "benchmark": benchmark,
                             "N": len(ids), "spa_p": bp["spa_p"], "rc_p": bp["rc_p"],
                             "spa_best_vid": ids[bp["spa_best"]] if bp["spa_best"] >= 0 else "",
                             "rc_best_vid": ids[bp["rc_best"]] if bp["rc_best"] >= 0 else "",
                             "n_in_bootstrap": int(bp["n_used"])})
                log(f"  multiple testing {symbol}: SPA over {universe}, against {benchmark}: {len(ids)} rows")
        var = float(np.nanvar(sr, ddof=1)) if N > 1 else np.nan
        var_null = 1.0 / (T - 1) if T > 1 else np.nan
        sr0, sr0_null = _sr0(var, N), _sr0(var_null, N)
        picks = [(MT_BEST, str(once.vid.iloc[int(np.argmax(sr))]))] if N else []
        picks += _finalists(study_dir, qual, symbol)
        for role, vid in picks:
            x = d.loc[vid]
            rows.append({**base, "test": MT_DSR, "universe": UNIVERSES[0][0], "role": role, "vid": vid,
                         "N": int(N), "sr_w_raw": float(x.sr_w_raw), "sharpe_w": float(x.sharpe_w),
                         "skew_w": float(x.skew_w), "kurt_w": float(x.kurt_w), "var_sr_trials": var,
                         "var_sr_null": var_null, "e_max_sr": sr0, "e_max_sr_null": sr0_null,
                         "e_max_sr_ann": sr0 * math.sqrt(52.0) if _finite(sr0) else np.nan,
                         "e_max_sr_null_ann": sr0_null * math.sqrt(52.0) if _finite(sr0_null) else np.nan,
                         "dsr": _dsr(x.sr_w_raw, T, x.skew_w, x.kurt_w, sr0),
                         "dsr_null": _dsr(x.sr_w_raw, T, x.skew_w, x.kurt_w, sr0_null)})
    out = pd.DataFrame(rows, columns=list(MT_COLUMNS))
    return out


# ───────────────────────────── 7.9: the cumulative count ─────────────────────────────

NOT_COUNTED = ("improve", "balke", "optimise", "sweeps", "levers", "robustness", "candidates")   # 7.9's list
LADDER_N = re.compile(r"Var\[SR\][^\n]*?\bN = ([\d,]+)")
CUM_COLUMNS = ("study", "symbol", "count", "unit", "rows", "duplicates", "source", "how", "status", "best_vid",
               "T_weeks", "sr_w_raw", "e_max_sr_null", "dsr_null")


def _one(g: pd.DataFrame, col: str, what: str) -> int:
    """The one value of ``col`` in a group (a study's N is the same on each of its rows)."""
    if g[col].nunique() != 1:
        raise SecondaryError(f"{what}: {col} is not one number ({sorted(g[col].unique())[:4]})")
    return int(g[col].iloc[0])


def _study1(root: Path) -> Dict[str, int]:
    m = pd.read_csv(root / "tradeiq_rsi" / "multiple_testing.csv", dtype={"symbol": str})
    return {s: _one(g, "N", f"study 1's multiple_testing.csv, {s}") for s, g in m.groupby("symbol")}


def _study2(root: Path) -> Dict[str, int]:
    m = pd.read_csv(root / "tradeiq_2027" / "multiple_testing.csv", dtype={"symbol": str, "universe": str})
    m = m[m.universe == "all variants run"]
    return {s: _one(g, "N_all", f"study 2's multiple_testing.csv, {s}") for s, g in m.groupby("symbol")}


def _study3(root: Path) -> Dict[str, int]:
    m = pd.read_csv(root / "bot_filters" / "multiple_testing.csv", dtype={"design": str})
    out: Dict[str, int] = {}
    for design, g in m.groupby("design", sort=False):
        sym = {"xau": GOLD, "btc": BTC}.get(str(design).split("_")[0])
        if sym is None:
            raise SecondaryError(f"study 3's multiple_testing.csv: design {design!r} is not a gold or BTC design")
        out[sym] = out.get(sym, 0) + _one(g, "N", f"study 3's multiple_testing.csv, {design}")
    return out


def _final10(root: Path) -> Dict[str, int]:
    sel = json.loads((root / "final10" / "selection.json").read_text(encoding="utf-8"))
    return {s: int(n) for s, n in sel["pool_size"].items() if s in SYMBOLS}


def _ladder(root: Path) -> Dict[str, int]:
    out = {}
    for s in SYMBOLS:
        m = LADDER_N.search((root / "ladder" / f"SEARCH_{s}.md").read_text(encoding="utf-8"))
        if m is None:
            raise SecondaryError(f"ladder/SEARCH_{s}.md: no 'Var[SR] ... N = <n>' line")
        out[s] = int(m.group(1).replace(",", ""))
    return out


def _round2(root: Path) -> Dict[str, int]:
    files = sorted((root / "bot_filters_trend").glob("dev_*.csv"))
    if not files:
        raise FileNotFoundError(f"{root / 'bot_filters_trend'}: no dev_*.csv (round 2's Development)")
    seen: Dict[str, set] = {}
    for f in files:
        d = pd.read_csv(f, dtype=str, usecols=["symbol", "vid", "kind"], keep_default_na=False)
        d = d[d.kind.isin(["single", "pair", "exit"])]
        for s, g in d.groupby("symbol"):
            seen.setdefault(s, set()).update(f"{f.stem}|{v}" for v in g.vid)
    return {s: len(v) for s, v in seen.items() if s in SYMBOLS}


# (study, unit, source, how, reader): 7.9's list, each count from its study's own files
COUNT_SOURCES: Tuple[Tuple[str, str, str, str, Callable[[Path], Dict[str, int]]], ...] = (
    ("study 1 (TradeIQ video 1, RSI)", "rows", "tradeiq_rsi/multiple_testing.csv", "N per symbol", _study1),
    ("study 2 (TradeIQ video 2, 2027)", "rows", "tradeiq_2027/multiple_testing.csv",
     "N_all per symbol ('all variants run')", _study2),
    ("study 3 (entry filters, round 1)", "variants", "bot_filters/multiple_testing.csv",
     "N per design, summed per symbol", _study3),
    ("the ladder study", "designs", "ladder/SEARCH_<symbol>.md", "N of its haircut (the Var[SR] line)", _ladder),
    ("FINAL10", "designs", "final10/selection.json", "pool_size per symbol", _final10),
    ("round 2 (entry filters, round 2)", "variants", "bot_filters_trend/dev_*.csv",
     "variants (kind single, pair, exit) per symbol", _round2),
)


def cumulative_count(study_dir: Optional[Path] = None, results_root: Optional[Path] = None,
                     mt: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """
    PREREG 7.9's cumulative count: how many rules and designs have been run on XAUUSDm and BTCUSDm, each count read
    from its study's own files (``COUNT_SOURCES``) and this study's (grid.csv's rows per symbol, the duplicates of
    qualification.csv counted once), per symbol and in all, a lower bound; the searches 7.9 lists as not counted row by
    row; and, with ``mt`` (``multiple_testing``'s frame), the deflated Sharpe of this study's best row at the
    symbol's total N with the null variance 1 / (T - 1).
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    root = Path(REPO_ROOT / "backtest_results" if results_root is None else results_root)
    rows = []
    for study, unit, source, how, reader in COUNT_SOURCES:
        try:
            got = reader(root)
            status = "read"
        except (OSError, KeyError, ValueError) as e:
            got, status = {}, f"missing ({type(e).__name__})"
        for s in SYMBOLS:
            rows.append({"study": study, "symbol": s, "count": got.get(s, np.nan), "unit": unit, "source": source,
                         "how": how, "status": status if s in got or status != "read" else "no rows of the symbol"})
    grid_p, qual_p = study_dir / D.GRID_FILE, study_dir / SEL.QUAL_FILE
    if grid_p.exists() and qual_p.exists():
        g = D.read_grid(study_dir)
        q = _read_qualification(study_dir)
        for s in SYMBOLS:
            n, dup = int((g.symbol == s).sum()), int(((q.symbol == s) & ~q.mt_once).sum())
            rows.append({"study": CUM_THIS, "symbol": s, "count": n - dup, "unit": "rows counted once",
                         "rows": n, "duplicates": dup, "source": "tradeiq_supertrend/grid.csv, qualification.csv",
                         "how": "rows per symbol, duplicates counted once (DEVIATIONS 5)", "status": "read"})
    else:
        rows += [{"study": CUM_THIS, "symbol": s, "count": np.nan, "unit": "rows counted once",
                  "source": "tradeiq_supertrend/grid.csv, qualification.csv", "how": "", "status": "missing"}
                 for s in SYMBOLS]
    df = pd.DataFrame(rows)
    best = {}
    if mt is not None and len(mt):
        b = mt[(mt.test == MT_DSR) & (mt.role == MT_BEST)]
        best = {r.symbol: r for r in b.itertuples(index=False)}
    tot = []
    complete_all = True
    for s in SYMBOLS:
        g = df[df.symbol == s]
        complete = bool(g["count"].notna().all())
        complete_all &= complete
        n_cum = int(np.nansum(g["count"].to_numpy(np.float64)))
        rec = {"study": CUM_TOTAL, "symbol": s, "count": n_cum, "unit": "rows, variants and designs",
               "source": "", "how": "the counts above summed" + ("" if complete else "; some counts are missing"),
               "status": "read" if complete else "incomplete"}
        if s in best:
            r = best[s]
            T = int(r.T_weeks)
            sr0 = _sr0(1.0 / (T - 1), n_cum) if T > 1 else np.nan
            rec.update({"best_vid": r.vid, "T_weeks": T, "sr_w_raw": float(r.sr_w_raw), "e_max_sr_null": sr0,
                        "dsr_null": _dsr(r.sr_w_raw, T, r.skew_w, r.kurt_w, sr0)})
        tot.append(rec)
    both = sum(int(r["count"]) for r in tot)
    tot.append({"study": CUM_TOTAL, "symbol": CUM_BOTH, "count": both, "unit": "rows, variants and designs",
                "source": "", "how": "both symbols", "status": "read" if complete_all else "incomplete"})
    nc = [{"study": f"backtest_results/{name}/", "symbol": CUM_BOTH, "count": np.nan, "unit": "",
           "source": f"{name}/", "how": "not counted row by row (7.9): the total is a lower bound",
           "status": "exists" if (root / name).exists() else "absent"} for name in NOT_COUNTED]
    out = pd.concat([df, pd.DataFrame(tot), pd.DataFrame(nc)], ignore_index=True)
    return out.reindex(columns=list(CUM_COLUMNS))


# ───────────────────────────── 7.10: the placebo entries ─────────────────────────────

def hold_bars(bars, bar, exit_ix, reason) -> np.ndarray:
    """A real trade's holding in signal bars (7.10; study 2's Wyckoff placebo, D7): from its decision bar to the bar
    that holds its last exposed M1 bar (the M1 bar before an exit at an M1 open, the exit's own M1 bar otherwise), at
    least 1."""
    bar = np.asarray(bar, np.int64)
    x = np.asarray(exit_ix, np.int64)
    last = np.where(np.isin(np.asarray(reason, object), AT_OPEN), x - 1, x)
    q = np.searchsorted(np.asarray(bars.i1, np.int64), last, side="left")
    return np.maximum(q - bar, 1).astype(np.int64)


def _ix(m1_t: np.ndarray, t_s: int) -> int:
    """The first M1 bar at or after ``t_s`` (the window's M1 index, as the harness reads a window's end)."""
    return int(np.searchsorted(np.asarray(m1_t, np.int64), int(t_s), side="left"))


def placebo_pool(bars, atr: np.ndarray, m1_t: np.ndarray, runs: Sequence[Tuple[object, object]]
                 ) -> Tuple[np.ndarray, np.ndarray]:
    """7.10: the bars at which the row could have entered, per run of the window (3.7): those that close after the
    run's start, whose fill (the next M1 open, ``bars.ex``) lies inside the run, and whose ATR(14) is above 0 (4.2 step
    3). Returns (the bars, the index of each one's run), in time order."""
    tc, ex = np.asarray(bars.tc, np.int64), np.asarray(bars.ex, np.int64)
    a = np.asarray(atr, np.float64)
    with np.errstate(invalid="ignore"):
        ok = np.isfinite(a) & (a > 0)
    out_b, out_r = [], []
    for k, (rs, rz) in enumerate(runs):
        a_s, z_s = S.s_of(rs), S.s_of(rz)
        iz = _ix(m1_t, z_s)
        b = np.flatnonzero((tc > a_s) & (ex < iz) & ok)
        out_b.append(b)
        out_r.append(np.full(len(b), k, np.int64))
    cat = lambda xs: np.concatenate(xs).astype(np.int64) if xs else np.zeros(0, np.int64)    # noqa: E731
    return cat(out_b), cat(out_r)


def placebo_draws(vid: str, window: str, n_real: int, n_pool: int, n_sets: int = PLACEBO_SETS,
                  seed: int = PLACEBO_SEED) -> np.ndarray:
    """7.10's draws: ``default_rng([20261128, crc32(row id), crc32(window)])`` (crc32 of the UTF-8 bytes), one
    ``integers(0, n_pool, size=(n_sets, n_real))``: row k is placebo set k, column j the placebo of real trade j."""
    rng = np.random.default_rng([int(seed), _crc(vid), _crc(window)])
    return rng.integers(0, int(n_pool), size=(int(n_sets), int(n_real)))


def placebo_lanes(fill: np.ndarray, latest: np.ndarray) -> List[np.ndarray]:
    """Placebo trades (filled at M1 bar ``fill``, out at the latest at M1 bar ``latest``) in lanes of trades that cannot
    overlap: in a lane each fill comes strictly after the previous trade's latest exit (study 2's lanes; greedy, by
    fill), so that no trade of a lane is skipped as busy and each runs as it would alone."""
    import heapq
    order = np.argsort(np.asarray(fill, np.int64), kind="stable")
    heap: List[Tuple[int, int]] = []
    lanes: List[List[int]] = []
    for t in order:
        t = int(t)
        if heap and heap[0][0] < int(fill[t]):
            _, q = heapq.heappop(heap)
        else:
            q = len(lanes)
            lanes.append([])
        lanes[q].append(t)
        heapq.heappush(heap, (int(latest[t]), q))
    return [np.asarray(x, np.int64) for x in lanes]


def _fsum(x) -> float:
    a = np.asarray(x, np.float64)
    return float(math.fsum(a[np.isfinite(a)]))


def placebo_k(totals, real: float) -> int:
    """7.10: the number of placebo sets whose total R14 is at or above the row's ('>='): a set equal to it counts."""
    return int((np.asarray(totals, np.float64) >= float(real)).sum())


def placebo_p(totals, real: float, n_sets: int) -> float:
    """7.10: p = (1 + the number of sets with total R14 >= the row's) / (n_sets + 1), i.e. / 1,001 for the plan's
    1,000 sets (``placebo_k``)."""
    t = np.asarray(totals, np.float64)
    if len(t) != int(n_sets):
        raise ValueError(f"{len(t)} placebo totals for {n_sets} sets")
    return (1.0 + placebo_k(t, real)) / (int(n_sets) + 1.0)


PLACEBO_COLUMNS = ("role", "vid", "symbol", "tf", "stop", "window", "examinable", "word", "note", "runs",
                   "real_trades", "real_r14_total", "r14_total_run", "matches_run", "r14_total_exam", "matches_exam",
                   "n_sets", "pool_bars", "lanes", "p", "sets_at_or_above", "placebo_r14_median", "placebo_r14_p05",
                   "placebo_r14_p95", "seed", "written_utc", "code_changes", "env_changes")
PLACEBO_WINDOW_ORDER = ("dv", "e1", "e2", "e0", "fwd-1", "fwd-2")    # placebo.csv's order of the windows


def placebo_window(mk, ex, v, window: str, runs: Sequence[Tuple[object, object]], n_sets: int = PLACEBO_SETS,
                   seed: int = PLACEBO_SEED, keep_trades: bool = False) -> Dict[str, object]:
    """
    7.10's placebo of one champion ``v`` (its Exec ``ex`` on the market ``mk``) on one window's ``runs``: the real
    trades (the shim's ``run_runs3`` at x1.0, pooled in time order), ``n_sets`` sets of one placebo trade per real
    trade (``placebo_draws`` over ``placebo_pool``; the real trade's side and holding, ``hold_bars``; the stop of the
    row's stop rule), each set's trades executed by ``run_exec3`` in lanes over the drawn bar's run, and p = (1 + the
    sets whose total R14 >= the real total) / (n_sets + 1) (``placebo_p``). Every score comes from the shim's guarded
    entry points, whose guard refuses a sealed window before both freezes. Returns the summary, the per-set totals and,
    with ``keep_trades``, the real and placebo trades.
    """
    stop = str(v.params["stop"])
    if stop not in PLACEBO_STOPS:
        raise SecondaryError(f"{v.id}: stop {stop} has no placebo of 7.10 (S2, S0, SP)")
    tf = v.tf
    bars = mk.tbars(tf)
    n = len(bars)
    atr = np.asarray(S.atr14_of(mk, tf), np.float64)
    real_runs = S.run_runs3(mk, ex, runs, PLACEBO_COST)
    parts = []
    for k, r in enumerate(real_runs):
        t = r.trades.copy()
        t["run"] = k
        parts.append(t)
    real = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    n_real = int(len(real))
    out: Dict[str, object] = {"runs": len(real_runs), "real_trades": n_real, "n_sets": int(n_sets),
                              "real_r14_total": _fsum(real["r14"]) if n_real else 0.0}
    pool, pool_run = placebo_pool(bars, atr, mk.t, runs)
    out["pool_bars"] = int(len(pool))
    if n_real == 0 or len(pool) == 0:
        out.update({"p": np.nan, "sets_at_or_above": np.nan, "lanes": 0, "placebo_r14_median": np.nan,
                    "placebo_r14_p05": np.nan, "placebo_r14_p95": np.nan, "totals": np.zeros(0)})
        return out
    side = real["side"].to_numpy(np.int64)
    hold = hold_bars(bars, real["bar"].to_numpy(np.int64), real["exit_ix"].to_numpy(np.int64),
                     real["reason"].to_numpy(object))
    draws = placebo_draws(v.id, window, n_real, len(pool), n_sets, seed)
    B = pool[draws].ravel()                                         # set-major: index k * n_real + j
    RUN = pool_run[draws].ravel()
    J = np.tile(np.arange(n_real, dtype=np.int64), int(n_sets))
    K = np.repeat(np.arange(int(n_sets), dtype=np.int64), n_real)
    SIDE, H = side[J], hold[J]
    a_b = atr[B]
    if stop == "S2":
        sd, rk = STOP_ATR * a_b, np.full(len(B), np.nan)
    elif stop == "SP":
        m = real["risk"].to_numpy(np.float64) / atr[real["bar"].to_numpy(np.int64)]
        if not (np.isfinite(m).all() and (m > 0).all()):
            raise SecondaryError(f"{v.id}: a real trade without a positive initial risk in ATR(14)")
        sd, rk = m[J] * a_b, np.full(len(B), np.nan)
    else:                                                           # S0: no stop; R's unit 2 x ATR(14)
        sd, rk = np.full(len(B), np.nan), R14_MULT * a_b
    XB = np.where(B + H < n, B + H, -1)
    ex_m1 = np.asarray(bars.ex, np.int64)
    r14 = np.full(len(B), np.nan)
    n_lanes = 0
    pl_frames = []
    for k_run, (rs, rz) in enumerate(runs):
        sel = np.flatnonzero(RUN == k_run)
        if not len(sel):
            continue
        iz = _ix(mk.t, S.s_of(rz))
        latest = np.where(XB[sel] >= 0, np.minimum(ex_m1[np.maximum(XB[sel], 0)], iz), iz)
        for lane in placebo_lanes(ex_m1[B[sel]], latest):
            t = sel[lane]
            E = S.entries(B[t], SIDE[t], stop_dist=sd[t], risk=rk[t], exit_bar=XB[t], tag=t)
            run = S.run_exec3(mk, S.event_exec(tf, entries=E, label=f"placebo {v.id} {window}"), rs, rz, PLACEBO_COST)
            if int(run.counts.get("taken", -1)) != len(t) or len(run.trades) != len(t):
                raise AssertionError(f"{v.id} {window}: a placebo lane skipped or dropped a trade {dict(run.counts)}")
            tag = run.trades["tag"].to_numpy(np.int64)
            r14[tag] = run.trades["r14"].to_numpy(np.float64)
            if keep_trades:
                pl = run.trades.copy()
                pl["set"], pl["trade"], pl["run"] = K[tag], J[tag], k_run
                pl["stop_dist_given"], pl["exit_bar_given"] = sd[tag], XB[tag]
                pl_frames.append(pl)
            n_lanes += 1
    if np.isnan(r14).any():
        raise AssertionError(f"{v.id} {window}: a placebo trade was not executed")
    per = r14.reshape(int(n_sets), n_real)
    totals = np.asarray([math.fsum(row[np.isfinite(row)]) for row in per], np.float64)
    k_ge = placebo_k(totals, out["real_r14_total"])
    p = placebo_p(totals, out["real_r14_total"], int(n_sets))
    out.update({"p": p, "sets_at_or_above": k_ge, "lanes": n_lanes,
                "placebo_r14_median": float(np.median(totals)), "placebo_r14_p05": float(np.quantile(totals, 0.05)),
                "placebo_r14_p95": float(np.quantile(totals, 0.95)), "totals": totals})
    if keep_trades:
        out["real"] = real
        out["placebo"] = pd.concat(pl_frames, ignore_index=True) if pl_frames else pd.DataFrame()
    return out


def _placebo_windows(symbol: str, windows: Optional[Sequence[str]]) -> List[str]:
    """dv and the exams of 3.1 that ``symbol`` has (e1, e2 for gold, e0), or the windows named (fwd-1 and fwd-2 only
    at their re-scores)."""
    names = list(windows) if windows is not None else [MT_WINDOW] + list(PLACEBO_EXAMS)
    bad = [w for w in names if w not in (MT_WINDOW,) + PLACEBO_EXAMS + S.RESCORE_WINDOWS]
    if bad:
        raise ValueError(f"placebo windows: {bad} (dv, {', '.join(PLACEBO_EXAMS)}, fwd-1, fwd-2; PREREG 7.10)")
    return [w for w in names if symbol in S.WINDOWS.get(w, {})]


def _run_r14(study_dir: Path) -> Dict[str, float]:
    """results_run.csv's dv r14_total at x1.0 per row ({} when the file does not exist)."""
    p = Path(study_dir) / D.RESULTS_FILE
    if not p.exists():
        return {}
    r = D.read_results(study_dir)
    r = r[r.window == MT_WINDOW]
    return dict(zip(r.vid, r.r14_total.astype(float))) if "r14_total" in r.columns else {}


def _data(fn, *args, what: str):
    """A decision of DATA.md (tradeiq3_data's files), or DataOrderError naming the part that has not run."""
    try:
        return fn(*args)
    except (KeyError, FileNotFoundError) as e:
        raise D.DataOrderError(f"{what}: {e} (DATA.md's files, PREREG 2.4: part 1 for the runs, part 2 for the rows' "
                               "examinability)") from e


def placebo(study_dir: Optional[Path] = None, modules: Optional[Mapping[str, object]] = None, counts=None,
            loader=None, windows: Optional[Sequence[str]] = None, n_sets: int = PLACEBO_SETS,
            allow_code_change: bool = False, log=print) -> pd.DataFrame:
    """
    ``placebo``: PREREG 7.10's placebo entries of every row FINALISTS.md names, on dv and on each exam window it sits
    (``placebo_window`` on DATA.md's runs; the windows where data_rows.csv makes it not examinable get their word and
    no placebo), after the exam (9.2 step 12; ``exam_record``): the real total R14 beside results_run.csv's on dv and
    beside the exam's own on its windows, a champion the exam made void noted so. Refuses before both freezes and
    without this folder's frozen FINALISTS.md, and other result code or versions unless ``allow_code_change``; the code
    is hashed again after each symbol and before anything is written. Merges this call's lines into placebo.csv and
    placebo_sets.csv.gz (the (row, window) pairs it computed replace theirs; the others stay); writes
    secondary_info.csv and SECONDARY.md. Returns this call's lines.
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    if D._is_real(study_dir) and int(n_sets) != PLACEBO_SETS:
        raise D.StudyFolderError(f"placebo on the study folder draws the plan's {PLACEBO_SETS} sets (PREREG 7.10)")
    wins = {s: _placebo_windows(s, windows) for s in SYMBOLS}       # a window 7.10 does not name: refused first
    modules = D.find_modules() if modules is None else dict(modules)
    D._refuse_test_options(study_dir, "placebo", modules, counts, loader)
    fz = _require_sealed_open(study_dir, "placebo")
    exam = exam_record(study_dir, "placebo", [w for ws in wins.values() for w in ws])
    snap, changed, env_changed = _code_check(fz, modules, allow_code_change, "placebo", log)
    champs = frozen_champions(study_dir, modules, counts, fz)
    loader_fn = loader or _load_default
    run_r14 = _run_r14(study_dir)
    written = _now()
    rows, sets, done = [], [], set()
    for symbol in SYMBOLS:
        mine = [c for c in champs if c.variant.symbol == symbol]
        if not mine:
            continue
        mk = loader_fn(symbol)
        if not isinstance(mk, S.TMarket3) or mk.symbol != symbol:
            raise TypeError(f"the loader gave {mk!r} for {symbol} (a tradeiq3_market.TMarket3 is needed)")
        ctx = S.Context3(mk)
        for c in mine:
            v = c.variant
            ex = modules[c.key].build(v, ctx)
            if not isinstance(ex, C.SignalExec):
                raise TypeError(f"{c.key}.build({v.id}) returned {type(ex).__name__}, not a SignalExec")
            for w in wins[symbol]:
                base = {"role": c.role, "vid": v.id, "symbol": symbol, "tf": v.tf, "stop": v.params["stop"],
                        "window": w, "note": exam.note(v.id, w), "n_sets": int(n_sets),
                        "seed": f"[{PLACEBO_SEED}, crc32(row id), crc32({w})]", "written_utc": written,
                        "code_changes": ";".join(changed), "env_changes": ";".join(env_changed)}
                done.add((v.id, w))
                ok, word = _data(DATA.row_examinable, v.id, w, study_dir, what=f"placebo {v.id} {w}")
                if not ok:
                    rows.append({**base, "examinable": False, "word": word})
                    continue
                runs = _data(DATA.kept_runs, symbol, w, study_dir, what=f"placebo {v.id} {w}")
                got = placebo_window(mk, ex, v, w, runs, n_sets=n_sets)
                rec = {**base, "examinable": True, "word": "", **{k: got[k] for k in got if k != "totals"}}
                real = got["real_r14_total"]
                if w == MT_WINDOW:
                    rr = float(run_r14.get(v.id, np.nan))
                    rec["r14_total_run"], rec["matches_run"] = rr, _same_total(real, rr)
                    same, theirs = rec["matches_run"], D.RESULTS_FILE
                else:
                    rx = float(exam.r14.get((v.id, w), np.nan))
                    rec["r14_total_exam"], rec["matches_exam"] = rx, _same_total(real, rx)
                    same, theirs = rec["matches_exam"], (rescore_csv(w) if w in S.RESCORE_WINDOWS else EXAM_CSV)
                if not same:
                    log(f"WARNING: placebo {v.id} {w}: the real trades' total R14 {real!r} is not {theirs}'s")
                rows.append(rec)
                sets.append(pd.DataFrame({"vid": v.id, "window": w, "set": np.arange(len(got["totals"])),
                                          "trades": int(got["real_trades"]), "r14_total": got["totals"]}))
                log(f"  placebo {v.id} {w}: {got['real_trades']} real trades, {n_sets} sets, p {got['p']:.4f}"
                    + (f" ({VOID})" if base["note"] else ""))
        ctx.cache.clear()
        del ctx, mk
        snap.check(f" (while placebo ran on {symbol})")
    out = pd.DataFrame(rows).reindex(columns=list(PLACEBO_COLUMNS))
    new_sets = pd.concat(sets, ignore_index=True) if sets else pd.DataFrame(columns=list(PLACEBO_SETS_COLUMNS))
    rank = {c.vid: i for i, c in enumerate(champs)}

    def order(vid: str, w: str) -> Tuple[int, int]:
        """FINALISTS.md's order of the rows, then the windows' (``PLACEBO_WINDOW_ORDER``)."""
        wk = PLACEBO_WINDOW_ORDER.index(w) if w in PLACEBO_WINDOW_ORDER else len(PLACEBO_WINDOW_ORDER)
        return rank.get(vid, len(rank)), wk

    lines = _merge_lines(study_dir / PLACEBO_FILE, out, PLACEBO_COLUMNS, done, order)
    set_lines = _merge_lines(study_dir / PLACEBO_SETS_FILE, new_sets, PLACEBO_SETS_COLUMNS, done, order)
    snap.check(" (before placebo.csv was written)")                # last: after the files of record are read
    D.write_csv(lines, study_dir / PLACEBO_FILE)
    D.write_csv(set_lines, study_dir / PLACEBO_SETS_FILE)
    ran = [w for w in PLACEBO_WINDOW_ORDER if any(w in ws for ws in wins.values())]
    _write_info(study_dir, "placebo", code_changes=changed, env_changes=env_changed,
                allow_code_change=bool(allow_code_change), n_sets=int(n_sets), rows=int(len(out)), windows=ran,
                lines=int(len(lines)))
    D.write_text(secondary_md(study_dir), study_dir / MD_FILE)
    return out


# ───────────────────────────── 7.10: the transfer check ─────────────────────────────

def transfer_starts(symbol: str) -> List[Tuple[str, int]]:
    """The candidate starts of ``tr`` on a transfer market: 2021-01-01 (window name 'tr'), then each later calendar
    quarter start before its end ('tr from YYYY-MM-DD'), in time order (7.10, 3.5)."""
    a, z = S.window_span3(TRANSFER_WINDOW, symbol)
    out = []
    for _label, qa, _qz in S.window_quarters3(a, z):
        name = TRANSFER_WINDOW if qa == S.s_of(a) else f"{TRANSFER_WINDOW} from {S.utc(qa).strftime('%Y-%m-%d')}"
        out.append((name, int(qa)))
    return out


def _transfer_plan(symbol: str, deficient: Sequence[str]) -> Tuple[Dict[str, Dict[str, object]], Dict[str, int]]:
    """{candidate window: {runs, data}} for ``DATA.series_checks``, and each candidate's start: the runs the data rule
    keeps from that quarter start (``kept_runs3`` on the window's deficient quarters), 'data' whether it keeps at least
    half of the quarters from there (``examinable_data3``)."""
    _a, z = S.window_span3(TRANSFER_WINDOW, symbol)
    plan, start = {}, {}
    for name, qa in transfer_starts(symbol):
        runs = [(S.s_of(x), S.s_of(y)) for x, y in S.kept_runs3(qa, z, deficient)]
        plan[name] = {"runs": runs, "data": bool(S.examinable_data3(qa, z, deficient))}
        start[name] = qa
    return plan, start


def _read_ok(ex_tab: pd.DataFrame) -> Dict[Tuple[str, str, str, str], Tuple[bool, str, str]]:
    return {(str(r.window), str(r.series), str(r.tf), "" if str(r.volume) in ("nan", "None") else str(r.volume)):
            (_truthy(r.examinable), str(r.reason), str(r.detail)) for r in ex_tab.itertuples(index=False)}


TEX_COLUMNS = ("role", "from_id", "vid", "matched_id", "market", "examinable", "word", "start", "end", "runs",
               "quarters_kept", "detail")
TRANSFER_COLUMNS = ("role", "from_id", "family", "vid", "row", "market", "cost", "start", "end", "runs", "years",
                    "trades", "net", "r_total", "r_per_year", "r14_total", "r14_per_year", "profit_factor",
                    "flagged_trades", "r_total_without_flagged", "r_per_year_without_flagged", "positive",
                    "positive_without_flagged", "label", "note")
VERDICT_COLUMNS = ("role", "from_id", "family", "markets", "examined", "positive", "generalises",
                   "positive_without_flagged", "generalises_without_flagged", "not_examined", "word", "note")
QUARTER_NEEDS = ("symbol", "window", "quarter", "deficient")     # data_quarters.csv's columns the transfer reads


def _transfer_deficient(quarters: pd.DataFrame, market: str, runs: Sequence[Tuple[str, str]], examinable: bool
                        ) -> List[str]:
    """3.7 on ``tr``: the deficient quarters of the market's window (DATA.md part 1's data_quarters.csv), checked
    against part 1's own decisions for (market, tr): data_quarters.csv must hold exactly the window's quarters, and the
    runs and examinability that ``kept_runs3`` and ``examinable_data3`` give on them from the window's start must be
    data_runs.csv's ``runs`` and ``examinable``. DataOrderError otherwise (the data rule would be dropped or moved)."""
    a, z = S.window_span3(TRANSFER_WINDOW, market)
    lack = [c for c in QUARTER_NEEDS if c not in quarters.columns]
    if lack:
        raise D.DataOrderError(f"{market}: {DATA.FILES['quarters']} has no {', '.join(lack)} column (DATA.md part 1)")
    q = quarters[(quarters["symbol"].astype(str) == market) & (quarters["window"].astype(str) == TRANSFER_WINDOW)]
    want = [lab for lab, _qa, _qz in S.window_quarters3(a, z)]
    have = sorted(q["quarter"].astype(str))
    if have != sorted(want):
        raise D.DataOrderError(f"{market}: {DATA.FILES['quarters']} holds {len(have)} quarters of tr, not the window's "
                               f"{len(want)} ({want[0]} to {want[-1]}): run DATA.md part 1 for it (PREREG 2.4, 3.7; "
                               f"python3 -B -m backtesting.research.tradeiq3_data part1 --symbols {market})")
    deficient = DATA.deficient(quarters, market, TRANSFER_WINDOW)
    mine = [(S.s_of(x), S.s_of(y)) for x, y in S.kept_runs3(a, z, deficient)]
    theirs = [(S.s_of(x), S.s_of(y)) for x, y in runs]
    if mine != theirs:
        raise D.DataOrderError(f"{market}: the runs of tr that {DATA.FILES['quarters']}'s deficient quarters give "
                               f"({len(mine)}) are not {DATA.FILES['runs']}'s ({len(theirs)}): DATA.md part 1's files "
                               "disagree (PREREG 3.7)")
    if bool(S.examinable_data3(a, z, deficient)) != bool(examinable):
        raise D.DataOrderError(f"{market}: {DATA.FILES['quarters']} and {DATA.FILES['runs']} disagree on whether tr is "
                               "examinable (data) (PREREG 3.7)")
    return deficient


def _flagged_mask(trades: pd.DataFrame, flagged_ix: np.ndarray) -> np.ndarray:
    """PREREG 3.7: True where a trade's holding (its entry to its exit M1 bar) contains a flagged M1 bar."""
    f = np.sort(np.asarray(flagged_ix, np.int64))
    if not len(trades) or not len(f):
        return np.zeros(len(trades), bool)
    e = trades.entry_ix.to_numpy(np.int64)
    x = trades.exit_ix.to_numpy(np.int64)
    j = np.searchsorted(f, e, side="left")
    jj = np.minimum(j, len(f) - 1)
    return (j < len(f)) & (f[jj] <= x)


def generalises(rows: pd.DataFrame, positive: str = "positive") -> Dict[str, object]:
    """7.10's verdict for one champion from its transfer rows (the champion's, both costs, the markets examined): the
    markets whose total R is above 0 at x1.0 and at x2.0 (column ``positive`` per row), against ``GENERALISE_MIN`` (4 of
    6, or 4 of 5 where one market cannot be examined). Returns examined, positive, generalises."""
    g = rows[rows.row == "champion"]
    by = {}
    for m, h in g.groupby("market", sort=False):
        costs = {float(c): bool(p) for c, p in zip(h.cost, h[positive])}
        by[m] = all(costs.get(float(c), False) for c in TRANSFER_COSTS)
    k = int(sum(by.values()))
    return {"examined": len(by), "positive": k, "generalises": bool(k >= GENERALISE_MIN)}


def transfer(study_dir: Optional[Path] = None, modules: Optional[Mapping[str, object]] = None, counts=None,
             loader=None, markets: Sequence[str] = TRANSFER_SYMBOLS, allow_code_change: bool = False,
             log=print) -> Dict[str, pd.DataFrame]:
    """
    ``transfer``: PREREG 7.10's transfer check. After both freezes and the exam (EXAM.md, exam.csv), every row
    FINALISTS.md names (the VST information champion included) moved unchanged to each transfer market
    (``transfer_variant``) with its matched Supertrend row, its window ``tr`` from the first quarter start at which its
    warm-up fits (``series_checks`` on DATA.md part 1's runs, which must agree with its quarters), run by the shim at
    x1.0 and x2.0; per market the total R, R per year and R14 per year, the same without the trades that hold a flagged
    bar, the silver label; per champion the verdict (``generalises``); a champion the exam made void noted so. The code
    is hashed again after each market and before anything is written. Writes transfer_examinable.csv, transfer.csv,
    transfer_verdicts.csv, results_tr.csv, secondary_info.csv, SECONDARY.md.
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    markets = tuple(markets)
    if D._is_real(study_dir) and markets != TRANSFER_SYMBOLS:
        raise D.StudyFolderError(f"transfer on the study folder runs the six markets of 7.10 ({TRANSFER_SYMBOLS})")
    bad = [m for m in markets if m not in TRANSFER_SYMBOLS]
    if bad:
        raise ValueError(f"{bad}: not transfer markets of 7.10 ({', '.join(TRANSFER_SYMBOLS)})")
    modules = D.find_modules() if modules is None else dict(modules)
    D._refuse_test_options(study_dir, "transfer", modules, counts, loader)
    fz = _require_sealed_open(study_dir, "transfer")
    if not (study_dir / EXAM_MD).exists():
        raise D.DataOrderError(f"{study_dir / EXAM_MD} does not exist: the transfer check runs after both freezes and "
                               "the exam (PREREG 7.10, 9.2 step 12)")
    exam = exam_record(study_dir, "transfer")
    snap, changed, env_changed = _code_check(fz, modules, allow_code_change, "transfer", log)
    champs = frozen_champions(study_dir, modules, counts, fz)
    loader_fn = loader or _load_default
    tex, trs, lines, seen_lines = [], [], [], set()
    for market in markets:
        try:
            quarters = DATA.read_table("quarters", out=study_dir)
            data_runs = DATA.kept_runs(market, TRANSFER_WINDOW, out=study_dir)
            data_ok = DATA.window_examinable(market, TRANSFER_WINDOW, out=study_dir)
        except (KeyError, FileNotFoundError) as e:
            raise D.DataOrderError(f"{market}: DATA.md part 1 has not run for it ({e}): the data rule's counts for tr "
                                   "come after both freezes and before the transfer check (PREREG 2.4, 3.7; "
                                   f"python3 -B -m backtesting.research.tradeiq3_data part1 --symbols {market})") from e
        deficient = _transfer_deficient(quarters, market, data_runs, data_ok)
        plan, start = _transfer_plan(market, deficient)
        mk = loader_fn(market)
        if not isinstance(mk, S.TMarket3) or mk.symbol != market:
            raise TypeError(f"the loader gave {mk!r} for {market} (a tradeiq3_market.TMarket3 is needed)")
        ctx = S.Context3(mk)
        flagged = S.flagged_bars(mk)["m1_ix"].to_numpy(np.int64)
        holes = DATA.holes_s(market, out=study_dir)
        moved = [(c, C.transfer_variant(c.variant, market)) for c in champs]
        moved = [(c, tv, C.matched_variant(tv)) for c, tv in moved]
        reads = DATA.reads_needed([tv for _c, tv, _m in moved])
        ok = _read_ok(DATA.series_checks(ctx, reads, plan)["examinable"])
        z_s = S.s_of(S.window_span3(TRANSFER_WINDOW, market)[1])
        for c, tv, mv in moved:
            own = list(C.reads_of(tv)) + ([] if mv.id == tv.id else list(C.reads_of(mv)))
            rec = {"role": c.role, "from_id": c.vid, "vid": tv.id, "matched_id": mv.id, "market": market}
            pick = None
            for name in plan:
                fails = [(r, ok[(name, r.key, r.tf, r.volume)]) for r in own if not ok[(name, r.key, r.tf,
                                                                                         r.volume)][0]]
                if not fails:
                    pick = name
                    break
            if pick is None:
                first = next(iter(plan))
                why = [ok[(first, r.key, r.tf, r.volume)] for r in own]
                data = any(w[1] == "data" for w in why if not w[0])
                tex.append({**rec, "examinable": False, "word": f"not examinable ({'data' if data else 'warm-up'})",
                            "detail": "; ".join(f"{r.key} on {r.tf}: {w[2] or w[1]}" for r, w in zip(own, why)
                                                if not w[0])})
                continue
            runs = plan[pick]["runs"]
            info = {"start": S.utc(start[pick]).strftime("%Y-%m-%d"), "end": S.utc(z_s).strftime("%Y-%m-%d"),
                    "runs": len(runs)}
            qs = S.window_quarters3(start[pick], z_s)
            kept = f"{sum(1 for q, _a, _z in qs if q not in set(deficient))} of {len(qs)}"
            if not plan[pick]["data"] or not runs:
                tex.append({**rec, **info, "examinable": False, "word": "not examinable (data)", "quarters_kept": kept,
                            "detail": "the data rule keeps fewer than half of the quarters from that start"})
                continue
            tex.append({**rec, **info, "examinable": True, "word": "", "quarters_kept": kept,
                        "detail": "" if pick == TRANSFER_WINDOW else "the warm-up fits from this quarter start"})
            for row_name, var, key in (("champion", tv, c.key), ("matched Supertrend row", mv, "st")):
                if row_name != "champion" and mv.id == tv.id:
                    continue                                        # the champion is its own matched row
                ex = modules[key].build(var, ctx)
                x1 = None
                line = {**var.ident(), "window": TRANSFER_WINDOW, "start": info["start"], "end": info["end"]}
                for cost in TRANSFER_COSTS:
                    rs = S.run_runs3(mk, ex, runs, cost)
                    sc = S.scores_runs3(rs, x1_runs=x1 if cost == 2.0 else None, inputs=C.score_inputs(ex, holes=holes))
                    if cost == 1.0:
                        x1 = rs
                    tr = pd.concat([r.trades for r in rs], ignore_index=True)
                    fl = _flagged_mask(tr, flagged)
                    R = tr["r"].to_numpy(np.float64) if len(tr) else np.zeros(0)
                    r_ex = _fsum(R[~fl])
                    years = float(sc["years"])
                    line.update({k + S.suffix(cost): x for k, x in sc.items()})
                    line["r_total_noflag" + S.suffix(cost)] = r_ex
                    trs.append({"role": c.role, "from_id": c.vid, "family": c.variant.family, "vid": var.id,
                                "row": row_name, "market": market, "cost": float(cost), **info, "years": years,
                                "trades": int(sc["trades"]), "net": float(sc["net"]), "r_total": float(sc["r_total"]),
                                "r_per_year": float(sc["r_per_year"]), "r14_total": float(sc["r14_total"]),
                                "r14_per_year": float(sc["r14_per_year"]), "profit_factor": float(sc["profit_factor"]),
                                "flagged_trades": int(fl.sum()), "r_total_without_flagged": r_ex,
                                "r_per_year_without_flagged": r_ex / years if years > 0 else np.nan,
                                "positive": bool(float(sc["r_total"]) > 0), "positive_without_flagged": bool(r_ex > 0),
                                "label": NOT_CLEAN if (market == SILVER and c.variant.family == "ST"
                                                       and row_name == "champion") else "",
                                "note": exam.note(c.vid) if row_name == "champion" else ""})
                # one line per row, from_id and start: gold's and BTC's rows can share an id on a transfer market, and
                # a matched row two champions share runs from each champion's start
                ident = (var.id, str(var.params.get("from_id", "")), info["start"])
                if ident not in seen_lines:
                    seen_lines.add(ident)
                    lines.append(D._row_of(key, line))
            log(f"  transfer {c.vid} on {market}: from {info['start']}, {len(runs)} run(s)")
        ctx.cache.clear()
        del ctx, mk
        snap.check(f" (while transfer ran on {market})")
    tex_df = pd.DataFrame(tex).reindex(columns=list(TEX_COLUMNS))
    tr_df = pd.DataFrame(trs).reindex(columns=list(TRANSFER_COLUMNS))
    verdicts = []
    for c in champs:
        g = tr_df[tr_df.from_id == c.vid]
        a = generalises(g) if len(g) else {"examined": 0, "positive": 0, "generalises": False}
        b = generalises(g, "positive_without_flagged") if len(g) else a
        ne = tex_df[(tex_df.from_id == c.vid) & ~tex_df.examinable.astype(bool)]
        verdicts.append({"role": c.role, "from_id": c.vid, "family": c.variant.family, "markets": len(markets),
                         "examined": a["examined"], "positive": a["positive"], "generalises": a["generalises"],
                         "positive_without_flagged": b["positive"], "generalises_without_flagged": b["generalises"],
                         "not_examined": " ".join(f"{m} ({w})" for m, w in zip(ne.market, ne.word)),
                         "word": ("generalises" if a["generalises"] else "does not generalise")
                         + f" ({a['positive']} of {a['examined']} markets with R > 0 at x1.0 and x2.0)",
                         "note": exam.note(c.vid)})
    ver_df = pd.DataFrame(verdicts).reindex(columns=list(VERDICT_COLUMNS))
    res_df = pd.DataFrame(lines)
    snap.check(" (before the transfer files were written)")
    D.write_csv(tex_df, study_dir / TRANSFER_EXAMINABLE_FILE)
    D.write_csv(tr_df, study_dir / TRANSFER_FILE)
    D.write_csv(ver_df, study_dir / TRANSFER_VERDICTS_FILE)
    D.write_csv(res_df, study_dir / TRANSFER_RESULTS_FILE)
    _write_info(study_dir, "transfer", code_changes=changed, env_changes=env_changed,
                allow_code_change=bool(allow_code_change), markets=list(markets), rows=int(len(tr_df)))
    D.write_text(secondary_md(study_dir), study_dir / MD_FILE)
    return {"examinable": tex_df, "transfer": tr_df, "verdicts": ver_df, "results": res_df}


# ───────────────────────────── 7.12 and 9.1: the comparisons ─────────────────────────────

KIND_SCRIPT = "each script against Supertrend"
KIND_FILTER = "a filter against no filter"
KIND_EMA = "the EMA against the SMA (C1)"
KIND_CONTROL = "the controls against their script's main rule"
KIND_VOL = "volume on breakouts (C5)"
KIND_EXIT = "the exits against X0 (C6)"
KIND_PLAN = "the script's own plan against its F0 x X0 x S2 row (C6)"
KIND_TWO = "the two-trend-line test (claim 66, C3)"
KIND_COMBO = "our combinations against the scripts alone (C3, C6, C7)"
KIND_LO = "long only against both sides (C8)"
KINDS = (KIND_SCRIPT, KIND_FILTER, KIND_EMA, KIND_CONTROL, KIND_VOL, KIND_EXIT, KIND_PLAN, KIND_TWO, KIND_COMBO,
         KIND_LO)
EMA_SMA = {"E200": "F1", "E200-4H": "F2-4H", "E200-1D": "F2-1D"}        # 7.12 C1
CONTROLS = {"RMI-R": ("RMI", "does volume help? (RMI-R: RSI(14) alone in place of x)"),
            "AT-R": ("AT", "does volume help? (AT-R: RSI(14) in place of the MFI)"),
            "VS-H": ("VS-T", "does volume help? (VS-H: the same pipeline on ta.supertrend of hl2)"),
            "SNP-X": ("SNP", "does the checklist help? (SNP-X: the preset's EMA cross alone)"),
            "SMB-CH": ("SMB", "does smart money beat a channel? (SMB-CH: a plain 50-bar channel break)")}   # 7.12
SCRIPT_QUESTION = {"PPST": "do pivots help? (7.12)", "PMAX": "does the EMA cross help? (7.12)"}
EXIT_TOKENS = ("XT2", "XT3", "XBE", "XTL")                              # 7.12 C6
PLAN_RULES = ("SNP-M", "SMB-X1")                                        # 7.12 C6
AG_FILTERS = ("AG-PPST", "AG-PMAX", "AG-ST")                            # C3's second trend line
OTHER_FAMILY = ("E200", "ADX20", "D50")                                 # claim 66 (b): "another family"
K_AGAINST = "K"        # 7.12: "against its row with K (the script's video filter)": one comparison, whatever the K
PAIR_COLUMNS = ("kind", "token", "against", "against_filter", "question", "symbol", "tf", "script", "side", "vid",
                "base_vid")
UNMATCHED_COLUMNS = ("kind", "token", "against", "vid", "wanted")


def pairs_of(grid: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    7.12's pairs on the gold and BTC rows of ``grid`` (grid.csv's columns): per row, every kind that pairs it, with its
    counterpart's id when the grid holds it (else in the second frame, unmatched). The first row of each pair is the
    one whose token the words judge. Kinds (``KINDS``): each script against Supertrend (9.1, 1.3 question 1; 7.12 for
    PPST and PMAX), a filter against no filter, the EMA against the SMA (C1), the controls, volume on breakouts (C5),
    the exits (C6) and the script's own plan (C6), the two-trend-line test (claim 66), our combinations against the
    scripts alone (C3, C6, C7), long only (C8).
    """
    g = grid[grid.symbol.isin(SYMBOLS)].reset_index(drop=True)
    idx = {}
    st_rows: Dict[Tuple[str, ...], List[Tuple[str, str]]] = {}
    for r in g.itertuples(index=False):
        idx[(r.symbol, r.tf, r.family, r.rule, r.side, getattr(r, "filter"), r.exit, r.stop)] = r.vid
        if r.family == "ST":
            st_rows.setdefault((r.symbol, r.tf, r.side, getattr(r, "filter"), r.exit, r.stop), []).append((r.rule,
                                                                                                          r.vid))
    rows, missing = [], []

    def st_of(sym, tf, side, filt, ex_, stop) -> Tuple[str, ...]:
        """'The ST row of the same tokens' (7.12): ST's main rule with those tokens, else ST's one row with them
        (ST-SAR for S0); the main rule's id when there is none (listed as unmatched)."""
        have = st_rows.get((sym, tf, side, filt, ex_, stop), [])
        rule = "ST" if any(x == "ST" for x, _v in have) or len(have) != 1 else have[0][0]
        return (sym, tf, "ST", rule, side, filt, ex_, stop)

    def add(kind, token, against, question, r, want, against_filter: str = "") -> None:
        base = idx.get(want)
        if base is None or base == r.vid:
            missing.append({"kind": kind, "token": token, "against": against, "vid": r.vid,
                            "wanted": "|".join(want)})
            return
        rows.append({"kind": kind, "token": token, "against": against, "against_filter": against_filter,
                     "question": question, "symbol": r.symbol, "tf": r.tf, "script": r.script, "side": r.side,
                     "vid": r.vid, "base_vid": base})

    for r in g.itertuples(index=False):
        filt = getattr(r, "filter")
        sym, tf, fam, rule, side, ex_, stop = r.symbol, r.tf, r.family, r.rule, r.side, r.exit, r.stop
        combo = fam == C.COMBO
        main = C.MAIN_RULE.get(str(r.module)) if not combo else C.MAIN_RULE[str(r.signal)]
        sig_fam = C.FAMILY_OF[str(r.signal)]
        # each script against Supertrend: every row of the script against the ST row of the same tokens
        if not combo and fam != "ST":
            add(KIND_SCRIPT, fam, "ST", SCRIPT_QUESTION.get(fam, "does it beat Supertrend? (9.1; 1.3 question 1)"),
                r, st_of(sym, tf, side, filt, ex_, stop))
        # a filter against no filter (the video's filters, STH, ADX20 and D50 cross-applied, ...)
        if not combo and filt != "F0":
            add(KIND_FILTER, filt, "F0", f"does {filt} help?", r, (sym, tf, fam, rule, side, "F0", ex_, stop))
            if fam == "SMB" and filt == "VOL":
                add(KIND_VOL, "VOL", "F0", "does volume help breakouts? (SMB with VOL)", r,
                    (sym, tf, fam, rule, side, "F0", ex_, stop))
        if not combo and filt in EMA_SMA:
            add(KIND_EMA, filt, EMA_SMA[filt], "does the EMA do better than the SMA? (C1)", r,
                (sym, tf, fam, rule, side, EMA_SMA[filt], ex_, stop))
        if not combo and rule in CONTROLS:
            add(KIND_CONTROL, rule, CONTROLS[rule][0], CONTROLS[rule][1], r,
                (sym, tf, fam, CONTROLS[rule][0], side, filt, ex_, stop))
        if not combo and ex_ in EXIT_TOKENS:
            add(KIND_EXIT, ex_, "X0", f"does {ex_} beat exiting on the opposite signal? (claim 67's question)", r,
                (sym, tf, fam, rule, side, filt, "X0", stop))
        if not combo and rule in PLAN_RULES:
            add(KIND_PLAN, rule, "F0 X0 S2", f"does {rule}, the script's own plan, beat the video's protocol?", r,
                (sym, tf, fam, main, side, "F0", "X0", "S2"))
        # the two-trend-line test: the AG rows and the base set's 4H STH rows (claim 66's set)
        two = (combo and filt in AG_FILTERS and ex_ == "X0" and tf == "4H") or (
            not combo and filt == "STH" and tf == "4H" and rule == main and ex_ == "X0" and stop == "S2")
        if two:
            tfam = sig_fam if combo else fam
            add(KIND_TWO, filt, "F0", "does the second trend line help? (claim 66 (a): it adds nothing)", r,
                (sym, tf, tfam, main, side, "F0", "X0", "S2"))
            for f in OTHER_FAMILY:
                add(KIND_TWO, filt, f, f"does a second trend line beat {f}, a filter of another family? (claim 66 "
                                       "(b))", r, (sym, tf, tfam, main, side, f, "X0", "S2"))
        # our combinations against the scripts alone (questions without the script: a word per symbol pools them)
        if combo:
            k = C.VIDEO_FILTER[str(r.signal)]
            if filt in AG_FILTERS + ("HF200",) and ex_ == "X0":
                add(KIND_COMBO, filt, "F0", f"does {filt} help the script's signal?", r,
                    (sym, tf, sig_fam, main, side, "F0", "X0", "S2"))
                add(KIND_COMBO, filt, K_AGAINST, f"does {filt} beat the script's video filter K?", r,
                    (sym, tf, sig_fam, main, side, k, "X0", "S2"), against_filter=k)
                if filt == "HF200":
                    add(KIND_COMBO, "HF200", "E200", "does the Hull average beat another 200-bar average (E200)?", r,
                        (sym, tf, sig_fam, main, side, "E200", "X0", "S2"))
            elif ex_ == "XAT":
                add(KIND_COMBO, "XAT", "X0", "does the AlphaTrend trail help the script's entries?", r,
                    (sym, tf, sig_fam, main, side, filt, "X0", "S2"))
            elif filt in C.C7_FILTERS:
                add(KIND_COMBO, filt, "F0", f"does study 2's {filt} help the script? (C7, not clean)", r,
                    (sym, tf, sig_fam, main, side, "F0", "X0", "S2"))
            elif ex_ in C.C7_EXITS:
                add(KIND_COMBO, ex_, "X0", f"does study 2's {ex_} help the script? (C7, not clean)", r,
                    (sym, tf, sig_fam, main, side, filt, "X0", "S2"))
        # long only against both sides
        if side == "LO":
            add(KIND_LO, "LO", "LS", "does trading long only help? (C8)", r, (sym, tf, fam, rule, "LS", filt, ex_,
                                                                               stop))
    return (pd.DataFrame(rows, columns=list(PAIR_COLUMNS)), pd.DataFrame(missing, columns=list(UNMATCHED_COLUMNS)))


SCORE_COLS = ("net", "profit_dd", "r14_per_year", "trades")


def compare_pairs(pairs: pd.DataFrame, res: pd.DataFrame, windows: Sequence[str] = COMPARE_WINDOWS + INFO_WINDOWS,
                  examinable: Optional[Mapping[str, set]] = None) -> pd.DataFrame:
    """
    7.12's wins per pair and window (x1.0; results_run.csv's layout): each row's net, P/DD, R14 per year and trades,
    ``<w>_win_net`` (strictly more net) and ``<w>_win_pdd`` (strictly higher P/DD; NaN when a P/DD does not exist).
    A window where either row has no result is NaN; ``examinable`` ({window: the examinable ids}) keeps only the pairs
    whose two rows are examinable there (the exam windows).
    """
    out = pairs.copy()
    idx = {(str(v), str(w)): r for v, w, r in zip(res.vid, res.window, res.itertuples(index=False))}
    for w in windows:
        ok_ids = None if examinable is None else examinable.get(w)
        cols = {f"{w}_{c}": [] for c in ("net", "base_net", "profit_dd", "base_profit_dd", "r14_per_year",
                                         "base_r14_per_year", "trades", "base_trades", "win_net", "win_pdd")}
        for a, b in zip(pairs.vid, pairs.base_vid):
            ra, rb = idx.get((a, w)), idx.get((b, w))
            if ra is None or rb is None or (ok_ids is not None and (a not in ok_ids or b not in ok_ids)) or not (
                    _finite(ra.net) and _finite(rb.net)):           # a line without scores (not examinable) is none
                for c in cols:
                    cols[c].append(np.nan)
                continue
            na, nb = float(ra.net), float(rb.net)
            pa, pb = float(ra.profit_dd), float(rb.profit_dd)
            vals = (na, nb, pa, pb, float(ra.r14_per_year), float(rb.r14_per_year), float(ra.trades),
                    float(rb.trades), bool(na > nb), (pa > pb) if (math.isfinite(pa) and math.isfinite(pb)) else np.nan)
            for c, x in zip(cols, vals):
                cols[c].append(x)
        for c, xs in cols.items():
            out[c] = pd.Series(xs, index=out.index, dtype=object if c.endswith(("win_net", "win_pdd")) else float)
    return out


def _counts(g: pd.DataFrame, w: str) -> Dict[str, object]:
    """The pairs of a group with a result in ``w``, their wins on net, the pairs with both P/DDs, their wins on P/DD
    and the medians of R14 per year of each side."""
    have = g[f"{w}_win_net"].notna()
    wn = g.loc[have, f"{w}_win_net"].astype(bool)
    wp = g.loc[have, f"{w}_win_pdd"].dropna().astype(bool)
    med = lambda s: float(np.median(s.dropna().astype(float))) if s.notna().any() else np.nan    # noqa: E731
    return {f"{w}_pairs": int(have.sum()), f"{w}_wins_net": int(wn.sum()), f"{w}_pairs_pdd": int(len(wp)),
            f"{w}_wins_pdd": int(wp.sum()), f"{w}_r14_per_year_median": med(g.loc[have, f"{w}_r14_per_year"]),
            f"{w}_base_r14_per_year_median": med(g.loc[have, f"{w}_base_r14_per_year"])}


def _word(c: Mapping[str, object], words: Tuple[str, str, str]) -> str:
    """7.12's word from the counts of d and v (study 1's DEVIATIONS 30): more than half of the pairs won on net and on
    P/DD in both halves, the first; at most half on both in both, the second; otherwise the third."""
    ok, bad = {}, {}
    for w in COMPARE_WINDOWS:
        mn = T1._most(int(c[f"{w}_wins_net"]), int(c[f"{w}_pairs"]))
        mp = T1._most(int(c[f"{w}_wins_pdd"]), int(c[f"{w}_pairs_pdd"]))
        ok[w], bad[w] = mn and mp, (not mn) and (not mp)
    if all(ok.values()):
        return words[0]
    if all(bad.values()):
        return words[1]
    return words[2]


def words_table(cmp: pd.DataFrame, windows: Sequence[str] = COMPARE_WINDOWS + INFO_WINDOWS) -> pd.DataFrame:
    """7.12's words per kind, token and counterpart, per symbol, per timeframe and per script (``LEVELS``): the counts
    of every window of ``windows`` (d and v give the words; dv and the exam windows are information). A comparison
    against K pools every script's K; ``against_filters`` lists the Ks of the group."""
    out = []
    for level in LEVELS:
        by = ["kind", "token", "against", *level]
        for key, g in cmp.groupby(by, sort=False):
            rec = dict(zip(by, key))
            rec["level"] = "+".join(level)
            rec["question"] = str(g.question.iloc[0])
            if "against_filter" in g.columns:
                rec["against_filters"] = " ".join(dict.fromkeys(x for x in g.against_filter if isinstance(x, str)
                                                                and x))
            rec["pairs"] = int(len(g))
            for w in windows:
                rec.update(_counts(g, w))
            rec["words"] = _word(rec, C1_WORDS if rec["kind"] == KIND_EMA else WORDS)
            out.append(rec)
    cols = ["kind", "token", "against", "level", "symbol", "tf", "script", "question", "against_filters", "pairs"]
    df = pd.DataFrame(out)
    return df[[c for c in cols if c in df.columns] + [c for c in df.columns if c not in cols]] if len(df) else df


def _exam_frame(study_dir: Path, exam_results) -> Tuple[Optional[pd.DataFrame], Optional[Dict[str, set]]]:
    """The exam windows' rows for 7.12's information counts and the ids examinable on each (data_rows.csv), after both
    freezes only; (None, None) when there are none yet."""
    if exam_results is None:
        p = Path(study_dir) / EXAM_RESULTS_FILE
        if not p.exists():
            return None, None
        exam_results = p
    S.require_both_frozen("the comparisons on e1 and e2")
    if isinstance(exam_results, pd.DataFrame):
        ex = exam_results
    else:
        p = Path(exam_results)
        ex = D.read_results(p.parent, p.name)
    ex = ex[ex.window.isin(list(EXAM_INFO_WINDOWS))]
    if "examinable" in ex.columns:                                   # the exam's own word for each line
        sure = ex[ex.examinable.map(_truthy)]
        ok = {w: set(sure.vid[sure.window == w]) for w in EXAM_INFO_WINDOWS}
    else:
        rows = DATA.read_table("rows", out=study_dir)
        ok = {w: set(rows.vid[(rows.window == w) & rows.examinable.map(_truthy)]) for w in EXAM_INFO_WINDOWS}
    # 7.5 item 2: a row the exam made void (look-ahead) on a window is left out there, as the exam leaves it out of
    # the base rate's shares (results_exam.csv's lookahead_ok False, else its word 'void (look-ahead)')
    void = _void_mask(ex)
    ok = {w: s - set(ex.vid[void & (ex.window == w).to_numpy()]) for w, s in ok.items()}
    # 6.10: C7's rows get words on e0 and the forward windows only, so they are counted on neither e1 nor e2
    c7 = set(ex.vid[[_is_c7(v) for v in ex.vid]])
    return ex, {w: s - c7 for w, s in ok.items()}


def _is_c7(vid: str) -> bool:
    r = C.parse_id(vid)
    return r.filter in C.C7_FILTERS or r.exit in C.C7_EXITS


def comparisons(study_dir: Optional[Path] = None, exam_results=None, log=print) -> Dict[str, pd.DataFrame]:
    """
    ``compare``: 9.1's comparison tables with 7.12's pairs, wins and words, on run's files (grid.csv, results_run.csv:
    d and v for the words, dv beside them) and, after both freezes, the exam's every-row results (``exam_results``: a
    frame or a path in results_run.csv's layout; default results_exam.csv when it exists) on e1 and gold's e2, as
    information. Writes comparisons.csv, comparisons_words.csv, comparisons_unmatched.csv and SECONDARY.md.
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    _check_inputs(study_dir, "the comparisons")
    grid = D.read_grid(study_dir)
    res = D.read_results(study_dir)
    pairs, unmatched = pairs_of(grid)
    cmp = compare_pairs(pairs, res)
    windows = list(COMPARE_WINDOWS + INFO_WINDOWS)
    ex, ok = _exam_frame(study_dir, exam_results)
    if ex is not None:
        e = compare_pairs(pairs, ex, EXAM_INFO_WINDOWS, examinable=ok)
        cmp = pd.concat([cmp, e[[c for c in e.columns if c not in cmp.columns]]], axis=1)
        windows += list(EXAM_INFO_WINDOWS)
    words = words_table(cmp, windows)
    D.write_csv(cmp, study_dir / PAIRS_FILE)
    D.write_csv(words, study_dir / WORDS_FILE)
    D.write_csv(unmatched, study_dir / UNMATCHED_FILE)
    _write_info(study_dir, "compare", pairs=int(len(cmp)), unmatched=int(len(unmatched)), windows=windows)
    D.write_text(secondary_md(study_dir), study_dir / MD_FILE)
    log(f"compare: {len(cmp)} pairs, {len(unmatched)} rows without a counterpart -> {study_dir / WORDS_FILE}")
    return {"pairs": cmp, "words": words, "unmatched": unmatched}


def run_multiple_testing(study_dir: Optional[Path] = None, B_: int = SPA_RESAMPLES, results_root: Optional[Path] = None,
                         log=print) -> Dict[str, pd.DataFrame]:
    """``multiple-testing``: ``multiple_testing`` and ``cumulative_count`` -> multiple_testing.csv,
    cumulative_count.csv, secondary_info.csv and SECONDARY.md."""
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    if D._is_real(study_dir) and (int(B_) != SPA_RESAMPLES or results_root is not None):
        raise D.StudyFolderError(f"multiple testing on the study folder uses the plan's {SPA_RESAMPLES} resamples "
                                 "and the repository's result folders (PREREG 7.9)")
    mt = multiple_testing(study_dir, B_=B_, log=log)
    cum = cumulative_count(study_dir, results_root, mt)
    D.write_csv(mt, study_dir / MT_FILE)
    D.write_csv(cum, study_dir / CUMULATIVE_FILE)
    _write_info(study_dir, "multiple-testing", B=int(B_), rows=int(len(mt)))
    D.write_text(secondary_md(study_dir), study_dir / MD_FILE)
    return {"multiple_testing": mt, "cumulative": cum}


# ───────────────────────────── SECONDARY.md ─────────────────────────────

def _f(x, nd: int = 3) -> str:
    return f"{float(x):.{nd}f}" if _finite(x) else "-"


def _p(x) -> str:
    return f"{float(x):.4f}" if _finite(x) else "-"


def _read(study_dir: Path, name: str) -> Optional[pd.DataFrame]:
    p = Path(study_dir) / name
    return pd.read_csv(p, keep_default_na=False, na_values=[""]) if p.exists() else None


def _text(x) -> str:
    """A text cell of a file read by ``_read`` ('' where it is empty)."""
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else str(x)


def _placebo_note(r) -> str:
    """placebo.csv's note for SECONDARY.md: the word of a window the row is not examinable on, the exam's void, and a
    real total that is not results_run.csv's (dv) or the exam's (its windows)."""
    out = [] if _truthy(r.examinable) else [_text(r.word)]
    out.append(_text(getattr(r, "note", "")))
    if _truthy(r.examinable):
        col, theirs = ("matches_run", D.RESULTS_FILE) if r.window == MT_WINDOW else ("matches_exam", "the exam's")
        if not _truthy(getattr(r, col, True)):
            out.append(f"the real total R14 is not {theirs}")
    return "; ".join(x for x in out if x)


def secondary_md(study_dir: Optional[Path] = None) -> str:
    """SECONDARY.md: the tables of the secondary checks that exist (multiple testing and the cumulative count, the
    comparisons' words per symbol, the placebo, the transfer check), for RESULTS.md (9.1)."""
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    md = SEL._md
    o = ["# TradeIQ video 3 (the Supertrend family): the secondary checks", "",
         f"Written by `tradeiq3_secondary` on {pd.Timestamp.now(tz='UTC').strftime('%d %b %Y %H:%M')} UTC from the "
         "CSVs in this folder (PREREG 7.9, 7.10, 7.12, 9.1). Information-weighted checks never turn a pass into a "
         "fail or the reverse (3.1).", ""]
    mt = _read(study_dir, MT_FILE)
    if mt is not None and len(mt):
        spa = mt[mt.test == MT_SPA]
        o += ["## Multiple testing (7.9)", "",
              "On the weekly P/L of the `dv` runs at x1.0; studentised stationary bootstrap, a mean block of 8 weeks, "
              "5,000 resamples, seed 20261128. Duplicates (DEVIATIONS 5) are counted once.", "",
              md(["Symbol", "Universe", "Benchmark", "Rows", "Duplicates", "N", "Weeks", "SPA p", "Reality Check p",
                  "SPA's best row"],
                 [[NAME.get(r.symbol, r.symbol), r.universe, r.benchmark, int(r.rows), int(r.duplicates), int(r.N),
                   int(r.T_weeks), _p(r.spa_p), _p(r.rc_p), f"`{r.spa_best_vid}`" if str(r.spa_best_vid) else "-"]
                  for r in spa.itertuples(index=False)]), ""]
        ds = mt[mt.test == MT_DSR]
        o += [md(["Symbol", "Row", "Role", "N", "Weeks", "Raw weekly Sharpe", "Var of the trials", "E[max]", "DSR",
                  "E[max], null variance", "DSR, null variance"],
                 [[NAME.get(r.symbol, r.symbol), f"`{r.vid}`", r.role, int(r.N), int(r.T_weeks), _f(r.sr_w_raw, 4),
                   _f(r.var_sr_trials, 6), _f(r.e_max_sr, 4), _p(r.dsr), _f(r.e_max_sr_null, 4), _p(r.dsr_null)]
                  for r in ds.itertuples(index=False)]), ""]
    cum = _read(study_dir, CUMULATIVE_FILE)
    if cum is not None and len(cum):
        o += ["## The cumulative count (7.9): a lower bound", "",
              md(["Study", "Symbol", "Count", "Unit", "Source", "Status"],
                 [[r.study, r.symbol, "-" if not _finite(r["count"]) else f"{int(float(r['count'])):,}", r.unit,
                   r.source, r.status] for _, r in cum.iterrows()]), ""]
        t = cum[(cum.study == CUM_TOTAL) & cum.best_vid.notna() & (cum.best_vid.astype(str) != "")]
        if len(t):
            o += ["The deflated Sharpe of this study's best row at the cumulative N, with the null variance "
                  "(information):", "",
                  md(["Symbol", "Best row", "N", "Weeks", "E[max], null variance", "DSR, null variance"],
                     [[NAME.get(r.symbol, r.symbol), f"`{r.best_vid}`", f"{int(float(r['count'])):,}",
                       int(float(r.T_weeks)), _f(r.e_max_sr_null, 4), _p(r.dsr_null)] for _, r in t.iterrows()]), ""]
    w = _read(study_dir, WORDS_FILE)
    if w is not None and len(w):
        s = w[w.level == "symbol"]
        o += ["## The comparisons (7.12, 9.1): the words per symbol", "",
              "A win is strictly more net at x1.0, and separately a strictly higher P/DD, in `d` and in `v`; the words "
              "are study 1's DEVIATIONS 30 rule. `comparisons_words.csv` has them per timeframe and per script too, "
              "and `dv` (and, after both freezes, `e1` and gold's `e2`) as information.", "",
              md(["Kind", "Token", "Against", "Symbol", "Pairs", "d net", "d P/DD", "v net", "v P/DD", "Words"],
                 [[r.kind, r.token, r.against, NAME.get(r.symbol, r.symbol), int(r.pairs),
                   f"{int(r.d_wins_net)}/{int(r.d_pairs)}", f"{int(r.d_wins_pdd)}/{int(r.d_pairs_pdd)}",
                   f"{int(r.v_wins_net)}/{int(r.v_pairs)}", f"{int(r.v_wins_pdd)}/{int(r.v_pairs_pdd)}",
                   f"**{r.words}**"] for r in s.itertuples(index=False)]), ""]
    pl = _read(study_dir, PLACEBO_FILE)
    if pl is not None and len(pl):
        o += ["## The placebo entries (7.10, information-weighted)", "",
              "1,000 sets of one placebo trade per real trade; the statistic is total R14 at x1.0; p = (1 + the sets "
              "at or above the row's) / 1,001.", "",
              md(["Row", "Role", "Window", "Real trades", "Total R14", "p", "Placebo median", "Placebo 95th", "Note"],
                 [[f"`{r.vid}`", r.role, r.window, "-" if not _finite(r.real_trades) else int(r.real_trades),
                   _f(r.real_r14_total, 2), _p(r.p), _f(r.placebo_r14_median, 2), _f(r.placebo_r14_p95, 2),
                   _placebo_note(r)] for r in pl.itertuples(index=False)]), ""]
    tv = _read(study_dir, TRANSFER_VERDICTS_FILE)
    if tv is not None and len(tv):
        tr = _read(study_dir, TRANSFER_FILE)
        o += ["## The transfer check (7.10, information-weighted)", "",
              "Every champion unchanged on the six transfer markets over `tr`, in R. `tr` is out of sample only for "
              "this study's selection (7.10).", "",
              md(["Champion", "Role", "Examined", "R > 0 at x1.0 and x2.0", "Verdict", "Without flagged trades",
                  "Not examined", "Note"],
                 [[f"`{r.from_id}`", r.role, int(r.examined), int(r.positive), f"**{r.word}**",
                   f"{int(r.positive_without_flagged)} markets", _text(getattr(r, "not_examined", "")),
                   _text(getattr(r, "note", ""))] for r in tv.itertuples(index=False)]), ""]
        if tr is not None and len(tr):
            ch = tr[tr.row == "champion"]
            st = {(r.from_id, r.market, float(r.cost)): r.r14_per_year
                  for r in tr[tr.row != "champion"].itertuples(index=False)}
            st.update({(r.from_id, r.market, float(r.cost)): r.r14_per_year for r in ch.itertuples(index=False)
                       if C.matched_id(r.from_id) == r.from_id})          # a champion that is its own matched row
            x2 = {(r.from_id, r.market): r.r_total for r in ch[ch.cost == 2.0].itertuples(index=False)}
            o += ["Per champion and market at x1.0 (R at x2.0 beside it; the matched Supertrend row's R14 per year "
                  "beside the champion's, 7.10):", "",
                  md(["Champion", "Market", "From", "Trades", "R", "R at x2.0", "R / year", "R14 / year",
                      "Matched ST R14 / year", "R without flagged", "Label"],
                     [[f"`{r.from_id}`", NAME.get(r.market, r.market), r.start, int(r.trades), _f(r.r_total, 2),
                       _f(x2.get((r.from_id, r.market)), 2), _f(r.r_per_year, 2), _f(r.r14_per_year, 2),
                       _f(st.get((r.from_id, r.market, 1.0)), 2), _f(r.r_total_without_flagged, 2),
                       "; ".join(x for x in (_text(r.label), _text(getattr(r, "note", ""))) if x)]
                      for r in ch[ch.cost == 1.0].itertuples(index=False)]), ""]
    return "\n".join(o) + "\n"


# ───────────────────────────── command line ─────────────────────────────

ERRORS = (D.GridError, D.StudyFolderError, D.DataOrderError, D.CodeChangedError, S.SealedError, SecondaryError,
          FileExistsError, FileNotFoundError)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """``multiple-testing``, ``compare``, ``placebo``, ``transfer`` and ``md`` (the command's name first, as the driver
    hands commands over)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog="python -B -m backtesting.research.tradeiq3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = {"multiple-testing": sub.add_parser("multiple-testing", help="PREREG 7.9: SPA, Reality Check, deflated Sharpe, "
                                                                     "the cumulative count -> multiple_testing.csv, "
                                                                     "cumulative_count.csv"),
         "compare": sub.add_parser("compare", help="PREREG 7.12, 9.1: the pairs, wins and words -> comparisons*.csv"),
         "placebo": sub.add_parser("placebo", help="PREREG 7.10: the placebo entries of every champion (after both "
                                                   "freezes) -> placebo.csv"),
         "transfer": sub.add_parser("transfer", help="PREREG 7.10: every champion on the six transfer markets (after "
                                                     "both freezes and the exam) -> transfer*.csv"),
         "md": sub.add_parser("md", aliases=["secondary-md"], help="SECONDARY.md again from the CSVs")}
    for c in p.values():
        c.add_argument("--study-dir", type=Path, default=None, help="default backtest_results/tradeiq_supertrend")
    for c in ("multiple-testing", "compare", "placebo", "transfer"):
        p[c].add_argument("--rules", default=None, help="a module (or .py) whose MODULES replaces the rule modules "
                                                        "(tests only)")
    p["compare"].add_argument("--exam-results", type=Path, default=None,
                              help=f"the exam's every-row results (default {EXAM_RESULTS_FILE} when it exists)")
    p["placebo"].add_argument("--windows", nargs="+", default=None,
                              help="default dv and the symbol's exams (e1, e2, e0); fwd-1 / fwd-2 at their re-scores")
    for c in ("placebo", "transfer"):
        p[c].add_argument("--allow-code-change", action="store_true",
                          help="compute with result code other than FINALISTS.md's (recorded)")
    a = ap.parse_args(argv)
    if getattr(a, "rules", None) and (a.study_dir is None or D._is_real(a.study_dir)):
        print(f"StudyFolderError: --rules is for tests: give --study-dir, a folder other than {D.REAL_STUDY_DIR}",
              file=sys.stderr)
        return 2
    study_dir = Path(S.STUDY_DIR if a.study_dir is None else a.study_dir)
    try:
        if a.cmd in ("md", "secondary-md"):
            D.write_text(secondary_md(study_dir), study_dir / MD_FILE)
            return 0
        modules, counts, loader, _holes = D.load_rules(a.rules) if a.rules else (None, None, None, None)
        if a.cmd == "multiple-testing":
            run_multiple_testing(study_dir)
        elif a.cmd == "compare":
            comparisons(study_dir, a.exam_results)
        elif a.cmd == "placebo":
            placebo(study_dir, modules, counts, loader=loader, windows=a.windows,
                    allow_code_change=a.allow_code_change)
        elif a.cmd == "transfer":
            transfer(study_dir, modules, counts, loader=loader, allow_code_change=a.allow_code_change)
    except ERRORS as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
