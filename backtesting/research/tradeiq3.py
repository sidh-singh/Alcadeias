"""
TradeIQ video 3 (the Supertrend family) on gold and BTC (study 4): the driver, first half.

    python -B -m backtesting.research.tradeiq3 grid   [--study-dir DIR]            # PREREG 6.12: the rows, counted
    python -B -m backtesting.research.tradeiq3 data   [ARGS ...]                   # DATA.md (2.4): tradeiq3_data.main
    python -B -m backtesting.research.tradeiq3 run    [--study-dir DIR] [--symbols ..] [--modules ..] [--workers 2]
    python -B -m backtesting.research.tradeiq3 select [ARGS ...]                   # 7.3-7.4: tradeiq3_select.main
    python -B -m backtesting.research.tradeiq3 freeze [ARGS ...]                   # 7.5: tradeiq3_select.main

The commands after select, in the order of 9.2 (steps 12 and 14; compare may run at any time after select), each
handed to the module that writes it with its own name first, as select and freeze are (``HANDOVER``):

    python -B -m backtesting.research.tradeiq3 compare  [ARGS ...]                 # 7.12, 9.1: tradeiq3_secondary.main
    python -B -m backtesting.research.tradeiq3 exam     [ARGS ...]                 # 7.6-7.8: tradeiq3_exam.main
    python -B -m backtesting.research.tradeiq3 exam-md  [ARGS ...]                 # EXAM.md again: tradeiq3_exam.main
    python -B -m backtesting.research.tradeiq3 accounts [ARGS ...]                 # 4.7, 7.11: tradeiq3_accounts.main
    python -B -m backtesting.research.tradeiq3 export   [ARGS ...]                 # 7.11, 9.1: tradeiq3_accounts.main
    python -B -m backtesting.research.tradeiq3 claims   [ARGS ...]                 # 8: tradeiq3_claims.main
    python -B -m backtesting.research.tradeiq3 transfer [ARGS ...]                 # 7.10: tradeiq3_secondary.main
    python -B -m backtesting.research.tradeiq3 placebo  [ARGS ...]                 # 7.10: tradeiq3_secondary.main
    python -B -m backtesting.research.tradeiq3 report   [ARGS ...]                 # 9.1: tradeiq3_report.main
    python -B -m backtesting.research.tradeiq3 rescore  {fwd-1,fwd-2} [ARGS ...]   # 3.1: tradeiq3_exam.main

where ARGS are the module's own (its ``--help``):

    compare   [--study-dir DIR] [--exam-results FILE]
    exam      [--study-dir DIR] [--workers {1,2}] [--no-base-rate] [--no-recheck] [--allow-code-change]
    exam-md   [--study-dir DIR]
    accounts  [--study-dir DIR] [--compare-dir DIR] [--page-dir DIR] [--workers {1,2}] [--no-export] [--no-budget]
              [--allow-code-change]
    export    [--study-dir DIR] [--compare-dir DIR] [--page-dir DIR] [--no-budget] [--allow-code-change]
    claims    [--study-dir DIR] [--no-e1] [--partial] [--allow-code-change]
    transfer  [--study-dir DIR] [--allow-code-change]
    placebo   [--study-dir DIR] [--windows dv e1 ...] [--allow-code-change]
    report    [--study-dir DIR] [--compare-dir DIR]
    rescore   {fwd-1,fwd-2} [--study-dir DIR] [--workers {1,2}] [--no-base-rate] [--no-recheck] [--allow-code-change]

with, for tests on other folders only, ``--rules STUB.py`` (all but exam-md and report) and claims' ``--boot N`` and
``--draws N``, refused without ``--study-dir`` and on the study folder. All but compare and report run only after both
freezes and refuse before them (3.6: ``SealedError``, exit code 2); compare and report read run's windows until then,
and refuse (``SealedError``) a sealed window's file they would read (compare: the exam's every-row results). transfer
needs DATA.md part 1 of the six transfer markets first (``data part1 --symbols ...``, after both freezes). The commands
that load markets (exam, rescore, accounts, claims, transfer, placebo) go through the agents' memory lock
(``heavy.sh``, 3.6): one symbol at a time, never beside round 2's BTC runs. 7.9's ``multiple-testing`` (after select)
and ``md`` (SECONDARY.md again) are not handed over: ``python -B -m backtesting.research.tradeiq3_secondary
multiple-testing|md [--study-dir DIR]``.

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; its sha256 is in ``PREREG.md.sha256``), read
with ``DEVIATIONS.md``. This file is the first half of the driver of PREREG 9.1: ``grid``, ``run`` and the hand-over of
``data``, ``select``, ``freeze`` and the commands after select. The second half (``select`` and ``freeze``) is
``tradeiq3_select.py``, which reads ``run``'s files through ``read_grid``, ``read_results``, ``read_trades`` and their
siblings below, and runs the look-ahead check of 7.5 item 2 through ``cut_check``. The sections it implements:

* 1.1 and 9.1: the driver's modules are the eight script keys (st, ppst, rmi, ps, pmax, smb, vst, at) and combo, each
  a rule module ``backtesting/research/tradeiq3_rules_<key>.py`` with study 2's contract: ``variants(symbol)`` and
  ``build(variant, ctx)``, and optionally ``describe(variant)`` and ``warm(ctx, variants)``. They are found by import;
  the driver works with any subset that exists (``grid`` and ``run`` say which are missing).
* 6.1-6.12 (``grid``): every row of every module on gold, BTC and the four claim markets, checked row by row (its id,
  tokens, family, status, timeframe, its matched Supertrend row of 7.6) and counted per module, symbol, family and
  status against the plan's table (``COUNT_TABLE``, transcribed from 6.1-6.11), which must itself equal
  ``tradeiq3_rules_common.expected_rows``. Any difference stops the grid. 6.12's split of the eligible rows into
  selectable and not examinable is ``DATA.md``'s (part 2, 2.4: the warm-up rule of 3.5 decides, not the table); ``grid``
  prints the plan's expected split beside the counts it checks (``PLAN_6_12``).
* 3.1, 3.4, 4.3, 4.6, 6.11 (``run``): every row on ``d``, ``v``, ``dv``, ``cw``, ``cw-a`` and ``cw-b`` (the claim
  markets on ``cw`` and its halves) at x1.0, x1.5 and x2.0, through the shim's ``tradeiq3_market.run_variant3`` with
  ``tradeiq3_rules_common.score_inputs`` (the script's events for ``events_per_year``, XAT's wrong-side bars, the data
  holes of 3.7 for ``hole_trades``). Each window is one continuous run that starts flat.
* 3.3 (the guard): this module loads and scores only through the shim (``load3``, ``Context3``, ``run_variant3``,
  ``buy_and_hold3``, ``atr14_of``, ``spans3``), never through a loader or scorer of studies 1-2, and assigns no
  attribute of theirs. ``run`` always loads its markets to 2026-11-13 by ``load3`` (``RUN_END``, even after both
  freezes), and refuses once this study's ``FINALISTS.md`` (or ``ABANDONED.md``) exists.
* 7.5 item 2 (``cut_check``, for ``freeze``): a row's ``d`` and ``cw-a`` recomputed on markets cut at 2024-01-01, its
  ``cw`` and ``cw-b`` on markets cut at 2026-11-01, against ``results_run.csv``'s text in every column.
* 7.5 item 3 (the identity of a result): every part ``run`` computes is stamped with the git blob ids of every file a
  result depends on (``RUN_CODE``, every ``tradeiq3_ind_*.py``, the study 2 ports used, every ``tradeiq3_rules_*.py``),
  the versions of Python, numpy, pandas and numba, and the data served (``data_identity``); ``run_info.csv`` records
  them per symbol and module, with the store's spans, which stamp the symbol's _market part and no row's (a refreshed
  store rewrites that part and run_info.csv, and no row). The driver's own blob and that of study 2's driver, whose
  file, part and pool helpers it imports, are recorded, not required (as in study 2).
* 3.4 (an exception on the store's markets, ``withheld``): reported by what was being done, its type and its code
  sites, never its message (which can name a bar outside ``dv``), and from None; the guard's errors pass unchanged.
* 9.2: one symbol at a time, at most 2 workers; DATA.md part 1 (its holes) before ``run``.

The guard's windows and costs are the shim's (``tradeiq3_market.WINDOWS``, ``COSTS``), read at each call. Study 2's
driver (``tradeiq2.py``, frozen) is imported for the helpers ``survey/infra.md`` 3.4 lists as reading no study-2
global (the atomic writes, ``_CsvStream``, the blob ids and the environment, the resumable parts and the fork pool,
``exec_shape``, ``_as_str_frame``); everything that reads study 2's constants is copied here and adapted.

Outputs (the study folder)
--------------------------
``grid``:  grid.csv: study 2's columns (vid, module, symbol, tf, script, family, group, eligible, info, params) and
           study 4's (status, signal, rule, side, filter, exit, stop, volume, matched, reads). ``group`` is the signal
           script's family token (7.4: "at most one per signal script"), ``matched`` the matched Supertrend row of 7.6,
           ``reads`` the series of 3.5 the row reads (``tradeiq3_rules_common.reads_of``, as JSON [key, tf, volume]).
``run``:   results_run.csv: one row per row id and window; study 2's layout (the identity columns, window, start, end,
           every score of 4.6 at x1.0, then with the suffix ``_x15`` at x1.5, then study 4's ``_x2`` at x2.0, then legs
           and lanes) with study 4's columns appended (status, matched). trades_<window>.csv.gz, one per run window:
           study 2's trade columns with every cost, and study 4's risk14 and r14 appended. quarters_run.csv and
           weekly_run.csv.gz: study 2's columns with ``pnl_x2`` (and ``held_x2``) appended, every run window.
           buy_and_hold.csv: 0.01 lot over every run window at the three costs (7.7). run_info.csv: study 2's columns
           (the data served, the rows and the complete ones, the runs, the seconds, the environment, the blob ids) with
           study 4's appended (end, klines_last_day, klines_sha1, holes, holes_sha1, holes_n, store_first_tick,
           store_last_tick). Each row is computed into ``run_parts/`` (written atomically, kept out of git by its own
           ``.gitignore``), so a stopped run resumes where it stopped; the CSVs are assembled in grid order, with the
           same bytes for any number of workers.
``--rules``: tests only: a module whose MODULES / COUNTS / LOADER / HOLES replace the rule modules, the plan's counts,
           the markets and DATA.md's holes (tests/tradeiq3_stub_rules.py); refused without ``--study-dir`` and on the
           study folder itself.

For the second half (``tradeiq3_select.py``: select, freeze)
------------------------------------------------------------
    read_grid(d), read_results(d), read_trades(d, windows=, vids=, costs=, symbols=), read_weekly(d, windows=),
    read_quarters(d), read_buy_and_hold(d), read_run_info(d), check_complete(res, grid), windows_of(symbol)
    checked_grid(modules, counts) -> (grid, pairs); find_modules(); collect; grid_frame; _grid_matches(disk, grid)
    CodeSnapshot.take(modules), stale_code(info, snap), code_changes(...), all_code(modules), info_keys()
    data_check(d, symbols=, loader=, klines=)   7.5 item 3: the data served again against run_info.csv (column names
                                          only); klines={} gets BTC's kline_files3 of the market loaded again
    kline_sha1(files)                     binance_identity's hash of a kline file list (run_info.csv's binance_sha1)
    cut_check(d, vids, modules, counts, loader=)   7.5 item 2: d, cw-a cut at 2024-01-01; cw, cw-b at 2026-11-01
    withheld(real, what), WithheldError   3.4: an exception on the store's markets, by its type and code sites only
    the file names (GRID_FILE, RESULTS_FILE, trades_file(w), QUARTERS_FILE, WEEKLY_FILE, BH_FILE, INFO_FILE,
    HOLES_FILE, FINALISTS_MD) and _refuse_test_options, _refuse_frozen, the errors (GridError, StudyFolderError, ...)

What the plan leaves open is read as the ``READINGS`` list below (for DEVIATIONS.md, before ``run``).
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import importlib
import importlib.util
import json
import sys
import time
import traceback
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from ..config import REPO_ROOT
from . import tradeiq2 as D2
from . import tradeiq2_market as M
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C

SID = "tradeiq_supertrend"                               # the comparison page's source id (9.1)
STUDY_NAME = "TradeIQ video 3 - the Supertrend family"
# the study folder itself (never patched by the tests, unlike tradeiq3_market.STUDY_DIR): test options are refused there
REAL_STUDY_DIR = REPO_ROOT / "backtest_results" / "tradeiq_supertrend"
RULES_PREFIX = "backtesting.research.tradeiq3_rules_"
GOLD, BTC = S.GOLD, S.BTC
SYMBOLS = S.SYMBOLS                                      # 1.4 question 3: the eligible markets
CLAIM_SYMBOLS = S.CLAIM_SYMBOLS                          # 6.11: information rows for the claims
GRID_SYMBOLS = SYMBOLS + CLAIM_SYMBOLS                   # the grid's markets (no transfer market: 7.10)
RUN_WINDOWS = S.RUN_WINDOWS                              # 3.4: d, v, dv, cw, cw-a, cw-b (the claim markets: cw only)
COSTS = S.COSTS                                          # 4.3: x1.0, x1.5, x2.0
TFS = S.TFS                                              # 5.1: 1H, 4H, 1D
RUN_END = S.RUN_END                                      # 3.3: run loads its markets to 2026-11-13, always
MAX_WORKERS = 2                                          # 9.2: "one symbol at a time, at most 2 workers"
NAME = {GOLD: "Gold (XAUUSDm)", BTC: "BTC (BTCUSDm)", "EURUSDm": "EURUSD (EURUSDm)", "GBPUSDm": "GBPUSD (GBPUSDm)",
        "USDJPYm": "USDJPY (USDJPYm)", "USTECm": "Nasdaq (USTECm)"}

# 1.1, 9.1: the driver's modules, in the plan's order (the grid's order within a symbol)
MODULE_KEYS = C.MODULES                                  # st, ppst, rmi, ps, pmax, smb, vst, at, combo
SECTION = {"st": "6.1", "ppst": "6.2", "rmi": "6.3", "ps": "6.4", "pmax": "6.5", "smb": "6.6", "vst": "6.7",
           "at": "6.8", "combo": "6.10"}
FAMILIES = C.FAMILIES                                    # 7.1
MODULE_FAMILIES: Dict[str, Tuple[str, ...]] = {**{k: (C.FAMILY_OF[k],) for k in C.SCRIPTS}, "combo": (C.COMBO,)}
STATUSES = C.STATUSES                                    # 7.2, 6.11, 7.10
NOT_ELIGIBLE = ("sensitivity", "not eligible")           # 6.12's column "Not eligible": 7.2's status of both
CLAIM_MODULES = C.CLAIM_MODULES                          # 6.11: ST and the six

# ───────────────────────────── PREREG 6.1-6.12's counts (the grid check) ─────────────────────────────
#
# (module, family, status, gold rows, BTC rows, where in the plan). Every (module, symbol, family, status) of the grid
# must be here with its number; one the table does not have is an error ("not in the plan").
COUNT_TABLE: Tuple[Tuple[str, str, str, int, int, str], ...] = (
    ("st", "ST", "eligible", 74, 74, "6.1 Total: 76 rows, 74 eligible"),
    ("st", "ST", "sensitivity", 2, 2, "6.1: ST with its own ATR(10) stop (SA), 4H, LS and LO"),
    ("ppst", "PPST", "eligible", 68, 68, "6.2 Total: 73 rows, 68 eligible"),
    ("ppst", "PPST", "sensitivity", 5, 5, "6.2: PP-TIE-L, PP-TIE-R and PP-TIE-B (3), PP with its own ATR(10) stop (2)"),
    ("rmi", "RMI", "eligible", 68, 68, "6.3 Total: 69 gold, 71 BTC; 68 eligible"),
    ("rmi", "RMI", "sensitivity", 1, 3, "6.3: RMI with ADX >= 20 (1); RMI-TICK, BTC only (2)"),
    ("ps", "PS", "eligible", 74, 74, "6.4 Total: 82 rows, 74 eligible"),
    ("ps", "PS", "sensitivity", 8, 8, "6.4: the preset's ATR stop, SNP-V1, SNP-2020 (2 each); SNP-NY on gold, SNP-TICK "
                                      "on BTC (2)"),
    ("pmax", "PMAX", "eligible", 68, 68, "6.5 Total: 76 rows, 68 eligible"),
    ("pmax", "PMAX", "sensitivity", 8, 8, "6.5: its own ATR(10) stop (2), D50B and D50C (4), XPX (2)"),
    ("smb", "SMB", "eligible", 68, 68, "6.6 Total: 71 rows, 68 eligible"),
    ("smb", "SMB", "sensitivity", 3, 3, "6.6: SMB-X3 (2), SMB with ADX >= 20 (1)"),
    ("vst", "VST", "VST information", 80, 80, "6.7 Total: 90 gold, 92 BTC; 80 VST information"),
    ("vst", "VST", "not eligible", 6, 6, "6.7: VS-P, the placebo (not eligible)"),
    ("vst", "VST", "sensitivity", 4, 6, "6.7: its own ATR(10) stop (2), the colour exit (2); VS-T-TICK, BTC only (2)"),
    ("at", "AT", "eligible", 72, 72, "6.8 Total: 76 gold, 78 BTC; 72 eligible"),
    ("at", "AT", "sensitivity", 4, 6, "6.8: its own SMA(14) ATR stop (2), AT-ALT (2); AT-TICK, BTC only (2)"),
    ("combo", "COMBO", "eligible", 26, 26, "6.10 Total: 59 rows, 26 eligible"),
    ("combo", "COMBO", "VST information", 2, 2, "6.10: VST's signal with HF200 (2), VST information"),
    ("combo", "COMBO", "not eligible", 31, 31, "6.10: the C7 rows, FS and FR (24) and XM2 (7)"),
)
# (module, family, status, rows on each claim market, where): 6.11, "14 rows per market and 56 in all"
CLAIM_TABLE: Tuple[Tuple[str, str, str, int, str], ...] = tuple(
    (m, C.FAMILY_OF[m], "claim-market information", 2, "6.11: V(s) and K(s) (PMAX's K7 is LO with D50)")
    for m in CLAIM_MODULES)


@dataclass(frozen=True)
class Count:
    """One line of the grid check: the rows of one module, symbol, family and status (None: counted, not checked)."""
    module: str
    symbol: str
    family: str
    status: str
    n: Optional[int]
    where: str


def counts_of(table=COUNT_TABLE, claim_table=CLAIM_TABLE, claim_symbols: Sequence[str] = CLAIM_SYMBOLS
              ) -> Tuple[Count, ...]:
    """The table's lines as ``Count`` rows: gold's and BTC's of ``table``, and each claim market's of
    ``claim_table``."""
    out: List[Count] = []
    for module, family, status, gold, btc, where in table:
        out += [Count(module, GOLD, family, status, gold, where), Count(module, BTC, family, status, btc, where)]
    for module, family, status, n, where in claim_table:
        out += [Count(module, s, family, status, n, where) for s in claim_symbols]
    return tuple(out)


PREREG_COUNTS = counts_of()


@dataclass(frozen=True)
class Plan612:
    """One family's line of 6.12's table: rows, selectable and not examinable per symbol (the split is the plan's
    expectation; DATA.md part 2 decides it, 2.4), the VST information rows and those examinable on every required
    window (gold / BTC), and the rows that are not eligible (7.2's status: sensitivities included)."""
    family: str
    gold_rows: int
    gold_selectable: int
    gold_not_examinable: Optional[int]
    btc_rows: int
    btc_selectable: int
    btc_not_examinable: Optional[int]
    vst_rows: int
    vst_examinable_gold: Optional[int]
    vst_examinable_btc: Optional[int]
    not_eligible_gold: int
    not_eligible_btc: int


PLAN_6_12: Tuple[Plan612, ...] = (
    Plan612("ST", 76, 68, 6, 76, 68, 6, 0, None, None, 2, 2),
    Plan612("PPST", 73, 62, 6, 73, 62, 6, 0, None, None, 5, 5),
    Plan612("RMI", 69, 66, 2, 71, 66, 2, 0, None, None, 1, 3),
    Plan612("PS", 82, 58, 16, 82, 72, 2, 0, None, None, 8, 8),
    Plan612("PMAX", 76, 62, 6, 76, 62, 6, 0, None, None, 8, 8),
    Plan612("SMB", 71, 66, 2, 71, 66, 2, 0, None, None, 3, 3),
    Plan612("VST", 90, 0, None, 92, 0, None, 80, 76, 54, 10, 12),
    Plan612("AT", 76, 70, 2, 78, 70, 2, 0, None, None, 4, 6),
    Plan612("COMBO", 59, 26, 0, 59, 26, 0, 2, 2, 2, 31, 31),
)
PLAN_TOTALS = {GOLD: {"rows": 672, "selectable": 478, "not_examinable": 40, "vst_rows": 82, "vst_examinable": 78,
                      "not_eligible": 72},
               BTC: {"rows": 678, "selectable": 492, "not_examinable": 26, "vst_rows": 82, "vst_examinable": 56,
                     "not_eligible": 78}}                # 6.12's Total line
PLAN_CLAIM_ROWS = 56                                     # 6.12: "The 56 claim-market rows come on top"
PLAN_ALL_ROWS = 1406                                     # 6.12: "1,350 rows on gold and BTC and 1,406 rows in all"

# where the plan is silent, this code reads it so (each line names what it can move). Every line is to be logged in
# DEVIATIONS.md before `run` (the plan's header: before the result it could affect exists).
READINGS = (
    # the grid
    "grid: the rows are counted per (module, symbol, family, status) against COUNT_TABLE (the counts of 6.1-6.11), "
    "which must equal tradeiq3_rules_common.expected_rows; sensitivities and 'not eligible' rows together are 6.12's "
    "'Not eligible' column; the selectable / not examinable split of 6.12 is DATA.md part 2's (2.4) and is printed "
    "beside the check, not checked",
    "grid: only ST and the six have rows on the claim markets (6.11), AT and COMBO none, the transfer markets none "
    "(7.10 runs the frozen champions there, after both freezes); every gold and BTC row needs its matched Supertrend "
    "row (ST|tf|side|F0|X0|S2, 7.6) in the grid, checked when the st module is present",
    "grid: the column 'group' is the signal script's family token (Variant.script; 7.4: a COMBO row counts as the "
    "script whose signal it trades); 'reads' is tradeiq3_rules_common.reads_of(row): the series of 3.5 the row reads "
    "(its matched row reads ATR(14) and ST (10, 3) on the same timeframe)",
    # the run
    "run: a symbol's windows are the run windows the shim defines for it: gold and BTC d, v, dv, cw, cw-a and cw-b; "
    "the claim markets cw, cw-a and cw-b (6.11); cw-a has d's span and its rows repeat d's (3.1)",
    "run: a row's Exec must be a tradeiq3_rules_common.SignalExec (signal_exec / exec_of): events_per_year and XAT's "
    "wrong-side bars come from it (score_inputs); any other Exec is refused, naming the row",
    "run: hole_trades reads DATA.md's holes (holes.csv in the study folder: symbol, start, end in UTC, the end "
    "exclusive; only holes longer than an hour count, 3.7; a grid symbol without a line has none), restricted to the "
    "market served; on the study folder run refuses without the file (9.2: DATA.md part 1 comes before run); a "
    "part's stamp carries the holes' sha1",
    "run: the trades of every run window at all three costs are kept, one file per window (trades_<window>.csv.gz), "
    "so the re-derivation (d, v, dv) and the claims (cw, cw-a, cw-b) read theirs and no file nears GitHub's 100 MB "
    "limit; the quarters and the weeks of every run window, in one file each",
    "run: the code a result depends on is 7.5 item 3's list (RUN_CODE), every tradeiq3_ind_*.py, the study 2 ports "
    "used (tradeiq2_ind_coil, _msd, _ribbon and _ha, and study 2's tradeiq2_rules_ha for XM2 with the "
    "tradeiq2_rules_ribbon it imports: every study 2 module study 4 reaches by import) and every tradeiq3_rules_*.py "
    "(a rule module may read another's: combo trades the scripts' signals), the same for every row; the driver and "
    "study 2's driver (its file, part and pool helpers) are recorded, not required",
    "run: the data identity of a part is what was served: the M1 arrays' sha1 (time, OHLC, spread, ticks), their "
    "span, count and end, and for BTC the klines set on the market (their last_day and the sha1 of their hours and "
    "volumes) and, from the repository's files, the identity of the Binance 1h kline files they came from (the "
    "shim's kline_files3: each file of the market's span with its published sha256, the list FINALISTS.md records); "
    "the store's first and last tick (its metadata, read once per run on the store's markets) are no part of a row's "
    "stamp, because they lie past the cut and no row reads them: they stamp the symbol's _market part and run_info.csv "
    "records them, so that after a store refresh run rewrites that part (buy-and-hold, the spans) and recomputes no "
    "row, and freeze's refusal of a changed span is cleared by running run again; run notes such a change by the "
    "symbol's name, never a tick",
    "run: one symbol at a time and at most 2 workers (9.2; more is refused); the bars, ATR(14) for R14, the cost "
    "copies and every row's filter masks are built in the parent before the workers fork, so they share them",
    "run: the log names the end each market was served to and its data sha1, never a count or a date of bars outside "
    "dv (3.4); run_info.csv records the data identity 7.5 item 3 requires (the spans DATA.md part 1 prints)",
    "run, data_check and cut_check on the store's markets (no loader given): an exception raised while the store's "
    "spans (its metadata) are read, a market is loaded or identified, buy-and-hold is computed, a module's arrays are "
    "warmed, or a row is built or scored is reported as WithheldError (a RunError) by what was being done (the row's "
    "id, or the job, symbol and module), its type and its code sites (file, line and function of each frame), never "
    "its message, and from None: a guard's bar index, numpy's index or a count from the data start would describe "
    "bars outside dv (3.4: 'by anyone else, nothing'); the guard's errors (SealedError, HoldOutError) and the code "
    "check's pass unchanged; the text is written nowhere; on a test's market (a loader given) the message is kept",
    "run: results_run.csv is written one row id at a time (its windows together), so the text of its rows never "
    "depends on another row id's values; cut_check compares that text",
    # the look-ahead check freeze runs (7.5 item 2)
    "cut_check: each window is recomputed on the market cut at its own end (d and cw-a at d's end, 2024-01-01; cw and "
    "cw-b at cw's end, 2026-11-01), loaded to that end by load3, the same holes; the result is the same text in every "
    "column of results_run.csv, or the columns that differ",
)


class GridError(ValueError):
    """The rule modules' rows are not PREREG 6's grid (ids, fields, statuses or counts)."""


class StudyFolderError(ValueError):
    """A test-only option (--rules, a count table, a loader, holes) on the study folder itself."""


class DataOrderError(RuntimeError):
    """run needs DATA.md's holes (holes.csv) first: PREREG 9.2 puts DATA.md part 1 (step 3) before run (step 9)."""


class HandoverError(LookupError):
    """A command handed to another module (data, select, freeze) that is not written yet or has no main()."""


CodeChangedError = D2.CodeChangedError                   # the code changed during a run
RunError = D2.RunError                                   # rows whose build or run raised (the others are kept)
PartError = D2.PartError                                 # a part that cannot be read: incomplete


# ───────────────────────────── an exception on the store's markets (PREREG 3.4) ─────────────────────────────
#
# 3.4: until both freezes nothing is printed about bars outside dv "by anyone else" than DATA.md, round 2's BUILD.md, a
# test (whether it passed) and VST's zero-volume assertion. The message of an exception raised while a market of the
# store is loaded or identified, a rule module warms its arrays or a row is built or scored can name such a bar (a
# guard's "bar N" counted from the data start, numpy's index, pandas' Timestamp, a count). On the store's markets (no
# loader given) the driver therefore reports it by what was being done, its type and its code sites only, from None (no
# chained message); the text is kept nowhere, and a failure is reproduced on a synthetic market. The guard's own errors
# and the code check's pass unchanged. On a test's market (a loader given) nothing changes.

WITHHELD = "message withheld, PREREG 3.4"


class WithheldError(RunError):
    """An exception raised on the store's markets, reported by what was being done, its type and its code sites only
    (``withheld``): its message is not printed (PREREG 3.4)."""


PASS_THROUGH = (M.HoldOutError, CodeChangedError, WithheldError)    # the guard's (SealedError), the code check's


def code_sites(tb) -> str:
    """The code a traceback went through, '<file>:<line> in <function>' per frame: never a value, a message or a line
    of source."""
    return " > ".join(f"{Path(f.f_code.co_filename).name}:{n} in {f.f_code.co_name}" for f, n in traceback.walk_tb(tb))


class _Withheld:
    """``withheld``'s context manager."""

    def __init__(self, real: bool, what: str):
        self.real, self.what = bool(real), str(what)

    def __enter__(self) -> "_Withheld":
        return self

    def __exit__(self, typ, e, tb) -> bool:
        if not self.real or e is None or not isinstance(e, Exception) or isinstance(e, PASS_THROUGH):
            return False
        msg = f"{self.what}: {type(e).__name__} at {code_sites(tb)} on the real bars ({WITHHELD})"
        # nor is the exception left in this frame's arguments, which a report may print (pytest's long tracebacks)
        typ = e = tb = None                                                     # noqa: F841
        raise WithheldError(msg) from None


def withheld(real: bool, what: str) -> _Withheld:
    """``with withheld(real, what): ...``: on the store's markets (``real``: no loader given) an exception of the code
    inside, other than the guard's, the code check's and one already withheld, is raised again as
    ``WithheldError("<what>: <type> at <code sites> on the real bars (message withheld, PREREG 3.4)")`` from None; on a
    test's market it passes unchanged."""
    return _Withheld(real, what)


def _attr(mod, names: Sequence[str]):
    for n in names:
        f = getattr(mod, n, None)
        if f is not None:
            return f
    return None


# per module, optional: describe(variant) -> the row in words (FINALISTS.md); warm(ctx, variants) -> None (shared
# arrays computed in the parent before the workers fork, so they share them copy-on-write)
DESCRIBE_NAMES = ("describe",)
WARM_NAMES = ("warm",)

# ───────────────────────────── the rule modules and the grid (PREREG 6) ─────────────────────────────


def find_modules(keys: Sequence[str] = MODULE_KEYS, prefix: str = RULES_PREFIX) -> Dict[str, ModuleType]:
    """The rule modules that exist (``backtesting.research.tradeiq3_rules_<key>``), imported, by key. A module that
    exists but fails to import raises."""
    out = {}
    for k in keys:
        name = prefix + k
        try:
            spec = importlib.util.find_spec(name)
        except ModuleNotFoundError:
            spec = None
        if spec is not None:
            out[k] = importlib.import_module(name)
    return out


def load_rules(spec: str):
    """``--rules`` (tests only): a dotted module name or a .py file whose ``MODULES`` maps keys to rule modules; its
    optional ``COUNTS`` (Count rows) replaces the plan's table, ``LOADER(symbol, end)`` the markets and ``HOLES``
    ({symbol: [(start, end), ...]}) DATA.md's holes. Returns (modules, counts, loader, holes)."""
    if spec.endswith(".py"):
        path = Path(spec).resolve()
        mod = sys.modules.get(path.stem)
        if mod is None or Path(getattr(mod, "__file__", "")).resolve() != path:
            s = importlib.util.spec_from_file_location(path.stem, path)
            mod = importlib.util.module_from_spec(s)
            sys.modules[path.stem] = mod
            s.loader.exec_module(mod)
    else:
        mod = importlib.import_module(spec)
    counts = getattr(mod, "COUNTS", None)
    return (dict(getattr(mod, "MODULES")), (tuple(counts) if counts is not None else None),
            getattr(mod, "LOADER", None), getattr(mod, "HOLES", None))


def _require_api(key: str, mod) -> None:
    if key not in MODULE_KEYS:
        raise GridError(f"{key}: not a rule module of this study ({', '.join(MODULE_KEYS)}; PREREG 1.1, 9.1)")
    for n in ("variants", "build"):
        if not callable(getattr(mod, n, None)):
            raise GridError(f"rule module {key}: no {n}() (the contract: variants(symbol) -> [Variant], "
                            "build(variant, ctx) -> SignalExec)")


def reads_text(v: M.Variant) -> str:
    """The series of 3.5 a row reads (``tradeiq3_rules_common.reads_of``), as JSON: [[key, tf, volume], ...]."""
    return json.dumps([[r.key, r.tf, r.volume] for r in C.reads_of(v)])


def _variant_problems(key: str, symbol: str, v) -> List[str]:
    """Everything wrong with one row a module gave (6, 7.1, 7.2, 6.11): its type, symbol, timeframe, canonical id and
    tokens, module, family, status and eligibility, signal script and the series it reads."""
    where = f"{key}.variants({symbol!r})"
    if not isinstance(v, M.Variant):
        return [f"{where}: {v!r} is not a tradeiq2_market.Variant (tradeiq3_rules_common.variant makes one)"]
    p: List[str] = []
    if v.symbol != symbol:
        p.append(f"{where}: {v.id} has symbol {v.symbol}")
    if v.tf not in TFS:
        p.append(f"{where}: {v.id} has timeframe {v.tf!r} (one of {', '.join(TFS)}; PREREG 5.1)")
    try:
        C.tokens(v)
    except (ValueError, KeyError, TypeError) as e:
        return p + [f"{where}: {v.id!r}: not a row id of the plan ({e})"]
    params = dict(v.params)
    if params.get("module") != key:
        p.append(f"{where}: {v.id} is a row of module {params.get('module')!r}")
    if v.family not in MODULE_FAMILIES[key]:
        p.append(f"{where}: {v.id} has family {v.family!r}, not {key}'s ({', '.join(MODULE_FAMILIES[key])})")
    status = params.get("status")
    if status not in STATUSES:
        p.append(f"{where}: {v.id} has status {status!r} (one of {', '.join(STATUSES)}; PREREG 7.2)")
    elif not isinstance(v.eligible, (bool, np.bool_)) or bool(v.eligible) != (status == "eligible"):
        p.append(f"{where}: {v.id} has eligible={v.eligible!r} with status {status!r}")
    elif not str(v.info).startswith(str(status)):
        p.append(f"{where}: {v.id} has info {v.info!r}, which does not start with its status")
    if symbol in CLAIM_SYMBOLS:
        if status != "claim-market information":
            p.append(f"{where}: {v.id} has status {status!r}, but the claim markets are information only (6.11)")
        if key not in CLAIM_MODULES:
            p.append(f"{where}: {v.id}: the claim markets run ST and the six only (6.11), not {key}")
    signal = params.get("signal")
    if signal not in C.SCRIPTS or v.script != C.FAMILY_OF[signal]:
        p.append(f"{where}: {v.id} has script {v.script!r} for signal {signal!r} (7.4: the signal script's family)")
    if not p:
        try:
            reads_text(v)
        except (KeyError, ValueError) as e:
            p.append(f"{where}: {v.id}: the series it reads are not registered (3.5): {e}")
    return p


def collect(modules: Mapping[str, object]) -> Tuple[List[Tuple[str, M.Variant]], List[str]]:
    """(module key, row) for every grid symbol (gold, BTC, then the claim markets) and module present, in the grid's
    order, and every problem found (fields, duplicate ids, a gold or BTC row whose matched Supertrend row is
    missing)."""
    pairs, problems, seen = [], [], {}
    for symbol in GRID_SYMBOLS:
        for key in MODULE_KEYS:
            mod = modules.get(key)
            if mod is None:
                continue
            for v in list(mod.variants(symbol)):
                bad = _variant_problems(key, symbol, v)
                if bad:
                    problems += bad
                    continue
                if v.id in seen:
                    problems.append(f"duplicate id {v.id!r}: {seen[v.id]} and {key}.variants({symbol!r})")
                    continue
                seen[v.id] = f"{key}.variants({symbol!r})"
                pairs.append((key, v))
    if "st" in modules:
        for key, v in pairs:
            if v.symbol in SYMBOLS and C.matched_id(v) not in seen:
                problems.append(f"{v.id}: its matched Supertrend row {C.matched_id(v)} is not in the grid (7.6)")
    return pairs, problems


GRID_COLUMNS = tuple(D2.GRID_COLUMNS) + ("status", "signal", "rule", "side", "filter", "exit", "stop", "volume",
                                         "matched", "reads")


def grid_frame(pairs: Sequence[Tuple[str, M.Variant]]) -> pd.DataFrame:
    rows = []
    for key, v in pairs:
        d, p = v.ident(), v.params
        rows.append({"vid": d["vid"], "module": key, "symbol": d["symbol"], "tf": d["tf"], "script": d["script"],
                     "family": d["family"], "group": d["script"], "eligible": bool(d["eligible"]), "info": d["info"],
                     "params": d["params"], "status": p["status"], "signal": p["signal"], "rule": p["rule"],
                     "side": p["side"], "filter": p["filter"], "exit": p["exit"], "stop": p["stop"],
                     "volume": p.get("volume", ""), "matched": C.matched_id(v), "reads": reads_text(v)})
    return pd.DataFrame(rows, columns=list(GRID_COLUMNS))


REPORT_COLUMNS = ("module", "symbol", "family", "status", "expected", "got", "check", "where")


def count_report(grid: pd.DataFrame, counts: Sequence[Count], present: Iterable[str]) -> pd.DataFrame:
    """Every (module, symbol, family, status) of the table for the modules present and of the grid: the plan's number,
    the grid's, and whether they agree ('ok', 'DIFFERS', 'not in the plan', 'not checked')."""
    present = set(present)
    got = grid.groupby(["module", "symbol", "family", "status"]).size().to_dict() if len(grid) else {}
    want = {(c.module, c.symbol, c.family, c.status): c for c in counts if c.module in present}
    rows = []
    for k, c in want.items():
        g = int(got.get(k, 0))
        check = "not checked" if c.n is None else ("ok" if g == c.n else "DIFFERS")
        rows.append(dict(zip(REPORT_COLUMNS, (*k, "-" if c.n is None else c.n, g, check, c.where))))
    for k, g in got.items():
        if k not in want:
            rows.append(dict(zip(REPORT_COLUMNS, (*k, "-", int(g), "not in the plan", ""))))
    return pd.DataFrame(rows, columns=list(REPORT_COLUMNS))


def count_differences(grid: pd.DataFrame, counts: Sequence[Count], present: Iterable[str]) -> pd.DataFrame:
    rep = count_report(grid, counts, present)
    return rep[rep.check.isin(["DIFFERS", "not in the plan"])].reset_index(drop=True)


def rules_common_differences(counts: Optional[Sequence[Count]] = None) -> List[str]:
    """Where the driver's table (``counts``, default ``PREREG_COUNTS``: ``COUNT_TABLE`` and ``CLAIM_TABLE``) and the
    rule layer's (``tradeiq3_rules_common.expected_rows``) give a module and symbol other rows per status: none, if
    both transcribe 6.1-6.11 alike."""
    mine: Dict[Tuple[str, str], Dict[str, int]] = {}
    for c in (PREREG_COUNTS if counts is None else counts):
        if c.n:
            mine.setdefault((c.module, c.symbol), {})[c.status] = int(c.n)
    out = []
    for m in MODULE_KEYS:
        for s in GRID_SYMBOLS:
            a, b = mine.get((m, s), {}), C.expected_rows(m, s)
            if a != b:
                out.append(f"{m} {s}: the driver's table {a}, tradeiq3_rules_common.expected_rows {b}")
    return out


SUMMARY_COLUMNS = ("symbol", "family", "rows", "eligible", "vst_information", "not_eligible", "plan_rows",
                   "plan_selectable", "plan_not_examinable", "plan_vst_information", "plan_not_eligible", "check")


FAMILY_MODULE = {**{C.FAMILY_OF[k]: k for k in C.SCRIPTS}, C.COMBO: "combo"}


def summary_6_12(grid: pd.DataFrame, present: Optional[Iterable[str]] = None) -> pd.DataFrame:
    """6.12's table for gold and BTC: per family (of the modules ``present``, default all) the grid's rows, eligible
    rows, VST information rows and rows not eligible (sensitivities included), beside the plan's. 'check' compares
    what the rule modules fix (the rows, the VST information and the rows not eligible); the plan's selectable / not
    examinable split of the eligible rows is its expectation, which DATA.md part 2 (the warm-up rule) decides."""
    present = set(MODULE_KEYS if present is None else present)
    rows = []
    for s in SYMBOLS:
        g = grid[grid.symbol == s]
        if not len(g):
            continue
        for pl in PLAN_6_12:
            if FAMILY_MODULE[pl.family] not in present:
                continue
            f = g[g.family == pl.family]
            gold = s == GOLD
            want = (pl.gold_rows if gold else pl.btc_rows, pl.vst_rows,
                    pl.not_eligible_gold if gold else pl.not_eligible_btc)
            have = (len(f), int((f.status == "VST information").sum()), int(f.status.isin(NOT_ELIGIBLE).sum()))
            rows.append(dict(zip(SUMMARY_COLUMNS, (
                s, pl.family, have[0], int((f.status == "eligible").sum()), have[1], have[2], want[0],
                pl.gold_selectable if gold else pl.btc_selectable,
                "-" if (pl.gold_not_examinable if gold else pl.btc_not_examinable) is None else
                (pl.gold_not_examinable if gold else pl.btc_not_examinable), want[1], want[2],
                "ok" if have == want else "DIFFERS"))))
    return pd.DataFrame(rows, columns=list(SUMMARY_COLUMNS))


def checked_grid(modules: Mapping[str, object], counts: Optional[Sequence[Count]] = None
                 ) -> Tuple[pd.DataFrame, List[Tuple[str, M.Variant]]]:
    """The grid of the modules present, checked: the contract, every row (``_variant_problems``), unique ids, the
    matched Supertrend rows, and the counts per module, symbol, family and status against the plan's table (which must
    equal the rule layer's) or the test table ``counts``. Raises GridError listing every difference."""
    if not modules:
        raise GridError("no rule module found (backtesting/research/tradeiq3_rules_<key>.py)")
    for k, m in modules.items():
        _require_api(k, m)
    if counts is None:
        bad = rules_common_differences()
        if bad:
            raise GridError("the driver's count table (PREREG 6.1-6.11) and tradeiq3_rules_common.expected_rows "
                            "disagree:\n  " + "\n  ".join(bad))
    pairs, problems = collect(modules)
    if problems:
        raise GridError("the rule modules' rows are not a valid grid:\n  " + "\n  ".join(problems))
    g = grid_frame(pairs)
    diff = count_differences(g, PREREG_COUNTS if counts is None else counts, modules)
    if len(diff):
        raise GridError("the grid's counts differ from the plan's (COUNT_TABLE, PREREG 6.1-6.12):\n"
                        + diff.to_string(index=False))
    return g, pairs


def _missing_modules(modules) -> List[str]:
    return [k for k in MODULE_KEYS if k not in modules]


def windows_of(symbol: str) -> Tuple[str, ...]:
    """The run windows of a symbol (3.4, 6.11): those of ``RUN_WINDOWS`` the shim defines for it (gold and BTC all six;
    the claim markets cw, cw-a and cw-b), read from ``tradeiq3_market.WINDOWS`` at each call."""
    return tuple(w for w in RUN_WINDOWS if symbol in S.WINDOWS.get(w, {}))


# ───────────────────────────── files: names, writes, reads ─────────────────────────────

GRID_FILE = "grid.csv"
RESULTS_FILE = "results_run.csv"
QUARTERS_FILE = "quarters_run.csv"
WEEKLY_FILE = "weekly_run.csv.gz"
BH_FILE = "buy_and_hold.csv"
INFO_FILE = "run_info.csv"
HOLES_FILE = "holes.csv"
FINALISTS_MD = "FINALISTS.md"

write_csv, write_text, _CsvStream = D2.write_csv, D2.write_text, D2._CsvStream


def trades_file(window: str) -> str:
    """The trades of one run window, every row and cost (``trades_d.csv.gz``, ..., ``trades_cw-b.csv.gz``)."""
    if window not in RUN_WINDOWS:
        raise ValueError(f"{window}: not a run window ({', '.join(RUN_WINDOWS)})")
    return f"trades_{window}.csv.gz"


IDENT_COLS = tuple(D2.IDENT_COLS)                         # vid, module, symbol, tf, script, family, group, ...
EXEC_COLS = tuple(D2.EXEC_COLS)                           # legs, lanes
RESULT_EXTRA = ("status", "matched")                      # study 4's, appended
TRADE_COLS = tuple(D2.TRADE_COLS) + ("risk14", "r14")     # 4.4: R14's risk (price) and R14, appended
QUARTER_COLS = tuple(D2.QUARTER_COLS) + ("pnl_x2", "held_x2")
WEEK_COLS = tuple(D2.WEEK_COLS) + ("pnl_x2",)
BH_COLS = tuple(D2.BH_COLS)
INFO_COLS = tuple(D2.INFO_COLS)                           # symbol, m1_bars, first_m1, last_m1, served_until
DATA_COLS = tuple(D2.DATA_COLS)                           # data_sha1, binance_sha1
DATA4_COLS = ("end", "klines_last_day", "klines_sha1", "holes", "holes_sha1", "holes_n", "store_first_tick",
              "store_last_tick")                          # study 4's identity columns of run_info.csv, appended


def _bool(x) -> bool:
    return D2._bool(x)


def read_grid(study_dir: Path) -> pd.DataFrame:
    """grid.csv, every column a string but ``eligible`` (bool)."""
    g = pd.read_csv(Path(study_dir) / GRID_FILE, dtype=str, keep_default_na=False)
    g["eligible"] = g.eligible.map(_bool)
    return g


def _string_columns(columns: Iterable[str]) -> List[str]:
    base = {"vid", "module", "symbol", "tf", "script", "family", "group", "info", "params", "window", "start", "end",
            "status", "matched"}
    streak = {"loss_streak_start", "loss_streak_end"}
    return [c for c in columns if c in base or any(c == s + S.suffix(k) for s in streak for k in COSTS)]


def read_results(study_dir: Path, name: str = RESULTS_FILE) -> pd.DataFrame:
    """results_run.csv: the identity, window and text columns as strings ('' where empty), ``eligible`` as bool, every
    number exactly as written (``float_precision='round_trip'``)."""
    path = Path(study_dir) / name
    head = pd.read_csv(path, nrows=0).columns
    strs = _string_columns(head)
    r = pd.read_csv(path, float_precision="round_trip", dtype={c: str for c in strs}, keep_default_na=False,
                    na_values={c: [""] for c in head if c not in strs})
    r["eligible"] = r.eligible.map(_bool)
    return r


def read_trades(study_dir: Path, windows: Optional[Sequence[str]] = None, vids: Optional[Iterable[str]] = None,
                costs: Optional[Iterable[float]] = None, symbols: Optional[Iterable[str]] = None, times: bool = True,
                chunksize: int = 250_000) -> pd.DataFrame:
    """
    The trades of ``run`` (trades_<window>.csv.gz): every run window by default (a file that does not exist is skipped
    then; a window asked for by name must exist), restricted to the row ids ``vids``, the ``costs`` and the
    ``symbols`` given, read chunk by chunk so that memory holds the rows kept. ``times``: entry_time and exit_time as
    UTC Timestamps (else the text). Columns: ``TRADE_COLS``.
    """
    ws = tuple(RUN_WINDOWS if windows is None else windows)
    keep_v = None if vids is None else set(vids)
    keep_c = None if costs is None else [float(c) for c in costs]
    keep_s = None if symbols is None else set(symbols)
    parts = []
    for w in ws:
        f = Path(study_dir) / trades_file(w)
        if not f.exists():
            if windows is None:
                continue
            raise FileNotFoundError(f"{f}: run `run` first")
        for ch in pd.read_csv(f, float_precision="round_trip", chunksize=chunksize,
                              dtype={"vid": str, "window": str, "reason": str, "reasons": str}):
            m = np.ones(len(ch), bool)
            if keep_v is not None:
                m &= ch.vid.isin(keep_v).to_numpy()
            if keep_c is not None:
                m &= ch.cost.isin(keep_c).to_numpy()
            if keep_s is not None:
                m &= ch.vid.str.split("|").str[0].isin(keep_s).to_numpy()
            if m.any():
                parts.append(ch[m])
    out = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=list(TRADE_COLS))
    out = out.reindex(columns=list(TRADE_COLS))
    if times:
        for c in ("entry_time", "exit_time"):
            out[c] = pd.to_datetime(out[c], utc=True)
    return out


