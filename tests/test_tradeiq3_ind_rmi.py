"""
RMI Trend Sniper (TZack88, Pine v5; study 4, ``backtest_results/tradeiq_supertrend/PREREG.md`` 6.3): the
reconciliation of its two independent ports. The notes for readers are
``backtest_results/tradeiq_supertrend/porting/rmi.md``; the spec is ``survey/spec_rmi.md`` ("trap N" is a row of its
section 9, "hand test N" an item of its section 10).

* Port A, ``backtesting/research/tradeiq3_ind_rmi.py``: the production port (numpy; the recursions are study 1's
  ``tradeiq_ind`` helpers); its own tests are ``test_tradeiq3_ind_rmi_a.py``.
* Port B, ``tests/tradeiq3_oracle_rmi.py``: the oracle, a bar-by-bar transcription in plain Python with one object per
  Pine call site; its own tests are ``test_tradeiq3_ind_rmi_b.py``.

The two ports share ``KEYS``, the script's inputs (``length``, ``pmom``, ``nmom``, L13-L15) and the reading
``momentum``; they chose their own names for the other reading keywords, and ``READING_MAP`` maps port A's keywords and
values to port B's. Port B has three readings more, ``loss``, ``lazy_and`` and ``start_state`` (traps 2, 9 and 13),
which port A by design does not take: the script is unambiguous there and no row reads them. Port A's own tests hold
the same three as misreading switches of their bar-by-bar transcription (``test_tradeiq3_ind_rmi_a.PineScript``:
``loss_form``, ``lazy_and``, ``state0``), so port B's three are compared with that transcription instead (``B_ONLY``).

"Identical" (``identical``): the same keys in the same order, of the contract's dtypes (float64, bool) and the same
shapes; floats with the same 64 bits wherever there is a number (0.0 and -0.0 are told apart) and NaN on the same
bars; bools exactly. No tolerance anywhere.

1. Real bars (skipped when the tick store is absent). XAUUSDm and BTCUSDm, 1H / 4H / 1D, from each data start (gold
   2016-01-03, BTC 2018-01-01) to 2026-11-13: ``tradeiq2_market.load(symbol, end="2026-11-13")``, whose end is
   exclusive, then ``Context(mk).bars(tf)``; the volume is gold's tick volume and BTC's Binance BTCUSDT volume
   (``Context.volume``, PREREG 2.3) and, for BTC, its Exness tick volume too (the RMI-TICK row). Nothing at or after
   2026-11-13 00:00 UTC is loaded (PREREG 3.3), M1 bars and klines alike. Asserted:
   - every key bit for bit under the script's readings with every volume source, and under each alternative reading
     of port A in port B's names; port B's three own readings against port A's transcription;
   - the event tables (bar, side), each port's own on its own output;
   - the counts on PREREG 3.1's ``dv`` (2021-01-01 to 2026-11-13: the bars closing after 2021-01-01 00:00 whose fill
     comes before 2026-11-13 00:00, ``tradeiq_market.run``'s decision bars), recorded at the reconciliation and
     asserted for both ports: BUY and SELL per year; per reading, the bars where it changes a key, its signals and the
     signals it moves; the degenerate bars (exact ties, flat EMA, empty money flows, zero range sums). Counts only, and
     from ``dv`` only (PREREG 3.4): no rule is run and no profit or loss is computed.
2. The mismatches the reconciliation found, by hand, each with the line that decides it (four, and the signature).
3. Every input of both ports' own tests run through the other port: each own test runs as written, while each of its
   calls to ``rmi`` (and port B's ``rmi_trace``) is also made in the other port, with the readings mapped, and compared
   bit for bit. At the reconciliation: 367 calls in port A's 75 test cases and 191 in port B's 43; 9 of port B's calls
   use its own readings (no counterpart) and port A refuses 2 (a fractional threshold, outside the contract). Port
   B's own readings against port A's transcription on the bars of both own test files.
4. Synthetic bars: random series of thirteen kinds (walks gold-like and BTC-like, 0.5 / 0.01 / whole-number grids,
   flat runs, constant markets at 100, 0.0 and -0.0, monotone trends, gaps, stretches without volume, prices crossing
   0, wide bars where the close term of the band is the smaller, regime series) with random inputs and readings; the
   hand-made bars of both ports' tests under every reading; exact ties at the thresholds; short series; inputs at
   their bounds.
5. The contract outside the values: keys, dtypes, signatures and defaults, the reading map, the inputs both refuse
   and the three kinds of input only one of them takes (outside the script's inputs), inputs left alone.

Line numbers L are those of the plain-text copy of the owner's script (``textutil -convert txt``; third-party code,
cited, never copied).
"""

from __future__ import annotations

import functools
import inspect
import itertools
import math
import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq3_ind_rmi as A
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_rmi as B  # noqa: E402
import test_tradeiq3_ind_rmi_a as TA  # noqa: E402  (port A's own tests: replayed in section 3; transcription, bars)
import test_tradeiq3_ind_rmi_b as TB  # noqa: E402  (port B's own tests: likewise)

NAN = math.nan
SYMS = ("XAUUSDm", "BTCUSDm")
TFS = ("1H", "4H", "1D")                                        # PREREG 6.3
REAL_END = "2026-11-13"                                         # exclusive: nothing at or after it is loaded
DV = ("2021-01-01", "2026-11-13")                               # PREREG 3.1's `dv`: the only window counted here
YEARS = tuple(range(2021, 2027))
INPUTS = ("length", "pmom", "nmom")                             # L13-L15, the same names in both ports
SOURCES = {"XAUUSDm": ("tick",), "BTCUSDm": ("binance", "tick")}   # the first is the study's volume (PREREG 2.3)
DTYPES = {k: (np.bool_ if k in A.BOOL_KEYS else np.float64) for k in A.KEYS}

# port A's reading keyword -> (port B's keyword, {port A's value: port B's value}); the first value is the default.
# ``momentum`` has the same name and values (an integer >= 1) in both.
READING_MAP = {
    "momentum": ("momentum", None),                                                               # trap 1
    "rma_seed": ("rma_seed", {"sma": "sma", "first": "first"}),                                   # trap 3
    "rsi_formula": ("rsi_guard", {"script": "script", "pine_rsi": "reference"}),                  # trap 4
    "mfi_div0": ("div0", {"ieee": "ieee", "na": "na"}),                                           # trap 5
    "buy_prev_strict": ("buy_prev", {True: "lt", False: "le"}),                                   # trap 6
    "sell_test": ("sell_test", {"level": "level", "cross": "cross"}),                             # trap 7
    "ema_seed": ("ema_seed", {"first": "first", "sma": "sma"}),                                   # trap 8
    "range_ma": ("range_mean", {"script": "own_sum", "simple": "simple"}),                        # trap 10
    "band_delay": ("band_delay", {"min": "min", "close": "close", "none": "none"}),                # trap 11
}
# port B's readings without a port A keyword -> (the switch of port A's transcription, the values in both)
B_ONLY = {
    "loss": ("loss_form", ("neg_min", "max_neg")),                                                # trap 2
    "lazy_and": ("lazy_and", (False, True)),                                                      # trap 9
    "start_state": ("state0", ("none", "positive", "negative")),                                  # trap 13
}
# the alternative readings, in port A's names (momentum 4: the classic RMI's lookback), and port B's own three
ALTERNATIVES = [("momentum", 4)] + [(k, v) for k, (_, values) in READING_MAP.items() if values
                                    for v in list(values)[1:]]
B_ALTERNATIVES = [(k, v) for k, (_, values) in B_ONLY.items() for v in values[1:]]
# Under the lazy ``and`` the two ``ta.ema`` call sites (L34, L37) differ: port B reports L34's as ``e`` / ``de`` (na
# where it does not run), port A's transcription the every-bar EMA. The other keys are defined alike.
LAZY_KEYS = tuple(k for k in A.KEYS if k not in ("e", "de"))

