"""
Port B (the oracle) of LonesomeTheBlue's Pivot Point SuperTrend, ``tests/tradeiq3_oracle_ppst.py`` (study 4, TradeIQ
video 3): its own tests. The spec is ``backtest_results/tradeiq_supertrend/survey/spec_ppst.md``; "trap N" is a row of
its section 8 and "l.N" a line of the script's plain-text copy.

1. The contract: the signature, the keys, the dtypes, the input checks.
2. Hand-made cases, one or more per trap of the spec, each built bar by bar and checked against values worked out by
   hand (the arithmetic is in each test). Most run on an "exact" framework: flat bars of high 101 / low 99 / close
   100, so every true range is 2 and the ATR is exactly 2.0 when its length is a power of two, and pivots whose
   weighted centre divides evenly. Where a misreading is easy to write, the test runs it (the readings of
   ``READINGS``) and shows that it gives another number.
3. An independent formulation (``np_ppst``: pivots by array comparisons, study 1's ``tradeiq_ind.atr``, the
   recursions in short loops over arrays) under every reading, equal bit for bit on random walks on 0.01 and 0.5
   price grids, flat stretches and outside bars, p 1-5, factors 1 / 2.5 / 3 / 10, ATR lengths 1 / 2 / 10 / 50 and
   series of 0-20 bars (spec section 9).
4. Truncation: the outputs up to bar T do not change when the bars after T are removed (every reading except the
   look-ahead one, which this test catches).
5. Real bars (skipped when the tick store is absent): gold and BTC at 1H / 4H / 1D, and the claim markets EURUSDm,
   GBPUSDm, USDJPYm and USTECm at 4H (PREREG 5.6, 6.11), from each market's data start to 2026-11-13, through study
   4's shim: ``tradeiq3_market.load3(symbol, end="2026-11-13")`` then ``Context3(mk).bars``; nothing later is
   loaded. The volumes ``Context3`` serves (the tick volume; BTC's Binance volume from the klines ``load3`` sets,
   PREREG 2.3) are passed to show that the script reads none. Indicator values and event counts only: no trade, no
   profit or loss. Every check reports pass or fail only (``check``): never a value, a bar or a count before
   2021-01-01 (PREREG 3.4; 11, item 9).

Port A (``backtesting/research/tradeiq3_ind_ppst.py``) is not imported here; the two are compared elsewhere.

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_ppst_b.py
"""

from __future__ import annotations

import inspect
import math
import os
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_ppst as O  # noqa: E402

nan = math.nan
FLOATS = ("ph", "pl", "centre", "atr", "up", "dn", "tup", "tdown", "tsl", "support", "resistance")
REAL_END = "2026-11-13"                  # nothing at or after this instant is loaded


# ───────────────────────────── helpers ─────────────────────────────

