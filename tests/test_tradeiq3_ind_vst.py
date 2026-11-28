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
4. Real bars (skipped when the tick store is absent). XAUUSDm and BTCUSDm 1H / 4H / 1D from
   ``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)`` (study 2's loader: study 4's shim
   ``load3`` does not exist yet; PREREG 3.3 asks the reconciliation of record to run on it), from each data start
   (gold 2016-01-03, BTC 2018-01-01) to 2026-11-13 00:00 UTC, and nothing after it. Gold with its tick volume, BTC
   with the Binance volume (``Context.volume``) and with its tick volume (VS-T-TICK). Asserted:
   - every key identical under the defaults, under each shared reading and under the other ``maSrc`` options;
   - the event tables identical (flips, triangles, circles);
   - the event counts on ``dv`` (PREREG 3.1: the decision bars closing after 2021-01-01 00:00 whose fill comes before
     2026-11-13 00:00) equal to the values recorded at the reconciliation, for both ports. Counts only: no rule is run
     and no profit or loss is computed;
   - what the readings change on these bars (``porting/vst.md`` section 4 has the counts);
   - the zero-volume windows (Binance outages on BTC 1H, all before ``dv``) and where the centre is na;
   - cutting the bars at 2021-01-01 changes nothing before the cut, in either port;
   - a third opinion for VS-H: study 4's Supertrend port with its ``ta.supertrend``-like readings gives the same
     direction on every bar, and the same bands and line from bar 10.

