"""
Volume SuperTrend AI (Zeiierman, Pine v6; study 4, ``backtest_results/tradeiq_supertrend/PREREG.md`` section 6.7 and
reading 18): the reconciliation of its two independent ports. The notes for readers are
``backtest_results/tradeiq_supertrend/porting/vst.md``; the spec is ``survey/spec_vstai.md`` ("trap N" is a row of its
section 8).

* Port A, ``backtesting/research/tradeiq3_ind_vst.py``: the production port (numpy and two numba loops); its own tests
  are ``test_tradeiq3_ind_vst_a.py``.
* Port B, ``tests/tradeiq3_oracle_vst.py``: the oracle, a bar-by-bar transcription in plain Python with one object per
  Pine call site; its own tests are ``test_tradeiq3_ind_vst_b.py``.

The two ports were given the same KEYS and named their reading keywords on their own. ``READING_MAP`` maps port A's
keywords and values onto port B's (nine readings, ``centre`` included: the plan's control VS-H). Port B's ten other
switches (``B_ONLY``) are misreadings for the spec's sharpness check, not readings of the script; they are compared
with port A's own test transcription (``PineScript``) of the same misreadings where it has one.

"Identical" (``differences``): the keys of the contract in the same order, of the contract's dtypes and the same
shapes; floats with the same 64 bits wherever there is a number (so +0.0 and -0.0 differ) and NaN on the same bars
(Pine has one na; the bits of a NaN are the platform's); int8 and bool exactly. No tolerance anywhere.

0. The contract: the keys and dtypes, the script's inputs (l.23-42) and their defaults, the readings and their
   defaults, the reading map, the refusals both make, and the differences in what they accept.
1. The one mismatch the reconciliation found, by hand: an na that the arithmetic makes inside ``ta.ema`` / ``ta.rma``
   (l.58, l.60, l.63). Only an overflow makes one (0 x inf with ``len`` = 1). Port B restarted the average there, as
   the reference's ``na(sum[1])`` does; study 1's verified helpers, which port A reuses and which the spec makes the
   definition of the built-ins, carry it on. Fixed in port B. No chart comes near it.
2. Every input of both ports' own tests run through the other port: each own test runs as written, while each of its
   calls to ``vst`` is also made in the other port (the reading keywords mapped) and compared bit for bit. Calls with
   no counterpart are counted and skipped: port B's misreadings, colours that are not strings, n = 1.
3. Synthetic bars:
   - hand-made paths: flat markets with zero ranges (every close on its band, price equal to sT, every distance 0),
     flat runs with steps, a tie walk on a 0.5 grid, gaps with single zero volumes, zero-volume windows at the start,
     in the middle (the na path: an na line inside the series), at the end and throughout, the ports' own trap bars;
     under every shared reading alone, and every combination of them on the short paths;
   - random walks of seven kinds with random inputs inside the script's bounds and random readings;
   - series cut to 0-130 bars; inputs at their bounds; values that overflow; NaN volume (refused by both);
   - port B's misreadings against port A's transcription of them.
4. Real bars: the reconciliation of record (PREREG 3.3, 5.6; skipped when the tick store is absent). Every market's
   bars come through study 4's shim, ``tradeiq3_market.load3(symbol, end="2026-11-13")`` (the end is exclusive and
   is load3's own default before both freezes; nothing at or after 2026-11-13 00:00 UTC is loaded), then
   ``Context3(mk).bars(tf)``: XAUUSDm and BTCUSDm at 1H / 4H / 1D, and the 4H bars of the claim markets EURUSDm,
   GBPUSDm, USDJPYm and USTECm (PREREG 6.11), each from its data start (load3's ``DATA_START``: its store's first
   month). The volumes are those ``Context3`` serves: every market's tick volume, and BTC's Binance volume from the
   klines ``load3`` sets (PREREG 2.3; BTC's tick volume is VS-T-TICK's). Asserted:
   - every key identical under the defaults, under each shared reading (VS-H's hl2 centre included) and under the
     other ``maSrc`` options, on every bar from the data start;
   - the event tables identical (flips, triangles, circles);
   - removing later bars changes no earlier value (5.6's truncation check), both ports, at 2021-01-01 and at PREREG
     7.5's cuts 2024-01-01 and 2026-11-01;
   - the event counts on ``dv`` (PREREG 3.1: the decision bars closing after 2021-01-01 00:00 whose fill comes before
     2026-11-13 00:00; on the claim markets the same span and rule) equal to the values recorded, for both ports, and
     VS-H's. Counts only: no rule is run and no profit or loss is computed;
   - what the readings change on these bars (``porting/vst.md`` section 4), anchored on ``dv``;
   - the zero-volume windows: the same in both ports, the centre na exactly there and the line never, none on ``dv``,
     and the runs those windows make the ones ``DATA.md`` lists (PREREG 2.4, 6.7);
   - a third opinion for VS-H: study 4's Supertrend port with its ``ta.supertrend``-like readings gives the same
     direction on every bar, and the same bands and line from bar 10.
   Every real-bar check reports pass or fail only (``check``): a failure names the series, the reading and the keys
   or counts at stake, never a value, a bar, a date or a count outside ``dv`` (PREREG 3.4; 11, item 9).

Line numbers l.N are those of the plain-text copy of the owner's script (``textutil -convert txt -stdout "Volume
SuperTrend AI Indicator.rtf"``; third-party code, cited, never copied). Run with NUMBA_CACHE_DIR set (port A's loops
compile with ``cache=True``).

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_vst.py
"""

from __future__ import annotations

import csv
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
from backtesting.research import tradeiq3_ind_vst as A
from backtesting.research import tradeiq3_market as T3
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_vst as B  # noqa: E402
import test_tradeiq3_ind_vst_a as TA  # noqa: E402  (port A's own tests: replayed in section 2; its transcription)
import test_tradeiq3_ind_vst_b as TB  # noqa: E402  (port B's own tests: likewise)

NAN = math.nan
INPUTS = {"k": 3, "n_": 10, "knn_price_len": 20, "knn_st_len": 100, "aisignals": True, "length": 10, "factor": 3.0,
          "ma_src": "WMA", "up_col": "lime", "dn_col": "red", "ne_col": "blue"}          # l.23-42, both ports' names

# port A's reading keyword -> (port B's keyword, {port A's value: port B's value}); the first value is the script's
READING_MAP = {
    "centre": ("centre", {"ratio": "ratio", "hl2": "hl2"}),                               # trap 2; VS-H (PREREG 6.7)
    "nz_fallback": ("nz_fallback", {"zero": "zero", "raw": "raw"}),                       # traps 3-4
    "flip_band": ("flip_band", {"current": "current", "previous": "prev"}),               # trap 5
    "start_atr": ("dir_atr", {"previous": "prev", "current": "current"}),                 # trap 5
    "wma_na": ("wma_na", {"propagate": "propagate", "skip": "skip", "fill": "fill"}),     # trap 6
    "wma_weights": ("wma_weights", {"reference": "ref", "plain": "plain"}),               # trap 7
    "ties": ("ties", {"recent": "recent", "oldest": "oldest"}),                           # trap 9
    "na_distance": ("na_dist", {"barrier": "barrier", "last": "last"}),                   # trap 10
    "ema_seed": ("ema_seed", {"first": "first", "sma": "sma"}),                           # PREREG reading 15
}
B_TO_A = {name: (k, {bv: av for av, bv in values.items()}) for k, (name, values) in READING_MAP.items()}
# port B's switches that are misreadings (spec section 9's sharpness list and others): their values other than the
# script's have no port A counterpart ("single" is the one combined sum of trap 2)
B_ONLY = {"centre": ("single",), "self_vote": (False,), "sort": ("selection",), "lab_before": ("na",),
          "knn_rule": ("half",), "lab_strict": (False,), "tri_vote": ("prev",), "circle_bar0": (True,),
          "dir_up": (1,), "loops": ("up",)}
ALTERNATIVES = [(k, v) for k, (_, vals) in READING_MAP.items() for v in list(vals)[1:]]
EVENT_KEYS = ("start_up", "start_dn", "tri_up", "tri_dn")


# ───────────────────────────── comparison helpers ─────────────────────────────

def same_floats(a, b) -> bool:
    """Bit for bit: NaN on the same bars and the same 64 bits wherever there is a number (0.0 and -0.0 differ)."""
    na = np.isnan(a)
    return bool(np.array_equal(na, np.isnan(b)) and np.array_equal(a[~na].view(np.uint64), b[~na].view(np.uint64)))


def differences(x, y) -> list:
    """The keys on which two outputs of the contract differ (empty: identical, see the module docstring)."""
    if tuple(x) != A.KEYS or tuple(y) != A.KEYS:
        return ["keys"]
    bad = []
    for k in A.KEYS:
        a, b = x[k], y[k]
        if not (isinstance(a, np.ndarray) and isinstance(b, np.ndarray)) or a.dtype != A.DTYPES[k] or \
                b.dtype != A.DTYPES[k] or a.shape != b.shape:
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
        return [("dtype / shape", a.dtype.str, a.shape, b.dtype.str, b.shape)]
    if a.dtype.kind == "f":
        i = np.flatnonzero((a.view(np.uint64) != b.view(np.uint64)) & ~(np.isnan(a) & np.isnan(b)))
        return [(int(j), float(a[j]).hex(), float(b[j]).hex()) for j in i[:n]]
    i = np.flatnonzero(a != b)
    return [(int(j), a[j].item(), b[j].item()) for j in i[:n]]


def assert_identical(x, y, *where):
    bad = differences(x, y)
    assert not bad, (*where, bad, {k: first_differences(x, y, k) for k in bad if k != "keys"})


def to_b(kw):
    """Port A's keywords as port B's (the script's inputs pass unchanged); None when a value has no counterpart."""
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