def same(a, b) -> bool:
    """Bit for bit: the same dtype and shape, NaN in the same places, every other value with the same bits."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype != b.dtype or a.shape != b.shape:
        return False
    if a.dtype.kind == "f":
        na_a, na_b = np.isnan(a), np.isnan(b)
        return bool(np.array_equal(na_a, na_b) and np.array_equal(a[~na_a].view(np.int64), b[~na_b].view(np.int64)))
    return bool(np.array_equal(a, b))


def diff_keys(x, y) -> list:
    return [k for k in O.KEYS if not same(x[k], y[k])]


def bars(rows):
    """Bars from (high, low, close) rows; open = the previous close (the script never reads the open)."""
    a = np.array(rows, dtype=np.float64).reshape(-1, 3)
    h, l, c = a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy()
    o = np.r_[c[:1], c[:-1]]
    return o, h, l, c


FLAT = (101.0, 99.0, 100.0)


def base_rows(n):
    """The exact framework: flat bars (101 / 99 / 100), a pivot high of 101.5 on bar 2 (its low 99.5 sits above the
    flat lows, so it is no pivot low) and a pivot low of 98.5 on bar 6 (its high 100.5 is below the flat highs). Every
    true range is 2. Equal flat neighbours are never strict pivots. Centre: 101.5 from bar 4, then (101.5 * 2 + 98.5)
    / 3 = 301.5 / 3 = 100.5 from bar 8 (exact)."""
    rows = [FLAT] * n
    rows[2] = (101.5, 99.5, 100.0)
    rows[6] = (100.5, 98.5, 100.0)
    return rows


def zigzag(ending="tie"):
    """The exact framework (``pd=4``: ATR 2.0 from bar 3), then a slide and a climb whose every true range is 2
    (each bar moves at most 2 from the previous close and spans 2):

    * bars 12-13 close 98, 96; bar 14 closes 95.5, exactly the TUp of bar 13 (no sell: the test is strict);
    * bar 15 closes 96 (the ratchet resets: close(14) = 95.5 is not above TUp(14) = 95.5, so TUp(15) = Up = 94.5);
    * bar 16 closes 95, above TUp(15) = 94.5 (no sell); bar 17 closes 93 (sell); bar 18 closes 95 with the same low
      93, a tie, so the bottom is no pivot low;
    * bars 19-23 close 97, 99, 101, 103, 105.

    ``ending="tie"``: bar 24 closes 106.5, exactly TDown(23) (no buy), bar 25 closes 107 (buy).
    ``ending="pivot"``: bar 24 is a pivot high of 108 (true range 3) closing 106, bar 25 closes 106.25, bar 26 closes
    107 (buy) and confirms the pivot: (100.5 * 2 + 108) / 3 = 103 exactly."""
    rows = base_rows(12)
    rows += [(100, 98, 98), (98, 96, 96), (97, 95, 95.5), (96.5, 94.5, 96), (96, 94, 95), (95, 93, 93), (95, 93, 95)]
    rows += [(x, x - 2, x) for x in (97.0, 99.0, 101.0, 103.0, 105.0)]
    if ending == "tie":
        rows += [(107, 105, 106.5), (107.5, 105.5, 107)]
    else:
        rows += [(108, 106, 106), (107, 105, 106.25), (107.5, 105.5, 107)]
    return bars(rows)


def f64(variant):
    """The exact framework over 70 bars with ``pd=64`` (2 / 64 = 0.03125 is exact: ATR 2.0 from bar 63) and
    ``factor=1`` (bands 100.5 -+ 2 = 98.5 / 102.5 from bar 63), then:

    * ``"crossed"``: bar 70 is a wick to 81 closing 100 (true range 20), a pivot low that bar 72 confirms: the centre
      drops to (100.5 * 2 + 81) / 3 = 94 while TUp stays at 98.5, so the bands cross; bar 73 closes 97, between them;
    * ``"current"``: bar 70 is a pivot high of 108 closing 100 (true range 9) that bar 72 confirms: the centre rises to
      (201 + 108) / 3 = 103 and TUp(72) to about 100.89; bar 72 closes 99, between TUp(71) = 98.5 and TUp(72)."""
    rows = base_rows(70)
    if variant == "crossed":
        rows += [(101, 81, 100), FLAT, FLAT, (100, 97, 97)]
    else:
        rows += [(108, 99, 100), FLAT, (100, 98, 99)]
    return bars(rows)


def walk(n, seed, p0=1500.0, vol=2.0, grid=None):
    """A random walk with wicks; ``grid`` rounds every price to that step (ties between bars)."""
    rng = np.random.default_rng(seed)
    c = p0 + np.cumsum(rng.normal(0.0, vol, n))
    o = np.r_[p0, c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0.0, vol, n)
    l = np.minimum(o, c) - rng.uniform(0.0, vol, n)
    if grid is not None:
        o, h, l, c = (np.round(x / grid) * grid for x in (o, h, l, c))
    return o, h, l, c


def flat_and_outside(n, seed):
    """Flat stretches (equal highs and lows: ties everywhere) broken by single outside bars and small steps."""
    rng = np.random.default_rng(seed)
    c = np.empty(n)
    level = 100.0
    for t in range(n):
        if rng.random() < 0.08:
            level += float(rng.choice([-1.0, -0.5, 0.5, 1.0]))
        c[t] = level
    h, l = c + 0.5, c - 0.5
    out = rng.random(n) < 0.06
    h[out] += rng.choice([1.0, 2.0], out.sum())
    l[out] -= rng.choice([1.0, 2.0], out.sum())
    return np.r_[c[:1], c[:-1]], h, l, c


def truthy_arr(x):
    return ~np.isnan(x) & (x != 0)


def np_ppst(o, h, l, c, prd=2, factor=3, pd=10, ties="strict", pivot_at="confirmation", pivot_window="full",
            both_pivots="ph", centre_formula="script", band_centre="current", ratchet_nz=False,
            trend_bands="previous", trend_rule="script", tsl_bands="current"):
    """An independent formulation of every key under every reading: the pivot test as array comparisons on each pivot
    bar, shifted to its confirmation bar; study 1's ``tradeiq_ind.atr``; the centre, the ratchets and the trend as
    short loops over arrays; the rest vectorised. Same operations in the same order, so equal bit for bit."""
    h, l, c = (np.asarray(x, np.float64) for x in (h, l, c))
    n, p, f = len(c), int(prd), float(factor)
    k = np.arange(n)
    eq_old, eq_new = ties in ("left", "both"), ties in ("right", "both")
    ok_h, ok_l = np.ones(n, bool), np.ones(n, bool)
    for d in range(1, p + 1):
        for j, eq, cut_ok in ((k - d, eq_old, pivot_window == "short"), (k + d, eq_new, False)):
            inside = (j >= 0) & (j < n)
            jj = np.clip(j, 0, max(n - 1, 0))
            hit_h = (h > h[jj]) | (eq & (h == h[jj]))
            hit_l = (l < l[jj]) | (eq & (l == l[jj]))
            missing_ok = cut_ok & (j < 0)
            ok_h &= (inside & hit_h) | missing_ok
            ok_l &= (inside & hit_l) | missing_ok
    piv_h, piv_l = np.where(ok_h, h, nan), np.where(ok_l, l, nan)      # on the pivot bar
    if pivot_at == "confirmation":
        ph, pl = np.full(n, nan), np.full(n, nan)
        if n > p:
            ph[p:], pl[p:] = piv_h[:n - p], piv_l[:n - p]
    else:
        ph, pl = piv_h, piv_l

    th, tl = truthy_arr(ph), truthy_arr(pl)
    centre = np.full(n, nan)
    cur = nan
    for t in range(n):
        if both_pivots == "ph":
            seq = [ph[t]] if th[t] else ([pl[t]] if tl[t] else [])
        elif both_pivots == "pl":
            seq = [pl[t]] if tl[t] else ([ph[t]] if th[t] else [])
        else:
            pair = [(ph[t], th[t]), (pl[t], tl[t])]
            if both_pivots == "pl_ph":
                pair.reverse()
            seq = [x for x, ok in pair if ok]
        for x in seq:
            if math.isnan(cur):
                cur = float(x)
            elif centre_formula == "script":
                cur = (cur * 2 + x) / 3
            elif centre_formula == "step":
                cur = cur + (x - cur) / 3
            else:
                cur = (2 / 3) * cur + x / 3
        centre[t] = cur
    a = I.atr(h, l, c, pd)
    base = centre if band_centre == "current" else np.r_[nan, centre[:-1]][:n]
    up, dn = base - f * a, base + f * a
    tup, tdn = up.copy(), dn.copy()
    for t in range(1, n):
        pu, pdn = tup[t - 1], tdn[t - 1]
        if ratchet_nz:
            pu, pdn = (0.0 if math.isnan(pu) else pu), (0.0 if math.isnan(pdn) else pdn)
        if c[t - 1] > pu:
            tup[t] = nan if math.isnan(up[t]) else max(up[t], pu)
        if c[t - 1] < pdn:
            tdn[t] = nan if math.isnan(dn[t]) else min(dn[t], pdn)
    trend = np.ones(n, np.int8)
    for t in range(n):
        before = 1 if t == 0 else int(trend[t - 1])
        if trend_bands == "previous":
            upper, lower = (tdn[t - 1], tup[t - 1]) if t > 0 else (nan, nan)
        else:
            upper, lower = tdn[t], tup[t]
        if trend_rule == "script":
            trend[t] = 1 if c[t] > upper else (-1 if c[t] < lower else before)
        else:
            trend[t] = 1 if (before == -1 and c[t] > upper) else (-1 if (before == 1 and c[t] < lower) else before)
    if tsl_bands == "current":
        tsl = np.where(trend == 1, tup, tdn)
    else:
        tsl = np.where(trend == 1, np.r_[nan, tup[:-1]][:n], np.r_[nan, tdn[:-1]][:n])

    def last_of(x, ok):
        out, cur_v = np.full(n, nan), nan
        for t in range(n):
            if ok[t]:
                cur_v = x[t]
            out[t] = cur_v
        return out

    prev = np.r_[0, trend[:-1]].astype(np.int8)[:n]
    return {"ph": ph, "pl": pl, "centre": centre, "atr": a, "up": up, "dn": dn, "tup": tup, "tdown": tdn, "tsl": tsl,
            "support": last_of(pl, tl), "resistance": last_of(ph, th), "trend": trend,
            "buy": (trend == 1) & (prev == -1), "sell": (trend == -1) & (prev == 1),
            "change": (trend != prev) & (k > 0)}


def alternatives():
    """Every (reading, value) pair other than the default."""
    return [(name, v) for name, vals in O.READINGS.items() for v in vals[1:]]


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_contract_signature_keys_dtypes():
    sig = inspect.signature(O.ppst)
    names = list(sig.parameters)
    assert names[:5] == ["o", "h", "l", "c", "v"] and sig.parameters["v"].default is None
    assert all(sig.parameters[k].kind is inspect.Parameter.KEYWORD_ONLY for k in names[5:])
    defaults = {k: sig.parameters[k].default for k in names[5:]}
    assert defaults == {**O.DEFAULTS, **{name: vals[0] for name, vals in O.READINGS.items()}}
    assert O.DEFAULTS == {"prd": 2, "factor": 3, "pd": 10}                 # l.6-8
    assert O.KEYS == ("ph", "pl", "centre", "atr", "up", "dn", "tup", "tdown", "tsl", "support", "resistance",
                      "trend", "buy", "sell", "change")
    o, h, l, c = walk(300, 1)
    r = O.ppst(o, h, l, c)
    assert tuple(r) == O.KEYS
    for k in FLOATS:
        assert r[k].dtype == np.float64 and r[k].shape == (300,), k
    assert r["trend"].dtype == np.int8
    for k in ("buy", "sell", "change"):
        assert r[k].dtype == np.bool_, k
    assert diff_keys(r, O.ppst(o, h, l, c, v=np.arange(300.0))) == []        # the volume is not read
    assert diff_keys(r, O.ppst(o * 0 + 1.0, h, l, c)) == []                  # neither is the open


def test_inputs_refused_and_left_alone():
    o, h, l, c = walk(120, 3)
    keep = [x.copy() for x in (o, h, l, c)]
    O.ppst(o, h, l, c, pivot_at="pivot", ratchet_nz=True)
    assert all(same(a, b) for a, b in zip(keep, (o, h, l, c)))
    bad = c.copy()
    bad[50] = nan
    with pytest.raises(ValueError):
        O.ppst(o, h, l, bad)
    with pytest.raises(ValueError):
        O.ppst(o, h, l, c[:-1])
    with pytest.raises(ValueError):
        O.ppst(o, h, l, c, v=np.ones(5))
    with pytest.raises(ValueError):
        O.ppst(o, h, l, np.vstack([c, c]))
    for kw in (dict(prd=0), dict(prd=51), dict(prd=2.5), dict(prd=True), dict(pd=0), dict(pd=1.5), dict(factor=0.9),
               dict(factor=nan), dict(factor=True), dict(factor="3"), dict(ties="loose"), dict(ratchet_nz="yes"),
               dict(pivot_at="bar"), dict(both_pivots="high"), dict(trend_rule=1)):
        with pytest.raises(ValueError):
            O.ppst(o, h, l, c, **kw)
    with pytest.raises(TypeError):
        O.ppst(o, h, l, c, None, 2)                                          # the inputs are keyword-only
    assert diff_keys(O.ppst(o, h, l, c, prd=2.0, pd=10.0), O.ppst(o, h, l, c)) == []   # integral floats pass


def test_empty_and_short_series():
    r = O.ppst([], [], [], [])
    assert all(len(v) == 0 for v in r.values()) and r["trend"].dtype == np.int8
    o, h, l, c = walk(20, 4, grid=0.5)
    for n in range(21):
        r = O.ppst(o[:n], h[:n], l[:n], c[:n], pd=2)
        assert all(len(v) == n for v in r.values())
        if n <= 5:                                    # the bands need a pivot (bar 4 at the earliest): no flip
            assert np.all(r["trend"] == 1)
        assert np.all(np.isnan(r["ph"][:4])) and np.all(np.isnan(r["pl"][:4]))


# ───────────────────────────── 1. the ATR (spec 3.5, trap 12) ─────────────────────────────

def test_atr_by_hand():
    """``atr(4)`` on five bars. True ranges: bar 0 high - low = 2; bar 1 (104 / 103 after a close of 100): max(1, 4,
    3) = 4; bar 2 (103.5 / 101.5 after 103.5): max(2, 0, 2) = 2; bar 3 (103 / 102 after 102): max(1, 1, 0) = 1; bar 4
    (100 / 99.5 after 102.5): max(0.5, 2.5, 3) = 3. The seed on bar 3 adds tr[i] / 4 from the newest: 0.25 + 0.5 +
    1.0 + 0.5 = 2.25; bar 4: 0.25 * 3 + 0.75 * 2.25 = 0.75 + 1.6875 = 2.4375 (all exact)."""
    o, h, l, c = bars([(101, 99, 100), (104, 103, 103.5), (103.5, 101.5, 102), (103, 102, 102.5),
                       (100, 99.5, 99.75)])
    site = O.Atr(4)
    got, trs = [], []
    for t in range(5):
        got.append(site(float(h[t]), float(l[t]), float(c[t])))
        trs.append(site.tr)
    assert trs == [2.0, 4.0, 2.0, 1.0, 3.0]
    assert got == [None, None, None, 2.25, 2.4375]
    a = O.ppst(o, h, l, c, pd=4)["atr"]
    assert same(a, np.array([nan, nan, nan, 2.25, 2.4375]))
    assert same(O.ppst(o, h, l, c, pd=1)["atr"], np.array(trs))              # atr(1) is the true range itself
    # misreadings give other numbers: an RMA started from its first true range, a seed without the bar-0 range
    first = 2.0
    for x in (4.0, 2.0, 1.0):
        first = 0.25 * x + 0.75 * first
    assert first == 2.03125 and first != a[3]
    assert (4.0 + 2.0 + 1.0 + 3.0) / 4 != a[4]


@pytest.mark.parametrize("length", [1, 2, 10, 50])
def test_atr_equals_study1_bit_for_bit(length):
    for seed, p0, vol, grid in ((5, 1500.0, 2.0, None), (6, 30000.0, 100.0, 0.01), (7, 50.0, 0.3, 0.5)):
        o, h, l, c = walk(800, seed, p0, vol, grid)
        r = O.ppst(o, h, l, c, pd=length)
        assert same(r["atr"], I.atr(h, l, c, length)), (seed, length)
        assert np.all(np.isnan(r["atr"][:length - 1])) and np.all(np.isfinite(r["atr"][length - 1:]))
        s33, s34 = O.Atr(length), O.Atr(length)                 # the two call sites of l.33-34 run in step
        for t in range(50):
            assert s33(float(h[t]), float(l[t]), float(c[t])) == s34(float(h[t]), float(l[t]), float(c[t]))


# ───────────────────────────── 2. the pivots (traps 1, 2, 16) ─────────────────────────────

S1 = [(10, 8, 9), (11, 9, 10), (15, 13, 14), (12, 10, 11), (11, 9, 10), (10.5, 8.5, 9.5), (10.25, 8.25, 9.25),
      (10.125, 8.125, 9.125)]


def test_trap2_trap16_pivot_known_two_bars_late():
    """Highs 10, 11, 15, 12, 11, then falling: bar 2 is a pivot high (15 above 10, 11 and 12, 11). ``pivothigh(2, 2)``
    gives 15 on bar 4, its confirmation bar, and na on bars 0-3: no pivot exists before bar 2p = 4 (trap 16). The lows
    fall after bar 2, so there is no pivot low. The centre and the resistance are 15 from bar 4; support stays na."""
    o, h, l, c = bars(S1)
    r = O.ppst(o, h, l, c, pd=2)
    assert same(r["ph"], np.array([nan, nan, nan, nan, 15.0, nan, nan, nan]))
    assert np.all(np.isnan(r["pl"])) and np.all(np.isnan(r["support"]))
    assert same(r["centre"], np.array([nan] * 4 + [15.0] * 4))
    assert same(r["resistance"], np.array([nan] * 4 + [15.0] * 4))
    assert np.all(np.isnan(r["up"][:4])) and r["up"][4] == 15.0 - 3.0 * r["atr"][4]     # bands from the confirmation
    assert O.pivot_events(r) == [("H", 2, 4, 15.0)]


def test_trap2_pivot_at_its_own_bar_is_a_lookahead():
    """``pivot_at="pivot"`` (the misreading) puts the 15 on bar 2, before bars 3 and 4 have closed. On a walk it is the
    script's pivots moved back by p bars, the last p bars cannot have one, and a cut at T changes the bars before T."""
    o, h, l, c = bars(S1)
    r = O.ppst(o, h, l, c, pd=2, pivot_at="pivot")
    assert same(r["ph"], np.array([nan, nan, 15.0, nan, nan, nan, nan, nan]))
    assert r["centre"][2] == 15.0 and math.isnan(O.ppst(o, h, l, c, pd=2)["centre"][2])
    for p in (1, 2, 3):
        o, h, l, c = walk(400, 8, grid=0.5)
        lit = O.ppst(o, h, l, c, prd=p)
        ahead = O.ppst(o, h, l, c, prd=p, pivot_at="pivot")
        for k in ("ph", "pl"):
            assert same(ahead[k][:-p], lit[k][p:]) and np.all(np.isnan(ahead[k][-p:])), (p, k)
        bar = int(np.flatnonzero(~np.isnan(ahead["ph"]))[5])
        cut = O.ppst(o[:bar + 1], h[:bar + 1], l[:bar + 1], c[:bar + 1], prd=p, pivot_at="pivot")
        assert not math.isnan(ahead["ph"][bar]) and math.isnan(cut["ph"][bar])   # it needed bars after `bar`


