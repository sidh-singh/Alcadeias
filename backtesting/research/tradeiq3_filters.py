"""
TradeIQ study 4 (video 3, the Supertrend family): the filters of PREREG section 5, as allow-masks per signal bar.

    from backtesting.research import tradeiq3_filters as F3
    al, ash = F3.allow(ctx, "4H", "E200")      # (allow_long, allow_short): read-only, one per bar of ctx.bars("4H")
    E = F3.gate_entries(E, al, ash)            # an event rule's entries under the filter (5.5)
    F3.CF("1H")                                # the common filter set of the 1H rows (5.4)
    F3.series_of("E200-1D", "1H")              # (("EMA(200)", "1D"),): what the warm-up rule of 3.5 looks up

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (study 4): sections 5.1-5.5, readings 3-7 and 15 of
section 10, the filter tokens of the row tables of 6.1-6.11 and the series names of the warm-up table of 3.5. The
module mirrors study 2's ``tradeiq2_filters.py`` (frozen, blob 6b148d5), which it imports and never edits: study 2's
names are handed to ``tradeiq2_filters.allow`` unchanged, and its gating helpers are re-exported as they are.

Every filter of one symbol and signal timeframe is a pair (allow_long, allow_short) of boolean arrays, one value per
bar of ``ctx.bars(tf)``, each known at that bar's close (FS: its weekly row, 5.2 below): ``allow(ctx, tf, name)``,
cached in the context as ``ctx.get("filter3", tf, {"name": name}, ...)``. ``ctx`` is a ``tradeiq2_market.Context``;
the shim's ``Context3`` subclasses it and sends its own ``allow`` here (PREREG 4.1).

The filters (5.3; a short is the mirror of a long)
--------------------------------------------------

| Filter | allow_long / allow_short at the close of signal bar i | the rows that read it (section 6) |
|---|---|---|
| F0 | always / always (study 2's) | every script |
| E200 | close[i] > / < EMA200[i]: the EMA(200) of the close of the same timeframe, ``tradeiq_ind.ema(close, 200, seed="first")`` (5.2, readings 4 and 15) | CF; the K rows of ST, PPST, PS, VST and AT; VS-E |
| E200-4H, E200-1D | the last CLOSED 4H / 1D bar's close > / < its own EMA(200), built as study 2's F2 (``tradeiq2_filters.htf_sides``). E200-4H on 1H rows only; E200-1D on 1H and 4H rows | the C1 extras of ST, PPST and PMAX |
| F1, F2-4H, F2-1D | study 2's (``tradeiq2_filters.allow``): the close against SMA(200) of the same timeframe / of the last closed 4H / 1D bar. F2-4H on 1H rows; F2-1D on 1H and 4H rows | CF; the C1 extras |
| ADX20 | ADX(14, 14) > 20 at the bar's close (study 2's DMI, ``tradeiq2_ind_coil.adx``; reading 5): both sides / both sides, neither otherwise | CF; the K rows of RMI and SMB |
| ADX20GE | the same with ADX >= 20 | RMI and SMB (sensitivity) |
| D50 | close[i] > / < the EMA(50) of the 1D closes, read on the last closed 1D bar; on 1D rows that bar is the signal bar itself (reading 6 (a)) | CF; PMAX's K7 (LO) |
| D50B | the last closed 1D bar's close > / < its own EMA(50) (reading (b); round 2's DE50) | PMAX (sensitivity) |
| D50C | the EMA(50) of the last closed 1D bar > / < that of the 1D bar before it (reading (c)) | PMAX (sensitivity) |
| STH | the Supertrend (10, 3) direction of the last closed higher bar is +1 / -1: 4H for 1H rows, 1D for 4H rows (port A, ``tradeiq3_ind_st.st``; reading 7). Not defined on 1D rows | CF of 1H and 4H |
| VOL | volume[i] > SMA(volume, 20)[i], the bar included (``ctx.volume(tf)``: tick volume on gold and the claim markets, Binance BTCUSDT on BTC, which only the shim's ``Context3`` serves; 2.3): both / both, neither otherwise | SMB (C5) |
| O50 | RSI(14) of the close > / < 50 (``tradeiq_ind.rsi``) | RMI (claim 33) |
| HF200 | close[i] > / < HMA200[i]: the Hull moving average at length 200, WMA(2 x WMA(close, 100) - WMA(close, 200), 14), computed by study 1's verified ``tradeiq_ind.hma(close, 200)``. Nothing of the Hull Suite script is used (6.9) | COMBO (C3) |
| AG-PPST, AG-PMAX, AG-ST | that script's direction at the bar's close, same timeframe, is +1 / -1 (port A: ``tradeiq3_ind_ppst.ppst``'s ``trend``, ``tradeiq3_ind_pmax.pmax``'s ``dir``, ``tradeiq3_ind_st.st``'s ``trend``) | COMBO (C3) |
| FS, FR | study 2's dashboard bias and ribbon trend, unchanged (``tradeiq2_filters.allow``); FS's weekly row: 5.2 below | COMBO (C7, information) |

``allow`` also takes study 2's F3 and LO and hands them on unchanged, but neither is a filter of 5.3: no row of
section 6 reads F3, and LO (long only) is a side, not a filter (5.3). A row is LS or LO; ``allow_side(ctx, tf, name,
side)`` is the filter with the short side removed on LO rows.

The common rules (5.2)
----------------------
* **Strict comparisons.** A close exactly on a filter's line allows neither side; so does ADX exactly 20 for ADX20
  (not for ADX20GE), RSI exactly 50 for O50 and a volume exactly on its mean for VOL.
* **A value that does not exist allows neither side** (study 2's convention): every comparison with NaN is False.
  That covers each line's warm-up (SMA(200) to bar 198, ADX to bar 26, RSI to bar 13, HMA(200) to bar 211, the volume
  mean to bar 18, the previous 1D EMA(50) on the first 1D bar) and a signal bar before the first closed higher bar.
* **The scripts' directions.** The three ports give their direction from bar 0 (the scripts' start value +1), before
  their bands exist. A direction counts only from the bar on which its script's line exists (ST's ``line``, PPST's
  ``tsl``, PMAX's ``pmax``): before that it is a value that does not exist (``direction``). This is the first valid
  bar the warm-up table of 3.5 gives these series (ATR(10) from bar 9), and it touches only the first bars after the
  data start, never a scored one.
* **Higher timeframes** are read on the last higher bar CLOSED at or before the signal bar's close (5.2;
  ``tradeiq2_market.htf_at`` / ``tradeiq2_filters.htf_sides``, which read ``tradeiq_market.htf_at``): a 1H bar inside a
  4H bar reads the 4H bar before it, never the forming one. On 1D rows the daily filters read the signal bar itself.
* **FS's weekly row** is study 2's, unchanged (``tradeiq2_market.TMarket2._weeks``, the same as
  ``tradeiq2_ind_msd.weekly_bars``; 5.3): a week closes at the close of its last 1D bar, and a 1D bar belongs to the
  week of its last UTC day. When a week's last trading day (gold's Friday, BTC's Sunday) is short (fewer than 360 M1
  bars, so merged into the next week's first 1D bar) or has no bars (a holiday Friday on gold, a hole), the week
  closes at the close of its last full day. The bars that close from then to the week's end read it as closed before
  their data could show that no full day of it was to come: a calendar look-ahead over those few bars, on C7's
  information rows only. A market cut between a week's last full day and its ISO end (gold's weekend) leaves that
  week unclosed instead (study 2's DEVIATIONS 1), so FS on the week's last 4H and 1D bars can differ from the uncut
  market's. A truncation test compares FS only on the bars that read the same weekly bar in both markets
  (``fs_week``). No other filter reads the weekly bars.
* **The averages.** EMA = Pine ``ta.ema`` seeded with the first value (``tradeiq_ind.ema(seed="first")``; reading 15;
  the effect of an SMA seed is measured on the ports only, 5.2); SMA = Pine ``ta.sma`` in TradingView's reference
  order (``tradeiq_ind.sma``); ADX = ``tradeiq2_ind_coil.adx(h, l, c, 14, 14)``; RSI = ``tradeiq_ind.rsi(close, 14)``;
  HMA = ``tradeiq_ind.hma``.
* **The ports** are called with the plan's inputs, which are the scripts' defaults: ST (10, 3.0) on hl2 with Wilder's
  ATR (6.1); PPST with pivot period 2, factor 3, ATR 10 and strict pivot ties (6.2, reading 14); PMAX with EMA(10) of
  hl2, Wilder ATR(10) and multiplier 3, the EMA seeded with the first value (6.5, readings 15 and 21). They are
  imported only when a filter reads them (they are reconciled in parallel, as study 2's FR and FS ports were).

The common filter set (5.4) and how a filter applies (5.5)
---------------------------------------------------------
* ``CF(tf)``: 1H: F0, E200, F1, F2-4H, ADX20, D50, STH; 4H: F0, E200, F1, F2-1D, ADX20, D50, STH; 1D: F0, E200, F1,
  ADX20, D50 (19 slots per side). ``c1_extras(tf)``: the rest of the MA200 grid that ST, PPST and PMAX also run:
  E200-4H, E200-1D and F2-1D on 1H, E200-1D on 4H.
* Every rule of this study is an event rule: the filter must allow the entry's side at its decision bar's close
  (``gate_entries``). It never closes a trade, and the exits (the opposite-event masks) are not filtered (reading 3).
  ``gate_entries``, ``gate_orders``, ``as_state_filter``, ``fill_masks`` and ``combine`` are study 2's own functions.
* ``available(tf)``: the filters of 5.3 defined on timeframe ``tf``, in the table's order (whether a row uses each is
  its own section's business). Only 1H, 4H and 1D exist (5.1).

The warm-up series (3.5)
------------------------
``series_of(name, tf)`` gives the (series, timeframe) pairs a filter reads, each series named as the first column of
the warm-up table of PREREG 3.5 (the words before its colon): E200 on a 4H row reads ("EMA(200)", "4H"), E200-1D on a
1H row ("EMA(200)", "1D"), STH on a 1H row ("ST (10, 3)", "4H"), D50 on any row ("EMA(50) of 1D", "1D"). F0 and LO
read nothing. F3 has no row there, because no row of this study reads it, and is refused. The close itself (D50's
decision close) is a raw price and has no warm-up.

Caching: each pair under ``("filter3", tf, {"name": name})``, each line (the volume included, a copy of the context's)
under ``("filter3_line", tf, {...})``, so that no key meets a rule module's own. Every array returned is read-only.
"""

