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
   - gold and BTC 1H / 4H / 1D from ``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``,
     and nothing after 2026-11-13;
   - it runs, and every value the contract defines exists where it should;
   - the helpers, the vectorised formulation and the mirror agree bit for bit;
   - the third opinion agrees on every flip bar, and a cut at one T changes nothing before it;
   - the claims of the oracle's "What the readings change on our bars" hold.
   Indicator values and event counts only. Section 5 loads the M1 bars of one symbol at a time.

Port A (``backtesting/research/tradeiq3_ind_st.py``) was not read or imported; the two are compared later.
"""

from __future__ import annotations

import inspect
import math
import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.research import external as X
from backtesting.research import tradeiq_ind as I
from backtesting.research import tradeiq_market as TM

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

END = "2026-11-13"
TFS = ("1H", "4H", "1D")
YEARLY = {"1H": (80, 300), "4H": (20, 80), "1D": (3, 15)}       # flips a year: a broad sanity band
COMBO = dict(flip_band="current", ratchet_strict=False, nz_fallback="zero", trend_start=-1)


@pytest.fixture(scope="module")
def real():
    """Per symbol, the study's 1H / 4H / 1D bars from its data start to 2026-11-13 00:00 UTC (exclusive). They come
    from ``tradeiq2_market.load`` (study 2 is frozen, so its guard admits this end) and ``Context(mk).bars(tf)``.
    Only the arrays the tests read are kept; the M1 bars are released at once (one symbol in memory at a time)."""
    from backtesting.data import store
    from backtesting.research import tradeiq2_market as M2
    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache.clear()
            start = M2.data_start(symbol)
            months = set(store.available_months(symbol))
            if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                pytest.skip(f"the tick store of {symbol} is not on this machine")
            try:
                mk = M2.load(symbol, end=END)
            except M2.HoldOutError as e:                          # study 2 not frozen on this machine
                pytest.skip(str(e))
            ctx = M2.Context(mk)
            rows = {}
            for tf in TFS:
                b = ctx.bars(tf)
                rows[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), o=b.o.copy(), h=b.h.copy(), l=b.l.copy(), c=b.c.copy(),
                              vol=b.vol.copy(), complete=b.complete.copy())
            del ctx, mk
            cache[symbol] = rows
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", ["XAUUSDm", "BTCUSDm"])
def test_real_bars(symbol, real):
    rows = real(symbol)
    z = TM.s_of(END)
    T = TM.s_of("2021-06-15 12:00")
    for tf, b in rows.items():
        assert int(b.tc[-1]) <= z and bool(b.complete.all()), tf             # nothing after 2026-11-13
        r = O.st(b.o, b.h, b.l, b.c, v=b.vol)
        assert same_all(r, O.st(b.o, b.h, b.l, b.c)), tf                     # v is not read
        check_values(r, b.o, b.h, b.l, b.c)
        check_helpers(r, b.h, b.l, b.c, 10)
        check_mirror(b.o, b.h, b.l, b.c)
        check_third_opinion(r, b.h, b.l, b.c, 10, 3.0)
        years = (int(b.tc[-1]) - int(b.t[0])) / (365.25 * 86400)
        lo, hi = YEARLY[tf]
        assert lo <= len(O.flips(r)) / years <= hi, tf
        # the docstring's claims: no ties; readings 4, 7 and 8 change no key, 6 only up1 / dn1 on bars 0-9;
        # combined (with a start down), they move the first flip only
        c1 = np.r_[nan, b.c[:-1]]
        assert not np.any((c1 == r["up1"]) | (c1 == r["dn1"]) | (b.c == r["up1"]) | (b.c == r["dn1"])), tf
        for k, v in (("flip_band", "current"), ("ratchet_strict", False), ("flip_strict", False)):
            assert same_all(O.st(b.o, b.h, b.l, b.c, **{k: v}), r), (tf, k)
        zero = O.st(b.o, b.h, b.l, b.c, nz_fallback="zero")
        assert same_all(zero, r, [k for k in O.KEYS if k not in ("up1", "dn1")]), tf
        assert np.all(zero["up1"][:10] == 0.0) and same(zero["up1"][10:], r["up1"][10:]), tf
        assert np.all(zero["dn1"][:10] == 0.0) and same(zero["dn1"][10:], r["dn1"][10:]), tf
        combo = O.st(b.o, b.h, b.l, b.c, **COMBO)
        A = {(t, s) for t, s, _ in O.flips(r)}
        B = {(t, s) for t, s, _ in O.flips(combo)}
        first = min(t for t, _ in A)
        assert len(A ^ B) == 1 and min(t for t, _ in A ^ B) <= first, tf
        assert same(combo["trend"][first:], r["trend"][first:]), tf
        i = int(np.searchsorted(b.tc, T, side="right")) - 1                   # a cut at one T
        part = O.st(b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1])
        assert all(same(part[k], r[k][:i + 1]) for k in O.KEYS), tf
