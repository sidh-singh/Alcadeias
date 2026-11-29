"""
Port B (the oracle) of KivancOzbilgic's Supertrend, ``tests/tradeiq3_oracle_st.py`` (TradeIQ study 4; the
specification is ``backtest_results/tradeiq_supertrend/survey/spec_st.md``).

0. The contract: the signature and its defaults, ``KEYS`` and the dtypes, the refusals, the inputs left alone,
   ``v`` never read, the sources of l.5.
1. Pine's built-ins equal study 1's verified helpers bit for bit (spec section 3). ``atr`` is ``tradeiq_ind.atr``, and
   ``atr2`` is ``tradeiq_ind.sma`` of ``tr(false)``, for periods 1, 2, 3, 10 and 50. The call sites also work on their
   own.
2. One hand-computed test per trap of the spec's section 8 (13 rows), named after it.
   - Each builds its bars by hand and states the expected values with their arithmetic.
   - Wherever values are asserted exactly, the bars sit on a binary-exact grid with every true range equal, so the
     ATR and the bands are exact.
   - Where a wrong reading is easy to write, the test shows that the reading's keyword gives another value.
3. The spec's other cases:
   - the first-value table (section 4) and the event table;
   - a one-step vectorised formulation of l.12-26, and the segment closed form of the bands;
   - the mirror symmetry;
   - the third opinion ``external._supertrend`` (section 9) with its known differences;
   - the synthetic grid of section 9: periods 1, 2, 3, 10, 50; multipliers 0.5, 3, 10; both ATRs; fine and 0.5
     price grids with trending and flat stretches and gaps; series cut to 0-30 bars;
   - the sharpness of every reading (section 9, "Is the test sharp?").

   A plain 0.5 grid makes no exact equality between a close and a band, because the ATR leaves the grid. The "tie
   walk" below keeps every true range at exactly 1, so that the ATR is exactly 1 and equalities are frequent.
4. Truncation invariance: the outputs up to bar T are unchanged when the bars after T are removed.
5. Real bars (skipped when the tick store is absent):
   - gold and BTC 1H / 4H / 1D through study 4's shim (PREREG 3.3): ``tradeiq3_market.load3(symbol,
     end="2026-11-13")`` and ``Context3(mk).bars(tf)``, from each data start, and nothing at or after 2026-11-13
     00:00 UTC; the volume ``Context3`` serves (gold's tick volume, BTC's Binance volume from the klines load3 set,
     PREREG 2.3) and the tick volume, neither of them read;
   - it runs, and every value the contract defines exists where it should;
   - the helpers, the vectorised formulation and the mirror agree bit for bit;
   - the third opinion agrees on every flip bar, and a cut at one T changes nothing before it;
   - the oracle's claims about the readings that change nothing ("What the readings change on our bars") hold;
   - ``pine_supertrend`` (section 6) on the same bars: the invariants of ``check_pine`` (study 1's ATR, the
     vectorised formulation of the manual's steps, the warm-up map, the events), and the cut.
   Indicator values only, and no count is recorded: every check reports pass or fail (``check``), never a value, a
   bar or a count (PREREG 3.4; 11, item 9). Section 5 loads the M1 bars of one symbol at a time.
6. ``pine_supertrend``, port B of TradingView's ``ta.supertrend`` (the ST-PINE control of PREREG 6.1; the oracle's
   section "ta.supertrend"). Synthetic bars (its real-bar checks are in section 5):
   - the contract: the signature, ``PINE_KEYS`` and the dtypes, short series, the refusals, ``o`` never read;
   - the ATR is study 1's ``tradeiq_ind.atr``, and a vectorised formulation of the manual's steps gives every bar's
     bands, direction and line from the bar before's;
   - hand-computed paths, each stating its values with their arithmetic: the warm-up and the start (the line 0.0 on
     bar 0 and na to bar P - 2, down to bar P - 1, the first test on bar P), no test on the first ATR bar, the flip
     against the current band, the ties (a close on the band does not flip, a previous close on the band keeps it),
     the previous trend read from the previous line, P = 1, and the operand a tie keeps (two zeros);
   - every series of 0-30 bars; the synthetic grid; a tie walk; truncation invariance;
   - against the script's own readings: with the four ta.supertrend shares (the current band, the >= ratchet, the
     fallback 0 and the start down) the script gives the same trend and events where neither of the other two
     differences occurs;
   - each misreading of ``PINE_READINGS`` changes the outputs on a path made for it.

Port A (``backtesting/research/tradeiq3_ind_st.py``) was not read or imported; the two are compared later.

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_st_b.py
"""

from __future__ import annotations

import inspect
import math
import os
import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.research import external as X
from backtesting.research import tradeiq3_market as T3
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_st as O  # noqa: E402

nan = math.nan
FLOATS = ("atr2", "atr", "up", "dn", "up1", "dn1", "line")
BOOLS = ("buy", "sell", "change")
ALTERNATIVES = [(k, v) for k, vals in O.READINGS.items() for v in vals[1:]]


# ───────────────────────────── helpers ─────────────────────────────

def bars(mids, closes, w=0.5):
    """Bars around given midpoints: high / low = mid +- w, so hl2 is the mid exactly on a binary grid. The closes are
    given; the open is the previous close (the first bar opens at its own close)."""
    m = np.asarray(mids, np.float64)
    c = np.asarray(closes, np.float64)
    return np.r_[c[0], c[:-1]], m + w, m - w, c.copy()


def from_tr(tr, mid=100.0):
    """Flat bars around ``mid`` whose true ranges are ``tr`` exactly (each bar contains the previous close)."""
    tr = np.asarray(tr, np.float64)
    c = np.full(tr.size, mid)
    return c.copy(), mid + tr / 2, mid - tr / 2, c


def walk(n, seed, p0=1500.0, vol=2.0, grid=None):
    """A random walk with trending and flat stretches of 50 bars and a few gaps (gold-like for p0 = 1500, BTC-like for
    p0 = 30000 and vol = 100). ``grid`` rounds every price to it."""
    rng = np.random.default_rng(seed)
    k = n // 50 + 1
    drift = np.repeat(rng.choice([-0.6, 0.0, 0.6], size=k), 50)[:n] * vol
    flat = np.repeat(rng.random(k) < 0.2, 50)[:n]
    step = rng.normal(0.0, vol, n) + drift
    step[flat] *= 0.05
    gap = rng.random(n) < 0.02
    step[gap] += rng.normal(0.0, 10.0 * vol, int(gap.sum()))
    c = p0 + np.cumsum(step)
    o = np.r_[p0, c[:-1]] + np.where(gap, rng.normal(0.0, 3.0 * vol, n), 0.0)
    wick = np.where(flat, 0.05, 1.0)
    h = np.maximum(o, c) + rng.uniform(0.0, vol, n) * wick
    l = np.minimum(o, c) - rng.uniform(0.0, vol, n) * wick
    if grid:
        o, h, l, c = (np.round(x / grid) * grid for x in (o, h, l, c))
        h = np.maximum(np.maximum(o, h), c)
        l = np.minimum(np.minimum(o, l), c)
    return o, h, l, c


def tie_walk(n, seed, p0=100.0):
    """Bars of range exactly 1 on a 0.5 grid, each containing the previous close, so every true range is 1. With a
    period that is a power of two, the ATR is then exactly 1, the bands sit on the grid, and closes land exactly on
    them on many bars."""
    rng = np.random.default_rng(seed)
    mid = np.empty(n)
    c = np.empty(n)
    mid[0] = p0
    c[0] = p0 + 0.5 * rng.integers(-1, 2)
    for t in range(1, n):
        mid[t] = c[t - 1] + 0.5 * rng.integers(-1, 2)
        c[t] = mid[t] + 0.5 * rng.integers(-1, 2)
    return np.r_[c[0], c[:-1]], mid + 0.5, mid - 0.5, c


