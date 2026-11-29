"""
AlphaTrend (KivancOzbilgic, Pine v5; study 4, ``backtest_results/tradeiq_supertrend/PREREG.md`` section 6.8): the
reconciliation of its two independent ports. The notes for readers are
``backtest_results/tradeiq_supertrend/porting/at.md``.

* Port A, ``backtesting/research/tradeiq3_ind_at.py``: the production port (numpy, study 1's helpers and one numba
  loop); its own tests are ``test_tradeiq3_ind_at_a.py``.
* Port B, ``tests/tradeiq3_oracle_at.py``: the oracle, a bar-by-bar transcription in plain Python with one object per
  Pine call site; its own tests are ``test_tradeiq3_ind_at_b.py``.

"Identical" means: the 31 keys of the contract in the same order, the same dtypes and shapes; floats compared by their
64 bits (so +0.0 and -0.0 differ, and a NaN must sit on the same bar with the same bits); int64, int8 and bool exactly.
No tolerance anywhere. The two ports name the readings differently (``READING_NAMES`` maps port A's keywords onto port
B's, ``BARS_SINCE`` port A's two counter keywords onto port B's one). Port A has two readings port B lacks
(``mfi_bar0="na"``, and ``barssince_base=1`` together with ``barssince_none="zero"``), port B one (``rsi_guard``) and an
array ``src``; those are each port's own.

0. The contract: the keys, the dtypes, the script's inputs and their defaults (L6-L11), the readings and their
   defaults, and the refusals, alike in both ports.
1. The mismatches the reconciliation found, each by hand with the rule both ports follow now (seven; section 5 of the
   notes): the scope of ``sma_order`` (L8 only) and the strict ``ta.cross`` (a tie on the previous bar only), where
   port B was wrong; the na division (both divisions of ``ta.mfi``) and the bar-0 reading of the MFI (bar 0 only),
   where port A was wrong; ``math.max`` of two zeros in ``ta.tr`` (order-free +0.0) and the running sum after an
   overflow, where port B was wrong; two refusals of port B. None changes a value of the script's own readings on
   real bars: each needs an alternative reading, prices of exactly 0 or beyond 1e307, or a bad input.
2. Synthetic bars: the hand paths of both ports' own tests (the zero line, the ratchet, an MFI of exactly 50, a
   whipsaw of raw signals one and two bars apart, ``scenario_w``) under every reading and both switches; random bars
   (walks, trends, flat runs with zero ranges, gaps, price grids that make ties) with random inputs and readings; every
   pair of readings; series cut to 0-30 bars; volumes with zeros, runs of zeros, constant and integer volumes, and NaN
   volume with the RSI switch; exact ties of the close, the low and the high with the line; prices crossing zero
   (zeros of both signs); magnitudes from 1e-310 to 8e307.
3. Real bars: the reconciliation of record (PREREG 3.3, 5.6; skipped when the tick store is absent). XAUUSDm and
   BTCUSDm 1H / 4H / 1D through study 4's shim, ``tradeiq3_market.load3(symbol, end="2026-11-13")`` (the end is
   exclusive and is load3's own default before both freezes, written out) and ``Context3(mk).bars(tf)``: from each
   data start (gold 2016-01-03, BTC 2018-01-01) to 2026-11-13 00:00 UTC, and nothing after it. Gold with its tick
   volume; BTC with the Binance volume of the klines load3 sets (``Context3.volume``, PREREG 2.3) and with its tick
   volume (``Context3.volume(tf, source="tick")``, row AT-TICK); both with the RSI switch (row AT-R). AT has no
   claim-market rows (PREREG 6.11 names ST and the six), so no claim market is loaded. Asserted:
   - the bars are load3's: from the data start, complete, nothing at or after the cut, BTC's klines set by load3;
   - every key identical with the defaults, and with each shared reading;
   - the event counts on ``dv`` (PREREG 3.1: 2021-01-01 -> 2026-11-13; the harness's decision bars, which close after
     the start and fill before the end) equal to the values recorded, for both ports. Counts only: no rule is run and
     no profit or loss is computed;
   - the readings that change nothing on ``dv``, change nothing there;
   - the third opinion, the RMI port's ``ta.mfi`` (``tradeiq3_ind_rmi.mfi``), equals both ports' sums and MFI;
   - two later starts (the data start, the market's first M1 bar, + 7 and + 182 days: PREREG 3.5 Part 2) give the same
     values of every key but the RSI on ``dv``, and their line and discrete keys merge before ``dv``;
   - removing later bars changes no earlier value (PREREG 5.6's truncation check), both ports: cuts at 2021-01-01 and
     at PREREG 7.5's 2024-01-01 and 2026-11-01.
   Every real-bar check reports pass or fail only (``check``, ``real_bar_test``): a failure names the series, the
   reading, the check and the keys that differ, and shows no value, bar, date or count from outside ``dv`` (PREREG
   3.4; 11, item 9). Every constant recorded below comes from ``dv``.

Outside the contract: bars whose hlc3, ranges or sums exceed the double range (about 1e308). There an na appears inside
a series and the ports part ways (``test_beyond_the_double_range_the_ports_part``): port A refuses (study 1's helpers
raise on an na after a series' first value), port B follows Pine's na rules bar by bar.

Line numbers L are those of the plain-text copy of the owner's script (``textutil -convert txt -stdout "AlphaTrend
Indicator.rtf"``, L1-L56; third-party code, cited, never copied).

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_at.py
"""

from __future__ import annotations

import functools
import inspect
import itertools
import math
import os
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq3_ind_at as A
from backtesting.research import tradeiq3_market as T3
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_at as B  # noqa: E402
import test_tradeiq3_ind_at_a as TA  # noqa: E402   (port A's hand paths)
import test_tradeiq3_ind_at_b as TB  # noqa: E402   (port B's hand paths)

NAN = math.nan
DTYPES = {**{k: np.float64 for k in A.FLOAT_KEYS}, **{k: np.int64 for k in A.INT_KEYS}, "color": np.int8,
          **{k: np.bool_ for k in A.BOOL_KEYS}}
INPUTS = {"coeff": 1.0, "ap": 14, "src": "close", "showsignalsk": True, "novolumedata": False}     # L6-L11
READING_NAMES = {                  # port A's keyword -> (port B's keyword, {port A's value: port B's value})
    "atr_ma": ("atr_avg", {"sma": "sma", "rma": "rma"}),                                # trap 1
    "tr0": ("tr0", {"na": "na", "hl": "hl"}),                                           # trap 2
    "sma_order": ("sma_order", {"pine": "pine", "running": "running"}),                 # trap 3
    "switch_strict": ("switch_op", {False: ">=", True: ">"}),                           # trap 4
    "mfi_change": ("mfi_change", {"hlc3": "hlc3", "close": "close"}),                   # trap 5
    "mfi_bar0": ("mfi_bar0", {"both": "both", "neither": "neither"}),                   # trap 6 (A also "na")
    "tp_order": ("hlc3_order", {"ltr": "left", "rtl": "right"}),                        # trap 7
    "sum_order": ("sum_order", {"pine": "pine", "running": "running"}),                 # trap 8
    "mfi_div0": ("div0", {"ieee": "ieee", "na": "na"}),                                 # trap 9
    "nz_prev": ("at_seed", {"zero": "zero", "level": "first"}),                         # trap 10
    "cross_prev_strict": ("cross_prev", {False: "inclusive", True: "strict"}),          # trap 12
    "label_filter": ("label_filter", {"script": "script", "alternate": "last_other"}),  # trap 15
    "confirmed": ("confirmed", {"script": "script", "label_lag": "label_shift"}),       # trap 16
}
BARS_SINCE = {(0, "na"): "pine", (1, "na"): "from_one", (0, "zero"): "zero_before"}   # trap 14: (base, none) -> B
ALTERNATIVES = {"atr_ma": "rma", "tr0": "hl", "sma_order": "running", "switch_strict": True, "mfi_change": "close",
                "mfi_bar0": "neither", "tp_order": "rtl", "sum_order": "running", "mfi_div0": "na", "nz_prev": "level",
                "cross_prev_strict": True, "barssince_base": 1, "barssince_none": "zero", "label_filter": "alternate",
                "confirmed": "label_lag"}
A_ONLY = (("mfi_bar0", "na"), ("barssince_base", 1, "barssince_none", "zero"))
B_ONLY = ("rsi_guard",)


def b_kw(kw: dict) -> dict:
    """Port A's keywords as port B's (the script's inputs have the same names in both). Port A's two counter keywords
    become port B's ``bars_since``; port A's own readings (``A_ONLY``) have no port B name (KeyError)."""
    out = {}
    for k, v in kw.items():
        if k in READING_NAMES:
            name, values = READING_NAMES[k]
            out[name] = values[v]
        elif k not in ("barssince_base", "barssince_none"):
            out[k] = v
    pair = (kw.get("barssince_base", 0), kw.get("barssince_none", "na"))
    if pair != (0, "na"):
        out["bars_since"] = BARS_SINCE[pair]
    return out


def both(o, h, l, c, v=None, **kw):
    return A.at(o, h, l, c, v, **kw), B.at(o, h, l, c, v, **b_kw(kw))