from __future__ import annotations

import math
from typing import Dict, Tuple

import numpy as np

from . import tradeiq_ind as I
from . import tradeiq2_filters as F2
from . import tradeiq2_ind_coil as COIL
from . import tradeiq2_market as M2
from .tradeiq2_filters import as_state_filter, combine, fill_masks, gate_entries, gate_orders, htf_sides

__all__ = [
    "TIMEFRAMES", "FILTERS", "STUDY2", "NAMES", "SIDES", "CF_SETS", "C1_EXTRAS", "SERIES", "SCRIPTS",
    "allow", "allow_side", "CF", "c1_extras", "available", "series_of",
    "line_sides", "level_both", "ema_line", "adx_line", "rsi_line", "hma_line", "volume", "volume_sma", "direction",
    "fs_week", "as_state_filter", "gate_entries", "gate_orders", "fill_masks", "combine", "htf_sides",
]

NAN = math.nan
Pair = Tuple[np.ndarray, np.ndarray]

# ───────────────────────────── the plan's names and numbers ─────────────────────────────

TIMEFRAMES = ("1H", "4H", "1D")                       # 5.1: every script runs on these three

FILTERS = ("F0", "E200", "E200-4H", "E200-1D", "F1", "F2-4H", "F2-1D", "ADX20", "ADX20GE", "D50", "D50B", "D50C",
           "STH", "VOL", "O50", "HF200", "AG-PPST", "AG-PMAX", "AG-ST", "FS", "FR")    # 5.3's table, in its order
