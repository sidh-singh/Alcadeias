"""
TradeIQ video 3 (the Supertrend family) on gold and BTC (study 4): the accounts and the comparison page's files.

    python -B -m backtesting.research.tradeiq3_accounts accounts [--study-dir DIR] [--workers 2] [--allow-code-change]
                                                                [--no-export] [--no-budget]
    python -B -m backtesting.research.tradeiq3_accounts export   [--study-dir DIR] [--allow-code-change] [--no-budget]

The driver ``tradeiq3.py`` is to hand both commands to ``main`` here, as it hands ``select`` and ``freeze`` to
``tradeiq3_select.main`` (``python -B -m backtesting.research.tradeiq3 accounts ...``). The plan is
``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen), read with ``DEVIATIONS.md``. The sections this module
implements:

* 4.7 (the account): a $2,000 account with the bots' unit rule, unit = floor(balance / 2,500) + 1, at most 10, set
  when a position opens; equity marked at the worst price of each M1 bar; the account is wiped at equity 0. The
  shim's ``account_curve3`` does all of it (one leg: study 1's account; legs: ``balke``'s multi-position kernel with
  equal weights); nothing here sizes a trade. Beside each account the same run per 0.01 lot (``scores3``, 4.6: the
  contract's "unit" basis).
* 7.11 (which rows, which windows, which costs):
  - the focus rows: every champion, the VST information champion included, and every finalist (``FINALISTS.md``'s
    roles), and each family's best row: its champion, else its examinable eligible row with the highest rank (7.4),
    marked "not qualifying"; VST's: its VST information champion, else its examinable VST information row with the
    highest rank, marked "not qualifying" (``family_best``);
  - their windows: ``full``, ``e1``, ``e2`` (gold), ``e0`` (where the row is examinable), ``fwd``, ``fwd-1`` and
    ``fwd-2`` (once the data reach their ends) and the page's ``8y``, ``5y``, ``new`` and ``1y``, at x1.0, x1.5 and,
    for information, x2.0;
  - every other gold and BTC row: the page windows at x1.0, ``5y`` and ``1y``, and ``8y`` and ``new`` only after both
    studies' exams (as study 2's D17);
  - beside them: buy-and-hold of 0.01 lot over the same spans (``buy_and_hold3``, with 7.7's exposure-matched
    figure), and the finalists of studies 1-3 and the bots' designs over the same spans where their published runs
    exist (the comparison page's data: ``references``);
  - the export in contract v2 with its ``sample`` column: "in" for d, v, dv, cw, 5y and 1y; "out" for e1 (= new), e2,
    e0 and the forward windows; "mixed" for full and 8y;
  - the pre-2021 gate: no study 4 row with a window that starts before 2021-01-01 is exported before both studies'
    exams have run (3.6).
* 9.1 (the comparison page): this study as source ``tradeiq_supertrend`` with its windows, its pre-2021 gate and the
  page's budget. The main page (``backtest_results/compare/data``) gets the focus rows; the study page (its own data
  folder, ``<study>/page_data``, built by compare_page into ``<study>/index.html``) gets every gold and BTC row: its
  metrics on every window it was scored on and its accounts on the page windows. Every row's curves go to the study
  page only, within the page's 11.6 MB (``BUDGET_MB``), and the study page "shows every row's curve" (7.11): a build
  that fits it only by leaving curves out is refused. Both pages' files are checked with ``compare_page.validate`` in
  temporary folders before either page's old files of this source are replaced (``stage_contract``,
  ``commit_contract``).
* 3.3, 3.6, 9.2 step 12 and 7.5 item 3 (the gates): ``accounts`` and ``export`` run only after both freezes
  (``tradeiq3_market.require_both_frozen``; ``account_of`` and the per-row work call it too), only into the study
  folder whose ``FINALISTS.md`` the guard reads, and only after this study's exam (its ``EXAM.md``). 7.5 item 3:
  "``exam`` and ``accounts`` refuse other result code, other versions and other inputs, unless
  ``--allow-code-change``": they refuse other result code than ``FINALISTS.md``'s blob lines, other versions than its
  env lines, other inputs than its sha256 lines and (``accounts``, which loads the markets) other data served to
  2026-11-13 than ``run_info.csv`` records (``tradeiq3.data_check``); with ``--allow-code-change`` the differences are
  logged and recorded in ``accounts_info.csv``. At a forward re-score (3.1, 2.4) DATA.md's files, which its counts
  rewrite, are not compared by sha256; the selection they give must still be ``FINALISTS.md``'s. Every load, trade and
  score goes through the shim's guarded entry points (``load3``, ``Context3``, ``run_exec3``, ``account_curve3``,
  ``scores3``, ``quarter_pnl3``, ``unit_curve3``, ``buy_and_hold3``); nothing of studies 1 and 2 that loads or scores is
  called (``tests/test_tradeiq3_static.py``).
* 9.2 and 3.6 (light compute): ``accounts`` loads gold's and BTC's whole M1 history, one symbol at a time (to
  2026-11-13 for the data check, then to the data end for the accounts), with at most 2 workers, so it runs through
  the agents' memory lock for memory-heavy jobs (``heavy.sh``), as ``run`` and ``exam`` do; ``export`` loads nothing.

Outputs
-------
The study folder: ``accounts.csv`` (one line per row, window and cost computed: the span, the account's and the unit's
figures, buy-and-hold beside the focus rows), ``accounts_curves.csv.gz`` (the focus rows' daily curves at x1.0 in
study 1's layout: time, equity, unit_equity, unit_worst), ``accounts_beside.csv`` (buy-and-hold of 0.01 lot and the
published runs of studies 1-3's finalists and the bots' designs on the same spans), ``accounts_info.csv`` (the code,
the versions, the data served, the changes allowed: ``code_changes``, ``env_changes``, ``input_changes``,
``data_changes``, and ``rescore``). The per-row work is resumable (``run_parts/accounts/``, the driver's parts and fork
pool). The page's files: ``<compare>/tradeiq_supertrend__series.csv``, ``__metrics.csv`` and
``__curves_<window>.csv.gz`` (the main page), and the same names in ``<study>/page_data/`` (the study page).

How the plan is read where it is silent (``READINGS``; to be logged in DEVIATIONS.md before the accounts run)
---------------------------------------------------------------------------------------------------------------
See ``READINGS`` below.

The API at a glance
-------------------
    accounts(study_dir, compare_dir=, page_dir=, modules=, counts=, workers=2, loader=, allow_code_change=False,
             export_pages=True, budget=False)                   -> {"computed", "skipped", "rows", "focus", ...}
    export(study_dir, compare_dir=, page_dir=, modules=, counts=, allow_code_change=False, budget=False)
                                                                -> {"gate", "main", "study"}
    frozen_context(..., data_end=), rescore_reached(data_end), frozen_inputs_problems(study_dir, fz, skip=),
    family_best(qual), focus_of(qual, roles), account_plan(grid, focus, rows, runs, exams, data_end=),
    span_of(symbol, window, runs, data_end_s), account_of(mk, ex, start, end, cost), account_rows3(run),
    account_metrics(curve, summary, a_s, z_s, unit), unit_metrics(scores, quarter_pnl), week_edges, quarter_edges,
    exams_done(), round2_exam_done(), pre_2021(start), scored_rows(...) -> 7-tuples, page_tables(..., void=),
    write_contract(target, series, metrics, curves, every_curve=), stage_contract, commit_contract,
    page_check(data_dir), page_budget(data_dir, others=, every_curve=), build_thinning(text), references(compare_dir,
    spans), read_exam_words(study_dir), read_verdicts(study_dir), read_qualification(study_dir), main(argv)
"""

from __future__ import annotations

import argparse
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from ..config import REPO_ROOT
from . import tradeiq2 as D2
from . import tradeiq2_market as M
from . import tradeiq3 as D
from . import tradeiq3_data as DATA
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C
from . import tradeiq3_select as SEL

__all__ = [
    "SID", "ACCOUNT_USD", "UNIT_STEP_USD", "UNIT_MAX", "FOCUS_WINDOWS", "FOCUS_COSTS", "ALL_WINDOWS", "LATE_WINDOWS",
    "ALL_COSTS", "PAGE_COSTS", "SAMPLE_OF", "PAGE_KEY", "WINDOW_NOTES", "SCORED_FILES", "EXAM_PAGE", "FAMILY_BEST_TAG",
    "BEST_ROW_NOTE", "VOID_NOTE", "READINGS", "AccountsError", "ExportError", "ExamOrderError", "Span", "Focus", "Frozen4", "Collected",
    "frozen_context", "frozen_inputs_problems", "rescore_reached", "read_qualification", "family_best", "focus_of",
    "span_of", "account_plan", "account_of", "account_rows3", "account_metrics", "unit_metrics", "week_edges",
    "quarter_edges", "exams_done", "round2_exam_done", "pre_2021", "collect", "page_tables", "write_contract",
    "stage_contract", "commit_contract", "page_check", "page_budget", "build_thinning", "references",
    "read_exam_words", "read_verdicts", "scored_rows", "accounts", "export", "main",
]

SID = D.SID                                            # 9.1: the comparison page's source tradeiq_supertrend
STUDY_NAME = D.STUDY_NAME
GOLD, BTC = S.GOLD, S.BTC
SYMBOLS = S.SYMBOLS                                    # 7.11: "every other gold and BTC row"; the page's two symbols
DAY = 86400
WEEK = 7 * DAY
YEAR_DAYS = S.YEAR_DAYS                                # 365.25

# ───────────────────────────── the plan's numbers (PREREG 4.7, 7.11, 9.1) ─────────────────────────────

ACCOUNT_USD = 2000.0                                   # 4.7: "$2,000 start"
UNIT_STEP_USD = 2500.0                                 # 4.7: "unit = floor(balance / 2,500) + 1"
UNIT_MAX = 10                                          # 4.7: "at most 10"
FOCUS_WINDOWS = S.ACCOUNT_WINDOWS                      # 7.11: full, e1, e2, e0, fwd, fwd-1, fwd-2, 8y, 5y, new, 1y
FOCUS_COSTS = S.COSTS                                  # 7.11: x1.0 and x1.5, with x2.0 for information
INFO_COSTS = (2.0,)                                    # 7.11: "with x2.0 for information" (not on the page)
ALL_WINDOWS = ("5y", "1y")                             # 7.11: every other row, the page windows ...
LATE_WINDOWS = ("8y", "new")                           # ... "and 8y and new only after both studies' exams"
ALL_COSTS = (1.0,)                                     # 7.11: "at x1.0"
RESCORE = S.RESCORE_WINDOWS                            # 3.1: fwd-1 and fwd-2, "later", when the data reach their ends
DATA_RULE = DATA.DATA_RULE_WINDOWS                     # 3.7: the windows whose runs DATA.md decides
REQUIRED = DATA.REQUIRED                               # 7.6: gold e1 and e2, BTC e1
PRE_2021_S = S.OPEN_START_S                            # 7.11: "No study-4 row with a pre-2021 window is exported ..."
# 7.11's sample column (tradeiq3_market.SAMPLE_OF) and cw's halves, which lie inside cw (a reading)
SAMPLE_OF: Dict[str, str] = {**S.SAMPLE_OF, "cw-a": "in", "cw-b": "in"}
# the page's window keys: the plan's names, except full, whose key the page gives studies 1-2's 2019-to-the-end span
PAGE_KEY: Dict[str, str] = {"full": "s4-full"}
# what the plan says beside a window wherever it is reported (3.1, 3.5): every account and metrics row of it carries it
WINDOW_NOTES: Dict[str, str] = {
    "e0": "information-weighted (3.1); its merge check is the weaker one, run B 7 days after the data start (3.5)",
    "fwd": "information until its re-scores (3.1)",
    "fwd-1": "forward re-score 1, information-weighted (3.1)",
    "fwd-2": "forward re-score 2, information-weighted (3.1)",
}

# ───────────────────────────── the comparison page's contract v2 (backtesting/research/compare_page.py) ──────────────
#
# Copied, because the static scan of PREREG 3.3 closes compare_page to study 4 code (only OTHER_ALLOW's names may be
# used; compare_page is not listed). tests/test_tradeiq3_accounts.py checks every one against compare_page.py's
# source (parsed, not imported). The files are checked by compare_page.validate itself (``page_check``).

SERIES_COLS = ("series_id", "source", "study", "symbol", "label", "kind", "family", "tf", "filter", "role", "eligible",
               "exam", "notes", "sizing", "tags")       # compare_page.SERIES_COLS + SERIES_OPT
METRIC_COLS = ("series_id", "window", "start", "end", "cost", "basis", "start_usd", "final_usd", "net_usd",
               "return_pct", "cagr_pct", "max_dd_usd", "max_dd_pct", "p_dd", "trades", "win_rate_pct", "profit_factor",
               "sharpe_w", "pos_quarters_pct", "worst_quarter_usd", "wiped", "dd_marks", "score_final10",
               "source_file", "sample", "derived", "row_notes")    # compare_page.METRICS_COLS + METRICS_OPT