def same(a, b) -> bool:
    """Equal dtypes and shapes, and equal bit for bit (NaN equal to NaN)."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype != b.dtype or a.shape != b.shape:
        return False
    if a.dtype.kind == "f":
        return bool(np.array_equal(a.view(np.int64), b.view(np.int64)) or np.array_equal(a, b, equal_nan=True))
    return bool(np.array_equal(a, b))


def same_all(r, q, keys=O.KEYS) -> bool:
    return all(same(r[k], q[k]) for k in keys)


def first_value(x) -> int:
    ok = np.flatnonzero(~np.isnan(x))
    return int(ok[0]) if ok.size else len(x)


def tr_false(h, l, c):
    """v4's variable ``tr`` (``tr(false)``): study 1's ``tr(true)`` with bar 0 set to na."""
    tr = I.true_range(h, l, c)
    tr[:1] = nan
    return tr


def source_np(src, o, h, l, c):
    return {"hl2": (h + l) / 2, "open": o, "high": h, "low": l, "close": c, "hlc3": (h + l + c) / 3,
            "ohlc4": (o + h + l + c) / 4}[src]


def one_step(r, o, h, l, c, multiplier=3.0, src="hl2", trend_start=1):
    """An independent, vectorised formulation of l.12-26 (the spec's section 4) from the port's own previous-bar
    values. It gives what the bands, the trend, the line and the events must be on every bar. numpy's ufuncs round
    ``s - M * atr`` twice, ``maximum`` / ``minimum`` propagate NaN like v4's max / min, and comparisons with NaN are
    false."""
    s = source_np(src, o, h, l, c)
    raw_up = s - multiplier * r["atr"]
    raw_dn = s + multiplier * r["atr"]
    U1 = np.r_[nan, r["up"][:-1]]
    D1 = np.r_[nan, r["dn"][:-1]]
    c1 = np.r_[nan, c[:-1]]
    up1 = np.where(np.isnan(U1), raw_up, U1)
    dn1 = np.where(np.isnan(D1), raw_dn, D1)
    with np.errstate(invalid="ignore"):
        hold_up = c1 > up1
        hold_dn = c1 < dn1
        U = np.where(hold_up, np.maximum(raw_up, up1), raw_up)
        D = np.where(hold_dn, np.minimum(raw_dn, dn1), raw_dn)
        T1 = np.r_[trend_start, r["trend"][:-1]].astype(np.int64)
        T = np.where((T1 == -1) & (c > dn1), 1, np.where((T1 == 1) & (c < up1), -1, T1)).astype(np.int8)
    first = np.arange(len(c)) == 0
    prev = np.r_[0, T[:-1]]
    return dict(up=U, dn=D, trend=T, line=np.where(T == 1, U, D), buy=(T == 1) & (prev == -1) & ~first,
                sell=(T == -1) & (prev == 1) & ~first, change=(T != prev) & ~first, raw_up=raw_up, raw_dn=raw_dn,
                up1=up1, dn1=dn1, hold_up=hold_up, hold_dn=hold_dn)


def check_segments(r, one):
    """Trap 12. Between two resets the lower band is the running maximum of its raw values (the upper band the running
    minimum), so every band value is exactly one of the raw bands of its segment. A segment starts at the first band
    bar and at every bar whose ratchet test fails."""
    for band, raw, acc, hold in (("up", one["raw_up"], np.maximum, one["hold_up"]),
                                 ("dn", one["raw_dn"], np.minimum, one["hold_dn"])):
        v = r[band]
        valid = np.flatnonzero(~np.isnan(v))
        if not valid.size:
            continue
        starts = sorted({int(valid[0])} | set(np.flatnonzero(~hold & ~np.isnan(v)).tolist()))
        ends = starts[1:] + [len(v)]
        for a, z in zip(starts, ends):
            assert same(v[a:z], acc.accumulate(raw[a:z])), (band, a, z)


def check_values(r, o, h, l, c, periods=10, multiplier=3.0, change_atr=True, src="hl2"):
    """The contract's NaN map and the invariants of every output (the default readings)."""
    n = len(c)
    assert tuple(r) == O.KEYS and all(v.shape == (n,) for v in r.values())
    first = periods - 1 if change_atr else periods
    t = np.arange(n)
    for k in ("atr", "up", "dn", "up1", "dn1", "line"):
        assert np.all(np.isnan(r[k][t < first])) and np.all(np.isfinite(r[k][t >= first])), k
    assert np.all(np.isnan(r["atr2"][t < periods])) and np.all(np.isfinite(r["atr2"][t >= periods]))
    assert np.all(r["atr"][t >= first] >= 0.0) and np.all(r["atr2"][t >= periods] >= 0.0)
    if not change_atr:
        assert same(r["atr"], r["atr2"])                      # l.11: the script's atr is atr2
    trend = r["trend"]
    assert set(np.unique(trend).tolist()) <= {-1, 1}          # never na, never 0
    assert np.all(trend[t < first] == 1)                      # +1 until the first band bar
    up = trend == 1
    assert not r["buy"][:1].any() and not r["sell"][:1].any() and not r["change"][:1].any()
    assert same(r["buy"][1:], up[1:] & ~up[:-1]) and same(r["sell"][1:], ~up[1:] & up[:-1])
    assert same(r["change"][1:], trend[1:] != trend[:-1])
    assert same(r["line"], np.where(up, r["up"], r["dn"]))
    if n > first:                                             # up1 / dn1: the previous bar's final band, known
        assert same(r["up1"][first + 1:], r["up"][first:-1]) and same(r["dn1"][first + 1:], r["dn"][first:-1])
        assert r["up1"][first] == r["up"][first] and r["dn1"][first] == r["dn"][first]    # the raw band, on F
    sides = [s for _, s, _ in O.flips(r)]
    assert all(a == -b for a, b in zip(sides, sides[1:]))     # buys and sells alternate
    if sides:
        assert sides[0] == -int(trend[0])
    one = one_step(r, o, h, l, c, multiplier, src)
    for k in ("up", "dn", "up1", "dn1", "line", "trend", "buy", "sell", "change"):
        assert same(one[k], r[k]), k
    check_segments(r, one)


def check_helpers(r, h, l, c, periods, change_atr=True):
    """Spec section 3: the ATR of l.11 is study 1's ``atr``, and atr2 of l.10 is its ``sma`` of ``tr(false)``."""
    assert same(r["atr2"], I.sma(tr_false(h, l, c), periods))
    if change_atr:
        assert same(r["atr"], I.atr(h, l, c, periods))


def check_mirror(o, h, l, c, **kw):
    """Prices negated (high and low swap) and the trend started down: every output mirrors, bit for bit. The ATRs are
    equal, the lower band is minus the upper band, the trend is negated, and buys and sells swap."""
    r = O.st(o, h, l, c, **kw)
    start = kw.pop("trend_start", 1)
    m = O.st(-o, -l, -h, -c, trend_start=-start, **kw)
    assert same(m["atr"], r["atr"]) and same(m["atr2"], r["atr2"])
    assert same(m["up"], -r["dn"]) and same(m["dn"], -r["up"]) and same(m["line"], -r["line"])
    assert same(m["up1"], -r["dn1"]) and same(m["dn1"], -r["up1"])
    assert same(m["trend"], (-r["trend"]).astype(np.int8))
    assert same(m["buy"], r["sell"]) and same(m["sell"], r["buy"]) and same(m["change"], r["change"])


def flip_bars(trend, start):
    """The bars from ``start`` + 1 on where the trend differs from the bar before (for the third opinion)."""
    x = np.asarray(trend, np.int64)
    return set((np.flatnonzero(np.diff(x[start:]) != 0) + start + 1).tolist())


def check_third_opinion(r, h, l, c, periods, multiplier, wilder=True):
    """``external._supertrend`` (spec section 9).
    - Fed this port's ATR, it has the same trend from the first band bar on, unless the script turned down on that bar
      (its difference 3). Before that bar it has 0 (difference 2).
    - With ``external.wilder_atr`` (difference 1: the last bits of the ATR) it has the same flip bars. This is skipped
      on bars made of exact ties, where a last bit decides a tie."""
    k = periods - 1
    own = X._supertrend(h, l, c, r["atr"], multiplier)
    assert np.all(own[:k] == 0)
    if len(c) > k and r["trend"][k] == 1:
        assert np.array_equal(own[k:], r["trend"][k:].astype(np.int64))
    if wilder:
        wild = X._supertrend(h, l, c, X.wilder_atr(h, l, c, periods), multiplier)
        assert flip_bars(wild, k) == flip_bars(r["trend"], k)


# ───────────────────────────── the hand paths ─────────────────────────────

def path_trap4():
    """A staircase up 1 a bar closing at its highs, then bar 8 closes at its low (P = 4, M = 0.25, every TR = 1, ATR =
    1, the bands mid -+ 0.25). The ratchet lifts U from 106.75 (bar 7) to 107.75 (bar 8), and C(8) = 107.5 lies
    between the two."""
    mids = [100.0 + t for t in range(9)]
    return bars(mids, [m + 0.5 for m in mids[:8]] + [107.5])


def path_trap5():
    """A staircase up 0.5 a bar closing at its mids (bars 0-6), then a pullback bar 7 (mid 102.5, closing at its high
    103), then bar 8 (mid 103) closing at its low 102.5. P = 4, M = 0.25, every TR = 1, ATR = 1."""
    mids = [100.0 + 0.5 * t for t in range(7)] + [102.5, 103.0]
    return bars(mids, mids[:7] + [103.0, 102.5])


def path_trap6():
    """The defaults (P = 10, M = 3). Bars 0-8 span 995-1005 around a close of 1000 (TR 10). Bar 9 spans 895-1105 and
    closes at its low 895 (TR 210, a 7-ATR range). Bar 10 spans 890-900 and closes at 895."""
    h = np.array([1005.0] * 9 + [1105.0, 900.0])
    l = np.array([995.0] * 9 + [895.0, 890.0])
    c = np.array([1000.0] * 9 + [895.0, 895.0])
    return np.r_[1000.0, c[:-1]], h, l, c


def path_trap7():
    """M = 0.5, P = 4, every TR = 1, so ATR = 1 and the raw bands are the bar's low and high. A staircase up 1 a bar
    closing at its highs (bars 0-5). Bar 6 (104.5-105.5) closes at its low 104.5 = U(5). Bar 7 (104-105) closes at
    its high."""
    mids = [100.0 + t for t in range(6)] + [105.0, 104.5]
    return bars(mids, [m + 0.5 for m in mids[:6]] + [104.5, 105.0])


def path_trap9():
    """P = 4, M = 0.25, every TR = 1, ATR = 1 (a 1/16 grid). Up to bar 3, a sell on bar 4, a downtrend in which the
    lower band still moves (bars 5-6), a buy on bar 7, then three bars of the new uptrend."""
    mids = [100, 100.5, 101, 101.5, 101, 100.5, 100.875, 100.75, 101.25, 101.5, 101.5]
    closes = [100, 100.5, 101, 101.5, 100.5, 101, 100.6875, 101.25, 101.25, 101.375, 101.75]
    return bars(mids, closes)


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_contract_keys_dtypes_and_signature():
    sig = inspect.signature(O.st)
    names = list(sig.parameters)
    assert names == ["o", "h", "l", "c", "v", "periods", "src", "multiplier", "change_atr"] + list(O.READINGS)
    kinds = {k: p.kind for k, p in sig.parameters.items()}
    assert all(kinds[k] is inspect.Parameter.POSITIONAL_OR_KEYWORD for k in names[:5])
    assert all(kinds[k] is inspect.Parameter.KEYWORD_ONLY for k in names[5:])
    defaults = {k: p.default for k, p in sig.parameters.items() if p.default is not inspect.Parameter.empty}
    assert defaults == dict(v=None, periods=10, src="hl2", multiplier=3.0, change_atr=True,
                            **{k: vals[0] for k, vals in O.READINGS.items()})
    assert O.KEYS == ("atr2", "atr", "up", "dn", "up1", "dn1", "trend", "line", "buy", "sell", "change")
    r = O.st(*walk(300, 1))
    assert tuple(r) == O.KEYS
    for k in FLOATS:
        assert r[k].dtype == np.float64 and r[k].shape == (300,), k
    assert r["trend"].dtype == np.int8
    for k in BOOLS:
        assert r[k].dtype == np.bool_, k
    for n in (0, 1, 2):
        rr = O.st(*(x[:n] for x in walk(5, 2)))
        assert tuple(rr) == O.KEYS and all(v.shape == (n,) for v in rr.values())


def test_inputs_refused_and_left_alone():
    o, h, l, c = walk(120, 3)
    keep = [x.copy() for x in (o, h, l, c)]
    O.st(o, h, l, c)
    assert all(same(a, b) for a, b in zip(keep, (o, h, l, c)))
    bad = c.copy()
    bad[50] = nan
    with pytest.raises(ValueError):
        O.st(o, h, l, bad)
    bad = h.copy()
    bad[3] = math.inf
    with pytest.raises(ValueError):
        O.st(o, bad, l, c)
    with pytest.raises(ValueError):
        O.st(o, h, l, c[:-1])
    with pytest.raises(ValueError):
        O.st(o, h, l, np.c_[c, c])
    with pytest.raises(ValueError):
        O.st(o, h, l, c, v=np.ones(5))
    for bad_periods in (0, -1, 1.5, True, "10", nan, math.inf, None):
        with pytest.raises(ValueError):
            O.st(o, h, l, c, periods=bad_periods)
    for bad_mult in (nan, math.inf, True, "3", None):
        with pytest.raises(ValueError):
            O.st(o, h, l, c, multiplier=bad_mult)
    for bad_flag in (1, 0, "yes", None):
        with pytest.raises(ValueError):
            O.st(o, h, l, c, change_atr=bad_flag)
    for bad_src in ("hlcc4", "HL2", None, 3):
        with pytest.raises(ValueError):
            O.st(o, h, l, c, src=bad_src)
    bad_readings = dict(sma_tr=["false", True], atr_ma=["wma", None], trend_up=[0, True, 1.0], flip_band=["next"],
                        prev_band=[""], nz_fallback=[0, None], ratchet_strict=[1, "True"], flip_strict=[None, 0],
                        trend_start=[0, True, 2], bands=["none"], fused=[1], precision=[-1, 2.0, True, "2"],
                        change_bar0=[0, None])
    for k, values in bad_readings.items():
        for value in values:
            with pytest.raises(ValueError):
                O.st(o, h, l, c, **{k: value})
    with pytest.raises(TypeError):
        O.st(o, h, l, c, None, 10)                            # every input is keyword-only
    with pytest.raises(TypeError):
        O.st(o, h, l, c, show_signals=True)                   # l.8-9 are display only and not accepted
    assert same_all(O.st(o, h, l, c, periods=10.0, multiplier=3), O.st(o, h, l, c))     # integral float, int
    assert same_all(O.st(o, h, l, c, periods=np.int64(10), change_atr=np.bool_(True)), O.st(o, h, l, c))


def test_volume_is_never_read():
    """``v`` is in the signature for the study's shared contract only (the script reads no volume)."""
    o, h, l, c = walk(400, 4)
    r = O.st(o, h, l, c)
    for v in (np.zeros(400), np.full(400, nan), np.arange(400.0) * 1e9):
        assert same_all(O.st(o, h, l, c, v=v), r)


def test_sources():
    """l.5: on the first band bar U = s - M * atr exactly (no ratchet can hold there), for every source."""
    o, h, l, c = walk(200, 5)
    want = dict(hl2=(h + l) / 2, open=o, high=h, low=l, close=c, hlc3=(h + l + c) / 3, ohlc4=(o + h + l + c) / 4)
    assert set(want) == set(O.SOURCES) and O.SOURCES[0] == "hl2"
    for src, s in want.items():
        r = O.st(o, h, l, c, src=src)
        assert r["up"][9] == s[9] - 3.0 * r["atr"][9] and r["dn"][9] == s[9] + 3.0 * r["atr"][9], src
        check_values(r, o, h, l, c, src=src)
        assert same(r["atr"], O.st(o, h, l, c)["atr"]), src  # the source moves the bands, not the ATR
    assert same_all(O.st(o, h, l, c, src="hl2"), O.st(o, h, l, c))


# ───────────────────────────── 1. Pine's built-ins (spec section 3) ─────────────────────────────

@pytest.mark.parametrize("periods", [1, 2, 3, 10, 50])
def test_atr_and_atr2_equal_study1_helpers(periods):
    for seed, p0, vol in ((6, 1500.0, 2.0), (7, 30000.0, 100.0)):
        o, h, l, c = walk(2000, seed + periods, p0, vol)
        r = O.st(o, h, l, c, periods=periods)
        check_helpers(r, h, l, c, periods)
        assert first_value(r["atr"]) == periods - 1 and first_value(r["atr2"]) == periods


def test_call_sites_on_their_own():
    """``Sma`` adds x[i] / n newest first; ``Rma`` runs its ``sma`` only while its own previous value is na; ``Atr``
    takes the chart's high[1] / close[1]."""
    s = O.Sma(3)
    got = [s(x) for x in (3.0, 6.0, 9.0, nan, 12.0, 15.0, 18.0, 21.0)]
    assert all(math.isnan(g) for g in got[:2]) and got[2] == 9.0 / 3 + 6.0 / 3 + 3.0 / 3
    assert all(math.isnan(g) for g in got[3:6]) and got[6] == 18.0 / 3 + 15.0 / 3 + 12.0 / 3  # na in the window
    assert got[7] == 21.0 / 3 + 18.0 / 3 + 15.0 / 3
    rm = O.Rma(4)
    vals = [rm(x) for x in (4.0, 8.0, 4.0, 12.0, 8.0)]
    assert all(math.isnan(v) for v in vals[:3]) and vals[3] == 7.0 and vals[4] == 0.25 * 8.0 + 0.75 * 7.0
    assert len(rm.sma.x) == 4                                # the seed's sma ran on the first four executions only
    e = O.Ema(3)
    assert [e(x) for x in (6.0, 3.0, 9.0)] == [6.0, 4.5, 6.75]           # alpha = 0.5, seeded with the first value
    a = O.Atr(2)
    assert math.isnan(a(103.0, 97.0, nan, nan)) and a.tr == 6.0           # bar 0: high - low
    assert a(112.0, 109.0, 103.0, 100.0) == 6.0 / 2 + 12.0 / 2 and a.tr == 12.0   # max(3, |112 - 100|, |109 - 100|)
    assert a(101.0, 99.0, 112.0, 111.0) == 0.5 * 12.0 + 0.5 * 9.0 and a.tr == 12.0  # max(2, 10, 12)
    with pytest.raises(ValueError):
        O.Sma(0)


# ───────────────────────────── 2. the traps (spec section 8) ─────────────────────────────

def test_trap01_tr_variable_vs_atr_call():
    """l.10 averages v4's VARIABLE ``tr`` = ``tr(false)``, na on bar 0. With P = 3, atr2 starts on bar 3 and the ATR
    call of l.11 on bar 2. True ranges 6, 3, 9, 3, 12, ... (flat bars around 100)."""
    o, h, l, c = from_tr([6, 3, 9, 3, 12, 6, 9, 3, 6, 12, 3, 9])
    r = O.st(o, h, l, c, periods=3)
    assert first_value(r["atr"]) == 2 and first_value(r["atr2"]) == 3
    assert r["atr"][2] == 6.0                                  # 9/3 + 3/3 + 6/3, bar 0's range included
    assert r["atr2"][3] == 5.0 and r["atr2"][4] == 8.0         # (3 + 9 + 3) / 3, (12 + 3 + 9) / 3: bars 1..3, 2..4
    alt = O.st(o, h, l, c, periods=3, sma_tr="true")           # tr(true) in the SMA: from bar 2, with bar 0's range
    assert first_value(alt["atr2"]) == 2 and alt["atr2"][2] == 6.0
    assert same(alt["atr2"][3:], r["atr2"][3:])                 # bar 0 has left the window
    # with change_atr false the script's atr IS atr2, so the bands start on bar 3 (bar 2 with the misreading)
    s = O.st(o, h, l, c, periods=3, change_atr=False)
    assert same(s["atr"], s["atr2"]) and first_value(s["up"]) == 3
    assert first_value(O.st(o, h, l, c, periods=3, change_atr=False, sma_tr="true")["up"]) == 2
    # the defaults: atr from bar 9, atr2 from bar 10
    d = O.st(*walk(40, 8))
    assert first_value(d["atr"]) == 9 and first_value(d["atr2"]) == 10


def test_trap02_atr_is_wilder_rma_seeded_with_sma():
    """``atr(P)`` = Wilder's RMA of ``tr(true)``, seeded on bar P - 1 with the SMA of the first P true ranges, then
    alpha * TR + (1 - alpha) * prev with alpha = 1 / P."""
    tr = [6, 3, 9, 3, 12, 6, 9, 3, 6, 12, 3, 9]
    o, h, l, c = from_tr(tr)
    r = O.st(o, h, l, c, periods=3)                             # the spec's 12 hand bars, P = 3
    a = [nan, nan, 9.0 / 3 + 3.0 / 3 + 6.0 / 3]
    for x in tr[3:]:
        a.append((1.0 / 3) * x + (1.0 - 1.0 / 3) * a[-1])
    assert same(r["atr"], np.array(a))
    assert same(r["atr"], I.atr(h, l, c, 3))
    exact = [None, None, Fraction(18, 3)]                       # the exact rational recursion: within 4 ulps
    for x in tr[3:]:
        exact.append(Fraction(1, 3) * x + Fraction(2, 3) * exact[-1])
    for t in range(2, 12):
        assert abs(Fraction(r["atr"][t]) - exact[t]) <= 4 * Fraction(float(np.spacing(r["atr"][t])))
    assert r["atr"][3] == 5.0 and r["atr"][4] == pytest.approx(22 / 3, rel=1e-15)   # 12/3 + (2/3) 5
    # the misreadings give other numbers: an SMA of tr(true) (8 on bar 4), an EMA seeded on bar 0 (alpha = 0.5)
    sma = O.st(o, h, l, c, periods=3, atr_ma="sma")["atr"]
    assert sma[2] == 6.0 and sma[3] == 5.0 and sma[4] == 8.0 and abs(sma[4] - r["atr"][4]) > 0.6
    ema = O.st(o, h, l, c, periods=3, atr_ma="ema")["atr"]
    assert list(ema[:5]) == [6.0, 4.5, 6.75, 4.875, 8.4375]
    # P = 4 on integers: alpha = 0.25 and 0.75 are exact, so the float recursion IS the rational one
    tr4 = [4, 8, 4, 12, 8, 4, 16, 4, 8, 12, 4, 8]
    o, h, l, c = from_tr(tr4)
    r4 = O.st(o, h, l, c, periods=4)["atr"]
    want = Fraction(12, 4) + Fraction(4, 4) + Fraction(8, 4) + Fraction(4, 4)         # 7, newest first
    assert np.all(np.isnan(r4[:3])) and Fraction(r4[3]) == want == 7
    for t in range(4, 12):
        want = Fraction(1, 4) * tr4[t] + Fraction(3, 4) * want
        assert Fraction(r4[t]) == want, t
    assert r4[4] == 7.25 and r4[6] == 8.828125


def test_trap03_plus_one_is_up():
    """+1 = up: the line is the lower band, under the price. -1 = down: the upper band, above it. ``trend_up=-1``
    (the convention of ta.supertrend and the Volume SuperTrend AI) negates the trend and nothing else."""
    o, h, l, c = path_trap5()
    r = O.st(o, h, l, c, periods=4, multiplier=0.25)
    assert list(r["trend"]) == [1] * 8 + [-1]
    assert np.all(r["line"][3:8] < c[3:8]) and r["line"][8] > c[8]
    assert same(r["line"][3:8], r["up"][3:8]) and r["line"][8] == r["dn"][8] == 103.25
    alt = O.st(o, h, l, c, periods=4, multiplier=0.25, trend_up=-1)
    assert same(alt["trend"], (-r["trend"]).astype(np.int8))
    assert same_all(alt, r, [k for k in O.KEYS if k != "trend"])


def test_trap04_not_ta_supertrend_current_band():
    """(a) l.20 tests the close against the PREVIOUS bar's final band. Here C(8) = 107.5 lies between U(7) = 106.75
    and U(8) = 107.75. The script holds the uptrend (107.5 >= 106.75); a port testing against the current band (as
    ta.supertrend does) sells on bar 8. (b) and (c) are traps 7 and 6."""
    o, h, l, c = path_trap4()
    r = O.st(o, h, l, c, periods=4, multiplier=0.25)
    assert np.all(r["atr"][3:] == 1.0)
    assert list(r["up"][3:]) == [102.75, 103.75, 104.75, 105.75, 106.75, 107.75]      # mid - 0.25, ratcheted up
    assert r["up"][7] == r["up1"][8] <= c[8] < r["up"][8]
    assert np.all(r["trend"] == 1) and not r["sell"].any() and r["line"][8] == 107.75
    cur = O.st(o, h, l, c, periods=4, multiplier=0.25, flip_band="current")
    assert O.flips(cur) == [(8, -1, 108.25)]                    # sold at D(8) = 108 + 0.25
    assert same_all(cur, r, ("atr2", "atr", "up", "dn", "up1", "dn1"))     # the bands do not depend on the flip
    for k in O.KEYS:
        assert same(cur[k][:8], r[k][:8]), k


def test_trap05_previous_band_is_the_final_band():
    """The previous ``up`` that l.13 reads is the band the previous bar ENDED with, after its ratchet. U holds at
    102.75 on bars 6-8 (the ratchet held twice, over the pullback of bar 7, whose raw band is 102.25). Bar 8 closes at
    102.5 < U(7) = 102.75: sell. With the previous bar's RAW band (102.25) there is no sell."""
    o, h, l, c = path_trap5()
    r = O.st(o, h, l, c, periods=4, multiplier=0.25)
    assert list(r["up"][3:]) == [101.25, 101.75, 102.25, 102.75, 102.75, 102.75]
    assert list(r["dn"][3:]) == [101.75, 101.75, 102.75, 102.75, 102.75, 103.25]
    assert (h[7] + l[7]) / 2 - 0.25 == 102.25 < r["up"][7]     # bar 7's raw band, under the held band
    assert O.flips(r) == [(8, -1, 103.25)] and r["up1"][8] == 102.75
    raw = O.st(o, h, l, c, periods=4, multiplier=0.25, prev_band="raw")
    assert O.flips(raw) == [] and raw["line"][8] == 102.75 and raw["up1"][8] == 102.25
    assert raw["dn"][5] == 102.25 and r["dn"][5] == 102.75     # D(4) held at 101.75 resets; raw D(4) = 102.25 holds


def test_trap06_nz_falls_back_to_the_raw_band():
    """On the first band bar the previous bar's ``up`` is na and l.13 falls back to THIS bar's raw band. Bar 9 has a
    7-ATR range (210 against an ATR of 30) and closes at its low, 895, below its own raw band 910: the script sells on
    bar 9. With ta.supertrend's fallback to 0 the test is 895 < 0, so the sell waits for bar 10. external._supertrend
    (difference 3: no test on its first ATR bar) also sells on bar 10."""
    o, h, l, c = path_trap6()
    r = O.st(o, h, l, c)
    assert r["atr"][9] == 30.0                                   # 210/10 + 9 x 10/10, newest first
    assert (r["up"][9], r["dn"][9]) == (910.0, 1090.0)           # 1000 -+ 3 x 30
    assert h[9] - l[9] == 7 * r["atr"][9] and r["up1"][9] == 910.0 and np.all(np.isnan(r["up1"][:9]))
    assert O.flips(r) == [(9, -1, 1090.0)] and list(r["trend"]) == [1] * 9 + [-1, -1]
    assert r["atr"][10] == 28.0 and (r["up"][10], r["dn"][10]) == (811.0, 979.0)       # 0.1 x 10 + 0.9 x 30
    zero = O.st(o, h, l, c, nz_fallback="zero")
    assert O.flips(zero) == [(10, -1, 979.0)] and zero["line"][9] == 910.0
    assert np.all(zero["up1"][:10] == 0.0) and np.all(zero["dn1"][:10] == 0.0) and zero["up1"][10] == 910.0
    assert same_all(zero, r, ("atr", "atr2", "up", "dn"))       # max(910, 0) = 910 and the 0 never holds D
    ext = X._supertrend(h, l, c, r["atr"], 3.0)
    assert list(ext) == [0] * 9 + [1, -1]


def test_trap07_strict_tests():
    """Equality resets the band (l.14, l.17) and does not flip (l.20).
    - Bar 6 closes at 104.5 = U(5) exactly: no sell (a <= test would sell).
    - Its close is then exactly on U(6) = 104.5, so U(7) resets to its raw value 104 (a >= ratchet holds 104.5).
    - The upper band shows the mirror on bar 4: C(3) = D(3) = 103.5 resets D(4) to 104.5 (a <= ratchet holds
      103.5)."""
    o, h, l, c = path_trap7()
    r = O.st(o, h, l, c, periods=4, multiplier=0.5)
    assert np.all(r["atr"][3:] == 1.0)
    assert list(r["up"][3:]) == [102.5, 103.5, 104.5, 104.5, 104.0]
    assert c[6] == r["up"][5] == r["up"][6] and np.all(r["trend"] == 1) and O.flips(r) == []
    assert c[3] == r["dn"][3] == 103.5 and r["dn"][4] == 104.5
    ge = O.st(o, h, l, c, periods=4, multiplier=0.5, ratchet_strict=False)
    assert ge["up"][7] == 104.5 and ge["dn"][4] == 103.5
    le = O.st(o, h, l, c, periods=4, multiplier=0.5, flip_strict=False)
    assert O.flips(le) == [(6, -1, 105.5)]
    # the mirror image (prices negated, the trend started down) exercises the other side of each test
    check_mirror(o, h, l, c, periods=4, multiplier=0.5)
    m = O.st(-o, -l, -h, -c, periods=4, multiplier=0.5, trend_start=-1)
    assert O.flips(m) == [] and O.flips(O.st(-o, -l, -h, -c, periods=4, multiplier=0.5, trend_start=-1,
                                             flip_strict=False)) == [(6, 1, -105.5)]


def test_trap08_trend_starts_up():
    """l.18-19: +1 on bar 0, whatever bar 0 does, and +1 until the first band bar. Started down instead, the same
    staircase gets a first buy on bar 4 that the script does not have."""
    m = 100 + 0.5 * np.arange(8)
    o, h, l, c = np.r_[m[0], m[:-1]], m + 0.5, m - 0.5, m.copy()
    r = O.st(o, h, l, c, periods=4, multiplier=0.25)
    assert np.all(r["trend"] == 1) and O.flips(r) == []
    down = O.st(o, h, l, c, periods=4, multiplier=0.25, trend_start=-1)
    assert list(down["trend"]) == [-1] * 4 + [1] * 4 and O.flips(down) == [(4, 1, 101.75)]
    # a falling bar 0 and a falling warm-up do not change the start
    f = O.st(*bars([100.0, 99.0, 98.0, 97.0, 96.0], [99.5, 98.5, 97.5, 96.5, 95.5]), periods=4, multiplier=0.25)
    assert list(f["trend"][:3]) == [1, 1, 1]


def test_trap09_both_bands_every_bar():
    """Both bands run on every bar whatever the trend, and nothing resets at a flip (P = 4, M = 0.25, ATR = 1).
    - Sell on bar 4, buy on bar 7.
    - In the downtrend the lower band still moves: bar 5 closed above it, so U(6) = max(100.625, 100.25).
    - On the buy bar U holds 100.625, the level the downtrend left, above bar 7's raw 100.5. The line starts there.
    - In the new uptrend the upper band holds 101.5 on bars 9-10, below the raw 101.75.
    - A port that ratchets only the plotted band ("active"), or restarts the new band at a flip ("reset"), starts the
      line at the raw 100.5."""
    o, h, l, c = path_trap9()
    r = O.st(o, h, l, c, periods=4, multiplier=0.25)
    assert np.all(r["atr"][3:] == 1.0)
    assert O.flips(r) == [(4, -1, 101.25), (7, 1, 100.625)]
    assert list(r["up"][3:]) == [101.25, 101.25, 100.25, 100.625, 100.625, 101.0, 101.25, 101.25]
    assert list(r["dn"][3:]) == [101.75, 101.25, 100.75, 101.125, 101.0, 101.5, 101.5, 101.5]
    assert c[5] > r["up"][5] and r["up"][6] > r["up"][5]                       # moved during the downtrend
    assert (h[7] + l[7]) / 2 - 0.25 == 100.5 < r["up"][7] == r["line"][7]     # carried into the buy bar
    assert (h[9] + l[9]) / 2 + 0.25 == 101.75 > r["dn"][9] == r["dn"][10]      # D ratchets in the uptrend
    act = O.st(o, h, l, c, periods=4, multiplier=0.25, bands="active")
    res = O.st(o, h, l, c, periods=4, multiplier=0.25, bands="reset")
    for alt in (act, res):
        assert O.flips(alt) == [(4, -1, 101.25), (7, 1, 100.5)] and alt["line"][7] == 100.5
    assert act["dn"][9] == act["dn"][10] == 101.75 and res["dn"][9] == 101.5     # they differ off the line only
    assert same_all(act, res, ("line", "trend", "buy", "sell", "change"))


def test_trap10_two_roundings():
    """l.12 / l.15: the product M * atr is rounded, then the sum (no fused multiply-add). On every bar where the band
    takes its raw value (a reset, or a ratchet whose maximum is the raw band), it is numpy's two-rounding
    s -+ M * atr, bit for bit. A fused computation (one rounding, ``fused=True``) differs in the last bit on some
    bars, by at most one ulp, and its bands use the fused value."""
    o, h, l, c = walk(3000, 9, 30000.0, 100.0)
    s = (h + l) / 2
    r = O.st(o, h, l, c)
    one = one_step(r, o, h, l, c)
    two = s - 3.0 * r["atr"]
    fresh = np.isfinite(r["up"]) & (~one["hold_up"] | (two > one["up1"]))
    assert fresh.sum() > 1000 and same(r["up"][fresh], two[fresh])
    fused = np.array([nan if math.isnan(a) else float(Fraction(x) - Fraction(3.0) * Fraction(a))
                      for x, a in zip(s, r["atr"])])
    ok = np.isfinite(fused)
    assert np.sum(fused[ok] != two[ok]) >= 10
    assert np.all(np.abs(fused[ok] - two[ok]) <= np.spacing(np.abs(two[ok])))
    f = O.st(o, h, l, c, fused=True)
    assert same(f["atr"], r["atr"])
    f1 = np.r_[nan, f["up"][:-1]]
    up1 = np.where(np.isnan(f1), fused, f1)
    with np.errstate(invalid="ignore"):
        fresh_f = np.isfinite(f["up"]) & (~(np.r_[nan, c[:-1]] > up1) | (fused > up1))
    assert same(f["up"][fresh_f], fused[fresh_f])
    assert not same(f["up"], r["up"])


def test_trap11_precision_is_display_only():
    """``precision=2`` (l.2) formats the status line: the bands keep every bit. Rounding the raw bands to 2 decimals
    (the misreading) puts every reset band on the 0.01 grid."""
    o, h, l, c = walk(800, 10, p0=1234.5678, vol=1.3)
    r = O.st(o, h, l, c)
    ok = np.isfinite(r["up"])
    assert np.mean(r["up"][ok] != np.round(r["up"][ok], 2)) > 0.9
    p = O.st(o, h, l, c, precision=2)
    assert same(p["atr"], r["atr"])
    raw = (h + l) / 2 - 3.0 * r["atr"]
    reset = ~one_step(p, o, h, l, c)["hold_up"] & ok
    assert all(p["up"][i] == round(float(raw[i]), 2) for i in np.flatnonzero(reset))     # Python's correct round
    assert np.all(p["up"][ok] == np.round(p["up"][ok], 2))


def test_trap12_max_min_return_an_operand():
    """v4's max / min return one of their operands exactly. Between two resets a band is the running maximum
    (minimum) of its raw values, bit for bit, so every band value is one of the raw bands of its segment."""
    for o, h, l, c, kw in ((*walk(3000, 11), {}), (*walk(3000, 12, 30000.0, 100.0, grid=0.5), {}),
                           (*tie_walk(3000, 13), dict(periods=4, multiplier=0.5))):
        r = O.st(o, h, l, c, **kw)
        one = one_step(r, o, h, l, c, kw.get("multiplier", 3.0))
        check_segments(r, one)
        raws = set(one["raw_up"][np.isfinite(one["raw_up"])].tolist())
        assert set(r["up"][np.isfinite(r["up"])].tolist()) <= raws


def test_trap12b_two_zeros_do_not_depend_on_the_order():
    """Added at the reconciliation with port A. Two equal operands can still differ in their bits: +0.0 and -0.0.
    v4's ``max`` / ``min`` are "the greatest / least of" their arguments, which does not depend on the order, so of
    two zeros ``pmax`` gives +0.0 and ``pmin`` -0.0 either way (IEEE 754-2019 ``maximum`` / ``minimum``, as
    JavaScript's and Java's ``Math.max`` / ``Math.min``). This file used to return the FIRST operand on a tie
    (``pmax(-0.0, +0.0)`` was -0.0). Only prices of exactly zero reach it.
    - The lower band: P = 1, M = 0, source ``low``: lows -0.0, +0.0, -0.0, -0.0 under closes of 1, so the raw band is
      the low with its sign and every previous close is above the band: U = -0.0, max(+0.0, -0.0) = +0.0,
      max(-0.0, +0.0) = +0.0, +0.0.
    - The upper band: M = -0.0 (the product is -0.0, so ``high + (-0.0)`` keeps the high's sign), source ``high``:
      highs +0.0, -0.0, +0.0, +0.0 over closes of -1: D = +0.0, min(-0.0, +0.0) = -0.0, min(+0.0, -0.0) = -0.0, -0.0."""
    z = -0.0
    sign = lambda xs: [math.copysign(1.0, float(x)) for x in xs]         # noqa: E731
    assert sign([O.pmax(0.0, z), O.pmax(z, 0.0), O.pmin(0.0, z), O.pmin(z, 0.0)]) == [1.0, 1.0, -1.0, -1.0]
    assert O.pmax(1.0, 2.0) == O.pmax(2.0, 1.0) == 2.0 and O.pmin(1.0, 2.0) == O.pmin(2.0, 1.0) == 1.0
    assert all(math.isnan(x) for x in (O.pmax(nan, 1.0), O.pmax(1.0, nan), O.pmin(nan, 1.0), O.pmin(1.0, nan)))
    one = np.ones(4)
    r = O.st(one, one, np.array([z, 0.0, z, z]), one, periods=1, multiplier=0.0, src="low")
    assert list(r["up"]) == [0.0] * 4 and sign(r["up"]) == [-1.0, 1.0, 1.0, 1.0]
    assert sign(r["up1"]) == [-1.0, -1.0, 1.0, 1.0] and not r["change"].any()
    r = O.st(-one, np.array([0.0, z, 0.0, 0.0]), -one, -one, periods=1, multiplier=-0.0, src="high")
    assert list(r["dn"]) == [0.0] * 4 and sign(r["dn"]) == [1.0, -1.0, -1.0, -1.0]
    assert sign(r["dn1"]) == [1.0, 1.0, -1.0, -1.0]


def test_trap13_no_event_on_bar_0():
    """On bar 0 the previous bar's trend is na: buy, sell and change are false (l.22, l.26, l.36). With P = 1 the band
    exists on bar 0 (ATR = H - L = 2), and bar 0 closes at its low 99 < 100 - 0.25 x 2 = 99.5: the trend is -1 on bar 0
    with NO sell. ``change_bar0=True`` (IEEE's 1 != NaN in a numpy port) makes change true there."""
    o, h, l, c = np.array([100.0, 99.0, 99.5]), np.array([101.0, 100.0, 101.0]), np.array([99.0, 98.0, 99.0]), \
        np.array([99.0, 99.5, 100.75])
    r = O.st(o, h, l, c, periods=1, multiplier=0.25)
    assert r["atr"][0] == 2.0 and r["up"][0] == 99.5 and r["dn"][0] == 100.5
    assert list(r["trend"]) == [-1, -1, 1]
    assert not r["sell"][0] and not r["buy"][0] and not r["change"][0]
    assert O.flips(r) == [(2, 1, 99.5)] and r["change"][2]
    alt = O.st(o, h, l, c, periods=1, multiplier=0.25, change_bar0=True)
    assert list(alt["change"]) == [True, False, True] and same_all(alt, r, [k for k in O.KEYS if k != "change"])
    d = O.st(*walk(50, 14))
    assert not (d["buy"][0] or d["sell"][0] or d["change"][0])


# ───────────────────────────── 3. the spec's other cases ─────────────────────────────

def test_first_value_table():
    """Spec section 4: atr, U, D and the line from bar 9 (10 with change_atr false), atr2 from bar 10, T = +1 from bar
    0, events from bar 9 at the earliest."""
    for seed in range(15, 25):
        o, h, l, c = walk(60, seed)
        r = O.st(o, h, l, c)
        check_values(r, o, h, l, c)
        assert [first_value(r[k]) for k in FLOATS] == [10, 9, 9, 9, 9, 9, 9]
        assert np.all(r["trend"][:9] == 1) and not (r["buy"][:9].any() or r["sell"][:9].any())
        s = O.st(o, h, l, c, change_atr=False)
        check_values(s, o, h, l, c, change_atr=False)
        assert [first_value(s[k]) for k in FLOATS] == [10] * 7
    for periods in (1, 2, 3, 50):
        o, h, l, c = walk(120, periods)
        r = O.st(o, h, l, c, periods=periods)
        assert first_value(r["atr"]) == periods - 1 == first_value(r["up"]) and first_value(r["atr2"]) == periods


def test_event_table():
    """``flips``: (bar, side, level) per buy (at U) or sell (at D), in bar order, alternating; the first is a sell
    (the trend starts up)."""
    o, h, l, c = walk(3000, 26)
    r = O.st(o, h, l, c)
    ev = O.flips(r)
    assert len(ev) > 40 and ev[0][1] == -1
    assert [t for t, _, _ in ev] == sorted(np.flatnonzero(r["change"]).tolist())
    for t, side, level in ev:
        assert level == (r["up"][t] if side == 1 else r["dn"][t]) == r["line"][t]
        assert (side == 1 and c[t] > r["dn1"][t]) or (side == -1 and c[t] < r["up1"][t])


def test_mirror_symmetry_every_reading():
    o, h, l, c = walk(1500, 27)
    check_mirror(o, h, l, c)
    for k, v in ALTERNATIVES:
        check_mirror(o, h, l, c, **{k: v})
    for periods, multiplier in ((1, 0.5), (3, 10.0), (50, 3.0)):
        check_mirror(o, h, l, c, periods=periods, multiplier=multiplier)
        check_mirror(o, h, l, c, periods=periods, multiplier=multiplier, change_atr=False)
    check_mirror(*tie_walk(1500, 28), periods=4, multiplier=0.5)


def test_third_opinion_external():
    """``external._supertrend`` (spec section 9), with its known differences: 1 the ATR's last bits (wilder_atr), 2 zero
    before the ATR exists, 3 no test on its first ATR bar (trap 6's path), 4 no SMA option. Any other difference in
    flip bars would be a finding."""
    o, h, l, c = walk(5000, 29)
    r = O.st(o, h, l, c)
    w = X.wilder_atr(h, l, c, 10)
    assert not same(w, r["atr"]) and np.allclose(w, r["atr"], rtol=1e-12, equal_nan=True)     # difference 1
    check_third_opinion(r, h, l, c, 10, 3.0)
    o, h, l, c = path_trap6()                                                                   # difference 3
    r = O.st(o, h, l, c)
    assert r["trend"][9] == -1 and X._supertrend(h, l, c, r["atr"], 3.0)[9] == 1


@pytest.mark.parametrize("periods", [1, 2, 3, 10, 50])
@pytest.mark.parametrize("multiplier", [0.5, 3.0, 10.0])
def test_synthetic_grid(periods, multiplier):
    """Spec section 9's synthetic bars: random walks (gold-like fine, BTC-like on a 0.5 grid, and a tie walk), both
    ATRs, and every cut to 0-30 bars. On each: the NaN map and invariants, the vectorised formulation, the helpers,
    the mirror and the third opinion."""
    sets = [(walk(1500, 100 + periods, 1500.0, 2.0), True),
            (walk(1500, 200 + periods, 30000.0, 100.0, grid=0.5), True),
            (tie_walk(1500, 300 + periods), False)]
    for (o, h, l, c), no_ties in sets:
        for change_atr in (True, False):
            kw = dict(periods=periods, multiplier=multiplier, change_atr=change_atr)
            r = O.st(o, h, l, c, **kw)
            check_values(r, o, h, l, c, periods, multiplier, change_atr)
            check_helpers(r, h, l, c, periods, change_atr)
            check_mirror(o, h, l, c, **kw)
            if change_atr:
                check_third_opinion(r, h, l, c, periods, multiplier, wilder=no_ties)
            for n in range(31):
                part = O.st(o[:n], h[:n], l[:n], c[:n], **kw)
                assert all(same(part[k], r[k][:n]) for k in O.KEYS), (n, change_atr)


def test_tie_walk_makes_equalities_and_strictness_matters():
    """On the tie walk the ATR is exactly 1, and the two strictness readings change bands and flips, so the strict
    tests are exercised. A plain 0.5 grid never puts a close exactly on a band."""
    o, h, l, c = tie_walk(3000, 30)
    r = O.st(o, h, l, c, periods=4, multiplier=0.5)
    assert np.all(r["atr"][3:] == 1.0)
    one = one_step(r, o, h, l, c, 0.5)
    c1 = np.r_[nan, c[:-1]]
    assert np.sum(c1 == one["up1"]) > 100 and np.sum(c == one["up1"]) > 100
    assert not same(O.st(o, h, l, c, periods=4, multiplier=0.5, ratchet_strict=False)["up"], r["up"])
    assert not same(O.st(o, h, l, c, periods=4, multiplier=0.5, flip_strict=False)["trend"], r["trend"])
    o, h, l, c = walk(3000, 31, 30000.0, 100.0, grid=0.5)
    g = O.st(o, h, l, c)
    one = one_step(g, o, h, l, c)
    assert np.sum(np.r_[nan, c[:-1]] == one["up1"]) == 0 and np.sum(c == one["up1"]) == 0


def test_readings_defaults_are_the_script():
    o, h, l, c = walk(1500, 32)
    r = O.st(o, h, l, c)
    assert same_all(O.st(o, h, l, c, **{k: vals[0] for k, vals in O.READINGS.items()}), r)


def test_every_reading_is_sharp():
    """Spec section 9, "Is the test sharp?": each alternative reading changes at least one key, bit for bit, on an
    input made for it. The spec's six misreadings come first: the flip against the current band, >= in the ratchet,
    the nz fallback to 0, the SMA ATR from bar 9, the sign flipped, and the raw previous band. On our real bars four
    of the alternatives change nothing at all (the oracle's docstring), so only inputs like these can catch them."""
    w = walk(1500, 33)
    t9 = tie_walk(1500, 34)
    case = {
        ("flip_band", "current"): (path_trap4(), dict(periods=4, multiplier=0.25)),
        ("ratchet_strict", False): (path_trap7(), dict(periods=4, multiplier=0.5)),
        ("nz_fallback", "zero"): (path_trap6(), {}),
        ("sma_tr", "true"): (w, dict(change_atr=False)),
        ("trend_up", -1): (w, {}),
        ("prev_band", "raw"): (path_trap5(), dict(periods=4, multiplier=0.25)),
        ("atr_ma", "sma"): (w, {}),
        ("atr_ma", "ema"): (w, {}),
        ("flip_strict", False): (t9, dict(periods=4, multiplier=0.5)),
        ("trend_start", -1): (w, {}),
        ("bands", "active"): (path_trap9(), dict(periods=4, multiplier=0.25)),
        ("bands", "reset"): (path_trap9(), dict(periods=4, multiplier=0.25)),
        ("fused", True): (w, {}),
        ("precision", 2): (w, {}),
        ("change_bar0", True): (w, {}),
    }
    assert set(case) == set(ALTERNATIVES)
    for (k, v), (b, kw) in case.items():
        r = O.st(*b, **kw)
        alt = O.st(*b, **kw, **{k: v})
        assert not same_all(alt, r), (k, v)
    # the SMA ATR from bar 9 moves the first band bar from 10 to 9
    assert first_value(O.st(*w, change_atr=False, sma_tr="true")["up"]) == 9
    assert first_value(O.st(*w, change_atr=False)["up"]) == 10


# ───────────────────────────── 4. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("seed, p0, vol", [(35, 1500.0, 2.0), (36, 30000.0, 100.0)])
def test_truncation_invariance(seed, p0, vol):
    o, h, l, c = walk(1200, seed, p0, vol)
    full = O.st(o, h, l, c)
    ft = [t for t, _, _ in O.flips(full)]
    cuts = sorted({0, 1, 8, 9, 10, 11, 100, 500, 1199} | set(ft[:4]) | {t - 1 for t in ft[:4]})
    for T in cuts:
        part = O.st(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1])
        for k in O.KEYS:
            assert same(part[k], full[k][:T + 1]), (T, k)
    o2, h2, l2, c2 = (x.copy() for x in (o, h, l, c))           # a different future changes nothing before it
    T = 600
    c2[T + 1:] = c2[T + 1:] * 1.5
    h2[T + 1:] = np.maximum(h2[T + 1:] * 1.5, c2[T + 1:])
    l2[T + 1:] = np.minimum(l2[T + 1:] * 0.5, c2[T + 1:])
    other = O.st(o2, h2, l2, c2)
    assert all(same(other[k][:T + 1], full[k][:T + 1]) for k in O.KEYS)