def differences(x, y) -> list:
    """The keys on which two outputs of the contract differ (empty: identical, see the module docstring)."""
    if tuple(x) != A.KEYS or tuple(y) != A.KEYS:
        return ["keys"]
    bad = []
    for k in A.KEYS:
        a, b = x[k], y[k]
        if not (isinstance(a, np.ndarray) and isinstance(b, np.ndarray)) or a.dtype != DTYPES[k] or \
                b.dtype != DTYPES[k] or a.shape != b.shape:
            bad.append(k)
        elif a.dtype.kind == "f":
            if not (np.array_equal(np.isnan(a), np.isnan(b)) and np.array_equal(a.view(np.uint64), b.view(np.uint64))):
                bad.append(k)
        elif not np.array_equal(a, b):
            bad.append(k)
    return bad


def first_differences(x, y, k, n=3):
    a, b = np.asarray(x[k]), np.asarray(y[k])
    if a.shape != b.shape or a.dtype != b.dtype:
        return [("dtype / shape", a.dtype, a.shape, b.dtype, b.shape)]
    if a.dtype.kind == "f":
        i = np.flatnonzero(a.view(np.uint64) != b.view(np.uint64))
        return [(int(j), float(a[j]).hex(), float(b[j]).hex()) for j in i[:n]]
    i = np.flatnonzero(a != b)
    return [(int(j), a[j].item(), b[j].item()) for j in i[:n]]


def report(x, y):
    return {k: first_differences(x, y, k) for k in differences(x, y) if k != "keys"}


def assert_identical(x, y, *where):
    bad = differences(x, y)
    assert not bad, (*where, bad, report(x, y))


def bits(a, b) -> bool:
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    return a.shape == b.shape and bool(np.array_equal(a.view(np.uint64), b.view(np.uint64)))


def sign(x):
    return [math.copysign(1.0, float(v)) for v in np.ravel(x)]


# ───────────────────────────── synthetic bars ─────────────────────────────

def walk(rng, n, kind, grid=None, p0=1500.0, vol=2.0):
    """Random bars: a plain walk, alternating trends, flat runs (most bars unchanged and no wicks: zero ranges, an
    unchanged hlc3, MFI windows without flow), or gaps (the open away from the previous close and jumps of the close,
    which reverse the line within a bar); optionally rounded to a price grid (ties)."""
    step = rng.normal(0.0, vol, n)
    if kind == "trend":
        step = step + 0.8 * vol * np.sign(np.sin(np.arange(n) / rng.uniform(5.0, 60.0)))
    elif kind == "flat":
        step = step * (rng.random(n) < 0.2)
    elif kind == "gaps":
        g = rng.random(n) < 0.03
        step[g] += rng.normal(0.0, 15.0 * vol, int(g.sum()))
    c = p0 + np.cumsum(step)
    o = np.r_[c[:1], c[:-1]]
    if kind == "gaps":
        o = o + np.where(rng.random(n) < 0.03, rng.normal(0.0, 5.0 * vol, n), 0.0)
    wick = 0.0 if kind == "flat" else 1.0
    h = np.maximum(o, c) + wick * np.abs(rng.normal(0.0, vol / 2, n))
    lo = np.minimum(o, c) - wick * np.abs(rng.normal(0.0, vol / 2, n))
    if grid:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
        h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    return [o, h, lo, c]


def tie_bars(n, seed):
    """Bars on a 0.5 grid, 0 to 2 wide, closing at the low, the high or the middle. With ``coeff=0`` the levels are the
    low and the high themselves, so the close, the low and the high sit exactly on the line on many bars (a third of
    them): the ties of the crosses (L23-L24, L45-L51)."""
    rng = np.random.default_rng(seed)
    c, h, lo = np.empty(n), np.empty(n), np.empty(n)
    p = 100.0
    for t in range(n):
        lo[t] = p + 0.5 * float(rng.integers(-2, 2))
        h[t] = lo[t] + float(rng.choice([0.0, 0.5, 1.0, 2.0]))
        c[t] = math.floor(float(rng.choice([lo[t], h[t], (lo[t] + h[t]) / 2])) * 2) / 2
        p = c[t]
    o = np.r_[c[:1], c[:-1]]
    return [o, np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c)), c]


def zero_crossing(n, seed):
    """A walk around 0 on a 0.5 grid with exact zeros of both signs, its negation, and the same with a bar of high -0.0
    and low +0.0 (``ta.tr``'s ``max(-0.0, +0.0)``). Prices of a chart are positive: these bars are beyond the study's,
    for the signed zeros only."""
    rng = np.random.default_rng(seed)
    c = np.round(np.cumsum(rng.normal(0.0, 0.6, n)) / 0.5) * 0.5
    o = np.r_[c[:1], c[:-1]]
    h = np.maximum(o, c) + 0.5 * (rng.random(n) < 0.5)
    lo = np.minimum(o, c) - 0.5 * (rng.random(n) < 0.5)
    z = [o.copy(), h.copy(), lo.copy(), c.copy()]
    flat = rng.random(n) < 0.15
    z[1][flat], z[2][flat], z[3][flat] = -0.0, 0.0, 0.0
    return [[o, h, lo, c], [-o, -lo, -h, -c], z]