STUDY2 = F2.FILTERS                                   # F0, F1, F2-4H, F2-1D, F3, LO, FR, FS: study 2's, unchanged
NAMES = FILTERS + tuple(n for n in STUDY2 if n not in FILTERS)    # every name ``allow`` takes (adds F3 and LO)
SIDES = ("LS", "LO")                                  # 5.3: a row is LS (both sides) or LO (long only)

EMA_LEN = 200                                         # 5.3 E200, E200-4H, E200-1D: EMA(200) of the close
E200_OF = {"E200-4H": "4H", "E200-1D": "1D"}          # the higher bar each one reads
E200_ALLOWED = {"1H": ("E200-4H", "E200-1D"), "4H": ("E200-1D",), "1D": ()}   # 5.3: only higher bars
ADX_DI, ADX_LEN, ADX_LEVEL = 14, 14, 20.0             # 5.3 ADX20 / ADX20GE: ADX(14, 14) against 20 (reading 5)
D50_LEN = 50                                          # 5.3 D50, D50B, D50C: EMA(50) of the 1D close (reading 6)
DAILY = ("D50", "D50B", "D50C")
STH_OF = {"1H": "4H", "4H": "1D"}                     # 5.3 STH: the higher bar of each timeframe; none for 1D
VOL_LEN = 20                                          # 5.3 VOL: SMA(20) of volume, the bar included
RSI_LEN, RSI_LEVEL = 14, 50.0                         # 5.3 O50: RSI(14) of the close against 50
HMA_LEN = 200                                         # 5.3 HF200: HMA(200) of the close
AG_OF = {"AG-PPST": "PPST", "AG-PMAX": "PMAX", "AG-ST": "ST"}     # 5.3: the script whose direction each one reads
SCRIPTS = ("ST", "PPST", "PMAX")                      # the ports ``direction`` reads