def test_trap16_short_window_changes_only_the_start():
    """``pivot_window="short"``: bar 0's low 8 is below bars 1-2 (9, 13) and has no older bar, so the shortened window
    makes it a pivot low on bar 2; the full window has none before bar 4. With it the centre starts at 8 on bar 2, then
    (8 * 2 + 15) / 3 = 31 / 3 on bar 4."""
    o, h, l, c = bars(S1)
    r = O.ppst(o, h, l, c, pd=2, pivot_window="short")
    assert same(r["pl"], np.array([nan, nan, 8.0, nan, nan, nan, nan, nan]))
    assert same(r["ph"], O.ppst(o, h, l, c, pd=2)["ph"])
    assert r["centre"][2] == 8.0 and r["centre"][4] == 31.0 / 3.0 and r["support"][2] == 8.0
    for p in (1, 2, 4):
        o, h, l, c = walk(300, 9, grid=0.5)
        a, b = O.ppst(o, h, l, c, prd=p), O.ppst(o, h, l, c, prd=p, pivot_window="short")
        for k in ("ph", "pl"):
            assert same(a[k][2 * p:], b[k][2 * p:]) and np.all(np.isnan(a[k][:2 * p])), (p, k)
            assert np.all(np.isnan(b[k][:p])), (p, k)


