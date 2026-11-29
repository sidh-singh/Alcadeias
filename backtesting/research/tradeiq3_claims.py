"""
TradeIQ video 3 (the Supertrend family, study 4): the video's claims (PREREG section 8), the claim-market rows'
tables (6.11) and the fixed-trade x2 figure beside every claim that reads x2.0 (4.3).

    python -B -m backtesting.research.tradeiq3 claims [--study-dir DIR] [--no-e1] [--partial] [--allow-code-change]
    python -B -m backtesting.research.tradeiq3_claims claims [...]                         # the same, directly

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; read with ``DEVIATIONS.md``). The driver
(``tradeiq3.py``) hands ``claims`` here (``main(["claims"] + args)``, as it hands ``select`` and ``freeze`` to
``tradeiq3_select``). What this module implements:

* 8.1, how a claim is graded: the video's window ``cw`` (2021-01-01 to 2026-11-01) per market, its halves ``cw-a`` and
  ``cw-b``; the video's rows V(s) = s|4H|LS|F0|X0|S2, K(s) (his filter row; PMAX's K7 is LO with D50), V1H(s) and
  VLO(s), all S2 rows, so their R is their R14 (4.4); the statistics in R (R per trade, total R, R per year over the
  window's length, PF = gross R won / gross R lost, the win rate, the mean winner and loser, a trade's year its exit's,
  holding time = exit fill - entry fill, one market-year figure: the video's pooled count / 64.15 against ours, the
  count on the window / its years; trades per week and per month); the tolerance classes F (within 25% of the
  video's figure and on the same side of its boundary), B (inside the stated bound or range), D (the strict
  inequality, or <= / >= where the row writes it), Z (flat, flat or negative, break-even, about nothing, just above
  water, about the same), O (Spearman's rank correlation above 0), M (most = 4 of the 6; all six = 6 of 6; most of
  another set = more than half; a part that cannot be tested counts as not holding), E (8.3) and C; every F figure
  with its 95% interval (2,000 bootstrap resamples of each row's trades, seeded with
  ``numpy.random.default_rng([20261129, crc32(row id), crc32(window)])``; a count's exact Poisson interval) and the
  word "consistent (within noise)" where the figure misses but its interval holds the video's; a ratio or share with
  no positive denominator "cannot be tested here (denominator not above 0)"; the verdict words per part and the
  claim's word per market ("holds", "holds or is consistent (within noise)", "holds in part", "does not hold").
* 8.2, every claim one by one (``CLAIMS``: 1-68, each with the plan's rows, test and markets and its grader). Gold
  and BTC are graded; the claim markets (EURUSDm, GBPUSDm, USDJPYm, USTECm; 6.11) are information. After both freezes
  the same table on ``e1`` is information (8.1).
* 8.3, the episodes, and the measurements that need the ports or the markets: the rule modules' claim extras (claims
  12, 26, 27, 42, 48, 49, 55, 56, 57 and 58; ``EXTRAS``), called with this module's evidence, one market at a time.
  Claims 33 and 66 are graded by the modules' pure graders (``rmi.claim33_part``, ``combo.claim66_grade``) on the PFs
  of run's own rows (``GRADERS``).
* 8.4, the statements settled by the code (the modules' ``code_facts()``; PPST's, SMB's and VST's from the plan's text,
  which the porting notes confirm), and 8.5, what cannot be tested here.
* 6.11 and 7.11, the claim rows' R tables per market (``market_tables``): V and K of ST and the six on every market,
  and V1H and VLO on gold and BTC, on ``cw`` and its halves (and on ``e1`` for gold, BTC, EURUSDm, GBPUSDm and
  USDJPYm): trades, win rate, PF, R per trade, R per year, R per year at x2.0 with the fixed-trade figure and
  ``x2_same``, and the trades that hold a flagged bar of 3.7 or span a hole; every table also without those trades
  (information); the trades that hold a flagged bar listed.
* 4.3, the fixed-trade x2 figure: V(s) re-executed at x1.0 through its rule module and the shim's ``run_exec3``,
  checked trade for trade against run's trades file, then the shim's ``fixed_x2_trades``; its figure and ``x2_same``
  are shown beside every part that reads x2.0 (claims 7, 14, 16, 23, 28, 36, 37, 43 and 50). The verdicts use the x2.0
  run.

When (3.4, 3.6, 9.2 step 12): the claims are computed with the exam, after both freezes. ``claims`` calls the shim's
``require_both_frozen`` first and refuses before both FINALISTS.md files are frozen, although ``cw`` lies inside the
open span: 3.4's table says "The claim verdicts (section 8): not computed" before both freezes. It loads and scores
only through the shim's guarded entry points (``load3``, ``Context3``, ``run_exec3``, ``run_runs3``,
``scores_runs3``, ``fixed_x2_trades``, ``flagged_bars``, ``window_span3``); the static scan
(``tests/test_tradeiq3_static.py``) reads this file like every study 4 module.

What it reads: run's files (``grid.csv``, ``results_run.csv``, ``trades_cw.csv.gz``, ``trades_cw-a.csv.gz``,
``trades_cw-b.csv.gz``, ``run_info.csv``), DATA.md's ``holes.csv``, ``data_rows.csv`` (3.5: a claim row that is not
examinable on a window is not read there; in an M part its script counts as not holding) and, for e1's runs under the
data rule of 3.7, ``data_runs.csv``, each of which FINALISTS.md must record with a matching sha256 (``data_files``: a
DATA.md file FINALISTS.md records must exist; on the study folder both are required, and every claim row must have
its line in them); the code, which must be run's (``run_info.csv``'s blob ids and versions, unless
``allow_code_change``); and the markets, loaded by ``load3`` to 2026-11-13 as ``run`` loaded them
(``tradeiq3.RUN_END``), one at a time, for the extras, the fixed-trade x2 figure, the flagged bars and the e1 runs.
It loads gold's and BTC's whole M1 history, so it runs through the lock for memory-heavy jobs (``heavy.sh``), as
``run`` and ``exam`` do (3.6).

What it writes (the study folder): ``claims.csv`` (every part on cw, every trade set; ``boundary`` is an F part's
boundary of 8.1, ``figures`` a JSON of the part's figures with each sample it read as [row id, window, cost]),
``claims_e1.csv`` (the same on e1, information), ``claims_words.csv`` (every claim's word per market, window and
trade set, with whether it is information), ``claims_tables.csv`` (the claim rows per market in R, 6.11 and 7.11),
``claims_flagged.csv`` (the claim rows' trades that hold a flagged bar), ``results_claims_e1.csv`` and
``trades_claims_e1.csv.gz`` (the claim rows on e1 in run's formats) and ``CLAIMS.md``.

The evidence (``Evidence3``) and the protocol of the extras
-------------------------------------------------------------
``Evidence3`` holds the results rows and the trades of one claim window (``cw`` with its halves, or ``e1``), the
markets' flagged bars, the fixed-trade x2 trades, the holes and the extras' rows. It gives the rule modules' extras
the protocol they read (their docstrings): ``ev.symbols`` (the markets; an extra is called with one market at a time,
``ev.only(symbol)``), ``ev.context(symbol)`` (the shim's ``Context3`` of that market from the data start, loaded to
2026-11-13), ``ev.windows`` (``("cw",)``, or ``("e1",)`` for the information table) and ``ev.span(window, symbol)``
(``tradeiq3_market.window_span3``). A row an extra returns must be of its claim, its market and a window of the
evidence, and its start and end must lie inside that window (``ClaimWindowError``).

The readings where the plan is silent are ``READINGS`` (for DEVIATIONS.md, before the claims run).
"""

from __future__ import annotations

import argparse
import copy
import gc
import hashlib
import inspect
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

from . import tradeiq2 as D2
from . import tradeiq2_market as M
from . import tradeiq3 as D
from . import tradeiq3_data as DATA
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C
from . import tradeiq3_select as SEL

NAN = math.nan
GOLD, BTC = S.GOLD, S.BTC
SYMBOLS = S.SYMBOLS                                       # 8.2's "G, B": the graded markets
CLAIM_SYMBOLS = S.CLAIM_SYMBOLS                           # 6.11: information
GRID_SYMBOLS = D.GRID_SYMBOLS
FX = ("EURUSDm", "GBPUSDm", "USDJPYm")                    # claims 18 and 64: the three pairs pooled
NASDAQ = "USTECm"                                         # claims 18, 24, 30, 39, 52: the NASDAQ (no S&P 500, 8.5)
SIX = ("ppst", "rmi", "ps", "pmax", "smb", "vst")         # 1.1: "the six"
SEVEN = ("st",) + SIX                                     # 6.11: ST and the six
NAME = {"st": "ST", "ppst": "PPST", "rmi": "RMI", "ps": "PS", "pmax": "PMAX", "smb": "SMB", "vst": "VST",
        "at": "AT", "combo": "COMBO"}
MARKET_NAME = dict(D.NAME)

CLAIM_WINDOW = "cw"                                       # 8.1: the video's window
HALVES = ("cw-a", "cw-b")                                 # 8.1: the halves, each its own run
CW_WINDOWS = (CLAIM_WINDOW,) + HALVES
INFO_WINDOW = "e1"                                        # 8.1: after both freezes, the same table on e1 (information)
RUN_END = D.RUN_END                                       # 3.3: the markets as run loaded them, to 2026-11-13
COSTS = S.COSTS                                           # 4.3: x1.0, x1.5, x2.0
FIXED = "fixed x2"                                        # 4.3: the x1.0 trades with every spread they paid doubled

# 8.1's numbers
F_TOL = 0.25                     # class F: |ours / the video's - 1| <= 0.25
LEVEL = 0.95                     # the 95% interval
BOOT = 2000                      # 2,000 bootstrap resamples of the trades
BOOT_SEED = 20261129             # numpy.random.default_rng([20261129, crc32(row id), crc32(window)])
VIDEO_MARKET_YEARS = 64.15       # "its figure / 64.15 (11 markets x 5.832 years)"; 8.2 gives the divided figures
WEEK_DAYS = 7.0                  # trades per week = trades on cw / (cw's days / 7)
MONTH_DAYS = 30.4375             # trades per month = trades on cw / (cw's days / 30.4375)
Z_SHARE = 0.25                   # class Z: 0.25 x the row's R per year (pro-rated), 0.25 x R(longs)
PF_NOTHING = (0.9, 1.1)          # class Z: a PF is "about nothing" in [0.9, 1.1]
PF_JUST_ABOVE = (1.0, 1.1)       # class Z: "just above water" in (1.0, 1.1]
SAME_HALVES = 1.25               # class Z: two halves "about the same" when the larger PF / the smaller <= 1.25
MOST_OF_SIX = 4                  # class M: "most" of the six is at least 4 of the 6
YEAR_DAYS = S.YEAR_DAYS          # 4.6: a window's years are its calendar days / 365.25
DAY = S.DAY
EARLY_HOURS = S.EARLY_LOSER_HOURS    # 4.6: early_losers, losers held less than 48 hours (claim 5)
BEST = 5                         # 8.2: the five best trades (claims 8, 16, 21, 38, 56)
SKIP_DRAWS = 1000                # claim 56 (b): 1,000 random-skip draws (the SMB module's extra)
CLAIM10_HALF = (0.375, 0.625)    # claim 10: "about half" (study 1's DEVIATIONS 31)
CLAIM16_TRADES = 37              # claim 16: "at least 37 trades (200 x 2 / 11)"
CLAIM17_BTC = 1.7                # claim 17: on the coins PF above 1.7
CLAIM17_GOLD = (1.4, 2.8)        # claim 17: on gold between 1.4 and 2.8
CLAIM21_SHARE, CLAIM21_MIN = 0.5, 3   # claim 21: overlap for at least half the shorter interval; at least 3 of 5
CLAIM22_STREAK = 10              # claim 22: ten losses in a row
CLAIM28_MONTH = (2.0, 3.0)       # claim 28: two or three trades a month
CLAIM40_LONGS = 0.75             # claim 40: "nearly all": R(longs) >= 0.75 x total R
CLAIM43_MAX = 0.5                # claim 43: less than half of ST's trades
CLAIM50_MAX = 1.0 / 3.0          # claim 50: less than a third of ST's trades
CLAIM51_RATIO = 6.0              # claim 51: the mean winner more than six times the mean loser
CLAIM13_ORDER = {"ppst": 2.2, "rmi": 2.5, "ps": 2.7, "pmax": 3.4, "smb": 4.4, "vst": 12.9}    # claim 13

# the verdict words of 8.1
HOLDS = "holds"
CONSISTENT = "consistent (within noise)"
NOT_HOLD = "does not hold"
CANNOT = "cannot be tested here"
HOLDS_OR_CONSISTENT = "holds or is consistent (within noise)"
IN_PART = "holds in part"
NOT_COMPUTED = "not computed"
NO_VERDICT = "information (no verdict)"
DENOMINATOR = "denominator not above 0"

# the trade sets: every claim on all trades; as information also without the trades that hold a flagged bar (3.7,
# 6.11) and without those across a hole of more than an hour (3.7)
ALL_TRADES = "all trades"
NO_FLAGGED = "without the trades that hold a flagged bar"
NO_HOLES = "without the trades across a hole"
TRADE_SETS = (ALL_TRADES, NO_FLAGGED, NO_HOLES)

# class F's boundaries (8.1): 1 for a PF or a ratio of two positive quantities, 0 for an amount of R, 0.5 for a share
# the video states as "more than half" or "less than half"; counts, rates and other shares have none
BOUNDARY = {"pf": 1.0, "ratio": 1.0, "r": 0.0, "half": 0.5, "none": None}

PART_COLUMNS = ("claim", "part", "symbol", "window", "trades_set", "rows", "test", "class", "ours", "video",
                "boundary", "lo", "hi", "interval", "unit", "shown", "holds", "verdict", "information", "in_word",
                "fixed_x2", "x2_same", "note", "start", "end", "source", "figures")
WORD_COLUMNS = ("claim", "symbol", "window", "trades_set", "word", "testable", "parts", "information", "detail")
FLAGGED_COLUMNS = ("vid", "window", "cost", "entry_time", "exit_time", "side", "r", "reason")
EXTRA_KEYS = ("claim", "part", "symbol", "window", "rows", "test", "class", "holds", "verdict", "note", "start",
              "end", "information")

CLAIMS_CSV = "claims.csv"
CLAIMS_E1_CSV = "claims_e1.csv"
WORDS_CSV = "claims_words.csv"
FLAGGED_CSV = "claims_flagged.csv"
RESULTS_E1 = "results_claims_e1.csv"
TRADES_E1 = "trades_claims_e1.csv.gz"
CLAIMS_MD = "CLAIMS.md"
CLAIMS_FILE = "backtesting/research/tradeiq3_claims.py"

READINGS = (
    "8.1 one market-year figure: ours is the count on the window / the window's length in years (its calendar days / "
    "365.25, the results' years column: 5.8316 on cw, which 8.1 rounds to 5.832), as r_per_year is (4.6)",
    "8.1 statistics in R over the trades with a finite R (4.4: 'Verdict statistics in R count only trades with a "
    "finite R'); trade counts (per market-year, week and month; trades / ST's trades) over every trade; on the S2 "
    "rows the claims read every trade has a finite R",
    "8.1 the win rate and the other percentages of the video as shares in [0, 1] (30% = 0.30)",
    "8.1 class F's boundary: 1 for every PF and every ratio of two positive quantities (R per trade, R per year, "
    "trade counts, claim 14's median ratio); 0 for amounts of R (R per trade, R per year, the mean winner); 0.5 for "
    "the shares claims 7 and 37 name; none for other shares and rates, counts, the losing streak and its span; "
    "'on the same side' is strict, so a figure exactly on the boundary is on neither side",
    "8.1 the bootstrap: per row rng.integers(0, n, size=(2000, n)) with numpy.random.default_rng([20261129, "
    "crc32(row id), crc32(window)]); a row's x1.0, x2.0 and fixed-trade copies on one window share that seed (the "
    "same id and window), so copies of equal length draw the same positions (paired); a part of several rows draws "
    "each row on its own and combines them draw by draw (pooled parts concatenate them); a draw whose figure does "
    "not exist (a denominator not above 0) is left out of the percentiles and counted; the percentiles are numpy's "
    "linear rule with infinite figures kept in order",
    "8.1 a count's interval is the exact Poisson (Garwood) 95% interval of the count, divided as the figure is "
    "(by the years, the weeks or the months); a ratio of two counts (trades / ST's trades, claims 23, 43 and 50) "
    "takes the exact conditional interval: Clopper-Pearson of k1 / (k1 + k2), turned into k1 / k2 (both rows on one "
    "market and window); a bootstrap of the trades keeps their number and would give no interval",
    "claim 62's longest losing streak (F, 20): the bootstrap draws the trades in drawn order (8.1's i.i.d. model); "
    "its span in years has no interval (a resampled sequence has no times), so that part is 'holds' or 'does not "
    "hold'",
    "a year's R (claims 11, 20, 31, 45, 62) is the R of the trades that exit in it (8.1), tested only where the whole "
    "calendar year lies inside the window (cw: 2022, 2024 and 2025; on e1 none, so those parts cannot be tested "
    "there); Z pro-rates the row's R per year on the evidence's window by the year's days / 365.25",
    "'all six' (claims 15, 16 with its two pooled parts, 17, 19 (a), 22 (b)) is one part per test, holding at 6 of "
    "6; 'most' (claims 20, 21, 68) is 4 of 6; 'more than half' (claims 66, 67) of their pairs; in each a script (or "
    "pair) whose part cannot be tested counts as not holding and their number is reported (8.1, class M); claim 19 "
    "(b)'s 'the five other than VST' is 5 of 5; claim 18's 'the five other than VST' and 'the five other than PS' "
    "are one part per script, as 8.2 names each",
    "claim 21: two trades overlap when their holding intervals [entry fill, exit fill] overlap, strictly, for at "
    "least half of the shorter one; sides are not compared; a script with fewer than five trades uses all of them",
    "'the highest' / 'the lowest of the six' (claims 36, 39, 52) is strict against each of the other five",
    "claim 13's order: Spearman's rank correlation (average ranks) of the six R per trade with the video's order "
    "PPST < RMI < PS < PMAX < SMB < VST; it needs all six R per trade",
    "claim 14: each ratio is R per year(s) / R per year(ST) on one market and cost; the fixed-trade figure is the "
    "median of the six fixed-trade ratios",
    "claim 16's pooled information: per script the trades on gold and BTC together >= 37 and R > 0 on each; two "
    "information parts (6 of 6)",
    "claims 18 and 64's pooled FX: the trades of EURUSDm, GBPUSDm and USDJPYm together (R needs no conversion, 2.1)",
    "claim 40: 'nearly all' is a share of total R, so it needs total R > 0 (8.1); its Z part needs R(longs) > 0; the "
    "longest streak is reported (information)",
    "claims 25, 39, 41 and 59: the video's market counts cannot be tested (8.5); R > 0 on gold and on BTC is reported "
    "beside them as information",
    "claims 33 and 66 are graded by the modules' own pure graders (tradeiq3_rules_rmi.claim33_part, "
    "tradeiq3_rules_combo.claim66_grade) on the PFs of run's rows (the runs the modules' executing extras would "
    "repeat), so they are also computed on the trade sets; claim 67's pairs are built from 8.2's tokens (4H, F0, LS "
    "and LO; X0 against XT2 and XT3 for ST and the six, and against SNP-M and SMB-X1), R14 per year from the trades",
    "the other extras (claims 12, 26, 27, 42, 48, 49, 55, 56, 57, 58) are called once per market of 8.2's Markets "
    "column (ev.symbols holds that market only; claim 12 also on USDJPYm for (d), claim 49 on USDJPYm, claims 57 "
    "and 58 on BTC, claim 42 on gold), with ev.windows ('cw',) and, after the e1 runs, ('e1',); their parts are not "
    "recomputed on the trade sets (they execute their own runs)",
    "4.3 the fixed-trade x2 figure: V(s) of ST and the six re-executed at x1.0 on the window by its rule module's "
    "build and the shim's run_exec3, its trades checked against run's trades file (times, sides, reasons, P/L and R), "
    "then the shim's fixed_x2_trades; its figure is shown beside every x2.0 part with x2_same of run's x2.0 row",
    "e1: the claim rows (V, K, V1H and VLO of ST and the six, and the rows claims 33, 66 and 67 read) are run on e1 at "
    "x1.0, x1.5 and x2.0 by their modules through the shim, on the runs of the data rule (data_runs.csv; one run "
    "where it names none) with the shim's scores_runs3, and written in run's formats; e1 has no halves, so the parts "
    "that read cw-a and cw-b cannot be tested there; the extras run on e1 only where it is one continuous run",
    "3.7 and 6.11: a trade holds a flagged bar when a flagged M1 bar of the market (the shim's flagged_bars) opens "
    "inside [its entry M1 bar, its exit M1 bar] (the shim's flagged_trades; an exit at the window's end is the M1 bar "
    "before its exit time); a trade is across a hole when it enters before the hole's end and exits after its start "
    "(holes.csv, holes longer than an hour; the shim's hole_trades); every part of the evidence is computed again "
    "without such trades for the markets that have one (information), and the trades holding a flagged bar are "
    "listed",
    "8.1 a claim's word on a market is over its parts that count: on gold and BTC the information parts that "
    "accompany graded ones (claim 33's 1H and 1D parts, claim 58's tick volume, the R > 0 of claims 25, 39, 41 and "
    "59, claim 40's streak, claim 16's pooled checks) do not count; claim 53 has no verdict; on the claim markets and "
    "on e1 every word is information; a 'not computed' part makes the word 'not computed'",
    "the claims refuse before both freezes (3.4), refuse other result code or environment than run_info.csv's unless "
    "allow_code_change (as exam and accounts do, 7.5 item 3; the differences go into CLAIMS.md), and read only files "
    "that FINALISTS.md records with a matching sha256",
    "claims 7 and 37's share removed is 1 - total R(x2.0) / total R(x1.0) on the window",
    "3.5 on the claims: a claim row that DATA.md part 2 (data_rows.csv) marks not examinable on a window (warm-up, "
    "data, or its matched row's warm-up) is not read there (nor its x2_same or fixed-trade copy); on e1 such a row "
    "is not run (expected: BTC's V1H(VST) on Binance volume, the zero-volume run of 2019-05-15, which claim 68 reads). "
    "In the M parts of claims 15, 16 (its three parts and its two pooled ones), 17, 19, 20, 21, 22 (b), 66, 67 and 68 "
    "such a script (or pair) cannot be tested and counts as not holding (8.1, class M), the reason in the note; claim "
    "21 also leaves its trades out of the other scripts' best trades; claim 22 (a)'s median, which needs all six, "
    "and claim 33's part of that timeframe cannot be tested, the row named. An information market's part (claims "
    "18, 24, 30, 39, 52 and 64; FX pooled counts as one market) is graded on its own: only that part cannot be tested "
    "there, and gold's and BTC's parts are kept. Any other graded part that reads such a row makes its claim graded "
    "again one market at a time (a pass per graded market and one with none, which keeps the information markets): "
    "on the row's own market the claim cannot be tested ('the claim: ... is not examinable (...) on <window> (3.5)'); "
    "a row of another market, or a row or extra that is missing in that pass, makes the pass 'not computed' on its "
    "market, which stops the claims unless partial. A window the data rule makes not examinable (data) "
    "(data_runs.csv) cannot be tested on that market",
    "claim 20: the year 2025 must lie inside the window first (on e1 the part cannot be tested, for the window); "
    "inside it the scripts are counted by class M, so with every script not examinable it is 0 of 6 (does not hold), "
    "the reasons reported",
    "DATA.md's files on the claims: data_rows.csv (3.5) always, and data_runs.csv (3.7's runs) with e1, are read and "
    "sha256-checked wherever FINALISTS.md records them or they exist (a recorded file that is missing stops the "
    "claims); on the study folder both are required (DataOrderError, as holes.csv is for run); a claim row with no "
    "line in data_rows.csv on a window it is read on, or a market with no line in data_runs.csv for e1, stops the "
    "claims (DataOrderError, as the exam's examinability and window runs do); only a test folder without the files "
    "reads every row as examinable and e1 as one run",
    "7.11's 'R-based tables per market' and 6.11's 'each table is also shown without them' are the claim rows' own "
    "tables (market_tables, claims_tables.csv and CLAIMS.md): V and K of ST and the six on every market, V1H and VLO "
    "on gold and BTC, on cw, cw-a, cw-b and (after both freezes) e1, in R (trades, win rate, PF, R per trade, R per "
    "year, R per year at x2.0 with the fixed-trade figure and x2_same, and the trades that hold a flagged bar or span "
    "a hole), on all trades and again without those trades for the markets that have one; CLAIMS.md shows the "
    "latter's changed lines only (the CSV every line)",
    "CLAIMS.md's verdict table marks a word that is information in the graded Gold and BTC columns '(information)' "
    "(claim 62 on BTC, 8.2; claims_words.csv's information column); e1's columns are information throughout",
    "claims.csv's boundary column is an F part's boundary of 8.1 (1, 0 or 0.5; empty for none and the other "
    "classes), its figures column records each sample a part read (row id, window, cost) and each script's figure "
    "of an M part, and a D part's ours is its left side (both sides in figures)",
    "a D part compares numbers (an infinite PF compares as a number); a figure that does not exist (NaN) makes it "
    "'cannot be tested here'; claim 10's median of three PFs needs all three",
    "class B: a stated range is closed ('in [0.375, 0.625]', '[1.4, 2.8]', '[2, 3]': claims 10, 17, 28); 'above', "
    "'more than', 'less than' are strict (claims 14, 17, 29, 43, 50, 51, 56); '>=' as written (claims 22, 40)",
    "the markets are loaded to 2026-11-13 (run's end, 3.3) for cw and for e1 alike, one at a time and released after "
    "their pass; a claim market without rows on the window (USTECm has no e1, 6.11) gives 'cannot be tested here' "
    "parts; a market whose e1 the data rule makes not examinable (data) gets one 'cannot be tested here' part per "
    "claim whose 8.2 Markets column names it, and its extras are not called",
)


# ───────────────────────────── errors ─────────────────────────────

class ClaimError(LookupError):
    """A claim cannot be computed: a row it reads is not in the evidence, or an extra broke the protocol."""


class ClaimInputsError(RuntimeError):
    """The claims' inputs are not the run of record: a file FINALISTS.md does not record or whose sha256 differs, a
    missing row, a grid that is not the modules', or a re-execution that differs from run's trades."""


class ClaimWindowError(M.HoldOutError):
    """An extra returned a row counted outside the evidence's window."""


class Unexaminable(ClaimError):
    """A row a claim reads is not examinable on the window (3.5: its warm-up, its data, or its matched row's warm-up;
    DATA.md part 2's data_rows.csv): the claim's parts on that market cannot be tested there. ``vid`` is the row, so
    that the claim is retried only on the market it belongs to (``_market_by_market``)."""

    def __init__(self, message: str, vid: str = ""):
        super().__init__(message)
        self.vid = str(vid)

    @property
    def symbol(self) -> str:
        """The market of the row that is not examinable ('' when the row is not known)."""
        return self.vid.split("|")[0] if self.vid else ""


MissingExtra = D2.MissingExtra                           # a rule module lacks the extra a claim needs


# ───────────────────────────── intervals (8.1) ─────────────────────────────

_LFACT: List[np.ndarray] = [np.zeros(1)]


def _lfact(n: int) -> np.ndarray:
    """log(k!) for k = 0 .. n (cached)."""
    if len(_LFACT[0]) <= n:
        k = np.arange(1, n + 1, dtype=np.float64)
        _LFACT[0] = np.concatenate([[0.0], np.cumsum(np.log(k))])
    return _LFACT[0][: n + 1]


def _logsumexp(x: np.ndarray) -> float:
    m = float(np.max(x))
    return m + math.log(float(np.sum(np.exp(x - m))))


def _pois_cdf(k: int, mu: float) -> float:
    """P(X <= k) for X ~ Poisson(mu)."""
    if k < 0:
        return 0.0
    if mu <= 0.0:
        return 1.0
    i = np.arange(k + 1, dtype=np.float64)
    return min(1.0, math.exp(_logsumexp(i * math.log(mu) - mu - _lfact(k))))


def _binom_cdf(x: int, n: int, p: float) -> float:
    """P(X <= x) for X ~ Binomial(n, p)."""
    if x < 0:
        return 0.0
    if x >= n or p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 0.0
    lf = _lfact(n)
    i = np.arange(x + 1)
    terms = lf[n] - lf[i] - lf[n - i] + i * math.log(p) + (n - i) * math.log1p(-p)
    return min(1.0, math.exp(_logsumexp(terms)))


def _solve_down(f: Callable[[float], float], lo: float, hi: float, target: float, iters: int = 200) -> float:
    """The x in [lo, hi] at which the decreasing function f equals ``target`` (bisection; hi is widened if needed)."""
    while f(hi) > target:
        hi = 2.0 * hi + 1.0
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if f(mid) > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def poisson_interval(k: int, level: float = LEVEL) -> Tuple[float, float]:
    """8.1: the exact Poisson ``level`` interval of a count ``k`` (Garwood): the means at which P(X >= k) and
    P(X <= k) are (1 - level) / 2."""
    k = int(k)
    if k < 0:
        raise ValueError("a count is at least 0")
    a = (1.0 - level) / 2.0
    lo = 0.0 if k == 0 else _solve_down(lambda mu: _pois_cdf(k - 1, mu), 0.0, float(k), 1.0 - a)
    hi = _solve_down(lambda mu: _pois_cdf(k, mu), float(k), k + 10.0 * math.sqrt(k + 1.0) + 10.0, a)
    return lo, hi