CURVE_COLS = ("series_id", "date", "equity_usd")
KINDS = ("bot", "bot+filter", "rule", "benchmark")
ROLES = ("design", "base", "finalist", "champion", "qualified", "variant", "benchmark")
EXAMS = ("pass", "fail", "")
DD_MARKS = ("tick", "second", "M1", "hour", "day")
BASES = ("account", "unit")
SIZINGS = ("", "unit rule", "risk-sized", "fully invested", "0.01 lot fixed")
SAMPLES = ("in", "out", "mixed", "")
PAGE_SYMBOLS = ("XAUUSDm", "BTCUSDm")
PAGE_COSTS = (1.0, 1.5)                                # compare_page.validate admits the costs 1.0 and 1.5
ROUND = {"start_usd": 2, "final_usd": 4, "net_usd": 4, "return_pct": 4, "cagr_pct": 4, "max_dd_usd": 4,
         "max_dd_pct": 4, "p_dd": 6, "win_rate_pct": 4, "profit_factor": 6, "sharpe_w": 6, "pos_quarters_pct": 4,
         "worst_quarter_usd": 4, "score_final10": 6}
COMMON = {"5y": ("2021-11-13", "2026-11-13"), "8y": ("2018-11-13", "2026-11-13"),
          "new": ("2018-11-13", "2021-01-01"), "1y": ("2025-11-13", "2026-11-13")}
COMMON_ORDER = ("5y", "8y", "new", "1y")
BUDGET_MB = 11.6                                       # 7.11, 9.1: "within the page's 11.6 MB budget"
PAGE_MODULE = "backtesting.research.compare_page"      # its command line: check (validate) and build

# ───────────────────────────── files ─────────────────────────────

ACC_JOB = "accounts"                                   # run_parts/accounts/: the per-row parts
ACCOUNTS_FILE = "accounts.csv"
CURVES_FILE = "accounts_curves.csv.gz"
BESIDE_FILE = "accounts_beside.csv"
INFO_FILE = "accounts_info.csv"
PAGE_DATA = "page_data"                                # the study page's contract files (built into <study>/index.html)
COMPARE_DATA = REPO_ROOT / "backtest_results" / "compare" / "data"
EXAM_MD = "EXAM.md"                                    # 9.2 step 12: this study's exam has run
EXAM_FILE = "exam.csv"                                 # tradeiq3_exam: the words (vid, window, word, verdict)
EXAM_RESULTS = "results_exam.csv"                      # tradeiq3_exam's base rate: every row on e1, e2, e0 and fwd
# the files of every row's scores on the windows it was scored on (9.1's study page), in results_run.csv's layout, with
# the quarters file that gives their worst quarter (None: none written): run's, the exam's, the forward re-scores'
SCORED_FILES: Tuple[Tuple[str, Optional[str]], ...] = (
    (D.RESULTS_FILE, D.QUARTERS_FILE), (EXAM_RESULTS, None), ("rescore_fwd-1_results.csv", None),
    ("rescore_fwd-2_results.csv", None))
# the exam's verdicts (tradeiq3_exam.exam_verdict) as the page's exam column: a pass, a fail, or neither
EXAM_PAGE = {"passes the exam": "pass", "fails the exam": "fail", SEL.VOID: "fail",
             "passes the windows that remain": ""}
# 7.5 item 2: the words that open every metrics row of a champion whose exam verdict is void (its series notes say so)
VOID_NOTE = f"{SEL.VOID}: a recheck of 7.5 item 2 failed"
FAMILY_BEST_TAG = "family best"                        # the page's tag of 7.11's best rows (compare_page to feature it)
BEST_ROW_NOTE = "best row of"                          # their series notes' words (tradeiq3_report.compare_table's key)
ROUND2_EXAM = "exam_verdict.csv"                       # round 2's exam words (bot_filters2's `verdict` command)
SOURCE_FILE = "backtesting/research/tradeiq3_accounts.py accounts"
THIS_FILE = "backtesting/research/tradeiq3_accounts.py"
# the published runs beside the accounts (7.11): per source of the page's data, the roles that are studies 1-3's
# finalists and the bots' designs (FINAL10's designs; round 1's bases are the bots' designs it filtered)
REFERENCE_ROLES = {"tradeiq_rsi": ("finalist",), "tradeiq_2027": ("finalist",), "bot_filters": ("finalist", "base"),
                   "final10": ("design",)}

# where the plan is silent the code reads it so (each names what it can move); to be logged in DEVIATIONS.md before the
# accounts run (the plan's header: before the result it could affect exists)
READINGS = (
    "focus rows (7.11): FINALISTS.md's roles (finalist, champion, vst-information-champion), which must be those "
    "qualification.csv gives (tradeiq3_select.roles_of; both are frozen inputs), and each family's best row: its "
    "champion, else the first in 7.4's order (tradeiq3_select.rank_order: P/DD over dv, then over d, then the id) of "
    "its rows that are selectable (7.2: eligible and examinable on every window the symbol must pass), not a "
    "duplicate and not 'not ranked' (3.5 Part 3), marked 'not qualifying'; VST's: its VST information champion, else "
    "the first of the VST information rows examinable on every required window, not a duplicate and not 'not "
    "ranked' (VST's own and the two COMBO rows that trade VST's signal with HF200: the VST information champion's "
    "pool, 7.4), marked 'not qualifying'. A family with no such row has no best row. Can move: which rows get the "
    "focus accounts and the main page",
    "windows (7.11): a focus row gets full, e1, e2 (gold only), e0 where DATA.md part 2 (data_rows.csv) makes it "
    "examinable (3.5's word, the matched row's warm-up included), fwd, fwd-1 and fwd-2 once the symbol's data end "
    "reaches their ends, 8y, 5y, new and 1y, each at x1.0, x1.5 and x2.0; every other gold and BTC row 5y and 1y at "
    "x1.0, and 8y and new at x1.0 once both studies' exams have run, whatever its word on e1 (a row not examinable on "
    "e1, whose start 8y and new share, says so in the page's row notes); the claim markets get none. Can move: which "
    "accounts exist",
    "spans: the shim's windows (3.1); a window the data rule governs (e1, e2, e0, fwd-1, fwd-2: DATA.md part 1's "
    "data_runs.csv) runs over the one run it keeps, and has no account when it keeps none or is not examinable "
    "(data); a window it splits into several runs is refused, because an account over runs needs the balance "
    "carried from one run to the next, which the shim does not offer and the plan does not write "
    "(tradeiq3_market's note on kept_runs3); full, 8y, new, 5y, 1y and fwd are one continuous run each (3.1; "
    "tradeiq3_data's reading 4). e1 and new are both computed and exported (one span, two windows of 7.11). Can "
    "move: the span of an exam window's account when DATA.md drops a quarter",
    "the account basis: the shim's account_curve3 (4.7) on the run of the row's Exec over the span; max DD % on its "
    "M1 marks (dd_marks 'M1'); max DD in $ and P/DD empty, because the shim gives no $ drawdown on the same marks "
    "and compare_page puts a $ figure only on the marks of the % (the page adds the $ drawdown at daily closes "
    "itself); trades are the positions the account opened (one leg: the summary's trades; legs: the run's "
    "positions when the account opened every one, else empty); the win rate is the unit's when the account opened "
    "every position and was not wiped (the units scale a position's P/L, never its sign), else empty; the profit "
    "factor is empty (the units weight it); the weekly Sharpe (weeks from Saturday 00:00 UTC) and the quarters "
    "(calendar, the partial first and last included) on the account's midnight marks, as study 2's account_rows; "
    "CAGR over the span's calendar days / 365.25. Can move: those columns",
    "the unit basis: scores3 (4.6) of the same run, per 0.01 lot: net, max DD and P/DD on M1 marks, trades, win "
    "rate, profit factor, weekly Sharpe, positive quarters and the worst quarter (quarter_pnl3). Can move: nothing",
    "curves: the account at x1.0 only, study 2's day_marks (the opening row dated the day before the window at "
    "$2,000; then each UTC day with an M1 bar, its last mark; a wiped account's curve ends on the day it was wiped); "
    "the focus rows also in study 1's daily layout in the study folder. Can move: nothing",
    "buy-and-hold (7.7, 7.11): 0.01 lot over each focus row's span at its costs (buy_and_hold3, the exposure-matched "
    "net from the row's time in the market) in accounts.csv and accounts_beside.csv, and on the page as benchmark "
    "series of this source on the unit basis: on the main page on the windows the page's benchmarks source does not "
    "have (not 5y, 8y, new or 1y), on the study page on every window. Can move: nothing",
    "beside them (7.11): the published runs of studies 1-3's finalists and the bots' designs (FINAL10's designs and "
    "round 1's bases) from the comparison page's data whose symbol, start and end equal a focus window's span: "
    "accounts_beside.csv. Can move: nothing",
    "the page's windows: the plan's names, except full, exported as 's4-full' (studies 1 and 2 give 'full' the span "
    "2019 to the data end on the page); sample: 7.11's, with cw-a and cw-b 'in' (inside cw). Can move: nothing",
    "costs on the page: x1.0 and x1.5 (the contract admits those two); x2.0 is in accounts.csv only (information). "
    "Can move: nothing",
    "the pre-2021 gate (7.11, 3.6): both studies' exams have run when this study's EXAM.md and round 2's "
    "exam_verdict.csv (its `verdict` command, after its exam) exist in the folders the guard reads, or round 2 is "
    "validly abandoned; until then no metrics row or curve whose window starts before 2021-01-01 is written to "
    "either page's files, and every other row's 8y and new are not computed. The accounts themselves run only after "
    "both freezes and this study's exam (9.2 step 12). Can move: when those windows appear",
    "the study page: every gold and BTC row, with its accounts and its unit metrics on every window it was scored "
    "on: results_run.csv's d, v, dv, cw, cw-a and cw-b at x1.0 and x1.5 (the worst quarter from quarters_run.csv), "
    "the exam's results_exam.csv (e1, e2, e0, fwd; its lines without scores, 'not examinable', left out, and so are "
    "its lines with the word 'void (look-ahead)', whose recheck of 7.5 item 2 failed and which the base rate leaves "
    "out of its shares (tradeiq3_exam's reading 10): their count is logged; no worst quarter, which the exam does not "
    "write; every kept line's row notes give its window's note and 'exam word: <its word>') and the re-scores' "
    "rescore_<w>_results.csv once they exist (the same way); a key held twice keeps the account run's, then the "
    "exam's. Can move: what the study page shows",
    "the page check: compare_page.validate through the page's own command line (python -m "
    "backtesting.research.compare_page check --data <temporary folder>), in a subprocess, because the static scan "
    "closes compare_page to study 4 code; that command reads CSV files only. The budget (on by default from the "
    "command line, --no-budget skips it): each page built by compare_page's own build in a temporary folder (the "
    "main page with the other sources' files), refused when it exceeds BUDGET_MB after the page's own thinning; the "
    "study page is refused too when its build fits only by leaving curves out (its log's '... non-featured curves "
    "every N days, K left out' with K above 0, or a log that does not say: 7.11 and 9.1, the study page 'shows every "
    "row's curve'; thinning to every N days keeps each curve and is allowed). The main page may thin or leave out "
    "non-featured curves as compare_page does for every source (a WARNING gives how many were left out); this "
    "study's focus rows are featured there once compare_page features the series tagged 'family best' (the "
    "registration it needs; the finalists and champions are featured by their roles). Neither page's files are "
    "replaced until both pass. Can move: nothing",
    "a 'row with a pre-2021 window' (7.11's gate) is a metrics row, and its curve, of a window that starts before "
    "2021-01-01; the series and its other windows are exported. Every account and metrics row of e0 says that its "
    "merge check is the weaker one (3.5: 'that is said wherever e0 or T0 is reported') and that e0 is "
    "information-weighted; fwd, fwd-1 and fwd-2 say what they are (3.1). Can move: nothing",
    "the series (9.1): kind 'rule'; role finalist, champion (the VST information champion too, tagged 'VST "
    "information'), qualified (a ranked or VST-ranked qualifier) or variant; every best row of 7.11 tagged 'family "
    "best' (tradeiq3_report's tag), the 'not qualifying' ones also so, and their notes say 'best row of <families>' "
    "(tradeiq3_report.compare_table finds them by those words); eligible = 1 for a ranked or VST-ranked qualifier; "
    "exam from exam.csv's verdict (tradeiq3_exam.exam_verdict): 'pass' for 'passes the exam', 'fail' for 'fails the "
    "exam' and 'void (look-ahead)', '' for 'passes the windows that remain' (3.7: a required window not examinable "
    "cannot be passed) and for rows without a verdict; the words per window in the notes; every metrics row of a "
    "champion whose verdict is 'void (look-ahead)' opens its row notes with 'void (look-ahead): a recheck of 7.5 item "
    "2 failed' (VOID_NOTE). Can move: the page's labels",
    "the code and the versions (7.5 item 3): other result code than FINALISTS.md's blob lines, or other versions than "
    "its env lines (Python, numpy, pandas, numba; a version FINALISTS.md does not record counts as other), refuse "
    "unless allow_code_change (then logged, and recorded in accounts_info.csv: code_changes, env_changes); this "
    "module's own blob is in every part's stamp, so a change of it recomputes the accounts. The markets are load3's "
    "to the data end, one symbol at a time, at most 2 workers (9.2). Can move: nothing",
    "the inputs (7.5 item 3): other inputs than FINALISTS.md's sha256 lines refuse unless allow_code_change (then "
    "logged, and recorded in accounts_info.csv: input_changes), as tradeiq3_exam refuses them. Can move: nothing",
    "the data (7.5 item 3: FINALISTS.md records 'the data identity' and run_info.csv 'the same'): before any account "
    "is computed, gold's and BTC's markets are loaded again to 2026-11-13 as run loaded them and compared with "
    "run_info.csv's identity (tradeiq3.data_check: span, count, the sha1 of the arrays, BTC's klines and Binance "
    "files, the holes; by column name only, 3.4), as the exam does; a difference refuses unless allow_code_change "
    "(then logged, and recorded in accounts_info.csv: data_changes). The store's spans are not compared: the accounts "
    "load to the data end, which a forward re-score's store refresh moves by design, and the exam's re-score skips "
    "that check too. export loads nothing and makes no such check. Can move: nothing",
    "a forward re-score (3.1, 2.4: 'the same counts ... for fwd-1 and fwd-2 at each re-score, before it runs'): once "
    "the data end of gold or BTC reaches the end of fwd-1 or fwd-2 (the data_end the plan's accounts use), DATA.md "
    "part 1 and part 2 have been made again with --end and have rewritten its files (data_*.csv and holes.csv) that "
    "FINALISTS.md records by sha256, so those are not compared; instead the selection they give with run's files "
    "(tradeiq3_select.selection) must be FINALISTS.md's roles, else AccountsError (not waived by allow_code_change); "
    "every other input FINALISTS.md records must be unchanged (tradeiq3_exam's reading 23); accounts_info.csv records "
    "'rescore'. Can move: nothing",
)