# ───────────────────────────── 5. the real bars (to 2026-11-13) ─────────────────────────────

END = "2026-11-13"                                              # exclusive: nothing at or after it is loaded
TFS = ("1H", "4H", "1D")
YEARLY = {"1H": (80, 300), "4H": (20, 80), "1D": (3, 15)}       # flips a year: a broad sanity band
COMBO = dict(flip_band="current", ratchet_strict=False, nz_fallback="zero", trend_start=-1)


def check(ok, what) -> None:
    """One check on the real bars, reported as pass or fail only (PREREG 3.4; 11, item 9): ``what`` names the series
    and the check, never a value, a bar or a count. (A bare ``assert`` on an expression with arrays in it would let
    pytest print them, from the data start, when it fails.)"""
    if not bool(ok):
        pytest.fail(f"real bars, failed: {what}", pytrace=False)


def passes(fn, *args, **kw) -> bool:
    """Whether one of this file's checking helpers (``check_values``, ``check_pine``, ...) passes; its own assertion
    message, which may hold values, is dropped, and ``check`` reports the outcome."""
    try:
        fn(*args, **kw)
    except AssertionError:
        return False
    return True


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """Per symbol, the study's 1H / 4H / 1D bars from its data start to 2026-11-13 00:00 UTC (exclusive), through study
    4's shim (PREREG 3.3): ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)``, with the
    volume ``Context3`` serves (``vol``: gold's tick volume, BTC's Binance volume from the klines load3 set, PREREG
    2.3) and the tick volume (``tick``). Only the arrays the tests read are kept; the M1 bars are released at once
    (one symbol in memory at a time)."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache.clear()
            with pytest.MonkeyPatch.context() as mp:
                mp.delenv("ALCADEIAS_STORE_DIR", raising=False)           # the repository's own store
                try:
                    mk = T3.load3(symbol, end=END)
                except FileNotFoundError:
                    pytest.skip(f"the store or the Binance klines of {symbol} are not complete on this machine")
                ctx = T3.Context3(mk)
                rows = {}
                for tf in TFS:
                    b = ctx.bars(tf)
                    rows[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), o=b.o.copy(), h=b.h.copy(), l=b.l.copy(), c=b.c.copy(),
                                  vol=np.array(ctx.volume(tf), np.float64),
                                  tick=np.array(ctx.volume(tf, source="tick"), np.float64),
                                  complete=b.complete.copy(), klines=mk.klines is not None)
                del ctx, mk
            cache[symbol] = rows
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", ["XAUUSDm", "BTCUSDm"])
def test_real_bars(symbol, real):
    """Section 5 of the module docstring, on load3's bars; every check reports pass or fail only."""
    rows = real(symbol)
    z = T3.s_of(END)
    T = T3.s_of("2021-06-15 12:00")
    for tf, b in rows.items():
        check(int(b.tc[-1]) <= z and bool(b.complete.all()), (symbol, tf, "complete bars, nothing after the cut"))
        check(b.klines == (symbol == "BTCUSDm") and b.vol.shape == b.c.shape and np.isfinite(b.vol).all() and
              (b.vol >= 0).all(), (symbol, tf, "the PREREG's volume"))
        if symbol == "BTCUSDm":
            check(not np.array_equal(b.vol, b.tick), (symbol, tf, "BTC's Binance volume is not its tick volume"))
        r = O.st(b.o, b.h, b.l, b.c, v=b.vol)
        check(same_all(r, O.st(b.o, b.h, b.l, b.c)) and same_all(r, O.st(b.o, b.h, b.l, b.c, v=b.tick)),
              (symbol, tf, "v is not read"))
        check(passes(check_values, r, b.o, b.h, b.l, b.c), (symbol, tf, "check_values"))
        check(passes(check_helpers, r, b.h, b.l, b.c, 10), (symbol, tf, "check_helpers"))
        check(passes(check_mirror, b.o, b.h, b.l, b.c), (symbol, tf, "check_mirror"))
        check(passes(check_third_opinion, r, b.h, b.l, b.c, 10, 3.0), (symbol, tf, "check_third_opinion"))
        years = (int(b.tc[-1]) - int(b.t[0])) / (365.25 * 86400)
        lo, hi = YEARLY[tf]
        check(lo <= len(O.flips(r)) / years <= hi, (symbol, tf, "flips a year inside the sanity band"))
        # the docstring's claims: no ties; readings 4, 7 and 8 change no key, 6 only up1 / dn1 on bars 0-9;
        # combined (with a start down), they move the first flip only
        c1 = np.r_[nan, b.c[:-1]]
        with np.errstate(invalid="ignore"):
            check(not np.any((c1 == r["up1"]) | (c1 == r["dn1"]) | (b.c == r["up1"]) | (b.c == r["dn1"])),
                  (symbol, tf, "no close exactly on a level"))
        for k, v in (("flip_band", "current"), ("ratchet_strict", False), ("flip_strict", False)):
            check(same_all(O.st(b.o, b.h, b.l, b.c, **{k: v}), r), (symbol, tf, k, "changes nothing"))
        zero = O.st(b.o, b.h, b.l, b.c, nz_fallback="zero")
        check(same_all(zero, r, [k for k in O.KEYS if k not in ("up1", "dn1")]) and
              all(np.all(zero[k][:10] == 0.0) and same(zero[k][10:], r[k][10:]) for k in ("up1", "dn1")),
              (symbol, tf, "the zero fallback changes up1 / dn1 on bars 0-9 only"))
        combo = O.st(b.o, b.h, b.l, b.c, **COMBO)
        fa = {(t, s) for t, s, _ in O.flips(r)}
        fb = {(t, s) for t, s, _ in O.flips(combo)}
        first = min((t for t, _ in fa), default=-1)
        moved = fa ^ fb
        check(first >= 0 and len(moved) == 1 and min(t for t, _ in moved) <= first and
              same(combo["trend"][first:], r["trend"][first:]), (symbol, tf, "the combination moves the first flip"))
        i = int(np.searchsorted(b.tc, T, side="right")) - 1                   # a cut at one T
        part = O.st(b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1])
        check(all(same(part[k], r[k][:i + 1]) for k in O.KEYS), (symbol, tf, "st: a cut at one T"))
        # ta.supertrend (section 6) on the same bars: the invariants of check_pine, and the cut
        p = O.pine_supertrend(b.o, b.h, b.l, b.c)
        check(passes(check_pine, p, b.o, b.h, b.l, b.c), (symbol, tf, "check_pine"))
        pp = O.pine_supertrend(b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1])
        check(all(same(pp[k], p[k][:i + 1]) for k in O.PINE_KEYS), (symbol, tf, "pine_supertrend: a cut at one T"))