# Recorded at the reconciliation (29 Nov 2026) on the study's bars, both ports equal, over `dv` (here exactly the bars
# closing inside (2021-01-01 00:00, 2026-11-13 00:00)). Per symbol, timeframe and volume source: the bars; BUY per
# year 2021 .. 2026; SELL per year (a bar counts in the year its period ends in, its close minus one second; 2026
# ends on 13 November).
_DV_COUNTS = {
    ("XAUUSDm", "1H", "tick"): (34626, (36, 44, 39, 41, 41, 37), (36, 44, 40, 40, 42, 37)),
    ("XAUUSDm", "4H", "tick"): (9368, (14, 12, 9, 12, 10, 10), (14, 12, 9, 12, 11, 10)),
    ("XAUUSDm", "1D", "tick"): (1512, (4, 1, 2, 0, 0, 1), (3, 1, 2, 0, 0, 2)),
    ("BTCUSDm", "1H", "binance"): (51235, (58, 57, 56, 63, 74, 55), (59, 57, 56, 62, 74, 56)),
    ("BTCUSDm", "1H", "tick"): (51235, (46, 46, 42, 46, 52, 49), (47, 46, 42, 45, 52, 50)),
    ("BTCUSDm", "4H", "binance"): (12815, (15, 16, 17, 17, 23, 14), (16, 16, 17, 16, 23, 15)),
    ("BTCUSDm", "4H", "tick"): (12815, (12, 12, 15, 13, 19, 11), (13, 12, 15, 13, 18, 12)),
    ("BTCUSDm", "1D", "binance"): (2136, (1, 2, 3, 2, 1, 3), (1, 3, 2, 2, 2, 2)),
    ("BTCUSDm", "1D", "tick"): (2136, (1, 1, 3, 2, 1, 3), (1, 2, 2, 2, 2, 2)),
}
# Per symbol and timeframe, with the study's volume (gold tick, BTC Binance): per alternative reading, (the bars of
# `dv` on which it changes any key, the signals on `dv` under it, the signals on `dv` it moves: a bar and side found
# in only one of the two event lists). BTC with its tick volume against the Binance volume is the last entry.
_DV_READINGS = {
    ("XAUUSDm", "1H"): {
        "momentum=4": (34626, 613, 632), "rma_seed=first": (0, 477, 0), "rsi_formula=pine_rsi": (0, 477, 0),
        "mfi_div0=na": (15, 477, 0), "buy_prev_strict=False": (0, 477, 0), "sell_test=cross": (1614, 477, 0),
        "ema_seed=sma": (0, 477, 0), "range_ma=simple": (34626, 477, 0), "band_delay=close": (34626, 477, 0),
        "band_delay=none": (34626, 477, 0), "loss=max_neg": (0, 477, 0), "lazy_and=True": (34626, 177, 576),
        "start_state=positive": (0, 477, 0), "start_state=negative": (0, 477, 0),
    },
    ("XAUUSDm", "4H"): {
        "momentum=4": (9368, 159, 162), "rma_seed=first": (0, 135, 0), "rsi_formula=pine_rsi": (0, 135, 0),
        "mfi_div0=na": (6, 135, 0), "buy_prev_strict=False": (0, 135, 0), "sell_test=cross": (494, 135, 0),
        "ema_seed=sma": (0, 135, 0), "range_ma=simple": (9368, 135, 0), "band_delay=close": (9368, 135, 0),
        "band_delay=none": (9368, 135, 0), "loss=max_neg": (0, 135, 0), "lazy_and=True": (9368, 51, 168),
        "start_state=positive": (0, 135, 0), "start_state=negative": (0, 135, 0),
    },
    ("XAUUSDm", "1D"): {
        "momentum=4": (1512, 22, 22), "rma_seed=first": (0, 16, 0), "rsi_formula=pine_rsi": (0, 16, 0),
        "mfi_div0=na": (0, 16, 0), "buy_prev_strict=False": (0, 16, 0), "sell_test=cross": (33, 16, 0),
        "ema_seed=sma": (0, 16, 0), "range_ma=simple": (1512, 16, 0), "band_delay=close": (1512, 16, 0),
        "band_delay=none": (1512, 16, 0), "loss=max_neg": (0, 16, 0), "lazy_and=True": (1512, 10, 18),
        "start_state=positive": (0, 16, 0), "start_state=negative": (0, 16, 0),
    },
    ("BTCUSDm", "1H"): {
        "momentum=4": (51235, 911, 878), "rma_seed=first": (0, 727, 0), "rsi_formula=pine_rsi": (0, 727, 0),
        "mfi_div0=na": (32, 727, 2), "buy_prev_strict=False": (0, 727, 0), "sell_test=cross": (2649, 727, 0),
        "ema_seed=sma": (0, 727, 0), "range_ma=simple": (51235, 727, 0), "band_delay=close": (51235, 727, 0),
        "band_delay=none": (51235, 727, 0), "loss=max_neg": (0, 727, 0), "lazy_and=True": (51235, 263, 872),
        "start_state=positive": (0, 727, 0), "start_state=negative": (0, 727, 0), "volume=tick": (51235, 563, 794),
    },
    ("BTCUSDm", "4H"): {
        "momentum=4": (12815, 247, 258), "rma_seed=first": (0, 205, 0), "rsi_formula=pine_rsi": (0, 205, 0),
        "mfi_div0=na": (0, 205, 0), "buy_prev_strict=False": (0, 205, 0), "sell_test=cross": (672, 205, 0),
        "ema_seed=sma": (0, 205, 0), "range_ma=simple": (12815, 205, 0), "band_delay=close": (12815, 205, 0),
        "band_delay=none": (12815, 205, 0), "loss=max_neg": (0, 205, 0), "lazy_and=True": (12815, 69, 242),
        "start_state=positive": (0, 205, 0), "start_state=negative": (0, 205, 0), "volume=tick": (12815, 165, 204),
    },
    ("BTCUSDm", "1D"): {
        "momentum=4": (2136, 35, 29), "rma_seed=first": (0, 24, 0), "rsi_formula=pine_rsi": (0, 24, 0),
        "mfi_div0=na": (0, 24, 0), "buy_prev_strict=False": (0, 24, 0), "sell_test=cross": (85, 24, 0),
        "ema_seed=sma": (0, 24, 0), "range_ma=simple": (2136, 24, 0), "band_delay=close": (2136, 24, 0),
        "band_delay=none": (2136, 24, 0), "loss=max_neg": (0, 24, 0), "lazy_and=True": (2136, 12, 32),
        "start_state=positive": (0, 24, 0), "start_state=negative": (0, 24, 0), "volume=tick": (2136, 22, 18),
    },
}
# Per symbol, timeframe and volume source, on `dv`: bars with lower = 0 < upper (mf = 100 in IEEE, na under the na
# division), with upper = lower = 0 (mf na: no event), with volume 0, with an exact tie of rsi_mfi or of its previous
# value at 66 or 30, with de = 0, with up = down = 0 (trap 4), with a zero range sum (trap 12).
_DV_DEGENERATE = {
    ("XAUUSDm", "1H", "tick"): (15, 0, 0, 0, 0, 0, 0),
    ("XAUUSDm", "4H", "tick"): (6, 0, 0, 0, 0, 0, 0),
    ("XAUUSDm", "1D", "tick"): (0, 0, 0, 0, 0, 0, 0),
    ("BTCUSDm", "1H", "binance"): (8, 0, 16, 0, 0, 0, 0),
    ("BTCUSDm", "1H", "tick"): (8, 0, 0, 0, 0, 0, 0),
    ("BTCUSDm", "4H", "binance"): (0, 0, 0, 0, 0, 0, 0),
    ("BTCUSDm", "4H", "tick"): (0, 0, 0, 0, 0, 0, 0),
    ("BTCUSDm", "1D", "binance"): (0, 0, 0, 0, 0, 0, 0),
    ("BTCUSDm", "1D", "tick"): (0, 0, 0, 0, 0, 0, 0),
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


def identical(x, y, keys=A.KEYS) -> list:
    """The keys on which two outputs differ (empty: identical). With the default ``keys`` both must have exactly
    ``A.KEYS`` in that order; each key of the contract's dtype and the same shape; floats bit for bit
    (``same_floats``), bools exactly."""
    if keys is A.KEYS and (tuple(x) != A.KEYS or tuple(y) != A.KEYS):
        return ["keys"]
    bad = []
    for k in keys:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if a.dtype != DTYPES[k] or b.dtype != DTYPES[k] or a.shape != b.shape:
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


def assert_identical(x, y, what, keys=A.KEYS):
    bad = identical(x, y, keys)
    assert not bad, (what, bad, {k: first_differences(x, y, k) for k in bad if k != "keys"})


def differing_bars(x, y, keys=A.KEYS) -> np.ndarray:
    """Per bar: True where any of ``keys`` differs (floats by their bits, NaN equal to NaN; bools exactly)."""
    out = np.zeros(len(np.asarray(x[keys[0]])), bool)
    for k in keys:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if a.dtype.kind == "f":
            na, nb = np.isnan(a), np.isnan(b)
            out |= (na != nb) | (~na & ~nb & (a.view(np.int64) != b.view(np.int64)))
        else:
            out |= a != b
    return out


# ───────────────────────────── the two ports' keywords ─────────────────────────────

def to_b(kw):
    """Port A's keywords as port B's (inputs and unknown keywords pass unchanged); None when a value has no
    counterpart."""
    out = {}
    for k, v in kw.items():
        if k not in READING_MAP:
            out[k] = v
            continue
        name, values = READING_MAP[k]
        if values is None:
            out[name] = v
        elif k == "buy_prev_strict":
            if not isinstance(v, (bool, np.bool_)):
                return None
            out[name] = values[bool(v)]
        elif not isinstance(v, str) or v not in values:
            return None
        else:
            out[name] = values[v]
    return out


B_TO_A = {name: (k, None if values is None else {bv: av for av, bv in values.items()})
          for k, (name, values) in READING_MAP.items()}


def to_a(kw):
    """Port B's keywords as port A's; None when a reading of port B's own (``B_ONLY``) is not at its default."""
    out = {}
    for k, v in kw.items():
        if k in B_ONLY:
            default = B_ONLY[k][1][0]
            if isinstance(default, bool):
                if not (isinstance(v, (bool, np.bool_)) and bool(v) == default):
                    return None
            elif not (isinstance(v, str) and v == default):
                return None
            continue
        if k not in B_TO_A:
            out[k] = v
            continue
        name, values = B_TO_A[k]
        if values is None:
            out[name] = v
        elif not isinstance(v, str) or v not in values:
            return None
        else:
            out[name] = values[v]
    return out


def both_ports(bars, **kw):
    """Port A with port A's keywords ``kw`` and port B with the same readings in its own names."""
    kb = to_b(kw)
    assert kb is not None, kw
    return A.rmi(*bars, **kw), B.rmi(*bars, **kb)


def transcription(bars, **kw):
    """Port A's own-test transcription (``TA.PineScript``) with port B's keywords: the mapped readings in port A's
    names, port B's own three as the transcription's switches."""
    sw = {B_ONLY[k][0]: v for k, v in kw.items() if k in B_ONLY}
    rest = to_a({k: v for k, v in kw.items() if k not in B_ONLY})
    assert rest is not None, kw
    return TA.PineScript(**rest, **sw).run(*bars)


def events_of(out):
    """(bar, side) of every signal, from the BUY / SELL arrays: +1 for a BUY, -1 for a SELL."""
    buy, sell = np.asarray(out["BUY"]), np.asarray(out["SELL"])
    return [(int(t), 1 if buy[t] else -1) for t in np.flatnonzero(buy | sell)]


# ───────────────────────────── counting on `dv` ─────────────────────────────

def year_of(tc) -> np.ndarray:
    """The UTC year a bar's period ends in (its close minus one second): a bar closing at 00:00 on 1 January counts
    in the year before."""
    return (np.asarray(tc, np.int64) - 1).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970


def dv_counts(out, b) -> tuple:
    """The recorded tuple of ``_DV_COUNTS`` for one output on one series' `dv` bars."""
    dv, yr = b.dv, b.year
    return (int(dv.sum()), tuple(int((out["BUY"] & dv & (yr == y)).sum()) for y in YEARS),
            tuple(int((out["SELL"] & dv & (yr == y)).sum()) for y in YEARS))


def reading_record(base, alt, dv) -> tuple:
    """(bars of `dv` where any key differs, signals on `dv` under ``alt``, signals on `dv` in one list only)."""
    ev0 = {e for e in events_of(base) if dv[e[0]]}
    ev1 = {e for e in events_of(alt) if dv[e[0]]}
    return int((differing_bars(base, alt) & dv).sum()), len(ev1), len(ev0 ^ ev1)


def degenerate_counts(out, vol, dv) -> tuple:
    """The recorded tuple of ``_DV_DEGENERATE`` (see there)."""
    x = out["rsi_mfi"]
    x1 = I.hist(x, 1)
    with np.errstate(invalid="ignore"):
        ties = (x == 66.0) | (x1 == 66.0) | (x == 30.0) | (x1 == 30.0)
        rows = ((out["lower"] == 0.0) & (out["upper"] > 0.0), (out["lower"] == 0.0) & (out["upper"] == 0.0),
                np.asarray(vol) == 0.0, ties, out["de"] == 0.0, (out["up"] == 0.0) & (out["down"] == 0.0),
                out["S"] == 0.0)
    return tuple(int((r & dv).sum()) for r in rows)


def closest_to_the_thresholds(out, dv) -> tuple:
    """On `dv`: the smallest |rsi_mfi - 66| and |rsi_mfi - 30|, and the smallest |de| relative to the close's EMA."""
    x = out["rsi_mfi"][dv]
    x = x[np.isfinite(x)]
    de = np.abs(out["de"][dv] / out["e"][dv])
    return float(np.min(np.abs(x - 66.0))), float(np.min(np.abs(x - 30.0))), float(np.min(de))


# ───────────────────────────── 1. the real bars (to 2026-11-13) ─────────────────────────────

def load_bars(symbol):
    """(data, None) with the study's 1H / 4H / 1D bars of ``symbol`` from its data start to 2026-11-13 00:00 UTC
    (exclusive), through ``tradeiq2_market.load(symbol, end=REAL_END)`` and ``Context(mk).bars(tf)``, with the volumes
    (gold its tick volume; BTC the Binance volume of ``Context.volume`` and its tick volume), the `dv` mask and the
    years; or (None, the reason to skip). Only the arrays the tests read are kept; the M1 bars are released before
    returning."""
    from backtesting.research import tradeiq2_market as M2
    from backtesting.research import tradeiq_market as TM

    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
        start = M2.data_start(symbol)
        months = set(store.available_months(symbol))
        if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
            return None, f"the tick store of {symbol} is not on this machine"
        try:
            mk = M2.load(symbol, end=REAL_END)
        except M2.HoldOutError as e:                              # study 2 not frozen on this machine
            return None, str(e)
        ctx = M2.Context(mk)
        end_s, dv0 = TM.s_of(REAL_END), TM.s_of(DV[0])
        iz = int(np.searchsorted(mk.t, end_s, side="left"))      # the first M1 bar at or after the window end
        bars = {}
        for tf in TFS:
            b = ctx.bars(tf)
            vols = {"tick": np.array(b.vol, dtype=np.float64)}
            missing = None
            if symbol.startswith("BTC"):
                try:
                    vols = {"binance": np.array(ctx.volume(tf), dtype=np.float64), **vols}
                    missing = np.array(ctx.volume_missing(tf), dtype=np.int64)
                except FileNotFoundError as e:
                    return None, f"the Binance klines are not on this machine: {e}"
            x = NS(t=b.t.copy(), tc=b.tc.copy(), ex=b.ex.copy(), o=b.o.copy(), h=b.h.copy(), l=b.l.copy(),
                   c=b.c.copy(), complete=b.complete.copy(), vols=vols, missing=missing)
            x.dv = (x.tc > dv0) & (x.ex < iz)
            x.year = year_of(x.tc)
            x.ohlc = (x.o, x.h, x.l, x.c)
            bars[tf] = x
        info = dict(start=start, m1_first=int(mk.t[0]), m1_last=int(mk.t[-1]), n_m1=len(mk.t), iz=iz, end_s=end_s,
                    dv0=dv0, s_of=TM.s_of)
        del ctx, mk
    return NS(symbol=symbol, bars=bars, **info), None


@pytest.fixture(scope="module")
def real():
    """Per symbol: ``load_bars``'s data, with both ports' outputs under the script's readings for every volume source
    (``b.out[source] = (port A's, port B's)``). Both symbols' bars stay cached (a few hundred MB at most); their M1
    bars do not."""
    cache = {}

    def get(symbol):
        if symbol not in cache:
            data, why = load_bars(symbol)
            if data is None:
                pytest.skip(why)
            for b in data.bars.values():
                b.out = {src: (A.rmi(*b.ohlc, vol), B.rmi(*b.ohlc, vol)) for src, vol in b.vols.items()}
            cache[symbol] = data
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_nothing_at_or_after_2026_11_13_is_loaded(symbol, real):
    data = real(symbol)
    assert data.start == ("2016-01-01" if symbol == "XAUUSDm" else "2018-01-01")
    assert data.m1_last + 60 <= data.end_s and data.iz == data.n_m1        # the last M1 bar ends by 2026-11-13
    first_bar = {"XAUUSDm": "2016-01-03 23:00", "BTCUSDm": "2018-01-01 00:00"}[symbol]
    assert data.m1_first == data.s_of(first_bar)
    for tf, b in data.bars.items():
        assert int(b.tc[-1]) <= data.end_s and bool(b.complete.all()), tf
        assert np.isfinite(np.c_[b.o, b.h, b.l, b.c]).all() and len(b.c) > 2700, tf
        assert tuple(b.vols) == SOURCES[symbol], tf
        for src, vol in b.vols.items():
            assert vol.shape == b.c.shape and np.isfinite(vol).all() and (vol >= 0).all(), (tf, src)
        # `dv` is exactly the bars closing inside (2021-01-01 00:00, 2026-11-13 00:00) on these bars
        assert np.array_equal(b.dv, (b.tc > data.dv0) & (b.tc < data.end_s)), tf
        if symbol == "BTCUSDm":                                  # an hour without a kline has volume 0
            assert b.missing.shape == b.c.shape and (b.missing >= 0).all(), tf
            if tf == "1H":
                assert set(np.unique(b.missing).tolist()) <= {0, 1} and np.all(b.vols["binance"][b.missing == 1] == 0)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_every_key_bit_for_bit(symbol, real):
    """The script's readings, every volume source: every key on every bar from the data start."""
    data = real(symbol)
    for tf, b in data.bars.items():
        for src, (ra, rb) in b.out.items():
            assert_identical(ra, rb, (symbol, tf, src))
            assert len([e for e in events_of(ra) if b.dv[e[0]]]) > 10, (symbol, tf, src)     # not an empty test


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_event_tables_are_identical(symbol, real):
    """Each port's own event list on its own output (port A's from BUY / SELL, port B's ``events``): the same bars and
    sides. The signals alternate, each BUY is a p_mom bar and each SELL an n_mom bar, and the state is one of the two
    from the first signal on (spec step 9)."""
    data = real(symbol)
    for tf, b in data.bars.items():
        for src, (ra, rb) in b.out.items():
            ea, eb = events_of(ra), B.events(rb)
            assert ea == eb, (symbol, tf, src)
            sides = [s for _, s in ea]
            assert all(x != y for x, y in zip(sides, sides[1:])), (symbol, tf, src)
            assert np.all(ra["p_mom"][ra["BUY"]]) and np.all(ra["n_mom"][ra["SELL"]]), (symbol, tf, src)
            t0 = ea[0][0]
            assert not (ra["positive"][:t0] | ra["negative"][:t0]).any(), (symbol, tf, src)
            assert np.all(ra["positive"][t0:] ^ ra["negative"][t0:]), (symbol, tf, src)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_recorded_dv_counts(symbol, real):
    """The `dv` signal counts recorded at the reconciliation, for both ports and every volume source: a guard against
    either port changing (counts only, no rule, no profit or loss)."""
    data = real(symbol)
    for tf, b in data.bars.items():
        for src, (ra, rb) in b.out.items():
            want = _DV_COUNTS[(symbol, tf, src)]
            assert dv_counts(ra, b) == want, (symbol, tf, src, dv_counts(ra, b))
            assert dv_counts(rb, b) == want, (symbol, tf, src, dv_counts(rb, b))
            assert sum(want[1]) + sum(want[2]) == len([e for e in events_of(ra) if b.dv[e[0]]]), (symbol, tf, src)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_every_reading_bit_for_bit(symbol, real):
    """Each alternative reading of port A, and the same reading in port B's names, with the study's volume: every key
    on every bar; and what the reading changes on `dv` (``_DV_READINGS``), the same in both ports. For BTC, the tick
    volume against the Binance volume as well (the RMI-TICK row's change)."""
    data = real(symbol)
    src = SOURCES[symbol][0]
    for tf, b in data.bars.items():
        vol = b.vols[src]
        base_a, base_b = b.out[src]
        want = _DV_READINGS[(symbol, tf)]
        for k, v in ALTERNATIVES:
            ra, rb = both_ports((*b.ohlc, vol), **{k: v})
            assert_identical(ra, rb, (symbol, tf, k, v))
            got = reading_record(base_a, ra, b.dv)
            assert got == want[f"{k}={v}"], (symbol, tf, k, v, got)
            assert reading_record(base_b, rb, b.dv) == got, (symbol, tf, k, v)
        if symbol == "BTCUSDm":
            got = reading_record(b.out["binance"][0], b.out["tick"][0], b.dv)
            assert got == want["volume=tick"], (symbol, tf, got)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_port_b_own_readings_against_port_a_transcription(symbol, real):
    """Port B's three readings without a port A keyword (the -0.0 loss series, Pine v6's lazy ``and``, a start in a
    state) against port A's own-test transcription with the same switch, with the study's volume: every key (every
    key but ``e`` / ``de`` under the lazy ``and``, ``LAZY_KEYS``), and what each changes on `dv`."""
    data = real(symbol)
    src = SOURCES[symbol][0]
    for tf, b in data.bars.items():
        bars = (*b.ohlc, b.vols[src])
        base = b.out[src][1]
        want = _DV_READINGS[(symbol, tf)]
        for k, v in B_ALTERNATIVES:
            rb = B.rmi(*bars, **{k: v})
            rp = transcription(bars, **{k: v})
            assert_identical(rb, rp, (symbol, tf, k, v), LAZY_KEYS if k == "lazy_and" else A.KEYS)
            got = reading_record(base, rb, b.dv)
            assert got == want[f"{k}={v}"], (symbol, tf, k, v, got)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_recorded_degenerate_bars_on_dv(symbol, real):
    """The bars of `dv` where a reading could bite (``_DV_DEGENERATE``), recorded for both ports; and how close the
    data come to the comparisons the events make: never an exact tie at 66 or 30 and never a flat EMA, so traps 4, 6
    and 12 and every strictness choice are idle on `dv`, and no rounding of another order of operations (about 1e-13
    of the line) can move an event."""
    data = real(symbol)
    for tf, b in data.bars.items():
        for src, (ra, rb) in b.out.items():
            want = _DV_DEGENERATE[(symbol, tf, src)]
            assert degenerate_counts(ra, b.vols[src], b.dv) == want, (symbol, tf, src, degenerate_counts(
                ra, b.vols[src], b.dv))
            assert degenerate_counts(rb, b.vols[src], b.dv) == want, (symbol, tf, src)
            d66, d30, dde = closest_to_the_thresholds(ra, b.dv)
            assert d66 > 1e-6 and d30 > 1e-6 and dde > 1e-12, (symbol, tf, src, d66, d30, dde)


# ───────────────────────────── 2. the mismatches, by hand ─────────────────────────────

def rising_bars(n=40):
    """Closes 1000 + t, high / low = close +- 1 (hlc3 is the close exactly), volume 100: every change is a gain, so
    down = 0 < up from bar 14, and no hlc3 falls, so the MFI's lower sum is 0 from bar 14 (bar 13's holds bar 0's
    term, which counts on both sides)."""
    c = 1000.0 + np.arange(float(n))
    return np.r_[c[0], c[:-1]], c + 1.0, c - 1.0, c, np.full(n, 100.0)


def test_mismatch_1_the_division_reading_holds_in_every_division():
    """Trap 5's alternative, port A's ``mfi_div0="na"`` and port B's ``div0="na"``, is "Pine turning x / 0 into na"
    (spec section 9, trap 5; the AlphaTrend spec's trap 9 words it "every x / 0"): a rule of the platform. Port B
    applied it to every division of the script (L23, L24, L59, L62), port A to the MFI's (L24) only. They met where a
    reading of L23 divides by zero: ``rsi_formula="pine_rsi"`` (TradingView's reference 100 - 100 / (1 + RS) with
    RS = up / down, without L23's guard) on rising closes, where down = 0 < up from bar 14. Port A gave 100 there
    (IEEE: up / 0 = +inf), port B na. A platform rule cannot stop at one built-in, so port B was right; port A now
    divides through one helper (``_div``) that applies the rule in L23, L24, L59 and L62. The script's own L23 never
    divides by zero (its guard tests down = 0 first), the MFI is na on those bars under both readings (lower = 0 too),
    and on real bars up and down are never 0 after the warm-up (section 1): the fix changes no value of the script's
    readings and no event under any reading on the study's bars."""
    bars = rising_bars()
    kw = dict(rsi_formula="pine_rsi", mfi_div0="na")
    ra, rb = both_ports(bars, **kw)
    assert_identical(ra, rb, kw)
    assert np.all(ra["down"][14:] == 0.0) and np.all(ra["up"][14:] > 0.0)
    assert np.isnan(ra["rsi"][14:]).all()
    with np.errstate(divide="ignore"):
        before = 100.0 - (100.0 / (1.0 + ra["up"] / ra["down"]))            # port A's L23 before the fix: IEEE
    assert np.all(before[14:] == 100.0)
    assert np.all(ra["lower"][14:] == 0.0) and np.isnan(ra["mf"][14:]).all() and np.isnan(ra["rsi_mfi"]).all()
    for extra in ({}, {"mfi_div0": "na"}, {"rsi_formula": "pine_rsi"}):     # the guard, or IEEE: 100
        r, q = both_ports(bars, **extra)
        assert_identical(r, q, extra)
        assert np.all(r["rsi"][14:] == 100.0), extra
    # L59 under the rule, on bars no market makes (a range of -1 beside one of +1: the 20-bar range sum is 0 under a
    # range of 1): +inf in IEEE, na under the na rule, in both ports
    n = 60
    c = np.full(n, 100.0)
    h, lo = c.copy(), c.copy()
    h[39], lo[39], h[40], lo[40] = 99.5, 100.5, 100.5, 99.5
    odd = (c.copy(), h, lo, c, np.full(n, 10.0))
    for div0 in ("ieee", "na"):
        assert_identical(*both_ports(odd, mfi_div0=div0), div0)
    assert A.rmi(*odd)["S"][40] == 0.0 and A.rmi(*odd)["weight"][40] == math.inf
    assert np.isnan(A.rmi(*odd, mfi_div0="na")["weight"][40]) and np.isnan(B.rmi(*odd, div0="na")["weight"][40])


def test_mismatch_2_the_simple_range_mean_reads_l59_as_weight_equal_to_range():
    """Trap 10's alternative, port A's ``range_ma="simple"`` and port B's ``range_mean="simple"``: the simple
    range-weighted mean sum(close x range) / sum(range). Port B read it as L59's weight taken as the range itself,
    with L60-L62 as written: ``weight`` is the range, ``num`` its close-weighted sum, ``tw`` its sum (S), and
    ``rwma = num / tw`` (L62). Port A kept the script's ``weight``, ``num`` and ``tw`` and replaced only ``rwma`` by
    the simple ratio, so under its reading ``rwma`` was not ``num / tw``, the one thing L62 says. The line was the
    same in both. The trap's item is "rangeMA weights (L58-L62)", and only port B's reading changes the weights and
    keeps L60-L62 as written, so port B was right and port A is fixed (``weight`` from bar 0, ``num`` and ``tw`` from
    bar 19 under the reading). Display only: no event reads it. Hand series (port A's trap 10): closes 100 + t, ranges
    1 on bars 0-29 and 3 from bar 30; the simple mean at bar 49 is 139.5."""
    n = 70
    cc = 100.0 + np.arange(float(n))
    r = np.where(np.arange(n) < 30, 1.0, 3.0)
    bars = (cc.copy(), cc + r / 2, cc - r / 2, cc, np.full(n, 100.0))
    ra, rb = both_ports(bars, range_ma="simple")
    assert_identical(ra, rb, "simple")
    script = A.rmi(*bars)
    assert ra["rwma"][49] == 139.5 and TA.first_valid(ra["rwma"]) == 19 and TA.first_valid(ra["weight"]) == 0
    assert same_floats(ra["weight"], r) and same_floats(ra["tw"], script["S"])
    assert same_floats(ra["num"], I.math_sum(cc * r, 20)) and same_floats(ra["rwma"], ra["num"] / ra["tw"])
    # port A before the fix: the script's weight, num and tw beside the simple rwma, whose ratio is not rwma
    assert not same_floats(script["weight"], ra["weight"]) and not same_floats(script["num"], ra["num"])
    assert np.nanmax(np.abs(script["num"] / script["tw"] - ra["rwma"])) > 1.5


def test_mismatch_3_the_close_term_delay_sits_inside_m():
    """Trap 11's alternative ``band_delay="close"``: L52's 20-bar delay read on the close term, the smaller of
    ATR30 x 0.3 and close[t-20] x 0.003, with nothing delayed after the min. Port B's ``m`` (the key of L52's
    ``math.min``) was that min; port A's ``m`` stayed the script's undelayed min, a value the script read that way
    never computes. The band was the same in both. Every key is its expression under the reading (the rule port A's
    mismatch 2 broke too), so port B was right; port A is fixed. Display only. Hand series (port A's ``band_bars``):
    the ATR term is the smaller on bars 0-149 (there both m agree), the close term on bars 150-299: at bar 250 the
    reading's m is 0.003 close[230], the script's 0.003 close[250]."""
    bars = tuple(TA.band_bars())
    c = bars[3]
    ra, rb = both_ports(bars, band_delay="close")
    assert_identical(ra, rb, "close")
    script = A.rmi(*bars)
    assert ra["m"][250] == c[230] * 0.003 and script["m"][250] == c[250] * 0.003 and ra["m"][250] < script["m"][250]
    assert same_floats(ra["Band"], ra["m"] / 2 * 8) and same_floats(ra["m"][49:150], script["m"][49:150])
    before = np.minimum(script["ATR30"] * 0.3, I.hist(c * 0.003, 20)) / 2 * 8       # port A's band before the fix
    assert same_floats(before, ra["Band"]) and not same_floats(script["m"], ra["m"])


def test_mismatch_4_math_min_of_two_zeros_is_minus_zero():
    """L52's ``math.min`` of two zeros. On a constant market at -0.0 the true ranges are +0.0 (so is ATR30) and the
    close term is -0.0 x 0.003 = -0.0: port A (numpy's ``minimum``) gave m = -0.0, port B's ``pmin`` (``a if a <= b
    else b``) +0.0, and Band followed. Pine's ``math.min`` / ``math.max`` order -0.0 below +0.0, as IEEE 754-2019's
    ``minimum`` / ``maximum`` and Java's and JavaScript's ``Math.min`` / ``Math.max`` do, so port A was right; port B's
    ``pmin`` and ``pmax`` are fixed. Only m and Band can show it (the true range and the gain series, B's other two
    calls, are washed to +0.0 by their averages), and only on a price of exactly -0.0: nothing on real bars."""
    x = np.full(80, -0.0)
    vol = np.full(80, 5.0)
    ra, rb = A.rmi(x, x, x, x, vol), B.rmi(x, x, x, x, vol)
    assert_identical(ra, rb, "-0.0")
    assert np.all(ra["ATR30"][29:] == 0.0) and not np.signbit(ra["ATR30"][29:]).any()
    assert np.signbit(ra["m"][29:]).all() and np.signbit(ra["Band"][49:]).all()
    before = lambda a, b: a if a <= b else b                                 # port B's pmin before the fix
    assert not np.signbit(before(0.0, -0.0))
    assert np.signbit(B.pmin(0.0, -0.0)) and np.signbit(B.pmin(-0.0, 0.0)) and np.signbit(B.pmin(-0.0, -0.0))
    assert not np.signbit(B.pmax(0.0, -0.0)) and not np.signbit(B.pmax(-0.0, 0.0)) and np.signbit(B.pmax(-0.0, -0.0))
    assert np.signbit(np.minimum(0.0, -0.0)) and not np.signbit(np.maximum(-0.0, 0.0))      # port A's numpy
    assert B.pmin(1.0, NAN) != B.pmin(1.0, NAN) and B.pmax(2.0, 3.0) == 3.0 and B.pmin(2.0, 3.0) == 2.0
    z = np.zeros(80)
    assert_identical(A.rmi(z, z, z, z, vol), B.rmi(z, z, z, z, vol), "+0.0")


def test_mismatch_5_the_inputs_are_keyword_only_in_both():
    """The contract is ``rmi(o, h, l, c, v=None, **inputs)``: port B's inputs were keyword-only, port A's could also be
    given by position (``rmi(o, h, l, c, v, 14)``). Port A is now keyword-only too; no caller passed them by position
    (its own tests and the replay of section 3 run unchanged)."""
    bars = TA.random_bars(100, 3)
    for f in (A.rmi, B.rmi):
        with pytest.raises(TypeError):
            f(*bars, 14)
        params = inspect.signature(f).parameters
        assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for k, p in params.items() if k not in ("o", "h", "l",
                                                                                                       "c", "v"))


