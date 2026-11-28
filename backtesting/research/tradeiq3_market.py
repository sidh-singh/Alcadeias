"""
TradeIQ video 3 (the Supertrend family, study 4): the harness shim. The markets, the windows, the guard and the guarded
entry points that every study 4 module loads and scores through.

    python -B -m backtesting.research.tradeiq3_market spans      # the store's span per symbol (PREREG 2.4, part 1)
    python -B -m backtesting.research.tradeiq3_market guard      # which freezes exist (PREREG 3.3)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` with ``DEVIATIONS.md``; the data are in ``DATA.md``.
The engine is study 2's ``tradeiq2_market.py`` (blob 985bdb9) with its docstring and the harness readings 1-15 of
study 2's ``DEVIATIONS.md`` (PREREG 4.1). It is imported and never edited, and so are study 1's ``tradeiq_market.py``,
``external.py``, ``store.py`` and ``balke.py``. No attribute of theirs is ever assigned here: that would edit their
guards in-process (PREREG 3.3). The guards of studies 1-3 are open now that they are frozen, so they protect nothing
here, and study 2's public load and score functions keep study 2's floors and windows (PREREG 4.1). So this module
builds guarded equivalents on the internals of studies 1 and 2. It changes no execution rule.

* THE STUDY 4 GUARD (PREREG 3.3, 3.6). ``both_frozen()`` is True only when this study's ``FINALISTS.md`` and round 2's
  (``backtest_results/bot_filters_trend/FINALISTS.md``) both exist, each with a ``.sha256`` that matches. Until then:
  nothing is scored on a window that is not inside [2021-01-01, 2026-11-13) (``score_guard``: a profit, a loss, a
  trade list, a score, an account or a buy-and-hold figure); nothing at or after 2026-11-13 00:00 UTC is loaded, M1
  bars or Binance klines (``load_guard``); no transfer market is loaded. Always, frozen or not: nothing is scored
  before the symbol's hard floor (``HARD_FLOOR``: gold 2016-04-01, BTC 2018-04-01, the FX pairs and silver
  2018-02-01, the indices 2020-09-01). Indicators read every loaded bar from the data start. Abandonment: when round
  2 is abandoned (its folder holds ``ABANDONED.md`` with a matching ``.sha256``, naming an entry that its
  ``DEVIATIONS.md`` holds; ``abandoned``), this study's guard needs only its own freeze. While this study's own
  ``ABANDONED.md`` exists, valid or not, nothing sealed opens to it and ``run`` and ``select`` refuse. Every
  violation raises ``SealedError`` (a subclass of study 2's and study 1's ``HoldOutError``). ``selection_guard``
  refuses ``run`` and ``select`` once this study's ``FINALISTS.md`` exists. The study folders ``STUDY_DIR`` and
  ``ROUND2_DIR`` are read at each call, so tests point them at temporary folders (as study 2's tests did). The
  repository's own store and kline folder open past 2026-11-13 only when the repository's own two folders are frozen
  too (``canonical_both_frozen``, worked out from this file's place), so a freeze in temporary folders opens a
  temporary store and nothing real (``load_guard(real=True)``, ``real_store``, ``real_klines``).
* THE MARKETS (PREREG 2). ``load3(symbol, end)``: the M1 bid bars of every symbol of 2.1 from its data start
  (``DATA_START``) to ``end`` (default: 2026-11-13 before both freezes, the data end after), as a ``TMarket3``: study
  2's ``TMarket2`` (so ``Context`` and the engine accept it) whose attributes come from ``CONTRACTS`` (the engine's
  config for gold and BTC; the repository's FX, silver and index specs for the others). Its bars are study 1's 1H,
  4H and 1D (UTC boundaries; a day with fewer than 360 M1 bars merged into the next), and study 2's 1W for the
  dashboard filter FS. Tick volume = the sum of the M1 tick counts; the spread is tick-weighted.
* BTC VOLUME (PREREG 2.3). ``load3`` loads BTC's Binance BTCUSDT 1h klines itself (``set_klines3``) with
  ``tradeiq_market.load_binance(end, start, last_day=...)``, where last_day is the day of the market's last M1 bar,
  or study 1's ``BINANCE_LAST_DAY`` (2026-11-26) when that is later (``kline_last_day``), and sets them on the market
  before any volume is read. A missing file of any day of the market's span raises (a missing file is not an
  outage); an hour without a kline inside a file has volume 0 (study 1's DEVIATIONS 5). ``Context3.volume`` refuses a
  BTC market whose klines were not set so.
* THE WINDOWS (PREREG 3.1). ``WINDOWS`` per symbol and ``window_span3(name, symbol)``.
* THE GUARDED ENTRY POINTS (PREREG 4.1): ``run_exec3``, ``metrics3`` / ``scores3``, ``account_curve3``,
  ``unit_curve3``, ``weekly_pnl3`` / ``quarter_pnl3``, ``buy_and_hold3``, ``run_variant3`` / ``window_span3`` and
  ``Context3``; the cost information of 4.3 (``x2_same``, ``fixed_x2_trades``, ``GROSS_COST``); the spread
  diagnostic of 2.4 (``spread_diagnostic3``); the Binance check of 2.3 (``binance_check3``); the klines' data identity
  of 7.5 (``kline_files3``: the files a market's klines came from, with their published sha256).
* THE DATA RULE'S RUNS (PREREG 3.7). ``window_quarters3``, ``kept_runs3`` (the runs a window leaves once DATA.md's
  deficient quarters are dropped), ``examinable_data3``, ``run_runs3``; ``scores_runs3`` (one window's scores from
  its runs: net and R summed, trades pooled, the drawdown on the runs' marks placed end to end, R per year over the
  runs' length) and ``buy_and_hold_runs3`` (buy-and-hold on the same runs).
* THE SCORE COLUMNS (PREREG 4.4, 4.6). Study 2's score columns, computed as study 2's ``scores`` computes them, plus
  R per year, R14 (P/L / (k x 2 x ATR(14) of the signal timeframe at the decision bar)), ``net_ex5`` and ``r_ex5``,
  the losing streak in exit order, ``early_losers``, ``events_per_year``, ``x2_same``, ``hole_trades``,
  ``flagged_trades``, ``tighten_exits`` and ``wrong_side_bars`` (``EXTRA_KEYS``).

THE ALLOW-LIST (PREREG 3.3, 4.1)
--------------------------------
The loaders, scorers, private helpers and data folders of studies 1 and 2, ``external``, ``store`` and ``balke`` that
this module uses, and nothing else of theirs that loads, executes or scores. No other study 4 module or test uses them
(``tests/test_tradeiq3_static.py`` scans every one; the one exception is the equivalence test of 4.1 in
``tests/test_tradeiq3_market.py``, which calls study 2's scorers on windows inside [2021-01-01, 2024-01-01) only).
``FINALISTS.md`` records this list with the blobs of the files they live in (PREREG 7.5):

    store.load_m1                       load3: the M1 bid bars from the data start
    store.DEFAULT_STORE_DIR             load3, data_start3, spans3: the repository's store (real_store)
    tradeiq_market.BINANCE_DIR          load3, set_klines3: the repository's kline folder (real_klines)
    tradeiq_market.load_binance         set_klines3: the 1h klines, with the last_day of PREREG 2.3
    tradeiq_market._binance_files       kline_files3: the kline files of a market's span (names and checksums only)
    tradeiq_market.binance_volume       binance_volume3: those klines' volume on 1H, 4H, 1D and 1W bars
    tradeiq_market._window_ix           run_exec3, buy_and_hold3, buy_and_hold_runs3: the window's M1 indices
    tradeiq_market._unit_marks          scores_runs3, buy_and_hold_runs3: one position at a time, runs end to end
    tradeiq_market.metrics              metrics3
    tradeiq_market.account_curve        account_curve3: one leg and one lane
    tradeiq_market._edges_days          account_curve3: the UTC midnights of the legs-and-lanes account
    tradeiq_market.unit_curve           unit_curve3, run_variant3
    tradeiq_market.weekly_pnl           weekly_pnl3, run_variant3, scores_runs3
    tradeiq_market.quarter_pnl          quarter_pnl3, run_variant3, scores_runs3
    tradeiq_market.buy_and_hold         buy_and_hold3
    tradeiq2_market._run_single         run_exec3: one STATE or EVENTS Exec
    tradeiq2_market._marks              run_exec3: the summed marks of lanes; scores_runs3: legs and lanes end to end
    tradeiq2_market._NoSinglePath       run_exec3: the path of a lanes run
    tradeiq2_market.Run2                run_exec3: a lanes run; Run3's base
    tradeiq2_market.COUNT_KEYS          run_exec3: a lanes run's counts
    tradeiq2_market.r_stats             metrics3, scores_runs3 (on the pooled trades)
    tradeiq2_market._flat_trades        account_curve3: legs and lanes
    balke._multi_kernel                 account_curve3: legs and lanes

How the plan is read where it is silent (logged in DEVIATIONS.md before any result)
------------------------------------------------------------------------------------
* The klines' last_day is the later of the market's last M1 bar's day and 2026-11-26. For a market that ends on or
  before 2026-11-26 this opens the files study 1 downloaded (monthly to 2026-10, daily in 2026-11), whatever its end,
  so a market cut at 2024-01-01 or 2026-11-01 (the look-ahead checks of 7.5) reads the same files as the full one. A
  later day is one a store refresh brings, with fresh klines (2.3).
* The data ends of USDJPYm and the five FX and silver transfer markets are 2026-11-16 00:00, the day after their
  stores' last tick (2026-11-15; ``survey/infra.md`` F7), an upper bound until ``DATA.md`` pins the minute (2.1). No
  window of the plan reads them past 2026-11-13. US30m's is the plan's 2026-11-13 21:54.
* A missing store month inside a market's span raises, like a missing kline file.
* Bars: 1H, 4H and 1D, and 1W for the dashboard filter FS (2.2); M5 and M15 are refused.
* R14's decision bar is the trade's ``bar`` (a market entry's decision bar; for a stop order, the bar of its fill).
* ``x2_same``: a position is (lane, decision bar, side, exit bar), the exit bar being the signal bar that holds the
  exit's M1 bar.
* ``fixed_x2_trades``: every buy fill (a long's entry, a short's exit of any kind) pays one more spread of its M1 bar,
  and every stop fill one more spread of slippage; sells at the bid and the trade list are unchanged.
* ``events_per_year``: the events at the bars decided inside the window (they close after its start and fill before
  its end, 4.1). ``wrong_side_bars``: the bars from the decision bar + 1 whose level would have acted while the
  position was open (the harness's ``tighten_rows`` rule: before the exit's M1 bar, or at it when the exit is inside
  that M1 bar). ``hole_trades``: trades open across a hole (entry before the hole's end, exit after its start).
* ``spread_diagnostic3``: the median of spread / (2 x ATR(14)) over the 4H bars that open at or after the window's
  start and close at or before its end.
* Abandonment, one written rule for both guards: ABANDONED.md names its entry on its first line of the form
  ``Entry: <label>`` (later such lines are not read); the entry exists when a heading or an item of that folder's
  DEVIATIONS.md begins with the whole label. Round 2's guard is to read study 4's folder by the same rule
  (``abandoned``). This study's own ABANDONED.md, valid or not, shuts it at once: no sealed window opens to it, and
  run and select refuse, as round 2 does with its own file. Finality once the other study's exam has run is
  procedural (3.3), not enforced here.
* The real store and klines (``real_store``, ``real_klines``) open past 2026-11-13, and a transfer market opens,
  only when the repository's own folders are frozen as well as STUDY_DIR and ROUND2_DIR. In the study's own run
  they are the same folders; in a test they are not, and a temporary freeze opens only temporary data.
* PREREG 3.7's runs: a window's calendar quarters, a part quarter at either edge counted as one; a deficient quarter
  named in DATA.md ('YYYY-Qn') is left out and each maximal stretch of kept quarters is one run that starts flat
  (``kept_runs3``). The runs' figures together (``scores_runs3``): net and R summed, the trades pooled (every trade
  column is the pooled trades'), the max drawdown by the runs' own mark kernel over their M1 bars joined end to end
  (each run starts from the earlier runs' balance and is measured against their peak, the balance after each exit
  included, as the kernels do), P/DD = the summed net over it, R and events per year over the runs' total length,
  time in the market over the runs' M1 bars, the weekly Sharpe and the quarters over the runs' own weeks and
  quarters together, the counts summed. The runs must be of one Exec (``Run3.ex``), one cost and one market, in time
  order. Buy-and-hold on the same runs: one 0.01 lot per run, the nets summed, the drawdown on the joined marks
  (``buy_and_hold_runs3``). Accounts over such runs (7.11) are not built here: whether the balance carries from one
  run to the next is not written in the plan.

The API at a glance
-------------------
    mk = load3(symbol)                        # TMarket3, data start to 2026-11-13 (to the data end after both freezes)
    ctx = Context3(mk)                        # get / bars / atr / volume as study 2's Context; allow: tradeiq3_filters
    r = run_exec3(mk, ex, start, end, cost)   # a Run3: study 2's Run2 + market, tfs, ex; trades with risk14 and r14
    scores3(r, x1=None, inputs=None), metrics3(r), account_curve3(r), unit_curve3(r), weekly_pnl3(r), quarter_pnl3(r)
    x2_same(r1, r2), fixed_x2_trades(r), buy_and_hold3(mk, start, end, cost), spread_diagnostic3(mk, start, end)
    res = run_variant3(ctx, variant, ex, windows=RUN_WINDOWS)   # rows per window at x1.0, x1.5 and x2.0
    runs = kept_runs3(a, z, deficient)        # PREREG 3.7: the runs a window leaves; examinable_data3(a, z, deficient)
    scores_runs3(run_runs3(mk, ex, runs, cost)), buy_and_hold_runs3(mk, runs, cost)
    window_span3(name, symbol), WINDOWS, RUN_WINDOWS, EXAM_WINDOWS, COSTS, MIN_TRADES, HARD_FLOOR, CONTRACTS
    frozen(), both_frozen(), abandoned(), load_guard(...), score_guard(...), selection_guard(...)

Times are ISO strings, Timestamps (UTC) or epoch seconds (int), as in studies 1 and 2.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import os
import re
from collections import Counter
from dataclasses import dataclass, field, fields, replace
from pathlib import Path
from types import SimpleNamespace
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from ..config import REPO_ROOT, SYMBOLS as SPECS
from ..data import store
from . import external as X
from . import tradeiq_market as TM
from . import tradeiq2_market as M

s_of, utc = TM.s_of, TM.utc
DAY = 86400
YEAR_DAYS = 365.25                      # PREREG 4.6: r_per_year = r_total / (the window's calendar days / 365.25)

# study 2's types and builders, for the rule modules (imported, unchanged)
Variant, Exec, Entries, Orders, Leg, ONE_LEG = M.Variant, M.Exec, M.Entries, M.Orders, M.Leg, M.ONE_LEG
entries, orders, state_exec, event_exec, lanes_exec = M.entries, M.orders, M.state_exec, M.event_exec, M.lanes_exec
htf_at, htf_at_open, atr14, VariantResult = M.htf_at, M.htf_at_open, M.atr14, M.VariantResult
Run2, COUNT_KEYS = M.Run2, M.COUNT_KEYS

# ───────────────────────────── the markets (PREREG 2.1) ─────────────────────────────

GOLD, BTC = "XAUUSDm", "BTCUSDm"
SYMBOLS = (GOLD, BTC)                                                # eligible (1.4, question 3)
CLAIM_SYMBOLS = ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")         # information rows for the claims (6.11)
TRANSFER_SYMBOLS = ("XAGUSDm", "AUDUSDm", "NZDUSDm", "USDCADm", "USDCHFm", "US30m")   # after both freezes (7.10)
ALL_SYMBOLS = SYMBOLS + CLAIM_SYMBOLS + TRANSFER_SYMBOLS
ROLE = {**{s: "eligible" for s in SYMBOLS}, **{s: "claims" for s in CLAIM_SYMBOLS},
        **{s: "transfer" for s in TRANSFER_SYMBOLS}}


@dataclass(frozen=True)
class Contract:
    """One market's contract (PREREG 2.1): units per 1.00 lot, price decimals (the tick is 10^-digits, 6.4), whether it
    trades around the clock (BTC), and the currency its results are in (R needs no conversion)."""
    contract_size: float
    digits: int
    around_the_clock: bool
    quote: str


def _engine_contract(symbol: str) -> Contract:
    """Gold's and BTC's contract from the engine's config, as ``external.Market`` reads it."""
    spec = SPECS[symbol]
    return Contract(float(spec.contract_size), int(spec.digits), bool(spec.data_hole_s > 0), "USD")