TIE_A = [101.0, 103.0, 105.0, 105.0, 102.0, 101.0, 100.5]          # equal highs at c - 1 and c
TIE_B = [101.0, 102.0, 105.0, 103.0, 105.0, 102.0, 101.0, 100.5]   # equal highs at c and c + 2


@pytest.mark.parametrize("highs, want", [
    (TIE_A, {"strict": {}, "left": {5: 105.0}, "right": {4: 105.0}, "both": {4: 105.0, 5: 105.0}}),
    (TIE_B, {"strict": {}, "left": {6: 105.0}, "right": {4: 105.0}, "both": {4: 105.0, 6: 105.0}}),
])
def test_trap1_ties_on_highs(highs, want):
    """TIE_A: bars 2 and 3 both reach 105. Bar 2 has the equal value on its newer side, bar 3 on its older side, so
    "right" confirms bar 2 (on bar 4), "left" bar 3 (on bar 5), "both" both, "strict" neither. TIE_B: bars 2 and 4
    reach 105 (bar 3 is 103 between them): "right" confirms bar 2 (on bar 4), "left" bar 4 (on bar 6). The lows
    (highs - 1) have no pivot under any reading."""
    o, h, l, c = bars([(x, x - 1, x - 0.5) for x in highs])
    for ties, rows in want.items():
        r = O.ppst(o, h, l, c, pd=2, ties=ties)
        expect = np.full(len(highs), nan)
        for t, v in rows.items():
            expect[t] = v
        assert same(r["ph"], expect), ties
        assert np.all(np.isnan(r["pl"])), ties
        first = min(rows) if rows else len(highs)
        assert np.all(np.isnan(r["centre"][:first])) and np.all(r["centre"][first:] == 105.0), ties


def test_trap1_ties_on_lows():
    """The mirror of TIE_A on the lows: 99, 97, 95, 95, 98, 99, 99.5 (highs = lows + 1: no pivot high)."""
    lows = [99.0, 97.0, 95.0, 95.0, 98.0, 99.0, 99.5]
    o, h, l, c = bars([(x + 1, x, x + 0.5) for x in lows])
    got = {t: np.flatnonzero(~np.isnan(O.ppst(o, h, l, c, pd=2, ties=t)["pl"])).tolist() for t in O.READINGS["ties"]}
    assert got == {"strict": [], "left": [5], "right": [4], "both": [4, 5]}
    assert O.ppst(o, h, l, c, pd=2, ties="both")["support"][5] == 95.0


@pytest.mark.parametrize("ties", O.READINGS["ties"])
def test_pivots_against_brute_force(ties):
    """Every tie reading, p = 1 .. 5, on 0.5- and 0.01-grid walks and on flat stretches: ``ph`` / ``pl`` equal a
    brute-force scan of each window (the candidate against each neighbour, written out with Python's max / min)."""
    for o, h, l, c in (walk(500, 10, grid=0.5), walk(500, 11, grid=0.01), flat_and_outside(500, 12)):
        for p in range(1, 6):
            r = O.ppst(o, h, l, c, prd=p, ties=ties)
            for t in range(len(c)):
                want_h = want_l = nan
                if t >= 2 * p:
                    cand = t - p
                    older, newer = list(range(cand - p, cand)), list(range(cand + 1, t + 1))
                    oh, nh = max(h[older]), max(h[newer])
                    ol, nl = min(l[older]), min(l[newer])
                    ok_old_h = h[cand] >= oh if ties in ("left", "both") else h[cand] > oh
                    ok_new_h = h[cand] >= nh if ties in ("right", "both") else h[cand] > nh
                    ok_old_l = l[cand] <= ol if ties in ("left", "both") else l[cand] < ol
                    ok_new_l = l[cand] <= nl if ties in ("right", "both") else l[cand] < nl
                    want_h = h[cand] if ok_old_h and ok_new_h else nan
                    want_l = l[cand] if ok_old_l and ok_new_l else nan
                assert same(r["ph"][t:t + 1], np.array([want_h])), (ties, p, t)
                assert same(r["pl"][t:t + 1], np.array([want_l])), (ties, p, t)


def test_tie_readings_nest():
    """Allowing equal values only adds pivots: strict <= left, right <= both, as sets, on a 0.5 grid."""
    o, h, l, c = walk(3000, 13, grid=0.5)
    sets = {}
    for ties in O.READINGS["ties"]:
        r = O.ppst(o, h, l, c, ties=ties)
        sets[ties] = (set(np.flatnonzero(~np.isnan(r["ph"]))), set(np.flatnonzero(~np.isnan(r["pl"]))))
    for i in (0, 1):
        assert sets["strict"][i] < sets["left"][i] < sets["both"][i]
        assert sets["strict"][i] < sets["right"][i] < sets["both"][i]
        assert sets["left"][i] | sets["right"][i] <= sets["both"][i]


# ───────────────────────────── 3. the centre (traps 3, 4, 5) ─────────────────────────────

def test_trap5_three_pivots_by_hand():
    """Flat bars 1995 / 1990 with a pivot high of 1997.4 on bar 2, a pivot low of 1985.73 on bar 6 and a pivot high of
    2009.27 on bar 10 (confirmed on bars 4, 8, 12). The centre: 1997.4; then (1997.4 * 2 + 1985.73) / 3 = 1993.51 in
    exact arithmetic, 1993.5100000000002 in doubles (3994.8 + 1985.73 = 5980.53, rounded, then / 3); then
    (1993.5100000000002 * 2 + 2009.27) / 3 = 1998.7633333333335. The other two formulas of the same number round
    otherwise on both pivots: step (c + (p - c) / 3) gives 1993.51 and 1998.7633333333333, weights ((2 / 3) c + p / 3)
    1993.5099999999998 and 1998.763333333333."""
    rows = [(1995.0, 1990.0, 1992.5)] * 14
    rows[2] = (1997.4, 1990.0, 1992.5)
    rows[6] = (1995.0, 1985.73, 1992.5)
    rows[10] = (2009.27, 1990.0, 1992.5)
    o, h, l, c = bars(rows)
    c2 = (1997.4 * 2 + 1985.73) / 3
    c3 = (c2 * 2 + 2009.27) / 3
    assert (c2, c3) == (1993.5100000000002, 1998.7633333333335)
    r = O.ppst(o, h, l, c)
    assert same(r["centre"], np.array([nan] * 4 + [1997.4] * 4 + [c2] * 4 + [c3] * 2))
    assert O.pivot_events(r) == [("H", 2, 4, 1997.4), ("L", 6, 8, 1985.73), ("H", 10, 12, 2009.27)]
    step = O.ppst(o, h, l, c, centre_formula="step")["centre"]
    weights = O.ppst(o, h, l, c, centre_formula="weights")["centre"]
    assert (step[8], step[12]) == (1993.51, 1998.7633333333333)
    assert (weights[8], weights[12]) == (1993.5099999999998, 1998.763333333333)
    assert step[4] == weights[4] == 1997.4                      # the first pivot is taken as it is under all three


