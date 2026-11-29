"""
Pivot Point SuperTrend (LonesomeTheBlue, Pine v4; study 4, ``backtest_results/tradeiq_supertrend/PREREG.md`` 6.2):
the reconciliation of its two independent ports. The notes for readers are
``backtest_results/tradeiq_supertrend/porting/ppst.md``; the spec is ``survey/spec_ppst.md`` ("trap N" is a row of its
section 8).

* Port A, ``backtesting/research/tradeiq3_ind_ppst.py``: the production port (numpy and two numba loops); its own
  tests are ``test_tradeiq3_ind_ppst_a.py``.
* Port B, ``tests/tradeiq3_oracle_ppst.py``: the oracle, a bar-by-bar transcription in plain Python; its own tests are
  ``test_tradeiq3_ind_ppst_b.py``.

The two ports were given the same KEYS but chose their own names for the reading keywords. ``READING_MAP`` maps port
A's keywords and values to port B's. Port B has one value more: ``both_pivots="pl_ph"`` (both pivots of an outside
bar in turn, the low first), which no port A reading matches; its calls are not compared (it is no row's input and
port B's own tests check it against an independent formulation).

"Identical" (``identical``): the same keys in the same order, of the contract's dtypes and the same shapes; floats with
the same 64 bits wherever there is a number (0.0 and -0.0 are told apart) and NaN on the same bars; int8 and bool
exactly. No tolerance anywhere.

1. Real bars: the reconciliation of record (PREREG 3.3, 5.6; skipped when the tick store is absent). Every market's
   bars come through study 4's shim, ``tradeiq3_market.load3(symbol, end="2026-11-13")`` (the end is exclusive and
   is load3's own default before both freezes; nothing at or after 2026-11-13 00:00 UTC is loaded), then
   ``Context3(mk).bars(tf)``: XAUUSDm and BTCUSDm at 1H / 4H / 1D from each data start (gold 2016-01-03, BTC
   2018-01-01), and the 4H bars of the claim markets EURUSDm, GBPUSDm, USDJPYm and USTECm (PREREG 6.11) from their
   first store month. The volume is what ``Context3`` serves: every market's tick volume, and BTC's Binance volume
   from the klines ``load3`` sets (PREREG 2.3). The script reads no volume and no open; both volumes are passed as
   ``v`` to show it. Asserted:
   - every key bit for bit under the script's readings, and again under each alternative reading (the tie readings
     are the inputs of PREREG 5.6 / reading 14; the others are traps of the spec); with each volume source as ``v``,
     the same bits;
   - the event tables: every pivot (high or low, candidate bar, confirmation bar, value) and every flip (bar, side,
     the trailing line on that bar), identical;
   - removing later bars changes no earlier value (5.6's truncation check), both ports, at PREREG 7.5's cuts
     2024-01-01 and 2026-11-01;
   - the counts on PREREG 3.1's ``dv`` (2021-01-01 to 2026-11-13: the bars closing after 2021-01-01 00:00 whose fill
     comes before 2026-11-13 00:00, ``tradeiq_market.run``'s decision bars; on the claim markets the same span)
     equal to the values recorded, for both ports: buys and sells per year, pivots, bars with both pivots, and on
     gold and BTC the same under the three other tie readings. Counts only: no rule is run and no profit or loss
     is computed.
   Every real-bar check reports pass or fail only (``check``): never a value, a bar or a count outside ``dv``
   (PREREG 3.4; 11, item 9).
2. The mismatch the reconciliation found, by hand: a float NaN that the arithmetic produces (inf - inf after an
   overflow) is na in Pine; port B tested na as ``None`` only, so its ``max`` / ``min`` (l.40-41), ``nz`` and
   the centre's na test (l.26) took such a NaN for a number. Fixed in port B. It needs prices near the largest double
   (1e308), so no value of the study changes; random overflowing bars are compared too.
3. Every input of both ports' own tests run through the other port: each own test runs as written, while each of its
   calls to ``ppst`` is also made in the other port (with the reading keywords mapped) and compared bit for bit. At
   the reconciliation: 832 calls in port A's 103 test cases and 2,246 in port B's 67 (82 more, with port B's
   ``both_pivots="pl_ph"``, have no counterpart).
4. Synthetic bars: random series of eleven kinds (random walks, 0.01 / 0.5 / whole-number grids with ties, flat runs
   with zero ranges, constant markets, gaps, outside bars, spikes that cross the bands, prices near 1 where Up < 0,
   prices crossing 0 with pivots of exactly 0) with random inputs inside the script's ranges (l.6-8) and random
   readings; the hand-made bars of both ports' tests under every reading; closes set exactly on the levels the
   ratchet and the trend test compare (ties); short series; inputs at their bounds; volume (none, NaN, tick counts)
   that neither port reads; values that overflow to infinity.
5. The contract outside the values: keys, dtypes, signatures and defaults, the reading map, the inputs both refuse,
   inputs left alone.

Line numbers l.N are those of the plain-text copy of the owner's script (``textutil -convert txt``; third-party code,
cited, never copied). Run with NUMBA_CACHE_DIR set (port A's loops compile with ``cache=True``).

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_ppst.py
"""

from __future__ import annotations

import functools
import inspect
import itertools
import math
import os
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq3_ind_ppst as A
from backtesting.research import tradeiq3_market as T3

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_ppst as B  # noqa: E402
import test_tradeiq3_ind_ppst_a as TA  # noqa: E402  (port A's own tests: replayed in section 3; their bar builders)
import test_tradeiq3_ind_ppst_b as TB  # noqa: E402  (port B's own tests: likewise)

NAN = math.nan
GOLD, BTC = "XAUUSDm", "BTCUSDm"
SYMS = (GOLD, BTC)
CLAIMS = ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")            # PREREG 6.11: the claim markets, 4H (5.6)
MARKETS = SYMS + CLAIMS
TFS = ("1H", "4H", "1D")                                        # PREREG 6.2
SERIES = {**{s: TFS for s in SYMS}, **{s: ("4H",) for s in CLAIMS}}
# PREREG 2.1's first data: the store month load3 reads from (5.6: every port starts at the data start), and gold's
# and BTC's first M1 bar
DATA_START = {GOLD: "2016-01-01", BTC: "2018-01-01", "EURUSDm": "2017-11-01", "GBPUSDm": "2017-11-01",
              "USDJPYm": "2017-11-01", "USTECm": "2020-06-01"}
FIRST_BAR = {GOLD: "2016-01-03 23:00", BTC: "2018-01-01 00:00"}
REAL_END = "2026-11-13"                                         # exclusive: nothing at or after it is loaded
DV = ("2021-01-01", "2026-11-13")                               # PREREG 3.1's `dv`: the only window counted here
CUTS = ("2024-01-01", "2026-11-01")                             # PREREG 7.5's look-ahead cuts, inside `dv`
YEARS = tuple(range(2021, 2027))
INPUTS = ("prd", "factor", "pd")                                # l.6-8, the same names in both ports

# port A's reading keyword -> (port B's keyword, {port A's value: port B's value}); the first value is the default
READING_MAP = {
    "ties": ("ties", {"strict": "strict", "left": "left", "right": "right", "both": "both"}),                # trap 1
    "pivot_bar": ("pivot_at", {"confirmation": "confirmation", "candidate": "pivot"}),                     # traps 2, 13
    "lastpp": ("both_pivots", {"ph": "ph", "pl": "pl", "both": "ph_pl"}),                                    # trap 3
    "centre_formula": ("centre_formula", {"script": "script", "step": "step", "weights": "weights"}),        # trap 5
    "bands_centre": ("band_centre", {"current": "current", "previous": "previous"}),                         # trap 6
    "ratchet": ("ratchet_nz", {"script": False, "nz": True}),                                                # trap 7
    "trend_bands": ("trend_bands", {"previous": "previous", "current": "current"}),                          # trap 8
    "trend_test": ("trend_rule", {"script": "script", "conditioned": "conditioned"}),                        # trap 8
    "line_bands": ("tsl_bands", {"current": "current", "previous": "previous"}),                             # trap 10
    "start_window": ("pivot_window", {"full": "full", "short": "short"}),                                    # trap 16
}
B_ONLY = {"both_pivots": ("pl_ph",)}                            # port B's values without a port A counterpart
ALTERNATIVES = [(k, v) for k, vals in A.READINGS.items() for v in vals[1:]]

