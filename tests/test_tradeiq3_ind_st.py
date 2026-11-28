"""
Supertrend (KivancOzbilgic, Pine v4; study 4, ``backtest_results/tradeiq_supertrend/PREREG.md`` section 6.1): the
reconciliation of its two independent ports. The notes for readers are
``backtest_results/tradeiq_supertrend/porting/st.md``.

* Port A, ``backtesting/research/tradeiq3_ind_st.py``: the production port (numpy and one numba loop); its own tests
  are ``test_tradeiq3_ind_st_a.py``.
* Port B, ``tests/tradeiq3_oracle_st.py``: the oracle, a bar-by-bar transcription in plain Python with one object per
  Pine call site; its own tests are ``test_tradeiq3_ind_st_b.py``.

"Identical" means: the keys of the contract in the same order, the same dtypes and shapes; floats compared by their 64
bits (so +0.0 and -0.0 differ, and a NaN must sit on the same bar with the same bits); int8 and bool exactly. No
tolerance anywhere. The two ports name the readings differently (``READING_NAMES`` maps port A's keywords onto port
B's); port B also has five switches that are misreadings, not readings of the script (``B_ONLY``).

0. The contract: the keys, the dtypes, the script's inputs and their defaults (l.4-7), the readings and their
   defaults, and the refusals, alike in both ports.
1. The one mismatch the reconciliation found, by hand: two zeros of opposite signs in l.14's ``max`` and l.17's
   ``min``. Prices of exactly zero only; never on the study's bars. Both ports were wrong, in mirror cases.
2. Synthetic bars: hand paths that exercise every reading (a close between the two levels of l.20, a 7-ATR first band
   bar, flat runs with zero ranges, a walk of exact ties, prices crossing zero); random walks (fine and coarse
   grids, trends, flat runs, gaps) with random inputs and readings; every combination of the eight shared readings;
   series cut to 0-30 bars; NaN and other volumes; magnitudes beyond any chart. Port B's misreading switches equal
   port A's own test transcription of the same misreadings.
3. Real bars (skipped when the tick store is absent). XAUUSDm and BTCUSDm 1H / 4H / 1D from
   ``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``: from each data start (gold
   2016-01-03, BTC 2018-01-01) to 2026-11-13 00:00 UTC, and nothing after it. Asserted:
   - every key identical with the defaults, with each shared reading, their ``ta.supertrend``-like combination and
     ``change_atr=False``; ``v`` never read (tick volume, and BTC's Binance volume from ``Context.volume``);
   - the event table identical (bar, times, side, close, the line, the level the close crossed);
   - the event counts on ``dv`` (PREREG 3.1: 2021-01-01 -> 2026-11-13; the harness's decision bars, which close
     after the start and fill before the end) equal to the values recorded at the reconciliation, for both ports.
     Counts only: no rule is run and no profit or loss is computed;
   - the readings that change nothing on these bars change nothing (no close ever sits exactly on, or between, the
     levels l.14 / l.17 / l.20 compare it with);
   - the third opinion ``external._supertrend`` has the same flip bars from bar 10 on;
   - cutting the bars at 2021-01-01 changes nothing before the cut.

Line numbers l. are those of the plain-text copy of the owner's script (``textutil -convert txt -stdout "Supertrend
Indicator.rtf"``; third-party code, cited, never copied).
"""

from __future__ import annotations

import inspect
import itertools
import math
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.research import external as X
from backtesting.research import tradeiq3_ind_st as A
from backtesting.research import tradeiq_market as TM

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_st as B  # noqa: E402
import test_tradeiq3_ind_st_a as TA  # noqa: E402   (port A's own transcription, for the misreadings it models)

NAN = math.nan
DTYPES = {**{k: np.float64 for k in A.FLOAT_KEYS}, "trend": np.int8, "buy": np.bool_, "sell": np.bool_,
          "change": np.bool_}
INPUTS = {"periods": 10, "src": "hl2", "multiplier": 3.0, "change_atr": True}       # l.4-7
READING_NAMES = {                  # port A's keyword -> (port B's keyword, {port A's value: port B's value})
    "sma_tr0": ("sma_tr", {"na": "var", "hl": "true"}),                  # trap 1
    "nz_fallback": ("nz_fallback", {"raw": "raw", "zero": "zero"}),      # traps 4c, 6
    "prev_band": ("prev_band", {"final": "final", "raw": "raw"}),        # trap 5
    "ratchet_strict": ("ratchet_strict", {True: True, False: False}),    # traps 4b, 7
    "flip_band": ("flip_band", {"previous": "prev", "current": "current"}),   # trap 4a
    "flip_strict": ("flip_strict", {True: True, False: False}),          # trap 7
    "trend0": ("trend_start", {1: 1, -1: -1}),                           # trap 8
    "change_bar0": ("change_bar0", {False: False, True: True}),          # trap 13
}
ALTERNATIVES = {"sma_tr0": "hl", "nz_fallback": "zero", "prev_band": "raw", "ratchet_strict": False,
                "flip_band": "current", "flip_strict": False, "trend0": -1, "change_bar0": True}