def test_trap3_outside_bar():
    """Flat bars (101 / 99) with a pivot high of 103 on bar 2 (centre 103 from bar 4) and an outside bar on bar 6,
    high 106 and low 94, the highest high and the lowest low of its window: on bar 8 it is both a pivot high and a pivot
    low. Only the high enters the centre: (103 * 2 + 106) / 3 = 104. Both set the levels: support 94, resistance 106.
    The readings: the low only, (206 + 94) / 3 = 100; both, the high first, 104 then (208 + 94) / 3 = 100.666..;
    both, the low first, 100 then (200 + 106) / 3 = 102."""
    rows = [FLAT] * 12
    rows[2] = (103.0, 99.0, 100.0)
    rows[6] = (106.0, 94.0, 100.0)
    o, h, l, c = bars(rows)
    r = O.ppst(o, h, l, c)
    assert (r["ph"][8], r["pl"][8]) == (106.0, 94.0)
    assert same(r["centre"], np.array([nan] * 4 + [103.0] * 4 + [104.0] * 4))
    assert (r["support"][8], r["resistance"][8], r["resistance"][7]) == (94.0, 106.0, 103.0)
    assert np.all(np.isnan(r["support"][:8]))
    want = {"pl": 100.0, "ph_pl": 302.0 / 3.0, "pl_ph": 102.0}
    for reading, centre in want.items():
        alt = O.ppst(o, h, l, c, both_pivots=reading)
        assert alt["centre"][8] == centre and alt["centre"][11] == centre, reading
        assert same(alt["support"], r["support"]) and same(alt["resistance"], r["resistance"]), reading
    assert want["ph_pl"] == 100.66666666666667


def test_trap4_a_zero_pivot_is_no_pivot():
    """Pine v4 reads a number as a condition: 0 is false. A pivot low of exactly 0.0 (bar 2, flat bars 1.25 / 0.75)
    comes out of ``pivotlow`` as 0.0, but ``lastpp`` (l.24) skips it as a false condition and the support (l.60)
    keeps its previous value, na; the next pivot low, 0.5 on bar 6, starts the centre and the support on bar 8. A
    negative pivot is not 0, so it counts."""
    rows = [(1.25, 0.75, 1.0)] * 10
    rows[2] = (1.25, 0.0, 1.0)
    rows[6] = (1.25, 0.5, 1.0)
    o, h, l, c = bars(rows)
    r = O.ppst(o, h, l, c, pd=4)
    assert r["pl"][4] == 0.0 and r["pl"][8] == 0.5
    assert np.all(np.isnan(r["centre"][:8])) and np.all(np.isnan(r["support"][:8]))
    assert np.all(np.isnan(r["up"][:8])) and r["centre"][8] == 0.5 and r["support"][8] == 0.5
    rows[2] = (1.25, -0.5, 1.0)
    o, h, l, c = bars(rows)
    r = O.ppst(o, h, l, c, pd=4)
    assert r["centre"][4] == -0.5 and r["support"][4] == -0.5
    assert r["centre"][8] == (-0.5 * 2 + 0.5) / 3


# ───────────────────────────── 4. the bands and the ratchet (traps 6, 7, 10) ─────────────────────────────

def test_exact_framework_bands():
    """``pd=4``, the default factor 3: ATR 2.0 from bar 3, so 3 ATR = 6. Bars 4-7: centre 101.5, Up 95.5, Dn 107.5, and
    TUp / TDown start equal to them (no ratchet while TUp(t-1) is na). Bar 8 confirms the pivot low: centre 100.5, Up
    94.5, Dn 106.5. The ratchet holds TUp at 95.5 (close(7) = 100 > 95.5, max(94.5, 95.5)) and lets TDown fall to
    106.5 (close(7) = 100 < 107.5, min(106.5, 107.5)). The trend is +1 throughout and the line is TUp."""
    o, h, l, c = zigzag()
    r = O.ppst(o, h, l, c, pd=4)
    assert same(I.true_range(h, l, c), np.full(len(c), 2.0))
    assert np.all(np.isnan(r["atr"][:3])) and np.all(r["atr"][3:] == 2.0)
    want = {"centre": (101.5, 100.5), "up": (95.5, 94.5), "dn": (107.5, 106.5), "tup": (95.5, 95.5),
            "tdown": (107.5, 106.5), "tsl": (95.5, 95.5)}
    for k, (a, b) in want.items():
        assert np.all(np.isnan(r[k][:4])), k
        assert np.all(r[k][4:8] == a) and np.all(r[k][8:14] == b), k
    assert np.all(r["trend"][:14] == 1) and not r["change"][:14].any()


def test_ratchet_and_trend_tests_are_strict():
    """The slide and climb of ``zigzag("tie")``:

    * bar 14 closes 95.5 = TUp(13): the down test close(14) < TUp(13) is false, no sell;
    * TUp(15) = Up(15) = 94.5: the ratchet's test close(14) > TUp(14) (95.5 > 95.5) is false, so the ratchet resets
      to Up;
    * bar 16 closes 95 > TUp(15) = 94.5: no sell (a ratchet with >= would have kept 95.5 and sold here);
    * bar 17 closes 93 < 94.5: Sell, the line jumps to TDown(17) = 106.5;
    * bar 24 closes 106.5 = TDown(23): no buy; bar 25 closes 107: Buy, the line is TUp(25) = 94.5.

    One ulp beyond each tie flips on that bar instead."""
    o, h, l, c = zigzag("tie")
    r = O.ppst(o, h, l, c, pd=4)
    assert (r["tup"][13], r["tup"][14], r["tup"][15], r["tup"][16]) == (95.5, 95.5, 94.5, 94.5)
    assert r["trend"][14] == 1 and r["trend"][16] == 1
    assert O.flip_events(r) == [(17, -1, 106.5), (25, 1, 94.5)]
    assert (r["tdown"][23], r["trend"][24]) == (106.5, -1)
    for t, x, flip in ((14, np.nextafter(95.5, -np.inf), (14, -1, 106.5)), (24, np.nextafter(106.5, np.inf),
                                                                              (24, 1, 94.5))):
        c2 = c.copy()
        c2[t] = x
        assert same(I.true_range(h, l, c2), I.true_range(h, l, c))             # the same ATR: only the test moves
        assert O.flip_events(O.ppst(o, h, l, c2, pd=4))[0 if t == 14 else 1] == flip


def test_trap6_trap10_pivot_confirmed_on_a_flip_bar():
    """``zigzag("pivot")``: bar 26 closes 107 > TDown(25) = 106.5 and confirms the pivot high of bar 24 (108). The trend
    test read the previous bar's band, so the pivot does not cause the buy; the line of the buy bar includes it:
    centre (201 + 108) / 3 = 103; ATR 2.25 (bar 24: 0.25 * 3 + 0.75 * 2), 2.1875 (0.5 + 0.75 * 2.25), 2.140625 (0.5
    + 0.75 * 2.1875); Up(26) = 103 - 6.421875 = 96.578125 > TUp(25) = 94.5, so TUp(26) = TSL(26) = 96.578125.
    Bands from the previous centre (trap 6) would give max(100.5 - 6.421875, 94.5) = 94.5; the previous bar's line
    (trap 10) 94.5 too."""
    o, h, l, c = zigzag("pivot")
    r = O.ppst(o, h, l, c, pd=4)
    assert (r["atr"][24], r["atr"][25], r["atr"][26]) == (2.25, 2.1875, 2.140625)
    assert (r["ph"][26], r["centre"][26], r["up"][26]) == (108.0, 103.0, 96.578125)
    assert (r["tup"][25], r["tup"][26], r["tsl"][26], r["tdown"][25]) == (94.5, 96.578125, 96.578125, 106.5)
    assert O.flip_events(r) == [(17, -1, 106.5), (26, 1, 96.578125)]
    assert O.pivot_events(r) == [("H", 2, 4, 101.5), ("L", 6, 8, 98.5), ("H", 24, 26, 108.0)]
    prev_c = O.ppst(o, h, l, c, pd=4, band_centre="previous")
    assert (prev_c["up"][26], prev_c["tsl"][26], prev_c["centre"][26]) == (94.078125, 94.5, 103.0)
    lag = O.ppst(o, h, l, c, pd=4, tsl_bands="previous")
    assert (lag["tsl"][26], lag["tup"][26]) == (94.5, 96.578125)
    for alt in (prev_c, lag):
        assert O.flip_events(alt)[1][:2] == (26, 1)                              # the same buy, another line