# ───────────────────────────── 6. ta.supertrend, the ST-PINE control (synthetic bars) ─────────────────────────────

PINE_ALTERNATIVES = [(k, v) for k, vals in O.PINE_READINGS.items() for v in vals[1:]]
PINE_LIKE = dict(flip_band="current", ratchet_strict=False, nz_fallback="zero", trend_start=-1)   # st's readings


def pine_alt(b, factor, atr_period, **readings):
    """``pine_supertrend``'s bar loop with a call site built with misreadings."""
    return O.pine_run(O.Supertrend(factor, atr_period, **readings), *b)


def pine_trace(o, h, l, c, factor=3.0, atr_period=10, **readings):
    """The call site run bar by bar by a loop of its own: per bar its ATR, its two final bands, the line and
    TradingView's direction (+1 down, -1 up)."""
    site = O.Supertrend(factor, atr_period, **readings)
    n = len(c)
    tr = {k: np.full(n, nan) for k in ("atr", "lower", "upper", "line")}
    tr["dir"] = np.zeros(n, np.int64)
    h1 = c1 = nan
    for t in range(n):
        line, d = site(float(h[t]), float(l[t]), float(c[t]), h1, c1)
        assert site.calls == t + 1 and site.direction == d and same(site.value, line)
        tr["atr"][t], tr["lower"][t], tr["upper"][t], tr["line"][t], tr["dir"][t] = (
            site.atr, site.lower, site.upper, line, d)
        h1, c1 = float(h[t]), float(c[t])
    return tr