def share_interval(x: int, n: int, level: float = LEVEL) -> Tuple[float, float]:
    """The exact (Clopper-Pearson) binomial ``level`` interval of the share x / n."""
    x, n = int(x), int(n)
    if n < 1 or not 0 <= x <= n:
        raise ValueError("a share x / n with 0 <= x <= n and n >= 1")
    a = (1.0 - level) / 2.0
    lo = 0.0 if x == 0 else _solve_down(lambda p: _binom_cdf(x - 1, n, p), 0.0, x / n, 1.0 - a, 120)
    hi = 1.0 if x == n else _solve_down(lambda p: _binom_cdf(x, n, p), x / n, 1.0, a, 120)
    return lo, min(hi, 1.0)


def count_ratio_interval(k1: int, k2: int, level: float = LEVEL) -> Tuple[float, float]:
    """The exact conditional ``level`` interval of the ratio k1 / k2 of two Poisson counts with the same exposure
    (one market and window): Clopper-Pearson of k1 / (k1 + k2), turned into k1 / k2 (READINGS)."""
    if k1 + k2 < 1:
        return NAN, NAN
    plo, phi = share_interval(k1, k1 + k2, level)
    lo = plo / (1.0 - plo) if plo < 1.0 else math.inf
    hi = phi / (1.0 - phi) if phi < 1.0 else math.inf
    return lo, hi


def boot_seed(vid: str, window: str) -> List[int]:
    """8.1: the seed of a row's bootstrap on a window, [20261129, crc32(row id), crc32(window)] (crc32 of the UTF-8
    bytes, ``zlib.crc32``; a seed apart from the placebo's of 7.10)."""
    return [BOOT_SEED, zlib.crc32(str(vid).encode("utf-8")), zlib.crc32(str(window).encode("utf-8"))]


def boot_index(vid: str, window: str, n: int, boot: int = BOOT) -> np.ndarray:
    """The positions of ``boot`` resamples of a row's ``n`` trades on a window, one resample per line (READINGS)."""
    rng = np.random.default_rng(boot_seed(vid, window))
    if n == 0:
        return np.zeros((int(boot), 0), np.int64)
    return rng.integers(0, int(n), size=(int(boot), int(n)))


def percentiles(values, qs: Sequence[float] = (2.5, 97.5)) -> Tuple[float, ...]:
    """The percentiles of ``values`` by numpy's linear rule, NaN left out and infinite values kept in order (numpy's own
    rule gives NaN next to an infinite value). NaN when no value is left."""
    x = np.sort(np.asarray(values, np.float64))
    x = x[~np.isnan(x)]
    if not len(x):
        return tuple(NAN for _ in qs)
    out = []
    for q in qs:
        pos = (len(x) - 1) * float(q) / 100.0
        i = int(math.floor(pos))
        f = pos - i
        a, b = float(x[i]), float(x[min(i + 1, len(x) - 1)])
        if f == 0.0 or a == b:
            out.append(a)
        elif math.isinf(b) and b > 0:
            out.append(math.inf)
        elif math.isinf(a) and a < 0:
            out.append(-math.inf)
        else:
            out.append(a + (b - a) * f)
    return tuple(out)


# ───────────────────────────── the grading words (8.1) ─────────────────────────────

def word_of(holds: Optional[bool], why: str = "") -> str:
    """A part's word from whether it holds: True "holds", False "does not hold", None "cannot be tested here (why)"."""
    if holds is None:
        return f"{CANNOT} ({why})" if why else CANNOT
    return HOLDS if holds else NOT_HOLD


def f_grade(ours: float, video: float, lo: float, hi: float, boundary: Optional[float]) -> Tuple[Optional[bool], str]:
    """
    8.1 class F: a part holds when ours is within 25% of the video's figure (|ours / the video's - 1| <= 0.25) and,
    where the figure has a boundary, strictly on the same side of it as the video's. A part that does not hold but
    whose 95% interval [lo, hi] holds the video's figure is "consistent (within noise)". A figure that does not exist
    (NaN) cannot be tested. Returns (holds, word).
    """
    x, v = float(ours), float(video)
    if math.isnan(x):
        return None, CANNOT
    if boundary is not None and v == boundary:
        raise ValueError("the video's figure lies on its own boundary")
    within = abs(x / v - 1.0) <= F_TOL
    side = True if boundary is None else ((x > boundary) if v > boundary else (x < boundary))
    if within and side:
        return True, HOLDS
    if (not math.isnan(lo)) and (not math.isnan(hi)) and lo <= v <= hi:
        return False, CONSISTENT
    return False, NOT_HOLD


def boundary_value(kind: Optional[str]) -> float:
    """An F part's boundary as claims.csv shows it (8.1): 1 for a PF or a ratio of two positive quantities, 0 for an
    amount of R, 0.5 for a share stated as more or less than half; NaN for none, and for a part of another class
    (``kind`` None)."""
    if kind is None:
        return NAN
    b = BOUNDARY[kind]
    return NAN if b is None else float(b)


def claim_word(words: Sequence[str]) -> str:
    """8.1's word of a claim on a market from the words of its parts that count: "holds" when every testable part
    holds; "holds or is consistent (within noise)" when every testable part holds or is consistent and at least one is
    only consistent; "does not hold" when none holds or is consistent; "holds in part" otherwise; "cannot be tested
    here" when no part is testable; "not computed" when a part was not computed."""
    if any(w == NOT_COMPUTED for w in words):
        return NOT_COMPUTED
    t = [w for w in words if not str(w).startswith(CANNOT)]
    if not t:
        return CANNOT
    if all(w == HOLDS for w in t):
        return HOLDS
    if all(w in (HOLDS, CONSISTENT) for w in t):
        return HOLDS_OR_CONSISTENT
    if not any(w in (HOLDS, CONSISTENT) for w in t):
        return NOT_HOLD
    return IN_PART


def spearman(x: Sequence[float], y: Sequence[float]) -> float:
    """Spearman's rank correlation (average ranks; NaN when either side has no spread)."""
    a = pd.Series(np.asarray(x, np.float64)).rank(method="average").to_numpy()
    b = pd.Series(np.asarray(y, np.float64)).rank(method="average").to_numpy()
    if len(a) < 2 or np.std(a) == 0 or np.std(b) == 0:
        return NAN
    return float(np.corrcoef(a, b)[0, 1])


# ───────────────────────────── a row's trades and the statistics in R (8.1) ─────────────────────────────

_EPOCH = pd.Timestamp("1970-01-01", tz="UTC")


def _secs(col) -> np.ndarray:
    """UTC epoch seconds of a trades time column (Timestamps or their text)."""
    if len(col) == 0:
        return np.zeros(0, np.int64)
    t = pd.to_datetime(pd.Series(list(col) if not isinstance(col, pd.Series) else col), utc=True)
    return ((t - _EPOCH) // pd.Timedelta(seconds=1)).to_numpy(np.int64)


def _years_of(sec: np.ndarray) -> np.ndarray:
    return np.asarray(sec, np.int64).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970


@dataclass(frozen=True, eq=False)
class Sample:
    """
    The trades of one row on one window at one cost (1.0, 2.0 or the fixed-trade x2 copy, ``FIXED``) in one trade
    set: per trade with a finite R (4.4) its R, R14, P/L, holding hours, side, entry and exit (UTC s), in the run's
    order; the count of every trade; and every trade in exit order (P/L, R, R14, entry, exit, reason) for the losing
    streak and the counts. ``years``: the window's length in years (the results' ``years``).
    """
    vid: str
    window: str
    cost: object
    years: float
    r: np.ndarray
    r14: np.ndarray
    pnl: np.ndarray
    hold_h: np.ndarray
    side: np.ndarray
    entry_s: np.ndarray
    exit_s: np.ndarray
    n_all: int
    all_pnl: np.ndarray
    all_r: np.ndarray
    all_r14: np.ndarray
    all_entry: np.ndarray
    all_exit: np.ndarray

    @property
    def symbol(self) -> str:
        return self.vid.split("|")[0]


def make_sample(vid: str, window: str, cost, tr: pd.DataFrame, years: float) -> Sample:
    """A ``Sample`` of the trades ``tr`` (run's trade columns)."""
    n = len(tr)
    f = lambda c: tr[c].to_numpy(np.float64) if n else np.zeros(0)
    R, R14, pnl, hold = f("r"), (f("r14") if "r14" in tr.columns else np.full(n, NAN)), f("pnl"), f("hold_h")
    side = tr["side"].to_numpy(np.int64) if n else np.zeros(0, np.int64)
    ent, ext = _secs(tr["entry_time"]) if n else np.zeros(0, np.int64), _secs(tr["exit_time"]) if n else \
        np.zeros(0, np.int64)
    keep = np.isfinite(R)
    order = np.argsort(ext, kind="stable")
    ro = lambda a: _ro(np.asarray(a))
    return Sample(str(vid), str(window), cost, float(years), ro(R[keep]), ro(R14[keep]), ro(pnl[keep]),
                  ro(hold[keep]), ro(side[keep]), ro(ent[keep]), ro(ext[keep]), int(n), ro(pnl[order]),
                  ro(R[order]), ro(R14[order]), ro(ent[order]), ro(ext[order]))


def _ro(a: np.ndarray) -> np.ndarray:
    a = np.ascontiguousarray(a)
    a.setflags(write=False)
    return a


class Draws:
    """A sample's draws: its finite-R trades resampled (one draw per line; ``index`` is (draws, n)), or the trades
    themselves as one draw (``Draws.point``). A statistic maps Draws to one figure per draw."""
    __slots__ = ("s", "i")

    def __init__(self, s: Sample, i: np.ndarray):
        self.s, self.i = s, i

    @classmethod
    def point(cls, s: Sample) -> "Draws":
        return cls(s, np.arange(len(s.r), dtype=np.int64)[None, :])

    @property
    def n(self) -> int:
        return int(self.i.shape[1])

    @property
    def lines(self) -> int:
        return int(self.i.shape[0])

    @property
    def r(self) -> np.ndarray:
        return self.s.r[self.i]

    @property
    def hold(self) -> np.ndarray:
        return self.s.hold_h[self.i]

    @property
    def side(self) -> np.ndarray:
        return self.s.side[self.i]

    @property
    def pnl(self) -> np.ndarray:
        return self.s.pnl[self.i]

    @property
    def years(self) -> float:
        return self.s.years


def _nan_lines(d: Draws) -> np.ndarray:
    return np.full(d.lines, NAN)


def _div(a: np.ndarray, b: np.ndarray, ok: np.ndarray) -> np.ndarray:
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(ok, np.asarray(a, np.float64) / np.where(ok, b, 1.0), NAN)


def pf_of(R: np.ndarray) -> np.ndarray:
    """PF = gross R won / gross R lost per line (inf with no loser and a winner; NaN with neither; ``pf_r``)."""
    pos = np.where(R > 0, R, 0.0).sum(axis=1)
    neg = np.where(R < 0, -R, 0.0).sum(axis=1)
    out = _div(pos, neg, neg > 0)
    return np.where(neg > 0, out, np.where(pos > 0, math.inf, NAN))


def st_mean(d: Draws) -> np.ndarray:
    """R per trade (mean R)."""
    return d.r.mean(axis=1) if d.n else _nan_lines(d)


def st_total(d: Draws) -> np.ndarray:
    """Total R."""
    return d.r.sum(axis=1)


def st_per_year(d: Draws) -> np.ndarray:
    """R per year: total R / the window's years (4.6)."""
    return d.r.sum(axis=1) / d.years


def st_pf(d: Draws) -> np.ndarray:
    return pf_of(d.r)


def st_win(d: Draws) -> np.ndarray:
    """The win rate: the share of trades with R > 0."""
    return (d.r > 0).mean(axis=1) if d.n else _nan_lines(d)


def st_mean_win(d: Draws) -> np.ndarray:
    """The mean R of the winners (NaN without one)."""
    R = d.r
    w = R > 0
    return _div(np.where(w, R, 0.0).sum(axis=1), w.sum(axis=1), w.sum(axis=1) > 0)


def st_mean_loss(d: Draws) -> np.ndarray:
    """The mean R of the losers (NaN without one)."""
    R = d.r
    w = R < 0
    return _div(np.where(w, R, 0.0).sum(axis=1), w.sum(axis=1), w.sum(axis=1) > 0)


def st_early(d: Draws) -> np.ndarray:
    """4.6's early_losers: the trades with R < 0 held less than 48 hours / the trades."""
    if not d.n:
        return _nan_lines(d)
    return ((d.r < 0) & (d.hold < EARLY_HOURS)).sum(axis=1) / d.n


def _top(R: np.ndarray, k: int) -> np.ndarray:
    return -np.sort(-R, axis=1)[:, :k].sum(axis=1)


def st_best5_share(d: Draws) -> np.ndarray:
    """The share of total R in the five best trades (NaN where total R is not above 0, 8.1)."""
    R = d.r
    tot = R.sum(axis=1)
    return _div(_top(R, BEST), tot, tot > 0)


def st_best_share(d: Draws) -> np.ndarray:
    """The best trade's share of total R (NaN where total R is not above 0, 8.1)."""
    if not d.n:
        return _nan_lines(d)
    R = d.r
    tot = R.sum(axis=1)
    return _div(R.max(axis=1), tot, tot > 0)


def st_ex_best(d: Draws) -> np.ndarray:
    """R per trade without the best trade (NaN with fewer than two trades)."""
    if d.n < 2:
        return _nan_lines(d)
    R = d.r
    return (R.sum(axis=1) - R.max(axis=1)) / (d.n - 1)


def st_streak(d: Draws) -> np.ndarray:
    """The longest run of trades with P/L below 0 in the draw's order (for the trades themselves: the run's order)."""
    if not d.n:
        return np.zeros(d.lines)
    neg = d.pnl < 0
    c = np.cumsum(neg, axis=1)
    base = np.maximum.accumulate(np.where(~neg, c, 0), axis=1)
    return (c - base).max(axis=1).astype(np.float64)


def point(fn: Callable[..., np.ndarray], samples: Sequence[Sample]) -> float:
    """A statistic's figure on the trades themselves."""
    return float(np.asarray(fn(*[Draws.point(s) for s in samples]), np.float64)[0])


def interval(fn: Callable[..., np.ndarray], samples: Sequence[Sample], boot: int = BOOT) -> Tuple[float, float, int]:
    """8.1's 95% interval of a statistic computed from the trades' values: the percentile interval of ``boot``
    bootstrap resamples, each row's trades resampled on their own with its seed (``boot_seed``), the rows combined
    draw by draw. Returns (lo, hi, the draws with a figure)."""
    ds = [Draws(s, boot_index(s.vid, s.window, len(s.r), boot)) for s in samples]
    vals = np.asarray(fn(*ds), np.float64)
    lo, hi = percentiles(vals)
    return lo, hi, int(np.sum(~np.isnan(vals)))


def longest_streak(s: Sample) -> Dict[str, object]:
    """4.6's longest losing streak of a sample: consecutive trades with P/L below 0 in the order of their exits (the
    first such run on a tie), its summed R and its span (the first losing trade's entry fill to the last one's exit
    fill), in trades, R, days and years."""
    lose = s.all_pnl < 0
    best = last = cur = 0
    for i, v in enumerate(lose.tolist()):
        cur = cur + 1 if v else 0
        if cur > best:
            best, last = cur, i
    if best == 0:
        return {"streak": 0, "streak_r": 0.0, "days": NAN, "years": NAN, "start": "", "end": ""}
    a, z = int(s.all_entry[last - best + 1]), int(s.all_exit[last])
    r = s.all_r[last - best + 1: last + 1]
    return {"streak": int(best), "streak_r": float(np.nansum(r)), "days": (z - a) / DAY,
            "years": (z - a) / DAY / YEAR_DAYS, "start": str(S.utc(a)), "end": str(S.utc(z))}


# ───────────────────────────── the markets the claims load (one at a time) ─────────────────────────────

class Markets:
    """The markets the claims read, each loaded once by ``loader(symbol, end)`` (default the driver's, ``load3``) to
    ``end`` (2026-11-13, as run loaded them) and held as a ``Context3`` until ``release``."""

    def __init__(self, loader: Optional[Callable] = None, end: str = RUN_END):
        self.loader, self.end = loader, end
        self._ctx: Dict[str, S.Context3] = {}
        self.loaded: List[str] = []

    def context(self, symbol: str) -> S.Context3:
        if symbol not in self._ctx:
            fn = self.loader or D._load_default
            mk = fn(symbol, self.end)
            if not isinstance(mk, S.TMarket3) or mk.symbol != symbol:
                raise TypeError(f"the loader gave {mk!r} for {symbol} (a tradeiq3_market.TMarket3 is needed)")
            self._ctx[symbol] = S.Context3(mk)
            self.loaded.append(symbol)
        return self._ctx[symbol]

    def release(self, symbol: str) -> None:
        ctx = self._ctx.pop(symbol, None)
        if ctx is not None:
            ctx.cache.clear()
            del ctx
            gc.collect()


# ───────────────────────────── the evidence ─────────────────────────────

@dataclass
class Evidence3:
    """
    What a claim reads (8.1): the results rows and the trades (x1.0 and x2.0) of the claim rows on one claim window
    (``window``: ``cw`` with its halves ``cw-a`` and ``cw-b``, or ``e1``, information), the grid, the rule modules,
    the markets (for the extras), the flagged M1 bars and holes of each market (3.7), the fixed-trade x2 trades of
    the video's rows (4.3), and the rows the extras gave in the market passes. ``trades_set`` is the trade set the
    statistics read (all trades, or without those that hold a flagged bar, or without those across a hole).

    The protocol of the rule modules' extras: ``symbols``, ``context(symbol)``, ``windows`` and ``span(window,
    symbol)``; ``only(symbol)`` is the evidence of one market, as an extra is called.
    """
    study_dir: Path
    res: pd.DataFrame
    trades: pd.DataFrame
    grid: pd.DataFrame
    modules: Mapping[str, object]
    window: str = CLAIM_WINDOW
    markets: Optional[Markets] = None
    holes: Optional[Mapping[str, np.ndarray]] = None
    boot: int = BOOT
    draws: int = SKIP_DRAWS
    trades_set: str = ALL_TRADES
    flagged: Dict[str, np.ndarray] = field(default_factory=dict)
    fixed: Dict[Tuple[str, str], pd.DataFrame] = field(default_factory=dict)
    extras: Dict[int, List[Dict[str, object]]] = field(default_factory=dict)
    extras_run: set = field(default_factory=set)
    missing: Dict[int, str] = field(default_factory=dict)
    untestable: Dict[str, str] = field(default_factory=dict)     # symbol -> why its window cannot be tested (3.7)
    split: set = field(default_factory=set)                       # symbols whose window the data rule splits (3.7)
    not_examinable: Dict[Tuple[str, str], str] = field(default_factory=dict)   # (vid, window) -> 3.5's word
    only_graded: Optional[str] = None                             # claims_table's retry: one graded market

    def __post_init__(self):
        if self.window not in (CLAIM_WINDOW, INFO_WINDOW):
            raise ValueError(f"{self.window}: the claims are on cw, and after both freezes on e1 (PREREG 8.1)")
        self.res = self.res.reset_index(drop=True)
        self._index()
        self._samples: Dict[tuple, Optional[Sample]] = {}

    def _index(self) -> None:
        self._row = {(str(v), str(w)): i for i, (v, w) in enumerate(zip(self.res.vid, self.res.window))}
        tr = self.trades
        self._tr: Dict[Tuple[str, str, float], pd.DataFrame] = {}
        if len(tr):
            for (v, w, c), g in tr.groupby(["vid", "window", "cost"], sort=False):
                self._tr[(str(v), str(w), float(c))] = g
        syms = set(self.res.symbol) if len(self.res) else set()
        self._symbols = tuple(s for s in GRID_SYMBOLS if s in syms)

    def add(self, res: pd.DataFrame, trades: pd.DataFrame) -> None:
        """More results rows and trades (e1's runs, one market at a time)."""
        if len(res):
            self.res = pd.concat([self.res, res], ignore_index=True) if len(self.res) else res.reset_index(drop=True)
        if len(trades):
            self.trades = pd.concat([self.trades, trades], ignore_index=True) if len(self.trades) else \
                trades.reset_index(drop=True)
        self._index()
        self._samples = {}

    # the protocol of the extras
    @property
    def symbols(self) -> Tuple[str, ...]:
        return self._symbols

    @property
    def windows(self) -> Tuple[str, ...]:
        return (self.window,)

    def context(self, symbol: str) -> S.Context3:
        if self.markets is None:
            raise ClaimError("this evidence has no markets (the claims' market pass gives them)")
        return self.markets.context(symbol)

    def span(self, window: str, symbol: str) -> Tuple[str, str]:
        return S.window_span3(window, symbol)

    def only(self, symbol: str) -> "OneMarket":
        return OneMarket(self, symbol)

    # what the graders read
    @property
    def information(self) -> bool:
        """Every claim of e1 is information (8.1)."""
        return self.window != CLAIM_WINDOW

    @property
    def halves(self) -> Tuple[str, ...]:
        return HALVES if self.window == CLAIM_WINDOW else ()

    def graded(self) -> List[str]:
        """The markets 8.2's "G, B" names that this evidence holds (gold, BTC)."""
        return [s for s in SYMBOLS if s in self._symbols and s not in self.untestable
                and self.only_graded in (None, s)]

    def graded_only(self, symbol: str) -> "Evidence3":
        """The same evidence with one graded market (claims_table's retry when a row is not examinable)."""
        ev = copy.copy(self)
        ev.only_graded = symbol
        return ev

    def has(self, vid: str, window: Optional[str] = None) -> bool:
        return (vid, window or self.window) in self._row

    def row(self, vid: str, window: Optional[str] = None) -> pd.Series:
        w = window or self.window
        i = self._row.get((vid, w))
        if i is None:
            raise ClaimError(f"{vid} has no {w} row in the results")
        return self.res.iloc[i]

    def years(self, vid: str, window: Optional[str] = None) -> float:
        return float(self.row(vid, window)["years"])

    def x2_same(self, vid: str, window: Optional[str] = None) -> float:
        r = self.row(vid, window)
        return float(r["x2_same_x2"]) if "x2_same_x2" in r.index else NAN

    def sample(self, vid: str, window: Optional[str] = None, cost=1.0) -> Optional[Sample]:
        """The trades of ``vid`` on ``window`` (default the evidence's) at ``cost`` (1.0, 2.0 or ``FIXED``) in the
        evidence's trade set; None for the fixed-trade copy when it was not computed."""
        w = window or self.window
        key = (vid, w, cost, self.trades_set)
        if key not in self._samples:
            years = self.years(vid, w)
            if cost == FIXED:
                tr = self.fixed.get((vid, w))
            else:
                tr = self._tr.get((vid, w, float(cost)))
                if tr is None:
                    tr = pd.DataFrame(columns=list(D.TRADE_COLS))
            if tr is None:
                self._samples[key] = None
            else:
                tr = tr[self.keep(vid.split("|")[0], tr)]
                self._samples[key] = make_sample(vid, w, cost, tr, years)
        return self._samples[key]

    def keep(self, symbol: str, tr: pd.DataFrame) -> np.ndarray:
        """The trades of ``tr`` in the evidence's trade set (3.7: those that hold no flagged bar, or that are not
        across a hole)."""
        n = len(tr)
        if self.trades_set == ALL_TRADES or n == 0:
            return np.ones(n, bool)
        if self.trades_set == NO_FLAGGED:
            return ~holds_flagged(tr, self.flagged.get(symbol))
        if self.trades_set == NO_HOLES:
            h = None if self.holes is None else self.holes.get(symbol)
            return ~across_holes(tr, h)
        raise ValueError(f"{self.trades_set}: not a trade set ({', '.join(TRADE_SETS)})")

    def with_trades_set(self, trades_set: str) -> "Evidence3":
        """The same evidence on another trade set (the samples are read again)."""
        if trades_set not in TRADE_SETS:
            raise ValueError(f"{trades_set}: not a trade set")
        ev = copy.copy(self)
        ev.trades_set = trades_set
        ev._samples = {}
        return ev

    def affected(self) -> List[str]:
        """The markets on which the evidence's trade set leaves out a trade of a claim row."""
        if self.trades_set == ALL_TRADES:
            return []
        out = []
        for s in self._symbols:
            for (v, w, c), g in self._tr.items():
                if v.split("|")[0] == s and not self.keep(s, g).all():
                    out.append(s)
                    break
        return out

    def extra_parts(self, n: int, name: str) -> List[Dict[str, object]]:
        """The rows the extra of claim ``n`` gave in the market passes (MissingExtra when a module lacks it)."""
        if n in self.missing:
            raise MissingExtra(self.missing[n])
        if n not in self.extras_run:
            raise ClaimError(f"its extra {name} was not run (the claims' market pass runs it)")
        return [dict(r, trades_set=self.trades_set) for r in self.extras.get(n, [])]

    # the parts
    def info_of(self, symbol: str, info: bool = False) -> bool:
        return bool(info or self.information or symbol not in SYMBOLS)

    def part(self, claim: int, part: str, symbol: str, rows: str, test: str, cls: str, holds: Optional[bool], *,
             why: str = "", verdict: Optional[str] = None, ours: float = NAN, video: float = NAN, lo: float = NAN,
             hi: float = NAN, interval: str = "", unit: str = "", shown: str = "", note: str = "",
             info: bool = False, in_word: bool = True, fixed_x2: float = NAN, x2_same: str = "",
             samples: Sequence[Optional[Sample]] = (), source: str = "evidence",
             figures: Optional[Mapping[str, object]] = None, boundary: Optional[str] = None) -> Dict[str, object]:
        """One part's row (``PART_COLUMNS``): its market, rows, test, class, figures, word and note; ``start`` and
        ``end`` are the first entry and the last exit of the trades it counted. ``boundary``: an F part's kind of
        boundary (``BOUNDARY``: 'pf', 'ratio', 'r', 'half' or 'none'), shown as its value (8.1: 1, 0 or 0.5; empty
        for none and for the other classes). ``figures`` also records each sample it read, as [row id, window,
        cost]."""
        a, z = _sample_span(samples)
        figs = dict(figures or {})
        read = [[s.vid, s.window, s.cost] for s in samples if s is not None]
        if read:
            figs.setdefault("samples", read)
        return {"claim": int(claim), "part": part, "symbol": symbol, "window": self.window,
                "trades_set": self.trades_set, "rows": rows, "test": test, "class": cls, "ours": _f(ours),
                "video": _f(video), "boundary": boundary_value(boundary), "lo": _f(lo), "hi": _f(hi),
                "interval": interval, "unit": unit, "shown": shown,
                "holds": holds, "verdict": word_of(holds, why) if verdict is None else verdict,
                "information": self.info_of(symbol, info), "in_word": bool(in_word), "fixed_x2": _f(fixed_x2),
                "x2_same": x2_same, "note": note, "start": a, "end": z, "source": source,
                "figures": json.dumps(_jsonable(figs), sort_keys=True)}

    def cannot(self, claim: int, part: str, symbol: str, rows: str, test: str, cls: str, why: str, **kw):
        return self.part(claim, part, symbol, rows, test, cls, None, why=why, **kw)

    def f(self, claim: int, part: str, symbol: str, rows: str, test: str, fn: Callable[..., np.ndarray],
          samples: Sequence[Sample], video: float, kind: str, unit: str, *, why: str = DENOMINATOR,
          fixed: Optional[Sequence[Optional[Sample]]] = None, x2_same: str = "", note: str = "", info: bool = False,
          in_word: bool = True, ours: Optional[float] = None) -> Dict[str, object]:
        """An F part of a statistic of the trades' values (8.1): ours on the trades (``ours`` when the figure is not
        the statistic's on the run's order: the losing streak is in exit order), the bootstrap interval, the word;
        ``fixed``: the same statistic on the fixed-trade x2 copies (4.3), shown beside."""
        ours = point(fn, samples) if ours is None else float(ours)
        lo, hi, ok = interval(fn, samples, self.boot)
        holds, w = f_grade(ours, video, lo, hi, BOUNDARY[kind])
        fx = NAN
        if fixed is not None and all(x is not None for x in fixed):
            fx = point(fn, list(fixed))
        how = f"the percentile interval of {self.boot} bootstrap resamples of the trades" + (
            f" ({ok} with a figure)" if ok < self.boot else "")
        return self.part(claim, part, symbol, rows, test, "F", holds,
                         verdict=w if holds is not None else word_of(None, why), ours=ours, video=video, lo=lo,
                         hi=hi, interval=how, unit=unit, shown=_fmt(ours, unit), note=note, info=info,
                         in_word=in_word, fixed_x2=fx, x2_same=x2_same, samples=samples, boundary=kind)

    def f_count(self, claim: int, part: str, symbol: str, rows: str, test: str, s: Sample, per: float, video: float,
                unit: str, info: bool = False) -> Dict[str, object]:
        """An F part of a count rate (8.1: trades a market-year, a week, a month; a rate has no boundary): the count /
        ``per``, and the exact Poisson interval of the count divided the same way."""
        k = int(s.n_all)
        lo, hi = poisson_interval(k)
        ours = k / per if per > 0 else NAN
        holds, w = f_grade(ours, video, lo / per, hi / per, BOUNDARY["none"])
        return self.part(claim, part, symbol, rows, test, "F", holds, verdict=w, ours=ours, video=video, lo=lo / per,
                         hi=hi / per, interval="the exact Poisson 95% interval of the count", unit=unit,
                         shown=f"{_fmt(ours, unit)} ({k} trades)", info=info, samples=[s], boundary="none")

    def f_count_ratio(self, claim: int, part: str, symbol: str, rows: str, test: str, a: Sample, b: Sample,
                      video: float, info: bool = False) -> Dict[str, object]:
        """An F part of a ratio of two counts (trades / ST's trades): k1 / k2, its exact conditional interval
        (READINGS), boundary 1 (a ratio of two positive quantities); cannot be tested where k2 is 0."""
        k1, k2 = int(a.n_all), int(b.n_all)
        if k2 < 1:
            return self.cannot(claim, part, symbol, rows, test, "F", DENOMINATOR, video=video, unit="ratio",
                               samples=[a, b], boundary="ratio")
        lo, hi = count_ratio_interval(k1, k2)
        ours = k1 / k2
        holds, w = f_grade(ours, video, lo, hi, BOUNDARY["ratio"])
        return self.part(claim, part, symbol, rows, test, "F", holds, verdict=w, ours=ours, video=video, lo=lo, hi=hi,
                         interval="the exact conditional interval of a ratio of two counts", unit="ratio",
                         shown=f"{ours:.3f} ({k1} / {k2} trades)", info=info, samples=[a, b], boundary="ratio")


class OneMarket:
    """The evidence of one market, as an extra is called (``ev.symbols`` holds that market only). Asking it for
    another market's context breaks the protocol (``ClaimError``): the claims hold one market at a time."""

    def __init__(self, ev: Evidence3, symbol: str):
        self.ev, self.symbols, self.windows, self.draws = ev, (symbol,), ev.windows, ev.draws
        self.window = ev.window

    def context(self, symbol: str) -> S.Context3:
        if symbol != self.symbols[0]:
            raise ClaimError(f"an extra asked for {symbol}'s market in {self.symbols[0]}'s pass (the claims hold one "
                             "market at a time; ev.symbols names it)")
        return self.ev.context(symbol)

    def span(self, window: str, symbol: str) -> Tuple[str, str]:
        return self.ev.span(window, symbol)


def _f(x) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return NAN


def _jsonable(x):
    if isinstance(x, Mapping):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        v = float(x)
        return None if math.isnan(v) else (str(v) if math.isinf(v) else v)
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, np.ndarray):
        return _jsonable(x.tolist())
    if x is None or isinstance(x, (int, str)):
        return x
    return str(x)