def test_finding_the_minus_zero_loss_shows_under_the_first_value_seed():
    """Not a mismatch (both ports agree), but a correction to both ports' notes and to the spec's trap 2 ("harmless:
    the sums and averages give +0.0"). That holds under the script's SMA seed (0.0 + -0.0 is +0.0). Under
    ``rma_seed="first"`` the first loss value is the seed, so a start of rising closes keeps ``down`` at -0.0 until the
    first fall, and port B's ``loss="max_neg"`` (``math.max(-dc, 0)``) gives +0.0 there. The sharpness check found it:
    a copy of port B with the loss written as max(-dc, 0) fails this file. down = 0 holds either way (L23), so no
    other key moves."""
    c = np.r_[1000.0 + np.arange(10.0), 1009.0 - np.arange(1.0, 11.0)]          # nine rises, then falls
    bars = (np.r_[c[0], c[:-1]], c + 1.0, c - 1.0, c, np.full(20, 100.0))
    ra, rb = both_ports(bars, rma_seed="first")
    assert_identical(ra, rb, "first")
    assert np.all(ra["down"][1:10] == 0.0) and np.signbit(ra["down"][1:10]).all() and ra["down"][10] > 0.0
    alt = B.rmi(*bars, rma_seed="first", loss="max_neg")
    assert not np.signbit(alt["down"][1:10]).any() and identical(ra, alt) == ["down"]
    assert_identical(alt, transcription(bars, rma_seed="first", loss="max_neg"), "port A's transcription")
    assert_identical(B.rmi(*bars, loss="max_neg"), B.rmi(*bars), "the SMA seed")