def read_quarters(study_dir: Path) -> pd.DataFrame:
    """quarters_run.csv (every run window: P/L and whether held, per calendar quarter, at the three costs)."""
    return pd.read_csv(Path(study_dir) / QUARTERS_FILE, float_precision="round_trip",
                       dtype={"vid": str, "window": str, "quarter": str, "start": str})


def read_weekly(study_dir: Path, windows: Optional[Sequence[str]] = None) -> pd.DataFrame:
    """weekly_run.csv.gz (the weekly P/L from Saturday 00:00 UTC at the three costs; 7.9 reads dv at x1.0)."""
    w = pd.read_csv(Path(study_dir) / WEEKLY_FILE, float_precision="round_trip",
                    dtype={"vid": str, "window": str, "week_start": str})
    return w if windows is None else w[w.window.isin(list(windows))].reset_index(drop=True)


def read_buy_and_hold(study_dir: Path) -> pd.DataFrame:
    """buy_and_hold.csv (0.01 lot over every run window at the three costs, 7.7)."""
    return pd.read_csv(Path(study_dir) / BH_FILE, float_precision="round_trip",
                       dtype={"symbol": str, "window": str, "start": str, "end": str})


def read_run_info(study_dir: Path) -> pd.DataFrame:
    """run_info.csv, every column a string but the counts (variants, done, runs, workers)."""
    info = pd.read_csv(Path(study_dir) / INFO_FILE, dtype=str, keep_default_na=False)
    for c in ("variants", "done", "runs", "workers"):
        if c in info.columns:
            info[c] = pd.to_numeric(info[c], errors="coerce").fillna(0).astype(int)
    return info