def _sample_span(samples: Sequence[Optional[Sample]]) -> Tuple[str, str]:
    a = [int(s.all_entry.min()) for s in samples if s is not None and len(s.all_entry)]
    z = [int(s.all_exit.max()) for s in samples if s is not None and len(s.all_exit)]
    return (str(S.utc(min(a))) if a else "", str(S.utc(max(z))) if z else "")


def _fmt(x, unit: str) -> str:
    """A figure in words for CLAIMS.md."""
    v = _f(x)
    if math.isnan(v):
        return "-"
    if math.isinf(v):
        return "inf"
    if unit == "R":
        return f"{v:.3f}R"
    if unit == "R a year":
        return f"{v:.2f}R a year"
    if unit == "PF":
        return f"{v:.3f}"
    if unit == "share":
        return f"{100.0 * v:.1f}%"
    if unit == "ratio":
        return f"{v:.3f}"
    if unit in ("a market-year", "a week", "a month"):
        return f"{v:.2f} {unit}"
    if unit == "trades":
        return f"{int(round(v))} trades"
    if unit == "years":
        return f"{v:.2f} years"
    return f"{v:.4g}"


def holds_flagged(tr: pd.DataFrame, flagged: Optional[np.ndarray]) -> np.ndarray:
    """3.7: the trades whose holding contains a flagged M1 bar: one opens at or after the entry's M1 bar and at or
    before the exit's (the shim's ``flagged_trades``; an exit at the window's end, reason 'end', closes at the last M1
    bar's close, 60 s after it opened)."""
    n = len(tr)
    f = np.zeros(0, np.int64) if flagged is None else np.sort(np.asarray(flagged, np.int64))
    if n == 0 or len(f) == 0:
        return np.zeros(n, bool)
    e = _secs(tr["entry_time"])
    x = _secs(tr["exit_time"]) - np.where(tr["reason"].astype(str).to_numpy() == "end", 60, 0)
    j = np.searchsorted(f, e, side="left")
    jj = np.minimum(j, len(f) - 1)
    return (j < len(f)) & (f[jj] <= x)


def across_holes(tr: pd.DataFrame, holes: Optional[np.ndarray]) -> np.ndarray:
    """3.7: the trades open across a hole longer than an hour (entry before its end, exit after its start; the shim's
    ``hole_trades``)."""
    n = len(tr)
    if holes is None or n == 0:
        return np.zeros(n, bool)
    H = np.asarray(holes, np.int64).reshape(-1, 2)
    if len(H) == 0:
        return np.zeros(n, bool)
    H = H[np.argsort(H[:, 0], kind="stable")]
    end_max = np.maximum.accumulate(H[:, 1])
    et, xt = _secs(tr["entry_time"]), _secs(tr["exit_time"])
    j = np.searchsorted(end_max, et, side="right")
    jj = np.minimum(j, len(H) - 1)
    return (j < len(H)) & (H[jj, 0] < xt)


# ───────────────────────────── the registry of 8.2 ─────────────────────────────

@dataclass(frozen=True)
class Claim:
    """One claim of 8.2: its number, the video's claim, its rows, its test and its markets as the plan's table gives
    them, its grader, its kind ("evidence": run's results and trades; "grader": a module's pure grader on them;
    "extra": a module's extra in the market passes; "none": not testable here, 8.5) and what 8.5 leaves out of it."""
    n: int
    text: str
    rows: str
    test: str
    markets: str
    grader: Callable[[Evidence3], List[Dict[str, object]]]
    kind: str = "evidence"
    untestable: str = ""


CLAIMS: Dict[int, Claim] = {}


def claim(n: int, text: str, rows: str, test: str, markets: str, kind: str = "evidence", untestable: str = ""):
    """Register a grader of claim ``n`` of 8.2."""
    def deco(fn):
        if n in CLAIMS:
            raise ValueError(f"claim {n} is registered twice")
        CLAIMS[n] = Claim(n, text, rows, test, markets, fn, kind, untestable)
        return fn
    return deco


# the extras of the rule modules, called in the market passes: name -> (module key, the attribute names tried in
# order, the claim, the markets of its passes (8.2's Markets column), what it must be)
EXTRAS: Dict[str, Tuple[str, Tuple[str, ...], int, Tuple[str, ...], str]] = {
    "claim12": ("st", ("claim12",), 12, (GOLD, BTC, "USDJPYm"),
                "claim12(ev) -> rows: 8.3's episodes 12(a)-(d) on V(ST) at x1.0 (E; (d) on USDJPYm, information)"),
    "claim26": ("ppst", ("claim26",), 26, SYMBOLS,
                "claim26(ev) -> rows: the share of the 4H bars on which the PPST line moves with no pivot confirmed "
                "and no flip (C)"),
    "claim27": ("ppst", ("claim27",), 27, SYMBOLS,
                "claim27(ev) -> rows: 8.3's episodes 27(a) (gold, with V(ST)) and 27(b) (BTC) on V(PPST) (E)"),
    "claim42": ("ps", ("claim42",), 42, (GOLD,),
                "claim42(ev) -> rows: 8.3's gold October 2026 Friday long of V(PS), stopped on the Monday (E)"),
    "claim48": ("pmax", ("claim48",), 48, SYMBOLS,
                "claim48(ev) -> rows: the PMAX port's events per year against the ST port's flips, 4H (D)"),
    "claim49": ("pmax", ("claim49",), 49, ("USDJPYm",),
                "claim49(ev) -> rows: 8.3's USDJPYm September 2021 long of V(PMAX) (E, information)"),
    "claim55": ("smb", ("claim55",), 55, SYMBOLS,
                "claim55(ev) -> rows: (a) SMB's events in ST's whipsaw stretches (M); (b) the median delay (C)"),
    "claim56": ("smb", ("claim56",), 56, SYMBOLS,
                "claim56(ev, draws=1000) -> rows: (a) the five best trades' share of total R (B); (b) 1,000 random-"
                "skip draws of V(SMB) executed by the harness (B)"),
    "claim57": ("smb", ("claim57",), 57, (BTC,),
                "claim57(ev) -> rows: 8.3's BTC June 2022 short of V(SMB) (E)"),
    "claim58": ("vst", ("claim58",), 58, (BTC,),
                "claim58(ev) -> rows: the VST line's flips and triangles on BTC 4H, Binance (graded) and Exness tick "
                "volume (information) (F)"),
}
# the modules' pure graders, read on run's results: name -> (module key, attribute names, claim, what they must be)
GRADERS: Dict[str, Tuple[str, Tuple[str, ...], int, str]] = {
    "claim33_pairs": ("rmi", ("claim33_pairs",), 33,
                      "claim33_pairs(symbol) -> [(tf, ADX20 row id, O50 row id, role 'D' | 'information')]"),
    "claim33_part": ("rmi", ("claim33_part",), 33,
                     "claim33_part(symbol, window, tf, role, adx_id, o50_id, pf_adx, pf_o50, n_adx, n_o50, start, "
                     "end) -> one graded row"),
    "claim66_pairs": ("combo", ("claim66_pairs",), 66,
                      "claim66_pairs(symbol) -> [(part 'a' | 'b', two-trend-line row id, paired row id)]"),
    "claim66_grade": ("combo", ("claim66_grade",), 66,
                      "claim66_grade(symbol, window, pf: {row id: pf_r}, start, end) -> the two parts' rows"),
}
CODE_FACTS_NAMES = ("code_facts",)
# 8.4's statements of the scripts whose rule module has no code_facts() (the porting notes confirm each)
PLAN_8_4 = {
    "st": "A line 3 ATR from the candle middle that only rises in an uptrend and flips on a close through it: true.",
    "ppst": "A centre through the pivots with the band 3 ATR from it: true. \"One fast candle does not move it\" is "
            "true of the centre, not of the line (claim 26).",
    "rmi": "The average of RSI and MFI; a buy on a cross above 66 while a fast EMA rises; a sell below 30: true. The "
           "sell also needs the EMA to fall, and the fast EMA is EMA(5).",
    "ps": "A 13/34 cross on 4H under Auto, then a checklist: true. But the RSI is only a veto on extremes, the MACD "
          "factor is its acceleration, and three factors the video does not name are added (the trend slope, a "
          "structure break, the VWAP).",
    "pmax": "It flips when an EMA crosses the line: true. The EMA is of hl2, not of the close.",
    "smb": "Swings of 25 bars each side; a signal on a close beyond the last swing; nothing in a range: true. The "
           "\"dashed line\" to the breaking candle is solid; the target lines are dashed (a trivial slip).",
    "vst": "A volume-weighted Supertrend with a nearest-neighbours label; a triangle only on a flip with full "
           "agreement; the circles are not the signal: true.",
}
# 8.5: not testable here
NOT_TESTABLE = (
    "Claims 35 and 65 (BNB); the Solana half of claim 49.",
    "The other markets' parts of claims 12 (XRP, BNB x2, ETH), 24 (Solana, BNB, the S&P 500), 30 (the coins, the S&P "
    "500), 39 (Solana, XRP), 40 (XRP), 42 (ETH), 52 (Solana, XRP, BNB) and 53 (BNB).",
    "The pooled market counts: \"9 of 11 markets\" in claims 25, 39 and 59, and \"10 of 11\" in claim 41. They need "
    "the video's 11 markets; we have two eligible ones. R > 0 on gold and BTC is reported beside them.",
    "The S&P 500 half of claim 18 (we have no US500; USTECm stands in for the NASDAQ only).",
    "The other coins of claim 44: Solana's 2.65, Ethereum's 2.1, and \"all five coins\" (we have BTC only).",
    "The 86,000 boosts; that 51 other indicators were tested and six passed; the publication dates; the five private "
    "TradeIQ MAX indicators; the presenter's backtest sheet.",
)


def _extra_claim(n: int, name: str, text: str, rows: str, test: str, markets: str, untestable: str = "") -> None:
    CLAIMS[n] = Claim(n, text, rows, test, markets, lambda ev, _n=n, _x=name: ev.extra_parts(_n, _x), "extra",
                      untestable)


def _none_claim(n: int, text: str, why: str) -> None:
    def grade(ev: Evidence3) -> List[Dict[str, object]]:
        return [ev.cannot(n, "the claim", "", "-", "-", "-", why)]
    CLAIMS[n] = Claim(n, text, "-", f"cannot be tested here ({why})", "-", grade, "none", why)


# ───────────────────────────── the graders' small helpers ─────────────────────────────

def vid_of(symbol: str, key: str, which: str = "V") -> str:
    """The video's rows of a script (6, 8.1; ``tradeiq3_rules_common.video_ids``): V, K, V1H or VLO."""
    return C.video_ids(symbol, key)[which]


def _label(key: str, which: str = "V") -> str:
    return f"{which}({NAME[key]})"


def _rows(*items: Tuple[str, str]) -> str:
    return "; ".join(f"{a} {b}" for a, b in items)


def _need(ev: Evidence3, vid: str, window: Optional[str] = None, cost=1.0) -> Sample:
    """The trades a claim reads: ``vid`` on ``window`` (default the evidence's) at ``cost``. ``Unexaminable`` (with the
    row) when DATA.md part 2 marks the row not examinable there (3.5); ``ClaimError`` when it has no such trades."""
    w = window or ev.window
    if (vid, w) in ev.not_examinable:
        raise Unexaminable(f"{vid} is {ev.not_examinable[(vid, w)]} on {w} (3.5)", vid=vid)
    s = ev.sample(vid, window, cost)
    if s is None:
        raise ClaimError(f"{vid}: no trades of cost {cost} on {window or ev.window}")
    return s


def _readable(ev: Evidence3, vid: str, window: Optional[str] = None) -> bool:
    """Whether a row may be read on the window (3.5: not marked not examinable there)."""
    return (vid, window or ev.window) not in ev.not_examinable


def _info_part(ev: Evidence3, out: List[Dict[str, object]], fn: Callable[[], object], n: int, part: str, symbol: str,
               rows: str, test: str, cls: str, **kw) -> None:
    """An information market's part, graded on its own (3.5, 6.11): ``fn()`` gives the part (or parts); when a row it
    reads is not examinable on the window, that part alone 'cannot be tested here (...)', and the claim's other
    markets, gold's and BTC's graded parts among them, keep theirs. ``kw``: the cannot part's figures (the video's
    figure, its unit and its boundary)."""
    try:
        got = fn()
    except Unexaminable as e:
        out.append(ev.cannot(n, part, symbol, rows, test, cls, str(e), **kw))
        return
    out.extend(got if isinstance(got, list) else [got])


def _cmp(a: float, b: float, op: str) -> Optional[bool]:
    """A D comparison of two numbers (an infinite one compares as a number; NaN: cannot be tested)."""
    x, y = _f(a), _f(b)
    if math.isnan(x) or math.isnan(y):
        return None
    return {">": x > y, "<": x < y, ">=": x >= y, "<=": x <= y}[op]


def _d(ev: Evidence3, claim_n: int, part: str, symbol: str, rows: str, test: str, a: float, b: float, op: str,
       shown: str, samples=(), why: str = "a figure that does not exist", info: bool = False, in_word: bool = True,
       note: str = "", figures: Optional[Mapping[str, object]] = None) -> Dict[str, object]:
    """A D part (8.1): ``a op b``; ``ours`` is the left side, and both sides are kept in ``figures``."""
    holds = _cmp(a, b, op)
    figs = {"left": _f(a), "right": _f(b), "op": op, **dict(figures or {})}
    return ev.part(claim_n, part, symbol, rows, test, "D", holds, why=why, ours=a, shown=shown, samples=samples,
                   info=info, in_word=in_word, note=note, figures=figs)


def _year_span(ev: Evidence3, symbol: str, year: int, window: Optional[str] = None) -> Tuple[bool, float, str]:
    """(whether the whole calendar ``year`` lies inside the window of ``symbol``, its length in years, why not)
    (READINGS: a year is tested only where it lies inside the window, and not on a window the data rule splits)."""
    w = window or ev.window
    a, z = S.window_span3(w, symbol)
    ya, yz = S.s_of(f"{year}-01-01"), S.s_of(f"{year + 1}-01-01")
    if not (S.s_of(a) <= ya and yz <= S.s_of(z)) or symbol in ev.split:
        return False, NAN, f"{year} does not lie inside {w}"
    return True, (yz - ya) / DAY / YEAR_DAYS, ""


def _year_r(ev: Evidence3, s: Sample, year: int, window: Optional[str] = None) -> Tuple[Optional[float], float, str]:
    """(the R of the trades that exit in ``year``, the year's length in years, why not) on the window; None where the
    whole calendar year does not lie inside the window (8.1: a trade's calendar year is its exit's)."""
    ok, yrs, why = _year_span(ev, s.symbol, year, window)
    if not ok:
        return None, NAN, why
    return float(s.r[_years_of(s.exit_s) == year].sum()), yrs, ""


def _flat_or_negative(r_year: float, r_per_year: float, years: float) -> bool:
    """8.1 class Z: a period's R is flat or negative when it is at most 0.25 x the row's R per year (pro-rated) if
    that is positive, and at most 0 if it is not."""
    thr = Z_SHARE * r_per_year * years if r_per_year > 0 else 0.0
    return bool(r_year <= thr)


def _flat(r_year: float, r_per_year: float, years: float) -> bool:
    """8.1 class Z: flat when its absolute value is at most 0.25 x the absolute R per year, pro-rated."""
    return bool(abs(r_year) <= Z_SHARE * abs(r_per_year) * years)


def _side_r(s: Sample, side: int) -> float:
    return float(s.r[s.side == side].sum())


def _m(ev: Evidence3, claim_n: int, part: str, symbol: str, rows: str, test: str, verdicts: Mapping[str, Optional[bool]],
       need: int, of_text: str, info: bool = False, in_word: bool = True, note: str = "", samples=(),
       figures: Optional[Mapping[str, object]] = None) -> Dict[str, object]:
    """An M part (8.1): the count of the scripts (or rows) that hold, against ``need``; a script that cannot be tested
    counts as not holding, and their number is reported. ``figures``: each script's figure, kept beside the count."""
    k = sum(1 for v in verdicts.values() if v is True)
    u = [x for x, v in verdicts.items() if v is None]
    n = len(verdicts)
    shown = f"{k} of {n}"
    detail = "; ".join(f"{x} {'yes' if v else ('no' if v is False else 'cannot be tested')}" for x, v in
                       verdicts.items())
    nt = f"{detail}" + (f"; {len(u)} cannot be tested and count as not holding" if u else "")
    figs = {"held": k, "of": n, "need": need, "untestable": len(u),
            "verdicts": {x: v for x, v in verdicts.items()}, **dict(figures or {})}
    return ev.part(claim_n, part, symbol, rows, test, "M", bool(k >= need), ours=k, video=need, shown=shown,
                   note=(note + "; " if note else "") + nt + f" (holds at {need} of {n}: {of_text})", info=info,
                   in_word=in_word, samples=samples, figures=figs)


def _guarded(f: Callable[[], Optional[bool]], why: List[str]) -> Optional[bool]:
    """A script's verdict in an M part (8.1): None, counting as not holding, when a row it reads is not examinable on
    the window (3.5); the reason is kept for the note."""
    try:
        return f()
    except Unexaminable as e:
        why.append(str(e))
        return None


def _why_note(why: Sequence[str]) -> str:
    return "; ".join(dict.fromkeys(why))


def _fx2(ev: Evidence3, *vids: str) -> str:
    """x2_same of run's x2.0 rows, beside an x2.0 part (4.3)."""
    out = []
    for v in vids:
        x = ev.x2_same(v) if _readable(ev, v) else NAN          # 3.5: a row not examinable there is not read
        out.append(f"{v.split('|')[2]} {'-' if math.isnan(x) else f'{x:.3f}'}")
    return "; ".join(out)


def _fixed(ev: Evidence3, vid: str) -> Optional[Sample]:
    """The fixed-trade x2 copy of a video row on the window (4.3); None when it was not computed, or when the row is
    not examinable there (3.5: it is not read)."""
    return ev.sample(vid, cost=FIXED) if _readable(ev, vid) else None


def _fixed_note(ev: Evidence3, vid: str) -> str:
    return "" if _fixed(ev, vid) is not None else "the fixed-trade x2 figure was not computed (no market pass)"


def _markets_of(ev: Evidence3, names: Sequence[str]) -> List[str]:
    return [s for s in names if s in ev.symbols and s not in ev.untestable]


def _no_market(ev: Evidence3, claim_n: int, part: str, symbol: str, rows: str, test: str, cls: str, **kw):
    """A claim market's part where the evidence has no rows of that market on the window (USTECm has no e1, 6.11)."""
    why = (f"{symbol} has no {ev.window}" if symbol not in S.WINDOWS.get(ev.window, {}) else
           ev.untestable.get(symbol, f"no rows of {symbol} in the results"))
    return ev.cannot(claim_n, part, symbol, rows, test, cls, why, **kw)


# ───────────────────────────── 8.2: Supertrend, the baseline (claims 1-12) ─────────────────────────────

@claim(1, "It makes money, barely: about 0.1R a trade", "V(ST)", "R per trade: F (0.1)", "G, B")
def _c1(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "st")
        out.append(ev.f(1, "R per trade", s, _rows(("V(ST)", v)), "R per trade: F (0.1)", st_mean,
                        [_need(ev, v)], 0.1, "r", "R"))
    return out


@claim(2, "Seven trades in ten lose (about 30% winners)", "V(ST)", "win rate: F (30%)", "G, B")
def _c2(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "st")
        out.append(ev.f(2, "win rate", s, _rows(("V(ST)", v)), "win rate: F (30%)", st_win, [_need(ev, v)], 0.30,
                        "none", "share"))
    return out


@claim(3, "PF 1.17, and 5R a year per market", "V(ST)", "PF: F (1.17); R per year: F (5)", "G, B")
def _c3(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "st")
        sm = _need(ev, v)
        out.append(ev.f(3, "PF", s, _rows(("V(ST)", v)), "PF: F (1.17)", st_pf, [sm], 1.17, "pf", "PF"))
        out.append(ev.f(3, "R per year", s, _rows(("V(ST)", v)), "R per year: F (5)", st_per_year, [sm], 5.0, "r",
                        "R a year"))
    return out


@claim(4, "Its mean winner is 2.5R", "V(ST)", "mean winner: F (2.5)", "G, B")
def _c4(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "st")
        out.append(ev.f(4, "mean winner", s, _rows(("V(ST)", v)), "mean winner: F (2.5)", st_mean_win,
                        [_need(ev, v)], 2.5, "r", "R", why="no winner"))
    return out


@claim(5, "Four in ten trades are losers closed within two days", "V(ST)", "early_losers: F (40%)", "G, B")
def _c5(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "st")
        out.append(ev.f(5, "early_losers", s, _rows(("V(ST)", v)), "early_losers: F (40%)", st_early,
                        [_need(ev, v)], 0.40, "none", "share", why="no trade"))
    return out


@claim(6, "About one trade a week on every market", "V(ST)",
       "trades per week (cw's days / 7): F (0.90, the video's implied rate)", "G, B")
def _c6(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "st")
        sm = _need(ev, v)
        weeks = sm.years * YEAR_DAYS / WEEK_DAYS
        out.append(ev.f_count(6, "trades per week", s, _rows(("V(ST)", v)), "trades per week: F (0.90)", sm, weeks,
                              0.90, "a week"))
    return out


@claim(7, "Doubling the costs removes more than half its profit: 55%, from 5R to 2.3R a year", "V(ST) at x1.0 and x2.0",
       "1 - R(x2.0) / R(x1.0): F (0.55, boundary 0.5); R per year at x2.0: F (2.3). Our costs carry no financing "
       "(4.3)", "G, B")
def _c7(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "st")
        s1, s2, sf = _need(ev, v), _need(ev, v, cost=2.0), _fixed(ev, v)
        rows = _rows(("V(ST)", v))
        note = "our costs carry no financing (4.3)" + ("; " + _fixed_note(ev, v) if _fixed_note(ev, v) else "")
        removed = lambda d1, d2: _div(1.0 * d1.r.sum(axis=1) - d2.r.sum(axis=1), d1.r.sum(axis=1),
                                      d1.r.sum(axis=1) > 0)
        if point(st_total, [s1]) > 0:
            out.append(ev.f(7, "the share of R that doubling the costs removes", s, rows,
                            "1 - R(x2.0) / R(x1.0): F (0.55, boundary 0.5)", removed, [s1, s2], 0.55, "half", "share",
                            fixed=None if sf is None else [s1, sf], x2_same=_fx2(ev, v), note=note))
        else:
            out.append(ev.cannot(7, "the share of R that doubling the costs removes", s, rows,
                                 "1 - R(x2.0) / R(x1.0): F (0.55, boundary 0.5)", "F",
                                 f"{DENOMINATOR}: R at x1.0 is not above 0", video=0.55, unit="share", x2_same=_fx2(ev, v),
                                 note=note, samples=[s1, s2], boundary="half"))
        out.append(ev.f(7, "R per year at x2.0", s, rows, "R per year at x2.0: F (2.3)", st_per_year, [s2], 2.3,
                        "r", "R a year", fixed=None if sf is None else [sf], x2_same=_fx2(ev, v), note=note))
    return out


@claim(8, "Without its five best trades it made 48R of about 320R", "V(ST)",
       "the share of total R in the five best trades: F (85%); R without them > 0: D", "G, B")
def _c8(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "st")
        sm = _need(ev, v)
        rows = _rows(("V(ST)", v))
        tot = point(st_total, [sm])
        if tot > 0:
            out.append(ev.f(8, "the share of total R in the five best trades", s, rows,
                            "the share of total R in the five best trades: F (85%)", st_best5_share, [sm], 0.85,
                            "none", "share"))
        else:
            out.append(ev.cannot(8, "the share of total R in the five best trades", s, rows,
                                 "the share of total R in the five best trades: F (85%)", "F",
                                 f"{DENOMINATOR}: total R is not above 0", video=0.85, unit="share", samples=[sm],
                                 boundary="none"))
        ex5 = tot - float(_top(sm.r[None, :], BEST)[0]) if len(sm.r) else 0.0
        out.append(_d(ev, 8, "R without the five best trades > 0", s, rows, "R without them > 0: D", ex5, 0.0, ">",
                      f"{ex5:.2f}R without the five best (total {tot:.2f}R)", [sm]))
    return out


@claim(9, "On 1H the same signals lose: PF 0.98 (4H: 1.17)", "V1H(ST), V(ST)",
       "PF(1H): F (0.98, below 1); PF(1H) < PF(4H): D; R per trade(1H) < R per trade(4H): D", "G, B")
def _c9(ev: Evidence3):
    out = []
    for s in ev.graded():
        v, h = vid_of(s, "st"), vid_of(s, "st", "V1H")
        sv, sh = _need(ev, v), _need(ev, h)
        rows = _rows(("V1H(ST)", h), ("V(ST)", v))
        out.append(ev.f(9, "PF(1H)", s, rows, "PF(1H): F (0.98, below 1)", st_pf, [sh], 0.98, "pf", "PF"))
        p1, p4 = point(st_pf, [sh]), point(st_pf, [sv])
        out.append(_d(ev, 9, "PF(1H) < PF(4H)", s, rows, "PF(1H) < PF(4H): D", p1, p4, "<",
                      f"{_fmt(p1, 'PF')} (1H) against {_fmt(p4, 'PF')} (4H)", [sh, sv]))
        r1, r4 = point(st_mean, [sh]), point(st_mean, [sv])
        out.append(_d(ev, 9, "R per trade(1H) < R per trade(4H)", s, rows, "R per trade(1H) < R per trade(4H): D",
                      r1, r4, "<", f"{_fmt(r1, 'R')} (1H) against {_fmt(r4, 'R')} (4H)", [sh, sv]))
    return out


def _ratio_of_means(da: Draws, db: Draws) -> np.ndarray:
    a, b = st_mean(da), st_mean(db)
    return _div(a, b, b > 0)


@claim(10, "The EMA200 almost halves the trades, lifts PF from 1.17 to 1.33 and almost doubles R per trade. Filtered, "
           "Supertrend is \"a fair tool\", but its 1.33 is what the first three of the six made with no filter, and the "
           "next three are further ahead (chapter 9; SURVEY.md 1.3)",
       "K(ST), V(ST); V(PPST), V(RMI), V(PS); V(PMAX), V(SMB), V(VST)",
       "trades(K) / trades(V) in [0.375, 0.625]: B; PF(K) > PF(V): D; PF(K): F (1.33); R per trade(K) / R per "
       "trade(V): F (2.0); R per trade(K) > R per trade(V): D; PF(K(ST)) <= the median PF of V(PPST), V(RMI) and "
       "V(PS): D; PF(K(ST)) < the PF of each of V(PMAX), V(SMB) and V(VST): D, three parts", "G, B")