# ───────────────────────────── 3. both ports' own tests through the other port ─────────────────────────────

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
            if type(v).__name__ == "ParameterSet":
                vals = tuple(v.values)
            else:
                vals = tuple(v) if len(names) > 1 else (v,)
            rows.append(dict(zip(names, vals)))
        grids.append(rows)
    combos = [{k: v for d in c for k, v in d.items()} for c in itertools.product(*grids)] if grids else [{}]
    wanted = set(inspect.signature(fn).parameters)
    return combos if all(set(c) == wanted for c in combos) else None


def _own_tests(module):
    """(test function name, parameters) for every test of ``module`` that takes no fixture."""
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
A_NO_RMI = {"test_events_on_exact_values", "test_mfi_on_a_source_with_leading_na",   # port A's helpers only
            "test_defaults_and_readings_tables"}                                  # its one call raises


def outside_contract(args, kwargs) -> bool:
    """The inputs only one port takes, by design (section 5): a fractional threshold or a negative volume (port B
    takes them; the script's thresholds are int inputs, L14-L15, and no market has a negative volume) and a
    ``Fraction`` number (port A takes it)."""
    for k in ("pmom", "nmom"):
        x = kwargs.get(k)
        if isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, (bool, np.bool_)) \
                and math.isfinite(float(x)) and not float(x).is_integer():
            return True
    if any(isinstance(x, Fraction) for x in kwargs.values()):
        return True
    v = args[4] if len(args) > 4 else kwargs.get("v")
    return v is not None and bool(np.any(np.asarray(v, np.float64) < 0.0))