B_ONLY = ("atr_ma", "trend_up", "bands", "fused", "precision")     # port B's misreadings (traps 2, 3, 9, 10, 11)
COMBO = dict(nz_fallback="zero", ratchet_strict=False, flip_band="current", trend0=-1)   # ta.supertrend's, roughly


def b_kw(kw: dict) -> dict:
    """Port A's keywords as port B's (the script's inputs have the same names in both)."""
    out = {}
    for k, v in kw.items():
        if k in READING_NAMES:
            name, values = READING_NAMES[k]
            out[name] = values[v]
        else:
            out[k] = v
    return out


def both(o, h, l, c, v=None, **kw):
    return A.st(o, h, l, c, v, **kw), B.st(o, h, l, c, v, **b_kw(kw))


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


# ───────────────────────────── synthetic bars ─────────────────────────────

def bars_of(rows):
    """[o, h, l, c] from rows of (high, low, close); the open is the previous close (bar 0: its own close)."""
    h, lo, c = (np.array([r[i] for r in rows], np.float64) for i in range(3))
    return [np.r_[c[:1], c[:-1]], h, lo, c]


def mirror(b):
    """The price mirror 200 - x (high and low swap): exact on these bars; run it with ``trend0=-1``."""
    o, h, lo, c = b
    return [200.0 - o, 200.0 - lo, 200.0 - h, 200.0 - c]


CALM = (101.0, 99.0, 100.0)        # with periods 4 and multiplier 1: TR = ATR = 2, up 98, dn 102


def between_levels():
    """P = 4, M = 1. Bar 8 (111 / 101, close 101.5) lifts the lower band to 101.75 (its raw band, above up1 = 98, the
    previous close 100 being above 98): its close lies between up1 and this bar's band. l.20 tests up1, so the script
    keeps the up trend and sells on bar 9 (close 100 < 101.75); the current-band reading (``ta.supertrend``'s) sells
    on bar 8. The mirror, run with ``trend0=-1``, gives the same for a buy."""
    return bars_of([CALM] * 8 + [(111.0, 101.0, 101.5)] + [CALM] * 3 + [(99.0, 89.0, 98.5)] + [CALM] * 3)


def wide_first_band_bar():
    """The defaults (P = 10, M = 3). Bars 0-8 are 1 wide around 100; bar 9, the first bar with an ATR, spans 90-111
    and closes at its low 90: about 7 ATR, so the close is below the bar's own raw lower band, the value l.13 falls
    back to when the previous band is na. The script sells on bar 9; with the fallback 0 the test is 90 < 0 and the
    sell waits."""
    return bars_of([(100.5, 99.5, 100.0)] * 9 + [(111.0, 90.0, 90.0), (91.0, 89.0, 90.0), (91.0, 89.0, 90.5)])


def flat_runs():
    """Runs of bars with high = low = close = the previous close: true ranges of 0. With P = 1 the ATR is 0 there (and
    with the SMA ATR from the P-th flat bar on), so both bands sit exactly on the price: the closes tie with the
    levels of l.14, l.17 and l.20 on every bar of the run."""
    return bars_of([(101.0, 99.0, 100.0), (102.0, 100.0, 101.0)] + [(101.0, 101.0, 101.0)] * 6 +
                   [(101.5, 100.5, 101.25)] + [(101.25, 101.25, 101.25)] * 4 + [(100.0, 99.0, 99.5)] +
                   [(99.5, 99.5, 99.5)] * 4)


def tie_walk(n, seed, p0=100.0):
    """Bars exactly 1 wide on a 0.5 grid, each containing the previous close: every true range is 1, so with P = 4
    the ATR is exactly 1, the bands sit on the grid (M = 0.5), and closes land exactly on them on many bars."""
    rng = np.random.default_rng(seed)
    mid, c = np.empty(n), np.empty(n)
    for t in range(n):
        mid[t] = p0 if t == 0 else c[t - 1] + 0.5 * float(rng.integers(-1, 2))
        c[t] = mid[t] + 0.5 * float(rng.integers(-1, 2))
    return [np.r_[c[:1], c[:-1]], mid + 0.5, mid - 0.5, c]


def zero_crossing(n, seed):
    """A walk around 0 on a 0.5 grid, with exact zeros of both signs (``np.round`` of a small negative number is
    -0.0), and its negation. Prices of a chart are positive: these bars are beyond the study's, for the signed
    zeros of l.14 / l.17 only."""
    rng = np.random.default_rng(seed)
    c = np.round(np.cumsum(rng.normal(0.0, 0.6, n)) / 0.5) * 0.5
    o = np.r_[c[:1], c[:-1]]
    h = np.maximum(o, c) + 0.5 * (rng.random(n) < 0.5)
    lo = np.minimum(o, c) - 0.5 * (rng.random(n) < 0.5)
    return [o, h, lo, c], [-o, -lo, -h, -c]


def walk(rng, n, kind, grid=None, p0=1500.0, vol=2.0):
    """Random bars: a plain walk, alternating trends, flat runs (most bars unchanged and no wicks: zero ranges), or
    gaps (the open away from the previous close and jumps of the close); optionally rounded to a price grid."""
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