def to_a(kw):
    """Port B's keywords as port A's; None when the call has no counterpart: a misreading of ``B_ONLY`` (its script
    value is dropped, being port A's behaviour), a colour that is not a string (port A asks for colour names), or
    k = n_ = 1 (both stop: port A refuses n = 1 up front, port B raises the script's runtime error on bar 0)."""
    out = {}
    for k, v in kw.items():
        if k in B_ONLY and not (k == "centre" and v in B_TO_A["centre"][1]):
            if isinstance(v, (bool, np.bool_)) != isinstance(B.READINGS[k][0], bool) or v != B.READINGS[k][0]:
                return None
            continue                                                 # the script's value: port A's behaviour
        if k in B_TO_A:
            name, values = B_TO_A[k]
            if not isinstance(v, str) or v not in values:
                return None
            out[name] = values[v]
        elif k in ("up_col", "dn_col", "ne_col") and not isinstance(v, str):
            return None
        else:
            out[k] = v
    if max(out.get("k", 3), out.get("n_", 10)) == 1:
        return None
    return out


def both(bars, **kw):
    """Port A with port A's keywords and port B with the same readings in its own names."""
    kb = to_b(kw)
    assert kb is not None, kw
    return A.vst(*bars, **kw), B.vst(*bars, **kb)


def flip_rows(r, t=None):
    """(bar, the new dir, the line's bits) for every change of dir; with the open times when given."""
    d = r["dir"]
    ix = np.flatnonzero(d[1:] != d[:-1]) + 1
    return [(int(i), int(d[i]), int(r["st"][i:i + 1].view(np.uint64)[0])) + (() if t is None else (int(t[i]),))
            for i in ix]


def year_of(tc) -> np.ndarray:
    """The UTC year a bar's period ends in (its close minus one second): a close at 00:00 on 1 January counts in the
    year before."""
    return (np.asarray(tc, np.int64) - 1).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970


# ───────────────────────────── synthetic bars ─────────────────────────────

def ohlcv(c, v, up=0.5, dn=0.5):
    """[o, h, l, c, v] from closes: the open is the previous close (bar 0: its own close); the high and the low wrap
    the body by ``up`` / ``dn``."""
    c = np.asarray(c, np.float64)
    o = np.r_[c[:1], c[:-1]]
    return [o, np.maximum(o, c) + up, np.minimum(o, c) - dn, c, np.asarray(v, np.float64)]


def flat_market(n=300, p=100.0, v=10.0):
    """One price throughout, open = high = low = close, one volume: true ranges of 0 (an ATR of 0 from its seed), a
    centre of exactly p (integer products and sums, one exact division), both bands on p, every close ON its band
    (the strict tests of l.69-70 and l.79 / l.81 decide), price equal to sT from bar 108 (l.95's strict >), and every
    distance of the vote 0 (ten-way ties in the sort)."""
    x = np.full(n, float(p))
    return [x.copy(), x.copy(), x.copy(), x.copy(), np.full(n, float(v))]


def staircase(n=400, seed=1):
    """Flat runs of 5-40 bars with zero ranges, separated by steps of 0.5-3 (exact ties of line values and closes)."""
    rng = np.random.default_rng(seed)
    c, p = [], 1000.0
    while len(c) < n:
        c += [p] * int(rng.integers(5, 41))
        p += float(rng.choice([-3.0, -1.0, -0.5, 0.5, 1.0, 3.0]))
    c = np.array(c[:n])
    o = np.r_[c[:1], c[:-1]]
    return [o, np.maximum(o, c), np.minimum(o, c), c, rng.integers(1, 4, n).astype(np.float64)]


def tie_walk(n=600, seed=2):
    """A walk on a 0.5 grid (high and low 0.5 off the body) with volumes 1-3: with length 1 and factor 0 the bands
    are the centre, which is the close to within an ulp, so closes tie with bands and line values with each other."""
    rng = np.random.default_rng(seed)
    c = 100.0 + 0.5 * np.cumsum(rng.integers(-1, 2, n))
    return ohlcv(c, rng.integers(1, 4, n))


def gapped(n=800, seed=3):
    """Jumps of the close (5 % of bars, about 30 ATR) and of the open away from the previous close, and volumes 0-2
    (single zero-volume bars, never ten in a row)."""
    rng = np.random.default_rng(seed)
    step = rng.normal(0.0, 2.0, n)
    g = rng.random(n) < 0.05
    step[g] += rng.normal(0.0, 60.0, int(g.sum()))
    c = 1500.0 + np.cumsum(step)
    o = np.r_[c[:1], c[:-1]] + np.where(rng.random(n) < 0.05, rng.normal(0.0, 20.0, n), 0.0)
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 1.0, n))
    lo = np.minimum(o, c) - np.abs(rng.normal(0.0, 1.0, n))
    v = rng.integers(0, 3, n).astype(np.float64)
    for t in A.zero_volume_bars(v):                                  # no run of ten
        v[t] = 1.0
    return [o, h, lo, c, v]


def zero_volume(where, n=400, seed=4):
    """A walk with no volume at the start (bars 0-15: the centre na until bar 16), at the end (the last 25 bars), or
    throughout (the centre never exists: the lower band 0.0 and the upper band na for good)."""
    b = TA.random_bars(n, seed)
    if where == "start":
        b[4][:16] = 0.0
    elif where == "end":
        b[4][-25:] = 0.0
    else:
        b[4][:] = 0.0
    return b


def zero_jumps(n=600, seed=6):
    """Three windows of 10-30 bars without volume, flat, with closes jumping 80 above or below the frozen bands every
    third bar: the bands take their na raw values, the line is na inside the series, sT is blanked, and the 0.0
    fallback makes the direction alternate (spec step 2, trap 6)."""
    rng = np.random.default_rng(seed)
    o, h, lo, c, v = TB.walk(n, seed)
    for s in (150, 260, 400):
        m = int(rng.integers(10, 31))
        v[s:s + m] = 0.0
        c[s:s + m] = c[s - 1]
        for j in range(s + 2, s + m, 3):
            c[j] = c[s - 1] + float(rng.choice([-80.0, 80.0]))
    o = np.r_[c[0], c[:-1]]
    return [o, np.maximum(o, c) + 0.5, np.minimum(o, c) - 0.5, c, v]


HAND = {                           # name -> (bars, input sets): the ports' own trap bars and the paths above
    "flat market": (flat_market(), [{}, dict(factor=0.0), dict(length=1, factor=0.0),
                                    dict(knn_st_len=2, knn_price_len=2, factor=0.0, k=10)]),
    "flat market, no volume": (flat_market(v=0.0), [{}, dict(ma_src="EMA"), dict(ma_src="RMA")]),
    "staircase": (staircase(), [{}, dict(length=1, factor=0.0), dict(length=3, factor=0.5, k=2)]),
    "tie walk": (tie_walk(), [dict(length=1, factor=0.0), dict(length=4, factor=0.5), dict(length=1, factor=0.0,
                                                                                         k=1, n_=2)]),
    "gaps": (gapped(), [{}, dict(length=1), dict(ma_src="VWMA", length=2)]),
    "no volume at the start": (zero_volume("start"), [{}, dict(length=3), dict(ma_src="SMA"), dict(ma_src="EMA")]),
    "no volume at the end": (zero_volume("end"), [{}, dict(length=2)]),
    "no volume at all": (zero_volume("all"), [{}, dict(length=1), dict(ma_src="EMA"), dict(ma_src="VWMA")]),
    "zero-volume jumps": (zero_jumps(), [{}, dict(length=4), dict(k=1, n_=3), dict(ma_src="SMA")]),
    "port B's whipsaw": (list(TB.whipsaw()), [{}, dict(k=2), dict(k=10)]),
    "port A's na300": (TA.na300(), [{}, dict(k=2), dict(k=1, n_=2)]),
    "port A's 12 hand bars": (TA.hand12(), [dict(length=3), dict(length=1)]),
    "port B's trap 5 bars": (list(TB.trap5_bars()), [dict(length=4, factor=0.5)]),
    "port B's flat jump": (list(TB.flat_jump()), [dict(length=3)]),
}
SHORT = ("flat market", "staircase", "tie walk", "no volume at the start", "port A's na300")


def random_case(rng):
    """Random bars of seven kinds and random inputs inside the script's bounds (l.23-39: k and n_ 1-100, the trend
    lengths 2-500, len >= 1, any factor, the five centres), with random readings."""
    n = int(rng.choice([0, 1, 2, 3, 9, 10, 11, 18, 19, 107, 108, 109, 117, 130, 300, 800, 1500]))
    seed = int(rng.integers(1 << 30))
    kind = int(rng.integers(0, 7))
    if kind == 0:
        b = TA.random_bars(max(n, 1), seed, grid=rng.choice([None, 0.01, 0.5, 1.0]),
                           volume=str(rng.choice(["int", "decimal", "heartbeat", "spiky"])))
    elif kind == 1:
        b = TA.regime_bars(max(n, 1), seed, grid=rng.choice([None, 0.5]), zero_runs=int(rng.integers(0, 5)))
    elif kind == 2:
        b = list(TB.walk(max(n, 1), seed, p0=float(rng.choice([1500.0, 30000.0, 100.0])),
                         vol=float(rng.choice([2.0, 100.0, 0.5])), grid=rng.choice([None, 0.5, 0.25, 0.01]),
                         flat_share=float(rng.choice([0.2, 0.5]))))
    elif kind == 3:
        b = zero_jumps(600, seed)
    elif kind == 4:
        b = staircase(max(n, 1), seed)
    elif kind == 5:
        b = tie_walk(max(n, 1), seed)
    else:
        b = gapped(max(n, 1), seed)
    b = [np.asarray(x[:n] if kind != 3 else x, np.float64) for x in b]
    kw = {}
    if rng.random() < 0.5:
        kw["length"] = int(rng.choice([1, 2, 3, 4, 10, 14, 30]))
    if rng.random() < 0.5:
        kw["k"], kw["n_"] = int(rng.choice([1, 2, 3, 5, 10, 100])), int(rng.choice([2, 3, 10, 20, 100]))
    if rng.random() < 0.3:
        kw["knn_price_len"], kw["knn_st_len"] = int(rng.choice([2, 7, 20, 500])), int(rng.choice([2, 13, 100, 500]))
    if rng.random() < 0.3:
        kw["factor"] = float(rng.choice([0.0, 0.1, 0.5, 1.0, 3.0, 10.0, -1.0]))
    if rng.random() < 0.3:
        kw["ma_src"] = str(rng.choice(A.MA_SOURCES))
    if rng.random() < 0.1:
        kw["aisignals"] = False
    if rng.random() < 0.1:
        kw.update(rng.choice([dict(ne_col="lime"), dict(dn_col="lime"), dict(up_col="red", dn_col="red",
                                                                              ne_col="red")]))
    for k, (_, vals) in READING_MAP.items():
        if rng.random() < 0.25:
            kw[k] = str(rng.choice(list(vals)))
    return b, kw


