"""
Supertrend (KivancOzbilgic, Pine v4; study 4, ``backtest_results/tradeiq_supertrend/PREREG.md`` section 6.1) and
TradingView's built-in ``ta.supertrend``, the plan's control ST-PINE (6.1; 5.6 puts that built-in in the ST port): the
reconciliation of their two independent ports. The notes for readers are
``backtest_results/tradeiq_supertrend/porting/st.md``.

* Port A, ``backtesting/research/tradeiq3_ind_st.py``: the production port (numpy and numba loops), ``st`` and
  ``pine_supertrend``; its own tests are ``test_tradeiq3_ind_st_a.py``.
* Port B, ``tests/tradeiq3_oracle_st.py``: the oracle, a bar-by-bar transcription in plain Python with one object per
  Pine call site, ``st`` and ``pine_supertrend`` (its call site ``Supertrend``); its own tests are
  ``test_tradeiq3_ind_st_b.py``.

"Identical" means: the keys of the contract in the same order, the same dtypes and shapes; floats compared by their 64
bits (so +0.0 and -0.0 differ, and a NaN must sit on the same bar with the same bits); int8 and bool exactly. No
tolerance anywhere. The two ports name ``st``'s readings differently (``READING_NAMES`` maps port A's keywords onto
port B's); port B also has five switches that are misreadings, not readings of the script (``B_ONLY``).
``pine_supertrend`` takes no reading keyword in either port.

0. ``st``'s contract: the keys, the dtypes, the script's inputs and their defaults (l.4-7), the readings and their
   defaults, and the refusals, alike in both ports.
1. ``st``'s one mismatch, found by its first reconciliation, by hand: two zeros of opposite signs in l.14's ``max`` and
   l.17's ``min``. Prices of exactly zero only; never on the study's bars. Both ports were wrong, in mirror cases.
2. ``st`` on synthetic bars: hand paths that exercise every reading (a close between the two levels of l.20, a 7-ATR
   first band bar, flat runs with zero ranges, a walk of exact ties, prices crossing zero); random walks (fine and
   coarse grids, trends, flat runs, gaps) with random inputs and readings; every combination of the eight shared
   readings; series cut to 0-30 bars; NaN and other volumes; magnitudes beyond any chart. Port B's misreading switches
   equal port A's own test transcription of the same misreadings.
3. ST-PINE, ``pine_supertrend``, on synthetic bars (reconciled on 29 Nov 2026, after the plan's freeze; both ports
   were written that day, independently):
   - the contract: ``PINE_KEYS`` and the dtypes, the signature (o, h, l, c, then ``factor`` and ``atr_period`` by
     keyword only) and its defaults (port A's ``PINE_DEFAULTS``, ta.supertrend(3, 10)), the inputs both accept and
     both refuse;
   - every call that each port's own ST-PINE tests make (``test_pine*`` in both files, every case) made in the other
     port too and compared bit for bit, while the test runs as written: the hand paths of both;
   - random series of six kinds (walks, trends, flat runs, gaps, exact ties, prices through zero) with inputs across
     the ranges both ports accept (``atr_period`` 1-100; ``factor`` -3 to 10, 0 and -0.0 included); tie walks and
     frozen stretches, where closes sit exactly on the bands and the two bands coincide; every series of 0-30 bars;
     truncation invariance; magnitudes beyond any chart;
   - the one divergence, by hand: once an infinite true range turns Wilder's average to NaN, study 1's ``tradeiq_ind``
     (port A's ATR, as PREREG 5.6 requires) keeps the NaN where port B's call site re-seeds, as the reference's
     ``pine_rma`` reads its na test. It lives in the ATR both functions share, needs finite prices more than 1.8e308
     apart, and is documented, not fixed (``porting/st.md``).
4. Real bars: the reconciliation of record (PREREG 3.3, 5.6), skipped when the tick store is absent. The bars come
   through study 4's shim: ``tradeiq3_market.load3(symbol, end="2026-11-13")`` (load3's own end before both freezes;
   nothing at or after 2026-11-13 00:00 UTC is loaded) and ``Context3(mk).bars(tf)``: XAUUSDm and BTCUSDm at 1H / 4H
   / 1D from each data start (gold 2016-01-03, BTC 2018-01-01), and the 4H bars of the claim markets EURUSDm, GBPUSDm,
   USDJPYm and USTECm (PREREG 6.11) from their first store month. The volume is what ``Context3`` serves: every
   market's tick volume, and BTC's Binance volume from the klines ``load3`` set (PREREG 2.3). Asserted:
   - ``st``: every key identical with the defaults, with each shared reading, their ``ta.supertrend``-like combination
     and ``change_atr=False``; ``v`` never read (each volume source, and none);
   - ``pine_supertrend``: every key identical with the defaults (the inputs of every ST-PINE row);
   - the event tables of both identical (bar, times, side, close, the line; for ``st`` also the level crossed);
   - the counts on ``dv`` (PREREG 3.1: 2021-01-01 -> 2026-11-13, the harness's decision bars, which close after the
     start and fill before the end; the claim markets on the same span) equal to the values recorded, for both
     ports: the script's buys, sells and flips per year, ST-PINE's, and the ``dv`` bars on which ST-PINE's flips or
     its trend differ from the script's. Counts only: no rule is run and no profit or loss is computed;
   - ST-PINE and the script's port under its ``ta.supertrend``-like readings: port A's documented relation holds on
     every bar;
   - gold and BTC: the readings that change nothing on these bars change nothing (no close ever sits exactly on, or
     between, the levels l.14 / l.17 / l.20 compare it with);
   - the third opinion ``external._supertrend`` has the same flip bars from bar 10 on;
   - cutting the bars at 2021-01-01, 2024-01-01 and 2026-11-01 (PREREG 7.5's look-ahead cuts) changes nothing before
     the cut, in either function or port.
   Every real-bar check reports pass or fail only (``check``): never a value, a bar or a count outside ``dv``
   (PREREG 3.4; 11, item 9).

Line numbers l. are those of the plain-text copy of the owner's script (``textutil -convert txt -stdout "Supertrend
Indicator.rtf"``; third-party code, cited, never copied). Run with NUMBA_CACHE_DIR set (port A's loops compile with
``cache=True``), and through the study's memory lock when the real bars are on the machine.

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_st.py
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

from backtesting.research import external as X
from backtesting.research import tradeiq3_ind_st as A
from backtesting.research import tradeiq3_market as T3
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_st as B  # noqa: E402
import test_tradeiq3_ind_st_a as TA  # noqa: E402   (port A's own tests: its misreading transcription; section 3)
import test_tradeiq3_ind_st_b as TB  # noqa: E402   (port B's own tests: its ST-PINE tests, replayed in section 3)

NAN = math.nan
DTYPES = {**{k: np.float64 for k in A.FLOAT_KEYS}, "trend": np.int8, "buy": np.bool_, "sell": np.bool_,
          "change": np.bool_}
PINE_DTYPES = {"trend": np.int8, "line": np.float64, "buy": np.bool_, "sell": np.bool_}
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


def pine_both(o, h, l, c, **kw):
    return A.pine_supertrend(o, h, l, c, **kw), B.pine_supertrend(o, h, l, c, **kw)


def differences(x, y, keys=A.KEYS, dtypes=DTYPES) -> list:
    """The keys on which two outputs of a contract differ (empty: identical, see the module docstring). ``keys`` and
    ``dtypes``: ``st``'s by default; ``A.PINE_KEYS`` and ``PINE_DTYPES`` for ``pine_supertrend``."""
    if tuple(x) != tuple(keys) or tuple(y) != tuple(keys):
        return ["keys"]
    bad = []
    for k in keys:
        a, b = x[k], y[k]
        if not (isinstance(a, np.ndarray) and isinstance(b, np.ndarray)) or a.dtype != dtypes[k] or \
                b.dtype != dtypes[k] or a.shape != b.shape:
            bad.append(k)
        elif a.dtype.kind == "f":
            if not (np.array_equal(np.isnan(a), np.isnan(b)) and np.array_equal(a.view(np.uint64), b.view(np.uint64))):
                bad.append(k)
        elif not np.array_equal(a, b):
            bad.append(k)
    return bad


