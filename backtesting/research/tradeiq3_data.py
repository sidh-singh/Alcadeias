"""
TradeIQ video 3 (the Supertrend family, study 4): the data. Everything ``DATA.md`` needs (PREREG 2.4, parts 1 and 2)
and the examinability the selection reads (3.5, 3.7, 7.2).

    python3 -B -m backtesting.research.tradeiq3_data part1 [--symbols S ...] [--out DIR] [--end 2026-11-13]
    python3 -B -m backtesting.research.tradeiq3_data part2 [--symbols S ...] [--out DIR] [--end 2026-11-13]
    python3 -B -m backtesting.research.tradeiq3_data examinable [--symbols S ...] [--out DIR]

``part1`` and ``part2`` load market data, one symbol at a time, so they run through the agents' memory lock
(``heavy.sh``; PREREG 3.6, 9.2); ``examinable`` reads their CSV files and loads nothing. The plan is
``backtest_results/tradeiq_supertrend/PREREG.md`` with ``DEVIATIONS.md``: section 2.4 (``DATA.md``, what each part
prints, before any result), 3.5 (the warm-up rule), 3.7 (the data rule), 3.4 and 11 items 9 and 10 (what may be
printed before both freezes), 6.12 (the counts), 7.2 and 7.6 (selectable; the matched Supertrend row). No rule is
run here and nothing is scored: these are spans, counts, dates, pass or fail and merge bars. Every load goes through
the shim (``tradeiq3_market.load3``, its guard and its data ends, PREREG 3.3, 4.1); nothing of studies 1 and 2 that
loads or scores is called (``tests/test_tradeiq3_static.py``).

What is printed (PREREG 3.4; 11, items 9 and 10)
------------------------------------------------
``DATA.md`` and the CSV files hold counts, dates, pass or fail and merge bars, never a value of a bar or of a series.
The one value the plan names is the spread diagnostic of ``d``, ``v`` and ``dv`` (2.4), and the shim refuses it on
any other window before both freezes (``spread_diagnostic3``'s guard). The Binance check (2.3) is printed as its
counts and its pass or fail against its thresholds, without the correlations themselves. The command line prints
only the files it wrote. Before both freezes nothing at or after 2026-11-13 00:00 UTC is loaded and no transfer
market (``load3``'s guard): the transfer markets get only their first and last store month (``spans3``).

Part 1 (2.4; 9.2 step 3): ``part1``
-----------------------------------
* The spans (``spans3``, the store's metadata, no bar read) with the M1 bars counted to 2026-11-13, and USDJPYm's
  span and contract, its data end pinned as the end of its last tick's minute.
* The data rule (3.7) per symbol and calendar quarter of every exam window (``data_rule``): the M1 bars against the
  expected M1 bars (the mean of the same calendar quarter of 2019 and 2020, pro-rated by calendar days for a part
  quarter), every hole longer than an hour with its dates, the longest hole, and the deficient quarters (fewer than
  half of the expected bars, or a hole longer than 24 hours). A hole (``holes``) is a stretch of more than a minute
  with no M1 bar outside the symbol's scheduled closures (``closures``: the calendar of ``CALENDAR``), counted by its
  part inside the quarter. The runs each window keeps (``runs_table``: ``tradeiq3_market.kept_runs3`` on the
  window's own deficient quarters) and whether the window is examinable (data) (``examinable_data3``).
* Every hole longer than an hour over the whole loaded span (``holes.csv``, the file the driver reads for the shim's
  ``hole_trades``; ``holes_s``), the flagged bars (``tradeiq3_market.flagged_bars``, kept as stored), the closed bars
  of 1H, 4H and 1D at each window's and each run's start (3.5 Part 1's inputs), every run of 10 or more zero-volume
  bars per timeframe and volume source, BTC's runs of hours without a kline, the Binance check (``binance_check3``)
  and the spread diagnostic on ``d``, ``v`` and ``dv`` (``spread_diagnostic3``).

Part 2 (2.4; 9.2 step 6): ``part2``
-----------------------------------
Per symbol, every series a row of the grid reads and every series its matched Supertrend row reads (``C.reads_of``
of the row and of ``C.matched_variant``), one ``C.Read`` (series, timeframe, volume source) each, checked on every
window by the three parts of 3.5 (``series_checks``), applied at the start of the window's first run (3.7):
* Part 1, the formula: the closed bars of the read's timeframe at the first run's start are at least W. W is the
  registry's (3.5's table, ``C.warmup``), and F is the series' first valid bar on the real bars (``first_valid``);
  the W applied is the larger of the two (``warm_bars``), so FS's W is its F.
* Part 2, the merge check of a series with path memory (``C.get(key).merge``): run A from the data start (the
  market's first M1 bar) and run B from the first bar of the timeframe that opens at or after the data start plus
  182 days, where that bar opens before the window's first run starts, and plus 7 days on every window; both run
  where both fit. Run B of a series of one timeframe is ``C.series_values(ctx, read, start=k)``; of FS (a
  ``compute_ctx``) the same series on a market whose M1 bars start at that bar's open (``C.cut_market(...,
  start=)``), aligned by open time. A and B must agree, bit for bit (``_same``), on every output on the bars of the
  window's runs (``segments``); the merge bar is the first bar from which they agree to the last loaded bar.
* Part 3, zero volume (a series that reads volume): the zero-volume runs it counts (``counted_runs``: at least its
  shortest volume window, ``zero_run`` bars; on PS's VWAP timeframes also a run of any length that holds a day's
  first bar). A run with a bar inside the window's span (from W bars before its first run's start to the end of
  its last run) makes the series "not examinable (data)" there; a run that ends before the span is a warm-up event,
  settled by a merge check whose run B starts on the bar after the run.
* 6.7's assertion: where the symbol's rows read VST's line with a volume, the VST rule module's own zero-volume check
  (``tradeiq3_rules_vst.check_data_decisions``) must give these decisions on these windows ("Each decision is
  DATA.md's (part 2, 2.4) and is made before any result. The rule module asserts that its own check gives the same
  decisions, and prints only whether it does"). It prints one line, passed or failed; when it fails, part 2 stops
  before it writes anything of the symbol (``_vst_assertion``).
Then every row's examinability per window (``row_examinability``): every series it reads, its matched Supertrend
row and the data rule; its status of 7.2 (``row_status``: selectable when eligible and examinable on every window
its symbol must pass, gold ``e1`` and ``e2``, BTC ``e1``, but a required window the data rule leaves not examinable
(data), which is waived: reading 15) and 6.12's counts against the plan's (``counts_6_12``). ``examinable``
recomputes the rows of the grid's markets from the CSV files of parts 1 and 2 and the rule modules' variants. Part 2
refuses a window of part 1's ``data_runs.csv`` that ends after its own load end (reading 13), and a transfer market
(reading 12).

The files (``out``, default the study folder, read at each call)
----------------------------------------------------------------
``DATA.md`` (the blocks between ``<!-- tradeiq3_data:<name> -->`` markers are written here, the rest is kept), and
``data_spans.csv``, ``data_quarters.csv``, ``data_runs.csv`` (kept runs per symbol and window), ``holes.csv``,
``data_flagged.csv``, ``data_bars.csv``, ``data_zero_volume.csv``, ``data_kline_gaps.csv``, ``data_binance.csv``,
``data_spread.csv`` (part 1); ``data_series.csv``, ``data_merge.csv``, ``data_zero_series.csv``,
``data_examinable.csv`` (per symbol, window, series, timeframe and volume source: pass or fail and the reason word,
"warm-up" or "data"), ``data_rows.csv``, ``data_status.csv`` and ``data_counts.csv`` (part 2 and ``examinable``).
Each command replaces the rows of the symbols it ran and keeps the others'. The selection reads them through
``read_table``, ``kept_runs``, ``window_examinable``, ``row_examinable``, ``selectable_ids``, ``holes_s`` and
``zero_volume_decisions`` (the VST rule module's assertion, 6.7).

How the plan is read where it is silent (logged in DEVIATIONS.md before any result)
------------------------------------------------------------------------------------
1. The calendar of the holes (3.7: "DATA.md lists the holiday calendar it uses"; ``CALENDAR``). Gold and silver:
   round 2's, so that both studies apply one rule (its PREREG 4.2), built as ``bot_filters2.scheduled_closures``
   builds gold's (equal to it on gold and BTC over 2016-2027; the test checks it minute by minute against an
   independent New York-time construction): the weekend from Friday 17:00 to Sunday 18:00 New York time, the daily
   break 17:00 to 18:00
   New York from Monday to Thursday, and New Year's Day, Good Friday and Christmas Day (a Saturday holiday on the
   Friday before, a Sunday one on the Monday after) closed from the day before 17:00 to the day 18:00 New York, each
   widened by 5 minutes. The FX pairs: the same calendar (it is wider than their own sessions, which open at 17:00
   New York on Sunday, so it can hide a hole there but never makes one). The indices: the same plus the US exchange
   holidays (Martin Luther King Day, Presidents' Day, Memorial Day, Juneteenth from 2022, Independence Day, Labor Day,
   Thanksgiving), each closed as a holiday above. BTC: none; it trades every minute.
2. A hole's length is its time outside the scheduled closures; a silence that spans a closure (a daily break, a
   weekend) is one hole, the closure left out of its length (round 2's reading). It is a hole when that length is
   more than a minute; it is listed when it is more than an hour, and makes its quarter deficient when it is more
   than 24 hours, counted by its part inside the quarter. An M1 bar opening at t covers [t, t + 60 s).
3. A quarter's expected M1 bars: the mean of its calendar quarter's M1 bars in 2019 and 2020, times its share of the
   calendar quarter's seconds (its calendar days at 00:00 edges). "Fewer than half" is strict. A window's quarters
   are the shim's (``window_quarters3``); each part quarter of a window is judged on its own part, so BTC's 2018-Q4
   is two decisions, one for ``e0``'s stub and one for ``e1``'s, and ``kept_runs3`` gets each window's own list.
   A reference quarter that starts before the symbol's data start (the shim's ``DATA_START``, where ``load3`` reads
   from) holds no bar of it, and 3.7 is silent there. US30m (data start 2020-06-01; its ``tr`` is under the rule,
   7.10) is the named exception (``LATE_REFERENCE``): every quarter's expectation is the M1 bars of the whole
   reference quarters at or after its data start (2020-Q3 and 2020-Q4) per calendar second, times the quarter's (or
   the part's) seconds, so the reference stays outside ``tr`` and a thin quarter never lowers its own expectation.
   ``data_rule`` raises for any other such quarter (USTECm, should it ever get a ruled window).
4. The data rule is applied to the exam windows (``e1``, ``e2``, ``e0``) and, when their data may be loaded,
   ``fwd-1``, ``fwd-2`` and ``tr`` (2.4); every other window is one run that starts flat (3.1).
5. The data start of the warm-up rule is the market's first M1 bar (gold 2016-01-03 23:00, BTC 2018-01-01 00:00 UTC:
   3.5's "gold's data start plus 182 days is 2016-07-03, BTC's 2018-07-02"). A window's start is its first run's
   start (3.7). The closed bars at an instant are the complete bars of the timeframe whose close is at or before it.
6. The bars compared on a run: from the bar in force at the run's start (the last one closed at or before it, so
   that a higher timeframe's read is covered) to the last bar that closes before the run's end. That holds every
   bar whose close lies in the run, and at most one bar more.
7. F on the real bars (``first_valid``): the first True of an output named ``valid`` (F's own flag: True where the
   series has its value at the bar's close) or ``ready``, else, for ST, ST-PINE, PPST and its three tie series and
   PMAX (``DIRECTION_KEYS``), the first nonzero ``direction`` (0 where the script's line does not exist: the
   registry's own computes and the ST and PPST rule modules'; VST's ``direction`` is a side from bar 0, so it is not
   read), else the first bar at which the line behind the series exists, for the series whose line is a library
   call or an output of its computation (``_LINE_VALID``: the EMAs, the SMAs, HMA(200), ADX, RSI(14), the volume
   mean, AlphaTrend's line of AT and AT-ALT, study 2's ribbon). Where none of these applies, F is not given and the
   table's W applies. A series that never has a value has F = its number of bars (it sits no window). The W applied
   is the larger of the table's W and F (FS: F).
8. The merge check compares every output of the series' computation but ``valid`` (its discrete values and its
   exact levels, floats by their bits, two NaN equal; FS's ``ready`` too). ``valid`` is F's flag (reading 7), not a
   value a rule reads (3.5 Part 2 compares those): comparing it would decide examinability beyond F (a run B
   without SMB's swings yet, on bars where every value a rule reads already agrees). No merge-checked series reads
   it as a rule's value (ATR(14)'s ``valid``, which the stop reads, has no merge check). Both runs must give the same
   outputs. A window whose first compared bar lies before run B's first bar fails. The merge bar is the first bar
   from which A and B agree on every later bar loaded; "none" when they differ on the last one.
9. Zero volume: a run is a maximal stretch of consecutive bars of the read's timeframe with volume 0 (exactly), on
   the read's own source. A day's first bar is a bar whose UTC day (of its open time) differs from the previous
   bar's (6.4). Each run that ends before a window's span gets its own merge check from the bar after it. Every
   series that reads volume gets this check, whatever its merge flag.
10. A series' reason on a window: "data" when a zero-volume run lies inside its span, else "warm-up" when the formula
    or a merge check fails. A row's word: "not examinable (data)" when the data rule leaves fewer than half of the
    window's quarters (``window_data_fail``), or a series it reads is "data"; else "(warm-up)" when a series it reads
    fails; else "(matched row's warm-up)" when its matched Supertrend row's series fail. A row that is its own matched
    row has no matched check.
11. The Binance check prints its counts, the dates of the runs of hours without a kline, and pass or fail against
    its thresholds (a correlation of closes above 0.999, lag 0 the best for returns, times increasing, no hour past
    2026-11-13 without a kline), not the correlations, which are values of bars outside ``dv``. BTC's 2018 median
    spread is not printed in part 1 either: it is the R-cost of a sealed window, printed after both freezes (3.4).
12. The windows of part 2 before both freezes: ``d``, ``v``, ``dv``, ``cw``, ``cw-a``, ``cw-b`` and the exam windows
    defined for the symbol; ``fwd-1`` and ``fwd-2`` once their data may be loaded (parts 1 and 2 again, with the
    same ``--end``). ``tr`` is checked at the transfer stage (7.10), on the rows moved there (the frozen champions
    and their matched rows, ``C.transfer_variant``), through ``series_checks``: a transfer market has no row of the
    grid, so ``grid_variants`` refuses it (part 2 without its own variants) and ``examinable`` recomputes only the
    grid's markets (``LOADED``), never deleting rows it has no variants for.
13. Parts 1 and 2 load every market to 2026-11-13 (``load3(symbol, end="2026-11-13")``), frozen or not, as ``run``
    does (3.3), so that DATA.md's counts and merge bars are those of the selection's inputs and do not move after
    both freezes; a forward re-score's counts are made with ``--end`` (2.4), the same for both parts. Part 2 refuses
    a symbol when a window of part 1's ``data_runs.csv`` ends after its own load end (its bars would not be loaded,
    and the window would be judged on the last bar loaded): nothing of the symbol is written.
14. The holes of the score column ``hole_trades`` (3.7, 4.6): every hole longer than an hour from the data start to
    the load end, each as its whole silence [start, end), not cut to a window (``holes_s``).
15. A required window that the data rule leaves not examinable (data) (3.7: fewer than half of its quarters kept;
    ``window_data_fail``, from part 1's runs) is waived for every row of the symbol, as round 2's DEVIATIONS item 11
    waives its T0 (3.7: "Round 2 uses the same rule"); otherwise 3.7's "the champions of that symbol can at most
    'pass the windows that remain'" (and 7.6's sentence on it) could never apply. The selectable test (7.2) and
    ``examinable_required`` then read the remaining required windows (True when they all pass, also when none
    remains, BTC's ``e1``), ``required_waived`` lists the waived ones, and every row keeps "not examinable (data)"
    there, so its exam can at most give "passes the windows that remain". A series-level "data" (3.5 Part 3: a
    zero-volume run in the span) on a required window stays a reason for "not examinable".
16. An error inside a read's checks (``series_checks``: a port, the shim, a shape) is reported by its type and the
    read only, ``RuntimeError(... "(message withheld ...)") from None``: its message could name a bar or a value of
    the real bars (3.4; 11, item 9).
"""