def overflow_bars(rng, n=160):
    """Prices from 1e-310 to 1.7e308 and volumes from 1e-300 to 1e300: close x volume and the true range overflow to
    inf, and 0 x inf makes a NaN inside an average of length 1 (section 1)."""
    scale = float(rng.choice([1e-310, 1e-150, 1e150, 1e300, 8e307, 1.7e308]))
    with np.errstate(over="ignore"):
        c = np.minimum(scale * (1.0 + 0.1 * np.cumsum(rng.normal(0.0, 0.05, n))), 1.79e308)
        o = np.r_[c[:1], c[:-1]]
        h = np.minimum(np.maximum(o, c) * (1.0 + 0.01 * rng.random(n)), 1.797e308)
    lo = np.minimum(o, c) * (1.0 - 0.01 * rng.random(n))
    if rng.random() < 0.2:
        lo = -h                                                     # high - low overflows
    v = float(rng.choice([1e-300, 1.0, 1e10, 1e300])) * rng.integers(0, 5, n).astype(np.float64)
    return [o, h, lo, c, v]


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_the_contract_is_the_same_in_both_ports():
    assert A.KEYS == B.KEYS == ("wcv", "wv", "vw", "atr", "lo", "hi", "dir", "st", "price", "st_wma", "lab", "knn",
                                "nb1", "nb2", "nb3", "tie", "state", "start_up", "start_dn", "tri_up", "tri_dn")
    assert A.FLOAT_KEYS == B.FLOAT_KEYS and A.INT_KEYS == B.INT8_KEYS and A.BOOL_KEYS == B.BOOL_KEYS
    assert A.DEFAULTS == B.DEFAULTS == INPUTS and A.MA_SOURCES == B.MA_SOURCES
    pa, pb = inspect.signature(A.vst).parameters, inspect.signature(B.vst).parameters
    assert list(pa)[:5] == list(pb)[:5] == ["o", "h", "l", "c", "v"]
    assert pa["v"].default is None and pb["v"].default is None
    for k, want in INPUTS.items():
        assert pa[k].default == pb[k].default == want, k
    # the readings: port A's nine are port B's under the names of READING_MAP, the script's value first and default
    assert set(A.READINGS) == set(READING_MAP) and set(A.CHOICES) - {"ma_src"} == set(READING_MAP)
    for k, (name, values) in READING_MAP.items():
        assert tuple(values) == A.CHOICES[k] and A.READINGS[k] == A.CHOICES[k][0] == pa[k].default, k
        assert set(values.values()) <= set(B.READINGS[name]) and values[A.READINGS[k]] == B.READINGS[name][0], k
        assert pb[name].default == B.READINGS[name][0], k
    assert set(B.READINGS) == {name for name, _ in READING_MAP.values()} | set(B_ONLY)
    for k, extra in B_ONLY.items():                                  # port B's misreadings default to the script
        shared = set(B_TO_A[k][1]) if k in B_TO_A else set()
        assert pb[k].default == B.READINGS[k][0] and set(B.READINGS[k]) == {B.READINGS[k][0], *extra} | shared, k
    b = TA.random_bars(300, 1)
    for r in both(b):
        assert tuple(r) == A.KEYS and all(r[k].dtype == A.DTYPES[k] and r[k].shape == (300,) for k in A.KEYS)
    assert_identical(*both(b))


def test_the_two_ports_refuse_alike():
    """Bad bars (unequal lengths, 2-D, NaN or infinite prices or volumes, no volume for the script's centre) and
    inputs outside the script's bounds or types raise ValueError in both ports; display-only inputs (the cloud,
    l.46-52; the signal colours, l.32-33) are not accepted (TypeError)."""
    o, h, lo, c, v = TA.random_bars(120, 2)
    bad_bars = [(o, h, lo, c[:-1], v), (o, h, lo, c, v[:-1]), (o[:-1], h, lo, c, v), tuple(np.vstack([x, x])
                for x in (o, h, lo, c, v)), (o, h, lo, c, None), (o, h, lo, c, v.reshape(12, 10))]
    for i in range(5):
        for bad_value in (NAN, math.inf, -math.inf):
            arrs = [o.copy(), h.copy(), lo.copy(), c.copy(), v.copy()]
            arrs[i][50] = bad_value
            bad_bars.append(tuple(arrs))
    for args in bad_bars:
        with pytest.raises(ValueError):
            A.vst(*args)
        with pytest.raises(ValueError):
            B.vst(*args)
    bad_inputs = {"k": (0, 101, 2.5, True, "3", None, NAN, Decimal(3)), "n_": (0, 101, 9.5, False, "10"),
                  "knn_price_len": (1, 501, 20.5, "20"), "knn_st_len": (1, 501, math.inf, None),
                  "length": (0, -1, 1.5, True, None, "10", Decimal(10)),
                  "factor": (NAN, math.inf, True, "3", None, Decimal(3)), "aisignals": (1, "true", None, 0),
                  "ma_src": ("wma", "HMA", None, 3), "up_col": (None,), "dn_col": (None,), "ne_col": (None,)}
    for k, values in bad_inputs.items():
        for bad in values:
            with pytest.raises(ValueError):
                A.vst(o, h, lo, c, v, **{k: bad})
            with pytest.raises(ValueError):
                B.vst(o, h, lo, c, v, **{k: bad})
    for k, (name, values) in READING_MAP.items():
        for bad in ("nope", None, list(values.values())[0].upper()):
            with pytest.raises(ValueError):
                A.vst(o, h, lo, c, v, **{k: bad})
            with pytest.raises(ValueError):
                B.vst(o, h, lo, c, v, **{name: bad})
    for display_only in ("showCloud", "cloud_layers", "bullish_col"):
        with pytest.raises(TypeError):
            A.vst(o, h, lo, c, v, **{display_only: True})
        with pytest.raises(TypeError):
            B.vst(o, h, lo, c, v, **{display_only: True})
    # the same values are accepted alike: integral floats, numpy scalars, fractions, lists, integer volumes
    base = A.vst(o, h, lo, c, v)
    for kw in (dict(k=3.0), dict(k=np.int64(3)), dict(n_=np.int32(10)), dict(length=10.0), dict(factor=3),
               dict(factor=np.float32(3.0)), dict(factor=Fraction(3)), dict(knn_st_len=Fraction(100)),
               dict(aisignals=np.bool_(True)), dict(ma_src=np.str_("WMA"))):
        ra, rb = both([o, h, lo, c, v], **kw)
        assert_identical(ra, base, kw)
        assert_identical(rb, base, kw)
    assert_identical(A.vst(*(x.tolist() for x in (o, h, lo, c, v))), B.vst(o, h, lo, c, v.astype(np.int64)))


def test_what_only_one_port_accepts():
    """Outside the shared contract (``porting/vst.md`` section 5): port B compares colours of any kind, port A asks
    for colour names; port B takes negative volumes, port A refuses them (no market has one); with k = n_ = 1 both
    stop, port A with ValueError up front and port B with the script's runtime error on bar 0 (on no bars, port B
    returns empty arrays: nothing runs); port A takes a numpy string for a reading. On the shared inputs the two agree,
    so none of this reaches a value."""
    o, h, lo, c, v = TA.random_bars(200, 3)
    rb = B.vst(o, h, lo, c, v, up_col=1, dn_col=2, ne_col=3)
    with pytest.raises(ValueError):
        A.vst(o, h, lo, c, v, up_col=1, dn_col=2, ne_col=3)
    assert_identical(A.vst(o, h, lo, c, v), rb)                       # distinct colours: the same state logic
    neg = v.copy()
    neg[100] = -5.0
    with pytest.raises(ValueError):
        A.vst(o, h, lo, c, neg)
    assert np.isfinite(B.vst(o, h, lo, c, neg)["vw"][9:]).any()
    with pytest.raises(ValueError, match="runtime error"):
        A.vst(o, h, lo, c, v, k=1, n_=1)
    with pytest.raises(B.PineRuntimeError):
        B.vst(o, h, lo, c, v, k=1, n_=1)
    with pytest.raises(ValueError):
        A.vst([], [], [], [], [], k=1, n_=1)
    assert all(x.size == 0 for x in B.vst([], [], [], [], [], k=1, n_=1).values())
    assert_identical(A.vst(o, h, lo, c, v, ties=np.str_("oldest")), B.vst(o, h, lo, c, v, ties="oldest"))
    with pytest.raises(ValueError):
        B.vst(o, h, lo, c, v, ties=np.str_("oldest"))


def test_the_inputs_are_left_alone_and_the_open_is_read_by_neither():
    """Both ports copy their inputs; the open feeds only the cloud (l.154), which neither ports."""
    b = TA.random_bars(400, 4)
    keep = [x.copy() for x in b]
    ra, rb = both(b)
    assert all(np.array_equal(x, y) for x, y in zip(b, keep))
    other_open = [b[0] * 0.5 + 7.0] + b[1:]
    for r, q in zip((ra, rb), both(other_open)):
        assert_identical(r, q)


# ───────────────────────────── 1. the mismatch, by hand ─────────────────────────────