def random_case(rng):
    """Random bars and random inputs: the script's (l.4-7: any length, any source, multipliers on its 0.1 step and
    others, zero and negative included: the input has no bounds) and random readings."""
    n = int(rng.choice([0, 1, 2, 3, 5, 9, 10, 11, 12, 30, 60, 200, 600, 1500]))
    kind = str(rng.choice(["walk", "trend", "flat", "gaps", "tie"]))
    if kind == "tie":
        b = tie_walk(n, int(rng.integers(1 << 30)))
    else:
        grid = rng.choice([0.0, 0.01, 0.25, 0.5, 1.0])
        b = walk(rng, n, kind, float(grid), float(rng.choice([1500.0, 30000.0, 100.0, 1.0])),
                 float(rng.choice([0.001, 0.5, 2.0, 100.0])))
    kw = dict(periods=int(rng.choice([1, 2, 3, 4, 5, 7, 8, 10, 14, 16, 20, 50, 100])), src=str(rng.choice(A.SOURCES)),
              multiplier=float(rng.choice([0.0, 0.1, 0.5, 1.0, 1.5, 2.0, 2.7, 3.0, 4.0, 10.0, -1.0, -3.0])),
              change_atr=bool(rng.random() < 0.7))
    for k, alt in ALTERNATIVES.items():
        if rng.random() < 0.25:
            kw[k] = alt
    return b, kw


HAND = {                           # hand path -> (bars, the script's inputs, the trend start)
    "between": (between_levels(), dict(periods=4, multiplier=1.0), 1),
    "between mirrored": (mirror(between_levels()), dict(periods=4, multiplier=1.0), -1),
    "wide first band bar": (wide_first_band_bar(), {}, 1),
    "flat runs, P 1": (flat_runs(), dict(periods=1), 1),
    "flat runs, SMA P 2": (flat_runs(), dict(periods=2, change_atr=False), 1),
    "tie walk": (tie_walk(400, 7), dict(periods=4, multiplier=0.5), 1),
}


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_the_contract_is_the_same_in_both_ports():
    assert A.KEYS == B.KEYS == ("atr2", "atr", "up", "dn", "up1", "dn1", "trend", "line", "buy", "sell", "change")
    pa, pb = inspect.signature(A.st).parameters, inspect.signature(B.st).parameters
    assert list(pa)[:5] == list(pb)[:5] == ["o", "h", "l", "c", "v"]
    assert pa["v"].default is None and pb["v"].default is None
    for k, want in INPUTS.items():                                     # the script's inputs and their defaults
        assert pa[k].default == pb[k].default == want, k
    # the readings: port A's eight are port B's under other names, with the script's value as the default of each
    assert set(A.READINGS) == set(READING_NAMES) == set(ALTERNATIVES)
    assert set(B.READINGS) == {name for name, _ in READING_NAMES.values()} | set(B_ONLY)
    for k, (name, values) in READING_NAMES.items():
        assert pa[k].default == A.READINGS[k] and values[A.READINGS[k]] == B.READINGS[name][0] == pb[name].default, k
        assert set(values.values()) == set(B.READINGS[name]) and ALTERNATIVES[k] != A.READINGS[k], k
    for k in B_ONLY:                                                   # port B's misreadings default to the script
        assert pb[k].default == B.READINGS[k][0]
    o, h, lo, c = walk(np.random.default_rng(1), 300, "walk")
    for r in both(o, h, lo, c):
        assert tuple(r) == A.KEYS and all(r[k].dtype == DTYPES[k] and r[k].shape == (300,) for k in A.KEYS)
    for n in (0, 1, 2):
        ra, rb = both(o[:n], h[:n], lo[:n], c[:n])
        assert_identical(ra, rb, n)


def test_the_two_ports_refuse_alike():
    """Bad bars (unequal lengths, 2-D, a non-finite price, a volume of another length) and bad inputs raise
    ValueError in both ports; the display-only inputs (l.8-9) are not accepted (TypeError)."""
    o, h, lo, c = walk(np.random.default_rng(2), 100, "walk")
    bad_c = c.copy()
    bad_c[40] = NAN
    inf_h = h.copy()
    inf_h[7] = math.inf
    for args, kw in (((o, h, lo, c[:-1]), {}), ((o, h, lo, bad_c), {}), ((o, inf_h, lo, c), {}),
                     ((o, h, np.vstack([lo, lo]), c), {}), ((o, h, lo, c), dict(v=np.ones(99)))):
        with pytest.raises(ValueError):
            A.st(*args, **kw)
        with pytest.raises(ValueError):
            B.st(*args, **kw)
    for k, bad in (("periods", 0), ("periods", 1.5), ("periods", True), ("multiplier", NAN), ("multiplier", math.inf),
                   ("multiplier", "3"), ("src", "HL2"), ("change_atr", 1), ("trend0", 0), ("flip_band", "next"),
                   ("ratchet_strict", 1)):
        with pytest.raises(ValueError):
            A.st(o, h, lo, c, **{k: bad})
        with pytest.raises(ValueError):                         # the same bad value under port B's name
            B.st(o, h, lo, c, **{READING_NAMES[k][0] if k in READING_NAMES else k: bad})
    for display_only in ("showsignals", "highlighting"):
        with pytest.raises(TypeError):
            A.st(o, h, lo, c, **{display_only: True})
        with pytest.raises(TypeError):
            B.st(o, h, lo, c, **{display_only: True})