# the markets outside gold and BTC: multisymbol's FX and silver specs and balke.INDEX_SPECS (survey/infra.md F8)
CONTRACTS: Dict[str, Contract] = {
    GOLD: _engine_contract(GOLD), BTC: _engine_contract(BTC),
    "EURUSDm": Contract(100000.0, 5, False, "USD"), "GBPUSDm": Contract(100000.0, 5, False, "USD"),
    "USDJPYm": Contract(100000.0, 3, False, "JPY"), "USTECm": Contract(1.0, 2, False, "USD"),
    "XAGUSDm": Contract(5000.0, 3, False, "USD"), "AUDUSDm": Contract(100000.0, 5, False, "USD"),
    "NZDUSDm": Contract(100000.0, 5, False, "USD"), "USDCADm": Contract(100000.0, 5, False, "CAD"),
    "USDCHFm": Contract(100000.0, 5, False, "CHF"), "US30m": Contract(1.0, 2, False, "USD"),
}
# the first day load3 reads: each store's first month (gold's first tick is 2016-01-03 23:00 UTC; 2.1, 5.6)
DATA_START = {GOLD: "2016-01-01", BTC: "2018-01-01", "EURUSDm": "2017-11-01", "GBPUSDm": "2017-11-01",
              "USDJPYm": "2017-11-01", "USTECm": "2020-06-01", "XAGUSDm": "2017-11-01", "AUDUSDm": "2017-11-01",
              "NZDUSDm": "2017-11-01", "USDCADm": "2017-11-01", "USDCHFm": "2017-11-01", "US30m": "2020-06-01"}
# the stores' last ticks where studies 1 and 2 pinned them (the store as refreshed on 28 Nov 2026)
LAST_TICK = {GOLD: "2026-11-25 23:59:59.968", BTC: "2026-11-26 23:59:59.006", "EURUSDm": "2026-11-15 23:59:53.426",
             "GBPUSDm": "2026-11-15 23:59:59.828", "USTECm": "2026-11-13 21:54:59.935"}
# the data ends, exclusive (2.1): the end of the minute of the last tick. They matter only after both freezes; a
# forward re-score moves them by a logged entry of DEVIATIONS.md (2.1). USDJPYm and the FX and silver transfer
# markets: the day after their stores' last tick, an upper bound until DATA.md pins the minute (module docstring)
DATA_END = {GOLD: "2026-11-26", BTC: "2026-11-27", "EURUSDm": "2026-11-16", "GBPUSDm": "2026-11-16",
            "USDJPYm": "2026-11-16", "USTECm": "2026-11-13 21:55", "XAGUSDm": "2026-11-16", "AUDUSDm": "2026-11-16",
            "NZDUSDm": "2026-11-16", "USDCADm": "2026-11-16", "USDCHFm": "2026-11-16", "US30m": "2026-11-13 21:54"}
# PREREG 3.3: never scored before (always, frozen or not)
HARD_FLOOR = {GOLD: "2016-04-01", BTC: "2018-04-01",
              **{s: "2018-02-01" for s in ("EURUSDm", "GBPUSDm", "USDJPYm", "XAGUSDm", "AUDUSDm", "NZDUSDm",
                                           "USDCADm", "USDCHFm")},
              "USTECm": "2020-09-01", "US30m": "2020-09-01"}
# PREREG 3.7: an M1 bar is flagged when its bid high or low lies this share or more from the previous M1 close
FLAG_SHARE = {**{s: 0.03 for s in ("EURUSDm", "GBPUSDm", "USDJPYm", "AUDUSDm", "NZDUSDm", "USDCADm", "USDCHFm")},
              **{s: 0.06 for s in (GOLD, "XAGUSDm", "USTECm", "US30m")}, BTC: 0.10}

# ───────────────────────────── the windows (PREREG 3.1, 3.4) ─────────────────────────────

OPEN_START, PREFREEZE_END = "2021-01-01", "2026-11-13"     # the span scored before both freezes; the load cut
OPEN_START_S, PREFREEZE_END_S = s_of(OPEN_START), s_of(PREFREEZE_END)
RUN_END = PREFREEZE_END                                    # run loads its markets to here, even after both freezes


def _both(span: Tuple[str, Optional[str]]) -> Dict[str, Tuple[str, Optional[str]]]:
    return {GOLD: span, BTC: span}


# name -> {symbol: (start, end)}; end None: the symbol's data end. All times 00:00 UTC, every end exclusive (3.1)
WINDOWS: Dict[str, Dict[str, Tuple[str, Optional[str]]]] = {
    "d": _both(("2021-01-01", "2024-01-01")),
    "v": _both(("2024-01-01", "2026-11-13")),
    "dv": _both(("2021-01-01", "2026-11-13")),
    "cw": {s: ("2021-01-01", "2026-11-01") for s in SYMBOLS + CLAIM_SYMBOLS},
    "cw-a": {s: ("2021-01-01", "2024-01-01") for s in SYMBOLS + CLAIM_SYMBOLS},
    "cw-b": {s: ("2024-01-01", "2026-11-01") for s in SYMBOLS + CLAIM_SYMBOLS},
    "e1": {s: ("2018-11-13", "2021-01-01") for s in SYMBOLS + ("EURUSDm", "GBPUSDm", "USDJPYm")},   # 6.11
    "e2": {GOLD: ("2017-01-01", "2018-11-13")},
    "e0": {GOLD: ("2016-04-01", "2017-01-01"), BTC: ("2018-04-01", "2018-11-13")},
    "fwd": _both(("2026-11-13", None)),
    "fwd-1": _both(("2026-11-13", "2027-02-13")),
    "fwd-2": _both(("2026-11-13", "2027-05-13")),
    "full": {GOLD: ("2017-01-01", None), BTC: ("2018-11-13", None)},
    "8y": _both(("2018-11-13", "2026-11-13")),
    "5y": _both(("2021-11-13", "2026-11-13")),
    "new": _both(("2018-11-13", "2021-01-01")),
    "1y": _both(("2025-11-13", "2026-11-13")),
    "tr": {s: ("2021-01-01", "2026-11-13") for s in TRANSFER_SYMBOLS},
}
WINDOW_NAMES = {
    "d": "Development: his older half (qualification rules 1 and 3)",
    "v": "Validation: his newer half (qualification rule 4)",
    "dv": "d + v as one run (qualification rules 2, 5 and 6; the ranking)",
    "cw": "his window (the claims)", "cw-a": "the claims' older half", "cw-b": "the claims' newer half",
    "e1": "exam 1 (required for gold and BTC)", "e2": "exam 2 (required for gold)",
    "e0": "exam 3 (information-weighted)", "fwd": "forward (information)",
    "fwd-1": "forward re-score 1 (information-weighted)", "fwd-2": "forward re-score 2 (information-weighted)",
    "full": "the first required exam's start to the data end (accounts)", "8y": "the comparison page's 8 years",
    "5y": "the comparison page's 5 years", "new": "the comparison page's new window (= e1)",
    "1y": "the comparison page's last year", "tr": "the transfer check (each transfer market)",
}
RUN_WINDOWS = ("d", "v", "dv", "cw", "cw-a", "cw-b")       # 3.4: the only windows scored before both freezes
EXAM_WINDOWS = ("e1", "e2", "e0", "fwd")                   # 9.2 step 13: the exam, after both freezes
RESCORE_WINDOWS = ("fwd-1", "fwd-2")                       # 3.1: at the first store refresh past each end
CLAIM_WINDOWS = ("cw", "cw-a", "cw-b")                     # 8.1
PAGE_WINDOWS = ("8y", "5y", "new", "1y")                   # 7.11
ACCOUNT_WINDOWS = ("full", "e1", "e2", "e0", "fwd", "fwd-1", "fwd-2") + PAGE_WINDOWS   # 7.11's focus rows
TRANSFER_WINDOWS = ("tr",)                                 # 7.10
SAMPLE_OF = {**{w: "in" for w in ("d", "v", "dv", "cw", "5y", "1y")},                   # 7.11's sample column
             **{w: "out" for w in ("e1", "new", "e2", "e0", "fwd", "fwd-1", "fwd-2")},
             **{w: "mixed" for w in ("full", "8y")}}
COSTS = (1.0, 1.5, 2.0)                  # 4.3: x1.0, the house stress x1.5 and his fifth check x2.0
GROSS_COST = 0.0                         # 4.3: the champions' exam windows gross of spread (costed(0)), information
TFS = ("1H", "4H", "1D")                 # 5.1
BAR_TFS = TFS + ("1W",)                  # 2.2: and the weekly row of study 2's dashboard (FS)
MIN_TRADES = {"1H": 30, "4H": 30, "1D": 15}       # 7.3 rule 2: trades on dv
MIN_TRADES_D = {"1H": 15, "4H": 15, "1D": 8}      # 7.3 rule 2: at least half of that within d
R14_ATR, R14_MULT = 14, 2.0              # 4.4: R14 = P/L / (k x 2 x ATR(14) of the signal tf at the decision bar)
EX5 = 5                                  # 4.6: net_ex5 and r_ex5, without the five largest trades
EARLY_LOSER_HOURS = 48.0                 # 4.6: early_losers, losers held less than 48 hours (claim 5)
STUDY_DIR = REPO_ROOT / "backtest_results" / "tradeiq_supertrend"
ROUND2_DIR = REPO_ROOT / "backtest_results" / "bot_filters_trend"


def window_span3(name: str, symbol: str) -> Tuple[str, str]:
    """(start, end) of window ``name`` for ``symbol``, ISO strings, the end exclusive (PREREG 3.1). A window exists only
    for the symbols the plan names: ``e2`` is gold's, ``tr`` the transfer markets', the claim markets have ``cw``, its
    halves and (EURUSDm, GBPUSDm, USDJPYm) ``e1``."""
    if name not in WINDOWS:
        raise ValueError(f"{name}: not a window of study 4 ({', '.join(WINDOWS)})")
    if symbol not in CONTRACTS:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(ALL_SYMBOLS)})")
    if symbol not in WINDOWS[name]:
        raise ValueError(f"window {name} is not defined for {symbol} (PREREG 3.1, 6.11, 7.10): "
                         f"only for {', '.join(WINDOWS[name])}")
    a, z = WINDOWS[name][symbol]
    return a, (DATA_END[symbol] if z is None else z)