class AccountsError(RuntimeError):
    """The accounts' inputs are not what PREREG 7.11 needs (roles, DATA.md's runs or rows, a split window)."""


class ExportError(RuntimeError):
    """The page's files break compare_page's contract or budget: nothing is replaced (PREREG 9.1)."""


class ExamOrderError(RuntimeError):
    """PREREG 9.2 step 12: the accounts come after this study's exam (its EXAM.md)."""


# ───────────────────────────── small helpers ─────────────────────────────

def _truthy(x) -> bool:
    return str(x).strip().lower() in ("true", "1", "yes")


def _num(x) -> float:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return math.nan
    return v


def _finite(x) -> bool:
    return math.isfinite(_num(x))


def _text(x) -> str:
    """A cell as text: '' for a missing one (NaN, None)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return ""
    return str(x)


def _same_dir(a, b) -> bool:
    return Path(a).resolve() == Path(b).resolve()


def _nan_min(x) -> float:
    x = np.asarray(x, np.float64)
    return float(np.min(x)) if len(x) else math.nan


def pre_2021(start) -> bool:
    """7.11's gate: a window (or run) that starts before 2021-01-01 00:00 UTC."""
    return S.s_of(start) < PRE_2021_S


def page_key(window: str) -> str:
    """The page's key of a window of the plan (``PAGE_KEY``)."""
    return PAGE_KEY.get(window, window)


def curve_name(key: str) -> str:
    """compare_page.curve_file's rule: characters other than letters, digits, '.' and '-' become '_'."""
    return re.sub(r"[^A-Za-z0-9.-]", "_", key)


def round2_exam_done() -> bool:
    """Round 2's exam has run: its exam_verdict.csv (``bot_filters2``'s ``verdict`` command, from the exam's results)
    exists in the folder the guard reads (``tradeiq3_market.ROUND2_DIR``), or round 2 is validly abandoned."""
    r2 = Path(S.ROUND2_DIR)
    return (r2 / ROUND2_EXAM).exists() or S.abandoned(r2)


def exams_done() -> bool:
    """PREREG 7.11 / 3.6: both studies' exams have run (this study's EXAM.md in ``tradeiq3_market.STUDY_DIR``, and
    ``round2_exam_done``)."""
    return (Path(S.STUDY_DIR) / EXAM_MD).exists() and round2_exam_done()


# ───────────────────────────── the frozen inputs (PREREG 3.3, 3.6, 7.5 item 3, 9.2 step 12) ─────────────────────────

BOOL_COLS = ("examinable_required", "not_ranked", "q1", "q2", "q3", "q4", "q5", "q6", "qualifies", "ranked",
             "vst_ranked", "champion", "finalist", "vst_champion", "mt_once")
INT_COLS = ("rank", "vst_rank", "family_rank", "champion_rank")


def read_qualification(study_dir: Path) -> pd.DataFrame:
    """``select``'s qualification.csv (a frozen input), its flags as bools and its numbers as floats ('' -> NaN)."""
    q = pd.read_csv(Path(study_dir) / SEL.QUAL_FILE, dtype=str, keep_default_na=False)
    for c in BOOL_COLS:
        if c in q.columns:
            q[c] = q[c].map(_truthy)
    for c in q.columns:
        if c.startswith(("d_", "v_", "dv_")) or c in INT_COLS:
            q[c] = pd.to_numeric(q[c], errors="coerce")
    return q


def frozen_inputs_problems(study_dir: Path, fz: SEL.Frozen, skip: Iterable[str] = ()) -> List[str]:
    """The files FINALISTS.md was frozen from against the sha256 it records (its ``sha256`` lines), by file name (none:
    an empty list); the names in ``skip`` are not compared (a forward re-score's DATA.md files, ``frozen_context``),
    as ``tradeiq3_exam.frozen_inputs_check`` does."""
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
        elif D2.sha256_of(p) != sha:
            out.append(f"{name} differs from the file FINALISTS.md was frozen from")
    return out


def rescore_reached(data_end: Callable[[str], int] = S.data_end_s) -> bool:
    """3.1 and 2.4: the data end (``data_end(symbol)``, UTC s) of gold or BTC is at or past the end of ``fwd-1`` or
    ``fwd-2``, so a forward re-score's counts have rewritten DATA.md's files (part 1 and part 2 again with --end), and
    that window has accounts (``span_of``)."""
    return any(S.s_of(S.window_span3(w, s)[1]) <= int(data_end(s)) for w in RESCORE for s in SYMBOLS)


@dataclass
class Frozen4:
    """What the accounts read once both studies are frozen: the grid and its rows, qualification.csv, FINALISTS.md's
    roles, DATA.md's rows and runs, the code as it is now and what differs from FINALISTS.md's (code, versions,
    inputs; the data served, which ``accounts`` checks), the data end the plan uses and whether a forward re-score
    has been reached."""
    study_dir: Path
    modules: Dict[str, object]
    grid: pd.DataFrame
    pairs: List[Tuple[str, M.Variant]]
    qual: pd.DataFrame
    roles: List[Tuple[str, str]]
    rows: pd.DataFrame
    runs: pd.DataFrame
    snap: D.CodeSnapshot
    changed: List[str]
    env_changed: List[str]
    finalists_sha256: str
    own_blob: str
    inputs_changed: List[str] = field(default_factory=list)
    data_changed: List[str] = field(default_factory=list)
    rescore: bool = False
    data_end: Callable[[str], int] = S.data_end_s


def frozen_context(study_dir: Path, modules: Mapping[str, object], counts=None, allow_code_change: bool = False,
                   what: str = "accounts", log=print, data_end: Callable[[str], int] = S.data_end_s) -> Frozen4:
    """
    The gates, then the frozen inputs (PREREG 3.3, 3.6, 7.5 item 3, 9.2 step 12): both freezes
    (``require_both_frozen``); the study folder the guard reads; this study's exam done (EXAM.md); then 7.5 item 3's
    "exam and accounts refuse other result code, other versions and other inputs, unless --allow-code-change": the
    sha256 lines of FINALISTS.md (``FrozenInputsError``), its blob lines and its env lines (``CodeChangedError``), each
    refused unless ``allow_code_change`` (then logged and kept for accounts_info.csv); the grid (the rule modules'
    checked grid, equal to grid.csv); FINALISTS.md's roles equal to qualification.csv's; DATA.md part 2's rows and
    part 1's runs. ``data_end(symbol)``: the data end (UTC s) the plan uses (``account_plan``). Once it reaches a
    forward re-score's end (``rescore_reached``; 3.1, 2.4) DATA.md's files are not compared by sha256, because the
    re-score's counts rewrite them; the selection they give (``tradeiq3_select.selection``) must then be
    FINALISTS.md's (``AccountsError``, never waived), as in ``tradeiq3_exam``.
    """
    study_dir = Path(study_dir)
    S.require_both_frozen(what)
    if not _same_dir(study_dir, S.STUDY_DIR):
        raise AccountsError(f"{what}: {study_dir} is not the study folder whose FINALISTS.md the guard reads "
                            f"({S.STUDY_DIR}); the accounts are computed only there (PREREG 3.3, 7.5)")
    if not (study_dir / EXAM_MD).exists():
        raise ExamOrderError(f"{what}: {study_dir / EXAM_MD} does not exist: the accounts come after this study's exam "
                             "(PREREG 9.2 step 12)")
    fz = SEL.read_frozen(study_dir)
    rescore = rescore_reached(data_end)
    inputs_changed = frozen_inputs_problems(study_dir, fz, tuple(DATA.FILES.values()) if rescore else ())
    if inputs_changed and not allow_code_change:
        raise D2.FrozenInputsError(f"{what}: " + "; ".join(inputs_changed) + " (FINALISTS.md's sha256 lines): restore "
                                   "the frozen files, or pass --allow-code-change (recorded in accounts_info.csv; "
                                   "PREREG 7.5 item 3)")
    snap = D.CodeSnapshot.take(modules)
    changed = D.code_changes(fz.blobs, snap.blobs, snap.result_keys())
    env_changed = sorted(k[4:] for k, v in snap.env.items() if fz.env.get(k) != v)
    if (changed or env_changed) and not allow_code_change:
        raise D.CodeChangedError(f"{what}: {', '.join(changed + env_changed)} differ from the code and versions "
                                 "FINALISTS.md records. Restore them, or pass --allow-code-change (recorded in "
                                 "accounts_info.csv; PREREG 7.5 item 3)")
    if inputs_changed:
        log(f"WARNING: {what} with inputs other than FINALISTS.md's ({'; '.join(inputs_changed)}), as allowed")
    if changed:
        log(f"WARNING: {what} with result code other than FINALISTS.md's ({', '.join(changed)}), as allowed")
    if env_changed:
        log(f"WARNING: {what} with versions other than FINALISTS.md's ({', '.join(env_changed)}), as allowed")
    grid = D.read_grid(study_dir)
    now, pairs = D.checked_grid(modules, counts)
    if not D._grid_matches(grid, now):
        raise D.GridError(f"{what}: grid.csv is not the rule modules' grid now (PREREG 7.5 item 3)")
    qual = read_qualification(study_dir)
    roles = [(str(r), str(v)) for r, v in fz.roles]
    if roles != SEL.roles_of(qual):
        raise AccountsError(f"{what}: FINALISTS.md's roles are not those of {SEL.QUAL_FILE}")
    known = set(grid.vid)
    lack = [v for _r, v in roles if v not in known]
    if lack:
        raise AccountsError(f"{what}: FINALISTS.md names rows that are not in grid.csv: {lack[:3]}")
    if rescore:
        sel = SEL.selection(study_dir, modules, counts)
        if [tuple(x) for x in sel.roles] != [tuple(x) for x in fz.roles]:
            raise AccountsError(f"{what}: at a forward re-score DATA.md's files are not compared by sha256 (2.4 "
                                "rewrites them with the window's counts), and the selection they give with run's "
                                "files (tradeiq3_select.selection) is not FINALISTS.md's: nothing is computed (PREREG "
                                "3.1, 7.5 item 3)")
        log(f"  note: {what}: a forward re-score's data end: DATA.md's files are not compared by sha256; the selection "
            "they give is FINALISTS.md's")
    try:
        rows = DATA.read_table("rows", out=study_dir)
        runs = DATA.read_table("runs", out=study_dir)
    except FileNotFoundError as e:
        raise D.DataOrderError(f"{what}: {e}") from e
    own = D2.blobs_of([THIS_FILE]).get("blob " + Path(THIS_FILE).name, "")
    return Frozen4(study_dir, dict(modules), grid, list(pairs), qual, roles, rows, runs, snap, changed, env_changed,
                   D2.sha256_of(study_dir / SEL.FINALISTS_MD), own, inputs_changed, [], rescore, data_end)


# ───────────────────────────── the focus rows (PREREG 7.11) ─────────────────────────────

BEST_COLUMNS = ("symbol", "family", "vid", "champion", "not_qualifying")