def same_bits(a, b) -> bool:
    """``same``, and the sign of every zero too (``same`` lets +0.0 equal -0.0); the signs of NaNs are not compared."""
    a, b = np.asarray(a), np.asarray(b)
    if not same(a, b):
        return False
    if a.dtype.kind != "f":
        return True
    ok = ~np.isnan(a)
    return bool(np.array_equal(np.signbit(a[ok]), np.signbit(b[ok])))


def shift1(x):
    """x one bar back (x[t - 1]), NaN on bar 0."""
    x = np.asarray(x, np.float64)
    return np.r_[nan, x[:-1]][:x.size]


def pine_one_step(tr, h, l, c, factor):
    """An independent, vectorised formulation of the manual's steps 2-6 (the oracle's docstring) from the call site's
    own previous-bar values: what the bands, the direction and the line must be on every bar. numpy's ufuncs round
    hl2 -+ factor * atr twice, comparisons with NaN are false, and ``np.where`` picks an operand exactly."""
    hl2 = (h + l) / 2
    raw_hi = hl2 + factor * tr["atr"]
    raw_lo = hl2 - factor * tr["atr"]
    lo1, hi1 = shift1(tr["lower"]), shift1(tr["upper"])
    p_lo = np.where(np.isnan(lo1), 0.0, lo1)                  # the one-argument nz
    p_hi = np.where(np.isnan(hi1), 0.0, hi1)
    c1 = shift1(c)
    with np.errstate(invalid="ignore"):
        lo = np.where((raw_lo > p_lo) | (c1 < p_lo), raw_lo, p_lo)
        hi = np.where((raw_hi < p_hi) | (c1 > p_hi), raw_hi, p_hi)
        was_down = shift1(tr["line"]) == p_hi
        d = np.where(np.isnan(shift1(tr["atr"])), 1,
                     np.where(was_down, np.where(c > hi, -1, 1), np.where(c < lo, 1, -1))).astype(np.int64)
    return dict(lower=lo, upper=hi, dir=d, line=np.where(d == -1, lo, hi), p_lo=p_lo, p_hi=p_hi, c1=c1,
                was_down=was_down)