from __future__ import annotations

import argparse
import gc
import importlib
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from . import tradeiq_ind as I
from . import tradeiq3_filters as F3
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C

__all__ = [
    "GOLD", "BTC", "SYMBOLS", "CLAIM_SYMBOLS", "TRANSFER_SYMBOLS", "LOADED", "TFS", "REQUIRED", "EXAM",
    "DATA_RULE_WINDOWS", "CHECK_WINDOWS", "ALL_WINDOWS", "EXPECT_YEARS", "OFFSETS", "ZERO_LIST", "CALENDAR",
    "PLAN_6_12", "FILES", "LATE_REFERENCE", "F_FLAG",
    "market_kind", "holidays", "closures", "silences", "outside_seconds", "holes",
    "reference_counts", "expected_m1", "late_reference", "window_spans", "data_rule", "deficient", "runs_table",
    "closed_bars", "first_bar_at", "segments", "bar_counts", "volume_of", "zero_runs", "day_first",
    "zero_volume_table", "kline_gaps", "counted_runs", "flagged_table", "binance_table", "spread_table",
    "pinned_end", "spans_table",
    "ema_bars", "wilder_bars", "first_valid", "warm_bars", "series_checks", "window_plan", "DIRECTION_KEYS",
    "grid_variants", "reads_needed", "row_examinability", "row_status", "counts_6_12",
    "part1", "part2", "examinable", "read_table", "kept_runs", "window_examinable", "row_examinable",
    "selectable_ids", "holes_s", "zero_volume_decisions", "write_block", "main",
]

GOLD, BTC = S.GOLD, S.BTC
SYMBOLS = S.SYMBOLS                                   # 1.4 question 3: the eligible markets
CLAIM_SYMBOLS = S.CLAIM_SYMBOLS                       # 6.11: the claim markets (information)
TRANSFER_SYMBOLS = S.TRANSFER_SYMBOLS                 # 7.10: loaded only after both freezes (3.3)
LOADED = SYMBOLS + CLAIM_SYMBOLS                      # 2.4 part 1: the markets loaded before both freezes
TFS = ("1H", "4H", "1D")                              # 5.1
DAY, HOUR, MINUTE = 86400, 3600, 60
NY = "America/New_York"
REQUIRED = {GOLD: ("e1", "e2"), BTC: ("e1",)}        # 7.2, 7.6: the windows a symbol's champions must pass
EXAM = ("e1", "e2", "e0")                             # 3.1: the exams (e0 information-weighted)
DATA_RULE_WINDOWS = ("e1", "e2", "e0", "fwd-1", "fwd-2", "tr")    # 2.4, 3.7: the windows under the data rule
CHECK_WINDOWS = S.RUN_WINDOWS + EXAM                  # reading 12: where examinability is decided before both freezes
ALL_WINDOWS = tuple(dict.fromkeys(CHECK_WINDOWS + DATA_RULE_WINDOWS))   # every window a table may hold, in order
RANKED = ("d", "v", "dv")                             # 3.5 Part 3: a "data" series there leaves its rows unranked
EXPECT_YEARS = (2019, 2020)                           # 3.7: the expected M1 bars are those of 2019 and 2020
# reading 3: the market whose data start falls after a reference quarter's start and that has a reading (US30m, 2.1:
# 2020-06-01; its tr is under the data rule, 7.10): the bars per second of its whole reference quarters from its data
# start. data_rule raises for any other market in that case
LATE_REFERENCE = ("US30m",)
HOLE_MIN_S = MINUTE                                   # 3.7: a hole is a stretch of more than a minute
HOLE_LIST_S = HOUR                                    # 2.4, 3.7: holes longer than an hour are listed (and counted)
HOLE_DEFICIENT_S = 24 * HOUR                          # 3.7: a hole longer than 24 hours makes its quarter deficient
DEFICIENT_SHARE = 0.5                                 # 3.7: fewer than half of the expected M1 bars
OFFSETS = (182, 7)                                    # 3.5 Part 2: run B from the data start + 182 days, + 7 days
ZERO_LIST = 10                                        # 2.4: every run of 10 or more zero-volume bars is listed
F_FLAG = "valid"                                      # reading 7: F's flag, an output the merge check does not compare
WEIGHT = 0.01                                         # 3.5 Part 1: a starting value's weight falls below 1%
CLOSE_TOL_S = 300                                     # reading 1: each scheduled closure widened by 5 minutes
FIRST_LIST = 200                                      # flagged bars and holes listed one by one in DATA.md, at most
STUDY4 = "study 4"

# reading 1: the calendar of the holes, by market (3.7: "DATA.md lists the holiday calendar it uses")
CALENDAR = {
    "metal": ("Gold and silver (round 2's calendar, its PREREG 4.2): the weekend from Friday 17:00 to Sunday 18:00 "
              "New York time; the daily break 17:00 to 18:00 New York from Monday to Thursday; New Year's Day, Good "
              "Friday and Christmas Day (a Saturday holiday on the Friday before, a Sunday one on the Monday after), "
              "each closed from the day before 17:00 to the day 18:00 New York. Every closure is widened by 5 "
              "minutes."),
    "fx": ("The FX pairs: the same calendar as gold. It is wider than their own sessions (they open at 17:00 New York "
           "on Sunday), so it can hide a hole there but never makes one."),
    "index": ("The indices (USTECm, US30m): gold's calendar plus the US exchange holidays (Martin Luther King Day, "
              "Presidents' Day, Memorial Day, Juneteenth from 2022, Independence Day, Labor Day, Thanksgiving), each "
              "closed as a holiday above."),
    "btc": "BTCUSDm: no closure; it trades every minute.",
}

# 6.12's table (family: gold rows, selectable, not examinable; BTC rows, selectable, not examinable; VST information
# rows, of them examinable on every required window on gold and on BTC; not eligible on gold and on BTC). "—" is None
PLAN_6_12: Dict[str, Tuple[Optional[int], ...]] = {
    "ST": (76, 68, 6, 76, 68, 6, 0, 0, 0, 2, 2),
    "PPST": (73, 62, 6, 73, 62, 6, 0, 0, 0, 5, 5),
    "RMI": (69, 66, 2, 71, 66, 2, 0, 0, 0, 1, 3),
    "PS": (82, 58, 16, 82, 72, 2, 0, 0, 0, 8, 8),
    "PMAX": (76, 62, 6, 76, 62, 6, 0, 0, 0, 8, 8),
    "SMB": (71, 66, 2, 71, 66, 2, 0, 0, 0, 3, 3),
    "VST": (90, 0, None, 92, 0, None, 80, 76, 54, 10, 12),
    "AT": (76, 70, 2, 78, 70, 2, 0, 0, 0, 4, 6),
    "COMBO": (59, 26, 0, 59, 26, 0, 2, 2, 2, 31, 31),
}
PLAN_TOTALS = (672, 478, 40, 678, 492, 26, 82, 78, 56, 72, 78)        # 6.12's last row
PLAN_CLAIM_ROWS = 56                                                    # 6.12: the claim markets' rows on top

FILES = {
    "spans": "data_spans.csv", "quarters": "data_quarters.csv", "runs": "data_runs.csv", "holes": "holes.csv",
    "flagged": "data_flagged.csv", "bars": "data_bars.csv", "zero": "data_zero_volume.csv",
    "kline_gaps": "data_kline_gaps.csv", "binance": "data_binance.csv", "spread": "data_spread.csv",
    "series": "data_series.csv", "merge": "data_merge.csv", "zero_series": "data_zero_series.csv",
    "examinable": "data_examinable.csv", "rows": "data_rows.csv", "status": "data_status.csv",
    "counts": "data_counts.csv",
}
# tests only (synthetic markets, no store): a loader in place of the shim's load3, the store spans' table in place of
# spans3, and the rows in place of the rule modules' variants
_LOADER: Optional[Callable] = None
_SPANS: Optional[Callable[[], pd.DataFrame]] = None
_VARIANTS: Optional[Callable[[str], Sequence]] = None


# ───────────────────────────── small helpers ─────────────────────────────

def _t(s) -> str:
    """An instant, UTC, to the minute (dates and times are all that DATA.md prints of a bar)."""
    return S.utc(int(s)).strftime("%Y-%m-%d %H:%M")


def _when(s) -> str:
    """An instant as the plan writes it: the date at 00:00 UTC, else the date and the time to the minute."""
    s = int(s)
    return S.utc(s).strftime("%Y-%m-%d") if s % DAY == 0 else _t(s)


def _n(x) -> str:
    return f"{int(x):,}"


def _h(seconds) -> str:
    return f"{float(seconds) / HOUR:.1f} h"


def _pf(x) -> str:
    return "pass" if bool(x) else "fail"


def _yn(x) -> str:
    return "yes" if bool(x) else "no"


def _truthy(x) -> bool:
    return str(x).strip().lower() in ("true", "1", "yes", "pass")


def _md(header: Sequence[str], body: Iterable[Sequence[object]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in body]
    return "\n".join(lines)


def _out(out) -> Path:
    return Path(S.STUDY_DIR if out is None else out)


def _int_or_none(x) -> Optional[int]:
    if x is None:
        return None
    s = str(x).strip()
    if s in ("", "nan", "None"):
        return None
    return int(float(s))


# ───────────────────────────── the calendar of the holes (3.7; reading 1) ─────────────────────────────

def market_kind(symbol: str) -> str:
    """The calendar a market keeps (reading 1): 'btc' (no closure), 'metal' (gold, silver), 'index' (USTECm, US30m)
    or 'fx' (the currency pairs)."""
    if symbol not in S.CONTRACTS:
        raise ValueError(f"{symbol}: not a market of study 4 ({', '.join(S.ALL_SYMBOLS)})")
    if symbol.startswith("BTC"):
        return "btc"
    if symbol in ("XAUUSDm", "XAGUSDm"):
        return "metal"
    if symbol in ("USTECm", "US30m"):
        return "index"
    return "fx"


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
    """A holiday on a Saturday is kept on the Friday before, on a Sunday on the Monday after."""
    if day.dayofweek == 5:
        return day - pd.Timedelta(days=1)
    if day.dayofweek == 6:
        return day + pd.Timedelta(days=1)
    return day


def _nth_weekday(year: int, month: int, weekday: int, nth: int) -> pd.Timestamp:
    """The ``nth`` (1, 2, ...; -1 the last) ``weekday`` (0 = Monday) of a month."""
    if nth > 0:
        first = pd.Timestamp(year=year, month=month, day=1)
        return first + pd.Timedelta(days=(weekday - first.dayofweek) % 7 + 7 * (nth - 1))
    last = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.dayofweek - weekday) % 7)