def pine_differences(x, y) -> list:
    return differences(x, y, A.PINE_KEYS, PINE_DTYPES)


def first_differences(x, y, k, n=3):
    a, b = np.asarray(x[k]), np.asarray(y[k])
    if a.shape != b.shape or a.dtype != b.dtype:
        return [("dtype / shape", a.dtype, a.shape, b.dtype, b.shape)]
    if a.dtype.kind == "f":
        i = np.flatnonzero(a.view(np.uint64) != b.view(np.uint64))
        return [(int(j), float(a[j]).hex(), float(b[j]).hex()) for j in i[:n]]
    i = np.flatnonzero(a != b)
    return [(int(j), a[j].item(), b[j].item()) for j in i[:n]]


def report(x, y, keys=A.KEYS, dtypes=DTYPES):
    """Synthetic bars only: the first bars where each differing key differs, with both values."""
    return {k: first_differences(x, y, k) for k in differences(x, y, keys, dtypes) if k != "keys"}


def assert_identical(x, y, *where):
    bad = differences(x, y)
    assert not bad, (*where, bad, report(x, y))


def assert_pine_identical(x, y, *where):
    bad = pine_differences(x, y)
    assert not bad, (*where, bad, report(x, y, A.PINE_KEYS, PINE_DTYPES))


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


# ───────────────────────────── 3. ST-PINE: pine_supertrend (synthetic bars) ─────────────────────────────

PINE_PERIODS = (1, 2, 3, 4, 5, 7, 8, 10, 14, 16, 20, 50, 100)
PINE_FACTORS = (0.0, -0.0, 0.1, 0.25, 0.5, 1.0, 1.5, 2.0, 2.7, 3.0, 4.0, 10.0, -1.0, -3.0)
PINE_INPUTS = ("factor", "atr_period")


def test_pine_the_contract_is_the_same_in_both_ports():
    """``pine_supertrend(o, h, l, c, *, factor=3.0, atr_period=10)`` in both ports: the same parameters, kinds and
    defaults (port A's ``PINE_DEFAULTS``: ``ta.supertrend(3, 10)``, PREREG 6.1), no reading keyword, and the keys
    ``PINE_KEYS`` in that order with the dtypes int8 / float64 / bool / bool, one value per bar."""
    assert A.PINE_KEYS == B.PINE_KEYS == ("trend", "line", "buy", "sell")
    pa, pb = inspect.signature(A.pine_supertrend).parameters, inspect.signature(B.pine_supertrend).parameters
    assert list(pa) == list(pb) == ["o", "h", "l", "c", "factor", "atr_period"]
    for k in pa:
        kind = inspect.Parameter.KEYWORD_ONLY if k in PINE_INPUTS else inspect.Parameter.POSITIONAL_OR_KEYWORD
        assert pa[k].kind == pb[k].kind == kind, k
    assert {k: pa[k].default for k in PINE_INPUTS} == {k: pb[k].default for k in PINE_INPUTS} == A.PINE_DEFAULTS \
        == {"factor": 3.0, "atr_period": 10}
    assert all(pa[k].default is inspect.Parameter.empty and pb[k].default is inspect.Parameter.empty for k in "ohlc")
    o, h, lo, c = walk(np.random.default_rng(21), 300, "walk")
    for r in pine_both(o, h, lo, c):
        assert tuple(r) == A.PINE_KEYS and all(r[k].dtype == PINE_DTYPES[k] and r[k].shape == (300,)
                                               for k in A.PINE_KEYS)
    assert_pine_identical(*pine_both(o, h, lo, c))
    for n in (0, 1, 2):
        assert_pine_identical(*pine_both(o[:n], h[:n], lo[:n], c[:n]), n)


def test_pine_the_two_ports_refuse_and_accept_alike():
    """Bad bars (unequal lengths, 2-D input, NaN or an infinity in any of o, h, l, c: ``o`` is checked, though never
    read) and bad inputs (an ``atr_period`` that is not an integer >= 1, a ``factor`` that is not a finite number;
    bools, strings and None are refused) raise ValueError in both ports. A positional factor or period, and keywords
    neither takes (a volume, a source, the script's input names, its readings), raise TypeError in both. What one
    accepts the other accepts, with the same bits: integral floats and numpy integers as the period; ints, numpy ints
    and numpy floats as the factor; a factor of 0, -0.0, a negative one, a tiny one; lists and read-only arrays; any
    finite open. The inputs are left alone."""
    o, h, lo, c = walk(np.random.default_rng(22), 120, "walk")
    for i in range(4):
        for bad_value in (NAN, math.inf, -math.inf):
            bad = [x.copy() for x in (o, h, lo, c)]
            bad[i][50] = bad_value
            for port in (A, B):
                with pytest.raises(ValueError):
                    port.pine_supertrend(*bad)
    two_d = [np.vstack([x, x]) for x in (o, h, lo, c)]
    for args in ((o, h, lo, c[:-1]), (o[:-1], h, lo, c), (o, h, np.vstack([lo, lo]), c), two_d):
        for port in (A, B):
            with pytest.raises(ValueError):
                port.pine_supertrend(*args)
    refused = {"atr_period": (0, -3, 2.5, True, np.bool_(True), "10", None, math.inf, -math.inf, NAN),
               "factor": (math.inf, -math.inf, NAN, True, np.bool_(False), "3", None)}
    for k, values in refused.items():
        for v in values:
            for port in (A, B):
                with pytest.raises(ValueError):
                    port.pine_supertrend(o, h, lo, c, **{k: v})
    for port in (A, B):
        for extra in ((3.0,), (3.0, 10)):
            with pytest.raises(TypeError):
                port.pine_supertrend(o, h, lo, c, *extra)
        for kw in (dict(v=np.ones(120)), dict(v=None), dict(src="hl2"), dict(multiplier=3.0), dict(periods=10),
                   dict(flip_band="previous"), dict(nz_fallback="zero"), dict(trend0=-1)):
            with pytest.raises(TypeError):
                port.pine_supertrend(o, h, lo, c, **kw)
    keep = [x.copy() for x in (o, h, lo, c)]
    base = pine_both(o, h, lo, c)
    assert all(np.array_equal(a, x) for a, x in zip((o, h, lo, c), keep))
    for kw in (dict(atr_period=10.0), dict(atr_period=np.int64(10)), dict(atr_period=np.int32(10)),
               dict(atr_period=np.float64(10.0)), dict(factor=3), dict(factor=np.int64(3)),
               dict(factor=np.float32(3.0)), dict(factor=np.float64(3.0)), dict(A.PINE_DEFAULTS)):
        ra, rb = pine_both(o, h, lo, c, **kw)
        assert not pine_differences(ra, base[0]) and not pine_differences(rb, base[1]), kw
    for kw in (dict(factor=0.0), dict(factor=-0.0), dict(factor=-2.0), dict(factor=1e-300), dict(atr_period=1),
               dict(atr_period=119), dict(atr_period=500)):
        assert_pine_identical(*pine_both(o, h, lo, c, **kw), kw)
    ro = [x.copy() for x in (o, h, lo, c)]
    for x in ro:
        x.flags.writeable = False
    for args in (ro, [list(x) for x in (o, h, lo, c)], [np.full(120, -7.0), h, lo, c]):
        ra, rb = pine_both(*args)
        assert not pine_differences(ra, base[0]) and not pine_differences(rb, base[1])