Line numbers l.N are those of the plain-text copy of the owner's script (``textutil -convert txt -stdout "Volume
SuperTrend AI Indicator.rtf"``; third-party code, cited, never copied). Run with NUMBA_CACHE_DIR set (port A's loops
compile with ``cache=True``).
"""

from __future__ import annotations

import functools
import inspect
import itertools
import math
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.research import tradeiq3_ind_vst as A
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

SYMS = ("XAUUSDm", "BTCUSDm")
TFS = ("1H", "4H", "1D")
END = "2026-11-13"                                          # PREREG 3.3: nothing at or after it is loaded
DV = ("2021-01-01", END)                                    # PREREG 3.1: the window event counts may come from
YEARS = tuple(range(2021, 2027))
STARTS = {"XAUUSDm": "2016-01-01", "BTCUSDm": "2018-01-01"}  # tradeiq2_market.data_start (gold with its 2016 months)
SOURCES = {"XAUUSDm": ("tick",), "BTCUSDm": ("binance", "tick")}
REAL_CASES = [dict(centre="hl2"), dict(nz_fallback="raw"), dict(flip_band="previous"), dict(start_atr="current"),
              dict(wma_na="skip"), dict(wma_na="fill"), dict(wma_weights="plain"), dict(ties="oldest"),
              dict(na_distance="last"), dict(ma_src="SMA"), dict(ma_src="EMA"), dict(ma_src="EMA", ema_seed="sma"),
              dict(ma_src="RMA"), dict(ma_src="VWMA")]

# Recorded at the reconciliation (29 Nov 2026) on the study's bars, both ports equal. Per symbol, timeframe and volume
# source: the bars from the data start to 2026-11-13; the dv decision bars; then over dv: the flips up and down (dir
# turning -1 / +1, l.76-81), the buy and sell triangles (l.180-181), the bullish and bearish circles (l.178-179), the
# bars in each AI state (+1, -1, 0; l.146), the bars whose 3rd and 4th distances tie; and the buy and the sell
# triangles per decision year (the UTC year of the bar's close, a close at exactly 00:00 on 1 January counting for the
# year before) 2021 .. 2026 (2026 to 13 November). Counts only.
RECORDED = {
    ("XAUUSDm", "1H", "tick"): (63998, 34626, 359, 360, 66, 55, 263, 264, 17555, 15966, 1105, 19665,
                                  (8, 10, 11, 11, 19, 7), (10, 6, 11, 8, 9, 11)),
    ("XAUUSDm", "4H", "tick"): (17297, 9368, 95, 96, 17, 18, 64, 63, 4813, 4284, 271, 5221,
                                  (4, 4, 3, 3, 3, 0), (5, 4, 2, 2, 1, 4)),
    ("XAUUSDm", "1D", "tick"): (2796, 1512, 12, 12, 2, 3, 9, 9, 877, 599, 36, 875,
                                  (0, 0, 1, 0, 1, 0), (2, 1, 0, 0, 0, 0)),
    ("BTCUSDm", "1H", "binance"): (77495, 51235, 470, 471, 81, 77, 347, 347, 24819, 24938, 1478, 29160,
                                  (11, 12, 11, 22, 14, 11), (6, 15, 15, 16, 16, 9)),
    ("BTCUSDm", "1H", "tick"): (77495, 51235, 461, 462, 82, 73, 343, 347, 24705, 25059, 1471, 29223,
                                  (10, 11, 12, 22, 15, 12), (6, 16, 12, 16, 16, 7)),
    ("BTCUSDm", "4H", "binance"): (19390, 12815, 123, 124, 26, 25, 80, 77, 6126, 6365, 324, 7220,
                                  (4, 4, 4, 6, 3, 5), (1, 7, 2, 3, 5, 7)),
    ("BTCUSDm", "4H", "tick"): (19390, 12815, 123, 124, 26, 27, 79, 79, 6237, 6245, 333, 7269,
                                  (4, 4, 4, 6, 3, 5), (1, 7, 3, 3, 6, 7)),
    ("BTCUSDm", "1D", "binance"): (3233, 2136, 19, 20, 3, 5, 12, 14, 1114, 970, 52, 1195,
                                  (1, 0, 1, 1, 0, 0), (0, 4, 0, 0, 0, 1)),
    ("BTCUSDm", "1D", "tick"): (3233, 2136, 18, 19, 3, 3, 14, 15, 1124, 953, 59, 1232,
                                  (1, 0, 1, 1, 0, 0), (0, 2, 0, 0, 0, 1)),
}

# ties="oldest" (trap 9; PREREG reading 18's "ties go stably to the more recent bar"), over dv: the bars whose AI
# state changes, the triangles and the circles not shared with the script's order (bars where either signal differs)
TIES_OLDEST = {
    ("XAUUSDm", "1H", "tick"): (759, 8, 302), ("XAUUSDm", "4H", "tick"): (210, 1, 91),
    ("XAUUSDm", "1D", "tick"): (32, 0, 10), ("BTCUSDm", "1H", "binance"): (1040, 17, 392),
    ("BTCUSDm", "1H", "tick"): (1076, 11, 396), ("BTCUSDm", "4H", "binance"): (172, 1, 65),
    ("BTCUSDm", "4H", "tick"): (207, 3, 79), ("BTCUSDm", "1D", "binance"): (26, 0, 12),
    ("BTCUSDm", "1D", "tick"): (23, 0, 15),
}
# readings that change nothing from a bar in the warm-up on (the bar from which every key is the same)
WARM_UP_ONLY = ((dict(nz_fallback="raw"), 9), (dict(start_atr="current"), 136), (dict(wma_na="skip"), 111),
                (dict(wma_na="fill"), 111), (dict(na_distance="last"), 10))

# The runs of 10 or more bars without volume (bar open times, UTC): Binance's outages on BTC 1H, before dv
ZERO_RUNS = {("BTCUSDm", "1H", "binance"): [("2018-02-08 01:00", "2018-02-09 08:00"),
                                             ("2018-06-26 02:00", "2018-06-26 11:00"),
                                             ("2019-05-15 03:00", "2019-05-15 12:00")]}


def dv_counts(r, b) -> tuple:
    """The recorded tuple of one output (``RECORDED``)."""
    d, dv, yr = r["dir"], b.dv, year_of(b.tc)
    up = np.r_[False, (d[1:] == -1) & (d[:-1] == 1)]
    dn = np.r_[False, (d[1:] == 1) & (d[:-1] == -1)]
    s = r["state"]
    return (len(b.c), int(dv.sum()), int((up & dv).sum()), int((dn & dv).sum()), int((r["tri_up"] & dv).sum()),
            int((r["tri_dn"] & dv).sum()), int((r["start_up"] & dv).sum()), int((r["start_dn"] & dv).sum()),
            int(((s == 1) & dv).sum()), int(((s == -1) & dv).sum()), int(((s == 0) & dv).sum()),
            int((r["tie"] & dv).sum()), tuple(int((r["tri_up"] & dv & (yr == y)).sum()) for y in YEARS),
            tuple(int((r["tri_dn"] & dv & (yr == y)).sum()) for y in YEARS))


@pytest.fixture(scope="module")
def real():
    """Per symbol, the 1H / 4H / 1D bars from the data start to 2026-11-13 00:00 UTC (exclusive), from
    ``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``, with the dv decision mask, the
    tick volume and (BTC) the Binance volume; the M1 bars are released at once (one symbol's in memory at a time).
    ``run(symbol, tf, source, port, **kw)`` caches the ports' outputs (port A's keywords)."""
    from backtesting.data import store
    from backtesting.research import tradeiq2_market as M2
    from backtesting.research import tradeiq_market as TM
    cache, outs = {}, {}

    def get(symbol):
        if symbol not in cache:
            for other in list(cache):                         # one symbol's bars and outputs at a time
                del cache[other]
                for key in [k for k in outs if k[0] == other]:
                    del outs[key]
            start = M2.data_start(symbol)
            months = set(store.available_months(symbol))
            if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                pytest.skip(f"the tick store of {symbol} is not on this machine")
            try:
                mk = M2.load(symbol, end=END)
            except M2.HoldOutError as e:                       # study 2 not frozen on this machine
                pytest.skip(str(e))
            n_m1, m1_last = len(mk.t), int(mk.t[-1])
            iz = int(np.searchsorted(mk.t, TM.s_of(DV[1]), side="left"))
            ctx = M2.Context(mk)
            rows = {}
            for tf in TFS:
                bb = ctx.bars(tf)
                vols = {"tick": np.array(bb.vol, np.float64)}
                if symbol.startswith("BTC"):
                    try:
                        vols["binance"] = np.array(ctx.volume(tf), np.float64)
                    except FileNotFoundError as e:             # the klines are not on this machine
                        pytest.skip(f"the Binance klines are not on this machine: {e}")
                rows[tf] = NS(t=bb.t.copy(), tc=bb.tc.copy(), o=bb.o.copy(), h=bb.h.copy(), l=bb.l.copy(),
                              c=bb.c.copy(), complete=bb.complete.copy(), vols=vols,
                              dv=(bb.tc > TM.s_of(DV[0])) & (bb.ex < iz))
            del ctx, mk
            cache[symbol] = NS(start=start, n_m1=n_m1, m1_last=m1_last, iz=iz, bars=rows, TM=TM)
        return cache[symbol]

    def run(symbol, tf, source, port, **kw):
        """One port's output (port A's keywords); only the defaults' outputs are kept (about 13 MB each on 1H)."""
        key = (symbol, tf, source, port)
        if kw or key not in outs:
            b = get(symbol).bars[tf]
            v = b.vols[source]
            r = A.vst(b.o, b.h, b.l, b.c, v, **kw) if port == "A" else B.vst(b.o, b.h, b.l, b.c, v, **to_b(kw))
            if kw:
                return r
            outs[key] = r
        return outs[key]

    return NS(get=get, run=run)