def check_complete(res: pd.DataFrame, grid: pd.DataFrame, name: str = RESULTS_FILE) -> None:
    """Every row of grid.csv has its run windows' rows in results_run.csv, in grid order (raises AssertionError)."""
    want = [(v, w) for v, s in zip(grid.vid, grid.symbol) for w in windows_of(s)]
    got = list(zip(res.vid, res.window))
    if got != want:
        have = set(got)
        lack = [x for x in want if x not in have]
        raise AssertionError(f"{name}: not grid.csv's rows and windows ({len(got)} rows, {len(want)} wanted; "
                             f"{len(lack)} missing, e.g. {lack[:3]}): run `run` first")


# ───────────────────────────── the code's identity (PREREG 7.5 item 3) ─────────────────────────────

DRIVER = "backtesting/research/tradeiq3.py"
STUDY2_DRIVER = "backtesting/research/tradeiq2.py"
# 7.5 item 3's list, apart from the ports and the rule modules (below)
RUN_CODE = ("backtesting/research/tradeiq3_market.py", "backtesting/research/tradeiq3_filters.py",
            "backtesting/research/tradeiq2_market.py", "backtesting/research/tradeiq2_filters.py",
            "backtesting/research/tradeiq_market.py", "backtesting/research/tradeiq_ind.py",
            "backtesting/research/tradeiq.py", "backtesting/research/external.py", "backtesting/research/balke.py",
            "backtesting/config.py", "backtesting/data/store.py")