# every case of both ports' own ST-PINE tests, replayed with each call also made in the other port

def _cases(fn):
    """The parameter sets of a test function (its stacked ``parametrize`` marks expanded), or None when it needs a
    fixture."""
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


def _pine_own_tests(module):
    """``pytest.param(test name, parameters)`` for every case of every ST-PINE test (``test_pine*``) of ``module``."""
    out = []
    for name, fn in sorted(vars(module).items()):
        if not (name.startswith("test_pine") and callable(fn)):
            continue
        combos = _cases(fn)
        assert combos is not None, name                          # no ST-PINE test of the ports needs a fixture
        for i, c in enumerate(combos):
            out.append(pytest.param(name, c, id=f"{name}[{i}]" if len(combos) > 1 else name))
    return out


A_PINE_OWN = _pine_own_tests(TA)
B_PINE_OWN = _pine_own_tests(TB)
NO_PINE_CALL = {"test_pine_atr_is_study1_atr"}       # port B's: its call site's ATR only (no pine_supertrend call)


class PineSpy:
    """Wraps one port's ``pine_supertrend`` for the duration of one own test: each call that returns is also made in
    the other port with the same arguments and compared bit for bit, and the spied port's output is handed back, so
    the test runs as written. A call that raises is passed on unchanged (the refusals are compared above); the
    other port must then not be needed, and it is not called."""

    def __init__(self, fn, other, a_first: bool):
        self.compared = 0

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            out = fn(*args, **kwargs)
            with np.errstate(over="ignore", invalid="ignore"):
                ref = other(*args, **kwargs)
            x, y = (out, ref) if a_first else (ref, out)
            assert_pine_identical(x, y, "own-test call", {k: v for k, v in kwargs.items()})
            self.compared += 1
            return out
        self.wrapper = wrapper


def test_pine_the_own_test_lists_are_complete():
    """Every ST-PINE test of port A's file (59 cases at the reconciliation) and of port B's (36) is replayed; a new
    or renamed one is picked up by itself."""
    assert {p.values[0] for p in A_PINE_OWN} == {n for n in vars(TA) if n.startswith("test_pine")}
    assert {p.values[0] for p in B_PINE_OWN} == {n for n in vars(TB) if n.startswith("test_pine")}
    assert len(A_PINE_OWN) >= 59 and len(B_PINE_OWN) >= 36


@pytest.mark.parametrize("name, params", A_PINE_OWN)
def test_pine_port_a_own_tests_give_the_same_values_in_port_b(name, params, monkeypatch):
    """Port A's ST-PINE test ``name`` runs as written (its own assertions included), while each of its
    ``pine_supertrend`` calls is also made in port B and compared bit for bit."""
    spy = PineSpy(A.pine_supertrend, B.pine_supertrend, a_first=True)
    monkeypatch.setattr(A, "pine_supertrend", spy.wrapper)
    getattr(TA, name)(**params)
    assert spy.compared, name


@pytest.mark.parametrize("name, params", B_PINE_OWN)
def test_pine_port_b_own_tests_give_the_same_values_in_port_a(name, params, monkeypatch):
    """Port B's ST-PINE test ``name`` runs as written, while each of its ``pine_supertrend`` calls is also made in
    port A and compared bit for bit."""
    spy = PineSpy(B.pine_supertrend, A.pine_supertrend, a_first=False)
    monkeypatch.setattr(B, "pine_supertrend", spy.wrapper)
    getattr(TB, name)(**params)
    assert spy.compared or name in NO_PINE_CALL, name


def pine_random_case(rng):
    """Random bars of six kinds (``walk``'s four, the tie walk, prices crossing zero with zeros of both signs) and
    random inputs across the ranges both ports accept (the built-in's simple int and simple float)."""
    n = int(rng.choice([0, 1, 2, 3, 5, 9, 10, 11, 12, 30, 60, 200, 600, 1500]))
    kind = str(rng.choice(["walk", "trend", "flat", "gaps", "tie", "zero"]))
    if kind == "tie":
        b = tie_walk(n, int(rng.integers(1 << 30)))
    elif kind == "zero":
        b = zero_crossing(n, int(rng.integers(1 << 30)))[int(rng.integers(2))]
    else:
        grid = rng.choice([0.0, 0.01, 0.25, 0.5, 1.0])
        b = walk(rng, n, kind, float(grid), float(rng.choice([1500.0, 30000.0, 100.0, 1.0])),
                 float(rng.choice([0.001, 0.5, 2.0, 100.0])))
    return b, dict(atr_period=int(rng.choice(PINE_PERIODS)), factor=float(rng.choice(PINE_FACTORS)))


@pytest.mark.parametrize("seed", range(10))
def test_pine_random_bars_and_inputs_bit_for_bit(seed):
    rng = np.random.default_rng(20261130 + seed)
    events = 0
    for case in range(150):
        b, kw = pine_random_case(rng)
        ra, rb = pine_both(*b, **kw)
        assert_pine_identical(ra, rb, seed, case, kw)
        events += int((ra["buy"] | ra["sell"]).sum())
    assert events > 300