def check_pine(r, o, h, l, c, factor=3.0, atr_period=10):
    """``pine_supertrend``'s contract and invariants on any bars with positive prices (P = atr_period). Floats are
    compared with ``same_bits`` (the sign of a zero included).
    - the keys, dtypes and shapes; the call site's own trace gives the same line and trend;
    - the ATR is study 1's ``tradeiq_ind.atr``, bit for bit;
    - every bar's bands, direction and line follow from the bar before's (the vectorised formulation);
    - the warm-up: the line 0.0 (+0.0) on bar 0, na on bars 1 .. P - 2 and a value from bar P - 1; the lower band
      0.0 on bars 0 .. P - 2; the upper band 0.0 on bar 0 and na on bars 1 .. P - 2; the trend -1 on bars 0 .. P - 1;
    - the line is the lower band where the trend is +1 and the upper band where it is -1;
    - the events are the trend's turns: none on bar 0 or before bar P, at the line, a buy first, then alternating.
    Returns the trace."""
    n, p = len(c), atr_period
    assert tuple(r) == O.PINE_KEYS and all(v.shape == (n,) for v in r.values())
    assert r["trend"].dtype == np.int8 and r["line"].dtype == np.float64
    assert r["buy"].dtype == np.bool_ and r["sell"].dtype == np.bool_
    assert np.all(np.asarray(l) > 0)
    tr = pine_trace(o, h, l, c, factor, atr_period)
    assert same_bits(tr["line"], r["line"]) and same((-tr["dir"]).astype(np.int8), r["trend"])
    assert same_bits(tr["atr"], I.atr(h, l, c, p))
    one = pine_one_step(tr, h, l, c, factor)
    for k in ("lower", "upper", "dir", "line"):
        assert same_bits(one[k], tr[k]), k
    trend = r["trend"]
    up = trend == 1
    assert set(np.unique(trend).tolist()) <= {-1, 1} and np.all(trend[:p] == -1)
    assert same_bits(r["line"], np.where(up, tr["lower"], tr["upper"]))
    if n:
        assert r["line"][0] == 0.0 and math.copysign(1.0, r["line"][0]) == 1.0
        assert np.all(np.isnan(r["line"][1:p - 1])) and np.all(np.isfinite(r["line"][max(1, p - 1):]))
        assert np.all(tr["lower"][:p - 1] == 0.0) and tr["upper"][0] == 0.0
        assert np.all(np.isnan(tr["upper"][1:p - 1]))
        assert not (r["buy"][0] or r["sell"][0])
        assert same(r["buy"][1:], up[1:] & ~up[:-1]) and same(r["sell"][1:], ~up[1:] & up[:-1])
    ev = O.pine_flips(r)
    assert [t for t, _, _ in ev] == np.flatnonzero(r["buy"] | r["sell"]).tolist()
    assert all(t >= p and level == r["line"][t] for t, _, level in ev)
    sides = [s for _, s, _ in ev]
    assert sides[:1] in ([], [1]) and all(a == -b for a, b in zip(sides, sides[1:]))
    return tr


def path_pine_start():
    """The defaults (P = 10, f = 3). Bars 0-9 span 995-1005 around a close of 1000: every TR is 10, so the ATR of bar
    9 is 10 (ten tenths of 10). Bar 10 spans 1035-1045 and closes at 1040 (TR 45, from the previous close)."""
    h = np.array([1005.0] * 10 + [1045.0])
    l = np.array([995.0] * 10 + [1035.0])
    c = np.array([1000.0] * 10 + [1040.0])
    return np.r_[1000.0, c[:-1]], h, l, c


def path_pine_wide_up():
    """The defaults. Bars 0-8 as in trap 6's path (995-1005 around 1000). Bar 9 spans 995-1205 and closes at its high
    1205: TR 210, a 7-ATR range, 15 above its own raw upper band 1190. Bar 10 spans 1200-1210 and closes at 1205."""
    h = np.array([1005.0] * 9 + [1205.0, 1210.0])
    l = np.array([995.0] * 9 + [995.0, 1200.0])
    c = np.array([1000.0] * 9 + [1205.0, 1205.0])
    return np.r_[1000.0, c[:-1]], h, l, c


def path_pine_tie():
    """P = 4, f = 1, every TR = 1, so the ATR is 1 from bar 3 and the bands are the mid -+ 1, on a 0.5 grid. Bars 0-3
    have a mid and a close of 100. Bar 4 (100-101) closes at its high 101, bar 5 (100.5-101.5) at its high 101.5 and
    bar 6 (100.5-101.5) at 101."""
    return bars([100.0] * 4 + [100.5, 101.0, 101.0], [100.0] * 4 + [101.0, 101.5, 101.0])


def path_pine_quirk():
    """Trap 8's staircase: mids 100 + 0.5 t closing at their mids, every TR = 1 (P = 4, f = 0.25: ATR 1, the bands
    mid -+ 0.25)."""
    m = 100 + 0.5 * np.arange(8)
    return np.r_[m[0], m[:-1]], m + 0.5, m - 0.5, m.copy()