def data_end_s(symbol: str) -> int:
    """The symbol's data end (exclusive), UTC s (``DATA_END``, read at each call)."""
    if symbol not in DATA_END:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(ALL_SYMBOLS)})")
    return s_of(DATA_END[symbol])


def suffix(cost: float) -> str:
    """The column suffix of a cost: '' at x1.0, '_x15' at x1.5, '_x2' at x2.0, '_x0' gross (study 2's)."""
    return "" if cost == 1.0 else "_x" + f"{cost:g}".replace(".", "")


# ───────────────────────────── the guard (PREREG 3.3, 3.6) ─────────────────────────────

class SealedError(M.HoldOutError):
    """A request reached data or a window that study 4's plan keeps sealed (PREREG 3.3): a window outside
    [2021-01-01, 2026-11-13), data at or after 2026-11-13 or a transfer market before both freezes, a window before a
    symbol's hard floor, or a selection after this study's freeze."""


def _hash_ok(path: Path) -> bool:
    """True when ``path`` and ``path.sha256`` exist and the first word of the latter is the former's sha256."""
    try:
        body = Path(path).read_bytes()
        want = Path(str(path) + ".sha256").read_text(encoding="utf-8").split()
    except OSError:
        return False
    return bool(want) and hashlib.sha256(body).hexdigest() == want[0].strip().lower()


def frozen(study_dir: Optional[Path] = None) -> bool:
    """True when ``study_dir`` (default: this study's folder) holds FINALISTS.md and FINALISTS.md.sha256 and the hash
    matches (PREREG 7.5)."""
    return _hash_ok(Path(STUDY_DIR if study_dir is None else study_dir) / "FINALISTS.md")


def round2_frozen() -> bool:
    """True when round 2's FINALISTS.md is frozen (``ROUND2_DIR``)."""
    return frozen(ROUND2_DIR)


_ENTRY_LINE = re.compile(r"^\s*(?:the\s+)?(?:DEVIATIONS\.md\s+)?entry\s*:\s*(\S.*?)\s*$", re.IGNORECASE)
_ITEM_HEAD = re.compile(r"^[\s#*+\-]*")


def abandoned_entry(study_dir: Optional[Path] = None) -> Optional[str]:
    """The DEVIATIONS.md entry the folder's ABANDONED.md names: the label of its first line of the form
    ``Entry: <label>``, whichever line of the file that is; later such lines are not read (None: no file, or no such
    line)."""
    try:
        text = (Path(STUDY_DIR if study_dir is None else study_dir) / "ABANDONED.md").read_text(encoding="utf-8")
    except OSError:
        return None
    for line in text.splitlines():
        m = _ENTRY_LINE.match(line)
        if m:
            label = m.group(1).strip().strip("`'\"*").strip()
            return label or None
    return None


def _has_entry(deviations: str, label: str) -> bool:
    """True when a heading or an item of DEVIATIONS.md begins with the whole ``label`` (list marks, '#' and '**' set
    aside), followed by the end of the line or by a character that is not a letter or a digit. A label met anywhere
    else in a line does not count."""
    for line in deviations.splitlines():
        body = _ITEM_HEAD.sub("", line, count=1)
        if body.startswith(label) and (len(body) == len(label) or not body[len(label)].isalnum()):
            return True
    return False


def abandoned(study_dir: Optional[Path] = None) -> bool:
    """
    PREREG 3.3's abandonment, as the other study's guard reads it: the folder holds ABANDONED.md with a matching
    ABANDONED.md.sha256, and the DEVIATIONS.md entry it names (``abandoned_entry``: the first ``Entry: <label>``
    line) begins a heading or an item of the folder's DEVIATIONS.md (``_has_entry``). This is the one written rule;
    round 2's guard is to read study 4's folder the same way (module docstring).
    """
    d = Path(STUDY_DIR if study_dir is None else study_dir)
    if not _hash_ok(d / "ABANDONED.md"):
        return False
    label = abandoned_entry(d)
    if label is None:
        return False
    try:
        deviations = (d / "DEVIATIONS.md").read_text(encoding="utf-8")
    except OSError:
        return False
    return _has_entry(deviations, label)


def abandoning(study_dir: Optional[Path] = None) -> bool:
    """True when the folder holds an ABANDONED.md, valid or not. This study's own ABANDONED.md shuts it at once: no
    sealed window opens to it and run and select refuse (PREREG 3.3), as round 2's guard does with its own."""
    return (Path(STUDY_DIR if study_dir is None else study_dir) / "ABANDONED.md").exists()


def _folders_frozen(study_dir: Path, round2_dir: Path) -> bool:
    """PREREG 3.3 / 3.6 on a pair of folders: this study's FINALISTS.md frozen and no ABANDONED.md of its own, and
    round 2's FINALISTS.md frozen or round 2 validly abandoned."""
    if not frozen(study_dir) or abandoning(study_dir):
        return False
    return frozen(round2_dir) or abandoned(round2_dir)


def both_frozen() -> bool:
    """PREREG 3.3 / 3.6: this study's FINALISTS.md and round 2's both frozen. When round 2 is abandoned (a valid
    ABANDONED.md), this study's own freeze suffices. While this study's own ABANDONED.md exists, valid or not, its
    sealed windows never open to it."""
    return _folders_frozen(Path(STUDY_DIR), Path(ROUND2_DIR))


def canonical_folders() -> Tuple[Path, Path]:
    """The repository's own two study folders, worked out from this file's place on each call. STUDY_DIR and
    ROUND2_DIR, which tests point at temporary folders, play no part."""
    root = Path(__file__).resolve().parents[2]
    return root / "backtest_results" / "tradeiq_supertrend", root / "backtest_results" / "bot_filters_trend"


def canonical_both_frozen() -> bool:
    """``both_frozen`` on the repository's own folders (``canonical_folders``): what opens the real data
    (``load_guard``)."""
    return _folders_frozen(*canonical_folders())


def _same_dir(a: Path, b: Path) -> bool:
    return Path(a) == Path(b) or Path(a).resolve() == Path(b).resolve()


def real_store(store_dir) -> bool:
    """True when ``store_dir`` stands for the repository's tick store: ``store.DEFAULT_STORE_DIR``, the folder the
    environment variable ALCADEIAS_STORE_DIR moves it to, or either under another spelling."""
    env = os.environ.get("ALCADEIAS_STORE_DIR")
    return _same_dir(store_dir, store.DEFAULT_STORE_DIR) or bool(env and _same_dir(store_dir, Path(env)))


def real_klines(root) -> bool:
    """True when ``root`` is the repository's Binance kline folder (``tradeiq_market.BINANCE_DIR``)."""
    return _same_dir(root, TM.BINANCE_DIR)


def guard_state() -> Dict[str, object]:
    """Which freezes and abandonments exist (for DATA.md, the driver and the command line)."""
    return {"study_dir": str(STUDY_DIR), "round2_dir": str(ROUND2_DIR), "study4_frozen": frozen(STUDY_DIR),
            "study4_abandoned": abandoned(STUDY_DIR), "study4_abandoned_md": abandoning(STUDY_DIR),
            "round2_frozen": frozen(ROUND2_DIR), "round2_abandoned": abandoned(ROUND2_DIR),
            "both_frozen": both_frozen(), "repository_both_frozen": canonical_both_frozen()}


def _why_closed() -> str:
    """Why both_frozen() is False, for the error messages."""
    parts = []
    if not frozen(STUDY_DIR):
        parts.append(f"{Path(STUDY_DIR) / 'FINALISTS.md'} with a matching sha256 does not exist")
    if abandoning(STUDY_DIR):
        parts.append(f"{Path(STUDY_DIR) / 'ABANDONED.md'} exists (this study is abandoned, or being abandoned)")
    if not (frozen(ROUND2_DIR) or abandoned(ROUND2_DIR)):
        parts.append(f"{Path(ROUND2_DIR) / 'FINALISTS.md'} with a matching sha256 does not exist (nor a valid "
                     f"ABANDONED.md)")
    return "; ".join(parts) or "both are frozen"


def load_guard(symbol: str, end, what: str, *, real: bool = False) -> None:
    """
    THE load check (PREREG 3.3, 3.4): every path that loads or holds data calls it with the exclusive end of what it
    loads or holds. Before both freezes nothing at or after 2026-11-13 00:00 UTC is loaded (M1 bars, ticks or Binance
    klines), and no transfer market at all. ``real``: the data come from the repository's own store or kline folder
    (``real_store``, ``real_klines``). Those open only when the repository's own folders are frozen as well
    (``canonical_both_frozen``), so a freeze in a test's temporary folders opens a temporary store and nothing real.
    """
    if symbol not in CONTRACTS:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(ALL_SYMBOLS)})")
    end_s = s_of(end)
    if symbol not in TRANSFER_SYMBOLS and end_s <= PREFREEZE_END_S:
        return
    if both_frozen() and (not real or canonical_both_frozen()):
        return
    why = _why_closed() if not both_frozen() else (
        f"the repository's own FINALISTS.md files ({', '.join(str(p) for p in canonical_folders())}) are not both "
        f"frozen, and the real store and klines open only on them")
    if symbol in TRANSFER_SYMBOLS:
        raise SealedError(f"{what}: {symbol} is a transfer market, loaded only after both freezes (PREREG 3.3); "
                          f"{why}")
    raise SealedError(f"{what}: reaches {utc(end_s)}, past {PREFREEZE_END} 00:00 UTC: data at or after that instant "
                      f"is loaded only after both freezes (PREREG 3.3); {why}")


def score_guard(symbol: str, start, end, what: str) -> None:
    """
    THE score check (PREREG 3.3): every profit, loss, trade list, score, account or buy-and-hold figure of the window
    [start, end) passes it. Always: never before the symbol's hard floor. Before both freezes: only windows inside
    [2021-01-01, 2026-11-13), and no transfer market.
    """
    if symbol not in CONTRACTS:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(ALL_SYMBOLS)})")
    a_s, z_s = s_of(start), s_of(end)
    if not a_s < z_s:
        raise ValueError(f"{what}: empty window {utc(a_s)} .. {utc(z_s)}")
    if a_s < s_of(HARD_FLOOR[symbol]):
        raise SealedError(f"{what}: {symbol} is never scored before its hard floor {HARD_FLOOR[symbol]} (PREREG 3.3); "
                          f"the window starts {utc(a_s)}")
    if symbol not in TRANSFER_SYMBOLS and a_s >= OPEN_START_S and z_s <= PREFREEZE_END_S:
        return
    if both_frozen():
        return
    if symbol in TRANSFER_SYMBOLS:
        raise SealedError(f"{what}: {symbol} is a transfer market, scored only after both freezes (PREREG 3.3, 7.10); "
                          f"{_why_closed()}")
    raise SealedError(f"{what}: {utc(a_s)} .. {utc(z_s)} is not inside [{OPEN_START}, {PREFREEZE_END}), which is all "
                      f"that is scored before both freezes (PREREG 3.3, 3.6); {_why_closed()}")


def require_both_frozen(what: str) -> None:
    """PREREG 3.6: what runs only after both freezes (the exam, the base rate, the transfer check, a page export that
    holds a sealed bar) calls this first."""
    if not both_frozen():
        raise SealedError(f"{what}: runs only after both freezes (PREREG 3.6); {_why_closed()}")


def selection_guard(what: str) -> None:
    """PREREG 3.3: ``run`` and ``select`` refuse once this study's FINALISTS.md exists, whether or not its hash matches,
    so neither the selection's inputs nor the selection can change after the freeze. They refuse too while this
    study's own ABANDONED.md exists, valid or not (an abandoned study selects nothing; PREREG 3.3, 3.6)."""
    path = Path(STUDY_DIR) / "FINALISTS.md"
    if path.exists():
        raise SealedError(f"{what}: refused, {path} exists (PREREG 3.3: run and select stop at the freeze)")
    if abandoning(STUDY_DIR):
        raise SealedError(f"{what}: refused, {Path(STUDY_DIR) / 'ABANDONED.md'} exists (PREREG 3.3: an abandoned study "
                          f"selects nothing; a logged entry that removes the file resumes it)")


# ───────────────────────────── the market and its bars (PREREG 2.1, 2.2) ─────────────────────────────

def _flagged_ix(symbol: str, h: np.ndarray, l: np.ndarray, c: np.ndarray) -> np.ndarray:
    """PREREG 3.7's flagged bars: the M1 bars (indices) whose bid high or low lies FLAG_SHARE or more from the previous
    M1 close (the first M1 bar has none)."""
    if len(c) < 2:
        return np.zeros(0, np.int64)
    prev = c[:-1]
    thr = FLAG_SHARE[symbol] * np.abs(prev)
    with np.errstate(invalid="ignore"):
        far = (np.abs(h[1:] - prev) >= thr) | (np.abs(l[1:] - prev) >= thr)
    return (np.flatnonzero(far) + 1).astype(np.int64)