PINE_HAND = {                      # name -> (bars, inputs): the ties, coinciding bands and warm-up cases of trap 4
    "tie walk, P 4, f 0.5": (tie_walk(2000, 60), dict(atr_period=4, factor=0.5)),
    "tie walk, P 4, f 0": (tie_walk(2000, 61), dict(atr_period=4, factor=0.0)),
    "tie walk, P 2, f 1": (tie_walk(2000, 62), dict(atr_period=2, factor=1.0)),
    "flat runs, P 1": (flat_runs(), dict(atr_period=1)),
    "flat runs, P 2, f 0.25": (flat_runs(), dict(atr_period=2, factor=0.25)),
    "wide first band bar": (wide_first_band_bar(), {}),
    "between levels": (between_levels(), dict(atr_period=4, factor=1.0)),
    "frozen stretches, P 2": (TA.regime_bars(3000, 81), dict(atr_period=2, factor=0.5)),
    "frozen stretches, P 4": (TA.regime_bars(3000, 81), dict(atr_period=4, factor=1.0)),
    "frozen stretches, defaults": (TA.regime_bars(3000, 81), {}),
}


@pytest.mark.parametrize("name", sorted(PINE_HAND))
def test_pine_ties_and_coinciding_bands_bit_for_bit(name):
    """Series built to reach the built-in's exact cases, compared bit for bit: closes exactly on this bar's band (no
    flip), previous closes exactly on the previous band (the band kept), the two final bands equal (the previous
    trend read as down from the line), the first ATR bar, bars without range. The tie walks reach them on hundreds
    of bars (counted with port B's call site), and the frozen stretches part ST-PINE from the script's port under its
    ``ta.supertrend``-like readings (difference (e) of port A's docstring)."""
    b, kw = PINE_HAND[name]
    ra, rb = pine_both(*b, **kw)
    assert_pine_identical(ra, rb, name)
    if name.startswith("tie walk"):
        tr = TB.pine_trace(*b, kw.get("factor", 3.0), kw.get("atr_period", 10))
        c, p = b[3], kw.get("atr_period", 10)
        ties = int(np.sum(c[p:] == tr["lower"][p:]) + np.sum(c[p:] == tr["upper"][p:]))
        assert ties > 100, name
        if p == 4:                                                # with P = 4 the bands also meet, on many bars
            assert np.sum(tr["lower"][p:] == tr["upper"][p:]) > 50, name
    if name.startswith("frozen"):
        p = kw.get("atr_period", 10)
        q = A.st(*b, periods=p, multiplier=kw.get("factor", 3.0), **COMBO)
        if p < 10:
            assert not np.array_equal(q["trend"], ra["trend"]), name       # (e) acts on the frozen stretches