def volume(rng, n, kind):
    """Volumes: "uniform"; "zeros" (a fifth of the bars 0: hours without a Binance kline); "runs" (runs of 5-40 bars
    of 0, MFI windows without flow); "ints" (tick counts 0-29); "const" (BTC's tick heartbeat)."""
    if kind == "uniform":
        return rng.uniform(1.0, 100.0, n)
    if kind == "zeros":
        v = rng.uniform(0.0, 50.0, n)
        v[rng.random(n) < 0.2] = 0.0
        return v
    if kind == "runs":
        v = rng.uniform(0.0, 50.0, n)
        for _ in range(max(1, n // 200)):
            s = int(rng.integers(0, max(1, n)))
            v[s:s + int(rng.integers(5, 41))] = 0.0
        return v
    if kind == "ints":
        return rng.integers(0, 30, n).astype(np.float64)
    return np.full(n, 60.0)


def random_case(rng):
    """Random bars, volumes and inputs (L6-L11: any length, any multiplier on its 0.1 step and others, 0 and negative
    included: the inputs have no bounds; any source; both switches) and random readings."""
    n = int(rng.choice([0, 1, 2, 3, 5, 13, 14, 15, 16, 17, 18, 20, 30, 60, 200, 600, 1200]))
    kind = str(rng.choice(["walk", "trend", "flat", "gaps", "tie"]))
    if kind == "tie":
        b = tie_bars(n, int(rng.integers(1 << 30)))
    else:
        b = walk(rng, n, kind, float(rng.choice([0.0, 0.01, 0.25, 0.5, 1.0])),
                 float(rng.choice([1500.0, 30000.0, 100.0])), float(rng.choice([0.5, 2.0, 100.0])))
    v = volume(rng, n, str(rng.choice(["uniform", "zeros", "runs", "ints", "const"])))
    kw = dict(ap=int(rng.choice([1, 2, 3, 4, 5, 7, 14, 20, 30])),
              coeff=float(rng.choice([0.0, 0.1, 0.5, 1.0, 1.5, 2.5, -1.0])),
              src=str(rng.choice(A.SOURCES)), showsignalsk=bool(rng.random() < 0.8),
              novolumedata=bool(rng.random() < 0.3))
    for k, alt in ALTERNATIVES.items():
        if rng.random() < 0.2:
            kw[k] = alt
    if kw.get("barssince_base") == 1 and kw.get("barssince_none") == "zero":     # port A's own combination
        del kw["barssince_none"]
    return b, v, kw


def hand_paths():
    """name -> (bars, volume, the script's inputs): port A's four hand paths (ap 4, volumes 8**t that steer the mode
    bar by bar) and port B's ``scenario_w`` (156 bars, every value derived in its docstring)."""
    out = {}
    for name, (fn, kw) in TA.HAND.items():
        b, v = fn()
        out["A:" + name] = (list(b), np.asarray(v, np.float64), dict(kw))
    o, h, l, c, v = TB.scenario_w()
    out["B:scenario_w"] = ([o, h, l, c], v, {})
    return out


HAND = hand_paths()


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_the_contract_is_the_same_in_both_ports():
    assert A.KEYS == B.KEYS and len(A.KEYS) == 31
    assert A.FLOAT_KEYS == B.FLOAT_KEYS and A.INT_KEYS == B.INT64_KEYS and B.INT8_KEYS == ("color",)
    assert set(A.BOOL_KEYS) == set(B.BOOL_KEYS) and A.NA_INT == B.NA_INT == -1
    assert {k: DTYPES[k] for k in A.KEYS} == {k: B.DTYPES[k] for k in A.KEYS}
    pa, pb = inspect.signature(A.at).parameters, inspect.signature(B.at).parameters
    assert list(pa)[:5] == list(pb)[:5] == ["o", "h", "l", "c", "v"]
    assert pa["v"].default is None and pb["v"].default is None
    for k, want in INPUTS.items():                                     # the script's inputs and their defaults
        assert pa[k].default == pb[k].default == want, k
    assert A.DEFAULTS == B.DEFAULTS == INPUTS and A.SOURCES == B.SOURCES
    # the readings: port A's are port B's under other names, each defaulting to the script
    assert set(A.READINGS) == set(READING_NAMES) | {"barssince_base", "barssince_none"} == set(ALTERNATIVES)
    assert set(B.READINGS) == {name for name, _ in READING_NAMES.values()} | {"bars_since"} | set(B_ONLY)
    for k, (name, values) in READING_NAMES.items():
        assert pa[k].default == A.READINGS[k] and values[A.READINGS[k]] == B.READINGS[name][0], k
        choices = (False, True) if isinstance(A.READINGS[k], bool) else A.CHOICES[k]
        assert set(values) == set(choices) - ({"na"} if k == "mfi_bar0" else set()), k
        assert set(values.values()) == set(B.READINGS[name]) and ALTERNATIVES[k] != A.READINGS[k], k
    assert set(BARS_SINCE.values()) == set(B.READINGS["bars_since"]) and B.READINGS["bars_since"][0] == "pine"
    assert (A.READINGS["barssince_base"], A.READINGS["barssince_none"]) == (0, "na")
    o, h, lo, c = walk(np.random.default_rng(1), 300, "walk")
    v = volume(np.random.default_rng(1), 300, "uniform")
    for r in both(o, h, lo, c, v):
        assert tuple(r) == A.KEYS and all(r[k].dtype == DTYPES[k] and r[k].shape == (300,) for k in A.KEYS)
    ra, rb = both(o, h, lo, c, v)
    assert_identical(ra, rb)
    # every default passed explicitly changes nothing, in either port
    assert not differences(A.at(o, h, lo, c, v, **A.READINGS), ra)
    assert not differences(B.at(o, h, lo, c, v, **{k: vals[0] for k, vals in B.READINGS.items()}), rb)
    # each port's own readings run in that port and are refused (or unknown) in the other
    for own in A_ONLY:
        kw = dict(zip(own[::2], own[1::2]))
        assert differences(A.at(o, h, lo, c, v, **kw), ra) is not None
        with pytest.raises((KeyError, ValueError)):
            B.at(o, h, lo, c, v, **b_kw(kw))
    for k in B_ONLY:
        B.at(o, h, lo, c, novolumedata=True, **{k: B.READINGS[k][1]})
        with pytest.raises(TypeError):
            A.at(o, h, lo, c, novolumedata=True, **{k: B.READINGS[k][1]})


def test_the_two_ports_refuse_alike():
    """Bad bars and bad inputs raise ValueError in both ports; an unknown keyword raises TypeError."""
    rng = np.random.default_rng(2)
    o, h, lo, c = walk(rng, 100, "walk")
    v = volume(rng, 100, "uniform")
    bad_c = c.copy()
    bad_c[40] = NAN
    inf_h = h.copy()
    inf_h[7] = math.inf
    nan_o = o.copy()
    nan_o[3] = NAN
    cases = [((o, h, lo, c[:-1], v), {}), ((o, h, lo, bad_c, v), {}), ((o, inf_h, lo, c, v), {}),
             ((nan_o, h, lo, c, v), {}), ((o, h, np.vstack([lo, lo]), c, v), {}), ((o, h, lo, c, v[:-1]), {}),
             ((o, h, lo, c, None), {}), ((o, h, lo, c, np.r_[v[:-1], NAN]), {}),
             ((o, h, lo, c, np.r_[v[:-1], math.inf]), {}), ((o, h, lo, c, np.r_[v[:-1], -1.0]), {}),
             ((o, h, lo, c, v[:-1]), dict(novolumedata=True))]
    for args, kw in cases:
        with pytest.raises(ValueError):
            A.at(*args, **kw)
        with pytest.raises(ValueError):
            B.at(*args, **kw)
    for k, bad in (("ap", 0), ("ap", 1.5), ("ap", True), ("ap", math.inf), ("ap", "14"), ("coeff", NAN),
                   ("coeff", math.inf), ("coeff", "1"), ("coeff", True), ("src", "HL2"), ("src", None),
                   ("showsignalsk", 1), ("novolumedata", "no")):
        for f in (A.at, B.at):
            with pytest.raises(ValueError):
                f(o, h, lo, c, v, **{k: bad})
    # the readings: each port refuses a value of no reading, and the other port's names of the values
    for k, (name, values) in READING_NAMES.items():
        for x in ("x", None, 2.5):
            with pytest.raises(ValueError):
                A.at(o, h, lo, c, v, **{k: x})
            with pytest.raises(ValueError):
                B.at(o, h, lo, c, v, **{name: x})
        for a_val, b_val in values.items():
            if b_val not in values:                                # a port B name that is not also port A's
                with pytest.raises(ValueError):
                    A.at(o, h, lo, c, v, **{k: b_val})
            if a_val not in values.values():
                with pytest.raises(ValueError):
                    B.at(o, h, lo, c, v, **{name: a_val})
    for bad in (2, -1, True, "1", None):
        with pytest.raises(ValueError):
            A.at(o, h, lo, c, v, barssince_base=bad)
    for bad in ("pine", "from_one", None):
        with pytest.raises(ValueError):
            A.at(o, h, lo, c, v, barssince_none=bad)
    for bad in ("na", 0, None):
        with pytest.raises(ValueError):
            B.at(o, h, lo, c, v, bars_since=bad)
    with pytest.raises(ValueError):
        B.at(o, h, lo, c, v, mfi_bar0="na")                     # port A's own value
    for k in ("atr_avg", "showsignals", "precision"):            # another port's name, or no input of the script
        with pytest.raises(TypeError):
            A.at(o, h, lo, c, v, **{k: True})
    for k in ("atr_ma", "showsignals", "precision"):
        with pytest.raises(TypeError):
            B.at(o, h, lo, c, v, **{k: True})
    # with the RSI switch the volume is not read: NaN volume, no volume and another volume give the same bits
    r0 = both(o, h, lo, c, novolumedata=True)
    for vv in (np.full(100, NAN), np.zeros(100), v * 1e9):
        for x, y in zip(both(o, h, lo, c, vv, novolumedata=True), r0):
            assert_identical(x, y)
    assert_identical(*r0)


# ───────────────────────────── 1. the mismatches, by hand ─────────────────────────────

def test_mismatch_1_sma_order_is_l8s_sma_only():
    """Trap 3 (L8): ``sma_order`` is the order of L8's ``ta.sma`` of the true range over AP bars. Before the
    reconciliation port B also gave the running order to the SMA seeds inside ``ta.rsi``'s two averages (L15, the RSI
    switch) and inside the Wilder ATR of ``atr_ma="rma"``; port A, and the spec's trap 3 ("SMA order (L8)"), have L8
    only. The script calls ``ta.sma`` once, at L8; the seeds belong to the built-ins ``ta.rsi`` / ``ta.rma``, whose
    order is study 1's verified one (the spec's step 4: "the house ``rsi()``"). Port B was wrong and is fixed: on these
    bars its old reading moved the RSI's last bits on 16 bars and the Wilder ATR's on 37."""
    o, h, l, c, v = TB.walk(3000, 45)
    ra, rb = both(o, h, l, c, novolumedata=True, sma_order="running")
    assert_identical(ra, rb)
    assert bits(ra["rsi"], I.rsi(c, 14))                                           # the house RSI, unchanged
    assert not bits(ra["atr"], A.at(o, h, l, c, novolumedata=True)["atr"])        # L8's SMA does change
    old = B.Rsi(14, sma_order="running")                                           # port B's old RSI call site
    old_rsi = np.array([old(float(x)) for x in c])
    assert int(np.sum(old_rsi.view(np.uint64) != ra["rsi"].view(np.uint64))) == 16
    o, h, l, c, v = TB.walk(3000, 42)
    ra, rb = both(o, h, l, c, v, atr_ma="rma", sma_order="running")
    assert_identical(ra, rb)
    assert not differences(ra, A.at(o, h, l, c, v, atr_ma="rma"))                 # nothing to order with the RMA
    assert bits(ra["atr"], I.rma(A.true_range(h, l, c), 14))
    old = B.Rma(14, sma_order="running")
    old_atr = np.array([old(float(x)) for x in A.true_range(h, l, c)])
    assert int(np.sum(old_atr.view(np.uint64) != ra["atr"].view(np.uint64))) == 37


def test_mismatch_2_the_strict_cross_changes_the_previous_bar_only():
    """Trap 12 (L45, L49): ``ta.cross(a, b)`` is "``a > b`` differs from ``a[1] > b[1]``" (study 1's helper); the
    alternative ``cross_prev_strict`` is the spec's "treating a tie on the PREVIOUS bar differently": a[1] == b[1] is no
    side, so the strict cross also needs a[1] != b[1], and this bar's tie still counts as "not above". Before the
    reconciliation port B's strict ``ta.cross`` was a strict crossover or crossunder, which also refused a tie on THIS
    bar: a close that falls from above onto the line (close == line, close[1] > line[1]) was a cross for port A and none
    for port B. Port B was wrong (its strict cross changed the tie rule of both bars; the reading changes the previous
    bar's) and is fixed. The crossover and crossunder of L23-L24 and L46-L47 always agreed (their current bar is strict
    in both readings)."""
    # by hand, on port B's signal stage: a line of 100 from bar 14 and closes onto, off and through it
    line = np.r_[np.full(14, NAN), np.full(10, 100.0)]
    close = np.r_[np.full(14, 99.0), [99.0, 100.0, 101.0, 100.0, 99.0, 99.0, 101.0, 101.0, 100.0, 100.0]]
    d = TB.drive(line, close, cross_prev="strict")
    assert np.flatnonzero(d["price_cross"]).tolist() == [17, 20, 22]       # 101 -> 100 and 99 -> 101; not 100 -> 101
    assert np.flatnonzero(TB.drive(line, close)["price_cross"]).tolist() == [16, 17, 20, 22]
    assert np.flatnonzero(A._cross(close, line, True)).tolist() == [17, 20, 22]
    assert np.flatnonzero(A._cross(close, line, False)).tolist() == [16, 17, 20, 22]
    old = lambda a, b, a1, b1: (a > b and a1 < b1) or (a < b and a1 > b1)          # noqa: E731  port B's old rule
    assert [t for t in range(15, 24) if old(close[t], line[t], close[t - 1], line[t - 1])] == [20]
    # end to end: bars with many exact ties of the close and the line (coeff 0: the levels are the low and the high)
    b = tie_bars(600, 0)
    v = np.random.default_rng(0).integers(0, 30, 600).astype(np.float64)
    ra, rb = both(*b, v, ap=4, coeff=0.0, cross_prev_strict=True)
    assert_identical(ra, rb)
    at1, c1 = np.r_[NAN, ra["at"][:-1]], np.r_[NAN, b[3][:-1]]
    onto = (b[3] == ra["at"]) & (c1 > at1)
    assert onto.sum() == 76 and ra["price_cross"][onto].all() and ra["price_cross_after"][1:][onto[:-1]].all()


def test_mismatch_3_the_na_division_covers_both_divisions_of_the_mfi():
    """Trap 9 (L15's ``ta.mfi``): ``mfi_div0="na"`` reads Pine as turning EVERY x / 0 into na. ``pine_mfi`` divides
    twice: ``upper / lower`` and ``100 / (1 + upper / lower)``. The second divides by 0 when upper = -lower, which needs
    sums of opposite signs: negative prices (here, by hand), or the rounding residues of the running sums (the
    random case below, with positive prices). Before the reconciliation port A covered the first division only, and gave
    -inf where port B (and the RMI port) give na; down mode either way. Port A was wrong and is fixed.

    By hand, ap 2, volume 1, high = low = close = hlc3: 1, 3, -3, -3. Bar 1 (a rise of 2): upper 3 + 1 (bar 0 counts in
    both sums), lower 1, MFI 80. Bar 2 (a fall): upper 3, lower -3, upper / lower = -1, 1 + (-1) = 0: 100 / 0."""
    x = np.array([1.0, 3.0, -3.0, -3.0])
    one = np.ones(4)
    for div0, mfi2 in (("ieee", -math.inf), ("na", NAN)):
        ra, rb = both(x, x, x, x, one, ap=2, mfi_div0=div0)
        assert_identical(ra, rb, div0)
        assert ra["upper"][1:].tolist() == [4.0, 3.0, 0.0] and ra["lower"][1:].tolist() == [1.0, -3.0, -3.0]
        assert ra["mfi"][1] == 80.0 and ra["mfi"][3] == 0.0 and bits(ra["mfi"][2], mfi2) and not ra["up_mode"][2]
    with np.errstate(divide="ignore"):                                              # port A's old value under "na"
        f = np.float64
        assert f(100.0) - f(100.0) / (f(1.0) + f(3.0) / f(-3.0)) == -math.inf
    # positive prices: the running sums leave residues of both signs on flat bars (ap 1)
    rng = np.random.default_rng(1310)
    hit = 0
    for case in range(30):
        b = walk(rng, 600, "flat", 1.0, 1500.0, 2.0)
        vv = volume(rng, 600, "zeros")
        kw = dict(ap=1, sum_order="running", mfi_div0="na")
        ra, rb = both(*b, vv, **kw)
        assert_identical(ra, rb, case)
        with np.errstate(divide="ignore", invalid="ignore"):
            hit += int(np.sum((1.0 + ra["upper"] / ra["lower"]) == 0.0))
    assert hit > 0


def test_mismatch_4_the_bar_0_reading_of_the_mfi_is_bar_0_only():
    """Trap 6 ("MFI on bar 0"): ``mfi_bar0`` says where bar 0's na change of hlc3 puts its flow. Port A applied it to
    every na change; with finite prices that is bar 0 alone, but an hlc3 beyond the double range (its sum overflows to
    inf) has an na change (inf - inf) on every bar. There port A put the flows of every bar in neither sum under
    "neither" (both sums 0), port B only bar 0's (Pine's rule elsewhere: both terms count, both sums inf). The trap
    is bar 0's; port A was wrong and is fixed. Outside any chart (prices of 7e307)."""
    x = np.full(6, 7e307)
    one = np.ones(6)
    with np.errstate(over="ignore", invalid="ignore"):
        ra, rb = both(x, x, x, x, one, ap=2, mfi_bar0="neither")
        assert_identical(ra, rb)
        assert np.all(np.isinf(ra["tp"])) and np.isnan(ra["mfi"][1:]).all()
        assert np.all(ra["upper"][1:] == math.inf) and np.all(ra["lower"][1:] == math.inf)
        assert_identical(*both(x, x, x, x, one, ap=2))                       # the script's reading: the same here


def test_mismatch_5_max_of_two_zeros_in_the_true_range():
    """L8's ``ta.tr`` is ``max(high - low, abs(high - close[1]), abs(low - close[1]))``. A bar with high -0.0 and low
    +0.0 gives high - low = -0.0 next to two abs terms of +0.0. Pine's ``math.max`` is "the greatest of", which does not
    depend on the order; the study reads it as IEEE 754-2019's ``maximum`` (-0.0 below +0.0), as the Supertrend
    reconciliation did (``porting/st.md`` section 5). So the true range is +0.0. Before the reconciliation port B kept
    the first of two equal operands (-0.0) and port A took numpy's ``maximum``, which gives +0.0 on this machine
    (arm64) but is not the same on every platform. Port B was wrong and is fixed; port A now adds +0.0 to the max of
    bars 1.., which turns -0.0 into +0.0 and changes no other value, so it no longer depends on numpy's platform rule.
    Only the ``tr`` key can show it (the SMA adds from 0.0, which drops the sign). Prices of exactly 0: not a
    chart's."""
    z = -0.0
    o, c = np.zeros(4), np.zeros(4)
    h, lo = np.array([1.0, z, 1.0, 1.0]), np.array([-1.0, 0.0, -1.0, -1.0])
    for tr0 in ("na", "hl"):
        ra, rb = both(o, h, lo, c, np.ones(4), ap=1, tr0=tr0)
        assert_identical(ra, rb, tr0)
        assert ra["tr"][1] == 0.0 and sign(ra["tr"][1:2]) == [1.0]
    assert sign([B.pmax(z, 0.0), B.pmax(0.0, z), max(z, 0.0)]) == [1.0, 1.0, -1.0]     # Python's max keeps the first
    # bar 0 with tr0="hl" is high - low itself (no max): -0.0 in both
    ra, rb = both(np.zeros(2), np.array([z, 1.0]), np.array([0.0, -1.0]), np.zeros(2), np.ones(2), ap=1, tr0="hl")
    assert_identical(ra, rb)
    assert sign(ra["tr"][:1]) == [-1.0]


def test_mismatch_5b_port_a_does_not_depend_on_numpys_maximum(monkeypatch):
    """Port A's true range is study 1's ``true_range`` (numpy's ``maximum``) plus +0.0: with a ``maximum`` that keeps
    the first of two equal operands (a platform where numpy's loops do), the bits are the same."""
    z = -0.0
    h, lo, c = np.array([1.0, z, z, 1.0]), np.array([-1.0, 0.0, 0.0, -1.0]), np.zeros(4)
    want = A.true_range(h, lo, c)
    first = lambda a, b: np.where((a >= b) | np.isnan(a), a, b)                          # noqa: E731
    monkeypatch.setattr(I.np, "maximum", first)
    assert sign(I.true_range(h, lo, c)[1:3]) == [-1.0, -1.0]                             # the bare helper would differ
    assert bits(A.true_range(h, lo, c), want) and sign(want[1:3]) == [1.0, 1.0]


def test_mismatch_6_a_running_sum_that_overflowed_stays_na():
    """The running order of readings 3 and 8 is defined alike in both ports: the first full window added oldest first,
    then ``(s + x[t]) - x[t-n]`` on every later bar. A flow that overflows to inf makes the next step inf - inf = na,
    and the rule keeps it na. Before the reconciliation port B restarted the sum from a fresh window (it marked "no
    sum yet" with na); port A keeps the rule. Port B was wrong (its own docstring states the rule) and is fixed.
    Outside any chart: a flow above 1e308."""
    n = 12
    x = np.full(n, 1e300)
    x[::2] = 1.1e300                                               # hlc3 rises and falls: flows on both sides
    vv = np.ones(n)
    vv[0] = 1e10                                                   # bar 0's flow overflows (in both sums)
    with np.errstate(over="ignore", invalid="ignore"):
        ra, rb = both(x, x, x, x, vv, ap=2, sum_order="running")
        assert_identical(ra, rb)
        assert ra["upper"][1] == math.inf and np.isnan(ra["upper"][2:]).all() and np.isnan(ra["lower"][2:]).all()
        assert not np.isnan(A.at(x, x, x, x, vv, ap=2)["upper"][2:]).any()           # the script's order recovers
    s = B.Sum(2, "running")                                                         # the call site alone
    with np.errstate(over="ignore", invalid="ignore"):
        got = [s(float(f)) for f in (math.inf, 1.0, 2.0, 3.0)]
    assert math.isnan(got[0]) and got[1] == math.inf and all(math.isnan(g) for g in got[2:])


def test_mismatch_7_port_b_refuses_as_port_a():
    """Two refusals of port B differed: a volume of another length with the RSI switch (port A refuses it, as the
    Supertrend ports do, though it is not read; port B ignored it), and ``ap=inf`` (port B raised OverflowError from
    ``math.floor``). Port B now raises ValueError for both, as port A."""
    o, h, lo, c = walk(np.random.default_rng(3), 50, "walk")
    for f in (A.at, B.at):
        with pytest.raises(ValueError):
            f(o, h, lo, c, np.ones(49), novolumedata=True)
        with pytest.raises(ValueError):
            f(o, h, lo, c, np.ones(50), ap=math.inf)


# ───────────────────────────── 2. synthetic bars ─────────────────────────────

@pytest.mark.parametrize("name", sorted(HAND))
def test_hand_paths_under_every_reading_bit_for_bit(name):
    b, v, base = HAND[name]
    for nov in (False, True):
        kw0 = dict(base, novolumedata=nov)
        assert_identical(*both(*b, v, **kw0), name, nov)
        for k, alt in ALTERNATIVES.items():
            assert_identical(*both(*b, v, **{**kw0, k: alt}), name, nov, k)


def test_every_reading_is_exercised_by_a_hand_path_or_a_walk():
    """The reconciliation can catch a port that misreads a reading only on bars where the reading changes something.
    Each shared reading changes at least one key of port A on the hand paths or on two walks (most change an event),
    so a port that misread it would differ there from the other."""
    rng = np.random.default_rng(4)
    extra = {"walk": (walk(rng, 1500, "walk"), volume(rng, 1500, "zeros"), {}),
             "tie": (tie_bars(600, 1), volume(rng, 600, "ints"), dict(ap=4, coeff=0.0)),
             "up": (list(TB.from_close(1000.0 + np.arange(40.0))[:4]), np.ones(40), {})}
    moved, events_moved = {k: set() for k in ALTERNATIVES}, {k: set() for k in ALTERNATIVES}
    for name, (b, v, base) in {**HAND, **extra}.items():
        for nov in (False, True):
            r = A.at(*b, v, **base, novolumedata=nov)
            for k, alt in ALTERNATIVES.items():
                bad = differences(r, A.at(*b, v, **base, novolumedata=nov, **{k: alt}))
                if bad:
                    moved[k].add(name)
                if {"raw_buy", "raw_sell", "BUY", "SELL", "confirmed_buy", "confirmed_sell", "price_cross"} & set(bad):
                    events_moved[k].add(name)
    assert all(moved.values()), {k: v for k, v in moved.items() if not v}
    for k in ("atr_ma", "tr0", "mfi_change", "mfi_div0", "nz_prev", "cross_prev_strict", "barssince_none",
              "label_filter", "confirmed"):
        assert events_moved[k], (k, events_moved)
    assert "A:fifty" in moved["switch_strict"] and "up" in moved["mfi_div0"]
    assert "A:whipsaw" in events_moved["label_filter"] and "B:scenario_w" in events_moved["confirmed"]


@pytest.mark.parametrize("seed", range(10))
def test_random_bars_inputs_and_readings_bit_for_bit(seed):
    rng = np.random.default_rng(20261129 + seed)
    events = 0
    for case in range(100):
        b, v, kw = random_case(rng)
        ra, rb = both(*b, v, **kw)
        assert_identical(ra, rb, seed, case, kw)
        events += int(ra["BUY"].sum() + ra["SELL"].sum() + ra["raw_buy"].sum())
    assert events > 300


def test_every_pair_of_readings_bit_for_bit():
    """Each shared reading alone and every pair of them (port B's counter reading as one keyword of three values), on a
    walk with zero volumes, a gapped walk on a 0.5 grid with runs of zero volume, tie bars and ``scenario_w``; a third
    of the runs with the RSI switch."""
    rng = np.random.default_rng(5)
    series = [(walk(rng, 400, "walk"), volume(rng, 400, "zeros"), {}),
              (walk(rng, 400, "gaps", 0.5), volume(rng, 400, "runs"), dict(ap=4, coeff=0.5)),
              (tie_bars(300, 2), volume(rng, 300, "ints"), dict(ap=4, coeff=0.0)),
              (HAND["B:scenario_w"][0], HAND["B:scenario_w"][1], {})]
    single = [{k: alt} for k, alt in ALTERNATIVES.items()]
    runs = 0
    for x, y in itertools.combinations(single, 2):
        kw = {**x, **y}
        if kw.get("barssince_base") == 1 and kw.get("barssince_none") == "zero":
            continue                                                       # port A's own combination
        for i, (b, v, base) in enumerate(series):
            assert_identical(*both(*b, v, **base, **kw, novolumedata=(runs % 3 == 0)), i, kw)
            runs += 1
    assert runs == 4 * (len(single) * (len(single) - 1) // 2 - 1)


@pytest.mark.parametrize("kw", [{}, dict(novolumedata=True), dict(ap=1), dict(ap=2, coeff=0.0), dict(tr0="hl", ap=3),
                                dict(nz_prev="level", atr_ma="rma", ap=4), dict(mfi_bar0="neither", ap=4),
                                dict(cross_prev_strict=True, label_filter="alternate", confirmed="label_lag", ap=4),
                                dict(barssince_none="zero", ap=4, novolumedata=True)],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_short_series_bit_for_bit(kw):
    """Every series of 0-30 bars (the warm-up: the MFI's first value on bar 13, the ATR's and the line's on 14, the raw
    signals from 17; with ap 1-4 every first value of the contract falls inside)."""
    rng = np.random.default_rng(6)
    for b, v in ((walk(rng, 31, "walk"), volume(rng, 31, "uniform")),
                 (walk(rng, 31, "gaps", 0.5), volume(rng, 31, "runs")),
                 (tie_bars(31, 3), volume(rng, 31, "ints")), (HAND["A:whipsaw"][0], HAND["A:whipsaw"][1])):
        for n in range(min(31, len(b[3])) + 1):
            assert_identical(*both(*(x[:n] for x in b), v[:n], **kw), n, kw)


def test_volumes_bit_for_bit():
    """The MFI's volume (L15): zero volume on a fifth of the bars, runs of zero volume long enough to empty an MFI
    window (both sums 0: na, down mode), integer tick counts, a constant heartbeat; and the RSI switch, which reads no
    volume. A window without volume exists on these bars, and the line sits at 0 while it lasts from the start."""
    rng = np.random.default_rng(7)
    empty = 0
    for case in range(40):
        b = walk(rng, 800, str(rng.choice(["walk", "trend", "flat", "gaps"])), float(rng.choice([0.0, 0.25])))
        for kind in ("zeros", "runs", "ints", "const"):
            v = volume(rng, 800, kind)
            if kind == "runs" and case % 4 == 0:
                v[:40] = 0.0                                               # no volume at the start: the zero line
            ra, rb = both(*b, v, ap=int(rng.choice([4, 14])))
            assert_identical(ra, rb, case, kind)
            empty += int(np.sum((ra["upper"] == 0.0) & (ra["lower"] == 0.0)))
            if kind == "runs" and case % 4 == 0:
                assert np.isnan(ra["mfi"][13:40]).all() and np.all(ra["at"][14:40] == 0.0)
    assert empty > 500


def test_exact_ties_of_the_price_and_the_line_bit_for_bit():
    """Tie bars with ``coeff=0``: the close, the low and the high sit on the line on many bars, and the line is flat for
    most of them, so every cross of L23-L24 and L45-L51 meets a tie, and both cross readings change events."""
    rng = np.random.default_rng(8)
    ties = 0
    for seed in range(12):
        b = tie_bars(600, 100 + seed)
        v = volume(rng, 600, "ints")
        for kw in (dict(ap=4, coeff=0.0), dict(ap=4, coeff=0.0, cross_prev_strict=True), dict(ap=2, coeff=0.5),
                   dict(ap=4, coeff=0.0, novolumedata=True, src="hl2"),
                   dict(ap=3, coeff=0.0, label_filter="alternate")):
            ra, rb = both(*b, v, **kw)
            assert_identical(ra, rb, seed, kw)
        r = A.at(*b, v, ap=4, coeff=0.0)
        ties += int(np.sum((b[3] == r["at"]) | (b[2] == r["at"]) | (b[1] == r["at"])))
    assert ties > 2000


@pytest.mark.parametrize("seed", range(4))
def test_prices_crossing_zero_bit_for_bit(seed):
    """Walks through 0 with zeros of both signs, their negations, and bars of high -0.0 and low +0.0 (``ta.tr``'s
    ``max(-0.0, +0.0)``, mismatch 5): the two ports agree on every bit, and some true ranges are -0.0 inputs' +0.0."""
    rng = np.random.default_rng(500 + seed)
    zeros = 0
    for case in range(40):
        for b in zero_crossing(300, 1000 * seed + case):
            v = volume(rng, 300, str(rng.choice(["uniform", "zeros", "ints"])))
            kw = dict(ap=int(rng.choice([1, 2, 4, 14])), coeff=float(rng.choice([0.0, -0.0, 0.5, 1.0, -0.5])),
                      src=str(rng.choice(A.SOURCES)), novolumedata=bool(rng.random() < 0.3))
            for k, alt in ALTERNATIVES.items():
                if rng.random() < 0.2 and not (k == "barssince_none" and kw.get("barssince_base") == 1):
                    kw[k] = alt
            ra, rb = both(*b, v, **kw)
            assert_identical(ra, rb, seed, case, kw)
            hl = b[1] - b[2]
            zeros += int(np.sum((hl[1:] == 0.0) & np.signbit(hl[1:]) & (ra["tr"][1:] == 0.0)))
    assert zeros > 50


def test_magnitudes_inside_the_double_range_bit_for_bit():
    """Prices near 1e-310 (subnormal), 1e-300, 1e150, 1e300 and 8e307, volumes up to 1e300 (flows and sums that
    overflow to inf, an MFI of inf / inf = na): the two ports agree on every bit while no na appears inside a series
    (the hlc3, the ranges and the true range stay finite)."""
    rng = np.random.default_rng(10)
    for scale in (1e-310, 1e-300, 1e150, 1e300, 8e307):
        for case in range(30):
            c = scale * (1.0 + 0.1 * np.cumsum(rng.normal(0.0, 0.05, 150)))
            o = np.r_[c[:1], c[:-1]]
            h = np.maximum(o, c) * (1.0 + 0.01 * rng.random(150))
            lo = np.minimum(o, c) * (1.0 - 0.01 * rng.random(150))
            v = rng.uniform(0.0, float(rng.choice([1.0, 1e10, 1e300])), 150)
            kw = dict(ap=int(rng.choice([1, 3, 14])), coeff=float(rng.choice([0.5, 1.0, 1e300])),
                      src=str(rng.choice(A.SOURCES)), novolumedata=bool(rng.random() < 0.3))
            for k, alt in ALTERNATIVES.items():
                if rng.random() < 0.2 and not (k == "barssince_none" and kw.get("barssince_base") == 1):
                    kw[k] = alt
            with np.errstate(over="ignore", invalid="ignore"):
                assert_identical(*both(o, h, lo, c, v, **kw), scale, case, kw)


def test_beyond_the_double_range_the_ports_part():
    """Outside the contract (no chart has prices near 1e308): when an hlc3 or a range overflows, an na appears inside a
    series. Port A then refuses, because study 1's helpers raise on an na after a series' first value ("Pine's
    handling of an na inside the series is not ported"); port B follows Pine's na rules bar by bar. Here hlc3 is inf
    on every bar (7e307 x 3), so bar 1's change is inf - inf = na and its flow is 0 x inf = na with a zero volume."""
    x = np.full(20, 7e307)
    v = np.ones(20)
    v[5] = 0.0
    with np.errstate(over="ignore", invalid="ignore"):
        with pytest.raises(ValueError):
            A.at(x, x, x, x, v)
        rb = B.at(x, x, x, x, v)
    assert np.isnan(rb["upper"][5:19]).all() and not rb["up_mode"].any() and np.all(rb["at"][14:] == 0.0)


# ───────────────────────────── 3. the real bars: the reconciliation of record (load3) ─────────────────────────────

SYMS = (T3.GOLD, T3.BTC)
TFS = ("1H", "4H", "1D")
END = "2026-11-13"                         # PREREG 3.3: nothing at or after it is loaded. load3's default end before
                                           # both freezes, written out so that these tests read the same bars after
DV = ("2021-01-01", END)                   # PREREG 3.1: the window event counts may come from
DATA_START = {T3.GOLD: "2016-01-01", T3.BTC: "2018-01-01"}    # PREREG 2.1: the store month load3 reads from
FIRST_DAY = {T3.GOLD: "2016-01-03", T3.BTC: "2018-01-01"}     # PREREG 5.6: the day each port starts on
OFFSETS = (7, 182)                         # PREREG 3.5 Part 2: run B's offsets from the first M1 bar, in days
CUTS = (DV[0], "2024-01-01", "2026-11-01")  # PREREG 5.6's truncation check: dv's start and 7.5's look-ahead cuts
VARIANTS = {T3.GOLD: ("mfi", "rsi"), T3.BTC: ("mfi", "tick", "rsi")}   # mfi: gold tick, BTC Binance volume
SIGNALS = ("raw_buy", "raw_sell", "BUY", "SELL", "confirmed_buy", "confirmed_sell", "price_cross", "candle_over",
           "candle_under")
RSI_READINGS = ("atr_ma", "tr0", "sma_order", "switch_strict", "nz_prev", "cross_prev_strict", "barssince_base",
                "barssince_none", "label_filter", "confirmed")      # the readings the RSI switch's path can meet

# Recorded over dv, both ports equal: at the draft reconciliation (29 Nov 2026, on study 2's loader bars) and unchanged
# at the reconciliation of record on load3's bars. Per symbol, timeframe and variant ("mfi": the script's MFI switch
# with gold's tick volume / BTC's Binance volume; "tick": BTC's tick volume; "rsi": the RSI switch): the dv decision
# bars; then on dv the counts of SIGNALS (raw buys, raw sells, BUY labels, SELL labels, Confirmed BUY / SELL alarms,
# price crosses, candle crossovers, candle crossunders); and the labels (BUY + SELL) per year of the decision (the UTC
# year of the bar's close, a close at exactly 00:00 on 1 January counting for the year before) 2021 .. 2026 (2026 to
# 13 November). Counts only, from dv only.
RECORDED = {
    ("XAUUSDm", "1H", "mfi"): (34626, (1456, 1270, 421, 422, 419, 422, 3975, 1861, 1705),
                               (142, 152, 141, 145, 145, 118)),
    ("XAUUSDm", "1H", "rsi"): (34626, (1504, 1309, 431, 432, 430, 432, 4015, 1869, 1737),
                               (144, 154, 147, 145, 149, 124)),
    ("XAUUSDm", "4H", "mfi"): (9368, (434, 369, 120, 121, 119, 121, 1039, 556, 518), (44, 42, 41, 44, 36, 34)),
    ("XAUUSDm", "4H", "rsi"): (9368, (453, 385, 127, 128, 126, 128, 1049, 556, 523), (48, 44, 43, 46, 36, 38)),
    ("XAUUSDm", "1D", "mfi"): (1512, (69, 46, 15, 16, 15, 16, 175, 77, 86), (7, 7, 8, 4, 2, 3)),
    ("XAUUSDm", "1D", "rsi"): (1512, (73, 49, 16, 17, 16, 17, 171, 77, 87), (7, 7, 8, 6, 2, 3)),
    ("BTCUSDm", "1H", "mfi"): (51235, (1945, 1896, 539, 540, 539, 540, 5845, 2619, 2428),
                               (181, 178, 173, 179, 206, 162)),
    ("BTCUSDm", "1H", "tick"): (51235, (1923, 1850, 529, 530, 529, 529, 5745, 2614, 2424),
                                (179, 176, 169, 175, 198, 162)),
    ("BTCUSDm", "1H", "rsi"): (51235, (2007, 1956, 551, 552, 551, 552, 5893, 2638, 2447),
                               (181, 186, 173, 183, 210, 170)),
    ("BTCUSDm", "4H", "mfi"): (12815, (523, 515, 152, 153, 152, 153, 1397, 641, 660), (53, 56, 44, 46, 50, 56)),
    ("BTCUSDm", "4H", "tick"): (12815, (520, 499, 152, 153, 152, 153, 1383, 644, 651), (51, 58, 44, 46, 50, 56)),
    ("BTCUSDm", "4H", "rsi"): (12815, (547, 530, 156, 157, 155, 157, 1393, 654, 671), (53, 58, 48, 46, 52, 56)),
    ("BTCUSDm", "1D", "mfi"): (2136, (85, 89, 26, 27, 26, 27, 233, 111, 107), (7, 10, 7, 13, 8, 8)),
    ("BTCUSDm", "1D", "tick"): (2136, (87, 89, 26, 27, 26, 27, 233, 111, 107), (5, 12, 7, 13, 8, 8)),
    ("BTCUSDm", "1D", "rsi"): (2136, (91, 92, 27, 28, 27, 28, 233, 115, 107), (7, 12, 7, 13, 8, 8)),
}
# On dv, the Confirmed alarms that are not the label one bar later (closed form: a raw signal of the other side two
# bars after the labelled one, w = v + 2; spec step 10), per series as RECORDED's keys; 0 elsewhere.
CONFIRMED_NOT_LABEL_LAG = {("XAUUSDm", "1H", "mfi"): 2, ("XAUUSDm", "1H", "rsi"): 1, ("XAUUSDm", "4H", "mfi"): 1,
                           ("XAUUSDm", "4H", "rsi"): 1, ("BTCUSDm", "1H", "tick"): 1, ("BTCUSDm", "4H", "rsi"): 1}
# The keys of PREREG 3.5 Part 2's merge check: the line (its ATR is an SMA, so two starts agree bit for bit once
# merged) and every discrete value a rule reads (the labels, the Confirmed alarms, XAX's price cross) with the mode and
# the four counters behind them.
MERGE_KEYS = ("at", "up_mode", "raw_buy", "raw_sell", "BUY", "SELL", "confirmed_buy", "confirmed_sell", "price_cross",
              "K1", "K2", "O1", "O2")


def check(ok, *what) -> None:
    """One check on the real bars, reported as pass or fail only (PREREG 3.4; 11, item 9). ``what`` names the series,
    the reading and the check (and, for the recorded counts, the dv counts): never a value, a bar, a date or a count
    from outside dv. (A bare ``assert`` on an expression holding arrays would let pytest print them, from the data
    start, when it fails.)"""
    if not bool(ok):
        raise pytest.fail.Exception("real bars, failed: " + " / ".join(map(str, what)), pytrace=False) from None


def check_identical(x, y, *what) -> None:
    """``differences`` on the real bars: pass or fail, with the names of the keys that differ and nothing else."""
    bad = differences(x, y)
    check(not bad, *what, f"keys that differ: {bad}")


def real_bar_test(fn):
    """A real-bar test reports pass or fail only. Its ``check`` calls name what failed; any other error (an assert in a
    helper, an error of a port, of numpy or of the shim) is reported by its type alone, because its message, or
    pytest's explanation of a failed assert, could print an array, a bar or a value from the data start. pytest's
    outcomes (a skip, a ``check``'s failure) are not ``Exception``s and pass through unchanged."""
    @functools.wraps(fn)
    def run(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as e:  # noqa: BLE001
            kind = type(e).__name__
        raise pytest.fail.Exception(f"real bars, failed: {fn.__name__} raised {kind} (its message is not shown)",
                                    pytrace=False) from None
    return run


def decision_years(tc) -> np.ndarray:
    """The UTC year of each close (UTC s), a close at exactly 00:00 on 1 January counting for the year before."""
    return (np.asarray(tc, np.int64) - 1).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970


def dv_counts(r, b) -> tuple:
    """The recorded tuple of one output (``RECORDED``): dv counts only."""
    lab = (r["BUY"] | r["SELL"]) & b.dv
    yr = decision_years(b.tc)
    return (int(b.dv.sum()), tuple(int((r[k] & b.dv).sum()) for k in SIGNALS),
            tuple(int((lab & (yr == y)).sum()) for y in range(2021, 2027)))


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """Per symbol, the 1H / 4H / 1D bars from the data start to 2026-11-13 00:00 UTC (exclusive), through the shim:
    ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)``, with the dv decision mask, the
    tick volume (``Context3.volume(tf, source="tick")``) and for BTC the Binance volume of the klines load3 set
    (``Context3.volume(tf)``, PREREG 2.3). The M1 bars are released at once (one symbol's in memory at a time).
    ``run(symbol, tf, variant, port, **kw)`` runs a port on them (variant "mfi": gold's tick / BTC's Binance volume,
    "tick", "rsi": the RSI switch); the runs with the script's readings are cached."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache, outs = {}, {}

    def get(symbol):
        if symbol not in cache:
            start = DATA_START[symbol]
            months = set(store.available_months(symbol))
            if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                pytest.skip(f"the tick store of {symbol} is not on this machine")
            try:
                mk = T3.load3(symbol, end=END)
            except FileNotFoundError:                              # a store month or a kline file is missing
                pytest.skip(f"the store or the Binance klines of {symbol} are not complete on this machine")
            info = dict(start=start, shim_start=T3.DATA_START[symbol], n_m1=len(mk.t), m1_first=int(mk.t[0]),
                        m1_last=int(mk.t[-1]), end_s=int(mk.end_s),
                        klines=None if mk.klines is None else dict(mk.klines),
                        kline_day=T3.kline_last_day(mk) if symbol == T3.BTC else None,
                        iz=int(np.searchsorted(mk.t, T3.s_of(DV[1]), side="left")))
            ctx = T3.Context3(mk)
            rows = {}
            for tf in TFS:
                bb = ctx.bars(tf)
                tick = np.array(ctx.volume(tf, source="tick"), np.float64)
                binance = np.array(ctx.volume(tf), np.float64) if symbol == T3.BTC else None   # load3's klines
                rows[tf] = NS(t=bb.t.copy(), tc=bb.tc.copy(), o=bb.o.copy(), h=bb.h.copy(), l=bb.l.copy(),
                              c=bb.c.copy(), tick=tick, binance=binance, complete=bb.complete.copy(),
                              dv=(bb.tc > T3.s_of(DV[0])) & (bb.ex < info["iz"]))
            del ctx, mk
            cache[symbol] = NS(**info, bars=rows)
        return cache[symbol]

    def vol(symbol, tf, variant):
        b = get(symbol).bars[tf]
        return {"mfi": b.binance if symbol == T3.BTC else b.tick, "tick": b.tick, "rsi": None}[variant]

    def run(symbol, tf, variant, port, **kw):
        key = (symbol, tf, variant, port)
        if not kw and key in outs:
            return outs[key]
        b = get(symbol).bars[tf]
        v = vol(symbol, tf, variant)
        full = dict(kw, novolumedata=variant == "rsi")
        r = A.at(b.o, b.h, b.l, b.c, v, **full) if port == "A" else B.at(b.o, b.h, b.l, b.c, v, **b_kw(full))
        if not kw:                                                 # the script's readings: kept for the other tests
            outs[key] = r
        return r

    return NS(get=get, vol=vol, run=run)


@pytest.mark.parametrize("symbol", SYMS)
@real_bar_test
def test_real_bars_come_from_load3_from_the_data_start_and_nothing_after_the_end(symbol, real):
    """load3's market (PREREG 3.3, 5.6): from the data start of PREREG 2.1 (the store month load3 reads from; each
    timeframe's first bar opens on 5.6's day) to 2026-11-13 00:00 UTC, exclusive; BTC's klines set by load3 with 2.3's
    last_day, and nobody else's; complete, finite bars; every volume finite and at least 0, BTC's two sources
    different; dv is exactly the bars that close inside (2021-01-01 00:00, 2026-11-13 00:00)."""
    data = real.get(symbol)
    z, d0 = T3.s_of(END), T3.s_of(DV[0])
    check(data.shim_start == data.start and T3.window_span3("dv", symbol) == DV, symbol, "the shim's data start and dv")
    check(data.end_s == z and data.m1_last + 60 <= z and data.iz == data.n_m1, symbol,
          "load3's end: nothing at or after 2026-11-13 00:00 UTC")
    if symbol == T3.BTC:
        check(data.klines is not None and data.klines["last_day"] == data.kline_day, symbol,
              "the klines set by load3, with PREREG 2.3's last_day")
    else:
        check(data.klines is None, symbol, "no klines")
    first = T3.s_of(FIRST_DAY[symbol])
    check(first <= data.m1_first < first + 86400, symbol, "the first M1 bar lies on the data start's day")
    for tf, b in data.bars.items():
        check(first <= int(b.t[0]) < first + 86400, symbol, tf, "the first bar opens on the data start's day")
        check(bool(b.complete.all()) and int(b.tc[-1]) <= z and np.isfinite(np.c_[b.o, b.h, b.l, b.c]).all(),
              symbol, tf, "complete, finite bars that close by the cut")
        tcd = b.tc[b.dv]
        check(tcd.size > 0 and int(tcd[0]) > d0 and int(tcd[-1]) < z, symbol, tf, "dv inside its span")
        check(np.array_equal(b.dv, (b.tc > d0) & (b.tc < z)), symbol, tf, "dv: every bar closing inside its span")
        check(b.tick.shape == b.c.shape and np.isfinite(b.tick).all() and (b.tick >= 0).all(), symbol, tf,
              "tick volume")
        if symbol == T3.BTC:
            check(b.binance.shape == b.c.shape and np.isfinite(b.binance).all() and (b.binance >= 0).all(), symbol,
                  tf, "Binance volume")
            check(not np.array_equal(b.binance, b.tick), symbol, tf, "two volume sources")
        else:
            check(b.binance is None, symbol, tf, "no Binance volume")


@pytest.mark.parametrize("symbol", SYMS)
@real_bar_test
def test_real_bars_every_key_bit_for_bit(symbol, real):
    for tf, b in real.get(symbol).bars.items():
        for variant in VARIANTS[symbol]:
            ra, rb = real.run(symbol, tf, variant, "A"), real.run(symbol, tf, variant, "B")
            check_identical(ra, rb, symbol, tf, variant)
            check(not (ra["raw_buy"] & ra["raw_sell"]).any() and not (ra["BUY"] & ra["SELL"]).any(), symbol, tf,
                  variant, "one side per bar")
            check(int(((ra["BUY"] | ra["SELL"]) & b.dv).sum()) > 30, symbol, tf, variant,
                  "labels on dv (gold 1D has the fewest, 31)")


@pytest.mark.parametrize("symbol", SYMS)
@real_bar_test
def test_real_bars_every_reading_bit_for_bit(symbol, real):
    """Each shared reading alone, with the MFI switch (gold's tick volume, BTC's Binance volume), and those the RSI
    switch's path can meet with the RSI switch."""
    for tf in TFS:
        for variant, names in (("mfi", tuple(ALTERNATIVES)), ("rsi", RSI_READINGS)):
            for k in names:
                kw = {k: ALTERNATIVES[k]}
                check_identical(real.run(symbol, tf, variant, "A", **kw), real.run(symbol, tf, variant, "B", **kw),
                                symbol, tf, variant, kw)


@pytest.mark.parametrize("symbol", SYMS)
@real_bar_test
def test_real_bars_recorded_dv_counts(symbol, real):
    """The dv counts recorded, for both ports: a guard against either port, or the bars, changing (counts, no profit or
    loss)."""
    for tf, b in real.get(symbol).bars.items():
        for variant in VARIANTS[symbol]:
            want = RECORDED[(symbol, tf, variant)]
            for port in ("A", "B"):
                got = dv_counts(real.run(symbol, tf, variant, port), b)
                check(got == want, symbol, tf, variant, port, f"the dv counts {got}")
            check(sum(want[2]) == want[1][2] + want[1][3], symbol, tf, variant, "the labels per year add up")


@pytest.mark.parametrize("symbol", SYMS)
@real_bar_test
def test_real_bars_what_never_happens_on_dv(symbol, real):
    """Facts of these bars on dv that decide which readings can matter there (the notes' section 4): no MFI or RSI is
    exactly 50 (trap 4); no close, low or high equals the line (the ties of L45-L51); no two raw signals of opposite
    sides are one bar apart (w = v + 1, trap 15), so the labels never repeat a side (trap 17); both MFI sums are never
    0 together (trap 9: an na MFI). Raw signals do follow flat stretches of the line (at[t-1] == at[t-3], trap 12):
    all but 0-0.6 % of them (every one on gold 1D)."""
    for tf, b in real.get(symbol).bars.items():
        dv = b.dv
        for variant in VARIANTS[symbol]:
            what = (symbol, tf, variant)
            r = real.run(symbol, tf, variant, "A")
            osc = r["rsi"] if variant == "rsi" else r["mfi"]
            check(not np.any(osc[dv] == 50.0), *what, "an oscillator of exactly 50 on dv")
            for name, x in (("close", b.c), ("low", b.l), ("high", b.h)):
                check(not np.any(x[dv] == r["at"][dv]), *what, f"a {name} on the line on dv")
            ix = np.flatnonzero(r["raw_buy"] | r["raw_sell"])
            side = np.where(r["raw_buy"][ix], 1, -1)
            flip = (side[1:] != side[:-1]) & dv[ix[1:]]
            check(not np.any((np.diff(ix) == 1) & flip), *what, "opposite raw signals one bar apart on dv")
            lab = np.flatnonzero((r["BUY"] | r["SELL"]) & dv)
            check(np.all(r["BUY"][lab[1:]] != r["BUY"][lab[:-1]]), *what, "a label repeating a side on dv")
            if variant != "rsi":
                check(not np.any((r["upper"] == 0.0) & (r["lower"] == 0.0) & dv), *what, "both MFI sums 0 on dv")
            a1, a3 = np.r_[NAN, r["at"][:-1]], np.r_[NAN, NAN, NAN, r["at"][:-3]]
            raw_dv = (r["raw_buy"] | r["raw_sell"]) & dv
            share = (raw_dv & (a1 == a3)).sum() / raw_dv.sum()
            check(0.99 < share <= 1.0, *what, f"the share of dv raw signals after a flat stretch {share:.4f}")


@pytest.mark.parametrize("symbol", SYMS)
@real_bar_test
def test_real_bars_the_readings_that_change_nothing_on_dv(symbol, real):
    """On dv these readings change no key (so the script's literal reading and its alternative are the same signal
    there): ``switch_strict`` and ``label_filter="alternate"`` (no exact 50, no w = v + 1: on no bar at all),
    ``tr0="hl"``, ``mfi_bar0``, ``nz_prev="level"`` and ``barssince_none="zero"`` (whatever they change ends before
    dv). The last-bit readings (``sma_order``, ``tp_order``, ``sum_order``) move no event and no counter on dv. The
    Confirmed alarm is the label one bar later on every dv bar but ``CONFIRMED_NOT_LABEL_LAG``'s."""
    events = ("raw_buy", "raw_sell", "BUY", "SELL", "confirmed_buy", "confirmed_sell", "price_cross", "candle_over",
              "candle_under", "K1", "K2", "O1", "O2")
    for tf, b in real.get(symbol).bars.items():
        dv = b.dv
        for variant in VARIANTS[symbol]:
            what = (symbol, tf, variant)
            r = real.run(symbol, tf, variant, "A")
            nothing = [("switch_strict", True), ("label_filter", "alternate"), ("tr0", "hl"), ("nz_prev", "level"),
                       ("barssince_none", "zero")]
            if variant != "rsi":
                nothing += [("mfi_bar0", "neither"), ("mfi_bar0", "na")]
            for k, alt in nothing:
                q = real.run(symbol, tf, variant, "A", **{k: alt})
                bad = [key for key in A.KEYS
                       if not np.array_equal(q[key][dv].view(np.uint8), r[key][dv].view(np.uint8))]
                check(not bad, *what, k, f"keys that differ on dv: {bad}")
                if k in ("switch_strict", "label_filter"):
                    check(not differences(q, r), *what, k, "a change on some bar")
            for k, alt in (("sma_order", "running"), ("tp_order", "rtl"), ("sum_order", "running")):
                if variant == "rsi" and k != "sma_order":
                    continue
                q = real.run(symbol, tf, variant, "A", **{k: alt})
                check(differences(q, r), *what, k, "the last bits move")
                check(all(np.array_equal(q[e][dv], r[e][dv]) for e in events), *what, k, "an event moves on dv")
            lag = np.r_[False, r["BUY"][:-1]], np.r_[False, r["SELL"][:-1]]
            off = (r["confirmed_buy"] != lag[0]) | (r["confirmed_sell"] != lag[1])
            n_off = int(off[dv].sum())
            check(n_off == CONFIRMED_NOT_LABEL_LAG.get((symbol, tf, variant), 0), *what,
                  f"dv's Confirmed alarms that are not the label one bar later {n_off}")
            check(not (r["confirmed_buy"] & ~lag[0] & dv).any() and not (r["confirmed_sell"] & ~lag[1] & dv).any(),
                  *what, "a Confirmed alarm without a label on the bar before, on dv")
    if symbol == T3.BTC:                                         # port B's own reading: the RSI without its guard
        for tf, b in real.get(symbol).bars.items():
            q = B.at(b.o, b.h, b.l, b.c, novolumedata=True, rsi_guard="reference")
            check(not differences(q, real.run(symbol, tf, "rsi", "B")), symbol, tf, "port B's rsi_guard")


@pytest.mark.parametrize("symbol", SYMS)
@real_bar_test
def test_real_bars_third_opinion_the_rmi_ports_mfi(symbol, real):
    """``ta.mfi`` has no frozen house port (and no common module, PREREG 5.6): the RMI port's own ``mfi``
    (``tradeiq3_ind_rmi.mfi``, written independently for another script of the study) gives the same upper, lower and
    MFI as both ports, bit for bit, with both volumes."""
    from backtesting.research import tradeiq3_ind_rmi as RMI
    for tf in TFS:
        for variant in VARIANTS[symbol]:
            if variant == "rsi":
                continue
            r = real.run(symbol, tf, variant, "A")
            up, lo, mf = RMI.mfi(r["tp"], real.vol(symbol, tf, variant), 14)
            check(bits(up, r["upper"]) and bits(lo, r["lower"]) and bits(mf, r["mfi"]), symbol, tf, variant,
                  "the RMI port's ta.mfi")


@pytest.mark.parametrize("symbol", SYMS)
@real_bar_test
def test_real_bars_two_later_starts_merge_before_dv(symbol, real):
    """PREREG 3.5 Part 2 (spec section 6): the line has path memory, so two starts give the same values only from the
    bar where the line ratchets past both runs' levels, and the labels once both have the same latest raw buy and raw
    sell. Run B starts at the first bar of the timeframe that opens at or after the data start plus 7 or 182 days,
    the data start being the market's first M1 bar (3.5's "gold's data start plus 182 days is 2016-07-03", as
    ``tradeiq3_data`` reads it). Every key but the RSI (a Wilder average) is identical on every dv bar, and the line
    and the discrete keys (``MERGE_KEYS``) agree for good from a bar that closes before dv starts. Pass or fail only:
    DATA.md prints the merge checks of record (PREREG 2.4, 3.5). Port A; the two ports are identical on both runs'
    bars (above)."""
    data = real.get(symbol)
    a0, d0 = data.m1_first, T3.s_of(DV[0])
    for tf, b in data.bars.items():
        for variant in VARIANTS[symbol]:
            full = real.run(symbol, tf, variant, "A")
            v = real.vol(symbol, tf, variant)
            for days in OFFSETS:
                what = (symbol, tf, variant, f"run B from the data start + {days} days")
                s = int(np.searchsorted(b.t, a0 + days * 86400, side="left"))
                part = A.at(b.o[s:], b.h[s:], b.l[s:], b.c[s:], None if v is None else v[s:],
                            novolumedata=variant == "rsi")
                tail = {k: x[s:] for k, x in full.items()}
                dv = b.dv[s:]
                bad = [k for k in A.KEYS if k != "rsi" and
                       not np.array_equal(tail[k][dv].view(np.uint8), part[k][dv].view(np.uint8))]
                check(not bad, *what, f"keys that differ on dv: {bad}")
                m = 0
                for k in MERGE_KEYS:
                    x, y = tail[k], part[k]
                    ne = np.flatnonzero(x.view(np.uint64) != y.view(np.uint64) if x.dtype.kind == "f" else x != y)
                    m = max(m, int(ne[-1]) + 1 if ne.size else 0)
                check(s + m < len(b.tc) and int(b.tc[s + m]) < d0, *what, "the merge comes before dv")


@pytest.mark.parametrize("symbol", SYMS)
@real_bar_test
def test_real_bars_removing_later_bars_changes_no_earlier_value(symbol, real):
    """No look-ahead (PREREG 5.6's truncation check), both ports, every variant, the script's readings: the series cut
    after its last bar that closes at or before each of ``CUTS`` (dv's start, and PREREG 7.5's 2024-01-01 and
    2026-11-01) gives, on every bar it keeps, the full run's bits; and the two ports agree on the cut series."""
    for tf, b in real.get(symbol).bars.items():
        for cut in CUTS:
            k = int(np.searchsorted(b.tc, T3.s_of(cut), side="right"))
            check(0 < k < len(b.c) and (cut == DV[0] or bool(b.dv[k - 1])), symbol, tf, cut, "the cut")
            for variant in VARIANTS[symbol]:
                what = (symbol, tf, variant, f"cut at {cut}")
                v = real.vol(symbol, tf, variant)
                ra, rb = both(b.o[:k], b.h[:k], b.l[:k], b.c[:k], None if v is None else v[:k],
                              novolumedata=variant == "rsi")
                check_identical(ra, rb, *what, "A and B on the cut bars")
                for port, r in (("A", ra), ("B", rb)):
                    full = real.run(symbol, tf, variant, port)
                    check_identical(r, {key: x[:k] for key, x in full.items()}, *what,
                                    f"{port}: the cut against the full run")