ST_INPUTS = {"periods": 10, "src": "hl2", "multiplier": 3.0, "change_atr": True}              # 6.1
PPST_INPUTS = {"prd": 2, "factor": 3.0, "pd": 10, "ties": "strict"}                            # 6.2, reading 14
PMAX_INPUTS = {"src": "hl2", "periods": 10, "multiplier": 3.0, "mav": "EMA", "length": 10, "change_atr": True,
               "ema_seed": "first"}                                                            # 6.5, readings 15, 21

CF_SETS: Dict[str, Tuple[str, ...]] = {               # 5.4: every script's main rule, both sides, each of these
    "1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"),
    "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"),
    "1D": ("F0", "E200", "F1", "ADX20", "D50"),
}
C1_EXTRAS: Dict[str, Tuple[str, ...]] = {             # 5.4 (C1): the rest of the MA200 grid of ST, PPST and PMAX
    "1H": ("E200-4H", "E200-1D", "F2-1D"),
    "4H": ("E200-1D",),
    "1D": (),
}

SERIES: Dict[str, str] = {                            # 3.5's warm-up table: the series each filter reads
    "E200": "EMA(200)", "E200-4H": "EMA(200)", "E200-1D": "EMA(200)",
    "F1": "SMA(200)", "F2-4H": "SMA(200)", "F2-1D": "SMA(200)",
    "ADX20": "ADX(14, 14)", "ADX20GE": "ADX(14, 14)",
    "D50": "EMA(50) of 1D", "D50B": "EMA(50) of 1D", "D50C": "the slope of that EMA(50)",
    "STH": "ST (10, 3)", "AG-ST": "ST (10, 3)", "AG-PPST": "PPST", "AG-PMAX": "PMAX",
    "VOL": "SMA(20) of volume", "O50": "RSI(14)", "HF200": "HMA(200)",
    "FS": "study 2's dashboard", "FR": "study 2's ribbon",
}


# ───────────────────────────── which filter exists where ─────────────────────────────

def _defined(name: str, tf: str) -> bool:
    """Whether 5.3 defines filter ``name`` on rows of timeframe ``tf`` (a known name and timeframe)."""
    if name in E200_OF:
        return name in E200_ALLOWED[tf]
    if name in F2.F2_OF:
        return name in F2.F2_ALLOWED[tf]
    if name == "STH":
        return tf in STH_OF
    return True


