"""
TradeIQ video 3 (the Supertrend family) on gold and BTC (study 4): ``report``, the tables of RESULTS.md (PREREG 9.1).

    python -B -m backtesting.research.tradeiq3_report report [--study-dir DIR] [--compare-dir DIR]

The driver (``tradeiq3.py``) is to hand ``report`` to ``main`` here with the command's name first, as it hands
``select`` and ``freeze`` to ``tradeiq3_select.main``. The plan is ``backtest_results/tradeiq_supertrend/PREREG.md``
(frozen; its sha256 is in ``PREREG.md.sha256``), read with ``DEVIATIONS.md``. This module loads no market and scores
nothing. It reads the result files of the other modules and writes ``RESULTS_TABLES.md`` and the CSV files behind it.
The words it prints are the plan's words (7.6, 7.7, 7.12, 8.1) as the other modules wrote them, and every threshold it
applies itself is the plan's. Where it recomputes a word another module wrote (7.6's from exam.csv's numbers, 7.12's
from comparisons_words.csv's counts and its own pairing, 8.1's from claims.csv's parts, 7.10's from transfer.csv), it is
a check: a difference is listed in the tables, which print the other module's word.

What PREREG 9.1 asks RESULTS.md to cover, and where it is here
--------------------------------------------------------------
* the counts (6.12, 7.2-7.4): ``counts_table`` (rows by status against 6.12's table, the qualification funnel, the
  duplicates beside the rows, DEVIATIONS.md entry 5), from run's and select's files;
* each script against Supertrend, the filters against F0, E200 against F1, the controls, volume on breakouts, the
  exits, the two-trend-line test, our combinations against the scripts alone and long only, all with the words of
  7.12: ``tradeiq3_secondary``'s comparisons_words.csv, and the report's own re-derivation of the pairs and their
  wins from run's files (``pair_rows``, ``pairs_table``) as a check against its comparisons.csv;
* the champions and finalists with their exam verdicts and labels (7.4, 7.6): ``tradeiq3_exam``'s exam.csv (and its
  forward re-scores, rescore_<w>.csv), with the exam's own labels (3.5's weaker merge check among e0's, checked
  here), 11 item 9's note beside the words (``notes_of``), the window's length (7.6) and 7.6's demo sentence beside a
  finalist's adverse forward word; 3.7's sentence on the required windows the data rule leaves not examinable (data),
  from DATA.md part 2's data_status.csv (``required_waived``), with a check of the exam's verdicts against it
  (``waived_of``, ``waiver_checks``); each family's best row (7.11): ``family_best``;
* buy-and-hold beside every verdict (net, max drawdown, P/DD and the exposure-matched net) and the base rate (7.7):
  exam.csv's buy-and-hold columns, its base_rate.csv; the reading of the passes against the null rate (7.8), void
  champions left out (7.5 item 2): ``null_rate``;
* the claims' verdicts (8.1): ``tradeiq3_claims``' claims_words.csv, with 4.3's sentence on financing for claims 7 and
  37; the transfer check (7.10): ``tradeiq3_secondary``'s transfer_verdicts.csv and transfer.csv (``transfer_table``),
  and its placebo.csv, with its notes of a void champion (``placebo_checks``: its matches of run's and the exam's R14);
* multiple testing with the cumulative count (7.9): ``tradeiq3_secondary``'s multiple_testing.csv and
  cumulative_count.csv, the one computation of 7.9 (its ``multiple-testing``). The report computes none of it (no
  SPA, Reality Check, E[max] or deflated Sharpe): it prints the files and checks them against 7.9's settings and the
  study's own files (``mt_checks``, ``cumulative_checks``);
* the comparison with studies 1-3, round 2 and the bots (7.11), from the comparison page's committed data
  (``backtest_results/compare/data/``, contract v2; ``tradeiq3_accounts`` exports this study's rows there) and round
  2's folder: ``compare_table``;
* the caveats (power, 7.8; the soft leaks and unclean windows, 3.2 and 11): ``CAVEATS``, the plan's own sentences.

The files it reads (the study folder; one that does not exist leaves its section "not computed yet")
---------------------------------------------------------------------------------------------------
* run (``tradeiq3.py``): grid.csv and results_run.csv (required), buy_and_hold.csv, run_info.csv.
* select and freeze (``tradeiq3_select.py``): qualification.csv (required); FINALISTS.md (its roles and its sha256
  lines of the selection's inputs, checked here, DATA.md's files aside: 2.4 rewrites them after both freezes).
* ``tradeiq3_secondary.py``: comparisons.csv, comparisons_words.csv, comparisons_unmatched.csv (7.12; d, v and dv,
  and after both freezes e1 and e2), multiple_testing.csv and cumulative_count.csv (7.9), and after both freezes
  placebo.csv, transfer.csv and transfer_verdicts.csv (7.10).
* ``tradeiq3_exam.py`` (after both freezes): exam.csv (the champions and their matched rows per window: word, verdict,
  labels, legs, buy-and-hold, gross of spread, without hole and flagged trades), base_rate.csv, rescore_fwd-1.csv and
  rescore_fwd-2.csv (exam.csv's layout). Its every-row results, results_exam.csv (every exam window) and
  results_<w>.csv (one window each: e1, e2, e0, fwd, and fwd-1 and fwd-2 at their re-scores; its ``window_file``),
  are files of the sealed windows that the guard names; the report does not read them (the champions' lines are
  exam.csv's, the base rate base_rate.csv's, 7.12's e1 and e2 counts comparisons*.csv's).
* ``tradeiq3_data.py`` (DATA.md part 2, after both freezes): data_status.csv's ``required_waived`` (3.7).
* ``tradeiq3_claims.py`` (after both freezes): claims_words.csv (each claim's word per market, window and trade set),
  claims.csv and claims_e1.csv (the parts on cw and on e1).
* the comparison page's data: ``<compare>/<source>__series.csv`` and ``__metrics.csv`` of this study
  (``tradeiq_supertrend``), studies 1-3, round 2 (``bot_filters_trend``), FINAL10 and the benchmarks; round 2's
  folder for its freeze.

What it writes (the study folder)
---------------------------------
``RESULTS_TABLES.md`` and report_counts.csv, report_exam.csv, report_family_best.csv, report_null_rate.csv,
report_transfer.csv, report_compare.csv and report_checks.csv (every check and its result).

The guard (PREREG 3.3, 3.4, 3.6)
--------------------------------
Before both freezes (``tradeiq3_market.both_frozen``, which reads its STUDY_DIR and ROUND2_DIR, and this folder's own
FINALISTS.md frozen) nothing about bars outside ``dv`` is read or printed: the report reads run's windows and the files
computed on them only, shows the comparison page's 5y and 1y windows only, names no window the data rule waives (3.4:
only DATA.md prints the data rule's decisions then), and refuses (``tradeiq3_market.SealedError``) when a file of a
sealed window (``SEALED_FILES``, the exam's every-row results among them; comparisons.csv or comparisons_words.csv
with e1 or e2 counts; this study's own page export with a window outside the open span) exists before both freezes.

How the plan is read where it is silent: ``READINGS`` below (to be logged in DEVIATIONS.md before the result they could
move).
"""

from __future__ import annotations

import argparse
import hashlib
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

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
    "REPORT_MD", "READINGS", "CAVEATS", "SEALED_FILES", "ReportError", "Inputs", "read_inputs", "read_qualification",
    "read_text", "sealed_present", "counts_table", "pair_rows", "pairs_table", "words_of", "comparisons_checks",
    "exam_legs", "exam_word", "notes_of", "champions_exam", "waived_of", "waiver_checks", "family_best", "null_rate",
    "claim_word", "claims_checks", "transfer_table", "transfer_checks", "placebo_checks", "mt_checks",
    "cumulative_checks", "compare_table", "results_tables_md", "report", "main",
]

GOLD, BTC = S.GOLD, S.BTC
SYMBOLS = S.SYMBOLS                                    # 1.4 question 3: the eligible markets
CLAIM_SYMBOLS = S.CLAIM_SYMBOLS                        # 6.11
GRID_SYMBOLS = SYMBOLS + CLAIM_SYMBOLS
FAMILIES = C.FAMILIES                                  # 7.1
SCRIPT_FAMILIES = tuple(f for f in FAMILIES if f != C.COMBO)
NAME = {**D.NAME, "XAGUSDm": "Silver (XAGUSDm)", "AUDUSDm": "AUDUSD (AUDUSDm)", "NZDUSDm": "NZDUSD (NZDUSDm)",
        "USDCADm": "USDCAD (USDCADm)", "USDCHFm": "USDCHF (USDCHFm)", "US30m": "Dow (US30m)", "both": "both symbols"}

REPORT_MD = "RESULTS_TABLES.md"
OUT_FILES = {"counts": "report_counts.csv", "exam": "report_exam.csv", "family_best": "report_family_best.csv",
             "null_rate": "report_null_rate.csv", "transfer": "report_transfer.csv",
             "compare": "report_compare.csv", "checks": "report_checks.csv"}

# the windows (3.1)
WORD_WINDOWS = ("d", "v")                              # 7.12: the words read d and v
PAIR_WINDOWS = ("d", "v", "dv")                        # the report's re-derivation of the pairs (run's windows)
EXAM_WINDOWS = ("e1", "e2", "e0", "fwd", "fwd-1", "fwd-2")
DEMO_WINDOWS = tuple(S.RESCORE_WINDOWS)                # 7.6: the forward windows and the demo (fwd-1, fwd-2)
REQUIRED = {s: tuple(DATA.REQUIRED[s]) for s in SYMBOLS}   # 7.6: the windows a symbol must pass (gold e1, e2; BTC e1)

# the other modules' files, as they write them
COMPARISONS, COMPARISONS_WORDS, COMPARISONS_UNMATCHED = ("comparisons.csv", "comparisons_words.csv",
                                                         "comparisons_unmatched.csv")       # tradeiq3_secondary
MT_FILE, CUMULATIVE_FILE = "multiple_testing.csv", "cumulative_count.csv"                 # tradeiq3_secondary
PLACEBO_FILE, TRANSFER_FILE, TRANSFER_VERDICTS = "placebo.csv", "transfer.csv", "transfer_verdicts.csv"
EXAM_CSV, BASE_RATE, EXAM_RESULTS = "exam.csv", "base_rate.csv", "results_exam.csv"        # tradeiq3_exam
EXAM_BH, EXAM_CHECKS = "exam_buy_and_hold.csv", "exam_checks.csv"                          # tradeiq3_exam
# tradeiq3_exam's every-row results of one exam or re-score window (its window_file), beside results_exam.csv (every
# exam window): files of the sealed windows that the guard names, and that the report does not read
EXAM_WINDOW_FILES = {w: f"results_{w}.csv" for w in EXAM_WINDOWS}
EVERY_ROW_FILES = (EXAM_RESULTS, *EXAM_WINDOW_FILES.values())
RESCORE_FILES = {w: f"rescore_{w}.csv" for w in S.RESCORE_WINDOWS}                        # tradeiq3_exam
CLAIMS_CSV, CLAIMS_E1_CSV, CLAIMS_WORDS = "claims.csv", "claims_e1.csv", "claims_words.csv"   # tradeiq3_claims
SEALED_FILES = (EXAM_CSV, BASE_RATE, *EVERY_ROW_FILES, *RESCORE_FILES.values(), EXAM_BH, EXAM_CHECKS, CLAIMS_CSV,
                CLAIMS_WORDS, CLAIMS_E1_CSV, PLACEBO_FILE, TRANSFER_FILE, TRANSFER_VERDICTS,
                "transfer_examinable.csv")
SEALED_READ = tuple(n for n in SEALED_FILES if n not in EVERY_ROW_FILES)   # read after both freezes
OPEN_FILES = (COMPARISONS, COMPARISONS_WORDS, COMPARISONS_UNMATCHED, MT_FILE, CUMULATIVE_FILE)
SEALED_PREFIXES = ("e1_", "e2_")                       # 7.12's information counts on e1 and e2 (after both freezes)
# DATA.md part 2 (tradeiq3_data): required_waived names the required windows the data rule leaves not examinable
# (data), waived for every row of the symbol (its reading 15); read after both freezes only (3.4)
DATA_STATUS = DATA.FILES["status"]

# 7.12's words (study 1's DEVIATIONS 30); for C1 "helps" reads "the EMA does better than the SMA" (7.12 renames that
# word only)
WORDS = ("helps", "does not help", "mixed")
C1_WORDS = ("the EMA does better than the SMA", "does not help", "mixed")

# 7.6: the exam's two legs at x1.0 and its words (as tradeiq3_exam writes them)
EXAM_MIN_PDD = 0.5                                     # the absolute leg: net > 0 and P/DD >= 0.5 (study 2's rule)
PASSES = "passes"
REL_ONLY = "beats Supertrend, but loses"
ABS_ONLY = "makes money, but no better than Supertrend"
FAILS = "fails"
EXAM_WORDS = (PASSES, REL_ONLY, ABS_ONLY, FAILS)
VOID = SEL.VOID                                        # 7.5 item 2: "void (look-ahead)"
PASS_VERDICTS = ("passes the exam", "passes the windows that remain")   # 7.6, 3.7 (as tradeiq3_exam writes them)
EXAM_PASS, EXAM_REMAIN = PASS_VERDICTS
EXAM_FAIL = "fails the exam"                           # 7.6 (tradeiq3_exam's)
EXAM_NONE = "no required window remains (not examinable (data))"   # 3.7: every required window waived (no pass)
ROLE_MATCHED = "matched row"                           # exam.csv: a matched Supertrend row that is no champion
CLEAN_TEST_AGAINST = "the only clean test went against it"   # 7.6: a finalist's adverse forward word
# 3.5 Part 2 ("that is said wherever e0 or T0 is reported"): the exam's own label of every e0 word
# (tradeiq3_exam.WEAK_MERGE, written by its labels_of); the report checks it is there and does not add it again
EXAM_WEAK_MERGE = "the weaker merge check (7 days)"
ADJACENT = "outcome-adjacent counts were seen before the freeze (11, item 9)"   # 11 item 9: SMB-X1, SMB-X3, PS
EDGE_OVER_BH = "evidence of an edge over holding the market"       # 7.7
NO_EDGE_OVER_BH = "the pass does not tell the two apart"           # 7.7

# 7.8: the null rate ("about one window in four; about one gold champion in twenty for both of gold's windows")
NULL_WINDOW = 0.25
NULL_GOLD_BOTH = 0.05

# 7.10: "generalises" on at least 4 of the 6 markets (4 of 5 where US30m cannot be examined)
TRANSFER_MIN = 4

# 7.9 as tradeiq3_secondary writes it (multiple_testing.csv, cumulative_count.csv: the one computation of 7.9), the
# words and settings the report checks the files against; the test pins each to tradeiq3_secondary's
MT_SPA, MT_DSR = "SPA and Reality Check", "deflated Sharpe"           # multiple_testing.csv's two tests
MT_UNIVERSES = ("every row run on the symbol", "the selectable rows (information)")        # 7.9's two universes
MT_BENCHMARKS = ("flat", "the matched Supertrend row (information)")                       # 7.9's two benchmarks
MT_SETTINGS = (("B", 5000), ("block", 8.0), ("seed", 20261128))      # 7.9: 5,000 resamples, a block of 8, the seed
MT_BEST = "the highest dv weekly Sharpe"               # 7.9: "the row with the highest dv weekly Sharpe"
MT_WINDOW = "dv"                                       # 7.9: "the weekly P/L of the dv runs at x1.0"
CUM_THIS, CUM_TOTAL, CUM_BOTH = "study 4 (this study)", "total (a lower bound)", "both"     # cumulative_count.csv
NOT_COUNTED = ("improve", "balke", "optimise", "sweeps", "levers", "robustness", "candidates")   # 7.9's list

# 8.1: the claims' words (as tradeiq3_claims writes them)
HOLDS, CONSISTENT, NOT_HOLD = "holds", "consistent (within noise)", "does not hold"
CANNOT, HOLDS_OR_CONSISTENT, IN_PART = ("cannot be tested here", "holds or is consistent (within noise)",
                                        "holds in part")