def holidays(symbol: str, year: int) -> List[pd.Timestamp]:
    """The market holidays of ``symbol`` in ``year`` (reading 1), as New York dates: none for BTC; New Year's Day,
    Good Friday and Christmas Day (observed) for every other market; and for the indices the US exchange holidays."""
    kind = market_kind(symbol)
    if kind == "btc":
        return []
    out = [_observed(pd.Timestamp(year=year, month=1, day=1)), _easter(year) - pd.Timedelta(days=2),
           _observed(pd.Timestamp(year=year, month=12, day=25))]
    if kind == "index":
        out += [_nth_weekday(year, 1, 0, 3), _nth_weekday(year, 2, 0, 3), _nth_weekday(year, 5, 0, -1),
                _observed(pd.Timestamp(year=year, month=7, day=4)), _nth_weekday(year, 9, 0, 1),
                _nth_weekday(year, 11, 3, 4)]
        if year >= 2022:
            out.append(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return sorted(set(out))


def _utc_of_ny(local: pd.DatetimeIndex) -> np.ndarray:
    """New York wall-clock times (naive) as UTC epoch seconds (17:00 and 18:00 never fall in a clock change)."""
    if len(local) == 0:
        return np.zeros(0, np.int64)
    u = pd.DatetimeIndex(local).tz_localize(NY, ambiguous="raise", nonexistent="raise").tz_convert("UTC")
    return (u.asi8 // 1_000_000_000).astype(np.int64)


def _union(iv) -> np.ndarray:
    """The union of intervals [lo, hi) as sorted disjoint intervals."""
    iv = np.asarray(iv, np.int64).reshape(-1, 2)
    if not len(iv):
        return iv
    iv = iv[np.argsort(iv[:, 0], kind="stable")]
    out = []
    a, z = int(iv[0, 0]), int(iv[0, 1])
    for x, y in iv[1:]:
        x, y = int(x), int(y)
        if x <= z:
            z = max(z, y)
        else:
            out.append((a, z))
            a, z = x, y
    out.append((a, z))
    return np.asarray(out, np.int64)


def closures(symbol: str, a_s, z_s) -> np.ndarray:
    """
    The scheduled closed hours of ``symbol`` (reading 1) that overlap [a, z), as sorted disjoint [from, to) intervals
    in UTC seconds: the weekend (Friday 17:00 to Sunday 18:00 New York), the daily break (17:00 to 18:00 New York,
    Monday to Thursday) and each holiday (the day before 17:00 to the day 18:00 New York), every one widened by 5
    minutes; none for BTC. Built day by day as round 2's ``scheduled_closures`` builds gold's.
    """
    a_s, z_s = S.s_of(a_s), S.s_of(z_s)
    if market_kind(symbol) == "btc" or not a_s < z_s:
        return np.zeros((0, 2), np.int64)
    d0 = S.utc(a_s - 4 * DAY).tz_convert(None).normalize()
    d1 = S.utc(z_s + 4 * DAY).tz_convert(None).normalize()
    days = pd.date_range(d0, d1, freq="D")
    wd = np.asarray(days.dayofweek)
    fri, mid = days[wd == 4], days[wd <= 3]
    lo = [fri + pd.Timedelta(hours=17), mid + pd.Timedelta(hours=17)]
    hi = [fri + pd.Timedelta(days=2, hours=18), mid + pd.Timedelta(hours=18)]
    hol = pd.DatetimeIndex([h for y in range(d0.year, d1.year + 1) for h in holidays(symbol, y)])
    lo.append(hol - pd.Timedelta(days=1) + pd.Timedelta(hours=17))
    hi.append(hol + pd.Timedelta(hours=18))
    lo_u = np.concatenate([_utc_of_ny(x) for x in lo])
    hi_u = np.concatenate([_utc_of_ny(x) for x in hi])
    iv = np.stack([lo_u - CLOSE_TOL_S, hi_u + CLOSE_TOL_S], axis=1)
    iv = iv[(iv[:, 1] > a_s) & (iv[:, 0] < z_s)]
    return _union(iv)


# ───────────────────────────── holes (3.7; reading 2) ─────────────────────────────

def silences(t, a_s, z_s) -> np.ndarray:
    """The stretches of [a, z) without an M1 bar, as [from, to) rows in UTC seconds: an M1 bar opening at t covers
    [t, t + 60 s); the edges of [a, z) count, so a stretch is cut to its part inside [a, z)."""
    t = np.asarray(t, np.int64)
    a_s, z_s = S.s_of(a_s), S.s_of(z_s)
    tt = t[int(np.searchsorted(t, a_s, side="left")):int(np.searchsorted(t, z_s, side="left"))]
    if not len(tt):
        return np.asarray([[a_s, z_s]], np.int64) if a_s < z_s else np.zeros((0, 2), np.int64)
    lo, hi = tt[:-1] + MINUTE, tt[1:]
    gap = hi > lo
    parts = [np.stack([lo[gap], hi[gap]], axis=1)]
    if int(tt[0]) > a_s:
        parts.insert(0, np.asarray([[a_s, int(tt[0])]], np.int64))
    if int(tt[-1]) + MINUTE < z_s:
        parts.append(np.asarray([[int(tt[-1]) + MINUTE, z_s]], np.int64))
    return np.concatenate(parts).astype(np.int64)


def _covered_before(x: np.ndarray, L: np.ndarray, R: np.ndarray, cum: np.ndarray) -> np.ndarray:
    """The measure of the union of [L, R) (sorted, disjoint; ``cum`` their cumulative lengths from 0) before x."""
    i = np.searchsorted(L, x, side="right")
    over = np.where(i > 0, np.maximum(R[np.maximum(i - 1, 0)] - x, 0), 0)
    return cum[i] - over


def outside_seconds(g0, g1, cover) -> np.ndarray:
    """The seconds of each [g0, g1) outside the union of the intervals ``cover`` (reading 2: a hole's length)."""
    g0, g1 = np.asarray(g0, np.int64), np.asarray(g1, np.int64)
    cv = _union(cover)
    if not len(cv):
        return g1 - g0
    L, R = cv[:, 0], cv[:, 1]
    cum = np.concatenate([[0], np.cumsum(R - L)]).astype(np.int64)
    return (g1 - g0) - (_covered_before(g1, L, R, cum) - _covered_before(g0, L, R, cum))


def holes(symbol: str, t, a_s, z_s, cover=None) -> pd.DataFrame:
    """
    PREREG 3.7's holes of [a, z): every stretch without an M1 bar (``silences``, cut to [a, z)) whose time outside
    the symbol's scheduled closures (``closures``; ``cover`` to reuse them) is more than a minute. Columns
    ``start_s``, ``end_s`` (the stretch, UTC s) and ``seconds`` (its length outside the closures, reading 2).
    """
    a_s, z_s = S.s_of(a_s), S.s_of(z_s)
    g = silences(t, a_s, z_s)
    cv = closures(symbol, a_s, z_s) if cover is None else cover
    sec = outside_seconds(g[:, 0], g[:, 1], cv) if len(g) else np.zeros(0, np.int64)
    keep = sec > HOLE_MIN_S
    return pd.DataFrame({"start_s": g[keep, 0], "end_s": g[keep, 1], "seconds": sec[keep]})


# ───────────────────────────── the data rule (3.7; readings 3, 4) ─────────────────────────────

def _quarter(s: int) -> Tuple[int, int]:
    ts = S.utc(int(s))
    return int(ts.year), (int(ts.month) - 1) // 3 + 1


def _quarter_bounds(year: int, q: int) -> Tuple[int, int]:
    a = S.s_of(f"{year:04d}-{3 * q - 2:02d}-01")
    z = S.s_of(f"{year + 1:04d}-01-01") if q == 4 else S.s_of(f"{year:04d}-{3 * q + 1:02d}-01")
    return a, z


def reference_counts(t, years: Sequence[int] = EXPECT_YEARS) -> Dict[Tuple[int, int], int]:
    """The M1 bars of every calendar quarter of ``years`` (3.7: 2019 and 2020)."""
    t = np.asarray(t, np.int64)
    out = {}
    for y in years:
        for q in (1, 2, 3, 4):
            a, z = _quarter_bounds(int(y), q)
            out[(int(y), q)] = int(np.searchsorted(t, z, side="left") - np.searchsorted(t, a, side="left"))
    return out


def expected_m1(ref: Mapping[Tuple[int, int], int], qa, qz, years: Sequence[int] = EXPECT_YEARS) -> float:
    """3.7 (reading 3): the expected M1 bars of the (part) quarter [qa, qz): the mean of the same calendar quarter's
    M1 bars in ``years``, times the part's share of the calendar quarter's seconds."""
    qa, qz = S.s_of(qa), S.s_of(qz)
    y, q = _quarter(qa)
    a, z = _quarter_bounds(y, q)
    if not (a <= qa < qz <= z):
        raise ValueError(f"{_t(qa)} .. {_t(qz)}: not a part of one calendar quarter")
    mean = sum(ref[(int(yy), q)] for yy in years) / float(len(years))
    return mean * (qz - qa) / float(z - a)


def late_reference(t, first_s, years: Sequence[int] = EXPECT_YEARS) -> Tuple[float, List[str]]:
    """Reading 3's exception (``LATE_REFERENCE``: US30m): the M1 bars per calendar second of the whole calendar
    quarters of ``years`` that start at or after the data start ``first_s`` (US30m: 2020-Q3 and 2020-Q4), and their
    labels; a quarter's expectation is that rate times its (or its part's) seconds. ValueError when no such quarter
    exists."""
    t = np.asarray(t, np.int64)
    first_s = S.s_of(first_s)
    bars, seconds, used = 0, 0, []
    for y in years:
        for q in (1, 2, 3, 4):
            a, z = _quarter_bounds(int(y), q)
            if a >= first_s:
                bars += int(np.searchsorted(t, z, side="left") - np.searchsorted(t, a, side="left"))
                seconds += z - a
                used.append(f"{int(y)}-Q{q}")
    if not seconds:
        raise ValueError(f"no whole reference quarter of {', '.join(str(int(y)) for y in years)} starts at or after "
                         f"the data start {_when(first_s)} (PREREG 3.7; reading 3)")
    return bars / float(seconds), used


def window_spans(symbol: str, names: Optional[Sequence[str]] = None, windows: Optional[Mapping] = None,
                 end_s: Optional[int] = None) -> Dict[str, Tuple[int, int]]:
    """
    {window: (start, end) in UTC s} of the windows ``names`` (default every window) that are defined for ``symbol``
    in ``windows`` (default the shim's ``WINDOWS``; an end None is the symbol's data end), in the order given. With
    ``end_s`` (a market's end), the windows that reach past it are left out: their data is not loaded (reading 12).
    """
    wins = S.WINDOWS if windows is None else windows
    out: Dict[str, Tuple[int, int]] = {}
    for name in (list(wins) if names is None else names):
        if name not in wins or symbol not in wins[name]:
            continue
        a, z = wins[name][symbol]
        a_s = S.s_of(a)
        z_s = S.s_of(S.DATA_END[symbol] if z is None else z)
        if end_s is not None and z_s > int(end_s):
            continue
        out[name] = (a_s, z_s)
    return out


def data_rule(symbol: str, t, spans: Mapping[str, Tuple[int, int]], years: Sequence[int] = EXPECT_YEARS,
              cover=None) -> pd.DataFrame:
    """
    PREREG 3.7's inputs and decisions, one row per window of ``spans`` and calendar quarter of it (a part quarter at
    an edge counts as one; ``tradeiq3_market.window_quarters3``): its M1 bars, the expected M1 bars (reading 3), their
    share, the longest hole and every hole longer than an hour (counted by its part inside the quarter, reading 2),
    and whether the quarter is deficient (fewer than half of the expected bars, or a hole longer than 24 hours).
    Counts and dates only. ``t``: the market's M1 open times, from the symbol's data start (``S.DATA_START``, where
    ``load3`` reads from). A quarter one of whose reference quarters starts before that data start holds no
    reference bar there: US30m takes reading 3's exception (``late_reference``), any other symbol raises, naming the
    window, the quarter and the reference quarter (checked per quarter judged, so a symbol with no ruled window
    passes).
    """
    t = np.asarray(t, np.int64)
    ref = reference_counts(t, years)
    first = S.s_of(S.DATA_START[symbol])
    late: Optional[Tuple[float, List[str]]] = None
    rows = []
    for wname, (a_s, z_s) in spans.items():
        cv = closures(symbol, a_s, z_s) if cover is None else cover
        for label, qa, qz in S.window_quarters3(a_s, z_s):
            n = int(np.searchsorted(t, qz, side="left") - np.searchsorted(t, qa, side="left"))
            _, q = _quarter(qa)
            early = [f"{int(yy)}-Q{q}" for yy in years if _quarter_bounds(int(yy), q)[0] < first]
            if not early:
                exp = expected_m1(ref, qa, qz, years)
                reference = ", ".join(f"{int(yy)}-Q{q}" for yy in years)
            elif symbol in LATE_REFERENCE:
                late = late_reference(t, first, years) if late is None else late
                exp = late[0] * (S.s_of(qz) - S.s_of(qa))
                reference = ", ".join(late[1]) + " (per calendar second; reading 3)"
            else:
                raise ValueError(f"{symbol} {wname} {label}: its reference quarter {early[0]} starts before the "
                                 f"symbol's data start {S.DATA_START[symbol]} (PREREG 3.7 is silent there; reading 3 "
                                 f"has an exception for {', '.join(LATE_REFERENCE)} only): log a reading first")
            hs = holes(symbol, t, qa, qz, cv)
            longest = int(hs["seconds"].max()) if len(hs) else 0
            big = hs[hs["seconds"] > HOLE_LIST_S]
            why = []
            if n < DEFICIENT_SHARE * exp:
                why.append("fewer than half of the expected M1 bars")
            if longest > HOLE_DEFICIENT_S:
                why.append("a hole longer than 24 hours")
            rows.append({
                "symbol": symbol, "window": wname, "quarter": label, "start": _when(qa), "end": _when(qz),
                "start_s": qa, "end_s": qz, "m1_bars": n, "expected_m1": round(exp, 1),
                "share": round(n / exp, 4) if exp > 0 else np.nan, "longest_hole_s": longest,
                "holes_over_1h": int(len(big)),
                "holes": "; ".join(f"{_t(a)} to {_t(z)} ({_h(s)})" for a, z, s in
                                   zip(big["start_s"], big["end_s"], big["seconds"])),
                "deficient": bool(why), "reason": "; ".join(why), "reference": reference,
            })
    cols = ["symbol", "window", "quarter", "start", "end", "start_s", "end_s", "m1_bars", "expected_m1", "share",
            "longest_hole_s", "holes_over_1h", "holes", "deficient", "reason", "reference"]
    return pd.DataFrame(rows, columns=cols)


def deficient(rule: pd.DataFrame, symbol: str, window: str) -> List[str]:
    """The deficient quarters ('YYYY-Qn') of one window of one symbol (reading 3: each window's own decisions)."""
    if rule is None or not len(rule):
        return []
    r = rule[(rule["symbol"].astype(str) == symbol) & (rule["window"].astype(str) == window)]
    return [str(q) for q, d in zip(r["quarter"], r["deficient"]) if _truthy(d)]


def runs_table(symbol: str, rule: pd.DataFrame, spans: Mapping[str, Tuple[int, int]], t=None) -> pd.DataFrame:
    """
    The runs each window of ``spans`` is scored on (3.1, 3.7): under the data rule (the windows ``rule`` holds) each
    maximal stretch of kept quarters (``tradeiq3_market.kept_runs3`` on the window's own deficient quarters), else the
    window itself; per run its start and end, the first M1 bar inside it (``t``), the window's quarters kept and in
    all, and whether the window is examinable (data) (``examinable_data3``: at least half of its quarters kept).
    """
    ruled = set()
    if rule is not None and len(rule):
        ruled = set(rule.loc[rule["symbol"].astype(str) == symbol, "window"].astype(str))
    tt = None if t is None else np.asarray(t, np.int64)
    rows = []
    for wname, (a_s, z_s) in spans.items():
        if wname in ruled:
            bad = deficient(rule, symbol, wname)
            runs = [(S.s_of(a), S.s_of(z)) for a, z in S.kept_runs3(a_s, z_s, bad)]
            ok = bool(S.examinable_data3(a_s, z_s, bad))
            n_q = len(S.window_quarters3(a_s, z_s))
            kept_q, how = n_q - len(bad), "the data rule (3.7)"
        else:
            runs, ok, n_q, kept_q, how = [(a_s, z_s)], True, 0, 0, "one continuous run (3.1)"
        base = {"symbol": symbol, "window": wname, "window_start": _when(a_s), "window_end": _when(z_s),
                "quarters": n_q, "quarters_kept": kept_q, "examinable_data": ok, "rule": how}
        if not runs:
            rows.append({**base, "run": 0, "start": "", "end": "", "start_s": "", "end_s": "", "first_m1": ""})
        for i, (ra, rz) in enumerate(runs, 1):
            first = ""
            if tt is not None:
                j = int(np.searchsorted(tt, ra, side="left"))
                if j < len(tt) and int(tt[j]) < rz:
                    first = _t(int(tt[j]))
            rows.append({**base, "run": i, "start": _when(ra), "end": _when(rz), "start_s": ra, "end_s": rz,
                         "first_m1": first})
    cols = ["symbol", "window", "run", "start", "end", "start_s", "end_s", "first_m1", "window_start", "window_end",
            "quarters", "quarters_kept", "examinable_data", "rule"]
    return pd.DataFrame(rows, columns=cols)


# ───────────────────────────── bars (3.5 Part 1; readings 5, 6) ─────────────────────────────

def closed_bars(bars, at_s) -> int:
    """The complete bars of a timeframe whose close is at or before ``at_s``, counted from the data start: the index
    of the first bar that closes after it (3.5 Part 1's input)."""
    tc = np.asarray(bars.tc, np.int64)[np.asarray(bars.complete, bool)]
    return int(np.searchsorted(tc, S.s_of(at_s), side="right"))


def first_bar_at(bars, when_s) -> int:
    """The index of the first bar that opens at or after ``when_s`` (3.5 Part 2's run B; len(bars) if none)."""
    return int(np.searchsorted(np.asarray(bars.t, np.int64), S.s_of(when_s), side="left"))


def segments(bars, runs: Sequence[Tuple[int, int]]) -> List[Tuple[int, int]]:
    """Reading 6: per run [a, z), the bars (k0, k1) compared there: from the one in force at a (the last closed at or
    before it) to the last that closes before z."""
    tc = np.asarray(bars.tc, np.int64)
    out = []
    for a, z in runs:
        k0 = max(int(np.searchsorted(tc, int(a), side="right")) - 1, 0)
        k1 = int(np.searchsorted(tc, int(z), side="left")) - 1
        out.append((k0, k1))
    return out


def bar_counts(ctx, runs: pd.DataFrame) -> pd.DataFrame:
    """3.5 Part 1's inputs (2.4): per window and run of ``runs`` (``runs_table``), the closed 1H, 4H and 1D bars from
    the data start to the window's start and to each run's start."""
    rows = []
    sym = str(ctx.symbol)
    r = runs[runs["symbol"].astype(str) == sym]
    for wname, g in r.groupby("window", sort=False):
        a_s = S.s_of(str(g["window_start"].iloc[0]))
        points = [("window start", a_s)]
        for _, row in g.iterrows():
            s = _int_or_none(row["start_s"])
            if s is not None and s != a_s:
                points.append((f"run {int(row['run'])} start", s))
        for what, s in points:
            rows.append({"symbol": sym, "window": wname, "at": what, "time": _when(s), "time_s": s,
                         **{tf: closed_bars(ctx.bars(tf), s) for tf in TFS}})
    return pd.DataFrame(rows, columns=["symbol", "window", "at", "time", "time_s"] + list(TFS))


# ───────────────────────────── zero volume (3.5 Part 3; 2.4; reading 9) ─────────────────────────────

def volume_of(ctx, tf: str, source: str) -> np.ndarray:
    """The volume a read uses (2.3): "auto" (gold and the other markets tick volume, BTC Binance BTCUSDT, through
    ``tradeiq3_filters.volume``, which takes BTC's klines only from the shim's ``Context3``) or "tick" (the bars' tick
    volume)."""
    if source in ("", "auto"):
        return np.asarray(F3.volume(ctx, tf), np.float64)
    if source == "tick":
        return np.array(ctx.volume(tf, "tick"), dtype=np.float64)
    raise ValueError(f"volume source {source!r}: 'auto' or 'tick' (PREREG 2.3)")


def zero_runs(v) -> List[Tuple[int, int]]:
    """The maximal runs of consecutive bars with volume exactly 0, as (first, last) bar indices."""
    z = np.asarray(v, np.float64) == 0.0
    if not z.any():
        return []
    d = np.diff(np.concatenate([[0], z.astype(np.int8), [0]]))
    return [(int(a), int(b) - 1) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))]


def day_first(bars) -> np.ndarray:
    """Per bar, whether it is its day's first bar (6.4: its UTC day, of its open time, differs from the previous
    bar's; bar 0 opens the first day)."""
    day = np.asarray(bars.t, np.int64) // DAY
    return np.concatenate([[True], day[1:] != day[:-1]]) if len(day) else np.zeros(0, bool)


def _volume_sources(symbol: str) -> Tuple[Tuple[str, str], ...]:
    """(name, source) of the volumes a symbol's rows read (2.3): BTC Binance BTCUSDT and Exness tick; the others
    tick volume."""
    if symbol == BTC:
        return (("Binance BTCUSDT", "auto"), ("Exness tick", "tick"))
    return (("Exness tick", "auto"),)