class Spy:
    """Wraps one port's ``rmi`` (or port B's ``rmi_trace``) for the duration of one own test: each call that returns
    is also made in the other port, with the readings mapped, and compared bit for bit on ``KEYS``. A call that
    raises is passed on unchanged (the refusals are section 5's); a call with one of port B's own readings away from
    its default has no counterpart (``skipped``; section 3's last test and section 1 compare them with port A's
    transcription); a call the other port refuses must be outside the contract (``refused``)."""

    def __init__(self, fn, other, mapping, a_first):
        self.compared = self.skipped = self.refused = 0

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            out = fn(*args, **kwargs)
            kw = mapping(kwargs)
            if kw is None:
                self.skipped += 1
                return out
            try:
                ref = other(*args, **kw)
            except ValueError:
                if not outside_contract(args, kwargs):
                    raise
                self.refused += 1
                return out
            x, y = ({k: out[k] for k in A.KEYS}, ref) if a_first else (ref, {k: out[k] for k in A.KEYS})
            assert_identical(x, y, ("own-test call", kwargs))
            self.compared += 1
            return out
        self.wrapper = wrapper


def test_the_own_test_lists_are_complete():
    """Every test of port A's file is replayed, and every test of port B's file but the real-bar one (its real bars
    are section 1's); a new or renamed test is picked up by itself."""
    assert len(A_OWN) >= 75 and {p.values[0] for p in A_OWN} == {n for n in vars(TA) if n.startswith("test_")}
    assert len(B_OWN) >= 42 and {n for n in vars(TB) if n.startswith("test_")} - {p.values[0] for p in B_OWN} == \
        {"test_real_bars"}