# Recorded over `dv` (see the module docstring), both ports equal. Gold and BTC: recorded at the draft reconciliation
# (29 Nov 2026, on study 2's loader bars) and unchanged at the reconciliation of record on load3's bars. The claim
# markets: recorded at the reconciliation of record, on load3's 4H bars of the same span. Per symbol and timeframe:
# bars; buys per year 2021 .. 2026; sells per year (a bar counts in the year its period ends in, its close minus one
# second; 2026 ends on 13 November); pivot highs; pivot lows (each on its confirmation bar); bars with both.
_DV_COUNTS = {
    ("XAUUSDm", "1H"): (34626, (45, 51, 49, 49, 45, 42), (45, 51, 50, 48, 46, 42), 4631, 4683, 182),
    ("XAUUSDm", "4H"): (9368, (11, 16, 11, 13, 12, 11), (11, 16, 11, 14, 12, 11), 1349, 1357, 173),
    ("XAUUSDm", "1D"): (1512, (3, 2, 3, 0, 1, 1), (2, 2, 3, 1, 0, 2), 202, 198, 10),
    ("BTCUSDm", "1H"): (51235, (59, 63, 73, 69, 74, 58), (60, 63, 72, 69, 74, 59), 7233, 7210, 276),
    ("BTCUSDm", "4H"): (12815, (17, 15, 16, 17, 21, 13), (18, 15, 16, 17, 20, 14), 1842, 1818, 105),
    ("BTCUSDm", "1D"): (2136, (2, 3, 4, 3, 2, 3), (3, 3, 3, 3, 3, 3), 295, 299, 23),
    ("EURUSDm", "4H"): (9419, (12, 12, 15, 12, 15, 12), (12, 12, 15, 13, 14, 13), 1306, 1321, 105),
    ("GBPUSDm", "4H"): (9434, (12, 11, 15, 13, 16, 11), (12, 12, 14, 14, 15, 12), 1304, 1332, 79),
    ("USDJPYm", "4H"): (9431, (16, 12, 14, 13, 16, 11), (15, 13, 14, 13, 15, 11), 1321, 1316, 116),
    ("USTECm", "4H"): (9191, (16, 14, 17, 17, 14, 12), (16, 15, 16, 18, 14, 11), 1280, 1285, 129),
}
# The bars that close inside (2021-01-01 00:00, 2026-11-13 00:00) but are not `dv` decision bars, because no M1 bar
# lies between their close and the cut, so their fill would come after it. Only USTECm 4H has one: its store holds no
# M1 bar from 2026-11-12 00:00 to the cut, so the 4H bar of 2026-11-11 20:00 closes at 2026-11-12 00:00 and would
# fill after 2026-11-13 00:00 (recorded at the reconciliation of record). Every other series: none.
_DV_EDGE = {("USTECm", "4H"): 1}
# The other tie readings over `dv` (trap 1; PREREG 5.6, reading 14): pivot highs, pivot lows, flips, and the flips
# (bar and side) not shared with the strict reading. Where a reading adds no pivot it changes nothing at all.
_DV_TIES = {
    ("XAUUSDm", "1H"): {"left": (4634, 4687, 563, 0), "right": (4635, 4686, 563, 2), "both": (4638, 4690, 563, 2)},
    ("XAUUSDm", "4H"): {t: (1349, 1357, 149, 0) for t in ("left", "right", "both")},
    ("XAUUSDm", "1D"): {t: (202, 198, 20, 0) for t in ("left", "right", "both")},
    ("BTCUSDm", "1H"): {"left": (7234, 7211, 793, 0), "right": (7234, 7210, 793, 0), "both": (7235, 7211, 793, 0)},
    ("BTCUSDm", "4H"): {t: (1842, 1818, 199, 0) for t in ("left", "right", "both")},
    ("BTCUSDm", "1D"): {t: (295, 299, 35, 0) for t in ("left", "right", "both")},
}


# ───────────────────────────── comparison helpers ─────────────────────────────

def same_floats(a, b) -> bool:
    """Bit for bit: float64, the same shape, NaN in the same places and the same 64 bits wherever there is a number
    (which also tells 0.0 from -0.0)."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype != np.float64 or b.dtype != np.float64 or a.shape != b.shape:
        return False
    na = np.isnan(a)
    return bool(np.array_equal(na, np.isnan(b)) and np.array_equal(a[~na].view(np.int64), b[~na].view(np.int64)))


def identical(x, y) -> list:
    """The keys on which two outputs of the contract differ (empty: identical): both have exactly ``A.KEYS`` in that
    order, each of the contract's dtype and the same shape; floats bit for bit (``same_floats``), the others exactly."""
    if tuple(x) != A.KEYS or tuple(y) != A.KEYS:
        return ["keys"]
    bad = []
    for k in A.KEYS:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if a.dtype != A.DTYPES[k] or b.dtype != A.DTYPES[k] or a.shape != b.shape:
            bad.append(k)
        elif a.dtype.kind == "f":
            if not same_floats(a, b):
                bad.append(k)
        elif not np.array_equal(a, b):
            bad.append(k)
    return bad


def first_differences(x, y, k, n=3):
    a, b = np.asarray(x[k]), np.asarray(y[k])
    if a.shape != b.shape or a.dtype != b.dtype:
        return [("shape / dtype", a.shape, a.dtype.str, b.shape, b.dtype.str)]
    if a.dtype.kind == "f":
        i = np.flatnonzero((a.view(np.int64) != b.view(np.int64)) & ~(np.isnan(a) & np.isnan(b)))
    else:
        i = np.flatnonzero(a != b)
    return [(int(j), a[j].item(), b[j].item()) for j in i[:n]]


def assert_identical(x, y, what):
    bad = identical(x, y)
    assert not bad, (what, bad, {k: first_differences(x, y, k) for k in bad if k != "keys"})


def to_b(kw):
    """Port A's keywords as port B's (inputs and unknown keywords pass unchanged); None when a value has no
    counterpart."""
    out = {}
    for k, v in kw.items():
        if k in READING_MAP:
            name, values = READING_MAP[k]
            if not isinstance(v, str) or v not in values:
                return None
            out[name] = values[v]
        else:
            out[k] = v
    return out


B_TO_A = {name: (k, {bv: av for av, bv in values.items()}) for k, (name, values) in READING_MAP.items()}


def to_a(kw):
    """Port B's keywords as port A's; None when a value has no counterpart (``both_pivots="pl_ph"``)."""
    out = {}
    for k, v in kw.items():
        if k in B_TO_A:
            name, values = B_TO_A[k]
            if k == "ratchet_nz":
                if not isinstance(v, (bool, np.bool_)):
                    return None
                v = bool(v)
            elif not isinstance(v, str):
                return None
            if v not in values:
                return None
            out[name] = values[v]
        else:
            out[k] = v
    return out


def both_ports(bars, **kw):
    """Port A with port A's keywords ``kw`` and port B with the same readings in its own names."""
    kb = to_b(kw)
    assert kb is not None, kw
    return A.ppst(*bars, **kw), B.ppst(*bars, **kb)


def pivot_rows_a(out, prd=2):
    """Port A's pivot table as port B's rows: (kind, candidate bar, confirmation bar, value bits)."""
    ev = A.pivot_events(out, prd)
    return [("H" if s == 1 else "L", int(b), int(cb), int(np.float64(v).view(np.int64)))
            for s, b, cb, v in zip(ev["side"], ev["bar"], ev["confirm_bar"], ev["value"])]


def pivot_rows_b(out, prd=2):
    return [(kind, int(b), int(cb), int(np.float64(v).view(np.int64))) for kind, b, cb, v in B.pivot_events(out, prd)]


