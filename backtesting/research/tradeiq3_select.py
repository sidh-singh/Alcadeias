"""
TradeIQ video 3 (the Supertrend family) on gold and BTC (study 4): the driver, second half: ``select`` and ``freeze``.

    python -B -m backtesting.research.tradeiq3 select [--study-dir DIR] [--no-decisions]   # PREREG 7.1-7.4, 7.5 item 1
    python -B -m backtesting.research.tradeiq3 freeze [--study-dir DIR]                    # PREREG 7.5, once

``tradeiq3.py`` (the first half: grid, run, the readers, ``data_check`` and ``cut_check``) hands both commands to
``main`` here. The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; its sha256 is in
``PREREG.md.sha256``), read with ``DEVIATIONS.md``. The sections this module implements:

* 7.1 (families): a row's family is the grid's (``tradeiq3_rules_common``'s, by its tokens); a COMBO row's script
  group, the grid's ``group`` column, is the script whose signal it trades.
* 7.2 (statuses): read from ``tradeiq3_data``'s files of DATA.md part 2, never decided here: ``data_status.csv`` (its
  ``status_7_2``: selectable, not examinable, VST information, not eligible; ``examinable_required``: examinable on
  every window the symbol must pass, gold ``e1`` and ``e2``, BTC ``e1``; ``not_ranked``: 3.5 Part 3), recomputed from
  ``data_rows.csv`` by ``tradeiq3_data.row_status`` and required to be the same (``statuses``).
* 7.3 (qualification): the six rules, each on one continuous run of its window, at the costs named
  (``qualification``): 1. net(d) > 0 at x1.0 and x1.5; 2. trades(dv) >= 30 on 1H and 4H, >= 15 on 1D, and trades(d)
  >= 15, >= 8 on 1D, at x1.0; 3. P/DD(d) >= 1.0 and at least 50% of d's calendar quarters positive, both inclusive, a
  P/DD that does not exist failing; 4. net(v) > 0 at x1.0; 5. net_ex5(dv) > 0 at x1.0 (``r_ex5`` beside it); 6.
  net(dv) > 0 at x2.0.
* 7.4 (ranking, champions, finalists): P/DD over dv at x1.0, ties to P/DD over d, then to the id by code point, a
  missing P/DD last (``rank_order``), R per trade and R per year beside it. Per symbol and family the selectable
  qualifier first in that order is the champion; the VST information champion is the first of the VST information
  rows (VST's own and the two VST-signal HF200 COMBO rows) that qualify and are examinable on every required window;
  the finalists are the champions in rank order, VST's excluded, at most one per signal script and three per
  symbol. ``select`` writes ``CANDIDATES.md``: every qualifier, every champion with its role, the would-be
  finalists.
* The duplicate rule (logged in DEVIATIONS.md before ``run``, decided from identical trades only): a row whose x1.0
  trade list on dv (entry time, side, exit time) is identical to that of a row of the same module table, symbol,
  timeframe, side set, filter, exit and stop listed earlier (the main rule first) is a duplicate: it is scored and
  reported with "duplicate of <id>", it is not ranked, and multiple testing counts it once (``duplicates``,
  qualification.csv's ``duplicate_of`` and ``mt_once``).
* 7.5 item 1 (the independent re-derivation): ``select`` writes its inputs into ``rederivation/``: each would-be
  champion's decisions (its Exec, built by its rule module on the market ``run`` used, flattened to plain tables of
  times, sides, distances, levels and flags), and its trades, scores, quarters and weeks on d, v and dv at the three
  costs (the run's own lines, byte for byte), with a manifest and a README, so that other agents can re-execute the
  decisions with their own fill-and-exit code and re-derive the selection from the result files. ``freeze`` refuses
  until ``REDERIVATION.md`` names every would-be champion.
* 7.5 item 2 (the look-ahead checks at the freeze): each would-be champion's d and cw-a rows recomputed on markets cut
  at 2024-01-01, its cw and cw-b rows on markets cut at 2026-11-01, the same text in every result column
  (``tradeiq3.cut_check``; ``freeze_checks.csv``). Any difference refuses the freeze.
* 7.5 item 3 (code identity): the git blob ids of every file a result depends on, the shim's allow-list with the
  blobs of the files its names live in, Python, numpy, pandas and numba, and the data identity (the store spans and
  the Binance files' sha256: BTC's 1h kline files of the BTC market ``tradeiq3.data_check`` loads again), against
  ``run_info.csv`` (``tradeiq3.stale_code``, ``tradeiq3.data_check``, ``store_span_changes``, ``kline_problems``).
  Any difference refuses the freeze. The drivers' blobs are recorded, not required.
* 7.5 item 4: ``FINALISTS.md`` (every champion and finalist, its exact rule in words and its id) and, last,
  ``FINALISTS.md.sha256``, written once; nothing sealed is computed here.
* 3.3, 3.4: ``select`` refuses once this study's FINALISTS.md (or ABANDONED.md) exists; nothing written or printed
  here says anything about bars outside dv (no first M1 bar or M1 count in CANDIDATES.md, no decision of a bar that
  closes at or before 2021-01-01); on the store's markets an exception of the re-derivation's markets and Execs, and
  of freeze's data and cut checks, is reported by its type and code sites only (``tradeiq3.withheld``).

Outputs (the study folder)
--------------------------
``select``: qualification.csv (one line per gold and BTC row: its statuses, duplicate, the numbers the rules read, q1
            to q6, qualifies, ranked, rank, vst_rank, family_rank, role, champion_rank, finalist, mt_once),
            champions.csv (per symbol and family, and the VST information champion), CANDIDATES.md,
            FINALISTS.draft.md (what ``freeze`` would write now, unchecked) and rederivation/ (MANIFEST.json,
            README.md, decisions_entries.csv.gz, decisions_bars.csv.gz, trades.csv.gz, scores.csv, quarters.csv,
            weekly.csv.gz; ``--no-decisions`` leaves it out, and loads no market).
``freeze``: freeze_checks.csv (the look-ahead checks), FINALISTS.md, FINALISTS.md.sha256.

FINALISTS.md's ```text blocks (``parse_frozen``)
-----------------------------------------------
    finalist <id> | champion <id> | vst-information-champion <id>     the rows the exam reads, gold first
    sha256 <file> <sha256>                                             the selection's inputs
    env <name> <version>                                               python, numpy, pandas, numba
    blob <file> <git blob id>                                          every file a result depends on (required)
    info-blob <file> <git blob id>                                     the drivers (recorded, not required)
    allow <module.name> <file> <git blob id>                           the shim's allow-list (3.3, 4.1)
    data <symbol> <column> <value>                                     run_info.csv's data identity ('(none)': empty)
    kline <file> <sha256>                                              BTC's Binance 1h files (their .CHECKSUM), of
                                                                       the BTC market freeze's data check loads

How the plan is read where it is silent (``READINGS``; logged in DEVIATIONS.md before the result they could move)
-------------------------------------------------------------------------------------------------------------------
See ``READINGS`` below.
"""

from __future__ import annotations

import argparse
import csv
import gc
import gzip
import hashlib
import json
import math
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from ..config import REPO_ROOT
from . import tradeiq2 as D2
from . import tradeiq2_market as M
from . import tradeiq3 as D
from . import tradeiq3_data as DATA
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C

__all__ = [
    "SYMBOLS", "FAMILIES", "SELECTION_WINDOWS", "MIN_TRADES", "MIN_TRADES_D", "MIN_PDD", "MIN_POS_Q", "N_FINALISTS",
    "ROLES", "QUAL_FILE", "CHAMPS_FILE", "CANDIDATES_MD", "DRAFT_MD", "FINALISTS_MD", "CHECKS_FILE",
    "REDERIVATION_MD", "RD_DIR", "RD_FILES", "READINGS", "RULE_TEXT", "SelectError", "FreezeError", "Selection",
    "Frozen", "statuses", "duplicates", "qualification", "rank_order", "roles_of", "champions_table",
    "selection", "candidates_md", "rederivation_inputs", "read_manifest", "finalists_md", "parse_frozen",
    "read_frozen", "shim_allow_list", "kline_problems", "select", "freeze", "main",
]

GOLD, BTC = S.GOLD, S.BTC
SYMBOLS = S.SYMBOLS                                    # 1.4 question 3: the eligible markets (champions, finalists)
FAMILIES = C.FAMILIES                                  # 7.1: ST, PPST, RMI, PS, PMAX, SMB, VST, AT, COMBO
SELECTION_WINDOWS = ("d", "v", "dv")                   # 7.3: the windows the six rules read; 7.5 item 1's windows
MIN_TRADES = dict(S.MIN_TRADES)                        # 7.3 rule 2: trades(dv) >= 30 on 1H and 4H, >= 15 on 1D
MIN_TRADES_D = dict(S.MIN_TRADES_D)                    # 7.3 rule 2: trades(d) >= 15, >= 8 on 1D
MIN_PDD = 1.0                                          # 7.3 rule 3: P/DD(d) >= 1.0 (inclusive)
MIN_POS_Q = 0.5                                        # 7.3 rule 3: at least 50% of d's quarters positive (inclusive)
N_FINALISTS = 3                                        # 7.4: three per symbol
SELECTABLE, NOT_EXAMINABLE, VST_INFO, NOT_ELIGIBLE = "selectable", "not examinable", "VST information", "not eligible"
STATUSES_7_2 = (SELECTABLE, NOT_EXAMINABLE, VST_INFO, NOT_ELIGIBLE)
ROLE_FINALIST, ROLE_CHAMPION, ROLE_VST = "finalist", "champion", "vst-information-champion"
ROLES = (ROLE_FINALIST, ROLE_CHAMPION, ROLE_VST)
RULES = ("q1", "q2", "q3", "q4", "q5", "q6")
VOID = "void (look-ahead)"                             # 7.5 item 2's word for a champion that fails a cut check
NAME = D.NAME

QUAL_FILE = "qualification.csv"
CHAMPS_FILE = "champions.csv"
CANDIDATES_MD = "CANDIDATES.md"
DRAFT_MD = "FINALISTS.draft.md"
FINALISTS_MD = D.FINALISTS_MD
CHECKS_FILE = "freeze_checks.csv"
REDERIVATION_MD = "REDERIVATION.md"                    # 7.5 item 1: the re-derivation agents' report
RD_DIR = "rederivation"
RD_FILES = {"manifest": "MANIFEST.json", "readme": "README.md", "entries": "decisions_entries.csv.gz",
            "bars": "decisions_bars.csv.gz", "trades": "trades.csv.gz", "scores": "scores.csv",
            "quarters": "quarters.csv", "weekly": "weekly.csv.gz"}
SELECT_FILE = "backtesting/research/tradeiq3_select.py"
DATA_FILE = "backtesting/research/tradeiq3_data.py"
# the drivers: their blob ids are recorded in FINALISTS.md, not required to be equal (7.5 item 3, as in study 2)
DRIVER_FILES = (D.DRIVER, SELECT_FILE, DATA_FILE, D.STUDY2_DRIVER)

RULE_TEXT = (
    "net(d) > 0 at x1.0 and at x1.5 costs",
    f"trades(dv) >= {MIN_TRADES['1H']} on 1H and 4H, >= {MIN_TRADES['1D']} on 1D, and trades(d) >= "
    f"{MIN_TRADES_D['1H']} (>= {MIN_TRADES_D['1D']} on 1D), counted at x1.0",
    f"P/DD(d) >= {MIN_PDD:.1f} (a P/DD that does not exist, no drawdown, fails) and at least "
    f"{MIN_POS_Q:.0%} of d's calendar quarters positive (both inclusive)",
    "net(v) > 0 at x1.0",
    "net_ex5(dv) > 0 at x1.0: net without its five best trades (r_ex5, in R, is reported beside it)",
    "net(dv) > 0 at x2.0 costs",
)