def test_trap7_no_nz_in_the_ratchet():
    """Prices near 1 (flat 1.25 / 0.75, true range 0.5, ``pd=4``: ATR 0.5) with a pivot high of 1.375 on bar 2: from bar
    4, Up = 1.375 - 1.5 = -0.125 and Dn = 2.875. As written, TUp(4) = Up (TUp(3) is na, the test is false) and stays
    -0.125. With ``nz`` (the misreading) close(3) > 0 holds and TUp = max(-0.125, 0) = 0.0 from bar 4 on. At positive
    bands the ``nz`` changes nothing (min(Dn, 0) is never taken, max(Up, 0) = Up)."""
    rows = [(1.25, 0.75, 1.0)] * 9
    rows[2] = (1.375, 0.875, 1.0)
    o, h, l, c = bars(rows)
    r = O.ppst(o, h, l, c, pd=4)
    z = O.ppst(o, h, l, c, pd=4, ratchet_nz=True)
    assert np.all(r["atr"][3:] == 0.5) and np.all(r["up"][4:] == -0.125)
    assert np.all(r["tup"][4:] == -0.125) and np.all(z["tup"][4:] == 0.0) and np.all(np.isnan(z["tup"][:4]))
    assert same(z["tdown"], r["tdown"]) and np.all(r["tdown"][4:] == 2.875)
    assert diff_keys(r, z) == ["tup", "tsl"]
    for seed in (14, 15):
        o, h, l, c = walk(1500, seed)
        assert diff_keys(O.ppst(o, h, l, c), O.ppst(o, h, l, c, ratchet_nz=True)) == []


# ───────────────────────────── 5. the trend (traps 8, 9, 15) ─────────────────────────────

def test_trap9_trap15_start():
    """Bar 0's trend is +1 (l.42 falls back to 1 when there is no previous trend) and nothing flips there (the previous
    trend and ``change`` are na). The bands first exist on bar 4 (centre 101.5 and ATR(4)): bar 4 drops to 80 (true
    range 20, ATR 0.25 * 20 + 0.75 * 2 = 6.5, Up = 101.5 - 19.5 = 82), below its own TUp, but the test reads TUp(3),
    which is na: no sell. Bar 5 closes 80 < TUp(4) = 82: Sell, the line TDown(5) = min(101.5 + 3 * 5.375, 121) =
    117.625. Testing the current bands (trap 8's misreading) would sell on bar 4 already."""
    o, h, l, c = bars([FLAT, FLAT, (101.5, 99.5, 100.0), FLAT, (100.0, 80.0, 80.0), (81.0, 79.0, 80.0)])
    r = O.ppst(o, h, l, c, pd=4)
    assert (r["atr"][4], r["atr"][5], r["up"][4], r["tup"][4], r["tdown"][4]) == (6.5, 5.375, 82.0, 82.0, 121.0)
    assert r["trend"].tolist() == [1, 1, 1, 1, 1, -1]
    assert not r["buy"][0] and not r["sell"][0] and not r["change"][0]
    assert O.flip_events(r) == [(5, -1, 117.625)]
    assert O.flip_events(O.ppst(o, h, l, c, pd=4, trend_bands="current"))[0][:2] == (4, -1)


def test_trap8_crossed_bands_by_hand():
    """``f64("crossed")``, ``pd=64``, ``factor=1``. ATR: 2.0 to bar 69; bar 70 (true range 20): 20 / 64 + (63 / 64) * 2
    = 2.28125; then (1 / 64) * 2 + (63 / 64) * previous. Bar 72 confirms the pivot low 81: centre 94, Dn(72) = 94 +
    ATR(72) = 96.2725..., TDown(72) = Dn(72) (close(71) = 100 < 102.5); TUp(72) stays 98.5 (close(71) = 100 > 98.5).
    The bands cross: TUp(72) > TDown(72). Bar 73 closes 97, between them. The script tests up first and needs no
    trend condition: 97 > TDown(72), so the trend stays +1 and the line (TUp = 98.5) sits above the close. Kivanc's
    trend-conditioned rule sells there (+1 and 97 < TUp(72)); so would a down-test-first order."""
    o, h, l, c = f64("crossed")
    r = O.ppst(o, h, l, c, pd=64, factor=1)
    a70 = (1 / 64) * 20.0 + (1 - 1 / 64) * 2.0
    a71 = (1 / 64) * 2.0 + (1 - 1 / 64) * a70
    a72 = (1 / 64) * 2.0 + (1 - 1 / 64) * a71
    assert (r["atr"][69], r["atr"][70], r["atr"][71], r["atr"][72]) == (2.0, 2.28125, a71, a72)
    assert np.all(r["up"][63:70] == 98.5) and np.all(r["dn"][63:70] == 102.5)
    assert (r["pl"][72], r["centre"][72], r["tdown"][72], r["tup"][72]) == (81.0, 94.0, 94.0 + a72, 98.5)
    assert r["tup"][72] > r["tdown"][72] and 94.0 + a72 < 97.0 < 98.5
    assert np.all(r["trend"] == 1) and (r["tsl"][73], c[73]) == (98.5, 97.0)
    k = O.ppst(o, h, l, c, pd=64, factor=1, trend_rule="conditioned")
    assert O.flip_events(k) == [(73, -1, k["tdown"][73])]
    assert diff_keys(r, O.ppst(o, h, l, c, pd=64, factor=1, trend_bands="current")) == []


def test_trap8_current_bands_by_hand():
    """``f64("current")``: bar 72 confirms the pivot high 108 (bar 70, true range 9): centre (201 + 108) / 3 = 103,
    Up(72) = 103 - ATR(72) = 100.894... and TUp(72) = max(Up(72), 98.5) = Up(72). Bar 72 closes 99: above TUp(71) =
    98.5, so the script stays +1; the current-band misreading sells on that bar, its own pivot moving its own test."""
    o, h, l, c = f64("current")
    r = O.ppst(o, h, l, c, pd=64, factor=1)
    a70 = (1 / 64) * 9.0 + (1 - 1 / 64) * 2.0
    a71 = (1 / 64) * 2.0 + (1 - 1 / 64) * a70
    a72 = (1 / 64) * 2.0 + (1 - 1 / 64) * a71
    assert (a70, a71) == (2.109375, 2.107666015625) and r["atr"][72] == a72
    assert (r["centre"][72], r["up"][72], r["tup"][72], r["tup"][71]) == (103.0, 103.0 - a72, 103.0 - a72, 98.5)
    assert np.all(r["trend"] == 1)
    cur = O.ppst(o, h, l, c, pd=64, factor=1, trend_bands="current")
    assert O.flip_events(cur) == [(72, -1, cur["tdown"][72])]


@pytest.mark.parametrize("seed, p0, vol", [(16, 1500.0, 2.0), (17, 30000.0, 100.0), (18, 1.2, 0.002)])
def test_signals_change_and_alternation(seed, p0, vol):
    """l.42-53, 70 on walks: ``change`` is exactly ``buy | sell``, the sides alternate starting with a Sell (the trend
    starts at +1), the line is TUp on +1 bars and TDown on -1 bars, and the trend follows l.42 from the arrays."""
    o, h, l, c = walk(3000, seed, p0, vol)
    r = O.ppst(o, h, l, c)
    tr = r["trend"]
    assert set(np.unique(tr)) <= {-1, 1}
    assert np.array_equal(r["change"], r["buy"] | r["sell"]) and not (r["buy"] & r["sell"]).any()
    sides = [s for _, s, _ in O.flip_events(r)]
    assert len(sides) > 20 and sides[0] == -1 and all(a != b for a, b in zip(sides, sides[1:]))
    assert same(r["tsl"], np.where(tr == 1, r["tup"], r["tdown"]))
    for t in range(1, len(c)):
        want = 1 if c[t] > r["tdown"][t - 1] else (-1 if c[t] < r["tup"][t - 1] else int(tr[t - 1]))
        assert tr[t] == want, t


