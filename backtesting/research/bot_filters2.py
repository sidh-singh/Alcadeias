"""
Entry filters on the bots' designs, round 2 (the Supertrend family, study 4's sister): the filters, the guard, the
warm-up rule, the runs, the score, the exam, multiple testing over rounds 1 and 2, and the comparison page's export.

    python -B -m backtesting.research.bot_filters2 identity --symbol XAUUSDm [--workers 4]
    python -B -m backtesting.research.bot_filters2 identity-stacked [--workers 4]
    python -B -m backtesting.research.bot_filters2 identity-turtle [--cache DIR]
    python -B -m backtesting.research.bot_filters2 datacheck --symbol XAUUSDm
    python -B -m backtesting.research.bot_filters2 warmup --symbol XAUUSDm [--ports st,ppst,pmax]
    python -B -m backtesting.research.bot_filters2 dev --base xau_v3lite [--stage singles|pairs] [--ports st,...]
    python -B -m backtesting.research.bot_filters2 pairs --base xau_v3lite [--ports st,...] [--workers 4]
    python -B -m backtesting.research.bot_filters2 ports-check
    python -B -m backtesting.research.bot_filters2 score
    python -B -m backtesting.research.bot_filters2 confirm --base xau_v3lite [--workers 4]
    python -B -m backtesting.research.bot_filters2 select
    python -B -m backtesting.research.bot_filters2 freeze
    python -B -m backtesting.research.bot_filters2 exam --base xau_v3lite [--workers 4] [--cache DIR]
    python -B -m backtesting.research.bot_filters2 baserate --base xau_v3lite [--workers 4]
    python -B -m backtesting.research.bot_filters2 verdict
    python -B -m backtesting.research.bot_filters2 mt
    python -B -m backtesting.research.bot_filters2 rescore --base xau_v3lite --window fwd-1
    python -B -m backtesting.research.bot_filters2 compare --base xau_v3lite [--vids ...] [--workers 4]
    python -B -m backtesting.research.bot_filters2 export [--out DIR] [--compare-dir DIR]

The plan is ``backtest_results/bot_filters_trend/PREREG.md`` ("round 2"; frozen, sha256 in ``PREREG.md.sha256``) with
``DEVIATIONS.md``, and the sections it reuses of study 4's plan (``backtest_results/tradeiq_supertrend/PREREG.md``:
3.3 the guard, 3.5 the warm-up rule, 3.6 joint sealing, 3.7 the data rule, 5-6 the definitions). What was built and
checked is in ``BUILD.md`` there; the commands above fill its tables. Round 1 (``bot_filters.py``, blob c764f39) is a
library here: it is imported, never edited, and none of its module attributes is rebound; its task functions read the
prepare, the trend and the filters' steps from its ``_G`` dict, which the runners here fill as round 1's own runners do.
Nothing under ``backtesting/engine/``, ``config.py`` or the live files is edited, and no study-4 port is: they are
called through their public functions only.

The bases (PREREG 1, 2)
-----------------------
Round 1's five designs as FINAL10 runs them (``B.DESIGNS``: the four tick designs on the tick engine, the Turtle on
``external.py``'s M1-bar model from 2018-01-01), and two stacked bases: gold Top 2 with round 1's ``SLOPE100-D1`` and
with ``MSD-D1`` (``BASES``). A stacked base always runs its round-1 filter, computed by ``bot_filters.FilterBook``
exactly as round 1 computed it (``FilterBook2`` hands every round-1 id to it); a variant on it ANDs its own filters
with that one: regime(T) = trend_H1(T) where every filter of the variant, and the stack's, allows that side
(``engine_vid``). The engine runs Top 2 with the id ``SLOPE100-D1&ST-H4``; the row is written as base
``xau_top2_s100``, variant ``ST-H4`` (``_rewrite``).

The filters (PREREG 3)
----------------------
31 single filters per base (``single_filters2``, the plan's table order), on round 1's closed bars (H1 and H4 bid bars
on UTC boundaries; D1 = ``external.day_bars``, a day of fewer than 360 M1 bars merged into the next), from the
symbol's first M1 bar, each value in force from the first tick at or after its bar's close (round 1's ``bar_steps``):

  | id | long allowed | short allowed |
  |---|---|---|
  | ST-{tf} | ``tradeiq3_ind_st.st`` trend +1 | trend -1 |
  | PMAX-{tf} | ``tradeiq3_ind_pmax.pmax`` dir +1 | dir -1 |
  | PPST-{tf} | ``tradeiq3_ind_ppst.ppst`` trend +1 | trend -1 |
  | AT-{tf} | ``tradeiq3_ind_at.at`` colour green (AT > AT[2]; on a tie AT[1] > AT[3]) | red (otherwise) |
  | RMI-{tf} | ``tradeiq3_ind_rmi.rmi`` state positive | negative |
  | VST-{tf} | ``tradeiq3_ind_vst.vst`` dir -1 (up, its own sign) | +1 |
  | PSX-{tf} | EMA(fast) > EMA(slow) and close > EMA(trend), H1 9/21/55, H4 and D1 13/34/89 | the mirror |
  | SMB-{tf} | ``tradeiq3_ind_smb.smb`` last break bullish (``prev_breakout_dir`` +1) | bearish (-1) |
  | E200-{tf} | close > EMA(200) of the close (first-value seed) | close below it |
  | ADX20-{tf} | ADX(14, 14) > 20 (``tradeiq2_ind_coil.adx``): both sides | the same |
  | DE50-D1 | the D1 close > its own EMA(50) | below |

There is no HMA filter: it was the Hull Suite's colour rule, and the owner dropped that script (PREREG 3.2). Every
comparison is strict; a value that does not exist allows neither side (round 1's DEVIATIONS 2): the Supertrend
lines (ST's line, PMAX's line, PPST's trailing line, VST's line and the ATR of the bar before) must exist for their
direction to count, AT's colour needs the levels it compares, RMI and SMB allow nothing before their first event. The
ports run with the scripts' defaults on the very bars of round 1 (study 4's PREREG 5.6: port A, reconciled). Volume:
gold tick volume; BTC Binance BTCUSDT (study 1's 1h klines, loaded to the market's last day, ``FilterBook2.volume``).
The VST filters are information only (never candidates, PREREG 3.2). The Turtle's seven exits (``EXITS2``) exit at the
close of the bar whose event goes against the position (ST / PMAX / PPST buy and sell, AT's BUY and SELL labels),
through ``bot_filters.turtle_exit_plan``.

The windows, the guard and the warm-up rule (PREREG 4; study 4's 3.3, 3.5, 3.6, 3.7)
-----------------------------------------------------------------------------------
* Development: round 1's 23 quarters and its five-year account (``B.DEV_WINDOWS``).
* Sealed: T0 (gold 2016Q2-Q4, BTC 2018Q2, 2018Q3 and a stub to 2018-11-13; ``T0_QUARTERS``), T1 and T2 (round 1's),
  the forward window and its two re-scores (``RESCORES``).
* The plan first (PREREG 11, step 1): every command that runs, fixes or writes anything checks that PREREG.md matches
  PREREG.md.sha256 and refuses otherwise (``require_prereg``); BUILD.md's section 1 records the sha256 checked.
* ``guard``: before BOTH freezes (this round's FINALISTS.md and study 4's, each with a matching sha256; or study 4's
  valid abandonment, ``abandoned``: study 4's own rule for the entry its ABANDONED.md names) every scored window must
  lie inside [2021-01-01, 2026-11-13) and nothing at or after 2026-11-13 is loaded (``guard_data_end``); always,
  nothing is scored before the hard floor (gold 2016-04-01, BTC 2018-04-01). Round 1's guard is open (round 1 is
  frozen), so every runner here checks first: the stage runners (``run_sec_stage2``, ``run_tick_stage2``,
  ``run_bar_stage2`` and ``TurtleRunner2``, its exit plans included), the confirmation, the exam, the base rate, the
  forward re-scores, the comparison, the page export and ``FilterBook2``'s loads. No round-1 runner is called.
* ``datacheck``: the data rule of study 4's 3.7 per sealed period (M1 bars against the mean of the same quarter of
  2019 and 2020, pro-rated; holes; the T0 prepares built and counted, nothing run). When it drops a period, each
  maximal stretch of consecutive kept periods is one continuous account with its own prepare (``stretches``).
* ``warmup``: the warm-up rule per period (``W``, the merge checks from two later starts, zero-volume runs) and the
  eligible set (4.5), written to ``BUILD.md`` before a filter's first Development run. Every warm-up and eligibility
  row records the study-4 port blob it read, like every result row (``port_blobs``); a port changed before the freeze
  makes them stale (``ports-check``), and ``warmup`` computes them again (PREREG 3.2).
* The gates of a Development run (PREREG 2, 11 step 4): no variant other than the base and the always-allow filter
  runs before its base's identity check has passed in its driver's file (``require_identity``), before this round's
  DEVIATIONS.md holds the entry of PREREG 12, item 7, and (``require_ready``) before every filter it reads has its
  warm-up rows and eligibility fixed on the port blobs of now; a filter that reads a study-4 port also needs the port
  admitted (``--ports``, its porting notes) and the entry of 12, item 6 that names the port's file. Such an entry is a
  heading or list item titled "PREREG 12, item <n>" (``_ITEM_ENTRY``).

The score, the selection and the exam (PREREG 5-7)
-------------------------------------------------
Round 1's functions, unchanged: ``B.quarter_table``, ``B.yardstick``, ``B.mark_better``, ``B.candidates``,
``B.finalists``, ``B.window_score``, ``B.exam_pass``, restricted to the eligible variants (``score_dev2``). A selection
reads only the base, the singles, the exits and the pairs that stage 2 chooses from the singles' ranking of now
(``dev_selectable2``): after a port change (PREREG 3.2) ``pairs`` refuses until ``dev`` has rerun the singles, then
runs the new stage-2 pairs and reruns every stale pair row (``run_pairs2``); a pair chosen from an earlier ranking is
listed as not chosen, never ranked; ``confirm`` reruns a stale confirmation row, a former candidate's included. The
exam (``exam_verdict2``) scores each finalist and its base on the periods the data rule keeps and at whose start every
filter it reads is warm (a stacked base's own filter included), with the words "passes", "passes (loses less)" and
"fails"; T0 is the primary exam, T1 and T2 the second use (so labelled on the primary bases), the stacked bases
information-weighted. Beside each word: the per-second scores, the share of the base's baskets the finalist does not
open, the continuous accounts (one per stretch of kept periods), the forward window's comparison, and round 1's own
``exam_verdict`` on T1 and T2 as a cross-check. The base rate (``run_baserate2``) runs every eligible single and the
always-block reference per second.

Multiple testing and the export (PREREG 9, 10)
----------------------------------------------
``multiple_testing2``: round 1's ``multiple_testing`` (SPA and White's Reality Check, the deflated Sharpe) over the
variants of a design in rounds 1 and 2 together, from both rounds' five-year daily files, and over round 2 alone; a
stacked base over its own variants, its deflated Sharpe with N over every gold Top 2 variant of both rounds.
``run_compare2`` / ``export_compare2``: the accounts of PREREG 10 and the comparison page's files of source
``bot_filters_trend`` (contract v2), after both freezes and both exams (``compare_gate2``; the export checks both
freezes and study 4's exam itself), T0's account cut to a stretch of kept periods when the data rule drops one.

What is known when (no look-ahead)
----------------------------------
Every allow value of a bar filter is a function of that bar and the bars before it (the ports' Pine semantics,
element i uses bars 0..i), used only from the first tick at or after the bar's close (``B.bar_steps``) or, on the
M1-bar model, from the first M1 bar opening at or after it; a Turtle exit is decided at its bar's close and executed
at the next M1 open (``B.turtle_exit_plan``). ``fast.prepare`` (the engine, as FINAL10 and round 1 run it) looks up
the time of the first quote at or after a window's end: it loads up to 7 days of per-second rows after the end and
keeps only the first one's time, never a price.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import importlib
import json
import math
import os
import platform
import re
import shutil
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from ..config import REPO_ROOT
from ..data import store
from . import bot_filters as B
from . import external as X
from . import tradeiq_ind as I
from . import tradeiq_market as TM

STUDY_DIR = REPO_ROOT / "backtest_results" / "bot_filters_trend"
STUDY4_DIR = REPO_ROOT / "backtest_results" / "tradeiq_supertrend"
ROUND1_DIR = B.STUDY_DIR                          # round 1's results: read, never written
PORTING_DIR = STUDY4_DIR / "porting"               # study 4's porting notes: a port is reconciled when its notes exist
SID = "bot_filters_trend"                          # the comparison page's source id (PREREG 10)
STUDY_NAME = "Entry filters on the bots' designs, round 2 (the Supertrend family)"
COMPARE_DATA = B.COMPARE_DATA
SYMBOLS = B.SYMBOLS
ACCOUNT = B.ACCOUNT
SEEDS = B.SEEDS
TFS_PREP = B.TFS_PREP
BASE, IDENTITY = B.BASE, B.IDENTITY
BLOCK = "BLOCK"                                    # the always-block reference of the base rate (PREREG 7.1)
DEV_START, DEV_END = B.DEV_START, B.DEV_END
DEV_START_S, DEV_END_S = TM.s_of(DEV_START), TM.s_of(DEV_END)
HARD_FLOOR = {"XAUUSDm": "2016-04-01", "BTCUSDm": "2018-04-01"}     # PREREG 4.3: nothing is scored before it
DAY = 86400
COLUMNS2 = list(B.COLUMNS) + ["engine_vid", "port_blobs"]
DAILY_COLUMNS = ["design", "vid", "window", "date", "equity"]
BASKET_COLUMNS = ["design", "vid", "window", "mode", "open_ms", "side"]
# PREREG 6: the code a result depends on (bot_filters2, bot_filters, the engine, study 1's files, external, final10),
# with every study-4 and study-2 port it reads (``PORT_FILES2``)
CODE_FILES2 = ("backtesting/research/bot_filters2.py", "backtesting/research/bot_filters.py",
               "backtesting/engine/fast.py", "backtesting/engine/kernels.py", "backtesting/research/tradeiq_ind.py",
               "backtesting/research/tradeiq_market.py", "backtesting/research/tradeiq.py",
               "backtesting/research/external.py", "backtesting/research/final10.py")


# ───────────────────────────── the bases (PREREG 1) ─────────────────────────────

@dataclass(frozen=True)
class Base:
    key: str
    design: str              # round 1's design (``B.DESIGNS``) the engine runs
    stack: Optional[str]     # a stacked base's round-1 filter, always on
    role: str                # "primary" | "stacked" (information-weighted, PREREG 7.3)
    name: str

    @property
    def symbol(self) -> str:
        return B.DESIGNS[self.design].symbol

    @property
    def engine(self) -> str:
        return B.DESIGNS[self.design].engine


BASES: Dict[str, Base] = {b.key: b for b in (
    Base("xau_v3lite", "xau_v3lite", None, "primary", "Gold V3-lite"),
    Base("xau_top1", "xau_top1", None, "primary", "Gold Top 1"),
    Base("xau_top2", "xau_top2", None, "primary", "Gold Top 2"),
    Base("btc_top2", "btc_top2", None, "primary", "BTC Top 2"),
    Base("btc_turtle", "btc_turtle", None, "primary", "BTC Turtle System 2 + bot votes"),
    Base("xau_top2_s100", "xau_top2", "SLOPE100-D1", "stacked", "Gold Top 2 + SLOPE100-D1"),
    Base("xau_top2_msd", "xau_top2", "MSD-D1", "stacked", "Gold Top 2 + MSD-D1"),
)}
PRIMARY = tuple(k for k, b in BASES.items() if b.role == "primary")
STACKED = tuple(k for k, b in BASES.items() if b.role == "stacked")


def base_of(key: str) -> Base:
    try:
        return BASES[key]
    except KeyError:
        raise ValueError(f"unknown base {key!r} (one of {', '.join(BASES)})") from None


# ───────────────────────────── the windows (PREREG 4.1, 4.2) ─────────────────────────────

Window = B.Window


def _periods(stage: str, edges: Sequence[str], names: Sequence[str]) -> Tuple[Window, ...]:
    return tuple(Window(stage, stage.upper(), n, a, z) for n, a, z in zip(names, edges[:-1], edges[1:]))


# T0, the primary exam: never scored by any study (PREREG 4.2)
T0_QUARTERS: Dict[str, Tuple[Window, ...]] = {
    "XAUUSDm": _periods("t0", ["2016-04-01", "2016-07-01", "2016-10-01", "2017-01-01"],
                        ["2016Q2", "2016Q3", "2016Q4"]),
    "BTCUSDm": _periods("t0", ["2018-04-01", "2018-07-01", "2018-10-01", "2018-11-13"],
                        ["2018Q2", "2018Q3", "T0-stub"]),
}
T0_CONT: Dict[str, Window] = {s: Window("t0", "T0", "T0", q[0].start, q[-1].end, True) for s, q in T0_QUARTERS.items()}
# the forward re-scores, fixed now (PREREG 4.2): run at the first store refresh whose data end is at or after their end
RESCORES: Dict[str, Window] = {n: Window("rescore", n, n, B.FORWARD_START, z, True)
                               for n, z in (("fwd-1", "2027-02-13"), ("fwd-2", "2027-05-13"))}
# the accounts of PREREG 10: 8y, 5y, new per second (one 8-year prepare), T0 continuous per second, 1y on raw ticks
COMPARE_SEC = B.COMPARE_SEC
COMPARE_1Y = B.COMPARE_1Y
COMPARE_T0: Dict[str, Window] = {s: Window("compare", "t0", "t0", w.start, w.end, True) for s, w in T0_CONT.items()}
COMPARE_SAMPLE = {"8y": "mixed", "5y": "in", "new": "out", "t0": "out", "1y": "in"}    # PREREG 10


def exam_windows2(symbol: str) -> Dict[str, Tuple[Tuple[Window, ...], Window]]:
    """The sealed windows of a symbol in their order: T0 (primary), T1 (second use), and T2 for gold (second use)."""
    out = {"t0": (T0_QUARTERS[symbol], T0_CONT[symbol]), "t1": (B.T1_QUARTERS, B.T1_CONT)}
    if symbol.startswith("XAU"):
        out["t2"] = (B.T2_QUARTERS, B.T2_CONT)
    return out


def required_windows(key: str) -> Tuple[str, ...]:
    """The windows a base's finalists must pass (PREREG 7.2): T0 and T1, and T2 on gold; a stacked base is judged on
    T0 (and the forward window) only, its T1 and T2 are information (7.3)."""
    b = base_of(key)
    if b.role == "stacked":
        return ("t0",)
    return tuple(exam_windows2(b.symbol))


def compare_windows(symbol: str, rule: Optional[pd.DataFrame] = None) -> Tuple[Window, ...]:
    """The accounts of PREREG 10 in their order: 8y, 5y, new, T0, 1y. With the data rule (PREREG 4.2), T0's account is
    cut to the longest stretch of consecutive kept T0 periods (``compare_t0``), and left out when none is kept."""
    t0 = COMPARE_T0[symbol] if rule is None else compare_t0(symbol, rule)
    return COMPARE_SEC + ((t0,) if t0 is not None else ()) + (COMPARE_1Y,)


# ───────────────────────────── the guard (PREREG 4.3, 8; study 4's 3.3) ─────────────────────────────

class SealedWindowError(PermissionError):
    """A run reached a sealed window, or data past 2026-11-13, before both freezes, or a bar before the hard floor."""


class Abandoned(PermissionError):
    """This round is abandoned (its ABANDONED.md exists): it runs no sealed window."""


def _hash_ok(folder: Path, name: str) -> bool:
    """``name`` and ``name.sha256`` exist in ``folder`` and the hash matches."""
    try:
        body = (Path(folder) / name).read_bytes()
        want = (Path(folder) / f"{name}.sha256").read_text(encoding="utf-8").split()
    except OSError:
        return False
    return bool(want) and hashlib.sha256(body).hexdigest() == want[0].strip().lower()


def frozen(study_dir: Optional[Path] = None) -> bool:
    """This round's FINALISTS.md with a matching sha256."""
    return _hash_ok(Path(STUDY_DIR if study_dir is None else study_dir), "FINALISTS.md")


def study4_frozen() -> bool:
    """Study 4's FINALISTS.md with a matching sha256."""
    return _hash_ok(Path(STUDY4_DIR), "FINALISTS.md")


# study 4's reading of an ABANDONED.md (``tradeiq3_market.abandoned_entry`` and ``_has_entry``), the same expressions,
# so that the two jointly sealed studies always agree on whether a seal is open (PREREG 4.3; study 4's 3.3)
_ENTRY_LINE = re.compile(r"^\s*(?:the\s+)?(?:DEVIATIONS\.md\s+)?entry\s*:\s*(\S.*?)\s*$", re.IGNORECASE)
_ITEM_HEAD = re.compile(r"^[\s#*+\-]*")


def abandoned_entry(folder: Path) -> Optional[str]:
    """The DEVIATIONS.md entry a folder's ABANDONED.md names: the label on its first line ``Entry: <label>`` (or
    ``DEVIATIONS.md entry: <label>``), with quotes, backticks and stars stripped; None without the file or the line."""
    try:
        text = (Path(folder) / "ABANDONED.md").read_text(encoding="utf-8")
    except OSError:
        return None
    for line in text.splitlines():
        m = _ENTRY_LINE.match(line)
        if m:
            label = m.group(1).strip().strip("`'\"*").strip()
            return label or None
    return None


def has_entry(deviations: str, label: str) -> bool:
    """A heading or an item of DEVIATIONS.md begins with ``label`` (list marks, '#' and '**' set aside), followed by
    the end of the line or by a character that is not a letter or a digit. A mention inside an entry's text is not an
    entry."""
    for line in deviations.splitlines():
        body = _ITEM_HEAD.sub("", line, count=1)
        if body.startswith(label) and (len(body) == len(label) or not body[len(label)].isalnum()):
            return True
    return False


def abandoned(folder: Path) -> bool:
    """
    A study's valid abandonment (study 4's PREREG 3.3; PREREG 4.3: "it checks that the hash matches and that the named
    entry exists"): ABANDONED.md and ABANDONED.md.sha256 match, and the DEVIATIONS.md entry named on ABANDONED.md's
    first ``Entry: <label>`` line exists in that folder's DEVIATIONS.md (``has_entry``). Study 4's own rule, exactly.
    """
    folder = Path(folder)
    if not _hash_ok(folder, "ABANDONED.md"):
        return False
    label = abandoned_entry(folder)
    if label is None:
        return False
    try:
        dev = (folder / "DEVIATIONS.md").read_text(encoding="utf-8")
    except OSError:
        return False
    return has_entry(dev, label)


def sealed_open() -> bool:
    """
    The sealed windows open when this round and study 4 are both frozen (PREREG 8). If study 4 is validly abandoned,
    this round needs only its own freeze. While this round's own ABANDONED.md exists it opens nothing: an abandoned
    study runs no exam.
    """
    if (Path(STUDY_DIR) / "ABANDONED.md").exists():
        return False
    return frozen() and (study4_frozen() or abandoned(STUDY4_DIR))


def _why_shut() -> str:
    parts = []
    if (Path(STUDY_DIR) / "ABANDONED.md").exists():
        parts.append(f"{Path(STUDY_DIR) / 'ABANDONED.md'} exists (this round is abandoned)")
    if not frozen():
        parts.append(f"{Path(STUDY_DIR) / 'FINALISTS.md'} with a matching sha256 does not exist")
    if not (study4_frozen() or abandoned(STUDY4_DIR)):
        parts.append(f"{Path(STUDY4_DIR) / 'FINALISTS.md'} with a matching sha256 does not exist (nor a valid "
                     "ABANDONED.md of study 4)")
    return "; ".join(parts)


def guard(symbol: str, start, end, what: str) -> None:
    """
    THE check of every scored window (PREREG 4.3). Always: nothing before the symbol's hard floor (gold 2016-04-01,
    BTC 2018-04-01). Before both freezes: the window must lie inside [2021-01-01, 2026-11-13), base designs included.
    Every violation raises ``SealedWindowError``.
    """
    if symbol not in HARD_FLOOR:
        raise ValueError(f"{what}: unknown symbol {symbol!r}")
    a, z = TM.s_of(start), TM.s_of(end)
    if not a < z:
        raise ValueError(f"{what}: empty window {start} .. {end}")
    if a < TM.s_of(HARD_FLOOR[symbol]):
        raise SealedWindowError(f"{what}: {TM.utc(a)} is before {symbol}'s hard floor {HARD_FLOOR[symbol]} "
                                "(PREREG 4.3)")
    if (a < DEV_START_S or z > DEV_END_S) and not sealed_open():
        raise SealedWindowError(f"{what}: {TM.utc(a)} .. {TM.utc(z)} is outside [{DEV_START}, {DEV_END}) and the "
                                f"sealed windows are shut: {_why_shut()} (PREREG 4.3, 8)")


def guard_data_end(end, what: str) -> None:
    """Before both freezes nothing at or after 2026-11-13 00:00 UTC is loaded (PREREG 4.3)."""
    if TM.s_of(end) > DEV_END_S and not sealed_open():
        raise SealedWindowError(f"{what}: data to {end} reaches past {DEV_END} before both freezes: {_why_shut()}")


def guard_windows(symbol: str, windows: Iterable[Window], what: str) -> None:
    """``guard`` on every window and ``guard_data_end`` on the latest end, before anything is read."""
    ws = list(windows)
    for w in ws:
        guard(symbol, w.start, w.end, f"{what} {w.name}")
    if ws:
        guard_data_end(B._latest(*(w.end for w in ws)), what)


class PlanNotFrozen(PermissionError):
    """This round's PREREG.md is missing, or differs from PREREG.md.sha256: nothing runs (PREREG 11, step 1)."""


def prereg_frozen() -> bool:
    """This round's plan, PREREG.md, with a matching PREREG.md.sha256 (PREREG 11, step 1: the plan is frozen first)."""
    return _hash_ok(Path(STUDY_DIR), "PREREG.md")


def require_prereg(what: str) -> str:
    """
    PREREG 11, step 1 (the plan is frozen before step 2's identity checks) and BUILD.md's first paragraph: every command
    that runs, fixes or writes anything checks first that PREREG.md matches PREREG.md.sha256, and refuses otherwise
    (``PlanNotFrozen``). The checked sha256 is written once into BUILD.md's section 1 (block ``prereg``). Returns it.
    """
    if not prereg_frozen():
        raise PlanNotFrozen(f"{what}: {Path(STUDY_DIR) / 'PREREG.md'} is missing or does not match PREREG.md.sha256: "
                            "the plan is frozen before any work (PREREG 11, step 1)")
    digest = hashlib.sha256((Path(STUDY_DIR) / "PREREG.md").read_bytes()).hexdigest()
    build = Path(STUDY_DIR) / "BUILD.md"
    if build.exists() and digest not in block_text("prereg"):
        when = f"{pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%M}"
        write_block("prereg", f"`PREREG.md` has sha256 `{digest}`, the value in `PREREG.md.sha256`. `bot_filters2` "
                              "checks it before every command that runs, fixes or writes anything and refuses on a "
                              f"mismatch; first checked by `{what}` on {when} UTC.")
    return digest