def series(symbol, data):
    for tf in TFS:
        for source in SOURCES[symbol]:
            yield tf, source, data.bars[tf]


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_from_the_data_start_and_nothing_after_the_end(symbol, real):
    data = real.get(symbol)
    TM = data.TM
    z = TM.s_of(END)
    assert data.start == STARTS[symbol] and data.m1_last + 60 <= z and data.iz == data.n_m1
    for tf, b in data.bars.items():
        assert bool(b.complete.all()) and int(b.tc[-1]) <= z and np.isfinite(b.c).all(), tf
        assert TM.s_of(data.start) <= int(b.t[0]) < TM.s_of(data.start) + 3 * 86400, tf
        assert int(b.tc[b.dv][0]) > TM.s_of(DV[0]) and int(b.tc[b.dv][-1]) <= z, tf
        for source, v in b.vols.items():
            assert len(v) == len(b.c) and np.isfinite(v).all() and (v >= 0).all(), (tf, source)
        if symbol.startswith("BTC"):
            assert not np.array_equal(b.vols["binance"], b.vols["tick"]), tf


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_every_key_bit_for_bit(symbol, real):
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        ra, rb = real.run(symbol, tf, source, "A"), real.run(symbol, tf, source, "B")
        assert_identical(ra, rb, symbol, tf, source)
        assert (np.r_[False, ra["dir"][1:] != ra["dir"][:-1]] & b.dv).sum() >= 20, (symbol, tf, source)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_every_reading_and_centre_bit_for_bit(symbol, real):
    """Each shared reading alone (VS-H's hl2 centre included) and the other ``maSrc`` options (l.39; the spec's
    sensitivity centres, EMA with both seeds)."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        for kw in REAL_CASES:
            assert_identical(real.run(symbol, tf, source, "A", **kw), real.run(symbol, tf, source, "B", **kw),
                             symbol, tf, source, kw)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_event_tables_are_identical(symbol, real):
    """The flips (bar, new dir, the line's bits, open time), and port B's own event tables (``flips``, ``triangles``,
    ``circles``) against the same tables built from port A's arrays."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        ra, rb = real.run(symbol, tf, source, "A"), real.run(symbol, tf, source, "B")
        assert flip_rows(ra, b.t) == flip_rows(rb, b.t), (symbol, tf, source)
        d = ra["dir"]
        fl = [(int(t), int(d[t]), float(ra["st"][t])) for t in np.flatnonzero(d[1:] != d[:-1]) + 1]
        assert fl == B.flips(rb), (symbol, tf, source)
        tri = [(int(t), 1 if ra["tri_up"][t] else -1, float(ra["st"][t]))
               for t in np.flatnonzero(ra["tri_up"] | ra["tri_dn"])]
        assert tri == B.triangles(rb), (symbol, tf, source)
        cir = [(int(t), 1 if ra["start_up"][t] else -1) for t in np.flatnonzero(ra["start_up"] | ra["start_dn"])]
        assert cir == B.circles(rb), (symbol, tf, source)
        # every triangle is a flip of its side whose own vote agrees (l.180-181), drawn at the line (l.185-186)
        up = {(t, s) for t, s, _ in fl}
        assert all((t, -s) in up for t, s, _ in tri), (symbol, tf, source)
        assert np.all(ra["state"][ra["tri_up"]] == 1) and np.all(ra["state"][ra["tri_dn"]] == -1)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_recorded_dv_counts(symbol, real):
    """The dv counts recorded at the reconciliation, for both ports: a guard against either port changing (counts, no
    profit or loss)."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        want = RECORDED[(symbol, tf, source)]
        for port in ("A", "B"):
            got = dv_counts(real.run(symbol, tf, source, port), b)
            assert got == want, (symbol, tf, source, port, got)
        assert sum(want[12]) == want[4] and sum(want[13]) == want[5]
        assert want[8] + want[9] + want[10] == want[1]


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_zero_volume_windows(symbol, real):
    """PREREG 6.7 / 3.5 Part 3: the runs of ten or more bars without volume are Binance's three outages on BTC 1H, all
    before dv; the centre is na exactly on the bars whose window lies inside one (both ports), the line never is."""
    data = real.get(symbol)
    TM = data.TM
    for tf, source, b in series(symbol, data):
        v = b.vols[source]
        zb = A.zero_volume_bars(v)
        assert zb.tolist() == B.zero_volume_bars(v), (tf, source)
        runs = []
        i = 0
        while i < len(v):
            if v[i] == 0.0:
                s = i
                while i < len(v) and v[i] == 0.0:
                    i += 1
                if i - s >= 10:
                    runs.append((str(TM.utc(int(b.t[s])))[:16], str(TM.utc(int(b.t[i - 1])))[:16]))
            else:
                i += 1
        assert runs == ZERO_RUNS.get((symbol, tf, source), []), (tf, source, runs)
        assert not b.dv[zb].any(), (tf, source)                        # none inside dv
        for port in ("A", "B"):
            r = real.run(symbol, tf, source, port)
            assert (np.flatnonzero(np.isnan(r["vw"][9:])) + 9).tolist() == zb.tolist(), (tf, source, port)
            assert not np.isnan(r["st"][9:]).any() and np.isfinite(r["knn"][11:]).all(), (tf, source, port)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_a_cut_at_the_window_start_changes_nothing_before_it(symbol, real):
    """No look-ahead: both ports on the bars up to the last one closing by 2021-01-01 give the full run's values."""
    data = real.get(symbol)
    TM = data.TM
    for tf, source, b in series(symbol, data):
        k = int(np.searchsorted(b.tc, TM.s_of(DV[0]), side="right"))
        v = b.vols[source]
        ra, rb = A.vst(b.o[:k], b.h[:k], b.l[:k], b.c[:k], v[:k]), B.vst(b.o[:k], b.h[:k], b.l[:k], b.c[:k], v[:k])
        assert_identical(ra, rb, tf, source)
        full = real.run(symbol, tf, source, "A")
        assert_identical(ra, {key: x[:k] for key, x in full.items()}, tf, source)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_what_the_readings_change_here(symbol, real):
    """``porting/vst.md`` section 4. On these bars no close lies between its bar's final band and the previous bar's
    on the branch the direction tests, so ``flip_band="previous"`` changes nothing at all; four readings change only
    the warm-up (``WARM_UP_ONLY``); the EMA centre's SMA seed changes nothing from bar 273; the plain WMA weights move
    last bits but no direction, label, state or signal; the oldest-first tie order moves states, circles and a few
    triangles on dv (``TIES_OLDEST``). The exact tests are never near a tie: no close equals the band it is tested
    against, price never equals sT on dv, and no mixed vote is within 1e-12 of 0 or 1."""
    data = real.get(symbol)
    for tf, source, b in series(symbol, data):
        r = real.run(symbol, tf, source, "A")
        what = (symbol, tf, source)
        assert not differences(real.run(symbol, tf, source, "A", flip_band="previous"), r), what
        for kw, first in WARM_UP_ONLY:
            q = real.run(symbol, tf, source, "A", **kw)
            assert differences(q, r), (what, kw)
            assert not differences({k: x[first:] for k, x in q.items()}, {k: x[first:] for k, x in r.items()}), \
                (what, kw)
        e1, e2 = (real.run(symbol, tf, source, "A", ma_src="EMA", ema_seed=s) for s in ("first", "sma"))
        assert differences(e2, e1) and not differences({k: x[273:] for k, x in e2.items()},
                                                       {k: x[273:] for k, x in e1.items()}), what
        plain = real.run(symbol, tf, source, "A", wma_weights="plain")
        assert {"price", "vw"} <= set(differences(plain, r)), what
        for k in ("dir", "lab", "state") + EVENT_KEYS:
            assert np.array_equal(plain[k], r[k]), (what, k)
        old = real.run(symbol, tf, source, "A", ties="oldest")
        dv = b.dv
        got = (int(((old["state"] != r["state"]) & dv).sum()),
               int(((old["tri_up"] != r["tri_up"]) & dv).sum() + ((old["tri_dn"] != r["tri_dn"]) & dv).sum()),
               int(((old["start_up"] != r["start_up"]) & dv).sum() + ((old["start_dn"] != r["start_dn"]) & dv).sum()))
        assert got == TIES_OLDEST[what], (what, got)
        assert np.array_equal(old["dir"], r["dir"]) and same_floats(old["st"], r["st"]), what   # the line is not read
        # the branch l.78 takes on each dv bar, and the band its test reads (this bar's) against the previous bar's
        c = b.c
        p_lo, p_hi = np.r_[0.0, r["lo"][:-1]], np.r_[0.0, r["hi"][:-1]]
        up_branch = np.r_[False, r["st"][:-1] == r["hi"][:-1]]
        between = np.where(up_branch, (c > r["hi"]) != (c > p_hi), (c < r["lo"]) != (c < p_lo))
        assert not between[dv].any(), what                            # why flip_band="previous" changes nothing
        # how close the data come to the exact tests: never on a tie
        assert not np.any((c == r["lo"]) | (c == r["hi"])), what
        with np.errstate(invalid="ignore"):
            assert not np.any((r["price"] == r["st_wma"])[dv]), what
            kn = r["knn"][dv]
            mixed = kn[(kn > 0) & (kn < 1)]
            assert mixed.size and mixed.min() > 1e-12 and (1 - mixed).min() > 1e-12, what


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_third_opinion_vs_h_is_study_4s_supertrend(symbol, real):
    """A third opinion for the VS-H control (``centre="hl2"``, PREREG 6.7) on these bars: study 4's Supertrend port
    (``tradeiq3_ind_st``, Kivanc's script, reconciled on its own) run with its ``ta.supertrend``-like readings (the
    zero fallback, the ratchet with >=, the flip tested against this bar's band, a down start). Its direction rule is
    still Kivanc's (that port's docstring: ``ta.supertrend`` is approached, not reproduced), so the two agree only
    because no close of these bars lies where the two rules part. On these bars it gives VS-H's direction, in the
    opposite sign, on every bar, and its bands and line bit for bit from bar 10 (before it the two scripts' na
    conventions differ). As written (the previous band in the flip test, an up start) it has the same bands from bar
    10 and a different direction only before bar 40. VS-H reads no volume, so this holds for both BTC volumes."""
    from backtesting.research import tradeiq3_ind_st as ST
    combo = dict(nz_fallback="zero", ratchet_strict=False, flip_band="current", trend0=-1)
    data = real.get(symbol)
    for tf in TFS:
        b = data.bars[tf]
        h = A.vst(b.o, b.h, b.l, b.c, None, centre="hl2")
        assert not differences({k: x for k, x in h.items()},
                               {k: (h[k] if k in ("wcv", "wv") else x)
                                for k, x in real.run(symbol, tf, SOURCES[symbol][0], "A", centre="hl2").items()})
        s = ST.st(b.o, b.h, b.l, b.c, **combo)
        assert np.array_equal(h["dir"].astype(np.int64), -s["trend"].astype(np.int64)), (symbol, tf)
        for mine, theirs in (("lo", "up"), ("hi", "dn"), ("st", "line")):
            assert same_floats(h[mine][10:], s[theirs][10:]), (symbol, tf, mine)
        w = ST.st(b.o, b.h, b.l, b.c)
        apart = np.flatnonzero(h["dir"].astype(np.int64) != -w["trend"].astype(np.int64))
        assert apart.size and apart[-1] < 40, (symbol, tf)                # only the start differs
        assert same_floats(h["lo"][10:], w["up"][10:]) and same_floats(h["hi"][10:], w["dn"][10:]), (symbol, tf)