def _check(tf: str, name: str) -> None:
    if tf not in TIMEFRAMES:
        raise ValueError(f"{tf}: not a timeframe of this study (PREREG 5.1: {', '.join(TIMEFRAMES)})")
    if name not in NAMES:
        raise ValueError(f"{name}: not a filter of PREREG 5.3 ({', '.join(FILTERS)}; also study 2's F3 and LO)")
    if not _defined(name, tf):
        raise ValueError(f"{name} is not a filter of {tf} rows (PREREG 5.3: it reads only a timeframe above that of "
                         f"its rows; the filters of {tf} rows are {', '.join(available(tf))})")


def available(tf: str) -> Tuple[str, ...]:
    """The filters of 5.3 defined on rows of timeframe ``tf``, in the table's order."""
    if tf not in TIMEFRAMES:
        raise ValueError(f"{tf}: not a timeframe of this study (PREREG 5.1: {', '.join(TIMEFRAMES)})")
    return tuple(n for n in FILTERS if _defined(n, tf))


def CF(tf: str) -> Tuple[str, ...]:
    """The common filter set of the rows of timeframe ``tf`` (5.4)."""
    if tf not in CF_SETS:
        raise ValueError(f"{tf}: not a timeframe of this study (PREREG 5.1: {', '.join(TIMEFRAMES)})")
    return CF_SETS[tf]


def c1_extras(tf: str) -> Tuple[str, ...]:
    """The C1 extras of ST, PPST and PMAX on timeframe ``tf`` (5.4): the MA200 grid beyond CF."""
    if tf not in C1_EXTRAS:
        raise ValueError(f"{tf}: not a timeframe of this study (PREREG 5.1: {', '.join(TIMEFRAMES)})")
    return C1_EXTRAS[tf]


def _read_tf(name: str, tf: str) -> str:
    """The timeframe whose bars filter ``name`` reads on a ``tf`` row."""
    if name in E200_OF:
        return E200_OF[name]
    if name in F2.F2_OF:
        return F2.F2_OF[name]
    if name in DAILY:
        return "1D"
    if name == "STH":
        return STH_OF[tf]
    if name == "FR":
        return F2.RIBBON_TF[tf]
    return tf


def series_of(name: str, tf: str) -> Tuple[Tuple[str, str], ...]:
    """The (series, timeframe) pairs filter ``name`` reads on a ``tf`` row, each series named as in the warm-up table
    of PREREG 3.5. F0 and LO read none; F3 is refused (no row of this study reads it, and 3.5 gives it no warm-up)."""
    _check(tf, name)
    if name in ("F0", "LO"):
        return ()
    if name not in SERIES:
        raise ValueError(f"{name}: no row of this study reads it, so PREREG 3.5 gives it no warm-up series")
    return ((SERIES[name], _read_tf(name, tf)),)


# ───────────────────────────── sides of a line (5.2) ─────────────────────────────

def _ro(a: np.ndarray) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _pair(al, ash, n: int) -> Pair:
    """Two fresh read-only bool arrays of ``n`` values."""
    al, ash = np.array(al, dtype=bool), np.array(ash, dtype=bool)
    if al.shape != (n,) or ash.shape != (n,):
        raise AssertionError(f"filter masks of shapes {al.shape} / {ash.shape} for {n} bars")
    return _ro(al), _ro(ash)


def line_sides(x, line) -> Pair:
    """(x > line, x < line), both strict: a value exactly on its line allows neither side, and so does a NaN on
    either side (5.2). ``line`` may be one number (a level)."""
    x, y = np.asarray(x, np.float64), np.asarray(line, np.float64)
    with np.errstate(invalid="ignore"):
        return x > y, x < y


def level_both(x, level: float, inclusive: bool = False) -> Pair:
    """Both sides where x is above ``level`` (at or above it when ``inclusive``), neither elsewhere or where x is NaN:
    ADX20 and ADX20GE, which allow both sides or none (VOL does the same against its mean, with ``line_sides``)."""
    x = np.asarray(x, np.float64)
    with np.errstate(invalid="ignore"):
        ok = x >= level if inclusive else x > level
    return ok, ok.copy()


# ───────────────────────────── the lines, cached in the context ─────────────────────────────