def _c10(ev: Evidence3):
    out = []
    for s in ev.graded():
        v, k = vid_of(s, "st"), vid_of(s, "st", "K")
        sv, sk = _need(ev, v), _need(ev, k)
        rows = _rows(("K(ST)", k), ("V(ST)", v))
        kt, vt = sk.n_all, sv.n_all
        ratio = kt / vt if vt else NAN
        out.append(ev.part(10, "trades(K) / trades(V) in [0.375, 0.625]", s, rows,
                           "trades(K) / trades(V) in [0.375, 0.625]: B ('about half')", "B",
                           None if not vt else bool(CLAIM10_HALF[0] <= ratio <= CLAIM10_HALF[1]),
                           why=DENOMINATOR, ours=ratio, unit="ratio", shown=f"{kt} / {vt} = {_fmt(ratio, 'ratio')}",
                           samples=[sk, sv]))
        pk, pv = point(st_pf, [sk]), point(st_pf, [sv])
        out.append(_d(ev, 10, "PF(K) > PF(V)", s, rows, "PF(K) > PF(V): D", pk, pv, ">",
                      f"{_fmt(pk, 'PF')} against {_fmt(pv, 'PF')}", [sk, sv]))
        out.append(ev.f(10, "PF(K)", s, _rows(("K(ST)", k)), "PF(K): F (1.33)", st_pf, [sk], 1.33, "pf", "PF"))
        rv = point(st_mean, [sv])
        if rv > 0:
            out.append(ev.f(10, "R per trade(K) / R per trade(V)", s, rows, "R per trade(K) / R per trade(V): F (2.0)",
                            _ratio_of_means, [sk, sv], 2.0, "ratio", "ratio"))
        else:
            out.append(ev.cannot(10, "R per trade(K) / R per trade(V)", s, rows,
                                 "R per trade(K) / R per trade(V): F (2.0)", "F",
                                 f"{DENOMINATOR}: V's R per trade is not above 0", video=2.0, unit="ratio", samples=[sk, sv],
                                 boundary="ratio"))
        rk = point(st_mean, [sk])
        out.append(_d(ev, 10, "R per trade(K) > R per trade(V)", s, rows, "R per trade(K) > R per trade(V): D", rk, rv,
                      ">", f"{_fmt(rk, 'R')} against {_fmt(rv, 'R')}", [sk, sv]))
        fs = {key: _need(ev, vid_of(s, key)) for key in ("ppst", "rmi", "ps")}
        first = {key: point(st_pf, [x]) for key, x in fs.items()}
        med = float(np.median(list(first.values()))) if not any(math.isnan(x) for x in first.values()) else NAN
        out.append(_d(ev, 10, "PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS)", s,
                      _rows(("K(ST)", k), *[(f"V({NAME[x]})", vid_of(s, x)) for x in first]),
                      "PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS): D", pk, med, "<=",
                      f"{_fmt(pk, 'PF')} against the median {_fmt(med, 'PF')} of "
                      + ", ".join(f"{NAME[x]} {_fmt(p, 'PF')}" for x, p in first.items()), [sk] + list(fs.values())))
        for key in ("pmax", "smb", "vst"):
            o = vid_of(s, key)
            so = _need(ev, o)
            po = point(st_pf, [so])
            out.append(_d(ev, 10, f"PF(K(ST)) < PF(V({NAME[key]}))", s, _rows(("K(ST)", k), (f"V({NAME[key]})", o)),
                          f"PF(K(ST)) < the PF of V({NAME[key]}): D", pk, po, "<",
                          f"{_fmt(pk, 'PF')} against {_fmt(po, 'PF')}", [sk, so]))
    return out


def _z_year(ev: Evidence3, n: int, part: str, s: str, vid: str, label: str, year: int, test: str, kind: str,
            info: bool = False) -> Dict[str, object]:
    sm = _need(ev, vid)
    r_year, yrs, why = _year_r(ev, sm, year)
    rows = _rows((label, vid))
    if r_year is None:
        return ev.cannot(n, part, s, rows, test, "Z", why, samples=[sm], info=info)
    rpy = point(st_per_year, [sm])
    holds = _flat_or_negative(r_year, rpy, yrs) if kind == "flat or negative" else _flat(r_year, rpy, yrs)
    thr = (Z_SHARE * rpy * yrs if rpy > 0 else 0.0) if kind == "flat or negative" else Z_SHARE * abs(rpy) * yrs
    shown = (f"R of {year} {r_year:.2f} against {'at most' if kind == 'flat or negative' else '|R| at most'} "
             f"{thr:.2f} (0.25 x {(rpy if kind == 'flat or negative' else abs(rpy)):.2f}R a year x {yrs:.4f} "
             "years)")
    return ev.part(n, part, s, rows, test, "Z", holds, ours=r_year, unit="R", shown=shown, samples=[sm], info=info)


@claim(11, "Supertrend made nothing in 2025", "V(ST)", "R of 2025: Z (flat or negative)", "G, B")
def _c11(ev: Evidence3):
    return [_z_year(ev, 11, "R of 2025 flat or negative", s, vid_of(s, "st"), "V(ST)", 2025,
                    "R of 2025: Z (flat or negative)", "flat or negative") for s in ev.graded()]


_extra_claim(12, "claim12", "The video's example episodes", "V(ST)",
             "E (8.3): (a) BTC, January 2023; (b) gold, March 2023; (c) BTC, June 2022; (d) USDJPYm, September 2021, "
             "as information. XRP 2022, BNB 2023, ETH 2025 and BNB 2025 cannot be tested here", "G, B; info",
             "XRP 2022, BNB 2023, ETH 2025 and BNB 2025 (8.5)")


# ───────────────────────────── 8.2: the six together (claims 13-22) ─────────────────────────────

@claim(13, "Each of the six makes more R per trade than ST: PPST 2.2x, RMI 2.5x, PS 2.7x, PMAX 3.4x, SMB 4.4x, VST "
           "12.9x, in that order", "V(six), V(ST)",
       "R per trade(s) > R per trade(ST): D, six parts; each ratio: F (the video's figure, boundary 1), six parts, "
       "testable only where ST's R per trade is above 0 (8.1); the order: O, Spearman's rank correlation of the six "
       "scripts' R per trade themselves (not the ratios) with the video's order", "G, B")
def _c13(ev: Evidence3):
    out = []
    for s in ev.graded():
        st = vid_of(s, "st")
        sst = _need(ev, st)
        rst = point(st_mean, [sst])
        ours, six = {}, []
        for key in SIX:
            v = vid_of(s, key)
            sv = _need(ev, v)
            six.append(sv)
            rows = _rows((_label(key), v), ("V(ST)", st))
            rv = point(st_mean, [sv])
            ours[key] = rv
            out.append(_d(ev, 13, f"R per trade({NAME[key]}) > R per trade(ST)", s, rows,
                          "R per trade(s) > R per trade(ST): D", rv, rst, ">",
                          f"{_fmt(rv, 'R')} against {_fmt(rst, 'R')}", [sv, sst]))
            fig = CLAIM13_ORDER[key]
            test = f"R per trade({NAME[key]}) / R per trade(ST): F ({fig}, boundary 1)"
            if rst > 0:
                out.append(ev.f(13, f"R per trade({NAME[key]}) / R per trade(ST)", s, rows, test, _ratio_of_means,
                                [sv, sst], fig, "ratio", "ratio"))
            else:
                out.append(ev.cannot(13, f"R per trade({NAME[key]}) / R per trade(ST)", s, rows, test, "F",
                                     f"{DENOMINATOR}: ST's R per trade is not above 0", video=fig, unit="ratio",
                                     samples=[sv, sst], boundary="ratio"))
        vals = [ours[k] for k in SIX]
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SIX])
        if any(math.isnan(x) for x in vals):
            out.append(ev.cannot(13, "the order", s, rows, "the order: O (Spearman's rank correlation > 0)", "O",
                                 "a script has no trade with a finite R", samples=six))
        else:
            rho = spearman(vals, [CLAIM13_ORDER[k] for k in SIX])
            out.append(ev.part(13, "the order", s, rows, "the order: O (Spearman's rank correlation > 0)", "O",
                               None if math.isnan(rho) else bool(rho > 0), why="no spread of ranks", ours=rho,
                               unit="rho", shown=f"Spearman {rho:.3f}; " + ", ".join(
                                   f"{NAME[k]} {_fmt(ours[k], 'R')}" for k in SIX), samples=six,
                               figures={"r_per_trade": {NAME[k]: ours[k] for k in SIX}}))
    return out


def _median_ratio(*ds: Draws) -> np.ndarray:
    """The median of the six ratios R per year(s) / R per year(ST), draw by draw (the last draws are ST's)."""
    st = st_per_year(ds[-1])
    r = np.stack([_div(st_per_year(d), st, st > 0) for d in ds[:-1]])
    return np.where(np.isnan(r).any(axis=0), NAN, np.median(r, axis=0))


@claim(14, "Per year they make about 1.5 times ST's R; with costs doubled, more than 2 times",
       "V(six), V(ST) at x1.0 and x2.0",
       "the median of the six ratios of R per year at x1.0: F (1.5); the median at x2.0 > 2: B. Cannot be tested on a "
       "market where ST's R per year at that cost is not above 0", "G, B")
def _c14(ev: Evidence3):
    out = []
    for s in ev.graded():
        vids = [vid_of(s, k) for k in SIX] + [vid_of(s, "st")]
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SEVEN])
        s1 = [_need(ev, v) for v in vids]
        if point(st_per_year, [s1[-1]]) > 0:
            out.append(ev.f(14, "the median ratio of R per year at x1.0", s, rows,
                            "the median of the six ratios of R per year at x1.0: F (1.5)", _median_ratio, s1, 1.5,
                            "ratio", "ratio"))
        else:
            out.append(ev.cannot(14, "the median ratio of R per year at x1.0", s, rows,
                                 "the median of the six ratios of R per year at x1.0: F (1.5)", "F",
                                 f"{DENOMINATOR}: ST's R per year at x1.0 is not above 0", video=1.5, unit="ratio", samples=s1,
                                 boundary="ratio"))
        s2 = [_need(ev, v, cost=2.0) for v in vids]
        fx = [_fixed(ev, v) for v in vids]
        fixed = point(_median_ratio, fx) if all(x is not None for x in fx) else NAN
        if point(st_per_year, [s2[-1]]) > 0:
            m2 = point(_median_ratio, s2)
            out.append(ev.part(14, "the median ratio of R per year at x2.0 > 2", s, rows,
                               "the median at x2.0 > 2: B", "B", None if math.isnan(m2) else bool(m2 > 2.0),
                               why="a ratio that does not exist", ours=m2, unit="ratio", shown=_fmt(m2, "ratio"),
                               fixed_x2=fixed, x2_same=_fx2(ev, *vids), samples=s2))
        else:
            out.append(ev.cannot(14, "the median ratio of R per year at x2.0 > 2", s, rows,
                                 "the median at x2.0 > 2: B", "B", f"{DENOMINATOR}: ST's R per year at x2.0 is not "
                                 "above 0", fixed_x2=fixed, x2_same=_fx2(ev, *vids), samples=s2))
    return out


@claim(15, "Each wins less often than ST, but has a bigger mean winner", "V(six), V(ST)",
       "win rate < ST's: D, all six; mean winner > ST's: D, all six", "G, B")
def _c15(ev: Evidence3):
    out = []
    for s in ev.graded():
        st = _need(ev, vid_of(s, "st"))
        w0, m0 = point(st_win, [st]), point(st_mean_win, [st])
        why: List[str] = []
        read = {key: _guarded(lambda: _need(ev, vid_of(s, key)), why) for key in SIX}
        win = {NAME[k]: None if x is None else _cmp(point(st_win, [x]), w0, "<") for k, x in read.items()}
        mw = {NAME[k]: None if x is None else _cmp(point(st_mean_win, [x]), m0, ">") for k, x in read.items()}
        smp = [st] + [x for x in read.values() if x is not None]
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SEVEN])
        out.append(_m(ev, 15, "win rate < ST's, all six", s, rows, "win rate < ST's: D, all six", win, 6, "all six",
                      note="; ".join(x for x in (f"ST's win rate {_fmt(w0, 'share')}", _why_note(why)) if x),
                      samples=smp))
        out.append(_m(ev, 15, "mean winner > ST's, all six", s, rows, "mean winner > ST's: D, all six", mw, 6,
                      "all six", note="; ".join(x for x in (f"ST's mean winner {_fmt(m0, 'R')}", _why_note(why)) if x),
                      samples=smp))
    return out


@claim(16, "Each passes the video's five checks", "V(six)",
       "per market, for each of the six: R > 0 in cw-a and in cw-b; R without the five best > 0; R at x2.0 > 0 (all "
       "D). The claim holds on a market when all six pass all three. Pooled over gold and BTC, as information: at "
       "least 37 trades (200 x 2 / 11) and R > 0 on both markets", "G, B")
def _c16(ev: Evidence3):
    out = []
    for s in ev.graded():
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SIX])
        if ev.halves:
            halves, why, smp, rh = {}, [], [], {w: {} for w in ev.halves}
            for key in SIX:
                v = vid_of(s, key)
                hs = [_guarded(lambda w=w: _need(ev, v, w), why) for w in ev.halves]
                if any(x is None for x in hs):
                    halves[NAME[key]] = None
                    continue
                smp += hs
                rs = [point(st_total, [x]) for x in hs]
                for w, r in zip(ev.halves, rs):
                    rh[w][NAME[key]] = r
                halves[NAME[key]] = bool(all(r > 0 for r in rs))
            out.append(_m(ev, 16, "R > 0 in cw-a and in cw-b, all six", s, rows,
                          "R > 0 in cw-a and in cw-b: D, all six", halves, 6, "all six", note=_why_note(why),
                          samples=smp, figures={f"r_{w}": rh[w] for w in ev.halves}))
        else:
            out.append(ev.cannot(16, "R > 0 in cw-a and in cw-b, all six", s, rows,
                                 "R > 0 in cw-a and in cw-b: D, all six", "M",
                                 f"{ev.window} has no halves (3.1 defines cw-a and cw-b for cw only)"))
        ex5: Dict[str, Optional[bool]] = {}
        x2: Dict[str, Optional[bool]] = {}
        fixed: Dict[str, Optional[bool]] = {}
        why, s1, s2 = [], [], []
        for key in SIX:
            v = vid_of(s, key)
            sm = _guarded(lambda: _need(ev, v), why)
            if sm is None:
                ex5[NAME[key]] = x2[NAME[key]] = fixed[NAME[key]] = None
                continue
            sm2 = _need(ev, v, cost=2.0)
            s1.append(sm)
            s2.append(sm2)
            ex5[NAME[key]] = bool(point(st_total, [sm]) - float(_top(sm.r[None, :], BEST)[0]) > 0) if len(sm.r) \
                else False
            x2[NAME[key]] = bool(point(st_total, [sm2]) > 0)
            sf = _fixed(ev, v)
            fixed[NAME[key]] = None if sf is None else bool(point(st_total, [sf]) > 0)
        out.append(_m(ev, 16, "R without the five best > 0, all six", s, rows, "R without the five best > 0: D, all six",
                      ex5, 6, "all six", note=_why_note(why), samples=s1))
        p = _m(ev, 16, "R at x2.0 > 0, all six", s, rows, "R at x2.0 > 0: D, all six", x2, 6, "all six",
               note=_why_note(why), samples=s2)
        p["x2_same"] = _fx2(ev, *[vid_of(s, k) for k in SIX])
        read = [NAME[k] for k in SIX if x2[NAME[k]] is not None]
        have = all(fixed[k] is not None for k in read)
        p["fixed_x2"] = float(sum(1 for k in read if fixed[k])) if have else NAN
        p["note"] += "; the fixed-trade x2 copies: " + (", ".join(
            f"{k} {'yes' if fixed[k] else 'no'}" if k in read else f"{k} cannot be tested" for k in fixed)
            if have else "not computed")
        out.append(p)
    gb = [x for x in SYMBOLS if x in ev.graded()]
    if len(gb) == 2:
        pooled = "+".join(SYMBOLS)
        n37: Dict[str, Optional[bool]] = {}
        both: Dict[str, Optional[bool]] = {}
        why, smp, counts = [], [], {}
        for key in SIX:
            ss = [_guarded(lambda x=x: _need(ev, vid_of(x, key)), why) for x in SYMBOLS]
            if any(x is None for x in ss):
                n37[NAME[key]] = both[NAME[key]] = None
                continue
            smp += ss
            counts[NAME[key]] = int(sum(x.n_all for x in ss))
            n37[NAME[key]] = bool(counts[NAME[key]] >= CLAIM16_TRADES)
            both[NAME[key]] = bool(all(point(st_total, [x]) > 0 for x in ss))
        rows = _rows(*[(_label(k), "gold and BTC") for k in SIX])
        out.append(_m(ev, 16, "pooled over gold and BTC: at least 37 trades, all six", pooled, rows,
                      "at least 37 trades (200 x 2 / 11): information", n37, 6, "all six", info=True, in_word=True,
                      note="; ".join(x for x in ("trades " + ", ".join(f"{k} {n}" for k, n in counts.items()),
                                                 _why_note(why)) if x), samples=smp, figures={"trades": counts}))
        out.append(_m(ev, 16, "pooled over gold and BTC: R > 0 on both markets, all six", pooled, rows,
                      "R > 0 on both markets: information", both, 6, "all six", info=True, in_word=True,
                      note=_why_note(why), samples=smp))
    return out


@claim(17, "On the coins each has PF above 1.7; on gold their PFs lie between 1.4 and 2.8", "V(six)",
       "BTC: PF > 1.7, B, all six; gold: PF in [1.4, 2.8], B, all six. The count is reported",
       "G (gold part), B (coins part)")
def _c17(ev: Evidence3):
    out = []
    for s in ev.graded():
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SIX])
        why: List[str] = []
        read = {k: _guarded(lambda: _need(ev, vid_of(s, k)), why) for k in SIX}
        pfs = {NAME[k]: (NAN if x is None else point(st_pf, [x])) for k, x in read.items()}
        smp = [x for x in read.values() if x is not None]
        note = "; ".join(x for x in ("PFs " + ", ".join(f"{k} {_fmt(p, 'PF')}" for k, p in pfs.items()),
                                     _why_note(why)) if x)
        if s == BTC:
            v = {k: (None if math.isnan(p) else bool(p > CLAIM17_BTC)) for k, p in pfs.items()}
            out.append(_m(ev, 17, "BTC (the coins): PF > 1.7, all six", s, rows, "BTC: PF > 1.7, B, all six", v, 6,
                          "all six", note=note, samples=smp, figures={"pf": pfs}))
        else:
            v = {k: (None if math.isnan(p) else bool(CLAIM17_GOLD[0] <= p <= CLAIM17_GOLD[1])) for k, p in pfs.items()}
            out.append(_m(ev, 17, "gold: PF in [1.4, 2.8], all six", s, rows, "gold: PF in [1.4, 2.8], B, all six", v,
                          6, "all six", note=note, samples=smp, figures={"pf": pfs}))
    return out


def _pooled_pf(*ds: Draws) -> np.ndarray:
    return pf_of(np.concatenate([d.r for d in ds], axis=1))


@claim(18, "Forex is flat (five of the six make about nothing; VST 2.27), and the indexes lose (five of the six; PS "
           "just above water)", "V(six) on EURUSDm, GBPUSDm, USDJPYm (pooled: their trades together) and USTECm",
       "FX: the five other than VST about nothing, Z; VST's pooled FX PF: F (2.27). USTECm: the five other than PS "
       "PF < 1, D; PS just above water, Z", "info", untestable="the S&P 500 half (8.5)")
def _c18(ev: Evidence3):
    out = []
    fx = _markets_of(ev, FX)
    pooled = "+".join(FX)
    for key in SIX:
        rows = _rows((_label(key), " / ".join(FX)))
        vst = key == "vst"
        test = ("VST's pooled FX PF: F (2.27)" if vst else
                f"the pooled FX PF of {NAME[key]} about nothing [0.9, 1.1]: Z")
        part = "FX pooled: VST's PF" if vst else f"FX pooled: {NAME[key]} about nothing"
        cls = "F" if vst else "Z"
        kw = {"video": 2.27, "unit": "PF", "boundary": "pf"} if vst else {"unit": "PF"}
        if len(fx) < len(FX):
            out.append(ev.cannot(18, part, pooled, rows, test, cls, f"the pooled FX needs {', '.join(FX)} on "
                                 f"{ev.window}", **kw))
            continue

        def one(key=key, rows=rows, test=test, part=part):
            ss = [_need(ev, vid_of(x, key)) for x in FX]
            if key == "vst":
                return ev.f(18, part, pooled, rows, test, _pooled_pf, ss, 2.27, "pf", "PF")
            p = point(_pooled_pf, ss)
            return ev.part(18, part, pooled, rows, test, "Z",
                           None if math.isnan(p) else bool(PF_NOTHING[0] <= p <= PF_NOTHING[1]),
                           why="a PF that does not exist", ours=p, unit="PF", shown=_fmt(p, "PF"), samples=ss)
        _info_part(ev, out, one, 18, part, pooled, rows, test, cls, **kw)
    for key in SIX:
        rows = _rows((_label(key), NASDAQ))
        if key == "ps":
            test, part, cls = "PS just above water (1.0, 1.1]: Z", "USTECm: PS just above water", "Z"
        else:
            test, part, cls = f"{NAME[key]}'s PF < 1: D", f"USTECm: {NAME[key]}'s PF < 1", "D"
        if NASDAQ not in _markets_of(ev, (NASDAQ,)):
            out.append(_no_market(ev, 18, part, NASDAQ, rows, test, cls))
            continue

        def one(key=key, rows=rows, test=test, part=part):
            sm = _need(ev, vid_of(NASDAQ, key))
            p = point(st_pf, [sm])
            if key == "ps":
                return ev.part(18, part, NASDAQ, rows, test, "Z",
                               None if math.isnan(p) else bool(PF_JUST_ABOVE[0] < p <= PF_JUST_ABOVE[1]),
                               why="a PF that does not exist", ours=p, unit="PF", shown=_fmt(p, "PF"), samples=[sm])
            return _d(ev, 18, part, NASDAQ, rows, test, p, 1.0, "<", _fmt(p, "PF"), [sm])
        _info_part(ev, out, one, 18, part, NASDAQ, rows, test, cls)
    return out


@claim(19, "Longs carry all six; on five of them the shorts are about break-even or worse (VST is the exception)",
       "V(six)", "R(longs) > R(shorts): D, all six; the five other than VST about break-even or worse: Z", "G, B")
def _c19(ev: Evidence3):
    out = []
    for s in ev.graded():
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SIX])
        longs, worse, why, smp, sides = {}, {}, [], {}, {}
        for key in SIX:
            sm = _guarded(lambda: _need(ev, vid_of(s, key)), why)
            rl, rs = (NAN, NAN) if sm is None else (_side_r(sm, 1), _side_r(sm, -1))
            if sm is not None:
                smp[key] = sm
                sides[NAME[key]] = {"longs": rl, "shorts": rs}
            longs[NAME[key]] = None if sm is None else bool(rl > rs)
            if key != "vst":
                worse[NAME[key]] = bool(rs <= Z_SHARE * rl) if (sm is not None and rl > 0) else None
        out.append(_m(ev, 19, "R(longs) > R(shorts), all six", s, rows, "R(longs) > R(shorts): D, all six", longs, 6,
                      "all six", note=_why_note(why), samples=list(smp.values()), figures={"r": sides}))
        out.append(_m(ev, 19, "the five other than VST: shorts about break-even or worse", s,
                      _rows(*[(_label(k), vid_of(s, k)) for k in SIX if k != "vst"]),
                      "R(shorts) <= 0.25 x R(longs), where R(longs) > 0: Z, the five other than VST", worse, 5,
                      "the five other than VST", note=_why_note([w for w in why if vid_of(s, "vst") not in w]),
                      samples=[x for k, x in smp.items() if k != "vst"],
                      figures={"r": {k: x for k, x in sides.items() if k != "VST"}}))
    return out


@claim(20, "2025 was flat or negative for most of the six", "V(six)",
       "R of 2025 flat or negative (Z) for at least 4 of 6 (M)", "G, B")
def _c20(ev: Evidence3):
    out = []
    year = 2025
    for s in ev.graded():
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SIX])
        part, test = f"R of {year} flat or negative for at least 4 of 6", \
            f"R of {year} flat or negative (Z) for at least 4 of 6 (M)"
        inside, yrs, why = _year_span(ev, s, year)
        if not inside:                                 # the window holds no such year: no script can be tested
            out.append(ev.cannot(20, part, s, rows, test, "M", why))
            continue
        v: Dict[str, Optional[bool]] = {}
        un: List[str] = []
        smp, ry = [], {}
        for key in SIX:
            sm = _guarded(lambda: _need(ev, vid_of(s, key)), un)
            if sm is None:                             # 8.1 class M: it counts as not holding, the reason reported
                v[NAME[key]] = None
                continue
            smp.append(sm)
            r_year, yrs, _w = _year_r(ev, sm, year)
            rpy = point(st_per_year, [sm])
            ry[NAME[key]] = {"r_year": r_year, "r_per_year": rpy}
            v[NAME[key]] = _flat_or_negative(r_year, rpy, yrs)
        out.append(_m(ev, 20, part, s, rows, test, v, MOST_OF_SIX, "most: 4 of 6", note=_why_note(un), samples=smp,
                      figures={"year": year, "r": ry}))
    return out


def best_trades(s: Sample, k: int = BEST) -> Tuple[np.ndarray, np.ndarray]:
    """The (entry, exit) fills of a sample's k best trades by R (all of them with fewer than k)."""
    if not len(s.r):
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    o = np.argsort(-s.r, kind="stable")[:k]
    return s.entry_s[o], s.exit_s[o]


def overlaps(a0: int, a1: int, b0: int, b1: int, share: float = CLAIM21_SHARE) -> bool:
    """Claim 21: two holding intervals overlap, strictly, for at least ``share`` of the shorter one."""
    ov = min(a1, b1) - max(a0, b0)
    return bool(ov > 0 and ov >= share * min(a1 - a0, b1 - b0))


@claim(21, "They mostly catch the same big moves", "V(six)",
       "for each script, how many of its five best trades (by R) overlap, for at least half of the shorter holding "
       "interval, one of the five best trades of another of the six. The claim holds when that number is at least 3 "
       "for at least 4 of the six (M)", "G, B")
def _c21(ev: Evidence3):
    out = []
    for s in ev.graded():
        why: List[str] = []
        read = {key: _guarded(lambda: _need(ev, vid_of(s, key)), why) for key in SIX}
        best = {key: None if x is None else best_trades(x) for key, x in read.items()}
        v: Dict[str, Optional[bool]] = {}
        counts: Dict[str, object] = {}
        for key in SIX:
            if best[key] is None:                      # not examinable: not holding (8.1, M), and not among the others
                v[NAME[key]], counts[NAME[key]] = None, "-"
                continue
            others = [(int(a), int(z)) for k2 in SIX if k2 != key and best[k2] is not None for a, z in zip(*best[k2])]
            mine = list(zip(*best[key]))
            c = sum(1 for a, z in mine if any(overlaps(int(a), int(z), b0, b1) for b0, b1 in others))
            counts[NAME[key]] = c
            v[NAME[key]] = None if not mine else bool(c >= CLAIM21_MIN)
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SIX])
        out.append(_m(ev, 21, "the five best trades overlap another script's, at least 3 of 5, for at least 4 of 6", s,
                      rows, "at least 3 of the five best overlapping, for at least 4 of the six (M)", v, MOST_OF_SIX,
                      "most: 4 of 6", note="; ".join(x for x in ("overlapping best trades " + ", ".join(
                          f"{k} {c}" for k, c in counts.items()), _why_note(why)) if x),
                      samples=[x for x in read.values() if x is not None], figures={"overlapping": counts}))
    return out


def _median_win(*ds: Draws) -> np.ndarray:
    w = np.stack([st_win(d) for d in ds])
    return np.where(np.isnan(w).any(axis=0), NAN, np.median(w, axis=0))


@claim(22, "They win about one trade in four, and ten losses in a row will happen", "V(six)",
       "the median of the six win rates: F (25%); the longest losing streak >= 10: B, all six", "G, B")
def _c22(ev: Evidence3):
    out = []
    for s in ev.graded():
        why: List[str] = []
        read = {k: _guarded(lambda: _need(ev, vid_of(s, k)), why) for k in SIX}
        ss = [x for x in read.values() if x is not None]
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SIX])
        part, test = "the median of the six win rates", "the median of the six win rates: F (25%)"
        if len(ss) < len(SIX):                         # (a): the median of six needs all six (READINGS)
            out.append(ev.cannot(22, part, s, rows, test, "F", _why_note(why), video=0.25, unit="share", samples=ss,
                                 boundary="none"))
        else:
            out.append(ev.f(22, part, s, rows, test, _median_win, ss, 0.25, "none", "share",
                            why="a script without a trade"))
        st = {NAME[k]: (None if x is None else longest_streak(x)["streak"]) for k, x in read.items()}
        out.append(_m(ev, 22, "the longest losing streak >= 10, all six", s, rows,
                      "the longest losing streak >= 10: B, all six",
                      {k: (None if n is None else bool(n >= CLAIM22_STREAK)) for k, n in st.items()}, 6, "all six",
                      note="; ".join(x for x in ("the longest streaks " + ", ".join(
                          f"{k} {'-' if n is None else n}" for k, n in st.items()), _why_note(why)) if x),
                      samples=ss, figures={"streak": st}))
    return out


# ───────────────────────────── 8.2: the six, script by script (claims 23-65) ─────────────────────────────