def zero_volume_table(ctx, min_len: int = ZERO_LIST) -> pd.DataFrame:
    """2.4: every run of ``min_len`` (10) or more zero-volume bars, per timeframe and volume source, with its dates
    (its first bar's open and its last bar's close) and whether it holds a day's first bar."""
    sym = str(ctx.symbol)
    rows = []
    for tf in TFS:
        b = ctx.bars(tf)
        first = day_first(b)
        for name, src in _volume_sources(sym):
            for r0, r1 in zero_runs(volume_of(ctx, tf, src)):
                if r1 - r0 + 1 >= min_len:
                    rows.append({"symbol": sym, "tf": tf, "source": name, "start": _t(b.t[r0]), "end": _t(b.tc[r1]),
                                 "start_s": int(b.t[r0]), "end_s": int(b.tc[r1]), "bars": r1 - r0 + 1,
                                 "day_first": bool(first[r0:r1 + 1].any())})
    return pd.DataFrame(rows, columns=["symbol", "tf", "source", "start", "end", "start_s", "end_s", "bars",
                                       "day_first"])


def kline_gaps(ctx) -> pd.DataFrame:
    """BTC (2.3): the runs of consecutive Exness 1H bars without a Binance kline (volume 0, an outage), with their
    dates, their hours and whether they hold a 00:00 UTC hour. Counts and dates only."""
    if str(ctx.symbol) != BTC:
        return pd.DataFrame(columns=["symbol", "start", "end", "start_s", "end_s", "hours", "midnight"])
    b = ctx.bars("1H")
    miss = np.asarray(ctx.volume_missing("1H")) > 0
    rows = []
    for r0, r1 in zero_runs(np.where(miss, 0.0, 1.0)):
        rows.append({"symbol": BTC, "start": _t(b.t[r0]), "end": _t(b.tc[r1]), "start_s": int(b.t[r0]),
                     "end_s": int(b.tc[r1]), "hours": r1 - r0 + 1,
                     "midnight": bool((np.asarray(b.t[r0:r1 + 1], np.int64) % DAY == 0).any())})
    return pd.DataFrame(rows, columns=["symbol", "start", "end", "start_s", "end_s", "hours", "midnight"])


def counted_runs(spec, tf: str, v, bars) -> List[Tuple[int, int]]:
    """3.5 Part 3: the zero-volume runs a series counts on ``tf``: at least ``spec.zero_run`` bars long (its
    shortest volume window), or, on a timeframe of ``spec.day_first`` (PS's daily VWAP on 1H and 4H), of any length
    when the run holds a day's first bar."""
    runs = zero_runs(v)
    if not runs:
        return []
    first = day_first(bars) if tf in spec.day_first else None
    out = []
    for r0, r1 in runs:
        if spec.zero_run and r1 - r0 + 1 >= spec.zero_run:
            out.append((r0, r1))
        elif first is not None and bool(first[r0:r1 + 1].any()):
            out.append((r0, r1))
    return out


# ───────────────────────────── part 1's other checks (2.3, 2.4, 3.7) ─────────────────────────────