# 7.5 item 3: "the study-2 ports used": the DMI (ADX20), the dashboard (FS), the ribbon (FR), Heikin Ashi (XM2), and
# study 2's rule module whose M2 overlay XM2 is (tradeiq3_rules_common.m2_overlay), with the ribbon rule module it
# imports (every study 2 module study 4's code reaches by import; a test checks the list)
STUDY2_PORTS = ("backtesting/research/tradeiq2_ind_coil.py", "backtesting/research/tradeiq2_ind_msd.py",
                "backtesting/research/tradeiq2_ind_ribbon.py", "backtesting/research/tradeiq2_ind_ha.py",
                "backtesting/research/tradeiq2_rules_ha.py", "backtesting/research/tradeiq2_rules_ribbon.py")
INFO_FILES = (DRIVER, STUDY2_DRIVER)                     # their blob ids are recorded, not required to be equal


def _rel(path) -> str:
    p = Path(path).resolve()
    try:
        return p.relative_to(REPO_ROOT.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def port_files() -> List[str]:
    """Every port of this study (``tradeiq3_ind_*.py``) in the tree, then the study 2 ports used (``STUDY2_PORTS``)."""
    own = sorted(_rel(p) for p in (REPO_ROOT / "backtesting" / "research").glob("tradeiq3_ind_*.py"))
    return own + list(STUDY2_PORTS)


def rule_files() -> List[str]:
    """Every rule module of this study (``tradeiq3_rules_*.py``, the shared one included) in the tree."""
    return sorted(_rel(p) for p in (REPO_ROOT / "backtesting" / "research").glob("tradeiq3_rules_*.py"))


def module_file(mod) -> str:
    f = getattr(mod, "__file__", None)
    if not f:
        raise ValueError(f"{mod!r}: a rule module needs a __file__ (its code's blob id)")
    return _rel(f)


def run_code(mod) -> List[str]:
    """The files a row of ``mod`` depends on: 7.5 item 3's (the harness, the shim, the filters, studies 1 and 2's
    helpers, every port, every rule module) and the module's own file."""
    return list(dict.fromkeys(list(RUN_CODE) + port_files() + rule_files() + [module_file(mod)]))


def all_code(modules: Mapping[str, object]) -> List[str]:
    files = [DRIVER] + list(RUN_CODE) + port_files() + rule_files() + [module_file(modules[k]) for k in MODULE_KEYS
                                                                     if k in modules]
    return list(dict.fromkeys(files)) + [f for f in INFO_FILES[1:] if (REPO_ROOT / f).exists()]


def info_keys() -> set:
    """The blob keys that are recorded but need not be equal (the driver, study 2's driver)."""
    return {D2._key(f) for f in INFO_FILES}


@dataclass
class CodeSnapshot:
    """
    The code's blob ids (every file of ``all_code``) and the environment as they were when a command started, i.e.
    the code its imported modules run. Every part is stamped with these, never with what the disk holds later, and
    ``check`` hashes the result files again: a file edited while a command runs stops it (``CodeChangedError``)
    rather than letting parts computed by the old code carry the new code's id (study 2's ``CodeSnapshot``).
    """
    modules: Dict[str, object]
    files: Dict[str, List[str]]                 # module key -> the result files of its rows
    blobs: Dict[str, str]                       # 'blob <name>' -> id, every code file
    env: Dict[str, str]

    @classmethod
    def take(cls, modules: Mapping[str, object]) -> "CodeSnapshot":
        files = {k: run_code(m) for k, m in modules.items()}
        return cls(dict(modules), files, D2.blobs_of(all_code(modules)), D2.env_versions())

    def run_blobs(self, key: str) -> Dict[str, str]:
        return {D2._key(f): self.blobs[D2._key(f)] for f in self.files[key]}

    def result_keys(self) -> List[str]:
        return list(dict.fromkeys(D2._key(f) for fs in self.files.values() for f in fs))

    def harness_blobs(self) -> Dict[str, str]:
        return {D2._key(f): self.blobs[D2._key(f)] for f in RUN_CODE}

    def changed(self) -> List[str]:
        """The result files whose blob id is not the snapshot's now (a port or rule module added or removed counts)."""
        now_files = {k: run_code(m) for k, m in self.modules.items()}
        if now_files != self.files:
            a = {f for fs in self.files.values() for f in fs}
            b = {f for fs in now_files.values() for f in fs}
            return sorted(Path(f).name + " (added)" for f in b - a) + sorted(Path(f).name + " (removed)" for f in a - b)
        files = list(dict.fromkeys(f for fs in self.files.values() for f in fs))
        now = D2.blobs_of(files)
        return [k[5:] for k in now if now[k] != self.blobs.get(k)]

    def check(self, where: str = "") -> None:
        bad = self.changed()
        if bad:
            raise CodeChangedError(f"the code changed during the run{where}: {', '.join(bad)}. The parts computed "
                                   "before the change keep the code they were computed with; run again")


def code_changes(recorded: Mapping[str, str], now: Mapping[str, str], keys: Iterable[str]) -> List[str]:
    """The files among ``keys`` (and the result files ``recorded`` has that ``now`` lacks) whose blob ids differ."""
    keys = set(keys) | {k for k in recorded if k.startswith("blob ") and k not in info_keys()}
    return sorted(k[5:] for k in keys if str(recorded.get(k, "")) != str(now.get(k, "")))


def stale_code(info: pd.DataFrame, snap: CodeSnapshot) -> List[str]:
    """The result files and environment entries whose ids now differ from run_info.csv's ('(mixed)' where its rows
    disagree among themselves)."""
    if not len(info):
        return []
    keyed = [c for c in info.columns if c.startswith("blob ") or c.startswith("env ")]
    rec = {c: (str(info[c].iloc[0]) if info[c].astype(str).nunique() == 1 else "(mixed)") for c in keyed}
    out = code_changes(rec, snap.blobs, snap.result_keys())
    out += [k[4:] for k in snap.env if str(rec.get(k, "")) != str(snap.env[k])]
    return out


# ───────────────────────────── the data's identity (PREREG 7.5 item 3) and DATA.md's holes (3.7) ────────────────────

def _sha1_arrays(*arrays) -> str:
    h = hashlib.sha1()
    for a in arrays:
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def kline_sha1(files: Iterable[Tuple[str, str]]) -> str:
    """The sha1 of a list of Binance kline files, one line '<file> <tag>' each: ``binance_identity``'s hash, through
    which freeze checks that FINALISTS.md's kline lines are the files run_info.csv's binance_sha1 covers."""
    h = hashlib.sha1()
    for name, tag in files:
        h.update(f"{name} {tag}\n".encode("utf-8"))
    return h.hexdigest()


def binance_identity(mk: S.TMarket3) -> str:
    """A sha1 over the Binance BTCUSDT 1h kline files the market's klines came from, each with its published sha256
    (its .CHECKSUM, which the fetch verified), else its size, else 'missing', one line '<file> <tag>' each
    (``kline_sha1``): the shim's ``kline_files3`` (the files ``set_klines3`` opened for the market's span, under the
    root and last_day its klines were set with), the same list FINALISTS.md records for BTC (``tradeiq3_select``, from
    the BTC market ``data_check`` loads again). Reads no kline."""
    return kline_sha1(S.kline_files3(mk))


def data_identity(mk: S.TMarket3, real: bool = False) -> Dict[str, object]:
    """What a market served: its M1 span and count and its end (``tradeiq2.market_info``), the sha1 of its arrays (time,
    OHLC, spread, ticks) and, for BTC, the klines set on it (their last_day and the sha1 of their hours and volumes)
    and, from the repository's files (``real``), the identity of the Binance files they came from."""
    out: Dict[str, object] = {**D2.market_info(mk), "data_sha1": _sha1_arrays(mk.t, mk.o, mk.h, mk.l, mk.c, mk.sp,
                                                                                mk.n),
                              "binance_sha1": "", "klines_last_day": "", "klines_sha1": ""}
    kl = getattr(mk, "_binance", None)
    if mk.symbol == BTC and kl is not None:
        out["klines_last_day"] = str((mk.klines or {}).get("last_day", ""))
        out["klines_sha1"] = _sha1_arrays(np.asarray(kl["t"], np.int64), np.asarray(kl["volume"], np.float64))
        if real:
            out["binance_sha1"] = binance_identity(mk)
    return out


def store_spans() -> Dict[str, Dict[str, str]]:
    """The store's first and last tick per grid symbol, from its metadata (``tradeiq3_market.spans3``: no bar is
    read), for run_info.csv (7.5 item 3: "the store spans")."""
    sp = S.spans3()
    return {r.symbol: {"store_first_tick": str(r.first_tick), "store_last_tick": str(r.last_tick)}
            for r in sp.itertuples(index=False) if r.symbol in GRID_SYMBOLS}


HOLE_MIN_S = 3600                                        # 3.7: "a hole of more than an hour"


def _hole_array(pairs) -> np.ndarray:
    """(start, end) pairs (UTC seconds, ISO strings or Timestamps) as an int64 array of the holes longer than an hour,
    in time order."""
    rows = [(S.s_of(a), S.s_of(z)) for a, z in pairs]
    arr = np.asarray(rows, np.int64).reshape(-1, 2)
    if (arr[:, 1] <= arr[:, 0]).any():
        raise ValueError("a hole's end must be after its start")
    arr = arr[(arr[:, 1] - arr[:, 0]) > HOLE_MIN_S]
    return arr[np.argsort(arr[:, 0], kind="stable")]


def read_holes(path: Path) -> Dict[str, np.ndarray]:
    """DATA.md's holes (``holes.csv``: columns symbol, start, end; UTC; the end exclusive): per grid symbol the holes
    longer than an hour (3.7), an empty array for a symbol without one."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    lack = {"symbol", "start", "end"} - set(df.columns)
    if lack:
        raise ValueError(f"{path}: needs the columns symbol, start, end (missing {sorted(lack)})")
    unknown = sorted(set(df.symbol) - set(S.ALL_SYMBOLS))
    if unknown:
        raise ValueError(f"{path}: symbols that are not study 4's: {unknown}")
    out = {s: np.zeros((0, 2), np.int64) for s in GRID_SYMBOLS}
    for s, g in df.groupby("symbol", sort=False):
        if s in GRID_SYMBOLS:
            out[s] = _hole_array(zip(g.start, g.end))
    return out


def holes_for(study_dir: Path, holes: Optional[Mapping[str, object]] = None
              ) -> Tuple[Optional[Dict[str, np.ndarray]], str]:
    """
    The holes ``hole_trades`` counts (3.7, 4.6), per symbol, and where they come from: ``holes`` as given (tests:
    {symbol: [(start, end), ...]}; 'given'), else the study folder's ``holes.csv`` (DATA.md part 1; 'holes.csv'), else
    none ('not given': ``hole_trades`` is NaN). On the study folder itself the file is required (``DataOrderError``):
    9.2 puts DATA.md part 1 before ``run``.
    """
    if holes is not None:
        return {s: _hole_array(holes.get(s, ())) for s in GRID_SYMBOLS}, "given"
    path = Path(study_dir) / HOLES_FILE
    if path.exists():
        return read_holes(path), HOLES_FILE
    if _is_real(study_dir):
        raise DataOrderError(f"{path} does not exist: run needs the holes of DATA.md part 1 first (PREREG 9.2 step "
                             "3; 3.7: columns symbol, start, end in UTC, the end exclusive, every hole of the loaded "
                             "span)")
    return None, "not given"


def _holes_served(holes: Optional[Dict[str, np.ndarray]], mk: S.TMarket3) -> Optional[np.ndarray]:
    """A symbol's holes that start before the end of the market served (None: no holes given)."""
    if holes is None:
        return None
    h = np.asarray(holes.get(mk.symbol, np.zeros((0, 2), np.int64)), np.int64).reshape(-1, 2)
    h = h[h[:, 0] < int(mk.end_s)]
    h.setflags(write=False)
    return h


def holes_id(h: Optional[np.ndarray]) -> str:
    """The sha1 of a symbol's holes as served ('' when none are given)."""
    return "" if h is None else _sha1_arrays(np.asarray(h, np.int64))


# ───────────────────────────── the work: per-row parts and the fork pool ─────────────────────────────
#
# Each row of a job is computed into run_parts/<job>/<module>/<symbol>/<sha1 of its id>.pkl.gz (its rows, trades,
# quarters and weeks) with a sidecar .json (the stamp: the row's identity and params, the windows, the costs, the
# code's blob ids, the environment, the data served, the holes; the part's size and sha1), by study 2's part helpers.
# A part is complete exactly when its sidecar exists, matches and describes the file next to it; anything else is
# computed again. The CSVs are assembled from the parts in grid order.

PARTS = D2.PARTS                                         # "run_parts" (tradeiq2.part_path's folder)
RUN_JOB = "run"


def parts_root(study_dir: Path) -> Path:
    p = Path(study_dir) / PARTS
    p.mkdir(parents=True, exist_ok=True)
    gi = p / ".gitignore"
    if not gi.exists():
        gi.write_text("# per-row work files of tradeiq3 run (resume); not results\n*\n", encoding="utf-8")
    return p


def _side(path: Path) -> Path:
    """A part's sidecar (``tradeiq2.write_part``'s layout)."""
    return Path(path).with_name(Path(path).name.split(".")[0] + ".json")


def _jsonable(x):
    return json.loads(json.dumps(x, sort_keys=True, default=str))


@dataclass
class _Work(D2._Work):
    """Study 2's work unit (job, module, context, rows, paths, stamps, compute), the symbol's holes (3.7) and whether
    its market is the store's (``real``: no loader given; a row's exception is then withheld, 3.4)."""
    holes: Optional[np.ndarray] = None
    real: bool = False


def _load_default(symbol: str, end) -> S.TMarket3:
    return S.load3(symbol, end)


def _score(w: _Work, v: M.Variant, stamp: dict) -> dict:
    """One row: its Exec (``module.build``), then the shim's ``run_variant3`` over the stamp's windows and costs, with
    ``score_inputs`` (the script's events, XAT's wrong-side bars, the holes). On the store's markets (``w.real``) an
    exception of the build or the scoring is reported by the row, its type and its code sites only (``withheld``)."""
    with withheld(w.real, v.id):
        ex = D2._build(w, v)
    if not isinstance(ex, C.SignalExec):
        raise TypeError(f"{w.key}.build({v.id}) returned {type(ex).__name__}, not a tradeiq3_rules_common.SignalExec "
                        "(signal_exec / exec_of: the video's protocol, PREREG 4.2)")
    with withheld(w.real, v.id):
        res = S.run_variant3(w.ctx, v, ex, windows=tuple(stamp["windows"]), costs=tuple(stamp["costs"]),
                             trades_windows=tuple(stamp["trades_windows"]), inputs=C.score_inputs(ex, holes=w.holes))
        shape = D2.exec_shape(ex)
    return {"rows": res.rows, "trades": res.trades, "quarters": res.quarters, "weekly": res.weekly, "kind": ex.kind,
            **shape}


def _warm(ctx: S.Context3, mod, variants: Sequence[M.Variant]) -> None:
    """What the rows read, built in the parent before the fork so the workers share it: the bars of their timeframes
    and ATR(14) on the market there (the shim's R14, 4.4), the cost copies (4.3), each row's ATR(14), filter masks
    (their higher timeframes included) and XM2 overlay (``tradeiq3_rules_common.warm_row``) and the module's own
    ``warm`` (optional)."""
    for tf in [t for t in TFS if any(v.tf == t for v in variants)]:
        ctx.bars(tf)
        S.atr14_of(ctx.mk, tf)
    for cost in COSTS:
        ctx.mk.costed(cost)
    for v in variants:
        C.warm_row(ctx, v)
    w = _attr(mod, WARM_NAMES)
    if w is not None:
        w(ctx, list(variants))


def _market_part(study_dir: Path, job: str, symbol: str) -> Path:
    return Path(study_dir) / PARTS / job / "_market" / f"{symbol}.json"


def _market_stamp(mpath: Path) -> Optional[dict]:
    """The stamp a _market part holds (None: no part, or one that does not read)."""
    try:
        return json.loads(mpath.read_text(encoding="utf-8")).get("stamp")
    except (OSError, ValueError):
        return None


def _market_ok(mpath: Path, mstamp: dict) -> bool:
    return _market_stamp(mpath) == _jsonable(mstamp)


def _market_jsons(study_dir: Path, job: str) -> Dict[str, dict]:
    out = {}
    for s in GRID_SYMBOLS:
        try:
            out[s] = json.loads(_market_part(study_dir, job, s).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return out


def bh_rows(mk: S.TMarket3, windows: Sequence[str]) -> List[dict]:
    """Buy-and-hold of 0.01 lot (7.7) over each window at the three costs (the shim's ``buy_and_hold3``)."""
    out = []
    for w in windows:
        a, z = S.window_span3(w, mk.symbol)
        for cost in COSTS:
            out.append({"symbol": mk.symbol, "window": w, "start": a, "end": z, "cost": cost,
                        **S.buy_and_hold3(mk, a, z, cost)})
    return out


StampOf = Callable[[M.Variant, Dict[str, str], Mapping[str, object], Mapping[str, str], str], dict]


def score_stamp(job: str, windows_of_: Callable[[str], Sequence[str]], trades_of: Callable[[str], Sequence[str]]
                ) -> StampOf:
    """The stamp of a scoring job's part: the row, its windows, the costs, the trades' windows, the code, the
    environment, the data and the holes."""
    return lambda v, blobs, data, env, holes: D2._stamp(job, v, blobs, data, env, windows=list(windows_of_(v.symbol)),
                                                        costs=list(COSTS), trades_windows=list(trades_of(v.symbol)),
                                                        holes=str(holes))


def check_workers(workers) -> int:
    w = int(workers)
    if not 1 <= w <= MAX_WORKERS:
        raise ValueError(f"workers={workers}: 1 or {MAX_WORKERS} (PREREG 9.2: one symbol at a time, at most "
                         f"{MAX_WORKERS} workers)")
    return w


def run_job(study_dir: Path, job: str, pairs: Sequence[Tuple[str, M.Variant]], modules: Mapping[str, object],
            stamp_of: StampOf, compute: Callable, end, bh_windows: Callable[[str], Sequence[str]],
            symbols: Optional[Sequence[str]] = None, keys: Optional[Sequence[str]] = None, workers: int = 2,
            loader=None, holes: Optional[Dict[str, np.ndarray]] = None, holes_source: str = "not given", log=print,
            snap: Optional[CodeSnapshot] = None) -> Dict[str, int]:
    """
    Every row of ``pairs`` (restricted to ``symbols`` / module ``keys``) whose part is not complete for its stamp:
    ``compute(work, row, stamp)`` in study 2's fork pool. One symbol at a time: its market (``loader(symbol, end)``,
    by default ``tradeiq3_market.load3``) loaded first, always, so that its identity is part of every stamp; its
    Context3 built once in the parent; one module at a time, its cached arrays dropped before the next. The code is
    hashed again before and after each module's batch: when a file changed, that batch's parts are marked incomplete
    and the job stops. Also the symbol's market identity and buy-and-hold over ``bh_windows(symbol)`` (the _market
    part). On the store's markets (no loader given) the store's spans (``store_spans``, its metadata) are read once and
    stamp the _market part, not a row's part: a refreshed store rewrites the _market part (buy-and-hold and the spans
    run_info.csv records) and no row; and an exception while a market is loaded, identified or warmed, or a row is
    built or scored, is withheld (``withheld``: what, its type and code sites; 3.4).
    """
    snap = snap or CodeSnapshot.take(modules)
    loader_fn = loader or _load_default
    real = loader is None
    workers = check_workers(workers)
    root = parts_root(study_dir)
    D2._clean_tmp(root / job)
    by: Dict[Tuple[str, str], List[M.Variant]] = {}
    for key, v in pairs:
        by.setdefault((v.symbol, key), []).append(v)
    stats = {"computed": 0, "skipped": 0, "markets": 0}
    spans: Dict[str, Dict[str, str]] = {}
    if real:
        with withheld(real, f"{job}: the store's spans (its metadata)"):
            spans = store_spans()
    for symbol in GRID_SYMBOLS:
        if symbols is not None and symbol not in symbols:
            continue
        here = [k for k in MODULE_KEYS if (symbol, k) in by and (keys is None or k in keys)]
        if not here:
            continue
        snap.check(f" (before {symbol})")
        t0 = time.time()
        with withheld(real, f"{job} {symbol}: the market"):
            mk = loader_fn(symbol, end)
        if not isinstance(mk, S.TMarket3) or mk.symbol != symbol:
            raise TypeError(f"the loader gave {mk!r} for {symbol} (a tradeiq3_market.TMarket3 is needed)")
        with withheld(real, f"{job} {symbol}: the market's identity"):
            data = data_identity(mk, real=real)
        h = _holes_served(holes, mk)
        hid = holes_id(h)
        stats["markets"] += 1
        plan = {}
        for key in here:
            vs = by[(symbol, key)]
            stamps = [stamp_of(v, snap.run_blobs(key), data, snap.env, hid) for v in vs]
            paths = [D2.part_path(study_dir, job, key, symbol, v.id) for v in vs]
            todo = [i for i in range(len(vs)) if not D2.part_ok(paths[i], stamps[i])]
            stats["skipped"] += len(vs) - len(todo)
            plan[key] = (vs, stamps, paths, todo)
        mpath = _market_part(study_dir, job, symbol)
        store = spans.get(symbol, {})
        mstamp = {"job": job, "symbol": symbol, "end": str(end), "windows": list(bh_windows(symbol)),
                  "costs": list(COSTS), "blobs": snap.harness_blobs(), "env": snap.env, "data": data, "holes": hid,
                  "store": store}
        log(f"  {job} {symbol}: served to {S.utc(mk.end_s)} ({time.time() - t0:.0f} s; data sha1 "
            f"{data['data_sha1'][:12]}); " + ", ".join(f"{k} {len(plan[k][3])}/{len(plan[k][0])}" for k in here)
            + " rows to compute")
        if not _market_ok(mpath, mstamp):
            old = _market_stamp(mpath)
            if isinstance(old, dict) and old.get("store") and old["store"] != _jsonable(store):
                log(f"  note: {job} {symbol}: the store's span differs from the one its last run recorded (its "
                    "metadata; no tick is printed, 3.4): run_info.csv records the new one, and no row is recomputed "
                    "for it")
            info = {**data, "end": str(end), "holes": holes_source if h is not None else "not given",
                    "holes_sha1": hid, "holes_n": "" if h is None else int(len(h)),
                    **(store or {"store_first_tick": "", "store_last_tick": ""})}
            with withheld(real, f"{job} {symbol}: buy-and-hold (7.7)"):
                bh = bh_rows(mk, bh_windows(symbol))
            write_text(json.dumps({"stamp": _jsonable(mstamp), "info": _jsonable(info), "bh": _jsonable(bh)},
                                  sort_keys=True), mpath)
        if not any(p[3] for p in plan.values()):
            del mk
            gc.collect()
            continue
        ctx = S.Context3(mk)
        for key in here:
            vs, stamps, paths, todo = plan[key]
            if not todo:
                continue
            snap.check(f" (before {symbol} {key})")
            with withheld(real, f"{job} {symbol} {key}: the arrays built before the fork (warm)"):
                _warm(ctx, modules[key], [vs[i] for i in todo])
            err: Optional[BaseException] = None
            try:
                D2._pool(_Work(job, key, modules[key], ctx, vs, paths, stamps, compute, h, real), todo, workers, log)
            except BaseException as e:  # noqa: BLE001 - re-raised below, after the code check
                err = e
            try:
                snap.check(f" (while {symbol} {key} ran)")
            except CodeChangedError:
                for i in todo:
                    D2._drop_part(paths[i])
                raise
            if err is not None:
                raise err
            stats["computed"] += len(todo)
            ctx.cache.clear()
            gc.collect()
        del ctx, mk
        gc.collect()
    return stats


def _row_of(key: str, row: dict, shape: Optional[Mapping[str, int]] = None) -> dict:
    """A row of results_run.csv: study 2's identity columns (``group`` = the signal script), then the window and the
    scores as the shim gives them, then legs and lanes, then study 4's status and matched row."""
    out = {"vid": row["vid"], "module": key, "symbol": row["symbol"], "tf": row["tf"], "script": row["script"],
           "family": row["family"], "group": row["script"], "eligible": bool(row["eligible"]), "info": row["info"],
           "params": row["params"]}
    out.update({k: x for k, x in row.items() if k not in out})
    if shape is not None:
        out.update({k: int(shape[k]) for k in EXEC_COLS})
    out["status"] = str(json.loads(row["params"]).get("status", ""))
    out["matched"] = C.matched_id(row["vid"])
    return out


def _data_of(study_dir: Path, job: str) -> Dict[str, Tuple[dict, str]]:
    """Per symbol: the data identity and the holes' sha1 the job's _market part records (the market it last loaded)."""
    out = {}
    for s, j in _market_jsons(study_dir, job).items():
        st = j.get("stamp", {})
        if st.get("data"):
            out[s] = (st["data"], str(st.get("holes", "")))
    return out


def assemble_scores(study_dir: Path, job: str, pairs: Sequence[Tuple[str, M.Variant]], modules: Mapping[str, object],
                    windows_of_: Callable[[str], Sequence[str]], trades_of: Callable[[str], Sequence[str]],
                    log=print, snap: Optional[CodeSnapshot] = None) -> Dict[str, object]:
    """``run``'s CSVs from the complete parts, in grid order: results_run.csv, trades_<window>.csv.gz per run window,
    quarters_run.csv and weekly_run.csv.gz, each written chunk by chunk (one row id at a time) and renamed into place at
    the end. A part is complete for the snapshot's code and environment and for the data and holes its symbol's _market
    part records. Rows without a complete part are left out (and counted); a part that cannot be read is marked
    incomplete (the next run computes it)."""
    snap = snap or CodeSnapshot.take(modules)
    study_dir = Path(study_dir)
    stamp_of = score_stamp(job, windows_of_, trades_of)
    known = _data_of(study_dir, job)
    res: Optional[_CsvStream] = None
    streams = {w: _CsvStream(study_dir / trades_file(w), TRADE_COLS) for w in RUN_WINDOWS}
    qs = _CsvStream(study_dir / QUARTERS_FILE, QUARTER_COLS)
    ws = _CsvStream(study_dir / WEEKLY_FILE, WEEK_COLS)
    cols: Optional[List[str]] = None
    done, missing, unreadable = [], [], []
    try:
        for key, v in pairs:
            path = D2.part_path(study_dir, job, key, v.symbol, v.id)
            if v.symbol not in known or not D2.part_ok(path, stamp_of(v, snap.run_blobs(key), known[v.symbol][0],
                                                                       snap.env, known[v.symbol][1])):
                missing.append(v.id)
                continue
            try:
                body = D2.read_part(path)
            except PartError:
                D2._drop_part(path)
                unreadable.append(v.id)
                missing.append(v.id)
                continue
            rows = [_row_of(key, r, body) for r in body["rows"]]
            for r in rows:
                if cols is None:
                    cols = list(r)
                    res = _CsvStream(study_dir / RESULTS_FILE, cols)
                elif list(r) != cols:
                    raise RunError(f"{v.id}: its row's columns differ from the first row's")
            res.add(pd.DataFrame(rows, columns=cols))
            tr = body["trades"]
            if len(tr):
                for w, s in streams.items():
                    s.add(tr[tr.window == w])
            if len(body["quarters"]):
                qs.add(body["quarters"].reindex(columns=list(QUARTER_COLS)))
            if len(body["weekly"]):
                ws.add(body["weekly"].reindex(columns=list(WEEK_COLS)))
            done.append(v.id)
        if res is None:
            res = _CsvStream(study_dir / RESULTS_FILE, list(IDENT_COLS))
        for s in [res, qs, ws, *streams.values()]:
            s.close()
    except BaseException:
        for s in [x for x in [res, qs, ws, *streams.values()] if x is not None]:
            s.abort()
        raise
    if unreadable:
        log(f"  note: {len(unreadable)} parts could not be read and are marked incomplete: {', '.join(unreadable[:5])}")
    if missing:
        log(f"  note: {len(missing)} of {len(pairs)} rows have no complete part for this code, environment, data and "
            f"holes (left out of the CSVs; run again): {', '.join(missing[:5])}{' ...' if len(missing) > 5 else ''}")
    return {"done": done, "missing": missing}


def _now() -> str:
    return str(pd.Timestamp.now(tz="UTC").floor("s"))


def run_info_frame(study_dir: Path, job: str, pairs, done: Sequence[str], windows_of_, workers: int,
                   snap: CodeSnapshot) -> pd.DataFrame:
    """Per symbol and module: the data served (span, count, sha1; BTC's klines and Binance files), the rows and the
    complete ones, the runs, the compute seconds of their parts, the workers, the environment and the git blob ids of
    every code file as the command started (study 2's run_info.csv), then study 4's identity columns (the load end,
    the klines, the holes, the store's first and last tick)."""
    mj = _market_jsons(study_dir, job)
    done = set(done)
    rows = []
    for s in GRID_SYMBOLS:
        got = mj.get(s, {}).get("info", {})
        info = {k: got.get(k, s if k == "symbol" else "") for k in INFO_COLS + DATA_COLS}
        extra = {k: got.get(k, "") for k in DATA4_COLS}
        for key in MODULE_KEYS:
            vs = [v for k, v in pairs if k == key and v.symbol == s]
            if not vs:
                continue
            ok = [v for v in vs if v.id in done]
            sec = sum(D2.part_seconds(D2.part_path(study_dir, job, key, s, v.id)) for v in ok)
            rows.append({**info, "module": key, "variants": len(vs), "done": len(ok),
                         "runs": len(ok) * len(windows_of_(s)) * len(COSTS), "seconds": round(sec, 1),
                         "workers": int(workers), "written_utc": _now(), **snap.env, **snap.blobs, **extra})
    return pd.DataFrame(rows)


def _write_grid(study_dir: Path, grid: pd.DataFrame, log=print) -> None:
    p = Path(study_dir) / GRID_FILE
    if p.exists():
        old = pd.read_csv(p, dtype=str, keep_default_na=False)
        new = grid.astype(str)
        if not (old.shape == new.shape and (old.columns == new.columns).all() and (old.values == new.values).all()):
            log("  note: grid.csv changed (the rule modules' rows differ from the last grid written)")
    write_csv(grid, p)


def _is_real(study_dir) -> bool:
    return Path(study_dir).resolve() == Path(REAL_STUDY_DIR).resolve()


def _refuse_test_options(study_dir: Path, what: str, modules: Optional[Mapping[str, object]] = None, counts=None,
                         loader=None, holes=None) -> None:
    """The study folder itself takes only the plan's count table, the store's markets (tradeiq3_market.load3),
    DATA.md's holes (holes.csv) and the real rule modules (backtesting/research/tradeiq3_rules_<key>.py)."""
    if not _is_real(study_dir):
        return
    bad = []
    if counts is not None:
        bad.append("a count table other than PREREG 6's (COUNT_TABLE)")
    if loader is not None:
        bad.append("a market loader other than tradeiq3_market.load3")
    if holes is not None:
        bad.append("holes other than DATA.md's holes.csv")
    for k, m in (modules or {}).items():
        want = (REPO_ROOT / "backtesting" / "research" / f"tradeiq3_rules_{k}.py").resolve()
        f = getattr(m, "__file__", None)
        if not f or Path(f).resolve() != want:
            bad.append(f"rule module '{k}' from {f} (not {_rel(want)})")
    if bad:
        raise StudyFolderError(f"{what} on the study folder {study_dir}: {'; '.join(bad)}. These are for tests on "
                               "other folders only")


def _refuse_frozen(study_dir: Path, what: str) -> None:
    """PREREG 3.3: run (and select) refuse once FINALISTS.md exists: they would rewrite the files it was frozen from."""
    for name in (FINALISTS_MD, FINALISTS_MD + ".sha256"):
        if (Path(study_dir) / name).exists():
            raise FileExistsError(f"{what}: {Path(study_dir) / name} exists, and `{what}` would rewrite the files "
                                  "FINALISTS.md was frozen from (PREREG 3.3)")


def run(study_dir: Optional[Path] = None, modules: Optional[Mapping[str, object]] = None,
        counts: Optional[Sequence[Count]] = None, symbols: Optional[Sequence[str]] = None,
        keys: Optional[Sequence[str]] = None, workers: int = 2, loader=None,
        holes: Optional[Mapping[str, object]] = None, log=print) -> Dict[str, object]:
    """
    ``run``: every row of the grid over its run windows (gold and BTC d, v, dv, cw, cw-a, cw-b; the claim markets cw,
    cw-a, cw-b) at x1.0, x1.5 and x2.0, the not-eligible and information rows included; every market loaded to
    2026-11-13 by ``load3`` (``RUN_END``). Resumes (complete parts are skipped); then results_run.csv, the trades per
    window, quarters_run.csv, weekly_run.csv.gz, buy_and_hold.csv and run_info.csv from every complete part. Refuses
    once FINALISTS.md (or this study's ABANDONED.md) exists, more than 2 workers, the test-only options on the study
    folder, and, there, a missing holes.csv (DATA.md part 1 first).
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    modules = find_modules() if modules is None else dict(modules)
    _refuse_test_options(study_dir, "run", modules, counts, loader, holes)
    S.selection_guard("run")
    _refuse_frozen(study_dir, "run")
    workers = check_workers(workers)
    for s in symbols or ():
        if s not in GRID_SYMBOLS:
            raise ValueError(f"{s}: not a market of the grid ({', '.join(GRID_SYMBOLS)})")
    for k in keys or ():
        if k not in MODULE_KEYS:
            raise ValueError(f"{k}: not a module of the grid ({', '.join(MODULE_KEYS)})")
    hz, source = holes_for(study_dir, holes)
    snap = CodeSnapshot.take(modules)
    grid, pairs = checked_grid(modules, counts)
    missing = _missing_modules(modules)
    if missing:
        log(f"note: rule modules not found: {', '.join(missing)}; the grid holds the others only")
    if hz is None:
        log(f"note: no holes given ({HOLES_FILE}): hole_trades is not computed (NaN)")
    _write_grid(study_dir, grid, log)
    t0 = time.time()
    stats = run_job(study_dir, RUN_JOB, pairs, modules, score_stamp(RUN_JOB, windows_of, windows_of), _score,
                    RUN_END, windows_of, symbols=symbols, keys=keys, workers=workers, loader=loader, holes=hz,
                    holes_source=source, log=log, snap=snap)
    snap.check(" (before the CSVs were assembled)")
    got = assemble_scores(study_dir, RUN_JOB, pairs, modules, windows_of, windows_of, log=log, snap=snap)
    bh = [r for s, j in _market_jsons(study_dir, RUN_JOB).items() for r in j.get("bh", [])]
    write_csv(pd.DataFrame(bh, columns=list(BH_COLS)), study_dir / BH_FILE)
    write_csv(run_info_frame(study_dir, RUN_JOB, pairs, got["done"], windows_of, workers, snap),
              study_dir / INFO_FILE)
    log(f"run: {stats['computed']} computed, {stats['skipped']} already complete, {len(got['done'])} of "
        f"{len(pairs)} in the CSVs ({time.time() - t0:.0f} s) -> {study_dir}")
    return {**stats, "done": len(got["done"]), "missing": got["missing"]}


# ───────────────────────────── the checks freeze runs on run's record (PREREG 7.5 items 2 and 3) ─────────────────────

IDENTITY_COLS = ("m1_bars", "first_m1", "last_m1", "served_until") + DATA_COLS + ("klines_last_day", "klines_sha1",
                                                                                 "holes_sha1")


def data_check(study_dir: Optional[Path] = None, symbols: Optional[Sequence[str]] = None, loader=None,
               holes: Optional[Mapping[str, object]] = None, log=print,
               klines: Optional[Dict[str, List[Tuple[str, str]]]] = None) -> List[str]:
    """
    PREREG 7.5 item 3 at ``freeze``: each symbol's market loaded again as ``run`` loaded it (to 2026-11-13, by
    ``load3`` unless ``loader``), with the holes ``run`` would read now, against the data identity run_info.csv records
    (``IDENTITY_COLS``). Returns the differences, by column name only (none: an empty list): a value of the span or
    count would describe bars outside ``dv``, which nothing prints before both freezes (3.4). ``symbols`` default:
    those of run_info.csv. ``klines`` (a dict, filled here when given): BTC's Binance 1h kline files with their
    published sha256, the shim's ``kline_files3`` of the BTC market loaded again (the list FINALISTS.md records).
    On the store's markets (no loader given) an exception while a market is loaded or identified is withheld.
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    info = read_run_info(study_dir)
    hz, _source = holes_for(study_dir, holes)
    loader_fn = loader or _load_default
    real = loader is None
    out = []
    for s in (list(dict.fromkeys(info.symbol)) if symbols is None else symbols):
        rec = info[info.symbol == s]
        if not len(rec) or any(c not in rec.columns for c in IDENTITY_COLS):
            out.append(f"{s}: run_info.csv records no data identity")
            continue
        with withheld(real, f"data_check {s}: the market loaded again"):
            mk = loader_fn(s, RUN_END)
            now = {**data_identity(mk, real=real), "holes_sha1": holes_id(_holes_served(hz, mk))}
            if klines is not None and s == BTC and getattr(mk, "klines", None):
                klines[s] = [(str(n), str(t)) for n, t in S.kline_files3(mk)]
        del mk
        gc.collect()
        bad = [c for c in IDENTITY_COLS if str(rec[c].iloc[0]) != str(now[c])]
        if bad:
            out.append(f"{s}: {', '.join(bad)} differ from run_info.csv")
    log(f"  data check: {len(out)} of {len(info.symbol.unique()) if symbols is None else len(symbols)} markets "
        "differ from run_info.csv")
    return out


# ───────────────────────────── the look-ahead check on cut markets (PREREG 7.5 item 2), for freeze ──────────────────

FREEZE_CUT_WINDOWS = ("d", "cw-a", "cw", "cw-b")         # 7.5 item 2: d, cw-a at 2024-01-01; cw, cw-b at 2026-11-01
CUT_COLUMNS = ("vid", "window", "cut", "result", "differs")


def cut_ends(symbol: str, windows: Sequence[str] = FREEZE_CUT_WINDOWS) -> Dict[str, List[str]]:
    """{a window's end: the windows of ``windows`` that end there} for ``symbol`` (each window cut at its own end)."""
    out: Dict[str, List[str]] = {}
    for w in windows:
        if symbol in S.WINDOWS.get(w, {}):
            out.setdefault(S.window_span3(w, symbol)[1], []).append(w)
    return out


def recompute(key: str, module, v: M.Variant, ctx: S.Context3, windows: Sequence[str],
              holes: Optional[np.ndarray] = None, real: bool = False) -> pd.DataFrame:
    """One row over ``windows`` on the market of ``ctx``, as results_run.csv's rows (``_row_of``). On the store's
    markets (``real``) an exception of the build or the scoring is withheld (``withheld``: the row, its type and its
    code sites)."""
    what = f"{v.id} on {', '.join(windows)} (a market cut at the window's end)"
    with withheld(real, what):
        ex = module.build(v, ctx)
    if not isinstance(ex, C.SignalExec):
        raise TypeError(f"{key}.build({v.id}) returned {type(ex).__name__}, not a tradeiq3_rules_common.SignalExec")
    with withheld(real, what):
        res = S.run_variant3(ctx, v, ex, windows=tuple(windows), costs=COSTS, trades_windows=(),
                             inputs=C.score_inputs(ex, holes=holes))
        rows = [_row_of(key, r, D2.exec_shape(ex)) for r in res.rows]
    return pd.DataFrame(rows)


def cut_check(study_dir: Optional[Path], vids: Sequence[str], modules: Optional[Mapping[str, object]] = None,
              counts: Optional[Sequence[Count]] = None, windows: Sequence[str] = FREEZE_CUT_WINDOWS, loader=None,
              holes: Optional[Mapping[str, object]] = None, log=print) -> pd.DataFrame:
    """
    PREREG 7.5 item 2 at ``freeze``: each row of ``vids`` recomputed on ``windows`` with its market cut at each window's
    own end (``loader(symbol, end)``, by default ``load3``: d and cw-a at 2024-01-01, cw and cw-b at 2026-11-01) must
    give results_run.csv's text in every column. A rule that reads bars after its decisions (a whole-sample statistic,
    a peek of several bars) changes such a row; a causal rule cannot; a peek of one bar cannot show (the decision at a
    window's last bar fills after the window), which is the rule modules' own truncation test's to catch. Returns one
    row per (vid, window): the cut, whether the text is the same, and the columns that differ. On the store's markets
    (no loader given) an exception while a cut market is loaded or a row recomputed is withheld (``withheld``).
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    modules = find_modules() if modules is None else dict(modules)
    _refuse_test_options(study_dir, "cut_check", modules, counts, loader, holes)
    _grid, pairs = checked_grid(modules, counts)
    vm = {v.id: (k, v) for k, v in pairs}
    unknown = [x for x in vids if x not in vm]
    if unknown:
        raise GridError(f"cut_check: rows not in the grid: {unknown[:5]}")
    ref = pd.read_csv(study_dir / RESULTS_FILE, dtype=str, keep_default_na=False)
    cols = list(ref.columns)
    ref = ref.set_index(["vid", "window"])
    hz, _source = holes_for(study_dir, holes)
    loader_fn = loader or _load_default
    real = loader is None
    out = []
    for symbol in GRID_SYMBOLS:
        mine = [x for x in vids if vm[x][1].symbol == symbol]
        if not mine:
            continue
        for end, ws in cut_ends(symbol, windows).items():
            with withheld(real, f"cut_check {symbol}: the market cut at {end}"):
                mk = loader_fn(symbol, end)
            if not isinstance(mk, S.TMarket3) or mk.symbol != symbol:
                raise TypeError(f"the loader gave {mk!r} for {symbol}")
            ctx = S.Context3(mk)
            h = _holes_served(hz, mk)
            for vid in mine:
                key, v = vm[vid]
                again = D2._as_str_frame(recompute(key, modules[key], v, ctx, ws, h, real=real),
                                         cols).set_index("window", drop=False)
                for w in ws:
                    if (vid, w) not in ref.index:
                        raise AssertionError(f"{RESULTS_FILE} has no row {vid} {w}: run `run` first")
                    want = ref.loc[(vid, w)]
                    got = again.loc[w]
                    differs = [c for c in cols if c not in ("vid", "window") and str(got[c]) != str(want[c])]
                    out.append(dict(zip(CUT_COLUMNS, (vid, w, str(end), not differs, ", ".join(differs)))))
            ctx.cache.clear()
            del ctx, mk
            gc.collect()
        n = [r for r in out if r["vid"] in set(mine)]
        log(f"  cut check {symbol}: {sum(r['result'] for r in n)} of {len(n)} rows the same on the cut markets")
    return pd.DataFrame(out, columns=list(CUT_COLUMNS))


# ───────────────────────────── the commands handed to other modules ─────────────────────────────

# command -> (the module, whether the command's own name leads the arguments it is given, what it does)
HANDOVER: Dict[str, Tuple[str, bool, str]] = {
    "data": ("backtesting.research.tradeiq3_data", False,
             "DATA.md (PREREG 2.4): spans, the data rule's counts, the zero-volume runs, the flagged bars, the warm-up "
             "rule's bar counts and merge checks, holes.csv"),
    "select": ("backtesting.research.tradeiq3_select", True,
               "PREREG 7.3-7.4: qualification, champions, finalists -> CANDIDATES.md"),
    "freeze": ("backtesting.research.tradeiq3_select", True, "PREREG 7.5: FINALISTS.md and its sha256, once"),
    # after select, in the order of 9.2 (steps 12 and 14); all but compare and report only after both freezes (3.6)
    "compare": ("backtesting.research.tradeiq3_secondary", True,
                "PREREG 7.12, 9.1: the pairs, wins and words (e1 and e2 only after both freezes) -> comparisons*.csv"),
    "exam": ("backtesting.research.tradeiq3_exam", True,
             "PREREG 7.5 item 2, 7.6-7.8: the champions' exam, its look-ahead rechecks and the base rate -> exam.csv, "
             "EXAM.md"),
    "exam-md": ("backtesting.research.tradeiq3_exam", True, "EXAM.md again from the exam's files (after both freezes)"),
    "accounts": ("backtesting.research.tradeiq3_accounts", True,
                 "PREREG 4.7, 7.11: the accounts after both freezes and the exam, then the pages' files (9.1)"),
    "export": ("backtesting.research.tradeiq3_accounts", True,
               "PREREG 7.11, 9.1: the comparison page's and the study page's files again from the accounts' parts"),
    "claims": ("backtesting.research.tradeiq3_claims", True,
               "PREREG 8: the video's claims on cw (graded) and e1 (information), after both freezes -> CLAIMS.md"),
    "transfer": ("backtesting.research.tradeiq3_secondary", True,
                 "PREREG 7.10: every champion unchanged on the six transfer markets over tr at x1.0 and x2.0, in R "
                 "(after both freezes and the exam) -> transfer*.csv, results_tr.csv"),
    "placebo": ("backtesting.research.tradeiq3_secondary", True,
                "PREREG 7.10: 1,000 placebo sets per champion on dv and each exam window it sits (after both "
                "freezes) -> placebo.csv, placebo_sets.csv.gz"),
    "report": ("backtesting.research.tradeiq3_report", True,
               "PREREG 9.1: the tables of RESULTS.md -> RESULTS_TABLES.md"),
    "rescore": ("backtesting.research.tradeiq3_exam", True,
                "PREREG 3.1: a forward re-score (fwd-1, fwd-2) at its fixed date -> rescore_<w>.csv, RESCORE_<w>.md"),
}


def handover(cmd: str, argv: Sequence[str]) -> int:
    """Hand ``cmd`` to the module that writes it: ``<module>.main(args)``, where args is ``argv`` (data) or ``[cmd] +
    argv`` (every other command: select, freeze and the commands after select). Raises HandoverError when the module is
    not written yet or has no main()."""
    full, lead, _what = HANDOVER[cmd]
    name = full.rsplit(".", 1)[-1]
    mod = sys.modules.get(full)
    if mod is None:
        try:
            spec = importlib.util.find_spec(full)
        except ModuleNotFoundError:
            spec = None
        if spec is None:
            raise HandoverError(f"`{cmd}` is {name}.py's, which is not written yet ({full})")
        mod = importlib.import_module(full)
    fn = getattr(mod, "main", None)
    if not callable(fn):
        raise HandoverError(f"{name} has no main(argv) to hand `{cmd}` to")
    rc = fn(([cmd] if lead else []) + list(argv))
    return 0 if rc is None else int(rc)


# ───────────────────────────── command line ─────────────────────────────

def grid_command(study_dir: Path, modules, counts=None, log=print) -> pd.DataFrame:
    """``grid``: the rows of the modules present, every count printed against the plan's and every problem listed;
    grid.csv written when they agree (not once FINALISTS.md exists)."""
    _refuse_test_options(study_dir, "grid", modules, counts)
    for k, m in modules.items():
        _require_api(k, m)
    pairs, problems = collect(modules)
    g = grid_frame(pairs)
    rep = count_report(g, PREREG_COUNTS if counts is None else counts, modules)
    with pd.option_context("display.width", 220, "display.max_colwidth", 110, "display.max_rows", 1000):
        log(rep.to_string(index=False))
        summ = summary_6_12(g, modules)
        if counts is None and len(summ):
            log("\nPREREG 6.12 (the selectable / not examinable split is the plan's expectation; DATA.md part 2 "
                "decides it):")
            log(summ.to_string(index=False))
    for s in [x for x in GRID_SYMBOLS if x in set(g.symbol)]:
        n = int((g.symbol == s).sum())
        log(f"{s}: {n} rows, {int((g[g.symbol == s].status == 'eligible').sum())} eligible"
            + (f" (the plan: {PLAN_TOTALS[s]['rows']})" if s in PLAN_TOTALS and not _missing_modules(modules) else ""))
    if _missing_modules(modules):
        log(f"rule modules not found: {', '.join(_missing_modules(modules))}")
    checked_grid(modules, counts)                           # raises GridError with every difference
    if (Path(study_dir) / FINALISTS_MD).exists() or (Path(study_dir) / (FINALISTS_MD + ".sha256")).exists():
        same = (Path(study_dir) / GRID_FILE).exists() and _grid_matches(read_grid(study_dir), g)
        log(f"note: FINALISTS.md exists: grid.csv (frozen) is not rewritten; it is {'' if same else 'NOT '}this grid")
        return g
    _write_grid(study_dir, g, log)
    log(f"total {len(g)} rows -> {Path(study_dir) / GRID_FILE}")
    return g


def _grid_matches(disk: pd.DataFrame, grid: pd.DataFrame) -> bool:
    a = disk[list(GRID_COLUMNS)].astype(str).reset_index(drop=True)
    b = grid[list(GRID_COLUMNS)].astype(str).reset_index(drop=True)
    return a.shape == b.shape and bool((a.values == b.values).all())


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in HANDOVER:
        try:
            return handover(argv[0], argv[1:])
        except HandoverError as e:
            print(f"HandoverError: {e}", file=sys.stderr)
            return 2
    ap = argparse.ArgumentParser(prog="python -B -m backtesting.research.tradeiq3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = {}
    for c, h in (("grid", "PREREG 6.12: the rows, their ids and counts -> grid.csv"),
                 ("run", "every row on d, v, dv, cw, cw-a, cw-b at x1.0, x1.5, x2.0 (resumable) -> results_run.csv")):
        p[c] = sub.add_parser(c, help=h)
        p[c].add_argument("--study-dir", type=Path, default=None, help="default backtest_results/tradeiq_supertrend")
        p[c].add_argument("--rules", default=None, help="a module (or .py) whose MODULES replaces the rule modules "
                                                        "(tests only)")
    p["run"].add_argument("--symbols", nargs="+", choices=GRID_SYMBOLS, default=None)
    p["run"].add_argument("--modules", nargs="+", choices=MODULE_KEYS, default=None)
    p["run"].add_argument("--workers", type=int, choices=range(1, MAX_WORKERS + 1), default=2)
    for c, (name, _lead, what) in HANDOVER.items():
        sub.add_parser(c, help=f"{what} (handed to {name.rsplit('.', 1)[-1]}.main)")
    a = ap.parse_args(argv)
    if a.rules and (a.study_dir is None or _is_real(a.study_dir)):
        print(f"StudyFolderError: --rules is for tests: give --study-dir, a folder other than {REAL_STUDY_DIR}",
              file=sys.stderr)
        return 2
    study_dir = Path(S.STUDY_DIR if a.study_dir is None else a.study_dir)
    modules, counts, loader, holes = load_rules(a.rules) if a.rules else (find_modules(), None, None, None)
    try:
        if a.cmd == "grid":
            grid_command(study_dir, modules, counts)
        elif a.cmd == "run":
            run(study_dir, modules, counts, symbols=a.symbols, keys=a.modules, workers=a.workers, loader=loader,
                holes=holes)
    except (GridError, FileExistsError, M.HoldOutError, StudyFolderError, CodeChangedError, DataOrderError) as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