def _profile(ev: Evidence3, n: int, key: str, s: str, figs: Sequence[Tuple[str, float]], st_ratio=None,
             st_ratio_max=None) -> List[Dict[str, object]]:
    """The parts claims 23, 28, 36, 43, 50 and 59 share: trades per market-year, win rate, PF, R per year, R per year
    at x2.0 (with the fixed-trade x2 figure and x2_same), mean winner, trades per month, and trades / ST's trades."""
    v = vid_of(s, key)
    sm = _need(ev, v)
    lab = _label(key)
    rows = _rows((lab, v))
    out = []
    for what, fig in figs:
        if what == "trades a year":
            out.append(ev.f_count(n, "trades per market-year", s, rows, f"trades per market-year: F ({fig})", sm,
                                  sm.years, fig, "a market-year"))
        elif what == "win rate":
            out.append(ev.f(n, "win rate", s, rows, f"win rate: F ({fig:.0%})", st_win, [sm], fig, "none", "share"))
        elif what == "PF":
            out.append(ev.f(n, "PF", s, rows, f"PF: F ({fig})", st_pf, [sm], fig, "pf", "PF"))
        elif what == "R a year":
            out.append(ev.f(n, "R per year", s, rows, f"R per year: F ({fig})", st_per_year, [sm], fig, "r",
                            "R a year"))
        elif what == "R a year x2":
            s2, sf = _need(ev, v, cost=2.0), _fixed(ev, v)
            out.append(ev.f(n, "R per year at x2.0", s, rows, f"R per year at x2.0: F ({fig})", st_per_year, [s2], fig,
                            "r", "R a year", fixed=None if sf is None else [sf], x2_same=_fx2(ev, v),
                            note=_fixed_note(ev, v)))
        elif what == "mean winner":
            out.append(ev.f(n, "mean winner", s, rows, f"mean winner: F ({fig})", st_mean_win, [sm], fig, "r", "R",
                            why="no winner"))
        elif what == "trades a month":
            months = sm.years * YEAR_DAYS / MONTH_DAYS
            out.append(ev.f_count(n, "trades per month", s, rows, f"trades per month: F ({fig})", sm, months, fig,
                                  "a month"))
        elif what == "trades / ST":
            st = _need(ev, vid_of(s, "st"))
            out.append(ev.f_count_ratio(n, "trades / ST's trades", s, _rows((lab, v), ("V(ST)", st.vid)),
                                        f"trades / ST's: F ({fig})", sm, st, fig))
        else:
            raise ValueError(what)
    if st_ratio_max is not None:
        st = _need(ev, vid_of(s, "st"))
        k1, k2 = sm.n_all, st.n_all
        ratio = k1 / k2 if k2 else NAN
        out.append(ev.part(n, f"trades / ST's trades < {st_ratio_max[1]}", s, _rows((lab, v), ("V(ST)", st.vid)),
                           f"trades / ST's < {st_ratio_max[1]}: B", "B",
                           None if not k2 else bool(ratio < st_ratio_max[0]), why=DENOMINATOR, ours=ratio,
                           unit="ratio", shown=f"{k1} / {k2} = {_fmt(ratio, 'ratio')}", samples=[sm, st]))
    return out


@claim(23, "1,935 trades (a third fewer than ST), 27% winners, PF 1.34, 7R a year (4.9 at x2), mean winner 3.4R",
       "V(PPST), V(ST)",
       "trades per market-year: F (30.2); trades / ST's: F (0.64); win rate: F (27%); PF: F (1.34); R per year: F "
       "(7); at x2.0: F (4.9); mean winner: F (3.4)", "G, B")
def _c23(ev: Evidence3):
    out = []
    for s in ev.graded():
        out += _profile(ev, 23, "ppst", s, (("trades a year", 30.2), ("trades / ST", 0.64), ("win rate", 0.27),
                                            ("PF", 1.34), ("R a year", 7.0), ("R a year x2", 4.9),
                                            ("mean winner", 3.4)))
    return out


def _info_pf_below_one(ev: Evidence3, n: int, key: str, markets: Sequence[str]) -> List[Dict[str, object]]:
    """PF < 1 of V(key) on each claim market (D, information; claims 24 and 30), each market graded on its own."""
    out: List[Dict[str, object]] = []
    for m in markets:
        rows = _rows((_label(key), vid_of(m, key)))
        part = f"{m}: PF < 1"
        if m not in _markets_of(ev, (m,)):
            out.append(_no_market(ev, n, part, m, rows, "PF < 1: D", "D"))
            continue

        def one(m=m, rows=rows, part=part):
            sm = _need(ev, vid_of(m, key))
            p = point(st_pf, [sm])
            return _d(ev, n, part, m, rows, "PF < 1: D", p, 1.0, "<", _fmt(p, "PF"), [sm])
        _info_part(ev, out, one, n, part, m, rows, "PF < 1: D", "D")
    return out


@claim(24, "Its best markets are Solana (2.6) and BNB (2); it loses on the S&P 500, the NASDAQ, EURUSD and GBPUSD",
       "V(PPST)", "PF < 1 on USTECm, EURUSDm and GBPUSDm, each: D. Solana, BNB and the S&P 500 cannot be tested here",
       "info", untestable="Solana, BNB and the S&P 500 (8.5)")
def _c24(ev: Evidence3):
    return _info_pf_below_one(ev, 24, "ppst", (NASDAQ, "EURUSDm", "GBPUSDm"))


def _r_reported(ev: Evidence3, n: int, key: str, which: str, s: str, why: str) -> Dict[str, object]:
    v = vid_of(s, key, which)
    sm = _need(ev, v)
    r = point(st_total, [sm])
    return ev.part(n, "R > 0 (reported)", s, _rows((_label(key, which), v)), f"R > 0, reported ({why})", "D",
                   bool(r > 0), ours=r, unit="R", shown=f"total R {r:.2f}", info=True, in_word=False, samples=[sm])


@claim(25, "With the EMA200: PF 1.47 in both halves, and 9 of 11 markets profitable", "K(PPST)",
       "PF in cw-a and in cw-b: F (1.47) each. The markets part cannot be tested per market; R > 0 on gold and BTC is "
       "reported", "G, B", untestable="9 of 11 markets (8.5)")
def _c25(ev: Evidence3):
    out = []
    for s in ev.graded():
        k = vid_of(s, "ppst", "K")
        rows = _rows(("K(PPST)", k))
        for w, part in zip(HALVES, ("PF in cw-a", "PF in cw-b")):
            if w in ev.halves:
                out.append(ev.f(25, part, s, rows, f"PF({w}): F (1.47)", st_pf, [_need(ev, k, w)], 1.47, "pf", "PF"))
            else:
                out.append(ev.cannot(25, part, s, rows, f"PF({w}): F (1.47)", "F",
                                     f"{ev.window} has no halves (3.1 defines cw-a and cw-b for cw only)", video=1.47, unit="PF",
                                     boundary="pf"))
        out.append(_r_reported(ev, 25, "ppst", "K", s, "9 of 11 markets cannot be tested, 8.5"))
    return out


_extra_claim(26, "claim26", "One fast candle does not move the line; it moves only when the swings move",
             "the PPST port, 4H, cw",
             "the share of bars on which TSL changes while no pivot is confirmed on that bar and the trend does not "
             "flip. The literal claim holds only at 0 (C). It is expected not to hold, because the line carries an ATR "
             "term that changes every bar. The practical version is claim 23's trade ratio", "G, B")
_extra_claim(27, "claim27", "Gold 4H, March 2023: one buy, no flip, +6.3R while ST took seven trades. BTC, October "
             "2026: a buy stopped within a day", "V(PPST), V(ST)", "E (8.3)", "G, B")


@claim(28, "1,822 trades, 26% winners, PF 1.37, 7.5R a year, two or three trades a month, 5.3R a year at x2", "V(RMI)",
       "trades per market-year: F (28.4); win rate: F (26%); PF: F (1.37); R per year: F (7.5); trades per month: B, "
       "[2, 3]; R per year at x2.0: F (5.3)", "G, B")
def _c28(ev: Evidence3):
    out = []
    for s in ev.graded():
        out += _profile(ev, 28, "rmi", s, (("trades a year", 28.4), ("win rate", 0.26), ("PF", 1.37),
                                           ("R a year", 7.5), ("R a year x2", 5.3)))
        v = vid_of(s, "rmi")
        sm = _need(ev, v)
        months = sm.years * YEAR_DAYS / MONTH_DAYS
        x = sm.n_all / months
        out.append(ev.part(28, "trades per month in [2, 3]", s, _rows(("V(RMI)", v)), "trades per month: B, [2, 3]",
                           "B", bool(CLAIM28_MONTH[0] <= x <= CLAIM28_MONTH[1]), ours=x, unit="a month",
                           shown=_fmt(x, "a month"), samples=[sm]))
    return out


@claim(29, "It held in both halves: PF 1.48 in the older half; the newer half below 1.37", "V(RMI)",
       "PF(cw-a): F (1.48); PF(cw-b) < PF(cw): D, and PF(cw-b) > 1: B", "G, B")
def _c29(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "rmi")
        rows = _rows(("V(RMI)", v))
        if not ev.halves:
            why = f"{ev.window} has no halves (3.1 defines cw-a and cw-b for cw only)"
            out += [ev.cannot(29, "PF(cw-a)", s, rows, "PF(cw-a): F (1.48)", "F", why, video=1.48, unit="PF",
                              boundary="pf"),
                    ev.cannot(29, "PF(cw-b) < PF(cw)", s, rows, "PF(cw-b) < PF(cw): D", "D", why),
                    ev.cannot(29, "PF(cw-b) > 1", s, rows, "PF(cw-b) > 1: B", "B", why)]
            continue
        sa, sb, sw = _need(ev, v, "cw-a"), _need(ev, v, "cw-b"), _need(ev, v)
        out.append(ev.f(29, "PF(cw-a)", s, rows, "PF(cw-a): F (1.48)", st_pf, [sa], 1.48, "pf", "PF"))
        pb, pw = point(st_pf, [sb]), point(st_pf, [sw])
        out.append(_d(ev, 29, "PF(cw-b) < PF(cw)", s, rows, "PF(cw-b) < PF(cw): D", pb, pw, "<",
                      f"{_fmt(pb, 'PF')} against {_fmt(pw, 'PF')}", [sb, sw]))
        out.append(ev.part(29, "PF(cw-b) > 1", s, rows, "PF(cw-b) > 1: B", "B", _cmp(pb, 1.0, ">"),
                           why="a PF that does not exist", ours=pb, unit="PF", shown=_fmt(pb, "PF"), samples=[sb]))
    return out


@claim(30, "Two best trades on coins; Solana and BNB above 2; gold 1.45; the S&P 500 at 0.64, so keep it off stock "
           "indexes", "V(RMI)", "gold PF: F (1.45); USTECm PF < 1: D, information. The coins and the S&P 500 cannot be "
           "tested here", "G; info", untestable="the coins and the S&P 500 (8.5)")
def _c30(ev: Evidence3):
    out = []
    if GOLD in ev.graded():
        v = vid_of(GOLD, "rmi")
        out.append(ev.f(30, "gold PF", GOLD, _rows(("V(RMI)", v)), "gold PF: F (1.45)", st_pf, [_need(ev, v)], 1.45,
                        "pf", "PF"))
    out += _info_pf_below_one(ev, 30, "rmi", (NASDAQ,))
    return out


@claim(31, "2022 cost it 72R and 2025 another 59R, across the 11 markets", "V(RMI)",
       "R of 2022 < 0 and R of 2025 < 0: D (the video's amounts are pooled)", "G, B")
def _c31(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "rmi")
        sm = _need(ev, v)
        for year in (2022, 2025):
            r_year, _yrs, why = _year_r(ev, sm, year)
            rows = _rows(("V(RMI)", v))
            if r_year is None:
                out.append(ev.cannot(31, f"R of {year} < 0", s, rows, f"R of {year} < 0: D", "D", why))
            else:
                out.append(_d(ev, 31, f"R of {year} < 0", s, rows, f"R of {year} < 0: D", r_year, 0.0, "<",
                              f"R of {year} {r_year:.2f}", [sm]))
    return out


@claim(32, "ADX above 20 on the signal candle: PF 1.43, about the same in both halves", "K(RMI)",
       "PF: F (1.43); the halves about the same: Z", "G, B")
def _c32(ev: Evidence3):
    out = []
    for s in ev.graded():
        k = vid_of(s, "rmi", "K")
        rows = _rows(("K(RMI)", k))
        out.append(ev.f(32, "PF", s, rows, "PF: F (1.43)", st_pf, [_need(ev, k)], 1.43, "pf", "PF"))
        if not ev.halves:
            out.append(ev.cannot(32, "the halves about the same", s, rows, "the larger PF / the smaller <= 1.25: Z",
                                 "Z", f"{ev.window} has no halves (3.1 defines cw-a and cw-b for cw only)"))
            continue
        sa, sb = (_need(ev, k, w) for w in ("cw-a", "cw-b"))
        pa, pb = point(st_pf, [sa]), point(st_pf, [sb])
        ok = not (math.isnan(pa) or math.isnan(pb) or pa <= 0 or pb <= 0 or (math.isinf(pa) and math.isinf(pb)))
        ratio = max(pa, pb) / min(pa, pb) if ok else NAN
        out.append(ev.part(32, "the halves about the same", s, rows, "the larger PF / the smaller <= 1.25: Z", "Z",
                           bool(ratio <= SAME_HALVES) if ok else None, why="a PF that is not above 0 or does not exist",
                           ours=ratio, unit="ratio", shown=f"PF {_fmt(pa, 'PF')} (cw-a), {_fmt(pb, 'PF')} (cw-b)",
                           samples=[sa, sb], figures={"pf_cw-a": pa, "pf_cw-b": pb}))
    return out


@claim(33, "\"Don't add another oscillator\": trend strength helps more than an oscillator",
       "RMI with ADX20 and with O50, 4H, LS", "PF(ADX20) > PF(O50): D. The same on 1H and 1D as information", "G, B",
       kind="grader")
def _c33(ev: Evidence3):
    mod = ev.modules.get("rmi")
    pairs_fn = None if mod is None else D._attr(mod, GRADERS["claim33_pairs"][1])
    part_fn = None if mod is None else D._attr(mod, GRADERS["claim33_part"][1])
    if pairs_fn is None or part_fn is None:
        raise MissingExtra(f"tradeiq3_rules_rmi{'' if mod is not None else ' (not found)'} has none of "
                           f"claim33_pairs / claim33_part: expected {GRADERS['claim33_pairs'][3]} and "
                           f"{GRADERS['claim33_part'][3]}")
    out = []
    for s in ev.graded():
        a, z = ev.span(ev.window, s)
        for tf, ia, io, role in pairs_fn(s):
            bad = [x for x in (ia, io) if not _readable(ev, x)]
            if bad:                                    # 3.5: that timeframe's part alone cannot be tested
                why = "; ".join(f"{x} is {ev.not_examinable[(x, ev.window)]} on {ev.window} (3.5)" for x in bad)
                r = dict(part_fn(s, ev.window, tf, role, ia, io, NAN, NAN, 0, 0, a, z))
                r.update(holds=None, verdict=f"{CANNOT} ({why})", note=why)
                out.append(_grader_row(ev, r, 33, "rmi.claim33_part", s, []))
                continue
            sa, so = _need(ev, ia), _need(ev, io)
            r = dict(part_fn(s, ev.window, tf, role, ia, io, point(st_pf, [sa]), point(st_pf, [so]), len(sa.r),
                             len(so.r), a, z))
            out.append(_grader_row(ev, r, 33, "rmi.claim33_part", s, [sa, so]))
    return out


@claim(34, "Its sell needs a real fall, so it sells late and winners run", "V(RMI), V(ST)",
       "median holding time > ST's: D; mean winner > ST's: D", "G, B")
def _c34(ev: Evidence3):
    out = []
    for s in ev.graded():
        v, st = vid_of(s, "rmi"), vid_of(s, "st")
        sv, ss = _need(ev, v), _need(ev, st)
        rows = _rows(("V(RMI)", v), ("V(ST)", st))
        hv = float(np.median(sv.hold_h)) if len(sv.hold_h) else NAN
        hs = float(np.median(ss.hold_h)) if len(ss.hold_h) else NAN
        out.append(_d(ev, 34, "median holding time > ST's", s, rows, "median holding time > ST's: D", hv, hs, ">",
                      f"{hv:.1f} h against {hs:.1f} h", [sv, ss]))
        mv, ms = point(st_mean_win, [sv]), point(st_mean_win, [ss])
        out.append(_d(ev, 34, "mean winner > ST's", s, rows, "mean winner > ST's: D", mv, ms, ">",
                      f"{_fmt(mv, 'R')} against {_fmt(ms, 'R')}", [sv, ss]))
    return out


_none_claim(35, "BNB, October 2023 and October 2026", "no BNB (8.5)")


@claim(36, "9R a year, the best of the six; 1,987 trades, 26% winners, PF 1.42, 6.5R a year at x2", "V(PS), V(six)",
       "R per year: F (9), and the highest of the six: D; trades per market-year: F (31.0); win rate: F (26%); PF: F "
       "(1.42); R per year at x2.0: F (6.5)", "G, B")
def _c36(ev: Evidence3):
    out = []
    for s in ev.graded():
        prof = _profile(ev, 36, "ps", s, (("R a year", 9.0), ("trades a year", 31.0), ("win rate", 0.26),
                                          ("PF", 1.42), ("R a year x2", 6.5)))
        six = {k: _need(ev, vid_of(s, k)) for k in SIX}
        rp = {k: point(st_per_year, [x]) for k, x in six.items()}
        rows = _rows(*[(_label(k), vid_of(s, k)) for k in SIX])
        best = all(_cmp(rp["ps"], rp[k], ">") for k in SIX if k != "ps")
        bad = any(math.isnan(x) for x in rp.values())
        prof.insert(1, ev.part(36, "the highest R per year of the six", s, rows, "R per year the highest of the six: D",
                               "D", None if bad else bool(best), why="a figure that does not exist", ours=rp["ps"],
                               shown=", ".join(f"{NAME[k]} {_fmt(x, 'R a year')}" for k, x in rp.items()),
                               samples=list(six.values()), figures={"r_per_year": {NAME[k]: x for k, x in rp.items()}}))
        out += prof
    return out


def _removed(d1: Draws, d2: Draws) -> np.ndarray:
    t1 = d1.r.sum(axis=1)
    return _div(t1 - d2.r.sum(axis=1), t1, t1 > 0)


@claim(37, "Doubling the costs takes only 27% of its profit (ST: 55%)", "V(PS), V(ST) at x1.0 and x2.0",
       "PS's share removed: F (0.27, boundary 0.5); PS's share < ST's: D", "G, B")
def _c37(ev: Evidence3):
    out = []
    for s in ev.graded():
        ps, st = vid_of(s, "ps"), vid_of(s, "st")
        p1, p2, pf = _need(ev, ps), _need(ev, ps, cost=2.0), _fixed(ev, ps)
        s1, s2, sf = _need(ev, st), _need(ev, st, cost=2.0), _fixed(ev, st)
        rows = _rows(("V(PS)", ps), ("V(ST)", st))
        note = "our costs carry no financing (4.3)"
        share_ps = point(_removed, [p1, p2])
        share_st = point(_removed, [s1, s2])
        if point(st_total, [p1]) > 0:
            out.append(ev.f(37, "PS's share removed by doubling the costs", s, _rows(("V(PS)", ps)),
                            "PS's share removed: F (0.27, boundary 0.5)", _removed, [p1, p2], 0.27, "half", "share",
                            fixed=None if pf is None else [p1, pf], x2_same=_fx2(ev, ps), note=note))
        else:
            out.append(ev.cannot(37, "PS's share removed by doubling the costs", s, _rows(("V(PS)", ps)),
                                 "PS's share removed: F (0.27, boundary 0.5)", "F",
                                 f"{DENOMINATOR}: PS's R at x1.0 is not above 0", video=0.27, unit="share", x2_same=_fx2(ev, ps),
                                 note=note, samples=[p1, p2], boundary="half"))
        fx = NAN
        if pf is not None and sf is not None:
            a, b = point(_removed, [p1, pf]), point(_removed, [s1, sf])
            fx = a - b if not (math.isnan(a) or math.isnan(b)) else NAN
        p = _d(ev, 37, "PS's share < ST's", s, rows, "PS's share < ST's: D", share_ps, share_st, "<",
               f"{_fmt(share_ps, 'share')} against {_fmt(share_st, 'share')}", [p1, p2, s1, s2],
               why=f"{DENOMINATOR}: an R at x1.0 is not above 0", note=note)
        p["x2_same"], p["fixed_x2"] = _fx2(ev, ps, st), fx
        out.append(p)
    return out


@claim(38, "Without its five best trades, still almost 300R across the 11 markets (ST: 48R)", "V(PS), V(ST)",
       "R without the five best > 0: D; the share of R kept without the five best, PS's > ST's: D", "G, B")
def _c38(ev: Evidence3):
    out = []
    for s in ev.graded():
        ps, st = vid_of(s, "ps"), vid_of(s, "st")
        sp, ss = _need(ev, ps), _need(ev, st)
        rows = _rows(("V(PS)", ps), ("V(ST)", st))

        def kept(sm: Sample) -> Tuple[float, float]:
            tot = float(sm.r.sum())
            ex = tot - float(_top(sm.r[None, :], BEST)[0]) if len(sm.r) else 0.0
            return ex, (ex / tot if tot > 0 else NAN)
        ep, kp = kept(sp)
        es, ks = kept(ss)
        out.append(_d(ev, 38, "PS: R without the five best > 0", s, _rows(("V(PS)", ps)),
                      "R without the five best > 0: D", ep, 0.0, ">", f"{ep:.2f}R", [sp]))
        out.append(_d(ev, 38, "the share of R kept without the five best: PS's > ST's", s, rows,
                      "the share of R kept without the five best, PS's > ST's: D", kp, ks, ">",
                      f"{_fmt(kp, 'share')} against {_fmt(ks, 'share')}", [sp, ss],
                      why=f"{DENOMINATOR}: a total R is not above 0"))
    return out


@claim(39, "The widest: 9 of 11 markets, gold 1.6, and the only one of the six above water on the NASDAQ",
       "V(PS), V(six)", "gold PF: F (1.6); USTECm: PS's PF > 1, D, and the highest of the six, D (information)",
       "G; info", untestable="Solana, XRP; 9 of 11 markets (8.5)")
def _c39(ev: Evidence3):
    out = []
    if GOLD in ev.graded():
        v = vid_of(GOLD, "ps")
        out.append(ev.f(39, "gold PF", GOLD, _rows(("V(PS)", v)), "gold PF: F (1.6)", st_pf, [_need(ev, v)], 1.6, "pf",
                        "PF"))
    for s in ev.graded():
        out.append(_r_reported(ev, 39, "ps", "V", s, "9 of 11 markets cannot be tested, 8.5"))
    rows = _rows(*[(_label(k), vid_of(NASDAQ, k)) for k in SIX])
    ps_rows = _rows(("V(PS)", vid_of(NASDAQ, "ps")))
    if NASDAQ not in _markets_of(ev, (NASDAQ,)):
        out.append(_no_market(ev, 39, "USTECm: PS's PF > 1", NASDAQ, ps_rows, "PS's PF > 1: D", "D"))
        out.append(_no_market(ev, 39, "USTECm: PS's PF the highest of the six", NASDAQ, rows,
                              "PS's PF the highest of the six: D", "D"))
        return out

    def above_one():
        sp = _need(ev, vid_of(NASDAQ, "ps"))
        p = point(st_pf, [sp])
        return _d(ev, 39, "USTECm: PS's PF > 1", NASDAQ, ps_rows, "PS's PF > 1: D", p, 1.0, ">", _fmt(p, "PF"), [sp])

    def highest():
        six = {k: _need(ev, vid_of(NASDAQ, k)) for k in SIX}
        pfs = {k: point(st_pf, [x]) for k, x in six.items()}
        bad = any(math.isnan(x) for x in pfs.values())
        return ev.part(39, "USTECm: PS's PF the highest of the six", NASDAQ, rows, "PS's PF the highest of the six: D",
                       "D", None if bad else bool(all(pfs["ps"] > pfs[k] for k in SIX if k != "ps")),
                       why="a PF that does not exist", ours=pfs["ps"],
                       shown=", ".join(f"{NAME[k]} {_fmt(x, 'PF')}" for k, x in pfs.items()),
                       samples=list(six.values()), figures={"pf": {NAME[k]: x for k, x in pfs.items()}})
    _info_part(ev, out, above_one, 39, "USTECm: PS's PF > 1", NASDAQ, ps_rows, "PS's PF > 1: D", "D")
    _info_part(ev, out, highest, 39, "USTECm: PS's PF the highest of the six", NASDAQ, rows,
               "PS's PF the highest of the six: D", "D")
    return out


@claim(40, "Longs made nearly all of its profit; shorts only broke even; its worst run was 20 losses in a row (XRP)",
       "V(PS)", "R(longs) >= 0.75 x total R: B (\"nearly all\"); shorts about break-even (|R(shorts)| <= 0.25 x "
       "R(longs)): Z; the longest streak is reported (XRP cannot be tested)", "G, B", untestable="XRP (8.5)")
def _c40(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "ps")
        sm = _need(ev, v)
        rows = _rows(("V(PS)", v))
        tot, rl, rs = point(st_total, [sm]), _side_r(sm, 1), _side_r(sm, -1)
        out.append(ev.part(40, "R(longs) >= 0.75 x total R", s, rows, "R(longs) >= 0.75 x total R: B", "B",
                           bool(rl >= CLAIM40_LONGS * tot) if tot > 0 else None,
                           why=f"{DENOMINATOR}: total R is not above 0", ours=rl / tot if tot > 0 else NAN,
                           unit="share", shown=f"R(longs) {rl:.2f} of total R {tot:.2f}", samples=[sm]))
        out.append(ev.part(40, "shorts about break-even", s, rows, "|R(shorts)| <= 0.25 x R(longs): Z", "Z",
                           bool(abs(rs) <= Z_SHARE * rl) if rl > 0 else None, why="R(longs) is not above 0", ours=rs,
                           unit="R", shown=f"R(shorts) {rs:.2f}, R(longs) {rl:.2f}", samples=[sm]))
        ls = longest_streak(sm)
        out.append(ev.part(40, "the longest losing streak (reported)", s, rows, "the longest streak is reported",
                           "info", None, verdict="information", ours=ls["streak"], unit="trades",
                           shown=f"{ls['streak']} losses in a row ({ls['streak_r']:.2f}R, {ls['days']:.0f} days)",
                           info=True, in_word=False, samples=[sm], figures=ls))
    return out


@claim(41, "The EMA200 lifts PF from 1.42 to 1.59, with 10 of 11 markets profitable", "K(PS), V(PS)",
       "PF(K) > PF(V): D; PF(K): F (1.59)", "G, B", untestable="10 of 11 markets (8.5)")
def _c41(ev: Evidence3):
    return _k_lifts(ev, 41, "ps", 1.59) + [_r_reported(ev, 41, "ps", "K", s, "10 of 11 markets cannot be tested, 8.5")
                                           for s in ev.graded()]


def _k_lifts(ev: Evidence3, n: int, key: str, fig: float) -> List[Dict[str, object]]:
    """PF(K) > PF(V): D and PF(K): F (claims 41, 54, 63)."""
    out = []
    for s in ev.graded():
        v, k = vid_of(s, key), vid_of(s, key, "K")
        sv, sk = _need(ev, v), _need(ev, k)
        rows = _rows((_label(key, "K"), k), (_label(key), v))
        pk, pv = point(st_pf, [sk]), point(st_pf, [sv])
        out.append(_d(ev, n, "PF(K) > PF(V)", s, rows, "PF(K) > PF(V): D", pk, pv, ">",
                      f"{_fmt(pk, 'PF')} against {_fmt(pv, 'PF')}", [sk, sv]))
        out.append(ev.f(n, "PF(K)", s, _rows((_label(key, "K"), k)), f"PF(K): F ({fig})", st_pf, [sk], fig, "pf",
                        "PF"))
    return out


_extra_claim(42, "claim42", "Gold, October 2026: a long on a Friday, stopped on the Monday. ETH, February 2025: one "
             "short, +5.1R", "V(PS)", "the gold episode: E (8.3); ETH cannot be tested here", "G",
             "ETH (8.5)")


@claim(43, "1,369 trades (less than half of ST's), 26% winners, PF 1.49, almost 8R a year from about two trades a "
           "month, 5.9R at x2", "V(PMAX), V(ST)",
       "trades per market-year: F (21.3); trades / ST's < 0.5: B, and F (0.45); win rate: F (26%); PF: F (1.49); R "
       "per year: F (7.8); trades per month: F (2.0); R per year at x2.0: F (5.9)", "G, B")
def _c43(ev: Evidence3):
    out = []
    for s in ev.graded():
        out += _profile(ev, 43, "pmax", s, (("trades a year", 21.3), ("trades / ST", 0.45), ("win rate", 0.26),
                                            ("PF", 1.49), ("R a year", 7.8), ("trades a month", 2.0),
                                            ("R a year x2", 5.9)), st_ratio_max=(CLAIM43_MAX, "0.5"))
    return out


@claim(44, "All five coins and gold made money; Bitcoin 1.8", "V(PMAX)", "BTC PF: F (1.8); gold PF > 1: D", "G, B",
       untestable="the other coins: Solana's 2.65, Ethereum's 2.1, and \"all five coins\" (8.5)")
def _c44(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "pmax")
        sm = _need(ev, v)
        rows = _rows(("V(PMAX)", v))
        if s == BTC:
            out.append(ev.f(44, "BTC PF", s, rows, "BTC PF: F (1.8)", st_pf, [sm], 1.8, "pf", "PF"))
        else:
            p = point(st_pf, [sm])
            out.append(_d(ev, 44, "gold PF > 1", s, rows, "gold PF > 1: D", p, 1.0, ">", _fmt(p, "PF"), [sm]))
    return out