def test_mismatch_an_overflows_na_inside_ta_ema_and_ta_rma():
    """l.58 / l.60 (``ta.ema`` / ``ta.rma`` of close x volume and of volume) and l.63 (``ta.atr``, an RMA of the true
    range). With ``len`` = 1 the update ``alpha * x + (1 - alpha) * sum[1]`` has alpha = 1, so once an average has
    overflowed to inf the next update is 1 * x + 0 * inf = NaN. Pine's float na is NaN, and the reference code of
    ``pine_ema`` / ``pine_rma`` branches on ``na(sum[1])``: it would start the average again from the source (the
    EMA) or from a new SMA seed (the RMA). Study 1's verified ``tradeiq_ind.ema`` / ``rma`` / ``atr``, which port A
    reuses (PREREG 5.6) and which the spec makes the definition of the built-ins (section 3, rules 6-7: "It equals
    study 1's tradeiq_ind.atr"), seed once and carry the NaN on. Before the reconciliation port B restarted:

      close 1e150 x volume 1e300 = inf on every bar, ``maSrc = "RMA"``, ``len`` = 1:
        bar 0: the RMA's seed is SMA_1(inf) = inf;
        bar 1: 1 * inf + 0 * inf = NaN in both;
        bar 2: port A (study 1) 1 * inf + 0 * NaN = NaN; port B then re-seeded: SMA_1(inf) = inf.

    So the centre alternated inf / NaN in port B and stayed NaN in port A. Port B was changed (its ``Ema`` and ``Rma``
    now carry the na on once they have their first value). The script cannot settle it (its lines just call the
    built-ins); the spec does, and so does PPST's reconciliation, which met the same choice in the ATR. It needs
    |close x volume| or a true range beyond 1.8e308: no chart comes near it (gold and BTC: below 1e12)."""
    t = np.arange(12.0)
    c = 1e150 * (1.0 + 0.01 * np.sin(t))
    o = np.r_[c[0], c[:-1]]
    v = np.full(12, 1e300)
    with np.errstate(over="ignore", invalid="ignore"):
        for src in ("RMA", "EMA"):
            ra, rb = both([o, c * 1.001, c * 0.999, c, v], ma_src=src, length=1)
            assert_identical(ra, rb, src)
            assert ra["wcv"][0] == math.inf and np.isnan(ra["wcv"][1:]).all(), src
            assert same_floats(ra["wcv"], (I.rma if src == "RMA" else I.ema)(c * v, 1)), src
        # the restarting reading, written out (what port B gave before the fix): inf, na, inf, na, ...
        restart = []
        prev = NAN
        for x in (c * v).tolist():
            prev = x if prev != prev else 1.0 * x + 0.0 * prev
            restart.append(prev)
        assert restart[0::2] == [math.inf] * 6 and all(math.isnan(x) for x in restart[1::2])
        # the ATR: a true range beyond 1.8e308 on bar 1
        h = np.array([1.0, 1.7e308, 2.0, 3.0, 4.0, 5.0])
        lo = np.array([0.0, -1.7e308, 1.0, 2.0, 3.0, 4.0])
        c2 = np.array([0.5, 0.0, 1.5, 2.5, 3.5, 4.5])
        ra, rb = both([c2, h, lo, c2, np.ones(6)], length=1)
        assert_identical(ra, rb)
        assert ra["atr"][1] == math.inf and np.isnan(ra["atr"][2:]).all() and same_floats(ra["atr"],
                                                                                          I.atr(h, lo, c2, 1))


@pytest.mark.parametrize("seed", range(3))
def test_values_that_overflow_bit_for_bit(seed):
    """Random bars whose close x volume or true range overflows, every centre, len 1-10, factors up to 1e300."""
    rng = np.random.default_rng(41_000 + seed)
    nan_inside = 0
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        for case in range(60):
            b = overflow_bars(rng)
            kw = dict(length=int(rng.choice([1, 1, 2, 3, 10])), factor=float(rng.choice([0.5, 3.0, 1e300])),
                      ma_src=str(rng.choice(A.MA_SOURCES)))
            if rng.random() < 0.3:
                kw["ema_seed"] = "sma"
            ra, rb = both(b, **kw)
            assert_identical(ra, rb, seed, case, kw)
            f = kw["length"] - 1
            nan_inside += int(np.isnan(ra["wcv"][f:]).any() or np.isnan(ra["atr"][f:]).any())
    assert nan_inside >= 5, nan_inside


# ───────────────────────────── 2. every input of both ports' own tests through the other port ─────────────────────

def _cases(fn):
    """The parameter sets of a test function (its stacked ``parametrize`` marks expanded), or None when it needs a
    fixture (port B's real-bar test)."""
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    grids = []
    for m in marks:
        names = m.args[0]
        names = [x.strip() for x in names.split(",")] if isinstance(names, str) else list(names)
        rows = []
        for val in m.args[1]:
            val = val.values if type(val).__name__ == "ParameterSet" else val
            rows.append(dict(zip(names, val if len(names) > 1 else (val,))))
        grids.append(rows)
    combos = [{k: x for d in c for k, x in d.items()} for c in itertools.product(*grids)] if grids else [{}]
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
    """Wraps one port's ``vst`` for the duration of one own test: each call that returns is also made in the other
    port (the reading keywords mapped) and compared bit for bit. A call that raises is passed on unchanged (the
    refusals are section 0's); a call without a counterpart (``to_a`` / ``to_b`` give None, or a negative volume,
    which port A refuses) is counted and skipped."""

    def __init__(self, fn, other, mapping):
        self.compared = self.skipped = 0
        a_first = fn is A.vst

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            out = fn(*args, **kwargs)
            kw = mapping(kwargs)
            vol = args[4] if len(args) > 4 else kwargs.get("v")
            if kw is None or (vol is not None and np.any(np.asarray(vol, np.float64) < 0)):
                self.skipped += 1
                return out
            kw.pop("v", None)
            with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                ref = other(*args[:4], vol, **kw)
            assert_identical(*((out, ref) if a_first else (ref, out)), ("own-test call", kwargs))
            self.compared += 1
            return out
        self.wrapper = wrapper


def test_the_own_test_lists_are_complete():
    """Every test of port A's file is replayed, and every test of port B's file but the real-bar one; a new or renamed
    test is picked up by itself."""
    assert len(A_OWN) >= 134 and {p.values[0] for p in A_OWN} == {n for n in vars(TA) if n.startswith("test_")}
    assert len(B_OWN) >= 85 and {n for n in vars(TB) if n.startswith("test_")} - {p.values[0] for p in B_OWN} == \
        {"test_real_bars"}


# port A's tests that drive its band step only, without vst
A_NO_CALL = {"test_trap05c_the_branch_is_the_exact_equality_of_the_stored_values"}
# port B's tests that never call vst (its call sites, knn_weighted, zero_volume_bars), or only with k = n_ = 1
B_NO_CALL = {"test_call_sites_equal_study1_helpers", "test_trap15_the_vote_arithmetic", "test_trap17_no_cloud",
             "test_zero_volume_bars", "test_pine_loops_count_down"}


@pytest.mark.parametrize("name, params", A_OWN)
def test_port_a_own_tests_give_the_same_values_in_port_b(name, params, monkeypatch):
    """Port A's test ``name`` runs as written (its own assertions included), while each of its ``vst`` calls is also
    made in port B and compared bit for bit."""
    spy = Spy(A.vst, B.vst, to_b)
    monkeypatch.setattr(A, "vst", spy.wrapper)
    getattr(TA, name)(**params)
    assert spy.compared or name in A_NO_CALL, name


@pytest.mark.parametrize("name, params", B_OWN)
def test_port_b_own_tests_give_the_same_values_in_port_a(name, params, monkeypatch):
    """Port B's test ``name`` runs as written, while each of its ``vst`` calls is also made in port A and compared bit
    for bit (port B's misreadings are skipped: they are compared with port A's transcription in section 3)."""
    spy = Spy(B.vst, A.vst, to_a)
    monkeypatch.setattr(B, "vst", spy.wrapper)
    getattr(TB, name)(**params)
    assert spy.compared or name in B_NO_CALL, name


# ───────────────────────────── 3. synthetic bars ─────────────────────────────

@pytest.mark.parametrize("name", sorted(HAND))
def test_hand_paths_under_every_reading_bit_for_bit(name):
    """Each hand path, each of its input sets, with the defaults, with each shared reading alone, and with all the
    alternatives at once."""
    b, inputs = HAND[name]
    for base in inputs:
        assert_identical(*both(b, **base), name, base)
        for k, alt in ALTERNATIVES:
            if k == "ema_seed" and base.get("ma_src") != "EMA":
                continue
            assert_identical(*both(b, **base, **{k: alt}), name, base, k)
        every = {k: list(v)[-1] for k, (_, v) in READING_MAP.items()}
        assert_identical(*both(b, **base, **every), name, base, "every alternative")


@pytest.mark.parametrize("name", SHORT)
def test_every_combination_of_the_shared_readings_bit_for_bit(name):
    """The 384 combinations of the eight readings other than ``ema_seed`` (``wma_na`` has three values) on the short
    hand paths, cut to 160 bars, with their first input set."""
    b, inputs = HAND[name]
    b = [x[:160] for x in b]
    keys = [k for k in READING_MAP if k != "ema_seed"]
    for values in itertools.product(*(list(READING_MAP[k][1]) for k in keys)):
        kw = dict(inputs[0], **dict(zip(keys, values)))
        assert_identical(*both(b, **kw), name, kw)


def test_the_hand_paths_exercise_what_they_are_for():
    """The hand paths reach the cases they are built for, so section 3 compares the ports where they could differ:
    exact ties at l.69-70, l.79 / l.81 and l.95; ten-way ties in the sort (l.118); an na line inside the series (spec
    step 2, trap 6); the centre na at the start and throughout; the readings change something on them."""
    r = A.vst(*HAND["flat market"][0], factor=0.0)
    c = HAND["flat market"][0][3]
    assert np.all(r["lo"][9:] == c[9:]) and np.all(r["hi"][9:] == c[9:])           # every close on its band
    assert np.all(r["price"][108:] == r["st_wma"][108:]) and not r["lab"].any()     # price == sT, label 0 (strict)
    assert np.all(r["knn"][11:] == 0.0)                                              # ten distances of 0
    z = A.vst(*HAND["zero-volume jumps"][0])
    assert np.isnan(z["st"][9:]).sum() >= 10 and np.isnan(z["st_wma"][120:]).sum() > 100
    s = A.vst(*HAND["no volume at the start"][0])
    assert np.isnan(s["vw"][:16]).all() and np.isfinite(s["vw"][16:]).all()
    a = A.vst(*HAND["no volume at all"][0])
    assert np.isnan(a["vw"]).all() and np.all(a["lo"] == 0.0) and np.isnan(a["hi"][1:]).all()
    g = HAND["gaps"][0]
    assert (g[4] == 0).sum() > 50 and A.zero_volume_bars(g[4]).size == 0
    tw = A.vst(*HAND["tie walk"][0], length=1, factor=0.0)
    assert tw["tie"].mean() > 0.3
    moved = {k: False for k, _ in ALTERNATIVES}
    for name, (b, inputs) in HAND.items():
        for base in inputs:
            r = A.vst(*b, **base)
            for k, alt in ALTERNATIVES:
                if not moved[k] and (k != "ema_seed" or base.get("ma_src") == "EMA"):
                    moved[k] = bool(differences(r, A.vst(*b, **base, **{k: alt})))
    assert all(moved.values()), moved