def test_pine_contract():
    """``pine_supertrend(o, h, l, c, *, factor=3.0, atr_period=10)``: the signature, ``PINE_KEYS`` and the dtypes,
    short series, the refusals, the inputs left alone, ``o`` never read; a call site runs once."""
    sig = inspect.signature(O.pine_supertrend)
    assert list(sig.parameters) == ["o", "h", "l", "c", "factor", "atr_period"]
    assert [p.kind for p in sig.parameters.values()] == ([inspect.Parameter.POSITIONAL_OR_KEYWORD] * 4
                                                         + [inspect.Parameter.KEYWORD_ONLY] * 2)
    defaults = {k: p.default for k, p in sig.parameters.items() if p.default is not inspect.Parameter.empty}
    assert defaults == dict(factor=3.0, atr_period=10)
    assert O.PINE_KEYS == ("trend", "line", "buy", "sell")
    o, h, l, c = walk(300, 50)
    keep = [x.copy() for x in (o, h, l, c)]
    r = O.pine_supertrend(o, h, l, c)
    assert all(same(a, b) for a, b in zip(keep, (o, h, l, c)))
    check_pine(r, o, h, l, c)
    for n in (0, 1, 2):
        rr = O.pine_supertrend(o[:n], h[:n], l[:n], c[:n])
        assert tuple(rr) == O.PINE_KEYS and all(v.shape == (n,) for v in rr.values())
    assert same_all(O.pine_supertrend(np.full(300, 7.0), h, l, c), r, O.PINE_KEYS)             # o is not read
    assert same_all(O.pine_supertrend(o, h, l, c, factor=3, atr_period=10.0), r, O.PINE_KEYS)
    assert same_all(O.pine_supertrend(o, h, l, c, factor=np.float64(3.0), atr_period=np.int64(10)), r, O.PINE_KEYS)
    for bad in (nan, math.inf):
        x = c.copy()
        x[40] = bad
        with pytest.raises(ValueError):
            O.pine_supertrend(o, h, l, x)
        x = o.copy()
        x[3] = bad
        with pytest.raises(ValueError):
            O.pine_supertrend(x, h, l, c)                     # o is checked, though never read
    with pytest.raises(ValueError):
        O.pine_supertrend(o, h, l, c[:-1])
    with pytest.raises(ValueError):
        O.pine_supertrend(o, h, l, np.c_[c, c])
    for bad in (0, -1, 1.5, True, "10", nan, math.inf, None):
        with pytest.raises(ValueError):
            O.pine_supertrend(o, h, l, c, atr_period=bad)
    for bad in (nan, math.inf, True, "3", None):
        with pytest.raises(ValueError):
            O.pine_supertrend(o, h, l, c, factor=bad)
    with pytest.raises(TypeError):
        O.pine_supertrend(o, h, l, c, 3.0)                    # factor and atr_period are keyword-only
    for extra in (dict(v=None), dict(src="hl2"), dict(flip_band="previous")):
        with pytest.raises(TypeError):
            O.pine_supertrend(o, h, l, c, **extra)            # no volume, no source input, no reading
    site = O.Supertrend(3.0, 10)
    assert same_all(O.pine_run(site, o, h, l, c), r, O.PINE_KEYS) and site.calls == 300
    with pytest.raises(ValueError):
        O.pine_run(site, o, h, l, c)                          # a call site that has run is refused
    with pytest.raises(ValueError):
        O.pine_run(None, o, h, l, c)
    bad_readings = dict(flip_band=["prev", None], reset_strict=[1, "True"], fallback=[0, "0"], start_test=["atr1"],
                        start=[1, -1, "Down"], prev_state=["dir"], flip_strict=[0, None])
    assert set(bad_readings) == set(O.PINE_READINGS)
    for k, values in bad_readings.items():
        for value in values:
            with pytest.raises(ValueError):
                O.Supertrend(3.0, 10, **{k: value})


@pytest.mark.parametrize("periods", [1, 2, 3, 10, 50])
def test_pine_atr_is_study1_atr(periods):
    """The call site's ``ta.atr`` is study 1's verified ``tradeiq_ind.atr`` bit for bit (spec section 3), and the
    script's l.11 ATR: the two share the ATR's call sites."""
    for seed, p0, vol in ((51, 1500.0, 2.0), (52, 30000.0, 100.0)):
        o, h, l, c = walk(2000, seed + periods, p0, vol)
        tr = pine_trace(o, h, l, c, 3.0, periods)
        assert same(tr["atr"], I.atr(h, l, c, periods)) and same(tr["atr"], O.st(o, h, l, c, periods=periods)["atr"])
        assert first_value(tr["atr"]) == periods - 1


def test_pine_warm_up_and_start():
    """The manual's warm-up and start, with the defaults (P = 10, f = 3).
    - Bars 0-8, no ATR: the lower band falls back to 0.0 and keeps it. The upper band is 0.0 on bar 0 and na on bars
      1-8: the previous close 1000 is above the fallback 0, which takes the na raw band. The line is the upper band
      (0.0, then na) and the trend is down.
    - Bar 9, the first ATR bar (ATR 10): lo = 1000 - 30 = 970, the raw band above the fallback 0; hi = 1030, a reset
      (the previous close is above 0). No test yet (the previous ATR is na): still down, the line at 1030.
    - Bar 10: ATR = 0.1 x 45 + 0.9 x 10 = 13.5. lo = 1040 - 40.5 = 999.5, the raw band, above 970; hi holds 1030 (the
      raw 1080.5 is not below it, and the previous close 1000 is not above it). The previous line 1030 equals the
      previous upper band, so the bar was down and the test is 1040 > hi = 1030: a buy, at 999.5.
    - The script starts up and has no event on these bars (trap 8).
    - The misreadings: start="up" removes the buy. start_test="atr" (no test only while this bar's ATR is na) buys on
      bar 9, because the previous line (bar 8's) is na and does not equal the upper band, so it reads as up.
      fallback="raw" puts na on bar 0 in place of 0.0."""
    b = path_pine_start()
    r = O.pine_supertrend(*b)
    tr = check_pine(r, *b)
    assert same(tr["atr"], np.array([nan] * 9 + [10.0, 13.5]))
    assert same(tr["lower"], np.array([0.0] * 9 + [970.0, 999.5]))
    assert same(tr["upper"], np.array([0.0] + [nan] * 8 + [1030.0, 1030.0]))
    assert list(r["trend"]) == [-1] * 10 + [1]
    assert same(r["line"], np.array([0.0] + [nan] * 8 + [1030.0, 999.5]))
    assert O.pine_flips(r) == [(10, 1, 999.5)]
    s = O.st(*b)
    assert np.all(s["trend"] == 1) and O.flips(s) == []
    up = pine_alt(b, 3.0, 10, start="up")
    assert np.all(up["trend"] == 1) and O.pine_flips(up) == []
    assert O.pine_flips(pine_alt(b, 3.0, 10, start_test="atr")) == [(9, 1, 970.0)]
    raw = pine_alt(b, 3.0, 10, fallback="raw")
    assert np.all(np.isnan(raw["line"][:9])) and same(raw["line"][9:], r["line"][9:])
    assert same_all(raw, r, ("trend", "buy", "sell"))


def test_pine_first_atr_bar_has_no_test():
    """The first ATR bar (bar 9 at the defaults) cannot flip, however wide it is (traps 4c and 6).
    - Trap 6's path: bar 9 (895-1105, ATR 30) closes at its low 895, below its own raw lower band 910, and the script
      sells there. ta.supertrend is already down: no event. On bar 10 (ATR 28) the lower band resets to the raw
      895 - 84 = 811 (the previous close 895 was below 910), and hi = 979, the raw band below 1090.
    - Its mirror upwards: bar 9 (995-1205, ATR 30) closes at 1205, above its own raw upper band 1190. No buy there:
      there is no test while the previous ATR is na. On bar 10 (ATR 0.1 x 10 + 0.9 x 30 = 28) the upper band resets to
      the raw 1205 + 84 = 1289, because the previous close 1205 was above 1190, and the close 1205 is not above it: no
      buy either. A test on bar 9 (start_test="atr") buys there, at lo(9) = 1010. The script has no event."""
    b = path_trap6()
    r = O.pine_supertrend(*b)
    tr = check_pine(r, *b)
    assert O.flips(O.st(*b)) == [(9, -1, 1090.0)] and O.pine_flips(r) == [] and np.all(r["trend"] == -1)
    assert (tr["atr"][9], tr["lower"][9], tr["upper"][9]) == (30.0, 910.0, 1090.0)
    assert (tr["atr"][10], tr["lower"][10], tr["upper"][10]) == (28.0, 811.0, 979.0)
    assert same(r["line"], np.array([0.0] + [nan] * 8 + [1090.0, 979.0]))
    b = path_pine_wide_up()
    r = O.pine_supertrend(*b)
    tr = check_pine(r, *b)
    assert (tr["atr"][9], tr["lower"][9], tr["upper"][9]) == (30.0, 1010.0, 1190.0) and b[3][9] > tr["upper"][9]
    assert (tr["atr"][10], tr["lower"][10], tr["upper"][10]) == (28.0, 1121.0, 1289.0)
    assert np.all(r["trend"] == -1) and O.pine_flips(r) == [] and list(r["line"][9:]) == [1190.0, 1289.0]
    assert O.pine_flips(pine_alt(b, 3.0, 10, start_test="atr")) == [(9, 1, 1010.0)]
    assert O.flips(O.st(*b)) == []


def test_pine_flip_against_the_current_band():
    """Trap 4a, on trap 4's staircase (P = 4, f = 0.25, ATR 1, the bands mid -+ 0.25).
    - Started down, ta.supertrend buys on bar 4: the close 104.5 is above hi(4) = 104.25. It then holds up while the
      lower band ratchets 103.75 .. 106.75.
    - Bar 8 closes at 107.5, between lo(7) = 106.75 and lo(8) = 107.75. That is below THIS bar's band, so it sells, at
      hi(8) = 108.25.
    - The script tests the previous band and holds (its own trap 4 test); so does the misreading
      flip_band="previous".
    - The upper band resets on every bar from bar 4 on: each previous close is above the previous upper band."""
    b = path_trap4()
    r = O.pine_supertrend(*b, factor=0.25, atr_period=4)
    tr = check_pine(r, *b, 0.25, 4)
    assert list(tr["lower"]) == [0.0, 0.0, 0.0, 102.75, 103.75, 104.75, 105.75, 106.75, 107.75]
    assert same(tr["upper"], np.array([0.0, nan, nan, 103.25, 104.25, 105.25, 106.25, 107.25, 108.25]))
    assert list(r["trend"]) == [-1] * 4 + [1] * 4 + [-1]
    assert O.pine_flips(r) == [(4, 1, 103.75), (8, -1, 108.25)]
    c = b[3]
    assert tr["lower"][7] < c[8] < tr["lower"][8]
    assert np.all(r["line"][4:8] <= c[4:8]) and r["line"][8] > c[8]          # +1: the line under price
    prev = pine_alt(b, 0.25, 4, flip_band="previous")
    assert O.pine_flips(prev) == [(4, 1, 103.75)] and prev["line"][8] == 107.75
    assert O.flips(O.st(*b, periods=4, multiplier=0.25)) == []


def test_pine_ties():
    """Strict tests, and a tie keeps the band (traps 4b and 7), on the tie path (P = 4, f = 1, ATR 1, the bands
    mid -+ 1).
    - Bar 3, the first ATR bar: lo = 99 and hi = 101. Down, the line at 101.
    - Bar 4: hi holds 101 (the raw 101.5 is not below it, and the previous close 100 is not above it). The close 101
      is exactly on hi(4): no flip, because the test is strict. flip_strict=False buys here, at lo(4) = 99.5.
    - Bar 5: the previous close 101 is exactly on the previous upper band 101, so the band holds, though its raw value
      is 102: there is no reset, because that test is strict too. The close 101.5 is above 101: a buy, at
      lo(5) = 100. A port that resets on equality (reset_strict=False, the script's reading of l.17) has hi(5) = 102,
      and no buy.
    - Bar 6: hi resets to 102 (the previous close 101.5 is above 101); lo holds 100. Still up."""
    b = path_pine_tie()
    r = O.pine_supertrend(*b, factor=1.0, atr_period=4)
    tr = check_pine(r, *b, 1.0, 4)
    assert same(tr["atr"], np.array([nan] * 3 + [1.0] * 4))
    assert list(tr["lower"]) == [0.0, 0.0, 0.0, 99.0, 99.5, 100.0, 100.0]
    assert same(tr["upper"], np.array([0.0, nan, nan, 101.0, 101.0, 101.0, 102.0]))
    c = b[3]
    assert c[4] == tr["upper"][4] == tr["upper"][5] and (b[1][5] + b[2][5]) / 2 + 1.0 == 102.0
    assert list(r["trend"]) == [-1] * 5 + [1, 1] and O.pine_flips(r) == [(5, 1, 100.0)]
    assert list(r["line"][3:]) == [101.0, 101.0, 100.0, 100.0]
    assert O.pine_flips(pine_alt(b, 1.0, 4, flip_strict=False)) == [(4, 1, 99.5)]
    eq = pine_alt(b, 1.0, 4, reset_strict=False)
    assert O.pine_flips(eq) == [] and list(eq["line"][5:]) == [102.0, 102.0]


def test_pine_previous_trend_read_from_the_line():
    """Difference (e): the previous trend is read from the previous line and upper band, not from the trend.
    - On trap 8's staircase (P = 4, f = 0.25, ATR 1) the lower band rises onto the held upper band on bars 4 and 6:
      lo = hi = 101.75, then 102.75.
    - So the line of those up bars equals the upper band, and the next bar reads the trend as down. It then sells
      unless its close is above the upper band: 102.5 is not above 102.75, nor 103.5 above 103.75.
    - So ta.supertrend flips on every bar from bar 4: buy, sell, buy, sell.
    - Read from the direction (prev_state="direction"), it buys on bar 4 and stays up. The script, started up, has no
      event."""
    b = path_pine_quirk()
    r = O.pine_supertrend(*b, factor=0.25, atr_period=4)
    tr = check_pine(r, *b, 0.25, 4)
    assert list(tr["lower"]) == [0.0, 0.0, 0.0, 101.25, 101.75, 102.25, 102.75, 103.25]
    assert same(tr["upper"], np.array([0.0, nan, nan, 101.75, 101.75, 102.75, 102.75, 103.75]))
    assert tr["lower"][4] == tr["upper"][4] and tr["lower"][6] == tr["upper"][6]
    assert list(r["trend"]) == [-1] * 4 + [1, -1, 1, -1]
    assert O.pine_flips(r) == [(4, 1, 101.75), (5, -1, 102.75), (6, 1, 102.75), (7, -1, 103.75)]
    d = pine_alt(b, 0.25, 4, prev_state="direction")
    assert O.pine_flips(d) == [(4, 1, 101.75)] and list(d["line"][4:]) == [101.75, 102.25, 102.75, 103.25]
    assert O.flips(O.st(*b, periods=4, multiplier=0.25)) == []