NOT_COMPUTED, NO_VERDICT = "not computed", "information (no verdict)"
CLAIM_WORDS = (HOLDS, HOLDS_OR_CONSISTENT, IN_PART, NOT_HOLD, CANNOT)
ALL_TRADES = "all trades"                              # claims_words.csv's main trade set
# 4.3's two sentences, word for word: printed under the claims' table, since claims 7 and 37 compare costs
COST_CLAIMS = ("7", "37")
COST_CLAIMS_NOTE = ("The video's costs include financing; ours are Exness spreads with no swap (1.4, question 4). "
                    "This is disclosed wherever a claim compares costs (8.2, claims 7 and 37).")

# 7.11: the comparison page
PAGE_WINDOWS = S.PAGE_WINDOWS                          # 8y, 5y, new, 1y
OPEN_PAGE_WINDOWS = ("5y", "1y")                       # inside [2021-01-01, 2026-11-13): shown before both freezes
OPEN_WINDOWS = ("d", "v", "dv", "cw", "cw-a", "cw-b", "5y", "1y")
SID = D.SID                                            # this study's source on the page (9.1)
COMPARE_DIR = REPO_ROOT / "backtest_results" / "compare" / "data"
ROUND2_SID = "bot_filters_trend"
# (source, roles shown, what): the comparison of 7.11 and 9.1
COMPARE_SOURCES = (
    (SID, ("finalist", "champion"), "study 4 (this study): its champions, finalists and each family's best row"),
    ("tradeiq_rsi", ("finalist",), "study 1 (TradeIQ video 1): its finalists"),
    ("tradeiq_2027", ("finalist",), "study 2 (TradeIQ video 2): its finalists"),
    ("bot_filters", ("finalist", "base"), "study 3 (entry filters on the bots' designs): its finalists and bases"),
    (ROUND2_SID, ("finalist", "base"), "round 2 (the Supertrend family as bot filters): its finalists and bases"),
    ("final10", ("design",), "the bots' designs (FINAL10)"),
    ("benchmarks", ("benchmark",), "buy-and-hold"),
)
BEST_ROW_NOTE = "best row of"                          # tradeiq3_accounts' notes of 7.11's family best rows
# the comparison page's contract v2 (compare_page.SERIES_COLS + SERIES_OPT, METRICS_COLS + METRICS_OPT; the test
# reads compare_page.py's own lists with ast and checks these copies: compare_page is closed to study 4 code)
SERIES_COLS = ("series_id", "source", "study", "symbol", "label", "kind", "family", "tf", "filter", "role", "eligible",
               "exam", "notes", "sizing", "tags")
METRICS_COLS = ("series_id", "window", "start", "end", "cost", "basis", "start_usd", "final_usd", "net_usd",
                "return_pct", "cagr_pct", "max_dd_usd", "max_dd_pct", "p_dd", "trades", "win_rate_pct",
                "profit_factor", "sharpe_w", "pos_quarters_pct", "worst_quarter_usd", "wiped", "dd_marks",
                "score_final10", "source_file", "sample", "derived", "row_notes")
COMPARE_METRICS = ("net_usd", "return_pct", "cagr_pct", "max_dd_pct", "p_dd", "trades", "profit_factor", "sharpe_w")

READINGS = (
    "the report prints the other modules' words (tradeiq3_exam's exam.csv and base_rate.csv, tradeiq3_claims' "
    "claims_words.csv, tradeiq3_secondary's comparisons_words.csv, transfer_verdicts.csv, placebo.csv, "
    "multiple_testing.csv and cumulative_count.csv); a word it recomputes is a check, and so are its checks of what "
    "they wrote (3.5's label on every e0 word; placebo.csv's matches of run's and the exam's R14; multiple_testing.csv "
    "and cumulative_count.csv against 7.9's settings and the study's own files; exam.csv's verdicts against "
    "data_status.csv's waived windows), each listed in report_checks.csv and named at the top of the tables when it "
    "differs",
    "7.12's check: the report pairs the rows itself (pair_rows: every row of PPST, RMI, PS, PMAX, SMB, VST and AT "
    "against the ST row of the same symbol, timeframe, side, filter, exit and stop, the row with rule ST or ST's one "
    "row with those tokens; the filters against F0; C1's three pairs; the controls RMI-R, AT-R, VS-H, SNP-X and SMB-CH "
    "against their main rule; XT2, XT3, XBE and XTL against X0; SNP-M and SMB-X1 against their script's F0 x X0 x S2 "
    "row; the two-trend-line rows against their script's F0, E200, ADX20 and D50 rows; the AG and HF200 rows against "
    "F0 and K, HF200 also against E200; XAT and XM2 against X0, FS and FR against F0; LO against LS) and wins them on "
    "d and v at x1.0 from results_run.csv; the pairs comparisons.csv has that it does not (and the reverse), and the "
    "pairs whose d or v wins differ, are listed",
    "7.12's word check: each line of comparisons_words.csv against 7.12's rule on its own d and v counts (more than "
    "half of the pairs won on net and on P/DD in d and in v: the first word; at most half on both in both: the second; "
    "else mixed); 7.12 renames only C1's first word ('helps' reads 'the EMA does better than the SMA'), so C1's other "
    "two words are held to 'does not help' and 'mixed' as the plan writes them, and another wording of them is listed "
    "as a difference",
    "the exam's words: exam.csv's (and rescore_<w>.csv's) for the champions, the finalists and the VST information "
    "champion; the check applies 7.6's legs to the line's own numbers (net > 0 and P/DD >= 0.5 at x1.0, a P/DD that "
    "does not exist failing; R14 per year >= matched_r14_per_year, a missing R14 per year read as 0; a row that is its "
    "own matched row by the absolute leg alone)",
    "beside the words: the exam's labels as exam.csv writes them (tradeiq3_exam.labels_of), on e0 among them 3.5 Part "
    "2's 'the weaker merge check (7 days)', which the report does not add again but checks is on every examinable e0 "
    "line (EXAM_WEAK_MERGE); 11 item 9's note on the lines of SMB-X1, SMB-X3 and of every row trading PS's signal "
    "(PS's rules, and COMBO rows with rule SNP); on every line the window's length (7.6, beside the words of e0 and "
    "fwd-1: exam.csv's years, the total of the window's runs) and buy-and-hold's net, max drawdown and P/DD (7.7); and "
    "7.6's demo sentence ('the only clean test went against it') beside the verdict of a finalist whose fwd-1 or fwd-2 "
    "word (rescore_<w>.csv, else exam.csv) is 'fails' or 'beats Supertrend, but loses' and whose verdict is a pass "
    "('passes the exam' or 'passes the windows that remain': the finalists a demo can be proposed for; which one is "
    "proposed is RESULTS.md's recommendation, not the tables')",
    "the champions before the exam: qualification.csv's would-be roles (tradeiq3_select.roles_of), FINALISTS.md's "
    "once it is frozen (they must be the same)",
    "the banner of moved inputs (7.5 item 3): FINALISTS.md's sha256 lines against the files now, DATA.md's files "
    "(tradeiq3_data.FILES: data_*.csv and holes.csv) left out, as tradeiq3_secondary.frozen_inputs_check and the "
    "exam's re-score leave them out: 2.4 runs part 1 again for tr after both freezes and before the transfer check, "
    "and parts 1 and 2 at each forward re-score, each run replacing the rows of the symbols it ran, so by the plan's "
    "own order of work (9.2 step 12: transfer before report) their sha256 moves; qualification.csv's is still compared "
    "and FINALISTS.md's roles must be its roles_of; whether the rewritten DATA.md files still give that selection is "
    "the exam's check at a re-score (tradeiq3_exam's reading 23)",
    "each family's best row (7.11): its champion; else the first in 7.4's order of its selectable rows that are no "
    "duplicate and not 'not ranked', marked 'not qualifying'; VST's among every VST information row examinable on "
    "every required window (COMBO's two VST-signal HF200 rows included), its VST information champion first "
    "(tradeiq3_accounts.family_best's reading)",
    "the null rate (7.8): per symbol and exam window, the champions with a word there in exam.csv (the VST information "
    "champion included, as 7.8 counts it: 'about nine BTC champions sit e1 (eight families and the VST information "
    "champion)'), their passes, and NULL_WINDOW = 1/4 of them expected with no edge; gold's e1 and e2 together "
    "against NULL_GOLD_BOTH = 1/20; the thin passes (exam.csv's thin column); beside them base_rate.csv's pass shares "
    "of the selectable qualifiers and the selectable non-qualifiers: where 7.7 and 7.8 say 'the qualifiers' against "
    "'the non-qualifying selectable rows', the exam's sets (tradeiq3_exam.base_rate_table), which hold both sides to "
    "the selectable rows; the re-scores (fwd-1, fwd-2) are not counted; a champion whose verdict is 'void "
    "(look-ahead)' is left out of the champions and their passes (7.5 item 2: its result is void; exam.csv keeps its "
    "words), as EXAM.md's null-rate lines and base_rate.csv's shares leave it out, and the void champions left out "
    "are counted beside (void_left_out; on gold's e1 and e2 together, those with a word on both)",
    "the claims' check: claims.csv's parts that count for the word (in_word) by 8.1's rule "
    "(tradeiq3_claims.claim_word: a part not computed makes the word 'not computed'; none counted, 'information (no "
    "verdict)') against claims_words.csv's word per claim, market, window and trade set",
    "the transfer check's check: per champion, the markets where transfer.csv's champion row has R above 0 at x1.0 "
    "and at x2.0, at least TRANSFER_MIN = 4 for 'generalises' (7.10), against transfer_verdicts.csv; each market's R "
    "without the trades that hold a flagged bar is shown at x1.0 and at x2.0 (7.10: 'Each market's verdict is also "
    "shown without the trades that hold a flagged bar'); a champion the exam made void (look-ahead) is transferred and "
    "its placebo drawn all the same by tradeiq3_secondary, which writes the note 'void (look-ahead)' on its lines "
    "(transfer.csv's champion lines, transfer_verdicts.csv, placebo.csv): the tables print that note beside its "
    "verdict, its markets and its placebo lines (7.5 item 2: its result is void)",
    "the placebo (7.10): placebo.csv's lines as tradeiq3_secondary writes them, with the word of a window the row is "
    "not examinable on, its note, and its matches_run and matches_exam (the real trades' total R14 against "
    "results_run.csv's on dv and the exam's on the exam windows); a line where either is written False is listed by "
    "a check (placebo_checks)",
    "the comparison (7.11, 9.1): the page's account rows at x1.0 on 8y, 5y, new and 1y (5y and 1y only before both "
    "freezes) of this study's finalists, champions and family best rows (tradeiq3_accounts' notes 'best row of'), "
    "studies 1-3's finalists (study 3's bases too), round 2's finalists and bases (bot_filters_trend), the bots' "
    "designs (FINAL10's role design) and buy-and-hold; a source not exported yet is named as such; round 2's state is "
    "read from its folder (frozen, validly abandoned, or not yet: tradeiq3_market.round2_frozen and abandoned)",
    "the order: the comparisons of 7.12 per kind in 9.1's order (each script against Supertrend, the filters against "
    "F0, E200 against F1, the controls, volume on breakouts, the exits and the scripts' own plans, the two-trend-line "
    "test, our combinations, long only), each kind per symbol, then per timeframe, then per script "
    "(comparisons_words.csv's levels); the claims per market and window on all trades, the claims that hold in part "
    "with their parts (claims_words.csv's detail), and the other trade sets as information",
    "the guard: before both freezes no file of a sealed window is read and the report refuses when one exists (the "
    "guard's own refusal, tradeiq3_market.require_both_frozen, and also when the folder read is not the guard's and "
    "its own FINALISTS.md is not frozen); the exam's every-row results (results_exam.csv, and results_<w>.csv per exam "
    "and re-score window, tradeiq3_exam.window_file) are among those files, and they are not read after both freezes "
    "either (nothing in the tables needs every row's exam results); comparisons.csv and comparisons_words.csv count as "
    "sealed when they hold e1 or e2 columns; the page's 8y and new windows are shown only after both freezes, and this "
    "study's export with them refuses the report before (7.11's gate exports them only after both studies' exams)",
    "7.9 is tradeiq3_secondary's alone (multiple_testing.csv, cumulative_count.csv: its multiple-testing): the report "
    "computes none of it (no SPA, Reality Check, E[max] or deflated Sharpe), prints the two files and checks them: per "
    "symbol, the SPA and Reality Check of both universes against both benchmarks once each, with 7.9's 5,000 "
    "resamples, mean block of 8 weeks and seed 20261128, and one number of weeks T; each line's rows and duplicates "
    "qualification.csv's (mt_once False, DEVIATIONS.md entry 5) and its N the universe's rows counted once (against "
    "Supertrend, the rows that are their own matched row left out: tradeiq3_secondary's reading); the deflated "
    "Sharpe's lines over every row run on the symbol: the first in grid order of the highest dv sr_w_raw among the "
    "rows counted once, and the finalists (FINALISTS.md's, else the would-be), each with results_run.csv's dv "
    "sr_w_raw, skew_w and kurt_w, the variance (ddof 1) of the sr_w_raw of the rows counted once and the null variance "
    "1 / (T - 1); the cumulative count's totals the sums of their counts (a total with a count missing not marked "
    "read), this study's count grid.csv's rows less qualification.csv's duplicates, the total of both symbols the two "
    "totals summed, 7.9's seven folders not counted listed, and each total's best row and T multiple_testing.csv's",
    "3.7's waived windows: after both freezes the report reads data_status.csv's required_waived (DATA.md part 2; "
    "tradeiq3_data's reading 15: a required window the data rule leaves not examinable (data) is waived for every row "
    "of the symbol) and says beside the champions which symbol's champions can at most 'pass the windows that remain' "
    "(3.7), and, where every required window of a symbol is waived, that none remains to be passed (the exam's 'no "
    "required window remains (not examinable (data))', no pass); a check holds exam.csv's verdicts to it (a symbol "
    "with a waived window: 'passes the windows that remain' or 'fails the exam', and with every one waived, 'no "
    "required window remains ...'; without one: 'passes the exam' or 'fails the exam'; a void champion aside), and "
    "lists a required_waived that differs between a symbol's rows or names a window the symbol need not pass; before "
    "both freezes the windows are not named (3.4: only DATA.md prints the data rule's decisions then)",
)