def _line(ctx: M2.Context, tf: str, params: dict, fn) -> np.ndarray:
    """A float line per bar of ``ctx.bars(tf)``, computed once by ``fn()`` and kept read-only."""
    def make():
        a = np.array(fn(), dtype=np.float64)
        if a.shape != (len(ctx.bars(tf)),):
            raise AssertionError(f"{params}: {a.shape} values for {len(ctx.bars(tf))} {tf} bars")
        return _ro(a)
    return ctx.get("filter3_line", tf, params, make)


def ema_line(ctx: M2.Context, tf: str, n: int) -> np.ndarray:
    """EMA(n) of the close of ``tf``, seeded with the first value (5.2; ``tradeiq_ind.ema(seed="first")``)."""
    return _line(ctx, tf, {"line": "EMA", "n": int(n), "seed": "first"},
                 lambda: I.ema(ctx.bars(tf).c, int(n), seed="first"))


def adx_line(ctx: M2.Context, tf: str) -> np.ndarray:
    """ADX(14, 14) of ``tf``, study 2's reconciled DMI port (``tradeiq2_ind_coil.adx``; 5.3, reading 5)."""
    def make():
        b = ctx.bars(tf)
        return COIL.adx(b.h, b.l, b.c, ADX_DI, ADX_LEN)
    return _line(ctx, tf, {"line": "ADX", "di": ADX_DI, "adx": ADX_LEN}, make)


def rsi_line(ctx: M2.Context, tf: str) -> np.ndarray:
    """RSI(14) of the close of ``tf`` (``tradeiq_ind.rsi``; 5.3 O50)."""
    return _line(ctx, tf, {"line": "RSI", "n": RSI_LEN}, lambda: I.rsi(ctx.bars(tf).c, RSI_LEN))


def hma_line(ctx: M2.Context, tf: str) -> np.ndarray:
    """HMA(200) of the close of ``tf``: ``tradeiq_ind.hma(close, 200)``, which is WMA(2 x WMA(close, 100) -
    WMA(close, 200), 14) (5.3 HF200)."""
    return _line(ctx, tf, {"line": "HMA", "n": HMA_LEN}, lambda: I.hma(ctx.bars(tf).c, HMA_LEN))


def _check_volume_source(ctx: M2.Context) -> None:
    """Refuse a BTC context whose ``volume`` would reach the Binance klines by any path but the shim's (2.3, 3.3, 4.1).
    Study 2's ``Context.volume`` calls ``ctx._binance(tf)``. The shim's ``Context3._binance`` reads the klines ``load3``
    set (``binance_volume3``). Study 2's own ``Context._binance``, kept by a plain ``tradeiq2_market.Context`` and by
    every subclass that does not replace it, would load them with study 1's loader (without 2.3's last_day) whenever
    the market holds none, outside the shim's guard; any other ``_binance`` is unknown here. Both are refused before
    anything is read. A context that brings its own ``volume`` (a test's) answers for it."""
    if not str(ctx.symbol).startswith("BTC") or type(ctx).volume is not M2.Context.volume:
        return
    from . import tradeiq3_market as T3          # the shim, imported only for this check
    if type(ctx)._binance is not T3.Context3._binance:
        raise TypeError(f"{ctx.symbol}: VOL reads BTC's Binance volume through the shim's Context3 (PREREG 2.3, 4.1); "
                        f"this {type(ctx).__name__} would reach it through another _binance (study 2's loads the "
                        "klines with study 1's loader, outside the shim's guard, 3.3)")


def volume(ctx: M2.Context, tf: str) -> np.ndarray:
    """The volume 2.3 assigns, ``ctx.volume(tf)``, as a read-only float copy cached with the lines: tick volume on gold
    and the claim markets, Binance BTCUSDT on BTC from the klines the shim's ``Context3`` reads (any other path to them
    is refused first, ``_check_volume_source``). The copy keeps a caller from writing into the bars' own tick volume:
    on gold ``ctx.volume(tf)`` is ``ctx.bars(tf).vol`` itself, which every other volume series reads too."""
    _check_volume_source(ctx)
    return _line(ctx, tf, {"line": "volume"}, lambda: ctx.volume(tf))