class TMarket3(M.TMarket2):
    """
    Study 2's ``TMarket2`` for study 4's markets (PREREG 2.1, 4.1). Its attributes come from ``CONTRACTS``, as
    ``external.Market`` builds them from the engine's config for gold and BTC (``TMarket2.__init__`` would refuse the
    other symbols). Construction, every ``tbars`` call and every guarded entry point pass ``load_guard`` on the end of
    the data it holds. ``tbars`` serves '1H', '4H' and '1D' (study 1's bars) and '1W' (study 2's, for FS). ``klines``
    is set by ``set_klines3`` (BTC). ``costed(c)`` is study 1's cost copy (a plain ``TMarket`` sharing the arrays,
    every M1 spread x c), used only for execution.
    """

    def __init__(self, symbol: str, m1: Dict[str, np.ndarray], end_s: Optional[int] = None):
        if symbol not in CONTRACTS:
            raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(ALL_SYMBOLS)})")
        spec = CONTRACTS[symbol]
        self.symbol = symbol
        self.k = spec.contract_size * 0.01                  # USD (quote) per 1.00 of price on one unit (0.01 lot)
        self.tick = 10.0 ** (-spec.digits)
        self.around_the_clock = spec.around_the_clock
        self.t = np.ascontiguousarray(m1["t"], np.int64)
        self.o = np.ascontiguousarray(m1["o"], np.float64)
        self.h = np.ascontiguousarray(m1["h"], np.float64)
        self.l = np.ascontiguousarray(m1["l"], np.float64)
        self.c = np.ascontiguousarray(m1["c"], np.float64)
        self.sp = np.ascontiguousarray(m1["spread_mean"], np.float64)
        self.n = np.ascontiguousarray(m1["n"], np.float64)
        self._bars, self._local = {}, {}
        if len(self.t) == 0:
            raise ValueError(f"{symbol}: no M1 bars")
        if len(self.t) > 1 and not bool(np.all(np.diff(self.t) > 0)):
            raise ValueError(f"{symbol}: M1 times must increase")
        last = int(self.t[-1]) + 60
        self.end_s = last if end_s is None else int(end_s)
        if last > self.end_s:
            raise ValueError(f"{symbol}: M1 bars past the market's end {utc(self.end_s)}")
        load_guard(symbol, self.end_s, f"{symbol} M1 bars to {utc(self.end_s)}")
        self.cost = 1.0
        self._tb: Dict[str, TM.TBars] = {}
        self._costed: Dict[float, TM.TMarket] = {}
        self._binance = None            # study 1's 1h klines, set by set_klines3 (BTC)
        self._binance5 = None           # study 2's 5m klines: never used by study 4 (2.2)
        self._ones = None
        self.klines: Optional[Dict[str, str]] = None        # {"root", "last_day"} once set_klines3 set the klines
        self._atr14: Dict[str, np.ndarray] = {}
        self._flagged = _flagged_ix(symbol, self.h, self.l, self.c)

    def tbars(self, tf: str) -> TM.TBars:
        """The bars of ``tf``: '1H', '4H', '1D' (study 1's) or '1W' (study 2's weekly row, for FS); PREREG 2.2."""
        if tf not in BAR_TFS:
            raise ValueError(f"{tf}: study 4 uses 1H, 4H and 1D bars, and 1W for the dashboard filter (PREREG 2.2)")
        if self.cost == 1.0:
            load_guard(self.symbol, self.end_s, f"{self.symbol} {tf} bars")
        return M.TMarket2.tbars(self, tf)


def _check_market(mk, what: str) -> None:
    """The market a guarded entry point takes: the TMarket3 itself (not a cost copy), its data within the guard."""
    if not isinstance(mk, TMarket3) or mk.cost != 1.0:
        raise TypeError(f"{what}: takes the TMarket3 itself (tradeiq3_market.load3); the cost copy is made inside")
    load_guard(mk.symbol, mk.end_s, f"{what} ({mk.symbol} data to {utc(mk.end_s)})")


def atr14_of(mk: TMarket3, tf: str) -> np.ndarray:
    """Pine ``ta.atr(14)`` of the market's ``tf`` bars (``tradeiq2_market.atr14``, PREREG 5.2), cached, read-only."""
    if tf not in mk._atr14:
        a = np.asarray(M.atr14(mk.tbars(tf), R14_ATR), np.float64)
        a.setflags(write=False)
        mk._atr14[tf] = a
    return mk._atr14[tf]


def flagged_bars(mk: TMarket3) -> pd.DataFrame:
    """PREREG 3.7's flagged M1 bars of a market: their index and open time (kept as stored; DATA.md lists them)."""
    if not isinstance(mk, TMarket3):
        raise TypeError("flagged_bars() takes a TMarket3")
    ix = mk._flagged
    return pd.DataFrame({"m1_ix": ix, "time": pd.to_datetime(mk.t[ix], unit="s", utc=True)})


def _months(a: Tuple[int, int], z: Tuple[int, int]) -> List[Tuple[int, int]]:
    out, (y, m) = [], a
    while (y, m) <= z:
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def data_start3(symbol: str, store_dir: Path = store.DEFAULT_STORE_DIR, end=None) -> str:
    """The first day load3 reads (``DATA_START``), after checking that the store holds every month from it to the month
    of ``end`` (exclusive; default the load cut): a missing month would be a hole the archive does not have."""
    if symbol not in DATA_START:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(ALL_SYMBOLS)})")
    first = DATA_START[symbol]
    last = utc(s_of(PREFREEZE_END if end is None else end) - 1)
    have = set(store.available_months(symbol, store_dir))
    need = _months((int(first[:4]), int(first[5:7])), (last.year, last.month))
    missing = [f"{y:04d}-{m:02d}" for y, m in need if (y, m) not in have]
    if missing:
        raise FileNotFoundError(f"{symbol}: the store lacks {len(missing)} month(s) of its span, the first "
                                f"{missing[0]} (python -m backtesting data --symbols {symbol} ...)")
    return first


def load3(symbol: str, end=None, store_dir: Path = store.DEFAULT_STORE_DIR, binance_root: Optional[Path] = None,
          binance_last_day: Optional[str] = None) -> TMarket3:
    """
    The M1 bars of ``symbol`` from its data start to ``end`` (exclusive) as a ``TMarket3`` (PREREG 2.1, 4.1).
    ``end=None``: 2026-11-13 before both freezes, the symbol's data end after them. Before both freezes an end past
    2026-11-13 00:00 UTC raises, and so does a transfer market; an end past the data end raises always. Both before
    anything is read. The repository's own store (``real_store``) and kline folder open past 2026-11-13 only when
    the repository's own folders are frozen (``load_guard(real=True)``), whatever STUDY_DIR and ROUND2_DIR say. For
    BTC the Binance 1h klines are loaded with PREREG 2.3's last_day and set on the market (``set_klines3``;
    ``binance_root`` default study 1's folder).
    """
    if symbol not in CONTRACTS:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(ALL_SYMBOLS)})")
    if end is None:
        end_s = data_end_s(symbol) if both_frozen() else min(PREFREEZE_END_S, data_end_s(symbol))
    else:
        end_s = s_of(end)
    load_guard(symbol, end_s, f"load3 {symbol} to {utc(end_s)}", real=real_store(store_dir))
    if symbol == BTC:
        load_guard(symbol, end_s, f"load3 {symbol}'s Binance klines to {utc(end_s)}",
                   real=real_klines(TM.BINANCE_DIR if binance_root is None else binance_root))
    if end_s > data_end_s(symbol):
        raise ValueError(f"{symbol}: {utc(end_s)} is past study 4's data end {DATA_END[symbol]} (PREREG 2.1; a store "
                         f"refresh moves it by a logged entry of DEVIATIONS.md)")
    start = data_start3(symbol, store_dir, end_s)
    m1 = store.load_m1(symbol, start, str(utc(end_s).tz_localize(None)), Path(store_dir))
    if not m1 or len(m1["t"]) == 0:
        raise FileNotFoundError(f"no M1 bars for {symbol} from {start} in the store")
    mk = TMarket3(symbol, {k: m1[k] for k in ("t", "o", "h", "l", "c", "spread_mean", "n")}, end_s)
    if end_s == data_end_s(symbol) and symbol in LAST_TICK and Path(store_dir) == store.DEFAULT_STORE_DIR:
        span = store.data_span(symbol, store_dir)
        if span is None or span[1] < pd.Timestamp(LAST_TICK[symbol], tz="UTC"):
            raise ValueError(f"{symbol}: the store ends before study 4's last tick {LAST_TICK[symbol]}")
    if symbol == BTC:
        set_klines3(mk, TM.BINANCE_DIR if binance_root is None else binance_root, binance_last_day)
    return mk


# ───────────────────────────── BTC volume: Binance BTCUSDT spot 1h klines (PREREG 2.3) ─────────────────────────────

def kline_last_day(mk: TMarket3) -> str:
    """PREREG 2.3's last_day: the UTC day of the market's last M1 bar, or study 1's BINANCE_LAST_DAY (2026-11-26) when
    that is later (the files on disk to then: monthly to 2026-10, daily in 2026-11; module docstring)."""
    day = utc(int(mk.t[-1])).date().isoformat()
    return max(day, str(pd.Timestamp(TM.BINANCE_LAST_DAY).date()))