@pytest.mark.parametrize("seed", range(8))
def test_random_bars_inputs_and_readings_bit_for_bit(seed):
    rng = np.random.default_rng(20261129 + seed)
    events = 0
    for case in range(80):
        b, kw = random_case(rng)
        ra, rb = both(b, **kw)
        assert_identical(ra, rb, seed, case, kw)
        events += sum(int(ra[k].sum()) for k in EVENT_KEYS)
    assert events > 100


@pytest.mark.parametrize("kw", [{}, dict(length=1), dict(length=2, k=1, n_=2), dict(ma_src="EMA", ema_seed="sma"),
                                dict(centre="hl2", wma_na="fill", na_distance="last", k=2),
                                dict(nz_fallback="raw", start_atr="current", flip_band="previous", ties="oldest")],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_short_series_bit_for_bit(kw):
    """Every series of 0-130 bars (the warm-up: the centre and the ATR from bar 9, the line's na on bars 1-8, knn from
    11, sT from 108, the first buy triangle at 110 at the earliest)."""
    for name in SHORT:
        b = HAND[name][0]
        for n in range(0, 131):
            assert_identical(*both([x[:n] for x in b], **kw), name, n, kw)


@pytest.mark.parametrize("kw", [dict(k=100, n_=100), dict(k=1, n_=100), dict(k=100, n_=1), dict(knn_price_len=2,
                                knn_st_len=2), dict(knn_price_len=500, knn_st_len=500), dict(length=1, factor=0.0),
                                dict(length=500), dict(factor=-3.0), dict(factor=1e300), dict(aisignals=False),
                                dict(up_col="x", dn_col="x", ne_col="x")],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_inputs_at_their_bounds_bit_for_bit(kw):
    for b in (TA.random_bars(1200, 5), TA.regime_bars(1200, 6, grid=0.5, zero_runs=2), zero_jumps()):
        with np.errstate(over="ignore", invalid="ignore"):
            assert_identical(*both(b, **kw), kw)


def test_volume_scaled_by_a_power_of_two_changes_only_the_averages():
    """Trap 19: the volume is load-bearing, and both ports read it the same way: doubling every volume (exact in
    binary) doubles wcv and wv and changes no other bit, in both; another volume pattern moves the line in both."""
    o, h, lo, c, v = TA.random_bars(2000, 7, volume="spiky")
    ra, rb = both([o, h, lo, c, v])
    qa, qb = both([o, h, lo, c, 2.0 * v])
    assert differences(qa, ra) == differences(qb, rb) == ["wcv", "wv"]
    assert_identical(qa, qb)
    other = TA.random_bars(2000, 8)[4]
    pa, pb = both([o, h, lo, c, other])
    assert_identical(pa, pb)
    assert not same_floats(pa["st"], ra["st"])


def test_port_b_misreadings_equal_port_a_transcription_of_them():
    """Outside the contract. Port B's misreading switches and the transcription in port A's own tests
    (``PineScript``) model six misreadings the same way, bit for bit: the one combined sum of trap 2 (``single`` /
    ``one_sum``), bar t left out of the vote (trap 8; port B exports the lags 1 .. n, the transcription the positions
    0 .. n - 1), the label with >= (section 9), a 0.5 threshold (trap 12), the previous bar's vote for a triangle
    (trap 16) and na labels before bar 0 (trap 11, which changes nothing). ``dir_up=1`` only negates dir. So the
    counts the notes give for them do not rest on one engineer's code."""
    pairs = ((dict(centre="single"), dict(one_sum=True)), (dict(self_vote=False), dict(vote_self=False)),
             (dict(lab_strict=False), dict(label_ge=True)), (dict(knn_rule="half"), dict(threshold=0.5)),
             (dict(tri_vote="prev"), dict(tri_prev_vote=True)), (dict(lab_before="na"), dict(label_pre=NAN)))
    series = [TA.random_bars(1200, 9), TA.regime_bars(1200, 10, grid=0.5, zero_runs=3), TA.na300(),
              list(TB.whipsaw()), flat_market(200), staircase(600)]
    live = set()
    for b in series:
        for base in ({}, dict(k=1, n_=2), dict(length=3, k=10), dict(factor=0.0)):
            ref = B.vst(*b, **base)
            for kb, kt in pairs:
                qb = B.vst(*b, **kb, **base)
                qt = TA.PineScript(**kt, **base).run(*b)
                qt = {k: qt[k] for k in A.KEYS}
                if "self_vote" in kb:
                    for k in ("nb1", "nb2", "nb3"):
                        qt[k] = np.where(qt[k] >= 0, qt[k] + 1, qt[k]).astype(np.int8)
                assert_identical(qb, qt, kb, base)
                if differences(qb, ref):
                    live.add(next(iter(kb)))
            neg = B.vst(*b, dir_up=1, **base)
            assert np.array_equal(neg["dir"], -ref["dir"]) and differences(neg, ref) in ([], ["dir"])
    assert live == {next(iter(kb)) for kb, _ in pairs} - {"lab_before"}


# ───────────────────────────── 4. the real bars (to 2026-11-13) ─────────────────────────────

GOLD, BTC = "XAUUSDm", "BTCUSDm"
SYMS = (GOLD, BTC)
CLAIMS = ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")              # PREREG 6.11: the claim markets, at 4H (5.6)
MARKETS = SYMS + CLAIMS
TFS = ("1H", "4H", "1D")
SERIES = {**{s: TFS for s in SYMS}, **{s: ("4H",) for s in CLAIMS}}
END = "2026-11-13"            # PREREG 3.3: the load end, exclusive (load3's default before both freezes, written out)
DV = ("2021-01-01", END)      # PREREG 3.1's dv: the only window counted here
CUTS = (DV[0], "2024-01-01", "2026-11-01")         # 5.6's truncation check: dv's start and PREREG 7.5's two cuts
YEARS = tuple(range(2021, 2027))
SOURCES = {**{s: ("tick",) for s in MARKETS}, BTC: ("binance", "tick")}    # PREREG 2.3; BTC's tick is VS-T-TICK's
DATA_ZERO = Path(__file__).resolve().parents[1] / "backtest_results" / "tradeiq_supertrend" / "data_zero_volume.csv"
DATA_SOURCE = {"binance": "Binance BTCUSDT", "tick": "Exness tick"}      # DATA.md's names of the two volumes
REAL_CASES = [dict(centre="hl2"), dict(nz_fallback="raw"), dict(flip_band="previous"), dict(start_atr="current"),
              dict(wma_na="skip"), dict(wma_na="fill"), dict(wma_weights="plain"), dict(ties="oldest"),
              dict(na_distance="last"), dict(ma_src="SMA"), dict(ma_src="EMA"), dict(ma_src="EMA", ema_seed="sma"),
              dict(ma_src="RMA"), dict(ma_src="VWMA")]

# The dv counts (dv_counts), both ports equal. Gold and BTC: recorded at the draft reconciliation (29 Nov 2026, on
# study 2's loader bars; porting/vst.md section 6) and unchanged on load3's bars at the reconciliation of record. The
# claim markets: recorded at the reconciliation of record, on load3's 4H bars of the same span. Per symbol, timeframe
# and volume source, over dv: the decision bars; the flips up and down (dir turning -1 / +1, l.76-81: VS-F's events);
# the buy and sell triangles (l.180-181: VS-T's); the bullish and bearish circles (l.178-179: VS-C's); the bars in
# each AI state (+1, -1, 0; l.146); the bars whose 3rd and 4th distances tie; the VS-G events up and down (a flip
# whose own bar's label agrees: up with 1, down with 0); then per decision year 2021 .. 2026 (the UTC year the bar's
# period ends in, its close minus one second; 2026 to 13 November) the buy and the sell triangles, the flips up and
# down, and the bullish and bearish circles. Counts only.
RECORDED = {
    (GOLD, "1H", "tick"): (34626, 359, 360, 66, 55, 263, 264, 17555, 15966, 1105, 19665, 81, 66,
                           (8, 10, 11, 11, 19, 7), (10, 6, 11, 8, 9, 11), (56, 64, 62, 62, 60, 55),
                           (56, 64, 63, 61, 61, 55), (40, 57, 43, 46, 37, 40), (43, 54, 46, 46, 36, 39)),
    (GOLD, "4H", "tick"): (9368, 95, 96, 17, 18, 64, 63, 4813, 4284, 271, 5221, 20, 21,
                           (4, 4, 3, 3, 3, 0), (5, 4, 2, 2, 1, 4), (17, 21, 14, 15, 16, 12),
                           (17, 21, 14, 16, 16, 12), (10, 15, 10, 9, 13, 7), (9, 14, 9, 11, 11, 9)),
    (GOLD, "1D", "tick"): (1512, 12, 12, 2, 3, 9, 9, 877, 599, 36, 875, 2, 3,
                           (0, 0, 1, 0, 1, 0), (2, 1, 0, 0, 0, 0), (4, 3, 2, 0, 2, 1),
                           (4, 2, 2, 1, 1, 2), (2, 3, 2, 0, 1, 1), (2, 2, 2, 1, 0, 2)),
    (BTC, "1H", "binance"): (51235, 470, 471, 81, 77, 347, 347, 24819, 24938, 1478, 29160, 99, 91,
                             (11, 12, 11, 22, 14, 11), (6, 15, 15, 16, 16, 9), (68, 84, 79, 87, 87, 65),
                             (69, 84, 78, 87, 88, 65), (54, 64, 58, 59, 64, 48), (54, 70, 58, 53, 63, 49)),
    (BTC, "1H", "tick"): (51235, 461, 462, 82, 73, 343, 347, 24705, 25059, 1471, 29223, 100, 90,
                          (10, 11, 12, 22, 15, 12), (6, 16, 12, 16, 16, 7), (67, 80, 77, 85, 88, 64),
                          (68, 80, 76, 85, 89, 64), (58, 58, 58, 59, 62, 48), (55, 64, 56, 55, 65, 52)),
    (BTC, "4H", "binance"): (12815, 123, 124, 26, 25, 80, 77, 6126, 6365, 324, 7220, 28, 27,
                             (4, 4, 4, 6, 3, 5), (1, 7, 2, 3, 5, 7), (17, 21, 19, 23, 22, 21),
                             (18, 21, 19, 23, 21, 22), (12, 12, 17, 15, 13, 11), (13, 11, 16, 14, 13, 10)),
    (BTC, "4H", "tick"): (12815, 123, 124, 26, 27, 79, 79, 6237, 6245, 333, 7269, 29, 28,
                          (4, 4, 4, 6, 3, 5), (1, 7, 3, 3, 6, 7), (17, 21, 20, 22, 22, 21),
                          (18, 21, 20, 22, 21, 22), (12, 12, 17, 14, 13, 11), (14, 12, 17, 13, 13, 10)),
    (BTC, "1D", "binance"): (2136, 19, 20, 3, 5, 12, 14, 1114, 970, 52, 1195, 3, 5,
                             (1, 0, 1, 1, 0, 0), (0, 4, 0, 0, 0, 1), (2, 5, 4, 3, 2, 3),
                             (3, 5, 3, 3, 3, 3), (1, 1, 3, 2, 3, 2), (2, 1, 3, 2, 4, 2)),
    (BTC, "1D", "tick"): (2136, 18, 19, 3, 3, 14, 15, 1124, 953, 59, 1232, 3, 3,
                          (1, 0, 1, 1, 0, 0), (0, 2, 0, 0, 0, 1), (2, 4, 4, 3, 2, 3),
                          (3, 4, 3, 3, 3, 3), (1, 2, 3, 4, 2, 2), (2, 2, 2, 4, 3, 2)),
    ("EURUSDm", "4H", "tick"): (9419, 99, 99, 22, 18, 68, 71, 4416, 4704, 299, 5427, 24, 22,
                                (2, 4, 9, 2, 3, 2), (3, 3, 4, 4, 2, 2), (16, 17, 21, 14, 17, 14),
                                (15, 17, 21, 15, 16, 15), (11, 12, 12, 9, 13, 11), (10, 11, 11, 12, 13, 14)),
    ("GBPUSDm", "4H", "tick"): (9434, 106, 107, 22, 24, 71, 70, 4569, 4575, 290, 5406, 24, 24,
                                (6, 2, 2, 3, 7, 2), (6, 1, 7, 3, 3, 4), (21, 13, 20, 17, 21, 14),
                                (21, 14, 19, 17, 21, 15), (13, 9, 14, 13, 14, 8), (10, 11, 13, 12, 15, 9)),
    ("USDJPYm", "4H", "tick"): (9431, 109, 108, 33, 18, 69, 64, 5553, 3595, 283, 5130, 39, 22,
                                (6, 6, 9, 3, 5, 4), (2, 5, 2, 2, 4, 3), (21, 19, 20, 13, 20, 16),
                                (20, 20, 20, 13, 20, 15), (16, 10, 10, 8, 13, 12), (13, 11, 9, 7, 13, 11)),
    ("USTECm", "4H", "tick"): (9191, 119, 119, 33, 19, 81, 78, 5117, 3742, 332, 4915, 35, 22,
                               (6, 4, 10, 7, 3, 3), (3, 5, 3, 2, 2, 4), (20, 22, 23, 21, 17, 16),
                               (20, 23, 22, 22, 17, 15), (15, 14, 14, 17, 13, 8), (14, 16, 12, 15, 12, 9)),
}

# VS-H, the control (centre="hl2", PREREG 6.7), over dv, both ports equal: the flips up and down, the buy and sell
# triangles, the bullish and bearish circles. It reads no volume, so each series has one entry. Recorded as RECORDED
# is (gold and BTC: porting/vst.md section 6, the VS-H table).
VS_H = {
    (GOLD, "1H"): (429, 430, 89, 83, 288, 280), (GOLD, "4H"): (119, 120, 33, 23, 69, 73),
    (GOLD, "1D"): (19, 20, 8, 5, 7, 7), (BTC, "1H"): (574, 575, 121, 113, 360, 371),
    (BTC, "4H"): (147, 148, 30, 34, 98, 97), (BTC, "1D"): (27, 28, 6, 7, 14, 17),
    ("EURUSDm", "4H"): (127, 127, 30, 31, 79, 76), ("GBPUSDm", "4H"): (133, 134, 31, 35, 75, 76),
    ("USDJPYm", "4H"): (127, 126, 42, 17, 78, 77), ("USTECm", "4H"): (143, 143, 40, 29, 80, 82),
}

# ties="oldest" (trap 9; PREREG reading 18's "ties go stably to the more recent bar"), over dv: the bars whose AI
# state changes, the triangles and the circles not shared with the script's order (bars where either signal
# differs). Recorded as RECORDED is.
TIES_OLDEST = {
    (GOLD, "1H", "tick"): (759, 8, 302), (GOLD, "4H", "tick"): (210, 1, 91), (GOLD, "1D", "tick"): (32, 0, 10),
    (BTC, "1H", "binance"): (1040, 17, 392), (BTC, "1H", "tick"): (1076, 11, 396),
    (BTC, "4H", "binance"): (172, 1, 65), (BTC, "4H", "tick"): (207, 3, 79),
    (BTC, "1D", "binance"): (26, 0, 12), (BTC, "1D", "tick"): (23, 0, 15),
    ("EURUSDm", "4H", "tick"): (232, 7, 87), ("GBPUSDm", "4H", "tick"): (273, 3, 97),
    ("USDJPYm", "4H", "tick"): (220, 5, 80), ("USTECm", "4H", "tick"): (211, 6, 82),
}
# The bars that close inside (2021-01-01 00:00, 2026-11-13 00:00) but are not dv decision bars, because no M1 bar
# lies between their close and the cut, so their fill would come after it (dv's own rule, at its end). Only USTECm 4H
# has one: its store holds no M1 bar from 2026-11-12 00:00 to the cut (DATA.md's holes), so the bar that closes at
# 2026-11-12 00:00 would fill after 2026-11-13 00:00 (recorded at the reconciliation of record; every other series:
# none).
DV_EDGE = {("USTECm", "4H"): 1}

# readings that change something on the whole span and nothing on any bar from the first dv bar on (porting/vst.md
# section 4, rows 3, 5, 6 and 10: they act in the warm-up, which nothing here counts or names)
WARM_UP_ONLY = (dict(nz_fallback="raw"), dict(start_atr="current"), dict(wma_na="skip"), dict(wma_na="fill"),
                dict(na_distance="last"))


def check(ok, what) -> None:
    """One check on the real bars, reported as pass or fail only (PREREG 3.4; 11, item 9). ``what`` names the series,
    the reading and the keys or the dv counts at stake; it holds no value, bar, date or count outside dv. (A bare
    ``assert`` on an expression holding arrays would let pytest print them, from the data start, when it fails.)"""
    if not bool(ok):
        pytest.fail(f"real bars, failed: {what}", pytrace=False)


def check_identical(x, y, *what) -> None:
    """``differences`` on the real bars: pass or fail, naming the keys that differ only."""
    bad = differences(x, y)
    check(not bad, (*what, "keys that differ", bad))


def safe(what, fn, *args, **kw):
    """``fn(*args, **kw)`` on the real bars. An exception is reported by its type only: its message could name a
    value or a bar outside dv."""
    err = None
    try:
        return fn(*args, **kw)
    except Exception as e:  # noqa: BLE001 - reported by its type, below, outside the handler
        err = type(e).__name__
    pytest.fail(f"real bars, failed: {what} raised {err}", pytrace=False)


def head(r, k) -> dict:
    return {key: x[:k] for key, x in r.items()}


def tail(r, k) -> dict:
    return {key: x[k:] for key, x in r.items()}


def first_dv(b) -> int:
    """The first dv bar: every later bar is a dv bar, but for the last ones whose fill would follow the cut."""
    return int(np.flatnonzero(b.dv)[0])


def zero_runs(v, n=10) -> list:
    """(first, last) bar of every maximal run of at least ``n`` bars without volume (DATA.md's rule, PREREG 2.4)."""
    z = np.asarray(v, np.float64) == 0.0
    d = np.diff(np.r_[0, z.astype(np.int8), 0])
    return [(int(a), int(e) - 1) for a, e in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if e - a >= n]


def dv_counts(r, b) -> tuple:
    """The recorded tuple of one output over dv (``RECORDED``)."""
    d, dv, yr, lab = r["dir"], b.dv, year_of(b.tc), r["lab"]
    up = np.r_[False, (d[1:] == -1) & (d[:-1] == 1)] & dv
    dn = np.r_[False, (d[1:] == 1) & (d[:-1] == -1)] & dv
    tu, td, cu, cd = (r[k] & dv for k in ("tri_up", "tri_dn", "start_up", "start_dn"))
    s = r["state"][dv]

    def per_year(m):
        return tuple(int((m & (yr == y)).sum()) for y in YEARS)

    return (int(dv.sum()), int(up.sum()), int(dn.sum()), int(tu.sum()), int(td.sum()), int(cu.sum()), int(cd.sum()),
            int((s == 1).sum()), int((s == -1).sum()), int((s == 0).sum()), int((r["tie"] & dv).sum()),
            int((up & (lab == 1)).sum()), int((dn & (lab == 0)).sum()), per_year(tu), per_year(td), per_year(up),
            per_year(dn), per_year(cu), per_year(cd))


def vs_h_counts(r, b) -> tuple:
    """VS-H's tuple over dv (``VS_H``): flips up and down, triangles buy and sell, circles bullish and bearish."""
    c = dv_counts(r, b)
    return c[1:7]


def ties_oldest_counts(old, r, dv) -> tuple:
    """``TIES_OLDEST``'s tuple: over dv, the bars whose state differs, and the bars where a triangle or a circle of
    one output is not one of the other."""
    return (int(((old["state"] != r["state"]) & dv).sum()),
            int(((old["tri_up"] != r["tri_up"]) & dv).sum() + ((old["tri_dn"] != r["tri_dn"]) & dv).sum()),
            int(((old["start_up"] != r["start_up"]) & dv).sum() + ((old["start_dn"] != r["start_dn"]) & dv).sum()))


def between_bands(r, c) -> np.ndarray:
    """The bars whose close lies between its bar's final band and the previous bar's on the branch l.78 takes (the
    band its test reads, this bar's, against the previous bar's): where ``flip_band="previous"`` could act."""
    p_lo, p_hi = np.r_[0.0, r["lo"][:-1]], np.r_[0.0, r["hi"][:-1]]
    up_branch = np.r_[False, r["st"][:-1] == r["hi"][:-1]]
    return np.where(up_branch, (c > r["hi"]) != (c > p_hi), (c < r["lo"]) != (c < p_lo))


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """Per market, its bars from its data start to 2026-11-13 00:00 UTC (exclusive), through study 4's shim:
    ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)`` (gold and BTC 1H / 4H / 1D, the
    claim markets 4H), with the dv decision mask and the volumes ``Context3`` serves: every market's tick volume
    (``source="tick"``) and BTC's Binance volume of the klines load3 set (the default source, PREREG 2.3). The M1
    bars are released at once (one market's bars and outputs in memory at a time). ``run(symbol, tf, source, port,
    **kw)`` gives one port's output (port A's keywords) and keeps the defaults' (about 13 MB each on 1H)."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache, outs = {}, {}

    def get(symbol):
        if symbol not in cache:
            for other in list(cache):                         # one market's bars and outputs at a time
                del cache[other]
                for key in [k for k in outs if k[0] == other]:
                    del outs[key]
            with pytest.MonkeyPatch.context() as mp:
                mp.delenv("ALCADEIAS_STORE_DIR", raising=False)        # the repository's own store
                start = T3.DATA_START[symbol]
                months = set(store.available_months(symbol))
                if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                    pytest.skip(f"the tick store of {symbol} is not on this machine")
                err = None
                try:
                    mk = T3.load3(symbol, end=END)
                except FileNotFoundError:
                    err = "missing"
                except Exception as e:  # noqa: BLE001 - reported by its type, below, outside the handler
                    err = type(e).__name__
                if err == "missing":
                    pytest.skip(f"the store or the Binance klines of {symbol} are not complete on this machine")
                if err is not None:
                    pytest.fail(f"real bars, failed: load3 {symbol} raised {err}", pytrace=False)
                ctx = safe((symbol, "Context3"), T3.Context3, mk)
                iz = int(np.searchsorted(mk.t, T3.s_of(DV[1]), side="left"))   # the first M1 bar at or after the cut
                rows = {}
                for tf in SERIES[symbol]:
                    bb = ctx.bars(tf)
                    vols = {"tick": np.array(ctx.volume(tf, source="tick"), np.float64)}
                    if symbol == BTC:
                        vols["binance"] = np.array(ctx.volume(tf), np.float64)     # load3's klines (Context3)
                    rows[tf] = NS(t=bb.t.copy(), tc=bb.tc.copy(), ex=bb.ex.copy(), o=bb.o.copy(), h=bb.h.copy(),
                                  l=bb.l.copy(), c=bb.c.copy(), complete=bb.complete.copy(), vols=vols,
                                  dv=(bb.tc > T3.s_of(DV[0])) & (bb.ex < iz))
                info = NS(start=start, n_m1=len(mk.t), m1_first=int(mk.t[0]), m1_last=int(mk.t[-1]),
                          end_s=int(mk.end_s), iz=iz, klines=None if mk.klines is None else dict(mk.klines),
                          klines_ok=mk.klines is not None and mk.klines["last_day"] == T3.kline_last_day(mk),
                          bars=rows)
                del ctx, mk
            cache[symbol] = info
        return cache[symbol]

    def run(symbol, tf, source, port, **kw):
        """One port's output on one series (port A's keywords); only the defaults' outputs are kept."""
        key = (symbol, tf, source, port)
        if kw or key not in outs:
            b = get(symbol).bars[tf]
            bars = (b.o, b.h, b.l, b.c, b.vols[source])
            what = ("port", port, symbol, tf, source, kw)
            r = safe(what, A.vst, *bars, **kw) if port == "A" else safe(what, B.vst, *bars, **to_b(kw))
            if kw:
                return r
            outs[key] = r
        return outs[key]

    return NS(get=get, run=run)


def series(symbol, data):
    for tf in SERIES[symbol]:
        for source in SOURCES[symbol]:
            yield tf, source, data.bars[tf]


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_come_from_the_shim_and_nothing_at_or_after_2026_11_13_is_loaded(symbol, real):
    """load3's market (PREREG 2.1, 3.3, 5.6): read from the data start (the first M1 bar, and every timeframe's first
    bar, in the market's first store month) to 2026-11-13 00:00 UTC, exclusive; BTC's klines set by load3 with
    PREREG 2.3's last_day, and no other market's; complete, finite bars; every volume finite and at least 0, BTC's
    two different; dv the bars closing inside (2021-01-01 00:00, 2026-11-13 00:00) whose fill comes before the cut,
    which is all of them but, at the end, those of ``DV_EDGE``."""
    data = real.get(symbol)
    z = T3.s_of(END)
    month = (int(data.start[:4]), int(data.start[5:7]))
    check(CLAIMS == T3.CLAIM_SYMBOLS and data.start == T3.DATA_START[symbol],
          (symbol, "the shim's claim markets and data start"))
    check(data.end_s == z and data.m1_last + 60 <= z and data.iz == data.n_m1,
          (symbol, "nothing at or after 2026-11-13 00:00 UTC is loaded"))
    first = T3.utc(data.m1_first)
    check((first.year, first.month) == month, (symbol, "the first M1 bar lies in the first store month"))
    check((data.klines is not None) == (symbol == BTC) and (symbol != BTC or data.klines_ok),
          (symbol, "BTC's klines set by load3 with PREREG 2.3's last_day, and no one else's"))
    for tf, b in data.bars.items():
        what = (symbol, tf)
        check(bool(b.complete.all()) and int(b.tc[-1]) <= z and bool(np.isfinite(np.c_[b.o, b.h, b.l, b.c]).all()),
              (*what, "complete, finite bars to the cut"))
        t0 = T3.utc(int(b.t[0]))
        check((t0.year, t0.month) == month, (*what, "the bars start in the first store month"))
        check(set(b.vols) == set(SOURCES[symbol]), (*what, "the volume sources"))
        for source, v in b.vols.items():
            check(v.shape == b.c.shape and bool(np.isfinite(v).all()) and bool((v >= 0).all()),
                  (*what, source, "a finite volume of at least 0 on every bar"))
        if symbol == BTC:
            check(not np.array_equal(b.vols["binance"], b.vols["tick"]), (*what, "BTC's two volumes differ"))
        inside = (b.tc > T3.s_of(DV[0])) & (b.tc < z)
        edge = np.flatnonzero(inside & ~b.dv)
        check(b.dv.any() and not (b.dv & ~inside).any() and (edge.size == 0 or edge[0] > np.flatnonzero(b.dv)[-1]),
              (*what, "dv: the bars inside the span, but for the last ones whose fill would follow the cut"))
        check(edge.size == DV_EDGE.get(what, 0), (*what, "dv's edge bars", int(edge.size)))


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_every_key_bit_for_bit(symbol, real):
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        ra, rb = real.run(symbol, tf, source, "A"), real.run(symbol, tf, source, "B")
        check_identical(ra, rb, symbol, tf, source)
        check((np.r_[False, ra["dir"][1:] != ra["dir"][:-1]] & b.dv).sum() >= 20, (symbol, tf, source, "dv flips"))


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_every_reading_and_centre_bit_for_bit(symbol, real):
    """Each shared reading alone (VS-H's hl2 centre included) and the other ``maSrc`` options (l.39; the spec's
    sensitivity centres, EMA with both seeds), on every series. The claim markets' rows read the script's readings
    only (PREREG 6.11); every alternative is compared there too."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        for kw in REAL_CASES:
            check_identical(real.run(symbol, tf, source, "A", **kw), real.run(symbol, tf, source, "B", **kw),
                            symbol, tf, source, kw)


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_event_tables_are_identical(symbol, real):
    """The flips (bar, new dir, the line's bits, open time), and port B's own event tables (``flips``, ``triangles``,
    ``circles``) against the same tables built from port A's arrays."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        what = (symbol, tf, source)
        ra, rb = real.run(symbol, tf, source, "A"), real.run(symbol, tf, source, "B")
        check(flip_rows(ra, b.t) == flip_rows(rb, b.t), (*what, "the flip tables"))
        d = ra["dir"]
        fl = [(int(t), int(d[t]), float(ra["st"][t])) for t in np.flatnonzero(d[1:] != d[:-1]) + 1]
        check(fl == B.flips(rb), (*what, "port B's flips"))
        tri = [(int(t), 1 if ra["tri_up"][t] else -1, float(ra["st"][t]))
               for t in np.flatnonzero(ra["tri_up"] | ra["tri_dn"])]
        check(tri == B.triangles(rb), (*what, "port B's triangles"))
        cir = [(int(t), 1 if ra["start_up"][t] else -1) for t in np.flatnonzero(ra["start_up"] | ra["start_dn"])]
        check(cir == B.circles(rb), (*what, "port B's circles"))
        # every triangle is a flip of its side whose own vote agrees (l.180-181), drawn at the line (l.185-186)
        up = {(t, s) for t, s, _ in fl}
        check(all((t, -s) in up for t, s, _ in tri), (*what, "every triangle is a flip of its side"))
        check(np.all(ra["state"][ra["tri_up"]] == 1) and np.all(ra["state"][ra["tri_dn"]] == -1),
              (*what, "every triangle has its own bar's full vote"))


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_recorded_dv_counts(symbol, real):
    """The dv counts recorded (``RECORDED``), for both ports: a guard against either port, or the bars, changing
    (counts only, no profit or loss)."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        want = RECORDED[(symbol, tf, source)]
        for port in ("A", "B"):
            got = dv_counts(real.run(symbol, tf, source, port), b)
            check(got == want, (symbol, tf, source, port, "the dv counts", got))
        check(want[7] + want[8] + want[9] == want[0] and want[11] >= want[3] and want[12] >= want[4]
              and [sum(x) for x in want[13:]] == [want[3], want[4], want[1], want[2], want[5], want[6]],
              (symbol, tf, source, "the recorded counts add up"))


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_recorded_vs_h_dv_counts(symbol, real):
    """VS-H's dv counts (``VS_H``), both ports, with the first volume source (VS-H reads none; the third-opinion test
    shows it for each source)."""
    data = real.get(symbol)
    for tf in SERIES[symbol]:
        b = data.bars[tf]
        source = SOURCES[symbol][0]
        for port in ("A", "B"):
            got = vs_h_counts(real.run(symbol, tf, source, port, centre="hl2"), b)
            check(got == VS_H[(symbol, tf)], (symbol, tf, port, "VS-H's dv counts", got))


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_zero_volume_windows(symbol, real):
    """PREREG 6.7 / 3.5 Part 3: the bars whose ten-bar window holds no volume (``zero_volume_bars``) are the same in
    both ports, and exactly the bars that end a ten-bar stretch of a run of ten or more bars without volume; none is
    a dv bar or follows the first one; the centre is na exactly on them (from bar 9, both ports), the line never is
    (from bar 9), nor the vote (from bar 11). Which series have such runs, and when, is DATA.md's to print (the next
    test compares them with its list); nothing here names them."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        what = (symbol, tf, source)
        v = b.vols[source]
        zb = A.zero_volume_bars(v)
        check(zb.tolist() == B.zero_volume_bars(v), (*what, "the two ports' zero-volume windows"))
        check(zb.tolist() == [t for s, e in zero_runs(v) for t in range(s + 9, e + 1)],
              (*what, "the windows are those of the runs of ten or more bars without volume"))
        check(not b.dv[zb].any() and (zb.size == 0 or int(zb.max()) < first_dv(b)),
              (*what, "no zero-volume window on dv or after its first bar"))
        for port in ("A", "B"):
            r = real.run(symbol, tf, source, port)
            check((np.flatnonzero(np.isnan(r["vw"][9:])) + 9).tolist() == zb.tolist()
                  and not np.isnan(r["st"][9:]).any() and bool(np.isfinite(r["knn"][11:]).all()),
                  (*what, port, "the centre na exactly on those windows; the line and the vote never"))


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_zero_volume_runs_are_data_md_s(symbol, real):
    """The runs of ten or more bars without volume of every series here are exactly those that DATA.md part 1 lists
    (``data_zero_volume.csv``: per symbol, timeframe and volume source, the first bar's open and the last bar's close
    and the bars; PREREG 2.4, 3.5 Part 3, 6.7), where their dates are printed. Pass or fail only; skipped when that
    file is not written yet."""
    if not DATA_ZERO.exists():
        pytest.skip("DATA.md part 1's data_zero_volume.csv is not written yet")
    with DATA_ZERO.open(newline="", encoding="utf-8") as f:
        listed = list(csv.DictReader(f))
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        want = sorted((int(x["start_s"]), int(x["end_s"]), int(x["bars"])) for x in listed
                      if x["symbol"] == symbol and x["tf"] == tf and x["source"] == DATA_SOURCE[source])
        got = sorted((int(b.t[s]), int(b.tc[e]), e - s + 1) for s, e in zero_runs(b.vols[source]))
        check(got == want, (symbol, tf, source, "the zero-volume runs are DATA.md's"))


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_removing_later_bars_changes_no_earlier_value(symbol, real):
    """5.6's truncation check (no look-ahead), both ports, the script's readings: each series cut after its last bar
    that closes at or before each of ``CUTS`` (dv's start, and PREREG 7.5's look-ahead cuts 2024-01-01 and
    2026-11-01) gives, on every bar it keeps, the bits of the full series."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        v = b.vols[source]
        for cut in CUTS:
            k = int(np.searchsorted(b.tc, T3.s_of(cut), side="right"))
            check(0 < k < len(b.c), (symbol, tf, source, cut, "the cut lies inside the series"))
            part = (b.o[:k], b.h[:k], b.l[:k], b.c[:k], v[:k])
            for port, fn in (("A", A.vst), ("B", B.vst)):
                check_identical(safe(("port", port, symbol, tf, source, cut), fn, *part),
                                head(real.run(symbol, tf, source, port), k), symbol, tf, source, cut, port)


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_what_the_readings_change_here(symbol, real):
    """``porting/vst.md`` section 4, on every series, pass or fail. ``flip_band="previous"`` changes nothing at all;
    the readings of ``WARM_UP_ONLY`` and the EMA centre's SMA seed change something, but nothing on any bar from the
    first dv bar on; the plain WMA weights move last bits but no direction, label, state or signal; the oldest-first
    tie order leaves the line alone and moves states, circles and a few triangles on dv (``TIES_OLDEST``). On dv no
    close lies between its bar's final band and the previous bar's on the branch the direction tests (why
    ``flip_band="previous"`` cannot act there). The exact tests are never near a tie: no close equals a band, price
    never equals sT on dv, and no mixed vote of dv lies within 1e-12 of 0 or 1."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        r = real.run(symbol, tf, source, "A")
        what = (symbol, tf, source)
        k0, dv, c = first_dv(b), b.dv, b.c
        check(not differences(real.run(symbol, tf, source, "A", flip_band="previous"), r),
              (*what, "flip_band='previous' changes nothing"))
        for kw in WARM_UP_ONLY:
            q = real.run(symbol, tf, source, "A", **kw)
            check(differences(q, r) and not differences(tail(q, k0), tail(r, k0)),
                  (*what, kw, "a change, and none from the first dv bar on"))
        e1, e2 = (real.run(symbol, tf, source, "A", ma_src="EMA", ema_seed=s) for s in ("first", "sma"))
        check(differences(e2, e1) and not differences(tail(e2, k0), tail(e1, k0)),
              (*what, "the EMA centre's SMA seed: a change, and none from the first dv bar on"))
        plain = real.run(symbol, tf, source, "A", wma_weights="plain")
        check({"price", "vw"} <= set(differences(plain, r))
              and all(np.array_equal(plain[k], r[k]) for k in ("dir", "lab", "state") + EVENT_KEYS),
              (*what, "the plain WMA weights: last bits, and no direction, label, state or signal"))
        old = real.run(symbol, tf, source, "A", ties="oldest")
        got = ties_oldest_counts(old, r, dv)
        check(got == TIES_OLDEST[what], (*what, "ties='oldest': the dv counts", got))
        check(np.array_equal(old["dir"], r["dir"]) and same_floats(old["st"], r["st"]),
              (*what, "ties='oldest' leaves the line alone"))
        check(not between_bands(r, c)[dv].any(), (*what, "no close of dv between its bar's band and the previous one"))
        check(not np.any((c == r["lo"]) | (c == r["hi"])), (*what, "no close equals a band"))
        with np.errstate(invalid="ignore"):
            on_st = bool(np.any((r["price"] == r["st_wma"])[dv]))
            kn = r["knn"][dv]
            mixed = kn[(kn > 0) & (kn < 1)]
        check(not on_st, (*what, "price never equals sT on dv"))
        check(mixed.size and mixed.min() > 1e-12 and (1 - mixed).min() > 1e-12,
              (*what, "no mixed vote of dv within 1e-12 of 0 or 1"))