# where the plan is silent, the code reads it so (each line names what it can move); to be logged in DEVIATIONS.md
# before the result it could affect exists (the plan's header)
READINGS = (
    "statuses (7.2): read from tradeiq3_data's data_status.csv (DATA.md part 2), recomputed from data_rows.csv by "
    "tradeiq3_data.row_status and required to be the same; every gold and BTC row of grid.csv needs one line there "
    "with grid.csv's status, module and family. select decides no examinability itself",
    "qualification (7.3) is computed for every gold and BTC row, whatever its status ('A row qualifies when all six "
    "hold'); only selectable rows are ranked for the champions, and only the VST information rows examinable on "
    "every required window for the VST information champion; the claim-market rows have no d, v or dv and are not "
    "qualified",
    "rule 2 counts the trades column (every trade, x1.0); rule 3's quarter share is pos_q_share (positive calendar "
    "quarters / d's quarters, the harness's column, study 2's), >= 0.5; a NaN P/DD (no drawdown) fails, as does a "
    "NaN of any number a rule reads",
    "ranking (7.4): rows sorted by (dv P/DD missing, -dv P/DD, d P/DD missing, -d P/DD, id) with Python's sort: a "
    "missing (NaN) P/DD last, ties to d's P/DD, then the id by code point. 'rank' numbers the symbol's ranked "
    "selectable qualifiers; 'vst_rank' the ranked VST information qualifiers, separately; 'family_rank' a family's",
    "rows not ranked: duplicates (the duplicate rule) and rows tradeiq3_data marks not_ranked (3.5 Part 3: not "
    "examinable (data) on d, v or dv). They are scored and reported, they can qualify, they are never champions",
    "the two COMBO rows that trade VST's signal with HF200 have the status VST information: they are ranked with VST's "
    "rows (vst_rank) and never take COMBO's champion slot (6.10); the VST family has no selectable row, so no "
    "champion of its own",
    "finalists (7.4): the symbol's champions in rank order; one whose group (grid.csv's: the signal script's family "
    "token, so a COMBO row counts as the script whose signal it trades) already has a finalist is skipped; three at "
    "most; the VST information champion is never a finalist",
    "the duplicate rule: the rows compared are a module's rows of one symbol, timeframe, side token, filter, exit and "
    "stop; the earlier row is the one with the module's main rule (tradeiq3_rules_common.MAIN_RULE; every COMBO row "
    "carries its signal's main rule), then the one earlier in grid order (the module's table); a trade list is the "
    "row's dv trades at x1.0 in file order as (entry_time text, side, exit_time text); two rows without a dv trade "
    "have identical (empty) lists; 'duplicate of' names the first row of the identical lists; mt_once is False for "
    "a duplicate",
    "the VST information champion is a would-be champion for 7.5 items 1 and 2 (its decisions are exported, its cut "
    "rows checked) and FINALISTS.md lists it with the role vst-information-champion",
    "the re-derivation's decisions are the Exec module.build(variant, Context3(market)) gives on the market loaded as "
    "run loads it (load3 to 2026-11-13, its data identity required equal to run_info.csv's), once per row: it is the "
    "same for every window and cost. Only bars that close after dv's start (2021-01-01 00:00 UTC) are written, since "
    "the harness's candidates close after a window's start and every exit and tightening acts from the bar after an "
    "entry's decision bar: nothing of a bar that closes at or before 2021-01-01 is written (3.4). Bars are named by "
    "their close time and the open time of the M1 bar that executes them; 'bar' is the index the trades files carry",
    "the re-derivation's trades, scores, quarters and weeks are the lines of run's own files (trades_d / v / "
    "dv.csv.gz, results_run.csv, quarters_run.csv, weekly_run.csv.gz) of the would-be champions on d, v and dv, "
    "copied byte for byte",
    "select writes the re-derivation inputs only when the code and versions equal run_info.csv's (else CANDIDATES.md "
    "says why they are missing); freeze refuses without them, and until REDERIVATION.md (the agents' report, 7.5 "
    "item 1) names every would-be champion; its sha256 is recorded in FINALISTS.md",
    "freeze refuses when a would-be champion's cut rows differ from results_run.csv (7.5 item 2), naming it "
    "'void (look-ahead)', and writes nothing: 7.5 item 1's 'any difference stops the freeze until it is explained "
    "and fixed in DEVIATIONS.md', as study 2's freeze did",
    "code identity (7.5 item 3): every result file's blob and the versions must equal run_info.csv's "
    "(tradeiq3.stale_code); FINALISTS.md's blob lines are those files, its info-blob lines the drivers (tradeiq3.py, "
    "tradeiq3_select.py, tradeiq3_data.py, tradeiq2.py; recorded, not required); git hash-object must agree with the "
    "blob ids where git can hash the file. The shim's allow-list is parsed from its docstring (its section THE "
    "ALLOW-LIST) and recorded with the blob of the file each name lives in; it is compared through the blobs: the "
    "shim's own (which holds the list) and those files' are result files",
    "data identity (7.5 item 3): tradeiq3.data_check (every market of run_info.csv loaded again as run loaded it, its "
    "identity columns and the holes against run_info.csv) and the store's spans (store_first_tick, store_last_tick, "
    "the store's metadata) where run recorded them: a store refreshed since run refuses the freeze ('any of them "
    "differ'), and the message names no tick; running run again records the new spans (they stamp run's _market "
    "part, no row) and clears it. FINALISTS.md records run_info.csv's identity columns per symbol and, whether or not "
    "BTC has a would-be champion, BTC's 1h kline files with their published sha256 (its kline lines): "
    "tradeiq3_market.kline_files3 of the BTC market data_check loads again. freeze refuses when the sha1 of that list "
    "(tradeiq3.kline_sha1, binance_identity's hash) is not run_info.csv's binance_sha1 where run recorded one, when "
    "the re-derivation's manifest lists other files (BTC with a would-be champion), and, on the store's markets, when "
    "the list is empty",
    "select warns, and CANDIDATES.md says so, when the code or the versions differ from run_info.csv; freeze refuses",
    "CANDIDATES.md prints d, v and dv figures and the status words only: no first M1 bar, no M1 count, no reason of a "
    "row's examinability (those are DATA.md's, 3.4)",
    "an exception on the store's markets (no loader given; 3.4): select's re-derivation (each market loaded again and "
    "identified, each would-be champion's Exec and its decision tables) and freeze's data and cut checks report it by "
    "what was being done, its type and its code sites only (tradeiq3.withheld: WithheldError, from None), never its "
    "message, which could name a bar outside dv; the guard's errors pass unchanged; an exception reading the store's "
    "metadata (its spans, whose ticks lie past 2026-11-13) is withheld whatever the loader, since that metadata is "
    "always the store's; a per-bar array of the wrong length is refused without its shape or the bar count",
)

# (qualification.csv's column, window, results_run.csv's column): what the rules read and what is reported beside
NUMBERS = (
    ("d_net", "d", "net"), ("d_net_x15", "d", "net_x15"), ("d_trades", "d", "trades"), ("d_max_dd", "d", "max_dd"),
    ("d_profit_dd", "d", "profit_dd"), ("d_pos_q", "d", "pos_q"), ("d_n_q", "d", "n_q"),
    ("d_pos_q_share", "d", "pos_q_share"),
    ("v_net", "v", "net"), ("v_net_x15", "v", "net_x15"), ("v_trades", "v", "trades"), ("v_max_dd", "v", "max_dd"),
    ("v_profit_dd", "v", "profit_dd"),
    ("dv_net", "dv", "net"), ("dv_net_x15", "dv", "net_x15"), ("dv_net_x2", "dv", "net_x2"),
    ("dv_trades", "dv", "trades"), ("dv_max_dd", "dv", "max_dd"), ("dv_profit_dd", "dv", "profit_dd"),
    ("dv_net_ex5", "dv", "net_ex5"), ("dv_r_ex5", "dv", "r_ex5"), ("dv_r_per_trade", "dv", "r_per_trade"),
    ("dv_r_per_year", "dv", "r_per_year"), ("dv_r14_per_trade", "dv", "r14_per_trade"),
    ("dv_r14_per_year", "dv", "r14_per_year"), ("dv_sharpe_w", "dv", "sharpe_w"), ("dv_x2_same", "dv", "x2_same_x2"),
)
COUNT_COLUMNS = ("d_trades", "d_pos_q", "d_n_q", "v_trades", "dv_trades")
IDENT = ("vid", "module", "symbol", "tf", "script", "family", "group", "rule", "side", "filter", "exit", "stop",
         "status")
QUAL_COLUMNS = (IDENT + ("status_7_2", "examinable_required", "not_ranked", "not_ranked_on", "duplicate_of",
                         "min_trades", "min_trades_d") + tuple(c for c, _, _ in NUMBERS) + RULES
                + ("qualifies", "ranked", "vst_ranked", "rank", "vst_rank", "family_rank", "role", "champion",
                   "champion_rank", "finalist", "vst_champion", "mt_once"))
# what freeze compares with the qualification.csv on disk (the selection itself)
KEY_COLUMNS = ("vid", "status_7_2", "duplicate_of") + RULES + ("qualifies", "ranked", "vst_ranked", "rank",
                                                                "vst_rank", "family_rank", "role", "champion_rank",
                                                                "finalist", "vst_champion", "mt_once")


class SelectError(RuntimeError):
    """select's inputs are not what the selection needs (DATA.md part 2's files, run's files, the data served)."""


class FreezeError(RuntimeError):
    """freeze refuses (PREREG 7.5): a difference from run's record, a look-ahead, or a step of 7.5 not done yet."""


# ───────────────────────────── 7.2: the statuses (tradeiq3_data's files) ─────────────────────────────

def _truthy(x) -> bool:
    return str(x).strip().lower() in ("true", "1", "yes")


def _as_text(df: pd.DataFrame) -> pd.DataFrame:
    """A frame as tradeiq3_data writes its tables: every cell a string, '' where empty."""
    return df.astype(object).where(pd.notna(df), "").astype(str)


def statuses(study_dir: Path, grid: pd.DataFrame) -> pd.DataFrame:
    """
    PREREG 7.2 for every gold and BTC row of ``grid``, from DATA.md part 2's files (``tradeiq3_data``):
    ``data_status.csv``, recomputed from ``data_rows.csv`` by ``tradeiq3_data.row_status`` and required to be the
    same. Indexed by vid: status_7_2 (selectable, not examinable, VST information, not eligible), examinable_required
    (bool: examinable on every window the symbol must pass), not_ranked (bool, 3.5 Part 3) and not_ranked_on.
    Raises ``tradeiq3.DataOrderError`` when the files do not exist yet, ``SelectError`` when they are not the grid's.
    """
    try:
        st = DATA.read_table("status", out=study_dir)
        rows = DATA.read_table("rows", out=study_dir)
    except FileNotFoundError as e:
        raise D.DataOrderError(f"{e}: the statuses of 7.2 are DATA.md part 2's (PREREG 2.4, 9.2 step 6; "
                               "python3 -B -m backtesting.research.tradeiq3_data part2 / examinable)") from e
    again = _as_text(DATA.row_status(rows)) if len(rows) else pd.DataFrame(columns=st.columns)
    cols = ["vid", "status", "status_7_2", "examinable_required", "not_ranked"]
    a = st[cols].sort_values("vid", kind="stable").reset_index(drop=True)
    b = again.reindex(columns=cols).sort_values("vid", kind="stable").reset_index(drop=True)
    if a.shape != b.shape or not bool((a.values == b.values).all()):
        raise SelectError(f"{DATA.FILES['status']} is not the statuses {DATA.FILES['rows']} gives (tradeiq3_data."
                          "row_status): run `python3 -B -m backtesting.research.tradeiq3_data examinable` again")
    g = grid[grid.symbol.isin(SYMBOLS)]
    st = st[st.symbol.isin(SYMBOLS)]
    if st.vid.duplicated().any():
        raise SelectError(f"{DATA.FILES['status']}: a row id more than once")
    idx = st.set_index("vid")
    lack = [v for v in g.vid if v not in idx.index]
    extra = sorted(set(idx.index) - set(g.vid))
    if lack or extra:
        raise SelectError(f"{DATA.FILES['status']} is not grid.csv's rows ({len(lack)} rows of the grid without a "
                          f"line, e.g. {lack[:3]}; {len(extra)} lines of rows not in the grid, e.g. {extra[:3]}): run "
                          "tradeiq3_data part2 / examinable for this grid")
    bad = []
    for r in g.itertuples(index=False):
        s = idx.loc[r.vid]
        if (str(s.status), str(s.module), str(s.family)) != (str(r.status), str(r.module), str(r.family)):
            bad.append(r.vid)
        elif str(s.status_7_2) not in STATUSES_7_2:
            bad.append(r.vid)
        elif (str(s.status_7_2) in (SELECTABLE, NOT_EXAMINABLE)) != (str(r.status) == "eligible"):
            bad.append(r.vid)
        elif str(s.status_7_2) == SELECTABLE and not _truthy(s.examinable_required):
            bad.append(r.vid)
    if bad:
        raise SelectError(f"{DATA.FILES['status']}: the status of {len(bad)} rows is not grid.csv's (or not 7.2's), "
                          f"e.g. {bad[:3]}")
    out = pd.DataFrame({"status_7_2": idx.loc[list(g.vid), "status_7_2"].astype(str).to_numpy(),
                        "examinable_required": idx.loc[list(g.vid), "examinable_required"].map(_truthy).to_numpy(),
                        "not_ranked": idx.loc[list(g.vid), "not_ranked"].map(_truthy).to_numpy(),
                        "not_ranked_on": idx.loc[list(g.vid), "not_ranked_on"].astype(str).to_numpy()},
                       index=pd.Index(list(g.vid), name="vid"))
    return out


# ───────────────────────────── the duplicate rule (DEVIATIONS.md, before run) ─────────────────────────────

DUP_KEYS = ("module", "symbol", "tf", "side", "filter", "exit", "stop")


def duplicates(grid: pd.DataFrame, trades: pd.DataFrame) -> pd.Series:
    """
    The duplicate rule: per gold and BTC row of ``grid``, the id of the row it duplicates ('' none). ``trades``: the
    dv trades at x1.0 (``tradeiq3.read_trades(d, windows=['dv'], costs=[1.0], times=False)``). Rows are compared
    within one module and one (symbol, timeframe, side, filter, exit, stop); the earlier is the one with the module's
    main rule, then the one earlier in grid order; a trade list is (entry_time, side, exit_time) in file order.
    """
    g = grid[grid.symbol.isin(SYMBOLS)].reset_index(drop=True)
    t = trades
    if len(t) and (set(t.window.astype(str)) - {"dv"} or set(t.cost.astype(float)) - {1.0}):
        raise ValueError("duplicates() compares the dv trades at x1.0 only")
    lists: Dict[str, Tuple] = {}
    for vid, x in t.groupby("vid", sort=False):
        lists[str(vid)] = tuple(zip(x.entry_time.astype(str), x.side.astype(int), x.exit_time.astype(str)))
    out = {vid: "" for vid in g.vid}
    main = [0 if str(rule) == C.MAIN_RULE.get(str(module), str(rule)) else 1 for rule, module in zip(g.rule, g.module)]
    k = g.assign(_main=main, _pos=np.arange(len(g)))
    for _, grp in k.groupby(list(DUP_KEYS), sort=False):
        first: Dict[Tuple, str] = {}
        for vid in grp.sort_values(["_main", "_pos"], kind="stable").vid:
            key = lists.get(str(vid), ())
            if key in first:
                out[vid] = first[key]
            else:
                first[key] = vid
    return pd.Series(out, name="duplicate_of")