# ───────────────────────────── 1. the mismatch, by hand ─────────────────────────────

def test_mismatch_max_and_min_of_two_zeros_do_not_depend_on_the_order():
    """l.14's ``max`` of the raw band and ``up1``, and l.17's ``min`` of the raw band and ``dn1``. When the two
    operands are equal their bits can still differ: +0.0 and -0.0. Before the reconciliation port A returned the SECOND
    operand on a tie (``a > b ? a : b``) and port B the FIRST (``a >= b ? a : b``), so each gave the sign of a
    different operand. Pine's ``max`` / ``min`` are "the greatest / least of" their arguments, which does not depend
    on their order; the order-free rule that returns an operand is IEEE 754-2019's ``maximum`` / ``minimum`` (-0.0
    below +0.0), which is also what JavaScript's and Java's ``Math.max`` / ``Math.min`` do. Both ports now follow it.
    It needs prices of exactly zero: never on our bars.

    The lower band: P = 1, M = 0 and the source ``low`` (lows -0.0, +0.0, -0.0, -0.0; highs and closes 1), so the raw
    band is the low with its sign (``low - (0 * atr)`` keeps -0.0) and every previous close (1) is above the band:
      bar 0: no ratchet (close[1] is na): up = -0.0;
      bar 1: max(+0.0, -0.0) = +0.0   (port A gave -0.0);
      bar 2: max(-0.0, +0.0) = +0.0   (port B gave -0.0).
    The upper band, the mirror: P = 1, M = -0.0 (so the product is -0.0 and ``high + (-0.0)`` keeps the high's sign),
    the source ``high`` (highs +0.0, -0.0, +0.0, +0.0; lows and closes -1, below the band):
      bar 1: min(-0.0, +0.0) = -0.0   (port A gave +0.0);
      bar 2: min(+0.0, -0.0) = -0.0   (port B gave +0.0)."""
    z = -0.0
    sign = lambda x: [math.copysign(1.0, float(v)) for v in x]           # noqa: E731
    one = np.ones(4)
    lows = np.array([z, 0.0, z, z])
    for r in both(one, one, lows, one, periods=1, multiplier=0.0, src="low"):
        assert r["atr"].tolist() == [1.0] * 4 and r["up"].tolist() == [0.0] * 4
        assert sign(r["up"]) == [-1.0, 1.0, 1.0, 1.0] and sign(r["up1"]) == [-1.0, -1.0, 1.0, 1.0]
        assert sign(r["line"]) == sign(r["up"]) and r["trend"].tolist() == [1] * 4 and not r["change"].any()
    assert_identical(*both(one, one, lows, one, periods=1, multiplier=0.0, src="low"))
    highs = np.array([0.0, z, 0.0, 0.0])
    for r in both(-one, highs, -one, -one, periods=1, multiplier=-0.0, src="high"):
        assert r["dn"].tolist() == [0.0] * 4
        assert sign(r["dn"]) == [1.0, -1.0, -1.0, -1.0] and sign(r["dn1"]) == [1.0, 1.0, -1.0, -1.0]
    assert_identical(*both(-one, highs, -one, -one, periods=1, multiplier=-0.0, src="high"))
    # the two old tie rules, and where each one left the order-free rule
    old_a, old_b = (lambda a, b: a if a > b else b), (lambda a, b: a if a >= b else b)
    assert sign([old_a(0.0, z), old_b(z, 0.0)]) == [-1.0, -1.0] and sign([B.pmax(0.0, z), B.pmax(z, 0.0)]) == [1.0, 1.0]
    assert sign([B.pmin(0.0, z), B.pmin(z, 0.0)]) == [-1.0, -1.0]
    assert sign([A._max(0.0, z), A._max(z, 0.0), A._min(0.0, z), A._min(z, 0.0)]) == [1.0, 1.0, -1.0, -1.0]


@pytest.mark.parametrize("seed", range(4))
def test_prices_crossing_zero_bit_for_bit(seed):
    """Random walks through 0 with zeros of both signs, and their negations: the signed zeros of l.14 / l.17 occur
    (bands of -0.0 next to +0.0), and the two ports agree on every bit."""
    rng = np.random.default_rng(500 + seed)
    neg_zero_bands = 0
    for case in range(60):
        for b in zero_crossing(300, 1000 * seed + case):
            kw = dict(periods=int(rng.choice([1, 2, 4])), multiplier=float(rng.choice([0.0, -0.0, 0.5, 1.0, -0.5])),
                      src=str(rng.choice(A.SOURCES)))
            if rng.random() < 0.3:
                kw["nz_fallback"] = "zero"
            ra, rb = both(*b, **kw)
            assert_identical(ra, rb, seed, case, kw)
            for k in ("up", "dn"):
                neg_zero_bands += int(np.sum((ra[k] == 0.0) & np.signbit(ra[k])))
    assert neg_zero_bands > 100


# ───────────────────────────── 2. synthetic bars ─────────────────────────────