def volume_sma(ctx: M2.Context, tf: str) -> np.ndarray:
    """SMA(20) of the volume of ``tf`` (``volume``), the bar included (5.3 VOL)."""
    return _line(ctx, tf, {"line": "volume SMA", "n": VOL_LEN}, lambda: I.sma(volume(ctx, tf), VOL_LEN))


def _st(b) -> Tuple[np.ndarray, np.ndarray]:
    from . import tradeiq3_ind_st as ST
    out = ST.st(b.o, b.h, b.l, b.c, **ST_INPUTS)
    return out["trend"], out["line"]


def _ppst(b) -> Tuple[np.ndarray, np.ndarray]:
    from . import tradeiq3_ind_ppst as PP
    out = PP.ppst(b.o, b.h, b.l, b.c, **PPST_INPUTS)
    return out["trend"], out["tsl"]


def _pmax(b) -> Tuple[np.ndarray, np.ndarray]:
    from . import tradeiq3_ind_pmax as PM
    out = PM.pmax(b.o, b.h, b.l, b.c, **PMAX_INPUTS)
    return out["dir"], out["pmax"]


_PORTS = {"ST": _st, "PPST": _ppst, "PMAX": _pmax}


def direction(ctx: M2.Context, tf: str, script: str) -> np.ndarray:
    """The direction of ``script`` (ST, PPST or PMAX; port A with the plan's inputs) per bar of ``tf``: +1.0 up, -1.0
    down, NaN where the script's line does not exist yet (the module docstring: a direction with no line is a value
    that does not exist)."""
    if script not in _PORTS:
        raise ValueError(f"{script}: one of {', '.join(SCRIPTS)}")

    def make():
        d, line = _PORTS[script](ctx.bars(tf))
        d, line = np.asarray(d, np.float64), np.asarray(line, np.float64)
        if not np.isin(d, (1.0, -1.0)).all():
            raise AssertionError(f"{script}: a direction other than +1 / -1")
        return np.where(np.isfinite(line), d, NAN)
    return _line(ctx, tf, {"line": "direction", "script": script}, make)


def fs_week(ctx: M2.Context, tf: str) -> np.ndarray:
    """Per bar of ``tf``: the index of the weekly bar (``ctx.bars("1W")``, study 2's) whose values FS's dashboard reads
    at the bar's close, the last one closed by then (``htf_at``'s rule, as ``tradeiq2_ind_msd.structure_dashboard``
    reads its rows; -1 before the first). FS has the same weekly input in two markets only on the bars where this
    index is the same (the module docstring, 5.2: FS's weekly row): a truncation test compares FS there."""
    _check(tf, "FS")

    def make():
        return _ro(np.searchsorted(ctx.bars("1W").tc, ctx.bars(tf).tc, side="right").astype(np.int64) - 1)
    return ctx.get("filter3_line", tf, {"line": "FS week"}, make)


# ───────────────────────────── the filters of 5.3 ─────────────────────────────

def _daily(ctx: M2.Context, tf: str, up, dn) -> Pair:
    """Per bar of ``tf``, the 1D booleans ``up`` / ``dn`` of the last closed 1D bar; on 1D rows the bar itself."""
    if tf == "1D":
        return np.asarray(up, bool), np.asarray(dn, bool)
    return htf_sides(ctx.bars("1D"), ctx.bars(tf), up, dn)


def e200(ctx: M2.Context, tf: str) -> Pair:
    return line_sides(ctx.bars(tf).c, ema_line(ctx, tf, EMA_LEN))


def e200_htf(ctx: M2.Context, tf: str, name: str) -> Pair:
    """E200-4H / E200-1D: the last closed higher bar's close against its own EMA(200), as study 2's F2."""
    htf = E200_OF[name]
    hb = ctx.bars(htf)
    up, dn = line_sides(hb.c, ema_line(ctx, htf, EMA_LEN))
    return htf_sides(hb, ctx.bars(tf), up, dn)


def adx20(ctx: M2.Context, tf: str, inclusive: bool = False) -> Pair:
    return level_both(adx_line(ctx, tf), ADX_LEVEL, inclusive)