def flip_rows_a(out):
    ev = A.flip_events(out)
    return [(int(b), int(s), int(np.float64(x).view(np.int64))) for b, s, x in zip(ev["bar"], ev["side"], ev["tsl"])]


def flip_rows_b(out):
    return [(int(b), int(s), int(np.float64(x).view(np.int64))) for b, s, x in B.flip_events(out)]


def flip_set(out, mask):
    """The flips on the bars of ``mask``: {(bar, side)}."""
    return {(int(i), int(out["trend"][i])) for i in np.flatnonzero(out["change"] & mask)}


def year_of(tc) -> np.ndarray:
    """The UTC year a bar's period ends in (its close minus one second): a bar closing at 00:00 on 1 January counts
    in the year before."""
    return (np.asarray(tc, np.int64) - 1).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970


def dv_counts(out, b) -> tuple:
    """The recorded tuple of ``_DV_COUNTS`` for one output on one series' `dv` bars."""
    dv, yr = b.dv, year_of(b.tc)
    return (int(dv.sum()), tuple(int((out["buy"] & dv & (yr == y)).sum()) for y in YEARS),
            tuple(int((out["sell"] & dv & (yr == y)).sum()) for y in YEARS),
            int((~np.isnan(out["ph"]) & dv).sum()), int((~np.isnan(out["pl"]) & dv).sum()),
            int((~np.isnan(out["ph"]) & ~np.isnan(out["pl"]) & dv).sum()))


# ───────────────────────────── 1. the real bars (to 2026-11-13) ─────────────────────────────

def check(ok, what) -> None:
    """One check on the real bars, reported as pass or fail only (PREREG 3.4; 11, item 9): ``what`` names the series,
    the reading and the keys, and holds no value, bar or count outside `dv`. (A bare ``assert`` on an expression with
    arrays in it would let pytest print them, from the data start, when it fails.)"""
    if not bool(ok):
        pytest.fail(f"real bars, failed: {what}", pytrace=False)