def family_best(qual: pd.DataFrame) -> pd.DataFrame:
    """
    7.11's best row of each family of 7.1, per gold and BTC: its champion; else the first in 7.4's order
    (``tradeiq3_select.rank_order``) of its selectable rows (eligible and examinable on every required window, 7.2)
    that are not duplicates and not 'not ranked' (3.5 Part 3), marked 'not qualifying'. VST's: its VST information
    champion; else the first of the VST information rows (VST's own and COMBO's two VST-signal HF200 rows, the
    champion's pool of 7.4) examinable on every required window, not duplicates and not 'not ranked', marked 'not
    qualifying'. A family without such a row has none.
    """
    out = []
    for s in SYMBOLS:
        q = qual[qual.symbol == s]
        if not len(q):
            continue
        free = (q.duplicate_of.astype(str) == "") & ~q.not_ranked.astype(bool)
        for fam in C.FAMILIES:
            if fam == "VST":
                champ = q[q.vst_champion.astype(bool)]
                pool = q[(q.status_7_2 == SEL.VST_INFO) & q.examinable_required.astype(bool) & free]
            else:
                champ = q[(q.family == fam) & q.champion.astype(bool)]
                pool = q[(q.family == fam) & (q.status_7_2 == SEL.SELECTABLE) & free]
            if len(champ):
                out.append(dict(zip(BEST_COLUMNS, (s, fam, str(champ.vid.iloc[0]), True, False))))
            elif len(pool):
                vid = SEL.rank_order(pool)[0]
                qualifies = bool(pool.set_index("vid").loc[vid, "qualifies"])
                out.append(dict(zip(BEST_COLUMNS, (s, fam, vid, False, not qualifies))))
    return pd.DataFrame(out, columns=list(BEST_COLUMNS))


@dataclass(frozen=True)
class Focus:
    """A focus row of 7.11: its FINALISTS.md role ('' when it has none), the families it is the best row of, and
    whether it is marked 'not qualifying'."""
    role: str = ""
    best_of: Tuple[str, ...] = ()
    not_qualifying: bool = False


def focus_of(qual: pd.DataFrame, roles: Sequence[Tuple[str, str]]) -> Dict[str, Focus]:
    """7.11's focus rows: every champion (the VST information champion included) and finalist of FINALISTS.md, and
    each family's best row (``family_best``)."""
    role = {vid: r for r, vid in roles}
    best: Dict[str, List[str]] = {}
    nq: Dict[str, bool] = {}
    for r in family_best(qual).itertuples(index=False):
        best.setdefault(r.vid, []).append(r.family)
        nq[r.vid] = nq.get(r.vid, False) or bool(r.not_qualifying)
    out = {}
    for vid in list(dict.fromkeys(list(role) + list(best))):
        out[vid] = Focus(role.get(vid, ""), tuple(best.get(vid, ())), nq.get(vid, False))
    return out


# ───────────────────────────── the spans and the plan (PREREG 3.1, 3.7, 7.11) ─────────────────────────────

@dataclass(frozen=True)
class Span:
    """One account window of a row: the plan's window name, the span (ISO, the end exclusive), the costs, a note."""
    window: str
    start: str
    end: str
    costs: Tuple[float, ...]
    note: str = ""


def span_of(symbol: str, window: str, runs: pd.DataFrame, data_end_s: int) -> Optional[Tuple[str, str, str]]:
    """
    (start, end, note) of a window's account on ``symbol``, or None when it has none: a window the plan does not give
    the symbol (e2 is gold's), a forward re-score the data do not reach yet (3.1), or a window the data rule makes
    not examinable (data) or leaves no run of (3.7). The windows of the data rule (e1, e2, e0, fwd-1, fwd-2) take the
    run DATA.md part 1 keeps (``data_runs.csv``); a window split into several runs raises (the readings).
    """
    if symbol not in S.WINDOWS.get(window, {}):
        return None
    a, z = S.window_span3(window, symbol)
    if window in RESCORE and S.s_of(z) > int(data_end_s):
        return None
    if window not in DATA_RULE:
        return a, z, WINDOW_NOTES.get(window, "")
    g = runs[(runs.symbol.astype(str) == symbol) & (runs.window.astype(str) == window)]
    if not len(g):
        raise AccountsError(f"{symbol} {window}: DATA.md part 1 ({DATA.FILES['runs']}) decides no runs for it: its "
                            "counts come before its accounts (PREREG 2.4, 3.7)")
    if not _truthy(g.examinable_data.iloc[0]):
        return None
    kept = [(str(x), str(y)) for x, y in zip(g.start, g.end) if str(x)]
    if not kept:
        return None
    if len(kept) > 1:
        raise AccountsError(f"{symbol} {window}: the data rule splits it into {len(kept)} runs ({kept}); an account "
                            "over runs needs the balance carried from one run to the next, which the shim does not "
                            "offer and the plan does not write (PREREG 3.7, 7.11): a DEVIATIONS.md entry must settle "
                            "it before the accounts run")
    ka, kz = kept[0]
    note = "" if (ka, kz) == (a, z) else f"the data rule's run {ka} .. {kz} (3.7)"
    return ka, kz, "; ".join(x for x in (WINDOW_NOTES.get(window, ""), note) if x)


def _row_words(rows: pd.DataFrame) -> Dict[Tuple[str, str], Tuple[bool, str]]:
    return {(str(v), str(w)): (_truthy(e), str(word)) for v, w, e, word in
            zip(rows.vid, rows.window, rows.examinable, rows.word)}


def account_plan(grid: pd.DataFrame, focus: Mapping[str, Focus], rows: pd.DataFrame, runs: pd.DataFrame,
                 exams: bool, data_end: Callable[[str], int] = S.data_end_s) -> Dict[str, List[Span]]:
    """
    PREREG 7.11 per gold and BTC row of ``grid`` (grid order): the focus rows' windows (``FOCUS_WINDOWS`` that apply,
    e0 only where data_rows.csv makes the row examinable) at x1.0, x1.5 and x2.0; every other row's 5y and 1y at x1.0
    and, when both studies' exams have run (``exams``), 8y and new. ``data_end(symbol)``: the symbol's data end (UTC
    s; the shim's, read at each call), which decides whether fwd-1 and fwd-2 exist yet.
    """
    words = _row_words(rows)
    out: Dict[str, List[Span]] = {}
    for r in grid[grid.symbol.isin(SYMBOLS)].itertuples(index=False):
        sym, vid = str(r.symbol), str(r.vid)
        spans: List[Span] = []
        if vid in focus:
            for w in FOCUS_WINDOWS:
                sp = span_of(sym, w, runs, data_end(sym))
                if sp is None:
                    continue
                if w == "e0":
                    if (vid, "e0") not in words:
                        raise AccountsError(f"{vid}: DATA.md part 2 ({DATA.FILES['rows']}) has no e0 line for it "
                                            "(PREREG 3.5, 7.11: e0 where examinable)")
                    if not words[(vid, "e0")][0]:
                        continue
                spans.append(Span(w, sp[0], sp[1], tuple(FOCUS_COSTS), sp[2]))
        else:
            for w in ALL_WINDOWS + (LATE_WINDOWS if exams else ()):
                sp = span_of(sym, w, runs, data_end(sym))
                if sp is None:
                    continue
                note = sp[2]
                if w in LATE_WINDOWS:
                    ok, word = words.get((vid, "e1"), (True, ""))
                    if not ok:
                        note = "; ".join(x for x in (note, f"{word or 'not examinable'} on e1, whose start {w} "
                                                           "shares (3.5)") if x)
                spans.append(Span(w, sp[0], sp[1], tuple(ALL_COSTS), note))
        out[vid] = spans
    return out


# ───────────────────────────── one account (PREREG 4.7) ─────────────────────────────