@pytest.mark.parametrize("name", sorted(HAND))
def test_hand_paths_under_every_reading_bit_for_bit(name):
    b, base, start = HAND[name]
    base = dict(base, trend0=start)
    assert_identical(*both(*b, **base), name)
    for k, alt in ALTERNATIVES.items():
        if k == "trend0":
            alt = -start
        assert_identical(*both(*b, **{**base, k: alt}), name, k)


def test_every_reading_is_exercised_by_a_hand_path():
    """The reconciliation can catch a port that misreads a reading only on bars where the reading changes something.
    Each of the eight changes at least one key of port A on one of the hand paths (several change the events), so a
    port that misread it would differ there from the other."""
    moved, events_moved = {k: set() for k in ALTERNATIVES}, {k: set() for k in ALTERNATIVES}
    for name, (b, base, start) in HAND.items():
        base = dict(base, trend0=start)
        r = A.st(*b, **base)
        for k, alt in ALTERNATIVES.items():
            q = A.st(*b, **{**base, k: (-start if k == "trend0" else alt)})
            bad = differences(r, q)
            if bad:
                moved[k].add(name)
            if {"buy", "sell"} & set(bad):
                events_moved[k].add(name)
    assert all(moved.values()), moved
    assert "between" in events_moved["flip_band"] and "between mirrored" in events_moved["flip_band"]
    assert "wide first band bar" in events_moved["nz_fallback"]
    assert {"flat runs, P 1", "tie walk"} <= events_moved["flip_strict"]
    assert "tie walk" in events_moved["ratchet_strict"] and "tie walk" in events_moved["prev_band"]
    assert moved["sma_tr0"] == set(HAND)                     # atr2 on bar P - 1 (the bands too with the SMA ATR)
    b = between_levels()
    r = A.st(*b, periods=4, multiplier=1.0)
    cur = A.st(*b, periods=4, multiplier=1.0, flip_band="current")
    assert np.flatnonzero(r["sell"]).tolist() == [9] and np.flatnonzero(cur["sell"]).tolist() == [8]
    assert r["up1"][8] == 98.0 <= b[3][8] == 101.5 < r["up"][8] == 101.75      # 106 - (1 * 4.25): the raw band
    w = A.st(*wide_first_band_bar())
    wz = A.st(*wide_first_band_bar(), nz_fallback="zero")
    assert np.flatnonzero(w["sell"]).tolist() == [9] and np.flatnonzero(wz["sell"]).tolist() == [10]


@pytest.mark.parametrize("seed", range(10))
def test_random_bars_inputs_and_readings_bit_for_bit(seed):
    rng = np.random.default_rng(20261129 + seed)
    events = 0
    for case in range(100):
        b, kw = random_case(rng)
        ra, rb = both(*b, **kw)
        assert_identical(ra, rb, seed, case, kw)
        events += int(ra["change"].sum())
    assert events > 300


def test_every_combination_of_the_shared_readings_bit_for_bit():
    """The 2^8 combinations of the eight readings, on a walk, a gapped walk on a 0.5 grid, flat runs and a tie walk."""
    series = [(walk(np.random.default_rng(3), 500, "walk"), {}),
              (walk(np.random.default_rng(4), 500, "gaps", 0.5), dict(periods=4, multiplier=0.5)),
              (flat_runs(), dict(periods=1)),
              (tie_walk(500, 5), dict(periods=4, multiplier=0.5))]
    for values in itertools.product(*([A.READINGS[k], ALTERNATIVES[k]] for k in ALTERNATIVES)):
        kw = dict(zip(ALTERNATIVES, values))
        for i, (b, base) in enumerate(series):
            assert_identical(*both(*b, **base, **kw), i, kw)