# The caveats: PREREG's own sentences, word for word ("[...]" marks a part left out: one that names a date before
# 2021, which is not printed before both freezes, or a figure the caveat does not need); the test checks each piece
# against PREREG.md and that none names a date before 2021. 9.1 asks for "the caveats (power, 7.8; the
# soft leaks and unclean windows, 11)": 7.8's power; the unclean windows (3.2; 11 items 1 and 2; 7.6's relative leg;
# 11 item 3); the soft leaks (11 items 11 and 12; 6.10's C7); then 3.5, 7.6's forward windows, 7.10, 7.9, 4.3, 6.7, 1.3
CAVEATS = (
    ("7.8", "The exam can catch a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R."),
    ("7.8", "A single pass is weak evidence. A pass rate of the qualifiers well above that of the non-qualifiers is "
            "the test this exam can make."),
    ("3.2", "The pre-2021 windows are not unseen by us. Other rules were scored there (studies 1-3, FINAL10, the "
            "ladder), the market path is known, and the classic Supertrend's H4 direction was scored there as FINAL10 "
            "hybrids and as the ladder's gate (11, item 1)."),
    ("11 item 1", "Since e1 is BTC's only required exam, a BTC pass by an ST-family row rests on an unclean window."),
    ("11 item 2", "Studies 1-3 scored other rules on e1 and e2, and FINAL10 scored its designs on e1."),
    ("7.6", "The relative leg of every 4H row on e1 compares with ST's own 4H row, so its baseline is partly known "
            "there too."),
    ("7.6", "The relative leg keeps a trending window from passing everything; it does not keep a ranging window from "
            "failing everything (3.2). On gold's e2, known to be hard for trend rules, the words are expected to be "
            "decided mainly by the absolute leg."),
    ("11 item 3", "The relative leg (7.6) was designed knowing study 2's base rates."),
    ("11 item 11", "C1's F1 and F2 rows, with the higher-timeframe E200 rows of C1's grid, and C2's STH rows were "
                   "motivated partly by study 1's results: \"MA200 helped BTC\" and \"the 4H MA200 on 1H rules helped "
                   "BTC\" (SURVEY.md 4.4). [...] C8's second reason, \"the bots' own experience on gold\", rests on "
                   "results the repository holds on FINAL10's windows, the 8-year and new windows included, which "
                   "hold e1. [...] These rows' e1 words carry \"soft leak (idea)\" (7.6)."),
    ("11 item 12", "improve/external_strategies.md ran Supertrend (10, 3) on H4 alone, always in and long only, on gold "
                   "and BTC by period over 2021-2026, which is dv and cw. [...] So claim 11 (\"Supertrend made nothing "
                   "in 2025\") is broadly known on gold in advance, and so, largely, are claims 1 and 3 on gold (it "
                   "made money over 2021-2026)."),
    ("11 item 12", "The Balke study also scored gold and BTC on 8y and on new, which is e1."),
    ("6.10", "C7 is not clean. Study 3's exam found MSD-D1 helping gold Top 2 in T1 and T2. Study 2's only gold "
             "champion to pass both of its exams was a 4H HA-MANAGED M2 row. These partners were therefore picked "
             "knowing results on e1 and e2. Their rows are scored on d, v and dv and are never selected."),
    ("3.5", "Only 7 days fits e0 and round 2's T0 [...]. Their merge check is the weaker one, and that is said "
            "wherever e0 or T0 is reported."),
    ("7.6", "The forward windows are the only fully clean test, so they bear on the recommendation even though they "
            "cannot change a verdict."),
    ("7.10", "tr is out of sample only for this study's selection. [...] Silver is also not a clean test for the "
             "classic Supertrend (11, item 1); ST-family champions' silver row is marked so."),
    ("7.9", "Other searches on the same two markets are not counted row by row (improve/, balke/, optimise/, sweeps/, "
            "levers/, robustness/, candidates/), so the total is a lower bound, and RESULTS.md says so and lists "
            "them. [...] This is the fourth study of its kind on the same two markets."),
    ("4.3", "The video's costs include financing; ours are Exness spreads with no swap (1.4, question 4)."),
    ("6.7, the VST rows", "Status: information only (the licence; the owner's decision, 1.4, question 5). Its rows "
                          "run, qualify and "
            "are ranked like the others, and its best row sits the exam (7.2). It is never a finalist and never "
            "proposed for a bot."),
    ("1.3", "Live changes are the owner's decision, and a demo account comes first."),
)


class ReportError(RuntimeError):
    """The report's inputs are missing or not what the plan's files hold (run `run` and `select` first)."""


# ───────────────────────────── small helpers ─────────────────────────────

def _truthy(x) -> bool:
    return str(x).strip().lower() in ("true", "1", "yes")


def _f(x) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def _fin(x) -> bool:
    return math.isfinite(_f(x))


def _usd(x) -> str:
    if not _fin(x):
        return "-"
    v = float(x)
    return f"-${abs(v):,.0f}" if v < 0 else f"${v:,.0f}"


def _num(x, nd: int = 2) -> str:
    return f"{float(x):.{nd}f}" if _fin(x) else "-"


def _int(x) -> str:
    return f"{int(round(float(x))):,}" if _fin(x) else "-"


def _pct(x) -> str:
    return f"{float(x):.0%}" if _fin(x) else "-"


def _frac(k, n) -> str:
    return f"{int(float(k))}/{int(float(n))}" if _fin(n) and int(float(n)) > 0 and _fin(k) else "-"


def _code(vid) -> str:
    return f"`{vid}`" if isinstance(vid, str) and vid else "-"


def _txt(x) -> str:
    s = "" if x is None else str(x)
    return "" if s == "nan" else s