def test_trap11_factor():
    """``Factor`` is the integer 3 in the source: 3, 3.0, numpy's 3 and 3.0 give the same bits. A fractional factor
    (the input's 0.1 step) scales the bands: Up = centre - 2.5 * ATR, Dn = centre + 2.5 * ATR, exactly."""
    o, h, l, c = walk(600, 19)
    r = O.ppst(o, h, l, c)
    for f in (3.0, np.int64(3), np.float64(3.0)):
        assert diff_keys(r, O.ppst(o, h, l, c, factor=f)) == [], f
    g = O.ppst(o, h, l, c, factor=2.5)
    assert same(g["up"], g["centre"] - 2.5 * g["atr"]) and same(g["dn"], g["centre"] + 2.5 * g["atr"])
    assert same(g["centre"], r["centre"]) and same(g["atr"], r["atr"])


def test_a_nan_made_by_the_arithmetic_is_na():
    """Pine's float na is NaN, so a NaN the arithmetic makes is na too (``O.na``; found by the reconciliation,
    ``test_tradeiq3_ind_ppst.py``). Only an overflow makes one, at prices near the largest double (1.8e308).

    * Four bars, prd 1, pd 1: the pivot high 1.5e308 (bar 1) starts the centre on bar 2, where 3 ATR = 7.5e307 and
      TUp = Up = 7.5e307. On bar 3 the pivot low doubles the centre past the largest double (inf), and 3 ATR
      overflows too: Up(3) = inf - inf = NaN (l.33), so TUp(3) = max(Up(3), TUp(2)) is na (l.40), not 7.5e307.
    * The "step" formula: centre -1.5e308, then -1.5e308 + (1.5e308 + 1.5e308) / 3 = inf, then inf + (1e307 - inf)
      / 3 = NaN; the next pivot (9e307 on bar 8) finds the centre na and restarts the centre there (l.26-27)."""
    e = 1e307
    h, l, c = np.array([10.0, 15, 11, 16]) * e, np.array([9.0, 10, 9.5, 9.7]) * e, np.array([9.5, 12, 10.5, 12]) * e
    r = O.ppst(np.r_[c[:1], c[:-1]], h, l, c, prd=1, pd=1)
    assert (r["centre"][2], r["up"][2], r["tup"][2], r["centre"][3]) == (1.5e308, 7.5e307, 7.5e307, math.inf)
    assert c[2] > r["tup"][2] and math.isnan(r["up"][3]) and math.isnan(r["tup"][3]) and math.isnan(r["tsl"][3])
    assert r["dn"][3] == r["tdown"][3] == math.inf and r["trend"].tolist() == [1, 1, 1, 1]
    h = np.array([-12.0, -13, -10, 15, 5, 6, 7, 9, 4, 5]) * e
    l = np.array([-14.0, -15, -12, 3, 2, 1, 2, 3, 2, 3]) * e
    c = h / 2 + l / 2
    s = O.ppst(np.r_[c[:1], c[:-1]], h, l, c, prd=1, pd=2, centre_formula="step")["centre"]
    assert s[2] == -1.5e308 and s[4] == math.inf and math.isnan(s[6]) and s[8] == 9e307
    assert O.na(None) and O.na(nan) and not O.na(0.0) and O.nz(nan) == 0.0 and O.nz(nan, 1) == 1
    assert O.vmax(nan, 1.0) is None and O.vmin(1.0, nan) is None and not O.truthy(nan) and O.truthy(-1.0)


# ───────────────────────────── 6. the independent formulation, truncation, the readings ─────────────────────────────

def series_zoo():
    yield "walk", walk(600, 20)
    yield "grid 0.01", walk(600, 21, 30000.0, 100.0, grid=0.01)
    yield "grid 0.5", walk(600, 22, 1500.0, 2.0, grid=0.5)
    yield "flat + outside", flat_and_outside(600, 23)


def test_independent_formulation_defaults_and_inputs():
    """Port B against ``np_ppst``: every key bit for bit, for p 1-5, factors 1 / 2.5 / 3 / 10, ATR lengths 1 / 2 / 10 /
    50, on four kinds of series and on their first 0-20 bars."""
    for name, (o, h, l, c) in series_zoo():
        for p in range(1, 6):
            for f in (1, 2.5, 3, 10):
                for pd in (1, 2, 10, 50):
                    kw = dict(prd=p, factor=f, pd=pd)
                    assert diff_keys(O.ppst(o, h, l, c, **kw), np_ppst(o, h, l, c, **kw)) == [], (name, kw)
        for n in range(21):
            for kw in (dict(prd=1, pd=1), dict(prd=2, pd=2), dict()):
                got = O.ppst(o[:n], h[:n], l[:n], c[:n], **kw)
                assert diff_keys(got, np_ppst(o[:n], h[:n], l[:n], c[:n], **kw)) == [], (name, n, kw)


@pytest.mark.parametrize("reading, value", alternatives())
def test_independent_formulation_readings(reading, value):
    """Each alternative reading against ``np_ppst`` under the same reading, bit for bit, and on the hand scenarios."""
    cases = list(series_zoo()) + [("zigzag", zigzag("pivot")), ("f64 crossed", f64("crossed")),
                                  ("f64 current", f64("current"))]
    for name, (o, h, l, c) in cases:
        for kw in (dict(), dict(prd=1, pd=4), dict(prd=3, factor=1, pd=64)):
            kw = {**kw, reading: value}
            assert diff_keys(O.ppst(o, h, l, c, **kw), np_ppst(o, h, l, c, **kw)) == [], (name, kw)


def test_every_reading_changes_something():
    """Each alternative gives another output somewhere on the series of this file (what a sharp reconciliation needs);
    ``ratchet_nz`` only where a band is negative (trap 7)."""
    cases = [walk(1500, 24, grid=0.5), zigzag("pivot"), f64("crossed"), f64("current"), bars(S1)]
    rows = [(1.25, 0.75, 1.0)] * 9
    rows[2] = (1.375, 0.875, 1.0)
    cases.append(bars(rows))
    three = [(1995.0, 1990.0, 1992.5)] * 14
    three[2], three[6], three[10] = (1997.4, 1990.0, 1992.5), (1995.0, 1985.73, 1992.5), (2009.27, 1990.0, 1992.5)
    cases.append(bars(three))
    outside = [FLAT] * 12
    outside[2], outside[6] = (103.0, 99.0, 100.0), (106.0, 94.0, 100.0)
    cases.append(bars(outside))
    for reading, value in alternatives():
        moved = False
        for o, h, l, c in cases:
            for kw in (dict(pd=4), dict(pd=64, factor=1), dict(pd=2)):
                if diff_keys(O.ppst(o, h, l, c, **kw), O.ppst(o, h, l, c, **kw, **{reading: value})):
                    moved = True
        assert moved, (reading, value)