@claim(45, "The shorts lost; the older half 1.81 against 1.2; 2025 was a losing year", "V(PMAX)",
       "R(shorts) < 0: D; PF(cw-a): F (1.81); PF(cw-b): F (1.2); PF(cw-a) > PF(cw-b): D; R of 2025 < 0: D", "G, B")
def _c45(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "pmax")
        sm = _need(ev, v)
        rows = _rows(("V(PMAX)", v))
        rs = _side_r(sm, -1)
        out.append(_d(ev, 45, "R(shorts) < 0", s, rows, "R(shorts) < 0: D", rs, 0.0, "<", f"R(shorts) {rs:.2f}", [sm]))
        if ev.halves:
            sa, sb = _need(ev, v, "cw-a"), _need(ev, v, "cw-b")
            out.append(ev.f(45, "PF(cw-a)", s, rows, "PF(cw-a): F (1.81)", st_pf, [sa], 1.81, "pf", "PF"))
            out.append(ev.f(45, "PF(cw-b)", s, rows, "PF(cw-b): F (1.2)", st_pf, [sb], 1.2, "pf", "PF"))
            pa, pb = point(st_pf, [sa]), point(st_pf, [sb])
            out.append(_d(ev, 45, "PF(cw-a) > PF(cw-b)", s, rows, "PF(cw-a) > PF(cw-b): D", pa, pb, ">",
                          f"{_fmt(pa, 'PF')} against {_fmt(pb, 'PF')}", [sa, sb]))
        else:
            why = f"{ev.window} has no halves (3.1 defines cw-a and cw-b for cw only)"
            out += [ev.cannot(45, "PF(cw-a)", s, rows, "PF(cw-a): F (1.81)", "F", why, video=1.81, unit="PF",
                              boundary="pf"),
                    ev.cannot(45, "PF(cw-b)", s, rows, "PF(cw-b): F (1.2)", "F", why, video=1.2, unit="PF",
                              boundary="pf"),
                    ev.cannot(45, "PF(cw-a) > PF(cw-b)", s, rows, "PF(cw-a) > PF(cw-b): D", "D", why)]
        r_year, _yrs, why = _year_r(ev, sm, 2025)
        if r_year is None:
            out.append(ev.cannot(45, "R of 2025 < 0", s, rows, "R of 2025 < 0: D", "D", why))
        else:
            out.append(_d(ev, 45, "R of 2025 < 0", s, rows, "R of 2025 < 0: D", r_year, 0.0, "<",
                          f"R of 2025 {r_year:.2f}", [sm]))
    return out


@claim(46, "Trade only the buys; a sell label means close and wait", "VLO(PMAX), V(PMAX)",
       "R per year(LO) > R per year(LS): D; PF(LO) > PF(LS): D", "G, B")
def _c46(ev: Evidence3):
    out = []
    for s in ev.graded():
        v, lo = vid_of(s, "pmax"), vid_of(s, "pmax", "VLO")
        sv, sl = _need(ev, v), _need(ev, lo)
        rows = _rows(("VLO(PMAX)", lo), ("V(PMAX)", v))
        a, b = point(st_per_year, [sl]), point(st_per_year, [sv])
        out.append(_d(ev, 46, "R per year(LO) > R per year(LS)", s, rows, "R per year(LO) > R per year(LS): D", a, b,
                      ">", f"{_fmt(a, 'R a year')} against {_fmt(b, 'R a year')}", [sl, sv]))
        a, b = point(st_pf, [sl]), point(st_pf, [sv])
        out.append(_d(ev, 46, "PF(LO) > PF(LS)", s, rows, "PF(LO) > PF(LS): D", a, b, ">",
                      f"{_fmt(a, 'PF')} against {_fmt(b, 'PF')}", [sl, sv]))
    return out


@claim(47, "When the signal agrees with the daily EMA50, PF 1.63, and the newer half improves the most, to 1.53",
       "K7, VLO(PMAX)", "PF(K7): F (1.63); PF(K7, cw-b): F (1.53); PF(K7, cw-b) - PF(VLO, cw-b) > PF(K7, cw-a) - "
       "PF(VLO, cw-a): D", "G, B")
def _c47(ev: Evidence3):
    out = []
    for s in ev.graded():
        k7, lo = vid_of(s, "pmax", "K"), vid_of(s, "pmax", "VLO")
        rows = _rows(("K7", k7), ("VLO(PMAX)", lo))
        out.append(ev.f(47, "PF(K7)", s, _rows(("K7", k7)), "PF(K7): F (1.63)", st_pf, [_need(ev, k7)], 1.63, "pf",
                        "PF"))
        if not ev.halves:
            why = f"{ev.window} has no halves (3.1 defines cw-a and cw-b for cw only)"
            out += [ev.cannot(47, "PF(K7, cw-b)", s, rows, "PF(K7, cw-b): F (1.53)", "F", why, video=1.53, unit="PF",
                              boundary="pf"),
                    ev.cannot(47, "the newer half improves the most", s, rows,
                              "PF(K7, cw-b) - PF(VLO, cw-b) > PF(K7, cw-a) - PF(VLO, cw-a): D", "D", why)]
            continue
        skb, slb = _need(ev, k7, "cw-b"), _need(ev, lo, "cw-b")
        ska, sla = _need(ev, k7, "cw-a"), _need(ev, lo, "cw-a")
        out.append(ev.f(47, "PF(K7, cw-b)", s, _rows(("K7", k7)), "PF(K7, cw-b): F (1.53)", st_pf, [skb], 1.53, "pf",
                        "PF"))
        kb, lb = point(st_pf, [skb]), point(st_pf, [slb])
        ka, la = point(st_pf, [ska]), point(st_pf, [sla])
        with np.errstate(invalid="ignore"):
            db, da = kb - lb, ka - la
        out.append(_d(ev, 47, "the newer half improves the most", s, rows,
                      "PF(K7, cw-b) - PF(VLO, cw-b) > PF(K7, cw-a) - PF(VLO, cw-a): D", db, da, ">",
                      f"cw-b {_fmt(kb, 'PF')} - {_fmt(lb, 'PF')} against cw-a {_fmt(ka, 'PF')} - {_fmt(la, 'PF')}",
                      [skb, slb, ska, sla], figures={"pf_k7_cw-b": kb, "pf_vlo_cw-b": lb, "pf_k7_cw-a": ka,
                                                     "pf_vlo_cw-a": la}))
    return out


_extra_claim(48, "claim48", "One wild candle cannot flip it: it flips less than ST", "the PMAX and ST ports, 4H, cw",
             "events per year: PMAX's < ST's: D", "G, B")
_extra_claim(49, "claim49", "USDJPY, September 2021: one buy, +8.2R (ST -2R). Solana, September 2026: a buy stopped a "
             "day later", "V(PMAX) on USDJPYm", "the USDJPY episode: E (8.3), information. Solana cannot be tested "
             "here", "info", "Solana (8.5)")


@claim(50, "965 trades (less than a third of ST's), PF 1.58, 7R a year from about one trade a month, 5.3R at x2",
       "V(SMB), V(ST)", "trades per market-year: F (15.0); trades / ST's < 1/3: B, and F (0.32); PF: F (1.58); R per "
       "year: F (7); trades per month: F (1.0); R per year at x2.0: F (5.3)", "G, B")
def _c50(ev: Evidence3):
    out = []
    for s in ev.graded():
        out += _profile(ev, 50, "smb", s, (("trades a year", 15.0), ("trades / ST", 0.32), ("PF", 1.58),
                                           ("R a year", 7.0), ("trades a month", 1.0), ("R a year x2", 5.3)),
                        st_ratio_max=(CLAIM50_MAX, "1/3"))
    return out


@claim(51, "20% winners, but the mean winner is more than six times the mean loser", "V(SMB)",
       "win rate: F (20%); mean winner / |mean loser| > 6: B", "G, B")
def _c51(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "smb")
        sm = _need(ev, v)
        rows = _rows(("V(SMB)", v))
        out.append(ev.f(51, "win rate", s, rows, "win rate: F (20%)", st_win, [sm], 0.20, "none", "share"))
        mw, ml = point(st_mean_win, [sm]), point(st_mean_loss, [sm])
        ok = not (math.isnan(mw) or math.isnan(ml)) and ml < 0
        ratio = mw / abs(ml) if ok else NAN
        out.append(ev.part(51, "mean winner / |mean loser| > 6", s, rows, "mean winner / |mean loser| > 6: B", "B",
                           bool(ratio > CLAIM51_RATIO) if ok else None, why="no winner or no loser", ours=ratio,
                           unit="ratio", shown=f"{_fmt(mw, 'R')} / {_fmt(abs(ml) if ok else NAN, 'R')}",
                           samples=[sm]))
    return out


@claim(52, "Solana 3.3, gold 2.8, XRP and BNB above 2; the worst of the six on GBPUSD and both indexes",
       "V(SMB), V(six)", "gold PF: F (2.8); on GBPUSDm and on USTECm SMB's PF is the lowest of the six: D, information",
       "G; info", untestable="Solana, XRP, BNB (8.5)")
def _c52(ev: Evidence3):
    out = []
    if GOLD in ev.graded():
        v = vid_of(GOLD, "smb")
        out.append(ev.f(52, "gold PF", GOLD, _rows(("V(SMB)", v)), "gold PF: F (2.8)", st_pf, [_need(ev, v)], 2.8, "pf",
                        "PF"))
    for m in ("GBPUSDm", NASDAQ):
        rows = _rows(*[(_label(k), vid_of(m, k)) for k in SIX])
        part = f"{m}: SMB's PF the lowest of the six"
        if m not in _markets_of(ev, (m,)):
            out.append(_no_market(ev, 52, part, m, rows, "SMB's PF the lowest of the six: D", "D"))
            continue

        def lowest(m=m, rows=rows, part=part):
            six = {k: _need(ev, vid_of(m, k)) for k in SIX}
            pfs = {k: point(st_pf, [x]) for k, x in six.items()}
            bad = any(math.isnan(x) for x in pfs.values())
            return ev.part(52, part, m, rows, "SMB's PF the lowest of the six: D", "D",
                           None if bad else bool(all(pfs["smb"] < pfs[k] for k in SIX if k != "smb")),
                           why="a PF that does not exist", ours=pfs["smb"],
                           shown=", ".join(f"{NAME[k]} {_fmt(x, 'PF')}" for k, x in pfs.items()),
                           samples=list(six.values()), figures={"pf": {NAME[k]: x for k, x in pfs.items()}})
        _info_part(ev, out, lowest, 52, part, m, rows, "SMB's PF the lowest of the six: D", "D")
    return out


@claim(53, "Its longest losing streak was 26 trades, on BNB, across a whole year", "V(SMB)",
       "the longest streak and its span are reported, with no verdict (BNB cannot be tested)", "G, B (information)",
       untestable="BNB (8.5)")
def _c53(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "smb")
        sm = _need(ev, v)
        ls = longest_streak(sm)
        out.append(ev.part(53, "the longest losing streak and its span (reported)", s, _rows(("V(SMB)", v)),
                           "the longest streak and its span are reported, with no verdict", "info", None,
                           verdict="information", ours=ls["streak"], unit="trades",
                           shown=(f"{ls['streak']} losses in a row ({ls['streak_r']:.2f}R) from {ls['start']} to "
                                  f"{ls['end']}, {ls['years']:.2f} years" if ls["streak"] else "no losing trade"),
                           info=True, in_word=False, samples=[sm], figures=ls))
    return out


@claim(54, "ADX above 20 lifts PF from 1.58 to 1.65", "K(SMB), V(SMB)", "PF(K) > PF(V): D; PF(K): F (1.65)", "G, B")
def _c54(ev: Evidence3):
    return _k_lifts(ev, 54, "smb", 1.65)


_extra_claim(55, "claim55", "Inside a range it prints nothing where ST flips; its signals come about four days late",
             "V(SMB); the ST and SMB ports, 4H, cw",
             "(a) a whipsaw stretch is a run of 20 consecutive 4H bars that holds 3 or more ST events; overlapping "
             "runs are merged into one stretch. SMB prints no event in more than half of the stretches: M. (b) The "
             "median number of 4H bars from the broken swing's bar to the event bar >= 25: C, settled by the code; "
             "the median is reported", "G, B")
_extra_claim(56, "claim56", "\"Take every signal\": you cannot know which one will be the big one", "V(SMB)",
             "(a) the five best trades carry more than half of total R: B; (b) in 1,000 random-skip draws (each event "
             "kept with probability 0.5, seeded with numpy.random.default_rng([20261128, crc32(row id), draw]); "
             "executed by the harness), more than 5% of the draws end with total R <= 0: B", "G, B")
_extra_claim(57, "claim57", "BTC 4H, June 2022: one short at $27,550, covered 26 days later at $22,130, +4.5R; the long "
             "after it was stopped", "V(SMB)", "E (8.3)", "B")
_extra_claim(58, "claim58", "On BTC 4H the line flipped 246 times, and only 49 flips printed a triangle",
             "the VST port, BTC 4H, cw, Binance volume (Exness tick volume as information)",
             "flips: F (246); triangles: F (49); triangles / flips: F (0.20)", "B")


@claim(59, "339 trades (about five a year per market), 19% winners, a mean winner of almost 12R, PF 2.56, about 7R a "
           "year, 9 of 11 markets", "V(VST)",
       "trades per market-year: F (5.3); win rate: F (19%); mean winner: F (11.9); PF: F (2.56); R per year: F (7.27)",
       "G, B", untestable="9 of 11 markets (8.5)")
def _c59(ev: Evidence3):
    out = []
    for s in ev.graded():
        out += _profile(ev, 59, "vst", s, (("trades a year", 5.3), ("win rate", 0.19), ("mean winner", 11.9),
                                           ("PF", 2.56), ("R a year", 7.27)))
        out.append(_r_reported(ev, 59, "vst", "V", s, "9 of 11 markets cannot be tested, 8.5"))
    return out


@claim(60, "Its sells made money too", "V(VST)", "R(shorts) > 0: D", "G, B")
def _c60(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "vst")
        sm = _need(ev, v)
        rs = _side_r(sm, -1)
        out.append(_d(ev, 60, "R(shorts) > 0", s, _rows(("V(VST)", v)), "R(shorts) > 0: D", rs, 0.0, ">",
                      f"R(shorts) {rs:.2f} ({int(np.sum(sm.side == -1))} shorts)", [sm]))
    return out


def _ex_best_ratio(dv: Draws, ds: Draws) -> np.ndarray:
    a, b = st_ex_best(dv), st_mean(ds)
    return _div(a, b, b > 0)


@claim(61, "One trade is 42% of all it made; without it, VST is 7.5x ST per trade", "V(VST), V(ST)",
       "the best trade's share of total R: F (0.42), testable where total R > 0; R per trade without the best trade / "
       "ST's R per trade: F (7.5), testable where ST's R per trade > 0; R per trade without the best trade > ST's R "
       "per trade: D", "G, B")
def _c61(ev: Evidence3):
    out = []
    for s in ev.graded():
        v, st = vid_of(s, "vst"), vid_of(s, "st")
        sv, ss = _need(ev, v), _need(ev, st)
        rows = _rows(("V(VST)", v), ("V(ST)", st))
        if point(st_total, [sv]) > 0:
            out.append(ev.f(61, "the best trade's share of total R", s, _rows(("V(VST)", v)),
                            "the best trade's share of total R: F (0.42)", st_best_share, [sv], 0.42, "none", "share"))
        else:
            out.append(ev.cannot(61, "the best trade's share of total R", s, _rows(("V(VST)", v)),
                                 "the best trade's share of total R: F (0.42)", "F",
                                 f"{DENOMINATOR}: total R is not above 0", video=0.42, unit="share", samples=[sv],
                                 boundary="none"))
        rst = point(st_mean, [ss])
        if rst > 0:
            out.append(ev.f(61, "R per trade without the best trade / ST's R per trade", s, rows,
                            "R per trade without the best trade / ST's R per trade: F (7.5)", _ex_best_ratio, [sv, ss],
                            7.5, "ratio", "ratio", why="fewer than two trades"))
        else:
            out.append(ev.cannot(61, "R per trade without the best trade / ST's R per trade", s, rows,
                                 "R per trade without the best trade / ST's R per trade: F (7.5)", "F",
                                 f"{DENOMINATOR}: ST's R per trade is not above 0", video=7.5, unit="ratio", samples=[sv, ss],
                                 boundary="ratio"))
        xb = point(st_ex_best, [sv])
        out.append(_d(ev, 61, "R per trade without the best trade > ST's R per trade", s, rows,
                      "R per trade without the best trade > ST's R per trade: D", xb, rst, ">",
                      f"{_fmt(xb, 'R')} against {_fmt(rst, 'R')}", [sv, ss], why="fewer than two trades"))
    return out


@claim(62, "On gold it lost 20 times in a row over three years, and 2024 was flat", "V(VST)",
       "gold: the longest streak: F (20); its span in years: F (3); R of 2024: Z (flat). The same figures on BTC are "
       "information", "G (BTC: information)")
def _c62(ev: Evidence3):
    out = []
    for s in ev.graded():
        v = vid_of(s, "vst")
        sm = _need(ev, v)
        rows = _rows(("V(VST)", v))
        info = s != GOLD
        ls = longest_streak(sm)
        out.append(ev.f(62, "the longest losing streak", s, rows, "the longest streak: F (20)", st_streak, [sm], 20.0,
                        "none", "trades", why="no trade", info=info, ours=ls["streak"]))
        yrs = ls["years"]
        holds, w = f_grade(yrs, 3.0, NAN, NAN, None)
        out.append(ev.part(62, "the streak's span in years", s, rows, "its span in years: F (3)", "F", holds,
                           verdict=w if holds is not None else word_of(None, "no losing trade"), ours=yrs, video=3.0,
                           interval="none (a resampled sequence has no times)", unit="years",
                           shown=(f"{_fmt(yrs, 'years')} ({ls['start']} to {ls['end']})" if ls["streak"] else "-"),
                           info=info, samples=[sm], figures=ls, boundary="none"))
        out.append(_z_year(ev, 62, "R of 2024 flat", s, v, "V(VST)", 2024, "R of 2024: Z (flat)", "flat", info=info))
    return out


@claim(63, "The EMA200 lifts PF from 2.56 to 2.79", "K(VST), V(VST)", "PF(K) > PF(V): D; PF(K): F (2.79)", "G, B")
def _c63(ev: Evidence3):
    return _k_lifts(ev, 63, "vst", 2.79)


@claim(64, "The one for forex: USDJPY 3.3, EURUSD almost 3; 2.27 across forex", "V(VST) on USDJPYm, EURUSDm, GBPUSDm",
       "USDJPYm PF: F (3.3); EURUSDm PF: F (3.0); the three pairs pooled: F (2.27)", "info")
def _c64(ev: Evidence3):
    out: List[Dict[str, object]] = []
    for m, fig in (("USDJPYm", 3.3), ("EURUSDm", 3.0)):
        rows = _rows(("V(VST)", vid_of(m, "vst")))
        kw = {"video": fig, "unit": "PF", "boundary": "pf"}
        if m not in _markets_of(ev, (m,)):
            out.append(_no_market(ev, 64, f"{m} PF", m, rows, f"{m} PF: F ({fig})", "F", **kw))
            continue
        _info_part(ev, out, lambda m=m, rows=rows, fig=fig: ev.f(
            64, f"{m} PF", m, rows, f"{m} PF: F ({fig})", st_pf, [_need(ev, vid_of(m, "vst"))], fig, "pf", "PF"),
            64, f"{m} PF", m, rows, f"{m} PF: F ({fig})", "F", **kw)
    pooled = "+".join(FX)
    rows = _rows(("V(VST)", " / ".join(FX)))
    kw = {"video": 2.27, "unit": "PF", "boundary": "pf"}
    if len(_markets_of(ev, FX)) < len(FX):
        out.append(ev.cannot(64, "the three pairs pooled", pooled, rows, "the three pairs pooled: F (2.27)", "F",
                             f"the pooled FX needs {', '.join(FX)} on {ev.window}", **kw))
    else:
        _info_part(ev, out, lambda: ev.f(64, "the three pairs pooled", pooled, rows, "the three pairs pooled: F (2.27)",
                                         _pooled_pf, [_need(ev, vid_of(m, "vst")) for m in FX], 2.27, "pf", "PF"),
                   64, "the three pairs pooled", pooled, rows, "the three pairs pooled: F (2.27)", "F", **kw)
    return out


_none_claim(65, "BNB, May to October 2025: one buy held 176 days, +49R", "no BNB (8.5)")


# ───────────────────────────── 8.2: the video's advice (claims 66-68) ─────────────────────────────

@claim(66, "Pair one script with one filter from another family; a second trend line adds nothing (\"they'll just "
           "agree\")", "4H, LS and LO. The two-trend-line rows are the AG rows and the base set's 4H STH rows, each "
           "paired with its signal script's F0 row and with its E200, ADX20 and D50 rows of the same side",
       "(a) \"adds nothing\": a two-trend-line row's PF is at most its F0 row's PF, for more than half of the "
       "two-trend-line rows; (b) \"another family is better\": over every pair of a two-trend-line row with one of "
       "the same script's E200, ADX20 and D50 rows, the other-family row has the higher PF in more than half of the "
       "pairs", "G, B", kind="grader")
def _c66(ev: Evidence3):
    mod = ev.modules.get("combo")
    pairs_fn = None if mod is None else D._attr(mod, GRADERS["claim66_pairs"][1])
    grade = None if mod is None else D._attr(mod, GRADERS["claim66_grade"][1])
    if pairs_fn is None or grade is None:
        raise MissingExtra(f"tradeiq3_rules_combo{'' if mod is not None else ' (not found)'} has none of "
                           f"claim66_pairs / claim66_grade: expected {GRADERS['claim66_pairs'][3]} and "
                           f"{GRADERS['claim66_grade'][3]}")
    out = []
    for s in ev.graded():
        ids = sorted({x for _p, a, b in pairs_fn(s) for x in (a, b)})
        why: List[str] = []
        samples = {v: _guarded(lambda v=v: _need(ev, v), why) for v in ids}
        # 8.1 class M: a pair with a row that is not examinable (its PF NaN) counts as not holding (the module's grader)
        pf = {v: (NAN if x is None else point(st_pf, [x])) for v, x in samples.items()}
        a, z = ev.span(ev.window, s)
        for r in grade(s, ev.window, pf, a, z):
            row = _grader_row(ev, dict(r), 66, "combo.claim66_grade", s, [x for x in samples.values() if x is not None])
            if why:
                row["note"] = "; ".join(x for x in (row["note"], _why_note(why)) if x)
            out.append(row)
    return out


def claim67_pairs(symbol: str) -> List[Tuple[str, str]]:
    """Claim 67's pairs on a market (8.2: 4H, F0, LS and LO; X0 against XT2 and XT3 for ST and the six, and against
    SNP-M (PS) and SMB-X1 (SMB)): (the X0 row, the other row), 32 pairs."""
    out = []
    for key in SEVEN:
        fam, rule = C.FAMILY_OF[key], C.MAIN_RULE[key]
        for side in C.SIDES:
            x0 = C.make_id(symbol, "4H", fam, rule, side, "F0", "X0", "S2")
            out += [(x0, C.make_id(symbol, "4H", fam, rule, side, "F0", x, "S2")) for x in ("XT2", "XT3")]
    for key, rule in (("ps", "SNP-M"), ("smb", "SMB-X1")):
        fam = C.FAMILY_OF[key]
        for side in C.SIDES:
            out.append((C.make_id(symbol, "4H", fam, C.MAIN_RULE[key], side, "F0", "X0", "S2"),
                        C.make_id(symbol, "4H", fam, rule, side, "F0", "XP", "SP")))
    return out


def _r14_per_year(s: Sample) -> float:
    f = s.all_r14[np.isfinite(s.all_r14)]
    return float(f.sum()) / s.years


@claim(67, "Exit on the opposite signal, \"not before\": no target beats a target",
       "4H, F0, LS and LO. X0 against XT2 and XT3 for ST and the six, and against SNP-M (PS) and SMB-X1 (SMB)",
       "X0's R14 per year > the other row's in more than half of the pairs. R14 (4.4), because SNP-M's and SMB-X1's "
       "own R is measured on their plan stops", "G, B")
def _c67(ev: Evidence3):
    out = []
    for s in ev.graded():
        prs = claim67_pairs(s)
        v: Dict[str, Optional[bool]] = {}
        why: List[str] = []
        read: Dict[str, Sample] = {}
        for a, b in prs:
            ra, rb = C.parse_id(a), C.parse_id(b)
            sa, sb = (_guarded(lambda x=x: _need(ev, x), why) for x in (a, b))
            name = f"{ra.family} {ra.side} X0 against {rb.rule} {rb.exit}"
            if sa is None or sb is None:               # 8.1 class M: a pair that cannot be tested does not hold
                v[name] = None
                continue
            read.update({a: sa, b: sb})
            v[name] = _cmp(_r14_per_year(sa), _r14_per_year(sb), ">")
        need = len(prs) // 2 + 1
        out.append(_m(ev, 67, "X0's R14 per year beats the other exit's in more than half of the pairs", s,
                      f"{len(prs)} pairs (claim67_pairs)", "X0's R14 per year > the other row's in more than half of "
                      "the pairs", v, need, f"more than half of {len(prs)}", note=_why_note(why),
                      samples=list(read.values())))
    return out


@claim(68, "Trade it on 4H; below 4H is worse", "V(six), V1H(six)", "PF(4H) > PF(1H) for at least 4 of the six (M)",
       "G, B")
def _c68(ev: Evidence3):
    out = []
    for s in ev.graded():
        why: List[str] = []
        v: Dict[str, Optional[bool]] = {}
        smp, pfs = [], {}
        for k in SIX:
            pair = [_guarded(lambda w=w: _need(ev, vid_of(s, k, w)), why) for w in ("V", "V1H")]
            if any(x is None for x in pair):
                v[NAME[k]] = None
                continue
            smp += pair
            p4, p1 = (point(st_pf, [x]) for x in pair)
            pfs[NAME[k]] = {"4H": p4, "1H": p1}
            v[NAME[k]] = _cmp(p4, p1, ">")
        rows = _rows(*[(f"V/V1H({NAME[k]})", vid_of(s, k)) for k in SIX])
        out.append(_m(ev, 68, "PF(4H) > PF(1H) for at least 4 of the six", s, rows, "PF(4H) > PF(1H) for at least 4 of "
                      "the six (M)", v, MOST_OF_SIX, "most: 4 of 6", note=_why_note(why), samples=smp,
                      figures={"pf": pfs}))
    return out


# ───────────────────────────── the extras' rows ─────────────────────────────

def _in_word(row_info: bool, symbol: str, window: str) -> bool:
    """Whether a module's row counts toward its claim's word (READINGS): not when it is information beside graded
    parts of gold or BTC on cw (claim 33's 1H and 1D parts, claim 58's tick volume)."""
    return not (row_info and symbol in SYMBOLS and window == CLAIM_WINDOW)


def _grader_row(ev: Evidence3, r: Dict[str, object], n: int, source: str, symbol: str,
                samples: Sequence[Sample]) -> Dict[str, object]:
    """A module grader's row as a part (claims 33 and 66)."""
    holds = r.get("holds")
    holds = None if holds is None or (isinstance(holds, float) and math.isnan(holds)) else bool(holds)
    info = bool(r.get("information", False))
    figures = {k: x for k, x in r.items() if k not in EXTRA_KEYS}
    return ev.part(n, str(r.get("part", "")), symbol, str(r.get("rows", "")), str(r.get("test", "")),
                   str(r.get("class", "")), holds, verdict=str(r.get("verdict") or word_of(holds)), note=str(
                       r.get("note", "")), info=info, in_word=_in_word(info, symbol, ev.window), samples=samples,
                   source=source, figures=figures)


def _when(x) -> Optional[int]:
    if x is None or (isinstance(x, float) and math.isnan(x)) or str(x) == "":
        return None
    return int(S.s_of(x))


def normalize_extra(ev: Evidence3, r: Mapping[str, object], n: int, key: str, name: str, symbol: str
                    ) -> Dict[str, object]:
    """An extra's row as a part (``PART_COLUMNS``): it must be of claim ``n``, of the market of the pass and of a
    window of the evidence, and its start and end must lie inside that window (``ClaimWindowError``)."""
    where = f"tradeiq3_rules_{key}.{name}"
    if int(r.get("claim", n)) != n:
        raise ClaimError(f"{where} returned a row of claim {r.get('claim')!r}, not {n}")
    if r.get("symbol") != symbol:
        raise ClaimError(f"{where}: a row of {r.get('symbol')!r} in {symbol}'s pass (the evidence named {symbol} only)")
    w = str(r.get("window", ""))
    if w not in ev.windows:
        raise ClaimError(f"{where}: a row of window {w!r}; the evidence's windows are {ev.windows}")
    a, z = (S.s_of(x) for x in ev.span(w, symbol))
    t0, t1 = _when(r.get("start")), _when(r.get("end"))
    bad = []
    if t0 is not None and not a <= t0 < z:
        bad.append(f"start {S.utc(t0)}")
    if t1 is not None and not a < t1 <= z:
        bad.append(f"end {S.utc(t1)}")
    if bad:
        raise ClaimWindowError(f"{where}: a row ({r.get('part', '')}, {symbol}) counts outside {w} "
                               f"({S.utc(a)} .. {S.utc(z)}): {', '.join(bad)}")
    holds = r.get("holds")
    holds = None if holds is None or (isinstance(holds, float) and math.isnan(holds)) else bool(holds)
    info = bool(r.get("information", False))
    figures = {k: x for k, x in r.items() if k not in EXTRA_KEYS}
    return {"claim": n, "part": str(r.get("part", "")), "symbol": symbol, "window": w, "trades_set": ALL_TRADES,
            "rows": str(r.get("rows", "")), "test": str(r.get("test", "")), "class": str(r.get("class", "")),
            "ours": _f(r.get("ours", NAN)), "video": _f(r.get("video", NAN)), "boundary": _f(r.get("boundary", NAN)),
            "lo": _f(r.get("lo", NAN)),
            "hi": _f(r.get("hi", NAN)), "interval": "", "unit": "", "shown": "", "holds": holds,
            "verdict": str(r.get("verdict") or word_of(holds)), "information": ev.info_of(symbol, info),
            "in_word": _in_word(info, symbol, w), "fixed_x2": NAN, "x2_same": "", "note": str(r.get("note", "")),
            "start": "" if t0 is None else str(S.utc(t0)), "end": "" if t1 is None else str(S.utc(t1)),
            "source": where, "figures": json.dumps(_jsonable(figures), sort_keys=True)}