def flagged_table(mk, spans: Mapping[str, Tuple[int, int]]) -> pd.DataFrame:
    """3.7's flagged M1 bars (``tradeiq3_market.flagged_bars``: bid high or low 3% / 6% / 10% or more from the
    previous M1 close), kept as stored: their times and the windows of ``spans`` that hold them. No price."""
    fb = S.flagged_bars(mk)
    rows = []
    for ts in fb["time"]:
        s = int(pd.Timestamp(ts).value // 1_000_000_000)
        inside = [w for w, (a, z) in spans.items() if a <= s < z]
        rows.append({"symbol": mk.symbol, "time": _t(s), "time_s": s, "windows": " ".join(inside)})
    return pd.DataFrame(rows, columns=["symbol", "time", "time_s", "windows"])


def binance_table(mk) -> pd.DataFrame:
    """2.3's check of BTC's klines (``tradeiq3_market.binance_check3`` on the market ``load3`` built), as counts and
    pass or fail against its thresholds (reading 11): no correlation is printed."""
    d = S.binance_check3(mk)
    by_year = d.get("corr_close_by_year", {}) or {}
    items = [
        ("span (the Exness 1H bars)", d["span"]), ("klines' last day (2.3)", d["last_day"]),
        ("Binance hours", _n(d["binance_hours"])), ("Exness 1H bars", _n(d["exness_1h_bars"])),
        ("Exness 1H bars matched by a kline of the same open time", _n(d["matched"])),
        ("Exness 1H bars without a kline (volume 0)", _n(d["exness_bars_without_kline"])),
        ("gaps in the Binance series", _n(d["binance_gaps"])),
        ("hours missing in those gaps", _n(d["binance_gap_hours"])),
        ("the largest gap", f"{int(d['largest_gap_hours'])} h"),
        ("klines off the whole hour (floored to it)", _n(d["klines_off_the_hour"])),
        ("Exness hours at or after 2026-11-13 without a kline", _n(d["hours_after_cut_without_kline"])),
        ("open times increasing", _pf(d["times_increasing"])),
        ("correlation of 1H closes above 0.999", _pf(float(d["corr_close"]) > 0.999)),
        ("lag 0 the best for 1H log returns (of -2 .. +2 h)", _pf(int(d["best_lag_h"]) == 0)),
    ]
    items += [(f"correlation of 1H closes above 0.999 in {y}", _pf(float(c) > 0.999))
              for y, c in sorted(by_year.items())]
    items.append(("the check (2.3)", _pf(d["passes"])))
    return pd.DataFrame({"symbol": mk.symbol, "item": [a for a, _ in items], "result": [b for _, b in items]})


def spread_table(mk, spans: Mapping[str, Tuple[int, int]]) -> pd.DataFrame:
    """2.4's cost diagnostic of the bars: the median spread as a share of 2 x ATR(14) on 4H, on ``d``, ``v`` and
    ``dv`` only (3.4; the shim refuses any other window before both freezes). The one value DATA.md prints."""
    rows = []
    for w in RANKED:
        if w in spans:
            a, z = spans[w]
            r = S.spread_diagnostic3(mk, a, z, "4H")
            rows.append({"symbol": mk.symbol, "window": w, "tf": "4H", "bars": int(r["bars"]),
                         "median_spread_share": float(r["median_spread_share"])})
    return pd.DataFrame(rows, columns=["symbol", "window", "tf", "bars", "median_spread_share"])


def pinned_end(last_tick) -> str:
    """A data end pinned from a store's last tick (2.1): the end of that tick's minute (exclusive), UTC."""
    if last_tick is None or str(last_tick).strip() in ("", "nan", "NaT", "None"):
        return ""
    ts = pd.Timestamp(str(last_tick))
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
    s = int(ts.value // 1_000_000_000)
    return _t(s - s % MINUTE + MINUTE)


def spans_table(spans: pd.DataFrame, m1: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """2.4's spans: the shim's ``spans3`` (the store's months and, but for a transfer market before both freezes, its
    first and last tick from the metadata) with the M1 bars counted to the load end of part 1 (``m1``: symbol,
    m1_bars, first_m1, last_m1, load_end) and each data end pinned from the last tick (``pinned_end``)."""
    d = spans.copy()
    d["pinned_end"] = [pinned_end(x) for x in d.get("last_tick", pd.Series([""] * len(d)))]
    d["shim_data_end"] = [str(S.DATA_END.get(s, "")) for s in d["symbol"]]
    for col in ("m1_bars", "first_m1", "last_m1", "load_end"):
        d[col] = ""
    if m1 is not None and len(m1):
        mm = m1.set_index(m1["symbol"].astype(str))
        for i, s in enumerate(d["symbol"].astype(str)):
            if s in mm.index:
                for col in ("m1_bars", "first_m1", "last_m1", "load_end"):
                    d.loc[d.index[i], col] = str(mm.loc[s, col])
    return d


# ───────────────────────────── the warm-up rule per series (3.5; readings 5-10) ─────────────────────────────

def _decay_bars(alpha: float) -> int:
    return int(math.ceil(math.log(WEIGHT) / math.log(1.0 - alpha)))


def ema_bars(n: int) -> int:
    """3.5 Part 1: the bars an EMA(n)'s starting value needs to fall below 1% of its weight, ceil(ln 0.01 / ln(1 -
    alpha)) with alpha = 2 / (n + 1) (EMA(200): 461, EMA(50): 116, EMA(10): 23, EMA(5): 12)."""
    return _decay_bars(2.0 / (int(n) + 1.0))


def wilder_bars(n: int) -> int:
    """The same for a Wilder average, alpha = 1 / n (ATR(14), RSI(14), ADX(14): 63; ATR(10): 44)."""
    return _decay_bars(1.0 / int(n))


def _first_true(mask) -> int:
    """The first True bar; len(mask) when there is none (the series never has a value: it can sit no window)."""
    m = np.asarray(mask, bool)
    return int(np.argmax(m)) if m.any() else int(len(m))


def _line_valid(ctx, read, out: Optional[Mapping[str, np.ndarray]]) -> Optional[np.ndarray]:
    """Reading 7: per bar, whether the line behind a series exists, for the series whose line is a library call (the
    computations the registry's own series use) or an output of its computation (AlphaTrend's line ``at`` of AT and
    of AT-ALT, whose labels the AT rule module derives from AT's port); None for the others."""
    tf, key = read.tf, read.key
    b = ctx.bars(tf)
    if key in ("AT", "AT-ALT") and out is not None and "at" in out:
        return np.isfinite(np.asarray(out["at"], np.float64))
    if key == "EMA(200)":
        return np.isfinite(F3.ema_line(ctx, tf, 200))
    if key == "EMA(50) of 1D":
        return np.isfinite(F3.ema_line(ctx, tf, 50))
    if key == "the slope of that EMA(50)":
        e = np.asarray(F3.ema_line(ctx, tf, 50), np.float64)
        return np.isfinite(e) & np.isfinite(I.hist(e, 1))
    if key == "SMA(200)":
        return np.isfinite(I.sma(np.asarray(b.c, np.float64), 200))
    if key == "HMA(200)":
        return np.isfinite(F3.hma_line(ctx, tf))
    if key == "ADX(14, 14)":
        return np.isfinite(F3.adx_line(ctx, tf))
    if key == "RSI(14)":
        return np.isfinite(F3.rsi_line(ctx, tf))
    if key == "SMA(20) of volume":
        return np.isfinite(I.sma(volume_of(ctx, tf, read.volume or "auto"), 20))
    if key == "study 2's ribbon":
        from . import tradeiq2_ind_ribbon as RB
        r = RB.ribbon(b.o, b.h, b.l, b.c)
        return np.isfinite(r["alma"]) & np.isfinite(r["dev"]) & np.isfinite(r["atr"])
    return None


def first_valid(ctx, read, out: Optional[Mapping[str, np.ndarray]]) -> Optional[int]:
    """F on the real bars (reading 7): the first True of an output ``valid`` (``F_FLAG``) or ``ready``, else (ST,
    ST-PINE, PPST and its tie series, PMAX: ``DIRECTION_KEYS``) the first nonzero ``direction``, else the first bar
    at which the series' line exists (``_LINE_VALID``); the number of bars when it never has a value; None when the
    series gives none of these (the table's W then applies)."""
    if out is not None:
        for k in (F_FLAG, "ready"):
            if k in out:
                return _first_true(out[k])
        if "direction" in out and read.key in DIRECTION_KEYS:
            return _first_true(np.asarray(out["direction"]) != 0)
    v = _line_valid(ctx, read, out)
    return None if v is None else _first_true(v)


# the series whose computation gives ``direction`` 0 where the script's line does not exist: the registry's own
# computes (rules_common's reading 14), ST-PINE's (``tradeiq3_rules_st._c_pine``: 0 before bar atr_period - 1, the
# port's first bar with an ATR) and PPST's tie series (``tradeiq3_rules_ppst.direction_of``: 0 where the trailing
# line does not exist); another module's ``direction`` may be a side from bar 0 (VST's), so it is not read
DIRECTION_KEYS = ("ST (10, 3)", "ST-PINE", "PPST", "PPST (PP-TIE-B)", "PPST (PP-TIE-L)", "PPST (PP-TIE-R)", "PMAX")
_LINE_VALID = ("AT", "AT-ALT", "EMA(200)", "EMA(50) of 1D", "the slope of that EMA(50)", "SMA(200)", "HMA(200)",
               "ADX(14, 14)", "RSI(14)", "SMA(20) of volume", "study 2's ribbon")


def warm_bars(w: Optional[int], f: Optional[int]) -> Optional[int]:
    """The W applied (reading 7): the larger of the table's W and F on the real bars; FS's (W None) is F; None when
    neither is known (the series can then sit no window)."""
    if w is None:
        return f
    return w if f is None else max(int(w), int(f))


def _same(a, b) -> np.ndarray:
    """Elementwise equality, floats by their bits (two NaN are equal), as the ports' reconciliation compares."""
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        raise AssertionError(f"shapes {a.shape} and {b.shape}")
    if a.dtype.kind == "f" or b.dtype.kind == "f":
        x, y = np.ascontiguousarray(a, np.float64), np.ascontiguousarray(b, np.float64)
        return (x.view(np.int64) == y.view(np.int64)) | (np.isnan(x) & np.isnan(y))
    return a == b


def _has_values(spec) -> bool:
    return spec.compute is not None or spec.compute_ctx is not None


def _run_b(ctx, read, j: int) -> Tuple[Dict[str, np.ndarray], Optional[np.ndarray]]:
    """Run B from bar ``j`` (3.5 Part 2; reading 5): a series of one timeframe on its bars from bar j
    (``C.series_values(..., start=j)``); a series of several timeframes (FS) on a market whose M1 bars start at bar
    j's open (``C.cut_market(mk, mk.end_s, start=)``), aligned to bars j.. by open time, with the bars that have a
    counterpart."""
    spec = C.get(read.key)
    if spec.compute_ctx is None:
        return C.series_values(ctx, read, start=j), None
    b = ctx.bars(read.tf)
    late = C.cut_market(ctx.mk, ctx.mk.end_s, start=int(b.t[j]))
    lctx = S.Context3(late) if isinstance(late, S.TMarket3) else type(ctx)(late)
    out = C.series_values(lctx, read)
    lt = np.asarray(lctx.bars(read.tf).t, np.int64)
    tt = np.asarray(b.t[j:], np.int64)
    pos = np.searchsorted(lt, tt)
    pc = np.minimum(pos, len(lt) - 1)
    present = (pos < len(lt)) & (lt[pc] == tt)
    aligned = {k: np.asarray(x)[pc] for k, x in out.items()}
    del late, lctx
    return aligned, present


def _agreement(A: Mapping[str, np.ndarray], B: Mapping[str, np.ndarray], j: int,
               present: Optional[np.ndarray] = None) -> np.ndarray:
    """Per bar j.., whether run A and run B agree on every output but F's flag ``valid`` (reading 8: 3.5 Part 2
    compares the values a rule reads); the two runs must give the same outputs, the flag included."""
    if set(A) != set(B):
        raise AssertionError(f"run A gives {sorted(A)}, run B {sorted(B)}")
    n = len(next(iter(A.values())))
    m = np.ones(n - j, bool)
    for k in sorted(set(A) - {F_FLAG}):
        m &= _same(np.asarray(A[k])[j:], np.asarray(B[k]))
    if present is not None:
        m &= np.asarray(present, bool)
    return m


def _merge_bar(mask: Optional[np.ndarray], j: int) -> Optional[int]:
    """The first bar from which A and B agree on every later bar (reading 8; None: they differ on the last)."""
    if mask is None or not len(mask):
        return None
    bad = np.flatnonzero(~mask)
    if not len(bad):
        return j
    return j + int(bad[-1]) + 1 if int(bad[-1]) + 1 < len(mask) else None


def _fits(bars, j: int, runs: Sequence[Tuple[int, int]]) -> bool:
    """3.5 Part 2: whether run B's first bar ``j`` (of the longer offset, 182 days) opens before the window's start,
    its first run's start (reading 5)."""
    return bool(runs) and j < len(bars) and int(bars.t[j]) < int(runs[0][0])


def _passes(mask: Optional[np.ndarray], j: int, segs: Sequence[Tuple[int, int]]) -> bool:
    """A merge check passes on a window when A and B agree on every compared bar of its runs (reading 8: a compared
    bar before run B's first bar fails it; a window with no compared bar fails)."""
    if mask is None:
        return False
    seen = False
    for k0, k1 in segs:
        if k1 < k0:
            continue
        if k0 < j:
            return False
        if not bool(mask[k0 - j:k1 - j + 1].all()):
            return False
        seen = True
    return seen


def window_plan(symbol: str, runs: pd.DataFrame, names: Sequence[str] = ALL_WINDOWS
                ) -> Dict[str, Dict[str, object]]:
    """{window: {"runs": [(start, end)], "data": examinable (data)}} of a symbol from ``runs_table``'s rows, in the
    order ``names`` (the windows the table holds)."""
    r = runs[runs["symbol"].astype(str) == symbol]
    out: Dict[str, Dict[str, object]] = {}
    for w in names:
        g = r[r["window"].astype(str) == w]
        if not len(g):
            continue
        rr = [(int(float(a)), int(float(z))) for a, z in zip(g["start_s"], g["end_s"]) if str(a).strip() not in ("",)]
        out[w] = {"runs": rr, "data": _truthy(g["examinable_data"].iloc[0])}
    return out


def _read_text(read) -> Tuple[str, str, str]:
    return read.key, read.tf, read.volume


def series_checks(ctx, reads: Sequence, plan: Mapping[str, Mapping[str, object]], offsets: Sequence[int] = OFFSETS,
                  log: Optional[Callable[[str], None]] = None) -> Dict[str, pd.DataFrame]:
    """
    PREREG 3.5's three parts for every read (a ``C.Read``) on every window of ``plan`` (``window_plan``), on the
    context's market (its first M1 bar is the data start). Returns the tables ``series`` (per read: F, W, the W
    applied), ``merge`` (per read, check and window: run B's first bar, the merge bar, pass or fail), ``zero_series``
    (per read and counted zero-volume run: its dates and its place on each window) and ``examinable`` (per read and
    window: the closed bars at the first run's start, the formula, the merge checks, zero volume, the result and
    the reason word). Counts, dates, pass or fail and merge bars only. An error inside a read's checks raises
    RuntimeError naming the read and the error's type only (reading 16), with no chained error.
    """
    mk = ctx.mk
    sym = str(ctx.symbol)
    t0 = int(mk.t[0])
    need = [r for r in reads if (C.get(r.key).merge or (C.get(r.key).volume and r.volume))
            and not _has_values(C.get(r.key))]
    if need:
        raise ValueError("part 2 needs the computation of every series with a merge check or a volume rule (3.5); "
                         "none is attached for " + ", ".join(f"{r.key} on {r.tf}" for r in need)
                         + " (its rule module attaches it at import)")
    s_rows, m_rows, z_rows, e_rows = [], [], [], []
    for read in reads:
        err = None
        try:
            s_row, ms, zs, es = _read_checks(ctx, read, plan, offsets, t0, sym)
        except Exception as e:  # noqa: BLE001 - its message could name a bar or a value (PREREG 3.4; 11, item 9)
            err = type(e).__name__
        if err is not None:
            raise RuntimeError(f"{sym} {read.key} {read.tf} {read.volume or '-'}: {err} (message withheld, PREREG "
                               "3.4; 11, item 9)") from None
        s_rows.append(s_row)
        m_rows += ms
        z_rows += zs
        e_rows += es
        if log is not None:
            log(f"{sym} {read.key} {read.tf} {read.volume or '-'}: checked")
    return {
        "series": pd.DataFrame(s_rows, columns=["symbol", "series", "tf", "volume", "F", "F_time", "W", "W_used",
                                                "merge", "exact", "zero_run", "day_first", "bars", "how"]),
        "merge": pd.DataFrame(m_rows, columns=["symbol", "series", "tf", "volume", "check", "b_start", "merge_bar",
                                               "window", "applies", "passed"]),
        "zero_series": pd.DataFrame(z_rows, columns=["symbol", "series", "tf", "volume", "run_start", "run_end",
                                                     "bars", "b_start", "merge_bar"]),
        "examinable": pd.DataFrame(e_rows, columns=["symbol", "window", "series", "tf", "volume", "window_data",
                                                    "bars_at_start", "W_used", "formula", "merge", "zero_volume",
                                                    "zero_merge", "examinable", "reason", "detail"]),
    }


def _read_checks(ctx, read, plan: Mapping[str, Mapping[str, object]], offsets: Sequence[int], t0: int, sym: str
                 ) -> Tuple[Dict[str, object], List[Dict[str, object]], List[Dict[str, object]],
                            List[Dict[str, object]]]:
    """``series_checks``' three parts for one read: its row of the ``series`` table and its rows of ``merge``,
    ``zero_series`` and ``examinable``."""
    m_rows: List[Dict[str, object]] = []
    z_rows: List[Dict[str, object]] = []
    e_rows: List[Dict[str, object]] = []
    spec = C.get(read.key)
    b = ctx.bars(read.tf)
    n = len(b)
    A = C.series_values(ctx, read) if _has_values(spec) else None
    F = first_valid(ctx, read, A)
    W = spec.w[read.tf]
    Wu = warm_bars(W, F)
    s_row = {"symbol": sym, "series": read.key, "tf": read.tf, "volume": read.volume,
             "F": "" if F is None else F, "F_time": "" if F is None or F >= n else _t(b.t[F]),
             "W": "" if W is None else W, "W_used": "" if Wu is None else Wu, "merge": bool(spec.merge),
             "exact": " ".join(spec.exact), "zero_run": int(spec.zero_run),
             "day_first": " ".join(spec.day_first), "bars": n, "how": spec.how}
    # 3.5 Part 2: the shortest offset (7 days) runs on every window, a longer one (182 days) where it fits
    checks: Dict[str, Tuple[int, Optional[np.ndarray], Optional[int]]] = {}
    conditional: Dict[str, bool] = {}
    if spec.merge and A is not None:
        for off in offsets:
            name = f"{int(off)} days"
            conditional[name] = int(off) != min(int(x) for x in offsets)
            j = first_bar_at(b, t0 + int(off) * DAY)
            if j >= n:
                checks[name] = (j, None, None)
                continue
            Bv, present = _run_b(ctx, read, j)
            mask = _agreement(A, Bv, j, present)
            checks[name] = (j, mask, _merge_bar(mask, j))
    zr: List[Tuple[int, int]] = []
    zchecks: Dict[Tuple[int, int], Tuple[int, Optional[np.ndarray], Optional[int]]] = {}
    if spec.volume and read.volume:
        zr = counted_runs(spec, read.tf, volume_of(ctx, read.tf, read.volume), b)
        for r0, r1 in zr:
            j = r1 + 1
            if A is None or j >= n:
                zchecks[(r0, r1)] = (j, None, None)
                continue
            Bv, present = _run_b(ctx, read, j)
            mask = _agreement(A, Bv, j, present)
            zchecks[(r0, r1)] = (j, mask, _merge_bar(mask, j))
    for name, (j, mask, mb) in checks.items():
        for w, wp in plan.items():
            runs = list(wp["runs"])
            fits = bool(runs) and (not conditional[name] or _fits(b, j, runs))
            m_rows.append({"symbol": sym, "series": read.key, "tf": read.tf, "volume": read.volume,
                           "check": name, "b_start": _t(b.t[j]) if j < n else "",
                           "merge_bar": _t(b.t[mb]) if mb is not None else "none", "window": w,
                           "applies": fits, "passed": bool(fits and _passes(mask, j, segments(b, runs)))})
    for (r0, r1), (j, mask, mb) in zchecks.items():
        z_rows.append({"symbol": sym, "series": read.key, "tf": read.tf, "volume": read.volume,
                       "run_start": _t(b.t[r0]), "run_end": _t(b.tc[r1]), "bars": r1 - r0 + 1,
                       "b_start": _t(b.t[j]) if j < n else "",
                       "merge_bar": _t(b.t[mb]) if mb is not None else "none"})
    for w, wp in plan.items():
        runs = list(wp["runs"])
        rec = {"symbol": sym, "window": w, "series": read.key, "tf": read.tf, "volume": read.volume,
               "window_data": bool(wp["data"])}
        if not runs:
            e_rows.append({**rec, "bars_at_start": "", "W_used": "" if Wu is None else Wu, "formula": False,
                           "merge": "", "zero_volume": "", "zero_merge": "", "examinable": False,
                           "reason": "data", "detail": "the data rule keeps no quarter of the window"})
            continue
        at = closed_bars(b, runs[0][0])
        segs = segments(b, runs)
        formula = Wu is not None and at >= Wu
        why: List[str] = []
        if not formula:
            why.append("W not known" if Wu is None else f"{_n(at)} closed bars, W {_n(Wu)}")
        mres: List[bool] = []
        for name, (j, mask, _) in checks.items():
            if conditional[name] and not _fits(b, j, runs):
                continue
            ok = _passes(mask, j, segs)
            mres.append(ok)
            if not ok:
                why.append(f"the merge check from the data start plus {name} fails")
        zone, zres, inside = "", [], []
        if spec.volume and read.volume:
            span0 = max(at - (Wu or 0), 0)
            span1 = segs[-1][1]
            inside = [r for r in zr if r[1] >= span0 and r[0] <= span1]
            before = [r for r in zr if r[1] < span0]
            zone = "inside the span" if inside else ("before the span" if before else "none")
            if inside:
                why.append("a zero-volume run inside the span (" + "; ".join(
                    f"{_t(b.t[r0])} to {_t(b.tc[r1])}" for r0, r1 in inside) + ")")
            for r in before:
                j, mask, _ = zchecks[r]
                ok = _passes(mask, j, segs)
                zres.append(ok)
                if not ok:
                    why.append(f"the merge check after the zero-volume run from {_t(b.t[r[0]])} fails")
        ok = bool(formula and all(mres) and all(zres) and not inside)
        reason = "data" if inside else ("" if ok else "warm-up")
        e_rows.append({**rec, "bars_at_start": at, "W_used": "" if Wu is None else Wu, "formula": bool(formula),
                       "merge": _pf(all(mres)) if mres else "", "zero_volume": zone,
                       "zero_merge": _pf(all(zres)) if zres else "", "examinable": ok, "reason": reason,
                       "detail": "; ".join(why)})
    return s_row, m_rows, z_rows, e_rows


# ───────────────────────────── rows: examinability, status and 6.12's counts (3.5, 7.2, 7.6) ─────────────────────

def grid_variants(symbol: str, modules: Sequence[str] = C.MODULES) -> List:
    """Every row of the grid of ``symbol`` (the rule modules' ``variants``, 6.1-6.11), each module's checked against
    6.12 (``C.check_counts``). Raises when a rule module does not exist yet: part 2 reads them all (2.4). Raises
    ValueError for a market outside the grid (``LOADED``): a transfer market has no row of it (reading 12)."""
    if symbol not in LOADED:
        if symbol in TRANSFER_SYMBOLS:
            raise ValueError(f"{symbol}: a transfer market has no row of the grid; its rows are the frozen champions "
                             "and their matched rows moved there by C.transfer_variant (PREREG 7.10), checked at the "
                             "transfer stage with their own variants (reading 12)")
        raise ValueError(f"{symbol}: not a market of the grid ({', '.join(LOADED)}; PREREG 6, 6.11)")
    out = []
    for key in modules:
        name = f"{__package__}.tradeiq3_rules_{key}"
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError as e:
            if e.name == name:
                raise ModuleNotFoundError(f"{name} does not exist yet: DATA.md part 2 reads every rule module's rows "
                                          "(PREREG 2.4, 9.2 step 6)") from e
            raise
        vs = list(mod.variants(symbol))
        C.check_counts(key, symbol, vs)
        out.extend(vs)
    return out


def reads_needed(variants: Sequence) -> List:
    """Every series the rows read and every series their matched Supertrend rows read (3.5, 7.6), once each, in the
    registry's order, then timeframe and volume source."""
    seen = {}
    for v in variants:
        rr = list(C.reads_of(v))
        if v.id != C.matched_id(v):
            rr += list(C.reads_of(C.matched_variant(v)))
        for r in rr:
            seen.setdefault(r, None)
    order = {s.key: i for i, s in enumerate(C.all_series())}
    return sorted(seen, key=lambda r: (order.get(r.key, len(order)), TFS.index(r.tf), r.volume))


def _ex_index(ex: pd.DataFrame) -> Dict[Tuple[str, str, str, str, str], Tuple[bool, str]]:
    out = {}
    for row in ex.itertuples(index=False):
        vol = "" if str(row.volume) in ("nan", "None") else str(row.volume)
        out[(str(row.symbol), str(row.window), str(row.series), str(row.tf), vol)] = (_truthy(row.examinable),
                                                                                     str(row.reason))
    return out


def row_examinability(variants: Sequence, ex: pd.DataFrame, runs: pd.DataFrame,
                      names: Sequence[str] = ALL_WINDOWS) -> pd.DataFrame:
    """
    3.5 and 7.6: every row's examinability on every window its symbol's tables hold. A row is examinable on a window
    only if the data rule keeps the window (``runs``), every series it reads is examinable there (``ex``, the series
    table) and so is every series its matched Supertrend row reads. The word (reading 10): "not examinable (data)",
    "not examinable (warm-up)" or "not examinable (matched row's warm-up)". ``window_data_fail``: True where the
    window itself is not examinable (data) (3.7: fewer than half of its quarters kept), which ``row_status`` waives
    on a required window (reading 15); a series-level "data" leaves it False.
    """
    idx = _ex_index(ex)
    data = {}
    order: Dict[str, List[str]] = {}
    for row in runs.itertuples(index=False):
        key = (str(row.symbol), str(row.window))
        if key not in data:
            data[key] = _truthy(row.examinable_data)
            order.setdefault(key[0], []).append(key[1])

    def failing(vid: str, sym: str, w: str, reads) -> List[Tuple[object, str]]:
        bad = []
        for r in reads:
            k = (sym, w, r.key, r.tf, r.volume)
            if k not in idx:
                raise KeyError(f"{vid}: {r.key} on {r.tf} ({r.volume or 'no volume'}) has no row for {w} in the "
                               "series table (run part 2 for this symbol)")
            if not idx[k][0]:
                bad.append((r, idx[k][1] or "warm-up"))
        return bad

    rows = []
    for v in variants:
        sym = v.symbol
        own = list(C.reads_of(v))
        mid = C.matched_id(v)
        mreads = [] if v.id == mid else list(C.reads_of(C.matched_variant(v)))
        p = v.params
        base = {"symbol": sym, "vid": v.id, "module": p.get("module", ""), "family": v.family, "script": v.script,
                "status": p.get("status", ""), "matched_id": mid}
        for w in [x for x in names if x in order.get(sym, [])]:
            wfail = not data[(sym, w)]
            if wfail:
                ok, reason, detail = False, "data", "the data rule keeps fewer than half of the window's quarters"
            else:
                bad = failing(v.id, sym, w, own)
                mbad = failing(v.id, sym, w, mreads) if not bad else []
                if any(why == "data" for _, why in bad):
                    ok, reason = False, "data"
                elif bad:
                    ok, reason = False, "warm-up"
                elif mbad:
                    ok, reason = False, "matched row's warm-up"
                else:
                    ok, reason = True, ""
                detail = "; ".join(f"{r.key} on {r.tf}: {why}" for r, why in bad) + (
                    ("; " if bad and mbad else "") + "; ".join(f"the matched row's {r.key} on {r.tf}: {why}"
                                                               for r, why in mbad))
            rows.append({**base, "window": w, "examinable": ok, "reason": reason,
                         "word": "" if ok else f"not examinable ({reason})", "detail": detail,
                         "window_data_fail": wfail})
    return pd.DataFrame(rows, columns=["symbol", "vid", "module", "family", "script", "status", "matched_id",
                                       "window", "examinable", "reason", "word", "detail", "window_data_fail"])


def row_status(rows: pd.DataFrame, required: Mapping[str, Sequence[str]] = REQUIRED) -> pd.DataFrame:
    """
    7.2 per row: "selectable" (eligible and examinable on every window its symbol must pass: gold ``e1`` and ``e2``,
    BTC ``e1``), "not examinable" (eligible but not examinable on one of them), "VST information" (with whether it is
    examinable on every required window), "not eligible" (sensitivities, controls marked so, VS-P, C7) or
    "claim-market information". A required window the data rule leaves not examinable (data) (``window_data_fail``;
    absent or blank: False) is waived for every row of the symbol (reading 15): ``required_waived`` lists it, and
    ``examinable_required`` (a bool on gold and BTC, even when every required window is waived; '' on a claim
    market) reads the remaining ones. ``not_ranked``: a row not examinable (data) on ``d``, ``v`` or ``dv`` (3.5 Part
    3: such rows are not ranked, and that is logged before ``run``).
    """
    out = []
    has_wf = "window_data_fail" in rows.columns
    for vid, g in rows.groupby("vid", sort=False):
        first = g.iloc[0]
        sym, status = str(first["symbol"]), str(first["status"])
        by_w = {str(w): (_truthy(e), str(r)) for w, e, r in zip(g["window"], g["examinable"], g["reason"])}
        wf = {str(w): _truthy(x) for w, x in zip(g["window"], g["window_data_fail"])} if has_wf else {}
        need = tuple(required.get(sym, ()))
        missing = [w for w in need if w not in by_w]
        if missing:
            raise KeyError(f"{vid}: no examinability on {', '.join(missing)}, which its symbol must pass (7.2)")
        waived = [w for w in need if wf.get(w, False)]
        fails = [w for w in need if w not in waived and not by_w[w][0]]
        ex_req = not fails
        if status == "eligible":
            word = "selectable" if ex_req else "not examinable"
        elif status in ("VST information", "claim-market information"):
            word = status
        else:
            word = "not eligible"
        unranked = [w for w in RANKED if w in by_w and not by_w[w][0] and by_w[w][1] == "data"]
        out.append({"symbol": sym, "vid": vid, "module": first["module"], "family": first["family"],
                    "script": first["script"], "status": status, "status_7_2": word,
                    "examinable_required": ex_req if need else "",
                    "not_examinable_on": " ".join(f"{w} ({by_w[w][1]})" for w in fails),
                    "required_waived": " ".join(waived),
                    "not_ranked": bool(unranked), "not_ranked_on": " ".join(unranked)})
    return pd.DataFrame(out, columns=["symbol", "vid", "module", "family", "script", "status", "status_7_2",
                                      "examinable_required", "not_examinable_on", "required_waived", "not_ranked",
                                      "not_ranked_on"])


def counts_6_12(status: pd.DataFrame) -> pd.DataFrame:
    """6.12's counts per family as the rule decides them (gold and BTC), beside the plan's table (``PLAN_6_12``), and
    the difference of each; a difference is logged in DEVIATIONS.md before ``grid`` (2.4 part 2)."""
    cols = ("gold_rows", "gold_selectable", "gold_not_examinable", "btc_rows", "btc_selectable", "btc_not_examinable",
            "vst_info_rows", "vst_info_examinable_gold", "vst_info_examinable_btc", "not_eligible_gold",
            "not_eligible_btc")
    rows = []
    st = status.copy()
    for fam in C.FAMILIES:
        g = st[st["family"].astype(str) == fam]
        rec: Dict[str, object] = {"family": fam}
        got = []
        for sym in SYMBOLS:
            h = g[g["symbol"].astype(str) == sym]
            got += [len(h), int((h["status_7_2"] == "selectable").sum()),
                    int((h["status_7_2"] == "not examinable").sum())]
        vg = g[g["status"].astype(str) == "VST information"]
        vg_g, vg_b = vg[vg["symbol"] == GOLD], vg[vg["symbol"] == BTC]
        got += [len(vg_g) if len(vg_g) == len(vg_b) else f"{len(vg_g)} / {len(vg_b)}",
                int(vg_g["examinable_required"].map(_truthy).sum()),
                int(vg_b["examinable_required"].map(_truthy).sum())]
        for sym in SYMBOLS:
            h = g[g["symbol"].astype(str) == sym]
            got.append(int(h["status"].isin(["sensitivity", "not eligible"]).sum()))
        plan = PLAN_6_12[fam]
        for c, x, p in zip(cols, got, plan):
            rec[c] = x
            rec[c + "_plan"] = "—" if p is None else p
            rec[c + "_differs"] = (p is not None and str(x) != str(p)) or (p is None and str(x) not in ("0", "—"))
        rows.append(rec)
    out = pd.DataFrame(rows)
    claims = int(st["symbol"].astype(str).isin(CLAIM_SYMBOLS).sum())
    tot: Dict[str, object] = {"family": "Total"}
    for c, p in zip(cols, PLAN_TOTALS):
        vals = [x for x in out[c] if isinstance(x, (int, np.integer))]
        tot[c] = int(sum(vals))
        tot[c + "_plan"] = p
        tot[c + "_differs"] = str(tot[c]) != str(p)
    out = pd.concat([out, pd.DataFrame([tot])], ignore_index=True)
    out.attrs["claim_rows"] = claims
    return out


# ───────────────────────────── files: CSVs and DATA.md's blocks ─────────────────────────────

def _path(name: str, out=None) -> Path:
    return _out(out) / FILES[name]


def read_table(name: str, out=None, missing_ok: bool = False) -> pd.DataFrame:
    """One of the CSV files (``FILES``), every column a string (empty where blank)."""
    p = _path(name, out)
    if not p.exists():
        if missing_ok:
            return pd.DataFrame()
        raise FileNotFoundError(f"{p}: run `python3 -B -m backtesting.research.tradeiq3_data "
                                f"{'part1' if name in _PART1 else 'part2'}` first (PREREG 2.4)")
    return pd.read_csv(p, dtype=str, keep_default_na=False)


_PART1 = ("spans", "quarters", "runs", "holes", "flagged", "bars", "zero", "kline_gaps", "binance", "spread")


def _upsert(name: str, df: pd.DataFrame, symbols: Sequence[str], out=None) -> pd.DataFrame:
    """Write ``df`` into the CSV ``name``, replacing the rows of ``symbols`` and keeping the others' (in the order
    of ``S.ALL_SYMBOLS``)."""
    p = _path(name, out)
    p.parent.mkdir(parents=True, exist_ok=True)
    old = read_table(name, out, missing_ok=True)
    new = df.astype(object).where(pd.notna(df), "").astype(str) if len(df) else df.astype(str)
    if len(old) and "symbol" in old:
        old = old[~old["symbol"].isin(list(symbols))]
        both = pd.concat([old, new], ignore_index=True) if len(new) else old
    else:
        both = new
    if len(both) and "symbol" in both:
        rank = {s: i for i, s in enumerate(S.ALL_SYMBOLS)}
        both = both.assign(_k=both["symbol"].map(lambda s: rank.get(s, len(rank)))).sort_values(
            "_k", kind="stable").drop(columns="_k")
    cols = list(df.columns) if len(df.columns) else list(both.columns)
    both = both.reindex(columns=cols + [c for c in both.columns if c not in cols])
    both.to_csv(p, index=False)
    return both


_MARK = "tradeiq3_data"
_TEMPLATE = """# The data of study 4 (PREREG 2.4)

Spans, counts and checks only, written before any result (PREREG 2.4). No rule is run for this file. Before both
freezes it prints counts, dates, pass or fail and merge bars, never a value (PREREG 3.4; 11, items 9 and 10), with
the one exception the plan names: the spread diagnostic of `d`, `v` and `dv` (2.4). The tables between the
`tradeiq3_data:` markers are written by `backtesting/research/tradeiq3_data.py` and are not edited by hand; the rest
of the file is kept as it is.

    python3 -B -m backtesting.research.tradeiq3_data part1         # part 1 (9.2 step 3)
    python3 -B -m backtesting.research.tradeiq3_data part2         # part 2 (9.2 step 6), after the ports and rules
    python3 -B -m backtesting.research.tradeiq3_data examinable    # the rows' examinability again, from the CSVs

`part1` and `part2` load market data, one symbol at a time, through the agents' memory lock (PREREG 3.6). The CSV
files beside this one (`data_*.csv`) hold the same tables in full; the selection reads them.

## Part 1: spans, the data rule and the checks (PREREG 2.4, part 1)

<!-- tradeiq3_data:part1 -->
(not run yet)
<!-- /tradeiq3_data:part1 -->

### The store's span per symbol

<!-- tradeiq3_data:spans -->
(not run yet)
<!-- /tradeiq3_data:spans -->

### USDJPYm's span and contract

<!-- tradeiq3_data:usdjpy -->
(not run yet)
<!-- /tradeiq3_data:usdjpy -->

### The calendar of the holes (3.7)

<!-- tradeiq3_data:calendar -->
(not run yet)
<!-- /tradeiq3_data:calendar -->

### The data rule per quarter of every exam window (3.7)

A quarter is deficient when it holds fewer than half of its expected M1 bars (the mean of the same calendar quarter
of 2019 and 2020, pro-rated by calendar days for a part quarter) or a hole longer than 24 hours. A hole is counted by
its part inside the quarter; its length is its time outside the scheduled closures.

<!-- tradeiq3_data:quarters -->
(not run yet)
<!-- /tradeiq3_data:quarters -->

### The runs each window keeps (3.7)

Each maximal stretch of kept quarters is one continuous run that starts flat. A window is not examinable (data) when
fewer than half of its quarters are kept. The windows outside the data rule are one run each (3.1).

<!-- tradeiq3_data:runs -->
(not run yet)
<!-- /tradeiq3_data:runs -->

### Holes longer than an hour (3.7)

<!-- tradeiq3_data:holes -->
(not run yet)
<!-- /tradeiq3_data:holes -->

### Closed bars at each window's start and each run's start (3.5, Part 1)

<!-- tradeiq3_data:bars -->
(not run yet)
<!-- /tradeiq3_data:bars -->

### Zero-volume runs of 10 or more bars (3.5, Part 3)

<!-- tradeiq3_data:zero -->
(not run yet)
<!-- /tradeiq3_data:zero -->

### Flagged bars (3.7)

Bars whose bid high or low lies 3% or more from the previous M1 close on the FX pairs, 6% or more on gold, silver and
the indices, 10% or more on BTC. They are kept as stored.

<!-- tradeiq3_data:flagged -->
(not run yet)
<!-- /tradeiq3_data:flagged -->

### The Binance 1h kline check (2.3)

<!-- tradeiq3_data:binance -->
(not run yet)
<!-- /tradeiq3_data:binance -->

### The spread diagnostic on `d`, `v` and `dv` (2.4)

The median spread as a share of 2 × ATR(14) on 4H bars. On `e0`, `e1` and `e2` it is printed only after both
freezes, with the exam (3.4).

<!-- tradeiq3_data:spread -->
(not run yet)
<!-- /tradeiq3_data:spread -->

## Part 2: first valid bars, merge checks and examinability (PREREG 2.4, part 2)

<!-- tradeiq3_data:part2 -->
(not run yet)
<!-- /tradeiq3_data:part2 -->

### First valid bars F and W (3.5, Part 1)

<!-- tradeiq3_data:series -->
(not run yet)
<!-- /tradeiq3_data:series -->

### The merge checks (3.5, Part 2)

Run A from the data start, run B from the first bar of the timeframe that opens at or after the data start plus 182
days (where that bar opens before the window's first run starts) and plus 7 days. On `e0` only 7 days fits, the
weaker check. The merge bar is the first bar from which A and B agree on every later bar; no value is printed.

<!-- tradeiq3_data:merge -->
(not run yet)
<!-- /tradeiq3_data:merge -->

### Zero volume per series (3.5, Part 3)

<!-- tradeiq3_data:zero-series -->
(not run yet)
<!-- /tradeiq3_data:zero-series -->

### Examinability per series and window

<!-- tradeiq3_data:examinable -->
(not run yet)
<!-- /tradeiq3_data:examinable -->

### Examinability of the rows and the counts of 6.12

<!-- tradeiq3_data:rows -->
(not run yet)
<!-- /tradeiq3_data:rows -->
"""


def write_block(name: str, text: str, out=None) -> Path:
    """Replace the text between DATA.md's markers ``<!-- tradeiq3_data:<name> -->`` (the file is made from the
    template when it does not exist; a block whose markers are missing is appended at the end)."""
    p = _out(out) / "DATA.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    body = p.read_text(encoding="utf-8") if p.exists() else _TEMPLATE
    a, z = f"<!-- {_MARK}:{name} -->", f"<!-- /{_MARK}:{name} -->"
    block = f"{a}\n{text.rstrip()}\n{z}"
    i, j = body.find(a), body.find(z)
    if i >= 0 and j > i:
        body = body[:i] + block + body[j + len(z):]
    else:
        body = body.rstrip("\n") + "\n\n" + block + "\n"
    p.write_text(body, encoding="utf-8")
    return p


def _sym_order(df: pd.DataFrame) -> List[str]:
    have = list(dict.fromkeys(df["symbol"].astype(str))) if len(df) and "symbol" in df else []
    return [s for s in S.ALL_SYMBOLS if s in have] + [s for s in have if s not in S.ALL_SYMBOLS]


def _render_spans(d: pd.DataFrame) -> str:
    body = []
    for r in d.itertuples(index=False):
        m = f"{r.months} ({r.first_month} .. {r.last_month})" if str(r.months) not in ("", "0") else "none"
        body.append([r.symbol, r.role, m, r.first_tick or "—", r.last_tick or "—", r.data_start,
                     r.m1_bars and _n(r.m1_bars) or "—", r.first_m1 or "—", r.load_end or "—"])
    txt = _md(["Symbol", "Role", "Store months", "First tick", "Last tick (the store's metadata)",
               "Data start read", "M1 bars to the load end", "First M1 bar", "Load end (exclusive)"], body)
    return (txt + "\n\nThe transfer markets are not loaded before both freezes (3.3): they get their store months "
            "only. A last tick past 2026-11-13 comes from the store's metadata; no other field of such a month is "
            "printed (2.4).")


def _render_usdjpy(d: pd.DataFrame) -> str:
    r = d[d["symbol"] == "USDJPYm"]
    if not len(r):
        return "(not run yet)"
    r = r.iloc[0]
    c = S.CONTRACTS["USDJPYm"]
    shim = str(S.DATA_END["USDJPYm"])
    pin = str(r["pinned_end"])
    note = ("the shim's data end is the same instant" if pin and S.s_of(pin) == S.s_of(shim) else
            f"the shim holds {shim}, an upper bound; the pinned end replaces it by a logged entry of DEVIATIONS.md "
            "before it is read (2.1)")
    return (f"- Store months: {r['months']} ({r['first_month']} .. {r['last_month']}); first tick {r['first_tick']}; "
            f"last tick {r['last_tick'] or '—'}.\n"
            f"- Data end pinned (the end of the last tick's minute, exclusive): {pin or '—'}; {note}.\n"
            f"- M1 bars to the load end: {_n(r['m1_bars']) if r['m1_bars'] else '—'}.\n"
            f"- Contract: {c.contract_size:,.0f} units per lot, {c.digits} digits (PS's tick 10^-{c.digits}, 6.4); "
            f"results in {c.quote} (2.1).")


def _render_calendar() -> str:
    return "\n".join(f"- {CALENDAR[k]}" for k in ("metal", "fx", "index", "btc"))


def _render_quarters(q: pd.DataFrame) -> str:
    if not len(q):
        return "(not run yet)"
    parts = []
    for sym in _sym_order(q):
        g = q[q["symbol"] == sym]
        body = []
        for r in g.itertuples(index=False):
            exp = float(r.expected_m1)
            share = f"{100.0 * float(r.share):.1f}%" if str(r.share) not in ("", "nan") else "—"
            body.append([r.window, r.quarter, f"{r.start} .. {r.end}", _n(r.m1_bars), _n(round(exp)), share,
                         _h(r.longest_hole_s), r.holes_over_1h, r.holes or "—",
                         ("**deficient**: " + r.reason) if _truthy(r.deficient) else "kept"])
        txt = f"**{sym}**\n\n" + _md(["Window", "Quarter", "Span", "M1 bars", "Expected", "Share", "Longest hole",
                                       "Holes > 1 h", "Holes longer than an hour", "Decision"], body)
        late = sorted({str(x) for x in g["reference"]} if "reference" in g else set())
        late = [x for x in late if "reading 3" in x]
        if late:
            txt += (f"\n\nThe expected M1 bars of {sym}: its data start ({S.DATA_START.get(sym, '?')}) falls after the "
                    "start of a reference quarter, so each quarter's expectation is the M1 bars of "
                    + "; ".join(x.replace(" (per calendar second; reading 3)", "") for x in late)
                    + " per calendar second, times the quarter's seconds (reading 3).")
        parts.append(txt)
    return "\n\n".join(parts)


def _render_runs(r: pd.DataFrame) -> str:
    if not len(r):
        return "(not run yet)"
    body = []
    for x in r.itertuples(index=False):
        q = f"{x.quarters_kept} of {x.quarters}" if str(x.quarters) not in ("", "0") else "—"
        span = f"{x.start} .. {x.end}" if x.start else "none"
        body.append([x.symbol, x.window, x.run, span, x.first_m1 or "—", q, _yn(_truthy(x.examinable_data)), x.rule])
    return _md(["Symbol", "Window", "Run", "Span", "First M1 bar", "Quarters kept", "Examinable (data)", "How"], body)


def _render_holes(h: pd.DataFrame, runs: pd.DataFrame) -> str:
    if not len(h) and not len(runs):
        return "(not run yet)"
    parts = []
    for sym in _sym_order(runs if len(runs) else h):
        g = h[h["symbol"] == sym] if len(h) else h
        wins = runs[(runs["symbol"] == sym) & runs["window"].isin(EXAM)]
        spans = {}
        for w, gg in wins.groupby("window", sort=False):
            spans[w] = (S.s_of(gg["window_start"].iloc[0]), S.s_of(gg["window_end"].iloc[0]))
        exam_rows, by_year = [], {}
        for x in g.itertuples(index=False):
            a, z = int(x.start_s), int(x.end_s)
            inside = [w for w, (wa, wz) in spans.items() if a < wz and z > wa]
            if inside:
                exam_rows.append([" ".join(inside), x.start, x.end, _h(x.seconds)])
            if S.s_of("2021-01-01") <= a < S.s_of("2026-11-13"):
                y = S.utc(a).year
                by_year[y] = by_year.get(y, 0) + 1
        txt = (f"**{sym}**: {_n(len(g))} {'hole' if len(g) == 1 else 'holes'} longer than an hour from the data "
               "start to the load end.")
        if exam_rows:
            txt += " Those that touch an exam window:\n\n" + _md(["Exam window", "From", "To", "Length"],
                                                                exam_rows[:FIRST_LIST])
            if len(exam_rows) > FIRST_LIST:
                txt += f"\n\n({len(exam_rows) - FIRST_LIST} more in `{FILES['holes']}`.)"
        elif spans:
            txt += " None touches an exam window."
        if by_year:
            txt += ("\n\nInside 2021-01-01 .. 2026-11-13, by year (the dates are in `" + FILES["holes"] + "`): "
                    + ", ".join(f"{y}: {c}" for y, c in sorted(by_year.items())) + ".")
        parts.append(txt)
    return "\n\n".join(parts)


def _render_bars(b: pd.DataFrame) -> str:
    if not len(b):
        return "(not run yet)"
    g = b[b["window"].isin(list(EXAM) + ["fwd-1", "fwd-2", "tr"])]
    body = [[x["symbol"], x["window"], x["at"], x["time"]] + [_n(x[tf]) for tf in TFS] for x in g.to_dict("records")]
    return _md(["Symbol", "Window", "At", "Instant", "1H bars", "4H bars", "1D bars"], body) if body else \
        "No exam window."


def _render_zero(z: pd.DataFrame, gaps: pd.DataFrame, symbols: Sequence[str]) -> str:
    parts = []
    body = [[x.symbol, x.tf, x.source, x.start, x.end, x.bars, _yn(_truthy(x.day_first))]
            for x in z.itertuples(index=False)] if len(z) else []
    if body:
        parts.append(_md(["Symbol", "TF", "Volume", "From (first bar's open)", "To (last bar's close)", "Bars",
                          "Holds a day's first bar"], body))
    none = [s for s in symbols if not len(z) or s not in set(z["symbol"])]
    if none:
        parts.append("No run of 10 or more zero-volume bars: " + ", ".join(none) + " (every timeframe and source).")
    if len(gaps):
        rows = [[x.start, x.end, x.hours, _yn(_truthy(x.midnight))] for x in gaps.itertuples(index=False)]
        long_ = sum(int(x) >= ZERO_LIST for x in gaps["hours"])
        mid = sum(_truthy(x) for x in gaps["midnight"])
        parts.append(f"BTC's runs of Exness 1H bars without a Binance kline (volume 0; 2.3): {len(rows)} runs, "
                     f"{sum(int(x) for x in gaps['hours'])} hours; {long_} of ten hours or more; {mid} holding a "
                     "00:00 UTC hour.\n\n" + _md(["From", "To", "Hours", "Holds 00:00 UTC"], rows))
    return "\n\n".join(parts) if parts else "(not run yet)"


def _render_flagged(f: pd.DataFrame, symbols: Sequence[str]) -> str:
    parts = []
    for sym in symbols:
        g = f[f["symbol"] == sym] if len(f) else f
        if not len(g):
            parts.append(f"**{sym}**: none.")
            continue
        rows = [[x.time, x.windows or "—"] for x in g.itertuples(index=False)]
        txt = f"**{sym}**: {len(rows)}.\n\n" + _md(["M1 bar (UTC)", "Windows that hold it"], rows[:FIRST_LIST])
        if len(rows) > FIRST_LIST:
            txt += f"\n\n({len(rows) - FIRST_LIST} more in `{FILES['flagged']}`.)"
        parts.append(txt)
    return "\n\n".join(parts) if parts else "(not run yet)"


def _render_binance(b: pd.DataFrame) -> str:
    if not len(b):
        return "(not run yet)"
    return (_md(["Item", "Result"], [[x.item, x.result] for x in b.itertuples(index=False)])
            + "\n\nCounts and pass or fail only: the correlations are values of bars outside `dv` (3.4).")


def _render_spread(sp: pd.DataFrame) -> str:
    if not len(sp):
        return "(not run yet)"
    body = [[x.symbol, x.window, x.tf, _n(x.bars), f"{100.0 * float(x.median_spread_share):.2f}%"]
            for x in sp.itertuples(index=False)]
    return _md(["Symbol", "Window", "TF", "Bars", "Median spread / (2 × ATR(14))"], body)


def _render_part1(symbols: Sequence[str], end=None) -> str:
    g = S.guard_state()
    to = _when(S.s_of(S.PREFREEZE_END if end is None else end))
    return (f"Written {datetime.now(timezone.utc):%Y-%m-%d} (UTC) by `part1` for {', '.join(symbols)}, with the "
            f"shim's `load3` to {to} (exclusive; reading 13) and the store's metadata. Both freezes: "
            f"{_yn(g['both_frozen'])}.")


def _render_series(s: pd.DataFrame) -> str:
    if not len(s):
        return "(not run yet)"
    parts = []
    for sym in _sym_order(s):
        g = s[s["symbol"] == sym]
        body = [[x.series, x.tf, x.volume or "—",
                 "not given" if x.F == "" else ("never" if int(x.F) >= int(x.bars) else _n(x.F)), x.F_time or "—",
                 _n(x.W) if x.W != "" else "F", _n(x.W_used) if x.W_used != "" else "—", _yn(_truthy(x.merge))]
                for x in g.itertuples(index=False)]
        parts.append(f"**{sym}**\n\n" + _md(["Series", "TF", "Volume", "F (bar)", "F (opens)", "W (3.5's table)",
                                              "W applied", "Merge check"], body))
    return ("F is not given where the series' outputs hold no first valid bar (the table's W applies; reading 7).\n\n"
            + "\n\n".join(parts))


def _render_merge(m: pd.DataFrame) -> str:
    if not len(m):
        return "(not run yet)"
    parts = []
    for sym in _sym_order(m):
        g = m[m["symbol"] == sym]
        wins = list(dict.fromkeys(g["window"]))
        body = []
        for (ser, tf, vol, chk), gg in g.groupby(["series", "tf", "volume", "check"], sort=False):
            cell = {w: (_pf(_truthy(p)) if _truthy(a) else "") for w, a, p in zip(gg["window"], gg["applies"],
                                                                                gg["passed"])}
            body.append([ser, tf, vol or "—", chk, gg["b_start"].iloc[0] or "—", gg["merge_bar"].iloc[0]]
                        + [cell.get(w, "") for w in wins])
        parts.append(f"**{sym}**\n\n" + _md(["Series", "TF", "Volume", "Run B from", "B's first bar", "Merge bar"]
                                             + wins, body))
    return ("An empty cell: the check does not apply there (182 days does not fit).\n\n" + "\n\n".join(parts))


def _render_zero_series(z: pd.DataFrame, ex: pd.DataFrame) -> str:
    if not len(ex):
        return "(not run yet)"
    vol = ex[ex["zero_volume"].astype(str) != ""]
    if not len(vol):
        return "No series reads volume."
    parts = []
    if len(z):
        body = [[x.symbol, x.series, x.tf, x.volume, x.run_start, x.run_end, x.bars, x.b_start or "—", x.merge_bar]
                for x in z.itertuples(index=False)]
        parts.append("The zero-volume runs each series counts (3.5 Part 3), and run B after each:\n\n" + _md(
            ["Symbol", "Series", "TF", "Volume", "Run from", "Run to", "Bars", "Run B from", "Merge bar"], body))
    else:
        parts.append("No series counts a zero-volume run.")
    hit = vol[vol["zero_volume"] != "none"]
    if len(hit):
        body = [[x.symbol, x.series, x.tf, x.volume, x.window, x.zero_volume, x.zero_merge or "—"]
                for x in hit.itertuples(index=False)]
        parts.append("Where they lie, per window (a run inside the span makes the series \"not examinable "
                     "(data)\" there; each run before it gets a merge check from the bar after it):\n\n" + _md(
                         ["Symbol", "Series", "TF", "Volume", "Window", "Zero volume",
                          "Merge checks after the runs before the span"], body))
    return "\n\n".join(parts)


def _render_examinable(ex: pd.DataFrame) -> str:
    if not len(ex):
        return "(not run yet)"
    parts = []
    for sym in _sym_order(ex):
        g = ex[ex["symbol"] == sym]
        wins = list(dict.fromkeys(g["window"]))
        body = []
        for (ser, tf, vol), gg in g.groupby(["series", "tf", "volume"], sort=False):
            cell = {w: ("yes" if _truthy(e) else f"no ({r})") for w, e, r in zip(gg["window"], gg["examinable"],
                                                                                gg["reason"])}
            body.append([ser, tf, vol or "—"] + [cell.get(w, "") for w in wins])
        fails = g[~g["examinable"].map(_truthy)]
        txt = f"**{sym}**\n\n" + _md(["Series", "TF", "Volume"] + wins, body)
        if len(fails):
            txt += "\n\nWhy:\n\n" + _md(["Series", "TF", "Volume", "Window", "Reason"],
                                       [[x.series, x.tf, x.volume or "—", x.window, x.detail]
                                        for x in fails.itertuples(index=False)])
        parts.append(txt)
    return "\n\n".join(parts)


def _render_rows(counts: pd.DataFrame, status: pd.DataFrame) -> str:
    if not len(counts):
        return "(not run yet)"
    show = lambda x, p: f"{x}" if str(x) == str(p) else f"**{x}** (plan {p})"
    body = []
    for r in counts.to_dict("records"):
        body.append([r["family"], show(r["gold_rows"], r["gold_rows_plan"]),
                     show(r["gold_selectable"], r["gold_selectable_plan"]),
                     show(r["gold_not_examinable"], r["gold_not_examinable_plan"]),
                     show(r["btc_rows"], r["btc_rows_plan"]), show(r["btc_selectable"], r["btc_selectable_plan"]),
                     show(r["btc_not_examinable"], r["btc_not_examinable_plan"]),
                     f"{show(r['vst_info_rows'], r['vst_info_rows_plan'])}; "
                     f"{show(r['vst_info_examinable_gold'], r['vst_info_examinable_gold_plan'])} / "
                     f"{show(r['vst_info_examinable_btc'], r['vst_info_examinable_btc_plan'])}",
                     f"{show(r['not_eligible_gold'], r['not_eligible_gold_plan'])} / "
                     f"{show(r['not_eligible_btc'], r['not_eligible_btc_plan'])}"])
    diff_cols = [c for c in counts.columns if c.endswith("_differs")]
    differs = bool(counts[diff_cols].map(_truthy).to_numpy().any()) if diff_cols else False
    txt = _md(["Family", "Gold rows", "Gold selectable", "Gold not examinable", "BTC rows", "BTC selectable",
               "BTC not examinable", "VST information: rows; examinable gold / BTC", "Not eligible (gold / BTC)"],
              body)
    txt += ("\n\n" + ("**The counts differ from 6.12** (in bold, the plan's in brackets): the rule decides, and the "
                      "difference is logged in DEVIATIONS.md before `grid` (2.4 part 2)." if differs else
                      "The counts are 6.12's."))
    claims = status[status["symbol"].isin(CLAIM_SYMBOLS)] if len(status) else status
    if len(claims):
        txt += f" The claim markets' rows: {len(claims)} (6.12: {PLAN_CLAIM_ROWS})."
    if len(status) and "required_waived" in status:
        wv = status[status["required_waived"].astype(str).str.strip() != ""]
        if len(wv):
            per = {s: " ".join(dict.fromkeys(" ".join(wv.loc[wv["symbol"] == s, "required_waived"]).split()))
                   for s in _sym_order(wv)}
            txt += ("\n\nRequired windows the data rule leaves not examinable (data), waived for every row of the "
                    "symbol (reading 15; 3.7: its champions can at most \"pass the windows that remain\"): "
                    + "; ".join(f"{s}: {w}" for s, w in per.items()) + ".")
    req = status[status["status_7_2"] == "not examinable"] if len(status) else status
    if len(req):
        txt += "\n\nThe eligible rows that are not examinable on a required window (7.2):\n\n" + _md(
            ["Row", "Not examinable on"], [[f"`{x.vid}`", x.not_examinable_on] for x in req.itertuples(index=False)])
    vst = status[(status["status"] == "VST information") & ~status["examinable_required"].map(_truthy)] \
        if len(status) else status
    if len(vst):
        txt += "\n\nThe VST information rows that are not examinable on a required window:\n\n" + _md(
            ["Row", "Not examinable on"], [[f"`{x.vid}`", x.not_examinable_on] for x in vst.itertuples(index=False)])
    nr = status[status["not_ranked"].map(_truthy)] if len(status) else status
    txt += ("\n\n" + ("Rows not examinable (data) on `d`, `v` or `dv`, so not ranked (3.5 Part 3; logged before "
                      "`run`):\n\n" + _md(["Row", "Windows"], [[f"`{x.vid}`", x.not_ranked_on]
                                                               for x in nr.itertuples(index=False)])
                      if len(nr) else "No row is not examinable (data) on `d`, `v` or `dv` (3.5 Part 3)."))
    return txt


def _render_part2(symbols: Sequence[str]) -> str:
    return (f"Written {datetime.now(timezone.utc):%Y-%m-%d} (UTC) by `part2` for {', '.join(symbols)}: the series "
            "every row of the grid and its matched Supertrend row read, on the reconciled ports and the rule "
            "modules' computations (C.reads_of, C.series_values).")


def _render_all(out=None, part: Sequence[int] = (1, 2)) -> Path:
    """Write every block of DATA.md from the CSV files."""
    p = _out(out) / "DATA.md"
    if 1 in part:
        spans = read_table("spans", out, missing_ok=True)
        if len(spans):
            write_block("spans", _render_spans(spans), out)
            write_block("usdjpy", _render_usdjpy(spans), out)
        write_block("calendar", _render_calendar(), out)
        quarters = read_table("quarters", out, missing_ok=True)
        runs = read_table("runs", out, missing_ok=True)
        write_block("quarters", _render_quarters(quarters), out)
        write_block("runs", _render_runs(runs), out)
        write_block("holes", _render_holes(read_table("holes", out, missing_ok=True), runs), out)
        write_block("bars", _render_bars(read_table("bars", out, missing_ok=True)), out)
        loaded = _sym_order(runs) if len(runs) else []
        write_block("zero", _render_zero(read_table("zero", out, missing_ok=True),
                                         read_table("kline_gaps", out, missing_ok=True), loaded), out)
        write_block("flagged", _render_flagged(read_table("flagged", out, missing_ok=True), loaded), out)
        write_block("binance", _render_binance(read_table("binance", out, missing_ok=True)), out)
        write_block("spread", _render_spread(read_table("spread", out, missing_ok=True)), out)
    if 2 in part:
        write_block("series", _render_series(read_table("series", out, missing_ok=True)), out)
        write_block("merge", _render_merge(read_table("merge", out, missing_ok=True)), out)
        ex = read_table("examinable", out, missing_ok=True)
        write_block("zero-series", _render_zero_series(read_table("zero_series", out, missing_ok=True), ex), out)
        write_block("examinable", _render_examinable(ex), out)
        write_block("rows", _render_rows(read_table("counts", out, missing_ok=True),
                                         read_table("status", out, missing_ok=True)), out)
    return p


# ───────────────────────────── the commands ─────────────────────────────

def _load(symbol: str, loader: Optional[Callable] = None, end=None):
    """The market of ``symbol``: the shim's ``load3`` to ``end`` (default 2026-11-13, as ``run`` loads, frozen or not:
    2.4 counts the M1 bars to it), or a test's loader."""
    fn = loader or _LOADER
    if fn is not None:
        return fn(symbol)
    return S.load3(symbol, end=S.PREFREEZE_END if end is None else end)


def part1(symbols: Optional[Sequence[str]] = None, out=None, *, end=None, loader: Optional[Callable] = None,
          spans_fn: Optional[Callable[[], pd.DataFrame]] = None, windows: Optional[Mapping] = None,
          log: Callable[[str], None] = print) -> Path:
    """
    DATA.md part 1 (2.4; 9.2 step 3), one symbol at a time: its M1 bars (``load3``, to 2026-11-13 before both
    freezes), the data rule's quarters and runs, the holes, the flagged bars, the closed bars at the windows' and the
    runs' starts, the zero-volume runs, BTC's klines and Binance check, and the spread diagnostic of ``d``, ``v`` and
    ``dv``; then the spans of every market (``spans3``) and DATA.md's part 1 blocks. ``end``: the load's end, 2026-11-13
    unless a forward re-score's counts are made (2.4: at ``fwd-1`` and ``fwd-2``, after both freezes); a window that
    reaches past it is left out. ``loader``, ``spans_fn`` and ``windows`` are for tests (synthetic markets).
    """
    syms = tuple(LOADED if symbols is None else symbols)
    m1_rows = []
    for sym in syms:
        mk = _load(sym, loader, end)
        ctx = S.Context3(mk)
        t = np.asarray(mk.t, np.int64)
        end_s = int(mk.end_s)
        rule_spans = window_spans(sym, DATA_RULE_WINDOWS, windows, end_s=end_s)
        cover = closures(sym, int(t[0]) - DAY, end_s + DAY)
        rule = data_rule(sym, t, rule_spans, cover=cover)
        all_spans = window_spans(sym, ALL_WINDOWS, windows, end_s=end_s)
        runs = runs_table(sym, rule, all_spans, t)
        hs = holes(sym, t, int(t[0]), end_s, cover)
        hs = hs[hs["seconds"] > HOLE_LIST_S]
        holes_df = pd.DataFrame({"symbol": sym, "start": [_t(x) for x in hs["start_s"]],
                                 "end": [_t(x) for x in hs["end_s"]], "start_s": hs["start_s"].to_numpy(),
                                 "end_s": hs["end_s"].to_numpy(), "seconds": hs["seconds"].to_numpy()},
                                columns=["symbol", "start", "end", "start_s", "end_s", "seconds"])
        tabs = {"quarters": rule, "runs": runs, "holes": holes_df, "flagged": flagged_table(mk, all_spans),
                "bars": bar_counts(ctx, runs), "zero": zero_volume_table(ctx), "kline_gaps": kline_gaps(ctx)}
        if sym == BTC:
            tabs["binance"] = binance_table(mk)
        if sym in SYMBOLS:
            tabs["spread"] = spread_table(mk, all_spans)
        for name, df in tabs.items():
            _upsert(name, df, [sym], out)
        m1_rows.append({"symbol": sym, "m1_bars": int(len(t)), "first_m1": _t(t[0]), "last_m1": _t(t[-1]),
                        "load_end": _t(end_s)})
        del ctx, mk, t
        gc.collect()
        log(f"{sym}: part 1 computed")
    spans = (spans_fn or _SPANS or S.spans3)()
    old = read_table("spans", out, missing_ok=True)
    m1 = pd.DataFrame(m1_rows, columns=["symbol", "m1_bars", "first_m1", "last_m1", "load_end"])
    if len(old):
        keep = old[~old["symbol"].isin(list(syms)) & (old["m1_bars"].astype(str) != "")]
        if len(keep):
            m1 = pd.concat([keep[["symbol", "m1_bars", "first_m1", "last_m1", "load_end"]], m1], ignore_index=True)
    sp = spans_table(spans, m1)
    p = _path("spans", out)
    p.parent.mkdir(parents=True, exist_ok=True)
    sp.to_csv(p, index=False)
    write_block("part1", _render_part1(syms, end), out)
    path = _render_all(out, part=(1,))
    log(f"wrote {path} (part 1) and the data_*.csv files of part 1 in {path.parent}")
    return path


VST_SERIES = "VST"                                    # 3.5: "VST and every VS row", the series of VST's line (6.7)


def _vst_assertion(ctx, ex: pd.DataFrame, plan: Mapping[str, Mapping[str, object]],
                   log: Optional[Callable[[str], None]] = print) -> None:
    """6.7's assertion on part 2's decisions: the VST rule module's own zero-volume check
    (``tradeiq3_rules_vst.check_data_decisions``) on the market of ``ctx``, with this part's examinable table ``ex``
    and the runs of each window of ``plan`` (``window_plan``). It prints one line, passed or failed (3.4); when it
    fails, AssertionError names nothing of the bars, and part 2 writes nothing of the symbol."""
    rv = importlib.import_module(f"{__package__}.tradeiq3_rules_vst")
    if not rv.check_data_decisions(ctx, ex, {w: p["runs"] for w, p in plan.items()}, echo=log):
        raise AssertionError(f"{ctx.symbol}: the VST rule module's zero-volume decisions differ from part 2's "
                             "(PREREG 6.7); nothing more is printed (PREREG 3.4)")


def _late_windows(runs: pd.DataFrame, symbol: str, end_s: int) -> List[Tuple[str, str]]:
    """(window, part 1's window end) of every window of ``symbol`` in part 1's ``data_runs.csv`` that ends after
    ``end_s`` (part 2's load end; reading 13): its bars are not loaded."""
    r = runs[runs["symbol"].astype(str) == symbol]
    out = []
    for w, g in r.groupby("window", sort=False):
        ends = [str(x).strip() for x in g["window_end"]] if "window_end" in g else []
        if ends and ends[0]:
            we, we_s = ends[0], S.s_of(ends[0])
        else:
            zz = [_int_or_none(x) for x in g["end_s"]]
            zz = [x for x in zz if x is not None]
            if not zz:
                continue
            we_s = max(zz)
            we = _when(we_s)
        if we_s > int(end_s):
            out.append((str(w), we))
    return out


def _check_end(runs: pd.DataFrame, symbol: str, end_s: int) -> None:
    """Reading 13: part 2 decides a window only on a load that holds it. Raises when a window of part 1's runs of
    ``symbol`` ends after part 2's load end ``end_s`` (a forward re-score's part 1 run with a later ``--end``)."""
    late = _late_windows(runs, symbol, end_s)
    if late:
        raise ValueError(f"{symbol}: part 1's {FILES['runs']} holds " + ", ".join(f"{w} (to {we})" for w, we in late)
                         + f", past part 2's load end {_t(end_s)}: run part 2 with the --end part 1 ran with "
                           "(reading 13); nothing of the symbol is written")


def part2(symbols: Optional[Sequence[str]] = None, out=None, *, end=None, loader: Optional[Callable] = None,
          variants_fn: Optional[Callable[[str], Sequence]] = None, log: Callable[[str], None] = print,
          verbose: bool = False) -> Path:
    """
    DATA.md part 2 (2.4; 9.2 step 6), one symbol at a time: every series the symbol's rows and their matched
    Supertrend rows read (``reads_needed`` of the rule modules' ``variants``), checked on every window part 1's runs
    hold (``series_checks``), with 6.7's assertion where the rows read VST's line (``_vst_assertion``: it prints
    passed or failed, and a failure stops part 2 before the symbol's tables are written), then every row's
    examinability, its status of 7.2 and 6.12's counts. Needs part 1's ``data_runs.csv``. ``end`` as for ``part1``
    (the merge bars are found on the bars to it), the same as part 1's: a window of part 1's runs that ends after
    part 2's load end raises before anything of the symbol is written (reading 13). A transfer market needs its own
    ``variants_fn`` (``grid_variants`` refuses it, reading 12). ``loader`` and ``variants_fn`` are for tests.
    """
    runs = read_table("runs", out)
    syms = tuple(LOADED if symbols is None else symbols)
    vf = variants_fn or _VARIANTS or grid_variants
    for sym in syms:
        variants = list(vf(sym))
        reads = reads_needed(variants)
        plan = window_plan(sym, runs, ALL_WINDOWS)
        if not plan:
            raise ValueError(f"{sym}: part 1's {FILES['runs']} holds no window of it (run part1 first)")
        if loader is None and _LOADER is None:            # the shim's load3 ends at ``end`` exactly: check before it
            _check_end(runs, sym, S.s_of(S.PREFREEZE_END if end is None else end))
        mk = _load(sym, loader, end)
        _check_end(runs, sym, int(mk.end_s))
        ctx = S.Context3(mk)
        tabs = series_checks(ctx, reads, plan, log=log if verbose else None)
        if any(r.key == VST_SERIES and r.volume for r in reads):
            _vst_assertion(ctx, tabs["examinable"], plan, log)
        for name, df in tabs.items():
            _upsert(name, df, [sym], out)
        del ctx, mk
        gc.collect()
        rows = row_examinability(variants, tabs["examinable"], runs)
        _upsert("rows", rows, [sym], out)
        _upsert("status", row_status(rows), [sym], out)
        log(f"{sym}: part 2 computed ({len(reads)} series, {len(variants)} rows)")
    status = read_table("status", out)
    counts = counts_6_12(status)
    counts.to_csv(_path("counts", out), index=False)
    write_block("part2", _render_part2(syms), out)
    path = _render_all(out, part=(2,))
    log(f"wrote {path} (part 2) and the data_*.csv files of part 2 in {path.parent}")
    return path


def examinable(out=None, *, symbols: Optional[Sequence[str]] = None,
               variants_fn: Optional[Callable[[str], Sequence]] = None, log: Callable[[str], None] = print) -> Path:
    """The rows' examinability, their status of 7.2 and 6.12's counts again from parts 1 and 2's CSV files
    (``data_runs.csv``, ``data_examinable.csv``) and the rule modules' variants. Loads no market data. By default
    the grid's markets (``LOADED``) that part 2 has checked; the rows of any other symbol in the files are kept as
    they are (a transfer market's rows have their own variants, reading 12)."""
    runs = read_table("runs", out)
    ex = read_table("examinable", out)
    have = [s for s in LOADED if s in set(ex["symbol"])]
    syms = tuple(have if symbols is None else symbols)
    vf = variants_fn or _VARIANTS or grid_variants
    for sym in syms:
        rows = row_examinability(list(vf(sym)), ex[ex["symbol"] == sym], runs)
        _upsert("rows", rows, [sym], out)
        _upsert("status", row_status(rows), [sym], out)
    counts = counts_6_12(read_table("status", out))
    counts.to_csv(_path("counts", out), index=False)
    write_block("rows", _render_rows(counts, read_table("status", out)), out)
    path = _out(out) / "DATA.md"
    log(f"wrote {path} (the rows' examinability) and {', '.join(FILES[k] for k in ('rows', 'status', 'counts'))}")
    return path


# ───────────────────────────── what the selection and the driver read ─────────────────────────────

def kept_runs(symbol: str, window: str, out=None) -> List[Tuple[str, str]]:
    """The runs of ``window`` the data rule leaves for ``symbol`` (part 1's ``data_runs.csv``), as (start, end) ISO
    strings, the end exclusive; [] when it keeps none."""
    r = read_table("runs", out)
    g = r[(r["symbol"] == symbol) & (r["window"] == window)]
    if not len(g):
        raise KeyError(f"{symbol} {window}: not in {FILES['runs']} (run part1)")
    return [(a, z) for a, z in zip(g["start"], g["end"]) if a]


def window_examinable(symbol: str, window: str, out=None) -> bool:
    """3.7: whether the data rule keeps at least half of the window's quarters (part 1's ``data_runs.csv``)."""
    r = read_table("runs", out)
    g = r[(r["symbol"] == symbol) & (r["window"] == window)]
    if not len(g):
        raise KeyError(f"{symbol} {window}: not in {FILES['runs']} (run part1)")
    return _truthy(g["examinable_data"].iloc[0])


def row_examinable(vid: str, window: str, out=None) -> Tuple[bool, str]:
    """(examinable, word) of a row on a window (part 2's ``data_rows.csv``; the word is '' when examinable)."""
    r = read_table("rows", out)
    g = r[(r["vid"] == vid) & (r["window"] == window)]
    if not len(g):
        raise KeyError(f"{vid} {window}: not in {FILES['rows']} (run part2)")
    return _truthy(g["examinable"].iloc[0]), str(g["word"].iloc[0])


def selectable_ids(symbol: Optional[str] = None, out=None) -> List[str]:
    """The selectable rows (7.2: eligible and examinable on every required window), from ``data_status.csv``."""
    st = read_table("status", out)
    g = st[st["status_7_2"] == "selectable"]
    if symbol is not None:
        g = g[g["symbol"] == symbol]
    return list(g["vid"])


def holes_s(symbol: str, out=None) -> np.ndarray:
    """The holes longer than an hour of ``symbol`` as rows of [start, end) in UTC s (part 1's ``holes.csv``):
    the shim's ``ScoreInputs.holes`` for ``hole_trades`` (4.6, 3.7)."""
    h = read_table("holes", out)
    g = h[h["symbol"] == symbol]
    if not len(g) and symbol not in set(read_table("runs", out)["symbol"]):
        raise KeyError(f"{symbol}: part 1 has not run for it")
    return np.asarray([[int(a), int(z)] for a, z in zip(g["start_s"], g["end_s"])], np.int64).reshape(-1, 2)


def zero_volume_decisions(symbol: str, out=None) -> pd.DataFrame:
    """Per window, series, timeframe and volume source of ``symbol``: the place of its zero-volume runs ('none',
    'before the span', 'inside the span') and the merge check after them, as DATA.md part 2 decided them (6.7: the
    VST rule module asserts that its own check gives the same decisions)."""
    ex = read_table("examinable", out)
    g = ex[(ex["symbol"] == symbol) & (ex["zero_volume"] != "")]
    return g[["window", "series", "tf", "volume", "zero_volume", "zero_merge", "examinable", "reason"]].reset_index(
        drop=True)


# ───────────────────────────── command line ─────────────────────────────

def main(argv: Optional[Sequence[str]] = None) -> None:
    ap = argparse.ArgumentParser(prog="python3 -B -m backtesting.research.tradeiq3_data",
                                 description="Study 4's DATA.md (PREREG 2.4) and the examinability (3.5, 3.7, 7.2).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, what in (("part1", "spans, the data rule, holes, flagged bars, bar counts, zero volume, the Binance "
                                 "check, the spread diagnostic (loads data: through the memory lock)"),
                       ("part2", "first valid bars, merge checks, zero-volume merge checks and the rows' "
                                 "examinability (loads data: through the memory lock)"),
                       ("examinable", "the rows' examinability from the CSV files (loads nothing)")):
        p = sub.add_parser(name, help=what)
        p.add_argument("--out", default=None, help="the study folder (default: backtest_results/tradeiq_supertrend)")
        p.add_argument("--symbols", nargs="*", default=None, help=f"default: {' '.join(LOADED)}")
        if name != "examinable":
            p.add_argument("--end", default=None, help="the load's end (default 2026-11-13; a later one only for a "
                                                       "forward re-score's counts, after both freezes)")
    args = ap.parse_args(argv)
    if args.cmd == "part1":
        part1(args.symbols, args.out, end=args.end)
    elif args.cmd == "part2":
        part2(args.symbols, args.out, end=args.end)
    else:
        examinable(args.out, symbols=args.symbols)


if __name__ == "__main__":
    main()