@pytest.mark.parametrize("reading, value", [(None, None)] + [rv for rv in alternatives() if rv[0] != "pivot_at"])
def test_truncation_invariance(reading, value):
    """Every value up to bar T is unchanged when the bars after T are removed (cuts around the first flips and
    pivots too). Every reading but ``pivot_at="pivot"`` (tested above as the look-ahead it is)."""
    kw = {} if reading is None else {reading: value}
    for o, h, l, c in (walk(500, 25, grid=0.5), flat_and_outside(500, 26)):
        full = O.ppst(o, h, l, c, **kw)
        fl = [t for t, _, _ in O.flip_events(full)][:3]
        pv = [t for _, _, t, _ in O.pivot_events(full)][:3]
        cuts = sorted({0, 1, 3, 4, 5, 9, 10, 37, 250, 499} | set(fl) | {t - 1 for t in fl} | set(pv))
        for T in cuts:
            part = O.ppst(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], **kw)
            for k in O.KEYS:
                assert same(part[k], full[k][:T + 1]), (kw, T, k)


def test_event_tables():
    """``pivot_events`` / ``flip_events`` on ``zigzag("pivot")``: the three pivots with their pivot and confirmation
    bars, the two flips with their side and line (the script's labels, l.54-55)."""
    o, h, l, c = zigzag("pivot")
    r = O.ppst(o, h, l, c, pd=4)
    assert O.pivot_events(r) == [("H", 2, 4, 101.5), ("L", 6, 8, 98.5), ("H", 24, 26, 108.0)]
    assert O.flip_events(r) == [(17, -1, 106.5), (26, 1, 96.578125)]
    q = O.ppst(o, h, l, c, pd=4, prd=1)
    rows = O.pivot_events(q, prd=1)
    assert rows and all(v == (h if kind == "H" else l)[piv] and conf == piv + 1 for kind, piv, conf, v in rows)
    o, h, l, c = bars(S1[:3])
    assert O.pivot_events(O.ppst(o, h, l, c)) == [] and O.flip_events(O.ppst(o, h, l, c)) == []


# ───────────────────────────── 7. the real bars (to 2026-11-13) ─────────────────────────────

REAL_SERIES = {"XAUUSDm": ("1H", "4H", "1D"), "BTCUSDm": ("1H", "4H", "1D"),
               **{s: ("4H",) for s in ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")}}     # PREREG 5.6, 6.11


def check(ok, what) -> None:
    """One check on the real bars, reported as pass or fail only (PREREG 3.4; 11, item 9): ``what`` names the series
    and the check, and holds no value, bar or count before 2021-01-01. (A bare ``assert`` on an expression with
    arrays in it would let pytest print them, from the data start, when it fails.)"""
    if not bool(ok):
        pytest.fail(f"real bars, failed: {what}", pytrace=False)


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """One market's bars from its data start to 2026-11-13 00:00 UTC (exclusive), through study 4's shim:
    ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars`` (gold and BTC 1H / 4H / 1D, the
    claim markets 4H), with the volumes ``Context3`` serves (``vols``: the tick volume, and for BTC the Binance volume
    of the klines ``load3`` set). Only the arrays the script reads are kept; one market's M1 bars are in memory at a
    time."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    from backtesting.research import tradeiq3_market as T3

    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache.clear()
            with pytest.MonkeyPatch.context() as mp:
                mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
                start = T3.DATA_START[symbol]
                months = store.available_months(symbol)
                if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                    pytest.skip(f"the tick store of {symbol} is not on this machine")
                try:
                    mk = T3.load3(symbol, end=REAL_END)
                except FileNotFoundError:
                    pytest.skip(f"the store or the Binance klines of {symbol} are not complete on this machine")
                ctx = T3.Context3(mk)
                out = {}
                for tf in REAL_SERIES[symbol]:
                    b = ctx.bars(tf)
                    vols = {"tick": np.asarray(ctx.volume(tf, source="tick"), np.float64).copy()}
                    if symbol == "BTCUSDm":                       # the default source: load3's klines
                        vols["binance"] = np.asarray(ctx.volume(tf), np.float64).copy()
                    out[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), o=b.o.copy(), h=b.h.copy(), l=b.l.copy(),
                                 c=b.c.copy(), complete=b.complete.copy(), vols=vols)
                last_m1, end_s = int(mk.t[-1]), int(mk.end_s)
                del ctx, mk
            cache[symbol] = NS(bars=out, last_m1=last_m1, end_s=end_s, cut_s=T3.s_of(REAL_END), s_of=T3.s_of)
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", list(REAL_SERIES))
def test_real_bars(symbol, real):
    got = real(symbol)
    check(got.end_s == got.cut_s and got.last_m1 + 60 <= got.end_s, (symbol, "nothing at or after 2026-11-13"))
    for tf, b in got.bars.items():
        check(int(b.tc[-1]) <= got.end_s and bool(b.complete.all()), (symbol, tf, "complete bars"))
        r = O.ppst(b.o, b.h, b.l, b.c)
        n = len(b.c)
        check(tuple(r) == O.KEYS and all(len(v) == n for v in r.values()), (symbol, tf, "the keys and lengths"))
        # where values exist (defaults): pivots from bar 4, the ATR from bar 9, the centre from the first pivot
        check(np.all(np.isnan(r["ph"][:4])) and np.all(np.isnan(r["pl"][:4])), (symbol, tf, "no pivot before bar 4"))
        first = int(np.flatnonzero(~np.isnan(r["ph"]) | ~np.isnan(r["pl"]))[0])
        check(np.all(np.isnan(r["centre"][:first])) and np.all(np.isfinite(r["centre"][first:])),
              (symbol, tf, "the centre from the first pivot"))
        check(same(r["atr"], I.atr(b.h, b.l, b.c, 10)), (symbol, tf, "study 1's ATR, bit for bit"))
        bands = max(9, first)
        for k in ("up", "dn", "tup", "tdown", "tsl"):
            check(np.all(np.isnan(r[k][:bands])) and np.all(np.isfinite(r[k][bands:])), (symbol, tf, k, "its values"))
        check(set(np.unique(r["trend"])) <= {-1, 1} and np.all(r["trend"][:bands + 1] == 1),
              (symbol, tf, "the trend starts at +1"))
        check(np.array_equal(r["change"], r["buy"] | r["sell"]), (symbol, tf, "change is buy or sell"))
        sides = [s for _, s, _ in O.flip_events(r)]
        check(sides and sides[0] == -1 and all(x != y for x, y in zip(sides, sides[1:])),
              (symbol, tf, "the flips alternate from a sell"))
        check(diff_keys(r, np_ppst(b.o, b.h, b.l, b.c)) == [], (symbol, tf, "the independent formulation"))
        for source, v in b.vols.items():                                       # the volume is not read
            check(diff_keys(O.ppst(b.o, b.h, b.l, b.c, v=v), r) == [], (symbol, tf, f"the {source} volume as v"))
        # the four tie readings nest (strict <= left, right <= both); pass or fail only
        counts = {}
        for ties in O.READINGS["ties"]:
            q = r if ties == "strict" else O.ppst(b.o, b.h, b.l, b.c, ties=ties)
            counts[ties] = (set(np.flatnonzero(~np.isnan(q["ph"]))), set(np.flatnonzero(~np.isnan(q["pl"]))))
        for i in (0, 1):
            check(counts["strict"][i] <= counts["left"][i] <= counts["both"][i]
                  and counts["strict"][i] <= counts["right"][i] <= counts["both"][i], (symbol, tf, "the ties nest"))
        years = (int(b.tc[-1]) - int(b.t[0])) / (365.25 * 86400)
        per_year = len(O.pivot_events(r)) / years
        check({"1H": 600, "4H": 150, "1D": 25}[tf] < per_year < {"1H": 3000, "4H": 800, "1D": 150}[tf],
              (symbol, tf, "the pivots a year lie within the broad bounds"))
        # a cut at one T (inside `dv`) changes nothing before it
        i = int(np.searchsorted(b.tc, got.s_of("2022-06-15 12:00"), side="right")) - 1
        part = O.ppst(b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1])
        check(all(same(part[k], r[k][:i + 1]) for k in O.KEYS), (symbol, tf, "a cut changes nothing before it"))