def test_pine_period_1_and_short_series():
    """P = 1, on trap 13's bars (ATR = H - L = 2 on every bar; f = 0.25, so the raw bands are hl2 -+ 0.5).
    - Bar 0 has an ATR but no previous one: down. Its upper band is 0.0: the previous close is na (no reset), and the
      raw 100.5 is not below the fallback 0. So the line is 0.0, while lo(0) = 99.5.
    - Bar 1: hi resets to the raw 99.5 (the previous close 99 is above 0), and lo to the raw 98.5 (99 is below
      99.5). The previous line 0.0 equals the previous upper band 0.0, so the bar was down, and the close 99.5 is
      exactly on hi(1) = 99.5: no flip. flip_strict=False buys, at 98.5.
    - Bar 2: the previous close 99.5 is exactly on hi(1), so the band holds at 99.5 (raw 100.5). The close 100.75 is
      above it: a buy, at lo(2) = 99.5.
    Then every series of 0-30 bars, for P = 1, 2, 3, 4 and 10: the warm-up map of ``check_pine``, and each one the
    start of the 30-bar run."""
    o, h, l, c = (np.array([100.0, 99.0, 99.5]), np.array([101.0, 100.0, 101.0]), np.array([99.0, 98.0, 99.0]),
                  np.array([99.0, 99.5, 100.75]))
    r = O.pine_supertrend(o, h, l, c, factor=0.25, atr_period=1)
    tr = check_pine(r, o, h, l, c, 0.25, 1)
    assert list(tr["atr"]) == [2.0] * 3
    assert list(tr["lower"]) == [99.5, 98.5, 99.5] and list(tr["upper"]) == [0.0, 99.5, 99.5]
    assert list(r["trend"]) == [-1, -1, 1] and list(r["line"]) == [0.0, 99.5, 99.5]
    assert O.pine_flips(r) == [(2, 1, 99.5)]
    assert O.pine_flips(pine_alt((o, h, l, c), 0.25, 1, flip_strict=False)) == [(1, 1, 98.5)]
    for p in (1, 2, 3, 4, 10):
        o, h, l, c = walk(30, 53 + p)
        full = O.pine_supertrend(o, h, l, c, atr_period=p)
        check_pine(full, o, h, l, c, 3.0, p)
        for n in range(31):
            part = O.pine_supertrend(o[:n], h[:n], l[:n], c[:n], atr_period=p)
            check_pine(part, o[:n], h[:n], l[:n], c[:n], 3.0, p)
            assert all(same(part[k], full[k][:n]) for k in O.PINE_KEYS), (p, n)


def test_pine_two_zeros_keep_the_previous_operand():
    """Reading 5: the ratchet chooses an operand, as the manual's conditional expressions do. When the raw band equals
    the previous band, the previous one is kept, so only the sign of a zero can tell (prices of exactly zero; these
    are not real bars).
    - P = 1 and f = 0: the raw lower band is hl2 - 0.0, so it has hl2's sign: -0.0, -0.0, +0.0, -0.0 under closes
      of 1. No previous close is below the band, so nothing resets, and the lower band keeps the fallback +0.0 on every
      bar. The trend turns up on bar 1 (1 > hi(1) = +0.0), so the line is +0.0 throughout.
    - Mirrored (f = -0.0, closes of -1), the raw upper band has hl2's sign, and the upper band keeps +0.0 likewise;
      the trend stays down.
    - Taking the raw band on a tie would give -0.0 on bars 0, 1 and 3."""
    z, one = -0.0, np.ones(4)
    sign = lambda xs: [math.copysign(1.0, float(x)) for x in xs]          # noqa: E731
    hl = np.array([z, z, 0.0, z])
    r = O.pine_supertrend(one, hl, hl, one, factor=0.0, atr_period=1)
    tr = pine_trace(one, hl, hl, one, 0.0, 1)
    assert sign((hl + hl) / 2 - 0.0 * tr["atr"]) == [-1.0, -1.0, 1.0, -1.0]         # the raw lower band
    assert list(tr["lower"]) == [0.0] * 4 and sign(tr["lower"]) == [1.0] * 4
    assert list(r["trend"]) == [-1, 1, 1, 1] and list(r["line"]) == [0.0] * 4 and sign(r["line"]) == [1.0] * 4
    r = O.pine_supertrend(-one, hl, hl, -one, factor=-0.0, atr_period=1)
    tr = pine_trace(-one, hl, hl, -one, -0.0, 1)
    assert sign((hl + hl) / 2 + -0.0 * tr["atr"]) == [-1.0, -1.0, 1.0, -1.0]        # the raw upper band
    assert list(tr["upper"]) == [0.0] * 4 and sign(tr["upper"]) == [1.0] * 4
    assert list(r["trend"]) == [-1] * 4 and sign(r["line"]) == [1.0] * 4


@pytest.mark.parametrize("periods", [1, 2, 3, 10, 50])
@pytest.mark.parametrize("factor", [0.5, 3.0, 10.0])
def test_pine_synthetic_grid(periods, factor):
    """Spec section 9's synthetic bars, for ta.supertrend: a gold-like fine walk, a BTC-like walk on a 0.5 grid and a
    tie walk. On each, the invariants of ``check_pine`` (study 1's ATR, the vectorised formulation, the warm-up map,
    the events), and every cut to 0-30 bars."""
    for o, h, l, c in (walk(1500, 400 + periods, 1500.0, 2.0), walk(1500, 500 + periods, 30000.0, 100.0, grid=0.5),
                       tie_walk(1500, 600 + periods)):
        r = O.pine_supertrend(o, h, l, c, factor=factor, atr_period=periods)
        check_pine(r, o, h, l, c, factor, periods)
        for n in range(31):
            part = O.pine_supertrend(o[:n], h[:n], l[:n], c[:n], factor=factor, atr_period=periods)
            assert all(same(part[k], r[k][:n]) for k in O.PINE_KEYS), n


@pytest.mark.parametrize("periods", [2, 3, 10, 50])
def test_pine_against_the_scripts_readings(periods):
    """``st`` under four of its readings (``PINE_LIKE``: the current band, the >= ratchet, the fallback 0 and the start
    down, the reconciliation's COMBO) is a second formulation of ta.supertrend, but for two differences: it can flip
    on the first ATR bar (bar P - 1), and it reads the previous trend from the trend itself. On walks where neither
    happens (asserted), both have the same trend and events on every bar, and the same line from bar P - 1 on. Before
    that the script's bands are na, while the manual's line is 0.0 on bar 0."""
    for seed, p0, vol, grid in ((70, 1500.0, 2.0, None), (71, 30000.0, 100.0, 0.5)):
        o, h, l, c = walk(3000, seed + periods, p0, vol, grid)
        r = O.pine_supertrend(o, h, l, c, atr_period=periods)
        tr = check_pine(r, o, h, l, c, 3.0, periods)
        s = O.st(o, h, l, c, periods=periods, **PINE_LIKE)
        k = periods - 1
        assert not s["change"][k] and not np.any(tr["lower"][k:] == tr["upper"][k:])
        assert same(r["trend"], s["trend"]) and same(r["buy"], s["buy"]) and same(r["sell"], s["sell"])
        assert same(r["line"][k:], s["line"][k:]) and np.all(np.isnan(s["line"][:k]))
        assert len(O.pine_flips(r)) > 40


def test_pine_tie_walk():
    """The tie walk: every TR is 1, and with P = 4 and f = 0.5 the ATR is exactly 1 and the raw bands are each bar's
    own low and high, on the 0.5 grid.
    - Closes land exactly on the current bands, previous closes exactly on the previous bands, and the two bands meet,
      on up bars too. So the strict tests and the previous-trend reading of step 5 are exercised: each of the three
      misreadings that decide a tie changes the trend.
    - With f = 0 both raw bands are hl2, and the bands meet more often still."""
    o, h, l, c = tie_walk(3000, 60)
    r = O.pine_supertrend(o, h, l, c, factor=0.5, atr_period=4)
    tr = check_pine(r, o, h, l, c, 0.5, 4)
    one = pine_one_step(tr, h, l, c, 0.5)
    assert np.all(tr["atr"][3:] == 1.0)
    assert np.sum(c == tr["lower"]) > 500 and np.sum(c == tr["upper"]) > 500
    assert np.sum(one["c1"] == one["p_lo"]) > 500 and np.sum(one["c1"] == one["p_hi"]) > 500
    meet = tr["lower"] == tr["upper"]
    assert np.sum(meet[3:]) > 300 and np.sum(meet[3:] & (r["trend"][3:] == 1)) > 100
    for k, v in (("reset_strict", False), ("flip_strict", False), ("prev_state", "direction")):
        assert np.sum(pine_alt((o, h, l, c), 0.5, 4, **{k: v})["trend"] != r["trend"]) > 100, k
    z = O.pine_supertrend(o, h, l, c, factor=0.0, atr_period=4)
    tz = check_pine(z, o, h, l, c, 0.0, 4)
    assert np.sum(tz["lower"][3:] == tz["upper"][3:]) > np.sum(meet[3:])


def test_pine_readings_defaults_and_sharp():
    """``PINE_READINGS``: the call site with every default is ``pine_supertrend``, and each misreading changes the
    outputs on a path made for it (the hand tests above give its values). Every one but the fallback also moves an
    event."""
    w = walk(1500, 80)
    r = O.pine_supertrend(*w)
    assert same_all(pine_alt(w, 3.0, 10, **{k: v[0] for k, v in O.PINE_READINGS.items()}), r, O.PINE_KEYS)
    case = {
        ("flip_band", "previous"): (path_trap4(), 0.25, 4),
        ("reset_strict", False): (path_pine_tie(), 1.0, 4),
        ("fallback", "raw"): (w, 3.0, 10),
        ("start_test", "atr"): (path_pine_start(), 3.0, 10),
        ("start", "up"): (path_pine_start(), 3.0, 10),
        ("prev_state", "direction"): (path_pine_quirk(), 0.25, 4),
        ("flip_strict", False): (path_pine_tie(), 1.0, 4),
    }
    assert set(case) == set(PINE_ALTERNATIVES)
    for (k, v), (b, f, p) in case.items():
        base = O.pine_supertrend(*b, factor=f, atr_period=p)
        alt = pine_alt(b, f, p, **{k: v})
        assert not same_all(alt, base, O.PINE_KEYS), (k, v)
        assert (O.pine_flips(alt) == O.pine_flips(base)) == (k == "fallback"), (k, v)


@pytest.mark.parametrize("seed, p0, vol", [(81, 1500.0, 2.0), (82, 30000.0, 100.0)])
def test_pine_truncation_invariance(seed, p0, vol):
    """No look-ahead: the outputs up to bar T are unchanged when the bars after T are removed, or changed."""
    o, h, l, c = walk(1200, seed, p0, vol)
    full = O.pine_supertrend(o, h, l, c)
    ft = [t for t, _, _ in O.pine_flips(full)]
    cuts = sorted({0, 1, 8, 9, 10, 11, 100, 500, 1199} | set(ft[:4]) | {t - 1 for t in ft[:4]})
    for T in cuts:
        part = O.pine_supertrend(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1])
        for k in O.PINE_KEYS:
            assert same(part[k], full[k][:T + 1]), (T, k)
    o2, h2, l2, c2 = (x.copy() for x in (o, h, l, c))
    T = 600
    c2[T + 1:] = c2[T + 1:] * 1.5
    h2[T + 1:] = np.maximum(h2[T + 1:] * 1.5, c2[T + 1:])
    l2[T + 1:] = np.minimum(l2[T + 1:] * 0.5, c2[T + 1:])
    other = O.pine_supertrend(o2, h2, l2, c2)
    assert all(same(other[k][:T + 1], full[k][:T + 1]) for k in O.PINE_KEYS)
    assert not same_all(other, full, O.PINE_KEYS)