# ───────────────────────────── the registry (PREREG 3.2-3.5) ─────────────────────────────

FILTER_TFS = B.FILTER_TFS                          # H1, H4, D1
TM_TF = B.TM_TF
# the families of PREREG 3.2 in its table order (DE50 on D1 only)
FAMILIES2 = ("ST", "PMAX", "PPST", "AT", "RMI", "VST", "PSX", "SMB", "E200", "ADX20", "DE50")
D1_ONLY = ("DE50",)
# the study-4 port (module key) each family reads (study 4's PREREG 1.1); the others read study 1 or study 2
PORT_OF = {"ST": "st", "PMAX": "pmax", "PPST": "ppst", "AT": "at", "RMI": "rmi", "VST": "vst", "SMB": "smb"}
PORT_MODULES = {k: f"tradeiq3_ind_{k}" for k in sorted(set(PORT_OF.values()))}
STUDY2_PORTS = {"ADX20": "tradeiq2_ind_coil", "MSD": "tradeiq2_ind_msd"}
PORT_FILES2 = tuple(f"backtesting/research/{m}.py" for m in PORT_MODULES.values()) + \
    tuple(f"backtesting/research/{m}.py" for m in STUDY2_PORTS.values())
INFO_ONLY = ("VST",)                               # the licence: never candidates (PREREG 3.2)
VOLUME_FAMILIES = ("RMI", "AT", "VST")             # BTC: Binance volume (PREREG 3.1)
PSX_LENGTHS = {"H1": (9, 21, 55), "H4": (13, 34, 89), "D1": (13, 34, 89)}   # PS's Auto preset (study 4's 6.4)
E200_LENGTH, DE50_LENGTH = 200, 50
ADX_LEVEL, ADX_LENGTHS = 20.0, (14, 14)
# the Turtle's exits (PREREG 3.4): the family's event against the position on that timeframe
EXITS2 = ("X-ST-H4", "X-ST-D1", "X-PMAX-H4", "X-PMAX-D1", "X-PPST-H4", "X-PPST-D1", "X-AT-D1")


class PortMissing2(ImportError):
    """A study-4 port is not importable."""


@dataclass(frozen=True)
class Filter2:
    family: str
    tf: str

    @property
    def fid(self) -> str:
        return f"{self.family}-{self.tf}"

    @property
    def port(self) -> Optional[str]:
        return PORT_OF.get(self.family)


def single_filters2() -> List[Filter2]:
    """The 31 single filters of PREREG 3.2, in its table order (no HMA filter: it was the Hull Suite's colour rule,
    dropped with that script, PREREG 3.2)."""
    return [Filter2(fam, tf) for fam in FAMILIES2 for tf in (("D1",) if fam in D1_ONLY else FILTER_TFS)]


SINGLE_IDS2: Tuple[str, ...] = tuple(f.fid for f in single_filters2())
_BY_ID2 = {f.fid: f for f in single_filters2()}


def filter_of2(fid: str) -> Filter2:
    try:
        return _BY_ID2[fid]
    except KeyError:
        raise ValueError(f"unknown round-2 filter {fid!r}") from None


def is_round2(fid: str) -> bool:
    return fid in _BY_ID2


def exit_parts(exit_id: str) -> Tuple[str, str]:
    """``X-ST-H4`` -> (``ST``, ``H4``)."""
    if exit_id not in EXITS2:
        raise ValueError(f"unknown round-2 exit {exit_id!r}")
    _, fam, tf = exit_id.split("-")
    return fam, tf


def pair_vid2(a: str, b: str) -> str:
    """One name per pair: ``A&B`` with A and B in PREREG 3.2's table order (round 1's ``pair_vid`` orders by its own
    ids, PREREG 3.3)."""
    ia, ib = SINGLE_IDS2.index(a), SINGLE_IDS2.index(b)
    if ia == ib:
        raise ValueError(f"a pair needs two filters: {a}")
    return f"{a}&{b}" if ia < ib else f"{b}&{a}"


def check_vids2(vids: Iterable[str]) -> None:
    """Every id is the base, the identity filter, the always-block reference, a round-2 single, a pair of two
    round-2 singles in table order, or a Turtle exit of EXITS2."""
    for v in vids:
        var = B.Variant(v)
        if v == BLOCK or var.kind in ("base", "identity"):
            continue
        if var.kind == "exit":
            exit_parts(var.exit)
            continue
        for f in var.fids:
            filter_of2(f)
        if var.kind == "pair":
            if len(var.fids) != 2 or v != pair_vid2(*var.fids):
                raise ValueError(f"{v}: a pair is two round-2 filters in the plan's table order")


def vid_families(vid: str) -> Tuple[str, ...]:
    """The round-2 families a variant reads (an exit: its family)."""
    v = B.Variant(vid)
    if v.kind == "exit":
        return (exit_parts(v.exit)[0],)
    if vid == BLOCK or v.kind in ("base", "identity"):
        return ()
    return tuple(filter_of2(f).family for f in v.fids)


def vid_ports(vid: str) -> Tuple[str, ...]:
    """The study-4 ports (module keys) a variant reads."""
    return tuple(sorted({PORT_OF[f] for f in vid_families(vid) if f in PORT_OF}))


def is_info_only(vid: str) -> bool:
    return any(f in INFO_ONLY for f in vid_families(vid))


def stage1_vids2(key: str, ports: Optional[Iterable[str]] = None) -> List[str]:
    """
    Stage 1 of a base: the base, the identity filter (primary bases; a stacked base's identity is check 2 against
    round 1's rows, PREREG 2), the 31 singles and, for the Turtle, its seven exits. ``ports``: the admitted study-4
    ports; rows that read another port are left out (PREREG 3.2). None: every port.
    """
    b = base_of(key)
    out = [BASE] + ([IDENTITY] if b.role == "primary" else []) + list(SINGLE_IDS2)
    if b.engine == "bars":
        out += [f"EXIT:{e}" for e in EXITS2]
    if ports is None:
        return out
    ok = set(ports)
    return [v for v in out if set(vid_ports(v)) <= ok]


def engine_vid(key: str, vid: str) -> str:
    """
    The id the engine runs for a base's variant (``B._regime_of`` ANDs its filters): on a stacked base the stack's
    round-1 filter comes first and is ANDed with the variant's (the base itself is the stack alone, and so is its
    identity filter); elsewhere the variant itself.
    """
    b = base_of(key)
    if b.stack is None:
        return vid
    v = B.Variant(vid)
    if v.kind in ("base", "identity"):
        return b.stack
    if v.kind == "exit":
        raise ValueError(f"{key}: a stacked base has no exits")
    return f"{b.stack}&{vid}"


# ───────────────────────────── the warm-up formula (study 4's PREREG 3.5 part 1; PREREG 4.4) ─────────────────

def wilder_tail(n: int) -> int:
    """The bars a Wilder average's start needs to fall below 1% of its weight: ceil(ln 0.01 / ln(1 - 1/n))."""
    return int(math.ceil(math.log(0.01) / math.log(1.0 - 1.0 / n) - 1e-12))


def ema_tail(n: int) -> int:
    """The same for an EMA: alpha = 2 / (n + 1)."""
    return int(math.ceil(math.log(0.01) / math.log(1.0 - 2.0 / (n + 1.0)) - 1e-12))


def warm_bars(family: str, tf: str) -> int:
    """
    W of a family on a timeframe (study 4's PREREG 3.5 table; PREREG 4.5): the larger of the first valid bar F and,
    for every exponential or Wilder average inside it, its first bar plus its tail.
    """
    if family in ("ST", "PMAX", "PPST"):            # ATR(10) from bar 9 (PMAX's EMA(10) of hl2: 23)
        return max(9 + wilder_tail(10), ema_tail(10) if family == "PMAX" else 0)
    if family == "AT":                              # the line from bar 14 (an SMA ATR); the colour reads AT[3]
        return 17
    if family == "RMI":                             # RSI(14) from bar 14 (its EMA(5): 12)
        return max(14 + wilder_tail(14), ema_tail(5))
    if family == "VST":                             # the spec's first bar free of warm-up artefacts (ATR(10): 53)
        return max(117, 9 + wilder_tail(10))
    if family == "PSX":
        return max(ema_tail(n) for n in PSX_LENGTHS[tf])
    if family == "SMB":                             # the first confirmable swing (pivots 25 / 25)
        return 50
    if family == "E200":
        return ema_tail(E200_LENGTH)
    if family == "ADX20":                           # ADX from bar 27
        return 27 + wilder_tail(ADX_LENGTHS[1])
    if family == "DE50":
        return ema_tail(DE50_LENGTH)
    raise ValueError(family)


# PREREG 4.4: the series with path memory get the merge check; the volume windows of the zero-volume rule
MEMORY = tuple(PORT_OF)
ZERO_VOLUME_RUN = {"VST": 10, "RMI": 14, "AT": 14}
MERGE_OFFSETS = {"t0": (7,), "t1": (182, 7), "t2": (182, 7)}     # calendar days after the data start (4.4)
# a stacked base's own round-1 filter (PREREG 7.3): SLOPE100-D1 needs 104 D1 bars (an SMA: exact once full);
# MSD-D1 reads the dashboard's weekly row, first ready on gold on 2017-01-21 (study 2's DEVIATIONS MSD-P4)
STACK_WARMUP = {"SLOPE100-D1": dict(tf="D1", W=104, ready=None, memory=False),
                "MSD-D1": dict(tf="D1", W=0, ready={"XAUUSDm": "2017-01-21"}, memory=True)}


def item_warm_bars(item: str) -> int:
    """W of a filter id, a Turtle exit or a stack filter."""
    if item in STACK_WARMUP:
        return int(STACK_WARMUP[item]["W"])
    if item in EXITS2:
        fam, tf = exit_parts(item)
        return warm_bars(fam, tf)
    f = filter_of2(item)
    return warm_bars(f.family, f.tf)


def item_tf(item: str) -> str:
    if item in STACK_WARMUP:
        return STACK_WARMUP[item]["tf"]
    if item in EXITS2:
        return exit_parts(item)[1]
    return filter_of2(item).tf


def item_family(item: str) -> str:
    if item in STACK_WARMUP:
        return item.split("-")[0]
    if item in EXITS2:
        return exit_parts(item)[0]
    return filter_of2(item).family


def item_memory(item: str) -> bool:
    if item in STACK_WARMUP:
        return bool(STACK_WARMUP[item]["memory"])
    return item_family(item) in MEMORY


# ───────────────────────────── FilterBook2: the filters' values ─────────────────────────────

def _port_module(key: str):
    try:
        return importlib.import_module(f"backtesting.research.{PORT_MODULES[key]}")
    except ImportError as e:
        raise PortMissing2(f"study 4's port {key} (backtesting/research/{PORT_MODULES[key]}.py) is not importable: "
                           f"{e}") from e


def _finite(x) -> np.ndarray:
    return np.isfinite(np.asarray(x, np.float64))


def port_run(key: str, o, h, l, c, v) -> Dict[str, np.ndarray]:
    """One study-4 port on one chart's bars with the script's defaults (study 4's PREREG 6)."""
    M = _port_module(key)
    if key == "st":
        return M.st(o, h, l, c)
    if key == "pmax":
        return M.pmax(o, h, l, c)
    if key == "ppst":
        return M.ppst(o, h, l, c)
    if key == "at":
        return M.at(o, h, l, c, v)
    if key == "rmi":
        return M.rmi(o, h, l, c, v)
    if key == "vst":
        return M.vst(o, h, l, c, v)
    if key == "smb":
        return M.smb(o, h, l, c)
    raise ValueError(key)


def port_sides(family: str, out: Dict[str, np.ndarray]) -> Tuple[np.ndarray, np.ndarray]:
    """
    A port family's allow pair from the port's output (PREREG 3.2). A direction counts only where the values it was
    compared with exist (round 1's DEVIATIONS 2): the Supertrend line of the bar (VST: also the previous bar's ATR,
    its own warm-up test); AT's colour where AT and AT[2] exist, and AT[1], AT[3] too on a tie.
    """
    with np.errstate(invalid="ignore"):
        if family in ("ST", "PMAX", "PPST", "VST"):
            line, d = {"ST": ("line", "trend"), "PMAX": ("pmax", "dir"), "PPST": ("tsl", "trend"),
                       "VST": ("st", "dir")}[family]
            valid = _finite(out[line])
            sign = np.asarray(out[d], np.int64)
            if family == "VST":
                valid &= _finite(I.hist(np.asarray(out["atr"], np.float64), 1))
                sign = -sign                                 # VST's own sign: -1 is up (study 4's 6.7)
            return valid & (sign == 1), valid & (sign == -1)
        if family == "AT":
            at = np.asarray(out["at"], np.float64)
            at2 = np.asarray(out["at2"], np.float64)
            at1, at3 = I.hist(at, 1), I.hist(at, 3)
            valid = _finite(at) & _finite(at2) & ((at != at2) | (_finite(at1) & _finite(at3)))
            col = np.asarray(out["color"], np.int64)
            return valid & (col == 1), valid & (col == -1)
        if family == "RMI":
            return np.asarray(out["positive"], bool).copy(), np.asarray(out["negative"], bool).copy()
        if family == "SMB":
            d = np.asarray(out["prev_breakout_dir"], np.int64)
            return d == 1, d == -1
    raise ValueError(family)


def exit_events(family: str, out: Dict[str, np.ndarray]) -> Tuple[np.ndarray, np.ndarray]:
    """(exit a long, exit a short) per bar: the script's sell / buy event (AT: its SELL / BUY label), PREREG 3.4."""
    if family == "AT":
        return np.asarray(out["SELL"], bool).copy(), np.asarray(out["BUY"], bool).copy()
    if family in ("ST", "PMAX", "PPST"):
        return np.asarray(out["sell"], bool).copy(), np.asarray(out["buy"], bool).copy()
    raise ValueError(family)