def _md(header: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    """A markdown table (pipes in cells escaped)."""
    esc = lambda c: str(c).replace("|", "\\|").replace("\n", " ")              # noqa: E731
    out = ["| " + " | ".join(esc(h) for h in header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _tokens(vid: str) -> C.RowId:
    return C.parse_id(vid)


def _swap(vid: str, **changes) -> str:
    """The id with some tokens replaced (no check that such a row exists)."""
    return "|".join(_tokens(vid)._replace(**changes))


# ───────────────────────────── the inputs ─────────────────────────────

BOOL_COLS = ("examinable_required", "not_ranked", "q1", "q2", "q3", "q4", "q5", "q6", "qualifies", "ranked",
             "vst_ranked", "champion", "finalist", "vst_champion", "mt_once")
STR_COLS = ("vid", "module", "symbol", "tf", "script", "family", "group", "rule", "side", "filter", "exit", "stop",
            "status", "status_7_2", "not_ranked_on", "duplicate_of", "role")


def read_qualification(study_dir: Path) -> pd.DataFrame:
    """qualification.csv (``tradeiq3_select``): ids and statuses as strings, the rules and roles as bools, the numbers
    and ranks as floats (NaN where empty)."""
    p = Path(study_dir) / SEL.QUAL_FILE
    if not p.exists():
        raise ReportError(f"{p} does not exist: run `select` first (PREREG 9.2 step 9)")
    q = pd.read_csv(p, dtype=str, keep_default_na=False)
    for c in q.columns:
        if c in BOOL_COLS:
            q[c] = q[c].map(_truthy)
        elif c not in STR_COLS:
            q[c] = pd.to_numeric(q[c], errors="coerce")
    return q


def read_text(path: Path) -> pd.DataFrame:
    """Another module's CSV file as text (every cell a string, '' where empty): the report reads the numbers it needs
    with ``float`` and prints the rest as written. An empty frame when the file does not exist or is empty."""
    p = Path(path)
    if not p.exists() or p.stat().st_size <= 1:
        return pd.DataFrame()
    return pd.read_csv(p, dtype=str, keep_default_na=False)


@dataclass
class Inputs:
    """What the report reads (module docstring). ``files``: the other modules' files by name, as text."""
    study_dir: Path
    grid: pd.DataFrame
    res: pd.DataFrame
    qual: pd.DataFrame
    bh: pd.DataFrame
    info: pd.DataFrame
    roles: List[Tuple[str, str]]               # (role, vid): FINALISTS.md's when frozen, else qualification's
    frozen: bool                               # this folder's FINALISTS.md exists with a matching sha256
    sealed_open: bool                          # both freezes (3.6): the sealed windows' files may be read
    files: Dict[str, pd.DataFrame] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)                    # banners (stale code, moved inputs)

    def get(self, name: str) -> pd.DataFrame:
        return self.files.get(name, pd.DataFrame())


def _frozen_inputs_moved(study_dir: Path, fz) -> List[str]:
    """FINALISTS.md's 'sha256 <file> <hash>' lines against the files now (7.5 item 3): the files that are missing or
    differ. DATA.md's files (``tradeiq3_data.FILES``: data_*.csv, holes.csv) are left out: 2.4 runs part 1 again for
    ``tr`` after both freezes and before the transfer check, and parts 1 and 2 at each forward re-score, each run
    replacing the rows of the symbols it ran, so they move by the plan's own order of work (READINGS)."""
    skip = set(DATA.FILES.values())
    out = []
    for name, sha in fz.inputs.items():
        if name in skip:
            continue
        p = Path(study_dir) / name
        if not p.exists():
            out.append(f"{name} (missing)")
        elif _sha256(p) != sha:
            out.append(name)
    return out


def sealed_present(study_dir: Path) -> List[str]:
    """The files of the sealed windows in the folder: ``SEALED_FILES``, and the comparisons with e1 or e2 counts."""
    d = Path(study_dir)
    out = [n for n in SEALED_FILES if (d / n).exists()]
    for n in (COMPARISONS, COMPARISONS_WORDS):
        if (d / n).exists() and (d / n).stat().st_size > 1:
            head = pd.read_csv(d / n, nrows=0).columns
            if any(str(c).startswith(SEALED_PREFIXES) for c in head):
                out.append(f"{n} (its e1 and e2 columns)")
    return out


def read_inputs(study_dir: Path, modules: Optional[Mapping[str, object]] = None, stale: bool = True) -> Inputs:
    """
    The report's inputs (module docstring). Requires run's grid.csv and results_run.csv (complete for the grid) and
    select's qualification.csv (grid.csv's gold and BTC rows). FINALISTS.md's roles when it is frozen (they must be
    qualification.csv's would-be roles), else the would-be roles. The sealed windows' files only after both freezes
    (3.6): before them, any such file refuses the report (``SealedError``); after them those it prints or checks
    (``SEALED_READ``: not the exam's every-row results) and DATA.md part 2's data_status.csv (3.7's waived windows).
    ``stale``: the code and versions against run_info.csv's (``tradeiq3.stale_code`` on ``modules``, default the rule
    modules found).
    """
    study_dir = Path(study_dir)
    for n in (D.GRID_FILE, D.RESULTS_FILE):
        if not (study_dir / n).exists():
            raise ReportError(f"{study_dir / n} does not exist: run `grid` and `run` first (PREREG 9.2 step 9)")
    grid = D.read_grid(study_dir)
    res = D.read_results(study_dir)
    D.check_complete(res, grid)
    qual = read_qualification(study_dir)
    if list(qual.vid) != list(grid[grid.symbol.isin(SYMBOLS)].vid):
        raise ReportError(f"{SEL.QUAL_FILE} is not grid.csv's gold and BTC rows in grid order: run `select` again")
    bh = D.read_buy_and_hold(study_dir) if (study_dir / D.BH_FILE).exists() else pd.DataFrame()
    info = D.read_run_info(study_dir) if (study_dir / D.INFO_FILE).exists() else pd.DataFrame()
    notes: List[str] = []
    frozen = S.frozen(study_dir)
    roles = SEL.roles_of(qual) if len(qual) else []
    if frozen:
        fz = SEL.read_frozen(study_dir)
        if list(fz.roles) != roles:
            raise ReportError("FINALISTS.md's champions and finalists are not those qualification.csv gives")
        moved = _frozen_inputs_moved(study_dir, fz)
        if moved:
            notes.append(f"**The selection's inputs moved:** {', '.join(moved)} differ from the files FINALISTS.md "
                         "records (their sha256); these tables describe the files as they are now.")
    sealed_open = bool(S.both_frozen()) and frozen
    present = sealed_present(study_dir)
    if present and not sealed_open:
        what = f"report: {', '.join(present)} in {study_dir} hold sealed windows"
        S.require_both_frozen(what)                     # the guard's own refusal (3.6); then this folder's own
        raise S.SealedError(f"{what}, and this folder's FINALISTS.md is not frozen (PREREG 3.3, 3.6): nothing of "
                            "them is read or printed")
    inp = Inputs(study_dir, grid, res, qual, bh, info, roles, frozen, sealed_open, notes=notes)
    for n in OPEN_FILES + (SEALED_READ + (DATA_STATUS,) if sealed_open else ()):
        df = read_text(study_dir / n)
        if len(df):
            inp.files[n] = df
    if stale and len(info):
        mods = D.find_modules() if modules is None else dict(modules)
        present_m = sorted(set(grid.module))
        bad = D.stale_code(info, D.CodeSnapshot.take({k: m for k, m in mods.items() if k in present_m}))
        if bad:
            notes.append(f"**Stale results:** {', '.join(bad)} differ from what wrote `results_run.csv` "
                         "(`run_info.csv`). These tables describe the results as they were computed.")
    return inp


# ───────────────────────────── 6.12, 7.2-7.4: the counts ─────────────────────────────

COUNT_STATUSES = ("eligible", "sensitivity", "not eligible", "VST information", "claim-market information")


def counts_table(grid: pd.DataFrame, qual: pd.DataFrame) -> pd.DataFrame:
    """Per symbol (gold, BTC, the claim markets) and family: the rows by status (6.12, 7.2: grid.csv), the plan's
    6.12 numbers beside, and for gold and BTC the statuses of 7.2, the duplicates (DEVIATIONS.md entry 5), the
    selectable rows with net > 0 in d, in v and in both, the selectable rows passing rules 1 to k of 7.3, the
    qualifiers of every status, the ranked rows, the champion and the VST information champion (7.4)."""
    plan = {p.family: p for p in D.PLAN_6_12}
    rows = []
    for s in [x for x in GRID_SYMBOLS if x in set(grid.symbol)]:
        g = grid[grid.symbol == s]
        q = qual[qual.symbol == s] if len(qual) else qual
        for f in [x for x in FAMILIES if x in set(g.family)] + ["all"]:
            gf = g if f == "all" else g[g.family == f]
            qf = q if f == "all" else q[q.family == f]
            row: Dict[str, object] = {"symbol": s, "family": f, "rows": len(gf),
                                      **{st: int((gf.status == st).sum()) for st in COUNT_STATUSES}}
            p = plan.get(f)
            if s in SYMBOLS:
                gold = s == GOLD
                if f == "all":
                    t = D.PLAN_TOTALS[s]
                    row.update({"plan_rows": t["rows"], "plan_selectable": t["selectable"],
                                "plan_not_examinable": t["not_examinable"]})
                elif p is not None:
                    ne = p.gold_not_examinable if gold else p.btc_not_examinable
                    row.update({"plan_rows": p.gold_rows if gold else p.btc_rows,
                                "plan_selectable": p.gold_selectable if gold else p.btc_selectable,
                                "plan_not_examinable": np.nan if ne is None else ne})
                se = qf[qf.status_7_2 == SEL.SELECTABLE] if len(qf) else qf
                row.update({"selectable": len(se),
                            "not_examinable": int((qf.status_7_2 == SEL.NOT_EXAMINABLE).sum()) if len(qf) else 0,
                            "vst_information": int((qf.status_7_2 == SEL.VST_INFO).sum()) if len(qf) else 0,
                            "not_eligible_7_2": int((qf.status_7_2 == SEL.NOT_ELIGIBLE).sum()) if len(qf) else 0,
                            "duplicates": int((qf.duplicate_of != "").sum()) if len(qf) else 0,
                            "d_net_pos": int((se.d_net > 0).sum()) if len(se) else 0,
                            "v_net_pos": int((se.v_net > 0).sum()) if len(se) else 0,
                            "both_pos": int(((se.d_net > 0) & (se.v_net > 0)).sum()) if len(se) else 0})
                acc = np.ones(len(se), bool)
                for i, r in enumerate(SEL.RULES, 1):
                    acc = acc & (se[r].to_numpy(bool) if len(se) else np.zeros(0, bool))
                    row[f"rules_1_{i}"] = int(acc.sum())
                row.update({"qualifiers": int(qf.qualifies.sum()) if len(qf) else 0,
                            "ranked": int(qf.ranked.sum()) if len(qf) else 0,
                            "vst_ranked": int(qf.vst_ranked.sum()) if len(qf) else 0})
                if f != "all" and len(qf):
                    c, v = qf[qf.champion], qf[qf.vst_champion]
                    row["champion"] = c.vid.iloc[0] if len(c) else "none"
                    row["finalist"] = bool(c.finalist.any()) if len(c) else False
                    row["vst_information_champion"] = v.vid.iloc[0] if len(v) else ""
            rows.append(row)
    return pd.DataFrame(rows)


# ───────────────────────────── 7.12: the report's own pairs (a check of tradeiq3_secondary's) ─────────────────────────

CONTROLS = {"RMI-R": "RMI", "AT-R": "AT", "VS-H": "VS-T", "SNP-X": "SNP", "SMB-CH": "SMB"}     # 7.12: the controls
C1_PAIRS = {"E200": "F1", "E200-4H": "F2-4H", "E200-1D": "F2-1D"}                            # 7.12: C1
EXIT_PAIRED = ("XT2", "XT3", "XBE", "XTL")                                                   # 7.12: C6
LINE_FILTERS = ("AG-PPST", "AG-PMAX", "AG-ST")                                               # C3, claim 66
OTHER_FAMILY = ("E200", "ADX20", "D50")                                                      # claim 66 (b)


def pair_rows(grid: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    7.12's pairs (and 9.1's "each script against Supertrend") among grid.csv's gold and BTC rows, whatever their
    status, by the report's own reading (READINGS): (comparison, symbol, first, against) per pair, and the rows of a
    comparison without a partner in the grid. The first row's token is the one the word is about.
    """
    g = grid[grid.symbol.isin(SYMBOLS)]
    ids = set(g.vid)
    by = {r.vid: r for r in g.itertuples(index=False)}
    st_rows: Dict[Tuple, List[str]] = {}
    for r in g.itertuples(index=False):
        if r.family == "ST":
            st_rows.setdefault((r.symbol, r.tf, r.side, r.filter, r.exit, r.stop), []).append(r.vid)
    out, lack = [], []

    def add(comparison, r, against):
        rec = {"comparison": comparison, "symbol": r.symbol, "first": r.vid, "against": against}
        (out if against in ids and against != r.vid else lack).append(rec)

    for r in g.itertuples(index=False):
        main = C.MAIN_RULE.get(str(r.signal), "")
        fam = dict(family=str(r.script))
        if r.family in SCRIPT_FAMILIES and r.family != "ST":
            cand = st_rows.get((r.symbol, r.tf, r.side, r.filter, r.exit, r.stop), [])
            pick = [v for v in cand if by[v].rule == "ST"] or (cand if len(cand) == 1 else [])
            add(f"{r.family} against ST", r, pick[0] if pick else "")
        if r.family in SCRIPT_FAMILIES:
            if r.filter != "F0":
                add(f"{r.filter} against F0", r, _swap(r.vid, filter="F0"))
            if r.filter in C1_PAIRS:
                add(f"{r.filter} against {C1_PAIRS[r.filter]}", r, _swap(r.vid, filter=C1_PAIRS[r.filter]))
            if r.rule in CONTROLS:
                add(f"{r.rule} against {CONTROLS[r.rule]}", r, _swap(r.vid, rule=CONTROLS[r.rule]))
            if r.exit in EXIT_PAIRED:
                add(f"{r.exit} against X0", r, _swap(r.vid, exit="X0"))
            if r.rule in ("SNP-M", "SMB-X1"):
                add(f"{r.rule} against its F0 x X0 x S2 row", r,
                    _swap(r.vid, rule="SNP" if r.rule == "SNP-M" else "SMB", filter="F0", exit="X0", stop="S2"))
            if r.tf == "4H" and r.filter == "STH" and r.rule == main and r.exit == "X0" and r.stop == "S2":
                for o in ("F0",) + OTHER_FAMILY:
                    add(f"STH against {o}", r, _swap(r.vid, filter=o))
        if r.family == C.COMBO:
            k = C.VIDEO_FILTER.get(str(r.signal), "")
            if r.filter in LINE_FILTERS:
                for o in ("F0",) + OTHER_FAMILY:
                    add(f"{r.filter} against {o} (two trend lines)", r, _swap(r.vid, filter=o, **fam))
            if r.filter in LINE_FILTERS + ("HF200",):
                add(f"{r.filter} against F0", r, _swap(r.vid, filter="F0", **fam))
                add(f"{r.filter} against K", r, _swap(r.vid, filter=k, **fam) if k else "")
            if r.filter == "HF200":
                add("HF200 against E200", r, _swap(r.vid, filter="E200", **fam))
            if r.exit == "XAT":
                add("XAT against X0", r, _swap(r.vid, exit="X0", **fam))
            if r.filter in C.C7_FILTERS:
                add(f"{r.filter} against F0", r, _swap(r.vid, filter="F0", **fam))
            if r.exit in C.C7_EXITS:
                add(f"{r.exit} against X0", r, _swap(r.vid, exit="X0", **fam))
        if r.side == "LO":
            add("LO against LS", r, _swap(r.vid, side="LS"))
    cols = ["comparison", "symbol", "first", "against"]
    return pd.DataFrame(out, columns=cols), pd.DataFrame(lack, columns=cols)


def pairs_table(pairs: pd.DataFrame, frames: Mapping[str, pd.DataFrame]) -> pd.DataFrame:
    """Each pair's wins per window (``frames``: window -> rows by vid) at x1.0: on net (strictly more) and on P/DD
    (strictly higher; NaN when either P/DD does not exist), NaN where either row has no line."""
    out = pairs.copy()
    for w in PAIR_WINDOWS:
        f = frames.get(w)
        vals = {} if f is None else {v: (_f(n), _f(p)) for v, n, p in zip(f.index, f["net"], f["profit_dd"])}
        nan2 = (math.nan, math.nan)
        a = np.array([vals.get(x, nan2) for x in pairs["first"]], np.float64).reshape(-1, 2)
        b = np.array([vals.get(x, nan2) for x in pairs["against"]], np.float64).reshape(-1, 2)
        both = np.array([x in vals and y in vals for x, y in zip(pairs["first"], pairs["against"])], bool)
        with np.errstate(invalid="ignore"):
            out[f"{w}_win_net"] = np.where(both, (a[:, 0] > b[:, 0]).astype(np.float64), np.nan)
            ok = both & np.isfinite(a[:, 1]) & np.isfinite(b[:, 1])
            out[f"{w}_win_pdd"] = np.where(ok, (a[:, 1] > b[:, 1]).astype(np.float64), np.nan)
    return out


def _most(k: int, n: int) -> bool:
    """More than half (study 1's DEVIATIONS 30-31); nothing to count is no majority (``tradeiq._most``)."""
    return bool(T1._most(int(k), int(n)))


def words_of(d: Tuple[int, int, int, int], v: Tuple[int, int, int, int],
             words: Tuple[str, str, str] = WORDS) -> str:
    """7.12's word from (net wins, pairs, P/DD wins, pairs with both P/DDs) in d and in v: the first word when more than
    half are won on both scores in both halves, the second when at most half on both in both, else the third."""
    ok, bad = [], []
    for kn, n, kp, np_ in (d, v):
        ok.append(_most(kn, n) and _most(kp, np_))
        bad.append(not _most(kn, n) and not _most(kp, np_))
    if all(ok):
        return words[0]
    if all(bad):
        return words[1]
    return words[2]


def _win(x) -> float:
    s = str(x).strip().lower()
    return 1.0 if s in ("true", "1", "1.0") else 0.0 if s in ("false", "0", "0.0") else math.nan


def comparisons_checks(inp: Inputs) -> List[Dict[str, object]]:
    """7.12's checks of tradeiq3_secondary's files: comparisons_words.csv's words against 7.12's rule on their own d
    and v counts; comparisons.csv's pairs against the report's own (``pair_rows``), and the d and v wins of the pairs
    both have (``pairs_table`` on results_run.csv)."""
    out: List[Dict[str, object]] = []
    wd = inp.get(COMPARISONS_WORDS)
    if len(wd) and "words" in wd.columns:
        bad = []
        for r in wd.to_dict("records"):
            try:
                d = tuple(int(float(r[f"d_{k}"])) for k in ("wins_net", "pairs", "wins_pdd", "pairs_pdd"))
                v = tuple(int(float(r[f"v_{k}"])) for k in ("wins_net", "pairs", "wins_pdd", "pairs_pdd"))
            except (KeyError, ValueError):
                continue
            kind = str(r.get("kind", ""))
            want = words_of(d, v, C1_WORDS if "EMA" in kind and "SMA" in kind else WORDS)
            if want != str(r["words"]):
                bad.append(f"{kind}, {r.get('token', '')} against {r.get('against', '')}, {r.get('level', '')} "
                           f"{r.get('symbol', '')}: '{r['words']}', 7.12's rule '{want}'")
        out.append({"check": f"{COMPARISONS_WORDS}'s words are 7.12's rule on their own d and v counts",
                    "result": not bad, "detail": "; ".join(bad[:10])})
    pc = inp.get(COMPARISONS)
    if len(pc) and {"vid", "base_vid"} <= set(pc.columns):
        mine, _unmatched = pair_rows(inp.grid)
        mine = pairs_table(mine, {w: inp.res[inp.res.window == w].set_index("vid") for w in PAIR_WINDOWS})
        a = set(zip(mine["first"], mine["against"]))
        b = set(zip(pc["vid"], pc["base_vid"]))
        only_mine, only_theirs = sorted(a - b), sorted(b - a)
        out.append({"check": f"{COMPARISONS}'s pairs are the report's own pairing of 7.12 (pair_rows)",
                    "result": not only_mine and not only_theirs,
                    "detail": (f"{len(only_mine)} pairs only here, e.g. {only_mine[:3]}; " if only_mine else "")
                    + (f"{len(only_theirs)} only in {COMPARISONS}, e.g. {only_theirs[:3]}" if only_theirs else "")})
        theirs = {(x, y): r for x, y, r in zip(pc["vid"], pc["base_vid"], pc.to_dict("records"))}
        diff = []
        for r in mine.drop_duplicates(["first", "against"]).to_dict("records"):
            t = theirs.get((r["first"], r["against"]))
            if t is None:
                continue
            for w in WORD_WINDOWS:
                for k in ("win_net", "win_pdd"):
                    x, y = r[f"{w}_{k}"], _win(t.get(f"{w}_{k}", ""))
                    if not ((math.isnan(x) and math.isnan(y)) or x == y):
                        diff.append(f"{r['first']} against {r['against']} ({w} {k})")
        out.append({"check": f"the d and v wins of {COMPARISONS} are the report's own, pair by pair (x1.0)",
                    "result": not diff, "detail": "; ".join(diff[:10])})
    return out


# ───────────────────────────── 7.6: the exam's words (tradeiq3_exam's exam.csv) ─────────────────────────────

def _r14y(x) -> float:
    """R14 per year, a window with no trades (no value) at 0 (7.6; tradeiq3_exam's reading)."""
    v = _f(x)
    return v if math.isfinite(v) else 0.0


def exam_legs(net, pdd, r14y, m_r14y, own: bool) -> Tuple[bool, Optional[bool]]:
    """7.6's two legs at x1.0: (absolute: net > 0 and P/DD >= 0.5, a missing P/DD failing; relative: R14 per year >=
    the matched Supertrend row's, None when the row is its own matched row)."""
    absolute = _fin(net) and float(net) > 0 and _fin(pdd) and float(pdd) >= EXAM_MIN_PDD
    if own:
        return bool(absolute), None
    return bool(absolute), bool(_r14y(r14y) >= _r14y(m_r14y))


def exam_word(absolute: bool, relative: Optional[bool]) -> str:
    """7.6's four words; a row that is its own matched row: passes or fails by the absolute leg alone."""
    if relative is None:
        return PASSES if absolute else FAILS
    if absolute and relative:
        return PASSES
    if relative:
        return REL_ONLY
    if absolute:
        return ABS_ONLY
    return FAILS


def notes_of(vid: str) -> List[str]:
    """What RESULTS.md says beside a word besides the exam's labels: 11 item 9's note beside SMB-X1's, SMB-X3's and
    PS's rows (the rows trading PS's signal), on every window. (3.5's weaker merge check is the exam's own e0 label,
    ``EXAM_WEAK_MERGE``: ``champions_exam`` checks it is there and does not add it again.)"""
    t = _tokens(vid)
    return [ADJACENT] if t.rule in ("SMB-X1", "SMB-X3") or t.rule in C.RULES["ps"] else []


# exam.csv's columns as tradeiq3_exam writes them (its _row_frame): years is the total length of the window's runs,
# x0 is gross of spread, _clean without the trades across a hole or holding a flagged bar (3.7)
EXAM_COLUMNS = ("symbol", "role", "champion_rank", "family", "vid", "window", "years", "weight", "word", "verdict",
                "labels", "notes", "net", "profit_dd", "trades", "r14_per_year", "matched_r14_per_year",
                "r14_per_trade", "bh_net", "bh_max_dd", "bh_profit_dd", "bh_exposure_matched_net", "against_bh",
                "word_x0", "net_x0", "profit_dd_x0", "word_clean", "net_clean", "profit_dd_clean",
                "dropped_hole_clean", "dropped_flagged_clean", "thin", "source")
EXAM_NUMBERS = ("years", "net", "profit_dd", "trades", "r14_per_year", "matched_r14_per_year", "r14_per_trade",
                "bh_net", "bh_max_dd", "bh_profit_dd", "bh_exposure_matched_net", "net_x0", "profit_dd_x0",
                "net_clean", "profit_dd_clean", "dropped_hole_clean", "dropped_flagged_clean")


def champions_exam(inp: Inputs) -> Tuple[pd.DataFrame, List[Dict[str, object]]]:
    """
    The champions, the finalists and the VST information champion on every exam window (7.6): exam.csv's lines and the
    forward re-scores' (rescore_<w>.csv), with the window's length, the word, verdict and labels as the exam wrote them,
    the notes beside, buy-and-hold (7.7: net, max drawdown, P/DD, the exposure-matched net), gross of spread and without
    the trades across holes or flagged bars, and 7.6's demo sentence beside the verdict of a finalist that passes and
    whose fwd-1 or fwd-2 word is adverse; and the checks: every word by 7.6's rule on the line's own numbers, and 3.5's
    weaker merge check (``EXAM_WEAK_MERGE``) among the labels of every examinable e0 line.
    """
    lines = [{**r, "source": EXAM_CSV} for r in inp.get(EXAM_CSV).to_dict("records")]
    for n in RESCORE_FILES.values():
        lines += [{**r, "source": n} for r in inp.get(n).to_dict("records")]
    lines = [r for r in lines if str(r.get("role", "")) != ROLE_MATCHED]
    adverse: Dict[str, List[str]] = {}
    for r in lines:
        if str(r.get("window")) in DEMO_WINDOWS and str(r.get("word")) in (FAILS, REL_ONLY):
            adverse.setdefault(str(r.get("vid")), []).append(str(r.get("window")))
    rows, bad, unmerged, e0 = [], [], [], 0
    for r in lines:
        vid, w, word = str(r.get("vid", "")), str(r.get("window", "")), str(r.get("word", ""))
        examinable = _truthy(r.get("examinable", "True"))
        if word in EXAM_WORDS and examinable:
            a, rel = exam_legs(r.get("net"), r.get("profit_dd"), r.get("r14_per_year"),
                               r.get("matched_r14_per_year"), str(r.get("matched", "")) == vid)
            mine = exam_word(a, rel)
            if mine != word:
                bad.append(f"{vid} on {w} ({r['source']}): '{word}', 7.6's rule on its numbers '{mine}'")
        if w == "e0" and examinable:
            e0 += 1
            if EXAM_WEAK_MERGE not in _txt(r.get("labels")).split("; "):
                unmerged.append(f"{vid} ({r['source']})")
        verdict = _txt(r.get("verdict"))
        if str(r.get("role")) == SEL.ROLE_FINALIST and vid in adverse and verdict in PASS_VERDICTS:
            verdict = f"{verdict}; {CLEAN_TEST_AGAINST} ({', '.join(sorted(set(adverse[vid])))})"
        against = ""
        if word == PASSES and _fin(r.get("bh_profit_dd")):
            above = _fin(r.get("profit_dd")) and _f(r["profit_dd"]) > _f(r["bh_profit_dd"])
            against = EDGE_OVER_BH if above else NO_EDGE_OVER_BH
        t = _tokens(vid)
        rows.append({"symbol": r.get("symbol") or t.symbol, "role": r.get("role", ""),
                     "champion_rank": r.get("champion_rank", ""), "family": r.get("family") or t.family, "vid": vid,
                     "window": w, "weight": _txt(r.get("weight")), "word": word, "verdict": verdict,
                     "labels": _txt(r.get("labels")), "notes": "; ".join(notes_of(vid)),
                     **{k: _f(r.get(k)) for k in EXAM_NUMBERS}, "against_bh": against,
                     "word_x0": _txt(r.get("word_x0")), "word_clean": _txt(r.get("word_clean")),
                     "thin": _truthy(r.get("thin", "")), "source": r["source"]})
    checks = [{"check": "the exam's words are 7.6's rule on the lines' own numbers (exam.csv, rescore_<w>.csv)",
               "result": not bad, "detail": "; ".join(bad[:10])}] if lines else []
    if e0:
        checks.append({"check": f"every examinable e0 line's labels hold 3.5's '{EXAM_WEAK_MERGE}' (exam.csv)",
                       "result": not unmerged, "detail": "; ".join(unmerged[:10])})
    return pd.DataFrame(rows, columns=list(EXAM_COLUMNS)), checks


def _waived_cells(status: pd.DataFrame, symbol: str) -> pd.Series:
    return status.required_waived[status.symbol.astype(str) == symbol].astype(str)


def waived_of(status: pd.DataFrame) -> Dict[str, Tuple[str, ...]]:
    """3.7 with tradeiq3_data's reading 15: per symbol (gold, BTC), the required windows (7.6) that the data rule
    leaves not examinable (data), as data_status.csv's ``required_waived`` names them on the symbol's rows, in 7.6's
    order. {} when the file (or its column) is not there."""
    if not len(status) or not {"symbol", "required_waived"} <= set(status.columns):
        return {}
    out = {}
    for s in SYMBOLS:
        named = set(" ".join(_waived_cells(status, s)).split())
        out[s] = tuple(w for w in REQUIRED[s] if w in named)
    return out


def _verdicts_allowed(waived: Sequence[str], symbol: str) -> Tuple[str, ...]:
    """3.7 as tradeiq3_exam.exam_verdict reads it: with every required window waived, none remains to be passed; with
    one, at most 'passes the windows that remain'; with none, 'passes the exam' or 'fails the exam'."""
    if not waived:
        return EXAM_PASS, EXAM_FAIL
    if set(waived) >= set(REQUIRED[symbol]):
        return (EXAM_NONE,)
    return EXAM_REMAIN, EXAM_FAIL


def waiver_checks(exam: pd.DataFrame, status: pd.DataFrame) -> List[Dict[str, object]]:
    """3.7's check of exam.csv's verdicts against data_status.csv's ``required_waived`` (``waived_of``): a champion's
    verdict is one that its symbol's waived windows allow (``_verdicts_allowed``; a void champion aside, 7.5 item 2);
    and the file waives a window for every row of the symbol alike (reading 15), a window the symbol must pass."""
    if not len(status) or not {"symbol", "required_waived"} <= set(status.columns):
        return []
    bad = []
    for s in SYMBOLS:
        cells = _waived_cells(status, s)
        if cells.map(lambda x: " ".join(sorted(x.split()))).nunique() > 1:
            bad.append(f"{s}: {DATA_STATUS}'s required_waived differs between its rows (reading 15: a window is "
                       "waived for every row of the symbol)")
        other = sorted(set(" ".join(cells).split()) - set(REQUIRED[s]))
        if other:
            bad.append(f"{s}: {', '.join(other)} waived, which {s} need not pass (7.6: {', '.join(REQUIRED[s])})")
    waived = waived_of(status)
    if len(exam) and {"vid", "verdict"} <= set(exam.columns):
        champs = exam[exam["role"].astype(str) != ROLE_MATCHED] if "role" in exam.columns else exam
        for vid, g in champs.groupby("vid", sort=False):
            s = _txt(g["symbol"].iloc[0]) if "symbol" in g.columns else ""
            s = s or _tokens(str(vid)).symbol
            w = waived.get(s, ())
            for v in sorted({_txt(x) for x in g["verdict"]} - {"", VOID}):
                if s in REQUIRED and v not in _verdicts_allowed(w, s):
                    bad.append(f"{vid}: '{v}', with {s}'s waived required windows {' '.join(w) or 'none'} (3.7)")
    return [{"check": f"exam.csv's verdicts are 3.7's for the required windows {DATA_STATUS} waives (required_waived)",
             "result": not bad, "detail": "; ".join(bad[:10])}]


def family_best(qual: pd.DataFrame) -> pd.DataFrame:
    """7.11's focus rows: per symbol and family its champion, else its selectable row first in 7.4's order (marked
    'not qualifying'); VST's: the VST information champion, else the VST information row examinable on every required
    window first in that order (COMBO's two VST-signal HF200 rows included). Duplicates and rows not ranked (3.5 Part
    3) are passed over (tradeiq3_accounts.family_best's reading)."""
    rows = []
    for s in SYMBOLS:
        q = qual[qual.symbol == s]
        for f in FAMILIES:
            g = q[q.status_7_2 == SEL.VST_INFO] if f == "VST" else q[q.family == f]
            if not len(g):
                continue
            free = g[(g.duplicate_of == "") & ~g.not_ranked]
            if f == "VST":
                c = g[g.vst_champion]
                pool = free[free.examinable_required]
            else:
                c = g[g.champion]
                pool = free[free.status_7_2 == SEL.SELECTABLE]
            if len(c):
                rows.append({"symbol": s, "family": f, "vid": c.vid.iloc[0], "role": str(c.role.iloc[0])})
            elif len(pool):
                rows.append({"symbol": s, "family": f, "vid": SEL.rank_order(pool)[0], "role": "not qualifying"})
            else:
                rows.append({"symbol": s, "family": f, "vid": "none", "role": ""})
    return pd.DataFrame(rows, columns=["symbol", "family", "vid", "role"])


# ───────────────────────────── 7.7 and 7.8: the base rate and the null rate ─────────────────────────────

NULL_COLUMNS = ("symbol", "window", "champions", "passes", "null_rate", "expected_with_no_edge", "thin_passes",
                "void_left_out", "qualifiers_pass_share", "non_qualifiers_pass_share")


def _both_windows(e: pd.DataFrame) -> pd.DataFrame:
    """Gold's champions with a word on e1 and on e2: their e1 word and e2 word, by vid."""
    a = e[e.window == "e1"].drop_duplicates("vid").set_index("vid").word
    b = e[e.window == "e2"].drop_duplicates("vid").set_index("vid").word
    ids = [v for v in a.index if v in b.index]
    return pd.DataFrame({"e1": [a[v] for v in ids], "e2": [b[v] for v in ids]}, index=ids)


def null_rate(exam: pd.DataFrame, base: pd.DataFrame) -> pd.DataFrame:
    """7.8: per symbol and exam window, the champions with a word there (the VST information champion included), their
    passes, the passes expected with no edge at all (about one window in four; gold's e1 and e2 together: one in
    twenty) and the thin passes; beside them base_rate.csv's pass shares of the selectable qualifiers and the
    selectable non-qualifiers (7.7's test of the selection). A champion whose verdict is 'void (look-ahead)' keeps its
    words in exam.csv but is left out (7.5 item 2: its result is void), as EXAM.md's lines and base_rate.csv's shares
    leave it out; ``void_left_out`` counts the void champions with a word there (on e1 and e2 together: on both)."""
    if not len(exam):
        return pd.DataFrame(columns=list(NULL_COLUMNS))
    worded = exam[exam.word.isin(EXAM_WORDS)]
    void = worded.verdict.astype(str) == VOID         # the demo sentence is only ever added to a pass: exact
    ex, vx = worded[~void], worded[void]
    out = []
    for s in SYMBOLS:
        e, ve = ex[ex.symbol == s], vx[vx.symbol == s]
        wins = [w for w in EXAM_WINDOWS if (e.window == w).any() or (ve.window == w).any()]
        if s == GOLD and {"e1", "e2"} <= set(wins):
            wins.append("e1 and e2")
        for w in wins:
            if w == "e1 and e2":
                both = _both_windows(e)
                n, k = len(both), int(((both.e1 == PASSES) & (both.e2 == PASSES)).sum())
                thin, rate, nvoid = np.nan, NULL_GOLD_BOTH, len(_both_windows(ve))
            else:
                g = e[e.window == w].drop_duplicates("vid")
                n, k, rate = len(g), int((g.word == PASSES).sum()), NULL_WINDOW
                thin = int((g.thin.astype(bool) & (g.word == PASSES)).sum())
                nvoid = int(ve[ve.window == w].vid.nunique())
            rec = {"symbol": s, "window": w, "champions": n, "passes": k, "null_rate": rate,
                   "expected_with_no_edge": n * rate, "thin_passes": thin, "void_left_out": nvoid}
            if len(base) and "passes_share" in base.columns:
                bb = base[(base.symbol == s) & (base.window == w)].drop_duplicates("rows").set_index("rows")
                for name, col in (("selectable qualifiers", "qualifiers_pass_share"),
                                  ("selectable non-qualifiers", "non_qualifiers_pass_share")):
                    rec[col] = _f(bb.at[name, "passes_share"]) if name in bb.index else np.nan
            out.append(rec)
    return pd.DataFrame(out).reindex(columns=list(NULL_COLUMNS))


# ───────────────────────────── section 8: the claims (tradeiq3_claims' files) ─────────────────────────────

def claim_word(words: Sequence[str]) -> str:
    """8.1's word of a claim on a market from the words of its parts that count (tradeiq3_claims.claim_word's
    reading): 'not computed' when a part was not computed; 'cannot be tested here' when no part is testable; 'holds'
    when every testable part holds; 'holds or is consistent (within noise)' when every testable part holds or is
    consistent and one is only consistent; 'does not hold' when none holds or is consistent; 'holds in part'
    otherwise."""
    if any(str(w) == NOT_COMPUTED for w in words):
        return NOT_COMPUTED
    t = [str(w) for w in words if not str(w).startswith(CANNOT)]
    if not t:
        return CANNOT
    if all(w == HOLDS for w in t):
        return HOLDS
    if all(w in (HOLDS, CONSISTENT) for w in t):
        return HOLDS_OR_CONSISTENT
    if not any(w in (HOLDS, CONSISTENT) for w in t):
        return NOT_HOLD
    return IN_PART


def claims_checks(parts: pd.DataFrame, words: pd.DataFrame) -> List[Dict[str, object]]:
    """8.1's check of claims_words.csv: each claim's word per market, window and trade set again from the parts that
    count (``in_word``) of claims.csv (cw) and claims_e1.csv (e1)."""
    keys = ["claim", "symbol", "window", "trades_set"]
    if not len(parts) or not len(words) or not set(keys + ["in_word", "verdict"]) <= set(parts.columns):
        return []
    got = {tuple(str(r[k]) for k in keys): str(r["word"]) for r in words.to_dict("records")}
    bad = []
    for key, g in parts.groupby(keys, sort=False):
        counted = g[g.in_word.map(_truthy)]
        want = NO_VERDICT if not len(counted) else claim_word(list(counted.verdict))
        have = got.get(tuple(str(k) for k in key))
        if have is not None and have != want:
            bad.append(f"claim {key[0]} {key[1]} {key[2]} ({key[3]}): '{have}', 8.1's rule on its parts '{want}'")
    return [{"check": f"{CLAIMS_WORDS}'s words are 8.1's rule on the parts ({CLAIMS_CSV}, {CLAIMS_E1_CSV})",
             "result": not bad,
             "detail": "; ".join(bad[:10])}]


# ───────────────────────────── 7.10: the transfer check (tradeiq3_secondary's files) ─────────────────────────────

TRANSFER_COLUMNS = ("from_id", "role", "market", "start", "r_total", "r_total_x2", "r14_per_year", "trades",
                    "matched_r14_per_year", "r_total_without_flagged", "r_total_without_flagged_x2", "label", "note")


def transfer_table(tr: pd.DataFrame) -> pd.DataFrame:
    """7.10 per champion and transfer market (transfer.csv): the champion's total R at x1.0 and x2.0, its R14 per
    year and trades at x1.0, its matched Supertrend row's R14 per year (the champion's own where it is its matched
    row), R without the trades that hold a flagged bar at x1.0 and x2.0, the label, and the note tradeiq3_secondary
    writes on a void champion's lines ('void (look-ahead)', 7.5 item 2)."""
    if not len(tr) or not {"from_id", "market", "row", "cost"} <= set(tr.columns):
        return pd.DataFrame(columns=list(TRANSFER_COLUMNS))
    out = []
    t = tr.assign(_cost=tr["cost"].map(_f))
    for (fid, m), g in t.groupby(["from_id", "market"], sort=False):
        ch, mt = g[g["row"] == "champion"], g[g["row"] != "champion"]
        c1, c2 = ch[ch._cost == 1.0], ch[ch._cost == 2.0]
        m1 = mt[mt._cost == 1.0] if len(mt) else c1

        def first(x, k):
            return x[k].iloc[0] if len(x) and k in x.columns else ""
        out.append({"from_id": fid, "role": first(ch, "role"), "market": m, "start": first(ch, "start"),
                    "r_total": _f(first(c1, "r_total")), "r_total_x2": _f(first(c2, "r_total")),
                    "r14_per_year": _f(first(c1, "r14_per_year")), "trades": _f(first(c1, "trades")),
                    "matched_r14_per_year": _f(first(m1, "r14_per_year")),
                    "r_total_without_flagged": _f(first(c1, "r_total_without_flagged")),
                    "r_total_without_flagged_x2": _f(first(c2, "r_total_without_flagged")),
                    "label": first(c1, "label"), "note": _txt(first(ch, "note"))})
    return pd.DataFrame(out, columns=list(TRANSFER_COLUMNS))


def transfer_checks(table: pd.DataFrame, verdicts: pd.DataFrame) -> List[Dict[str, object]]:
    """7.10's rule again on transfer.csv: R above 0 at x1.0 and at x2.0 on at least 4 markets, against
    transfer_verdicts.csv's 'generalises'."""
    if not len(table) or not len(verdicts) or not {"from_id", "generalises"} <= set(verdicts.columns):
        return []
    bad = []
    for r in verdicts.to_dict("records"):
        g = table[table.from_id == r["from_id"]]
        n = int(((g.r_total > 0) & (g.r_total_x2 > 0)).sum())
        if (n >= TRANSFER_MIN) != _truthy(r["generalises"]):
            bad.append(f"{r['from_id']}: {n} markets with R above 0 at both costs, {TRANSFER_VERDICTS} "
                       f"'{r['generalises']}'")
    return [{"check": f"{TRANSFER_VERDICTS}'s 'generalises' is 7.10's rule on {TRANSFER_FILE}", "result": not bad,
             "detail": "; ".join(bad[:10])}]


PLACEBO_MATCHES = (("matches_run", f"{D.RESULTS_FILE}'s on dv"), ("matches_exam", "the exam's on its window"))


def placebo_checks(pl: pd.DataFrame) -> List[Dict[str, object]]:
    """7.10's placebo: the lines of placebo.csv where tradeiq3_secondary wrote that the real trades' total R14 is not
    results_run.csv's (dv, ``matches_run``) or the exam's (the exam windows, ``matches_exam``) False; an empty cell is
    a column that does not apply to the line."""
    cols = [(c, what) for c, what in PLACEBO_MATCHES if c in pl.columns] if len(pl) else []
    if not cols:
        return []
    bad = [f"{r.get('vid', '')} on {r.get('window', '')}: its real total R14 is not {what}"
           for r in pl.to_dict("records") for c, what in cols if str(r.get(c, "")).strip().lower() in ("false", "0")]
    return [{"check": f"{PLACEBO_FILE}'s real R14 totals are run's (dv) and the exam's (its windows): "
                      + " and ".join(c for c, _w in cols),
             "result": not bad, "detail": "; ".join(bad[:10])}]


# ───────────────────────────── 7.9: the checks of tradeiq3_secondary's multiple testing ─────────────────────────────

MT_NEEDS = ("symbol", "test", "universe", "benchmark", "role", "vid", "rows", "duplicates", "N", "T_weeks")
CUM_NEEDS = ("study", "symbol", "count", "status")


def _same(a, b) -> bool:
    """Two numbers the same within 1e-9 (relative) or 1e-12, or both missing (a file's text against a frame's)."""
    x, y = _f(a), _f(b)
    if not (math.isfinite(x) and math.isfinite(y)):
        return not math.isfinite(x) and not math.isfinite(y)
    return math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12)


def _mt_expected(inp: Inputs) -> Dict[str, Dict[str, object]]:
    """Per symbol, what 7.9's lines hold by the study's own files: qualification.csv's rows and duplicates (mt_once
    False, DEVIATIONS.md entry 5), N per universe and benchmark (the rows counted once; the selectable ones; against
    Supertrend, those that are not their own matched row), the finalists (``Inputs.roles``: FINALISTS.md's once frozen,
    else the would-be), results_run.csv's dv rows, the first in grid order of the highest dv sr_w_raw among the rows
    counted once, and the variance (ddof 1) of their sr_w_raw."""
    dv = inp.res[inp.res.window == MT_WINDOW].drop_duplicates("vid").set_index("vid")
    out: Dict[str, Dict[str, object]] = {}
    for s in SYMBOLS:
        q = inp.qual[inp.qual.symbol == s]
        if not len(q):
            continue
        once = [str(v) for v, k in zip(q.vid, q.mt_once) if bool(k)]
        sel = [str(v) for v, k, st in zip(q.vid, q.mt_once, q.status_7_2) if bool(k) and st == SEL.SELECTABLE]
        own = lambda ids: sum(C.matched_id(v) != v for v in ids)                  # noqa: E731
        sr = np.array([_f(dv.at[v, "sr_w_raw"]) if v in dv.index and "sr_w_raw" in dv.columns else math.nan
                       for v in once], np.float64)
        out[s] = {"rows": len(q), "duplicates": len(q) - len(once), "once": len(once),
                  "N": {(MT_UNIVERSES[0], MT_BENCHMARKS[0]): len(once), (MT_UNIVERSES[1], MT_BENCHMARKS[0]): len(sel),
                        (MT_UNIVERSES[0], MT_BENCHMARKS[1]): own(once), (MT_UNIVERSES[1], MT_BENCHMARKS[1]): own(sel)},
                  "best": once[int(np.argmax(sr))] if once else "",
                  "var": float(np.nanvar(sr, ddof=1)) if len(once) > 1 else math.nan,
                  "finalists": [v for r, v in inp.roles if r == SEL.ROLE_FINALIST and v in set(q.vid)], "dv": dv}
    return out


def _mt_what(r: Mapping[str, object]) -> str:
    if r.get("test") == MT_SPA:
        return f"{r.get('symbol')} SPA over {r.get('universe')} against {r.get('benchmark')}"
    return f"{r.get('symbol')} {r.get('test')} of {r.get('role')}"


def mt_checks(inp: Inputs) -> List[Dict[str, object]]:
    """
    7.9's checks of tradeiq3_secondary's multiple_testing.csv, which the report reads and does not compute (no SPA,
    Reality Check, E[max] or deflated Sharpe here): (1) per symbol, the SPA and Reality Check of both universes against
    both benchmarks, once each, with 7.9's settings (``MT_SETTINGS``) and one T; the deflated Sharpe over every row run
    on the symbol; (2) every line's rows, duplicates and N as the study's own files count them (``_mt_expected``); (3)
    the deflated Sharpe's lines: the best row, the finalists, results_run.csv's dv Sharpe, skewness and kurtosis, the
    trials' variance and the null variance 1 / (T - 1).
    """
    mt = inp.get(MT_FILE)
    if not len(mt):
        return []
    lack = [c for c in MT_NEEDS if c not in mt.columns]
    if lack:
        return [{"check": f"{MT_FILE} has 7.9's columns", "result": False, "detail": ", ".join(lack)}]
    tests, counts, ds_bad = [], [], []
    for s, e in _mt_expected(inp).items():
        m = mt[mt.symbol == s]
        if not len(m):
            tests.append(f"{s}: no line")
            continue
        spa, ds = m[m.test == MT_SPA], m[m.test == MT_DSR]
        tests += [f"{s}: a test '{t}' that 7.9 does not name" for t in sorted(set(m.test) - {MT_SPA, MT_DSR})]
        for u in MT_UNIVERSES:
            for b in MT_BENCHMARKS:
                n = int(((spa.universe == u) & (spa.benchmark == b)).sum())
                if n != 1:
                    tests.append(f"{s}: {n} lines of the SPA over {u} against {b}")
        other = spa[~(spa.universe.isin(MT_UNIVERSES) & spa.benchmark.isin(MT_BENCHMARKS))]
        tests += [f"{s}: an SPA over {u} against {b}, which 7.9 does not name" for u, b in zip(other.universe,
                                                                                              other.benchmark)]
        for k, want in MT_SETTINGS:
            got = sorted(set(spa[k])) if k in spa.columns else ["(no column)"]
            if any(_f(x) != float(want) for x in got):
                tests.append(f"{s}: {k} {', '.join(map(str, got))}, 7.9's {want}")
        if m["T_weeks"].map(_f).nunique(dropna=False) != 1:
            tests.append(f"{s}: T_weeks {', '.join(sorted(set(m['T_weeks'])))}: not one number of weeks")
        if (ds.universe != MT_UNIVERSES[0]).any():
            tests.append(f"{s}: a deflated Sharpe over another universe than {MT_UNIVERSES[0]} (7.9: N is every row)")
        for r in m.to_dict("records"):
            if (_f(r["rows"]), _f(r["duplicates"])) != (e["rows"], e["duplicates"]):
                counts.append(f"{_mt_what(r)}: rows {r['rows']}, duplicates {r['duplicates']}; qualification.csv's "
                              f"{e['rows']}, {e['duplicates']}")
            want_n = e["N"].get((r["universe"], r["benchmark"])) if r["test"] == MT_SPA else e["once"]
            if want_n is not None and _f(r["N"]) != want_n:
                counts.append(f"{_mt_what(r)}: N {r['N']}, {want_n} by qualification.csv")
        best = [str(v) for v in ds.vid[ds.role == MT_BEST]]
        if e["once"] and best != [e["best"]]:
            ds_bad.append(f"{s}: the best row {best}, by {D.RESULTS_FILE}'s dv sr_w_raw ['{e['best']}']")
        fins = [str(v) for v in ds.vid[ds.role != MT_BEST]]
        if fins != e["finalists"]:
            ds_bad.append(f"{s}: the finalists' lines {fins}, {'FINALISTS.md' if inp.frozen else 'the would-be'} "
                          f"{e['finalists']}")
        dv = e["dv"]
        for r in ds.to_dict("records"):
            v = str(r["vid"])
            if v not in dv.index:
                ds_bad.append(f"{_mt_what(r)}: {v} has no dv row in {D.RESULTS_FILE}")
                continue
            off = [k for k in ("sr_w_raw", "skew_w", "kurt_w")
                   if not _same(r.get(k), dv.at[v, k] if k in dv.columns else math.nan)]
            off += [] if _same(r.get("var_sr_trials"), e["var"]) else ["var_sr_trials"]
            t = _f(r["T_weeks"])
            off += [] if not t > 1 or _same(r.get("var_sr_null"), 1.0 / (t - 1)) else ["var_sr_null"]
            if off:
                ds_bad.append(f"{_mt_what(r)} ({v}): {', '.join(off)}")
    return [{"check": f"{MT_FILE} holds 7.9's tests per symbol (the SPA and Reality Check of both universes against "
                      "both benchmarks, once each, 5,000 resamples, a mean block of 8 weeks, seed 20261128, one T)",
             "result": not tests, "detail": "; ".join(tests[:10])},
            {"check": f"{MT_FILE}'s rows, duplicates and N are the study's (qualification.csv: every row run on the "
                      "symbol, a duplicate counted once, DEVIATIONS.md entry 5)",
             "result": not counts, "detail": "; ".join(counts[:10])},
            {"check": f"{MT_FILE}'s deflated Sharpe lines are 7.9's (the highest dv weekly Sharpe and the finalists, "
                      f"{D.RESULTS_FILE}'s dv Sharpe, skewness and kurtosis, the trials' variance, the null variance)",
             "result": not ds_bad, "detail": "; ".join(ds_bad[:10])}]


def cumulative_checks(inp: Inputs) -> List[Dict[str, object]]:
    """7.9's check of tradeiq3_secondary's cumulative_count.csv: per symbol the total (a lower bound) is its counts
    summed, and is not marked read when a count is missing; this study's count is grid.csv's rows less
    qualification.csv's duplicates; the total of both symbols is the two totals; 7.9's searches not counted row by
    row are listed; and each total's best row, T and Sharpe are multiple_testing.csv's best row's."""
    cum = inp.get(CUMULATIVE_FILE)
    if not len(cum):
        return []
    lack = [c for c in CUM_NEEDS if c not in cum.columns]
    if lack:
        return [{"check": f"{CUMULATIVE_FILE} has 7.9's columns", "result": False, "detail": ", ".join(lack)}]
    bad: List[str] = []
    folders = {f"backtest_results/{n}/": n for n in NOT_COUNTED}
    miss = [n for f, n in folders.items() if f not in set(cum.study)]
    if miss:
        bad.append(f"7.9's {', '.join(f'{n}/' for n in miss)} not listed as not counted")
    body = cum[(cum.study != CUM_TOTAL) & ~cum.study.isin(list(folders))]
    mt = inp.get(MT_FILE)
    best = {}
    if len(mt) and {"test", "role", "symbol", "vid", "T_weeks"} <= set(mt.columns):
        best = {str(r["symbol"]): r for r in mt[(mt.test == MT_DSR) & (mt.role == MT_BEST)].to_dict("records")}
    totals = []
    for s in SYMBOLS:
        g, t = body[body.symbol == s], cum[(cum.study == CUM_TOTAL) & (cum.symbol == s)]
        if len(t) != 1:
            bad.append(f"{s}: {len(t)} total lines")
            continue
        t = t.iloc[0]
        xs = [_f(x) for x in g["count"]]
        want = math.fsum(x for x in xs if math.isfinite(x))
        totals.append(_f(t["count"]))
        if _f(t["count"]) != want:
            bad.append(f"{s}: the total {t['count']}, its counts summed {want:,.0f}")
        if not all(math.isfinite(x) for x in xs) and str(t["status"]) == "read":
            bad.append(f"{s}: a count is missing and the total is marked read (7.9: a lower bound)")
        n = int((inp.grid.symbol == s).sum()) - int((~inp.qual.mt_once[inp.qual.symbol == s].astype(bool)).sum())
        mine = [_f(x) for x in g["count"][g.study == CUM_THIS]]
        if mine != [float(n)]:
            bad.append(f"{s}: this study's count {mine}, grid.csv's rows counted once {n}")
        if s in best:
            b = best[s]
            if _txt(t.get("best_vid")) != str(b["vid"]) or not _same(t.get("T_weeks"), b["T_weeks"]) or \
                    not _same(t.get("sr_w_raw"), b.get("sr_w_raw")):
                bad.append(f"{s}: the total's best row {_txt(t.get('best_vid')) or '-'} (T {_int(t.get('T_weeks'))}), "
                           f"{MT_FILE}'s {b['vid']} (T {_int(b['T_weeks'])})")
    both = [_f(x) for x in cum["count"][(cum.study == CUM_TOTAL) & (cum.symbol == CUM_BOTH)]]
    if both != [math.fsum(totals)]:
        bad.append(f"the total of both symbols {both}, the symbols' totals summed {math.fsum(totals):,.0f}")
    return [{"check": f"{CUMULATIVE_FILE}'s totals are its counts summed (7.9: a lower bound), this study's count is "
                      f"grid.csv's rows counted once, 7.9's searches not counted are listed, and the best row is "
                      f"{MT_FILE}'s", "result": not bad, "detail": "; ".join(bad[:10])}]


# ───────────────────────────── 7.11, 9.1: the comparison with studies 1-3, round 2, the bots ────────────────────────

def _read_source(compare_dir: Path, sid: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    sp, mp = Path(compare_dir) / f"{sid}__series.csv", Path(compare_dir) / f"{sid}__metrics.csv"
    if not sp.exists():
        return pd.DataFrame(), pd.DataFrame()
    s = pd.read_csv(sp, dtype=str, keep_default_na=False)
    m = pd.read_csv(mp, dtype=str, keep_default_na=False) if mp.exists() else pd.DataFrame(columns=list(METRICS_COLS))
    for c in SERIES_COLS:
        if c not in s.columns:
            s[c] = ""
    for c in METRICS_COLS:
        if c not in m.columns:
            m[c] = ""
    return s, m


def compare_table(compare_dir: Path = COMPARE_DIR, sealed_open: bool = False) -> Tuple[pd.DataFrame, List[str]]:
    """
    7.11 and 9.1: per symbol and page window (8y, 5y, new, 1y; only 5y and 1y before both freezes), the account rows
    at x1.0 of this study's finalists, champions and family best rows, studies 1-3's finalists (and study 3's bases),
    round 2's finalists and bases, the bots' designs and buy-and-hold, from the comparison page's data. Returns the
    rows and the sources not exported yet. Refuses this study's export with a window outside the open span before
    both freezes (3.6, 7.11's pre-2021 gate).
    """
    windows = PAGE_WINDOWS if sealed_open else OPEN_PAGE_WINDOWS
    rows, missing = [], []
    for sid, roles, what in COMPARE_SOURCES:
        s, m = _read_source(compare_dir, sid)
        if not len(s):
            missing.append(f"{what} (`{sid}`)")
            continue
        if sid == SID and not sealed_open and len(m) and set(m.window) - set(OPEN_WINDOWS):
            what = f"report: {SID}'s page export holds windows outside the open span (7.11's pre-2021 gate)"
            S.require_both_frozen(what)                               # the guard's own refusal (3.6) ...
            raise S.SealedError(f"{what}, and this study's folder is not frozen (PREREG 3.6)")
        keep = s[s.role.isin(roles) | (s.notes.str.contains(BEST_ROW_NOTE, regex=False) if sid == SID else False)]
        mm = m[m.series_id.isin(set(keep.series_id)) & (m.basis == "account") & m.window.isin(windows)
               & (pd.to_numeric(m.cost, errors="coerce") == 1.0)]
        sx = keep.drop_duplicates("series_id").set_index("series_id")
        for r in mm.to_dict("records"):
            se = sx.loc[r["series_id"]]
            rows.append({"source": sid, "what": what, "symbol": se.symbol, "window": r["window"],
                         "series_id": r["series_id"], "label": se.label, "role": se.role, "exam": se.exam,
                         "sample": r.get("sample", ""), **{k: _f(r.get(k)) for k in COMPARE_METRICS}})
    df = pd.DataFrame(rows)
    if len(df):
        order = {w: i for i, w in enumerate(PAGE_WINDOWS)}
        df = df.assign(_w=df.window.map(order), _s=df.symbol.map({GOLD: 0, BTC: 1})).sort_values(
            ["_s", "_w"], kind="stable").drop(columns=["_w", "_s"]).reset_index(drop=True)
    return df, missing


# ───────────────────────────── RESULTS_TABLES.md ─────────────────────────────

def _now() -> str:
    return pd.Timestamp.now(tz="UTC").strftime("%d %b %Y %H:%M")


def _champion_cell(r) -> str:
    """The family's champion, its VST information champion (VST's rows, or COMBO's two VST-signal HF200 rows), or
    'none' (7.4); '-' on a total line."""
    if r.get("family") == "all":
        return "-"
    c, v = r.get("champion"), r.get("vst_information_champion")
    parts = [f"`{c}`"] if isinstance(c, str) and c not in ("", "none") else []
    if isinstance(v, str) and v:
        parts.append(f"VST information champion `{v}`")
    return "; ".join(parts) or "none"


def _numbered(lines: List[str]) -> List[str]:
    """The '## ' headings numbered in order (the files section last, unnumbered)."""
    out, n = [], 0
    for line in lines:
        if line.startswith("## ") and line != "## Files":
            n += 1
            line = f"## {n}. " + re.sub(r"^## (\d+\. )?", "", line)
        out.append(line)
    return out


def _not_yet(what: str) -> List[str]:
    return [f"Not computed yet ({what}).", ""]


def _counts_md(c: pd.DataFrame) -> List[str]:
    out = ["## Counts (6.12, 7.2-7.4)", ""]
    if not len(c):
        return out + ["No rows.", ""]
    rows = [[NAME.get(r.symbol, r.symbol), r.family, _int(r.rows), _int(r.get("plan_rows"))]
            + [_int(r[st]) for st in COUNT_STATUSES] for _, r in c.iterrows()]
    out += ["Rows by status (grid.csv; 7.2's statuses of the rule modules), the plan's 6.12 rows beside:", "",
            _md(["Symbol", "Family", "Rows", "Plan's rows", "Eligible", "Sensitivity", "Not eligible",
                 "VST information", "Claim-market information"], rows), ""]
    g = c[c.symbol.isin(SYMBOLS)]
    if len(g) and "selectable" in g.columns:
        rows = []
        for _, r in g.iterrows():
            rows.append([NAME[r.symbol], r.family, _int(r.selectable), _int(r.get("plan_selectable")),
                         _int(r.not_examinable), _int(r.get("plan_not_examinable")), _int(r.vst_information),
                         _int(r.not_eligible_7_2), _int(r.duplicates), _int(r.d_net_pos), _int(r.v_net_pos),
                         _int(r.both_pos)] + [_int(r[f"rules_1_{i}"]) for i in range(1, 7)]
                        + [_int(r.qualifiers), _int(r.ranked), _int(r.vst_ranked), _champion_cell(r)])
        out += ["The statuses of 7.2 (DATA.md part 2 decides selectable and not examinable; the plan's expectation "
                "beside), the duplicates (DEVIATIONS.md entry 5: scored, not ranked, counted once by multiple "
                "testing), and the qualification funnel of the selectable rows (7.3: rules 1 to k); the qualifiers of "
                "every status; the ranked rows (7.4); the family's champion:", "",
                _md(["Symbol", "Family", "Selectable", "Plan", "Not examinable", "Plan", "VST information",
                     "Not eligible", "Duplicates", "d net > 0", "v net > 0", "Both", "Rule 1", "1-2", "1-3", "1-4",
                     "1-5", "1-6", "Qualifiers", "Ranked", "VST ranked", "Champion"], rows), ""]
    return out


# the order of 9.1's list (each script against Supertrend, the filters against F0, E200 against F1, the controls,
# volume on breakouts, the exits, the two-trend-line test, our combinations, long only), in tradeiq3_secondary's
# names of the kinds; a kind not named here follows, in the file's order
KIND_ORDER = ("each script against Supertrend", "a filter against no filter", "the EMA against the SMA (C1)",
              "the controls against their script's main rule", "volume on breakouts (C5)",
              "the exits against X0 (C6)", "the script's own plan against its F0 x X0 x S2 row (C6)",
              "the two-trend-line test (claim 66, C3)", "our combinations against the scripts alone (C3, C6, C7)",
              "long only against both sides (C8)")


def _within(r: Mapping[str, object]) -> str:
    lv = str(r.get("level", "symbol"))
    if lv == "symbol+tf":
        return f"tf {r.get('tf', '')}"
    if lv == "symbol+script":
        return f"script {r.get('script', '')}"
    return "all"


def _pair_cell(r: Mapping[str, object], w: str) -> str:
    net = _frac(r.get(f"{w}_wins_net"), r.get(f"{w}_pairs"))
    return f"{net}, {_frac(r.get(f'{w}_wins_pdd'), r.get(f'{w}_pairs_pdd'))}"


def _comparisons_md(inp: Inputs) -> List[str]:
    wd = inp.get(COMPARISONS_WORDS)
    if not len(wd) or "kind" not in wd.columns:
        return ["## The comparisons of 7.12 (questions 1-3; 9.1)", ""] + \
            _not_yet(f"tradeiq3_secondary's `compare` writes {COMPARISONS_WORDS}")
    e = any(str(c).startswith(SEALED_PREFIXES) for c in wd.columns)
    out = []
    seen = list(dict.fromkeys(wd["kind"]))
    rank = {k: i for i, k in enumerate(KIND_ORDER)}
    for kind in sorted(seen, key=lambda k: (rank.get(k, len(KIND_ORDER)), seen.index(k))):
        g = wd[wd["kind"] == kind]
        out += [f"## {kind[0].upper() + kind[1:]} (7.12)", ""]
        qs = sorted({str(x) for x in g["question"] if str(x)}) if "question" in g.columns else []
        if qs:
            txt = "; ".join(qs)
            out += [f"The question{'s' if len(qs) > 1 else ''}: " + txt
                    + ("" if txt.endswith(("?", ")")) else "."), ""]
        head = ["Symbol", "Comparison", "Within", "Pairs", "d wins (net)", "d wins (P/DD)", "v wins (net)",
                "v wins (P/DD)", "Word", "dv wins (net, P/DD; information)", "d R14/yr (median, first vs against)",
                "v R14/yr (median)"] + (["e1 wins (net, P/DD; information)", "e2 wins (net, P/DD)"] if e else [])
        rows = []
        for r in g.to_dict("records"):
            row = [NAME.get(str(r.get("symbol")), str(r.get("symbol"))),
                   f"{r.get('token', '')} against {r.get('against', '')}", _within(r), _int(r.get("pairs")),
                   _frac(r.get("d_wins_net"), r.get("d_pairs")), _frac(r.get("d_wins_pdd"), r.get("d_pairs_pdd")),
                   _frac(r.get("v_wins_net"), r.get("v_pairs")), _frac(r.get("v_wins_pdd"), r.get("v_pairs_pdd")),
                   f"**{r.get('words', '')}**", _pair_cell(r, "dv"),
                   f"{_num(r.get('d_r14_per_year_median'))} vs {_num(r.get('d_base_r14_per_year_median'))}",
                   f"{_num(r.get('v_r14_per_year_median'))} vs {_num(r.get('v_base_r14_per_year_median'))}"]
            if e:
                row += [_pair_cell(r, "e1"), _pair_cell(r, "e2")]
            rows.append(row)
        out += [_md(head, rows), ""]
    un = inp.get(COMPARISONS_UNMATCHED)
    if len(un) and "kind" in un.columns:
        tal = un.groupby("kind").size().reset_index(name="rows")
        out += [f"Rows of a comparison without a counterpart in the grid (`{COMPARISONS_UNMATCHED}`):", "",
                _md(["Comparison", "Rows"], tal.values.tolist()), ""]
    return out


WAIVER_RULE = "a required window that is not examinable (data) cannot be passed"     # 3.7, word for word
REMAIN_WORDS = "pass the windows that remain"                                         # 3.7, word for word


def _waived_md(inp: Inputs) -> List[str]:
    """3.7's sentence beside the champions ("the champions of that symbol can at most 'pass the windows that remain',
    and RESULTS.md says so"): after both freezes, the required windows data_status.csv waives, per symbol; before
    them only where they will be named (3.4)."""
    lead = f"**The data rule's waived windows (3.7: {WAIVER_RULE}):**"
    if not inp.sealed_open:
        return [f"{lead} DATA.md part 2 names them (`{DATA_STATUS}`'s required_waived); these tables name them after "
                "both freezes (3.4: before them only DATA.md prints the data rule's decisions).", ""]
    st = inp.get(DATA_STATUS)
    if not len(st) or "required_waived" not in st.columns:
        return [f"{lead} not read: DATA.md part 2's `{DATA_STATUS}` with its required_waived column is not in the "
                "study folder.", ""]
    waived = waived_of(st)
    parts = []
    for s in SYMBOLS:
        w = waived.get(s, ())
        if w and set(w) >= set(REQUIRED[s]):
            parts.append(f"{NAME[s]}: {' and '.join(w)}, every window it must pass, so none remains to be passed and "
                         f"its champions' verdict is at most \"{EXAM_NONE}\", which is no pass")
        elif w:
            parts.append(f"{NAME[s]}: {' and '.join(w)}, so the champions of {NAME[s]} can at most \"{REMAIN_WORDS}\"")
    if not parts:
        need = "; ".join(f"{NAME[s]} {' and '.join(REQUIRED[s])}" for s in SYMBOLS)
        return [f"{lead} none. The data rule keeps every required window ({need}; `{DATA_STATUS}`'s required_waived "
                f"is empty), so no champion is held to \"{REMAIN_WORDS}\".", ""]
    return [f"{lead} " + "; ".join(parts) + f" (`{DATA_STATUS}`'s required_waived).", ""]


def _exam_md(ex: pd.DataFrame, inp: Inputs) -> List[str]:
    out = ["## The champions and the finalists, with their exam words (7.4, 7.6)", "",
           "The exam can catch a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R (7.8).", ""]
    q = inp.qual.set_index("vid")
    if not inp.roles:
        return out + ["No champion: no selectable row qualifies on either symbol (7.4: the answer is \"none\").", ""]
    rows = []
    for role, vid in inp.roles:
        r = q.loc[vid]
        rows.append([NAME[r.symbol], _int(r.champion_rank) if role != SEL.ROLE_VST else "-", role, r.family,
                     _code(vid), _num(r.dv_profit_dd, 3), _num(r.d_profit_dd, 3), _usd(r.d_net), _usd(r.v_net),
                     _usd(r.dv_net), _num(r.dv_r_per_trade, 3), _num(r.dv_r_per_year, 2), _num(r.dv_r14_per_year, 2)])
    head = "the frozen champions (FINALISTS.md)" if inp.frozen else "the would-be champions (not frozen yet)"
    out += [f"Per symbol, {head}, in 7.4's order (P/DD over dv at x1.0); the VST information champion is examined "
            "with them, never a finalist (1.4 question 5):", "",
            _md(["Symbol", "#", "Role", "Family", "Row", "dv P/DD", "d P/DD", "d net", "v net", "dv net",
                 "dv R / trade", "dv R / year", "dv R14 / year"], rows), ""]
    out += _waived_md(inp)
    if not len(ex):
        return out + _not_yet(f"the exam runs after both freezes, 3.6, 9.2 step 12: tradeiq3_exam's {EXAM_CSV}")
    rows = []
    for r in ex.to_dict("records"):
        rows.append([NAME.get(str(r["symbol"]), r["symbol"]), r["role"], _code(r["vid"]), r["window"],
                     _num(r["years"], 2), _txt(r["weight"]), f"**{r['word']}**", _usd(r["net"]), _num(r["profit_dd"]),
                     _int(r["trades"]), _num(r["r14_per_year"]), _num(r["matched_r14_per_year"]),
                     _num(r["r14_per_trade"], 3), _usd(r["bh_net"]), _usd(r["bh_max_dd"]), _num(r["bh_profit_dd"]),
                     _usd(r["bh_exposure_matched_net"]), _txt(r["against_bh"]),
                     "; ".join(x for x in (_txt(r["labels"]), _txt(r["notes"])) if x), _txt(r["verdict"])])
    out += ["Each window's length in years (7.6: P/DD >= 0.5 is not scaled by length, so it is a much stricter bar on a "
            "short window than on e1 or e2), its word (7.6: both legs at x1.0; the relative leg in R14 per year against "
            "the matched Supertrend row ST|tf|side|F0|X0|S2), the labels and notes beside it, buy-and-hold of 0.01 lot "
            "over the same window (net, max drawdown, P/DD) and the exposure-matched buy-and-hold (7.7), and the "
            "verdict (gold: e1 and e2; BTC: e1). e0 and the forward re-scores are information-weighted: they never turn "
            "a pass into a fail or the reverse.",
            "", _md(["Symbol", "Role", "Row", "Window", "Years", "Weight", "Word", "Net", "P/DD", "Trades", "R14/yr",
                     "Matched R14/yr", "R14/trade", "B&H net", "B&H max DD", "B&H P/DD", "B&H exposure-matched",
                     "Against B&H", "Labels and notes", "Verdict"], rows), ""]
    extra = ex[ex.word_x0.astype(str).str.len().gt(0) | ex.word_clean.astype(str).str.len().gt(0)]
    if len(extra):
        out += ["Information beside the words (7.6): gross of spread (x0), and without the trades across a hole or "
                "holding a flagged bar (3.7):", "",
                _md(["Row", "Window", "Word x0", "Net x0", "P/DD x0", "Word without them", "Net without them",
                     "P/DD without them", "Trades across holes left out", "Trades with a flagged bar left out"],
                    [[_code(r["vid"]), r["window"], _txt(r["word_x0"]), _usd(r["net_x0"]), _num(r["profit_dd_x0"]),
                      _txt(r["word_clean"]), _usd(r["net_clean"]), _num(r["profit_dd_clean"]),
                      _int(r["dropped_hole_clean"]), _int(r["dropped_flagged_clean"])]
                     for r in extra.to_dict("records")]), ""]
    return out


def _family_best_md(fb: pd.DataFrame) -> List[str]:
    out = ["## Each family's best row (7.11: the focus rows of the accounts)", ""]
    if not len(fb):
        return out + ["None.", ""]
    return out + [_md(["Symbol", "Family", "Row", "Role"],
                      [[NAME[r.symbol], r.family, _code(r.vid) if r.vid != "none" else "none", r.role]
                       for r in fb.itertuples(index=False)]), ""]


def _bh_md(bh: pd.DataFrame) -> List[str]:
    out = ["## Buy-and-hold of 0.01 lot on the run windows (7.7)", ""]
    if not len(bh):
        return out + _not_yet("run's buy_and_hold.csv")
    rows = []
    for s in [x for x in GRID_SYMBOLS if x in set(bh.symbol)]:
        for w in [x for x in S.RUN_WINDOWS if ((bh.symbol == s) & (bh.window == x)).any()]:
            g = bh[(bh.symbol == s) & (bh.window == w)]
            x = {float(c): r for c, r in zip(g.cost, g.itertuples(index=False))}
            if 1.0 in x:
                rows.append([NAME.get(s, s), w, _usd(x[1.0].bh_net), _usd(x[1.5].bh_net) if 1.5 in x else "-",
                             _usd(x[2.0].bh_net) if 2.0 in x else "-", _usd(x[1.0].bh_max_dd),
                             _num(x[1.0].bh_profit_dd)])
    return out + [_md(["Symbol", "Window", "Net x1.0", "Net x1.5", "Net x2.0", "Max DD", "P/DD"], rows), ""]


def _base_md(inp: Inputs, nr: pd.DataFrame) -> List[str]:
    out = ["## The base rate (7.7) and the reading of the passes against the null rate (7.8)", ""]
    base = inp.get(BASE_RATE)
    if not len(base):
        return out + _not_yet(f"tradeiq3_exam's {BASE_RATE}, after both freezes")
    rows = [[NAME.get(r.get("symbol"), r.get("symbol")), r.get("window", ""), r.get("rows", ""), _int(r.get("n")),
             _int(r.get("void")), _pct(r.get("passes_share")), _pct(r.get("beats_share")),
             _pct(r.get("makes_money_share")), _pct(r.get("fails_share")), _pct(r.get("null_share"))]
            for r in base.to_dict("records")]
    out += ["The same two legs and words for every row on every exam window it is examinable on, as shares of the rows "
            f"of each set with a word there (`{BASE_RATE}`; the C7 rows have no words on e1 and e2):", "",
            _md(["Symbol", "Window", "Rows", "With a word", "Void", PASSES, REL_ONLY, ABS_ONLY, FAILS,
                 "Null rate (7.8)"], rows), ""]
    if len(nr):
        rows = [[NAME[r.symbol], r.window, _int(r.champions), _int(r.passes), _num(r.expected_with_no_edge, 2),
                 _int(r.thin_passes), _int(r.void_left_out), _pct(r.qualifiers_pass_share),
                 _pct(r.non_qualifiers_pass_share)] for r in nr.itertuples(index=False)]
        out += ["The champions' passes against the rate expected with no edge at all (7.8: about one window in four; "
                "about one gold champion in twenty for both of gold's windows), void champions left out (7.5 item 2: "
                "a 'void (look-ahead)' result is void; they are counted beside), with the thin passes, and 7.7's test "
                "of whether the dv selection carries out of sample (the share of qualifiers that pass against the "
                "share of selectable rows that do not qualify and pass):", "",
                _md(["Symbol", "Window", "Champions examined", "Passes", "Expected with no edge", "Thin passes",
                     "Void champions left out", "Selectable qualifiers that pass",
                     "Selectable non-qualifiers that pass"], rows), ""]
    return out


def _claims_md(inp: Inputs) -> List[str]:
    out = ["## The claims (section 8)", ""]
    cw = inp.get(CLAIMS_WORDS)
    if not len(cw) or not {"claim", "symbol", "window", "word"} <= set(cw.columns):
        return out + _not_yet(f"the claims are computed with the exam, after both freezes, 3.4: tradeiq3_claims' "
                              f"{CLAIMS_WORDS}")
    main = cw[cw.trades_set == ALL_TRADES] if "trades_set" in cw.columns else cw
    tally = [[NAME.get(s, s), w, len(g)] + [int((g.word == x).sum()) for x in CLAIM_WORDS]
             + [int((~g.word.isin(CLAIM_WORDS)).sum())] for (s, w), g in main.groupby(["symbol", "window"], sort=False)]
    out += ["Per market and window, the claims by their word (8.1; all trades); the claim markets and e1 are "
            "information:", "",
            _md(["Market", "Window", "Claims"] + list(CLAIM_WORDS) + ["other (not computed, no verdict)"], tally), ""]
    cols = [(s, w) for (s, w), _g in main.groupby(["symbol", "window"], sort=False)]
    idx = {(str(r["claim"]), str(r["symbol"]), str(r["window"])): r for r in main.to_dict("records")}
    rows = []
    for n in sorted({str(x) for x in main["claim"]}, key=lambda x: (not x.isdigit(), int(x) if x.isdigit() else 0, x)):
        rows.append([n] + [str(idx[(n, s, w)]["word"]) if (n, s, w) in idx else "" for s, w in cols])
    out += [_md(["Claim"] + [f"{NAME.get(s, s)} {w}" for s, w in cols], rows), "",
            f"Claims {' and '.join(COST_CLAIMS)} compare costs; 4.3: \"{COST_CLAIMS_NOTE}\"", ""]
    held = main[(main.word == IN_PART)] if "detail" in main.columns else main.iloc[0:0]
    if len(held):
        out += ["The claims that hold in part, and their parts:", ""] + \
               [f"- claim {r['claim']}, {NAME.get(r['symbol'], r['symbol'])} {r['window']}: {r['detail']}"
                for r in held.to_dict("records")] + [""]
    other = cw[cw.trades_set != ALL_TRADES] if "trades_set" in cw.columns else cw.iloc[0:0]
    if len(other):
        tally = [[NAME.get(s, s), w, ts, len(g)] + [int((g.word == x).sum()) for x in CLAIM_WORDS]
                 for (s, w, ts), g in other.groupby(["symbol", "window", "trades_set"], sort=False)]
        out += ["The same without the trades that hold a flagged bar or span a hole (3.7, information):", "",
                _md(["Market", "Window", "Trades", "Claims"] + list(CLAIM_WORDS), tally), ""]
    return out


def _placebo_note(r: Mapping[str, object]) -> str:
    """A placebo.csv line's note: the word of a window the row is not examinable on, and tradeiq3_secondary's note
    ('void (look-ahead)' on a void champion's lines)."""
    parts = [] if _truthy(r.get("examinable", "True")) else [_txt(r.get("word", ""))]
    return "; ".join(x for x in parts + [_txt(r.get("note", ""))] if x)


def _transfer_md(inp: Inputs, tt: pd.DataFrame) -> List[str]:
    out = ["## The transfer check and the placebo entries (7.10, information-weighted)", ""]
    ver = inp.get(TRANSFER_VERDICTS)
    if not len(ver):
        out += _not_yet("tradeiq3_secondary's `transfer`, after both freezes and the exam")
    else:
        out += ["Every champion unchanged on the six transfer markets over tr, in R; it generalises when its total R "
                f"is above 0 at x1.0 and at x2.0 on at least {TRANSFER_MIN} of the 6 markets ({TRANSFER_MIN} of 5 "
                "where US30m cannot be examined). A champion the exam made void (look-ahead) is transferred all the "
                "same, and its note says so (7.5 item 2: its result is void):", "",
                _md(["Champion", "Role", "Markets examined", "R > 0 at both costs", "Verdict",
                     "Generalises without the trades with a flagged bar", "Not examined", "Note"],
                    [[_code(r.get("from_id")), r.get("role", ""), r.get("examined", ""), r.get("positive", ""),
                      r.get("word", "") or r.get("generalises", ""), r.get("generalises_without_flagged", ""),
                      r.get("not_examined", ""), _txt(r.get("note", ""))] for r in ver.to_dict("records")]), ""]
    if len(tt):
        out += ["Per champion and market (7.10: the matched Supertrend row's R14 per year beside the champion's; each "
                "market also without the trades that hold a flagged bar, at x1.0 and x2.0):", "",
                _md(["Champion", "Market", "From", "R x1.0", "R x2.0", "R14/yr", "Matched ST R14/yr", "Trades",
                     "R x1.0 without flagged", "R x2.0 without flagged", "Label", "Note"],
                    [[_code(r.from_id), NAME.get(r.market, r.market), str(r.start)[:10], _num(r.r_total, 1),
                      _num(r.r_total_x2, 1), _num(r.r14_per_year), _num(r.matched_r14_per_year), _int(r.trades),
                      _num(r.r_total_without_flagged, 1), _num(r.r_total_without_flagged_x2, 1), r.label,
                      _txt(r.note)] for r in tt.itertuples(index=False)]), ""]
    pl = inp.get(PLACEBO_FILE)
    if len(pl):
        out += ["The placebo entries (7.10): 1,000 sets of one placebo trade per real trade; p = (1 + the sets with "
                "total R14 at or above the row's) / 1,001; beside them whether the real trades' total R14 is "
                "results_run.csv's (dv) and the exam's (its windows), and the note of a void champion:", "",
                _md(["Role", "Row", "Window", "Examinable", "Real trades", "Real R14 total", "p", "Placebo median",
                     "5th percentile", "95th percentile", "Matches run", "Matches exam", "Note"],
                    [[r.get("role", ""), _code(r.get("vid")), r.get("window", ""), r.get("examinable", ""),
                      _int(r.get("real_trades")), _num(r.get("real_r14_total"), 1), _num(r.get("p"), 3),
                      _num(r.get("placebo_r14_median"), 1), _num(r.get("placebo_r14_p05"), 1),
                      _num(r.get("placebo_r14_p95"), 1), _txt(r.get("matches_run", "")) or "-",
                      _txt(r.get("matches_exam", "")) or "-", _placebo_note(r)] for r in pl.to_dict("records")]), ""]
    elif inp.sealed_open:
        out += _not_yet("tradeiq3_secondary's `placebo`")
    return out


def _mt_md(inp: Inputs) -> List[str]:
    out = ["## Multiple testing (7.9) and the cumulative count", ""]
    mt, cum = inp.get(MT_FILE), inp.get(CUMULATIVE_FILE)
    if len(mt) or len(cum):
        out += [f"As tradeiq3_secondary's `multiple-testing` computed them (`{MT_FILE}`, `{CUMULATIVE_FILE}`): the "
                "report computes none of 7.9 and checks both files against 7.9's settings and the study's own files "
                "(the checks section).", ""]
    if len(mt):
        rows = [[NAME.get(r.get("symbol"), r.get("symbol")), r.get("test", ""), r.get("universe", ""),
                 r.get("benchmark", ""), r.get("role", ""), _code(r.get("vid")), _int(r.get("N")),
                 _int(r.get("T_weeks")), _int(r.get("B")), _txt(r.get("block")), _txt(r.get("seed")),
                 _num(r.get("spa_p"), 3), _num(r.get("rc_p"), 3), _num(r.get("dsr"), 3), _num(r.get("dsr_null"), 3)]
                for r in mt.to_dict("records")]
        out += ["dv's weekly P/L at x1.0 (weeks from Saturday 00:00 UTC): Hansen's SPA and White's Reality Check "
                "(7.9: studentised, stationary bootstrap, a mean block of 8 weeks, 5,000 resamples, seed 20261128; "
                "the values the file records beside) and the deflated Sharpe on the raw weekly Sharpe (N every row "
                "run on the symbol, a duplicate counted once; the null variance 1 / (T - 1) beside):", "",
                _md(["Symbol", "Test", "Universe", "Benchmark", "Role", "Row", "N", "Weeks", "Resamples", "Block",
                     "Seed", "SPA p", "Reality Check p", "DSR", "DSR (null variance)"], rows), ""]
    else:
        out += _not_yet(f"tradeiq3_secondary's `multiple-testing` writes {MT_FILE}")
    if len(cum):
        rows = [[r.get("study", ""), NAME.get(r.get("symbol"), r.get("symbol")), _int(r.get("count")),
                 r.get("unit", ""), r.get("source", ""), r.get("how", ""), r.get("status", ""),
                 _code(r.get("best_vid")) if _txt(r.get("best_vid")) else "", _num(r.get("dsr_null"), 3)]
                for r in cum.to_dict("records")]
        out += ["How many rules and designs have been run on XAUUSDm and BTCUSDm, each count read from its study's "
                "own files; the searches not counted row by row are listed, so the total is a lower bound. This is "
                "the fourth study of its kind on the same two markets. Beside the totals, the deflated Sharpe of this "
                "study's best row at that N with the null variance, for information:", "",
                _md(["Study", "Symbol", "Count", "Unit", "Source", "How", "Status", "Best row", "DSR (null variance)"],
                    rows), ""]
    elif len(mt):
        out += _not_yet(f"tradeiq3_secondary's `multiple-testing` writes {CUMULATIVE_FILE}")
    return out


def _compare_md(cmp_: pd.DataFrame, missing: Sequence[str], inp: Inputs) -> List[str]:
    out = ["## Compared with studies 1-3, round 2, the bots' designs and buy-and-hold (7.11)", ""]
    out += ["The comparison page's $2,000 accounts at x1.0 (`backtest_results/compare/data/`), on the page's "
            + ("windows 8y, 5y, new and 1y." if inp.sealed_open else
               "windows 5y and 1y (8y and new hold the sealed windows: they are shown after both freezes)."), ""]
    r2 = ("frozen" if S.round2_frozen() else "round 2 is abandoned (a valid ABANDONED.md, 3.3)"
          if S.abandoned(S.ROUND2_DIR) else "not frozen yet")
    out += [f"Round 2's FINALISTS.md: {r2}.", ""]
    if missing:
        out += ["Not exported yet: " + "; ".join(missing) + ".", ""]
    for (s, w), g in (cmp_.groupby(["symbol", "window"], sort=False) if len(cmp_) else []):
        rows = [[r.what.split(":")[0], r.label, r.role, r.exam or "-", r.sample or "-", _usd(r.net_usd),
                 _num(r.return_pct, 1), _num(r.cagr_pct, 1), _num(r.max_dd_pct, 1), _num(r.p_dd), _int(r.trades),
                 _num(r.profit_factor), _num(r.sharpe_w)] for r in g.itertuples(index=False)]
        out += [f"**{NAME.get(s, s)}, {w}:**", "",
                _md(["Source", "Row", "Role", "Exam", "Sample", "Net", "Return %", "CAGR %", "Max DD %", "P/DD",
                     "Trades", "PF", "Sharpe"], rows), ""]
    return out


def _checks_md(checks: Sequence[Mapping[str, object]]) -> List[str]:
    out = ["## Checks (the report's own computation of the words other modules wrote, and its checks of their files)",
           ""]
    if not checks:
        return out + ["None yet: the files they check do not exist.", ""]
    return out + [_md(["Check", "Result", "Where they differ"],
                      [[c["check"], "agrees" if c["result"] else "**DIFFERS**", c.get("detail", "")]
                       for c in checks]), ""]


def results_tables_md(inp: Inputs, t: Mapping[str, pd.DataFrame], checks: Sequence[Mapping[str, object]] = (),
                      missing: Sequence[str] = ()) -> str:
    """RESULTS_TABLES.md from the report's tables (``report``)."""
    state = ("both studies are frozen: the sealed windows' files are read" if inp.sealed_open else
             "before both freezes: only d, v, dv, cw, cw-a, cw-b and what is computed on them are read (3.3, 3.4)")
    o = ["# TradeIQ video 3 (the Supertrend family): the tables of RESULTS.md", "",
         f"Written by `python -B -m backtesting.research.tradeiq3 report` on {_now()} UTC from the files of `run`, "
         f"`select`{', `freeze`' if inp.frozen else ''} and, where they exist, the exam, the claims, the secondary "
         f"checks and the comparison page ({state}). Per 0.01 lot after Exness costs (no swap), x1.0 unless named; "
         "every window one continuous run that starts flat (the exam windows: the data rule's runs, 3.7). The words "
         "are the plan's (7.6, 7.7, 7.12, 8.1), as the modules that compute them wrote them. PREREG 9.1 lists what "
         "RESULTS.md covers; RESULTS.md is written from these tables.", ""] + [n for x in inp.notes for n in (x, "")]
    bad = [c for c in checks if not c["result"]]
    if bad:
        o += [f"**{len(bad)} check(s) differ:** " + "; ".join(str(c["check"]) for c in bad) + " (see the checks).",
              ""]
    o += _counts_md(t["counts"])
    o += _comparisons_md(inp)
    o += _exam_md(t["exam"], inp)
    o += _family_best_md(t["family_best"])
    o += _bh_md(inp.bh)
    o += _base_md(inp, t["null_rate"])
    o += _claims_md(inp)
    o += _transfer_md(inp, t["transfer"])
    o += _mt_md(inp)
    o += _compare_md(t["compare"], missing, inp)
    o += ["## The caveats (the plan's own sentences)", ""] + [f"- {txt} ({sec})" for sec, txt in CAVEATS] + [""]
    o += _checks_md(checks)
    o += ["## Files", "", ", ".join(f"`{v}`" for v in OUT_FILES.values()) + "; the inputs: run's `grid.csv`, "
          "`results_run.csv`, `buy_and_hold.csv`, `run_info.csv`; select's `qualification.csv` and `FINALISTS.md`; "
          f"tradeiq3_secondary's `{COMPARISONS}`, `{COMPARISONS_WORDS}`, `{COMPARISONS_UNMATCHED}`, `{MT_FILE}`, "
          f"`{CUMULATIVE_FILE}`, `{PLACEBO_FILE}`, `{TRANSFER_FILE}`, `{TRANSFER_VERDICTS}`; tradeiq3_exam's "
          f"`{EXAM_CSV}`, `{BASE_RATE}`, `rescore_<w>.csv`; tradeiq3_claims' `{CLAIMS_WORDS}`, `{CLAIMS_CSV}`, "
          f"`{CLAIMS_E1_CSV}`; DATA.md part 2's `{DATA_STATUS}` (after both freezes); the "
          "comparison page's data.", ""]
    return "\n".join(_numbered(o))


# ───────────────────────────── the command ─────────────────────────────

def report(study_dir: Optional[Path] = None, compare_dir: Optional[Path] = None,
           modules: Optional[Mapping[str, object]] = None, log=print) -> Dict[str, pd.DataFrame]:
    """
    ``report``: the tables of RESULTS.md (PREREG 9.1) -> RESULTS_TABLES.md and the report_*.csv files. Reads only
    files (module docstring); before both freezes only the run windows and what is computed on them, and it refuses
    when a sealed window's file exists then (3.3, 3.6). ``compare_dir`` (default ``COMPARE_DIR``, read at each call)
    is the comparison page's data; ``modules`` the rule modules whose code is compared with run_info.csv's.
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    compare_dir = Path(COMPARE_DIR if compare_dir is None else compare_dir)
    inp = read_inputs(study_dir, modules)
    t: Dict[str, pd.DataFrame] = {"counts": counts_table(inp.grid, inp.qual)}
    t["exam"], exam_checks = champions_exam(inp)
    t["family_best"] = family_best(inp.qual)
    t["null_rate"] = null_rate(t["exam"][t["exam"].source == EXAM_CSV], inp.get(BASE_RATE))
    t["transfer"] = transfer_table(inp.get(TRANSFER_FILE))
    t["compare"], missing = compare_table(compare_dir, inp.sealed_open)
    parts = pd.concat([inp.get(CLAIMS_CSV), inp.get(CLAIMS_E1_CSV)], ignore_index=True)   # cw's parts, e1's
    checks = (comparisons_checks(inp) + mt_checks(inp) + cumulative_checks(inp) + exam_checks
              + waiver_checks(inp.get(EXAM_CSV), inp.get(DATA_STATUS))
              + claims_checks(parts, inp.get(CLAIMS_WORDS))
              + transfer_checks(t["transfer"], inp.get(TRANSFER_VERDICTS)) + placebo_checks(inp.get(PLACEBO_FILE)))
    t["checks"] = pd.DataFrame(checks, columns=["check", "result", "detail"])
    for k, name in OUT_FILES.items():
        D.write_csv(t[k], study_dir / name)
    D.write_text(results_tables_md(inp, t, checks, missing), study_dir / REPORT_MD)
    bad = int((~t["checks"].result.astype(bool)).sum()) if len(t["checks"]) else 0
    log(f"report -> {study_dir / REPORT_MD} ({len(checks)} checks, {bad} differ)")
    return t


def main(argv: Optional[Sequence[str]] = None) -> int:
    """``report`` (the driver is to hand it here with the command's name first)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog="python -B -m backtesting.research.tradeiq3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("report", help="PREREG 9.1: the tables of RESULTS.md -> RESULTS_TABLES.md")
    p.add_argument("--study-dir", type=Path, default=None, help="default backtest_results/tradeiq_supertrend")
    p.add_argument("--compare-dir", type=Path, default=None, help="default backtest_results/compare/data")
    a = ap.parse_args(argv)
    try:
        report(a.study_dir, a.compare_dir)
    except (ReportError, S.SealedError, D.GridError, D.CodeChangedError, AssertionError) as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