@pytest.mark.parametrize("name, params", A_OWN)
def test_port_a_own_tests_give_the_same_values_in_port_b(name, params, monkeypatch):
    """Port A's test ``name`` runs as written (its own assertions included), while each of its ``rmi`` calls is also
    made in port B and compared bit for bit. Every port A reading has a port B counterpart, and port B takes every
    input port A takes in its tests."""
    spy = Spy(A.rmi, B.rmi, to_b, True)
    monkeypatch.setattr(A, "rmi", spy.wrapper)
    getattr(TA, name)(**params)
    assert spy.compared or name in A_NO_RMI, name
    assert not spy.skipped and not spy.refused, (name, spy.skipped, spy.refused)


@pytest.mark.parametrize("name, params", B_OWN)
def test_port_b_own_tests_give_the_same_values_in_port_a(name, params, monkeypatch):
    """Port B's test ``name`` runs as written, while each of its ``rmi`` and ``rmi_trace`` calls is also made in port
    A and compared bit for bit on ``KEYS``. Skipped: the calls with port B's own readings (``loss``, ``lazy_and``,
    ``start_state``); refused by port A: a fractional threshold (``test_trap_06``'s probe of the strict test)."""
    spies = (Spy(B.rmi, A.rmi, to_a, False), Spy(B.rmi_trace, A.rmi, to_a, False))
    monkeypatch.setattr(B, "rmi", spies[0].wrapper)
    monkeypatch.setattr(B, "rmi_trace", spies[1].wrapper)
    getattr(TB, name)(**params)
    assert sum(s.compared for s in spies) or name in ("test_call_sites_on_their_own",
                                                      "test_oracle_imports_only_stdlib_and_numpy",
                                                      "test_trap_16_nothing_else_no_lookahead"), name
    assert sum(s.refused for s in spies) == (2 if name == "test_trap_06_the_buy_cross_is_strict" else 0), name


def own_test_series():
    """The series both own test files run their readings on: port A's six (``TA.SERIES``) and two of its regime
    series, port B's walks and hand bars."""
    out = {f"A {k}": tuple(f()) for k, f in TA.SERIES.items()}
    out.update({"A regimes 21": tuple(TA.regime_bars(2500, 21)), "A walk 0.5 grid 22": tuple(
        TA.random_bars(2500, 22, grid=0.5, vol=0.5)), "B walk gold-like": TB.walk(1500, 41),
        "B walk BTC-like": TB.walk(1500, 42, 30000.0, 100.0), "B hand 1": TB.hand1(), "B hand 2": TB.hand2(),
        "B hand 3": TB.hand3(), "B hand 6 flat, a tick": TB.hand6_flat(True), "B hand 6 stuck": TB.hand6_stuck()})
    return out


@pytest.mark.parametrize("reading", B_ALTERNATIVES, ids=lambda r: f"{r[0]}={r[1]}")
def test_port_b_own_readings_equal_port_a_transcription(reading):
    """Port B's three readings without a port A keyword against port A's own-test transcription with the same
    switch (``loss_form``, ``lazy_and``, ``state0``), alone and composed with mapped readings, on the series of both
    own test files: every key (``LAZY_KEYS`` under the lazy ``and``). The lazy ``and`` and the start states move
    events on these series; the loss form cannot (trap 2)."""
    k, v = reading
    keys = LAZY_KEYS if k == "lazy_and" else A.KEYS
    moved = 0
    for name, bars in own_test_series().items():
        for extra in ({}, {"sell_test": "cross"}, {"buy_prev": "le", "ema_seed": "sma", "rma_seed": "first"},
                      {"div0": "na", "range_mean": "simple", "band_delay": "close"}):
            kw = {k: v, **extra}
            rb = B.rmi(*bars, **kw)
            assert_identical(rb, transcription(bars, **kw), (name, kw), keys)
            moved += B.events(rb) != B.events(B.rmi(*bars, **extra))
    assert (moved == 0) == (k == "loss"), moved


# ───────────────────────────── 4. synthetic bars ─────────────────────────────

KINDS = ("walk", "btc", "grid05", "grid001", "whole", "flat", "const", "trend", "gaps", "novol", "zero", "wide",
         "regimes")


def synthetic(rng, n, kind):
    """Random bars of one kind (``KINDS``), as (o, h, l, c, v). The open is the previous close (moved on ``gaps``);
    highs and lows wrap the body.

    walk: a gold-like random walk with tick counts 1-999; btc: BTC-like (30,000, steps of 100) with real-valued
    volumes, 3 % of them 0; grid05 / grid001 / whole: 0.5, 0.01 and whole-number grids (unchanged closes and hlc3:
    zero changes that add to neither money flow); flat: flat runs with steps (zero changes, zero ranges, 20-bar range
    sums of 0); const: one price throughout (100, 0.0, -0.0, -5 or 1923.45: up = down = 0, upper = lower = 0, S = 0);
    trend: monotone legs of 10-80 bars (down = 0 or up = 0 for long stretches, lower = 0 < upper: mf 100); gaps:
    jumps between a close and the next open; novol: stretches of 10-40 bars without volume (an empty MFI); zero: prices
    crossing 0 on a 0.5 grid (negative prices, -0.0 from rounding); wide: bars of 3 % (the band's close term the
    smaller, as on BTC 1D); regimes: port A's regime series (trends, flats, chop)."""
    if n == 0:
        z = np.zeros(0)
        return z, z.copy(), z.copy(), z.copy(), z.copy()
    if kind == "regimes":
        return tuple(TA.regime_bars(n, int(rng.integers(1, 10 ** 6)), grid=(None, 0.5)[int(rng.integers(0, 2))]))
    if kind == "const":
        x = np.full(n, float(rng.choice([100.0, 0.0, -0.0, -5.0, 1923.45])))
        return x.copy(), x.copy(), x.copy(), x.copy(), rng.integers(0, 50, n).astype(np.float64)
    if kind == "flat":
        c = 100.0 + np.cumsum(rng.choice([-1.0, -0.5, 0.0, 0.5, 1.0], n, p=[0.04, 0.04, 0.84, 0.04, 0.04]))
        o = np.r_[c[:1], c[:-1]]
        wick = 0.5 * (rng.random(n) < 0.3)
        return o, np.maximum(o, c) + wick, np.minimum(o, c) - wick, c, rng.integers(0, 30, n).astype(np.float64)
    if kind == "trend":
        steps = []
        while len(steps) < n:
            steps += [float(rng.choice([-1.0, 1.0])) * float(rng.uniform(0.25, 2.0))] * int(rng.integers(10, 81))
        c = 1000.0 + np.cumsum(steps[:n])
        o = np.r_[c[:1], c[:-1]]
        w = np.abs(rng.normal(0.0, 0.3, n))
        return o, np.maximum(o, c) + w, np.minimum(o, c) - w, c, rng.integers(1, 500, n).astype(np.float64)
    step, scale, p0 = {"walk": (None, 1.5, 2000.0), "btc": (None, 100.0, 30000.0), "grid05": (0.5, 0.5, 1500.0),
                       "grid001": (0.01, 1.0, 2000.0), "whole": (1.0, 0.7, 50.0), "gaps": (None, 1.0, 500.0),
                       "novol": (None, 1.5, 2000.0), "zero": (0.5, 0.4, 0.0), "wide": (None, 30.0, 1000.0)}[kind]
    move = rng.normal(0.0, scale, n)
    jump = np.where(rng.random(n) < 0.1, rng.normal(0.0, 15.0 * scale, n), 0.0) if kind == "gaps" else np.zeros(n)
    c = p0 + np.cumsum(move + jump)
    o = np.r_[c[:1], c[:-1] + jump[1:]]
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, scale, n))
    lo = np.minimum(o, c) - np.abs(rng.normal(0.0, scale, n))
    if step is not None:
        o, h, lo, c = (np.round(x / step) * step for x in (o, h, lo, c))
        h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    if kind == "btc":
        v = rng.gamma(2.0, 50.0, n)
        v[rng.random(n) < 0.03] = 0.0
    else:
        v = rng.integers(1, 1000, n).astype(np.float64)
    if kind == "novol":
        for _ in range(int(rng.integers(1, 4))):
            a = int(rng.integers(0, n))
            v[a:a + int(rng.integers(10, 41))] = 0.0
    return o, h, lo, c, v