def set_klines3(mk: TMarket3, root: Optional[Path] = None, last_day: Optional[str] = None) -> TMarket3:
    """
    Load BTC's 1h klines of the market's span with ``tradeiq_market.load_binance(end, start, last_day=...)`` and set
    them on the market (PREREG 2.3), so that every volume read uses them. ``last_day`` default ``kline_last_day(mk)``;
    an earlier one is refused (the hours after it would get volume 0). A missing file of any day of the span raises
    ``FileNotFoundError``; an hour without a kline inside a file has volume 0 (an outage).
    """
    _check_market(mk, "set_klines3")
    if not mk.symbol.startswith("BTC"):
        raise ValueError(f"{mk.symbol}: the Binance klines are BTC's volume (PREREG 2.3); the others read tick volume")
    need = kline_last_day(mk)
    day = need if last_day is None else str(pd.Timestamp(last_day).date())
    if day < need:
        raise ValueError(f"last_day {day} is before {need}: the market's later hours would get volume 0 (PREREG 2.3)")
    root = Path(TM.BINANCE_DIR if root is None else root)
    load_guard(mk.symbol, mk.end_s, f"set_klines3: {mk.symbol}'s Binance klines to {utc(mk.end_s)}",
               real=real_klines(root))
    mk._binance = TM.load_binance(end=mk.end_s, start=(int(mk.t[0]) // 3600) * 3600, root=root, last_day=day)
    mk.klines = {"root": str(root), "last_day": day}
    return mk


def kline_files3(mk: TMarket3) -> List[Tuple[str, str]]:
    """
    PREREG 7.5's data identity of BTC's klines: the Binance 1h kline files ``set_klines3`` opened for ``mk`` (those
    of its span, under the root and last_day its klines were set with, ``tradeiq_market.load_binance``'s rule), each
    with its published sha256 (its .CHECKSUM, which the fetch verified), else its size, else 'missing'. Reads no
    kline, so that no study 4 module needs study 1's file list or kline folder.
    """
    _check_market(mk, "kline_files3")
    if mk.klines is None:
        raise ValueError(f"{mk.symbol}: its Binance klines were not set by load3 / set_klines3 (PREREG 2.3)")
    a_s, end_s = (int(mk.t[0]) // 3600) * 3600, int(mk.end_s)
    out = []
    for _label, a, z, _url, path in TM._binance_files(mk.klines["last_day"], Path(mk.klines["root"])):
        if a >= end_s:
            break
        if z <= a_s:
            continue
        ck = Path(path).with_name(Path(path).name + ".CHECKSUM")
        if ck.exists():
            tag = (ck.read_text(encoding="utf-8").split() or ["empty"])[0].lower()
        elif Path(path).exists():
            tag = f"size {Path(path).stat().st_size}"
        else:
            tag = "missing"
        out.append((Path(path).name, tag))
    return out


def binance_volume3(mk: TMarket3, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """BTC's Binance volume on ``mk.tbars(tf)`` from the klines ``load3`` / ``set_klines3`` set (PREREG 2.3; study 1's
    ``binance_volume`` on them: 1H by open time, 4H, 1D and 1W the sums over our 1H bars), and per bar its 1H bars
    without a kline. Refuses a market whose klines were not set so."""
    _check_market(mk, "binance_volume3")
    if not mk.symbol.startswith("BTC"):
        raise ValueError(f"{mk.symbol}: the Binance volume is BTC's (PREREG 2.3)")
    if tf not in BAR_TFS:
        raise ValueError(f"{tf}: study 4 reads volume on 1H, 4H and 1D bars (PREREG 2.2)")
    if mk.klines is None or mk._binance is None:
        raise ValueError(f"{mk.symbol}: its Binance klines were not set by load3 / set_klines3 (PREREG 2.3: study 1's "
                         f"loader without a last_day lists the files to {TM.BINANCE_LAST_DAY} only)")
    return TM.binance_volume(mk, tf)


def binance_check3(mk: TMarket3) -> Dict[str, object]:
    """
    PREREG 2.3's check of the klines set on ``mk`` (study 1's ``binance_check``, on those klines): bar times, gaps,
    the correlation of Binance and Exness 1H closes (levels; log returns at lags -2..2 h, the best of which must be
    lag 0). It also fails when an Exness hour at or after 2026-11-13 lacks a kline. Counts and correlations only.
    """
    _check_market(mk, "binance_check3")
    if mk.klines is None or mk._binance is None:
        raise ValueError(f"{mk.symbol}: its Binance klines were not set by load3 / set_klines3 (PREREG 2.3)")
    h1 = mk.tbars("1H")
    kl = mk._binance
    t = kl["t"]
    a = max(int(t[0]), int(h1.t[0]))
    d = np.diff(t)
    gaps = [{"after": str(utc(t[i])), "before": str(utc(t[i + 1])), "missing_hours": int(d[i] // 3600 - 1)}
            for i in np.flatnonzero(d != 3600)]
    j = np.searchsorted(t, h1.t)
    jj = np.minimum(j, len(t) - 1)
    hit = (j < len(t)) & (t[jj] == h1.t)
    ours_missing = h1.t[(h1.t >= a) & ~hit]
    e_c, b_c = h1.c[hit], kl["close"][jj[hit]]
    years = pd.to_datetime(h1.t[hit], unit="s").year
    per_year = {int(y): float(np.corrcoef(e_c[years == y], b_c[years == y])[0, 1]) for y in np.unique(years)}
    g0 = min(int(t[0]), int(h1.t[0]))
    n_g = (max(int(t[-1]), int(h1.t[-1])) - g0) // 3600 + 1
    E = np.full(n_g, np.nan)
    B = np.full(n_g, np.nan)
    E[(h1.t - g0) // 3600] = h1.c
    B[(t - g0) // 3600] = kl["close"]
    re_, rb = np.diff(np.log(E)), np.diff(np.log(B))
    lags = {}
    for L in (-2, -1, 0, 1, 2):
        x, y = (re_[L:], rb[:len(rb) - L]) if L >= 0 else (re_[:L], rb[-L:])
        ok = np.isfinite(x) & np.isfinite(y)
        lags[L] = float(np.corrcoef(x[ok], y[ok])[0, 1])
    late = int(np.sum((h1.t >= PREFREEZE_END_S) & ~hit))
    out = {
        "span": f"{utc(h1.t[0])} .. {utc(mk.end_s)}", "last_day": mk.klines["last_day"],
        "binance_hours": int(len(t)), "exness_1h_bars": int(len(h1)), "matched": int(hit.sum()),
        "exness_bars_without_kline": int(len(ours_missing)), "binance_gaps": len(gaps),
        "binance_gap_hours": int(sum(g["missing_hours"] for g in gaps)),
        "largest_gap_hours": int(max((g["missing_hours"] for g in gaps), default=0)),
        "klines_off_the_hour": int(kl["off_hour"].sum()), "times_increasing": bool(np.all(d > 0)),
        "corr_close": float(np.corrcoef(e_c, b_c)[0, 1]), "corr_close_by_year": per_year,
        "corr_logret_by_lag_h": lags, "best_lag_h": int(max(lags, key=lags.get)),
        "hours_after_cut_without_kline": late,
    }
    out["passes"] = bool(out["corr_close"] > 0.999 and out["best_lag_h"] == 0 and out["times_increasing"]
                         and late == 0)
    return out


# ───────────────────────────── the context (PREREG 4.1) ─────────────────────────────

class Context3(M.Context):
    """
    Study 2's ``Context`` on a ``TMarket3``: ``get``, ``bars``, ``atr``, ``ny`` and ``volume`` as study 2's (gold and
    the claim and transfer markets tick volume; BTC Binance volume, or ``source='tick'``), except that BTC's Binance
    volume is the klines ``load3`` set (``binance_volume3``, refused otherwise). ``allow`` is ``tradeiq3_filters.allow``
    (imported when first asked); ``run`` scores a named window of study 4 through ``run_exec3``.
    """

    def __init__(self, mk: TMarket3):
        _check_market(mk, "Context3")
        super().__init__(mk)

    def _binance(self, tf: str):
        v, miss = binance_volume3(self.mk, tf)
        v, miss = np.asarray(v), np.asarray(miss)
        v.setflags(write=False)
        miss.setflags(write=False)
        return v, miss

    def allow(self, tf: str, name: str) -> Tuple[np.ndarray, np.ndarray]:
        """(allow_long, allow_short) per signal bar of filter ``name`` (PREREG 5.3): ``tradeiq3_filters.allow``."""
        F3 = importlib.import_module(f"{__package__}.tradeiq3_filters")
        return F3.allow(self, tf, name)

    def run(self, ex: M.Exec, window: str, cost: float = 1.0) -> "Run3":
        a, z = window_span3(window, self.symbol)
        return run_exec3(self.mk, ex, a, z, cost)


# ───────────────────────────── execution (PREREG 4.1) ─────────────────────────────

@dataclass(eq=False)
class Run3(M.Run2):
    """
    Study 2's ``Run2`` plus what study 4's score columns read (PREREG 4.4, 4.6): ``market``, the TMarket3 the run was
    made on (``m`` is its cost copy), ``tfs``, the signal timeframe of each lane (one for a STATE or EVENTS Exec), and
    ``ex``, the Exec it executed (``scores_runs3`` takes the runs of one Exec). ``trades`` also holds ``risk14`` (2 x
    ATR(14) of the lane's signal timeframe at the trade's decision bar, price) and ``r14`` (P/L / (k x risk14); NaN
    where that ATR does not exist).
    """
    market: Optional[TMarket3] = field(default=None, repr=False)
    tfs: Tuple[str, ...] = ()
    ex: Optional[M.Exec] = field(default=None, repr=False)

    def slim(self) -> "Run3":
        """Study 2's slim run (no per-M1-bar arrays; the trades the account needs), without its Exec either, so that
        the runs kept for many variants hold no per-bar inputs."""
        return replace(M.Run2.slim(self), ex=None)


def _run_lanes(mk: TMarket3, ex: M.Exec, a_s: int, z_s: int, ia: int, iz: int, cost: float) -> M.Run2:
    """``tradeiq2_market.run_exec``'s lanes code, copied verbatim (PREREG 4.1), behind study 4's guard of its own: the
    market, the window and its M1 indices are checked here too, so the helper executes no window run_exec3 would
    refuse."""
    _check_market(mk, "run_exec3")
    score_guard(mk.symbol, a_s, z_s, f"{mk.symbol} lanes {utc(a_s)} .. {utc(z_s)}")
    if (ia, iz) != TM._window_ix(mk, a_s, z_s)[2:]:
        raise ValueError("_run_lanes: the M1 indices are not the window's")
    runs = [M._run_single(mk, x, mk.tbars(x.tf), a_s, z_s, ia, iz, cost) for x in ex.lanes]
    cm = runs[0].m
    parts = [(w, p) for r in runs for (w, p) in r.legs]
    ec, ew, pos, bal, maxdd = M._marks(cm, parts, ia, iz)
    trs = []
    for q, r in enumerate(runs):
        tr = r.trades.copy()
        tr["lane"] = q
        trs.append(tr)
    tr = pd.concat(trs, ignore_index=True)
    tr = tr.iloc[np.argsort(tr.entry_ix.to_numpy(), kind="stable")].reset_index(drop=True)
    net = float(bal)
    if abs(net - float(tr.pnl.sum())) > 1e-6 * max(1.0, abs(net)):
        raise AssertionError("the lanes' equity and their trades disagree")
    counts = {key: int(sum(r.counts.get(key, 0) for r in runs)) for key in M.COUNT_KEYS}
    return M.Run2(mk.symbol, ex.tf, str(utc(a_s)), str(utc(z_s)), a_s, z_s, ia, iz, float(cost),
                  any(r.stopped for r in runs), cm, M._NoSinglePath(), tr, ec, ew, pos, net, float(maxdd),
                  int(sum(r.n_decisions for r in runs)), kind="lanes", legs=tuple(parts), lanes=tuple(runs),
                  counts=counts, label=ex.label)


def _with_r14(mk: TMarket3, r: M.Run2, tfs: Tuple[str, ...], ex: Optional[M.Exec] = None) -> Run3:
    """The run as a Run3, its trades with ``risk14`` and ``r14`` (PREREG 4.4); only for a run of ``mk`` on a window
    study 4's guard admits."""
    _check_market(mk, "run_exec3")
    if r.symbol != mk.symbol:
        raise ValueError(f"_with_r14: a run of {r.symbol} on the market of {mk.symbol}")
    score_guard(r.symbol, r.a_s, r.z_s, f"{r.symbol} run {utc(r.a_s)} .. {utc(r.z_s)}")
    tr = r.trades
    n = len(tr)
    risk14 = np.full(n, np.nan)
    if n:
        bar = tr["bar"].to_numpy(np.int64)
        lane = tr["lane"].to_numpy(np.int64) if "lane" in tr.columns else np.zeros(n, np.int64)
        for q, tf in enumerate(tfs):
            sel = np.flatnonzero(lane == q)
            atr = atr14_of(mk, tf)
            inside = sel[(bar[sel] >= 0) & (bar[sel] < len(atr))]          # an order filled after the last bar: none
            risk14[inside] = R14_MULT * atr[bar[inside]]
    with np.errstate(divide="ignore", invalid="ignore"):
        r14 = np.where(np.isfinite(risk14) & (risk14 > 0), tr.pnl.to_numpy(np.float64) / (float(r.m.k) * risk14),
                       np.nan)
    tr["risk14"] = risk14
    tr["r14"] = r14
    return Run3(**{f.name: getattr(r, f.name) for f in fields(M.Run2)}, market=mk, tfs=tuple(tfs), ex=ex)


def run_exec3(mk: TMarket3, ex: M.Exec, start, end, cost: float = 1.0) -> Run3:
    """
    Execute ``ex`` over [start, end) at spread multiplier ``cost`` (PREREG 4.1, 4.3): study 4's score guard, then the
    window's M1 indices (``tradeiq_market._window_ix``), then study 2's engine (``tradeiq2_market._run_single``; lanes
    by run_exec's own code, copied verbatim). Trade for trade and score for score this is ``tradeiq2_market.run_exec``
    wherever study 2's guard admits the window (the equivalence test). The window is one run that starts flat; the
    indicators behind ``ex`` see all the history before it.
    """
    _check_market(mk, "run_exec3")
    if not isinstance(ex, M.Exec):
        raise TypeError("run_exec3() takes an Exec (state_exec / event_exec / lanes_exec)")
    a_s, z_s = s_of(start), s_of(end)
    score_guard(mk.symbol, a_s, z_s, f"{mk.symbol} window {utc(a_s)} .. {utc(z_s)}")
    a_s, z_s, ia, iz = TM._window_ix(mk, a_s, z_s)
    if ex.kind != "lanes":
        return _with_r14(mk, M._run_single(mk, ex, mk.tbars(ex.tf), a_s, z_s, ia, iz, cost), (ex.tf,), ex)
    return _with_r14(mk, _run_lanes(mk, ex, a_s, z_s, ia, iz, cost), tuple(x.tf for x in ex.lanes), ex)


# ───────────────────────────── scores (PREREG 4.4, 4.6) ─────────────────────────────

def _guard_run(r, what: str) -> None:
    """A run study 4 scores: a Run3 of run_exec3, its window still within study 4's guard."""
    if not isinstance(r, Run3):
        raise TypeError(f"{what}: takes a Run3 (tradeiq3_market.run_exec3)")
    score_guard(r.symbol, r.a_s, r.z_s, f"{what} ({r.symbol} {utc(r.a_s)} .. {utc(r.z_s)})")


def metrics3(r: Run3) -> Dict[str, object]:
    """``tradeiq2_market.metrics`` without its guard, after study 4's: ``tradeiq_market.metrics`` (per 0.01 lot after
    costs) plus ``r_stats``, the run's kind and its counts."""
    _guard_run(r, "metrics3")
    out = TM.metrics(r)
    out.update(M.r_stats(r))
    out["kind"] = getattr(r, "kind", "state")
    out.update({f"n_{k}": int(v) for k, v in getattr(r, "counts", {}).items()})
    return out


@dataclass(frozen=True)
class ScoreInputs:
    """
    What some score columns of PREREG 4.6 read beyond the run, given by the rule module or the data rule:
    ``events``: per signal bar, True where the script has a buy or sell event (``events_per_year``); ``wrong_side``:
    per signal bar, True where XAT's level was not used because it lay on the wrong side (``wrong_side_bars``);
    ``holes``: the data holes longer than an hour of PREREG 3.7, rows of [start, end) in UTC s (``hole_trades``).
    A column whose input is not given is NaN.
    """
    events: Optional[np.ndarray] = None
    wrong_side: Optional[np.ndarray] = None
    holes: Optional[np.ndarray] = None


EXTRA_KEYS = ("years", "r_per_trade", "r_total", "r_per_year", "r14_trades", "r14_per_trade", "r14_total",
              "r14_per_year", "net_ex5", "r_ex5", "loss_streak", "loss_streak_r", "loss_streak_start",
              "loss_streak_end", "loss_streak_days", "early_losers", "events", "events_per_year", "x2_same",
              "hole_trades", "flagged_trades", "tighten_exits", "wrong_side_bars")


def _secs(col: pd.Series) -> np.ndarray:
    """UTC epoch seconds of a trades time column."""
    return col.to_numpy(dtype="datetime64[ns]").astype(np.int64) // 1_000_000_000


def _loss_streak(tr: pd.DataFrame, R: np.ndarray) -> Dict[str, object]:
    """PREREG 4.6: the longest run of consecutive trades with P/L below 0 in the order of their exits (the first such
    run on a tie), its summed R and its span (the first losing trade's entry fill to the last one's exit fill)."""
    none = {"loss_streak": 0, "loss_streak_r": 0.0, "loss_streak_start": "", "loss_streak_end": "",
            "loss_streak_days": np.nan}
    if len(tr) == 0:
        return none
    order = np.argsort(_secs(tr.exit_time), kind="stable")
    lose = tr.pnl.to_numpy(np.float64)[order] < 0
    best = last = cur = 0
    for i, v in enumerate(lose):
        cur = cur + 1 if v else 0
        if cur > best:
            best, last = cur, i
    if best == 0:
        return none
    idx = order[last - best + 1: last + 1]
    a, z = tr.entry_time.iloc[int(idx[0])], tr.exit_time.iloc[int(idx[-1])]
    return {"loss_streak": int(best), "loss_streak_r": float(np.nansum(R[idx])), "loss_streak_start": str(a),
            "loss_streak_end": str(z), "loss_streak_days": float((z - a).total_seconds()) / DAY}


def _one_tf(r: Run3, what: str) -> Optional[TM.TBars]:
    """The bars of the run's single signal timeframe (None for lanes of several timeframes)."""
    if r.market is None or len(set(r.tfs)) != 1:
        return None
    return r.market.tbars(r.tfs[0])


def _bar_mask(mask, bars: TM.TBars, what: str) -> np.ndarray:
    m = np.asarray(mask)
    if m.shape != (len(bars),):
        raise ValueError(f"{what}: one value per {bars.tf} bar ({len(bars)}), got {m.shape}")
    return m.astype(bool)


def _events(r: Run3, events) -> float:
    """The script's events at the bars decided inside the run's window (closing after its start, filling before its
    end; PREREG 4.1's candidates)."""
    if events is None:
        return np.nan
    b = _one_tf(r, "events")
    if b is None:
        return np.nan
    m = _bar_mask(events, b, "events")
    return float(np.sum(m & (b.tc > r.a_s) & (b.ex < r.iz)))


_AT_OPEN = tuple(TM.REASONS[w] for w in (X.WHY_SIGNAL, X.WHY_GAP_STOP, X.WHY_GAP_TARGET))   # exits at an M1 open


def _wrong_side_bars(r: Run3, wrong_side) -> float:
    """XAT's wrong-side bars while a trade was open (PREREG 4.5): from its decision bar + 1, the bars whose level would
    have acted while the position was open, by the harness's ``tighten_rows`` rule: its M1 bar (``bars.ex[b]``)
    before the exit's M1 bar, or at it when the exit is inside that M1 bar (a stop, a target, the window's end)."""
    if wrong_side is None:
        return np.nan
    b = _one_tf(r, "wrong_side")
    if b is None:
        return np.nan
    m = _bar_mask(wrong_side, b, "wrong_side")
    if len(r.trades) == 0:
        return 0.0
    cs = np.concatenate([[0], np.cumsum(m)])
    lo = np.minimum(r.trades["bar"].to_numpy(np.int64) + 1, len(b))
    xi = r.trades["exit_ix"].to_numpy(np.int64)
    at_open = r.trades["reason"].isin(_AT_OPEN).to_numpy()
    hi = np.where(at_open, np.searchsorted(b.ex, xi, side="left"), np.searchsorted(b.ex, xi, side="right"))
    return float(np.maximum(cs[hi] - cs[lo], 0).sum())


def _hole_trades(tr: pd.DataFrame, holes) -> float:
    """PREREG 3.7: the trades open across a hole longer than an hour (entry before its end, exit after its start)."""
    if holes is None:
        return np.nan
    H = np.asarray(holes, np.int64).reshape(-1, 2)
    if len(tr) == 0 or len(H) == 0:
        return 0.0
    H = H[np.argsort(H[:, 0], kind="stable")]
    end_max = np.maximum.accumulate(H[:, 1])
    et, xt = _secs(tr.entry_time), _secs(tr.exit_time)
    j = np.searchsorted(end_max, et, side="right")        # the first hole that ends after the entry
    jj = np.minimum(j, len(H) - 1)
    return float(np.sum((j < len(H)) & (H[jj, 0] < xt)))


def _flagged_trades(r: Run3) -> int:
    """PREREG 3.7: the trades whose holding (entry to exit M1 bar) contains a flagged M1 bar."""
    f = r.market._flagged if r.market is not None else _flagged_ix(r.symbol, r.m.h, r.m.l, r.m.c)
    if len(r.trades) == 0 or len(f) == 0:
        return 0
    e = r.trades.entry_ix.to_numpy(np.int64)
    x = r.trades.exit_ix.to_numpy(np.int64)
    j = np.searchsorted(f, e, side="left")
    jj = np.minimum(j, len(f) - 1)
    return int(np.sum((j < len(f)) & (f[jj] <= x)))


def _position_keys(r: Run3) -> List[Tuple[int, int, int, int]]:
    """(lane, decision bar, side, exit bar) per position; the exit bar is the signal bar holding the exit's M1 bar."""
    tr = r.trades
    n = len(tr)
    lane = tr["lane"].to_numpy(np.int64) if "lane" in tr.columns else np.zeros(n, np.int64)
    bar, side, xi = (tr[c].to_numpy(np.int64) for c in ("bar", "side", "exit_ix"))
    out = []
    for q, tf in enumerate(r.tfs):
        sel = np.flatnonzero(lane == q)
        xb = np.searchsorted(r.market.tbars(tf).i0, xi[sel], side="right") - 1
        out.extend(zip([q] * len(sel), bar[sel].tolist(), side[sel].tolist(), xb.tolist()))
    return out


def _x2_hits(r1: Run3, r2: Run3) -> Tuple[int, int]:
    """(the x1.0 run's positions that the x2.0 run reproduces, the x1.0 run's positions), after the checks of
    ``x2_same``."""
    _guard_run(r1, "x2_same")
    _guard_run(r2, "x2_same")
    if float(r1.cost) != 1.0 or float(r2.cost) != 2.0:
        raise ValueError("x2_same compares an x1.0 run with an x2.0 run (PREREG 4.3)")
    if (r1.symbol, r1.a_s, r1.z_s, r1.tfs) != (r2.symbol, r2.a_s, r2.z_s, r2.tfs):
        raise ValueError("x2_same: the two runs are not of the same row and window")
    k1 = _position_keys(r1)
    left = Counter(_position_keys(r2))
    hit = 0
    for k in k1:
        if left[k] > 0:
            left[k] -= 1
            hit += 1
    return hit, len(k1)


def x2_same(r1: Run3, r2: Run3) -> float:
    """PREREG 4.3: the share of the x1.0 run's positions that the x2.0 run reproduces (the same lane, decision bar,
    side and exit bar). NaN when the x1.0 run has none."""
    hit, n = _x2_hits(r1, r2)
    return hit / n if n else np.nan


def _sum_seq(xs) -> float:
    """The floats summed one after the other from the first (a single value comes back unchanged)."""
    xs = [float(x) for x in xs]
    total = xs[0]
    for x in xs[1:]:
        total += x
    return total


def _extras_of(rs: Sequence[Run3], x1s: Optional[Sequence[Run3]], inputs: Optional[ScoreInputs], tr: pd.DataFrame,
               net: float) -> Dict[str, object]:
    """The score columns PREREG 4.6 adds to study 2's (EXTRA_KEYS) for the runs ``rs`` of one row together (one run:
    a window; several: the runs PREREG 3.7 leaves), their trades pooled in ``tr`` and their summed ``net``: R per
    year over the runs' total length, the trade columns on the pooled trades, the counts summed."""
    n = len(tr)
    years = sum(r.z_s - r.a_s for r in rs) / DAY / YEAR_DAYS
    R = tr["r"].to_numpy(np.float64) if "r" in tr.columns else np.full(n, np.nan)
    R14 = tr["r14"].to_numpy(np.float64) if "r14" in tr.columns else np.full(n, np.nan)
    fr, f14 = R[np.isfinite(R)], R14[np.isfinite(R14)]
    pnl = tr.pnl.to_numpy(np.float64)
    out: Dict[str, object] = {
        "years": years,
        "r_per_trade": float(fr.mean()) if len(fr) else np.nan, "r_total": float(fr.sum()),
        "r_per_year": float(fr.sum()) / years,
        "r14_trades": int(len(f14)), "r14_per_trade": float(f14.mean()) if len(f14) else np.nan,
        "r14_total": float(f14.sum()), "r14_per_year": float(f14.sum()) / years,
        "net_ex5": float(net) - float(np.sort(pnl)[::-1][:EX5].sum()),
        "r_ex5": float(fr.sum()) - float(np.sort(fr)[::-1][:EX5].sum()),
    }
    out.update(_loss_streak(tr, R))
    hold = tr.hold_h.to_numpy(np.float64) if n else np.zeros(0)
    with np.errstate(invalid="ignore"):
        early = int(np.sum((R < 0) & (hold < EARLY_LOSER_HOURS)))
    out["early_losers"] = early / n if n else np.nan
    ev = _sum_seq(_events(r, None if inputs is None else inputs.events) for r in rs)
    out["events"] = ev
    out["events_per_year"] = ev / years if np.isfinite(ev) else np.nan
    out["x2_same"] = np.nan
    if x1s is not None and float(rs[0].cost) == 2.0:
        if len(x1s) != len(rs):
            raise ValueError("x2_same: one x1.0 run per x2.0 run")
        hits = [_x2_hits(a, b) for a, b in zip(x1s, rs)]
        hit, tot = sum(h for h, _ in hits), sum(k for _, k in hits)
        out["x2_same"] = hit / tot if tot else np.nan
    out["hole_trades"] = _hole_trades(tr, None if inputs is None else inputs.holes)
    out["flagged_trades"] = int(sum(_flagged_trades(r) for r in rs))
    out["tighten_exits"] = int(sum(int(getattr(r, "counts", {}).get("tighten_exits", 0)) for r in rs))
    out["wrong_side_bars"] = _sum_seq(_wrong_side_bars(r, None if inputs is None else inputs.wrong_side) for r in rs)
    return out


def _extras(r: Run3, x1: Optional[Run3], inputs: Optional[ScoreInputs]) -> Dict[str, object]:
    """The score columns PREREG 4.6 adds to study 2's (EXTRA_KEYS), for one run."""
    return _extras_of([r], None if x1 is None else [x1], inputs, r.trades, float(r.net))


def scores3(r: Run3, x1: Optional[Run3] = None, inputs: Optional[ScoreInputs] = None) -> Dict[str, object]:
    """
    PREREG 4.6 for one run, unrounded: study 2's score columns exactly as ``tradeiq2_market.scores`` computes them
    (without its guard, after study 4's), then ``EXTRA_KEYS``. ``x1``: the x1.0 run of the same row and window, for
    ``x2_same`` on an x2.0 run; ``inputs``: the rule's events, XAT's wrong-side bars and the data holes
    (``ScoreInputs``).
    """
    m = metrics3(r)
    pnl = r.trades.pnl.to_numpy(np.float64)
    w, lo = pnl[pnl > 0], pnl[pnl < 0]
    gw, gl = float(w.sum()), float(-lo.sum())
    out = {
        "net": float(m["net_exact"]), "trades": int(len(pnl)),
        "win_rate": 100.0 * len(w) / len(pnl) if len(pnl) else np.nan,
        "profit_factor": gw / gl if gl > 0 else (np.inf if gw > 0 else np.nan),
        "max_dd": float(m["max_dd"]), "profit_dd": float(m["profit_dd"]),
        "pos_q": int(m["pos_q"]), "n_q": int(m["n_q"]), "pos_q_share": float(m["pos_q_share"]),
        "sharpe_w": float(m["sharpe_w"]), "avg_hold_h": float(m["avg_hold_h"]), "time_in_mkt": float(m["time_in_mkt"]),
        "max_losing_streak": int(m["max_losing_streak"]),
        "avg_win": float(w.mean()) if len(w) else np.nan, "avg_loss": float(lo.mean()) if len(lo) else np.nan,
        "best_trade": float(pnl.max()) if len(pnl) else np.nan, "worst_trade": float(pnl.min()) if len(pnl) else np.nan,
        "n_long": int(m["n_long"]), "n_short": int(m["n_short"]), "long_pnl": float(m["long_pnl"]),
        "short_pnl": float(m["short_pnl"]), "n_stops": int(m["n_stops"]), "slippage": float(m["slippage"]),
        "weeks": int(m["weeks"]), "sr_w_raw": float(m["sr_w_raw"]), "skew_w": float(m["skew_w"]),
        "kurt_w": float(m["kurt_w"]), "n_q_exposed": int(m["n_q_exposed"]), "n_decisions": int(r.n_decisions),
    }
    out.update({k: m[k] for k in ("r_trades", "avg_r", "pf_r", "win_rate_r", "total_r")})
    out.update({k: v for k, v in m.items() if k.startswith("n_") and k not in out})
    out.update(_extras(r, x1, inputs))
    return out


# ───────────────────────────── accounts, curves and buy-and-hold (PREREG 4.7, 7.7) ─────────────────────────────

def account_curve3(r: Run3, sizing: X.Sizing = X.BOT) -> Tuple[pd.DataFrame, Dict[str, object]]:
    """
    PREREG 4.7's $2,000 account with the bots' unit rule (unit = floor(balance / 2,500) + 1, at most 10, set when a
    position opens), marked at the worst price of each M1 bar, wiped at equity 0: ``tradeiq2_market.account_curve``
    without its guard, after study 4's. One leg and one lane: study 1's ``account_curve``; legs or lanes:
    ``balke._multi_kernel`` with equal weights. Returns the equity at every UTC midnight and a summary.
    """
    _guard_run(r, "account_curve3")
    if r.single:
        return TM.account_curve(r, sizing)
    if sizing.mode != "bot" or sizing.brake or sizing.cap_lev:
        raise ValueError("legs and lanes: only the bot's unit rule")
    from . import balke as B
    f = M._flat_trades(r.legs)
    w = np.unique(f["w"]) if len(f["w"]) else np.ones(1)
    if len(w) != 1:
        raise ValueError(f"legs of unequal weights {list(w)}: the multi-position account takes one weight")
    cm = r.m
    e = TM._edges_days(r.a_s, r.z_s)
    bnd = np.concatenate([[r.ia], r.ia + np.searchsorted(cm.t[r.ia:r.iz], e[1:-1], side="left"), [r.iz]])
    steps, pnl, bal, dd, wiped, wix, n_done, eqb = B._multi_kernel(
        cm.c, cm.h, cm.l, cm.sp, float(cm.k) * float(w[0]), f["eix"].astype(np.int64), f["epx"].astype(np.float64),
        f["xix"].astype(np.int64), f["xpx"].astype(np.float64), f["why"].astype(np.int64), f["dir"].astype(np.int64),
        f["risk"].astype(np.float64), np.full(len(f["eix"]), np.nan), 0, 0.0, int(r.ia), int(r.iz),
        np.asarray(bnd[1:-1], np.int64), X.ACCOUNT, X.STEP_UP, float(X.UNIT_MAX))
    blocks = np.concatenate([[X.ACCOUNT], eqb, [bal]])
    curve = pd.DataFrame({"time": pd.to_datetime(e, unit="s", utc=True), "equity": blocks})
    done = np.arange(len(steps)) < n_done
    summary = {"start_equity": X.ACCOUNT, "final": float(bal), "net": float(bal) - X.ACCOUNT,
               "max_dd_pct": float(dd) * 100.0, "wiped": bool(wiped),
               "wiped_at": str(utc(cm.t[wix])) if wiped else "", "trades": int((done & (steps > 0)).sum()),
               "skipped": int((done & (steps == 0)).sum()),
               "max_units": float(steps[done].max()) if done.any() else np.nan,
               "positions": int(len(r.trades)), "leg_weight": float(w[0])}
    return curve, summary


def unit_curve3(r: Run3) -> pd.DataFrame:
    """The daily per-unit (0.01 lot) equity of the run (``tradeiq_market.unit_curve``), after study 4's guard."""
    _guard_run(r, "unit_curve3")
    return TM.unit_curve(r)


def weekly_pnl3(r: Run3) -> Tuple[np.ndarray, np.ndarray]:
    """(week starts, per-unit P/L per week from Saturday 00:00 UTC; ``tradeiq_market.weekly_pnl``), after the guard."""
    _guard_run(r, "weekly_pnl3")
    return TM.weekly_pnl(r)


def quarter_pnl3(r: Run3) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(quarter starts, per-unit P/L, held) per calendar quarter (``tradeiq_market.quarter_pnl``), after the guard."""
    _guard_run(r, "quarter_pnl3")
    return TM.quarter_pnl(r)


def buy_and_hold3(mk: TMarket3, start, end, cost: float = 1.0, time_in_mkt: Optional[float] = None
                  ) -> Dict[str, float]:
    """
    PREREG 7.7's reference: 0.01 lot bought at the ask at the window's first M1 open and sold at the bid at its last
    close (``tradeiq_market.buy_and_hold``: net, max drawdown, P/DD), after study 4's guard. ``time_in_mkt``: a row's
    time in the market, giving the exposure-matched buy-and-hold ``bh_matched_net`` = time in the market x its net
    (study 1's DEVIATIONS 28).
    """
    _check_market(mk, "buy_and_hold3")
    a_s, z_s = s_of(start), s_of(end)
    score_guard(mk.symbol, a_s, z_s, f"{mk.symbol} buy-and-hold {utc(a_s)} .. {utc(z_s)}")
    out = TM.buy_and_hold(mk, a_s, z_s, cost)
    if time_in_mkt is not None:
        out["bh_matched_net"] = float(time_in_mkt) * float(out["bh_net"])
    return out


def _paid_spreads(r: M.Run2) -> np.ndarray:
    """Per trade row, the spreads its fills paid (price, weighted over the legs): one spread of the M1 bar of every buy
    fill (a long's entry at the ask, a short's exit at the ask) and one of every stop fill (study 1's slippage)."""
    if r.kind == "lanes":
        parts = [_paid_spreads(x) for x in r.lanes]
        eix = np.concatenate([x.trades.entry_ix.to_numpy(np.int64) for x in r.lanes])
        cat = np.concatenate(parts) if parts else np.zeros(0)
        return cat[np.argsort(eix, kind="stable")]
    sp = r.m.sp
    total = np.zeros(len(r.trades))
    for w, p in r.legs:
        stop = (p.why == X.WHY_STOP) | (p.why == X.WHY_GAP_STOP)
        buys = np.where(p.dir == 1, sp[p.eix], 0.0) + np.where(p.dir == -1, sp[p.xix], 0.0)
        paid = buys + np.where(stop, sp[p.xix], 0.0)
        total = total + float(w) * paid
    return total


def fixed_x2_trades(r: Run3) -> pd.DataFrame:
    """
    PREREG 4.3's fixed-trade x2 figure (information, for the claims that read x2.0): the x1.0 run's trades with every
    spread they paid doubled (the spread of the fill that crossed it and the stop slippage) and the trade list
    unchanged. Returns the trades with ``pnl``, ``r`` and ``r14`` recomputed and the added cost in ``extra_cost``.
    """
    _guard_run(r, "fixed_x2_trades")
    if float(r.cost) != 1.0:
        raise ValueError("the fixed-trade x2 figure is made from the x1.0 run (PREREG 4.3)")
    tr = r.trades.copy()
    k = float(r.m.k)
    tr["extra_cost"] = k * _paid_spreads(r)
    tr["pnl"] = tr["pnl"].to_numpy(np.float64) - tr["extra_cost"].to_numpy(np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        for col, risk in (("r", "risk"), ("r14", "risk14")):
            if risk in tr.columns:
                d = tr[risk].to_numpy(np.float64)
                tr[col] = np.where(np.isfinite(d) & (d > 0), tr["pnl"].to_numpy(np.float64) / (k * d), np.nan)
    return tr


def spread_diagnostic3(mk: TMarket3, start, end, tf: str = "4H") -> Dict[str, object]:
    """PREREG 2.4's cost diagnostic of the bars (no rule): the median spread as a share of 2 x ATR(14) over the ``tf``
    bars inside [start, end). Before both freezes only inside [2021-01-01, 2026-11-13) (3.4: d, v and dv)."""
    _check_market(mk, "spread_diagnostic3")
    a_s, z_s = s_of(start), s_of(end)
    score_guard(mk.symbol, a_s, z_s, f"{mk.symbol} spread diagnostic {utc(a_s)} .. {utc(z_s)}")
    b = mk.tbars(tf)
    atr = atr14_of(mk, tf)
    with np.errstate(divide="ignore", invalid="ignore"):
        share = b.spread / (R14_MULT * atr)
    sel = (b.t >= a_s) & (b.tc <= z_s) & np.isfinite(share) & (atr > 0)
    return {"symbol": mk.symbol, "tf": tf, "start": str(utc(a_s)), "end": str(utc(z_s)), "bars": int(sel.sum()),
            "median_spread_share": float(np.median(share[sel])) if sel.any() else np.nan}


# ───────────────────────────── variants over windows (PREREG 3.1, 4.3, 4.6) ─────────────────────────────

def _quarter_label(t: int) -> str:
    ts = utc(t)
    return f"{ts.year}-Q{(ts.month - 1) // 3 + 1}"


def run_variant3(ctx: Context3, variant: M.Variant, ex: M.Exec, windows: Sequence[str] = RUN_WINDOWS,
                 costs: Sequence[float] = COSTS, trades_windows: Sequence[str] = ("d", "v"),
                 keep_runs: bool = False, keep_curves: bool = False, inputs: Optional[ScoreInputs] = None
                 ) -> M.VariantResult:
    """
    One variant over study 4's named ``windows`` (PREREG 3.1) at each cost (4.3): ``tradeiq2_market.run_variant``'s
    logic with ``window_span3``, ``run_exec3`` and ``scores3`` (the x2.0 row's ``x2_same`` from the x1.0 run of the same
    window, when the costs give x1.0 first). Each window is one continuous run from flat. Rows carry every score at
    x1.0 and with the suffixes ``_x15`` and ``_x2``; trades (of ``trades_windows``), quarters, weeks, curves and slim
    runs as study 2's ``VariantResult``. Study 4's guard applies to every window.
    """
    if not isinstance(ctx, Context3):
        raise TypeError("run_variant3() takes a Context3")
    if variant.symbol != ctx.symbol:
        raise ValueError(f"{variant.id}: not a variant of {ctx.symbol}")
    tfs = {x.tf for x in ex.lanes} if ex.kind == "lanes" else {ex.tf}
    if variant.tf not in tfs and variant.tf != ex.tf:
        raise ValueError(f"{variant.id}: its timeframe {variant.tf} is not the Exec's {ex.tf}")
    rows, trd, qtr, wkl, crv, runs = [], [], [], [], [], {}
    for w in windows:
        a, z = window_span3(w, variant.symbol)
        row: Dict[str, object] = {**variant.ident(), "window": w, "start": a, "end": z}
        kept = {}
        x1 = None
        for cost in costs:
            r = run_exec3(ctx.mk, ex, a, z, cost)
            row.update({k + suffix(cost): v for k, v in
                        scores3(r, x1=x1 if float(cost) == 2.0 else None, inputs=inputs).items()})
            if float(cost) == 1.0:
                x1 = r
            if w in trades_windows:
                tr = r.trades.drop(columns=["entry_ix", "exit_ix"])
                tr.insert(0, "cost", cost)
                tr.insert(0, "window", w)
                tr.insert(0, "vid", variant.id)
                trd.append(tr)
            kept[cost] = (TM.quarter_pnl(r), TM.weekly_pnl(r))
            if keep_curves:
                uc = TM.unit_curve(r)
                uc.insert(0, "cost", cost)
                uc.insert(0, "window", w)
                uc.insert(0, "vid", variant.id)
                crv.append(uc)
            if keep_runs:
                runs[(w, float(cost))] = r.slim()
        rows.append(row)
        (q0, _, _), (w0, _) = kept[costs[0]]
        q = {"vid": variant.id, "window": w, "quarter": [_quarter_label(x) for x in q0],
             "start": [str(utc(x).date()) for x in q0]}
        wk = {"vid": variant.id, "window": w, "week_start": [str(utc(x)) for x in w0]}
        for cost in costs:
            (qa, pa, ha), (wa, xa) = kept[cost]
            if not (np.array_equal(qa, q0) and np.array_equal(wa, w0)):
                raise AssertionError("the quarters / weeks of the costs differ")
            q["pnl" + suffix(cost)], q["held" + suffix(cost)] = pa, ha
            wk["pnl" + suffix(cost)] = xa
        qtr.append(pd.DataFrame(q))
        wkl.append(pd.DataFrame(wk))
    cat = lambda xs: pd.concat(xs, ignore_index=True) if xs else pd.DataFrame()
    return M.VariantResult(variant, rows, cat(trd), cat(qtr), cat(wkl), cat(crv), runs)


# ───────────────────────────── the data rule's runs (PREREG 3.7) ─────────────────────────────

_QUARTER = re.compile(r"^\d{4}-Q[1-4]$")


def _iso(s: int) -> str:
    """An instant as the plan writes it: the date at 00:00 UTC, else the date and the time."""
    ts = utc(s)
    return ts.strftime("%Y-%m-%d") if int(s) % DAY == 0 else ts.strftime("%Y-%m-%d %H:%M:%S")


def window_quarters3(start, end) -> List[Tuple[str, int, int]]:
    """PREREG 3.7's quarters of the window [start, end): (label 'YYYY-Qn', start, end in UTC s) of every calendar
    quarter the window touches, in time order. A part quarter at either edge counts as one quarter (BTC's e0:
    2018-Q2, 2018-Q3 and the stub of 2018-Q4 to 2018-11-13)."""
    a_s, z_s = s_of(start), s_of(end)
    if not a_s < z_s:
        raise ValueError(f"empty window {utc(a_s)} .. {utc(z_s)}")
    out, t = [], a_s
    while t < z_s:
        ts = utc(t)
        q = (ts.month - 1) // 3                                    # 0 .. 3
        year, month = (ts.year + 1, 1) if q == 3 else (ts.year, 3 * q + 4)
        e = min(z_s, s_of(f"{year:04d}-{month:02d}-01"))
        out.append((_quarter_label(t), t, e))
        t = e
    return out


def _deficient(deficient: Sequence[str]) -> set:
    bad = {str(q) for q in deficient}
    wrong = sorted(q for q in bad if not _QUARTER.match(q))
    if wrong:
        raise ValueError(f"deficient quarters are labelled 'YYYY-Qn' (DATA.md): {wrong}")
    return bad


def kept_runs3(start, end, deficient: Sequence[str] = ()) -> List[Tuple[str, str]]:
    """
    PREREG 3.7: the runs a window is scored on once DATA.md's deficient quarters ('YYYY-Qn') are left out: each
    maximal stretch of consecutive kept quarters, as (start, end) with the end exclusive, in time order. With no
    deficient quarter in the window this is the window itself, one run. Quarters outside the window are ignored
    (DATA.md lists a symbol's deficient quarters over all its exam windows).
    """
    bad = _deficient(deficient)
    runs: List[List[int]] = []
    open_run = False
    for q, a, z in window_quarters3(start, end):
        if q in bad:
            open_run = False
        elif open_run:
            runs[-1][1] = z
        else:
            runs.append([a, z])
            open_run = True
    return [(_iso(a), _iso(z)) for a, z in runs]


def examinable_data3(start, end, deficient: Sequence[str] = ()) -> bool:
    """PREREG 3.7: a window is "not examinable (data)" when fewer than half of its quarters are kept (e0: at least
    two of its three must be kept)."""
    qs = window_quarters3(start, end)
    bad = _deficient(deficient)
    kept = sum(1 for q, _, _ in qs if q not in bad)
    return 2 * kept >= len(qs)


def run_runs3(mk: TMarket3, ex: M.Exec, runs: Sequence[Tuple[object, object]], cost: float = 1.0) -> List[Run3]:
    """``run_exec3`` on each of ``runs`` (``kept_runs3``): each a continuous run that starts flat (PREREG 3.7)."""
    return [run_exec3(mk, ex, a, z, cost) for a, z in runs]


def _check_runs(runs: Sequence[Run3], what: str) -> List[Run3]:
    """The runs of one Exec, cost and market, each within study 4's guard, with their marks (not slim), in time order
    and disjoint."""
    rs = list(runs)
    if not rs:
        raise ValueError(f"{what}: no run")
    for r in rs:
        _guard_run(r, what)
        if r.ec is None or r.ew is None or r.pos is None:
            raise ValueError(f"{what}: a slim run has no marks; give the runs of run_exec3 themselves")
    r0 = rs[0]
    key = lambda r: (r.symbol, r.tfs, float(r.cost), r.kind, r.label, r.single)
    if any(key(r) != key(r0) or r.market is not r0.market or r.ex is not r0.ex for r in rs[1:]):
        raise ValueError(f"{what}: the runs are not of one Exec, one cost and one market")
    if any(not p.z_s <= q.a_s for p, q in zip(rs, rs[1:])):
        raise ValueError(f"{what}: the runs must be in time order and must not overlap")
    return rs


def _joined(cm: TM.TMarket, spans_ix: Sequence[Tuple[int, int]]):
    """The M1 bars [ia, iz) of each run one after the other: (close, high, low, spread) on that joined axis, the
    position of each run's first bar on it, and its length."""
    idx = np.concatenate([np.arange(ia, iz, dtype=np.int64) for ia, iz in spans_ix])
    off = np.cumsum([0] + [iz - ia for ia, iz in spans_ix])[:-1].astype(np.int64)
    return (cm.c[idx], cm.h[idx], cm.l[idx], cm.sp[idx]), off, int(len(idx))


def _joined_max_dd(rs: Sequence[Run3]) -> float:
    """
    PREREG 3.7's drawdown on the runs' equity marks placed end to end: the runs' own mark kernel (study 1's
    ``_unit_marks`` for one position at a time, study 2's ``_marks`` for legs and lanes) over the runs' M1 bars one
    after the other, every fill moved onto that joined axis. Each run then starts from the earlier runs' balance
    and is measured against their running peak, by the kernels' own rule (the close marks a position outlives, then
    the bar's worst mark; the balance after each exit). A single run gives its own max drawdown exactly.
    """
    cm = rs[0].m
    (c, h, l, sp), off, n = _joined(cm, [(r.ia, r.iz) for r in rs])
    if rs[0].single:
        ps = [replace(r.path, eix=r.path.eix - r.ia + o, xix=r.path.xix - r.ia + o) for r, o in zip(rs, off)]
        p = {k: np.concatenate([getattr(x, k) for x in ps]) for k in ("dir", "eix", "xix", "epx", "xpx", "why")}
        maxdd = TM._unit_marks(c, h, l, sp, cm.k, p["dir"], p["eix"], p["xix"], p["epx"], p["xpx"], p["why"], 0, n)[4]
    else:
        parts = [(w, replace(x, eix=x.eix - r.ia + o, xix=x.xix - r.ia + o))
                 for r, o in zip(rs, off) for (w, x) in r.legs]
        maxdd = M._marks(SimpleNamespace(c=c, h=h, l=l, sp=sp, k=cm.k), parts, 0, n)[4]
    return float(maxdd)


def _longest(x: np.ndarray) -> int:
    """The longest run of True (study 1's longest losing streak, in the trades' order)."""
    best = cur = 0
    for v in x:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return int(best)


def scores_runs3(runs: Sequence[Run3], x1_runs: Optional[Sequence[Run3]] = None,
                 inputs: Optional[ScoreInputs] = None) -> Dict[str, object]:
    """
    PREREG 3.7: one window's scores from the runs the data rule leaves (``kept_runs3``, ``run_runs3``), with the
    columns of ``scores3``. Net and R are summed over the runs and their trades pooled: every trade column (win rate,
    PF, both losing streaks, early_losers, net_ex5, r_ex5, the R statistics) is the pooled trades'. The max drawdown
    is taken on the runs' equity marks placed end to end (``_joined_max_dd``), and P/DD is the summed net over it.
    R per year and events per year are over the runs' total length. Time in the market is pooled over the runs' M1
    bars; the weekly Sharpe and the quarters are those of the runs' weeks and quarters together; the counts are
    summed. A single run gives exactly ``scores3`` of that run. ``x1_runs``: the x1.0 runs of the same spans, for
    ``x2_same`` on x2.0 runs; ``inputs``: as for ``scores3``.
    """
    rs = _check_runs(runs, "scores_runs3")
    x1s = None if x1_runs is None else _check_runs(x1_runs, "scores_runs3 (x1.0)")
    ms = [metrics3(r) for r in rs]
    tr = pd.concat([r.trades for r in rs], ignore_index=True)
    pnl = tr.pnl.to_numpy(np.float64)
    w, lo = pnl[pnl > 0], pnl[pnl < 0]
    gw, gl = float(w.sum()), float(-lo.sum())
    net = _sum_seq(m["net_exact"] for m in ms)
    max_dd = _joined_max_dd(rs)
    quarters = [TM.quarter_pnl(r) for r in rs]
    qp, held = np.concatenate([q[1] for q in quarters]), np.concatenate([q[2] for q in quarters])
    wk = np.concatenate([TM.weekly_pnl(r)[1] for r in rs])
    sd = float(np.std(wk, ddof=1)) if len(wk) > 2 else 0.0          # study 1's weekly Sharpe (tradeiq_market.metrics)
    sr = float(np.mean(wk) / sd) if sd > 0 else 0.0
    wkv = pd.Series(wk)
    pos = np.concatenate([np.asarray(r.pos) for r in rs])
    side = tr.side.to_numpy()
    out: Dict[str, object] = {
        "net": net, "trades": int(len(pnl)),
        "win_rate": 100.0 * len(w) / len(pnl) if len(pnl) else np.nan,
        "profit_factor": gw / gl if gl > 0 else (np.inf if gw > 0 else np.nan),
        "max_dd": max_dd, "profit_dd": (net / max_dd) if max_dd > 0 else np.nan,
        "pos_q": int((qp > 0).sum()), "n_q": int(len(qp)),
        "pos_q_share": float((qp > 0).mean()) if len(qp) else np.nan,
        "sharpe_w": sr * math.sqrt(52.0), "avg_hold_h": float(tr.hold_h.mean()) if len(tr) else np.nan,
        "time_in_mkt": float((pos != 0).mean()), "max_losing_streak": _longest(pnl < 0),
        "avg_win": float(w.mean()) if len(w) else np.nan, "avg_loss": float(lo.mean()) if len(lo) else np.nan,
        "best_trade": float(pnl.max()) if len(pnl) else np.nan, "worst_trade": float(pnl.min()) if len(pnl) else np.nan,
        "n_long": int((tr.side > 0).sum()), "n_short": int((tr.side < 0).sum()),
        "long_pnl": float(pnl[side > 0].sum()), "short_pnl": float(pnl[side < 0].sum()),
        "n_stops": int(tr.reason.isin(["stop", "gap stop"]).sum()), "slippage": float(tr.slippage.sum()),
        "weeks": int(len(wk)), "sr_w_raw": sr, "skew_w": float(wkv.skew()) if len(wk) > 3 else 0.0,
        "kurt_w": float(wkv.kurt() + 3.0) if len(wk) > 3 else 3.0, "n_q_exposed": int(held.sum()),
        "n_decisions": int(sum(int(r.n_decisions) for r in rs)),
    }
    out.update({k: v for k, v in M.r_stats(SimpleNamespace(trades=tr)).items()})
    out.update({k: int(sum(int(m.get(k, 0)) for m in ms)) for k in ms[0] if k.startswith("n_") and k not in out})
    out.update(_extras_of(rs, x1s, inputs, tr, net))
    return out


def buy_and_hold_runs3(mk: TMarket3, runs: Sequence[Tuple[object, object]], cost: float = 1.0,
                       time_in_mkt: Optional[float] = None) -> Dict[str, object]:
    """
    PREREG 3.7 / 7.7: buy-and-hold on the same runs as the rows. In each run 0.01 lot is bought at the ask at its
    first M1 open and sold at the bid at its last close (``buy_and_hold3``); the net is summed and the drawdown is
    taken on the runs' marks placed end to end (study 1's ``_unit_marks`` over the joined bars, as for the rows).
    ``time_in_mkt``: the row's pooled time in the market, for ``bh_matched_net``. A single run gives exactly
    ``buy_and_hold3``'s net and drawdown.
    """
    _check_market(mk, "buy_and_hold_runs3")
    spans = [(s_of(a), s_of(z)) for a, z in runs]
    if not spans:
        raise ValueError("buy_and_hold_runs3: no run")
    if any(not z1 <= a2 for (_, z1), (a2, _) in zip(spans, spans[1:])):
        raise ValueError("buy_and_hold_runs3: the runs must be in time order and must not overlap")
    per = [buy_and_hold3(mk, a, z, cost) for a, z in spans]
    ix = [TM._window_ix(mk, a, z)[2:] for a, z in spans]
    cm = mk.costed(cost)
    (c, h, l, sp), off, n = _joined(cm, ix)
    k = len(spans)
    xix = np.asarray([o + (iz - ia) - 1 for o, (ia, iz) in zip(off, ix)], np.int64)
    epx = np.asarray([b["bh_entry"] for b in per], np.float64)
    xpx = np.asarray([b["bh_exit"] for b in per], np.float64)
    maxdd = float(TM._unit_marks(c, h, l, sp, cm.k, np.ones(k, np.int64), off, xix, epx, xpx,
                                 np.full(k, X.WHY_END, np.int64), 0, n)[4])
    net = _sum_seq(b["bh_net"] for b in per)
    out: Dict[str, object] = {"bh_net": net, "bh_max_dd": maxdd, "bh_profit_dd": net / maxdd if maxdd > 0 else np.nan,
                              "bh_runs": k}
    if time_in_mkt is not None:
        out["bh_matched_net"] = float(time_in_mkt) * net
    return out


# ───────────────────────────── command line ─────────────────────────────

def spans3(store_dir: Path = store.DEFAULT_STORE_DIR) -> pd.DataFrame:
    """The store's span per symbol (PREREG 2.4, part 1): months from the folder names and, except for a transfer market
    before both freezes, the first and last tick of the store's metadata (``store.data_span``). No bar is read."""
    rows = []
    open_ = both_frozen() and (not real_store(store_dir) or canonical_both_frozen())
    for sym in ALL_SYMBOLS:
        months = store.available_months(sym, store_dir)
        row = {"symbol": sym, "role": ROLE[sym], "months": len(months),
               "first_month": f"{months[0][0]:04d}-{months[0][1]:02d}" if months else "",
               "last_month": f"{months[-1][0]:04d}-{months[-1][1]:02d}" if months else "",
               "first_tick": "", "last_tick": "", "data_start": DATA_START[sym], "data_end": DATA_END[sym]}
        if months and (sym not in TRANSFER_SYMBOLS or open_):
            span = store.data_span(sym, store_dir)
            if span is not None:
                row["first_tick"], row["last_tick"] = str(span[0]), str(span[1])
        rows.append(row)
    return pd.DataFrame(rows)


def main(argv: Optional[Sequence[str]] = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m backtesting.research.tradeiq3_market")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("spans", help="the store's span per symbol (no bar is read)")
    sub.add_parser("guard", help="which freezes and abandonments exist")
    args = ap.parse_args(argv)
    if args.cmd == "spans":
        print(spans3().to_string(index=False))
    elif args.cmd == "guard":
        print(json.dumps(guard_state(), indent=1))


if __name__ == "__main__":
    main()