@pytest.mark.parametrize("kw", [{}, dict(periods=1), dict(periods=3, change_atr=False), dict(sma_tr0="hl", periods=3,
                                change_atr=False), dict(nz_fallback="zero", trend0=-1), dict(periods=4, multiplier=0.5,
                                ratchet_strict=False, flip_strict=False, flip_band="current", change_bar0=True)],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_short_series_bit_for_bit(kw):
    """Every series of 0-30 bars (the warm-up: the ATR's first value at bar P - 1, atr2's at bar P)."""
    for b in (walk(np.random.default_rng(6), 31, "walk"), walk(np.random.default_rng(7), 31, "gaps", 0.5),
              tie_walk(31, 8), wide_first_band_bar(), flat_runs()):
        for n in range(min(31, len(b[3])) + 1):
            assert_identical(*both(*(x[:n] for x in b), **kw), n, kw)


def test_volume_is_never_read_by_either_port():
    """The script reads no volume (``v`` is the study's common signature): NaN, zero or huge volume, a list, or None
    give the same bits."""
    o, h, lo, c = walk(np.random.default_rng(9), 400, "trend")
    ra, rb = both(o, h, lo, c)
    assert_identical(ra, rb)
    for v in (np.full(400, NAN), np.zeros(400), np.arange(400.0) * 1e12, [1.0] * 400):
        qa, qb = both(o, h, lo, c, v)
        assert not differences(qa, ra) and not differences(qb, rb), v[:3]


def test_magnitudes_beyond_any_chart_bit_for_bit():
    """Prices near 1e-300 and 1e300 (sums that overflow to inf, products of a multiplier of 1e300, NaN from inf - inf):
    the two ports still agree on every bit. Outside any chart; the arithmetic of both is IEEE double in the same
    order."""
    rng = np.random.default_rng(10)
    for scale in (1e-310, 1e-300, 1e300, 8e307):
        for case in range(30):
            c = scale * (1.0 + 0.1 * np.cumsum(rng.normal(0.0, 0.05, 150)))
            o = np.r_[c[:1], c[:-1]]
            h = np.maximum(o, c) * (1.0 + 0.01 * rng.random(150))
            lo = np.minimum(o, c) * (1.0 - 0.01 * rng.random(150))
            kw = dict(periods=int(rng.choice([1, 3, 10])), multiplier=float(rng.choice([0.5, 3.0, 1e300])),
                      src=str(rng.choice(A.SOURCES)))
            with np.errstate(over="ignore", invalid="ignore"):
                assert_identical(*both(o, h, lo, c, **kw), scale, case, kw)


def test_port_b_misreadings_equal_port_a_transcription_of_them():
    """Outside the contract. Port B's misreading switches and the transcription in port A's own tests
    (``PineScript``) model four misreadings of the spec the same way, bit for bit: an SMA or an EMA of ``tr(true)`` in
    place of ``atr()`` (trap 2), only the plotted band ratcheting (trap 9), a fused multiply-add (trap 10) and bands
    rounded to 2 decimals (trap 11). So the counts the notes give for them do not rest on one engineer's code."""
    pairs = ((dict(atr_ma="sma"), dict(atr_kind="sma_true")), (dict(atr_ma="ema"), dict(atr_kind="ema")),
             (dict(bands="active"), dict(active_only=True)), (dict(fused=True), dict(fused=True)),
             (dict(precision=2), dict(round2=True)))
    rng = np.random.default_rng(11)
    live = set()
    for b in (walk(rng, 1500, "walk", None, 1500.0, 2.0), walk(rng, 1500, "trend", 0.01, 30000.0, 100.0),
              walk(rng, 800, "gaps", 0.5), tie_walk(800, 12)):
        base = B.st(*b)
        for kb, kt in pairs:
            qb = B.st(*b, **kb)
            qt = TA.PineScript(**kt).run(*b)
            assert_identical(qb, {k: qt[k] for k in A.KEYS}, kb)
            if differences(qb, base):
                live.add(tuple(kb))
    assert live == {tuple(kb) for kb, _ in pairs}                      # each misreading changes something somewhere


# ───────────────────────────── 3. the real bars (to 2026-11-13) ─────────────────────────────

SYMS = ("XAUUSDm", "BTCUSDm")
TFS = ("1H", "4H", "1D")
END = "2026-11-13"                                          # PREREG 3.3: nothing at or after it is loaded
DV = ("2021-01-01", END)                                    # PREREG 3.1: the window event counts may come from
STARTS = {"XAUUSDm": "2016-01-01", "BTCUSDm": "2018-01-01"}  # tradeiq2_market.data_start (gold with its 2016 months)

# Recorded at the reconciliation (29 Nov 2026), both ports equal. Per symbol and timeframe: the bars from the data start
# to 2026-11-13; the dv decision bars; the buys and the sells among them (l.22, l.26; change = buy + sell, l.36); the
# bar of the first flip and the number of flips over the whole series; the flips per year of the decision (the UTC
# year of the bar's close, a close at exactly 00:00 on 1 January counting for the year before) 2021 .. 2026 (2026 to
# 13 November). Counts only.
RECORDED = {
    ("XAUUSDm", "1H"): (63998, 34626, 429, 430, 104, 1577, (150, 148, 149, 145, 143, 124)),
    ("XAUUSDm", "4H"): (17297, 9368, 119, 120, 41, 439, (46, 48, 39, 38, 40, 28)),
    ("XAUUSDm", "1D"): (2796, 1512, 19, 20, 94, 69, (7, 7, 10, 8, 4, 3)),
    ("BTCUSDm", "1H"): (77495, 51235, 574, 575, 80, 1667, (181, 201, 178, 197, 218, 174)),
    ("BTCUSDm", "4H"): (19390, 12815, 147, 148, 45, 441, (41, 54, 50, 50, 50, 50)),
    ("BTCUSDm", "1D"): (3233, 2136, 27, 28, 31, 77, (9, 10, 7, 11, 10, 8)),
}


def decision_years(tc) -> np.ndarray:
    """The UTC year of each close (UTC s), a close at exactly 00:00 on 1 January counting for the year before."""
    return (np.asarray(tc, np.int64) - 1).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970


def dv_counts(r, b) -> tuple:
    """The recorded tuple of one output (``RECORDED``)."""
    ev = np.flatnonzero(r["change"])
    assert np.array_equal(r["change"], r["buy"] | r["sell"]) and not (r["buy"] & r["sell"]).any()
    yr = decision_years(b.tc[ev[b.dv[ev]]])
    return (len(b.c), int(b.dv.sum()), int((r["buy"] & b.dv).sum()), int((r["sell"] & b.dv).sum()),
            int(ev[0]) if ev.size else -1, int(ev.size), tuple(int((yr == y).sum()) for y in range(2021, 2027)))


def event_table(r, b):
    """One row per flip: bar, open and close time, side (+1 buy, -1 sell), close, the line (where the script draws
    its label, l.23-24 / l.27-28) and the level the close crossed (dn1 for a buy, up1 for a sell; l.20)."""
    ix = np.flatnonzero(r["change"])
    side = np.where(r["buy"][ix], 1, -1)
    return {"bar": ix, "t": b.t[ix], "tc": b.tc[ix], "side": side, "close": b.c[ix], "line": r["line"][ix],
            "crossed": np.where(side == 1, r["dn1"][ix], r["up1"][ix])}


@pytest.fixture(scope="module")
def real():
    """Per symbol, the 1H / 4H / 1D bars from the data start to 2026-11-13 00:00 UTC (exclusive), from
    ``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``, with the dv decision mask, the
    tick volume and (BTC) the Binance volume; the M1 bars are released at once (one symbol's in memory at a time).
    ``run(symbol, tf, port, **kw)`` caches the ports' outputs."""
    from backtesting.data import store
    from backtesting.research import tradeiq2_market as M2
    cache, outs = {}, {}

    def get(symbol):
        if symbol not in cache:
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
                binance = None
                if symbol.startswith("BTC"):
                    try:
                        binance = np.array(ctx.volume(tf), np.float64)
                    except FileNotFoundError:                  # the klines are not on this machine
                        binance = None
                rows[tf] = NS(t=bb.t.copy(), tc=bb.tc.copy(), o=bb.o.copy(), h=bb.h.copy(), l=bb.l.copy(),
                              c=bb.c.copy(), vol=bb.vol.copy(), complete=bb.complete.copy(), binance=binance,
                              dv=(bb.tc > TM.s_of(DV[0])) & (bb.ex < iz))
            del ctx, mk
            cache[symbol] = NS(start=start, n_m1=n_m1, m1_last=m1_last, iz=iz, bars=rows)
        return cache[symbol]

    def run(symbol, tf, port, **kw):
        key = (symbol, tf, port, tuple(sorted(kw.items())))
        if key not in outs:
            b = get(symbol).bars[tf]
            outs[key] = A.st(b.o, b.h, b.l, b.c, b.vol, **kw) if port == "A" else \
                B.st(b.o, b.h, b.l, b.c, b.vol, **b_kw(kw))
        return outs[key]

    return NS(get=get, run=run)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_from_the_data_start_and_nothing_after_the_end(symbol, real):
    data = real.get(symbol)
    z = TM.s_of(END)
    assert data.start == STARTS[symbol] and data.m1_last + 60 <= z and data.iz == data.n_m1
    for tf, b in data.bars.items():
        assert bool(b.complete.all()) and int(b.tc[-1]) <= z and np.isfinite(b.c).all(), tf
        assert int(b.t[0]) >= TM.s_of(data.start) and int(b.t[0]) < TM.s_of(data.start) + 3 * 86400, tf
        assert int(b.tc[b.dv][0]) > TM.s_of(DV[0]) and int(b.tc[b.dv][-1]) < z, tf


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_every_key_bit_for_bit(symbol, real):
    for tf in TFS:
        ra, rb = real.run(symbol, tf, "A"), real.run(symbol, tf, "B")
        assert_identical(ra, rb, symbol, tf)
        assert ra["change"].sum() > 60, (symbol, tf)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_every_reading_bit_for_bit(symbol, real):
    """Each shared reading alone, the ``ta.supertrend``-like combination, and the input ``change_atr=False``."""
    cases = [{k: v} for k, v in ALTERNATIVES.items()] + [COMBO, dict(change_atr=False),
                                                          dict(change_atr=False, sma_tr0="hl")]
    for tf in TFS:
        for kw in cases:
            assert_identical(real.run(symbol, tf, "A", **kw), real.run(symbol, tf, "B", **kw), symbol, tf, kw)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_volume_is_not_read(symbol, real):
    """The tick volume (what the fixture passes), no volume, and on BTC the Binance volume give the same bits."""
    data = real.get(symbol)
    for tf, b in data.bars.items():
        ra, rb = real.run(symbol, tf, "A"), real.run(symbol, tf, "B")
        assert not differences(A.st(b.o, b.h, b.l, b.c), ra), tf
        if b.binance is not None:
            assert len(b.binance) == len(b.c) and not np.array_equal(b.binance, b.vol)
            assert not differences(A.st(b.o, b.h, b.l, b.c, b.binance), ra), tf
            assert not differences(B.st(b.o, b.h, b.l, b.c, b.binance), rb), tf
    if symbol.startswith("BTC") and all(b.binance is None for b in data.bars.values()):
        pytest.skip("the Binance klines are not on this machine")


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_event_tables_are_identical(symbol, real):
    for tf, b in real.get(symbol).bars.items():
        ra, rb = real.run(symbol, tf, "A"), real.run(symbol, tf, "B")
        ta, tb = event_table(ra, b), event_table(rb, b)
        assert list(ta) == list(tb)
        for col in ta:
            assert ta[col].dtype == tb[col].dtype and np.array_equal(ta[col].view(np.uint8), tb[col].view(np.uint8)), \
                (symbol, tf, col)
        assert np.all(ta["side"][1:] != ta["side"][:-1]) and ta["side"][0] == -1, (symbol, tf)   # alternate; +1 start
        buy = ta["side"] == 1
        assert np.all(ta["close"][buy] > ta["crossed"][buy]) and np.all(ta["close"][~buy] < ta["crossed"][~buy])
        assert np.array_equal(ta["line"], np.where(buy, ra["up"][ta["bar"]], ra["dn"][ta["bar"]]))


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_recorded_dv_counts(symbol, real):
    """The dv counts recorded at the reconciliation, for both ports: a guard against either port changing (counts,
    no profit or loss)."""
    for tf, b in real.get(symbol).bars.items():
        want = RECORDED[(symbol, tf)]
        for port in ("A", "B"):
            got = dv_counts(real.run(symbol, tf, port), b)
            assert got == want, (symbol, tf, port, got)
        assert sum(want[6]) == want[2] + want[3]


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_the_readings_that_change_nothing_here(symbol, real):
    """On these bars no close is ever exactly on a level of l.14 / l.17 / l.20, and none lies between up1 and this
    bar's ratcheted up (or dn and dn1). So the strictness readings and the current-band reading change no key; the
    zero fallback changes only up1 / dn1 on bars 0-9; the -1 start changes one event, at or before the script's first
    flip; and the combination of the four (``ta.supertrend``'s ways, roughly) changes nothing from the script's first
    flip on. The other readings move flips everywhere (``porting/st.md`` has the counts)."""
    for tf, b in real.get(symbol).bars.items():
        r = real.run(symbol, tf, "A")
        c1 = np.r_[NAN, b.c[:-1]]
        with np.errstate(invalid="ignore"):
            assert not np.any((c1 == r["up1"]) | (c1 == r["dn1"]) | (b.c == r["up1"]) | (b.c == r["dn1"])), tf
            assert not np.any(((b.c < r["up"]) & (b.c >= r["up1"])) | ((b.c > r["dn"]) & (b.c <= r["dn1"]))), tf
        for kw in (dict(ratchet_strict=False), dict(flip_strict=False), dict(flip_band="current")):
            assert not differences(real.run(symbol, tf, "A", **kw), r), (tf, kw)
        zero = real.run(symbol, tf, "A", nz_fallback="zero")
        assert differences(zero, r) == ["up1", "dn1"], tf
        for k in ("up1", "dn1"):                                # 0.0 where the script has NaN (bars 0-8) or its raw
            assert np.all(zero[k][:10] == 0.0), (tf, k)          # band (bar 9); the same bits from bar 10 on
            assert np.array_equal(zero[k][10:].view(np.uint64), r[k][10:].view(np.uint64)), (tf, k)
        first = int(np.flatnonzero(r["change"])[0])
        assert r["sell"][first], tf                             # the script starts up: its first flip is a sell
        for kw in (dict(trend0=-1), COMBO):
            # started down, one event differs: a buy before the script's first flip (a close above dn1 came first),
            # or, when the first close beyond a band is that sell's, no event there (the trend is down already)
            q = real.run(symbol, tf, "A", **kw)
            moved = np.flatnonzero(q["change"] != r["change"])
            assert len(moved) == 1 and moved[0] <= first, (tf, kw)
            assert (moved[0] < first and q["buy"][moved[0]]) or (moved[0] == first and not q["change"][first]), (tf, kw)
            assert np.array_equal(q["trend"][first:], r["trend"][first:]), (tf, kw)
        assert differences(real.run(symbol, tf, "A", prev_band="raw"), r), tf


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_third_opinion_external_supertrend(symbol, real):
    """``external._supertrend`` (spec section 9; FINAL10's, the ladder's and the silver study's classic Supertrend)
    with its own ``wilder_atr`` has the same flip bars from bar 10 on (its ATR differs in the last bits only: it seeds
    with ``np.mean``), and fed port A's ATR the same trend from bar 9 on (it has 0 before)."""
    for tf, b in real.get(symbol).bars.items():
        r = real.run(symbol, tf, "A")
        ext = X._supertrend(b.h, b.l, b.c, X.wilder_atr(b.h, b.l, b.c, 10), 3.0)
        assert set((np.flatnonzero(np.diff(ext[9:]) != 0) + 10).tolist()) == \
            set(np.flatnonzero(r["change"][10:]) + 10), tf
        own = X._supertrend(b.h, b.l, b.c, r["atr"], 3.0)
        assert np.all(own[:9] == 0) and np.array_equal(own[9:], r["trend"][9:].astype(np.int64)), tf


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_a_cut_at_the_window_start_changes_nothing_before_it(symbol, real):
    """No look-ahead: both ports on the bars up to the last one closing by 2021-01-01 give the full run's values."""
    for tf, b in real.get(symbol).bars.items():
        k = int(np.searchsorted(b.tc, TM.s_of(DV[0]), side="right"))
        ra, rb = both(b.o[:k], b.h[:k], b.l[:k], b.c[:k])
        full = real.run(symbol, tf, "A")
        assert_identical(ra, rb, tf)
        assert_identical(ra, {key: v[:k] for key, v in full.items()}, tf)