@pytest.mark.parametrize("kw", [{}, dict(atr_period=1), dict(atr_period=2, factor=0.5), dict(atr_period=4, factor=1.0),
                                dict(atr_period=3, factor=0.0), dict(atr_period=10, factor=-1.5)],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_pine_short_series_bit_for_bit(kw):
    """Every series of 0-30 bars: the warm-up (the line 0.0 on bar 0 and NaN to bar P - 2, the trend down to bar
    P - 1, the first possible event on bar P), on walks, ties, a wide first band bar, flat runs and both ports' own
    hand paths of the start."""
    for b in (walk(np.random.default_rng(23), 31, "walk"), walk(np.random.default_rng(24), 31, "gaps", 0.5),
              tie_walk(31, 25), wide_first_band_bar(), flat_runs(), TA.pine_buy_sell_bars(), TB.path_pine_start(),
              TB.path_pine_wide_up(), TB.path_pine_quirk()):
        for n in range(min(31, len(b[3])) + 1):
            assert_pine_identical(*pine_both(*(x[:n] for x in b), **kw), n, kw)


@pytest.mark.parametrize("kw", [{}, dict(atr_period=1, factor=0.25), dict(atr_period=2, factor=0.5),
                                dict(atr_period=4, factor=1.0), dict(atr_period=10, factor=0.0)],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_pine_truncation_bit_for_bit(kw):
    """No look-ahead in either port: the bars cut after T give the full run's values on bars 0..T, and the two ports
    agree on every cut: in the warm-up, at bars P - 1, P and P + 1, at the first, a middle and the last event, and
    at the end. Changing every bar after T changes nothing up to T."""
    for b in (walk(np.random.default_rng(26), 1500, "trend", 0.25), TA.regime_bars(2000, 27), tie_walk(1500, 28)):
        fa, fb = pine_both(*b, **kw)
        assert_pine_identical(fa, fb, kw)
        p, n = kw.get("atr_period", 10), len(b[3])
        ev = np.flatnonzero(fa["buy"] | fa["sell"])
        cuts = {0, 1, 2, p - 2, p - 1, p, p + 1, 50, 777, n - 1}
        if ev.size:
            cuts |= {int(ev[0]), int(ev[0]) + 1, int(ev[len(ev) // 2]), int(ev[-1])}
        for T in sorted(t for t in cuts if 0 <= t < n):
            ra, rb = pine_both(*(x[:T + 1] for x in b), **kw)
            assert_pine_identical(ra, rb, kw, T)
            assert not pine_differences(ra, {k: v[:T + 1] for k, v in fa.items()}), (kw, T)
        T = n // 2
        o2, h2, l2, c2 = (np.asarray(x, np.float64).copy() for x in b)
        c2[T + 1:] = c2[T + 1:] * 1.5
        h2[T + 1:] = np.maximum(h2[T + 1:] * 1.5, c2[T + 1:])
        l2[T + 1:] = np.minimum(l2[T + 1:] * 0.5, c2[T + 1:])
        qa, qb = pine_both(o2, h2, l2, c2, **kw)
        assert_pine_identical(qa, qb, kw, "changed after T")
        assert not pine_differences({k: v[:T + 1] for k, v in qa.items()}, {k: v[:T + 1] for k, v in fa.items()})


def test_pine_magnitudes_beyond_any_chart_bit_for_bit():
    """Positive prices near 1e-310, 1e-300, 1e300 and 8e307, with factors of 1e300 and -1e300 (the bands overflow to
    infinities), 0 and ordinary ones: sums that overflow, NaN from inf - inf in the raw bands, comparisons with NaN.
    Outside any chart; both ports compute in IEEE double in the same order and agree on every bit."""
    rng = np.random.default_rng(29)
    for scale in (1e-310, 1e-300, 1e300, 8e307):
        for case in range(30):
            c = scale * (1.0 + 0.1 * np.cumsum(rng.normal(0.0, 0.05, 150)))
            o = np.r_[c[:1], c[:-1]]
            h = np.maximum(o, c) * (1.0 + 0.01 * rng.random(150))
            lo = np.minimum(o, c) * (1.0 - 0.01 * rng.random(150))
            kw = dict(atr_period=int(rng.choice([1, 2, 3, 10])),
                      factor=float(rng.choice([0.5, 3.0, 1e300, -1e300, 0.0])))
            with np.errstate(over="ignore", invalid="ignore"):
                assert_pine_identical(*pine_both(o, h, lo, c, **kw), scale, case, kw)


def test_pine_the_one_divergence_an_infinite_true_range():
    """The one place where the two ports part, outside every chart; documented, not fixed (``porting/st.md``).

    A true range is a difference of two prices, so it is finite unless two prices of opposite signs lie more than the
    largest double (about 1.8e308) apart. Only bar 0's true range (its high - low) can be negative; the others are at
    least 0. So Wilder's average can turn NaN in two ways only: with ``atr_period`` 1 its update is 1 x TR + 0 x the
    previous value, NaN on the bar after an infinite true range (0 x inf); and inf - inf, in its seed or its update,
    once bar 0's high lies below its low by more than 1.8e308 and a later true range is infinite. On that bar both
    ports' ATRs are NaN. From the next bar study 1's ``tradeiq_ind.rma`` (port A's ATR: PREREG 5.6 reuses the
    verified helper) keeps the NaN for good, while port B's call site takes the branch the reference ``pine_rma``
    takes when its previous value is na, the SMA of its own call site, and recovers. ``st`` shares the ATRs, so its
    ``atr`` key parts the same way. With highs at or above the lows and a period of 2 or more, an infinite true
    range leaves the ATR infinite in both ports, and they agree. The study's prices are positive, so its true ranges
    are finite."""
    h = np.array([1.0, 1e308, 1.0, 2.0, 3.0, 2.5])
    lo = np.array([0.5, -1e308, 0.5, 1.0, 2.0, 1.5])
    c = np.array([0.8, 0.0, 0.8, 1.5, 2.5, 2.0])
    o = c.copy()
    with np.errstate(over="ignore", invalid="ignore"):
        tr = I.true_range(h, lo, c)
        assert tr[1] == math.inf and np.isfinite(np.delete(tr, 1)).all()
        a1 = I.atr(h, lo, c, 1)
        site = B.Atr(1)
        b1 = np.array([site(float(h[t]), float(lo[t]), float(h[t - 1]) if t else NAN, float(c[t - 1]) if t else NAN)
                       for t in range(len(c))])
        assert a1[1] == b1[1] == math.inf and np.isnan(a1[2]) and np.isnan(b1[2])     # 0 x inf: NaN in both
        assert np.isnan(a1[3:]).all() and np.array_equal(b1[3:], tr[3:])             # kept / re-seeded
        ra, rb = pine_both(o, h, lo, c, atr_period=1, factor=1.0)
        assert not pine_differences({k: v[:3] for k, v in ra.items()}, {k: v[:3] for k, v in rb.items()})
        assert pine_differences(ra, rb)
        assert differences(*both(o, h, lo, c, periods=1, multiplier=1.0))         # st parts the same way
        for p in (2, 3, 10):
            assert_pine_identical(*pine_both(o, h, lo, c, atr_period=p, factor=1.0), p)
            assert_identical(*both(o, h, lo, c, periods=p, multiplier=1.0), p)
        inverted = (c.copy(), np.r_[-1e308, h[1:]], np.r_[1e308, lo[1:]], c.copy())  # bar 0's high below its low
        assert I.true_range(*inverted[1:])[0] == -math.inf and np.isnan(I.atr(*inverted[1:], 2)[1])
        assert pine_differences(*pine_both(*inverted, atr_period=2, factor=1.0))


# ───────────────────────────── 4. the real bars: the reconciliation of record (load3, to 2026-11-13) ─────────────

GOLD, BTC = "XAUUSDm", "BTCUSDm"
SYMS = (GOLD, BTC)
CLAIMS = ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")              # PREREG 6.11: the claim markets, their 4H bars
MARKETS = SYMS + CLAIMS
TFS = ("1H", "4H", "1D")
SERIES = {**{s: TFS for s in SYMS}, **{s: ("4H",) for s in CLAIMS}}
END = "2026-11-13"                                          # PREREG 3.3: nothing at or after it is loaded
DV = ("2021-01-01", END)                                    # PREREG 3.1: the window every recorded count comes from
CUTS = ("2021-01-01", "2024-01-01", "2026-11-01")           # the truncation check's cuts (PREREG 5.6; 7.5's two)
YEARS = tuple(range(2021, 2027))
# PREREG 2.1 and 5.6: the first store month load3 reads from (gold's first M1 bar is on 2016-01-03)
STARTS = {GOLD: "2016-01-01", BTC: "2018-01-01", "EURUSDm": "2017-11-01", "GBPUSDm": "2017-11-01",
          "USDJPYm": "2017-11-01", "USTECm": "2020-06-01"}

# Recorded over dv (the module docstring), both ports equal. Per symbol and timeframe: the dv decision bars; the
# script's buys and sells among them (l.22, l.26; change = buy + sell, l.36); its flips per year of the decision (the
# UTC year of the bar's close, a close at exactly 00:00 on 1 January counting for the year before) 2021 .. 2026
# (2026 to 13 November). Gold and BTC: recorded at the first reconciliation (29 Nov 2026, on study 2's loader bars),
# unchanged at the reconciliation of record on load3's bars; the claim markets: recorded at the reconciliation of
# record. Counts only.
RECORDED = {
    ("XAUUSDm", "1H"): (34626, 429, 430, (150, 148, 149, 145, 143, 124)),
    ("XAUUSDm", "4H"): (9368, 119, 120, (46, 48, 39, 38, 40, 28)),
    ("XAUUSDm", "1D"): (1512, 19, 20, (7, 7, 10, 8, 4, 3)),
    ("BTCUSDm", "1H"): (51235, 574, 575, (181, 201, 178, 197, 218, 174)),
    ("BTCUSDm", "4H"): (12815, 147, 148, (41, 54, 50, 50, 50, 50)),
    ("BTCUSDm", "1D"): (2136, 27, 28, (9, 10, 7, 11, 10, 8)),
    ("EURUSDm", "4H"): (9419, 127, 127, (41, 44, 55, 36, 43, 35)),
    ("GBPUSDm", "4H"): (9434, 133, 134, (50, 35, 48, 45, 44, 45)),
    ("USDJPYm", "4H"): (9431, 127, 126, (45, 43, 54, 34, 42, 35)),
    ("USTECm", "4H"): (9191, 143, 143, (49, 54, 54, 46, 42, 41)),
}
# ST-PINE (``pine_supertrend`` with the defaults, ta.supertrend(3, 10)), recorded at the reconciliation of record on
# the same dv bars: its buys and sells; its events per year 2021 .. 2026; then the comparison with the script
# (``pine_against_st``): the dv bars on which its flips (a buy or a sell) differ from the script's, those on which its
# trend differs, and those on which its line differs (by its bits). On dv ST-PINE is the script, bar for bar, on all
# ten series (``porting/st.md``). Counts only.
RECORDED_PINE = {
    ("XAUUSDm", "1H"): (429, 430, (150, 148, 149, 145, 143, 124), 0, 0, 0),
    ("XAUUSDm", "4H"): (119, 120, (46, 48, 39, 38, 40, 28), 0, 0, 0),
    ("XAUUSDm", "1D"): (19, 20, (7, 7, 10, 8, 4, 3), 0, 0, 0),
    ("BTCUSDm", "1H"): (574, 575, (181, 201, 178, 197, 218, 174), 0, 0, 0),
    ("BTCUSDm", "4H"): (147, 148, (41, 54, 50, 50, 50, 50), 0, 0, 0),
    ("BTCUSDm", "1D"): (27, 28, (9, 10, 7, 11, 10, 8), 0, 0, 0),
    ("EURUSDm", "4H"): (127, 127, (41, 44, 55, 36, 43, 35), 0, 0, 0),
    ("GBPUSDm", "4H"): (133, 134, (50, 35, 48, 45, 44, 45), 0, 0, 0),
    ("USDJPYm", "4H"): (127, 126, (45, 43, 54, 34, 42, 35), 0, 0, 0),
    ("USTECm", "4H"): (143, 143, (49, 54, 54, 46, 42, 41), 0, 0, 0),
}
# The bars that close inside (2021-01-01 00:00, 2026-11-13 00:00) but are not dv decision bars, because no M1 bar lies
# between their close and the cut, so their fill would come after it (recorded at the reconciliation of record). Only
# USTECm 4H has one, after its last dv bar; every other series: none.
DV_EDGE = {("USTECm", "4H"): 1}


def check(ok, what) -> None:
    """One check on the real bars, reported as pass or fail only (PREREG 3.4; 11, item 9): ``what`` names the series,
    the function, the reading and the keys, and holds no value, bar or count outside dv. (A bare ``assert`` on an
    expression with arrays in it would let pytest print them, from the data start, when it fails.)"""
    if not bool(ok):
        pytest.fail(f"real bars, failed: {what}", pytrace=False)


def same_values(a, b) -> bool:
    """NaN on the same bars and the same 64 bits elsewhere (the NaNs' own bits not compared)."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    if a.shape != b.shape or not np.array_equal(np.isnan(a), np.isnan(b)):
        return False
    ok = ~np.isnan(a)
    return bool(np.array_equal(a[ok].view(np.uint64), b[ok].view(np.uint64)))


def decision_years(tc) -> np.ndarray:
    """The UTC year of each close (UTC s), a close at exactly 00:00 on 1 January counting for the year before."""
    return (np.asarray(tc, np.int64) - 1).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970


def dv_counts(r, b) -> tuple:
    """(dv bars, buys, sells, events per year 2021 .. 2026) of one output over the dv decision bars ``b.dv``."""
    ev = np.flatnonzero((r["buy"] | r["sell"]) & b.dv)
    yr = decision_years(b.tc[ev])
    return (int(b.dv.sum()), int((r["buy"] & b.dv).sum()), int((r["sell"] & b.dv).sum()),
            tuple(int((yr == y).sum()) for y in YEARS))


def pine_against_st(p, s, b) -> tuple:
    """ST-PINE against the script over the dv bars: (the bars on which their flips differ, a buy or a sell on one and
    not the same on the other; the bars on which their trends differ; the bars on which their lines differ, by their
    64 bits)."""
    flips = ((p["buy"] != s["buy"]) | (p["sell"] != s["sell"])) & b.dv
    line = (p["line"].view(np.uint64) != s["line"].view(np.uint64)) & b.dv
    return int(flips.sum()), int(((p["trend"] != s["trend"]) & b.dv).sum()), int(line.sum())


def event_table(r, b, crossed: bool):
    """One row per event: bar, open and close time, side (+1 buy, -1 sell), close, the line (for the script, where its
    label sits, l.23-24 / l.27-28) and, for the script, the level the close crossed (dn1 for a buy, up1 for a sell;
    l.20)."""
    ix = np.flatnonzero(r["buy"] | r["sell"])
    side = np.where(r["buy"][ix], 1, -1)
    out = {"bar": ix, "t": b.t[ix], "tc": b.tc[ix], "side": side, "close": b.c[ix], "line": r["line"][ix]}
    if crossed:
        out["crossed"] = np.where(side == 1, r["dn1"][ix], r["up1"][ix])
    return out


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """Per market, the bars of ``SERIES`` from its data start to 2026-11-13 00:00 UTC (exclusive), through the shim:
    ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)``, with the dv decision mask
    (``dv``: closing after 2021-01-01 00:00, their fill, the first M1 bar at or after the close, before the cut) and
    the volumes ``Context3`` serves (``vols``: every market's tick volume; BTC's Binance volume of the klines load3
    set, which is ``v``, the PREREG's volume, there). The M1 bars are released as soon as the bars are built, one
    market at a time. ``run(symbol, tf, port, fn="st" | "pine", **kw)`` gives a port's output (the defaults'
    cached)."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache, outs = {}, {}

    def get(symbol):
        if symbol not in cache:
            with pytest.MonkeyPatch.context() as mp:
                mp.delenv("ALCADEIAS_STORE_DIR", raising=False)         # the repository's own store
                try:
                    mk = T3.load3(symbol, end=END)
                except FileNotFoundError:
                    pytest.skip(f"the store or the Binance klines of {symbol} are not complete on this machine")
                ctx = T3.Context3(mk)
                iz = int(np.searchsorted(mk.t, T3.s_of(END), side="left"))   # the first M1 bar at or after the cut
                rows = {}
                for tf in SERIES[symbol]:
                    bb = ctx.bars(tf)
                    vols = {"tick": np.array(ctx.volume(tf, source="tick"), np.float64)}
                    if symbol == BTC:                                    # the PREREG's: load3's Binance klines
                        vols["binance"] = np.array(ctx.volume(tf), np.float64)
                    rows[tf] = NS(t=bb.t.copy(), tc=bb.tc.copy(), ex=bb.ex.copy(), o=bb.o.copy(), h=bb.h.copy(),
                                  l=bb.l.copy(), c=bb.c.copy(), complete=bb.complete.copy(), vols=vols,
                                  v=vols["binance" if symbol == BTC else "tick"],
                                  dv=(bb.tc > T3.s_of(DV[0])) & (bb.ex < iz))
                info = dict(start=T3.DATA_START[symbol], end_s=int(mk.end_s), n_m1=len(mk.t), m1_first=int(mk.t[0]),
                            m1_last=int(mk.t[-1]), iz=iz, klines=None if mk.klines is None else dict(mk.klines))
                del ctx, mk
            cache[symbol] = NS(bars=rows, **info)
        return cache[symbol]

    def run(symbol, tf, port, fn="st", **kw):
        key = (symbol, tf, port, fn)
        if not kw and key in outs:
            return outs[key]
        b = get(symbol).bars[tf]
        if fn == "st":
            r = A.st(b.o, b.h, b.l, b.c, b.v, **kw) if port == "A" else B.st(b.o, b.h, b.l, b.c, b.v, **b_kw(kw))
        else:
            r = (A if port == "A" else B).pine_supertrend(b.o, b.h, b.l, b.c, **kw)
        if not kw:
            outs[key] = r
        return r

    return NS(get=get, run=run)


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_come_from_the_shim_and_nothing_at_or_after_2026_11_13_is_loaded(symbol, real):
    """load3's market (PREREG 3.3, 5.6): from the data start of PREREG 2.1 (gold's and BTC's first M1 bar within
    their first days, the claim markets' within their first store month) to 2026-11-13 00:00 UTC, exclusive; BTC's
    klines set by load3 (2.3), no one else's; complete, finite bars; every volume source finite and >= 0, and BTC's
    two different. dv is the bars closing inside (2021-01-01 00:00, 2026-11-13 00:00) but for the last ones, whose
    fill would come after the cut."""
    data = real.get(symbol)
    z = T3.s_of(END)
    check(T3.CLAIM_SYMBOLS == CLAIMS and data.start == STARTS[symbol], (symbol, "the shim's markets and data start"))
    check(data.end_s == z and data.m1_last + 60 <= z and data.iz == data.n_m1, (symbol, "nothing at or after the cut"))
    a = T3.s_of(data.start)
    span = (3 if symbol in SYMS else 31) * 86400
    check(a <= data.m1_first < a + span, (symbol, "the first M1 bar"))
    check((data.klines is not None) == (symbol == BTC), (symbol, "BTC's klines set by load3, and no one else's"))
    for tf, b in data.bars.items():
        check(bool(b.complete.all()) and int(b.tc[-1]) <= z and np.isfinite(np.c_[b.o, b.h, b.l, b.c]).all(),
              (symbol, tf, "complete, finite bars"))
        check(a <= int(b.t[0]) < a + span and int(b.dv.sum()) > 1000, (symbol, tf, "the first bar; dv"))
        check(set(b.vols) == ({"tick", "binance"} if symbol == BTC else {"tick"}), (symbol, tf, "volume sources"))
        for source, v in b.vols.items():
            check(v.shape == b.c.shape and np.isfinite(v).all() and (v >= 0).all(), (symbol, tf, source, "volume"))
        if symbol == BTC:
            check(not np.array_equal(b.vols["binance"], b.vols["tick"]), (symbol, tf, "two volume sources"))
        inside = (b.tc > T3.s_of(DV[0])) & (b.tc < z)
        edge = np.flatnonzero(inside & ~b.dv)
        check(b.dv.any() and not (b.dv & ~inside).any() and (edge.size == 0 or edge[0] > np.flatnonzero(b.dv)[-1]),
              (symbol, tf, "dv: the bars inside the span but the last ones, whose fill would follow the cut"))
        check(edge.size == DV_EDGE.get((symbol, tf), 0), (symbol, tf, "dv's edge bars"))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_every_key_bit_for_bit(symbol, real):
    """The reconciliation of record under the defaults, on every bar from the data start: ``st``'s 11 keys and
    ``pine_supertrend``'s 4 (its defaults are the inputs of every ST-PINE row), identical in both ports."""
    for tf in real.get(symbol).bars:
        sa, sb = real.run(symbol, tf, "A"), real.run(symbol, tf, "B")
        check(not differences(sa, sb), (symbol, tf, "st", "keys that differ", differences(sa, sb)))
        pa, pb = real.run(symbol, tf, "A", "pine"), real.run(symbol, tf, "B", "pine")
        check(not pine_differences(pa, pb), (symbol, tf, "pine_supertrend", "keys that differ",
                                             pine_differences(pa, pb)))
        check(sa["change"].sum() > 30 and (pa["buy"] | pa["sell"]).sum() > 30, (symbol, tf, "events exist"))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_every_reading_bit_for_bit(symbol, real):
    """``st`` under each shared reading alone, the ``ta.supertrend``-like combination, and the input
    ``change_atr=False`` (alone and with trap 1's alternative): every key, both ports."""
    cases = [{k: v} for k, v in ALTERNATIVES.items()] + [COMBO, dict(change_atr=False),
                                                          dict(change_atr=False, sma_tr0="hl")]
    for tf in real.get(symbol).bars:
        for kw in cases:
            bad = differences(real.run(symbol, tf, "A", **kw), real.run(symbol, tf, "B", **kw))
            check(not bad, (symbol, tf, "st", kw, "keys that differ", bad))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_volume_is_not_read(symbol, real):
    """The script reads no volume: each source ``Context3`` serves (the tick volume; for BTC also the Binance volume
    of the klines load3 set, the one the fixture passes) and none give the same bits, in both ports.
    ``pine_supertrend`` takes no volume (section 3)."""
    for tf, b in real.get(symbol).bars.items():
        ra, rb = real.run(symbol, tf, "A"), real.run(symbol, tf, "B")
        check(not differences(A.st(b.o, b.h, b.l, b.c), ra), (symbol, tf, "A without a volume"))
        for source, v in b.vols.items():
            check(not differences(A.st(b.o, b.h, b.l, b.c, v), ra), (symbol, tf, f"A with the {source} volume"))
            if v is not b.v:
                check(not differences(B.st(b.o, b.h, b.l, b.c, v), rb), (symbol, tf, f"B with the {source} volume"))
        check(not differences(B.st(b.o, b.h, b.l, b.c), rb), (symbol, tf, "B without a volume"))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_event_tables_are_identical(symbol, real):
    """Each function's event table in both ports (bar, times, side, close, line; the script's crossed level too),
    identical byte for byte. The script's flips alternate from a sell (it starts up, trap 8); ST-PINE's events
    alternate from a buy (the built-in starts down). The script's close is beyond the level it crossed, and its label
    sits on the bar's own band."""
    for tf, b in real.get(symbol).bars.items():
        for fn in ("st", "pine"):
            ra, rb = real.run(symbol, tf, "A", fn), real.run(symbol, tf, "B", fn)
            ta, tb = event_table(ra, b, fn == "st"), event_table(rb, b, fn == "st")
            check(list(ta) == list(tb) and all(ta[k].dtype == tb[k].dtype and
                                               np.array_equal(ta[k].view(np.uint8), tb[k].view(np.uint8)) for k in ta),
                  (symbol, tf, fn, "the event tables"))
            side = ta["side"]
            check(side.size > 0 and side[0] == (-1 if fn == "st" else 1) and np.all(side[1:] != side[:-1]),
                  (symbol, tf, fn, "the events alternate, from the start's side"))
            if fn == "st":
                buy = side == 1
                check(np.all(ta["close"][buy] > ta["crossed"][buy]) and np.all(ta["close"][~buy] < ta["crossed"][~buy]),
                      (symbol, tf, fn, "each close beyond the level it crossed"))
                check(np.array_equal(ta["line"], np.where(buy, ra["up"][ta["bar"]], ra["dn"][ta["bar"]])),
                      (symbol, tf, fn, "the label on the bar's band"))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_recorded_dv_counts(symbol, real):
    """The dv counts recorded (``RECORDED``, ``RECORDED_PINE``), for both ports: a guard against either port
    changing (counts over dv, no profit or loss). They include the comparison PREREG 6.1's control asks for: the dv
    bars on which ST-PINE's flips, and its trend, differ from the script's."""
    for tf, b in real.get(symbol).bars.items():
        want, want_p = RECORDED[(symbol, tf)], RECORDED_PINE[(symbol, tf)]
        for port in ("A", "B"):
            s, p = real.run(symbol, tf, port), real.run(symbol, tf, port, "pine")
            check(np.array_equal(s["change"], s["buy"] | s["sell"]) and not (s["buy"] & s["sell"]).any() and
                  not (p["buy"] & p["sell"]).any(), (symbol, tf, port, "events"))
            got = dv_counts(s, b)
            assert got == want, (symbol, tf, port, "st", got)
            got_p = dv_counts(p, b)[1:] + pine_against_st(p, s, b)
            assert got_p == want_p, (symbol, tf, port, "pine_supertrend", got_p)
        assert sum(want[3]) == want[1] + want[2] and sum(want_p[2]) == want_p[0] + want_p[1]


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_st_pine_is_the_scripts_port_under_its_ta_supertrend_readings(symbol, real):
    """Port A's documented relation (its docstring, "How it differs from st") on every bar of the real series, pass or
    fail: ``st`` with ``nz_fallback="zero", ratchet_strict=False, flip_band="current", trend0=-1`` differs from
    ``pine_supertrend`` only (d) where it flips on bar 9, the first ATR bar, or (e) after a bar whose two final bands
    coincide. Neither occurs on these bars, so the two have the same trend and events on every bar, and the same line
    from bar 1 on (bar 0: 0.0 here, NaN there)."""
    for tf, b in real.get(symbol).bars.items():
        p, q = real.run(symbol, tf, "A", "pine"), real.run(symbol, tf, "A", **COMBO)
        check(not q["change"][9], (symbol, tf, "(d): the combination does not flip on bar 9"))
        with np.errstate(invalid="ignore"):
            check(not np.any(q["up"][9:] == q["dn"][9:]), (symbol, tf, "(e): the final bands never coincide"))
        check(all(np.array_equal(p[k], q[k]) for k in ("trend", "buy", "sell")),
              (symbol, tf, "the same trend and events on every bar"))
        check(same_values(p["line"][1:], q["line"][1:]) and p["line"][0] == 0.0 and np.isnan(q["line"][0]),
              (symbol, tf, "the same line from bar 1 on"))


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_the_readings_that_change_nothing_here(symbol, real):
    """On these bars no close is ever exactly on a level of l.14 / l.17 / l.20, and none lies between up1 and this
    bar's ratcheted up (or dn and dn1). So the strictness readings and the current-band reading change no key; the
    zero fallback changes only up1 / dn1 on bars 0-9; the -1 start changes one event, at or before the script's first
    flip; and the combination of the four (``ta.supertrend``'s ways, roughly) changes nothing from the script's first
    flip on. The previous-band reading moves flips. Pass or fail only (``porting/st.md`` has the dv counts)."""
    for tf, b in real.get(symbol).bars.items():
        r = real.run(symbol, tf, "A")
        c1 = np.r_[NAN, b.c[:-1]]
        with np.errstate(invalid="ignore"):
            check(not np.any((c1 == r["up1"]) | (c1 == r["dn1"]) | (b.c == r["up1"]) | (b.c == r["dn1"])),
                  (symbol, tf, "no close on a level"))
            check(not np.any(((b.c < r["up"]) & (b.c >= r["up1"])) | ((b.c > r["dn"]) & (b.c <= r["dn1"]))),
                  (symbol, tf, "no close between the two levels"))
        for kw in (dict(ratchet_strict=False), dict(flip_strict=False), dict(flip_band="current")):
            check(not differences(real.run(symbol, tf, "A", **kw), r), (symbol, tf, kw, "changes nothing"))
        zero = real.run(symbol, tf, "A", nz_fallback="zero")
        check(differences(zero, r) == ["up1", "dn1"], (symbol, tf, "the zero fallback: up1 / dn1 only"))
        for k in ("up1", "dn1"):                                # 0.0 where the script has NaN (bars 0-8) or its raw
            check(np.all(zero[k][:10] == 0.0) and                # band (bar 9); the same bits from bar 10 on
                  np.array_equal(zero[k][10:].view(np.uint64), r[k][10:].view(np.uint64)), (symbol, tf, k, "zero"))
        ch = np.flatnonzero(r["change"])
        check(ch.size > 0 and r["sell"][ch[0]], (symbol, tf, "the script starts up: its first flip is a sell"))
        first = int(ch[0])
        for kw in (dict(trend0=-1), COMBO):
            # started down, one event differs: a buy before the script's first flip (a close above dn1 came first),
            # or, when the first close beyond a band is that sell's, no event there (the trend is down already)
            q = real.run(symbol, tf, "A", **kw)
            moved = np.flatnonzero(q["change"] != r["change"])
            ok = len(moved) == 1 and moved[0] <= first and (
                (moved[0] < first and q["buy"][moved[0]]) or (moved[0] == first and not q["change"][first]))
            check(ok and np.array_equal(q["trend"][first:], r["trend"][first:]), (symbol, tf, kw, "the start"))
        check(differences(real.run(symbol, tf, "A", prev_band="raw"), r), (symbol, tf, "the raw previous band"))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_third_opinion_external_supertrend(symbol, real):
    """``external._supertrend`` (spec section 9; FINAL10's, the ladder's and the silver study's classic Supertrend)
    with its own ``wilder_atr`` has the same flip bars from bar 10 on (its ATR differs in the last bits only: it seeds
    with ``np.mean``), and fed port A's ATR the same trend from bar 9 on (it has 0 before)."""
    for tf, b in real.get(symbol).bars.items():
        r = real.run(symbol, tf, "A")
        ext = X._supertrend(b.h, b.l, b.c, X.wilder_atr(b.h, b.l, b.c, 10), 3.0)
        check(set((np.flatnonzero(np.diff(ext[9:]) != 0) + 10).tolist()) ==
              set((np.flatnonzero(r["change"][10:]) + 10).tolist()), (symbol, tf, "its flip bars"))
        own = X._supertrend(b.h, b.l, b.c, r["atr"], 3.0)
        check(np.all(own[:9] == 0) and np.array_equal(own[9:], r["trend"][9:].astype(np.int64)),
              (symbol, tf, "fed port A's ATR"))


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_cuts_change_nothing_before_them(symbol, real):
    """No look-ahead (PREREG 5.6's truncation check) at 2021-01-01 and at PREREG 7.5's look-ahead cuts 2024-01-01 and
    2026-11-01: both functions in both ports, on the bars that close by the cut, give the full run's values on those
    bars, and the two ports agree there."""
    for tf, b in real.get(symbol).bars.items():
        for cut in CUTS:
            k = int(np.searchsorted(b.tc, T3.s_of(cut), side="right"))
            part = [x[:k] for x in (b.o, b.h, b.l, b.c)]
            for fn, keys, dtypes in (("st", A.KEYS, DTYPES), ("pine", A.PINE_KEYS, PINE_DTYPES)):
                ra, rb = both(*part) if fn == "st" else pine_both(*part)
                full = real.run(symbol, tf, "A", fn)
                check(not differences(ra, rb, keys, dtypes), (symbol, tf, fn, cut, "the two ports on the cut bars"))
                check(not differences(ra, {key: v[:k] for key, v in full.items()}, keys, dtypes),
                      (symbol, tf, fn, cut, "the cut bars against the full run"))