# ───────────────────────────── 7.3 and 7.4: qualification, ranking, champions, finalists ─────────────────────────────

def _key(pdd_dv, pdd_d, vid) -> Tuple:
    """7.4's order: P/DD over dv (higher first; missing last), then P/DD over d, then the id by code point."""
    a, b = float(pdd_dv), float(pdd_d)
    fa, fb = math.isfinite(a), math.isfinite(b)
    return (0 if fa else 1, -a if fa else 0.0, 0 if fb else 1, -b if fb else 0.0, str(vid))


def rank_order(rows: pd.DataFrame) -> List[str]:
    """The ids of ``rows`` (columns vid, dv_profit_dd, d_profit_dd) in 7.4's order: P/DD over dv at x1.0, highest
    first; ties to P/DD over d; then the id ascending by code point (Python's str comparison); a missing P/DD last."""
    trip = zip(rows["dv_profit_dd"], rows["d_profit_dd"], rows["vid"])
    return [str(v) for _a, _b, v in sorted(trip, key=lambda x: _key(*x))]


def qualification(res: pd.DataFrame, grid: pd.DataFrame, status: pd.DataFrame, dup: pd.Series) -> pd.DataFrame:
    """
    qualification.csv: per gold and BTC row of ``grid`` (grid order), PREREG 7.2's statuses (``statuses``), the
    duplicate rule (``duplicates``), the numbers the rules read (``NUMBERS``, from ``res``: results_run.csv as
    ``tradeiq3.read_results`` reads it), 7.3's rules q1-q6 and ``qualifies``, and 7.4: ``ranked`` (a selectable
    qualifier that is no duplicate and not not_ranked), ``vst_ranked`` (the same for the VST information rows
    examinable on every required window), ``rank`` / ``vst_rank`` / ``family_rank`` (per symbol, 1 = first in
    ``rank_order``), ``champion`` and ``champion_rank`` (per symbol and family, the ranked row first in the order),
    ``finalist`` (the champions in order, one per group, three at most), ``vst_champion``, ``role`` and ``mt_once``
    (multiple testing counts the row: it is no duplicate).
    """
    g = grid[grid.symbol.isin(SYMBOLS)].reset_index(drop=True)
    by = {}
    for w in SELECTION_WINDOWS:
        x = res[res.window == w].set_index("vid")
        if x.index.has_duplicates:
            raise ValueError(f"results_run.csv: a row id with more than one {w} row")
        lack = [v for v in g.vid if v not in x.index]
        if lack:
            raise ValueError(f"results_run.csv has no {w} row for {len(lack)} rows of grid.csv, e.g. {lack[:3]}")
        by[w] = x.loc[list(g.vid)]
    q = pd.DataFrame({c: g[c].astype(str).to_numpy() for c in IDENT})
    st = status.reindex(list(g.vid))
    if st.status_7_2.isna().any():
        raise SelectError("statuses missing for some rows of grid.csv")
    q["status_7_2"] = st.status_7_2.to_numpy()
    q["examinable_required"] = st.examinable_required.astype(bool).to_numpy()
    q["not_ranked"] = st.not_ranked.astype(bool).to_numpy()
    q["not_ranked_on"] = st.not_ranked_on.fillna("").astype(str).to_numpy()
    q["duplicate_of"] = dup.reindex(list(g.vid)).fillna("").astype(str).to_numpy()
    bad_tf = sorted(set(q.tf) - set(MIN_TRADES))
    if bad_tf:
        raise ValueError(f"no minimum of trades for timeframe(s) {bad_tf} (7.3 rule 2)")
    q["min_trades"] = q.tf.map(MIN_TRADES).astype(int)
    q["min_trades_d"] = q.tf.map(MIN_TRADES_D).astype(int)
    for col, w, src in NUMBERS:
        if src not in by[w].columns:
            raise ValueError(f"results_run.csv has no column {src}")
        q[col] = pd.to_numeric(by[w][src], errors="coerce").to_numpy(np.float64)
    with np.errstate(invalid="ignore"):
        q["q1"] = (q.d_net > 0) & (q.d_net_x15 > 0)
        q["q2"] = (q.dv_trades >= q.min_trades) & (q.d_trades >= q.min_trades_d)
        q["q3"] = (q.d_profit_dd >= MIN_PDD) & (q.d_pos_q_share >= MIN_POS_Q)
        q["q4"] = q.v_net > 0
        q["q5"] = q.dv_net_ex5 > 0
        q["q6"] = q.dv_net_x2 > 0
    q["qualifies"] = q[list(RULES)].all(axis=1)
    free = (q.duplicate_of == "") & ~q.not_ranked
    q["ranked"] = q.qualifies & (q.status_7_2 == SELECTABLE) & free
    q["vst_ranked"] = q.qualifies & (q.status_7_2 == VST_INFO) & q.examinable_required & free
    for c in ("rank", "vst_rank", "family_rank", "champion_rank"):
        q[c] = pd.array([pd.NA] * len(q), dtype="Int64")
    q["role"] = ""
    for c in ("champion", "finalist", "vst_champion"):
        q[c] = False
    pos = {v: i for i, v in enumerate(q.vid)}
    for s in SYMBOLS:
        mine = q[(q.symbol == s) & q.ranked]
        order = rank_order(mine)
        for n, vid in enumerate(order, 1):
            q.at[pos[vid], "rank"] = n
        champs = []
        for f in FAMILIES:
            ids = [v for v in order if q.at[pos[v], "family"] == f]
            for n, vid in enumerate(ids, 1):
                q.at[pos[vid], "family_rank"] = n
            if ids:
                champs.append(ids[0])
        champs = [v for v in order if v in set(champs)]
        taken: List[str] = []
        for n, vid in enumerate(champs, 1):
            i = pos[vid]
            q.at[i, "champion"] = True
            q.at[i, "champion_rank"] = n
            q.at[i, "role"] = ROLE_CHAMPION
            grp = q.at[i, "group"]
            if len(taken) < N_FINALISTS and grp not in taken:
                taken.append(grp)
                q.at[i, "finalist"] = True
                q.at[i, "role"] = ROLE_FINALIST
        vst = rank_order(q[(q.symbol == s) & q.vst_ranked])
        for n, vid in enumerate(vst, 1):
            q.at[pos[vid], "vst_rank"] = n
        if vst:
            q.at[pos[vst[0]], "vst_champion"] = True
            q.at[pos[vst[0]], "role"] = ROLE_VST
    q["mt_once"] = q.duplicate_of == ""
    for c in COUNT_COLUMNS:                                # counts as integers in the file ('' where missing)
        q[c] = pd.array([int(x) if math.isfinite(x) else pd.NA for x in q[c].to_numpy(np.float64)], dtype="Int64")
    return q.reindex(columns=list(QUAL_COLUMNS))


def roles_of(qual: pd.DataFrame) -> List[Tuple[str, str]]:
    """(role, id) of every would-be champion, symbol by symbol (gold first): the champions in champion rank order
    (role 'finalist' or 'champion'), then the VST information champion ('vst-information-champion')."""
    out: List[Tuple[str, str]] = []
    for s in SYMBOLS:
        g = qual[(qual.symbol == s) & qual.champion.astype(bool)].copy()
        g = g.assign(_k=pd.to_numeric(g.champion_rank)).sort_values("_k", kind="stable")
        out += [(ROLE_FINALIST if bool(f) else ROLE_CHAMPION, str(v)) for v, f in zip(g.vid, g.finalist)]
        out += [(ROLE_VST, str(v)) for v in qual[(qual.symbol == s) & qual.vst_champion.astype(bool)].vid]
    return out


CHAMP_COLUMNS = ("symbol", "family", "rows", "selectable", "qualifiers", "ranked", "champion", "role",
                 "champion_rank", "rank", "vst_rank", "group", "d_net", "d_net_x15", "d_trades", "d_profit_dd",
                 "d_pos_q_share", "v_net", "dv_trades", "dv_net", "dv_net_ex5", "dv_r_ex5", "dv_net_x2",
                 "dv_profit_dd", "dv_r_per_trade", "dv_r_per_year")


def champions_table(qual: pd.DataFrame) -> pd.DataFrame:
    """champions.csv: per symbol, each family of 7.1 with its champion (or 'none'), then the VST information rows
    (VST's own and COMBO's two) with the VST information champion (or 'none')."""
    rows = []
    nums = [c for c in CHAMP_COLUMNS if c.startswith(("d_", "v_", "dv_"))]
    for s in SYMBOLS:
        qs = qual[qual.symbol == s]
        if not len(qs):
            continue
        groups = [(f, qs[qs.family == f], qs[(qs.family == f) & qs.champion.astype(bool)]) for f in FAMILIES]
        vi = qs[qs.status_7_2 == VST_INFO]
        groups.append((VST_INFO, vi, vi[vi.vst_champion.astype(bool)]))
        for fam, g, c in groups:
            r = c.iloc[0] if len(c) else None
            rows.append({"symbol": s, "family": fam, "rows": int(len(g)),
                         "selectable": int((g.status_7_2 == SELECTABLE).sum()),
                         "qualifiers": int(g.qualifies.sum()),
                         "ranked": int((g.vst_ranked if fam == VST_INFO else g.ranked).sum()),
                         "champion": r.vid if r is not None else "none", "role": r.role if r is not None else "",
                         "champion_rank": r.champion_rank if r is not None else pd.NA,
                         "rank": r["rank"] if r is not None else pd.NA,
                         "vst_rank": r.vst_rank if r is not None else pd.NA,
                         "group": r.group if r is not None else "",
                         **{k: (float(r[k]) if r is not None else np.nan) for k in nums}})
    out = pd.DataFrame(rows, columns=list(CHAMP_COLUMNS))
    for c in ("champion_rank", "rank", "vst_rank"):
        out[c] = pd.array(out[c].tolist(), dtype="Int64")
    return out


# ───────────────────────────── the selection from run's files ─────────────────────────────

@dataclass
class Selection:
    """What select and freeze compute from run's files: the grid (checked against the rule modules), its (module,
    Variant) pairs, results_run.csv, the statuses, the duplicates and qualification.csv's frame."""
    grid: pd.DataFrame
    pairs: List[Tuple[str, M.Variant]]
    res: pd.DataFrame
    status: pd.DataFrame
    dup: pd.Series
    qual: pd.DataFrame

    @property
    def vmap(self) -> Dict[str, Tuple[str, M.Variant]]:
        return {v.id: (k, v) for k, v in self.pairs}

    @property
    def roles(self) -> List[Tuple[str, str]]:
        return roles_of(self.qual)


def selection(study_dir: Path, modules: Mapping[str, object], counts=None) -> Selection:
    """PREREG 7.2-7.4 on run's files: grid.csv must be the rule modules' checked grid now (``tradeiq3.checked_grid``),
    results_run.csv complete for it; the statuses from DATA.md part 2's files; the duplicates from trades_dv.csv.gz."""
    study_dir = Path(study_dir)
    if not (study_dir / D.GRID_FILE).exists() or not (study_dir / D.RESULTS_FILE).exists():
        raise SelectError(f"{study_dir}: no {D.GRID_FILE} / {D.RESULTS_FILE}: run `grid` and `run` first (9.2 step 9)")
    grid = D.read_grid(study_dir)
    now, pairs = D.checked_grid(modules, counts)
    if not D._grid_matches(grid, now):
        raise D.GridError("grid.csv is not the rule modules' grid now: run `grid` and `run` again (PREREG 9.2)")
    res = D.read_results(study_dir)
    D.check_complete(res, grid)
    status = statuses(study_dir, grid)
    trades = D.read_trades(study_dir, windows=["dv"], costs=[1.0], symbols=SYMBOLS, times=False)
    dup = duplicates(grid, trades)
    qual = qualification(res, grid, status, dup)
    return Selection(grid, list(pairs), res, status, dup, qual)


# ───────────────────────────── words and numbers (CANDIDATES.md, FINALISTS.md) ─────────────────────────────

TF_WORDS = {"1H": "1-hour", "4H": "4-hour", "1D": "daily"}


def _finite(x) -> bool:
    try:
        return math.isfinite(float(x))
    except (TypeError, ValueError):
        return False


def _usd(x) -> str:
    if not _finite(x):
        return "-"
    x = float(x)
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def _num(x, nd: int = 2) -> str:
    return f"{float(x):.{nd}f}" if _finite(x) else "-"


def _int(x) -> str:
    return f"{int(float(x)):,}" if _finite(x) else "-"


def _pct(x) -> str:
    return f"{float(x):.0%}" if _finite(x) else "-"