@pytest.mark.parametrize("symbol", MARKETS, scope="module")
def test_real_bars_third_opinion_vs_h_is_study_4s_supertrend(symbol, real):
    """A third opinion for the VS-H control (``centre="hl2"``, PREREG 6.7) on these bars: study 4's Supertrend port
    (``tradeiq3_ind_st``, Kivanc's script, reconciled on its own) run with its ``ta.supertrend``-like readings (the
    zero fallback, the ratchet with >=, the flip tested against this bar's band, a down start). Its direction rule is
    still Kivanc's (that port's docstring: ``ta.supertrend`` is approached, not reproduced), so the two agree only
    because no close of these bars lies where the two rules part. On these bars it gives VS-H's direction, in the
    opposite sign, on every bar, and its bands and line bit for bit from bar 10 (before it the two scripts' na
    conventions differ). As written (the previous band in the flip test, an up start) it has the same bands from bar
    10, and a different direction only before its own first flip. VS-H reads no volume: the same output with each
    volume source, ``wcv`` and ``wv`` aside."""
    from backtesting.research import tradeiq3_ind_st as ST
    combo = dict(nz_fallback="zero", ratchet_strict=False, flip_band="current", trend0=-1)
    data = real.get(symbol)
    for tf in SERIES[symbol]:
        b = data.bars[tf]
        what = (symbol, tf)
        bars = (b.o, b.h, b.l, b.c)
        h = safe(("port A, no volume",) + what, A.vst, *bars, None, centre="hl2")
        for source in SOURCES[symbol]:
            q = real.run(symbol, tf, source, "A", centre="hl2")
            check(not differences(h, {k: (h[k] if k in ("wcv", "wv") else x) for k, x in q.items()}),
                  (*what, source, "VS-H reads no volume"))
        s = safe(("tradeiq3_ind_st, ta.supertrend-like",) + what, ST.st, *bars, **combo)
        check(np.array_equal(h["dir"].astype(np.int64), -s["trend"].astype(np.int64)),
              (*what, "VS-H's direction is the ta.supertrend-like ST's on every bar"))
        check(all(same_floats(h[m][10:], s[t][10:]) for m, t in (("lo", "up"), ("hi", "dn"), ("st", "line"))),
              (*what, "VS-H's bands and line are the ta.supertrend-like ST's from bar 10"))
        w = safe(("tradeiq3_ind_st, as written",) + what, ST.st, *bars)
        apart = np.flatnonzero(h["dir"].astype(np.int64) != -w["trend"].astype(np.int64))
        flips = np.flatnonzero(w["trend"][1:] != w["trend"][:-1]) + 1
        check(apart.size and flips.size and int(apart.max()) < int(flips[0]),
              (*what, "ST as written has another direction only before its own first flip"))
        check(same_floats(h["lo"][10:], w["up"][10:]) and same_floats(h["hi"][10:], w["dn"][10:]),
              (*what, "ST as written has VS-H's bands from bar 10"))