def check_identical(x, y, what) -> None:
    """``identical`` on the real bars: pass or fail, with the names of the keys that differ only."""
    bad = identical(x, y)
    check(not bad, (what, "keys that differ", bad))


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """Per market: its bars from its data start to 2026-11-13 00:00 UTC (exclusive), through the shim,
    ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars`` (gold and BTC 1H / 4H / 1D, the
    claim markets 4H), with the `dv` mask, the volumes ``Context3`` serves (``vols``: every market's tick volume, and
    for BTC the Binance volume of the klines ``load3`` set, PREREG 2.3) and both ports' outputs under the script's
    readings. Only the arrays the tests read are kept; the M1 bars are released as soon as the bars are built."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache = {}

    def get(symbol):
        if symbol in cache:
            return cache[symbol]
        with pytest.MonkeyPatch.context() as mp:
            mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
            start = DATA_START[symbol]
            months = store.available_months(symbol)
            if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                pytest.skip(f"the tick store of {symbol} is not on this machine")
            try:
                mk = T3.load3(symbol, end=REAL_END)
            except FileNotFoundError:
                pytest.skip(f"the store or the Binance klines of {symbol} are not complete on this machine")
            ctx = T3.Context3(mk)
            end_s, dv0 = T3.s_of(REAL_END), T3.s_of(DV[0])
            iz = int(np.searchsorted(mk.t, end_s, side="left"))      # the first M1 bar at or after the window end
            bars = {}
            for tf in SERIES[symbol]:
                b = ctx.bars(tf)
                vols = {"tick": np.asarray(ctx.volume(tf, source="tick"), np.float64).copy()}
                if symbol == BTC:                                     # the default source: load3's klines
                    vols["binance"] = np.asarray(ctx.volume(tf), np.float64).copy()
                bars[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), ex=b.ex.copy(), o=b.o.copy(), h=b.h.copy(),
                              l=b.l.copy(), c=b.c.copy(), vols=vols, complete=b.complete.copy())
                bars[tf].dv = (bars[tf].tc > dv0) & (bars[tf].ex < iz)
            info = dict(start=start, shim_start=T3.DATA_START[symbol], mk_end_s=int(mk.end_s),
                        m1_first=int(mk.t[0]), m1_last=int(mk.t[-1]), n_m1=len(mk.t), iz=iz, end_s=end_s, dv0=dv0,
                        klines=None if mk.klines is None else dict(mk.klines))
            del ctx, mk
        for b in bars.values():
            b.ohlc = (b.o, b.h, b.l, b.c)
            b.a = A.ppst(*b.ohlc)
            b.b = B.ppst(*b.ohlc)
        cache[symbol] = NS(bars=bars, **info)
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_come_from_the_shim_and_nothing_at_or_after_2026_11_13_is_loaded(symbol, real):
    """load3's market (PREREG 3.3, 5.6): from the data start of PREREG 2.1 (gold's and BTC's first M1 bar, the claim
    markets' first store month) to 2026-11-13 00:00 UTC, exclusive; BTC's klines set by load3 (2.3); complete,
    finite bars; every volume source finite, and BTC's two different. `dv` is the bars closing inside (2021-01-01
    00:00, 2026-11-13 00:00) whose fill comes before the cut: all of them but those of ``_DV_EDGE``."""
    data = real(symbol)
    check(CLAIMS == T3.CLAIM_SYMBOLS and data.shim_start == data.start and data.mk_end_s == data.end_s,
          (symbol, "the shim's claim markets, data start and load end"))
    check(data.m1_last + 60 <= data.end_s and data.iz == data.n_m1, (symbol, "the last M1 bar ends by the cut"))
    a = T3.s_of(data.start)
    if symbol in FIRST_BAR:
        check(data.m1_first == T3.s_of(FIRST_BAR[symbol]), (symbol, "the first M1 bar"))
    else:
        check(a <= data.m1_first < a + 31 * 86400, (symbol, "the first M1 bar lies in the first store month"))
    check((data.klines is not None) == (symbol == BTC), (symbol, "BTC's klines set by load3, and no one else's"))
    for tf, b in data.bars.items():
        check(int(b.tc[-1]) <= data.end_s and bool(b.complete.all()), (symbol, tf, "complete bars"))
        check(np.isfinite(np.c_[b.o, b.h, b.l, b.c]).all() and len(b.c) > 2700, (symbol, tf, "finite bars"))
        check(set(b.vols) == ({"tick", "binance"} if symbol == BTC else {"tick"}), (symbol, tf, "volume sources"))
        for source, v in b.vols.items():
            check(v.shape == b.c.shape and np.isfinite(v).all() and (v >= 0).all(), (symbol, tf, source, "volume"))
        if symbol == BTC:
            check(not np.array_equal(b.vols["binance"], b.vols["tick"]), (symbol, tf, "two volume sources"))
        inside = (b.tc > data.dv0) & (b.tc < data.end_s)
        edge = np.flatnonzero(inside & ~b.dv)               # inside the span, but their fill would come after the cut
        check(not (b.dv & ~inside).any() and (len(edge) == 0 or edge[0] > np.flatnonzero(b.dv)[-1]),
              (symbol, tf, "dv: the bars inside the span, but for the last ones whose fill would follow the cut"))
        check(len(edge) == _DV_EDGE.get((symbol, tf), 0), (symbol, tf, "dv's edge bars"))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_every_key_bit_for_bit(symbol, real):
    """The script's readings: every key on every bar from the data start. The volume is not read: each volume
    source ``Context3`` serves (the tick volume; for BTC also the Binance volume of load3's klines) as ``v`` changes
    no bit in either port."""
    data = real(symbol)
    for tf, b in data.bars.items():
        check_identical(b.a, b.b, (symbol, tf))
        check(b.a["change"].sum() > 30 and (~np.isnan(b.a["ph"])).sum() > 300, (symbol, tf, "events exist"))
        for source, v in b.vols.items():
            check_identical(A.ppst(*b.ohlc, v), b.a, (symbol, tf, f"A with the {source} volume"))
            check_identical(B.ppst(*b.ohlc, v=v), b.b, (symbol, tf, f"B with the {source} volume"))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_every_reading_bit_for_bit(symbol, real):
    """Each alternative reading of port A, and the same reading in port B's names: every key on every bar. The tie
    readings are inputs of rows (PREREG 5.6); the others are the spec's traps (the look-ahead one included: it is
    still a well-defined computation). The claim markets' rows read the script's readings only (6.11); every
    alternative is compared there too."""
    data = real(symbol)
    for tf, b in data.bars.items():
        for k, v in ALTERNATIVES:
            ra, rb = both_ports(b.ohlc, **{k: v})
            check_identical(ra, rb, (symbol, tf, k, v))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_event_tables_are_identical(symbol, real):
    """Spec 9's event tables: every pivot (kind, candidate bar, confirmation bar, value) and every flip (bar, side,
    the trailing line where the script draws its label, l.54-55), each port's own table function on its own output.
    The flips alternate, starting with a sell (the trend starts at +1, trap 9)."""
    data = real(symbol)
    for tf, b in data.bars.items():
        pa, pb = pivot_rows_a(b.a), pivot_rows_b(b.b)
        n_pivots = int((~np.isnan(b.a["ph"])).sum() + (~np.isnan(b.a["pl"])).sum())
        check(pa == pb and len(pa) == n_pivots, (symbol, tf, "the pivot tables"))
        check(all(cb - bar == 2 for _, bar, cb, _ in pa), (symbol, tf, "each pivot confirmed 2 bars later"))
        fa, fb = flip_rows_a(b.a), flip_rows_b(b.b)
        check(fa == fb, (symbol, tf, "the flip tables"))
        sides = [s for _, s, _ in fa]
        check(sides and sides[0] == -1 and all(x != y for x, y in zip(sides, sides[1:])),
              (symbol, tf, "the flips alternate from a sell"))
        check(np.array_equal(b.a["change"], b.a["buy"] | b.a["sell"]), (symbol, tf, "change is buy or sell"))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_removing_later_bars_changes_no_earlier_value(symbol, real):
    """PREREG 5.6's truncation check on the real bars, both ports, the script's readings: the series cut after its
    last bar that closes at or before each of PREREG 7.5's look-ahead cuts (2024-01-01 and 2026-11-01, both inside
    `dv`) gives, on every bar it keeps, the bits of the full series."""
    data = real(symbol)
    for tf, b in data.bars.items():
        for cut in CUTS:
            k = int(np.searchsorted(b.tc, T3.s_of(cut), side="right"))
            check(0 < k < len(b.c) and b.dv[k - 1], (symbol, tf, cut, "the cut lies inside dv"))
            part = tuple(x[:k] for x in b.ohlc)
            for name, port, full in (("A", A, b.a), ("B", B, b.b)):
                check_identical(port.ppst(*part), {key: x[:k] for key, x in full.items()}, (symbol, tf, cut, name))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_recorded_dv_counts(symbol, real):
    """The `dv` counts recorded, for both ports: a guard against either port, or the bars, changing (counts only, no
    rule, no profit or loss). Also on `dv`: no bar with crossed bands (TUp[t-1] > TDown[t-1], trap 8) and no pivot of
    exactly 0 (trap 4), so the readings that act only there cannot act on these bars."""
    data = real(symbol)
    for tf, b in data.bars.items():
        want = _DV_COUNTS[(symbol, tf)]
        got_a, got_b = dv_counts(b.a, b), dv_counts(b.b, b)
        check(got_a == want and got_b == want, (symbol, tf, "the dv counts of A and B", got_a, got_b))
        check(sum(want[1]) + sum(want[2]) == int((b.a["change"] & b.dv).sum()), (symbol, tf, "the dv flips"))
        crossed = np.zeros(len(b.c), bool)
        crossed[1:] = b.a["tup"][:-1] > b.a["tdown"][:-1]
        check(not (crossed & b.dv).any(), (symbol, tf, "no crossed bands on dv"))
        check(not (((b.a["ph"] == 0) | (b.a["pl"] == 0)) & b.dv).any(), (symbol, tf, "no pivot of 0 on dv"))


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_recorded_tie_readings(symbol, real):
    """The three other tie readings on `dv`, both ports: pivot highs, pivot lows, flips, and the flips not shared with
    the strict reading (recorded at the reconciliation). The relaxed readings only add pivots (the sets nest). Gold
    and BTC only: the tie rows are theirs (PREREG 6.2); the claim markets' alternatives are compared bit for bit
    above."""
    data = real(symbol)
    for tf, b in data.bars.items():
        base = flip_set(b.a, b.dv)
        for ties, want in _DV_TIES[(symbol, tf)].items():
            ra, rb = both_ports(b.ohlc, ties=ties)
            for name, r in (("A", ra), ("B", rb)):
                got = (int((~np.isnan(r["ph"]) & b.dv).sum()), int((~np.isnan(r["pl"]) & b.dv).sum()),
                       int((r["change"] & b.dv).sum()), len(base ^ flip_set(r, b.dv)))
                check(got == want, (symbol, tf, ties, name, "the dv tie counts", got))
            for k in ("ph", "pl"):
                check(not (~np.isnan(b.a[k]) & np.isnan(ra[k])).any(), (symbol, tf, ties, k, "the pivots nest"))


# ───────────────────────────── 2. the mismatch, by hand ─────────────────────────────

def overflow_bars():
    """Four bars near the largest double (about 1.8e308), run with prd = 1 and pd = 1 (ATR = the true range):

    * bar 1 (high 1.5e308) is a pivot high, confirmed on bar 2: the centre is 1.5e308; the true range of bar 2 is
      2.5e307, so 3 ATR = 7.5e307, Up(2) = TUp(2) = 7.5e307 and Dn(2) = 2.25e308 = inf;
    * bar 2 (low 9.5e307) is a pivot low, confirmed on bar 3: centre * 2 overflows, so the centre is inf; the true
      range of bar 3 is 6.3e307 and 3 ATR = 1.89e308 = inf too, so Up(3) = inf - inf = NaN (l.33);
    * close(2) = 1.05e308 > TUp(2), so TUp(3) = max(Up(3), TUp(2)) (l.40): Pine gives na (a float NaN is na, and
      v4's max with na is na)."""
    h = np.array([10.0, 15.0, 11.0, 16.0]) * 1e307
    lo = np.array([9.0, 10.0, 9.5, 9.7]) * 1e307
    c = np.array([9.5, 12.0, 10.5, 12.0]) * 1e307
    return np.r_[c[:1], c[:-1]], h, lo, c


def test_mismatch_an_arithmetic_nan_is_na():
    """Port B represented Pine's na as ``None`` and tested only for ``None``. A NaN made by the arithmetic slipped
    through as a number. On ``overflow_bars`` its ``vmax(NaN, 7.5e307)`` returned 7.5e307 (``a if a >= b else b`` with
    a = NaN takes b), so TUp(3) and the line were 7.5e307 where port A, and Pine, have na. The same hole affected
    ``nz`` (``nz(NaN)`` stayed NaN in the nz-ratchet reading), the centre's na test (l.26: a NaN centre under
    the "step" formula was not restarted) and port B's check that its two ATR call sites agree (NaN != NaN
    raised). Port A was right (its loops test NaN); port B now treats a NaN as na (``B.na``). Before the fix, 570 of
    3,000 random overflowing cases differed and 427 raised in port B; after it, none."""
    bars = overflow_bars()
    with np.errstate(over="ignore", invalid="ignore"):
        ra, rb = A.ppst(*bars, prd=1, pd=1), B.ppst(*bars, prd=1, pd=1)
        m2, m3 = 3.0 * ra["atr"][2], 3.0 * ra["atr"][3]                     # 7.5e307 and inf
    assert_identical(ra, rb, "overflow bars")
    assert np.flatnonzero(~np.isnan(ra["ph"])).tolist() == [2] and np.flatnonzero(~np.isnan(ra["pl"])).tolist() == [3]
    assert ra["centre"][2] == 1.5e308 and ra["centre"][3] == math.inf and m3 == math.inf
    assert ra["tup"][2] == ra["up"][2] == 1.5e308 - m2 == 7.5e307 and bars[3][2] > ra["tup"][2]
    assert math.isnan(ra["up"][3]) and math.isnan(ra["tup"][3]) and math.isnan(ra["tsl"][3])
    assert ra["dn"][3] == ra["tdown"][3] == math.inf and ra["trend"].tolist() == [1, 1, 1, 1]
    # the rule port B had (na was None only), applied to Up(3) and TUp(2): max(NaN, 7.5e307) gave 7.5e307
    def old_vmax(a, b):
        return None if a is None or b is None else (a if a >= b else b)

    up3, tup2 = float(ra["up"][3]), float(ra["tup"][2])
    assert old_vmax(up3, tup2) == tup2 == 7.5e307
    assert B.vmax(up3, tup2) is None and B.vmin(1.0, NAN) is None              # port B now: na, as Pine
    assert B.na(None) and B.na(NAN) and not B.na(0.0) and B.nz(NAN) == 0.0 and not B.truthy(NAN)


def test_mismatch_a_nan_centre_restarts_at_the_next_pivot():
    """The same hole in l.26 (the centre's na test). Under the "step" formula (trap 5's alternative) the centre is a
    pivot low of -1.5e308 (bar 2); the pivot high of 1.5e308 (bar 4) gives -1.5e308 + (1.5e308 + 1.5e308) / 3 = inf
    (the difference overflows); the pivot low of 1e307 (bar 6) gives inf + (1e307 - inf) / 3 = inf - inf = NaN. The
    next pivot, 9e307 on bar 8, finds the centre na and restarts the centre at 9e307 (l.27); port B's ``center is
    None`` kept NaN to the end. Port A was right (its fold tests ``centre != centre``)."""
    e = 1e307
    h = np.array([-12.0, -13, -10, 15, 5, 6, 7, 9, 4, 5]) * e
    lo = np.array([-14.0, -15, -12, 3, 2, 1, 2, 3, 2, 3]) * e
    c = h / 2 + lo / 2
    bars = (np.r_[c[:1], c[:-1]], h, lo, c)
    with np.errstate(over="ignore", invalid="ignore"):
        ra, rb = both_ports(bars, prd=1, pd=2, centre_formula="step")
    assert_identical(ra, rb, "a NaN centre")
    assert pivot_rows_a(ra, 1) == pivot_rows_b(rb, 1)
    assert [k for k, *_ in pivot_rows_a(ra, 1)] == ["L", "H", "L", "H", "L"]
    cen = ra["centre"]
    assert cen[2] == -1.5e308 and cen[4] == math.inf and math.isnan(cen[6]) and math.isnan(cen[7])
    assert cen[8] == 9e307 == ra["ph"][8] and cen[9] == 9e307 + (2e307 - 9e307) / 3


def overflow_series(rng, n):
    """Random bars of magnitude 1e306 .. 1.7e308: the centre, the bands and the ATR overflow to inf, and inf - inf
    makes NaN, on many of them."""
    scale = float(rng.choice([1e306, 3e307, 1e308, 1.7e308]))
    c = scale * np.clip(rng.uniform(-1, 1, n) * rng.choice([0.2, 1.0]), -1, 1)
    o = np.r_[c[:1], c[:-1]]
    w = rng.uniform(0, 0.8, n) * scale
    return o, np.minimum(np.maximum(o, c) + w, 1.79e308), np.maximum(np.minimum(o, c) - w, -1.79e308), c


@pytest.mark.parametrize("seed", range(3))
def test_values_that_overflow_bit_for_bit(seed):
    """Outside anything a market gives, but finite bars: both ports still agree on every key, under random readings.
    More than half of the cases (46-48 of 80 per seed at the reconciliation) hold a NaN made by the arithmetic: in
    the bands or the line where the centre and the ATR exist, in the ATR after its first bar (0 * inf when pd is 1)
    or in the centre after its first pivot (inf - inf under the "step" formula)."""
    rng = np.random.default_rng(31_000 + seed)
    with_nan = 0
    with np.errstate(over="ignore", invalid="ignore"):
        for case in range(80):
            bars = overflow_series(rng, int(rng.integers(5, 120)))
            kw = dict(prd=int(rng.choice([1, 2, 3])), factor=float(rng.choice([1.0, 3.0, 7.5])),
                      pd=int(rng.choice([1, 2, 10])))
            kw.update({k: str(rng.choice(vals)) for k, vals in A.READINGS.items() if rng.random() < 0.5})
            ra, rb = both_ports(bars, **kw)
            assert_identical(ra, rb, (seed, case, kw))
            live = ~np.isnan(ra["centre"]) & ~np.isnan(ra["atr"])
            seeded = np.maximum.accumulate(~np.isnan(ra["centre"]))
            with_nan += int(any(np.isnan(ra[k][live]).any() for k in ("up", "dn", "tup", "tdown", "tsl"))
                            or np.isnan(ra["atr"][kw["pd"] - 1:]).any() or np.isnan(ra["centre"][seeded]).any())
    assert with_nan >= 30, with_nan


# ───────────────────────────── 3. every input of both ports' own tests through the other port ─────────────────────

def _cases(fn):
    """The parameter sets of a test function (its stacked ``parametrize`` marks expanded), or None when it needs a
    fixture (port B's real-bar test)."""
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    grids = []
    for m in marks:
        names = m.args[0]
        names = [x.strip() for x in names.split(",")] if isinstance(names, str) else list(names)
        rows = []
        for v in m.args[1]:
            v = v.values if type(v).__name__ == "ParameterSet" else v
            rows.append(dict(zip(names, v if len(names) > 1 else (v,))))
        grids.append(rows)
    combos = [{k: v for d in c for k, v in d.items()} for c in itertools.product(*grids)] if grids else [{}]
    wanted = set(inspect.signature(fn).parameters)
    return combos if all(set(c) == wanted for c in combos) else None


def _own_tests(module):
    """``pytest.param(test name, parameters)`` for every case of every test of ``module`` that takes no fixture."""
    out = []
    for name, fn in sorted(vars(module).items()):
        if not (name.startswith("test_") and callable(fn)):
            continue
        combos = _cases(fn)
        if combos is None:
            continue
        for i, c in enumerate(combos):
            out.append(pytest.param(name, c, id=f"{name}[{i}]" if len(combos) > 1 else name))
    return out


A_OWN = _own_tests(TA)
B_OWN = _own_tests(TB)


class Spy:
    """Wraps one port's ``ppst`` for the duration of one own test: each call that returns is also made in the other
    port, with the reading keywords mapped, and compared bit for bit. A call that raises is passed on unchanged (the
    inputs both refuse are tested in section 5); a call with port B's ``both_pivots="pl_ph"`` has no counterpart."""

    def __init__(self, fn, other, mapping):
        self.compared = self.skipped = 0
        a_first = fn is A.ppst                                     # port A's output first in the messages

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            out = fn(*args, **kwargs)
            kw = mapping(kwargs)
            if kw is None:
                self.skipped += 1
                return out
            with np.errstate(over="ignore", invalid="ignore"):       # port B's overflow test, run in port A
                ref = other(*args, **kw)
            assert_identical(*((out, ref) if a_first else (ref, out)), ("own-test call", kwargs))
            self.compared += 1
            return out
        self.wrapper = wrapper


def test_the_own_test_lists_are_complete():
    """Every test of port A's file is replayed (103 cases at the reconciliation), and every test of port B's file
    but the real-bar one (67); a new or renamed test is picked up by itself."""
    assert len(A_OWN) >= 103 and {p.values[0] for p in A_OWN} == {n for n in vars(TA) if n.startswith("test_")}
    assert len(B_OWN) >= 67 and {n for n in vars(TB) if n.startswith("test_")} - {p.values[0] for p in B_OWN} == \
        {"test_real_bars"}


@pytest.mark.parametrize("name, params", A_OWN)
def test_port_a_own_tests_give_the_same_values_in_port_b(name, params, monkeypatch):
    """Port A's test ``name`` runs as written (its own assertions included), while each of its ``ppst`` calls is also
    made in port B and compared bit for bit."""
    spy = Spy(A.ppst, B.ppst, to_b)
    monkeypatch.setattr(A, "ppst", spy.wrapper)
    getattr(TA, name)(**params)
    assert spy.compared or name == "test_trap08_crossed_bands_by_hand", name     # that one runs port A's loop only


@pytest.mark.parametrize("name, params", B_OWN)
def test_port_b_own_tests_give_the_same_values_in_port_a(name, params, monkeypatch):
    """Port B's test ``name`` runs as written, while each of its ``ppst`` calls is also made in port A and compared
    bit for bit."""
    spy = Spy(B.ppst, A.ppst, to_a)
    monkeypatch.setattr(B, "ppst", spy.wrapper)
    getattr(TB, name)(**params)
    assert spy.compared or spy.skipped, name                       # skipped only: the cases of both_pivots="pl_ph"


# ───────────────────────────── 4. synthetic bars ─────────────────────────────

KINDS = ("walk", "grid001", "grid05", "whole", "flat", "const", "gaps", "outside", "spike", "near1", "zero")


def synthetic(rng, n, kind):
    """Random bars of one kind (``KINDS``). The open is the previous close (moved on ``gaps``); highs and lows wrap
    the body, so every bar is a valid bar.

    walk: a gold-like random walk; grid001: a BTC-like walk on a 0.01 grid; grid05 / whole: 0.5 and whole-number
    grids (equal highs and lows next to each other: pivot ties); flat: flat runs with steps (zero ranges, equal
    neighbours); const: one price throughout (true ranges of 0, no strict pivot); gaps: jumps between a close and the
    next open; outside: outside bars (a pivot high and low on one bar, trap 3); spike: one long wick that moves the
    centre towards or past the other band (crossed bands with a small factor, trap 8); near1: prices near 1 with wide
    bars (Up < 0, where the nz ratchet acts, trap 7); zero: prices crossing 0 on a 0.5 grid (pivots of exactly 0,
    trap 4; negative prices; -0.0 from rounding)."""
    if kind == "const":
        x = np.full(n, float(rng.choice([100.0, 1923.45, 0.0, -5.0])))
        return x.copy(), x.copy(), x.copy(), x.copy()
    if kind == "flat":
        c = 100.0 + np.cumsum(rng.choice([-1.0, -0.5, 0.0, 0.5, 1.0], n, p=[0.04, 0.04, 0.84, 0.04, 0.04]))
        o = np.r_[c[:1], c[:-1]]
        wick = 0.5 * (rng.random(n) < 0.5)
        return o, np.maximum(o, c) + wick, np.minimum(o, c) - wick, c
    step, scale, p0 = {"walk": (None, 2.0, 2000.0), "grid001": (0.01, 150.0, 30000.0), "grid05": (0.5, 2.0, 1500.0),
                       "whole": (1.0, 1.0, 100.0), "gaps": (None, 1.0, 500.0), "outside": (0.25, 1.0, 200.0),
                       "spike": (None, 0.3, 100.0), "near1": (None, 0.05, 1.0), "zero": (0.5, 0.4, 0.0)}[kind]
    c = p0 + np.cumsum(rng.normal(0.0, scale, n))
    o = np.r_[c[:1], c[:-1]]
    if kind == "gaps":
        jump = np.where(rng.random(n) < 0.1, rng.normal(0.0, 15.0 * scale, n), 0.0)
        o, c = o + np.cumsum(jump), c + np.cumsum(jump)
        o[1:] = c[:-1] + jump[1:]
    up, dn = np.abs(rng.normal(0.0, scale, n)), np.abs(rng.normal(0.0, scale, n))
    if kind == "near1":
        up, dn = up + 0.4, dn + 0.4
    h, lo = np.maximum(o, c) + up, np.minimum(o, c) - dn
    if kind == "outside" and n:
        k = rng.random(n) < 0.06
        h[k] += 4 * scale
        lo[k] -= 4 * scale
    if kind == "spike" and n > 8:
        i = int(rng.integers(3, n - 3))
        if rng.random() < 0.5:
            lo[i] -= float(rng.uniform(10, 40)) * scale
        else:
            h[i] += float(rng.uniform(10, 40)) * scale
    if step is not None:
        o, h, lo, c = (np.round(x / step) * step for x in (o, h, lo, c))
        h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    return o, h, lo, c


def random_inputs(rng):
    """The script's inputs inside their ranges (l.6-8: prd an integer 1-50, factor >= 1 with a step of 0.1, pd an
    integer >= 1), mostly near the defaults, and a random set of readings."""
    kw = dict(prd=int(rng.choice([1, 2, 2, 2, 3, 4, 5, int(rng.integers(1, 51))])),
              factor=float(rng.choice([1.0, 3.0, 3.0, 10.0, round(float(rng.uniform(1.0, 6.0)), 1)])),
              pd=int(rng.choice([1, 2, 10, 10, 14, 50, int(rng.integers(1, 120))])))
    if rng.random() < 0.6:
        kw.update({k: str(rng.choice(vals)) for k, vals in A.READINGS.items() if rng.random() < 0.35})
    return kw


@pytest.mark.parametrize("seed", range(8))
def test_random_bars_inputs_and_readings_bit_for_bit(seed):
    """44 random cases per seed (every kind four times), each also cut to a random length. At the reconciliation
    47,638 more random cases were run in scratch (17,638 of them with a close forced onto a compared level, 627 with
    crossed bands), before and after the fix of section 2: all equal."""
    rng = np.random.default_rng(2026_11_29 + seed)
    flips = pivots = 0
    for case in range(44):
        kind = KINDS[case % len(KINDS)]
        n = int(rng.choice([1, 2, 5, 9, 20, 60, 300, 1000]))
        bars = synthetic(rng, n, kind)
        kw = random_inputs(rng)
        ra, rb = both_ports(bars, **kw)
        assert_identical(ra, rb, (seed, case, kind, n, kw))
        assert pivot_rows_a(ra, kw["prd"]) == pivot_rows_b(rb, kw["prd"]), (seed, case)
        assert flip_rows_a(ra) == flip_rows_b(rb), (seed, case)
        flips += int(ra["change"].sum())
        pivots += int((~np.isnan(ra["ph"])).sum() + (~np.isnan(ra["pl"])).sum())
        m = int(rng.integers(0, n + 1))
        assert_identical(*both_ports(tuple(x[:m] for x in bars), **kw), (seed, case, kind, m, kw))
    assert flips > 25 and pivots > 300, (flips, pivots)              # at the reconciliation: 33-188 and 486-2785


@pytest.mark.parametrize("seed", range(3))
def test_crossed_bands_bit_for_bit(seed):
    """Trap 8's crossed bands (TUp[t-1] > TDown[t-1]): a long wick pulls the centre past the other band. The script
    tests up first and keeps its trend between them; Kivanc's conditioned test does not. Random walks rarely cross
    (and real bars never do on `dv`), so these are spikes with factor 1 or 1.5 and a long ATR, under the readings
    that act there: both ports identical, with crossed bands on many cases and the two trend tests apart on some."""
    rng = np.random.default_rng(6_000 + seed)
    crossed = apart = 0
    for case in range(30):
        bars = synthetic(rng, 300, "spike")
        kw = dict(prd=int(rng.choice([1, 2, 3])), factor=float(rng.choice([1.0, 1.5])), pd=int(rng.choice([20, 50])))
        runs = {}
        for extra in ({}, dict(trend_test="conditioned"), dict(trend_bands="current"), dict(ratchet="nz"),
                      dict(trend_test="conditioned", trend_bands="current")):
            ra, rb = both_ports(bars, **kw, **extra)
            assert_identical(ra, rb, (seed, case, kw, extra))
            runs[tuple(extra.items())] = ra
        base = runs[()]
        crossed += int(np.any(base["tup"][:-1] > base["tdown"][:-1]))
        apart += int(np.any(base["trend"] != runs[(("trend_test", "conditioned"),)]["trend"]))
    assert crossed >= 8 and apart >= 1, (crossed, apart)                # at the reconciliation: 14-17 and 1-4


def hand_bars():
    """The hand-made bars of both ports' own tests (built by their own helpers), and a few more: name -> (bars,
    inputs)."""
    rows_trap5 = [(1995.0, 1990.0, 1992.5)] * 14
    rows_trap5[2], rows_trap5[6], rows_trap5[10] = (1997.4, 1990.0, 1992.5), (1995.0, 1985.73, 1992.5), \
        (2009.27, 1990.0, 1992.5)
    rows_out = [TB.FLAT] * 12
    rows_out[2], rows_out[6] = (103.0, 99.0, 100.0), (106.0, 94.0, 100.0)
    rows_zero = [(1.25, 0.75, 1.0)] * 10
    rows_zero[2], rows_zero[6] = (1.25, 0.0, 1.0), (1.25, 0.5, 1.0)
    rows_nz = [(1.25, 0.75, 1.0)] * 9
    rows_nz[2] = (1.375, 0.875, 1.0)
    trap2 = np.array([10, 11, 19, 13, 12, 11.5, 11.8, 11.6])
    tie_a, tie_b = np.array([10.0, 11, 15, 15, 12, 11, 10, 9]), np.array([10.0, 11, 15, 12, 15, 11, 10, 9])
    flat = np.full(60, 100.0)
    zr = synthetic(np.random.default_rng(9), 400, "zero")
    return {
        "A trap 1 equal highs at c-1 and c": (TA.bars(tie_a, tie_a - 20.0), dict(pd=2)),
        "A trap 1 equal highs at c and c+2": (TA.bars(tie_b, tie_b - 20.0), dict(pd=2)),
        "A trap 2 delay": (TA.bars(trap2, trap2 - 1.0), dict(pd=2)),
        "A trap 3 outside bar": (TA.bars([10, 11, 20, 12, 11, 12, 30, 13, 12, 13],
                                         [9, 10, 15, 11, 10, 11, 1, 12, 11, 12]), dict(pd=2)),
        "A trap 4 zero and negative pivots": (TA.bars([-3, -2, 0, -2, -3, -2.5, -1, -2, -2.2, -2.4],
                                                      [-4, -3, -1, -3, -4, -3.5, -2, -3, -3.2, -3.4]), dict(pd=2)),
        "A trap 5 three pivots": (TA.bars([1, 1, 1.1, 1, 1, 1, 2.9, 1, 1, 1, 2.2, 1, 1], [0.5] * 13), dict(pd=2)),
        "A trap 7 low prices": (TA.sine_bars(), {}),
        "A trap 8 crossed bands": (TA.spike_bars(), dict(factor=1, pd=50)),
        "A trap 16 short window": (TA.bars([20, 15, 10, 9, 8], [5, 1, 6, 7, 7.5]), dict(pd=2)),
        "A 0.5-grid walk, flat runs, outside bars": (TA.random_bars(1500, 60, grid=0.5, flat=5, outside=20), {}),
        "B S1": (TB.bars(TB.S1), dict(pd=2)),
        "B equal highs (TIE_A)": (TB.bars([(x, x - 1, x - 0.5) for x in TB.TIE_A]), dict(pd=2)),
        "B equal highs (TIE_B)": (TB.bars([(x, x - 1, x - 0.5) for x in TB.TIE_B]), dict(pd=2)),
        "B zigzag, ties at the ratchet and the trend test": (TB.zigzag("tie"), dict(pd=4)),
        "B zigzag, a pivot on a flip bar": (TB.zigzag("pivot"), dict(pd=4)),
        "B crossed bands": (TB.f64("crossed"), dict(pd=64, factor=1)),
        "B current-band trap": (TB.f64("current"), dict(pd=64, factor=1)),
        "B trap 5 gold-like pivots": (TB.bars(rows_trap5), {}),
        "B trap 3 outside bar": (TB.bars(rows_out), {}),
        "B trap 4 a pivot low of 0": (TB.bars(rows_zero), dict(pd=4)),
        "B trap 7 Up < 0": (TB.bars(rows_nz), dict(pd=4)),
        "B trap 9 the first bands": (TB.bars([TB.FLAT, TB.FLAT, (101.5, 99.5, 100.0), TB.FLAT, (100.0, 80.0, 80.0),
                                              (81.0, 79.0, 80.0)]), dict(pd=4)),
        "B flat stretches and outside bars": (TB.flat_and_outside(600, 23), {}),
        "zero ranges (a constant market)": ((flat, flat, flat, flat), {}),
        "zero ranges, a pivot of each kind": ((flat, np.where(np.arange(60) == 20, 101.0, flat),
                                               np.where(np.arange(60) == 30, 99.0, flat), flat), dict(pd=3)),
        "prices crossing 0": (zr, dict(prd=1, pd=2)),
    }


HAND = hand_bars()


@pytest.mark.parametrize("name", list(HAND))
def test_hand_made_bars_under_every_reading_bit_for_bit(name):
    """Each hand-made series under the script's readings and under each alternative reading, with its own inputs,
    with prd 1 and pd 1, and with a fractional factor of 1.7."""
    bars, kw = HAND[name]
    bars = tuple(np.asarray(x, np.float64) for x in bars)
    for inputs in (kw, {**kw, "prd": 1, "pd": 1}, {**kw, "factor": 1.7}):
        for k, v in [(None, None)] + ALTERNATIVES:
            extra = {} if k is None else {k: v}
            ra, rb = both_ports(bars, **inputs, **extra)
            assert_identical(ra, rb, (name, inputs, extra))


@pytest.mark.parametrize("seed", range(3))
def test_closes_exactly_on_the_compared_levels_bit_for_bit(seed):
    """Ties where the script compares two floats: a close set to TDown[t-1] or TUp[t-1] bit for bit (the trend test,
    l.42) or a previous close set to TUp[t-1] or TDown[t-1] (the ratchet, l.40-41), then one float beyond it. Only
    the close is changed, as in port A's own tie tests; the levels it is compared with do not read it."""
    rng = np.random.default_rng(4_000 + seed)
    ties = 0
    for case in range(12):
        kind = ("walk", "grid05", "near1", "outside")[case % 4]
        bars = synthetic(rng, 400, kind)
        kw = dict(prd=int(rng.choice([1, 2, 3])), pd=int(rng.choice([2, 10])), factor=float(rng.choice([1.0, 3.0])))
        if rng.random() < 0.5:                                      # a reading of the two tests' traps (7, 8)
            k = str(rng.choice(["trend_bands", "trend_test", "ratchet"]))
            kw[k] = A.READINGS[k][1]
        ra = A.ppst(*bars, **kw)
        tu, td = ra["tup"], ra["tdown"]
        ok = np.flatnonzero(np.isfinite(tu[:-1]))[2:]
        for t in rng.choice(ok, size=min(6, len(ok)), replace=False):
            t = int(t) + 1
            for which in range(4):
                level = (td[t - 1], tu[t - 1], tu[t - 1], td[t - 1])[which]
                at = t if which < 2 else t - 1
                for x in (level, np.nextafter(level, np.inf), np.nextafter(level, -np.inf)):
                    c2 = bars[3].copy()
                    c2[at] = x
                    q = (bars[0], bars[1], bars[2], c2)
                    qa, qb = both_ports(q, **kw)
                    assert_identical(qa, qb, (seed, case, kw, t, which, x))
                    ties += 1
    assert ties > 500, ties


def test_short_series_bit_for_bit():
    """0 to 20 bars of every kind (the warm-up: pivots from bar 2p, the ATR from bar pd - 1, the bands from both, the
    first flip one bar after the bands), with inputs and readings that act early."""
    rng = np.random.default_rng(55)
    for kind in KINDS:
        bars = synthetic(rng, 20, kind)
        for n in range(21):
            part = tuple(x[:n] for x in bars)
            for kw in (dict(), dict(prd=1, pd=1), dict(prd=2, pd=2), dict(prd=5, pd=1), dict(prd=50, pd=1),
                       dict(prd=1, pd=1, start_window="short"), dict(prd=2, pd=1, pivot_bar="candidate", lastpp="both"),
                       dict(prd=1, pd=2, trend_bands="current", ratchet="nz", line_bands="previous"),
                       dict(prd=1, pd=1, start_window="short", pivot_bar="candidate", ties="both")):
                assert_identical(*both_ports(part, **kw), (kind, n, kw))
    empty = (np.zeros(0),) * 4
    assert_identical(*both_ports(empty), "empty")
    assert_identical(A.ppst([], [], [], []), B.ppst([], [], [], []), "empty lists")


@pytest.mark.parametrize("kw", [
    {},                                                                        # the script's defaults
    dict(prd=1, factor=1, pd=1),                                               # every input at its lower bound
    dict(prd=50),                                                              # the period's upper bound (l.6)
    dict(prd=50, start_window="short"), dict(prd=50, pivot_bar="candidate"),
    dict(pd=500),                                                              # an ATR longer than some series
    dict(factor=1.7), dict(factor=2.5, pd=14),                                 # fractional factors (trap 11)
    dict(factor=1e6), dict(factor=1e300),                                      # bands far away / at infinity
    dict(factor=3), dict(factor=np.int64(3)), dict(factor=np.float64(3.0)),    # 3 as written (l.7) and as 3.0
    dict(prd=2.0, pd=10.0),                                                    # integral floats for integers
])
def test_inputs_at_their_bounds_bit_for_bit(kw):
    rng = np.random.default_rng(91)
    with np.errstate(over="ignore", invalid="ignore"):
        for kind in KINDS:
            bars = synthetic(rng, 700, kind)
            assert_identical(*both_ports(bars, **kw), (kind, kw))
            for n in (0, 1, 3, 99, 100, 101, 102):
                assert_identical(*both_ports(tuple(x[:n] for x in bars), **kw), (kind, n, kw))


def test_volume_is_read_by_neither_port():
    """``v`` is part of the study's signature, but the script reads no volume (and no open): None, a NaN volume, tick
    counts, a list, give the same bits; a wrong length is refused by both."""
    rng = np.random.default_rng(12)
    bars = synthetic(rng, 500, "walk")
    ra, rb = A.ppst(*bars), B.ppst(*bars)
    assert_identical(ra, rb, "v None")
    for v in (np.full(500, NAN), rng.integers(0, 5000, 500).astype(np.float64), np.zeros(500), [1.0] * 500,
              np.where(rng.random(500) < 0.2, NAN, 7.0)):
        assert_identical(A.ppst(*bars, v), ra, "A")
        assert_identical(B.ppst(*bars, v=v), rb, "B")
    o2 = bars[0] + 1e6
    assert_identical(A.ppst(o2, *bars[1:]), ra, "A open")
    assert_identical(B.ppst(o2, *bars[1:]), rb, "B open")
    for v in (np.ones(499), np.ones((2, 500))):
        with pytest.raises(ValueError):
            A.ppst(*bars, v)
        with pytest.raises(ValueError):
            B.ppst(*bars, v=v)


# ───────────────────────────── 5. the contract outside the values ─────────────────────────────

def test_the_contract_keys_dtypes_signatures_and_defaults_are_the_same():
    assert A.KEYS == B.KEYS and A.FLOAT_KEYS == B.FLOAT_KEYS
    bars = synthetic(np.random.default_rng(3), 300, "walk")
    ra, rb = A.ppst(*bars), B.ppst(*bars)
    assert {k: v.dtype for k, v in ra.items()} == {k: v.dtype for k, v in rb.items()} == \
        {k: np.dtype(v) for k, v in A.DTYPES.items()}
    pa, pb = inspect.signature(A.ppst).parameters, inspect.signature(B.ppst).parameters
    assert list(pa)[:5] == list(pb)[:5] == ["o", "h", "l", "c", "v"] and pa["v"].default is pb["v"].default is None
    for k in INPUTS:
        assert pa[k].kind is pb[k].kind is inspect.Parameter.KEYWORD_ONLY, k
        assert pa[k].default == pb[k].default == A.DEFAULTS[k] == B.DEFAULTS[k], k        # factor: 3.0 and 3
    assert float(pa["factor"].default) == float(pb["factor"].default) == 3.0
    # the reading map covers every reading of both ports, value for value, the default onto the default
    assert set(READING_MAP) == set(A.READINGS) and {name for name, _ in READING_MAP.values()} == set(B.READINGS)
    for k, (name, values) in READING_MAP.items():
        assert tuple(values) == A.READINGS[k], k
        assert set(values.values()) | set(B_ONLY.get(name, ())) == set(B.READINGS[name]), k
        assert values[A.READINGS[k][0]] == B.READINGS[name][0], k
        assert pa[k].default == A.READINGS[k][0] and pb[name].default == B.READINGS[name][0], k
        assert pa[k].kind is pb[name].kind is inspect.Parameter.KEYWORD_ONLY, k
    assert set(pa) - {"o", "h", "l", "c", "v"} == set(INPUTS) | set(A.READINGS)
    assert set(pb) - {"o", "h", "l", "c", "v"} == set(INPUTS) | set(B.READINGS)


def test_the_two_ports_refuse_the_same_inputs_and_leave_them_alone():
    """Bars that are not 1-D, of unequal lengths or not finite (Pine's na bars are not ported), and inputs outside
    the script's ranges (l.6-8) or of the wrong type: both raise ValueError (TypeError for positional inputs).
    Outside the shared contract, port A also takes a ``Decimal`` or a 0-d array for a number (it converts with
    ``float``) where port B asks for a ``numbers.Real``; no caller passes either."""
    rng = np.random.default_rng(8)
    o, h, l, c = synthetic(rng, 120, "walk")
    keep = [x.copy() for x in (o, h, l, c)]
    nan_c, inf_o = c.copy(), o.copy()
    nan_c[40], inf_o[7] = NAN, math.inf
    for args in ((o, h, l, c[:-1]), (o, h, np.vstack([l, l]), c), (o, h, l, nan_c), (inf_o, h, l, c),
                 (1.0, 2.0, 0.5, 1.0)):
        with pytest.raises(ValueError):
            A.ppst(*args)
        with pytest.raises(ValueError):
            B.ppst(*args)
    bad = [("prd", x) for x in (0, 51, 2.5, -1, True, np.bool_(True), NAN, math.inf, "2", None)] + \
          [("pd", x) for x in (0, 1.5, -10, False, math.inf, NAN, None, "10")] + \
          [("factor", x) for x in (0.99, 0, -3.0, NAN, math.inf, -math.inf, True, "3", None)]
    for name, x in bad:
        with pytest.raises(ValueError):
            A.ppst(o, h, l, c, **{name: x})
        with pytest.raises(ValueError):
            B.ppst(o, h, l, c, **{name: x})
    for k, (name, values) in READING_MAP.items():
        for x in ("STRICT", "", None, 7, next(iter(values)) + " "):
            with pytest.raises(ValueError):
                A.ppst(o, h, l, c, **{k: x})
            with pytest.raises(ValueError):
                B.ppst(o, h, l, c, **{name: x})
    for f in (A.ppst, B.ppst):
        with pytest.raises(TypeError):
            f(o, h, l, c, None, 2)                                             # the inputs are keyword-only
        with pytest.raises(TypeError):
            f(o, h, l, c, period=2)
    for x in (Fraction(2), np.int64(2), np.float32(2.0), 2.0):                 # numbers both take
        assert_identical(A.ppst(o, h, l, c, prd=x), B.ppst(o, h, l, c, prd=x), x)
    for x in (Decimal(2), np.array(2)):                                        # outside the contract (docstring)
        assert_identical(A.ppst(o, h, l, c, prd=x), A.ppst(o, h, l, c), x)
        with pytest.raises(ValueError):
            B.ppst(o, h, l, c, prd=x)
    assert all(np.array_equal(x, y) for x, y in zip((o, h, l, c), keep))
    ra, rb = A.ppst(o, h, l, c), B.ppst(o, h, l, c)
    ra["trend"][:] = 0
    rb["trend"][:] = 0
    assert all(np.array_equal(x, y) for x, y in zip((o, h, l, c), keep))
    assert_identical(A.ppst(o, h, l, c), B.ppst(o, h, l, c), "fresh outputs")