def random_inputs(rng):
    """The script's inputs, mostly the defaults (no input has a range in the script, L13-L15), and a random set of
    readings in port A's names."""
    kw = {}
    if rng.random() < 0.5:
        kw["length"] = int(rng.choice([1, 2, 3, 5, 14, 21, 50, int(rng.integers(1, 61))]))
    if rng.random() < 0.3:
        kw["pmom"], kw["nmom"] = int(rng.integers(0, 101)), int(rng.integers(0, 101))
    if rng.random() < 0.25:
        kw["momentum"] = int(rng.choice([2, 3, 4, 5, 10]))
    for k, (_, values) in READING_MAP.items():
        if values is not None and rng.random() < 0.3:
            kw[k] = list(values)[int(rng.integers(0, len(values)))]
    return kw


@pytest.mark.parametrize("seed", range(8))
def test_random_bars_inputs_and_readings_bit_for_bit(seed):
    """39 random cases per seed (every kind three times), each also cut to a random length; each port's own event
    list too."""
    rng = np.random.default_rng(2026_11_29 + seed)
    signals = 0
    for case in range(3 * len(KINDS)):
        kind = KINDS[case % len(KINDS)]
        n = int(rng.choice([1, 2, 14, 15, 30, 50, 120, 400, 1200]))
        bars = synthetic(rng, n, kind)
        kw = random_inputs(rng)
        ra, rb = both_ports(bars, **kw)
        assert_identical(ra, rb, (seed, case, kind, n, kw))
        assert events_of(ra) == B.events(rb), (seed, case)
        signals += len(events_of(ra))
        m = int(rng.integers(0, n + 1))
        assert_identical(*both_ports(tuple(x[:m] for x in bars), **kw), (seed, case, kind, m, kw))
    assert signals > 40, signals


def hand_bars():
    """The hand-made bars of both ports' own tests (built by their own helpers) and a few more: name -> (bars,
    inputs)."""
    flat_close, _ = TA.flat_close_bars()
    walk = TA.random_bars(400, 7)
    flat_start = np.concatenate((np.full(40, walk[3][0]), walk[3][1:]))
    zero_rng = TA.random_bars(300, 12)
    for x in zero_rng[:4]:
        x[120:145] = zero_rng[3][120]
    quiet = TA.random_bars(600, 20)
    quiet[4][200:230] = 0.0
    n = 70
    cc = 100.0 + np.arange(float(n))
    r = np.where(np.arange(n) < 30, 1.0, 3.0)
    const = {z: np.full(80, z) for z in (100.0, 0.0, -0.0)}
    return {
        "A trap 1 closes (length 2)": (tuple(TA.bars([10.0, 12.0, 11.0, 15.0, 10.0, 16.0, 12.0])), dict(length=2)),
        "A trap 5 the MFI by hand (length 3)": (tuple(TA.bars([10.0, 11.0, 11.0, 9.0, 12.0, 12.0, 13.0],
                                                              v=[1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0])), dict(length=3)),
        "A trap 6 rsi_mfi = 66.0 on bar 2 (length 2)": (tuple(TA.bars([100.0, 124.0, 123.0, 131.0, 131.5, 132.0], v=[
            1000.0, 1107.0, 1984.0, 2000.0, 2000.0, 2000.0])), dict(length=2)),
        "A trap 7 falling closes": (tuple(TA.bars(200.0 - np.arange(80.0))), {}),
        "A trap 10 ranges 1 then 3": ((cc.copy(), cc + r / 2, cc - r / 2, cc, np.full(n, 100.0)), {}),
        "A trap 11 band regimes": (tuple(TA.band_bars()), {}),
        "A trap 12 a zero range sum": (tuple(zero_rng), {}),
        "A hand 6 a flat close (de = 0)": (tuple(flat_close), {}),
        "B hand 1 rsi_mfi = 66.0 on bar 14": (TB.hand1(), {}),
        "B hand 1, close 1100 from bar 15": (TB.hand1(1100.0), {}),
        "B hand 2 n_mom on five bars": (TB.hand2(), {}),
        "B hand 3 the first event a SELL": (TB.hand3(), {}),
        "B hand 5 alternating ranges": (TB.hand5()[:5], {}),
        "B hand 6 a flat 1024": (TB.hand6_flat(), {}),
        "B hand 6 a flat 1024, a tick up": (TB.hand6_flat(True), {}),
        "B hand 6 the stuck EMA": (TB.hand6_stuck(), {}),
        "rising closes (down = 0 < up)": (rising_bars(), {}),
        "falling closes (up = 0 < down)": (tuple(x[::-1].copy() if i < 4 else x for i, x in
                                                 enumerate(rising_bars())), {}),
        "a flat start, then a walk (up = down = 0)": (tuple(TA.bars(flat_start)), {}),
        "30 bars without volume": (tuple(quiet), {}),
        **{f"a constant market at {z!r}": ((x.copy(), x.copy(), x.copy(), x.copy(), np.full(80, 5.0)), {})
           for z, x in const.items()},
    }


HAND = hand_bars()


@pytest.mark.parametrize("name", list(HAND))
def test_hand_made_bars_under_every_reading_bit_for_bit(name):
    """Each hand-made series under the script's readings and under each alternative reading, with its own inputs and
    with lengths 1 and 2, levels 50 / 50 and a momentum of 3."""
    bars, kw = HAND[name]
    for inputs in (kw, {**kw, "length": 1}, {**kw, "length": 2}, {**kw, "pmom": 50, "nmom": 50},
                   {**kw, "momentum": 3}):
        for k, v in [(None, None)] + ALTERNATIVES:
            all_kw = {**inputs, **({} if k is None else {k: v})}
            assert_identical(*both_ports(bars, **all_kw), (name, all_kw))


# hand series with exact values of rsi_mfi on known bars (the ties the thresholds can meet)
TIES = {
    "A trap 6 rsi_mfi = 66.0 on bar 2 (length 2)": (2, 66.0),
    "B hand 1 rsi_mfi = 66.0 on bar 14": (14, 66.0),
    "B hand 2 n_mom on five bars": (14, 0.0),
    "B hand 6 a flat 1024": (14, 50.0),
    "B hand 6 a flat 1024, a tick up": (20, 50.0),
    "rising closes (down = 0 < up)": (14, 100.0),
}


@pytest.mark.parametrize("name", list(TIES))
def test_exact_ties_at_the_thresholds_bit_for_bit(name):
    """Thresholds set exactly on the values rsi_mfi takes (spec hand tests 1, 2 and 6): every pair of levels from 0,
    30, 50, 66 and 100, under both BUY tests (strict, ``ta.crossover``) and both SELL tests (level, cross)."""
    bars, kw = HAND[name]
    t, x = TIES[name]
    got = A.rmi(*bars, **kw)["rsi_mfi"][t]
    assert got == x or (math.isnan(x) and math.isnan(got)), (name, got)
    for pmom, nmom in itertools.product((0, 30, 50, 66, 100), repeat=2):
        for extra in ({}, {"buy_prev_strict": False}, {"sell_test": "cross"},
                      {"buy_prev_strict": False, "sell_test": "cross"}):
            all_kw = {**kw, "pmom": pmom, "nmom": nmom, **extra}
            assert_identical(*both_ports(bars, **all_kw), (name, all_kw))