def extra_fn(modules: Mapping[str, object], name: str):
    """The module function ``EXTRAS[name]`` names, or None."""
    key, names = EXTRAS[name][0], EXTRAS[name][1]
    mod = modules.get(key)
    return None if mod is None else D._attr(mod, names)


def missing_extras(modules: Mapping[str, object]) -> List[str]:
    """The extras and graders of ``EXTRAS`` and ``GRADERS`` that the modules lack (none, when the real modules are
    complete)."""
    out = [f"tradeiq3_rules_{k}.{n}" for n, (k, names, *_r) in EXTRAS.items()
           if modules.get(k) is None or D._attr(modules[k], names) is None]
    out += [f"tradeiq3_rules_{k}.{n}" for n, (k, names, *_r) in GRADERS.items()
            if modules.get(k) is None or D._attr(modules[k], names) is None]
    return out


def run_extras(ev: Evidence3, symbol: str, numbers: Sequence[int]) -> List[str]:
    """Every extra whose claim is among ``numbers`` and whose markets include ``symbol``, called with the evidence of
    that market (``ev.only(symbol)``); its rows go into ``ev.extras``. Returns the names called."""
    called = []
    for name, (key, names, n, markets, what) in EXTRAS.items():
        if n not in numbers or symbol not in markets:
            continue
        ev.extras_run.add(n)
        mod = ev.modules.get(key)
        fn = None if mod is None else D._attr(mod, names)
        if fn is None:
            ev.missing[n] = (f"tradeiq3_rules_{key}{'' if mod is not None else ' (not found)'} has none of "
                             f"{', '.join(names)}: expected {what}")
            continue
        rows_of = ev.extras.setdefault(n, [])
        if symbol in ev.untestable or symbol in ev.split:
            why = ev.untestable.get(symbol) or (f"the data rule splits {ev.window} into runs (3.7) and this extra "
                                                "scores one continuous run")
            rows_of.append(normalize_extra(ev, {"claim": n, "part": "the claim", "symbol": symbol,
                                                "window": ev.window, "class": "", "holds": None,
                                                "verdict": f"{CANNOT} ({why})"}, n, key, name, symbol))
            continue
        kw = {"draws": ev.draws} if "draws" in inspect.signature(fn).parameters else {}
        got = fn(ev.only(symbol), **kw)
        rows = got.to_dict("records") if isinstance(got, pd.DataFrame) else [dict(x) for x in got]
        rows_of.extend(normalize_extra(ev, r, n, key, name, symbol) for r in rows)
        called.append(name)
    return called


# ───────────────────────────── the table and the words ─────────────────────────────

def _not_computed(n: int, why: str, window: str, trades_set: str, symbol: str = "") -> Dict[str, object]:
    """A claim's 'not computed' part (its rows or its extra are missing), on ``symbol`` when only that market's pass
    failed (``_market_by_market``)."""
    return {"claim": int(n), "part": "not computed", "symbol": symbol, "window": window, "trades_set": trades_set,
            "rows": "", "test": "", "class": "", "ours": NAN, "video": NAN, "boundary": NAN, "lo": NAN, "hi": NAN,
            "interval": "", "unit": "", "shown": "", "holds": None, "verdict": NOT_COMPUTED, "information": True,
            "in_word": True, "fixed_x2": NAN, "x2_same": "", "note": why, "start": "", "end": "", "source": "",
            "figures": "{}"}


def claims_table(ev: Evidence3, numbers: Optional[Sequence[int]] = None, partial: bool = False,
                 kinds: Optional[Sequence[str]] = None) -> Tuple[pd.DataFrame, pd.DataFrame, List[str]]:
    """
    Every claim of ``numbers`` (default: all of 8.2) on the evidence: its parts (``PART_COLUMNS``) and its words per
    market (``claim_words``). A claim whose rows or extra are missing gets a "not computed" part naming what it
    expected; without ``partial`` that is an error (MissingExtra / ClaimError listing them). ``kinds``: only claims of
    these kinds (the trade sets recompute the evidence's and the graders' claims, not the extras').
    """
    rows: List[Dict[str, object]] = []
    errors: List[str] = []
    for n in sorted(CLAIMS if numbers is None else numbers):
        c = CLAIMS[n]
        if kinds is not None and c.kind not in kinds:
            continue
        try:
            got = c.grader(ev)
        except Unexaminable:
            got, errs = _market_by_market(ev, c)
            errors += errs
        except (MissingExtra, ClaimError) as e:
            got = [_not_computed(n, str(e), ev.window, ev.trades_set)]
            errors.append(f"claim {n}: {e}")
        if c.kind in ("evidence", "grader"):
            got += [ev.cannot(n, "the claim", s, c.rows, c.test, "", why) for s, why in ev.untestable.items()
                    if s in _graded_markets(c.markets)]
        rows += got
    if errors and not partial:
        raise MissingExtra("claims that cannot be computed:\n  " + "\n  ".join(errors))
    parts = pd.DataFrame(rows, columns=list(PART_COLUMNS))
    return parts, claim_words(parts), errors


def _graded_markets(markets: str) -> Tuple[str, ...]:
    """The markets of gold and BTC that 8.2's Markets column names for a claim, before any "; info" ("G", "B", or BTC
    named as information: claim 62)."""
    head = str(markets).split(";")[0]
    gold = re.search(r"\bG\b", head) is not None
    btc = re.search(r"\bB\b", head) is not None or "BTC" in head
    return tuple(x for x, ok in ((GOLD, gold), (BTC, btc)) if ok)


INFO_PASS = ""                                            # _market_by_market's pass with no graded market


def _market_by_market(ev: Evidence3, c: Claim) -> Tuple[List[Dict[str, object]], List[str]]:
    """
    A claim one of whose graded rows is not examinable on the window (3.5): graded again one market at a time, so that
    the other markets keep their parts. One pass per graded market (``graded_only``) and one with none, which keeps
    the claim's information markets (each graded on its own and guarded, ``_info_part``) when no graded market can
    be read. On the market of the row that is not examinable the claim cannot be tested there ('the claim', 8.1). A
    row of another market (one a guard should have read) and a missing row or extra (``ClaimError``,
    ``MissingExtra``) make that pass 'not computed' on its market; their messages are returned with the parts, so
    that ``claims_table`` stops on them unless ``partial``.
    """
    got: List[Dict[str, object]] = []
    errors: List[str] = []
    seen = set()
    for s in list(ev.graded()) + [INFO_PASS]:
        where = s or "its information markets"
        try:
            try:
                parts = c.grader(ev.graded_only(s))
            except Unexaminable as e:
                if not s or e.symbol != s:
                    raise ClaimError(f"{e}: a row of {e.symbol or 'an unknown market'} escaped its part's guard in "
                                     f"the pass of {where}") from e
                parts = [ev.cannot(c.n, "the claim", s, c.rows, c.test, "", str(e))]
        except (MissingExtra, ClaimError) as e:
            parts = [_not_computed(c.n, f"{where}: {e}", ev.window, ev.trades_set, s)]
            errors.append(f"claim {c.n}: {where}: {e}")
        for p in parts:
            key = (p["part"], p["symbol"])
            if key not in seen:
                seen.add(key)
                got.append(p)
    return got, errors


def claim_words(parts: pd.DataFrame) -> pd.DataFrame:
    """8.1's word of each claim per market, window and trade set, over the parts that count (``in_word``); the parts
    behind "holds in part" are listed."""
    out = []
    if not len(parts):
        return pd.DataFrame(columns=list(WORD_COLUMNS))
    for (n, s, w, ts), g in parts.groupby(["claim", "symbol", "window", "trades_set"], sort=False):
        counted = g[g.in_word.astype(bool)]
        if not len(counted):
            word = NO_VERDICT
        else:
            word = claim_word(list(counted.verdict))
        testable = [str(v) for v in counted.verdict if not str(v).startswith(CANNOT) and v != NOT_COMPUTED]
        detail = ""
        if word == IN_PART:
            held = [p for p, v in zip(counted.part, counted.verdict) if v in (HOLDS, CONSISTENT)]
            fail = [p for p, v in zip(counted.part, counted.verdict) if v == NOT_HOLD]
            detail = f"holds or consistent: {'; '.join(held)}. Does not hold: {'; '.join(fail)}"
        out.append({"claim": int(n), "symbol": s, "window": w, "trades_set": ts, "word": word,
                    "testable": len(testable), "parts": len(g), "information": bool(g.information.astype(bool).all()),
                    "detail": detail})
    return pd.DataFrame(out, columns=list(WORD_COLUMNS))


# ───────────────────────────── the market passes (extras, fixed-trade x2, flagged bars, e1) ─────────────────────────

def _build(modules: Mapping[str, object], key: str, v: M.Variant, ctx: S.Context3) -> C.SignalExec:
    ex = modules[key].build(v, ctx)
    if not isinstance(ex, C.SignalExec):
        raise TypeError(f"{key}.build({v.id}) returned {type(ex).__name__}, not a tradeiq3_rules_common.SignalExec")
    return ex


def flagged_times(ctx: S.Context3) -> np.ndarray:
    """3.7's flagged M1 bars of the market served (the shim's ``flagged_bars``): their open times, UTC s."""
    fb = S.flagged_bars(ctx.mk)
    return _ro(_secs(fb["time"]) if len(fb) else np.zeros(0, np.int64))


def same_trades(got: pd.DataFrame, want: pd.DataFrame) -> List[str]:
    """What differs between a re-executed run's trades and run's trades file (none: an empty list)."""
    if len(got) != len(want):
        return [f"{len(got)} trades against {len(want)}"]
    out = []
    for c in ("entry_time", "exit_time"):
        if not np.array_equal(_secs(got[c]), _secs(want[c])):
            out.append(c)
    for c in ("side",):
        if not np.array_equal(got[c].to_numpy(np.int64), want[c].to_numpy(np.int64)):
            out.append(c)
    if not np.array_equal(got["reason"].astype(str).to_numpy(), want["reason"].astype(str).to_numpy()):
        out.append("reason")
    for c in ("pnl", "r"):
        a, b = got[c].to_numpy(np.float64), want[c].to_numpy(np.float64)
        if not np.allclose(a, b, rtol=1e-12, atol=1e-12, equal_nan=True):
            out.append(c)
    return out


def fixed_x2_pass(ev: Evidence3, symbol: str, ctx: S.Context3, vm: Mapping[str, Tuple[str, M.Variant]],
                  log=print) -> int:
    """4.3: V(s) of ST and the six on the evidence's window (cw) re-executed at x1.0 through its module and the shim,
    checked against run's trades, then the shim's fixed-trade x2 copy (``ev.fixed``). Returns the rows done."""
    a, z = S.window_span3(ev.window, symbol)
    done = 0
    for key in SEVEN:
        vid = vid_of(symbol, key)
        if vid not in vm or not ev.has(vid):
            continue
        k, v = vm[vid]
        r = S.run_exec3(ctx.mk, _build(ev.modules, k, v, ctx), a, z, 1.0)
        want = ev._tr.get((vid, ev.window, 1.0), pd.DataFrame(columns=list(D.TRADE_COLS)))
        diff = same_trades(r.trades, want)
        if diff:
            raise ClaimInputsError(f"{vid} on {ev.window}, re-executed by the claims at x1.0, differs from "
                                   f"{D.trades_file(ev.window)} ({', '.join(diff)}): the rule's code, the data or the "
                                   "market changed since run")
        ev.fixed[(vid, ev.window)] = S.fixed_x2_trades(r)
        done += 1
    return done


def runs_of(study_dir: Path, symbol: str, window: str) -> Tuple[List[Tuple[int, int]], bool, str]:
    """The runs a window is scored on under 3.7's data rule (DATA.md's ``data_runs.csv``), whether it is examinable
    (data), and how. A market the file holds no line for on the window stops the claims (``DataOrderError``, as the
    exam's ``window_runs`` does: DATA.md part 1 decides every window's runs). Only on a folder without the file (a
    test's; the study folder requires it, ``data_files``) is the window one continuous run (3.1)."""
    a, z = (S.s_of(x) for x in S.window_span3(window, symbol))
    path = Path(study_dir) / DATA.FILES["runs"]
    if not path.exists():
        return [(a, z)], True, "one continuous run (3.1; no data_runs.csv)"
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    g = df[(df["symbol"] == symbol) & (df["window"] == window)]
    if not len(g):
        raise D.DataOrderError(f"{symbol} {window}: not in DATA.md's {DATA.FILES['runs']} (run tradeiq3_data part1; "
                               "PREREG 2.4, 3.7)")
    ok = str(g["examinable_data"].iloc[0]).strip().lower() in ("true", "1", "yes")
    runs = [(int(x), int(y)) for x, y in zip(g["start_s"], g["end_s"]) if str(x) != "" and str(y) != ""]
    return runs, ok, str(g["rule"].iloc[0])