def week_edges(a_s: int, z_s: int) -> np.ndarray:
    """The window's start, every Saturday 00:00 UTC strictly inside it, its end (study 1's weeks, which the shim's
    weekly_pnl3 uses: a test checks them against it)."""
    d0 = (int(a_s) // DAY) * DAY
    first = d0 + ((5 - ((d0 // DAY + 3) % 7)) % 7) * DAY
    t = np.arange(first, int(z_s), WEEK, dtype=np.int64)
    t = t[(t > a_s) & (t < z_s)]
    return np.concatenate([[int(a_s)], t, [int(z_s)]]).astype(np.int64)


def quarter_edges(a_s: int, z_s: int) -> np.ndarray:
    """The window's start, every calendar-quarter start strictly inside it, its end (study 1's quarters, which the
    shim's quarter_pnl3 uses)."""
    q = pd.date_range(S.utc(a_s).tz_localize(None).normalize(), S.utc(z_s).tz_localize(None), freq="QS")
    t = np.asarray([x.value // 10**9 for x in q], np.int64)
    t = t[(t > a_s) & (t < z_s)]
    return np.concatenate([[int(a_s)], t, [int(z_s)]]).astype(np.int64)


ACCOUNT_KEYS = ("start_usd", "final_usd", "net_usd", "return_pct", "cagr_pct", "max_dd_usd", "max_dd_pct", "p_dd",
                "trades", "positions", "skipped", "win_rate_pct", "profit_factor", "sharpe_w", "pos_quarters_pct",
                "worst_quarter_usd", "wiped", "wiped_at", "max_units")
UNIT_KEYS = ("start_usd", "final_usd", "net_usd", "return_pct", "cagr_pct", "max_dd_usd", "max_dd_pct", "p_dd",
             "trades", "win_rate_pct", "profit_factor", "sharpe_w", "pos_quarters_pct", "worst_quarter_usd", "wiped",
             "r_per_trade", "r_per_year", "r14_per_trade", "r14_per_year", "time_in_mkt")


def account_metrics(curve: pd.DataFrame, summary: Mapping[str, object], a_s: int, z_s: int,
                    unit: Mapping[str, object]) -> Dict[str, object]:
    """
    The contract's account basis of one run (the readings): from ``account_curve3``'s curve (equity at the window's
    start, every UTC midnight inside it and its end) and summary, and the run's unit scores ``unit`` (``scores3``).
    Max DD % is the summary's (M1 marks); max DD in $ and P/DD only when the summary gives a $ drawdown on the same
    marks (``max_dd_usd``); trades, the win rate and the profit factor as the readings say.
    """
    final = float(summary["final"])
    net = final - ACCOUNT_USD
    years = (int(z_s) - int(a_s)) / DAY / YEAR_DAYS
    ct = (curve.time.astype("int64") // 10**9).to_numpy(np.int64)
    eq = curve.equity.to_numpy(np.float64)
    wk = np.diff(D2._at(ct, eq, week_edges(a_s, z_s)))
    eq_q = np.diff(D2._at(ct, eq, quarter_edges(a_s, z_s)))
    wiped = bool(summary["wiped"])
    skipped = int(summary.get("skipped", 0) or 0)
    positions = int(unit["trades"])
    legs = "positions" in summary
    taken = int(summary["trades"])
    took_all = (not wiped) and skipped == 0 and (legs or taken == positions)
    trades = (positions if took_all else math.nan) if legs else taken
    dd_usd = _num(summary.get("max_dd_usd"))
    if "pnl" in summary:                                    # per-position P/L of the account, if the shim gives it
        pnl = np.asarray(summary["pnl"], np.float64)
        w, lo = pnl[pnl > 0], pnl[pnl < 0]
        win = 100.0 * len(w) / len(pnl) if len(pnl) else math.nan
        pf = float(w.sum() / -lo.sum()) if len(lo) else (math.inf if len(w) else math.nan)
    else:
        win = _num(unit["win_rate"]) if took_all else math.nan
        pf = math.nan
    return {"start_usd": ACCOUNT_USD, "final_usd": final, "net_usd": net, "return_pct": net / ACCOUNT_USD * 100.0,
            "cagr_pct": ((((final / ACCOUNT_USD) ** (1.0 / years) - 1.0) * 100.0) if final > 0 else -100.0)
            if years > 0 else math.nan,
            "max_dd_usd": dd_usd, "max_dd_pct": float(summary["max_dd_pct"]),
            "p_dd": net / dd_usd if (math.isfinite(dd_usd) and dd_usd > 0) else math.nan,
            "trades": trades, "positions": positions, "skipped": skipped, "win_rate_pct": win, "profit_factor": pf,
            "sharpe_w": D2._sharpe(wk), "pos_quarters_pct": 100.0 * float((eq_q > 0).mean()) if len(eq_q) else math.nan,
            "worst_quarter_usd": _nan_min(eq_q), "wiped": int(wiped), "wiped_at": str(summary.get("wiped_at", "")),
            "max_units": _num(summary.get("max_units"))}


def unit_metrics(sc: Mapping[str, object], qp) -> Dict[str, object]:
    """The contract's unit basis (0.01 lot, ``scores3``) of one run, with the worst calendar quarter of
    ``quarter_pnl3`` and the R figures of 4.4 and 4.6 for the study's own file."""
    share = _num(sc["pos_q_share"])
    return {"start_usd": 0.0, "final_usd": float(sc["net"]), "net_usd": float(sc["net"]), "return_pct": math.nan,
            "cagr_pct": math.nan, "max_dd_usd": float(sc["max_dd"]), "max_dd_pct": math.nan,
            "p_dd": _num(sc["profit_dd"]), "trades": int(sc["trades"]), "win_rate_pct": _num(sc["win_rate"]),
            "profit_factor": _num(sc["profit_factor"]), "sharpe_w": _num(sc["sharpe_w"]),
            "pos_quarters_pct": 100.0 * share if math.isfinite(share) else math.nan,
            "worst_quarter_usd": _nan_min(qp), "wiped": 0, "r_per_trade": _num(sc.get("r_per_trade")),
            "r_per_year": _num(sc.get("r_per_year")), "r14_per_trade": _num(sc.get("r14_per_trade")),
            "r14_per_year": _num(sc.get("r14_per_year")), "time_in_mkt": _num(sc.get("time_in_mkt"))}


def wipe_index(r: S.Run3, summary: Mapping[str, object]) -> int:
    """The M1 index of the wipe-out (-1: none), from the summary's ``wiped_at`` (the open time of that M1 bar)."""
    if not bool(summary.get("wiped")):
        return -1
    return int(np.searchsorted(r.m.t, S.s_of(str(summary["wiped_at"])), side="left"))


def account_rows3(r: S.Run3) -> Tuple[Dict[str, object], Dict[str, object], pd.DataFrame, pd.DataFrame]:
    """
    One run of the shim (``run_exec3``) on both of the contract's bases: (account, unit, daily, marks). The account is
    4.7's (``account_curve3``); the unit the same run per 0.01 lot (``scores3``, ``quarter_pnl3``); daily is study 1's
    layout (time, equity, unit_equity, unit_worst: ``unit_curve3``); marks is the contract's curve (study 2's
    ``day_marks``: the day before the window at $2,000, then each UTC day with an M1 bar; it ends on the wipe-out's
    day when the account is wiped). Refused before both freezes (``require_both_frozen``): 3.3, "5y and 1y lie inside
    the span too, but their accounts are computed after the exam, with the other accounts (7.11)".
    """
    S.require_both_frozen("account_rows3")
    curve, summary = S.account_curve3(r)
    sc = S.scores3(r)
    _q0, qp, _held = S.quarter_pnl3(r)
    uc = S.unit_curve3(r)
    acc = account_metrics(curve, summary, r.a_s, r.z_s, sc)
    unit = unit_metrics(sc, qp)
    marks = D2.day_marks(r, curve, bool(summary["wiped"]), wipe_index(r, summary))
    daily = pd.DataFrame({"time": curve.time, "equity": curve.equity.to_numpy(np.float64),
                          "unit_equity": uc.equity.to_numpy(np.float64), "unit_worst": uc.worst.to_numpy(np.float64)})
    return acc, unit, daily, marks


def account_of(mk: S.TMarket3, ex: M.Exec, start, end, cost: float = 1.0):
    """``account_rows3`` of the Exec over [start, end) at ``cost``, through the shim's guarded ``run_exec3``. Refused
    before both freezes on every window (``require_both_frozen``, before anything is run): the shim's guard admits
    any window inside [2021-01-01, 2026-11-13) before them, but 3.3's order of work computes every account, 5y and 1y
    included, after the exam (7.11)."""
    S.require_both_frozen("account_of")
    return account_rows3(S.run_exec3(mk, ex, start, end, float(cost)))


# ───────────────────────────── the per-row work (the driver's parts and fork pool) ─────────────────────────────

def _compute(w, v: M.Variant, stamp: dict) -> dict:
    """One row: its Exec (``module.build``, a SignalExec), then each span and cost through the shim; buy-and-hold of
    0.01 lot beside the focus rows' accounts (7.7, 7.11). Refused before both freezes (3.3, 3.6)."""
    S.require_both_frozen("accounts")
    ex = D2._build(w, v)
    if not isinstance(ex, C.SignalExec):
        raise TypeError(f"{w.key}.build({v.id}) returned {type(ex).__name__}, not a tradeiq3_rules_common.SignalExec "
                        "(PREREG 4.2)")
    focus = bool(stamp["focus"])
    metrics, curves, daily, bh = [], {}, {}, []
    for win, a, z, costs, _note in stamp["spans"]:
        for cost in costs:
            r = S.run_exec3(w.ctx.mk, ex, a, z, float(cost))
            acc, unit, day, marks = account_rows3(r)
            metrics.append({"window": win, "start": a, "end": z, "cost": float(cost), "account": acc, "unit": unit})
            if focus:
                b = S.buy_and_hold3(w.ctx.mk, a, z, float(cost), time_in_mkt=unit["time_in_mkt"])
                bh.append({"window": win, "start": a, "end": z, "cost": float(cost),
                           **{k: float(b[k]) for k in ("bh_net", "bh_max_dd", "bh_profit_dd", "bh_matched_net")}})
            if float(cost) == 1.0:
                curves[win] = marks
                if focus:
                    daily[win] = day
    return {"metrics": metrics, "curves": curves, "daily": daily, "bh": bh, **D2.exec_shape(ex)}


def stamp_maker(plan: Mapping[str, Sequence[Span]], focus: Mapping[str, Focus], own_blob: str):
    """The stamp of an accounts part: the row, its spans and costs, whether it is a focus row, this module's blob,
    the code's blobs, the environment, the data served and the holes (the driver's StampOf)."""
    def stamp_of(v, blobs, data, env, holes):
        sp = [[s.window, s.start, s.end, list(s.costs), s.note] for s in plan[v.id]]
        return D2._stamp(ACC_JOB, v, blobs, data, env, spans=sp, focus=v.id in focus, accounts=own_blob,
                         holes=str(holes))
    return stamp_of


@dataclass
class Collected:
    """The accounts' parts read back: ``metrics`` one line per row, window and cost (the account's and the unit's
    figures as dicts); ``marks`` and ``daily`` per window and row; ``bh`` buy-and-hold beside the focus rows;
    ``shapes`` the Execs' legs and lanes."""
    metrics: pd.DataFrame
    marks: Dict[str, Dict[str, pd.DataFrame]] = field(default_factory=dict)
    daily: Dict[str, Dict[str, pd.DataFrame]] = field(default_factory=dict)
    bh: pd.DataFrame = field(default_factory=pd.DataFrame)
    shapes: Dict[str, Dict[str, int]] = field(default_factory=dict)
    data: Dict[str, dict] = field(default_factory=dict)


def collect(ctx: Frozen4, plan: Mapping[str, Sequence[Span]], focus: Mapping[str, Focus]) -> Collected:
    """Every row's part of the plan, complete for the code, the environment and the data its symbol's _market part
    records (the driver's rule); raises ``tradeiq3.RunError`` naming the rows without one."""
    stamp_of = stamp_maker(plan, focus, ctx.own_blob)
    known = D._data_of(ctx.study_dir, ACC_JOB)
    lines, bh, missing = [], [], []
    marks: Dict[str, Dict[str, pd.DataFrame]] = {}
    daily: Dict[str, Dict[str, pd.DataFrame]] = {}
    shapes: Dict[str, Dict[str, int]] = {}
    for key, v in ctx.pairs:
        if not plan.get(v.id):                              # not a gold or BTC row, or no account of the plan
            continue
        path = D2.part_path(ctx.study_dir, ACC_JOB, key, v.symbol, v.id)
        if v.symbol not in known or not D2.part_ok(path, stamp_of(v, ctx.snap.run_blobs(key), known[v.symbol][0],
                                                                   ctx.snap.env, known[v.symbol][1])):
            missing.append(v.id)
            continue
        try:
            body = D2.read_part(path)
        except D2.PartError:
            D2._drop_part(path)
            missing.append(v.id)
            continue
        notes = {s.window: s.note for s in plan[v.id]}
        for m in body["metrics"]:
            lines.append({"vid": v.id, "symbol": v.symbol, "window": m["window"], "start": m["start"],
                          "end": m["end"], "cost": float(m["cost"]), "note": notes.get(m["window"], ""),
                          "account": m["account"], "unit": m["unit"]})
        for b in body["bh"]:
            bh.append({"symbol": v.symbol, "vid": v.id, **b})
        for win, df in body["curves"].items():
            marks.setdefault(win, {})[v.id] = df
        for win, df in body["daily"].items():
            daily.setdefault(win, {})[v.id] = df
        shapes[v.id] = {"legs": int(body["legs"]), "lanes": int(body["lanes"])}
    if missing:
        raise D.RunError(f"{len(missing)} accounts are not complete for this code and data (run `accounts` again): "
                         f"{', '.join(missing[:3])}")
    return Collected(pd.DataFrame(lines), marks, daily, pd.DataFrame(bh), shapes,
                     {s: d for s, (d, _h) in known.items()})


# ───────────────────────────── the study folder's files ─────────────────────────────

IDENT = ("vid", "module", "symbol", "tf", "family", "script", "group", "status", "status_7_2", "focus", "role",
         "best_of", "not_qualifying")
ACC_COLUMNS = (IDENT + ("window", "page_window", "start", "end", "cost", "sample", "note")
               + tuple(f"account_{k}" for k in ACCOUNT_KEYS) + tuple(f"unit_{k}" for k in UNIT_KEYS)
               + ("bh_net", "bh_max_dd", "bh_profit_dd", "bh_matched_net"))
BESIDE_COLS = ("what", "source", "series_id", "label", "role", "symbol", "window", "page_window", "start", "end",
               "cost", "basis", "net_usd", "final_usd", "return_pct", "cagr_pct", "max_dd_usd", "max_dd_pct", "p_dd",
               "trades", "win_rate_pct", "profit_factor", "dd_marks", "sample")


def _ident(ctx: Frozen4, focus: Mapping[str, Focus]) -> Dict[str, Dict[str, object]]:
    q = ctx.qual.set_index("vid")
    out = {}
    for r in ctx.grid.itertuples(index=False):
        f = focus.get(r.vid)
        st = str(q.loc[r.vid, "status_7_2"]) if r.vid in q.index else ""
        out[r.vid] = {"vid": r.vid, "module": r.module, "symbol": r.symbol, "tf": r.tf, "family": r.family,
                      "script": r.script, "group": r.group, "status": r.status, "status_7_2": st,
                      "focus": f is not None, "role": f.role if f else "", "best_of": " ".join(f.best_of) if f else "",
                      "not_qualifying": bool(f.not_qualifying) if f else False}
    return out


def accounts_table(ctx: Frozen4, got: Collected, focus: Mapping[str, Focus]) -> pd.DataFrame:
    """accounts.csv: one line per row, window and cost computed (grid order), with buy-and-hold beside the focus rows
    over the same span and cost."""
    ident = _ident(ctx, focus)
    bh = {}
    if len(got.bh):
        for b in got.bh.itertuples(index=False):
            bh[(b.vid, b.window, float(b.cost))] = b
    order = {v: i for i, v in enumerate(ctx.grid.vid)}
    rows = []
    m = got.metrics
    if len(m):
        m = m.assign(_o=m.vid.map(order)).sort_values(["_o"], kind="stable")
    for r in (m.itertuples(index=False) if len(m) else []):
        b = bh.get((r.vid, r.window, float(r.cost)))
        rows.append({**ident[r.vid], "window": r.window, "page_window": page_key(r.window), "start": r.start,
                     "end": r.end, "cost": float(r.cost), "sample": SAMPLE_OF.get(r.window, ""), "note": r.note,
                     **{f"account_{k}": r.account.get(k, math.nan) for k in ACCOUNT_KEYS},
                     **{f"unit_{k}": r.unit.get(k, math.nan) for k in UNIT_KEYS},
                     "bh_net": b.bh_net if b is not None else math.nan,
                     "bh_max_dd": b.bh_max_dd if b is not None else math.nan,
                     "bh_profit_dd": b.bh_profit_dd if b is not None else math.nan,
                     "bh_matched_net": b.bh_matched_net if b is not None else math.nan})
    return pd.DataFrame(rows, columns=list(ACC_COLUMNS))


def curves_table(got: Collected) -> pd.DataFrame:
    """accounts_curves.csv.gz: the focus rows' daily curves at x1.0 (study 1's layout), window by window."""
    parts = [df.assign(vid=vid, window=win)[["vid", "window", "time", "equity", "unit_equity", "unit_worst"]]
             for win in FOCUS_WINDOWS for vid, df in got.daily.get(win, {}).items()]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(
        columns=["vid", "window", "time", "equity", "unit_equity", "unit_worst"])


def bh_table(got: Collected) -> pd.DataFrame:
    """Buy-and-hold of 0.01 lot over each focus span and cost, once per symbol, window and span (7.7, 7.11)."""
    if not len(got.bh):
        return pd.DataFrame(columns=["symbol", "window", "start", "end", "cost", "bh_net", "bh_max_dd",
                                     "bh_profit_dd"])
    b = got.bh.drop_duplicates(["symbol", "window", "start", "end", "cost"])
    return b[["symbol", "window", "start", "end", "cost", "bh_net", "bh_max_dd", "bh_profit_dd"]].reset_index(
        drop=True)


def references(compare_dir: Path, spans: Iterable[Tuple[str, str, str, str]]) -> pd.DataFrame:
    """
    7.11's "beside them": the published runs of studies 1-3's finalists and the bots' designs (``REFERENCE_ROLES``)
    in the comparison page's data folder ``compare_dir`` whose symbol, start and end equal one of ``spans`` ((symbol,
    window, start, end)), every cost and basis they have. Sources without files are skipped.
    """
    want: Dict[Tuple[str, str, str], List[str]] = {}
    for sym, w, a, z in spans:
        want.setdefault((str(sym), str(a)[:10], str(z)[:10]), []).append(str(w))
    rows = []
    for sid, roles in REFERENCE_ROLES.items():
        sp, mp = Path(compare_dir) / f"{sid}__series.csv", Path(compare_dir) / f"{sid}__metrics.csv"
        if not (sp.exists() and mp.exists()):
            continue
        se = pd.read_csv(sp, dtype=str, keep_default_na=False)
        me = pd.read_csv(mp, dtype=str, keep_default_na=False)
        se = se[se.role.isin(roles)].set_index("series_id")
        for r in me[me.series_id.isin(se.index)].itertuples(index=False):
            s = se.loc[r.series_id]
            for w in want.get((str(s.symbol), str(r.start), str(r.end)), []):
                rows.append({"what": "published run", "source": sid, "series_id": r.series_id, "label": s.label,
                             "role": s.role, "symbol": s.symbol, "window": w, "page_window": r.window,
                             "start": r.start, "end": r.end, "cost": r.cost, "basis": r.basis,
                             **{k: getattr(r, k) for k in BESIDE_COLS[12:22]},
                             "dd_marks": r.dd_marks, "sample": getattr(r, "sample", "")})
    return pd.DataFrame(rows, columns=list(BESIDE_COLS))


def beside_table(got: Collected, compare_dir: Path) -> pd.DataFrame:
    """accounts_beside.csv: buy-and-hold of 0.01 lot on every focus span and cost, then the published references."""
    b = bh_table(got)
    rows = [{"what": "buy-and-hold of 0.01 lot", "source": SID, "series_id": "", "label": "buy and hold, 0.01 lot",
             "role": "benchmark", "symbol": r.symbol, "window": r.window, "page_window": page_key(r.window),
             "start": r.start, "end": r.end, "cost": float(r.cost), "basis": "unit", "net_usd": r.bh_net,
             "final_usd": r.bh_net, "max_dd_usd": r.bh_max_dd, "p_dd": r.bh_profit_dd, "dd_marks": "M1",
             "sample": SAMPLE_OF.get(r.window, "")} for r in b.itertuples(index=False)]
    spans = sorted({(r.symbol, r.window, r.start, r.end) for r in b.itertuples(index=False)})
    ref = references(compare_dir, spans) if Path(compare_dir).exists() else pd.DataFrame(columns=list(BESIDE_COLS))
    out = pd.DataFrame(rows, columns=list(BESIDE_COLS))
    return pd.concat([out, ref], ignore_index=True) if len(ref) else out


def info_table(ctx: Frozen4, got: Collected, plan: Mapping[str, Sequence[Span]], focus: Mapping[str, Focus],
               exams: bool) -> pd.DataFrame:
    """accounts_info.csv: per symbol the data served (its _market part's identity), the rows and spans, the gate, the
    code's blobs and versions, FINALISTS.md's sha256 and what differs from it, allowed by ``allow_code_change`` (7.5
    item 3): the result code (``code_changes``), the versions (``env_changes``), the inputs (``input_changes``) and the
    data served to 2026-11-13 against run_info.csv (``data_changes``); and whether a forward re-score's data end was
    reached (``rescore``: DATA.md's files then checked by the selection they give)."""
    rows = []
    for s in SYMBOLS:
        vids = [v for v in plan if v.split("|", 1)[0] == s]
        if not vids:
            continue
        data = got.data.get(s, {})
        rows.append({"symbol": s, **{k: data.get(k, "") for k in D.IDENTITY_COLS if k != "holes_sha1"},
                     "rows": len(vids), "focus_rows": sum(1 for v in vids if v in focus),
                     "accounts": int(sum(len(sp.costs) for v in vids for sp in plan[v])), "exams_done": bool(exams),
                     "finalists_sha256": ctx.finalists_sha256, "code_changes": " ".join(ctx.changed),
                     "env_changes": " ".join(ctx.env_changed), "input_changes": "; ".join(ctx.inputs_changed),
                     "data_changes": "; ".join(ctx.data_changed), "rescore": bool(ctx.rescore),
                     "written_utc": str(pd.Timestamp.now(tz="UTC").floor("s")),
                     "blob tradeiq3_accounts.py": ctx.own_blob, **ctx.snap.env, **ctx.snap.blobs})
    return pd.DataFrame(rows)


# ───────────────────────────── the page's files (PREREG 7.11, 9.1) ─────────────────────────────

def _fmt(key: str, x):
    if key == "trades":
        return int(round(float(x))) if _finite(x) else ""
    if key == "wiped":
        return int(bool(int(float(x)))) if _finite(x) else 0
    if key in ROUND:
        return round(float(x), ROUND[key]) if _finite(x) else ""
    return x


CONTRACT_KEYS = ("start_usd", "final_usd", "net_usd", "return_pct", "cagr_pct", "max_dd_usd", "max_dd_pct", "p_dd",
                 "trades", "win_rate_pct", "profit_factor", "sharpe_w", "pos_quarters_pct", "worst_quarter_usd",
                 "wiped")


def contract_metric(sid: str, key: str, start, end, cost: float, basis: str, m: Mapping[str, object], sample: str,
                    source_file: str = SOURCE_FILE, notes: str = "") -> Dict[str, object]:
    """One metrics row of the contract: the figures rounded as compare_page writes them; a unit row has no %
    fields."""
    row: Dict[str, object] = {"series_id": sid, "window": key, "start": str(start)[:10], "end": str(end)[:10],
                              "cost": float(cost), "basis": basis}
    for k in CONTRACT_KEYS:
        row[k] = _fmt(k, m.get(k, math.nan))
    if basis == "unit":
        row["return_pct"] = row["cagr_pct"] = row["max_dd_pct"] = ""
    row.update({"dd_marks": "M1", "score_final10": "", "source_file": source_file, "sample": sample, "derived": "",
                "row_notes": notes})
    return row


def label_of(vid: str) -> str:
    """A row's short label: rule, timeframe, side, filter, exit and stop, with '(COMBO)' for a COMBO row."""
    r = C.parse_id(vid)
    return f"{r.rule} {r.tf} {r.side} {r.filter} {r.exit} {r.stop}" + (" (COMBO)" if r.family == C.COMBO else "")


def read_exam_words(study_dir: Path, log=print) -> Tuple[Dict[str, str], Dict[str, str]]:
    """
    (vid -> the page's exam column, vid -> its words) from the exam's exam.csv (tradeiq3_exam: per row and window its
    ``word``, 7.6's words or 'not examinable (...)', and per champion its ``verdict``), when it exists. The column:
    ``EXAM_PAGE`` of the verdict ('pass' for 'passes the exam'; 'fail' for 'fails the exam' and 'void (look-ahead)';
    '' for 'passes the windows that remain' and for the matched rows, which have no verdict); without a verdict
    column, 'pass' when the word is 'passes' on every window the symbol must pass (gold e1 and e2, BTC e1; 7.6), else
    'fail'. A file without the columns vid, window and word is reported and read as none.
    """
    p = Path(study_dir) / EXAM_FILE
    if not p.exists():
        return {}, {}
    ex = pd.read_csv(p, dtype=str, keep_default_na=False)
    if not {"vid", "window", "word"} <= set(ex.columns):
        log(f"WARNING: {p} has no columns vid, window, word: the page's exam column stays empty")
        return {}, {}
    exam, words = {}, {}
    for vid, g in ex.groupby("vid", sort=False):
        vid = str(vid)
        by = dict(zip(g.window.astype(str), g.word.astype(str)))
        text = "; ".join(f"{w} {x}" for w, x in by.items())
        if "verdict" in g.columns:
            verdict = next((x for x in g.verdict.astype(str) if x), "")
            if verdict:
                exam[vid] = EXAM_PAGE.get(verdict, "")
                text = f"{verdict} ({text})"
        else:
            need = REQUIRED.get(vid.split("|", 1)[0], ())
            if need and all(w in by for w in need):
                exam[vid] = "pass" if all(by[w] == "passes" for w in need) else "fail"
        words[vid] = text
    return exam, words


def read_verdicts(study_dir: Path) -> Dict[str, str]:
    """vid -> its exam verdict (exam.csv's ``verdict``, tradeiq3_exam.exam_verdict; its first non-empty one) for the
    rows that have one; {} when the file or the column does not exist. A champion whose verdict is
    'void (look-ahead)' (7.5 item 2) gets ``VOID_NOTE`` on every metrics row (``page_tables``)."""
    p = Path(study_dir) / EXAM_FILE
    if not p.exists():
        return {}
    ex = pd.read_csv(p, dtype=str, keep_default_na=False)
    if not {"vid", "verdict"} <= set(ex.columns):
        return {}
    out: Dict[str, str] = {}
    for vid, verdict in zip(ex.vid.astype(str), ex.verdict.astype(str)):
        if verdict and vid not in out:
            out[vid] = verdict
    return out


def _series_notes(ident: Mapping[str, object], q, f: Optional[Focus], words: str, info: str) -> str:
    parts = [f"PREREG 7.2: {ident['status_7_2'] or ident['status']}"]
    if q is not None:
        if bool(q["qualifies"]):
            parts.append("qualifies (7.3)")
        if str(q["duplicate_of"]):
            parts.append(f"duplicate of {q['duplicate_of']}")
        if bool(q["not_ranked"]):
            parts.append(f"not ranked (3.5 Part 3: data on {q['not_ranked_on']})")
    if f is not None:
        if f.role == SEL.ROLE_VST:
            parts.append("the VST information champion (research and information only: never a finalist, never "
                         "proposed for a bot; 1.4 question 5)")
        elif f.role:
            parts.append(f.role)
        if f.best_of:
            parts.append(f"{BEST_ROW_NOTE} " + ", ".join(f.best_of) + (", not qualifying" if f.not_qualifying else ""))
    if words:
        parts.append(f"exam: {words}")
    if info and info != str(ident["status"]):              # the rule module's words beyond its status
        parts.append(info)
    return "; ".join(parts)[:600]


def _series_row(vid: str, ident: Mapping[str, object], q, f: Optional[Focus], exam: str, words: str,
                info: str) -> Dict[str, object]:
    ranked = bool(q is not None and (bool(q["ranked"]) or bool(q["vst_ranked"])))
    if f is not None and f.role == SEL.ROLE_FINALIST:
        role = "finalist"
    elif f is not None and f.role in (SEL.ROLE_CHAMPION, SEL.ROLE_VST):
        role = "champion"
    else:
        role = "qualified" if ranked else "variant"
    tags = []
    if ident["status"] == "VST information":
        tags.append("VST information")
    if f is not None and f.best_of:
        tags.append(FAMILY_BEST_TAG)
    if f is not None and f.not_qualifying:
        tags.append("not qualifying")
    if q is not None and str(q["duplicate_of"]):
        tags.append("duplicate")
    r = C.parse_id(vid)
    return {"series_id": f"{SID}:{vid}", "source": SID, "study": STUDY_NAME, "symbol": r.symbol, "label": label_of(vid),
            "kind": "rule", "family": r.family, "tf": r.tf, "filter": r.filter, "role": role, "eligible": int(ranked),
            "exam": exam, "notes": _series_notes(ident, q, f, words, info), "sizing": "unit rule",
            "tags": ";".join(tags)}


def _bh_series(symbol: str) -> Dict[str, object]:
    return {"series_id": f"{SID}:{symbol}|buy-and-hold", "source": SID, "study": STUDY_NAME, "symbol": symbol,
            "label": "Buy and hold, 0.01 lot", "kind": "benchmark", "family": "buy-and-hold", "tf": "", "filter": "",
            "role": "benchmark", "eligible": 0, "exam": "",
            "notes": "buy-and-hold of 0.01 lot over this study's spans (PREREG 7.7, 7.11): bought at the ask at the "
                     "span's first M1 open, sold at the bid at its last M1 close; per 0.01 lot",
            "sizing": "0.01 lot fixed", "tags": ""}


Scored = Tuple[str, str, str, float, Dict[str, object], str, str]   # window, start, end, cost, figures, file, note


def scored_rows(study_dir: Path, vids: Iterable[str], files: Sequence[Tuple[str, Optional[str]]] = SCORED_FILES,
                costs: Sequence[float] = PAGE_COSTS, log=print) -> Dict[str, List[Scored]]:
    """
    9.1's "its metrics on every window it was scored on", per gold and BTC row of ``vids``: the unit basis of every
    line of each results file in results_run.csv's layout (``tradeiq3.read_results``; ``SCORED_FILES``: run's, the
    exam's base rate, the forward re-scores') at ``costs``, the worst quarter from its quarters file when there is
    one, as (window, start, end, cost, figures, source file, row notes). A line the file holds without scores (the
    exam's 'not examinable' rows, ``examinable`` False or no net) is left out, and so is a line whose word is
    'void (look-ahead)' (its recheck of 7.5 item 2 failed; the base rate leaves it out of its shares, tradeiq3_exam's
    reading 10), their count logged; a file that does not exist is skipped (run's is required by the frozen inputs;
    the exam's is reported). The row notes: the window's (``WINDOW_NOTES``) and, where the file has a word, 'exam
    word: <word>'.
    """
    keep = set(vids)
    out: Dict[str, List[Scored]] = {}
    for name, qname in files:
        p = Path(study_dir) / name
        if not p.exists():
            if name == EXAM_RESULTS:
                log(f"  note: {name} does not exist: the study page shows no metrics of the exam's windows")
            continue
        res = D.read_results(study_dir, name)
        res = res[res.vid.isin(keep)]
        if "examinable" in res.columns:
            res = res[res.examinable.map(_truthy)]
        has_word = "word" in res.columns
        if has_word:
            void = res.word.map(_text) == SEL.VOID
            if void.any():
                log(f"  note: {name}: {int(void.sum())} lines with the word '{SEL.VOID}' (a recheck of 7.5 item 2 "
                    "failed) left out of the study page")
            res = res[~void]
        worst: Dict[Tuple[str, str, float], float] = {}
        qp = Path(study_dir) / qname if qname else None
        if qp is not None and qp.exists():
            qs = pd.read_csv(qp, float_precision="round_trip", dtype={"vid": str, "window": str})
            for c in costs:
                col = "pnl" + S.suffix(c)
                if col in qs.columns:
                    g = qs.groupby(["vid", "window"], sort=False)[col].min()
                    worst.update({(v, w, float(c)): float(x) for (v, w), x in g.items()})
        src = f"backtest_results/{SID}/{name}"
        for r in res.to_dict("records"):
            word = _text(r.get("word")) if has_word else ""
            note = "; ".join(x for x in (WINDOW_NOTES.get(str(r["window"]), ""), f"exam word: {word}" if word else "")
                             if x)
            for c in costs:
                sfx = S.suffix(c)
                if "net" + sfx not in r or not _finite(r["net" + sfx]):
                    continue
                share = _num(r.get("pos_q_share" + sfx))
                u = {"start_usd": 0.0, "final_usd": _num(r["net" + sfx]), "net_usd": _num(r["net" + sfx]),
                     "max_dd_usd": _num(r.get("max_dd" + sfx)), "p_dd": _num(r.get("profit_dd" + sfx)),
                     "trades": _num(r.get("trades" + sfx)), "win_rate_pct": _num(r.get("win_rate" + sfx)),
                     "profit_factor": _num(r.get("profit_factor" + sfx)), "sharpe_w": _num(r.get("sharpe_w" + sfx)),
                     "pos_quarters_pct": 100.0 * share if math.isfinite(share) else math.nan,
                     "worst_quarter_usd": worst.get((str(r["vid"]), str(r["window"]), float(c)), math.nan),
                     "wiped": 0}
                out.setdefault(str(r["vid"]), []).append((str(r["window"]), str(r["start"]), str(r["end"]), float(c),
                                                          u, src, note))
    return out


def page_tables(which: str, ctx: Frozen4, got: Collected, focus: Mapping[str, Focus], gate: bool,
                exam: Mapping[str, str] = None, words: Mapping[str, str] = None,
                scored: Optional[Mapping[str, Sequence[Scored]]] = None,
                void: Iterable[str] = ()) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, pd.DataFrame]]:
    """
    The contract's (series, metrics, curves) of one page (9.1): ``which`` 'main' (the focus rows, and buy-and-hold on
    the windows the page's benchmarks source does not have) or 'study' (every gold and BTC row with its run's and the
    exam's scores ``scored``, each with its row notes, and buy-and-hold on every window). Costs x1.0 and x1.5; curves
    of the account at x1.0; ``gate`` False (both exams not done) leaves out every window that starts before
    2021-01-01 (7.11). ``void``: the rows whose exam verdict is 'void (look-ahead)' (``read_verdicts``): each of their
    metrics rows opens its row notes with ``VOID_NOTE`` (7.5 item 2).
    """
    if which not in ("main", "study"):
        raise ValueError(f"{which}: 'main' or 'study'")
    exam, words, void = dict(exam or {}), dict(words or {}), set(void)
    ident = _ident(ctx, focus)
    q = ctx.qual.set_index("vid")
    info = {v.id: str(v.info) for _k, v in ctx.pairs}
    m = got.metrics
    by_vid = {vid: g for vid, g in m.groupby("vid", sort=False)} if len(m) else {}
    series, metrics = [], []
    curves: Dict[str, List[pd.DataFrame]] = {}
    seen = set()

    def add(sid, key, start, end, cost, basis, fig, sample, src=SOURCE_FILE, note=""):
        k = (sid, key, float(cost), basis)
        if k in seen or float(cost) not in PAGE_COSTS or (pre_2021(start) and not gate):
            return False
        seen.add(k)
        metrics.append(contract_metric(sid, key, start, end, cost, basis, fig, sample, src, note))
        return True

    for vid in [v for v in ctx.grid.vid if v.split("|", 1)[0] in SYMBOLS]:
        if which == "main" and vid not in focus:
            continue
        sid = f"{SID}:{vid}"
        n0 = len(metrics)
        g = by_vid.get(vid)
        for r in (g.itertuples(index=False) if g is not None else []):
            key, sample = page_key(r.window), SAMPLE_OF.get(r.window, "")
            note = r.note if isinstance(r.note, str) else ""
            if r.window == "e1" and (r.start, r.end) == COMMON["new"]:
                note = "; ".join(x for x in (note, "the same span as new") if x)
            if add(sid, key, r.start, r.end, r.cost, "account", r.account, sample, note=note):
                add(sid, key, r.start, r.end, r.cost, "unit", r.unit, sample, note=note)
                mk = got.marks.get(r.window, {}).get(vid)
                if float(r.cost) == 1.0 and mk is not None:
                    curves.setdefault(key, []).append(mk.assign(series_id=sid)[list(CURVE_COLS)])
        if which == "study":
            for w, a, z, cost, fig, src, note in (scored or {}).get(vid, ()):
                add(sid, page_key(w), a, z, cost, "unit", fig, SAMPLE_OF.get(w, ""), src, note)
        if vid in void:
            for row in metrics[n0:]:
                row["row_notes"] = "; ".join(x for x in (VOID_NOTE, row["row_notes"]) if x)
        if len(metrics) > n0:
            series.append(_series_row(vid, ident[vid], q.loc[vid] if vid in q.index else None, focus.get(vid),
                                      exam.get(vid, ""), words.get(vid, ""), info.get(vid, "")))
    b = bh_table(got)
    for s in SYMBOLS:
        sid = f"{SID}:{s}|buy-and-hold"
        n0 = len(metrics)
        for r in b[b.symbol == s].itertuples(index=False):
            if which == "main" and page_key(r.window) in COMMON:
                continue
            fig = {"start_usd": 0.0, "final_usd": r.bh_net, "net_usd": r.bh_net, "max_dd_usd": r.bh_max_dd,
                   "p_dd": r.bh_profit_dd, "trades": 1, "wiped": 0}
            add(sid, page_key(r.window), r.start, r.end, r.cost, "unit", fig, SAMPLE_OF.get(r.window, ""),
                note=WINDOW_NOTES.get(r.window, ""))
        if len(metrics) > n0:
            series.append(_bh_series(s))
    se = pd.DataFrame(series, columns=list(SERIES_COLS))
    me = pd.DataFrame(metrics, columns=list(METRIC_COLS))
    cv = {k: pd.concat(v, ignore_index=True) for k, v in curves.items()}
    return se, me, cv


def _sorted_metrics(me: pd.DataFrame) -> pd.DataFrame:
    """compare_page.write_source's order: series, the common windows first, window, basis, cost."""
    if not len(me):
        return me
    order = {w: i for i, w in enumerate(COMMON_ORDER)}
    return me.assign(_w=me.window.map(lambda w: order.get(w, 99)), _c=me.cost.map(float)).sort_values(
        ["series_id", "_w", "window", "basis", "_c"], kind="stable").drop(columns=["_w", "_c"])


def _write_files(folder: Path, se: pd.DataFrame, me: pd.DataFrame, cv: Mapping[str, pd.DataFrame]) -> None:
    se.to_csv(folder / f"{SID}__series.csv", index=False)
    _sorted_metrics(me).to_csv(folder / f"{SID}__metrics.csv", index=False)
    for key, df in cv.items():
        df = df[list(CURVE_COLS)].copy()
        df["equity_usd"] = df["equity_usd"].astype(float).round(2)
        df = df.sort_values(["series_id", "date"], kind="stable")
        df.to_csv(folder / f"{SID}__curves_{curve_name(key)}.csv.gz", index=False,
                  compression={"method": "gzip", "mtime": 0})


def _page_cli(args: Sequence[str], timeout: int) -> subprocess.CompletedProcess:
    """The comparison page's own command line (``python -m backtesting.research.compare_page``), from the repository's
    root: it reads CSV files only (check) or writes a page (build)."""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(REPO_ROOT)] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
    return subprocess.run([sys.executable, "-B", "-m", PAGE_MODULE, *map(str, args)], cwd=str(REPO_ROOT), env=env,
                          capture_output=True, text=True, timeout=timeout)


_HEAD = re.compile(r"^(\d+) errors, (\d+) warnings$")


def page_check(data_dir: Path, timeout: int = 900) -> Dict[str, List[str]]:
    """``compare_page.validate`` on a data folder (every source in it), through the page's ``check`` command:
    {"errors": [...], "warnings": [...]}. Raises ``ExportError`` when the command did not run."""
    p = _page_cli(["check", "--data", str(data_dir)], timeout)
    lines = p.stdout.splitlines()
    heads = [_HEAD.match(x.strip()) for x in lines]
    heads = [h for h in heads if h]
    if p.returncode not in (0, 1) or not heads:
        raise ExportError(f"compare_page check did not run (exit {p.returncode}): {(p.stderr or p.stdout)[-1500:]}")
    errors = [x[len("  ERROR "):] for x in lines if x.startswith("  ERROR ")]
    warnings = [x[len("  warning "):] for x in lines if x.startswith("  warning ")]
    if int(heads[-1].group(1)) != len(errors) or (p.returncode == 1) != bool(errors):
        raise ExportError(f"compare_page check: its output does not read as its errors: {p.stdout[-1500:]}")
    return {"errors": errors, "warnings": warnings}


# compare_page.build's log line: "wrote <page>: <mb> MB (... curves; non-featured curves every <N> days, <K> left out;
# tries [...]); <n> warnings": N the days between the points of a non-featured series' curve, K the curves left out
_BUILD_LINE = re.compile(r"curves every (\d+) days, (\d+) left out")


def build_thinning(text: str) -> Tuple[Optional[int], Optional[int]]:
    """(N, K) of compare_page's build log (``_BUILD_LINE``: the non-featured curves every N days, K curves left out),
    from the first line of ``text`` that says so; (None, None) when none does."""
    m = _BUILD_LINE.search(text or "")
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def page_budget(data_dir: Path, others: Optional[Path] = None, timeout: int = 3600,
                every_curve: bool = False) -> Dict[str, object]:
    """
    9.1's budget: the page compare_page's ``build`` writes from this source's files in ``data_dir`` and, ``others``,
    every other source's files of that folder (the main page), built in a temporary folder: {"mb", "fits",
    "message", "step", "dropped"}. The build thins the non-featured series' curves (every ``step`` days) and then
    leaves out curves of non-featured series (``dropped``) until the page fits, and fails when it still does not
    (``build_thinning`` reads both from its log; None when the log does not say). ``fits``: the build succeeded and the
    page is at most ``BUDGET_MB``, and, ``every_curve`` (the study page, which "shows every row's curve", 7.11 and
    9.1), no curve was left out.
    """
    tmp = Path(tempfile.mkdtemp(prefix=f"{SID}_budget_"))
    try:
        d = tmp / "data"
        d.mkdir()
        if others is not None and Path(others).exists():
            for f in Path(others).iterdir():
                if f.is_file() and not f.name.startswith(f"{SID}__"):
                    shutil.copy2(f, d / f.name)
        for f in Path(data_dir).glob(f"{SID}__*"):
            shutil.copy2(f, d / f.name)
        p = _page_cli(["build", "--data", str(d)], timeout)
        page = tmp / "index.html"
        if p.returncode != 0 or not page.exists():
            return {"mb": math.nan, "fits": False, "message": (p.stderr or p.stdout)[-1500:], "step": None,
                    "dropped": None}
        mb = page.stat().st_size / 1e6
        lines = p.stdout.strip().splitlines() or [""]
        line = next((x for x in lines if _BUILD_LINE.search(x)), lines[0])
        step, dropped = build_thinning(line)
        fits = mb <= BUDGET_MB and (not every_curve or dropped == 0)
        return {"mb": mb, "fits": fits, "message": line, "step": step, "dropped": dropped}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def stage_contract(target: Path, se: pd.DataFrame, me: pd.DataFrame, cv: Mapping[str, pd.DataFrame],
                   budget: bool = False, others: Optional[Path] = None,
                   every_curve: bool = False) -> Tuple[Path, Dict[str, object]]:
    """
    One page's files of this source (9.1), written into a temporary folder inside ``target`` and checked there with
    compare_page.validate (``page_check``) and, ``budget``, by compare_page's build (``page_budget``, with the other
    sources' files of ``others``; ``every_curve``: no curve may be left out). Returns (the folder, the report), for
    ``commit_contract``; raises ``ExportError`` (the folder removed, ``target`` untouched) on any error.
    """
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    tmp = target / f".{SID}.tmp{os.getpid()}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    try:
        _write_files(tmp, se, me, cv)
        rep = page_check(tmp)
        if rep["errors"]:
            raise ExportError(f"{target}: the export breaks compare_page's contract (nothing replaced):\n  "
                              + "\n  ".join(rep["errors"][:20]))
        size = page_budget(tmp, others, every_curve=every_curve) if budget else None
        if size is not None and not size["fits"]:
            if not math.isfinite(size["mb"]) or size["mb"] > BUDGET_MB:
                raise ExportError(f"{target}: the page would exceed its budget of {BUDGET_MB} MB (nothing replaced): "
                                  f"{size['mb']:.2f} MB; {size['message']}")
            left = ("its log does not say how many curves it left out" if size["dropped"] is None
                    else f"it left out {size['dropped']} curves")
            raise ExportError(f"{target}: compare_page's build fits the page within its budget of {BUDGET_MB} MB "
                              f"only by leaving curves out ({left}), and this page shows every row's curve (PREREG "
                              f"7.11, 9.1; nothing replaced): {size['message']}")
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return tmp, {"warnings": rep["warnings"], "budget": size, "series": len(se), "metrics": len(me),
                 "curves": len(cv)}


def commit_contract(target: Path, tmp: Path, report: Mapping[str, object], log=print) -> Dict[str, object]:
    """``stage_contract``'s checked files moved into ``target`` in place of this source's old ones (the folder never
    holds half an export); compare_page's warnings logged."""
    target = Path(target)
    try:
        for old in target.glob(f"{SID}__*"):
            old.unlink()
        for new in sorted(Path(tmp).iterdir()):
            os.replace(new, target / new.name)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for w in report["warnings"]:
        log(f"  warning {w}")
    return dict(report)


def write_contract(target: Path, se: pd.DataFrame, me: pd.DataFrame, cv: Mapping[str, pd.DataFrame],
                   budget: bool = False, others: Optional[Path] = None, log=print,
                   every_curve: bool = False) -> Dict[str, object]:
    """
    One page's files of this source (9.1): written into a temporary folder inside ``target``, checked there with
    compare_page.validate (``page_check``) and, ``budget``, by compare_page's build (``page_budget``, with the other
    sources' files of ``others``; ``every_curve``, the study page: refused when the build leaves out a curve); only
    then are this source's old files in ``target`` removed and the new ones moved in, so that the folder never holds
    half an export (``stage_contract``, ``commit_contract``). Raises ``ExportError`` (nothing replaced) on any error.
    """
    tmp, report = stage_contract(target, se, me, cv, budget, others, every_curve)
    return commit_contract(target, tmp, report, log)


# ───────────────────────────── the commands ─────────────────────────────

def _targets(study_dir: Path, compare_dir: Optional[Path], page_dir: Optional[Path]) -> Tuple[Path, Path]:
    """The two pages' folders: the comparison page's data folder and the study page's (``<study>/page_data``). On a
    folder other than the study's own, the comparison page's folder must be given, and never the real one."""
    real = D._is_real(study_dir)
    if compare_dir is None:
        if not real:
            raise D.StudyFolderError(f"{study_dir} is not the study folder: give the comparison page's folder "
                                     "(compare_dir), which must not be backtest_results/compare/data")
        compare_dir = COMPARE_DATA
    elif not real and _same_dir(compare_dir, COMPARE_DATA):
        raise D.StudyFolderError(f"{compare_dir}: the comparison page's own folder takes the study folder's export "
                                 "only")
    page_dir = Path(study_dir) / PAGE_DATA if page_dir is None else Path(page_dir)
    if not real and _same_dir(page_dir, D.REAL_STUDY_DIR / PAGE_DATA):
        raise D.StudyFolderError(f"{page_dir}: the study page's own folder takes the study folder's export only")
    if _same_dir(page_dir, compare_dir):
        raise D.StudyFolderError(f"{page_dir}: the study page and the main page need folders of their own (their files "
                                 "have the same names)")
    return Path(compare_dir), page_dir


def _plan(ctx: Frozen4, exams: bool) -> Tuple[Dict[str, Focus], Dict[str, List[Span]]]:
    focus = focus_of(ctx.qual, ctx.roles)
    return focus, account_plan(ctx.grid, focus, ctx.rows, ctx.runs, exams, data_end=ctx.data_end)


def export(study_dir: Optional[Path] = None, compare_dir: Optional[Path] = None, page_dir: Optional[Path] = None,
           modules: Optional[Mapping[str, object]] = None, counts=None, allow_code_change: bool = False,
           budget: bool = False, log=print, _ctx: Optional[Frozen4] = None, _got=None) -> Dict[str, object]:
    """
    PREREG 7.11 and 9.1: the comparison page's files of this source from the accounts' parts (they must be complete
    for this code and data): the main page (``compare_dir``) the focus rows, the study page (``page_dir``) every
    gold and BTC row with its run's and exam's scores; the pre-2021 gate (``exams_done``); a void champion's rows
    noted (``read_verdicts``). Both pages are checked by compare_page.validate (and, ``budget``, compare_page's build:
    the study page with every curve kept, the main page's left-out curves reported) before either replaces this
    source's old files; a refusal of either replaces nothing. Loads nothing.
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    modules = D.find_modules() if modules is None else dict(modules)
    D._refuse_test_options(study_dir, "export", modules, counts)
    compare_dir, page_dir = _targets(study_dir, compare_dir, page_dir)
    ctx = _ctx or frozen_context(study_dir, modules, counts, allow_code_change, "export", log)
    gate = exams_done()
    focus, plan = _plan(ctx, gate)
    got = _got or collect(ctx, plan, focus)
    exam, words = read_exam_words(study_dir, log)
    void = sorted(v for v, x in read_verdicts(study_dir).items() if x == SEL.VOID)
    if not gate:
        log("note: both studies' exams have not run (this study's EXAM.md, round 2's exam_verdict.csv): no window "
            "that starts before 2021-01-01 is exported (PREREG 7.11)")
    main_t = page_tables("main", ctx, got, focus, gate, exam, words, void=void)
    vids = [v for v in ctx.grid.vid if v.split("|", 1)[0] in SYMBOLS]
    study_t = page_tables("study", ctx, got, focus, gate, exam, words, scored_rows(study_dir, vids, log=log),
                          void=void)
    staged = []
    try:
        staged.append((page_dir, *stage_contract(page_dir, *study_t, budget=budget, others=None, every_curve=True)))
        staged.append((compare_dir, *stage_contract(compare_dir, *main_t, budget=budget, others=compare_dir,
                                                    every_curve=False)))
    except BaseException:
        for _target, tmp, _rep in staged:
            shutil.rmtree(tmp, ignore_errors=True)
        raise
    reps = []
    try:
        for target, tmp, rep in staged:
            reps.append(commit_contract(target, tmp, rep, log))
    finally:
        for _target, tmp, _rep in staged:
            shutil.rmtree(tmp, ignore_errors=True)
    study_rep, main_rep = reps
    b = main_rep["budget"]
    if b is not None and b["dropped"] != 0:
        left = "an unknown number of" if b["dropped"] is None else str(b["dropped"])
        log(f"WARNING: compare_page's build of the main page left out {left} curves of non-featured series (its "
            f"own thinning; the others every {b['step']} days): this study's focus rows keep theirs once "
            "compare_page features the series tagged 'family best'")
    out = {"gate": gate, "main": main_rep, "study": study_rep}
    log(f"export: main page {out['main']['series']} series, {out['main']['metrics']} metrics rows -> {compare_dir}; "
        f"study page {out['study']['series']} series, {out['study']['metrics']} metrics rows -> {page_dir}")
    return out


def accounts(study_dir: Optional[Path] = None, compare_dir: Optional[Path] = None, page_dir: Optional[Path] = None,
             modules: Optional[Mapping[str, object]] = None, counts=None, workers: int = 2, loader=None,
             allow_code_change: bool = False, export_pages: bool = True, budget: bool = False,
             log=print) -> Dict[str, object]:
    """
    PREREG 4.7 and 7.11: after both freezes and this study's exam, with FINALISTS.md's inputs, code and versions
    (``frozen_context``) and the data run's record holds (7.5 item 3: ``tradeiq3.data_check``, gold and BTC loaded
    again to 2026-11-13 by ``loader``, a difference refused unless ``allow_code_change``), every row's accounts of the
    plan (``account_plan``) through the shim, resumable (the driver's parts and fork pool, one symbol at a time, at
    most 2 workers; markets by ``loader``, default load3 to the data end; through ``heavy.sh``, 3.6); then
    accounts.csv, accounts_curves.csv.gz, accounts_beside.csv and accounts_info.csv in the study folder, and
    (``export_pages``) the pages' files (``export``).
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    modules = D.find_modules() if modules is None else dict(modules)
    D._refuse_test_options(study_dir, "accounts", modules, counts, loader)
    compare_dir, page_dir = _targets(study_dir, compare_dir, page_dir)
    workers = D.check_workers(workers)
    ctx = frozen_context(study_dir, modules, counts, allow_code_change, "accounts", log)
    moved = D.data_check(study_dir, symbols=SYMBOLS, loader=loader, log=log)
    if moved and not allow_code_change:
        raise AccountsError(f"accounts: the data served to 2026-11-13 differ from run_info.csv ({'; '.join(moved)}): "
                            "the accounts read the data the selection was made on. Restore them, or pass "
                            "--allow-code-change (recorded in accounts_info.csv; PREREG 7.5 item 3)")
    if moved:
        log(f"WARNING: accounts on data other than run_info.csv's ({'; '.join(moved)}), as allowed")
    ctx.data_changed = list(moved)
    gate = exams_done()
    focus, plan = _plan(ctx, gate)
    pairs = [(k, v) for k, v in ctx.pairs if v.id in plan and plan[v.id]]
    plan = {v.id: plan[v.id] for _k, v in pairs}
    t0 = time.time()
    stats = D.run_job(study_dir, ACC_JOB, pairs, modules, stamp_maker(plan, focus, ctx.own_blob), _compute, None,
                      lambda s: (), workers=workers, loader=loader, log=log, snap=ctx.snap)
    ctx.snap.check(" (before the accounts were written)")
    got = collect(ctx, plan, focus)
    D.write_csv(accounts_table(ctx, got, focus), study_dir / ACCOUNTS_FILE)
    D.write_csv(curves_table(got), study_dir / CURVES_FILE)
    D.write_csv(beside_table(got, compare_dir), study_dir / BESIDE_FILE)
    D.write_csv(info_table(ctx, got, plan, focus, gate), study_dir / INFO_FILE)
    log(f"accounts: {stats['computed']} rows computed, {stats['skipped']} complete, {len(focus)} focus rows "
        f"({time.time() - t0:.0f} s) -> {study_dir / ACCOUNTS_FILE}")
    out: Dict[str, object] = {**stats, "rows": len(plan), "focus": sorted(focus), "gate": gate}
    if export_pages:
        out["export"] = export(study_dir, compare_dir, page_dir, modules, counts, allow_code_change, budget, log,
                               _ctx=ctx, _got=got)
    return out


ERRORS = (D.GridError, D.StudyFolderError, D.DataOrderError, D.CodeChangedError, D.RunError, FileExistsError,
          M.HoldOutError, D2.FrozenInputsError, SEL.SelectError, AccountsError, ExportError, ExamOrderError)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """``accounts`` and ``export`` (the driver is to hand them here with the command's name first)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog="python -B -m backtesting.research.tradeiq3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = {"accounts": sub.add_parser("accounts", help="PREREG 4.7, 7.11: the accounts (after both freezes and the "
                                                     "exam), then the pages' files (9.1); loads gold and BTC, so run "
                                                     "it through heavy.sh (3.6)"),
         "export": sub.add_parser("export", help="PREREG 7.11, 9.1: the comparison page's and the study page's files "
                                                 "from the accounts' parts")}
    for c in p.values():
        c.add_argument("--study-dir", type=Path, default=None, help="default backtest_results/tradeiq_supertrend")
        c.add_argument("--compare-dir", type=Path, default=None, help="default backtest_results/compare/data")
        c.add_argument("--page-dir", type=Path, default=None, help="default <study>/page_data")
        c.add_argument("--rules", default=None, help="a module (or .py) whose MODULES replaces the rule modules "
                                                     "(tests only)")
        c.add_argument("--allow-code-change", action="store_true",
                       help="compute with result code, versions, inputs or data other than FINALISTS.md's and "
                            "run_info.csv's (recorded in accounts_info.csv; PREREG 7.5 item 3)")
        c.add_argument("--no-budget", action="store_true",
                       help="skip building each page in a temporary folder (by default a page above the page's "
                            "budget of 11.6 MB, or a study page that fits only by leaving curves out, is refused, "
                            "PREREG 7.11, 9.1)")
    p["accounts"].add_argument("--workers", type=int, choices=range(1, D.MAX_WORKERS + 1), default=2)
    p["accounts"].add_argument("--no-export", action="store_true", help="the study folder's files only")
    a = ap.parse_args(argv)
    if a.rules and (a.study_dir is None or D._is_real(a.study_dir)):
        print(f"StudyFolderError: --rules is for tests: give --study-dir, a folder other than {D.REAL_STUDY_DIR}",
              file=sys.stderr)
        return 2
    try:
        modules, counts, loader, _holes = D.load_rules(a.rules) if a.rules else (D.find_modules(), None, None, None)
        if a.cmd == "accounts":
            accounts(a.study_dir, a.compare_dir, a.page_dir, modules, counts, workers=a.workers, loader=loader,
                     allow_code_change=a.allow_code_change, export_pages=not a.no_export, budget=not a.no_budget)
        else:
            export(a.study_dir, a.compare_dir, a.page_dir, modules, counts, allow_code_change=a.allow_code_change,
                   budget=not a.no_budget)
    except ERRORS as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