def _md(header: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    """A markdown table (pipes in cells escaped)."""
    esc = lambda c: str(c).replace("|", "\\|")                           # noqa: E731
    out = ["| " + " | ".join(esc(h) for h in header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def _code(vid: str) -> str:
    return f"`{vid}`"


def rule_words(modules: Mapping[str, object], key: str, v: M.Variant) -> str:
    """The row's exact rule in words, on one line: its module's ``describe(variant)``, else the rule layer's
    ``describe_row`` of its tokens."""
    f = D._attr(modules[key], D.DESCRIBE_NAMES) if key in modules else None
    text = f(v) if f is not None else C.describe_row(v, f"{v.family}'s {v.params.get('rule', '')} events")
    return D2.one_line(text)


def _note(r) -> str:
    """Why a qualifier is not ranked, or its role."""
    if r.duplicate_of:
        return f"duplicate of {r.duplicate_of}"
    if bool(r.not_ranked):
        return f"not ranked (3.5 Part 3: not examinable (data) on {r.not_ranked_on})"
    if r.status_7_2 == NOT_EXAMINABLE:
        return "not examinable on a required window (DATA.md): never selected"
    if r.status_7_2 == NOT_ELIGIBLE:
        return "not eligible: scored and reported, never selected"
    if r.status_7_2 == VST_INFO and not bool(r.examinable_required):
        return "VST information, not examinable on a required window: not ranked"
    return str(r.role) if r.role else ""


def _symbols_in(df: pd.DataFrame, syms: Sequence[str]) -> List[str]:
    have = set(df.symbol)
    return [s for s in syms if s in have]


def stale_banner(stale: Sequence[str]) -> List[str]:
    if not stale:
        return []
    return [f"**Stale results:** {', '.join(stale)} differ from what wrote `results_run.csv` (`run_info.csv`). "
            "These tables describe the old results; run `run` and `select` again before `freeze` (which refuses).",
            ""]


def _info_of(info: pd.DataFrame, s: str, col: str) -> str:
    g = info[info.symbol == s] if len(info) and "symbol" in info else info.iloc[0:0]
    if not len(g) or col not in g.columns:
        return ""
    vals = g[col].astype(str).unique()
    return str(vals[0]) if len(vals) == 1 else "(mixed)"


def candidates_md(sel: Selection, info: pd.DataFrame, bh: pd.DataFrame, missing_modules: Sequence[str],
                  stale: Sequence[str] = (), rederivation: str = "") -> str:
    """CANDIDATES.md (7.4): every qualifier, every champion with its role, the would-be finalists, and the VST
    information champion, with the numbers the rules read; d, v and dv only (3.4)."""
    qual, grid = sel.qual, sel.grid
    now = pd.Timestamp.now(tz="UTC").strftime("%d %b %Y %H:%M")
    written = str(info.written_utc.astype(str).max()) if len(info) and "written_utc" in info.columns else "-"
    out = ["# TradeIQ video 3 (the Supertrend family): the candidates after d, v and dv", "",
           f"Written by `python -B -m backtesting.research.tradeiq3 select` on {now} UTC from the CSVs of `run` "
           f"(written {written}). **This is not `FINALISTS.md`.** Nothing is frozen: the would-be champions and "
           "finalists below are what PREREG 7.2-7.4 give; they become champions and finalists only when `freeze` "
           "writes `FINALISTS.md` and its sha256 (7.5). No window outside [2021-01-01, 2026-11-13) has been scored "
           "(3.3): `run` served every market to 2026-11-13 00:00 UTC. The text `freeze` would write now is "
           f"`{DRAFT_MD}`.", "",
           "Per 0.01 lot after Exness costs (the spread at every fill, one extra spread on every stop fill; no swap). "
           "`d` is 2021-01-01 to 2024-01-01, `v` 2024-01-01 to 2026-11-13, `dv` the two as one continuous run; every "
           "window starts flat. P/DD = net profit / max drawdown on equity marked at M1 extremes. R per trade and R "
           "per year are the row's own R over `dv` at x1.0 (4.4), reported beside the ranking.", ""]
    if missing_modules:
        out += [f"**Partial grid:** the rule modules {', '.join(missing_modules)} were not found, so their rows are "
                "not in this selection.", ""]
    out += stale_banner(stale)
    if rederivation:
        out += [rederivation, ""]
    out += ["## The rule (PREREG 7.2-7.4)", "",
            "A row **qualifies** when all six hold, each on one continuous run of the named window (7.3):", ""]
    out += [f"{i}. {t};" if i < len(RULE_TEXT) else f"{i}. {t}." for i, t in enumerate(RULE_TEXT, 1)]
    out += ["", "**Selectable** rows (7.2: eligible, not VST information, examinable on every window their symbol must "
            "pass, gold `e1` and `e2`, BTC `e1`; DATA.md part 2 decides) are **ranked** by P/DD over `dv` at x1.0, "
            "ties to P/DD over `d`, then to the id by code point, a missing P/DD last (7.4). The **champion** of a "
            "symbol and family is its selectable qualifier first in that order. The **VST information champion** is "
            "chosen the same way among the VST information rows (VST's own and the two VST-signal HF200 rows) that "
            "qualify and are examinable; it is examined with the champions, never a finalist. The **finalists** are "
            f"the champions in rank order, VST's excluded, at most one per signal script (a COMBO row counts as the "
            f"script whose signal it trades), {N_FINALISTS} per symbol. A **duplicate** (its `dv` trades at x1.0 "
            "identical to those of a row of the same module table, symbol, timeframe, side, filter, exit and stop "
            "listed earlier, the main rule first; DEVIATIONS.md) is scored and reported, not ranked, and counted once "
            "by multiple testing. Rows that DATA.md marks not examinable (data) on `d`, `v` or `dv` are not ranked "
            "(3.5 Part 3).", ""]
    rows = []
    for s in _symbols_in(grid, D.GRID_SYMBOLS):
        g = grid[grid.symbol == s]
        q = qual[qual.symbol == s]
        rows.append([NAME.get(s, s), len(g), int((g.status == "eligible").sum()),
                     int((q.status_7_2 == SELECTABLE).sum()) if len(q) else "-",
                     int((q.status_7_2 == NOT_EXAMINABLE).sum()) if len(q) else "-",
                     int((q.status_7_2 == VST_INFO).sum()) if len(q) else "-",
                     int((q.status_7_2 == NOT_ELIGIBLE).sum()) if len(q) else "-",
                     int((g.status == "claim-market information").sum()),
                     f"to {_info_of(info, s, 'served_until')[:16] or '-'} (data sha1 "
                     f"{_info_of(info, s, 'data_sha1')[:12] or '-'})"])
    out += ["## What was run", "",
            _md(["Symbol", "Rows", "Eligible", "Selectable", "Not examinable", "VST information", "Not eligible",
                 "Claim-market information", "Data served"], rows), ""]
    syms = _symbols_in(qual, SYMBOLS)
    rows = []
    for s in syms:
        q = qual[qual.symbol == s]
        se = q[q.status_7_2 == SELECTABLE]
        acc = np.ones(len(se), bool)
        steps = []
        for r in RULES:
            acc = acc & se[r].to_numpy(bool)
            steps.append(int(acc.sum()))
        vc = q[q.vst_champion]
        rows.append([NAME[s], len(se), *steps, int(q.qualifies.sum()), int(q.ranked.sum()),
                     int((q.duplicate_of != "").sum()), int(q.champion.sum()), int(q.finalist.sum()),
                     _code(vc.vid.iloc[0]) if len(vc) else "none"])
    out += ["## Headline", "",
            _md(["Symbol", "Selectable", "Rule 1", "Rules 1-2", "Rules 1-3", "Rules 1-4", "Rules 1-5", "Rules 1-6",
                 "Qualifiers (every status)", "Ranked", "Duplicates", "Champions", "Would-be finalists",
                 "VST information champion"], rows), "",
            "The rule columns count the selectable rows that pass rules 1 to k; 'Qualifiers' counts every gold or BTC "
            "row that passes all six, whatever its status.", ""]
    head = ["Rank", "Row", "Status", "Family", "Group", "d net", "d x1.5", "d trades", "dv trades", "d P/DD", "d +Q",
            "v net", "dv net ex5", "dv R ex5", "dv x2.0", "dv P/DD", "R / trade", "R / year", "Role or note"]

    def line(r, rank_col="rank"):
        rk = r[rank_col]
        return [_int(rk) if not pd.isna(rk) else "-", _code(r.vid), r.status_7_2, r.family, r.group, _usd(r.d_net),
                _usd(r.d_net_x15), _int(r.d_trades), _int(r.dv_trades), _num(r.d_profit_dd), _pct(r.d_pos_q_share),
                _usd(r.v_net), _usd(r.dv_net_ex5), _num(r.dv_r_ex5, 1), _usd(r.dv_net_x2), f"{_num(r.dv_profit_dd, 4)}",
                _num(r.dv_r_per_trade, 3), _num(r.dv_r_per_year, 2), _note(r)]
    for s in syms:
        q = qual[qual.symbol == s]
        ch = q[q.champion].copy()
        ch = ch.assign(_k=pd.to_numeric(ch.champion_rank)).sort_values("_k", kind="stable")
        out += [f"## {NAME[s]}: the would-be champions and finalists", ""]
        if len(ch):
            out += [_md(["#"] + head, [[_int(r.champion_rank)] + line(r) for _, r in ch.iterrows()]), ""]
        else:
            out += ["**No selectable row qualifies: no champion and no finalist. The answer is \"none\".**", ""]
        none = [f for f in FAMILIES if f != "VST" and not q[(q.family == f) & q.champion].shape[0]]
        out += ["Families with no champion (their answer is \"none\"): " + (", ".join(none) or "none") + ". VST has "
                "no selectable row (7.2: its rows are VST information).", ""]
        vc = q[q.vst_champion]
        if len(vc):
            out += ["The VST information champion (examined with the champions, never a finalist; 7.2):", "",
                    _md(["VST rank"] + head[1:], [line(r, "vst_rank") for _, r in vc.iterrows()]), ""]
        else:
            out += ["The VST information champion: none (no VST information row qualifies and is examinable on every "
                    "required window).", ""]
        fam = []
        for f in FAMILIES:
            g = q[q.family == f]
            if not len(g):
                continue
            c = g[g.champion]
            fam.append([f, len(g), int((g.status_7_2 == SELECTABLE).sum()), int((g.status_7_2 == VST_INFO).sum()),
                        int(g.qualifies.sum()), int((g.qualifies & (g.status_7_2 == SELECTABLE)).sum()),
                        int(g.ranked.sum()), int(g.vst_ranked.sum()), int((g.duplicate_of != "").sum()),
                        _code(c.vid.iloc[0]) if len(c) else "none",
                        _num(c.dv_profit_dd.iloc[0], 4) if len(c) else "-"])
        out += [f"{NAME[s]} by family:", "",
                _md(["Family", "Rows", "Selectable", "VST information", "Qualifiers", "Selectable qualifiers",
                     "Ranked", "VST ranked", "Duplicates", "Would-be champion", "Its dv P/DD"], fam), ""]
        ok = q[q.qualifies].copy()
        ok = ok.assign(_r=pd.to_numeric(ok["rank"]), _v=pd.to_numeric(ok.vst_rank))
        ranked = ok[ok._r.notna()].sort_values("_r", kind="stable")
        vranked = ok[ok._r.isna() & ok._v.notna()].sort_values("_v", kind="stable")
        rest = ok[ok._r.isna() & ok._v.isna()]
        rest = rest.set_index("vid").loc[rank_order(rest)].reset_index() if len(rest) else rest
        out += [f"## {NAME[s]}: every qualifier ({len(ok)})", "",
                "First the ranked selectable qualifiers by rank, then the ranked VST information qualifiers by VST "
                "rank (rank column: their VST rank), then the qualifiers that are not ranked, in the same order.", ""]
        body = ([line(r) for _, r in ranked.iterrows()] + [line(r, "vst_rank") for _, r in vranked.iterrows()]
                + [line(r) for _, r in rest.iterrows()])
        out += [_md(head, body) if body else "None.", ""]
    dups = qual[qual.duplicate_of != ""]
    out += ["## Duplicates (the duplicate rule, DEVIATIONS.md)", ""]
    if len(dups):
        out += [_md(["Row", "Duplicate of", "Status", "Qualifies"],
                    [[_code(r.vid), _code(r.duplicate_of), r.status_7_2, "yes" if r.qualifies else "no"]
                     for _, r in dups.iterrows()]), "",
                "Each is scored and reported, not ranked, and counted once by multiple testing (`mt_once` False in "
                f"`{QUAL_FILE}`).", ""]
    else:
        out += ["None: no two rows of one module table, symbol, timeframe, side, filter, exit and stop have identical "
                "`dv` trades at x1.0.", ""]
    nr = qual[qual.not_ranked]
    if len(nr):
        out += ["## Rows not ranked (3.5 Part 3)", "",
                _md(["Row", "Status", "Not examinable (data) on"],
                    [[_code(r.vid), r.status_7_2, r.not_ranked_on] for _, r in nr.iterrows()]), ""]
    if len(bh):
        b = bh[bh.window.isin(SELECTION_WINDOWS) & bh.symbol.isin(SYMBOLS)]
        rows = []
        for s in _symbols_in(b, SYMBOLS):
            for w in SELECTION_WINDOWS:
                x = {float(c): r for c, r in zip(b[(b.symbol == s) & (b.window == w)].cost,
                                                  b[(b.symbol == s) & (b.window == w)].itertuples(index=False))}
                if 1.0 in x:
                    rows.append([NAME[s], w, _usd(x[1.0].bh_net), _usd(x[1.5].bh_net) if 1.5 in x else "-",
                                 _usd(x[2.0].bh_net) if 2.0 in x else "-", _usd(x[1.0].bh_max_dd),
                                 _num(x[1.0].bh_profit_dd)])
        out += ["## Buy-and-hold of 0.01 lot, for reference (7.7)", "",
                _md(["Symbol", "Window", "Net x1.0", "Net x1.5", "Net x2.0", "Max DD", "P/DD"], rows), ""]
    out += ["## Files", "",
            f"`{QUAL_FILE}` (every gold and BTC row: its statuses, duplicate, the numbers the rules read, q1-q6, "
            f"ranks and roles), `{CHAMPS_FILE}`, `{DRAFT_MD}`, `{RD_DIR}/` (the re-derivation's inputs, 7.5 item 1), "
            "and run's `grid.csv`, `results_run.csv` (`_x15` = x1.5, `_x2` = x2.0), `trades_<window>.csv.gz`, "
            "`quarters_run.csv`, `weekly_run.csv.gz`, `buy_and_hold.csv`, `run_info.csv`.", ""]
    return "\n".join(out)


# ───────────────────────────── 7.5 item 1: the re-derivation's inputs ─────────────────────────────

ENTRY_COLUMNS = ("vid", "n", "bar", "close_time", "exec_time", "side", "stop_dist", "stop_level", "target_level",
                 "target_dist", "target_r", "be_r", "risk", "tag", "exit_bar_close", "close_gap", "atr14", "risk14")
BAR_COLUMNS = ("vid", "bar", "close_time", "exec_time", "buy", "sell", "exit_long", "exit_short", "tighten_long",
               "tighten_short", "tighten_be", "wrong_side_long", "wrong_side_short", "dropped")
EXPORT_FROM = S.window_span3("dv", GOLD)[0]          # 2021-01-01: bars that close after it (the readings)

README = """# The inputs of the independent re-derivation (PREREG 7.5 item 1)

Written by `python -B -m backtesting.research.tradeiq3 select`. Before the freeze, agents that do not use the
harness's execution code re-execute every would-be champion's decisions with their own fill-and-exit code and compare
every trade and every score on `d`, `v` and `dv` at x1.0, x1.5 and x2.0; another agent re-derives the selection from
the result files (`results_run.csv`, `trades_dv.csv.gz` for the duplicate rule, `data_status.csv` / `data_rows.csv` for
the statuses) against `qualification.csv` and `champions.csv`. Their report is `REDERIVATION.md`; `freeze` refuses
until it names every would-be champion. Any difference stops the freeze until it is explained and fixed in
`DEVIATIONS.md`.

## The decisions

Each would-be champion's Exec as its rule module built it (`build(variant, Context3(market))`, on the market `run`
used: `tradeiq3_market.load3(symbol, "2026-11-13")`, whose data identity `MANIFEST.json` records), with the code of
`MANIFEST.json`'s blob ids. The decisions are the same for every window and cost. Only the bars that close after
2021-01-01 00:00 UTC are written: a window's candidates are decided at bars that close after its start, and every exit
and tightening acts from the bar after an entry's decision bar. Read every file with
`pandas.read_csv(..., float_precision="round_trip")`; the numbers are then exact.

`decisions_entries.csv.gz`, one line per entry candidate (an event the filter allowed, with a positive ATR(14)):
- `vid`, `n` (its order in the row's entries), `bar` (the decision bar's index in the row's timeframe bars, as the
  trades' `bar`), `close_time` (the decision bar's close, UTC: the decision instant), `exec_time` (the open of the first
  M1 bar at or after it: the fill; a buy at the ask = the bid open + that M1 bar's spread, a sell at the bid; '' when
  no M1 bar follows);
- `side` (+1 long, -1 short); `stop_dist` (a distance from the actual fill: S2 = 2 x ATR(14), SA = 2 x the script's
  ATR) or `stop_level` (SP: an absolute level, becoming |fill - level|; an entry whose fill is at or beyond it is
  dropped); `target_level` (XP: absolute; dropped when the fill is at or beyond it), `target_dist`, `target_r` (XT2 2,
  XT3 3: x the initial risk), `be_r` (XBE 1: the stop to the fill once price has gone 1 x the initial risk in favour);
  `risk` (S0: 2 x ATR(14), R's unit without a stop); NaN where none;
- `tag` (carried to the trades), `exit_bar_close` (an own fixed exit's bar close; '' none), `close_gap` (harness
  reading 15), `atr14` and `risk14` (2 x ATR(14) at the decision bar: R14's unit, 4.4);
- per leg of a multi-leg plan (`MANIFEST.json`'s `legs`): `leg<q>_<field>` columns with that leg's own target.

`decisions_bars.csv.gz`, one line per bar that holds anything of the following (the bars not listed hold nothing):
`vid`, `bar`, `close_time`, `exec_time` (the open where a decision of that bar executes); `buy`, `sell` (the
script's events, before filter and side); `exit_long`, `exit_short` (an open long / short exits at `exec_time`; they
act only from the bar after the entry's decision bar); `tighten_long`, `tighten_short` (a stop level decided at the
close, from the bar after the entry's decision bar; applied at `exec_time` when it lies below the bid for a long /
above the ask for a short, else that open is a market exit; a looser level changes nothing) and `tighten_be` (the
tighter of that level and the fill); `wrong_side_long`, `wrong_side_short` (XAT: the bar's level was not used);
`dropped` (a filter-allowed event dropped before the harness: no_atr, no_stop, no_plan).

The execution rules are PREREG 4.1-4.5, study 2's harness docstring (`tradeiq2_market.py`) and its harness readings
1-15 (study 2's DEVIATIONS.md): one position at a time (an entry whose fill comes before the previous exit is busy;
after an exit at an M1 open a new position may fill at that open), stops checked on every M1 bar (a gap through a stop
fills at the open, else at the level, and every stop fill pays one more spread), targets touched by the bid high (a
long) or the ask low (a short), the stop winning a bar that touches both, the window starting flat with the candidates
that close after its start and fill before its end, and a position still open at the window's end closed at its last
M1 close. Each cost copy multiplies every M1 spread (4.3).

## What to compare

`trades.csv.gz` (every trade of `trades_d.csv.gz`, `trades_v.csv.gz` and `trades_dv.csv.gz` of these rows, all three
costs), `scores.csv` (their `results_run.csv` lines of `d`, `v` and `dv`), `quarters.csv` and `weekly.csv.gz` (their
lines of `quarters_run.csv` and `weekly_run.csv.gz` on `d`, `v` and `dv`): run's own lines, byte for byte.
`MANIFEST.json` lists the rows, their tokens and params, the windows, the costs, each market's contract and data
identity, the code's blob ids and versions, and the sha256 of every file here.
"""


def _iso(t) -> str:
    return str(S.utc(int(t)))


def _exec_times(mk, bars, idx: np.ndarray) -> List[str]:
    ex_ = np.asarray(bars.ex, np.int64)[idx]
    return [_iso(mk.t[j]) if 0 <= j < len(mk.t) else "" for j in ex_]


def _per_bar(x, n: int, kind: str, name: str) -> Optional[np.ndarray]:
    """The Exec's per-bar array ``name`` as bools (``kind`` 'b') or floats; refused, without its shape or the bar count
    (a count from the data start, 3.4), when it is not one value per bar."""
    if x is None:
        return None
    a = np.asarray(x)
    if a.shape != (n,):
        raise SelectError(f"the Exec's {name} is not one value per bar of its timeframe")
    return a.astype(bool) if kind == "b" else a.astype(np.float64)


# the Exec's per-bar arrays the decisions export (decisions_bars.csv.gz's columns), each with its kind
PER_BAR = (("buy", "b"), ("sell", "b"), ("exit_long", "b"), ("exit_short", "b"), ("tighten_long", "f"),
           ("tighten_short", "f"), ("tighten_be", "b"), ("wrong_side_long", "b"), ("wrong_side_short", "b"))


def _legs_info(ex, keep: np.ndarray) -> Tuple[List[dict], Dict[str, np.ndarray]]:
    """The Exec's legs for the manifest, and the per-entry columns of the legs' own targets."""
    legs = tuple(ex.legs)
    if len(legs) == 1 and not legs[0].own_target and legs[0].be_r is None:
        return [{"weight": float(legs[0].weight), "own_target": False}], {}
    info, cols = [], {}
    for q, g in enumerate(legs):
        d = {"weight": float(g.weight), "own_target": bool(g.own_target), "no_target": bool(g.no_target)}
        for a in ("target_level", "target_dist", "target_r", "be_r"):
            x = getattr(g, a)
            if x is None:
                d[a] = None
            elif np.ndim(x) == 0:
                d[a] = float(x)
            else:
                cols[f"leg{q}_{a}"] = np.asarray(x, np.float64)[keep]
                d[a] = f"column leg{q}_{a}"
        info.append(d)
    return info, cols


def decisions_of(vid: str, ex, mk, bars, start_s: int) -> Tuple[pd.DataFrame, pd.DataFrame, List[dict]]:
    """
    One would-be champion's decisions (a ``tradeiq3_rules_common.SignalExec`` on ``bars``, the market ``mk``) as two
    tables of the bars that close after ``start_s`` (``ENTRY_COLUMNS``, ``BAR_COLUMNS``) and its legs. Refuses an Exec
    that is not an EVENTS Exec of market entries (the only kind ``signal_exec`` makes).
    """
    if not isinstance(ex, C.SignalExec):
        raise SelectError(f"{vid}: its Exec is a {type(ex).__name__}, not a tradeiq3_rules_common.SignalExec")
    if ex.kind != "events" or ex.entries is None or ex.orders is not None or ex.on_fill is not None \
            or ex.fill_long is not None or ex.fill_short is not None:
        raise SelectError(f"{vid}: only an EVENTS Exec of market entries is exported (signal_exec's)")
    n = len(bars)
    tc = np.asarray(bars.tc, np.int64)
    after = tc > int(start_s)
    E = ex.entries
    keep = after[np.asarray(E.bar, np.int64)] if len(E) else np.zeros(0, bool)
    eb = np.asarray(E.bar, np.int64)[keep]
    atr = np.asarray(ex.atr14, np.float64)
    xb = np.asarray(E.exit_bar, np.int64)[keep]
    ent = pd.DataFrame({
        "vid": vid, "n": np.arange(len(eb), dtype=np.int64), "bar": eb, "close_time": [_iso(t) for t in tc[eb]],
        "exec_time": _exec_times(mk, bars, eb), "side": np.asarray(E.side, np.int64)[keep],
        **{k: np.asarray(getattr(E, k), np.float64)[keep] for k in ("stop_dist", "stop_level", "target_level",
                                                                    "target_dist", "target_r", "be_r", "risk")},
        "tag": np.asarray(E.tag, np.int64)[keep],
        "exit_bar_close": [_iso(tc[b]) if b >= 0 else "" for b in xb],
        "close_gap": np.asarray(E.close_gap, bool)[keep], "atr14": atr[eb], "risk14": C.R14_MULT * atr[eb]},
        columns=list(ENTRY_COLUMNS))
    legs, cols = _legs_info(ex, keep)
    for k, v in cols.items():
        ent[k] = v
    arr = {k: _per_bar(getattr(ex, k), n, kind, k) for k, kind in PER_BAR}
    dropped = np.full(n, "", dtype=object)
    for why, bb in (ex.dropped or {}).items():
        dropped[np.asarray(bb, np.int64)] = str(why)
    any_ = np.zeros(n, bool)
    for k, a in arr.items():
        if a is None:
            continue
        any_ |= np.isfinite(a) if a.dtype == np.float64 else a
    any_ |= dropped != ""
    idx = np.flatnonzero(after & any_)
    full = {k: (np.zeros(n, bool) if a is None and k not in ("tighten_long", "tighten_short") else
                (np.full(n, np.nan) if a is None else a)) for k, a in arr.items()}
    bar = pd.DataFrame({"vid": vid, "bar": idx.astype(np.int64), "close_time": [_iso(t) for t in tc[idx]],
                        "exec_time": _exec_times(mk, bars, idx), **{k: full[k][idx] for k in arr},
                        "dropped": dropped[idx]}, columns=list(BAR_COLUMNS))
    return ent, bar, legs


def _lines_of(src: Path, vids: set, windows: set) -> Tuple[str, List[str]]:
    """The header and the lines of a CSV of run's (its first column the row id, one of its columns 'window') whose
    row is in ``vids`` and window in ``windows``: the lines as they are, byte for byte."""
    opener = (lambda p: gzip.open(p, "rt", encoding="utf-8", newline="")) if src.suffix == ".gz" else \
        (lambda p: open(p, "r", encoding="utf-8", newline=""))
    with opener(src) as fh:
        header = fh.readline()
        iw = next(csv.reader([header])).index("window")
        out = []
        for line in fh:
            if line.split(",", 1)[0] not in vids:
                continue
            if next(csv.reader([line]))[iw] in windows:
                out.append(line)
    return header, out


def _write_lines(path: Path, header: str, lines: Sequence[str]) -> None:
    body = (header + "".join(lines)).encode("utf-8")
    if str(path).endswith(".gz"):
        def w(p: Path) -> None:
            with open(p, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
                gz.write(body)
        D2._atomic(path, w)
    else:
        D2._atomic(path, lambda p: p.write_bytes(body))


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _identity_cols() -> List[str]:
    return [c for c in D.IDENTITY_COLS if c != "holes_sha1"]      # what a market served (the holes are DATA.md's)


# the data identity MANIFEST.json records (and freeze compares): what identifies the data served, without the first M1
# bar or the M1 count, which describe bars outside dv (3.4; run_info.csv and FINALISTS.md record them, 7.5 item 3)
MANIFEST_DATA_COLS = ("last_m1", "served_until", "data_sha1", "binance_sha1", "klines_last_day", "klines_sha1")


def rederivation_inputs(study_dir: Path, sel: Selection, modules: Mapping[str, object], info: pd.DataFrame,
                        snap: D.CodeSnapshot, loader=None, log=print) -> Dict[str, object]:
    """
    PREREG 7.5 item 1's inputs in ``study_dir/rederivation``: per symbol with a would-be champion, its market loaded as
    ``run`` loaded it (``loader(symbol, '2026-11-13')``, by default ``tradeiq3_market.load3``; its data identity must
    be run_info.csv's), each would-be champion's Exec (``module.build``) flattened (``decisions_of``), and their trades,
    scores, quarters and weeks on d, v and dv copied from run's files; MANIFEST.json and README.md. Returns the
    manifest. On the store's markets (no loader given) an exception while a market is loaded or identified, or a
    would-be champion's Exec is built or flattened, is withheld (``tradeiq3.withheld``: what, its type and its code
    sites).
    """
    study_dir = Path(study_dir)
    out_dir = study_dir / RD_DIR
    roles = sel.roles
    vm = sel.vmap
    loader_fn = loader or D._load_default
    real = loader is None
    ents, bars_, champs, markets = [], [], [], {}
    for s in SYMBOLS:
        mine = [(role, vid) for role, vid in roles if vm[vid][1].symbol == s]
        if not mine:
            continue
        with D.withheld(real, f"select {s}: the market loaded again"):
            mk = loader_fn(s, D.RUN_END)
        if not isinstance(mk, S.TMarket3) or mk.symbol != s:
            raise TypeError(f"the loader gave {mk!r} for {s} (a tradeiq3_market.TMarket3 is needed)")
        with D.withheld(real, f"select {s}: the market's identity"):
            ident = D.data_identity(mk, real=real)
            klines = [list(x) for x in S.kline_files3(mk)] if s == BTC and getattr(mk, "klines", None) else []
        moved = [c for c in _identity_cols() if _info_of(info, s, c) != str(ident.get(c, ""))]
        if moved:
            raise SelectError(f"{s}: {', '.join(moved)} differ from run_info.csv: the data served now are not the "
                              "data run was computed on; run `run` again (PREREG 7.5 item 3)")
        ctx = S.Context3(mk)
        spec = S.CONTRACTS[s]
        markets[s] = {"contract_size": float(spec.contract_size), "digits": int(spec.digits), "k": float(mk.k),
                      "tick": float(mk.tick), "data": {c: str(ident.get(c, "")) for c in MANIFEST_DATA_COLS},
                      "klines": klines,
                      "windows": {w: list(S.window_span3(w, s)) for w in SELECTION_WINDOWS}}
        for role, vid in mine:
            key, v = vm[vid]
            with D.withheld(real, f"{vid} (its decisions for the re-derivation)"):
                ex = modules[key].build(v, ctx)
                e, b, legs = decisions_of(vid, ex, mk, ctx.bars(v.tf), S.s_of(EXPORT_FROM))
            ents.append(e)
            bars_.append(b)
            p = dict(v.params)
            champs.append({"role": role, "vid": vid, "module": key, "symbol": s, "tf": v.tf, "family": v.family,
                           "group": v.script, "side": p["side"], "filter": p["filter"], "exit": p["exit"],
                           "stop": p["stop"], "params": json.loads(json.dumps(p, sort_keys=True, default=str)),
                           "legs": legs, "entries": int(len(e)), "bars": int(len(b))})
        ctx.cache.clear()
        del ctx, mk
        gc.collect()
    vids = {vid for _r, vid in roles}
    paths = {k: out_dir / f for k, f in RD_FILES.items()}
    entry_cols = list(ENTRY_COLUMNS) + sorted({c for e in ents for c in e.columns} - set(ENTRY_COLUMNS))
    D.write_csv(pd.concat(ents, ignore_index=True).reindex(columns=entry_cols) if ents else
                pd.DataFrame(columns=entry_cols), paths["entries"])
    D.write_csv(pd.concat(bars_, ignore_index=True) if bars_ else pd.DataFrame(columns=list(BAR_COLUMNS)),
                paths["bars"])
    header, lines = None, []
    for w in SELECTION_WINDOWS:
        f = study_dir / D.trades_file(w)
        if not f.exists():
            raise SelectError(f"{f}: run `run` first")
        h, ls = _lines_of(f, vids, {w})
        header = header or h
        if h != header:
            raise SelectError(f"{f}: its columns are not the other trades files'")
        lines += ls
    _write_lines(paths["trades"], header or ",".join(D.TRADE_COLS) + "\n", lines)
    for key, src in (("scores", D.RESULTS_FILE), ("quarters", D.QUARTERS_FILE), ("weekly", D.WEEKLY_FILE)):
        h, ls = _lines_of(study_dir / src, vids, set(SELECTION_WINDOWS))
        _write_lines(paths[key], h, ls)
    D.write_text(README, paths["readme"])
    manifest = {
        "what": "PREREG 7.5 item 1: the inputs of the independent re-derivation (README.md)",
        "written_utc": str(pd.Timestamp.now(tz="UTC").floor("s")),
        "champions": champs, "roles": [list(x) for x in roles], "costs": list(D.COSTS),
        "windows": list(SELECTION_WINDOWS), "export_from": EXPORT_FROM, "markets": markets,
        "code": {"blobs": dict(snap.blobs), "result_keys": list(snap.result_keys()), "env": dict(snap.env)},
        "files": {RD_FILES[k]: _sha256(paths[k]) for k in RD_FILES if k != "manifest"},
        "columns": {"entries": entry_cols, "bars": list(BAR_COLUMNS)},
    }
    D.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n", paths["manifest"])
    log(f"  the re-derivation's inputs: {len(champs)} would-be champions' decisions, trades and scores on d, v, dv "
        f"-> {out_dir}")
    return manifest


def read_manifest(study_dir: Path) -> dict:
    p = Path(study_dir) / RD_DIR / RD_FILES["manifest"]
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise FreezeError(f"{p}: the re-derivation's inputs do not exist (or do not read): run `select` (without "
                          f"--no-decisions) first; PREREG 7.5 item 1 comes before the freeze") from e


def manifest_problems(study_dir: Path, manifest: dict, roles: Sequence[Tuple[str, str]], snap: D.CodeSnapshot,
                      info: pd.DataFrame) -> List[str]:
    """Where the re-derivation's inputs are not those of this selection, code and data: none, an empty list."""
    out = []
    if [tuple(x) for x in manifest.get("roles", [])] != [tuple(x) for x in roles]:
        out.append("its would-be champions are not the selection's")
    code = manifest.get("code", {})
    want = {k: snap.blobs.get(k) for k in snap.result_keys()}
    got = {k: code.get("blobs", {}).get(k) for k in snap.result_keys()}
    if got != want or code.get("env") != dict(snap.env):
        out.append("its code or versions are not the code and versions now")
    for s, m in manifest.get("markets", {}).items():
        if any(_info_of(info, s, c) != str(m.get("data", {}).get(c, "")) for c in MANIFEST_DATA_COLS):
            out.append(f"its {s} data identity is not run_info.csv's")
    for name, sha in manifest.get("files", {}).items():
        p = Path(study_dir) / RD_DIR / name
        if not p.exists() or _sha256(p) != sha:
            out.append(f"{RD_DIR}/{name} is not the file the manifest records")
    return out


# ───────────────────────────── 7.5 items 3 and 4: FINALISTS.md ─────────────────────────────

ALLOW_LINE = re.compile(r"^\s{4}(store|tradeiq_market|tradeiq2_market|external|balke)\.([A-Za-z_][A-Za-z_0-9]*)\s")
ALLOW_FILES = {"store": "backtesting/data/store.py", "tradeiq_market": "backtesting/research/tradeiq_market.py",
               "tradeiq2_market": "backtesting/research/tradeiq2_market.py",
               "external": "backtesting/research/external.py", "balke": "backtesting/research/balke.py"}


def shim_allow_list() -> List[Tuple[str, str]]:
    """The shim's allow-list (PREREG 3.3, 4.1): the ``module.name`` lines of its docstring's section THE ALLOW-LIST,
    each with the file it lives in."""
    lines = (S.__doc__ or "").splitlines()
    i = next((k for k, s in enumerate(lines) if "THE ALLOW-LIST" in s), None)
    if i is None:
        raise SelectError("tradeiq3_market's docstring has no section THE ALLOW-LIST (PREREG 4.1)")
    out, started = [], False
    for s in lines[i + 1:]:
        m = ALLOW_LINE.match(s)
        if m:
            out.append((f"{m.group(1)}.{m.group(2)}", ALLOW_FILES[m.group(1)]))
            started = True
        elif started and s.strip():
            break
    if not out:
        raise SelectError("tradeiq3_market's allow-list is empty")
    return out


DATA_ID_COLS = tuple(D.IDENTITY_COLS) + ("store_first_tick", "store_last_tick")
PROVENANCE = ("the grid was checked against PREREG 6's count table (tradeiq3.COUNT_TABLE), the markets were the "
              "store's (tradeiq3_market.load3, to 2026-11-13) and the holes DATA.md's (holes.csv)")


def _input_files(study_dir: Path) -> List[str]:
    """The selection's inputs whose sha256 FINALISTS.md records (those that exist): run's files, DATA.md part 1 and 2's
    the selection reads, select's, the re-derivation's, the look-ahead checks."""
    names = ([D.GRID_FILE, D.RESULTS_FILE] + [D.trades_file(w) for w in D.RUN_WINDOWS]
             + [D.QUARTERS_FILE, D.WEEKLY_FILE, D.BH_FILE, D.INFO_FILE, D.HOLES_FILE, DATA.FILES["runs"],
                DATA.FILES["rows"], DATA.FILES["status"], QUAL_FILE, CHAMPS_FILE, CANDIDATES_MD,
                f"{RD_DIR}/{RD_FILES['manifest']}", REDERIVATION_MD, CHECKS_FILE])
    return [n for n in names if (Path(study_dir) / n).exists()]


def _none(x) -> str:
    s = str(x)
    return "(none)" if s == "" or s == "nan" else s


def finalists_md(sel: Selection, info: pd.DataFrame, modules: Mapping[str, object], blobs: Mapping[str, str],
                 info_blobs: Mapping[str, str], env: Mapping[str, str], inputs: Mapping[str, str],
                 allow: Sequence[Tuple[str, str, str]], klines: Sequence[Tuple[str, str]], frozen: bool,
                 checks: Sequence[str] = (), provenance: str = PROVENANCE) -> str:
    """FINALISTS.md (``frozen``) or FINALISTS.draft.md: every champion and finalist (and the VST information champion)
    with its exact rule in words and its id, their d, v and dv numbers, the selection's inputs, the versions, the
    code's blob ids, the shim's allow-list with the blobs of its files and the data identity, each block in the
    grammar ``parse_frozen`` reads (PREREG 7.5 items 3 and 4)."""
    roles = sel.roles
    q = sel.qual.set_index("vid")
    idx = sel.res.set_index(["vid", "window"])
    vm = sel.vmap
    now = pd.Timestamp.now(tz="UTC").strftime("%d %b %Y %H:%M")
    title = "# TradeIQ video 3 (the Supertrend family): the champions and finalists"
    out = [title + (" (frozen)" if frozen else " (DRAFT, not frozen)"), ""]
    if frozen:
        out += [f"Written by `python -B -m backtesting.research.tradeiq3 freeze` on {now} UTC, once (7.5 item 4). "
                "Until this file and its sha256 (`FINALISTS.md.sha256`) exist together with round 2's, the guard of "
                "`tradeiq3_market.py` scores no window outside [2021-01-01, 2026-11-13) and loads nothing at or after "
                "2026-11-13 (3.3, 3.6), so no result of a sealed window existed when the rows below were chosen. "
                "`freeze` refuses to write it again, and `run` and `select` refuse from now on.", ""]
    else:
        out += [f"Written by `python -B -m backtesting.research.tradeiq3 select` on {now} UTC: **a draft**. It is what "
                "`freeze` would write now from the same files, before its checks (7.5 items 1-3); it is not "
                "`FINALISTS.md`, and nothing is frozen.", ""]
    out += ["The rule (PREREG 7.2-7.4). A row qualifies when all six hold, each on one continuous run of the named "
            "window: " + "; ".join(f"({i}) {t}" for i, t in enumerate(RULE_TEXT, 1)) + ". Selectable rows (eligible, "
            "not VST information, examinable on every window their symbol must pass: gold e1 and e2, BTC e1) are "
            "ranked by P/DD over dv at x1.0, ties to P/DD over d, then to the id by code point, a missing P/DD last. "
            "A family's champion is its selectable qualifier first in that order; the VST information champion is "
            "chosen the same way among the examinable VST information rows that qualify (examined with the "
            "champions, never a finalist); the finalists are the champions in rank order, at most one per signal "
            f"script, {N_FINALISTS} per symbol. A row whose dv trades at x1.0 repeat those of a row of its module "
            "table listed earlier (the main rule first) is a duplicate, not ranked (DEVIATIONS.md). They were "
            f"computed from `{D.RESULTS_FILE}`, `{D.trades_file('dv')}` and DATA.md's `{DATA.FILES['status']}` by this "
            f"command and are those of `{QUAL_FILE}` and `{CANDIDATES_MD}`.", "",
            "## The champions and the finalists", "",
            "The exam reads its rows from this block, one per line: the role (`finalist`, `champion`, "
            "`vst-information-champion`), then the id.", "", "```text"]
    out += [f"{role} {vid}" for role, vid in roles] + ["```", ""]
    for s in SYMBOLS:
        rs = [(role, vid) for role, vid in roles if vm[vid][1].symbol == s]
        qs = sel.qual[sel.qual.symbol == s]
        n_f = sum(1 for r, _ in rs if r == ROLE_FINALIST)
        n_c = sum(1 for r, _ in rs if r != ROLE_VST)
        out += [f"### {NAME[s]}: {n_c} champion{'s' if n_c != 1 else ''}, {n_f} finalist{'s' if n_f != 1 else ''}, "
                f"{'a' if any(r == ROLE_VST for r, _ in rs) else 'no'} VST information champion "
                f"({int(qs.qualifies.sum())} qualifiers, {int(qs.ranked.sum())} ranked)", ""]
        if not rs:
            out += ["**No row qualifies for a role: there is no champion and no finalist on this symbol, and the "
                    "answer is \"none\".**", ""]
            continue
        rows = []
        for role, vid in rs:
            key, v = vm[vid]
            p = v.params
            r = q.loc[vid]
            rows.append([_int(r.champion_rank) if role != ROLE_VST else "-",
                         _int(r["rank"]) if role != ROLE_VST else f"VST {_int(r.vst_rank)}", role, v.family, v.script,
                         _code(vid), v.tf, p["side"], p["filter"], p["exit"], p["stop"]])
        out += [_md(["#", "Rank", "Role", "Family", "Signal script", "Row", "TF", "Side", "Filter", "Exit", "Stop"],
                    rows), "", "The rows in words:", ""]
        for j, (role, vid) in enumerate(rs, 1):
            key, v = vm[vid]
            mf = D.module_file(modules[key]) if key in modules else f"tradeiq3_rules_{key}.py"
            b = blobs.get("blob " + Path(mf).name, info_blobs.get("blob " + Path(mf).name, "-"))
            out.append(f"{j}. `{vid}` ({role}; family {v.family}, signal script {v.script}, "
                       f"{TF_WORDS.get(v.tf, v.tf)}): {rule_words(modules, key, v)}. Code: {Path(mf).name} {b} with "
                       "the files below.")
        out.append("")
        rows = []
        for j, (role, vid) in enumerate(rs, 1):
            d, va, dv = (idx.loc[(vid, w)] for w in SELECTION_WINDOWS)
            rows.append([j, _code(vid), _usd(d.net), _usd(d.net_x15), _int(d.trades), _usd(d.max_dd),
                         _num(d.profit_dd), f"{_int(d.pos_q)}/{_int(d.n_q)}", _usd(va.net), _int(va.trades),
                         _usd(dv.net), _usd(dv.net_x2), _int(dv.trades), _usd(dv.net_ex5), _num(dv.r_ex5, 1),
                         _usd(dv.max_dd), _num(dv.profit_dd, 4), _num(dv.r_per_trade, 3), _num(dv.r_per_year, 2)])
        out += ["`d`, `v` and `dv` (per 0.01 lot after costs; x1.0 unless named):", "",
                _md(["#", "Row", "d net", "d x1.5", "d trades", "d max DD", "d P/DD", "d positive quarters", "v net",
                     "v trades", "dv net", "dv x2.0", "dv trades", "dv net ex5", "dv R ex5", "dv max DD",
                     "dv P/DD (the ranking)", "dv R / trade", "dv R / year"], rows), ""]
    out += ["## The checks before the freeze (7.5 items 1-3)", "",
            f"Provenance: {D2.one_line(provenance)}.", ""]
    out += ([f"- {D2.one_line(c)}" for c in checks] if checks else
            ["- none yet (a draft): the re-derivation, the look-ahead checks and the code and data identity are "
             "`freeze`'s"]) + [""]
    out += ["## The selection's inputs", "",
            "The sha256 of the files the rows were chosen from (later stages refuse files that differ):", "",
            "```text"] + [f"sha256 {k} {v}" for k, v in inputs.items()] + ["```", ""]
    out += ["## The environment (study 2's D13)", "", "```text"]
    out += [f"env {k[4:]} {v}" for k, v in env.items()] + ["```", ""]
    out += ["## The code (git blob ids, `git hash-object`)", "",
            "`blob` lines: every file a result depends on (7.5 item 3: the harness, the shim, the filters, every port, "
            "the study 2 ports used, every rule module, studies 1 and 2's helpers); `info-blob` lines: the drivers, "
            "recorded, not required.", "", "```text"]
    out += [f"{k} {v}" for k, v in blobs.items()] + [f"info-{k} {v}" for k, v in info_blobs.items()] + ["```", ""]
    out += ["## The shim's allow-list (3.3, 4.1): the private helpers and loaders of studies 1 and 2 it calls", "",
            "```text"] + [f"allow {a} {Path(f).name} {b}" for a, f, b in allow] + ["```", ""]
    out += ["## The data identity (7.5 item 3: the store spans and the Binance files' sha256; `run_info.csv`'s)", "",
            "```text"]
    for s in _symbols_in(info, D.GRID_SYMBOLS):
        out += [f"data {s} {c} {_none(_info_of(info, s, c))}" for c in DATA_ID_COLS]
    out += [f"kline {n} {sha}" for n, sha in klines] + ["```", ""]
    if not frozen and not klines and BTC in _symbols_in(info, D.GRID_SYMBOLS):
        out += ["This draft holds no `kline` line: `freeze` writes BTC's Binance 1h kline files with their sha256 (7.5 "
                "item 3), from the BTC market its data check loads again.", ""]
    return "\n".join(out)


@dataclass
class Frozen:
    """What FINALISTS.md's ```text blocks hold (``finalists_md``'s grammar)."""
    roles: List[Tuple[str, str]] = field(default_factory=list)
    blobs: Dict[str, str] = field(default_factory=dict)
    info_blobs: Dict[str, str] = field(default_factory=dict)
    inputs: Dict[str, str] = field(default_factory=dict)
    env: Dict[str, str] = field(default_factory=dict)
    allow: Dict[str, Tuple[str, str]] = field(default_factory=dict)
    data: Dict[Tuple[str, str], str] = field(default_factory=dict)
    klines: Dict[str, str] = field(default_factory=dict)


def parse_frozen(text: str, name: str = FINALISTS_MD) -> Frozen:
    """FINALISTS.md's ```text blocks: role, sha256, env, blob, info-blob, allow, data and kline lines (the module
    docstring's grammar); any other line in such a block is an error."""
    fz, inside = Frozen(), False
    for line in text.splitlines():
        if line.startswith("```"):
            inside = line.strip() == "```text"
            continue
        s = line.strip()
        if not inside or not s:
            continue
        head = s.split(maxsplit=1)[0]
        parts = s.split()
        if head in ROLES and len(parts) == 2:
            fz.roles.append((parts[0], parts[1]))
        elif head == "sha256" and len(parts) == 3:
            fz.inputs[parts[1]] = parts[2]
        elif head == "env" and len(parts) == 3:
            fz.env["env " + parts[1]] = parts[2]
        elif head == "blob" and len(parts) == 3:
            fz.blobs["blob " + parts[1]] = parts[2]
        elif head == "info-blob" and len(parts) == 3:
            fz.info_blobs["blob " + parts[1]] = parts[2]
        elif head == "allow" and len(parts) == 4:
            fz.allow[parts[1]] = (parts[2], parts[3])
        elif head == "data" and len(s.split(maxsplit=3)) == 4:
            _h, sym, col, val = s.split(maxsplit=3)
            fz.data[(sym, col)] = "" if val == "(none)" else val
        elif head == "kline" and len(s.split(maxsplit=2)) == 3:
            _h, n, sha = s.split(maxsplit=2)
            fz.klines[n] = sha
        else:
            raise ValueError(f"{name}: unreadable line in a text block: {s!r}")
    return fz


def read_frozen(study_dir: Path, name: str = FINALISTS_MD) -> Frozen:
    return parse_frozen((Path(study_dir) / name).read_text(encoding="utf-8"), name)


def _blob_parts(snap: D.CodeSnapshot) -> Tuple[Dict[str, str], Dict[str, str]]:
    """(the result files' blobs, the drivers' blobs): FINALISTS.md's blob and info-blob lines."""
    blobs = {k: snap.blobs[k] for k in snap.result_keys()}
    drivers = [f for f in DRIVER_FILES if (REPO_ROOT / f).exists()]
    info = {k: v for k, v in D2.blobs_of(drivers).items() if k not in blobs}
    return blobs, info


def _allow_rows(snap: D.CodeSnapshot) -> List[Tuple[str, str, str]]:
    have = dict(snap.blobs)
    out = []
    for name, f in shim_allow_list():
        k = "blob " + Path(f).name
        b = have.get(k) or D2.blobs_of([f])[k]
        out.append((name, f, b))
    return out


def _git_blobs_agree(blobs: Mapping[str, str], files: Sequence[str]) -> Optional[bool]:
    """``git hash-object`` (read-only) of the code files inside the repository against ``blobs``; None without git."""
    root = REPO_ROOT.resolve()
    inside = []
    for f in files:
        p = (Path(f) if Path(f).is_absolute() else REPO_ROOT / f).resolve()
        try:
            p.relative_to(root)
        except ValueError:
            continue
        if p.exists():
            inside.append(p)
    if not inside:
        return None
    try:
        got = subprocess.run(["git", "hash-object", "--", *map(str, inside)], cwd=REPO_ROOT, capture_output=True,
                             text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        return None
    if len(got) != len(inside):
        return None
    return all(blobs.get("blob " + p.name, h) == h for p, h in zip(inside, got))


def _klines_of(manifest: Optional[dict]) -> List[Tuple[str, str]]:
    if not manifest:
        return []
    return [(str(n), str(sha)) for n, sha in manifest.get("markets", {}).get(BTC, {}).get("klines", [])]


def kline_problems(info: pd.DataFrame, manifest: Optional[dict], klines: Sequence[Tuple[str, str]], real: bool
                   ) -> List[str]:
    """
    7.5 item 3's Binance files, FINALISTS.md's kline lines: ``klines``, the shim's ``kline_files3`` of the BTC market
    ``tradeiq3.data_check`` loaded again, whether or not BTC has a would-be champion. Where they are not what run and
    select recorded (none: an empty list): on the store's markets (``real``) the list must not be empty; its sha1
    (``tradeiq3.kline_sha1``, binance_identity's hash) must be run_info.csv's binance_sha1 where run recorded one; and
    the re-derivation's manifest, when it lists BTC's files (BTC has a would-be champion), must list the same.
    """
    out = []
    got = [(str(n), str(t)) for n, t in klines]
    if real and not got:
        out.append("the BTC market loaded again lists no Binance 1h kline file")
    rec = _info_of(info, BTC, "binance_sha1")
    if rec and D.kline_sha1(got) != rec:
        out.append("the sha1 of the BTC market's Binance 1h kline files is not run_info.csv's binance_sha1")
    man = _klines_of(manifest)
    if man and man != got:
        out.append(f"{RD_DIR}/{RD_FILES['manifest']} lists other BTC kline files than the BTC market loaded again")
    return out


# ───────────────────────────── the commands ─────────────────────────────

def _warn_stale(stale: Sequence[str], what: str, log=print) -> None:
    if stale:
        log(f"WARNING: {', '.join(stale)} differ from what wrote results_run.csv (run_info.csv): {what} describes the "
            "old results; run `run` again (freeze refuses until then)")


def select(study_dir: Optional[Path] = None, modules: Optional[Mapping[str, object]] = None, counts=None, loader=None,
           decisions: bool = True, log=print) -> Selection:
    """
    ``select``: PREREG 7.2-7.4 on run's files: qualification.csv, champions.csv, CANDIDATES.md, FINALISTS.draft.md and
    (``decisions``) the re-derivation's inputs of 7.5 item 1 (``rederivation_inputs``: it loads the markets of the
    symbols with a would-be champion, so it runs through the memory lock). Refuses once FINALISTS.md (or this study's
    ABANDONED.md) exists, and the test options (``counts``, ``loader``, other rule modules) on the study folder; warns,
    and says so in CANDIDATES.md, when the code or versions differ from run_info.csv (and then writes no decisions).
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    modules = D.find_modules() if modules is None else dict(modules)
    D._refuse_test_options(study_dir, "select", modules, counts, loader)
    S.selection_guard("select")
    D._refuse_frozen(study_dir, "select")
    sel = selection(study_dir, modules, counts)
    info = D.read_run_info(study_dir)
    snap = D.CodeSnapshot.take(modules)
    stale = D.stale_code(info, snap)
    _warn_stale(stale, "CANDIDATES.md", log)
    roles = sel.roles
    # the re-derivation's inputs first: when they cannot be written (other data), no selection file is written either
    manifest = rederivation_inputs(study_dir, sel, modules, info, snap, loader, log) if decisions and not stale \
        else None
    D.write_csv(sel.qual, study_dir / QUAL_FILE)
    D.write_csv(champions_table(sel.qual), study_dir / CHAMPS_FILE)
    if not decisions:
        note = ("**The re-derivation's inputs (7.5 item 1) were not written** (`select --no-decisions`): run `select` "
                "again before `freeze`, which refuses without them.")
    elif stale:
        note = ("**The re-derivation's inputs (7.5 item 1) were not written:** the code or versions now differ from "
                "what wrote the results.")
    else:
        note = (f"The re-derivation's inputs (7.5 item 1) are in `{RD_DIR}/`: the decisions of the {len(roles)} "
                "would-be champions and their trades and scores on `d`, `v` and `dv` at the three costs.")
    bh = D.read_buy_and_hold(study_dir) if (study_dir / D.BH_FILE).exists() else pd.DataFrame()
    D.write_text(candidates_md(sel, info, bh, D._missing_modules(modules), stale, note), study_dir / CANDIDATES_MD)
    blobs, info_blobs = _blob_parts(snap)
    inputs = {n: _sha256(study_dir / n) for n in _input_files(study_dir) if n != CHECKS_FILE}
    D.write_text(finalists_md(sel, info, modules, blobs, info_blobs, snap.env, inputs, _allow_rows(snap),
                              _klines_of(manifest), frozen=False), study_dir / DRAFT_MD)
    q = sel.qual
    log(f"select: {int(q.qualifies.sum())} qualifiers, {int(q.ranked.sum())} ranked, {int(q.champion.sum())} "
        f"champions, {int(q.finalist.sum())} would-be finalists, {int(q.vst_champion.sum())} VST information "
        f"champions, {int((q.duplicate_of != '').sum())} duplicates -> {study_dir / CANDIDATES_MD}, {QUAL_FILE}, "
        f"{CHAMPS_FILE}, {DRAFT_MD}")
    return sel


STORE_COLS = ("store_first_tick", "store_last_tick")


def store_span_changes(info: pd.DataFrame) -> List[str]:
    """7.5 item 3's store spans: the symbols whose first and last tick in the store's metadata now
    (``tradeiq3.store_spans``, no bar read) differ from run_info.csv's, by name only (a tick past 2026-11-13 is not
    printed, 3.4). Nothing to compare when run recorded no span (a test's loader). The metadata is the store's whatever
    the loader, so an exception reading it is withheld (``tradeiq3.withheld``: its type and code sites only)."""
    syms = _symbols_in(info, D.GRID_SYMBOLS) if len(info) else []
    rec = {s: tuple(_info_of(info, s, c) for c in STORE_COLS) for s in syms}
    if not any(any(v) for v in rec.values()):
        return []
    with D.withheld(True, "store_span_changes: the store's spans (its metadata)"):
        now = D.store_spans()
    return [f"{s}: the store's span differs from run_info.csv" for s, v in rec.items()
            if v != tuple(str(now.get(s, {}).get(c, "")) for c in STORE_COLS)]


def _rederivation_report_problems(study_dir: Path, roles: Sequence[Tuple[str, str]]) -> List[str]:
    p = Path(study_dir) / REDERIVATION_MD
    if not p.exists():
        return [f"{p} does not exist: the independent re-derivation (7.5 item 1) comes before the freeze"]
    text = p.read_text(encoding="utf-8")
    lack = [vid for _r, vid in roles if vid not in text]
    return [f"{REDERIVATION_MD} does not name {len(lack)} would-be champions, e.g. {lack[:3]} (7.5 item 1: every "
            "would-be champion is re-derived)"] if lack else []


def freeze(study_dir: Optional[Path] = None, modules: Optional[Mapping[str, object]] = None, counts=None,
           require_all: bool = True, loader=None, holes=None, log=print) -> Path:
    """
    PREREG 7.5: FINALISTS.md and, last, FINALISTS.md.sha256 ("<sha256>  FINALISTS.md", the format the guard reads),
    once. Refuses (``FreezeError`` unless named otherwise) when either file exists (FileExistsError); on the test
    options on the study folder; when this study's ABANDONED.md exists; when a rule module is missing
    (``require_all``); when grid.csv is not the modules' checked grid or results_run.csv is not complete; when
    qualification.csv or champions.csv is not the selection the files give now (run select first); when the code or
    versions differ from run_info.csv; when the
    re-derivation's inputs are missing or not this selection's, or REDERIVATION.md does not name every would-be
    champion (7.5 item 1); when the data served or the store's spans differ from run_info.csv (7.5 item 3; the
    store's spans only where run recorded them); when BTC's Binance 1h kline files, listed from the BTC market the data
    check loads again (FINALISTS.md's kline lines, with or without a BTC champion), are not those run_info.csv's
    binance_sha1 and the re-derivation's manifest record (``kline_problems``); when a would-be champion's d,
    cw-a, cw or cw-b row differs on a market cut at the window's end (7.5 item 2, freeze_checks.csv); when git
    hash-object disagrees with a blob id. The text is parsed back before anything is written; a failure after
    FINALISTS.md is written removes it (and the .sha256) again.
    """
    study_dir = Path(S.STUDY_DIR if study_dir is None else study_dir)
    modules = D.find_modules() if modules is None else dict(modules)
    D._refuse_test_options(study_dir, "freeze", modules, counts, loader, holes)
    if not require_all and D._is_real(study_dir):
        raise D.StudyFolderError(f"freeze on the study folder {study_dir} needs every rule module (a partial freeze "
                                 "is for tests on other folders only)")
    f, h = study_dir / FINALISTS_MD, study_dir / (FINALISTS_MD + ".sha256")
    if f.exists() or h.exists():
        raise FileExistsError(f"{f} exists: FINALISTS.md is written once and never again (PREREG 7.5)")
    S.selection_guard("freeze")
    if require_all and D._missing_modules(modules):
        raise D.GridError("freeze needs every rule module of PREREG 6; missing: "
                          + ", ".join(D._missing_modules(modules)))
    snap = D.CodeSnapshot.take(modules)
    sel = selection(study_dir, modules, counts)
    roles = sel.roles
    disk_p = study_dir / QUAL_FILE
    if not disk_p.exists() or not (study_dir / CANDIDATES_MD).exists() or not (study_dir / CHAMPS_FILE).exists():
        raise FreezeError(f"{study_dir}: {QUAL_FILE}, {CHAMPS_FILE} and {CANDIDATES_MD} are select's: run `select` "
                          "first (9.2 step 9)")
    a = D2._as_str_frame(sel.qual, KEY_COLUMNS)
    b = pd.read_csv(disk_p, dtype=str, keep_default_na=False).reindex(columns=list(KEY_COLUMNS)).fillna("")
    if a.shape != b.shape or not bool((a.values == b.values).all()):
        raise FreezeError(f"{QUAL_FILE} is not the selection run's files give now: run `select` first")
    cols = ["symbol", "family", "champion", "role", "champion_rank", "rank", "vst_rank"]
    a = D2._as_str_frame(champions_table(sel.qual), cols)
    b = pd.read_csv(study_dir / CHAMPS_FILE, dtype=str, keep_default_na=False).reindex(columns=cols).fillna("")
    if a.shape != b.shape or not bool((a.values == b.values).all()):
        raise FreezeError(f"{CHAMPS_FILE} is not the champions run's files give now: run `select` first")
    info = D.read_run_info(study_dir)
    stale = D.stale_code(info, snap)
    if stale:
        raise FreezeError(f"{', '.join(stale)} differ from what wrote results_run.csv (run_info.csv): run `run` and "
                          "`select` with this code and these versions first (7.5 item 3)")
    if "blob tradeiq3.py" in info.columns and set(info["blob tradeiq3.py"].astype(str)) != {
            str(snap.blobs.get("blob tradeiq3.py"))}:
        log("note: the driver (tradeiq3.py) differs from the one that wrote the results; its blob id is recorded")
    manifest = read_manifest(study_dir)
    bad = manifest_problems(study_dir, manifest, roles, snap, info) + _rederivation_report_problems(study_dir, roles)
    if bad:
        raise FreezeError("the independent re-derivation (7.5 item 1): " + "; ".join(bad) + ". Nothing is frozen")
    syms = [s for s in D.GRID_SYMBOLS if s in set(sel.grid.symbol)]
    kl: Dict[str, List[Tuple[str, str]]] = {}
    moved = store_span_changes(info) + D.data_check(study_dir, symbols=syms, loader=loader, holes=holes, log=log,
                                                    klines=kl)
    if moved:
        raise FreezeError("the data served now differ from those results_run.csv was computed on (run_info.csv): "
                          + "; ".join(moved) + ". Run `run` and `select` again (7.5 item 3); nothing is frozen")
    klines = [(str(n), str(t)) for n, t in kl.get(BTC, [])]          # FINALISTS.md's kline lines (7.5 item 3)
    bad = kline_problems(info, manifest, klines, loader is None) if BTC in syms else []
    if bad:
        raise FreezeError("the Binance files (7.5 item 3): " + "; ".join(bad) + ". Run `run` and `select` again; "
                          "nothing is frozen")
    vids = [vid for _r, vid in roles]
    chk = D.cut_check(study_dir, vids, modules, counts, loader=loader, holes=holes, log=log) if vids else \
        pd.DataFrame(columns=list(D.CUT_COLUMNS))
    checks = chk.assign(check="the row again on the market cut at the window's end equals results_run.csv's, every "
                              "column (7.5 item 2)")[["check"] + list(D.CUT_COLUMNS)]
    D.write_csv(checks, study_dir / CHECKS_FILE)
    void = sorted({str(v) for v, ok in zip(chk.vid, chk.result) if not _truthy(ok)})
    if void:
        raise FreezeError(f"look-ahead: {', '.join(void)} change on a market cut at a window's end ({CHECKS_FILE}): "
                          f"{VOID} (7.5 item 2). Nothing is frozen until it is explained and fixed in DEVIATIONS.md")
    blobs, info_blobs = _blob_parts(snap)
    git_ok = _git_blobs_agree({**blobs, **info_blobs}, D.all_code(modules) + list(DRIVER_FILES))
    if git_ok is False:
        raise FreezeError("git hash-object and the blob ids disagree on a code file")
    allow = _allow_rows(snap)
    inputs = {n: _sha256(study_dir / n) for n in _input_files(study_dir)}
    need = [D.GRID_FILE, D.RESULTS_FILE, D.INFO_FILE, DATA.FILES["rows"], DATA.FILES["status"], QUAL_FILE,
            CHAMPS_FILE, CANDIDATES_MD, f"{RD_DIR}/{RD_FILES['manifest']}", REDERIVATION_MD, CHECKS_FILE]
    lack = [n for n in need if n not in inputs]
    if lack:
        raise FreezeError(f"the selection's inputs {', '.join(lack)} do not exist")
    provenance = PROVENANCE if counts is None and loader is None and holes is None else (
        "TEST FREEZE: " + ", ".join(x for x in ("a test count table" if counts is not None else "",
                                                "a test market loader" if loader is not None else "",
                                                "test holes" if holes is not None else "") if x))
    done = [f"{int(chk.result.map(_truthy).sum())} of {len(chk)} rows of the {len(vids)} would-be champions are the "
            "same on markets cut at each window's end (d and cw-a at 2024-01-01, cw and cw-b at 2026-11-01; "
            f"{CHECKS_FILE})",
            f"the data served equal run_info.csv's ({len(syms)} markets)",
            "the code and the versions equal run_info.csv's" + ("; git hash-object agrees" if git_ok else ""),
            f"the re-derivation's inputs ({RD_DIR}/) are this selection's and {REDERIVATION_MD} names every would-be "
            "champion"]
    text = finalists_md(sel, info, modules, blobs, info_blobs, snap.env, inputs, allow, klines,
                        frozen=True, checks=done, provenance=provenance)
    # (the store's spans, the data served and BTC's kline files were compared above; FINALISTS.md records run_info.csv's
    # identity columns and the kline files of the BTC market the data check loaded again)
    want = (roles, blobs, info_blobs, inputs, dict(snap.env), {a: (Path(fl).name, bl) for a, fl, bl in allow},
            dict(klines))
    seen = lambda z: (z.roles, z.blobs, z.info_blobs, z.inputs, z.env, z.allow, z.klines)       # noqa: E731
    if seen(parse_frozen(text)) != want:
        raise FreezeError("FINALISTS.md's text does not parse back to the rows, the code, the inputs, the versions and "
                          "the allow-list (nothing written)")
    snap.check(" (during the freeze)")
    try:
        D.write_text(text, f)
        if seen(read_frozen(study_dir)) != want:
            raise FreezeError("FINALISTS.md does not read back as written")
        D.write_text(f"{_sha256(f)}  {FINALISTS_MD}\n", h)
        if study_dir.resolve() == Path(S.STUDY_DIR).resolve() and not S.frozen():
            raise FreezeError("the guard does not see FINALISTS.md as frozen")
    except BaseException:
        for x in (h, f):
            try:
                x.unlink()
            except FileNotFoundError:
                pass
        raise
    log(f"wrote {f} and {h.name} (sha256 {_sha256(f)}; {len(roles)} rows; git hash-object agrees: {git_ok})")
    return f


ERRORS = (D.GridError, D.StudyFolderError, D.DataOrderError, D.CodeChangedError, FileExistsError, M.HoldOutError,
          SelectError, FreezeError)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """``select`` and ``freeze`` (``tradeiq3.py`` hands them here with the command's name first)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog="python -B -m backtesting.research.tradeiq3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = {"select": sub.add_parser("select", help="PREREG 7.2-7.4: qualifiers, champions, finalists -> CANDIDATES.md; "
                                                 "7.5 item 1's inputs -> rederivation/"),
         "freeze": sub.add_parser("freeze", help="PREREG 7.5: the checks, then FINALISTS.md and its sha256, once")}
    for c in p.values():
        c.add_argument("--study-dir", type=Path, default=None, help="default backtest_results/tradeiq_supertrend")
        c.add_argument("--rules", default=None, help="a module (or .py) whose MODULES replaces the rule modules "
                                                     "(tests only)")
    p["select"].add_argument("--no-decisions", action="store_true",
                             help="leave out the re-derivation's inputs (loads no market; freeze refuses without them)")
    a = ap.parse_args(argv)
    if a.rules and (a.study_dir is None or D._is_real(a.study_dir)):
        print(f"StudyFolderError: --rules is for tests: give --study-dir, a folder other than {D.REAL_STUDY_DIR}",
              file=sys.stderr)
        return 2
    study_dir = Path(S.STUDY_DIR if a.study_dir is None else a.study_dir)
    try:
        modules, counts, loader, holes = D.load_rules(a.rules) if a.rules else (D.find_modules(), None, None, None)
        if a.cmd == "select":
            select(study_dir, modules, counts, loader=loader, decisions=not a.no_decisions)
        else:
            freeze(study_dir, modules, counts, require_all=a.rules is None, loader=loader, holes=holes)
    except ERRORS as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