class FilterBook2(B.FilterBook):
    """
    Round 1's ``FilterBook`` (the same M1 bars from the symbol's first bar, the same H1 / H4 / D1 bars) with the
    round-2 families on top. ``line`` and ``sides`` answer the new names and hand every round-1 name to round 1's
    code, so a stacked base's filter is computed exactly as round 1 computed it; ``steps`` and ``masks`` AND the
    parts of an ``&``-id across the two rounds. ``end`` past 2026-11-13 needs both freezes (``guard_data_end``).
    """

    def __init__(self, symbol: str, end: str = DEV_END, store_dir: Path = store.DEFAULT_STORE_DIR,
                 history_from: Optional[str] = None):
        guard_data_end(end, f"{symbol} round-2 filter bars")
        super().__init__(symbol, end, store_dir, history_from)
        self.store_dir = Path(store_dir)
        self._ports: Dict[Tuple[str, str, int], Dict[str, np.ndarray]] = {}
        self._volume: Dict[str, np.ndarray] = {}

    # the data the ports read

    @property
    def data_start_s(self) -> int:
        return int(self.mk.t[0])

    def volume(self, tf: str) -> np.ndarray:
        """The volume a port reads on ``tf``: gold tick volume (the sum of the M1 tick counts); BTC Binance BTCUSDT
        (study 1's 1h klines on our 1H bars, 4H and 1D their sums; an hour without a kline is 0), loaded to the
        market's last day so that no hour after the klines' default last day reads as an outage (study 4's 2.3)."""
        if tf not in self._volume:
            b = self.bars(tf)
            if self.symbol.startswith("BTC"):
                self._klines()
                v = np.asarray(TM.binance_volume(self.mk, TM_TF[tf])[0], np.float64)
            else:
                v = np.asarray(b.vol, np.float64)
            if len(v) != len(b):
                raise AssertionError(f"{tf}: {len(v)} volumes for {len(b)} bars")
            self._volume[tf] = v
        return self._volume[tf]

    def _klines(self) -> None:
        if self.mk._binance is not None:
            return
        last_day = str(TM.utc(int(self.mk.t[-1])).date())
        self.mk._binance = TM.load_binance(end=self.mk.end_s, start=(int(self.mk.t[0]) // 3600) * 3600,
                                           last_day=B._latest(TM.BINANCE_LAST_DAY, last_day))

    def port(self, tf: str, key: str, start: int = 0) -> Dict[str, np.ndarray]:
        """A study-4 port on the bars of ``tf`` from bar ``start`` on (0: the data start; a later start is run B of
        a merge check), cached."""
        k = (tf, key, int(start))
        if k not in self._ports:
            b = self.bars(tf)
            s = slice(int(start), None)
            v = self.volume(tf)[s] if key in ("at", "rmi", "vst") else None
            self._ports[k] = port_run(key, b.o[s], b.h[s], b.l[s], b.c[s], v)
        return self._ports[k]

    # lines and sides

    def line(self, tf: str, name: str) -> np.ndarray:
        """The round-2 lines (``E200``, ``DE50``, ``ADX``, ``PSX``) per bar of ``tf``; every other name is
        round 1's (``bot_filters.FilterBook.line``)."""
        if name not in ("E200", "DE50", "ADX", "PSX"):
            return super().line(tf, name)
        key = (tf, name)
        if key not in self._lines:
            b = self.bars(tf)
            c = np.asarray(b.c, np.float64)
            if name == "E200":
                v = I.ema(c, E200_LENGTH, seed="first")
            elif name == "DE50":
                v = I.ema(c, DE50_LENGTH, seed="first")
            elif name == "ADX":
                from . import tradeiq2_ind_coil as COIL
                v = np.asarray(COIL.adx(b.h, b.l, c, *ADX_LENGTHS), np.float64)
            else:
                v = psx_state(c, *PSX_LENGTHS[tf]).astype(np.float64)
            if len(v) != len(b):
                raise AssertionError(f"{name} on {tf}: {len(v)} values for {len(b)} bars")
            self._lines[key] = v
        return self._lines[key]

    def family_sides(self, family: str, tf: str) -> Tuple[np.ndarray, np.ndarray]:
        """The allow pair of a round-2 family on every bar of ``tf`` (PREREG 3.2), complete or not."""
        c = np.asarray(self.bars(tf).c, np.float64)
        with np.errstate(invalid="ignore"):
            if family in PORT_OF:
                return port_sides(family, self.port(tf, PORT_OF[family]))
            if family == "PSX":
                s = self.line(tf, "PSX")
                return s == 1, s == -1
            if family in ("E200", "DE50"):
                e = self.line(tf, family)
                return c > e, c < e
            if family == "ADX20":
                a = self.line(tf, "ADX") > ADX_LEVEL
                return a, a.copy()
        raise ValueError(family)

    def sides(self, fid: str) -> B.BarSides:
        """The closed-bar allow pair of a filter: round 2's (complete bars only, as round 1's), the always-block
        reference, or round 1's own ``sides``."""
        if fid in self._sides:
            return self._sides[fid]
        if fid == BLOCK:
            b = self.bars("D1")
            keep = np.asarray(b.complete, bool)
            n = int(keep.sum())
            s = B.BarSides(np.asarray(b.tc, np.int64)[keep], np.zeros(n, bool), np.zeros(n, bool))
            self._sides[fid] = s
            return s
        if not is_round2(fid):
            return super().sides(fid)
        f = filter_of2(fid)
        b = self.bars(f.tf)
        al, ash = self.family_sides(f.family, f.tf)
        keep = np.asarray(b.complete, bool)
        s = B.BarSides(np.asarray(b.tc, np.int64)[keep], np.asarray(al, bool)[keep], np.asarray(ash, bool)[keep])
        self._sides[fid] = s
        return s

    def steps(self, fid: str, t_ms: np.ndarray) -> B.Steps:
        """A filter or an ``&``-id on a prepare's rows (the tick engine): each part from the first row at or after
        its bar's close (``B.bar_steps``), round-1 parts by round 1's ``steps``; the parts ANDed."""
        out = None
        for p in fid.split("&"):
            st = B.bar_steps(t_ms, self.sides(p)) if (p == BLOCK or is_round2(p)) else super().steps(p, t_ms)
            out = st if out is None else B.and_steps(out, st)
        return out

    def masks(self, fid: str, T_s) -> Tuple[np.ndarray, np.ndarray]:
        """A filter or an ``&``-id at times ``T_s`` (UTC s) on the M1-bar model: the last bar closed at or before T."""
        T_s = np.asarray(T_s, np.int64)
        al = np.ones(len(T_s), bool)
        ash = al.copy()
        for p in fid.split("&"):
            l1, s1 = self.sides(p).at(T_s) if (p == BLOCK or is_round2(p)) else super().masks(p, T_s)
            al &= l1
            ash &= s1
        return al, ash


def psx_state(c, fast_n: int, slow_n: int, trend_n: int) -> np.ndarray:
    """PS's trend state (study 4's 6.4, the script's ``trendDir``): +1 when EMA(fast) > EMA(slow) and the close >
    EMA(trend), -1 for the mirror, else 0; EMAs of the close seeded with the first value (``tradeiq_ind.ema``)."""
    c = np.asarray(c, np.float64)
    ef, es, et = (I.ema(c, n, seed="first") for n in (fast_n, slow_n, trend_n))
    with np.errstate(invalid="ignore"):
        return np.where((ef > es) & (c > et), 1, np.where((ef < es) & (c < et), -1, 0)).astype(np.int8)


def exit_flags2(book: FilterBook2, exit_id: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(close times, exit a long, exit a short) of one Turtle exit on its timeframe's complete bars (PREREG 3.4)."""
    fam, tf = exit_parts(exit_id)
    b = book.bars(tf)
    xl, xs = exit_events(fam, book.port(tf, PORT_OF[fam]))
    keep = np.asarray(b.complete, bool)
    return np.asarray(b.tc, np.int64)[keep], xl[keep], xs[keep]


# ───────────────────────────── the code a row depends on (PREREG 3.2, 6) ─────────────────────────────

def blob_id(path: Path) -> str:
    return B.blob_id(path)


_BLOB_CACHE: Dict[Tuple[str, float, int], str] = {}


def _module_blob(module: str) -> str:
    """The git blob id of a module of ``backtesting/research`` (cached on the file's mtime and size)."""
    p = REPO_ROOT / "backtesting" / "research" / f"{module}.py"
    st = p.stat()
    k = (module, st.st_mtime, st.st_size)
    if k not in _BLOB_CACHE:
        _BLOB_CACHE[k] = blob_id(p)
    return _BLOB_CACHE[k]


def _port_blob(key: str) -> str:
    """The git blob id of a study-4 port."""
    return _module_blob(PORT_MODULES[key])


def port_blobs(vid: str) -> str:
    """The git blob ids of the study-4 ports a variant reads (``st=0123abc...;...``, 12 hex digits each), recorded on
    every row so that a port changed after a row read it makes that row stale (PREREG 3.2: it is rerun)."""
    return ";".join(f"{k}={_port_blob(k)[:12]}" for k in vid_ports(vid))


# the study-2 port whose code a stacked base's merge check runs (round 1's FilterBook computes MSD-D1 with it)
STACK_PORTS = {"MSD-D1": ("msd", STUDY2_PORTS["MSD"])}


def item_blobs(item: str) -> str:
    """The same for an item of the warm-up rule, the port code its rows were computed with: a round-2 filter's or a
    Turtle exit's study-4 port (``st=...``); for MSD-D1, study 2's MSD port (``msd=...``), which its merge check runs;
    '' for SLOPE100-D1 (an SMA, no merge check) and for the families that read no port (E200, DE50, PSX: study 1's
    EMAs; ADX20: W counts only). Only study 4's ports may change before this round's freeze (3.2); study 2's are
    frozen files, recorded in FINALISTS.md and checked by the exam (``check_frozen_code``)."""
    if item in STACK_WARMUP:
        key, module = STACK_PORTS.get(item, ("", ""))
        return f"{key}={_module_blob(module)[:12]}" if module else ""
    return port_blobs(f"EXIT:{item}" if item in EXITS2 else item)


def _blob_text(x) -> str:
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else str(x)


def stale_rows(rows: pd.DataFrame) -> pd.DataFrame:
    """The rows whose recorded port blobs are not those of the ports now (PREREG 3.2)."""
    if rows.empty or "port_blobs" not in rows:
        return rows.iloc[0:0]
    want = {v: port_blobs(v) for v in set(rows["vid"].astype(str))}
    got = rows["port_blobs"].map(_blob_text)
    return rows[[g != want[v] for v, g in zip(rows["vid"].astype(str), got)]]


def _done2(rows: pd.DataFrame, windows: Sequence[Window], mode: str, seeds: Sequence[int] = (0,)) -> set:
    """Variants with a row for every window and seed, read with the study-4 ports of now (stale rows run again)."""
    if rows.empty:
        return set()
    bad = stale_rows(rows)
    fresh = rows.drop(index=bad.index) if len(bad) else rows
    return B._done(fresh, windows, mode, seeds)


def _rewrite(key: str, row: dict, vid: str, eng: str) -> dict:
    """A row of round 1's task functions as this round's: the base's key, the round-2 id, the engine's id and the
    port blobs."""
    r = dict(row)
    r.update(design=key, vid=vid, kind=B.Variant(vid).kind, engine_vid=eng, port_blobs=port_blobs(vid))
    return r


# ───────────────────────────── the runners (PREREG 2, 4; round 1's task functions) ─────────────────────────────

def _prepare(symbol, start, end, tfs, mode="sec", store_dir: Path = store.DEFAULT_STORE_DIR):
    """``fast.prepare`` (one hook: tests replace it with a synthetic stand-in)."""
    from ..engine import fast
    return fast.prepare(symbol, start, end, list(tfs), mode=mode, store_dir=store_dir)


def _engine_run(cfg, prep, light: bool = False, regime=None):
    from ..engine import fast
    return fast.run(cfg, prep, light=light, regime=regime)


_trend = B.trend_series
_warm = B._warm_kernel
SEC_TASK = B._sec_task
TICK_TASK = B._tick_task


def _basket_rows(vid: str, window: str, mode: str, open_ms, sides) -> List[dict]:
    """A run's baskets as rows; a run without a basket leaves one row with ``open_ms`` -1 (so that it is done)."""
    rows = [dict(vid=vid, window=window, mode=mode, open_ms=int(t), side=str(s)) for t, s in zip(open_ms, sides)]
    return rows or [dict(vid=vid, window=window, mode=mode, open_ms=-1, side="")]


def _basket_task(task: tuple) -> dict:
    """The baskets (open time, side) of one variant per window, from the per-second prepare in ``B._G``: the share
    of the base's baskets a finalist does not open (PREREG 7.1). Light runs; nothing else is kept."""
    key, vid, eng, windows = task
    out = []
    for w in windows:
        res = _engine_run(B.design_cfg(key, w.start, w.end), B._G["prep"], light=True,
                          regime=B._regime_of(key, eng))
        b = res.baskets
        ms = (pd.to_datetime(b["open_time"]).astype("int64") // 1_000_000).to_numpy() if len(b) else []
        out += _basket_rows(vid, w.name, "sec", ms, b["side"].astype(str) if len(b) else [])
        del res
    return dict(vid=vid, baskets=out)


def _baskets_done(path: Optional[Path], windows: Sequence[Window]) -> set:
    """Variants whose baskets are recorded for every window."""
    if path is None or not Path(path).exists():
        return set()
    d = pd.read_csv(path, dtype={"window": str, "vid": str})
    want = {w.name for w in windows}
    have: Dict[str, set] = {}
    for v, w in zip(d["vid"], d["window"]):
        have.setdefault(v, set()).add(w)
    return {v for v, s in have.items() if want <= s}


def _fill_steps(book: Optional[FilterBook2], fids: Iterable[str], t_ms: np.ndarray) -> Dict[str, B.Steps]:
    fids = sorted(set(fids))
    return {f: book.steps(f, t_ms) for f in fids} if (book is not None and fids) else {}


def _all_fids(key: str, vids: Iterable[str]) -> List[str]:
    """Every single filter id the engine ids of these variants read (the stack's included)."""
    out = []
    for v in vids:
        out += list(B.Variant(engine_vid(key, v)).fids)
    return sorted(set(out))


def _book_for(symbol: str, fids: Sequence[str], end: str, store_dir: Path) -> Optional[FilterBook2]:
    return FilterBook2(symbol, end, store_dir) if fids else None


def run_sec_stage2(key: str, vids: Sequence[str], windows: Sequence[Window], sink: Path, daily_sink: Path,
                   workers: int = 4, prep=None, store_dir: Path = store.DEFAULT_STORE_DIR, log=print,
                   book: Optional[FilterBook2] = None, baskets_sink: Optional[Path] = None,
                   basket_vids: Sequence[str] = ()) -> pd.DataFrame:
    """
    A tick base per second, one loop timing (PREREG 2, 4.1): every variant on every window, cut from ONE per-second
    prepare of the windows' span (its own 600-bar warm-up, exact in per-second mode), through round 1's
    ``_sec_task`` on ``B._G``. Guarded before anything is read. Resume-safe: a variant with a fresh row (the ports of
    now) for every window is skipped. ``baskets_sink``: also the baskets of ``basket_vids`` (the exam's share blocked).
    """
    b = base_of(key)
    if b.engine != "ticks":
        raise ValueError(f"{key} does not run on the tick engine")
    check_vids2(vids)
    check_vids2(basket_vids)
    guard_windows(b.symbol, windows, key)
    todo = [v for v in vids if v not in _done2(B.read_rows(sink), windows, "sec")]
    quarters = tuple(w for w in windows if not w.continuous)
    bask = [v for v in basket_vids if v not in _baskets_done(baskets_sink, quarters)] if baskets_sink else []
    log(f"{key}: {len(todo)} of {len(vids)} variants to run on {len(windows)} windows per second -> {sink}")
    if not todo and not bask:
        return B.read_rows(sink)
    a = min((w.start for w in windows), key=TM.s_of)
    z = B._latest(*(w.end for w in windows))
    t0 = time.time()
    if prep is None:
        prep = _prepare(b.symbol, a, z, TFS_PREP, mode="sec", store_dir=store_dir)
    elif not (prep.mode == "sec" and prep.start_ms <= store.to_ms(a) and prep.end_ms >= store.to_ms(z)):
        raise ValueError("the prepare given does not cover the windows per second")
    cfg = B.design_cfg(b.design, a, z)
    fids = _all_fids(key, list(todo) + list(bask))
    if book is None:
        book = _book_for(b.symbol, fids, B._latest(DEV_END, z), store_dir)
    B._G.update(prep=prep, trend={b.design: _trend(prep, cfg)}, history_from=book.history_from if book else "")
    B._G["steps"] = _fill_steps(book, fids, prep.t_ms)
    _warm(b.design, prep)
    log(f"{key}: {prep.n_rows:,} per-second rows, trend and {len(B._G['steps'])} filters ready "
        f"({time.time() - t0:.0f}s)")
    eng = {engine_vid(key, v): v for v in todo}
    tasks = [(b.design, e, tuple(windows)) for e in eng]
    t0 = time.time()
    for i, out in enumerate(B._map(SEC_TASK, tasks, workers)):
        vid = eng[out["vid"]]
        rows = [_rewrite(key, r, vid, out["vid"]) for r in out["rows"]]
        daily = [dict(d, design=key, vid=vid) for d in out["daily"]]
        B._append(daily_sink, daily, DAILY_COLUMNS)
        B._append(sink, rows, COLUMNS2)
        log(f"  [{i + 1}/{len(tasks)} {time.time() - t0:6.0f}s] {key} {vid}: {out['seconds']:.0f}s")
    if bask:
        btasks = [(b.design, v, engine_vid(key, v), quarters) for v in bask]
        for out in B._map(BASKET_TASK, btasks, workers):
            B._append(baskets_sink, [dict(r, design=key) for r in out["baskets"]], BASKET_COLUMNS)
    return B.read_rows(sink)


BASKET_TASK = _basket_task


def run_tick_stage2(key: str, vids: Sequence[str], windows: Sequence[Window], sink: Path, workers: int = 4,
                    seeds: Sequence[int] = SEEDS, store_dir: Path = store.DEFAULT_STORE_DIR, log=print,
                    daily_sink: Optional[Path] = None) -> pd.DataFrame:
    """
    A tick base on raw ticks under the eight loop timings (FINAL10's round 4; PREREG 6, 7.1): one raw-tick prepare
    per window with its own warm-up, never cut from a longer one, the regime composed on that prepare's rows, through
    round 1's ``_tick_task``. A continuous window keeps each timing's daily equity in ``daily_sink``. Guarded before
    anything is read; resume-safe per (variant, window, seed).
    """
    b = base_of(key)
    if b.engine != "ticks":
        raise ValueError(f"{key} does not run on the tick engine")
    check_vids2(vids)
    guard_windows(b.symbol, windows, key)
    if daily_sink is None and any(w.continuous for w in windows):
        raise ValueError(f"{key}: a continuous window on raw ticks keeps each timing's daily equity: give daily_sink")
    fids = _all_fids(key, vids)
    book = _book_for(b.symbol, fids, B._latest(DEV_END, *(w.end for w in windows)), store_dir)
    for w in windows:
        have = B.read_rows(sink)
        if len(have):
            have = have.drop(index=stale_rows(have).index)
        have = have[(have["mode"] == "ticks") & (have["window"].astype(str) == w.name)]
        done = set(zip(have["vid"].astype(str), have["seed"].astype(int)))
        if w.continuous:
            dd = B.read_tick_daily(daily_sink)
            dd = dd[dd["window"].astype(str) == w.name]
            done &= set(zip(dd["vid"].astype(str), dd["seed"].astype(int)))
        todo = [(v, int(s)) for v in vids for s in seeds if (v, int(s)) not in done]
        if not todo:
            continue
        t0 = time.time()
        prep = _prepare(b.symbol, w.start, w.end, TFS_PREP, mode="ticks", store_dir=store_dir)
        cfg = B.design_cfg(b.design, w.start, w.end)
        B._G.update(prep=prep, trend={b.design: _trend(prep, cfg)}, history_from=book.history_from if book else "")
        B._G["steps"] = _fill_steps(book, fids, prep.t_ms)
        _warm(b.design, prep)
        log(f"{key} {w.name}: {prep.n_rows:,} ticks ready ({time.time() - t0:.0f}s), {len(todo)} runs")
        tasks = [(b.design, engine_vid(key, v), w, s) for v, s in todo]
        back = {engine_vid(key, v): v for v, _ in todo}
        for out in B._map(TICK_TASK, tasks, workers):
            vid = back[out["vid"]]
            if out["daily"]:
                B._append(daily_sink, [dict(d, design=key, vid=vid) for d in out["daily"]], B.TICK_DAILY_COLUMNS)
            B._append(sink, [_rewrite(key, r, vid, out["vid"]) for r in out["rows"]], COLUMNS2)
        B._G.pop("prep", None)
        del prep
        gc.collect()
        log(f"  {key} {w.name} done ({time.time() - t0:.0f}s)")
    return B.read_rows(sink)


class TurtleRunner2(B.TurtleRunner):
    """
    The Turtle on external's M1-bar model (round 1's ``TurtleRunner``: FINAL10's market from 2018-01-01, the bot's
    votes, the base plan) with a ``FilterBook2``, so that round-2 filters gate its first fills (``B.turtle_filtered``)
    and its exits run through ``B.turtle_exit_plan``. Every account is guarded first.
    """

    def __init__(self, end: str = DEV_END, store_dir: Path = store.DEFAULT_STORE_DIR, cache_dir: Optional[Path] = None,
                 log=print):
        guard_data_end(end, "Turtle M1 bars")
        t0 = time.time()
        self.book = FilterBook2("BTCUSDm", end, store_dir, history_from=B.TURTLE_HISTORY)
        self.m = self.book.mk
        self.sig = X.bot_signals(self.m, cache_dir)
        self.base = B.turtle_base(self.m, self.sig)
        self._plans: Dict[str, X.PathPlan] = {}
        log(f"Turtle: {len(self.m):,} M1 bars, votes and plan ready ({time.time() - t0:.0f}s)")

    def plan(self, vid: str, w: Window) -> X.PathPlan:
        """A variant's plan on window ``w``. An exit's plan runs the Turtle's path on ``w`` to reach its fixed point
        (``B.turtle_exit_plan``): it computes the window's trades, so it is guarded first (PREREG 4.3). A gate's plan
        holds masks over every M1 bar and no trade."""
        v = B.Variant(vid)
        if v.kind == "exit":
            guard("BTCUSDm", w.start, w.end, f"Turtle {vid} plan {w.name}")
            a_ix, z_ix = self.ix(w)
            tc, xl, xs = exit_flags2(self.book, v.exit)
            return B.turtle_exit_plan(self.base, self.m, tc, xl, xs, a_ix, z_ix)
        if vid not in self._plans:
            if v.kind in ("base", "identity"):
                p = super().plan(vid, w)
            else:
                p = B.turtle_filtered(self.base, self.m, self.book, vid)
            self._plans = {vid: p}                    # one at a time: a plan holds two masks of every M1 bar
        return self._plans[vid]

    def account(self, vid: str, w: Window):
        guard("BTCUSDm", w.start, w.end, f"Turtle {vid} {w.name}")
        return super().account(vid, w)


def run_bar_stage2(key: str, vids: Sequence[str], windows: Sequence[Window], sink: Path, daily_sink: Path,
                   runner: Optional[TurtleRunner2] = None, store_dir: Path = store.DEFAULT_STORE_DIR,
                   cache_dir: Optional[Path] = None, log=print, baskets_sink: Optional[Path] = None) -> pd.DataFrame:
    """The Turtle: every variant on every window, a fresh $2,000 account each (``final10._bar_account`` through
    round 1's runner), guarded before anything is read. ``baskets_sink``: the trades' (open time, side) too."""
    b = base_of(key)
    if b.engine != "bars":
        raise ValueError(f"{key} is not the M1-bar design")
    check_vids2(vids)
    guard_windows(b.symbol, windows, key)
    todo = [v for v in vids if v not in _done2(B.read_rows(sink), windows, "bars")]
    log(f"{key}: {len(todo)} of {len(vids)} variants to run on {len(windows)} windows -> {sink}")
    if not todo:
        return B.read_rows(sink)
    run = runner or TurtleRunner2(B._latest(DEV_END, *(w.end for w in windows)), store_dir, cache_dir, log)
    for vid in todo:
        t0 = time.time()
        rows, daily, bask = [], [], []
        for w in windows:
            t1 = time.time()
            res, dser, trades = run.account(vid, w)
            rows.append(_rewrite(key, B._bar_row(b.design, vid, w, res, time.time() - t1, run.book.history_from),
                                 vid, vid))
            if w.continuous:
                daily += [dict(design=key, vid=vid, window=w.name, date=str(t.date()), equity=round(float(e), 6))
                          for t, e in dser.items()]
            elif baskets_sink is not None:
                ms = (pd.to_datetime(trades["open_time"]).astype("int64") // 1_000_000).to_numpy() \
                    if len(trades) else []
                bask += [dict(r, design=key) for r in
                         _basket_rows(vid, w.name, "bars", ms, trades["side"].astype(str) if len(trades) else [])]
        B._append(daily_sink, daily, DAILY_COLUMNS)
        if baskets_sink is not None:
            B._append(baskets_sink, bask, BASKET_COLUMNS)
        B._append(sink, rows, COLUMNS2)
        log(f"  {key} {vid}: {time.time() - t0:.1f}s")
    return B.read_rows(sink)


def dev_paths2(key: str, out: Optional[Path] = None) -> Tuple[Path, Path]:
    out = Path(STUDY_DIR if out is None else out)
    return out / f"dev_{key}.csv", out / f"daily5y_{key}.csv"


class IdentityError2(AssertionError):
    """An identity check of PREREG 2 failed: no variant of that base may run."""


def check_stacked(rows: pd.DataFrame, key: str, round1: Optional[pd.DataFrame] = None) -> int:
    """
    Identity check 2 (PREREG 2): a stacked base's 24 Development accounts equal round 1's rows of its filter on gold
    Top 2 (``dev_xau_top2.csv``): final equity, max DD, trades, wiped, compared as round 1's ``check_identity``
    compares them. Returns the number of accounts compared.
    """
    b = base_of(key)
    if b.stack is None:
        raise ValueError(f"{key} is not a stacked base")
    r1 = round1 if round1 is not None else B.read_rows(B.dev_paths(b.design, ROUND1_DIR)[0])
    cols = ["final_equity", "max_dd_pct", "trades", "wiped"]
    names = [w.name for w in B.DEV_WINDOWS]
    a = rows[rows["vid"].astype(str) == BASE].set_index("window").reindex(names)[cols]
    want = r1[r1["vid"].astype(str) == b.stack].set_index("window").reindex(names)[cols]
    if a.isna().any().any() or want.isna().any().any():
        raise IdentityError2(f"{key}: the stacked base or round 1's {b.stack} rows miss a Development window")
    bad = [n for n in names if not a.loc[n].astype(str).equals(want.loc[n].astype(str))]
    if bad:
        raise IdentityError2(f"{key}: the stacked base differs from round 1's {b.stack} rows on {bad}")
    return len(names)


def identity_passed(key: str, out: Optional[Path] = None) -> Tuple[bool, str]:
    """
    PREREG 2's identity check of a base as its driver recorded it: (passed, the file read).
    - A primary tick base (check 1, ``identity --symbol S``): its row of ``identity_<S>.csv`` equals FINAL10's
      published five-year account, its always-allow fills equal the base's, and all 24 Development accounts are equal.
    - A stacked base (check 2, ``identity-stacked``): its row of ``identity_stacked.csv`` with all 24 accounts equal to
      round 1's rows of its filter.
    - The Turtle (check 3, ``identity-turtle``): both rows of ``identity_turtle.csv`` (the base and the no-op gate)
      reproduce the published five-year account ($3,546.56), and the gate, the empty overlay and the inert overlay are
      the base on all 24 windows, with all 24 Development accounts equal.
    """
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    n = len(B.DEV_WINDOWS)
    name = ("identity_stacked.csv" if b.role == "stacked" else
            "identity_turtle.csv" if b.engine == "bars" else f"identity_{b.symbol}.csv")
    p = out / name
    if not p.exists():
        return False, name
    d = pd.read_csv(p, dtype=str, keep_default_na=False)
    try:
        if b.role == "stacked":
            r = d[d["base"] == key]
            ok = len(r) == 1 and int(float(r["accounts"].iloc[0])) == n
        elif b.engine == "bars":
            counts = ("gate_identical", "empty_overlay_identical", "inert_overlay_identical", "dev_accounts")
            ok = (sorted(d["vid"]) == sorted([BASE, IDENTITY]) and all(_truthy(x) for x in d["equals_published"])
                  and all(int(float(x)) == n for c in counts for x in d[c]))
        else:
            r = d[d["base"] == key]
            ok = (len(r) == 1 and _truthy(r["equals_published"].iloc[0]) and _truthy(r["fills_identical"].iloc[0])
                  and int(float(r["dev_accounts"].iloc[0])) == n)
    except (KeyError, ValueError):
        ok = False
    return bool(ok), name


def require_identity(key: str, out: Optional[Path] = None) -> None:
    """PREREG 2: "Identity checks, before any variant runs on a base". No variant other than the base and the
    always-allow filter runs until the base's identity check has passed (``identity_passed``)."""
    ok, name = identity_passed(key, out)
    if not ok:
        b = base_of(key)
        cmd = ("identity-stacked" if b.role == "stacked" else "identity-turtle" if b.engine == "bars"
               else f"identity --symbol {b.symbol}")
        raise IdentityError2(f"{key}: {name} holds no passing identity check of this base (run `{cmd}` first): no "
                             "variant runs on a base before its identity check (PREREG 2)")


class EligibilityError(PermissionError):
    """A filter would run before its eligibility is fixed in BUILD.md, or before its study-4 port is admitted."""


def admitted_ports(ports: Optional[Iterable[str]]) -> Tuple[str, ...]:
    """The study-4 ports a run may read (PREREG 3.2): those named, each with its porting notes (written when the port
    is reconciled, study 4's PREREG 5.6)."""
    out = []
    for k in (ports or ()):
        k = str(k).strip()
        if not k:
            continue
        if k not in PORT_MODULES:
            raise ValueError(f"unknown study-4 port {k!r} (one of {', '.join(PORT_MODULES)})")
        if not (Path(PORTING_DIR) / f"{k}.md").exists():
            raise EligibilityError(f"port {k}: {Path(PORTING_DIR) / (k + '.md')} does not exist: it is not reconciled "
                                   "(study 4's PREREG 5.6)")
        out.append(k)
    return tuple(sorted(set(out)))


# PREREG 11 (step 4) and 12 (items 6 and 7): the DEVIATIONS.md entries that gate the Development runs. Such an entry is
# a heading or a list item of DEVIATIONS.md whose title begins with "PREREG 12, item <n>" (an entry number such as "D3."
# and bold marks may come first); item 6's title also names, on that line, the file of each port it covers:
#     ## D2. PREREG 12, item 7: what the drafts printed about bars outside 2021-01-01 to 2026-11-13 before the freeze
#     ## D4. PREREG 12, item 6: tradeiq3_ind_st.py, tradeiq3_ind_pmax.py (what the port work wrote after 02:20 IST)
# A mention of an item inside another entry's text is not such an entry.
_ITEM_ENTRY = (r"^[ \t]*(?:#+|[-*+]|\d+[.)])[ \t]+(?:\*\*)?(?:D\d+[.:][ \t]*)?PREREG[ \t]+12,?[ \t]*item[ \t]+{n}\b"
               r"(?P<rest>.*)$")


def item_entries(n: int, out: Optional[Path] = None) -> List[str]:
    """The rest of the title line of every DEVIATIONS.md entry of PREREG 12, item ``n`` (see ``_ITEM_ENTRY``)."""
    p = Path(STUDY_DIR if out is None else out) / "DEVIATIONS.md"
    if not p.exists():
        return []
    rx = re.compile(_ITEM_ENTRY.format(n=int(n)), re.IGNORECASE | re.MULTILINE)
    return [m.group("rest") for m in rx.finditer(p.read_text(encoding="utf-8"))]


def item7_logged(out: Optional[Path] = None) -> bool:
    """
    PREREG 11 (step 4: "The Development singles, after the DEVIATIONS.md entry of 12, item 7") and 12 (item 7): the
    entry that lists by kind what the drafts of ``bot_filters2.py``, its tests and BUILD.md printed about bars outside
    2021-01-01 to 2026-11-13 before the plan's freeze. Its title begins with "PREREG 12, item 7".
    """
    return bool(item_entries(7, out))


def item6_logged(key: str, out: Optional[Path] = None) -> bool:
    """
    PREREG 11 (step 4) and 12 (item 6): before the first Development row that reads a study-4 port, this round's
    DEVIATIONS.md holds the entry that lists by kind what the port work printed or wrote about bars outside 2021-01-01
    to 2026-11-13 after this plan's freeze. Its title begins with "PREREG 12, item 6" and names the port's module file
    (``tradeiq3_ind_<key>.py``) on that line.
    """
    rx = re.compile(rf"\b{re.escape(PORT_MODULES[key])}\.py\b")
    return any(rx.search(rest) for rest in item_entries(6, out))


def require_ready(key: str, vids: Sequence[str], ports: Sequence[str], out: Path) -> None:
    """
    PREREG 3.2, 4.5 and 11 (step 4) before a Development run of any variant other than the base and the identity
    filter: this round's DEVIATIONS.md holds the entry of 12, item 7; every study-4 port the variant reads is admitted
    and has its entry of 12, item 6; and every filter (or exit) it reads has its warm-up rows (``warmup_<symbol>.csv``,
    their merge checks printed in BUILD.md) and its eligibility (``eligible.csv``) fixed on the port blob of now (3.2).
    """
    todo = [v for v in vids if v not in (BASE, IDENTITY)]
    if not todo:
        return
    if not item7_logged(out):
        raise EligibilityError(f"{key}: DEVIATIONS.md has no entry of PREREG 12, item 7 yet (a heading or item titled "
                               "'PREREG 12, item 7: ...'): the Development singles run after it (PREREG 11, step 4)")
    el = read_eligible(out)
    fixed = set(zip(el["base"].astype(str), el["vid"].astype(str)))
    fresh = fresh_eligible(el)
    have = set(zip(fresh["base"].astype(str), fresh["vid"].astype(str)))
    warm = read_warm(base_of(key).symbol, out, missing_ok=True)
    warm_ok = set(warm["item"].astype(str)) - set(stale_warm(warm)["item"].astype(str))
    for v in todo:
        miss = [p for p in vid_ports(v) if p not in ports]
        if miss:
            raise EligibilityError(f"{key} {v}: study-4 port(s) {miss} not admitted (--ports; PREREG 3.2)")
        unlogged = [p for p in vid_ports(v) if not item6_logged(p, out)]
        if unlogged:
            raise EligibilityError(f"{key} {v}: DEVIATIONS.md has no entry titled 'PREREG 12, item 6: ...' naming "
                                   f"{[PORT_MODULES[p] + '.py' for p in unlogged]} yet (PREREG 11, step 4)")
        var = B.Variant(v)
        items = [f"EXIT:{var.exit}"] if var.kind == "exit" else list(var.fids)
        lack = [i for i in items if (key, i) not in have]
        stale = [i for i in lack if (key, i) in fixed]
        if stale:
            raise StaleRows(f"{key} {v}: the eligibility of {stale} was fixed on another blob of its study-4 port: run "
                            "`warmup` again and log the rerun in DEVIATIONS.md (PREREG 3.2)")
        if lack:
            raise EligibilityError(f"{key} {v}: the eligibility of {lack} is not fixed in BUILD.md yet (run `warmup`; "
                                   "PREREG 4.5)")
        cold = [i for i in ([var.exit] if var.kind == "exit" else var.fids) if i not in warm_ok]
        if cold:
            raise StaleRows(f"{key} {v}: {cold} have no warm-up rows on the port blob of now in "
                            f"warmup_{base_of(key).symbol}.csv: run `warmup` again (PREREG 3.2, 4.4)")


def run_dev2(key: str, vids: Optional[Sequence[str]] = None, out: Optional[Path] = None, workers: int = 4, prep=None,
             store_dir: Path = store.DEFAULT_STORE_DIR, cache_dir: Optional[Path] = None, ports: Sequence[str] = (),
             log=print, check_ready: bool = True) -> pd.DataFrame:
    """
    The Development format of a base (PREREG 4.1): the 23 fresh quarters and the five-year account per variant. The
    base (and, on a primary base, the always-allow filter) runs first. No other variant runs unless the base's identity
    check passed in its driver (``require_identity``: checks 1-3 of PREREG 2, their files) and holds again on these
    rows: the identity filter's 24 accounts equal the base's (checks 1, 3), or a stacked base's equal round 1's rows of
    its filter (check 2). ``require_ready`` gates every filter first (``check_ready``: tests only).
    """
    require_prereg(f"dev --base {key}")
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    vids = list(vids) if vids is not None else stage1_vids2(key, ports)
    check_vids2(vids)
    first = [BASE] + ([IDENTITY] if b.role == "primary" else [])
    rest = [v for v in vids if v not in first]
    if rest:
        require_identity(key, out)
        if check_ready:
            require_ready(key, rest, ports, out)
    sink, daily = dev_paths2(key, out)
    guard_windows(b.symbol, B.DEV_WINDOWS, f"{key} Development")
    # the market or the prepare is loaded only when a variant has a row to (re)run: every row done and fresh, nothing
    pending = not set(first + rest) <= _done2(B.read_rows(sink), B.DEV_WINDOWS, "bars" if b.engine == "bars" else "sec")
    if b.engine == "bars":
        run = None
        if pending:
            run = TurtleRunner2(DEV_END, store_dir, cache_dir, log)
        run_bar_stage2(key, first, B.DEV_WINDOWS, sink, daily, runner=run, store_dir=store_dir, log=log)
        n = B.check_identity(B.read_rows(sink))
        log(f"{key}: the identity filter equals the base on all {n} accounts")
        return run_bar_stage2(key, rest, B.DEV_WINDOWS, sink, daily, runner=run, store_dir=store_dir, log=log) \
            if rest else B.read_rows(sink)
    if prep is None and pending:
        t0 = time.time()
        prep = _prepare(b.symbol, DEV_START, DEV_END, TFS_PREP, mode="sec", store_dir=store_dir)
        log(f"{key}: per-second prepare {DEV_START} .. {DEV_END} ({time.time() - t0:.0f}s)")
    run_sec_stage2(key, first, B.DEV_WINDOWS, sink, daily, workers, prep, store_dir, log)
    rows = B.read_rows(sink)
    if b.role == "primary":
        n = B.check_identity(rows)
        log(f"{key}: the identity filter equals the base on all {n} accounts (identity check 1)")
    else:
        n = check_stacked(rows, key)
        log(f"{key}: the stacked base equals round 1's {b.stack} rows on all {n} accounts (identity check 2)")
    return run_sec_stage2(key, rest, B.DEV_WINDOWS, sink, daily, workers, prep, store_dir, log) if rest else rows


def run_confirm2(key: str, vids: Sequence[str], out: Optional[Path] = None, workers: int = 4,
                 store_dir: Path = store.DEFAULT_STORE_DIR, log=print) -> pd.DataFrame:
    """PREREG 6's confirmation: the candidates and the base on the 23 quarters on raw ticks, eight timings each."""
    require_prereg(f"confirm --base {key}")
    if base_of(key).engine != "ticks":
        raise ValueError("the Turtle's model has no loop timing: it needs no confirmation (PREREG 6)")
    vids = [BASE] + [v for v in vids if v != BASE]
    return run_tick_stage2(key, vids, B.DEV_QUARTERS, Path(STUDY_DIR if out is None else out) / f"confirm_{key}.csv",
                           workers, SEEDS, store_dir, log)


# ───────────────────────────── the data rule (PREREG 4.2; study 4's 3.7) ─────────────────────────────

GOLD_TZ = "America/New_York"
TOLERANCE_S = 300          # a scheduled close or open within 5 minutes of the timetable is the timetable
DATA_RULE_END = "2021-01-01"    # the data rule reads M1 bars to the end of 2020 (the sealed periods and 2019-2020)


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday (the Gregorian computus); Good Friday is two days before."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month = (h + m - 7 * n + 114) // 31
    day = (h + m - 7 * n + 114) % 31 + 1
    return pd.Timestamp(year=year, month=month, day=day)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    """A holiday on a Saturday is observed on the Friday before, on a Sunday on the Monday after."""
    return day - pd.Timedelta(days=1) if day.dayofweek == 5 else (day + pd.Timedelta(days=1) if day.dayofweek == 6
                                                                   else day)


def gold_holidays(year: int) -> List[pd.Timestamp]:
    """Gold's market holidays (the calendar of the data rule): New Year's Day, Good Friday, Christmas Day."""
    return [_observed(pd.Timestamp(year=year, month=1, day=1)), _easter(year) - pd.Timedelta(days=2),
            _observed(pd.Timestamp(year=year, month=12, day=25))]


def scheduled_closures(symbol: str, a_s: int, z_s: int) -> np.ndarray:
    """
    (from, to) UTC seconds of the symbol's scheduled closed hours overlapping [a, z): gold's weekend (Friday 17:00 to
    Sunday 18:00, New York time), its daily break (17:00 to 18:00 New York, Monday to Thursday) and its holidays (the
    session of the day closed: the day before 17:00 to the day 18:00 New York), each widened by 5 minutes; none for
    BTC, which trades every minute (study 4's PREREG 3.7).
    """
    if not symbol.startswith("XAU"):
        return np.zeros((0, 2), np.int64)
    days = pd.date_range(TM.utc(a_s - 4 * DAY).tz_convert(None).normalize(),
                         TM.utc(z_s + 4 * DAY).tz_convert(None).normalize(), freq="D")
    loc = []
    for d in days:
        if d.dayofweek == 4:
            loc.append((d + pd.Timedelta(hours=17), d + pd.Timedelta(days=2, hours=18)))
        elif d.dayofweek <= 3:
            loc.append((d + pd.Timedelta(hours=17), d + pd.Timedelta(hours=18)))
    for y in sorted({d.year for d in days}):
        for h in gold_holidays(y):
            loc.append((h - pd.Timedelta(days=1) + pd.Timedelta(hours=17), h + pd.Timedelta(hours=18)))
    lo = np.asarray([x[0].value // 10**9 for x in loc], np.int64)
    hi = np.asarray([x[1].value // 10**9 for x in loc], np.int64)
    lo_u, hi_u = X.utc_of_local(lo, GOLD_TZ), X.utc_of_local(hi, GOLD_TZ)
    ok = (lo_u > 0) & (hi_u > 0)
    iv = np.stack([lo_u[ok] - TOLERANCE_S, hi_u[ok] + TOLERANCE_S], axis=1)
    iv = iv[(iv[:, 1] > a_s) & (iv[:, 0] < z_s)]
    return iv[np.argsort(iv[:, 0])] if len(iv) else np.zeros((0, 2), np.int64)


def _subtract(a: int, z: int, cover: np.ndarray) -> List[Tuple[int, int]]:
    """The parts of [a, z) outside the union of the intervals ``cover``."""
    out, cur = [], a
    for lo, hi in cover:
        if hi <= cur or lo >= z:
            continue
        if lo > cur:
            out.append((cur, min(lo, z)))
        cur = max(cur, hi)
        if cur >= z:
            break
    if cur < z:
        out.append((cur, z))
    return out


def holes(symbol: str, m1_t: np.ndarray, a_s: int, z_s: int) -> List[Tuple[int, int, int]]:
    """
    The holes of [a, z) (study 4's PREREG 3.7) as (from, to, length in seconds): every silence (from the end of a
    bar's minute to the next bar's open; the period's edges count, so a hole is counted by its part inside [a, z))
    whose time outside the symbol's scheduled closures is more than a minute. That time is the hole's length: a
    silence across a daily break is one hole, the break left out of its length.
    """
    t = np.asarray(m1_t, np.int64)
    t = t[(t >= a_s) & (t < z_s)]
    gaps = []
    if not len(t):
        gaps.append((a_s, z_s))
    else:
        if t[0] > a_s:
            gaps.append((a_s, int(t[0])))
        for i in np.flatnonzero(np.diff(t) > 120):
            gaps.append((int(t[i]) + 60, int(t[i + 1])))
        if int(t[-1]) + 60 < z_s:
            gaps.append((int(t[-1]) + 60, z_s))
    cover = scheduled_closures(symbol, a_s, z_s)
    out = []
    for g0, g1 in gaps:
        length = sum(p1 - p0 for p0, p1 in _subtract(g0, g1, cover))
        if length > 60:
            out.append((g0, g1, int(length)))
    return out


def quarter_days(start: str) -> Tuple[int, int, int]:
    """(year, quarter, days in that calendar quarter) of a period's start."""
    t = pd.Timestamp(start)
    q = (t.month - 1) // 3 + 1
    a = pd.Timestamp(year=t.year, month=3 * q - 2, day=1)
    z = a + pd.DateOffset(months=3)
    return t.year, q, int((z - a).days)


def expected_m1(counts: Dict[Tuple[int, int], int], w: Window) -> float:
    """The expected M1 bars of a period: the mean of the symbol's M1 counts in the same calendar quarter of 2019 and
    2020, pro-rated by calendar days when the period is not the whole quarter (PREREG 4.2)."""
    _, q, qd = quarter_days(w.start)
    mean = (counts[(2019, q)] + counts[(2020, q)]) / 2.0
    days = (pd.Timestamp(w.end) - pd.Timestamp(w.start)).days
    return mean * min(days, qd) / qd


def m1_quarter_counts(m1_t: np.ndarray) -> Dict[Tuple[int, int], int]:
    """M1 bars per calendar quarter of 2019 and 2020."""
    out = {}
    t = np.asarray(m1_t, np.int64)
    for y in (2019, 2020):
        for q in (1, 2, 3, 4):
            a = TM.s_of(f"{y}-{3 * q - 2:02d}-01")
            z = TM.s_of(f"{y + (q == 4)}-{(3 * q + 1) if q < 4 else 1:02d}-01")
            out[(y, q)] = int(((t >= a) & (t < z)).sum())
    return out


def data_rule_rows(symbol: str, m1_t: np.ndarray, prepares: Optional[Dict[str, dict]] = None) -> pd.DataFrame:
    """
    The data rule's inputs and decisions per sealed period (PREREG 4.2): M1 bars against the expected ones, the
    longest hole and every hole longer than an hour; deficient when below half of the expected bars or a hole longer
    than 24 hours, or (T0) when its per-second prepare does not build. A T0 period whose raw-tick prepare alone fails is
    kept per second. ``prepares``: period name -> {sec_ok, sec_rows, m1_bars, tick_ok, tick_rows, error}.
    """
    counts = m1_quarter_counts(m1_t)
    t = np.asarray(m1_t, np.int64)
    rows = []
    for wname, (qs, _) in exam_windows2(symbol).items():
        for w in qs:
            a, z = TM.s_of(w.start), TM.s_of(w.end)
            n = int(((t >= a) & (t < z)).sum())
            exp = expected_m1(counts, w)
            hs = holes(symbol, m1_t, a, z)
            longest = max((ln for _, _, ln in hs), default=0) / 3600.0
            big = [(h0, h1, ln) for h0, h1, ln in hs if ln > 3600]
            deficient = (n < 0.5 * exp) or longest > 24.0
            p = (prepares or {}).get(w.name, {}) if wname == "t0" else {}
            sec_ok = bool(p.get("sec_ok", True)) if wname == "t0" and prepares is not None else None
            tick_ok = bool(p.get("tick_ok", True)) if wname == "t0" and prepares is not None else None
            if deficient or sec_ok is False:
                decision = "dropped"
            elif tick_ok is False:
                decision = "kept (per second only)"
            else:
                decision = "kept"
            why = []
            if n < 0.5 * exp:
                why.append("fewer than half of the expected M1 bars")
            if longest > 24.0:
                why.append("a hole longer than 24 hours")
            if sec_ok is False:
                why.append("its per-second prepare does not build")
            if tick_ok is False:
                why.append("its raw-tick prepare does not build")
            rows.append(dict(symbol=symbol, window=wname, period=w.name, start=w.start, end=w.end, m1_bars=n,
                             expected_m1=round(exp, 1), share=round(n / exp, 4) if exp > 0 else np.nan,
                             longest_hole_h=round(longest, 2), holes_over_1h=len(big),
                             holes="; ".join(f"{TM.utc(h0):%Y-%m-%d %H:%M} to {TM.utc(h1):%Y-%m-%d %H:%M} "
                                             f"({ln / 3600.0:.1f} h)" for h0, h1, ln in big),
                             sec_prepare="" if sec_ok is None else ("ok" if sec_ok else "failed"),
                             sec_rows=p.get("sec_rows", ""), prep_m1_bars=p.get("m1_bars", ""),
                             tick_prepare="" if tick_ok is None else ("ok" if tick_ok else "failed"),
                             tick_rows=p.get("tick_rows", ""), decision=decision, reason="; ".join(why)))
    return pd.DataFrame(rows)


def build_prepares(symbol: str, store_dir: Path = store.DEFAULT_STORE_DIR, log=print) -> Dict[str, dict]:
    """
    PREREG 4.2's prepare check per T0 period: the per-second and the raw-tick prepares are built and their rows and
    M1 bars counted. Nothing is run on them (no ``fast.run``, no account).
    """
    out = {}
    for w in T0_QUARTERS[symbol]:
        rec = {}
        for mode in ("sec", "ticks"):
            k = "sec" if mode == "sec" else "tick"
            try:
                p = _prepare(symbol, w.start, w.end, TFS_PREP, mode=mode, store_dir=store_dir)
                rec[f"{k}_ok"], rec[f"{k}_rows"] = True, int(p.n_rows)
                if mode == "sec":
                    rec["m1_bars"] = int(len(p.closes["M1"]) - p.nwarm["M1"])
                del p
            except Exception as e:                   # noqa: BLE001 - a prepare that does not build is the finding
                rec[f"{k}_ok"], rec[f"{k}_rows"] = False, 0
                rec.setdefault("error", f"{mode}: {type(e).__name__}: {e}")
            gc.collect()
        log(f"{symbol} {w.name}: per-second prepare {'ok' if rec['sec_ok'] else 'FAILED'}, raw ticks "
            f"{'ok' if rec['tick_ok'] else 'FAILED'}")
        out[w.name] = rec
    return out


def datacheck(symbol: str, out: Optional[Path] = None, store_dir: Path = store.DEFAULT_STORE_DIR,
              log=print) -> pd.DataFrame:
    """
    PREREG 4.2's data checks of a symbol, before any Development variant runs: the data rule per sealed period and the
    T0 prepares (built and counted only). Writes ``datarule_<symbol>.csv`` and its table in BUILD.md. Loads M1 bars to
    2021-01-01 and the T0 rows; no rule is run and no account is computed.
    """
    require_prereg(f"datacheck --symbol {symbol}")
    out = Path(STUDY_DIR if out is None else out)
    guard_data_end(DATA_RULE_END, f"{symbol} data checks")
    m = X.load_market(symbol, Path(store_dir), earliest=B.HISTORY_FROM[symbol], end=DATA_RULE_END)
    prep = build_prepares(symbol, store_dir, log)
    df = data_rule_rows(symbol, m.t, prep)
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / f"datarule_{symbol}.csv", index=False)
    write_block(f"datarule-{symbol}", datarule_table(df), out)
    del m
    gc.collect()
    return df


def read_datarule(symbol: str, out: Optional[Path] = None) -> pd.DataFrame:
    p = Path(STUDY_DIR if out is None else out) / f"datarule_{symbol}.csv"
    if not p.exists():
        raise FileNotFoundError(f"{p}: run `datacheck --symbol {symbol}` first (PREREG 4.2)")
    return pd.read_csv(p, dtype={"period": str, "window": str, "decision": str}, keep_default_na=False)


def kept_periods(symbol: str, window: str, rule: pd.DataFrame) -> List[Window]:
    """The periods of a sealed window the data rule keeps (PREREG 4.2)."""
    qs = exam_windows2(symbol)[window][0]
    r = rule[rule["window"] == window].set_index("period")
    return [w for w in qs if w.name in r.index and not str(r.loc[w.name, "decision"]).startswith("dropped")]


def sec_only_periods(symbol: str, rule: pd.DataFrame) -> List[str]:
    """T0 periods kept per second only (their raw-tick prepare does not build): scored per second, labelled so."""
    r = rule[(rule["window"] == "t0") & (rule["decision"] == "kept (per second only)")]
    return list(r["period"].astype(str))


def data_examinable(symbol: str, window: str, rule: pd.DataFrame) -> bool:
    """A window is examinable (data) when at least 2 of its periods are kept (T0), or at least half (T1, T2)."""
    n_all = len(exam_windows2(symbol)[window][0])
    n = len(kept_periods(symbol, window, rule))
    return n >= 2 if window == "t0" else (2 * n >= n_all and n > 0)


STRETCH_TAGS = "abcdefghij"


def stretches(qs: Sequence[Window], kept: Iterable[str], cont: Window) -> List[Tuple[Tuple[Window, ...], Window]]:
    """
    The maximal stretches of consecutive kept periods of a sealed window (study 4's PREREG 3.7, the data rule PREREG
    4.2 uses: "Each maximal stretch of consecutive kept quarters is one continuous run that starts flat"), each with its
    own continuous account: (its periods, its window). The window is the sealed window's own (``cont``, e.g. "T0")
    when no period is dropped; otherwise "T0-a", "T0-b", ... over each stretch's span. Each stretch gets its own
    per-second prepare, so a dropped period is never inside one.
    """
    keep = set(kept)
    runs: List[List[Window]] = []
    for i, w in enumerate(qs):
        if w.name not in keep:
            continue
        if runs and i > 0 and qs[i - 1].name in keep:
            runs[-1].append(w)
        else:
            runs.append([w])
    whole = len(runs) == 1 and len(runs[0]) == len(qs)
    if len(runs) > len(STRETCH_TAGS):
        raise ValueError(f"{cont.name}: {len(runs)} stretches")
    return [(tuple(r), Window(cont.stage, cont.period, cont.name if whole else f"{cont.name}-{STRETCH_TAGS[i]}",
                              r[0].start, r[-1].end, True)) for i, r in enumerate(runs)]


def exam_stretches(symbol: str, window: str, rule: pd.DataFrame) -> List[Tuple[Tuple[Window, ...], Window]]:
    """``stretches`` of a sealed window of a symbol under its data rule (PREREG 4.2)."""
    qs, cont = exam_windows2(symbol)[window]
    return stretches(qs, [w.name for w in kept_periods(symbol, window, rule)], cont)


def stretch_note(symbol: str, window: str, rule: pd.DataFrame) -> str:
    """The label of a window's continuous accounts when the data rule drops a period ('' when none is dropped)."""
    qs, _ = exam_windows2(symbol)[window]
    runs = exam_stretches(symbol, window, rule)
    kept = {w.name for r, _ in runs for w in r}
    dropped = [w.name for w in qs if w.name not in kept]
    if not dropped:
        return ""
    parts = [f"{c.name} ({r[0].name}" + (f" to {r[-1].name})" if len(r) > 1 else ")") for r, c in runs]
    return (f"continuous accounts per stretch of consecutive kept periods: {', '.join(parts) or 'none'}; "
            f"{', '.join(dropped)} dropped by the data rule (PREREG 4.2; study 4's 3.7)")


# ───────────────────────────── the warm-up rule (PREREG 4.4) ─────────────────────────────

def closed_bars(bars, at_s: int) -> int:
    """Complete bars of a timeframe closed at or before ``at_s`` (counted from the data start)."""
    tc = np.asarray(bars.tc, np.int64)[np.asarray(bars.complete, bool)]
    return int(np.searchsorted(tc, int(at_s), side="right"))


def period_bars(bars, w: Window) -> Tuple[int, int]:
    """The bars a period reads: from the one in force at its start (the last closed at or before it) to the last one
    closing before its end, as indices of the timeframe's bars."""
    tc = np.asarray(bars.tc, np.int64)
    k0 = int(np.searchsorted(tc, TM.s_of(w.start), side="right")) - 1
    k1 = int(np.searchsorted(tc, TM.s_of(w.end), side="left")) - 1
    return max(k0, 0), k1


def zero_runs(v: np.ndarray, length: int) -> List[Tuple[int, int]]:
    """Maximal runs of consecutive bars of volume 0 at least ``length`` long, as (first, last) bar indices."""
    z = np.asarray(v, np.float64) == 0.0
    if not z.any():
        return []
    d = np.diff(np.concatenate([[0], z.astype(np.int8), [0]]))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1
    return [(int(a), int(b)) for a, b in zip(starts, ends) if b - a + 1 >= length]


def _same(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Elementwise equality, floats bit for bit (two NaNs are equal)."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype.kind == "f" or b.dtype.kind == "f":
        a64, b64 = np.asarray(a, np.float64), np.asarray(b, np.float64)
        return (a64.view(np.int64) == b64.view(np.int64)) | (np.isnan(a64) & np.isnan(b64))
    return a == b


def merge_values(book: FilterBook2, item: str, start: int) -> Dict[str, np.ndarray]:
    """The discrete values a filter or a Turtle exit reads, from bar ``start`` on (PREREG 4.4): the sides of a filter,
    the exit events of an exit, and AlphaTrend's line levels."""
    fam, tf = item_family(item), item_tf(item)
    out = book.port(tf, PORT_OF[fam], start)
    if item in EXITS2:
        xl, xs = exit_events(fam, out)
        vals = {"xl": xl, "xs": xs}
    else:
        al, ash = port_sides(fam, out)
        vals = {"al": al, "as": ash}
    if fam == "AT":
        vals["at"] = np.asarray(out["at"], np.float64)
    return vals


def merge_check(a_vals: Dict[str, np.ndarray], b_vals: Dict[str, np.ndarray], j: int, k0: int,
                k1: int) -> Tuple[bool, int]:
    """
    Run A (from the data start) against run B (from bar ``j``) on bars k0..k1 (PREREG 4.4): (pass, the merge bar: the
    first bar from which A and B agree for good, -1 if they never do). A period that starts before B's first bar does
    not pass.
    """
    agree = None
    for k, av in a_vals.items():
        s = _same(np.asarray(av)[j:], b_vals[k])
        agree = s if agree is None else (agree & s)
    if agree is None or not len(agree):
        return False, -1
    bad = np.flatnonzero(~agree)
    merge = j if not len(bad) else (j + int(bad[-1]) + 1 if bad[-1] + 1 < len(agree) else -1)
    if k0 < j or k1 < k0:
        return False, merge
    return bool(agree[k0 - j:k1 - j + 1].all()), merge


def _first_bar_at(bars, when_s: int) -> int:
    return int(np.searchsorted(np.asarray(bars.t, np.int64), int(when_s), side="left"))


def _stack_merge(book: FilterBook2, item: str, offset_days: int, w: Window, store_dir: Path,
                 cache: dict) -> Tuple[bool, str]:
    """A stacked base's own round-1 filter from a later start: a second book from the data start + offset (round 1's
    code on later M1 bars), its sides compared with the full book's on the period's bars by close time."""
    when = int(book.mk.t[0]) + offset_days * DAY
    ck = (item, offset_days)
    if ck not in cache:
        later = FilterBook2(book.symbol, book.end, store_dir, history_from=str(TM.utc(when).tz_convert(None)))
        cache[ck] = later.sides(item)
    a, lb = book.sides(item), cache[ck]
    if not len(lb.tc):
        return False, ""
    k0, _ = period_bars(book.bars(item_tf(item)), w)
    tc0 = int(np.asarray(book.bars(item_tf(item)).tc, np.int64)[k0])
    sel = (a.tc >= tc0) & (a.tc < TM.s_of(w.end))
    pos = np.searchsorted(lb.tc, a.tc[sel])
    inb = bool(np.all(pos < len(lb.tc)))
    pos = np.minimum(pos, len(lb.tc) - 1)
    ok = (inb and np.array_equal(lb.tc[pos], a.tc[sel]) and np.array_equal(lb.al[pos], a.al[sel])
          and np.array_equal(lb.as_[pos], a.as_[sel]))
    return bool(ok), ""


def warmup_rows(book: FilterBook2, items: Sequence[str], rule: pd.DataFrame,
                store_dir: Path = store.DEFAULT_STORE_DIR) -> pd.DataFrame:
    """
    The warm-up rule per item (a filter id, a Turtle exit, a stacked base's filter) and per period of every sealed
    window kept by the data rule (PREREG 4.4): the closed bars at the period's start against W (the formula), the
    merge checks from the data start plus 182 days (T1, T2) and plus 7 days (all), and on the volume a series reads,
    the zero-volume runs: a run with a bar in the period's span (W bars before its start to its end) makes the item
    not examinable (data) there; a run that ends before the span is settled by a merge check from the bar after it.
    Counts, pass or fail and merge bars only (a merge bar by its open time, UTC), never a value. Every row records the
    study-4 port blob it was computed on (``item_blobs``, PREREG 3.2).
    """
    sym = book.symbol
    rows = []
    stack_cache: dict = {}
    for item in items:
        tf = item_tf(item)
        bars = book.bars(tf)
        W = item_warm_bars(item)
        fam = item_family(item)
        memory = item_memory(item)
        blobs = item_blobs(item)
        a_full = merge_values(book, item, 0) if (memory and item not in STACK_WARMUP) else None
        vol_runs = []
        if fam in ZERO_VOLUME_RUN and item not in STACK_WARMUP:
            vol_runs = zero_runs(book.volume(tf), ZERO_VOLUME_RUN[fam])
        for wname, (qs, _) in exam_windows2(sym).items():
            kept = {p.name for p in kept_periods(sym, wname, rule)}
            for w in qs:
                rec = dict(symbol=sym, item=item, family=fam, tf=tf, W=W, window=wname, period=w.name, start=w.start,
                           bars=closed_bars(bars, TM.s_of(w.start)), kept=w.name in kept)
                rec["formula"] = rec["bars"] >= W
                ready = STACK_WARMUP.get(item, {}).get("ready")
                if ready is not None:
                    r = ready.get(sym)
                    rec["formula"] = bool(r is not None and TM.s_of(w.start) >= TM.s_of(r))
                k0, k1 = period_bars(bars, w)
                checks = []
                if memory:
                    for off in MERGE_OFFSETS[wname]:
                        if item in STACK_WARMUP:
                            ok, _ = _stack_merge(book, item, off, w, store_dir, stack_cache)
                            checks.append((f"{off}d", ok, ""))
                            continue
                        j = _first_bar_at(bars, book.data_start_s + off * DAY)
                        ok, mb = merge_check(a_full, merge_values(book, item, j), j, k0, k1)
                        checks.append((f"{off}d", ok, "" if mb < 0 else f"{TM.utc(int(bars.t[mb])):%Y-%m-%d %H:%M}"))
                span0 = rec["bars"] - W
                inside = [r for r in vol_runs if r[1] >= span0 and r[0] <= k1]
                before = [r for r in vol_runs if r[1] < span0]
                rec["zero_volume"] = ("inside the span" if inside else ("before the span" if before else "none"))
                rec["zero_runs"] = "; ".join(f"{TM.utc(int(bars.t[r0])):%Y-%m-%d %H:%M} to "
                                             f"{TM.utc(int(bars.tc[r1])):%Y-%m-%d %H:%M} ({r1 - r0 + 1} bars)"
                                             for r0, r1 in inside + before)
                if before and not inside and a_full is not None:
                    j = before[-1][1] + 1
                    ok, mb = merge_check(a_full, merge_values(book, item, j), j, k0, k1)
                    checks.append(("after zero volume", ok,
                                   "" if mb < 0 else f"{TM.utc(int(bars.t[mb])):%Y-%m-%d %H:%M}"))
                rec["merge"] = "; ".join(f"{n}: {'pass' if ok else 'fail'}" for n, ok, _ in checks)
                rec["merge_bars"] = "; ".join(f"{n}: {mb or '-'}" for n, _, mb in checks)
                merges_ok = all(ok for _, ok, _ in checks)
                rec["examinable"] = bool(rec["kept"] and rec["formula"] and merges_ok and not inside)
                why = []
                if not rec["kept"]:
                    why.append("not examinable (data): the data rule drops the period")
                if not rec["formula"]:
                    why.append(f"warm-up: {rec['bars']} closed bars, W = {W}" if ready is None
                               else "warm-up: not ready at the period's start")
                if not merges_ok:
                    why.append("warm-up: a merge check fails")
                if inside:
                    why.append("not examinable (data): a zero-volume run in its span")
                rec["reason"] = "; ".join(why)
                rec["port_blobs"] = blobs
                rows.append(rec)
    return pd.DataFrame(rows)


def warm_periods(warm: pd.DataFrame, item: str, window: str) -> List[str]:
    """The periods of a window on which an item is examinable (PREREG 4.4)."""
    r = warm[(warm["item"].astype(str) == item) & (warm["window"].astype(str) == window)]
    return list(r.loc[r["examinable"].astype(str).str.lower().isin(["true", "1"]), "period"].astype(str))


def window_ok(symbol: str, window: str, periods: Sequence[str], rule: pd.DataFrame) -> bool:
    """A window is examinable for an item when it is warm on at least 2 of the periods the data rule keeps (T0), or
    on at least half of them (T1, T2)."""
    n_kept = len(kept_periods(symbol, window, rule))
    if n_kept == 0:
        return False
    return len(periods) >= 2 if window == "t0" else 2 * len(periods) >= n_kept


def eligibility(key: str, vid: str, warm: pd.DataFrame, rule: pd.DataFrame) -> dict:
    """
    PREREG 4.5: a variant is eligible when every filter it reads (a pair: both, on the periods on which both are
    warm) is examinable on T0 and on every other window its base must pass, and none is a VST filter. The stacked
    base's own filter is left out (7.3 covers it). When the data rule leaves T0 not examinable (data) for the base,
    its T0 condition is waived: its finalists can then at most pass the second-use windows (7.2).
    """
    b = base_of(key)
    v = B.Variant(vid)
    items = [v.exit] if v.kind == "exit" else list(v.fids)
    rec = dict(base=key, vid=vid if v.kind != "exit" else vid, kind=v.kind, info_only=is_info_only(vid))
    ok = not rec["info_only"]
    reasons = ["VST: information only (its licence)"] if rec["info_only"] else []
    for wname in exam_windows2(b.symbol):
        sets = [set(warm_periods(warm, i, wname)) for i in items]
        common = set.intersection(*sets) if sets else set()
        order = [w.name for w in exam_windows2(b.symbol)[wname][0]]
        rec[f"{wname}_periods"] = ";".join(p for p in order if p in common)
        need = wname in required_windows(key)
        w_ok = window_ok(b.symbol, wname, sorted(common), rule)
        rec[f"{wname}_ok"] = w_ok
        if need and not w_ok:
            if wname == "t0" and not data_examinable(b.symbol, "t0", rule):
                reasons.append("T0 not examinable (data): its condition is waived")
                continue
            ok = False
            reasons.append(f"not examinable on {wname.upper()}")
    rec["eligible"] = bool(ok)
    rec["reason"] = "; ".join(reasons)
    rec["port_blobs"] = port_blobs(vid)
    return rec


WARM_KEY = ["item", "window", "period"]
ELIGIBLE_KEY = ["base", "vid"]


def _read_all(p: Path, key: Sequence[str]) -> pd.DataFrame:
    """Every row of a warm-up or eligibility file in the file's order (strings; ``port_blobs`` '' where absent)."""
    if not Path(p).exists():
        return pd.DataFrame(columns=list(key) + ["port_blobs"])
    d = pd.read_csv(p, dtype=str, keep_default_na=False)
    if "port_blobs" not in d:
        d["port_blobs"] = ""
    return d


def _latest(d: pd.DataFrame, key: Sequence[str]) -> pd.DataFrame:
    """The last row of each key (an item computed again on a changed port follows its old rows, PREREG 3.2)."""
    return d.drop_duplicates(list(key), keep="last").reset_index(drop=True) if len(d) else d


def read_warm(symbol: str, out: Optional[Path] = None, missing_ok: bool = False) -> pd.DataFrame:
    """The warm-up rows of a symbol (``warmup_<symbol>.csv``): the last row of each (item, window, period)."""
    p = Path(STUDY_DIR if out is None else out) / f"warmup_{symbol}.csv"
    if not p.exists() and not missing_ok:
        raise FileNotFoundError(f"{p}: run `warmup --symbol {symbol}` first (PREREG 4.4)")
    d = _latest(_read_all(p, WARM_KEY), WARM_KEY)
    return d.assign(examinable=d["examinable"].map(_truthy)) if "examinable" in d else d


def stale_warm(warm: pd.DataFrame) -> pd.DataFrame:
    """The warm-up rows computed on a study-4 port blob other than the port's of now (PREREG 3.2)."""
    if warm is None or warm.empty:
        return warm.iloc[0:0] if warm is not None else pd.DataFrame()
    got = warm["port_blobs"].map(_blob_text) if "port_blobs" in warm else pd.Series("", index=warm.index)
    want = {i: item_blobs(i) for i in set(warm["item"].astype(str))}
    return warm[[g != want[i] for i, g in zip(warm["item"].astype(str), got)]]


def warmup(symbol: str, ports: Sequence[str] = (), out: Optional[Path] = None,
           store_dir: Path = store.DEFAULT_STORE_DIR, log=print) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    PREREG 4.4-4.5 for a symbol: the warm-up rows of every filter that reads no study-4 port, of every filter and
    Turtle exit whose port is admitted (``ports``), and of the stacked bases' own filters (gold); then the eligible set
    of every base of the symbol. Rows already fixed on the port blob of now are kept (a filter's eligibility is fixed
    once, before its first Development run); new items are added. An item whose rows read another blob of its study-4
    port (the port changed since, PREREG 3.2) is computed again on the port of now: its new warm-up rows and its new
    eligibility are appended after the old ones (which stay in the files; the readers take the last row of each key),
    and the rerun is logged in DEVIATIONS.md. Writes ``warmup_<symbol>.csv``, ``eligible.csv`` and their tables in
    BUILD.md. Returns the warm-up rows in force and every eligibility row in force.
    """
    require_prereg(f"warmup --symbol {symbol}")
    out = Path(STUDY_DIR if out is None else out)
    ports = admitted_ports(ports)
    rule = read_datarule(symbol, out)
    items = [f.fid for f in single_filters2() if f.port is None or f.port in ports]
    if symbol == "BTCUSDm":
        items += [e for e in EXITS2 if PORT_OF[exit_parts(e)[0]] in ports]
    if symbol == "XAUUSDm":
        items += [BASES[k].stack for k in STACKED]
    p = out / f"warmup_{symbol}.csv"
    raw = _read_all(p, WARM_KEY)
    latest = _latest(raw, WARM_KEY)
    stale = set(stale_warm(latest)["item"].astype(str))
    have = set(latest["item"].astype(str)) - stale
    new = [i for i in items if i not in have]
    redo = [i for i in new if i in stale]
    if redo:
        log(f"{symbol}: {redo} read a study-4 port that changed since their warm-up rows: computed again on the port "
            "of now (PREREG 3.2: log the rerun in DEVIATIONS.md)")
    if new:
        book = FilterBook2(symbol, DEV_END, store_dir)
        t0 = time.time()
        rows = warmup_rows(book, new, rule, store_dir).astype({"port_blobs": str})
        log(f"{symbol}: warm-up of {len(new)} items ({time.time() - t0:.0f}s)")
        raw = pd.concat([raw, rows], ignore_index=True) if len(raw) else rows
        out.mkdir(parents=True, exist_ok=True)
        raw.to_csv(p, index=False)
        del book
        gc.collect()
    warm = read_warm(symbol, out, missing_ok=True)
    el = _eligible_rows(symbol, warm, rule, out, log)
    write_block(f"warmup-{symbol}", warmup_table(warm), out)
    write_block("eligible", eligible_table(read_eligible(out)), out)
    return warm, el


def _eligible_rows(symbol: str, warm: pd.DataFrame, rule: pd.DataFrame, out: Path, log=print) -> pd.DataFrame:
    """The eligibility of every single and Turtle exit of the symbol's bases whose warm-up rows are fixed on the port
    of now, computed once per port blob (PREREG 3.2, 4.5); appended to ``eligible.csv``. Returns the rows in force."""
    p = out / "eligible.csv"
    raw = _read_all(p, ELIGIBLE_KEY)
    latest = _latest(raw, ELIGIBLE_KEY)
    keys = lambda d: set(zip(d["base"].astype(str), d["vid"].astype(str)))      # noqa: E731
    fresh = keys(fresh_eligible(latest))
    fixed = keys(latest)
    ready = set(warm["item"].astype(str)) - set(stale_warm(warm)["item"].astype(str)) if len(warm) else set()
    rows = []
    for key, b in BASES.items():
        if b.symbol != symbol:
            continue
        cand = [f for f in SINGLE_IDS2 if f in ready]
        if b.engine == "bars":
            cand += [f"EXIT:{e}" for e in EXITS2 if e in ready]
        for vid in cand:
            if (key, vid) in fresh:
                continue
            if (key, vid) in fixed:
                log(f"{key} {vid}: its eligibility is fixed again on the port of now (PREREG 3.2: log it in "
                    "DEVIATIONS.md)")
            rows.append(eligibility(key, vid, warm, rule))
    if rows:
        new = pd.DataFrame(rows).astype(str)
        raw = pd.concat([raw, new], ignore_index=True) if len(raw) else new
        out.mkdir(parents=True, exist_ok=True)
        raw.to_csv(p, index=False)
    return read_eligible(out)


def read_eligible(out: Optional[Path] = None) -> pd.DataFrame:
    """The eligibility rows in force (``eligible.csv``): the last row of each (base, variant)."""
    p = Path(STUDY_DIR if out is None else out) / "eligible.csv"
    if not p.exists():
        return pd.DataFrame(columns=["base", "vid", "kind", "info_only", "eligible", "reason", "port_blobs"])
    return _latest(_read_all(p, ELIGIBLE_KEY), ELIGIBLE_KEY)


def fresh_eligible(el: pd.DataFrame) -> pd.DataFrame:
    """The eligibility rows fixed on the study-4 port blobs of now (PREREG 3.2); a row of another blob is stale."""
    if el is None or el.empty:
        return el
    got = el["port_blobs"].map(_blob_text) if "port_blobs" in el else pd.Series("", index=el.index)
    return el[[g == port_blobs(v) for v, g in zip(el["vid"].astype(str), got)]]


def _truthy(x) -> bool:
    return str(x).strip().lower() in ("true", "1", "1.0")


def eligible_vids(key: str, vids: Iterable[str], out: Optional[Path] = None) -> set:
    """The eligible variants among ``vids`` (PREREG 4.5): singles and exits by ``eligible.csv``'s rows fixed on the
    port blobs of now; a pair when both its filters are eligible and the periods on which both are warm still make
    every window its base must pass."""
    el = fresh_eligible(read_eligible(out))
    el = el[el["base"] == key].set_index("vid") if len(el) else el
    b = base_of(key)
    rule = read_datarule(b.symbol, out) if len(el) else None
    ok = set()
    for v in vids:
        var = B.Variant(v)
        if var.kind in ("single", "exit"):
            if v in el.index and _truthy(el.loc[v, "eligible"]):
                ok.add(v)
        elif var.kind == "pair":
            a, c = var.fids
            if not (a in el.index and c in el.index and _truthy(el.loc[a, "eligible"])
                    and _truthy(el.loc[c, "eligible"])):
                continue
            good = True
            for wname in required_windows(key):
                common = set(str(el.loc[a, f"{wname}_periods"]).split(";")) & \
                    set(str(el.loc[c, f"{wname}_periods"]).split(";"))
                common.discard("")
                if not window_ok(b.symbol, wname, sorted(common), rule) and not (
                        wname == "t0" and not data_examinable(b.symbol, "t0", rule)):
                    good = False
            if good:
                ok.add(v)
    return ok


def exam_periods(key: str, vid: str, window: str, warm: Dict[str, pd.DataFrame], rule: pd.DataFrame) -> List[str]:
    """
    The periods of a sealed window on which a variant is examined (PREREG 4.4, 7.3): those the data rule keeps and at
    whose start every filter it reads is warm, a stacked base's own filter included. The base is compared on the same
    periods. ``warm``: symbol -> the warm-up rows in force (``read_warm``). An item without warm-up rows, or with rows
    of another blob of its study-4 port than the port's of now, is refused (PREREG 3.2, 4.4).
    """
    b = base_of(key)
    w = warm[b.symbol]
    kept = [p.name for p in kept_periods(b.symbol, window, rule)]
    keep = set(kept)
    for i in variant_items(key, vid):
        r = w[w["item"].astype(str) == i]
        if r.empty:
            raise ValueError(f"{key} {vid}: no warm-up rows of {i} (run `warmup --symbol {b.symbol}`; PREREG 4.4)")
        if len(stale_warm(r)):
            raise StaleRows(f"{key} {vid}: the warm-up rows of {i} read another blob of its study-4 port: run "
                            "`warmup` again (PREREG 3.2)")
        keep &= set(warm_periods(r, i, window))
    return [p for p in kept if p in keep]


def variant_items(key: str, vid: str) -> List[str]:
    """The warm-up items a variant of a base reads (PREREG 4.4, 7.3): its filters (an exit: its own id), and a stacked
    base's round-1 filter; none for the base without a stack and for the always-block reference."""
    v = B.Variant(vid)
    items = [v.exit] if v.kind == "exit" else [f for f in v.fids if f != BLOCK]
    b = base_of(key)
    return items + ([b.stack] if b.stack else [])


def require_fresh_warm(key: str, vids: Iterable[str], out: Optional[Path] = None) -> None:
    """Before an exam or a base rate reads the warm-up rule (PREREG 3.2, 4.4): every item its variants read has warm-up
    rows on the port blob of now."""
    b = base_of(key)
    warm = read_warm(b.symbol, out)
    for v in vids:
        for i in variant_items(key, v):
            r = warm[warm["item"].astype(str) == i]
            if r.empty:
                raise ValueError(f"{key} {v}: no warm-up rows of {i} (run `warmup --symbol {b.symbol}`)")
            if len(stale_warm(r)):
                raise StaleRows(f"{key} {v}: the warm-up rows of {i} read another blob of its study-4 port than the "
                                "port's of now (PREREG 3.2)")


# ───────────────────────────── the score, pairs, candidates (PREREG 3.3, 5, 6) ─────────────────────────────

class StaleRows(RuntimeError):
    """Rows read a study-4 port that has changed since: they must be rerun first (PREREG 3.2)."""


def _kinds(rows: pd.DataFrame) -> pd.Series:
    return rows["vid"].astype(str).map(lambda v: B.Variant(v).kind) if len(rows) else pd.Series(dtype=str)


def refuse_stale(key: str, rows: pd.DataFrame, kinds: Optional[Iterable[str]] = None) -> None:
    """PREREG 3.2: "Any change to a study-4 port before this round's freeze reruns every round 2 row that reads that
    port, and everything chosen from those rows". Raises ``StaleRows`` while a Development row of the given kinds
    (all: None) reads a port blob other than the port's of now: singles and exits are rerun by ``dev``, pairs by
    ``pairs``."""
    r = rows if kinds is None or not len(rows) else rows[_kinds(rows).isin(set(kinds))]
    s = stale_rows(r)
    if len(s):
        bad = sorted(set(s["vid"].astype(str)))
        ks = set(_kinds(s))
        what = (f"`pairs --base {key}`" if ks == {"pair"} else
                f"`dev --base {key}`, then `pairs --base {key}`" if "pair" in ks else f"`dev --base {key}`")
        raise StaleRows(f"{key}: {len(bad)} variants read a study-4 port that changed since (e.g. {bad[:3]}): rerun "
                        f"{what} first (PREREG 3.2)")


def score_dev2(key: str, out: Optional[Path] = None, check_stale: bool = True) -> pd.DataFrame:
    """The Development yardstick of every variant of a base with all 23 quarters (round 1's ``quarter_table``,
    ``yardstick`` and ``mark_better``, unchanged), with this round's eligibility (``eligible_r2``, PREREG 4.5) beside
    FINAL10's (``eligible``). Refuses stale rows."""
    sink, _ = dev_paths2(key, out)
    rows = B.read_rows(sink)
    if check_stale:
        refuse_stale(key, rows)
    q = B.quarter_table(rows[rows["mode"].isin(["sec", "bars"])])
    full = q.groupby("vid")["window"].transform("size") == len(B.DEV_QUARTERS)
    Y = B.yardstick(q[full], n_quarters=len(B.DEV_QUARTERS))
    if Y.empty:
        return Y
    if (Y["vid"] == BASE).any():
        Y = B.mark_better(Y)
    folder = Path(STUDY_DIR if out is None else out)
    ok = eligible_vids(key, list(Y["vid"]), out) if (folder / "eligible.csv").exists() else set()
    Y["eligible_r2"] = [v in ok for v in Y["vid"]]
    return Y


def stage2_pairs2(key: str, Y: pd.DataFrame, out: Optional[Path] = None) -> List[str]:
    """
    PREREG 3.3: the AND of every pair among the base's three best eligible single filters by Development score, only
    filters whose score is strictly above the base's (ties: the higher mean profit per quarter, then the id; round
    1's ``_rank``); fewer than two such filters: no pairs. Refuses before every single of the base is complete and
    its eligibility fixed.
    """
    have = set(Y["vid"]) if "vid" in Y else set()
    miss = [f for f in SINGLE_IDS2 if f not in have]
    if miss:
        raise ValueError(f"{key}: stage 2 needs every single's Development result first; missing {miss[:5]} ...")
    el = fresh_eligible(read_eligible(out))
    fixed = set(el.loc[el["base"] == key, "vid"]) if len(el) else set()
    lack = [f for f in SINGLE_IDS2 if f not in fixed]
    if lack:
        raise EligibilityError(f"{key}: the eligibility of {lack[:5]} is not fixed in BUILD.md on the study-4 port "
                               "blobs of now (run `warmup`; PREREG 3.2, 4.5)")
    Y = B.mark_better(Y)
    s = B._rank(Y[(Y["kind"] == "single") & Y["beats_base_score"] & Y["eligible_r2"].astype(bool)])["vid"].head(3)
    s = s.tolist()
    return [pair_vid2(a, c) for i, a in enumerate(s) for c in s[i + 1:]]


def candidates2(Y: pd.DataFrame) -> List[str]:
    """PREREG 6: the three "better" eligible variants with the highest Development scores (``B.candidates`` on the
    eligible variants and the base). ``Y`` is the table a selection may read (``dev_selectable2``): its pairs are the
    stage-2 pairs of now."""
    return B.candidates(Y[(Y["vid"] == BASE) | Y["eligible_r2"].astype(bool)].reset_index(drop=True))


def _pair_vids(rows: pd.DataFrame) -> List[str]:
    return sorted({v for v, k in zip(rows["vid"].astype(str), _kinds(rows)) if k == "pair"}) if len(rows) else []


def dev_selectable2(key: str, out: Optional[Path] = None) -> Tuple[pd.DataFrame, List[str], List[str]]:
    """
    The Development rows a selection may read (PREREG 3.2, 3.3, 6): the base, every single and Turtle exit, and of
    the pairs only those that stage 2 chooses from the singles' ranking of now. Returns (that table, the stage-2
    pairs, the pair rows that 3.3 does not choose now). The last were chosen from an earlier ranking, before a study-4
    port changed (3.2: "everything chosen from those rows" is chosen again): they are listed, counted in multiple
    testing like every variant run, and never ranked. A stale row is refused (``refuse_stale``), and so is a stage-2
    pair without its 23 quarters (run ``pairs``).
    """
    Y = score_dev2(key, out)
    if Y.empty or not (Y["vid"] == BASE).any():
        raise ValueError(f"{key}: the base has no Development result yet (run `dev --base {key}`)")
    pairs = stage2_pairs2(key, Y, out)
    missing = [p for p in pairs if p not in set(Y["vid"])]
    if missing:
        raise ValueError(f"{key}: the stage-2 pairs {missing} have no 23 Development quarters yet (run `pairs --base "
                         f"{key}`; PREREG 3.3)")
    others = [v for v in _pair_vids(B.read_rows(dev_paths2(key, out)[0])) if v not in pairs]
    return Y[(Y["kind"] != "pair") | Y["vid"].isin(pairs)].reset_index(drop=True), pairs, others


def run_pairs2(key: str, out: Optional[Path] = None, workers: int = 4, ports: Sequence[str] = (),
               store_dir: Path = store.DEFAULT_STORE_DIR, cache_dir: Optional[Path] = None, log=print) -> List[str]:
    """
    Stage 2 of a base (PREREG 3.3), the ``pairs`` command: the pairs of its three best eligible singles beating the
    base, ranked on the singles of now (a stale single or exit is refused: rerun ``dev`` first), then their
    Development runs, a stale one rerun (``_done2``). A pair row that reads a study-4 port changed since and that 3.3
    no longer chooses is rerun too (PREREG 3.2: "every round 2 row that reads that port" is rerun) and reported as not
    chosen. Returns the stage-2 pairs.
    """
    require_prereg(f"pairs --base {key}")
    rows = B.read_rows(dev_paths2(key, out)[0])
    refuse_stale(key, rows, kinds=("base", "identity", "single", "exit"))
    pairs = stage2_pairs2(key, score_dev2(key, out, check_stale=False), out)
    stale = set(stale_rows(rows)["vid"].astype(str)) if len(rows) else set()
    again = [v for v in _pair_vids(rows) if v in stale and v not in pairs]
    log(f"{key}: stage-2 pairs {pairs}" + (f"; pair rows not chosen by 3.3 now, rerun because they read a study-4 port "
                                           f"changed since (PREREG 3.2): {again}" if again else ""))
    if pairs or again:
        run_dev2(key, list(pairs) + again, out, workers, store_dir=store_dir, cache_dir=cache_dir, ports=ports, log=log)
    return pairs


def score_confirm2(key: str, out: Optional[Path] = None, seeds: Sequence[int] = SEEDS,
                   vids: Optional[Iterable[str]] = None) -> pd.DataFrame:
    """The confirmation's yardstick: the median of the eight timings per quarter of ``vids`` (None: every variant
    confirmed), complete or refused. A stale row anywhere in the file is refused (PREREG 3.2: rerun ``confirm``, which
    reruns it)."""
    rows = B.read_rows(Path(STUDY_DIR if out is None else out) / f"confirm_{key}.csv")
    if len(stale_rows(rows)):
        bad = sorted(set(stale_rows(rows)["vid"].astype(str)))
        raise StaleRows(f"{key}: confirmation rows of {bad} read a study-4 port that changed since: rerun `confirm "
                        f"--base {key}` (PREREG 3.2)")
    if vids is not None:
        rows = rows[rows["vid"].astype(str).isin(set(vids))]
    rows = rows[rows["mode"] == "ticks"]
    q = B.quarter_table(rows)
    if len(q) and not (q["runs"] == len(seeds)).all():
        raise ValueError(f"{key}: the confirmation is not complete (a quarter without its {len(seeds)} timings)")
    return B.mark_better(B.yardstick(q, n_quarters=len(B.DEV_QUARTERS)))


def confirm2(key: str, out: Optional[Path] = None, workers: int = 4, store_dir: Path = store.DEFAULT_STORE_DIR,
             log=print) -> Tuple[List[str], List[str]]:
    """
    The ``confirm`` command (PREREG 6): the base and its candidates of now (``dev_selectable2``, ``candidates2``) on
    the 23 quarters on raw ticks under the eight timings; a confirmation row that reads a study-4 port changed since is
    rerun too, a former candidate's included (PREREG 3.2). Returns (the candidates, the variants rerun beside them).
    """
    Y, _, _ = dev_selectable2(key, out)
    cands = candidates2(Y)
    rows = B.read_rows(Path(STUDY_DIR if out is None else out) / f"confirm_{key}.csv")
    again = sorted(set(stale_rows(rows)["vid"].astype(str)) - set(cands) - {BASE}) if len(rows) else []
    if again:
        log(f"{key}: confirmation rows of {again} read a study-4 port changed since: rerun beside the candidates "
            "(PREREG 3.2)")
    if not cands and not again:
        log(f"{key}: no candidate, nothing to confirm (PREREG 6)")
        return cands, again
    run_confirm2(key, cands + again, out, workers, store_dir, log)
    return cands, again


def choose2(out: Optional[Path] = None, keys: Sequence[str] = tuple(BASES)) -> Dict[str, dict]:
    """PREREG 6 per base: the stage-2 pairs of now (3.3), the candidates, the confirmation (tick bases) and the
    finalists; no "better" eligible variant: no finalist ("no filter improved it")."""
    require_prereg("select")
    res = {}
    for key in keys:
        Y, pairs, others = dev_selectable2(key, out)
        cands = candidates2(Y)
        Yc = None
        if cands and base_of(key).engine == "ticks":
            Yc = score_confirm2(key, out, vids=[BASE] + cands)
            missing = [v for v in [BASE] + cands if v not in set(Yc["vid"])]
            if missing:
                raise ValueError(f"{key}: {missing} have not been confirmed (run `confirm --base {key}`)")
        res[key] = dict(dev=Y, confirm=Yc, candidates=cands, finalists=B.finalists(cands, Yc) if cands else [],
                        pairs=pairs, not_chosen=others)
    return res


def selection_frame(choice: Dict[str, dict]) -> pd.DataFrame:
    """The selection the audit recomputes (PREREG 6): per base its candidates with Development and confirmed scores,
    "better" in both formats, and the finalists in order."""
    rows = []
    for key, c in choice.items():
        Y = c["dev"].set_index("vid") if len(c["dev"]) else None
        Yc = c["confirm"].set_index("vid") if c["confirm"] is not None else None
        for i, v in enumerate(c["candidates"]):
            rows.append(dict(base=key, candidate=v, rank=i + 1,
                             dev_score=round(float(Y.loc[v, "score"]), 9) if Y is not None else np.nan,
                             dev_better=bool(Y.loc[v, "better"]) if Y is not None else False,
                             confirmed_score=round(float(Yc.loc[v, "score"]), 9) if Yc is not None else np.nan,
                             confirmed_better=bool(Yc.loc[v, "better"]) if Yc is not None else np.nan,
                             finalist=(c["finalists"].index(v) + 1) if v in c["finalists"] else 0))
        if not c["candidates"]:
            rows.append(dict(base=key, candidate="", rank=0, finalist=0))
    return pd.DataFrame(rows)


# ───────────────────────────── the freeze (PREREG 6) ─────────────────────────────

class CodeChanged(RuntimeError):
    """The code or the interpreter differs from what FINALISTS.md records: the exam refuses (PREREG 6)."""


def env_versions() -> Dict[str, str]:
    """The interpreter and library versions the results depend on (PREREG 6)."""
    import numba
    return {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
            "numba": numba.__version__}


def code_identity() -> Dict[str, str]:
    """Path -> git blob id of every file of CODE_FILES2 and PORT_FILES2 that exists."""
    out = {}
    for p in CODE_FILES2 + PORT_FILES2:
        path = REPO_ROOT / p
        if path.exists():
            out[p] = blob_id(path)
    return out


FAMILY_RULES = {
    "ST": "the Supertrend (10, 3) trend of the bar is +1 for a long, -1 for a short",
    "PMAX": "the PMax direction is +1 for a long, -1 for a short",
    "PPST": "the Pivot Point SuperTrend trend is +1 for a long, -1 for a short",
    "AT": "the AlphaTrend colour is green for a long (AT > AT two bars back; on a tie AT one bar back > AT three bars "
          "back), red for a short",
    "RMI": "the RMI Trend Sniper state is positive for a long, negative for a short",
    "VST": "the Volume SuperTrend AI direction is up for a long, down for a short (information only)",
    "PSX": "Precision Sniper's trend state: fast EMA above slow EMA and close above trend EMA for a long, the mirror "
           "for a short",
    "SMB": "the last break (BOS or CHoCH) of Smart Money Breakout was bullish for a long, bearish for a short",
    "E200": "the close is above EMA(200) for a long, below for a short",
    "ADX20": "ADX(14, 14) is above 20 (both sides then, neither otherwise)",
    "DE50": "the daily close is above its own EMA(50) for a long, below for a short",
}


def rule_text2(key: str, vid: str) -> str:
    """A variant in words (FINALISTS.md)."""
    b = base_of(key)
    v = B.Variant(vid)
    stack = f"{b.stack} (the stacked base's filter) AND " if b.stack else ""
    if v.kind == "base":
        return "the design as published (no filter)" if not b.stack else f"the design with {b.stack} (the stacked base)"
    if v.kind == "exit":
        fam, tf = exit_parts(v.exit)
        what = "AlphaTrend's SELL / BUY label" if fam == "AT" else f"the {fam} sell / buy event"
        return f"exit at the close of the {tf} bar with {what} against the position, filled at the next M1 open"
    parts = [f"{f}: {FAMILY_RULES[filter_of2(f).family]}, on closed {filter_of2(f).tf} bars" for f in v.fids]
    return stack + " AND ".join(parts)


def freeze2(choice: Dict[str, dict], study_dir: Optional[Path] = None, note: str = "") -> Path:
    """
    FINALISTS.md (per base its finalists in words with their Development and confirmed scores, the selection's sha256
    and its audit, the git blob ids of the code and ports, the interpreter and library versions) and its sha256
    (PREREG 6). Refuses to overwrite a freeze, and refuses before an independent audit of the selection
    (``AUDIT.md`` in the study folder naming the sha256 of ``selection.csv``) matched it.
    """
    require_prereg("freeze")
    d = Path(STUDY_DIR if study_dir is None else study_dir)
    f, h = d / "FINALISTS.md", d / "FINALISTS.md.sha256"
    if f.exists() or h.exists():
        raise FileExistsError(f"{f} already exists: a freeze is written once")
    sel = selection_frame(choice)
    sel_bytes = sel.to_csv(index=False).encode("utf-8")
    sel_hash = hashlib.sha256(sel_bytes).hexdigest()
    audit = d / "AUDIT.md"
    if not audit.exists() or sel_hash not in audit.read_text(encoding="utf-8"):
        raise PermissionError(f"freeze: {audit} must exist and name the sha256 of the selection it matched "
                              f"({sel_hash}; PREREG 6: the independent audit comes before the freeze)")
    lines = [f"# {STUDY_NAME}: the finalists (frozen)", "",
             f"Written {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%M} UTC, before T0, T1, T2 or the forward window was "
             "computed for anything. The sha256 of this file is in `FINALISTS.md.sha256`.", ""]
    if note:
        lines += [note, ""]
    lines += ["| Base | Finalist | Rule | Development score | Confirmed score |", "|---|---|---|---|---|"]
    for key, c in choice.items():
        name = base_of(key).name
        if not c["finalists"]:
            lines.append(f"| {name} | none | no filter improved it | | |")
            continue
        Y = c["dev"].set_index("vid")
        Yc = c["confirm"].set_index("vid") if c["confirm"] is not None else None
        for vid in c["finalists"]:
            dev = f"{float(Y.loc[vid, 'score']):.3f}"
            cf = f"{float(Yc.loc[vid, 'score']):.3f}" if Yc is not None and vid in Yc.index else ""
            lines.append(f"| {name} | `{vid}` | {rule_text2(key, vid)} | {dev} | {cf} |")
    stage2 = [(key, c["pairs"], c.get("not_chosen") or []) for key, c in choice.items() if c.get("pairs") is not None]
    if stage2:
        lines += ["", "Stage 2 (PREREG 3.3), the pairs chosen from the singles' Development ranking:", ""]
        for key, pairs, others in stage2:
            text = ", ".join(f"`{p}`" for p in pairs) or "none (fewer than two eligible singles beat the base)"
            if others:
                text += ("; pair rows that 3.3 no longer chooses (chosen before a study-4 port changed, PREREG 3.2; "
                         "never ranked): " + ", ".join(f"`{p}`" for p in others))
            lines.append(f"- {base_of(key).name}: {text}")
    lines += ["", f"Selection: `selection.csv`, sha256 {sel_hash}; audited in `AUDIT.md`.", "",
              "Code (git blob ids):", ""]
    lines += [f"- `{p}`: {bid}" for p, bid in code_identity().items()]
    lines += ["", "Interpreter and libraries:", ""] + [f"- {k}: {v}" for k, v in env_versions().items()]
    body = ("\n".join(lines) + "\n").encode("utf-8")
    d.mkdir(parents=True, exist_ok=True)
    (d / "selection.csv").write_bytes(sel_bytes)
    f.write_bytes(body)
    h.write_text(f"{hashlib.sha256(body).hexdigest()}  FINALISTS.md\n", encoding="utf-8")
    return f


def frozen_code(study_dir: Optional[Path] = None) -> Tuple[Dict[str, str], Dict[str, str]]:
    """The blob ids and versions FINALISTS.md records."""
    text = (Path(STUDY_DIR if study_dir is None else study_dir) / "FINALISTS.md").read_text(encoding="utf-8")
    blobs = dict(re.findall(r"^- `([^`]+)`: ([0-9a-f]{40})\s*$", text, flags=re.M))
    vers = dict(re.findall(r"^- (python|numpy|pandas|numba): (\S+)\s*$", text, flags=re.M))
    return blobs, vers


def check_frozen_code(study_dir: Optional[Path] = None) -> None:
    """PREREG 6: the exam runs on the blobs and versions FINALISTS.md records, and refuses other ones."""
    blobs, vers = frozen_code(study_dir)
    now = code_identity()
    diff = [p for p, bid in blobs.items() if now.get(p) != bid] + [p for p in now if p not in blobs]
    vdiff = [k for k, v in vers.items() if env_versions().get(k) != v]
    if diff or vdiff:
        raise CodeChanged(f"the code or the interpreter differs from FINALISTS.md: files {diff}, versions {vdiff} "
                          "(PREREG 3.2, 6: the exam runs on the recorded blobs)")


def _cell(s) -> str:
    return B._cell(s)


def read_finalists2(study_dir: Optional[Path] = None) -> Dict[str, List[str]]:
    """The frozen finalists per base from FINALISTS.md's table (| Base | Finalist | ...), found by their column names;
    a base by its name or key; every id checked (``check_vids2``)."""
    d = Path(STUDY_DIR if study_dir is None else study_dir)
    text = (d / "FINALISTS.md").read_text(encoding="utf-8")
    names = {}
    for k, b in BASES.items():
        names[_cell(b.name)] = k
        names[_cell(k)] = k
    out: Dict[str, List[str]] = {}
    cols = None
    tables = 0
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            cols = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cols is None:
            low = [_cell(c) for c in cells]
            if "base" in low and "finalist" in low:
                cols = (low.index("base"), low.index("finalist"))
                tables += 1
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
            continue
        key = names.get(_cell(cells[cols[0]]))
        if key is None:
            raise ValueError(f"FINALISTS.md: unknown base {cells[cols[0]]!r}")
        fins = out.setdefault(key, [])
        vid = cells[cols[1]].strip().strip("`").strip()
        if _cell(vid) in ("", "none", "-", "—", "n/a"):
            continue
        check_vids2([vid])
        if B.Variant(vid).kind not in ("single", "pair", "exit") or vid == BLOCK:
            raise ValueError(f"FINALISTS.md: {key}'s finalist {vid!r} is not a filter variant")
        if vid not in fins:
            fins.append(vid)
    if not tables:
        raise ValueError(f"{d / 'FINALISTS.md'}: no table with a Base and a Finalist column")
    return out


# ───────────────────────────── the exam (PREREG 7) ─────────────────────────────

def exam_paths(key: str, out: Optional[Path] = None) -> Dict[str, Path]:
    out = Path(STUDY_DIR if out is None else out)
    return {"ticks": out / f"exam_{key}.csv", "sec": out / f"exam_sec_{key}.csv",
            "bars": out / f"exam_{key}.csv", "daily": out / f"daily_exam_{key}.csv",
            "baskets": out / f"baskets_exam_{key}.csv", "forward": out / f"forward_{key}.csv",
            "daily_forward": out / f"daily_forward_{key}.csv"}


def run_exam2(key: str, vids: Optional[Sequence[str]] = None, out: Optional[Path] = None, workers: int = 4,
              store_dir: Path = store.DEFAULT_STORE_DIR, cache_dir: Optional[Path] = None, log=print) -> pd.DataFrame:
    """
    PREREG 7, after both freezes only: each finalist (FINALISTS.md by default) and its base on every sealed window of
    the symbol, on the periods the data rule keeps. Tick bases: each period on raw ticks under the eight timings (a
    T0 period whose raw ticks do not prepare: per second, labelled so), and per second beside them with the baskets
    (the share blocked) and the continuous accounts: one per stretch of consecutive kept periods, each from its own
    per-second prepare (``stretches``; the window's own account when no period is dropped). The Turtle on the M1-bar
    model, one call per stretch the same way. Then the forward window per second / on the M1-bar model (information).
    The plan, the guard, the code identity and the warm-up rows' port blobs are checked before anything is read.
    """
    require_prereg(f"exam --base {key}")
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    for name, (qs, cont) in exam_windows2(b.symbol).items():
        guard_windows(b.symbol, qs + (cont,), f"{key} exam")
    check_frozen_code(out)
    fins = list(read_finalists2(out).get(key, [])) if vids is None else list(vids)
    check_vids2(fins)
    vids = [BASE] + [v for v in fins if v != BASE]
    rule = read_datarule(b.symbol, out)
    require_fresh_warm(key, vids, out)
    paths = exam_paths(key, out)
    fw = B.forward_window(b.symbol, store_dir)
    guard(b.symbol, fw.start, fw.end, f"{key} forward")
    res = []
    for name in exam_windows2(b.symbol):
        runs = exam_stretches(b.symbol, name, rule)
        if not runs:
            log(f"{key} {name.upper()}: no period kept by the data rule")
            continue
        if b.engine == "bars":
            for ps, cont in runs:
                res.append(run_bar_stage2(key, vids, ps + (cont,), paths["bars"], paths["daily"], store_dir=store_dir,
                                          cache_dir=cache_dir, log=log, baskets_sink=paths["baskets"]))
            continue
        sec_only = set(sec_only_periods(b.symbol, rule)) if name == "t0" else set()
        ticks = tuple(w for ps, _ in runs for w in ps if w.name not in sec_only)
        if ticks:
            res.append(run_tick_stage2(key, vids, ticks, paths["ticks"], workers, SEEDS, store_dir, log))
        for ps, cont in runs:
            res.append(run_sec_stage2(key, vids, ps + (cont,), paths["sec"], paths["daily"], workers, None,
                                      store_dir, log, baskets_sink=paths["baskets"], basket_vids=vids))
    if b.engine == "bars":
        res.append(run_bar_stage2(key, vids, (fw,), paths["forward"], paths["daily_forward"], store_dir=store_dir,
                                  cache_dir=cache_dir, log=log))
    else:
        res.append(run_sec_stage2(key, vids, (fw,), paths["forward"], paths["daily_forward"], workers, None,
                                  store_dir, log))
    return pd.concat(res, ignore_index=True) if res else pd.DataFrame(columns=COLUMNS2)


def exam_missing2(key: str, vids: Sequence[str], out: Optional[Path] = None) -> List[str]:
    """What ``run_exam2`` has not written yet for the base and ``vids`` (empty: the exam is complete): every kept
    period of every sealed window (raw ticks under the eight timings, or per second where only that prepares) and
    the per-second periods with the continuous account of each stretch of consecutive kept periods; the Turtle on the
    M1-bar model."""
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    vids = [BASE] + [v for v in vids if v != BASE]
    paths = exam_paths(key, out)
    rule = read_datarule(b.symbol, out)
    miss = []
    for name in exam_windows2(b.symbol):
        runs = exam_stretches(b.symbol, name, rule)
        if not runs:
            continue
        cover = tuple(w for ps, cont in runs for w in ps + (cont,))
        if b.engine == "bars":
            done = _done2(B.read_rows(paths["bars"]), cover, "bars")
            miss += [f"{v} {name.upper()} (M1-bar model)" for v in vids if v not in done]
            continue
        sec_only = set(sec_only_periods(b.symbol, rule)) if name == "t0" else set()
        ticks = tuple(w for ps, _ in runs for w in ps if w.name not in sec_only)
        if ticks:
            done = _done2(B.read_rows(paths["ticks"]), ticks, "ticks", SEEDS)
            miss += [f"{v} {name.upper()} (raw ticks, {len(SEEDS)} timings)" for v in vids if v not in done]
        done = _done2(B.read_rows(paths["sec"]), cover, "sec")
        miss += [f"{v} {name.upper()} (per second)" for v in vids if v not in done]
    return miss


# the base-filter pairs of PREREG 4.6: their T1 is "not a clean test"
T1_NOT_CLEAN2 = {"xau_v3lite": ("ST-H4", "ADX20-H4"), "xau_top1": ("ST-H4", "ADX20-H4"),
                 "xau_top2": ("ST-H4", "ADX20-H4"), "btc_top2": ("ST-H4",), "btc_turtle": ("ST-H4", "EXIT:X-ST-H4")}


def _period_table(key: str, rows_ticks: pd.DataFrame, rows_sec: pd.DataFrame, periods: Sequence[Window],
                  sec_only: Iterable[str]) -> pd.DataFrame:
    """Per variant and period: the median of the eight raw-tick timings (the Turtle: its one M1-bar run), or the
    per-second run where only that prepares (PREREG 7.1)."""
    sec_only = set(sec_only)
    tick_ps = [w for w in periods if w.name not in sec_only]
    sec_ps = [w for w in periods if w.name in sec_only]
    parts = []
    if tick_ps:
        parts.append(B.quarter_table(rows_ticks, tick_ps).assign(mode="ticks"))
    if sec_ps:
        parts.append(B.quarter_table(rows_sec[rows_sec["mode"] == "sec"], sec_ps).assign(mode="sec"))
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["vid", "window", "net", "dd"])


def share_blocked(baskets: pd.DataFrame, vid: str, periods: Sequence[str]) -> float:
    """The share of the base's baskets (trades) that the variant does not open: the base's baskets whose opening time
    and side the variant does not reproduce, over the periods examined (PREREG 7.1). NaN without a base basket."""
    if baskets is None or baskets.empty:
        return float("nan")
    d = baskets[baskets["window"].astype(str).isin(set(periods)) & (baskets["open_ms"].astype(np.int64) >= 0)]

    def of(v):
        g = d[d["vid"].astype(str) == v]
        return set(zip(g["window"].astype(str), g["open_ms"].astype(np.int64), g["side"].astype(str)))
    base = of(BASE)
    if not base:
        return float("nan")
    return 1.0 - len(base & of(vid)) / len(base)


def window_word(fin: dict, base: dict) -> str:
    """PREREG 7.1: "passes" (round 1's ``exam_pass``), "passes (loses less)" where the base's mean per period is 0 or
    below and the finalist's own mean is not above 0, or "fails"."""
    if not B.exam_pass(fin, base):
        return "fails"
    if base["mean_q"] <= 0 and fin["mean_q"] <= 0:
        return "passes (loses less)"
    return "passes"


def exam_verdict2(key: str, vids: Sequence[str], out: Optional[Path] = None) -> pd.DataFrame:
    """
    The words per finalist and sealed window (PREREG 7): the finalist and its base on the same periods (the data rule's
    and the warm-up rule's), the window's score and mean per period (round 1's ``window_score``), "passes", "passes
    (loses less)", "fails" or "not examinable", the share blocked, and the labels; then the overall word: a primary
    base's finalist "passes the exam" when it passes T0 and T1 (and T2 on gold); with T0 not examinable at most
    "passes the second-use windows"; a stacked base's verdict is information-weighted.
    """
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    rule = read_datarule(b.symbol, out)
    warm = {b.symbol: read_warm(b.symbol, out)}
    paths = exam_paths(key, out)
    rows_main = B.read_rows(paths["ticks"])
    rows_sec = B.read_rows(paths["sec"])
    if b.engine == "bars":
        rows_main = rows_main[rows_main["mode"] == "bars"]
    else:
        rows_main = rows_main[rows_main["mode"] == "ticks"]
    bask = pd.read_csv(paths["baskets"]) if paths["baskets"].exists() else pd.DataFrame(columns=BASKET_COLUMNS)
    sec_only = sec_only_periods(b.symbol, rule) if b.engine == "ticks" else []
    out_rows = []
    for vid in vids:
        rec = dict(base=key, vid=vid, role=b.role)
        words = {}
        for name, (qs, _) in exam_windows2(b.symbol).items():
            ps = exam_periods(key, vid, name, warm, rule)
            pw = [w for w in qs if w.name in ps]
            rec[f"{name}_periods"] = ";".join(ps)
            enough = len(ps) >= 2 if name == "t0" else (2 * len(ps) >= len(kept_periods(b.symbol, name, rule))
                                                        and len(ps) > 0)
            if not data_examinable(b.symbol, name, rule):
                words[name] = "not examinable (data)"
            elif not enough:
                words[name] = "not examinable (warm-up)"
            else:
                q = _period_table(key, rows_main, rows_sec, pw, sec_only if name == "t0" else ())
                fq, bq = q[q["vid"] == vid], q[q["vid"] == BASE]
                if len(fq) != len(pw) or len(bq) != len(pw):
                    raise ValueError(f"{key} {vid} {name}: not every period ran")
                sf, sb = B.window_score(fq), B.window_score(bq)
                words[name] = window_word(sf, sb)
                rec.update({f"{name}_score": sf["score"], f"{name}_base_score": sb["score"],
                            f"{name}_mean_q": sf["mean_q"], f"{name}_base_mean_q": sb["mean_q"]})
                if b.engine == "ticks" and len(rows_sec):          # the per-second figures beside them (7.1)
                    qs_ = B.quarter_table(rows_sec[rows_sec["mode"] == "sec"], pw)
                    fs, bs_ = qs_[qs_["vid"] == vid], qs_[qs_["vid"] == BASE]
                    if len(fs) == len(pw) and len(bs_) == len(pw):
                        rec[f"{name}_score_sec"] = B.window_score(fs)["score"]
                        rec[f"{name}_base_score_sec"] = B.window_score(bs_)["score"]
            rec[f"{name}_word"] = words[name]
            rec[f"{name}_share_blocked"] = share_blocked(bask, vid, ps)
            labels = []
            if name == "t0":
                labels.append("T0's merge check is the weaker one (7 days)")
                if len(ps) == 2:
                    labels.append("examined on two T0 periods only")
                if b.symbol.startswith("BTC"):
                    labels.append("the BTC stub (six weeks) weighs as much as a full quarter")
                if set(ps) & set(sec_only):
                    labels.append(f"scored per second with one loop timing on {sorted(set(ps) & set(sec_only))}")
            if b.role == "primary" and name in ("t1", "t2"):
                labels.append("second use (the bases' and round 1's results there are known; PREREG 7.2)")
            if name == "t1" and any(f in T1_NOT_CLEAN2.get(b.design if b.role == "primary" else "", ())
                                    for f in B.Variant(vid).fids + ((vid,) if vid.startswith("EXIT:") else ())):
                labels.append("not a clean test (PREREG 4.6)")
            if b.role == "stacked" and name != "t0":
                labels.append("information (the stacked bases were chosen on T1 and T2)")
            rec[f"{name}_labels"] = "; ".join(labels)
        rec.update(continuous_figures(key, vid, rows_sec if b.engine == "ticks" else rows_main, rule))
        rec.update(information_words(key, vid, out))
        rec["verdict"], rec["supports_live"] = overall_word(key, words, vid)
        out_rows.append(rec)
    df = pd.DataFrame(out_rows)
    _cross_check_round1(key, rows_main, df)
    return df


def continuous_figures(key: str, vid: str, rows: pd.DataFrame, rule: pd.DataFrame) -> dict:
    """
    PREREG 7.1: the continuous accounts of each sealed window beside the verdict, for the finalist and its base: final
    equity, max drawdown % and CAGR / drawdown (per second for the tick bases, the M1-bar model for the Turtle). One
    account per stretch of consecutive kept periods (``stretches``; study 4's 3.7): ``t0_cont_final`` and so on when
    the data rule drops no period of the window, else ``t0-a_cont_final``, ``t0-b_cont_final`` ... with the label
    ``t0_cont_label`` naming the stretches and the dropped periods.
    """
    out = {}
    b = base_of(key)
    mode = "bars" if b.engine == "bars" else "sec"
    r = rows[(rows["mode"] == mode)] if len(rows) else rows
    for name in exam_windows2(b.symbol):
        note = stretch_note(b.symbol, name, rule)
        if note:
            out[f"{name}_cont_label"] = note
        for _, cont in exam_stretches(b.symbol, name, rule):
            tag = cont.name.lower()
            for who, v in (("", vid), ("base_", BASE)):
                g = r[(r["vid"].astype(str) == v) & (r["window"].astype(str) == cont.name)] if len(r) else r
                if not len(g):
                    continue
                g = g.iloc[-1]
                final, dd = float(g["final_equity"]), float(g["max_dd_pct"])
                years = (TM.s_of(cont.end) - TM.s_of(cont.start)) / (365.25 * DAY)
                cagr = ((final / ACCOUNT) ** (1.0 / years) - 1.0) * 100.0 if final > 0 else -100.0
                out[f"{tag}_cont_{who}final"] = final
                out[f"{tag}_cont_{who}dd"] = dd
                out[f"{tag}_cont_{who}cagr_dd"] = cagr / dd if dd > 0 else float("nan")
    return out


def information_words(key: str, vid: str, out: Optional[Path] = None) -> dict:
    """PREREG 7.4: the forward window (information) and its two re-scores (information-weighted) with the same
    comparison, each as one continuous account; "" where it has not run."""
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    mode = "bars" if b.engine == "bars" else "sec"
    res = {}
    for name, path in (("forward", out / f"forward_{key}.csv"), ("fwd-1", out / f"rescore_{key}.csv"),
                       ("fwd-2", out / f"rescore_{key}.csv")):
        rows = B.read_rows(path)
        rows = rows[(rows["mode"] == mode) & (rows["window"].astype(str) == name)] if len(rows) else rows
        f, bs = (rows[rows["vid"].astype(str) == v] if len(rows) else rows for v in (vid, BASE))
        if not len(f) or not len(bs):
            res[f"{name}_word"] = ""
            continue
        w = Window("x", name, name, str(f["start"].iloc[-1]), str(f["end"].iloc[-1]), True)
        q = B.quarter_table(pd.concat([f, bs]), [w])
        res[f"{name}_word"] = window_word(B.window_score(q[q["vid"] == vid]), B.window_score(q[q["vid"] == BASE]))
        res[f"{name}_net"], res[f"{name}_base_net"] = float(f["net"].iloc[-1]), float(bs["net"].iloc[-1])
    return res


def _cross_check_round1(key: str, rows: pd.DataFrame, verdict: pd.DataFrame) -> None:
    """
    Round 1's own ``exam_verdict``, unchanged, on T1 (and T2 on gold) for a primary base: where a finalist is examined
    on every period of such a window, its pass must be round 1's. The column ``<w>_pass_round1`` records round 1's
    word; a disagreement is an error (the period subsets of this round are then wrong).
    """
    b = base_of(key)
    if b.role != "primary" or verdict.empty:
        return
    try:
        r1 = B.exam_verdict(b.design, rows, list(verdict["vid"])).set_index("vid")
    except ValueError:                       # a period dropped or not run: round 1's format needs every quarter
        return
    for name, (qs, _) in B.exam_windows(b.symbol).items():
        col = f"{name}_pass"
        if col not in r1:
            continue
        verdict[f"{name}_pass_round1"] = [bool(r1.loc[v, col]) for v in verdict["vid"]]
        for i, r in verdict.iterrows():
            if r[f"{name}_periods"] == ";".join(w.name for w in qs) and str(r[f"{name}_word"]).startswith(
                    ("passes", "fails")):
                if (r[f"{name}_word"] != "fails") != bool(r1.loc[r["vid"], col]):
                    raise AssertionError(f"{key} {r['vid']} {name}: this round's word {r[f'{name}_word']!r} is not "
                                         f"round 1's exam_pass ({bool(r1.loc[r['vid'], col])})")


def overall_word(key: str, words: Dict[str, str], vid: str) -> Tuple[str, bool]:
    """PREREG 7.2-7.3: the overall word, and whether it can support a live proposal."""
    b = base_of(key)
    ok = ("passes", "passes (loses less)")
    if b.role == "stacked":
        w = words.get("t0", "")
        return f"information-weighted: T0 {w}", False
    second = [n for n in words if n != "t0"]
    failed = [n.upper() for n in ("t0",) + tuple(second) if words.get(n) not in ok]
    live = not is_info_only(vid) and all(words.get(n) == "passes" for n in ("t0",) + tuple(second))
    if words.get("t0", "").startswith("not examinable"):
        if all(words.get(n) in ok for n in second):
            return "passes the second-use windows (T0 not examinable)", False
        return "fails the exam (" + ", ".join(n.upper() for n in second if words.get(n) not in ok) + ")", False
    if not failed:
        return "passes the exam", live
    return "fails the exam (" + ", ".join(failed) + ")", False


def run_baserate2(key: str, out: Optional[Path] = None, workers: int = 4, store_dir: Path = store.DEFAULT_STORE_DIR,
                  cache_dir: Optional[Path] = None, log=print) -> pd.DataFrame:
    """
    The base rate (PREREG 7.1, information, after both freezes): every eligible single filter of the base and the
    always-block reference variant per second with one loop timing (the Turtle: the M1-bar model) on T0, T1 and T2,
    on the periods the data rule keeps: one per-second prepare per stretch of consecutive kept periods (``stretches``),
    so that no prepare spans a dropped period. Not counted in multiple testing.
    """
    require_prereg(f"baserate --base {key}")
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    for name, (qs, cont) in exam_windows2(b.symbol).items():
        guard_windows(b.symbol, qs, f"{key} base rate")
    check_frozen_code(out)
    singles = sorted(eligible_vids(key, SINGLE_IDS2, out), key=SINGLE_IDS2.index)
    vids = [BASE] + singles + [BLOCK]
    rule = read_datarule(b.symbol, out)
    require_fresh_warm(key, vids, out)
    sink, daily = out / f"baserate_{key}.csv", out / f"daily_baserate_{key}.csv"
    res = []
    for name in exam_windows2(b.symbol):
        runs = exam_stretches(b.symbol, name, rule)
        if not runs:
            continue
        if b.engine == "bars":                          # the M1-bar model holds the whole market: one call
            kept = tuple(w for ps, _ in runs for w in ps)
            res.append(run_bar_stage2(key, vids, kept, sink, daily, store_dir=store_dir, cache_dir=cache_dir, log=log))
            continue
        for ps, _ in runs:
            res.append(run_sec_stage2(key, vids, ps, sink, daily, workers, None, store_dir, log))
    return pd.concat(res, ignore_index=True) if res else pd.DataFrame(columns=COLUMNS2)


def baserate_summary(key: str, out: Optional[Path] = None) -> pd.DataFrame:
    """Per sealed window: the share of the base's eligible singles that pass it (each on its own periods against the
    base on the same), and the always-block reference's word (PREREG 7.1)."""
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    rule = read_datarule(b.symbol, out)
    warm = {b.symbol: read_warm(b.symbol, out)}
    rows = B.read_rows(out / f"baserate_{key}.csv")
    mode = "bars" if b.engine == "bars" else "sec"
    rows = rows[rows["mode"] == mode]
    singles = sorted(eligible_vids(key, SINGLE_IDS2, out), key=SINGLE_IDS2.index)
    res = []
    for name, (qs, _) in exam_windows2(b.symbol).items():
        n_pass, n = 0, 0
        for v in singles + [BLOCK]:
            ps = exam_periods(key, v, name, warm, rule) if v != BLOCK else \
                [p.name for p in kept_periods(b.symbol, name, rule)]
            pw = [w for w in qs if w.name in ps]
            enough = len(pw) >= 2 if name == "t0" else (2 * len(pw) >= len(kept_periods(b.symbol, name, rule))
                                                        and len(pw) > 0)
            if not enough:
                continue
            q = B.quarter_table(rows, pw)
            fq, bq = q[q["vid"] == v], q[q["vid"] == BASE]
            if len(fq) != len(pw) or len(bq) != len(pw):
                continue
            word = window_word(B.window_score(fq), B.window_score(bq))
            if v == BLOCK:
                res.append(dict(base=key, window=name, what="always-block reference", word=word))
                continue
            n += 1
            n_pass += word in ("passes", "passes (loses less)")
        res.append(dict(base=key, window=name, what="eligible singles", n=n, passes=n_pass,
                        share=n_pass / n if n else np.nan))
    return pd.DataFrame(res)


def rescore2(key: str, name: str, vids: Optional[Sequence[str]] = None, out: Optional[Path] = None, workers: int = 4,
             store_dir: Path = store.DEFAULT_STORE_DIR, cache_dir: Optional[Path] = None, log=print) -> pd.DataFrame:
    """A forward re-score (PREREG 4.2, 7.4; information-weighted): one continuous account over 2026-11-13 to its fixed
    end, run only once the store's data end is at or after that end, after both freezes."""
    require_prereg(f"rescore --base {key}")
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    w = RESCORES[name]
    guard_windows(b.symbol, (w,), f"{key} re-score")
    span = store.data_span(b.symbol, store_dir)
    last = None if span is None else pd.Timestamp(span[1])
    last_s = None if last is None else int((last.tz_convert("UTC") if last.tzinfo else last.tz_localize("UTC"))
                                           .timestamp())
    if last_s is None or last_s < TM.s_of(w.end):
        raise PermissionError(f"{name}: the store's data end is before {w.end}: it is re-scored at the first refresh "
                              "after it")
    fins = list(read_finalists2(out).get(key, [])) if vids is None else list(vids)
    vids = [BASE] + [v for v in fins if v != BASE]
    sink, daily = out / f"rescore_{key}.csv", out / f"daily_rescore_{key}.csv"
    if b.engine == "bars":
        return run_bar_stage2(key, vids, (w,), sink, daily, store_dir=store_dir, cache_dir=cache_dir, log=log)
    return run_sec_stage2(key, vids, (w,), sink, daily, workers, None, store_dir, log)


# ───────────────────────────── multiple testing over rounds 1 and 2 (PREREG 9) ─────────────────────────────

def _five_year_finals(rows: pd.DataFrame) -> Dict[str, float]:
    return rows[rows["window"].astype(str) == B.FIVE_Y.name].set_index("vid")["final_equity"].astype(float).to_dict()


def _variant_sharpes(daily: pd.DataFrame, Y: pd.DataFrame, finals: Dict[str, float]) -> List[float]:
    """The daily Sharpe ratios of a design's variants' five-year accounts, round 1's arithmetic (``multiple_testing``:
    the base and its variants on the union of their days, the final equity closing the last day)."""
    vids = [v for v in Y["vid"] if v in finals and B.Variant(v).kind in ("single", "pair", "exit") and v != BLOCK
            and v in set(daily["vid"])]
    if not vids or BASE not in finals:
        return []
    _, E = B.daily_matrix(daily, [BASE] + vids)
    E = np.vstack([E, [finals[v] for v in [BASE] + vids]])
    with np.errstate(divide="ignore", invalid="ignore"):
        R = (np.diff(E, axis=0) / E[:-1])[:, 1:]
    sd = R.std(axis=0, ddof=1)
    return list(np.where(sd > 0, R.mean(axis=0) / np.where(sd > 0, sd, 1.0), 0.0))


def _round1(key: str) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, float]]:
    """Round 1's Development results of a design (its folder; read only): the five-year daily equity, the yardstick of
    its variants (not the base, not the identity filter) and the five-year finals (the base's included)."""
    sink, daily = B.dev_paths(key, ROUND1_DIR)
    Y = B.score_dev(key, ROUND1_DIR)
    return B.read_daily(daily), Y[~Y["vid"].isin([BASE, IDENTITY])], _five_year_finals(B.read_rows(sink))


def multiple_testing2(key: str, out: Optional[Path] = None, B_: int = 5000) -> pd.DataFrame:
    """
    PREREG 9 for one base. Primary bases: SPA (round 1's ``multiple_testing``: Hansen's SPA and White's Reality Check
    on the daily P&L differences of the five-year accounts against the base, mean block eight weeks, 5,000 resamples,
    seed 20261128) and the deflated Sharpe over the variants of that design in rounds 1 and 2 together, and over round
    2 alone for information. Stacked bases: SPA over their own variants against the stacked base; the deflated Sharpe
    with N = every variant run on gold Top 2 in rounds 1 and 2, the stacked bases' included.
    """
    out = Path(STUDY_DIR if out is None else out)
    b = base_of(key)
    sink, dsink = dev_paths2(key, out)
    rows2 = B.read_rows(sink)
    daily2 = B.read_daily(dsink)
    Y2 = score_dev2(key, out)
    fe2 = _five_year_finals(rows2)
    res = [B.multiple_testing(key, daily2, Y2, fe2, B_=B_).assign(scope="round 2")]
    if b.role == "primary":
        d1, Y1, fe1 = _round1(b.design)
        daily = pd.concat([daily2, d1[~d1["vid"].isin([BASE, IDENTITY])]], ignore_index=True)
        Y = pd.concat([Y2, Y1], ignore_index=True)
        fe = {**{v: f for v, f in fe1.items() if v not in (BASE, IDENTITY)}, **fe2}
        res.insert(0, B.multiple_testing(key, daily, Y, fe, B_=B_).assign(scope="rounds 1 and 2"))
        return pd.concat(res, ignore_index=True)
    # a stacked base: N and the variance of the Sharpe ratios over every variant run on gold Top 2 (rounds 1, 2)
    from . import silver as S
    d1, Y1, fe1 = _round1(b.design)
    pool_sr = _variant_sharpes(d1, Y1, fe1)
    for k in ("xau_top2",) + STACKED:
        s, ds = dev_paths2(k, out)
        if s.exists() and ds.exists():
            pool_sr += _variant_sharpes(B.read_daily(ds), score_dev2(k, out), _five_year_finals(B.read_rows(s)))
    m = res[0].copy()
    N = len(pool_sr)
    var = float(np.var(pool_sr, ddof=1)) if N > 1 else 0.0
    sr0 = S.expected_max_sr(var, N) if N > 1 else 0.0
    m["N"], m["var_sr_trials"], m["e_max_sr"] = N, var, sr0
    m["dsr"] = [S.dsr(float(r["sr_daily"]), int(r["T_days"]), float(r["skew"]), float(r["kurt"]), sr0)
                for _, r in m.iterrows()]
    m["scope"] = "own variants (SPA); N over gold Top 2 in rounds 1 and 2 (DSR)"
    return m


def run_multiple_testing2(out: Optional[Path] = None, keys: Sequence[str] = tuple(BASES),
                          B_: int = 5000) -> pd.DataFrame:
    out = Path(STUDY_DIR if out is None else out)
    res = [multiple_testing2(k, out, B_) for k in keys if dev_paths2(k, out)[0].exists()]
    df = pd.concat(res, ignore_index=True) if res else pd.DataFrame()
    df.to_csv(out / "multiple_testing.csv", index=False)
    return df


# ───────────────────────────── the identity checks (PREREG 2) ─────────────────────────────

def identity_ticks2(symbol: str, out: Optional[Path] = None, workers: int = 4,
                    store_dir: Path = store.DEFAULT_STORE_DIR, log=print) -> pd.DataFrame:
    """
    Identity check 1 for the primary tick bases of a symbol, round 1's check: the five-year account cut from the one
    per-second prepare of 2021-01-01 to 2026-11-13, (a) without a regime and (b) with the always-allow filter composed
    with the rebuilt trend, equal to FINAL10's published account with (b)'s fills equal to (a)'s; then the
    Development format of the base and the identity filter, whose 24 accounts must be equal pair by pair. Writes
    ``identity_<symbol>.csv`` and its BUILD.md block, then raises ``IdentityError2`` if any base fails: no variant of
    it may run (``run_dev2`` reads the file, PREREG 2).
    """
    require_prereg(f"identity --symbol {symbol}")
    out = Path(STUDY_DIR if out is None else out)
    keys = [k for k, b in BASES.items() if b.role == "primary" and b.engine == "ticks" and b.symbol == symbol]
    guard_windows(symbol, B.DEV_WINDOWS, f"{symbol} identity")
    t0 = time.time()
    prep = _prepare(symbol, DEV_START, DEV_END, TFS_PREP, mode="sec", store_dir=store_dir)
    log(f"{symbol}: {prep.n_rows:,} per-second rows ({time.time() - t0:.1f}s)")
    recs = []
    for key in keys:
        pub = B.published_5y(key)
        cfg = B.design_cfg(key, B.FIVE_Y.start, B.FIVE_Y.end)
        reg = B.compose(_trend(prep, B.design_cfg(key, DEV_START, DEV_END)), B.ALLOW)
        a = _engine_run(cfg, prep)
        bb = _engine_run(cfg, prep, regime=reg)
        rec = dict(symbol=symbol, base=key, published_final=pub["final_equity"], published_trades=pub["trades"],
                   base_final=round(float(a.scalars["final_equity"]), 2), base_trades=int(len(a.baskets)),
                   base_dd=round(float(a.scalars["max_drawdown_pct"]), 3),
                   allow_final=round(float(bb.scalars["final_equity"]), 2), allow_trades=int(len(bb.baskets)),
                   fills_identical=bool(a.fills.reset_index(drop=True).equals(bb.fills.reset_index(drop=True))))
        rec["equals_published"] = bool(abs(rec["base_final"] - pub["final_equity"]) < 0.005
                                       and rec["base_trades"] == pub["trades"]
                                       and abs(round(rec["base_dd"], 2) - round(pub["max_dd_pct"], 2)) < 0.006)
        del a, bb
        gc.collect()
        rows = run_dev2(key, [BASE, IDENTITY], out, workers, prep=prep, store_dir=store_dir, log=log)
        rec["dev_accounts"] = B.check_identity(rows)
        log(json.dumps(rec))
        recs.append(rec)
    del prep
    gc.collect()
    df = pd.DataFrame(recs)
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / f"identity_{symbol}.csv", index=False)
    write_block(f"identity-{symbol}", identity_table(df), out)
    bad = [r["base"] for r in recs if not (r["equals_published"] and r["fills_identical"]
                                           and r["dev_accounts"] == len(B.DEV_WINDOWS))]
    if bad:
        raise IdentityError2(f"{symbol}: identity check 1 fails for {bad} (identity_{symbol}.csv): no variant of these "
                             "bases runs (PREREG 2)")
    return df


def identity_stacked2(out: Optional[Path] = None, workers: int = 4, store_dir: Path = store.DEFAULT_STORE_DIR,
                      log=print) -> pd.DataFrame:
    """Identity check 2: each stacked base on all 24 Development accounts against round 1's rows of its filter on gold
    Top 2 (``dev_xau_top2.csv``), one per-second prepare for both. Writes ``identity_stacked.csv`` and its BUILD.md
    block (a failing base with 0 accounts and the difference found), then raises ``IdentityError2`` if any base fails:
    no variant of it may run (``run_dev2`` reads the file, PREREG 2)."""
    require_prereg("identity-stacked")
    out = Path(STUDY_DIR if out is None else out)
    guard_windows("XAUUSDm", B.DEV_WINDOWS, "stacked identity")
    prep = _prepare("XAUUSDm", DEV_START, DEV_END, TFS_PREP, mode="sec", store_dir=store_dir)
    recs = []
    for key in STACKED:
        try:
            rows = run_dev2(key, [BASE], out, workers, prep=prep, store_dir=store_dir, log=log)
            n, why = check_stacked(rows, key), ""
        except IdentityError2 as e:
            rows, n, why = B.read_rows(dev_paths2(key, out)[0]), 0, str(e)
        five = rows[(rows["vid"].astype(str) == BASE) & (rows["window"].astype(str) == B.FIVE_Y.name)]
        recs.append(dict(base=key, stack=BASES[key].stack, accounts=n,
                         five_year_final=float(five["final_equity"].iloc[0]) if len(five) else np.nan,
                         difference=why))
    del prep
    gc.collect()
    df = pd.DataFrame(recs)
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "identity_stacked.csv", index=False)
    write_block("identity-stacked", identity_table(df), out)
    bad = [r["base"] for r in recs if r["accounts"] != len(B.DEV_WINDOWS)]
    if bad:
        raise IdentityError2(f"identity check 2 fails for {bad} (identity_stacked.csv): no variant of these bases runs "
                             "(PREREG 2)")
    return df


def identity_turtle2(out: Optional[Path] = None, store_dir: Path = store.DEFAULT_STORE_DIR,
                     cache_dir: Optional[Path] = None, log=print) -> pd.DataFrame:
    """Identity check 3: the Turtle's base and no-op gate through ``TurtleRunner2`` reproduce its published five-year
    account ($3,546.56) and the same trades on all 24 Development windows; the exit overlay without flags and with
    inert flags at every H4 close is the base (round 1's checks); then the Development format of both. Writes
    ``identity_turtle.csv`` and its BUILD.md block, then raises ``IdentityError2`` if any part fails: no variant of the
    Turtle may run (``run_dev2`` reads the file, PREREG 2)."""
    require_prereg("identity-turtle")
    out = Path(STUDY_DIR if out is None else out)
    guard_windows("BTCUSDm", B.DEV_WINDOWS, "Turtle identity")
    run = TurtleRunner2(DEV_END, store_dir, cache_dir, log)
    pub = B.published_5y("btc_turtle")
    recs = []
    for vid in (BASE, IDENTITY):
        res, _, _ = run.account(vid, B.FIVE_Y)
        rec = dict(vid=vid, final=round(res.final, 2), dd=round(res.max_dd * 100.0, 4), trades=int(len(res.trades_pnl)),
                   published_final=pub["final_equity"], published_dd=pub["max_dd_pct"], published_trades=pub["trades"])
        rec["equals_published"] = bool(rec["final"] == round(pub["final_equity"], 2) and rec["trades"] == pub["trades"]
                                       and round(rec["dd"], 2) == round(pub["max_dd_pct"], 2))
        recs.append(rec)
    h4 = run.book.bars("H4")
    tc4 = np.asarray(h4.tc, np.int64)[np.asarray(h4.complete, bool)]
    same, empty_ok, inert_ok = 0, 0, 0
    for w in B.DEV_WINDOWS:
        a_ix, z_ix = run.ix(w)
        p0 = X.run_path(run.m, run.plan(BASE, w), a_ix, z_ix)
        same += B.same_path(p0, X.run_path(run.m, run.plan(IDENTITY, w), a_ix, z_ix))
        e = B.turtle_exit_plan(run.base, run.m, np.zeros(0, np.int64), np.zeros(0, bool), np.zeros(0, bool), a_ix, z_ix)
        empty_ok += B.same_path(p0, X.run_path(run.m, e, a_ix, z_ix))
        xl, xs = B.inert_flags(run.m, p0, tc4)
        inert_ok += B.same_path(p0, X.run_path(run.m, B.turtle_exit_plan(run.base, run.m, tc4, xl, xs, a_ix, z_ix),
                                               a_ix, z_ix))
    df = pd.DataFrame(recs)
    df["windows"] = len(B.DEV_WINDOWS)
    df["gate_identical"], df["empty_overlay_identical"], df["inert_overlay_identical"] = same, empty_ok, inert_ok
    sink, daily = dev_paths2("btc_turtle", out)                  # the Development format, on the same runner
    rows = run_bar_stage2("btc_turtle", [BASE, IDENTITY], B.DEV_WINDOWS, sink, daily, runner=run, log=log)
    df["dev_accounts"] = B.check_identity(rows)
    df.to_csv(out / "identity_turtle.csv", index=False)
    write_block("identity-turtle", identity_table(df), out)
    n = len(B.DEV_WINDOWS)
    counts = ("gate_identical", "empty_overlay_identical", "inert_overlay_identical", "dev_accounts")
    bad = [c for c in counts if int(df[c].iloc[0]) != n] + ([] if df["equals_published"].all() else
                                                            ["equals_published"])
    if bad:
        raise IdentityError2(f"btc_turtle: identity check 3 fails on {bad} (identity_turtle.csv): no variant of the "
                             "Turtle runs (PREREG 2)")
    return df


# ───────────────────────────── the comparison accounts and the export (PREREG 10) ─────────────────────────────

class CompareRefused(PermissionError):
    """The comparison accounts may not run, or be exported, yet (PREREG 10)."""


def compare_gate2(key: str, out: Optional[Path] = None) -> List[str]:
    """
    PREREG 10's gate, before anything is read; returns the base's frozen finalists. Refuses before both freezes
    (``SealedWindowError``: 8y, new and T0 lie inside study 4's sealed span), before study 4's exam (its EXAM.md; or
    its valid abandonment), and before this base's exam is complete (a base without a finalist has no exam: its base
    alone is compared, round 1's rule).
    """
    out = Path(STUDY_DIR if out is None else out)
    base_of(key)
    if not sealed_open():
        raise SealedWindowError(f"compare {key}: {_why_shut()} (PREREG 10)")
    if not ((Path(STUDY4_DIR) / "EXAM.md").exists() or abandoned(STUDY4_DIR)):
        raise CompareRefused(f"compare {key}: study 4's exam ({Path(STUDY4_DIR) / 'EXAM.md'}) does not exist yet "
                             "(PREREG 10)")
    fins = read_finalists2(out).get(key, [])
    miss = exam_missing2(key, fins, out) if fins else []          # a base without a finalist has no exam
    if miss:
        raise CompareRefused(f"compare {key}: the exam is not complete ({len(miss)} missing, e.g. "
                             f"{'; '.join(miss[:3])})")
    return fins


def run_compare2(key: str, vids: Optional[Sequence[str]] = None, out: Optional[Path] = None, workers: int = 4,
                 store_dir: Path = store.DEFAULT_STORE_DIR, cache_dir: Optional[Path] = None,
                 log=print) -> pd.DataFrame:
    """
    The accounts of PREREG 10, after both freezes and both exams: 8 years, 5 years and the new window per second (one
    8-year prepare), T0 as one continuous account per second (cut to a stretch of kept periods when the data rule
    drops one, ``compare_t0``: no prepare spans a dropped period), the last year on raw ticks under eight timings (each
    timing's daily equity kept); the Turtle on the M1-bar model. The base always runs; ``vids`` None: the frozen
    finalists.
    """
    require_prereg(f"compare --base {key}")
    out = Path(STUDY_DIR if out is None else out)
    fins = compare_gate2(key, out)
    b = base_of(key)
    vids = list(fins) if vids is None else list(vids)
    check_vids2(vids)
    vids = [BASE] + [v for v in vids if v != BASE]
    rule = read_datarule(b.symbol, out)
    sink, daily = out / f"compare_{key}.csv", out / f"daily_compare_{key}.csv"
    if b.engine == "bars":
        return run_bar_stage2(key, vids, compare_windows(b.symbol, rule), sink, daily, store_dir=store_dir,
                              cache_dir=cache_dir, log=log)
    a = run_sec_stage2(key, vids, COMPARE_SEC, sink, daily, workers, None, store_dir, log)
    t0 = compare_t0(b.symbol, rule)
    t = run_sec_stage2(key, vids, (t0,), sink, daily, workers, None, store_dir, log) if t0 is not None else None
    c = run_tick_stage2(key, vids, (COMPARE_1Y,), sink, workers, SEEDS, store_dir, log,
                        daily_sink=out / f"daily_compare_ticks_{key}.csv")
    return pd.concat([x for x in (a, t, c) if x is not None], ignore_index=True)


def compare_t0(symbol: str, rule: pd.DataFrame) -> Optional[Window]:
    """
    PREREG 10's T0 account ("T0 as one continuous account, per second") under the data rule (4.2): the whole of T0 when
    the rule drops no T0 period; else the longest stretch of consecutive kept periods (the earliest on a tie), labelled
    so in the export (``t0_note``); None when it keeps no T0 period. The account starts flat at the stretch's start.
    """
    runs = exam_stretches(symbol, "t0", rule)
    if not runs:
        return None
    ps, _ = max(runs, key=lambda r: (TM.s_of(r[0][-1].end) - TM.s_of(r[0][0].start), -TM.s_of(r[0][0].start)))
    return Window("compare", "t0", "t0", ps[0].start, ps[-1].end, True)


def t0_note(symbol: str, w: Window) -> str:
    """The label of a T0 account cut by the data rule ('' for the whole of T0)."""
    full = COMPARE_T0[symbol]
    if (w.start, w.end) == (full.start, full.end):
        return ""
    return (f"T0 cut to {w.start} .. {w.end}, the longest stretch of consecutive periods the data rule keeps "
            f"(T0 is {full.start} .. {full.end}; PREREG 4.2)")


def compare_accounts2(key: str, rows: pd.DataFrame,
                      rule: Optional[pd.DataFrame] = None) -> Tuple[Dict[Tuple[str, str], dict], List[str]]:
    """The comparison accounts of a base ((vid, window) -> account, what is missing), round 1's convention
    (``bot_filters.compare_accounts``) on this round's windows (T0 under the data rule ``rule``, ``compare_windows``):
    one run per second / on the M1-bar model; the 1y on raw ticks as the median of the eight timings with the middle
    (upper-median) run's trades and curve. A row whose span is not its window's is missing."""
    b = base_of(key)
    r = rows[rows["design"].astype(str) == key]
    r = r.assign(vid=r["vid"].astype(str), window=r["window"].astype(str), mode=r["mode"].astype(str))
    acc, missing = {}, ([] if BASE in set(r["vid"]) else [f"{BASE}: the base runs with every comparison"])
    for vid in dict.fromkeys(r["vid"]):
        for w in compare_windows(b.symbol, rule):
            mode = "bars" if b.engine == "bars" else ("ticks" if w.name == COMPARE_1Y.name else "sec")
            seeds = SEEDS if mode == "ticks" else (0,)
            g = r[(r["vid"] == vid) & (r["window"] == w.name) & (r["mode"] == mode) & r["seed"].isin(seeds)]
            if len(g) and not ((g["start"].astype(str) == w.start) & (g["end"].astype(str) == w.end)).all():
                missing.append(f"{vid} {w.name}: its rows span another window than {w.start} .. {w.end}")
                continue
            if set(g["seed"].astype(int)) != set(seeds):
                missing.append(f"{vid} {w.name}: {g['seed'].nunique()} of {len(seeds)} {mode} runs")
                continue
            g = g.sort_values("seed", kind="stable").sort_values("final_equity", kind="stable")
            mid = g.iloc[len(g) // 2]
            fe = g["final_equity"].to_numpy(np.float64)
            wiped = _truthy(mid["wiped"])
            acc[(vid, w.name)] = dict(mode=mode, start=w.start, end=w.end, runs=int(len(g)), seed=int(mid["seed"]),
                                      seed_final=float(mid["final_equity"]), final=float(np.median(fe)),
                                      dd=float(np.median(g["max_dd_pct"].to_numpy(np.float64))),
                                      trades=int(mid["trades"]), wiped=wiped,
                                      wiped_at=str(mid["wiped_at"]) if wiped and not pd.isna(mid["wiped_at"]) else "",
                                      final_min=float(fe.min()), final_max=float(fe.max()),
                                      wiped_runs=int(sum(_truthy(x) for x in g["wiped"])))
    return acc, missing


FAMILY_WORDS2 = {"ST": "Supertrend direction", "PMAX": "PMax direction", "PPST": "Pivot Point SuperTrend trend",
                 "AT": "AlphaTrend colour", "RMI": "RMI Trend Sniper state",
                 "VST": "Volume SuperTrend AI direction", "PSX": "Precision Sniper trend state",
                 "SMB": "Smart Money Breakout last break", "E200": "EMA200 side", "ADX20": "ADX above 20",
                 "DE50": "EMA50 side"}


def filter_words2(fid: str) -> str:
    """A filter in plain words, its timeframe first ("4H Supertrend direction"); a round-1 id in round 1's words."""
    if not is_round2(fid):
        return B.filter_words(fid)
    f = filter_of2(fid)
    return f"{B.TF_WORDS[f.tf]} {FAMILY_WORDS2[f.family]}"


EXIT_WORDS2 = {"ST": "Supertrend flip", "PMAX": "PMax flip", "PPST": "Pivot Point SuperTrend flip",
               "AT": "AlphaTrend SELL / BUY label"}


def variant_words2(key: str, vid: str) -> str:
    """A variant's filter (a pair: both, joined by "and") or the Turtle's exit in plain words; "" for the base."""
    v = B.Variant(vid)
    if v.kind == "base":
        return ""
    if v.kind == "exit":
        fam, tf = exit_parts(v.exit)
        return f"exit on a {B.TF_WORDS[tf]} {EXIT_WORDS2[fam]}"
    return " and ".join(filter_words2(f) for f in v.fids)


SAMPLE_NOTE2 = {"8y": "mixes in-sample data (2021-2026: Development, where the finalists were chosen) with the sealed "
                      "windows T1 and part of study 4's",
                "5y": "in-sample: inside Development (2021-01-01 to 2026-11-13), where the finalists were chosen",
                "new": "out of sample: T1 (second use; information for a stacked base)",
                "t0": "out of sample: T0, the primary exam's window (never scored by any study before this round)",
                "1y": "in-sample: inside Development, where the finalists were chosen"}


def _compare_metrics2(series_id: str, w: Window, a: dict, source_file: str, score: Optional[float],
                      note: str = "") -> dict:
    """One metrics row of the contract (round 1's ``_compare_metrics`` on this round's windows and words); ``note``:
    a label of the window (T0 cut by the data rule)."""
    final = float(a["final"])
    net = final - ACCOUNT
    years = (TM.s_of(a["end"]) - TM.s_of(a["start"])) / (365.25 * 86400.0)
    cagr = ((final / ACCOUNT) ** (1.0 / years) - 1.0) * 100.0 if final > 0 else -100.0
    if a["mode"] == "ticks":
        notes = [f"raw ticks under the {a['runs']} loop timings (seeds {SEEDS[0]}-{SEEDS[-1]}): final equity and max "
                 f"DD are their median (finals ${a['final_min']:,.2f} to ${a['final_max']:,.2f}); trades, wiped and "
                 f"the daily curve are the middle (upper-median) timing run's, seed {a['seed']}, whose curve ends at "
                 f"its own final ${a['seed_final']:,.2f} (FINAL10's 1y convention)"]
        if a["wiped_runs"]:
            notes.append(f"{a['wiped_runs']} of {a['runs']} timings wiped")
    elif a["mode"] == "sec":
        notes = ["per second with one loop timing; max DD on the per-second marks"]
    else:
        notes = ["the M1-bar model; max DD on the marks of every M1 bar"]
    if a["wiped"] and a["wiped_at"]:
        notes.append(f"wiped at {a['wiped_at']}")
    notes.append(SAMPLE_NOTE2[w.name])
    if note:
        notes.append(note)
    return dict(series_id=series_id, window=w.name, start=a["start"], end=a["end"], cost=1.0, basis="account",
                start_usd=ACCOUNT, final_usd=final, net_usd=net, return_pct=net / ACCOUNT * 100.0, cagr_pct=cagr,
                max_dd_usd="", max_dd_pct=float(a["dd"]), p_dd="", trades=int(a["trades"]), win_rate_pct="",
                profit_factor="", sharpe_w="", pos_quarters_pct="", worst_quarter_usd="", wiped=int(bool(a["wiped"])),
                dd_marks=B.MARKS[a["mode"]], score_final10="" if score is None else float(score),
                source_file=source_file, sample=COMPARE_SAMPLE[w.name], derived="", row_notes="; ".join(notes))


def _dev_scores2(key: str, folder: Path) -> Dict[str, dict]:
    """vid -> the Development score and FINAL10's eligibility, from the study folder ({} without the file)."""
    if not dev_paths2(key, folder)[0].exists():
        return {}
    try:
        Y = score_dev2(key, folder)
    except (KeyError, ValueError, StaleRows, FileNotFoundError):
        return {}
    if Y.empty or "score" not in Y:
        return {}
    return {str(r["vid"]): dict(score=float(r["score"]), eligible=bool(r["eligible"])) for r in Y.to_dict("records")}


def _exam_words(key: str, fins: Sequence[str], folder: Path) -> Dict[str, str]:
    """vid -> "pass" / "fail" (a primary base's finalists, once its exam is complete); a stacked base's verdict is
    information-weighted and left out of the contract's exam column."""
    if not fins or base_of(key).role != "primary":
        return {}
    try:
        if exam_missing2(key, fins, folder):
            return {}
        ex = exam_verdict2(key, fins, folder)
    except (FileNotFoundError, ValueError):
        return {}
    return {str(r["vid"]): ("pass" if r["verdict"] == "passes the exam" else "fail") for r in ex.to_dict("records")}


def variant_label2(key: str, vid: str) -> str:
    b = base_of(key)
    short = B.DESIGN_SHORT[b.design] + (f" + {B.filter_words(b.stack)}" if b.stack else "")
    v = B.Variant(vid)
    if v.kind == "base":
        return f"{short} (base, no added filter)"
    return f"{short}, {variant_words2(key, vid)}" if v.kind == "exit" else f"{short} + {variant_words2(key, vid)}"


def export_compare2(data: Optional[Path] = None, compare_dir: Optional[Path] = None, log=print) -> Dict[str, object]:
    """
    The comparison page's files of source ``bot_filters_trend`` (compare_page's contract v2), from every
    ``compare_<base>.csv`` in ``compare_dir``: per base its base and every variant compared (finalists by
    FINALISTS.md), the accounts of 8y, 5y, new, T0 and 1y at x1.0 with ``sample`` (5y and 1y in, new and T0 out, 8y
    mixed) and their daily curves. Checked with ``compare_page.validate`` in a temporary folder before this source's
    old files are replaced. An incomplete comparison raises ``ValueError`` and writes nothing. compare_page itself is
    not edited here: registering the source (its colour group ``bot_filters``) is the page's own change.

    The export scores the T0, new (T1) and 8y accounts, bars before 2021-01-01, so it runs only after both freezes
    (PREREG 8: no "page export that scores a bar before 2021-01-01 ... runs" before them; ``SealedWindowError``) and
    after study 4's exam (PREREG 10's gate, as ``compare_gate2``: ``CompareRefused``), before anything is read.
    """
    from . import compare_page as CP
    require_prereg("export")
    data = Path(COMPARE_DATA if data is None else data)
    cdir = Path(STUDY_DIR if compare_dir is None else compare_dir)
    if (cdir / "ABANDONED.md").exists() or not frozen(cdir) or not (study4_frozen() or abandoned(STUDY4_DIR)):
        raise SealedWindowError(f"export: it needs this round's freeze ({cdir / 'FINALISTS.md'} with a matching "
                                f"sha256, no ABANDONED.md there) and study 4's ({Path(STUDY4_DIR) / 'FINALISTS.md'}, "
                                "or its valid abandonment): the page scores bars before 2021-01-01 (PREREG 8, 10)")
    if not ((Path(STUDY4_DIR) / "EXAM.md").exists() or abandoned(STUDY4_DIR)):
        raise CompareRefused(f"export: study 4's exam ({Path(STUDY4_DIR) / 'EXAM.md'}) does not exist yet (PREREG 10)")
    keys = [k for k in BASES if (cdir / f"compare_{k}.csv").exists()]
    if not keys:
        raise FileNotFoundError(f"no compare_<base>.csv in {cdir}: run `compare` first")
    frozen_fins = read_finalists2(cdir)
    study = CP.SOURCES.get(SID, {}).get("study", STUDY_NAME)
    series, metrics, curves, problems = [], [], {}, []
    for key in keys:
        b = base_of(key)
        rows = B.read_rows(cdir / f"compare_{key}.csv")
        rule = read_datarule(b.symbol, cdir)
        acc, miss = compare_accounts2(key, rows, rule)
        problems += [f"{key}: {m}" for m in miss]
        daily = B.read_daily(cdir / f"daily_compare_{key}.csv")
        daily = daily.assign(vid=daily["vid"].astype(str), window=daily["window"].astype(str))
        ticks = B.read_tick_daily(cdir / f"daily_compare_ticks_{key}.csv")
        ticks = ticks.assign(vid=ticks["vid"].astype(str), window=ticks["window"].astype(str))
        fins = frozen_fins.get(key, [])
        vids = list(dict.fromkeys(rows.loc[rows["design"].astype(str) == key, "vid"].astype(str)))
        check_vids2(vids)
        problems += [f"{key}: {f}: a finalist without comparison runs" for f in fins if f not in vids]
        order = [v for v in [BASE] + list(fins) if v in vids] + [v for v in vids if v != BASE and v not in fins]
        dev, exam = _dev_scores2(key, cdir), _exam_words(key, fins, cdir)
        for vid in order:
            role = "base" if vid == BASE else ("finalist" if vid in fins else "variant")
            sc = dev.get(vid)
            notes = [f"round 2 of the entry filters (backtest_results/{SID}): {STUDY_NAME}",
                     rule_text2(key, vid), B.ENGINE_NOTE[b.engine],
                     "the accounts mix in-sample and test data (PREREG 10)"]
            if sc:
                notes.append(f"Development score {sc['score']:.3f}")
            if b.role == "stacked":
                notes.append("a stacked base (information-weighted, PREREG 7.3): its new window is T1, information "
                             "for it")
            notes.append("T0's merge check is the weaker one; the BTC stub weighs as much as a full quarter"
                         if b.symbol.startswith("BTC") else "T0's merge check is the weaker one")
            tags = "T1 not a clean test (PREREG 4.6)" if any(
                f in T1_NOT_CLEAN2.get(key, ()) for f in B.Variant(vid).fids + (vid,)) else ""
            sid = f"{SID}:{key}|{vid}"
            kind = "rule" if b.engine == "bars" else ("bot" if vid == BASE else "bot+filter")
            series.append(dict(series_id=sid, source=SID, study=study, symbol=b.symbol,
                               label=variant_label2(key, vid), kind=kind, family=B.DESIGN_FAMILY[b.design],
                               tf=_variant_tf2(vid), filter=variant_words2(key, vid), role=role,
                               eligible=int(bool(sc and sc["eligible"])), exam=exam.get(vid, ""),
                               notes="; ".join(notes), sizing="unit rule", tags=tags))
            for w in compare_windows(b.symbol, rule):
                a = acc.get((vid, w.name))
                if a is None:
                    continue
                row = _compare_metrics2(sid, w, a, CP._rel(cdir / f"compare_{key}.csv"),
                                        sc["score"] if sc else None, t0_note(b.symbol, w) if w.name == "t0" else "")
                if a["mode"] == "ticks":
                    g = ticks[(ticks["vid"] == vid) & (ticks["window"] == w.name) & (ticks["seed"] == a["seed"])]
                    final = a["seed_final"]
                else:
                    g = daily[(daily["vid"] == vid) & (daily["window"] == w.name)]
                    final = a["final"]
                try:
                    curve = B.compare_curve(g, final, a["start"], a["end"], a["wiped_at"] if a["wiped"] else "")
                except ValueError as e:
                    problems.append(f"{key}: {vid} {w.name}: no daily curve ({e})")
                    continue
                curve.insert(0, "series_id", sid)
                curves.setdefault(w.name, []).append(curve)
                metrics.append(CP.fill_from_curve(row, curve))
        log(f"  {key}: {len(order)} series")
    if problems:
        raise ValueError("export: the comparison runs are not complete, nothing was written:\n  "
                         + "\n  ".join(problems[:30]))
    se, me = CP._finish_series(series), CP._finish_metrics(metrics)
    cv = {w: pd.concat(v, ignore_index=True) for w, v in curves.items()}
    data.mkdir(parents=True, exist_ok=True)
    tmp = data / f".{SID}.tmp{os.getpid()}"
    if tmp.exists():
        shutil.rmtree(tmp)
    try:
        CP.write_source(SID, se, me, cv, data=tmp, replace=True)
        rep = CP.validate(tmp)
        if rep["errors"]:
            raise ValueError("export: the files break the comparison page's contract (nothing replaced):\n  "
                             + "\n  ".join(rep["errors"][:30]))
        for old in data.glob(f"{SID}__*"):
            old.unlink()
        for new in sorted(tmp.iterdir()):
            os.replace(new, data / new.name)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return dict(series=se, metrics=me, curves=cv, warnings=rep["warnings"])


def _variant_tf2(vid: str) -> str:
    """The timeframes of a variant's filters or exit in the page's names (1H, 4H, 1D); "" for the base."""
    v = B.Variant(vid)
    if v.kind == "exit":
        return TM_TF[exit_parts(v.exit)[1]]
    if v.kind != "single" and v.kind != "pair":
        return ""
    tfs = {filter_of2(f).tf for f in v.fids if is_round2(f)}
    return "+".join(TM_TF[t] for t in FILTER_TFS if t in tfs)


# ───────────────────────────── BUILD.md (PREREG 11) ─────────────────────────────

def _marker(name: str) -> Tuple[str, str]:
    return f"<!-- bot_filters2:{name} -->", f"<!-- /bot_filters2:{name} -->"


def write_block(name: str, text: str, out: Optional[Path] = None) -> Path:
    """Replace the text between BUILD.md's markers of ``name`` (the skeleton holds every marker; a missing one
    raises, so that no table is written where the plan's reader would not look)."""
    p = Path(STUDY_DIR if out is None else out) / "BUILD.md"
    body = p.read_text(encoding="utf-8")
    a, z = _marker(name)
    i, j = body.find(a), body.find(z)
    if i < 0 or j < i:
        raise ValueError(f"{p}: no block {name!r} (markers {a} ... {z})")
    new = body[:i + len(a)] + "\n" + text.rstrip() + "\n" + body[j:]
    p.write_text(new, encoding="utf-8")
    return p


def block_text(name: str, out: Optional[Path] = None) -> str:
    """The text between BUILD.md's markers of ``name`` ('' without the file or the block)."""
    p = Path(STUDY_DIR if out is None else out) / "BUILD.md"
    if not p.exists():
        return ""
    body = p.read_text(encoding="utf-8")
    a, z = _marker(name)
    i, j = body.find(a), body.find(z)
    return body[i + len(a):j].strip() if 0 <= i < j else ""


def _md(df: pd.DataFrame, cols: Sequence[str]) -> str:
    if df is None or df.empty:
        return "(none)"
    head = "| " + " | ".join(cols) + " |\n|" + "|".join("---" for _ in cols) + "|\n"
    return head + "\n".join("| " + " | ".join("" if pd.isna(r.get(c)) else str(r.get(c)) for c in cols) + " |"
                            for r in df.to_dict("records"))


def identity_table(df: pd.DataFrame) -> str:
    return _md(df, list(df.columns))


def datarule_table(df: pd.DataFrame) -> str:
    return _md(df, ["window", "period", "start", "end", "m1_bars", "expected_m1", "share", "longest_hole_h",
                    "holes_over_1h", "holes", "sec_prepare", "sec_rows", "prep_m1_bars", "tick_prepare", "tick_rows",
                    "decision", "reason"])


def warmup_table(df: pd.DataFrame) -> str:
    if df is None or df.empty:
        return "(none)"
    counts = (df[["tf", "window", "period", "start", "bars"]].drop_duplicates(["tf", "window", "period"])
              .rename(columns={"bars": "closed bars at the start"}))
    merge = df[df["merge"].astype(str) != ""][["item", "window", "period", "merge", "merge_bars", "zero_volume",
                                              "zero_runs"] + (["port_blobs"] if "port_blobs" in df else [])]
    exam = df[["item", "W", "window", "period", "bars", "formula", "examinable", "reason"]]
    return ("Closed bars at each period's start (per timeframe):\n\n" + _md(counts, list(counts.columns)) +
            "\n\nMerge checks (pass or fail, merge bars; no value):\n\n" + _md(merge, list(merge.columns)) +
            "\n\nExaminability per item and period:\n\n" + _md(exam, list(exam.columns)))


def bases_table(out: Optional[Path] = None) -> str:
    """The bases in the Development format (PREREG 5): each base's yardstick on today's store."""
    rows = []
    for key in BASES:
        if not dev_paths2(key, out)[0].exists():
            continue
        Y = score_dev2(key, out, check_stale=False)
        r = Y[Y["vid"] == BASE]
        if len(r):
            r = r.iloc[0]
            rows.append(dict(base=key, **{p: round(float(r[p]), 2) for p in B.P5}, mean_q=round(float(r["mean_q"]), 2),
                             dd_fresh=round(float(r["dd_fresh"]), 2), score=round(float(r["score"]), 3),
                             periods_up=int(r["periods_up"]), eligible_final10=bool(r["eligible"])))
    df = pd.DataFrame(rows)
    return _md(df, list(df.columns)) if len(df) else "(none)"


def expected_eligible(symbol: str) -> Tuple[set, set]:
    """The plan's expected eligible singles of a symbol (PREREG 4.5): (expected, conditional). Gold: the 9 non-VST
    H1 and H4 filters and ST, PMAX, PPST, AT, RMI, ADX20 on D1, with SMB-D1 and DE50-D1 conditional; BTC the same with
    DE50-D1, SMB-D1 conditional. Never: VST, E200-D1, PSX-D1. The Turtle's seven exits are expected eligible."""
    core = {f"{fam}-{tf}" for fam in FAMILIES2 if fam not in ("VST", "DE50") for tf in ("H1", "H4")}
    core |= {f"{fam}-D1" for fam in ("ST", "PMAX", "PPST", "AT", "RMI", "ADX20")}
    if symbol.startswith("XAU"):
        return core, {"SMB-D1", "DE50-D1"}
    return core | {"DE50-D1"}, {"SMB-D1"}


def eligible_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per base: the eligible singles and exits fixed so far, against the plan's expected set (a difference is logged
    in DEVIATIONS.md, PREREG 4.5)."""
    rows = []
    for key, g in df.groupby("base", sort=False):
        b = base_of(key)
        exp, cond = expected_eligible(b.symbol)
        fixed = set(g["vid"].astype(str))
        got = set(g.loc[g["eligible"].astype(str).str.lower().isin(["true", "1"]), "vid"].astype(str))
        singles = {v for v in got if not v.startswith("EXIT:")}
        exp_fixed = {v for v in exp if v in fixed}
        exits = sorted(v for v in fixed if v.startswith("EXIT:"))
        rows.append(dict(base=key, singles_fixed=len([v for v in fixed if not v.startswith("EXIT:")]),
                         eligible=len(singles), expected=len(exp_fixed),
                         missing_from_expected=", ".join(sorted(exp_fixed - singles)) or "-",
                         beyond_expected=", ".join(sorted(singles - exp - cond)) or "-",
                         conditional_eligible=", ".join(sorted(singles & cond)) or "-",
                         exits_not_eligible=", ".join(v for v in exits if v not in got) or "-"))
    return pd.DataFrame(rows)


def eligible_table(df: pd.DataFrame) -> str:
    if df is None or df.empty:
        return "(none)"
    cols = [c for c in ["base", "vid", "eligible", "info_only", "t0_periods", "t1_periods", "t2_periods", "reason",
                        "port_blobs"] if c in df.columns]
    s = eligible_summary(df)
    return ("Against the plan's expected sets (4.5; a difference is logged in DEVIATIONS.md):\n\n" +
            _md(s, list(s.columns)) + "\n\nPer base and filter:\n\n" + _md(df, cols))


# ───────────────────────────── the command line ─────────────────────────────

def _ports_arg(s: Optional[str]) -> Tuple[str, ...]:
    return tuple(x for x in (s or "").split(",") if x.strip())


def ports_check(out: Optional[Path] = None) -> pd.DataFrame:
    """The rows in force that read a study-4 port changed since (PREREG 3.2: they and what was chosen from them are
    rerun): of every result file, of the warm-up files (their merge checks; ``warmup`` computes them again) and of
    ``eligible.csv`` (``warmup`` fixes them again)."""
    out = Path(STUDY_DIR if out is None else out)
    res = []
    for p in sorted(out.glob("*.csv")):
        if p.name.startswith(("dev_", "confirm_", "exam_", "baserate_", "forward_", "compare_", "rescore_")):
            s = stale_rows(B.read_rows(p))
            if len(s):
                res.append(dict(file=p.name, rows=len(s), variants=len(set(s["vid"])),
                                what=", ".join(sorted(set(s["vid"].astype(str)))[:6])))
        elif p.name.startswith("warmup_"):
            s = stale_warm(_latest(_read_all(p, WARM_KEY), WARM_KEY))
            if len(s):
                res.append(dict(file=p.name, rows=len(s), variants=len(set(s["item"])),
                                what=", ".join(sorted(set(s["item"].astype(str)))[:6])))
        elif p.name == "eligible.csv":
            el = read_eligible(out)
            s = el.drop(index=fresh_eligible(el).index) if len(el) else el
            if len(s):
                res.append(dict(file=p.name, rows=len(s), variants=len(set(s["vid"])),
                                what=", ".join(sorted(set(s["base"] + " " + s["vid"]))[:6])))
    return pd.DataFrame(res)


def main(argv: Optional[Sequence[str]] = None) -> None:
    ap = argparse.ArgumentParser(prog="python -B -m backtesting.research.bot_filters2")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("identity", help="identity check 1: the tick designs of a symbol (5y fill for fill, 24 "
                                        "accounts)")
    p.add_argument("--symbol", required=True, choices=SYMBOLS)
    p.add_argument("--workers", type=int, default=4)
    p = sub.add_parser("identity-stacked", help="identity check 2: the stacked bases against round 1's rows")
    p.add_argument("--workers", type=int, default=4)
    p = sub.add_parser("identity-turtle", help="identity check 3: the Turtle's no-op gate and exit overlay")
    p.add_argument("--cache", default=None)
    p = sub.add_parser("datacheck", help="PREREG 4.2: the data rule and the T0 prepares (counts only)")
    p.add_argument("--symbol", required=True, choices=SYMBOLS)
    p = sub.add_parser("warmup", help="PREREG 4.4-4.5: warm-up counts, merge checks, zero volume, the eligible set")
    p.add_argument("--symbol", required=True, choices=SYMBOLS)
    p.add_argument("--ports", default="", help="the reconciled study-4 ports to admit, e.g. st,ppst,pmax")
    p = sub.add_parser("dev")
    p.add_argument("--base", required=True, choices=list(BASES))
    p.add_argument("--stage", default="singles", choices=["singles", "pairs"])
    p.add_argument("--ports", default="")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cache", default=None)
    p = sub.add_parser("pairs", help="stage 2 (PREREG 3.3): the pairs of the three best eligible singles, then their "
                                     "Development runs (the same as dev --stage pairs)")
    p.add_argument("--base", required=True, choices=list(BASES))
    p.add_argument("--ports", default="")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cache", default=None)
    sub.add_parser("ports-check", help="rows read on a study-4 port that has changed since (PREREG 3.2)")
    sub.add_parser("score")
    p = sub.add_parser("confirm")
    p.add_argument("--base", required=True, choices=[k for k, b in BASES.items() if b.engine == "ticks"])
    p.add_argument("--workers", type=int, default=4)
    sub.add_parser("select", help="candidates, confirmation, finalists; writes selection_draft.csv for the audit and "
                                  "prints its sha256")
    sub.add_parser("freeze", help="FINALISTS.md + sha256 (needs AUDIT.md naming the selection's sha256)")
    p = sub.add_parser("exam")
    p.add_argument("--base", required=True, choices=list(BASES))
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cache", default=None)
    p = sub.add_parser("baserate")
    p.add_argument("--base", required=True, choices=list(BASES))
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cache", default=None)
    sub.add_parser("verdict", help="the exam's words per finalist and window (exam_verdict.csv)")
    sub.add_parser("mt", help="PREREG 9: multiple_testing.csv over rounds 1 and 2")
    p = sub.add_parser("rescore")
    p.add_argument("--base", required=True, choices=list(BASES))
    p.add_argument("--window", required=True, choices=list(RESCORES))
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cache", default=None)
    p = sub.add_parser("compare")
    p.add_argument("--base", required=True, choices=list(BASES))
    p.add_argument("--vids", nargs="+", default=None)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cache", default=None)
    p = sub.add_parser("export")
    p.add_argument("--out", default=str(COMPARE_DATA))
    p.add_argument("--compare-dir", default=str(STUDY_DIR))
    a = ap.parse_args(argv)
    cache = Path(a.cache) if getattr(a, "cache", None) else None
    if a.cmd != "ports-check":                   # PREREG 11, step 1: every command that runs or writes checks the plan
        try:
            require_prereg(a.cmd)
        except PlanNotFrozen as e:
            raise SystemExit(f"refused: {e}")
    if a.cmd == "identity":
        print(identity_ticks2(a.symbol, workers=a.workers).to_string())
    elif a.cmd == "identity-stacked":
        print(identity_stacked2(workers=a.workers).to_string())
    elif a.cmd == "identity-turtle":
        print(identity_turtle2(cache_dir=cache).to_string())
    elif a.cmd == "datacheck":
        datacheck(a.symbol)
        print(f"datarule_{a.symbol}.csv and its BUILD.md table written")
    elif a.cmd == "warmup":
        warm, el = warmup(a.symbol, _ports_arg(a.ports))
        print(f"{a.symbol}: {warm['item'].nunique()} items; eligible.csv holds {len(el)} rows")
    elif a.cmd in ("dev", "pairs"):
        ports = admitted_ports(_ports_arg(a.ports))
        if a.cmd == "dev" and a.stage == "singles":
            run_dev2(a.base, stage1_vids2(a.base, ports), workers=a.workers, cache_dir=cache, ports=ports)
        else:
            print(f"{a.base}: stage-2 pairs {run_pairs2(a.base, workers=a.workers, ports=ports, cache_dir=cache)}")
    elif a.cmd == "ports-check":
        stale = ports_check()
        print(stale.to_string() if len(stale) else "no stale row")
    elif a.cmd == "score":
        for key in BASES:
            if dev_paths2(key)[0].exists():
                try:
                    Y, pairs, others = dev_selectable2(key)
                except (ValueError, EligibilityError, StaleRows) as e:
                    print(f"{key}: no candidates yet: {e}")
                    continue
                print(f"{key}: {len(Y)} variants scored; stage-2 pairs {pairs}; candidates {candidates2(Y)}"
                      + (f"; pair rows not chosen by 3.3 now (never ranked, PREREG 3.2): {others}" if others else ""))
        write_block("bases", bases_table())
    elif a.cmd == "confirm":
        cands, again = confirm2(a.base, workers=a.workers)
        print(f"{a.base}: confirmed the base and {cands}" + (f"; reran the stale rows of {again}" if again else ""))
    elif a.cmd in ("select", "freeze"):
        keys = [k for k in BASES if dev_paths2(k)[0].exists()]
        ch = choose2(keys=keys)
        for k, c in ch.items():
            print(f"{k}: stage-2 pairs {c['pairs']}, candidates {c['candidates']}, finalists "
                  f"{c['finalists'] or 'none (no filter improved it)'}"
                  + (f"; pair rows not chosen by 3.3 now (never ranked, PREREG 3.2): {c['not_chosen']}"
                     if c["not_chosen"] else ""))
        sel = selection_frame(ch)
        print(f"selection sha256 {hashlib.sha256(sel.to_csv(index=False).encode('utf-8')).hexdigest()}")
        if a.cmd == "select":
            sel.to_csv(Path(STUDY_DIR) / "selection_draft.csv", index=False)
        else:
            if set(keys) != set(BASES):
                raise SystemExit(f"not every base has Development results: {sorted(set(BASES) - set(keys))}")
            print(freeze2(ch))
    elif a.cmd == "exam":
        run_exam2(a.base, workers=a.workers, cache_dir=cache)
    elif a.cmd == "baserate":
        run_baserate2(a.base, workers=a.workers, cache_dir=cache)
        print(baserate_summary(a.base).to_string())
    elif a.cmd == "verdict":
        fins = read_finalists2()
        df = pd.concat([exam_verdict2(k, v) for k, v in fins.items() if v], ignore_index=True) if any(
            fins.values()) else pd.DataFrame()
        df.to_csv(Path(STUDY_DIR) / "exam_verdict.csv", index=False)
        print(df.to_string())
    elif a.cmd == "mt":
        print(run_multiple_testing2().to_string())
    elif a.cmd == "rescore":
        rescore2(a.base, a.window, workers=a.workers, cache_dir=cache)
    elif a.cmd == "compare":
        try:
            run_compare2(a.base, a.vids, workers=a.workers, cache_dir=cache)
        except (SealedWindowError, CompareRefused) as e:
            raise SystemExit(f"compare refused: {e}")
    elif a.cmd == "export":
        try:
            export_compare2(Path(a.out), Path(a.compare_dir))
        except (SealedWindowError, CompareRefused, FileNotFoundError) as e:
            raise SystemExit(f"export refused: {e}")


if __name__ == "__main__":
    main()