def test_short_series_bit_for_bit():
    """0 to 40 bars of every kind (the warm-up: dc from bar M, the RSI from M + L - 1, the MFI from L - 1, ATR30 from
    29, rwma from 38, Band from 49), with inputs and readings that act early."""
    rng = np.random.default_rng(55)
    for kind in KINDS:
        bars = synthetic(rng, 52, kind)
        for n in range(53):
            part = tuple(x[:n] for x in bars)
            for kw in ({}, dict(length=1), dict(length=2, momentum=2), dict(length=1, rma_seed="first"),
                       dict(ema_seed="sma", band_delay="none"), dict(range_ma="simple", band_delay="close"),
                       dict(length=3, rsi_formula="pine_rsi", mfi_div0="na", sell_test="cross"),
                       dict(length=2, pmom=50, nmom=50, buy_prev_strict=False)):
                assert_identical(*both_ports(part, **kw), (kind, n, kw))


@pytest.mark.parametrize("kw", [
    {},                                                                   # the script's defaults
    dict(length=1), dict(length=2), dict(length=500),                     # a length longer than some series
    dict(momentum=50), dict(length=1, momentum=1, rma_seed="first"),
    dict(pmom=0, nmom=0), dict(pmom=100, nmom=100), dict(pmom=-5, nmom=101), dict(pmom=20, nmom=80),
    dict(length=14.0, momentum=1.0, pmom=66.0, nmom=30.0),                # integral floats for integers
    dict(length=np.int64(14), pmom=np.int32(66), nmom=np.uint8(30)),      # numpy integers
], ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_inputs_at_their_bounds_bit_for_bit(kw):
    rng = np.random.default_rng(91)
    for kind in KINDS:
        bars = synthetic(rng, 700, kind)
        assert_identical(*both_ports(bars, **kw), (kind, kw))
        for n in (0, 1, 13, 14, 15, 49, 50):
            assert_identical(*both_ports(tuple(x[:n] for x in bars), **kw), (kind, n, kw))


# ───────────────────────────── 5. the contract outside the values ─────────────────────────────

def test_the_contract_keys_dtypes_signatures_and_defaults_are_the_same():
    assert A.KEYS == B.KEYS and len(A.KEYS) == 28
    assert A.BOOL_KEYS == B._BOOL_KEYS and A.FLOAT_KEYS == B._FLOAT_KEYS
    bars = synthetic(np.random.default_rng(3), 300, "walk")
    ra, rb = A.rmi(*bars), B.rmi(*bars)
    assert {k: v.dtype for k, v in ra.items()} == {k: v.dtype for k, v in rb.items()} == \
        {k: np.dtype(v) for k, v in DTYPES.items()}
    pa, pb = inspect.signature(A.rmi).parameters, inspect.signature(B.rmi).parameters
    assert list(pa)[:5] == list(pb)[:5] == ["o", "h", "l", "c", "v"] and pa["v"].default is pb["v"].default is None
    kw_only = inspect.Parameter.KEYWORD_ONLY
    for k in INPUTS:
        assert pa[k].kind is pb[k].kind is kw_only and pa[k].default == pb[k].default == A.DEFAULTS[k], k
    assert pa["momentum"].kind is pb["momentum"].kind is kw_only
    assert pa["momentum"].default == pb["momentum"].default == 1
    # the reading map covers every reading of both ports, value for value, the default onto the default
    assert set(READING_MAP) == set(A.READINGS)
    assert {name for name, _ in READING_MAP.values()} - {"momentum"} | set(B_ONLY) == set(B.READINGS)
    for k, (name, values) in READING_MAP.items():
        assert pa[k].kind is pb[name].kind is kw_only and pa[k].default == A.READINGS[k], k
        if values is None:
            continue
        assert tuple(values) == (A.CHOICES[k] if k in A.CHOICES else (True, False)), k
        assert tuple(values.values()) == B.READINGS[name] and values[A.READINGS[k]] == B.READINGS[name][0], k
        assert pb[name].default == B.READINGS[name][0], k
    for k, (switch, values) in B_ONLY.items():
        assert values == B.READINGS[k] and pb[k].default == values[0] and TA.PineScript.OPTS[switch] == values[0], k
    assert set(pa) - {"o", "h", "l", "c", "v"} == set(INPUTS) | set(A.READINGS)
    assert set(pb) - {"o", "h", "l", "c", "v"} == set(INPUTS) | set(B.READINGS) | {"momentum"}


def test_the_two_ports_refuse_the_same_inputs_and_leave_them_alone():
    """Bars that are not 1-D, of unequal lengths or not finite (Pine's na bars are not ported), no volume, inputs of
    the wrong type or outside the script's integers (L13-L15: ``length`` >= 1; the thresholds any integer), readings
    that are not one of the values: both raise ValueError (TypeError for positional or unknown inputs, such as the
    display input ``filleshow``, L16). Outside the shared contract, by design: port A also takes a ``Fraction`` for a
    number, port B also takes a fractional threshold (port B's own tests use one to probe the strict comparison) and
    a negative volume; the script's inputs are integers and no market has a negative volume."""
    rng = np.random.default_rng(8)
    o, h, lo, c, v = synthetic(rng, 120, "walk")
    keep = [x.copy() for x in (o, h, lo, c, v)]
    bad_rows = [(o, h, lo, c[:-1], v), (o, h, lo, c, v[:-1]), (o, h, np.vstack([lo, lo]), c, v), (o, h, lo, c, None),
                (1.0, 2.0, 0.5, 1.0, 1.0)]
    for i in range(5):
        for x in (NAN, math.inf, -math.inf):
            row = [y.copy() for y in (o, h, lo, c, v)]
            row[i][40] = x
            bad_rows.append(tuple(row))
    for args in bad_rows:
        with pytest.raises(ValueError):
            A.rmi(*args)
        with pytest.raises(ValueError):
            B.rmi(*args)
    with pytest.raises(ValueError):
        A.rmi(o, h, lo, c)
    with pytest.raises(ValueError):
        B.rmi(o, h, lo, c)
    bad = [(k, x) for k in ("length", "momentum") for x in (0, -1, 2.5, True, np.bool_(True), "14", None, math.inf,
                                                            NAN)] + \
          [(k, x) for k in ("pmom", "nmom") for x in (True, np.bool_(False), "66", None, math.inf, -math.inf, NAN)]
    for name, x in bad:
        with pytest.raises(ValueError):
            A.rmi(o, h, lo, c, v, **{name: x})
        with pytest.raises(ValueError):
            B.rmi(o, h, lo, c, v, **{name: x})
    for k, (name, values) in READING_MAP.items():
        if values is None:
            continue
        first = next(iter(values))
        wrong = (1, 0, "True", None) if k == "buy_prev_strict" else (first.upper(), "", None, 7, first + " ")
        for x in wrong:
            with pytest.raises(ValueError):
                A.rmi(o, h, lo, c, v, **{k: x})
            with pytest.raises(ValueError):
                B.rmi(o, h, lo, c, v, **{name: x})
    for f in (A.rmi, B.rmi):
        with pytest.raises(TypeError):
            f(o, h, lo, c, v, 14)
        with pytest.raises(TypeError):
            f(o, h, lo, c, v, filleshow=True)
    for x in (np.int64(14), np.int32(14), np.uint8(14), np.float32(14.0), np.float64(14.0), 14.0):   # both take
        assert_identical(A.rmi(o, h, lo, c, v, length=x), B.rmi(o, h, lo, c, v, length=x), x)
    # outside the contract: one port takes the input, the other refuses it
    assert_identical(A.rmi(o, h, lo, c, v, length=Fraction(14)), A.rmi(o, h, lo, c, v), "Fraction")
    with pytest.raises(ValueError):
        B.rmi(o, h, lo, c, v, length=Fraction(14))
    for kw in (dict(pmom=66.5), dict(nmom=29.5)):
        B.rmi(o, h, lo, c, v, **kw)
        with pytest.raises(ValueError):
            A.rmi(o, h, lo, c, v, **kw)
    neg = v.copy()
    neg[7] = -1.0
    B.rmi(o, h, lo, c, neg)
    with pytest.raises(ValueError):
        A.rmi(o, h, lo, c, neg)
    assert all(outside_contract((o, h, lo, c, x), kw) for x, kw in ((v, dict(pmom=66.5)), (neg, {}),
                                                                    (v, dict(length=Fraction(14)))))
    assert not outside_contract((o, h, lo, c, v), dict(pmom=66.0, length=14))
    # inputs left alone, outputs fresh
    assert all(np.array_equal(x, y) for x, y in zip((o, h, lo, c, v), keep))
    ra, rb = A.rmi(o, h, lo, c, v), B.rmi(o, h, lo, c, v)
    for r in (ra, rb):
        r["BUY"][:] = True
        r["rsi"][:] = 0.0
    assert all(np.array_equal(x, y) for x, y in zip((o, h, lo, c, v), keep))
    assert_identical(A.rmi(o, h, lo, c, v), B.rmi(o, h, lo, c, v), "fresh outputs")
    assert_identical(A.rmi(*[list(x) for x in (o, h, lo, c, v)]), B.rmi(*[list(x) for x in (o, h, lo, c, v)]), "lists")