def d50(ctx: M2.Context, tf: str) -> Pair:
    """Reading (a): the decision close against the EMA(50) of the last closed 1D bar (on 1D: of the bar itself)."""
    e = ema_line(ctx, "1D", D50_LEN)
    if tf == "1D":
        return line_sides(ctx.bars("1D").c, e)
    b = ctx.bars(tf)
    return line_sides(b.c, M2.htf_at(ctx.bars("1D"), e, b, NAN))


def d50b(ctx: M2.Context, tf: str) -> Pair:
    """Reading (b): the last closed 1D bar's close against its own EMA(50)."""
    return _daily(ctx, tf, *line_sides(ctx.bars("1D").c, ema_line(ctx, "1D", D50_LEN)))


def d50c(ctx: M2.Context, tf: str) -> Pair:
    """Reading (c): the EMA(50) of the last closed 1D bar against that of the 1D bar before it (none on the first)."""
    e = ema_line(ctx, "1D", D50_LEN)
    return _daily(ctx, tf, *line_sides(e, I.hist(e, 1)))


def sth(ctx: M2.Context, tf: str) -> Pair:
    """The Supertrend (10, 3) direction of the last closed higher bar (4H for 1H rows, 1D for 4H rows)."""
    htf = STH_OF[tf]
    d = direction(ctx, htf, "ST")
    return htf_sides(ctx.bars(htf), ctx.bars(tf), d == 1.0, d == -1.0)


def vol(ctx: M2.Context, tf: str) -> Pair:
    """The bar's volume above the SMA(20) of volume, the bar included: both sides, or neither."""
    up, _ = line_sides(volume(ctx, tf), volume_sma(ctx, tf))
    return up, up.copy()


def o50(ctx: M2.Context, tf: str) -> Pair:
    return line_sides(rsi_line(ctx, tf), RSI_LEVEL)


def hf200(ctx: M2.Context, tf: str) -> Pair:
    return line_sides(ctx.bars(tf).c, hma_line(ctx, tf))


def ag(ctx: M2.Context, tf: str, name: str) -> Pair:
    """AG-x: the direction of script x at the signal bar's close, on the same timeframe."""
    d = direction(ctx, tf, AG_OF[name])
    return d == 1.0, d == -1.0


def _build(ctx: M2.Context, tf: str, name: str) -> Pair:
    if name == "E200":
        return e200(ctx, tf)
    if name in E200_OF:
        return e200_htf(ctx, tf, name)
    if name in ("ADX20", "ADX20GE"):
        return adx20(ctx, tf, inclusive=name == "ADX20GE")
    if name == "D50":
        return d50(ctx, tf)
    if name == "D50B":
        return d50b(ctx, tf)
    if name == "D50C":
        return d50c(ctx, tf)
    if name == "STH":
        return sth(ctx, tf)
    if name == "VOL":
        return vol(ctx, tf)
    if name == "O50":
        return o50(ctx, tf)
    if name == "HF200":
        return hf200(ctx, tf)
    if name in AG_OF:
        return ag(ctx, tf, name)
    raise AssertionError(f"{name}: no builder")


def allow(ctx: M2.Context, tf: str, name: str) -> Pair:
    """(allow_long, allow_short) per bar of ``ctx.bars(tf)`` for filter ``name`` (the module docstring), known at
    each bar's close, read-only, cached in the context. Study 2's names go to ``tradeiq2_filters.allow`` unchanged."""
    _check(tf, name)

    def make():
        if name in STUDY2:
            return F2.allow(ctx, tf, name)
        al, ash = _build(ctx, tf, name)
        return _pair(al, ash, len(ctx.bars(tf)))
    return ctx.get("filter3", tf, {"name": name}, make)


def allow_side(ctx: M2.Context, tf: str, name: str, side: str = "LS") -> Pair:
    """The filter of a row of side ``side`` (5.3): LS takes ``allow`` as it is; LO allows no short."""
    if side not in SIDES:
        raise ValueError(f"{side}: a row's side is one of {', '.join(SIDES)} (PREREG 5.3)")
    al, ash = allow(ctx, tf, name)
    if side == "LS":
        return al, ash
    return al, _ro(np.zeros(len(ash), dtype=bool))