def e1_rows(ev1: Evidence3, symbol: str, ctx: S.Context3, items: Sequence[Tuple[str, M.Variant]],
            runs: Sequence[Tuple[int, int]], holes: Optional[np.ndarray]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """The claim rows of ``symbol`` on e1 at x1.0, x1.5 and x2.0, each a run of 3.7's runs (the shim's ``run_runs3``
    and ``scores_runs3``), as results_run.csv's rows (the driver's ``_row_of``) and its trades; the fixed-trade x2
    trades of the video's rows go into ``ev1.fixed``."""
    a, z = S.window_span3(INFO_WINDOW, symbol)
    video = {vid_of(symbol, k) for k in SEVEN}
    rows, trades = [], []
    for key, v in items:
        ex = _build(ev1.modules, key, v, ctx)
        inputs = C.score_inputs(ex, holes=holes)
        row: Dict[str, object] = {**v.ident(), "window": INFO_WINDOW, "start": a, "end": z}
        x1 = None
        for cost in COSTS:
            rs = S.run_runs3(ctx.mk, ex, runs, cost)
            sc = S.scores_runs3(rs, x1_runs=x1 if float(cost) == 2.0 else None, inputs=inputs)
            row.update({k + S.suffix(cost): val for k, val in sc.items()})
            if float(cost) == 1.0:
                x1 = rs
            for r in rs:
                tr = r.trades.drop(columns=["entry_ix", "exit_ix"])
                tr.insert(0, "cost", cost)
                tr.insert(0, "window", INFO_WINDOW)
                tr.insert(0, "vid", v.id)
                trades.append(tr)
        rows.append(D._row_of(key, row, D2.exec_shape(ex)))
        if v.id in video and symbol in SYMBOLS:
            fx = [S.fixed_x2_trades(r) for r in x1]
            kept = [f for f in fx if len(f)]
            ev1.fixed[(v.id, INFO_WINDOW)] = pd.concat(kept, ignore_index=True) if kept else fx[0]
    tr = _cat(trades, D.TRADE_COLS)
    return pd.DataFrame(rows), tr


def claim_vids(symbol: str, modules: Mapping[str, object], numbers: Sequence[int]) -> List[str]:
    """The rows the claims of ``numbers`` read on ``symbol``: the video's rows of ST and the six (V and K on a claim
    market; V, K, V1H and VLO on gold and BTC), and on gold and BTC the rows of claims 33, 66 and 67."""
    out = []
    for key in SEVEN:
        ids = C.video_ids(symbol, key)
        out += [ids["V"], ids["K"]] + ([ids["V1H"], ids["VLO"]] if symbol in SYMBOLS else [])
    if symbol in SYMBOLS:
        if 67 in numbers:
            out += [x for pr in claim67_pairs(symbol) for x in pr]
        rmi, combo = modules.get("rmi"), modules.get("combo")
        f33 = None if rmi is None else D._attr(rmi, GRADERS["claim33_pairs"][1])
        if 33 in numbers and f33 is not None:
            out += [x for _tf, a, b, _r in f33(symbol) for x in (a, b)]
        f66 = None if combo is None else D._attr(combo, GRADERS["claim66_pairs"][1])
        if 66 in numbers and f66 is not None:
            out += [x for _p, a, b in f66(symbol) for x in (a, b)]
    return list(dict.fromkeys(out))


# ───────────────────────────── the inputs (FINALISTS.md, the code, run's files) ─────────────────────────────

def not_examinable(study_dir: Path, windows: Sequence[str], need: Optional[Iterable[Tuple[str, str]]] = None
                   ) -> Dict[Tuple[str, str], str]:
    """3.5: the rows DATA.md part 2 (``data_rows.csv``) marks not examinable on ``windows``, with their word ("not
    examinable (warm-up)", "(matched row's warm-up)" or "(data)"). None where the file does not exist (a test's
    folder; the study folder requires it, ``data_files``). ``need``: the (row id, window) pairs the claims read; one
    the file holds no line for stops them (``DataOrderError``, as the exam's examinability does)."""
    path = Path(study_dir) / DATA.FILES["rows"]
    if not path.exists():
        return {}
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    df = df[df["window"].isin(list(windows))]
    if need is not None:
        have = set(zip(df["vid"].astype(str), df["window"].astype(str)))
        lack = [k for k in need if k not in have]
        if lack:
            raise D.DataOrderError(f"{len(lack)} claim rows have no line in DATA.md's {DATA.FILES['rows']} on a window "
                                   f"the claims read them on (e.g. {lack[:3]}): run tradeiq3_data part2 (PREREG 2.4, "
                                   "3.5)")
    bad = df[~df["examinable"].str.strip().str.lower().isin(("true", "1", "yes"))]
    return {(str(v), str(w)): (str(x) or f"not examinable ({r})") for v, w, x, r in
            zip(bad["vid"], bad["window"], bad["word"], bad["reason"])}


def data_files(study_dir: Path, e1: bool) -> List[str]:
    """
    DATA.md's files the claims read, for the sha256 check against FINALISTS.md (``frozen_inputs``): ``data_rows.csv``
    (3.5 on the claim rows) and, with e1, ``data_runs.csv`` (3.7's runs of e1). Each is named where FINALISTS.md
    records it or it exists, so a recorded file that is missing stops the claims ('<file>: missing') instead of
    leaving 3.5 or 3.7 unapplied. On the study folder both are required (``DataOrderError``, as ``holes_for``
    requires holes.csv): 9.2 puts DATA.md (steps 3 and 6) before run.
    """
    want = [DATA.FILES["rows"]] + ([DATA.FILES["runs"]] if e1 else [])
    if D._is_real(study_dir):
        lack = [n for n in want if not (Path(study_dir) / n).exists()]
        if lack:
            raise D.DataOrderError(f"{', '.join(str(Path(study_dir) / n) for n in lack)} do not exist: the claims read "
                                   "DATA.md's rows (3.5) and runs (3.7) first (PREREG 2.4, 9.2 steps 3 and 6)")
    recorded = SEL.read_frozen(study_dir).inputs
    return [n for n in want if n in recorded or (Path(study_dir) / n).exists()]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def frozen_inputs(study_dir: Path, names: Sequence[str]) -> List[str]:
    """The files among ``names`` that FINALISTS.md does not record (its 'sha256 <file> <hash>' lines) or whose sha256
    differs (none: an empty list)."""
    fz = SEL.read_frozen(study_dir)
    out = []
    for n in names:
        p = Path(study_dir) / n
        if n not in fz.inputs:
            out.append(f"{n}: FINALISTS.md records no sha256")
        elif not p.exists():
            out.append(f"{n}: missing")
        elif _sha256(p) != fz.inputs[n]:
            out.append(f"{n}: its sha256 differs from FINALISTS.md's")
    return out


def check_files(ev: Evidence3, vids: Iterable[str]) -> List[str]:
    """Run's trades files against results_run.csv for the claim rows (per row, window and cost x1.0 and x2.0): the
    trades, total R, and the trades that hold a flagged bar or are across a hole (3.7, 4.6). Returns the
    differences."""
    out = []
    windows = (ev.window,) + ev.halves
    for vid in vids:
        s = vid.split("|")[0]
        for w in windows:
            if not ev.has(vid, w):
                continue
            row = ev.row(vid, w)
            for cost in (1.0, 2.0):
                sfx = S.suffix(cost)
                tr = ev._tr.get((vid, w, cost), pd.DataFrame(columns=list(D.TRADE_COLS)))
                n = len(tr)
                if "trades" + sfx in row.index and int(row["trades" + sfx]) != n:
                    out.append(f"{vid} {w} x{cost:g}: trades")
                R = tr["r"].to_numpy(np.float64) if n else np.zeros(0)
                rt = float(R[np.isfinite(R)].sum())
                if "r_total" + sfx in row.index and not np.isclose(rt, float(row["r_total" + sfx]), rtol=1e-9,
                                                                    atol=1e-9):
                    out.append(f"{vid} {w} x{cost:g}: r_total")
                if s in ev.flagged and "flagged_trades" + sfx in row.index:
                    if int(holds_flagged(tr, ev.flagged[s]).sum()) != int(_f(row["flagged_trades" + sfx])):
                        out.append(f"{vid} {w} x{cost:g}: flagged_trades")
                if ev.holes is not None and "hole_trades" + sfx in row.index and not math.isnan(
                        _f(row["hole_trades" + sfx])):
                    if int(across_holes(tr, ev.holes.get(s)).sum()) != int(_f(row["hole_trades" + sfx])):
                        out.append(f"{vid} {w} x{cost:g}: hole_trades")
    return out


def flagged_list(ev: Evidence3) -> pd.DataFrame:
    """3.7 and 6.11: the claim rows' trades that hold a flagged bar, listed."""
    out = []
    for (vid, w, c), tr in ev._tr.items():
        s = vid.split("|")[0]
        m = holds_flagged(tr, ev.flagged.get(s))
        if m.any():
            t = tr[m]
            out.append(pd.DataFrame({"vid": vid, "window": w, "cost": c, "entry_time": t["entry_time"].astype(str),
                                     "exit_time": t["exit_time"].astype(str), "side": t["side"], "r": t["r"],
                                     "reason": t["reason"]}))
    return _cat(out, FLAGGED_COLUMNS)


# ───────────────────────────── 6.11 and 7.11: the claim rows' tables per market ─────────────────────────────

TABLES_CSV = "claims_tables.csv"
TABLE_COLUMNS = ("symbol", "row", "vid", "window", "trades_set", "examinable", "trades", "win_rate", "pf",
                 "r_per_trade", "r_total", "r_per_year", "r_per_year_x2", "fixed_x2", "x2_same", "flagged_trades",
                 "hole_trades")


def table_rows(symbol: str) -> List[Tuple[str, str]]:
    """6.11 and 8.1: a market's claim rows as (label, row id): V(s) and K(s) of ST and the six (PMAX's K is K7), and
    on gold and BTC V1H(s) and VLO(s) too."""
    whichs = ("V", "K", "V1H", "VLO") if symbol in SYMBOLS else ("V", "K")
    out = []
    for key in SEVEN:
        ids = C.video_ids(symbol, key)
        out += [(_label(key, w), ids[w]) for w in whichs]
    return out


def _table_line(ev: Evidence3, symbol: str, label: str, vid: str, window: str) -> Dict[str, object]:
    """One claim row on one window in the evidence's trade set, in R (``TABLE_COLUMNS``); a row DATA.md marks not
    examinable there gets its word and no figures (3.5: it is not read)."""
    base = {"symbol": symbol, "row": label, "vid": vid, "window": window, "trades_set": ev.trades_set}
    word = ev.not_examinable.get((vid, window), "")
    if word:
        return {**base, "examinable": word}
    s1, s2 = ev.sample(vid, window, 1.0), ev.sample(vid, window, 2.0)
    sf = ev.sample(vid, window, FIXED) if window == ev.window else None
    tr = ev._tr.get((vid, window, 1.0), pd.DataFrame(columns=list(D.TRADE_COLS)))
    fl = int(holds_flagged(tr, ev.flagged.get(symbol)).sum()) if symbol in ev.flagged else NAN
    ho = int(across_holes(tr, ev.holes.get(symbol)).sum()) if ev.holes is not None else NAN
    return {**base, "examinable": "", "trades": int(s1.n_all), "win_rate": point(st_win, [s1]),
            "pf": point(st_pf, [s1]), "r_per_trade": point(st_mean, [s1]), "r_total": point(st_total, [s1]),
            "r_per_year": point(st_per_year, [s1]), "r_per_year_x2": point(st_per_year, [s2]),
            "fixed_x2": NAN if sf is None else point(st_per_year, [sf]), "x2_same": ev.x2_same(vid, window),
            "flagged_trades": fl, "hole_trades": ho}


def market_tables(ev: Evidence3, ev1: Optional[Evidence3] = None) -> pd.DataFrame:
    """
    7.11 ("The claims get R-based tables per market") and 6.11: every claim row of every market (``table_rows``) on
    the claim windows (cw, cw-a and cw-b; with ``ev1``, e1), in R: its trades, win rate, PF, R per trade, total R, R per
    year, R per year at x2.0 with the fixed-trade x2 figure (4.3; the video rows of gold and BTC on cw and e1) and
    x2_same, and the trades (x1.0, all trades) that hold a flagged bar or are across a hole (3.7). On all trades, and
    again without the trades that hold a flagged bar and without those across a hole for the markets that have such a
    trade (6.11: "each table is also shown without them"; information). Gold's and BTC's rows are those the claims
    grade; the claim markets' are information (6.11).
    """
    out = []
    for e in [ev] + ([ev1] if ev1 is not None else []):
        windows = (e.window,) + e.halves
        for tset in TRADE_SETS:
            et = e if tset == ALL_TRADES else e.with_trades_set(tset)
            keep = set(e.symbols) if tset == ALL_TRADES else set(et.affected())
            for s in GRID_SYMBOLS:
                if s not in keep:
                    continue
                for label, vid in table_rows(s):
                    for w in windows:
                        if (vid, w) in et.not_examinable or et.has(vid, w):
                            out.append(_table_line(et, s, label, vid, w))
    return pd.DataFrame(out, columns=list(TABLE_COLUMNS))


def _num(x, fmt: str) -> str:
    v = _f(x)
    if math.isnan(v):
        return "-"
    return "inf" if math.isinf(v) else format(v, fmt)


def _table_md_row(r: Mapping[str, object]) -> List[str]:
    if _text(r.get("examinable")):
        return [r["row"], r["window"], _text(r["examinable"])] + [""] * 7
    x2 = _num(r["r_per_year_x2"], ".2f")
    beside = "; ".join(x for x in (f"fixed {_num(r['fixed_x2'], '.2f')}" if not math.isnan(_f(r["fixed_x2"])) else "",
                                   f"x2_same {_num(r['x2_same'], '.3f')}" if not math.isnan(_f(r["x2_same"])) else "")
                       if x)
    return [r["row"], r["window"], str(int(_f(r["trades"]))), _fmt(r["win_rate"], "share"), _num(r["pf"], ".3f"),
            _num(r["r_per_trade"], ".3f"), _num(r["r_per_year"], ".2f"), x2 + (f" ({beside})" if beside else ""),
            _num(r["flagged_trades"], ".0f"), _num(r["hole_trades"], ".0f")]


def tables_md(tables: Optional[pd.DataFrame]) -> List[str]:
    """CLAIMS.md's section of ``market_tables``: one table per market on all trades, then, per trade set and market
    that has such a trade, the lines whose trades change without them (claims_tables.csv holds every line)."""
    o = ["## The claim rows per market (6.11, 7.11; in R)", "",
         "Every claim row on every claim window, per market (7.11: \"The claims get R-based tables per market\"): V(s) "
         "and K(s) of ST and the six (PMAX's K is K7, LO with D50), and on gold and BTC V1H(s) and VLO(s), all S2 "
         "rows, so their R is their R14 (4.4); on `cw`, `cw-a` and `cw-b`, and after both freezes on `e1` (gold, BTC, "
         "EURUSDm, GBPUSDm and USDJPYm; USTECm has no `e1`). Gold's and BTC's rows are those the claims grade; the "
         "claim markets' are information (6.11). R per year is total R over the window's years (4.6); at x2.0 it is "
         "the x2.0 run's, with the fixed-trade x2 figure (4.3; the video rows of gold and BTC on `cw` and `e1`) and "
         "`x2_same` beside it. Flagged and Across a hole count the row's x1.0 trades that hold a flagged bar or span a "
         f"hole of more than an hour (3.7). A row DATA.md marks not examinable on a window is not read there (3.5). "
         f"`{TABLES_CSV}` holds every line.", ""]
    if tables is None or not len(tables):
        return o + ["Not computed in this run.", ""]
    head = ["Row", "Window", "Trades", "Win rate", "PF", "R per trade", "R per year",
            "R per year at x2.0 (fixed-trade x2; x2_same)", "Flagged", "Across a hole"]
    base = tables[tables.trades_set == ALL_TRADES]
    for s in GRID_SYMBOLS:
        g = base[base.symbol == s]
        if len(g):
            o += [f"### {MARKET_NAME.get(s, s)}" + ("" if s in SYMBOLS else " (information)"), "",
                  _md(head, [_table_md_row(r) for r in g.to_dict("records")]), ""]
    n_all = {(r["vid"], r["window"]): r["trades"] for r in base.to_dict("records")}
    for tset in (NO_FLAGGED, NO_HOLES):
        t = tables[tables.trades_set == tset]
        if not len(t):
            o += [f"### {tset[0].upper() + tset[1:]}", "", "No claim row has such a trade: the tables above are "
                  "unchanged.", ""]
            continue
        for s in GRID_SYMBOLS:
            g = [r for r in t[t.symbol == s].to_dict("records")
                 if _f(r["trades"]) != _f(n_all.get((r["vid"], r["window"]), NAN))]
            if g:
                o += [f"### {MARKET_NAME.get(s, s)}, {tset} (information)", "",
                      "The lines whose trades change; the others are as above.", "",
                      _md(head, [_table_md_row(r) for r in g]), ""]
    return o


def code_facts(modules: Mapping[str, object]) -> List[Dict[str, object]]:
    """8.4: each script's statement settled by the code: its rule module's ``code_facts()`` where it has one (ST, RMI,
    PS, PMAX), else the plan's statement, which the porting notes confirm (PPST, SMB, VST)."""
    out = []
    for key in SEVEN:
        mod = modules.get(key)
        fn = None if mod is None else D._attr(mod, CODE_FACTS_NAMES)
        if fn is not None:
            for r in fn():
                out.append({"script": NAME[key], "statement": str(r.get("statement", "")), "code": str(r.get("code", "")),
                            "holds": bool(r.get("holds")), "source": f"tradeiq3_rules_{key}.code_facts"})
        else:
            out.append({"script": NAME[key], "statement": PLAN_8_4[key], "code": "", "holds": None,
                        "source": f"the plan (8.4); porting/{key}.md confirms it; no module check"})
    return out


# ───────────────────────────── CLAIMS.md ─────────────────────────────

def _md(header: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(esc(x) for x in r) + " |" for r in rows]
    return "\n".join(lines)


def _text(x) -> str:
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else str(x)


def _interval_text(r: Mapping[str, object]) -> str:
    lo, hi = _f(r["lo"]), _f(r["hi"])
    if math.isnan(lo) or math.isnan(hi):
        return "-"
    u = _text(r["unit"])
    return f"[{_fmt(lo, u)}, {_fmt(hi, u)}]"


def _ours_text(r: Mapping[str, object]) -> str:
    if _text(r["shown"]):
        return _text(r["shown"])
    return _fmt(r["ours"], _text(r["unit"])) if not math.isnan(_f(r["ours"])) else "-"


def _video_text(r: Mapping[str, object]) -> str:
    """The video's figure of an F part, with its boundary (8.1) where it has one."""
    v = _f(r["video"])
    if math.isnan(v) or _text(r["class"]) != "F":
        return ""
    b = _f(r.get("boundary", NAN))
    return _fmt(v, _text(r["unit"])) + ("" if math.isnan(b) else f" (boundary {b:g})")


def _word_map(words: pd.DataFrame, window: str, trades_set: str = ALL_TRADES
              ) -> Dict[Tuple[int, str], Tuple[str, bool]]:
    """{(claim, market): (its word, whether that word is information)} on a window and trade set (claims_words.csv)."""
    if words is None or not len(words):
        return {}
    w = words[(words.window == window) & (words.trades_set == trades_set)]
    return {(int(r.claim), str(r.symbol)): (str(r.word), str(r.information).strip().lower() in ("true", "1"))
            for r in w.itertuples(index=False)}


def _word_text(entry: Optional[Tuple[str, bool]], graded: bool = True) -> str:
    """A word in CLAIMS.md's verdict table: '-' when there is none; in a graded column (gold, BTC on cw) a word that
    is information is marked so (claim 62 on BTC, 8.2), unless it says so already (claim 53's)."""
    if entry is None:
        return "-"
    word, info = entry
    return f"{word} (information)" if graded and info and not word.startswith("information") else word


def claims_md(parts: pd.DataFrame, words: pd.DataFrame, parts_e1: Optional[pd.DataFrame],
              words_e1: Optional[pd.DataFrame], variants: pd.DataFrame, flagged: pd.DataFrame,
              facts: Sequence[Mapping[str, object]], errors: Sequence[str], stale: Sequence[str] = (),
              notes: Sequence[str] = (), provenance: str = "", boot: int = BOOT,
              tables: Optional[pd.DataFrame] = None) -> str:
    """CLAIMS.md (9.1): how a part is graded (8.1), every claim's word per market (a word that is information marked
    so in the graded columns), every part on cw with its figure, the video's (with its boundary), the interval and
    the word, the fixed-trade x2 figure beside the x2.0 parts (4.3), the claim rows' R tables per market (6.11, 7.11;
    ``tables``, ``market_tables``), the parts whose word changes without the trades that hold a flagged bar or cross
    a hole (3.7, 6.11), the flagged trades, e1's words (information), the statements settled by the code (8.4) and
    what cannot be tested here (8.5)."""
    now = pd.Timestamp.now(tz="UTC").strftime("%d %b %Y %H:%M")
    o = ["# TradeIQ video 3 (the Supertrend family): the video's claims (PREREG 8)", "",
         f"Written by `python -B -m backtesting.research.tradeiq3 claims` on {now} UTC, after both freezes. "
         "The claims are a replication on the video's own window, `cw` (2021-01-01 to 2026-11-01), per market; they "
         "are not an exam, because the video selected on those data (8.1). Gold and BTC are graded. The claim markets "
         "(EURUSDm, GBPUSDm, USDJPYm and USTECm, 6.11) and the same table on `e1` (2018-11-13 to 2021-01-01) are "
         "information: they bear on no selection and no verdict (3.1).", ""]
    if provenance:
        o += [provenance, ""]
    if stale:
        o += ["**The code or the environment differs from run's (run_info.csv), and the claims were computed with "
              "`--allow-code-change`:** " + ", ".join(stale) + ".", ""]
    o += ["## How a part is graded (8.1)", "",
          _md(["Class", "A part holds when"], [
              ["F, a figure", "ours is within 25% of the video's figure and, where the figure has a boundary, on the "
                              "same side of it (1 for a PF or a ratio of two positive quantities, 0 for an amount of "
                              "R, 0.5 for a share stated as more or less than half). A part that does not hold but "
                              "whose 95% interval holds the video's figure is \"consistent (within noise)\""],
              ["B, a bound or a range", "ours lies inside it, not widened"],
              ["D, a direction", "the strict inequality holds (<= or >= where the row writes it)"],
              ["Z, flat, nothing, break-even", "flat or negative: at most 0.25 x the row's R per year, pro-rated (0 if "
                                              "that is not positive); flat: |R| at most 0.25 x |R per year|; shorts "
                                              "about break-even or worse: R(shorts) <= 0.25 x R(longs); about "
                                              "nothing: PF in [0.9, 1.1]; just above water: (1.0, 1.1]; halves about "
                                              "the same: the larger PF / the smaller <= 1.25"],
              ["O, an ordering", "Spearman's rank correlation with the video's order is above 0"],
              ["M, \"most\"", "at least 4 of the six; all six is 6 of 6; most of any other set is more than half; a "
                              "part that cannot be tested counts as not holding"],
              ["E, an episode", "8.3 (the rule modules' extras)"],
              ["C, a code statement", "as stated in the row"]]), "",
          f"Every F figure is shown with its 95% interval: the percentile interval of {boot:,} bootstrap resamples of "
          "each row's trades (seeded with `numpy.random.default_rng([20261129, crc32(row id), crc32(window)])`), or "
          "for a count the exact Poisson interval. A part that divides by a quantity that is not above 0 \"cannot be "
          "tested here (denominator not above 0)\". On a market a claim \"holds\" when every testable part holds, "
          "\"holds or is consistent (within noise)\" when every testable part holds or is consistent, \"does not "
          "hold\" when none does, and \"holds in part\" otherwise. Where x2.0 is named the verdict uses the x2.0 run; "
          "the fixed-trade x2 figure (the x1.0 trades with every spread they paid doubled; closer to the video's own "
          "stress test) and `x2_same` (the share of the x1.0 positions the x2.0 run reproduces) are shown beside it "
          "(4.3). Our costs carry no financing (1.4, question 4).", ""]
    if errors:
        o += ["## Not computed", ""] + [f"- {e}" for e in errors] + [""]
    if notes:
        o += ["## Notes", ""] + [f"- {x}" for x in notes] + [""]
    wm, wm1 = _word_map(words, CLAIM_WINDOW), _word_map(words_e1, INFO_WINDOW)
    head = ["#", "The video's claim", "Gold", "BTC", "Claim markets (information)", "e1 gold (information)",
            "e1 BTC (information)"]
    body = []
    for n in sorted(CLAIMS):
        c = CLAIMS[n]
        cm = "; ".join(f"{m} {wm[(n, m)][0]}" for m in list(CLAIM_SYMBOLS) + ["+".join(FX)] if (n, m) in wm)
        if c.kind == "none":
            gone = f"{CANNOT} ({c.untestable})"
            body.append([n, c.text, gone, gone, "-", "-", "-"])
            continue
        body.append([n, c.text, _word_text(wm.get((n, GOLD))), _word_text(wm.get((n, BTC))), cm or "-",
                     _word_text(wm1.get((n, GOLD)), graded=False), _word_text(wm1.get((n, BTC)), graded=False)])
    o += ["## The verdicts", "", "Gold and BTC are graded on `cw`; a word in their columns that is information (claim "
          "62 on BTC, 8.2) says so.", "", _md(head, body), ""]
    o += ["## The claims, part by part (cw)", ""]
    pcw = parts[(parts.window == CLAIM_WINDOW) & (parts.trades_set == ALL_TRADES)] if len(parts) else parts
    for n in sorted(CLAIMS):
        c = CLAIMS[n]
        o += [f"### Claim {n}. {c.text}", "", f"Rows: {c.rows}. Test: {c.test}. Markets: {c.markets}."
              + (f" Not testable here: {c.untestable}." if c.untestable else ""), ""]
        g = pcw[pcw.claim == n] if len(pcw) else pcw
        if not len(g):
            o += ["No part on these markets.", ""]
            continue
        rows = []
        for r in g.to_dict("records"):
            beside = ""
            if not math.isnan(_f(r["fixed_x2"])) or _text(r["x2_same"]):
                fx = (f"{_f(r['fixed_x2']):g} hold" if _text(r["class"]) == "M" and not math.isnan(_f(r["fixed_x2"]))
                      else _fmt(r["fixed_x2"], _text(r["unit"])))
                beside = f"fixed-trade x2 {fx}; x2_same {_text(r['x2_same']) or '-'}"
            info = str(r["information"]).strip().lower() in ("true", "1")
            rows.append([MARKET_NAME.get(r["symbol"], r["symbol"]) or "-", r["part"], _text(r["class"]) or "-",
                         _ours_text(r), _video_text(r), _interval_text(r),
                         f"**{r['verdict']}**" + (" (information)" if info else ""),
                         "; ".join(x for x in (beside, _text(r["note"])) if x)])
        o += [_md(["Market", "Part", "Class", "Ours", "The video's", "95% interval", "Word", "Note"], rows), ""]
        ws = [f"{MARKET_NAME.get(m, m)}: **{wm[(n, m)][0]}**" + (" (information)" if wm[(n, m)][1] and not
                                                                 wm[(n, m)][0].startswith("information") else "")
              for m in GRID_SYMBOLS + ("+".join(FX), "+".join(SYMBOLS)) if (n, m) in wm]
        if ws:
            o += ["The claim: " + "; ".join(ws) + ".", ""]
    o += tables_md(tables)
    o += ["## Without the trades that hold a flagged bar, or across a hole (3.7, 6.11; information)", "",
          "Every part this module computes from run's trades is computed again without the trades whose holding holds "
          "a flagged M1 bar (3.7's bad prints, kept as stored) and without those across a hole of more than an hour, "
          "on the markets where such a trade exists. The extras' parts (claims 12, 26, 27, 42, 48, 49, 55-58) are not "
          "recomputed: they execute their own runs.", ""]
    if variants is not None and len(variants):
        base = {(int(r.claim), str(r.symbol), str(r.window), str(r.part)): str(r.verdict)
                for r in parts.itertuples(index=False) if r.trades_set == ALL_TRADES}
        if parts_e1 is not None and len(parts_e1):
            base.update({(int(r.claim), str(r.symbol), str(r.window), str(r.part)): str(r.verdict)
                         for r in parts_e1.itertuples(index=False) if r.trades_set == ALL_TRADES})
        ch = []
        for r in variants.itertuples(index=False):
            b = base.get((int(r.claim), str(r.symbol), str(r.window), str(r.part)))
            if b is not None and b != str(r.verdict):
                ch.append([int(r.claim), MARKET_NAME.get(r.symbol, r.symbol), r.window, r.trades_set, r.part, b,
                           r.verdict])
        o += [f"{len(variants)} parts recomputed; {len(ch)} change their word.", ""]
        if ch:
            o += [_md(["#", "Market", "Window", "Trade set", "Part", "All trades", "Without them"], ch), ""]
    else:
        o += ["No claim row has such a trade on these markets: nothing to recompute.", ""]
    o += ["## The trades that hold a flagged bar (3.7, 6.11)", ""]
    if flagged is not None and len(flagged):
        o += [_md(list(FLAGGED_COLUMNS), [[r.vid, r.window, r.cost, r.entry_time, r.exit_time, r.side,
                                          f"{_f(r.r):.3f}", r.reason] for r in flagged.itertuples(index=False)]), ""]
    else:
        o += ["None among the claim rows.", ""]
    o += ["## e1 (information, after both freezes)", "",
          "The same table on `e1` for gold, BTC, EURUSDm, GBPUSDm and USDJPYm (6.11: USTECm has no `e1`), in "
          f"`{CLAIMS_E1_CSV}`; its claim rows were run there for this table (`{RESULTS_E1}`, `{TRADES_E1}`). `e1` has "
          "no halves, and the years 2022, 2024 and 2025 lie outside it, so the parts that read them cannot be tested "
          "there.", ""]
    if words_e1 is not None and len(words_e1):
        w1 = words_e1[words_e1.trades_set == ALL_TRADES]
        o += [_md(["#", "Market", "Word (information)", "Testable parts"],
                  [[int(r.claim), MARKET_NAME.get(r.symbol, r.symbol), r.word, r.testable]
                   for r in w1.itertuples(index=False)]), ""]
    else:
        o += ["Not computed in this run.", ""]
    o += ["## Settled by the code (8.4)", "",
          _md(["Script", "Statement", "What the code does", "Holds", "Source"],
              [[f["script"], f["statement"], f["code"] or "-", "-" if f["holds"] is None else
                ("yes" if f["holds"] else "no"), f["source"]] for f in facts]), ""]
    o += ["## Not testable here (8.5)", ""] + [f"- {x}" for x in NOT_TESTABLE] + [""]
    o += ["## Files", "", f"`{CLAIMS_CSV}` (every part on cw, every trade set), `{CLAIMS_E1_CSV}` (e1, information), "
          f"`{WORDS_CSV}` (every word), `{TABLES_CSV}` (the claim rows per market, in R), `{FLAGGED_CSV}` (the trades "
          f"that hold a flagged bar), `{RESULTS_E1}` and `{TRADES_E1}` (the claim rows on e1), and run's "
          "`results_run.csv` and `trades_cw*.csv.gz`.", ""]
    return "\n".join(o)


# ───────────────────────────── the command ─────────────────────────────

def _cat(frames: Sequence[Optional[pd.DataFrame]], columns: Sequence[str]) -> pd.DataFrame:
    """The non-empty frames one after the other (an empty frame with ``columns`` when none is left)."""
    got = [f for f in frames if f is not None and len(f)]
    return pd.concat(got, ignore_index=True).reindex(columns=list(columns)) if got else \
        pd.DataFrame(columns=list(columns))


def _refuse_claim_options(study_dir: Path, boot: int, draws: int, numbers) -> None:
    """The study folder takes only the plan's numbers: 2,000 resamples (8.1), 1,000 skip draws (claim 56), every
    claim."""
    if not D._is_real(study_dir):
        return
    bad = []
    if int(boot) != BOOT:
        bad.append(f"boot={boot} (8.1: {BOOT})")
    if int(draws) != SKIP_DRAWS:
        bad.append(f"draws={draws} (claim 56: {SKIP_DRAWS})")
    if numbers is not None:
        bad.append("a subset of the claims")
    if bad:
        raise D.StudyFolderError(f"claims on the study folder {study_dir}: {'; '.join(bad)}. These are for tests on "
                                 "other folders only")


def claims(study_dir: Optional[Path] = None, modules: Optional[Mapping[str, object]] = None, counts=None, *,
           e1: bool = True, partial: bool = False, allow_code_change: bool = False, loader=None,
           holes: Optional[Mapping[str, object]] = None, boot: int = BOOT, draws: int = SKIP_DRAWS,
           numbers: Optional[Sequence[int]] = None, log=print) -> Dict[str, object]:
    """
    ``claims`` (9.2 step 12, after both freezes): PREREG 8 on run's results and trades, per market, on ``cw`` (graded
    on gold and BTC) and, with ``e1``, the same table on ``e1`` (information), with 6.11's claim markets and 4.3's
    fixed-trade x2 figure. Refuses before both freezes (``require_both_frozen``), with inputs FINALISTS.md does not
    record, with other code than run_info.csv's (unless ``allow_code_change``), with a grid that is not the modules',
    and with missing rows or extras (unless ``partial``); on the study folder without DATA.md's data_rows.csv (and,
    with ``e1``, data_runs.csv), or with a claim row those files hold no line for (``DataOrderError``). Writes
    claims.csv, claims_e1.csv, claims_words.csv, claims_tables.csv, claims_flagged.csv, results_claims_e1.csv,
    trades_claims_e1.csv.gz and CLAIMS.md. ``counts``, ``loader``, ``holes``, ``boot``, ``draws`` and ``numbers`` are
    for tests on other folders (refused on the study folder).
    """
    S.require_both_frozen("claims")
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    modules = D.find_modules() if modules is None else dict(modules)
    D._refuse_test_options(study_dir, "claims", modules, counts, loader, holes)
    _refuse_claim_options(study_dir, boot, draws, numbers)
    nums = sorted(CLAIMS if numbers is None else numbers)
    unknown = [n for n in nums if n not in CLAIMS]
    if unknown:
        raise ValueError(f"not claims of 8.2: {unknown}")
    grid = D.read_grid(study_dir)
    g2, pairs = D.checked_grid(modules, counts)
    if not D._grid_matches(grid, g2):
        raise ClaimInputsError(f"{study_dir / D.GRID_FILE} is not the grid of these rule modules")
    hz, hsrc = D.holes_for(study_dir, holes)
    names = [D.GRID_FILE, D.RESULTS_FILE] + [D.trades_file(w) for w in CW_WINDOWS] + [D.INFO_FILE]
    names += [D.HOLES_FILE] if hsrc == D.HOLES_FILE else []
    names += data_files(study_dir, e1)
    bad = frozen_inputs(study_dir, names)
    if bad:
        raise ClaimInputsError("the claims read run's files as FINALISTS.md froze them:\n  " + "\n  ".join(bad))
    present = set(grid.module)
    snap = D.CodeSnapshot.take({k: m for k, m in modules.items() if k in present})
    stale = D.stale_code(D.read_run_info(study_dir), snap)
    if stale and not allow_code_change:
        raise D.CodeChangedError(f"claims: the result code or the environment differs from run_info.csv: "
                                 f"{', '.join(stale)} (PREREG 7.5 item 3); give allow_code_change to compute them all "
                                 "the same, with the differences in CLAIMS.md")
    vm = {v.id: (k, v) for k, v in pairs}
    syms = [s for s in GRID_SYMBOLS if s in set(grid.symbol)]
    need = {s: [x for x in claim_vids(s, modules, nums) if x in vm or not partial] for s in syms}
    res = D.read_results(study_dir)
    res = res[res.window.isin(list(CW_WINDOWS))]
    have = set(zip(res.vid, res.window))
    lack = [(v, w) for s in syms for v in need[s] for w in CW_WINDOWS if (v, w) not in have]
    if lack and not partial:
        raise ClaimInputsError(f"{len(lack)} claim rows have no results row (e.g. {lack[:3]}): run `run` first")
    allv = [v for s in syms for v in need[s] if v in vm]
    res = res[res.vid.isin(set(allv))]
    log(f"claims: {len(allv)} claim rows on {len(syms)} markets; reading their trades")
    trades = D.read_trades(study_dir, windows=list(CW_WINDOWS), vids=allv, costs=[1.0, 2.0])
    markets = Markets(loader)
    read_on = lambda s: CW_WINDOWS + ((INFO_WINDOW,) if e1 and s in S.WINDOWS.get(INFO_WINDOW, {}) else ())  # noqa
    unex = not_examinable(study_dir, CW_WINDOWS + ((INFO_WINDOW,) if e1 else ()),
                          need=[(v, w) for s in syms for v in need[s] if v in vm for w in read_on(s)])
    ev = Evidence3(study_dir, res, trades, grid, modules, CLAIM_WINDOW, markets, hz, boot=boot, draws=draws)
    ev.not_examinable.update({k: x for k, x in unex.items() if k[1] in CW_WINDOWS})
    ev1 = None
    if e1:
        empty_res = res.iloc[0:0].copy()
        ev1 = Evidence3(study_dir, empty_res, trades.iloc[0:0].copy(), grid, modules, INFO_WINDOW, markets, hz,
                        boot=boot, draws=draws)
        ev1.not_examinable.update({k: x for k, x in unex.items() if k[1] == INFO_WINDOW})
    notes: List[str] = []
    for s in syms:
        ctx = markets.context(s)
        fl = flagged_times(ctx)
        ev.flagged[s] = fl
        done = fixed_x2_pass(ev, s, ctx, vm, log) if s in SYMBOLS else 0
        called = run_extras(ev, s, nums)
        log(f"  {s}: cw: {done} rows re-executed for the fixed-trade x2 figure; extras {', '.join(called) or '(none)'}")
        if ev1 is not None and s in S.WINDOWS.get(INFO_WINDOW, {}):
            ev1.flagged[s] = fl
            runs, ok, how = runs_of(study_dir, s, INFO_WINDOW)
            if not ok:
                ev1.untestable[s] = f"{s}'s e1 is not examinable (data) (3.7)"
                notes.append(f"{s}: e1 is not examinable (data) under 3.7's data rule: its e1 claims cannot be tested")
                run_extras(ev1, s, nums)
            else:
                if len(runs) > 1:
                    ev1.split.add(s)
                    notes.append(f"{s}: e1 is scored on {len(runs)} runs ({how})")
                items = [vm[v] for v in need[s] if v in vm and (v, INFO_WINDOW) not in ev1.not_examinable]
                skipped = [v for v in need[s] if (v, INFO_WINDOW) in ev1.not_examinable]
                if skipped:
                    notes.append(f"{s}: {len(skipped)} claim rows are not examinable on e1 (3.5; data_rows.csv) and "
                                 f"are not run there: " + ", ".join(f"{v} ({ev1.not_examinable[(v, INFO_WINDOW)]})"
                                                                    for v in skipped))
                r1, t1 = e1_rows(ev1, s, ctx, items, runs, D._holes_served(hz, ctx.mk))
                ev1.add(r1, t1)
                called = run_extras(ev1, s, nums)
                log(f"  {s}: e1: {len(items)} claim rows run; extras {', '.join(called) or '(none)'}")
        markets.release(s)
    diff = check_files(ev, allv)
    if diff:
        raise ClaimInputsError("run's trades files and results_run.csv disagree for the claim rows:\n  "
                               + "\n  ".join(diff[:20]))
    parts, words, errors = claims_table(ev, nums, partial)
    variants, vwords = [], []
    for e in [ev] + ([ev1] if ev1 is not None else []):
        for tset in (NO_FLAGGED, NO_HOLES):
            evv = e.with_trades_set(tset)
            aff = evv.affected()
            if not aff:
                continue
            pv, wv, _ = claims_table(evv, nums, partial=True, kinds=("evidence", "grader"))
            keep = pv.symbol.map(lambda x: any(m in aff for m in str(x).split("+")))
            variants.append(pv[keep])
            vwords.append(wv[wv.symbol.map(lambda x: any(m in aff for m in str(x).split("+")))])
    var = _cat(variants, PART_COLUMNS)
    parts_e1 = words_e1 = None
    errors_e1: List[str] = []
    if ev1 is not None:
        parts_e1, words_e1, errors_e1 = claims_table(ev1, nums, partial=True)
    tables = market_tables(ev, ev1)
    snap.check(" (while the claims ran)")
    fl_cw = flagged_list(ev)
    fl_e1 = flagged_list(ev1) if ev1 is not None else pd.DataFrame(columns=list(FLAGGED_COLUMNS))
    flagged = _cat([fl_cw, fl_e1], FLAGGED_COLUMNS)
    all_parts = _cat([parts, var[var.window == CLAIM_WINDOW]], PART_COLUMNS)
    all_words = _cat([words] + list(vwords) + ([words_e1] if words_e1 is not None else []), WORD_COLUMNS)
    D.write_csv(all_parts, study_dir / CLAIMS_CSV)
    D.write_csv(tables, study_dir / TABLES_CSV)
    if ev1 is not None:
        pe1 = _cat([parts_e1, var[var.window == INFO_WINDOW]], PART_COLUMNS)
        D.write_csv(pe1, study_dir / CLAIMS_E1_CSV)
        D.write_csv(ev1.res, study_dir / RESULTS_E1)
        D.write_csv(ev1.trades.reindex(columns=list(D.TRADE_COLS)), study_dir / TRADES_E1)
    D.write_csv(all_words, study_dir / WORDS_CSV)
    D.write_csv(flagged, study_dir / FLAGGED_CSV)
    facts = code_facts(modules)
    blobs = D2.blobs_of([CLAIMS_FILE, D.DRIVER])
    prov = (f"Inputs: run's files as FINALISTS.md froze them (their sha256 checked: {', '.join(names)}); the markets "
            f"loaded to {RUN_END} as run loaded them; the holes from {hsrc}. Code: tradeiq3_claims.py "
            f"{blobs.get('blob tradeiq3_claims.py', '')[:12]}, tradeiq3.py {blobs.get('blob tradeiq3.py', '')[:12]}; "
            "the result code is run_info.csv's" + (" except as listed below." if stale else "."))
    D.write_text(claims_md(parts, words, parts_e1, words_e1, var, flagged, facts, errors + [
        f"e1: {x}" for x in errors_e1 if x not in errors], stale, notes, prov, boot=boot, tables=tables),
        study_dir / CLAIMS_MD)
    log(f"claims: {len(parts)} parts on cw ({len(errors)} claims not computed), "
        f"{0 if parts_e1 is None else len(parts_e1)} on e1, {len(var)} on the trade sets, {len(tables)} table lines "
        f"-> {study_dir / CLAIMS_MD}")
    return {"parts": parts, "words": words, "parts_e1": parts_e1, "words_e1": words_e1, "variants": var,
            "flagged": flagged, "facts": facts, "errors": errors, "errors_e1": errors_e1, "stale": stale,
            "notes": notes, "inputs": names, "tables": tables, "evidence": ev, "evidence_e1": ev1}


ERRORS = (M.HoldOutError, ClaimInputsError, ClaimError, MissingExtra, D.CodeChangedError, D.StudyFolderError,
          D.GridError, D.DataOrderError, FileNotFoundError)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """``claims`` (``tradeiq3.py`` hands it here with the command's name first)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog="python -B -m backtesting.research.tradeiq3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("claims", help="PREREG 8: the video's claims on cw (graded) and e1 (information), after both "
                                      "freezes -> CLAIMS.md")
    p.add_argument("--study-dir", type=Path, default=None, help="default backtest_results/tradeiq_supertrend")
    p.add_argument("--rules", default=None, help="a module (or .py) whose MODULES replaces the rule modules (tests "
                                                 "only)")
    p.add_argument("--no-e1", action="store_true", help="leave out the information table on e1")
    p.add_argument("--partial", action="store_true", help="write 'not computed' parts instead of stopping")
    p.add_argument("--allow-code-change", action="store_true",
                   help="compute with other result code than run_info.csv's (the differences go into CLAIMS.md)")
    p.add_argument("--boot", type=int, default=BOOT, help="bootstrap resamples (tests only; 8.1: 2,000)")
    p.add_argument("--draws", type=int, default=SKIP_DRAWS, help="claim 56's skip draws (tests only; 1,000)")
    a = ap.parse_args(argv)
    if a.rules and (a.study_dir is None or D._is_real(a.study_dir)):
        print(f"StudyFolderError: --rules is for tests: give --study-dir, a folder other than {D.REAL_STUDY_DIR}",
              file=sys.stderr)
        return 2
    study_dir = Path(S.STUDY_DIR if a.study_dir is None else a.study_dir)
    try:
        modules, counts, loader, holes = D.load_rules(a.rules) if a.rules else (D.find_modules(), None, None, None)
        claims(study_dir, modules, counts, e1=not a.no_e1, partial=a.partial, allow_code_change=a.allow_code_change,
               loader=loader, holes=holes, boot=a.boot, draws=a.draws)
    except ERRORS as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
