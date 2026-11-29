"""
Port B (the oracle) of Zeiierman's Volume SuperTrend AI, ``tests/tradeiq3_oracle_vst.py`` (TradeIQ study 4; the
specification is ``backtest_results/tradeiq_supertrend/survey/spec_vstai.md``).

0. The contract: the signature and its defaults, ``KEYS`` and the dtypes, the refusals, the inputs left alone, the
   open never read, the volume required (but for ``centre="hl2"``), empty and short series.
1. Pine's built-ins equal study 1's verified helpers bit for bit (spec section 3): ``Wma`` is ``tradeiq_ind.wma``,
   ``Sma`` / ``Ema`` / ``Rma`` / ``Atr`` the matching helpers, for lengths 1, 2, 3, 10, 20 and 100; and the script's
   lines that are built-ins (the centre's two averages under every ``maSrc``, the ATR, price, sT) equal them on a walk.
2. One hand-computed test per trap of the spec's section 8 (19 rows), named after it.
   - Each builds its bars by hand and states the expected values with their arithmetic.
   - Wherever values are asserted exactly, the bars sit on a binary-exact grid (lengths 3 and 4, true ranges that the
     length divides, volumes whose products are integers), or the expected value is written out in the reference's
     order of operations.
   - Where a wrong reading is easy to write, the test shows that the reading's keyword gives another value.
3. The spec's other cases:
   - the first-value table (section 4), in general and at the defaults, and the event tables;
   - an independent formulation: the reference ``pine_supertrend`` band loop fed by study 1's helpers, and the vote
     with numpy's stable argsort, bit for bit from bar 18; VS-H (``centre="hl2"``) is ``pine_supertrend`` itself;
   - the spec's equivalent form of the vote (section 4, "What the AI amounts to");
   - the synthetic grid of section 9: len 1, 2, 10; k = 1, 3, n; n_ = 1, 3, 10; all five ``maSrc``; walks with flat
     stretches, coarse grids and zero-volume windows; series cut to 0-130 bars;
   - Pine's loop direction with n = 1 (reading 18);
   - the sharpness of every reading (section 9, "Is the test sharp?").
4. Truncation invariance: the outputs up to bar T are unchanged when the bars after T are removed or changed.
5. Real bars (skipped when the tick store is absent):
   - gold and BTC 1H / 4H / 1D, and the 4H bars of the claim markets EURUSDm, GBPUSDm, USDJPYm and USTECm (PREREG
     5.6, 6.11), from each market's data start to 2026-11-13 00:00 UTC (exclusive; nothing later is loaded), through
     study 4's shim: ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)``, with the
     volumes ``Context3`` serves: every market's tick volume, and BTC's Binance volume from the klines ``load3`` sets
     (PREREG 2.3);
   - the ten-bar windows without volume (PREREG 6.7's assertion): exactly the windows of the runs of ten or more bars
     without volume, none on ``dv``; the centre is na on them and the line survives them; every value the contract
     defines exists where it should;
   - the helpers, the independent formulation and the equivalent form agree bit for bit; a cut at one T (inside
     ``dv``) changes nothing before it;
   - the oracle's "What the readings change on our bars", as far as ``dv`` goes: the readings it calls unchanged
     change nothing at all, the warm-up readings nothing from the first ``dv`` bar on, and the others no event.
   Indicator values and event counts only (no rule, no trade, no profit or loss). Every real-bar check reports pass
   or fail only (``check``): never a value, a bar, a date or a count before 2021-01-01 (PREREG 3.4; 11, item 9).
   Section 5 loads the M1 bars of one market at a time.

Port A (``backtesting/research/tradeiq3_ind_vst.py``) was not imported, and of it only the module docstring was read
(to align the names, order and dtypes of ``KEYS``); the two are compared later.

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_vst_b.py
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
from numpy.lib.stride_tricks import sliding_window_view

from backtesting.data import store
from backtesting.research import tradeiq3_market as T3
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_vst as O  # noqa: E402

nan = math.nan
FLOATS = O.FLOAT_KEYS
ALTERNATIVES = [(k, v) for k, vals in O.READINGS.items() for v in vals[1:]]


# ───────────────────────────── helpers ─────────────────────────────

def walk(n, seed, p0=1500.0, vol=2.0, grid=None, vmax=1000, flat_share=0.2):
    """A random walk with trending and flat stretches of 50 bars and a few gaps (gold-like for p0 = 1500, BTC-like for
    p0 = 30000 and vol = 100), with random integer volumes 1 .. vmax. ``grid`` rounds every price to it, which makes
    equal line values (distance ties) frequent."""
    rng = np.random.default_rng(seed)
    k = n // 50 + 1
    drift = np.repeat(rng.choice([-0.6, 0.0, 0.6], size=k), 50)[:n] * vol
    flat = np.repeat(rng.random(k) < flat_share, 50)[:n]
    step = rng.normal(0.0, vol, n) + drift
    step[flat] *= 0.05
    gap = rng.random(n) < 0.02
    step[gap] += rng.normal(0.0, 10.0 * vol, int(gap.sum()))
    c = p0 + np.cumsum(step)
    o = np.r_[p0, c[:-1]]
    wick = np.where(flat, 0.05, 1.0)
    h = np.maximum(o, c) + rng.uniform(0.0, vol, n) * wick
    l = np.minimum(o, c) - rng.uniform(0.0, vol, n) * wick
    if grid:
        o, h, l, c = (np.round(x / grid) * grid for x in (o, h, l, c))
        h = np.maximum(np.maximum(o, h), c)
        l = np.minimum(np.minimum(o, l), c)
    v = rng.integers(1, vmax + 1, n).astype(np.float64)
    return o, h, l, c, v


def whipsaw(n=520, seed=7, a=280, b=310, up=295, jump=60.0):
    """A walk whose bars a .. b have no volume (the centre is na on bars a + 9 .. b) and are flat, but for a close far
    above the frozen upper band on bar ``up`` and far below the frozen lower band on bar ``up + 1``. The upper band
    then takes its na raw value, the line follows it, and st has na values inside the series."""
    o, h, l, c, v = walk(n, seed)
    v[a:b + 1] = 0.0
    c[a:b + 1] = c[a - 1]
    c[up] = c[a - 1] + jump
    c[up + 1] = c[a - 1] - jump
    o = np.r_[c[0], c[:-1]]
    return o, np.maximum(o, c) + 0.5, np.minimum(o, c) - 0.5, c, v


def same(a, b) -> bool:
    """Equal dtypes and shapes, and equal bit for bit (NaN equal to NaN)."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype != b.dtype or a.shape != b.shape:
        return False
    if a.dtype.kind == "f":
        return bool(np.array_equal(a.view(np.int64), b.view(np.int64)) or np.array_equal(a, b, equal_nan=True))
    return bool(np.array_equal(a, b))


def same_all(r, q, keys=None) -> bool:
    return all(same(r[k], q[k]) for k in (keys or O.KEYS))


def diff_keys(r, q):
    return [k for k in O.KEYS if not same(r[k], q[k])]


def valid_from(a) -> int:
    """The first bar from which ``a`` is never NaN again."""
    bad = np.flatnonzero(np.isnan(np.asarray(a, np.float64)))
    return int(bad[-1]) + 1 if bad.size else 0


def ref_bands(centre, atr, c, factor=3.0):
    """TradingView's reference ``pine_supertrend`` (its band and direction logic), written again from the reference
    manual, fed by a centre and an ATR series: the independent formulation of l.64-83 (and VS-H with hl2)."""
    n = len(c)
    lo, hi, st = np.full(n, nan), np.full(n, nan), np.full(n, nan)
    d = np.zeros(n, np.int8)
    for t in range(n):
        upper = centre[t] + factor * atr[t]
        lower = centre[t] - factor * atr[t]
        p_lo = 0.0 if t == 0 or math.isnan(lo[t - 1]) else lo[t - 1]
        p_hi = 0.0 if t == 0 or math.isnan(hi[t - 1]) else hi[t - 1]
        c1 = c[t - 1] if t else nan
        lo[t] = lower if (lower > p_lo or c1 < p_lo) else p_lo
        hi[t] = upper if (upper < p_hi or c1 > p_hi) else p_hi
        if t == 0 or math.isnan(atr[t - 1]):
            d[t] = 1
        elif st[t - 1] == p_hi:
            d[t] = -1 if c[t] > hi[t] else 1
        else:
            d[t] = 1 if c[t] < lo[t] else -1
        st[t] = lo[t] if d[t] == -1 else hi[t]
    return lo, hi, st, d


def np_vote(st, lab, n=10, k=3):
    """The vote with numpy, on every bar t >= n - 1 whose window st(t - n + 1 .. t) has no na: distances |st(t) -
    st(t - i)| for i = 0 .. n - 1, numpy's STABLE argsort (equal distances keep the smaller lag first), the first k
    weights 1 / (d + 1e-6), ws and tw accumulated in sorted order. Returns (knn, order, ok, sorted distances)."""
    N = len(st)
    knn = np.full(N, nan)
    order = np.full((N, n), -1, np.int64)
    dist = np.full((N, n), nan)
    ok = np.zeros(N, bool)
    if N < n:
        return knn, order, ok, dist
    win = sliding_window_view(st, n)[:, ::-1]                   # row t - n + 1: lags 0 .. n - 1 of bar t
    labw = sliding_window_view(lab.astype(np.float64), n)[:, ::-1]
    good = ~np.isnan(win).any(axis=1)
    d = np.abs(win[:, :1] - win)
    srt = np.argsort(d, axis=1, kind="stable")
    ds = np.take_along_axis(d, srt, axis=1)
    ys = np.take_along_axis(labw, srt, axis=1)
    ws = np.zeros(win.shape[0])
    tw = np.zeros(win.shape[0])
    for j in range(k):
        w = 1 / (ds[:, j] + 1e-6)
        ws = ws + w * ys[:, j]
        tw = tw + w
    knn[n - 1:] = np.where(good, ws / tw, nan)
    order[n - 1:] = srt
    dist[n - 1:] = ds
    ok[n - 1:] = good
    return knn, order, ok, dist


def labels_np(c, st, lp=20, ls=100):
    """lab = WMA_lp(close) > WMA_ls(st), with study 1's ``wma`` (st's leading 0.0 and na cut away: its WMA starts on
    the first window of bars 9 ..)."""
    p = I.wma(c, lp)
    s = np.full(len(c), nan)
    f = valid_from(st)
    if len(c) - f >= ls:
        s[f:] = I.wma(st[f:], ls)
    with np.errstate(invalid="ignore"):
        return p, s, (p > s).astype(np.int8)


def check_invariants(r, n=10, k=3):
    """The relations the contract states between the keys (script sign of dir, exact vote rules)."""
    d = r["dir"]
    assert set(np.unique(d).tolist()) <= {-1, 1}
    assert same(r["st"], np.where(d == -1, r["lo"], r["hi"]))
    kn = r["knn"]
    assert np.all(np.isnan(kn) | ((kn >= 0) & (kn <= 1)))
    assert same(r["state"], np.where(kn == 1, 1, np.where(kn == 0, -1, 0)).astype(np.int8))
    with np.errstate(invalid="ignore"):
        assert same(r["lab"], (r["price"] > r["st_wma"]).astype(np.int8))
    d1 = np.r_[0, d[:-1]]
    assert same(r["tri_up"], (d == -1) & (d1 == 1) & (kn == 1))
    assert same(r["tri_dn"], (d == 1) & (d1 == -1) & (kn == 0))
    s1 = np.r_[2, r["state"][:-1]]                                  # 2: no colour before bar 0
    assert same(r["start_up"], (r["state"] == 1) & (s1 != 1) & (s1 != 2))
    assert same(r["start_dn"], (r["state"] == -1) & (s1 != -1) & (s1 != 2))
    valid = ~np.isnan(r["st"])
    assert np.all(r["nb1"][valid] == 0)
    for pos, key in enumerate(("nb1", "nb2", "nb3")):
        if pos < n:
            assert np.all((r[key] >= 0) & (r[key] < n))
        else:
            assert np.all(r[key] == -1)
    if n >= 3:
        assert np.all((r["nb1"] != r["nb2"]) & (r["nb2"] != r["nb3"]) & (r["nb1"] != r["nb3"]))
    if k == n:
        assert not r["tie"].any()
    assert not np.any(r["tie"] & np.isnan(r["st"]))                 # an na line has only na distances


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_contract_keys_dtypes_and_signature():
    sig = inspect.signature(O.vst)
    params = list(sig.parameters.values())
    assert [p.name for p in params[:5]] == ["o", "h", "l", "c", "v"] and params[4].default is None
    kw = params[5:]
    assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in kw)
    assert [p.name for p in kw] == list(O.DEFAULTS) + list(O.READINGS)
    assert {p.name: p.default for p in kw} == {**O.DEFAULTS, **{k: vals[0] for k, vals in O.READINGS.items()}}
    assert O.DEFAULTS == {"k": 3, "n_": 10, "knn_price_len": 20, "knn_st_len": 100, "aisignals": True, "length": 10,
                          "factor": 3.0, "ma_src": "WMA", "up_col": "lime", "dn_col": "red", "ne_col": "blue"}
    assert O.KEYS == ("wcv", "wv", "vw", "atr", "lo", "hi", "dir", "st", "price", "st_wma", "lab", "knn",
                      "nb1", "nb2", "nb3", "tie", "state", "start_up", "start_dn", "tri_up", "tri_dn")
    assert set(O.FLOAT_KEYS) | set(O.INT8_KEYS) | set(O.BOOL_KEYS) == set(O.KEYS)
    assert len(O.FLOAT_KEYS) + len(O.INT8_KEYS) + len(O.BOOL_KEYS) == len(O.KEYS)
    o, h, l, c, v = walk(300, 1)
    r = O.vst(o, h, l, c, v)
    assert tuple(r) == O.KEYS
    for key in O.KEYS:
        want = np.float64 if key in O.FLOAT_KEYS else (np.int8 if key in O.INT8_KEYS else np.bool_)
        assert r[key].dtype == want and r[key].shape == (300,), key
    assert O.MA_SOURCES == ("SMA", "EMA", "WMA", "RMA", "VWMA")


def test_refusals():
    o, h, l, c, v = walk(60, 2)
    bad_inputs = [dict(k=0), dict(k=101), dict(k=2.5), dict(k=True), dict(n_=0), dict(n_=101),
                  dict(knn_price_len=1), dict(knn_price_len=501), dict(knn_st_len=1), dict(knn_st_len=501),
                  dict(length=0), dict(length=1.5), dict(factor=nan), dict(factor=math.inf), dict(factor=True),
                  dict(factor="3"), dict(ma_src="HMA"), dict(ma_src="wma"), dict(aisignals=1), dict(up_col=None),
                  dict(ne_col=None), dict(centre="single", ma_src="SMA"), dict(k="3"), dict(n_="10"),
                  dict(knn_price_len="20"), dict(knn_st_len="100"), dict(length="10"), dict(length=None),
                  dict(factor=None)]
    for kw in bad_inputs:
        with pytest.raises(ValueError):
            O.vst(o, h, l, c, v, **kw)
    for name, vals in O.READINGS.items():
        wrong = "nope" if not isinstance(vals[0], (bool, int)) else (2 if isinstance(vals[0], bool) else 0)
        with pytest.raises(ValueError):
            O.vst(o, h, l, c, v, **{name: wrong})
    with pytest.raises(ValueError):
        O.vst(o, h, l, c, v, self_vote=1)                          # a bool reading takes a bool
    with pytest.raises(ValueError):
        O.vst(o, h, l, c, v, dir_up=True)                          # an int reading does not take a bool
    with pytest.raises(ValueError):
        O.vst(o, h, l, c)                                          # the centre reads the volume
    for arrs in ((o, h, l, c[:-1], v), (o, h, l, c, v[:-1]), (o[:-1], h, l, c, v), (o, h, l, c, v.reshape(6, 10))):
        with pytest.raises(ValueError):
            O.vst(*arrs)
    for i, x in enumerate((o, h, l, c, v)):
        for badval in (nan, math.inf):
            arrs = [o, h, l, c, v]
            arrs[i] = x.copy()
            arrs[i][5] = badval
            with pytest.raises(ValueError):
                O.vst(*arrs)
    # integral floats and numpy integers are accepted where the script takes an int
    assert same_all(O.vst(o, h, l, c, v, k=3.0, length=np.int64(10)), O.vst(o, h, l, c, v))


def test_inputs_left_alone_and_types():
    o, h, l, c, v = walk(200, 3)
    keep = [x.copy() for x in (o, h, l, c, v)]
    r = O.vst(o, h, l, c, v)
    assert all(np.array_equal(a, b) for a, b in zip((o, h, l, c, v), keep))
    assert same_all(O.vst(*(x.tolist() for x in (o, h, l, c, v))), r)
    assert same_all(O.vst(o, h, l, c, v.astype(np.int64)), r)


def test_open_is_not_read():
    """l.154 (the cloud) is the only reader of ``open``, and it is display only."""
    o, h, l, c, v = walk(400, 4)
    r = O.vst(o, h, l, c, v)
    assert same_all(O.vst(o * 0.5 + 7.0, h, l, c, v), r)
    assert same_all(O.vst(np.zeros_like(o), h, l, c, v), r)


def test_empty_and_short_series():
    r = O.vst([], [], [], [], [])
    for key in O.KEYS:
        assert r[key].size == 0
    o, h, l, c, v = walk(130, 5)
    full = O.vst(o, h, l, c, v)
    for m in (1, 2, 5, 9, 10, 11, 18, 19, 107, 108, 109):
        part = O.vst(o[:m], h[:m], l[:m], c[:m], v[:m])
        assert all(same(part[k], full[k][:m]) for k in O.KEYS), m


def test_hl2_reads_no_volume():
    """``centre="hl2"`` (VS-H) reads no volume: without ``v`` the keys wcv and wv are NaN and every other key is the
    same as with it; vw is (high + low) / 2 on every bar."""
    o, h, l, c, v = walk(400, 6)
    with_v = O.vst(o, h, l, c, v, centre="hl2")
    without = O.vst(o, h, l, c, None, centre="hl2")
    assert same_all(with_v, without, [k for k in O.KEYS if k not in ("wcv", "wv")])
    assert np.all(np.isnan(without["wcv"])) and np.all(np.isnan(without["wv"]))
    assert same(with_v["wcv"], O.vst(o, h, l, c, v)["wcv"])
    assert same(with_v["vw"], (h + l) / 2)


# ───────────────────────────── 1. the built-ins against study 1's helpers ─────────────────────────────

@pytest.mark.parametrize("length", [1, 2, 3, 10, 20, 100])
def test_call_sites_equal_study1_helpers(length):
    o, h, l, c, v = walk(700, 10 + length)
    x = c * v
    wma, sma, ema, emas, rma, atr, vwma = (O.Wma(length), O.Sma(length), O.Ema(length), O.Ema(length, "sma"),
                                           O.Rma(length), O.Atr(length), O.Vwma(length))
    got = {name: np.array([site(xx) for xx in x]) for name, site in (("wma", wma), ("sma", sma), ("ema", ema),
                                                                       ("emas", emas), ("rma", rma))}
    assert same(got["wma"], I.wma(x, length))
    assert same(got["sma"], I.sma(x, length))
    assert same(got["ema"], I.ema(x, length))
    assert same(got["emas"], I.ema(x, length, seed="sma"))
    assert same(got["rma"], I.rma(x, length))
    assert same(np.array([atr(*b) for b in zip(h, l, c)]), I.atr(h, l, c, length))
    assert same(np.array([vwma(a, b) for a, b in zip(c, v)]), I.sma(c * v, length) / I.sma(v, length))


def test_an_overflows_na_is_carried_on_as_study1_does():
    """The reconciliation's one mismatch (``tests/test_tradeiq3_ind_vst.py``). With length 1 (alpha = 1) the update
    alpha * x + (1 - alpha) * sum[1] of an average that has overflowed to inf is 1 * x + 0 * inf = na. Study 1's
    helpers carry that na on; the reference's ``na(sum[1])`` branch would restart the average. The call sites now
    carry it on, bit for bit with study 1, and so does the ATR (an RMA of true ranges that overflow), and the script
    with the RMA or EMA centre of close x volume beyond 1.8e308."""
    rng = np.random.default_rng(29)
    for length in (1, 2, 10):
        x = np.r_[rng.random(30), np.inf, rng.random(30), np.inf, 0.0, rng.random(10)] * 1e300
        for site, want in ((O.Ema(length), I.ema(x, length)), (O.Ema(length, "sma"), I.ema(x, length, seed="sma")),
                           (O.Rma(length), I.rma(x, length))):
            with np.errstate(invalid="ignore", over="ignore"):
                assert same(np.array([site(xx) for xx in x.tolist()]), want), length
    e = O.Ema(1)
    got = [e(xx) for xx in (1.0, math.inf, 2.0, 3.0)]
    assert got[:2] == [1.0, math.inf] and math.isnan(got[2]) and math.isnan(got[3])   # na for good, no restart
    h = np.array([1.0, 1.7e308, 2.0, 3.0, 4.0])
    l = np.array([0.0, -1.7e308, 1.0, 2.0, 3.0])
    c = np.array([0.5, 0.0, 1.5, 2.5, 3.5])
    atr = O.Atr(1)
    got = np.array([atr(*b) for b in zip(h.tolist(), l.tolist(), c.tolist())])
    assert got[1] == math.inf and np.isnan(got[2:]).all()
    with np.errstate(invalid="ignore", over="ignore"):
        assert same(got, I.atr(h, l, c, 1))
    t = np.arange(200.0)
    c = 1e150 * (1.0 + 0.01 * np.sin(t / 7.0))
    o = np.r_[c[0], c[:-1]]
    v = 1e300 * (1.0 + (t % 3))
    for src, helper in (("RMA", I.rma), ("EMA", I.ema)):
        with np.errstate(invalid="ignore", over="ignore"):
            r = O.vst(o, c * 1.001, c * 0.999, c, v, ma_src=src, length=1)
            assert same(r["wcv"], helper(c * v, 1)), src
            assert r["wcv"][0] == math.inf and np.isnan(r["wcv"][1:]).all(), src     # inf, then 0 x inf for good


def test_script_lines_equal_study1_helpers():
    o, h, l, c, v = walk(900, 11)
    cv = c * v
    r = O.vst(o, h, l, c, v)
    assert same(r["atr"], I.atr(h, l, c, 10))
    assert same(r["price"], I.wma(c, 20))
    assert same(r["wcv"], I.wma(cv, 10)) and same(r["wv"], I.wma(v, 10))
    assert same(r["vw"], r["wcv"] / r["wv"])
    f = valid_from(r["st"])
    assert f == 9 and same(r["st_wma"][f + 99:], I.wma(r["st"][f:], 100)[99:])
    expect = {"SMA": (I.sma(cv, 10), I.sma(v, 10)), "EMA": (I.ema(cv, 10), I.ema(v, 10)),
              "RMA": (I.rma(cv, 10), I.rma(v, 10)),
              "VWMA": (I.sma(cv * v, 10) / I.sma(v, 10), I.sma(v * v, 10) / I.sma(v, 10))}
    for src, (num, den) in expect.items():
        q = O.vst(o, h, l, c, v, ma_src=src)
        assert same(q["wcv"], num) and same(q["wv"], den) and same(q["vw"], num / den), src
        assert same(q["atr"], r["atr"]) and same(q["price"], r["price"]), src
    q = O.vst(o, h, l, c, v, ma_src="EMA", ema_seed="sma")
    assert same(q["wcv"], I.ema(cv, 10, seed="sma")) and same(q["wv"], I.ema(v, 10, seed="sma"))


# ───────────────────────────── 2. the traps (spec section 8) ─────────────────────────────

def flat_jump():
    """13 bars for len = 3: flat at 100 (high 101.5, low 98.5, every true range 3) for bars 0-5, a jump to 120 on bar
    6, flat at 120 after it; volume 1. vw = 100 and A = 3 exactly on bars 2-5 (3 / 3 = 1, added three times), so the
    raw bands are 100 -+ 9 = 91 / 109 there."""
    c = np.array([100.0] * 6 + [120.0] * 7)
    o = np.r_[c[0], c[:-1]]
    return o, np.maximum(o, c) + 1.5, np.minimum(o, c) - 1.5, c, np.ones(13)


def test_trap01_minus_one_is_up():
    """Trap 1: -1 is up (the line is the lower band, under the price), ``ta.supertrend``'s sign. On ``flat_jump`` the
    close jumps from 100 to 120 on bar 6, above the upper band 109: dir turns from +1 to -1 and the line drops to the
    lower band 91, under the close. ``dir_up=1`` negates the output and changes nothing else."""
    o, h, l, c, v = flat_jump()
    r = O.vst(o, h, l, c, v, length=3)
    assert r["dir"].tolist() == [1, 1, 1, 1, 1, 1, -1, -1, -1, -1, -1, -1, -1]
    assert r["hi"][5] == 109.0 and r["lo"][6] == 91.0 and r["st"][6] == 91.0 < c[6]
    assert O.flips(r) == [(6, -1, 91.0)]
    q = O.vst(o, h, l, c, v, length=3, dir_up=1)
    assert same(q["dir"], (-r["dir"]).astype(np.int8)) and diff_keys(q, r) == ["dir"]
    assert O.flips(q) == [(6, 1, 91.0)]


def test_trap02_centre_is_the_ratio_of_finished_wmas():
    """Trap 2: vw = WMA_10(close x volume) / WMA_10(volume), each WMA finished (sum / norm) before the division.

    12 hand bars: closes 100 .. 111, volumes 3 1 4 1 5 9 2 6 5 3 5 8, len = 10. On bar t the weights are 100, 90,
    .., 10 for bars t, t - 1, .., t - 9 (norm = 5500), added newest first. The products are integers, so both sums
    are exact and only the two divisions by 5500 and the ratio round. On bar 10 the sums are 265600 and 2480: the
    exact centre is 3320 / 31 = 107.0967741935483870..., whose nearest double is 107.09677419354838; the
    script's three roundings land one ulp above it, on 107.0967741935484, and the single-sum reading (sum(w cv) /
    sum(w v), one rounding) lands on the nearest double."""
    c = np.arange(100.0, 112.0)
    v = np.array([3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8], np.float64)
    o, h, l = c.copy(), c + 0.5, c - 0.5
    r = O.vst(o, h, l, c, v)
    single = O.vst(o, h, l, c, v, centre="single")
    w = [float((10 - i) * 10) for i in range(10)]
    for t in (9, 10, 11):
        num = den = norm = 0.0
        for i in range(10):
            norm = norm + w[i]
            num = num + (c[t - i] * v[t - i]) * w[i]
            den = den + v[t - i] * w[i]
        assert r["wcv"][t] == num / norm and r["wv"][t] == den / norm and r["vw"][t] == (num / norm) / (den / norm)
        assert single["vw"][t] == num / den
        exact = Fraction(sum(int(c[t - i]) * int(v[t - i]) * int(w[i]) for i in range(10)),
                         sum(int(v[t - i]) * int(w[i]) for i in range(10)))
        assert abs(Fraction(r["vw"][t]) - exact) <= Fraction(math.ulp(r["vw"][t]))
        assert Fraction(single["vw"][t]) - exact == Fraction(float(exact)) - exact     # correctly rounded
    assert sum((110 - i) * int(v[10 - i]) * (10 - i) * 10 for i in range(10)) == 265600
    assert sum(int(v[10 - i]) * (10 - i) * 10 for i in range(10)) == 2480
    assert Fraction(265600, 2480) == Fraction(3320, 31)
    assert r["vw"][10] == 107.0967741935484 and single["vw"][10] == 107.09677419354838
    assert r["vw"][10] - single["vw"][10] == math.ulp(107.0)
    assert np.all(np.isnan(r["vw"][:9]))
    # the close, not hl2 (here hl2 = close, so hl2 is the plain close: another centre)
    hl2 = O.vst(o, h, l, c, v, centre="hl2")
    assert same(hl2["vw"], c) and not np.any(hl2["vw"][9:] == r["vw"][9:])


def test_trap03_warmup_bands_len3():
    """Trap 3: the exported warm-up of the bands (len = 3, ``flat_jump``). The raw bands are na on bars 0-1. lo:
    the fallback of the na previous band is 0.0 and neither test holds (na > 0 and a previous close below 0 are both
    false), so lo = 0.0 on bars 0-1. hi: bar 0 is 0.0 the same way, but on bar 1 the previous close, close(0) = 100,
    is above 0.0, so hi takes the na raw band. st = hi while dir = +1: 0.0, na, then 109 from bar 2. dir = +1 on bars
    0-2 (A(t-1) na), the first test is on bar 3. ``nz_fallback="raw"`` (also what a port that starts the bands at na
    gives) leaves lo, hi and st na on bars 0-1 and the same after."""
    o, h, l, c, v = flat_jump()
    r = O.vst(o, h, l, c, v, length=3)
    assert r["lo"][:3].tolist() == [0.0, 0.0, 91.0]
    assert r["hi"][0] == 0.0 and math.isnan(r["hi"][1]) and r["hi"][2] == 109.0
    assert r["st"][0] == 0.0 and math.isnan(r["st"][1]) and r["st"][2] == 109.0
    assert r["vw"][2] == 100.0 and r["atr"][2] == 3.0 and np.all(np.isnan(r["atr"][:2]))
    assert r["dir"][:3].tolist() == [1, 1, 1]
    raw = O.vst(o, h, l, c, v, length=3, nz_fallback="raw")
    for key in ("lo", "hi", "st"):
        assert np.all(np.isnan(raw[key][:2])) and same(raw[key][2:], r[key][2:]), key
    assert diff_keys(raw, r) == ["lo", "hi", "st"]


def test_trap04_nz_falls_back_to_zero():
    """Trap 4: the fallback is 0.0, not this bar's raw band. On a walk the zero fallback exports lo = 0.0 on bars 0-8,
    hi and st = 0.0 / na; the raw fallback exports na there and nothing else changes at the defaults. After a window
    of zero volume (``whipsaw``) a band whose previous value is na restarts from its raw value on the first bar with
    a centre, under either fallback."""
    o, h, l, c, v = walk(600, 12)
    r = O.vst(o, h, l, c, v)
    raw = O.vst(o, h, l, c, v, nz_fallback="raw")
    assert np.all(r["lo"][:9] == 0.0) and r["hi"][0] == 0.0 and np.all(np.isnan(r["hi"][1:9]))
    assert diff_keys(raw, r) == ["lo", "hi", "st"]
    for key in ("lo", "hi", "st"):
        assert np.all(np.isnan(raw[key][:9])) and same(raw[key][9:], r[key][9:])
    o, h, l, c, v = whipsaw()
    r = O.vst(o, h, l, c, v)
    raw = O.vst(o, h, l, c, v, nz_fallback="raw")
    first = 311                                                     # bar 311 has volume again
    assert math.isnan(r["vw"][310]) and not math.isnan(r["vw"][first])
    assert math.isnan(r["hi"][310])
    up_raw = r["vw"][first] + 3.0 * r["atr"][first]
    assert r["hi"][first] == up_raw and raw["hi"][first] == up_raw


def trap5_bars():
    """Six bars for len = 4, factor = 0.5. Bars 0-3: close 100, high 104, low 96 (every true range 8), volume 1000,
    so A(3) = 8, vw(3) = 100, hi(3) = 104, lo(3) = 96, st(3) = 104 (dir +1). Bar 4: open 100, high = close = 103.75,
    low 100, volume 1: TR = 3.75, A(4) = 0.25 * 3.75 + 0.75 * 8 = 6.9375; vw(4) = (16 * 103.75 + 12e5 + 8e5 + 4e5) /
    40 / ((16 + 12000 + 8000 + 4000) / 40) = 60041.5 / 600.4 = 100.0024983...; hi_raw(4) = vw + 3.46875 =
    103.4712483... < 104, so hi(4) moves down to it. The close 103.75 lies between hi(4) and hi(3)."""
    o = np.array([100, 100, 100, 100, 100, 103.75])
    h = np.array([104, 104, 104, 104, 103.75, 103.75])
    l = np.array([96, 96, 96, 96, 100, 103.75])
    c = np.array([100, 100, 100, 100, 103.75, 103.75])
    v = np.array([1000, 1000, 1000, 1000, 1, 1.0])
    return o, h, l, c, v


def test_trap05_direction_tests_this_bars_band():
    """Trap 5: the direction tests close(t) against THIS bar's final bands, from the bar after the first ATR value.
    On ``trap5_bars`` the script flips up on bar 4 (103.75 > hi(4) = 103.4712...); a port testing the previous band
    (104, Kivanc-style) does not flip there, and one testing this bar's ATR for na instead of the previous bar's
    flips already on bar 3 (= len - 1: st(2) is na, so the else branch runs, and 100 is not below lo(3) = 96)."""
    o, h, l, c, v = trap5_bars()
    r = O.vst(o, h, l, c, v, length=4, factor=0.5)
    assert r["wcv"][3] == 100000.0 and r["wv"][3] == 1000.0 and r["vw"][3] == 100.0 and r["atr"][3] == 8.0
    assert (r["lo"][3], r["hi"][3], r["st"][3]) == (96.0, 104.0, 104.0)
    assert r["wcv"][4] == 60041.5 and r["wv"][4] == 24016.0 / 40.0 and r["atr"][4] == 6.9375
    assert r["vw"][4] == 60041.5 / (24016.0 / 40.0)
    hi4 = r["vw"][4] + 0.5 * 6.9375
    assert r["hi"][4] == hi4 and hi4 < c[4] < r["hi"][3]
    assert r["dir"].tolist() == [1, 1, 1, 1, -1, -1] and r["st"][4] == r["lo"][4]
    prev = O.vst(o, h, l, c, v, length=4, factor=0.5, flip_band="prev")
    assert prev["dir"].tolist() == [1, 1, 1, 1, 1, -1] and prev["st"][4] == r["hi"][4]
    now = O.vst(o, h, l, c, v, length=4, factor=0.5, dir_atr="current")
    assert now["dir"].tolist() == [1, 1, 1, -1, -1, -1] and now["st"][3] == 96.0


def test_trap06_st_wma_over_zero_then_na():
    """Trap 6: S = WMA_100(st) with the reference arithmetic. st is 0.0 on bar 0 and na on bars 1-8, so S is na
    while its window holds an na: its first value is on bar 108. Under ``wma_na="skip"`` S(107) is the WMA of the 100
    numbers st(0) = 0.0, st(9 .. 107) (the 0.0 with weight 100 of 505000), and everything is the same again from bar
    117 (the vote's window has left bar 107). An na st inside the series (``whipsaw``: st is na on bars 296, 297,
    299, .., 309) blanks S for the next 100 bars under the reference, so every label there is 0; ``skip`` blanks
    nothing."""
    o, h, l, c, v = walk(400, 13)
    r = O.vst(o, h, l, c, v)
    assert valid_from(r["st_wma"]) == 108 and np.all(np.isnan(r["st_wma"][:108]))
    skip = O.vst(o, h, l, c, v, wma_na="skip")
    assert valid_from(skip["st_wma"]) == 107
    assert skip["st_wma"][107] == I.wma(np.r_[r["st"][0], r["st"][9:108]], 100)[-1]
    assert skip["st_wma"][107] < I.wma(r["st"][9:108], 99)[-1]                   # biased low by the 0.0
    assert same_all(skip, r, [k for k in O.KEYS if k not in ("st_wma", "lab", "knn", "state", "start_up", "start_dn",
                                                                 "tri_up", "tri_dn", "nb1", "nb2", "nb3")])
    assert all(same(skip[k][117:], r[k][117:]) for k in O.KEYS)
    assert same(skip["st_wma"][108:], r["st_wma"][108:])
    o, h, l, c, v = whipsaw()
    r = O.vst(o, h, l, c, v)
    na_st = np.flatnonzero(np.isnan(r["st"][9:])) + 9
    assert na_st.tolist() == [296, 297, 299, 301, 303, 305, 307, 309]
    window_has_na = np.array([np.isnan(r["st"][max(0, t - 99):t + 1]).any() or t < 99 for t in range(len(c))])
    assert same(np.isnan(r["st_wma"]), window_has_na)
    assert np.flatnonzero(np.isnan(r["st_wma"][108:]))[[0, -1]].tolist() == [296 - 108, 408 - 108]
    assert np.all(r["lab"][296:409] == 0)
    skip = O.vst(o, h, l, c, v, wma_na="skip")
    assert valid_from(skip["st_wma"]) == 107
    # "fill" (PineTS's rule): na exactly on the na bars of st (from 107), the window's na replaced by the last value
    # before it; the same as "skip" until the first inner na and from the bar whose window has left the last one
    fill = O.vst(o, h, l, c, v, wma_na="fill")
    assert (np.flatnonzero(np.isnan(fill["st_wma"][107:])) + 107).tolist() == na_st.tolist()
    assert same(fill["st_wma"][107:296], skip["st_wma"][107:296]) and same(fill["st_wma"][409:], r["st_wma"][409:])
    assert not same(fill["st_wma"][310:409], skip["st_wma"][310:409])
    st = r["st"]
    filled = st.copy()
    for t in range(1, len(st)):
        if np.isnan(filled[t]):
            filled[t] = filled[t - 1]
    t = 350                                                         # a window that holds the filled na bars
    want = I.wma(filled[t - 99:t + 1], 100)[-1]
    assert fill["st_wma"][t] == want and not np.isnan(want)
    o2, h2, l2, c2, v2 = walk(400, 13)
    r2, s2, f2 = (O.vst(o2, h2, l2, c2, v2, wma_na=m) for m in ("propagate", "skip", "fill"))
    assert same_all(f2, s2) and not same(f2["st_wma"], r2["st_wma"])     # no inner na: "fill" is "skip"


def test_trap07_wma_arithmetic():
    """Trap 7: ``pine_wma``'s weights (n - i) * n, newest first, sum / norm (bit for bit study 1's ``wma``, section
    1). Weights (n - i) are equal in exact arithmetic and other in the last bits (on most bars of a 0.01 grid)."""
    o, h, l, c, v = walk(1500, 14, grid=0.01)
    r = O.vst(o, h, l, c, v)
    plain = O.vst(o, h, l, c, v, wma_weights="plain")
    for key in ("price", "wcv"):
        ok = ~np.isnan(r[key])
        differ = r[key][ok] != plain[key][ok]
        assert differ.mean() > 0.2, key
        assert np.max(np.abs(r[key][ok] - plain[key][ok]) / np.abs(r[key][ok])) < 1e-13, key
    assert same(r["price"], I.wma(c, 20))


def test_trap08_the_current_bar_votes():
    """Trap 8: the data are st(t - i) for i = 0 .. 9, bar t included: its distance is 0, nothing sorts before it,
    so nb1 = 0 on every bar with a line, and its weight is 1 / 1e-6 = 1e6 (exactly, as doubles). Leaving bar t out
    (lags 1 .. 10) is another indicator."""
    o, h, l, c, v = walk(1200, 15)
    r = O.vst(o, h, l, c, v)
    assert np.all(r["nb1"][9:] == 0)
    assert 1 / (0.0 + 1e-6) == 1e6
    out = O.vst(o, h, l, c, v, self_vote=False)
    assert np.all((out["nb1"] >= 1) & (out["nb1"] <= 10))
    with np.errstate(invalid="ignore"):
        assert np.sum(out["state"] != r["state"]) > 20


def test_trap09_ties_go_to_the_more_recent_bar():
    """Trap 9: the bubble sort swaps only on a strict >, so it is stable: equal distances keep the more recent bar
    first. x = 10 and data 10, 12, 15, 8, 11 (lags 0-4) give distances 0, 2, 5, 2, 1; lags 1 and 3 tie at the 3rd /
    4th place. Stable: lags 0, 4, 1 vote, all labelled 1: knn = 1 exactly. Oldest first, or a selection sort (which
    swaps lag 1 past lag 3 when it moves the 1 forward), put lag 3 (label 0) third: knn = 0.9999995..., neutral."""
    data, labels = [10.0, 12.0, 15.0, 8.0, 11.0], [1, 1, 0, 0, 1]
    knn, idx, dist = O.knn_weighted(data, labels, 3, 10.0)
    assert knn == 1.0 and idx == [0, 4, 1, 3, 2] and dist == [0.0, 1.0, 2.0, 2.0, 5.0]   # a tie at places 3 / 4
    for kw in (dict(ties="oldest"), dict(sort="selection")):
        k2, i2, _ = O.knn_weighted(data, labels, 3, 10.0, **kw)
        assert i2 == [0, 4, 3, 1, 2] and 0.0 < k2 < 1.0, kw
        w0, w4, w3 = 1 / (0.0 + 1e-6), 1 / (1.0 + 1e-6), 1 / (2.0 + 1e-6)
        assert k2 == (((0.0 + w0 * 1) + w4 * 1) + w3 * 0) / (((0.0 + w0) + w4) + w3)
    # on a coarse grid, ties are common: wherever the 2nd and 3rd distances tie the smaller lag comes first
    o, h, l, c, v = walk(2000, 16, grid=0.5, flat_share=0.4)
    r = O.vst(o, h, l, c, v)
    st = r["st"]
    t = np.arange(18, len(c))
    d2 = np.abs(st[t] - st[t - r["nb2"][t]])
    d3 = np.abs(st[t] - st[t - r["nb3"][t]])
    tie = d2 == d3
    assert tie.sum() > 50 and np.all(r["nb2"][t][tie] < r["nb3"][t][tie])
    assert r["tie"][t].sum() > 100                                  # the 3rd / 4th places tie often too
    old = O.vst(o, h, l, c, v, ties="oldest")
    assert np.all(old["nb2"][t][tie] > old["nb3"][t][tie])
    assert np.sum(old["state"] != r["state"]) > 10


def test_trap10_na_distances_are_a_barrier():
    """Trap 10: an na distance never moves and nothing passes it. data 5, na, 3 with x = 5: distances 0, na, 2; no
    swap happens (0 > na and na > 2 are false), so with k = 2 the vote reads the na: knn = na. Sorting na to the end
    (NumPy's way) votes with lags 0 and 2. In the series: with k = 2 the vote of bar 9 is na (st(0) = 0.0 sits
    behind the na of bars 1-8) and a number under ``na_dist="last"``; after a zero-volume whipsaw (st = 0.0, na, 0.0,
    na, na on bars 300 .. 296) the vote of bar 300 is na under the barrier."""
    knn, idx, dist = O.knn_weighted([5.0, nan, 3.0], [0, 1, 1], 2, 5.0)
    assert math.isnan(knn) and idx == [0, 1, 2]
    knn, idx, dist = O.knn_weighted([5.0, nan, 3.0], [0, 1, 1], 2, 5.0, na_dist="last")
    w0, w2 = 1 / (0.0 + 1e-6), 1 / (2.0 + 1e-6)
    assert idx == [0, 2, 1] and knn == ((0.0 + w0 * 0) + w2 * 1) / ((0.0 + w0) + w2)
    o, h, l, c, v = walk(300, 17)
    r = O.vst(o, h, l, c, v, k=2)
    last = O.vst(o, h, l, c, v, k=2, na_dist="last")
    assert math.isnan(r["knn"][9]) and last["knn"][9] == 0.0 and valid_from(r["knn"]) == 10
    assert same(O.vst(o, h, l, c, v)["knn"], O.vst(o, h, l, c, v, na_dist="last")["knn"])   # k = 3: the same
    o, h, l, c, v = whipsaw()
    r = O.vst(o, h, l, c, v)
    last = O.vst(o, h, l, c, v, na_dist="last")
    assert r["st"][300] == 0.0 and r["st"][298] == 0.0 and math.isnan(r["st"][299])
    assert math.isnan(r["knn"][300]) and not math.isnan(last["knn"][300])


def test_trap11_labels_before_bar0_never_matter():
    """Trap 11: a label before bar 0 is 0 (the comparison is false). The alternative (na) changes nothing, whatever
    the inputs: such a label belongs to an na data value, so its distance is na and travels with it through the
    sort, and its weight 1 / (na + 1e-6) is na, which already makes the vote na wherever it is read."""
    o, h, l, c, v = walk(300, 18)
    for kw in (dict(), dict(k=1), dict(k=10), dict(self_vote=False), dict(length=1), dict(length=2, k=5),
               dict(na_dist="last", k=10), dict(n_=30, k=20), dict(knn_st_len=2, knn_price_len=2)):
        assert same_all(O.vst(o, h, l, c, v, lab_before="na", **kw), O.vst(o, h, l, c, v, **kw)), kw


def test_trap12_the_vote_is_exact():
    """Trap 12: the colour (and the triangles) test knn == 1 / == 0 exactly; anything else is neutral, na included.
    Labels (1, 1, 0) of the three nearest give a vote strictly between 0 and 1: neutral. A 0.5 threshold is another
    indicator: it turns most such bars bullish or bearish."""
    data = [100.0, 100.25, 101.0, 107.0]
    knn = O.knn_weighted(data, [1, 1, 0, 1], 3, 100.0)[0]
    assert 0.5 < knn < 1.0
    assert O.knn_weighted(data, [1, 1, 1, 0], 3, 100.0)[0] == 1.0
    assert O.knn_weighted(data, [0, 0, 0, 1], 3, 100.0)[0] == 0.0
    o, h, l, c, v = walk(2500, 19)
    r = O.vst(o, h, l, c, v)
    mixed = (r["knn"] > 0) & (r["knn"] < 1)
    assert mixed.sum() > 20 and np.all(r["state"][mixed] == 0)
    half = O.vst(o, h, l, c, v, knn_rule="half")
    with np.errstate(invalid="ignore"):
        assert same(half["state"], np.where(r["knn"] >= 0.5, 1, np.where(r["knn"] < 0.5, -1, 0)).astype(np.int8))
    assert np.all(half["tri_up"] | ~r["tri_up"]) and np.sum(half["tri_up"] | half["tri_dn"]) > \
        np.sum(r["tri_up"] | r["tri_dn"])


def test_trap13_colours_are_state():
    """Trap 13: l.146 and l.178-179 compare colours. Distinct colours of any kind give the spec's state logic; equal
    colours change it literally: with upCol = neCol, the colour equals ``upCol`` on bullish AND neutral bars, and
    l.178's bracket (the previous colour differs from ``upCol`` or equals ``neCol``) holds on every bar after bar 0,
    so the bullish circle prints on every bullish or neutral bar from bar 1. The state s (from knn) does not
    change."""
    o, h, l, c, v = walk(800, 20)
    r = O.vst(o, h, l, c, v)
    assert same_all(O.vst(o, h, l, c, v, up_col=1, dn_col=2, ne_col=3), r)
    eq = O.vst(o, h, l, c, v, up_col="blue", ne_col="blue")
    assert diff_keys(eq, r) == ["start_up"]
    want = (r["state"] != -1) & (np.arange(len(c)) >= 1)
    assert same(eq["start_up"], want)


def test_trap14_n_is_max_k_n():
    """Trap 14: n = max(k, n_); k never exceeds the window."""
    o, h, l, c, v = walk(300, 21)
    assert same_all(O.vst(o, h, l, c, v, k=5, n_=3), O.vst(o, h, l, c, v, k=5, n_=5))
    assert same_all(O.vst(o, h, l, c, v, k=3, n_=1), O.vst(o, h, l, c, v, k=3, n_=3))
    r = O.vst(o, h, l, c, v, k=2, n_=2)
    assert np.all(r["nb3"] == -1) and np.all((r["nb2"] == 0) | (r["nb2"] == 1))


def test_trap15_the_vote_arithmetic():
    """Trap 15: w = 1 / (d + 1e-6) for the first k sorted places, in sorted order; ws = ws + w * label and tw = tw +
    w from 0.0; knn = ws / tw. x = 10, data 10, 10.5, 12, 9 (distances 0, 0.5, 2, 1): sorted lags 0, 1, 3, 2."""
    knn, idx, dist = O.knn_weighted([10.0, 10.5, 12.0, 9.0], [1, 0, 1, 1], 3, 10.0)
    w0, w1, w3 = 1 / (0.0 + 1e-6), 1 / (0.5 + 1e-6), 1 / (1.0 + 1e-6)
    assert idx == [0, 1, 3, 2]
    assert knn == (((0.0 + w0 * 1) + w1 * 0) + w3 * 1) / (((0.0 + w0) + w1) + w3)
    # all labels 1 (0) give exactly 1.0 (0.0): ws and tw are the same additions
    rng = np.random.default_rng(22)
    for _ in range(200):
        data = (1500 + rng.normal(0, 50, 10)).tolist()
        assert O.knn_weighted(data, [1] * 10, 3, data[0])[0] == 1.0
        assert O.knn_weighted(data, [0] * 10, 3, data[0])[0] == 0.0


def test_trap16_triangles_need_the_flip_bars_own_vote():
    """Trap 16: a triangle needs a flip of dir AND a fully agreeing vote on the flip bar itself. A flip bar whose
    vote is mixed (s = 0) prints nothing; the previous bar's vote is another rule."""
    o, h, l, c, v = walk(4000, 23)
    r = O.vst(o, h, l, c, v)
    d = r["dir"]
    flip_up = np.r_[False, (d[1:] == -1) & (d[:-1] == 1)]
    flip_dn = np.r_[False, (d[1:] == 1) & (d[:-1] == -1)]
    assert same(r["tri_up"], flip_up & (r["knn"] == 1)) and same(r["tri_dn"], flip_dn & (r["knn"] == 0))
    assert np.any(flip_up & (r["state"] == 0)) or np.any(flip_dn & (r["state"] == 0))
    assert not np.any((flip_up | flip_dn) & (r["state"] == 0) & (r["tri_up"] | r["tri_dn"]))
    prev = O.vst(o, h, l, c, v, tri_vote="prev")
    k1 = np.r_[nan, r["knn"][:-1]]
    assert same(prev["tri_up"], flip_up & (k1 == 1)) and same(prev["tri_dn"], flip_dn & (k1 == 0))
    assert not same(prev["tri_up"] | prev["tri_dn"], r["tri_up"] | r["tri_dn"])


def test_trap17_no_cloud():
    """Trap 17: the cloud (l.152-174) is display only: no key, and the open it reads is not read."""
    assert not any("cloud" in k for k in O.KEYS)
    assert "show_cloud" not in inspect.signature(O.vst).parameters


def test_trap18_no_circle_on_bar_0():
    """Trap 18: on bar 0 the previous colour is na and every comparison with it is false, so no circle prints there.
    With k = 1 the vote exists on bar 0 (st(0) = 0.0, distance 0: knn = lab(0) = 0, bearish) and the circle is still
    false; with ``circle_bar0=True`` (IEEE's != with na) it prints. At the defaults the state of bar 0 is neutral
    anyway."""
    o, h, l, c, v = walk(200, 24)
    r = O.vst(o, h, l, c, v, k=1)
    assert r["knn"][0] == 0.0 and r["state"][0] == -1 and not r["start_dn"][0]
    assert np.flatnonzero(r["start_dn"])[0] == 9                    # neutral on bars 1-8 (st na), bearish again
    ieee = O.vst(o, h, l, c, v, k=1, circle_bar0=True)
    assert ieee["start_dn"][0] and diff_keys(ieee, r) == ["start_dn"]
    d = O.vst(o, h, l, c, v)
    assert d["state"][0] == 0 and not (d["start_up"][0] or d["start_dn"][0])
    assert same_all(O.vst(o, h, l, c, v, circle_bar0=True), d)


def test_trap19_the_volume_is_read():
    """Trap 19: the volume is load-bearing. With a constant volume 1, Wv = norm / norm = 1 exactly and vw is the plain
    WMA_10 of the close, bit for bit. Scaling every volume by a power of two changes no bit (every product and sum
    scales exactly); another volume pattern gives other centres."""
    o, h, l, c, v = walk(600, 25)
    one = O.vst(o, h, l, c, np.ones_like(c))
    assert np.all(one["wv"][9:] == 1.0) and same(one["vw"], I.wma(c, 10))
    r = O.vst(o, h, l, c, v)
    assert same_all(O.vst(o, h, l, c, v * 4.0), r, [k for k in O.KEYS if k not in ("wcv", "wv")])
    assert not np.any(r["vw"][9:] == one["vw"][9:])


# ───────────────────────────── 3. the spec's other cases ─────────────────────────────

def test_first_value_table():
    """Section 4's table at the defaults."""
    o, h, l, c, v = walk(600, 26)
    r = O.vst(o, h, l, c, v)
    for key in ("wcv", "wv", "vw", "atr"):
        assert valid_from(r[key]) == 9, key
    assert np.all(r["lo"][:9] == 0.0) and not np.any(np.isnan(r["lo"]))
    assert r["hi"][0] == 0.0 and np.all(np.isnan(r["hi"][1:9])) and valid_from(r["hi"]) == 9
    assert r["st"][0] == 0.0 and np.all(np.isnan(r["st"][1:9])) and valid_from(r["st"]) == 9
    assert np.all(r["dir"][:10] == 1)
    assert valid_from(r["price"]) == 19 and valid_from(r["st_wma"]) == 108
    assert np.all(r["lab"][:108] == 0)
    assert valid_from(r["knn"]) == 11 and np.all(np.isnan(r["knn"][:11]))
    assert np.all(r["state"][:11] == 0) and np.all(r["state"][11:108] == -1)
    assert np.flatnonzero(r["start_dn"])[0] == 11
    assert not np.any(r["tri_up"][:110]) and not np.any(r["tri_dn"][:11])


@pytest.mark.parametrize("length", [1, 2, 3, 4, 10])
@pytest.mark.parametrize("k", [1, 2, 3, 5])
def test_first_values_in_general(length, k):
    """The general first-value rules of the docstring (with Lp, Ls = 7, 13 and 20, 100)."""
    o, h, l, c, v = walk(300, 27)
    for lp, ls in ((7, 13), (20, 100)):
        r = O.vst(o, h, l, c, v, length=length, k=k, knn_price_len=lp, knn_st_len=ls)
        L = length
        assert valid_from(r["vw"]) == L - 1 and valid_from(r["atr"]) == L - 1
        assert np.all(r["lo"][:L - 1] == 0.0) and not np.isnan(r["lo"]).any()
        assert r["hi"][0] == 0.0 and r["st"][0] == 0.0
        assert np.all(np.isnan(r["hi"][1:L - 1])) and valid_from(r["hi"]) == (L - 1 if L >= 3 else 0)
        assert np.all(r["dir"][:L] == 1)
        assert valid_from(r["price"]) == lp - 1
        assert valid_from(r["st_wma"]) == (L + ls - 2 if L >= 3 else ls - 1)
        assert valid_from(r["knn"]) == (L + k - 2 if L >= 3 else k - 1)
        check_invariants(r)


def test_event_tables():
    o, h, l, c, v = walk(3000, 28)
    r = O.vst(o, h, l, c, v)
    d = r["dir"]
    fl = O.flips(r)
    assert [t for t, _, _ in fl] == [t for t in range(1, len(c)) if d[t] != d[t - 1]]
    assert all(side == d[t] and lvl == r["st"][t] for t, side, lvl in fl)
    tr = O.triangles(r)
    assert {(t, side) for t, side, _ in tr} <= {(t, -side) for t, side, _ in fl}     # buy = a flip to -1
    assert [t for t, _, _ in tr] == np.flatnonzero(r["tri_up"] | r["tri_dn"]).tolist()
    ci = O.circles(r)
    assert all(r["state"][t] == side and r["state"][t - 1] != side for t, side in ci)
    assert len(ci) == int(np.sum(r["start_up"] | r["start_dn"]))
    assert len(fl) > 20 and len(tr) > 3 and len(ci) > 10


def test_zero_volume_bars():
    v = np.array([1, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 3], np.float64)
    assert O.zero_volume_bars(v, 3) == [3, 7, 8, 9, 10]
    assert O.zero_volume_bars(v, 6) == [10]
    assert O.zero_volume_bars(v, 7) == []
    assert O.zero_volume_bars(whipsaw()[4], 10) == list(range(289, 311))


@pytest.mark.parametrize("seed,p0,vol,grid", [(30, 1500.0, 2.0, None), (31, 30000.0, 100.0, None),
                                              (32, 1500.0, 2.0, 0.5), (33, 100.0, 0.5, 0.01)])
def test_independent_formulation(seed, p0, vol, grid):
    """l.56-88 from study 1's helpers and the reference ``pine_supertrend`` loop; l.90-142 with numpy's stable
    argsort: every float and int key equal bit for bit (the vote from bar 18, where its window has no na)."""
    o, h, l, c, v = walk(2500, seed, p0, vol, grid)
    r = O.vst(o, h, l, c, v)
    vw = I.wma(c * v, 10) / I.wma(v, 10)
    lo, hi, st, d = ref_bands(vw, I.atr(h, l, c, 10), c)
    assert same(r["lo"], lo) and same(r["hi"], hi) and same(r["st"], st) and same(r["dir"], d)
    p, s, lab = labels_np(c, st)
    assert same(r["price"], p) and same(r["st_wma"], s) and same(r["lab"], lab)
    knn, order, ok, dist = np_vote(st, lab)
    assert not ok[:18].any() and ok[18:].all()
    assert same(r["knn"][18:], knn[18:])
    for pos, key in enumerate(("nb1", "nb2", "nb3")):
        assert np.array_equal(r[key][18:], order[18:, pos]), key
    assert np.array_equal(r["tie"][18:], dist[18:, 2] == dist[18:, 3])
    check_invariants(r)


def test_vsh_is_pine_supertrend():
    """``centre="hl2"`` is the plan's VS-H: ``ta.supertrend(3, 10)`` (the reference ``pine_supertrend``) under the
    same vote."""
    o, h, l, c, v = walk(2000, 34)
    r = O.vst(o, h, l, c, v, centre="hl2")
    lo, hi, st, d = ref_bands((h + l) / 2, I.atr(h, l, c, 10), c)
    assert same(r["lo"], lo) and same(r["hi"], hi) and same(r["st"], st) and same(r["dir"], d)
    check_invariants(r)


@pytest.mark.parametrize("seed,grid", [(35, None), (36, 0.5), (37, 0.25)])
def test_equivalent_form(seed, grid):
    """The spec's cross-check: from bar 18, s(t) = +1 iff lab(t) = lab(t - a) = lab(t - b) = 1, where a, b are the
    two lags in 1 .. 9 whose st is nearest to st(t), ties to the smaller lag; -1 iff all three are 0; else 0."""
    o, h, l, c, v = walk(3000, seed, grid=grid, flat_share=0.4)
    r = O.vst(o, h, l, c, v)
    st, lab = r["st"], r["lab"]
    for t in range(18, len(c)):
        lags = sorted(range(1, 10), key=lambda i: (abs(st[t] - st[t - i]), i))[:2]
        ys = [lab[t]] + [lab[t - i] for i in lags]
        want = 1 if all(y == 1 for y in ys) else (-1 if all(y == 0 for y in ys) else 0)
        assert r["state"][t] == want, t
        assert [r["nb2"][t], r["nb3"][t]] == lags, t


@pytest.mark.parametrize("length", [1, 2, 10])
@pytest.mark.parametrize("ma_src", list(O.MA_SOURCES))
def test_synthetic_grid(length, ma_src):
    """Section 9's grid: len 1, 2, 10 x k = 1, 3, n x n_ = 1, 3, 10 x every maSrc, on walks with flat stretches,
    a coarse grid and a zero-volume whipsaw; the invariants hold, and k = n_ = 1 is the script's runtime error."""
    series = [walk(130, 40 + length), walk(130, 41, grid=0.5, flat_share=0.5), whipsaw(n=340)]
    for o, h, l, c, v in series:
        for n_ in (1, 3, 10):
            for k in sorted({1, 3, n_}):
                n = max(k, n_)
                kw = dict(length=length, k=k, n_=n_, ma_src=ma_src)
                if n == 1:
                    with pytest.raises(O.PineRuntimeError):
                        O.vst(o, h, l, c, v, **kw)
                    r = O.vst(o, h, l, c, v, loops="up", **kw)
                    ok = ~np.isnan(r["st"])
                    assert same(r["knn"][ok], r["lab"][ok].astype(np.float64))
                else:
                    r = O.vst(o, h, l, c, v, **kw)
                    assert same_all(O.vst(o, h, l, c, v, loops="up", **kw), r)
                check_invariants(r, n=n, k=k)


def test_pine_loops_count_down():
    """Reading 18: in Pine a loop from 0 to -1 with a step of 1 runs i = 0 and i = -1. With k = n_ = 1 the bubble
    sort's inner loop runs j = 0 on a one-element array and reads its index 1 (l.118): the script stops on bar 0."""
    assert list(O._pine_for(0, 2)) == [0, 1, 2] and list(O._pine_for(0, -1)) == [0, -1]
    assert list(O._pine_for(3, 3)) == [3] and list(O._up_for(0, -1)) == []
    with pytest.raises(O.PineRuntimeError, match="out of bounds"):
        O.knn_weighted([1.0], [0], 1, 1.0)
    assert O.knn_weighted([1.0], [1], 1, 1.0, loops="up") == (1.0, [0], [0.0])
    o, h, l, c, v = walk(50, 42)
    with pytest.raises(O.PineRuntimeError):
        O.vst(o, h, l, c, v, k=1, n_=1)
    assert O.vst(o[:0], h[:0], l[:0], c[:0], v[:0], k=1, n_=1)["knn"].size == 0     # no bar, no error


def test_zero_volume_path():
    """Spec step 2 on ``whipsaw``: ten bars without volume (bars 280-289) make the centre and the raw bands na from
    bar 289; the bands freeze. The line is up (dir -1, on the lower band) when the run starts. The close far above the
    frozen upper band (bar 295) leaves it up; the close far below the lower band (bar 296) turns it down onto the
    upper band, which took its na raw value on bar 296 because close(295) was above it: st(296) is na. On bar 297 the
    lower band takes its na raw value too (close(296) was below it), and from bar 298 it is 0.0 (the nz fallback) while
    the upper band stays na. With the exact test st(t-1) == pHi (0.0 == 0.0, then na == 0.0), dir then flips on every
    bar and st alternates 0.0 / na, until volume returns on bar 311 and both bands restart from their raw values."""
    o, h, l, c, v = whipsaw()
    r = O.vst(o, h, l, c, v)
    assert np.all(np.isnan(r["vw"][289:311])) and not np.isnan(r["vw"][288]) and not np.isnan(r["vw"][311])
    assert np.all(r["dir"][286:296] == -1) and r["dir"][296] == 1
    assert same(r["lo"][289:297], np.full(8, r["lo"][288])) and same(r["hi"][289:296], np.full(7, r["hi"][288]))
    assert c[295] > r["hi"][295] and c[296] < r["lo"][296]
    assert math.isnan(r["hi"][296]) and math.isnan(r["st"][296]) and math.isnan(r["lo"][297])
    assert np.all(np.isnan(r["hi"][296:311])) and np.all(r["lo"][298:311] == 0.0)
    assert r["dir"][296:313].tolist() == [1, -1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, 1]
    assert np.all(r["st"][298:311:2] == 0.0) and np.all(np.isnan(r["st"][299:311:2])) and math.isnan(r["st"][297])
    assert r["lo"][311] == r["vw"][311] - 3.0 * r["atr"][311] and r["hi"][311] == r["vw"][311] + 3.0 * r["atr"][311]
    assert not np.isnan(r["st"][311:]).any()
    check_invariants(r)


def test_readings_defaults_are_the_script():
    o, h, l, c, v = walk(400, 43)
    explicit = {k: vals[0] for k, vals in O.READINGS.items()}
    assert same_all(O.vst(o, h, l, c, v, **explicit, **O.DEFAULTS), O.vst(o, h, l, c, v))


def test_every_reading_is_sharp():
    """Section 9, "Is the test sharp?": every alternative reading changes some key on a case built for it (and the
    keys it may change are only those it should), except ``lab_before="na"``, which can change nothing (trap 11)."""
    wk = walk(3000, 44)
    grid = walk(3000, 45, grid=0.5, flat_share=0.4)
    grid61 = walk(3000, 61, grid=0.5, flat_share=0.4)              # the selection sort's instability shows in nb3
    wk50 = walk(3000, 50)                                           # a flip whose previous bar voted otherwise
    t2 = (np.arange(100.0, 112.0), np.arange(100.0, 112.0) + 0.5, np.arange(100.0, 112.0) - 0.5,
          np.arange(100.0, 112.0), np.array([3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8], np.float64))
    flat = (np.full(150, 100.0),) * 4 + (np.ones(150),)
    cases = {
        ("centre", "single"): (t2, {}), ("centre", "hl2"): (wk, {}),
        ("nz_fallback", "raw"): (wk, {}), ("flip_band", "prev"): (trap5_bars(), dict(length=4, factor=0.5)),
        ("dir_atr", "current"): (trap5_bars(), dict(length=4, factor=0.5)), ("wma_na", "skip"): (wk, {}),
        ("wma_na", "fill"): (wk, {}),
        ("wma_weights", "plain"): (wk, {}), ("self_vote", False): (wk, {}), ("ties", "oldest"): (grid, {}),
        ("sort", "selection"): (grid61, {}), ("na_dist", "last"): (wk, dict(k=2)), ("knn_rule", "half"): (wk, {}),
        ("lab_strict", False): (flat, {}), ("tri_vote", "prev"): (wk50, {}), ("circle_bar0", True): (wk, dict(k=1)),
        ("dir_up", 1): (wk, {}), ("ema_seed", "sma"): (wk, dict(ma_src="EMA")),
        ("loops", "up"): (wk, dict(k=1, n_=1)), ("lab_before", "na"): (wk, {}),
    }
    assert set(cases) == set(ALTERNATIVES)
    for (key, val), (bars, kw) in cases.items():
        alt = O.vst(*bars, **{key: val}, **kw)
        if key == "loops":
            with pytest.raises(O.PineRuntimeError):
                O.vst(*bars, **kw)
            continue
        base = O.vst(*bars, **kw)
        changed = diff_keys(alt, base)
        if key == "lab_before":
            assert changed == [], key
        else:
            assert changed, (key, val)
    # lab_strict: a flat series has price == sT exactly (both 100 from bar 108), so >= labels it 1
    r = O.vst(*flat)
    assert np.all(r["st"][9:] == 100.0) and np.all(r["price"][108:] == r["st_wma"][108:])
    assert np.all(r["lab"] == 0) and np.all(O.vst(*flat, lab_strict=False)["lab"][108:] == 1)


# ───────────────────────────── 4. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("seed,p0,vol", [(50, 1500.0, 2.0), (51, 30000.0, 100.0)])
def test_truncation_invariance(seed, p0, vol):
    o, h, l, c, v = walk(1200, seed, p0, vol)
    full = O.vst(o, h, l, c, v)
    for T in (0, 9, 10, 17, 18, 107, 108, 116, 117, 600, 1199):
        part = O.vst(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], v[:T + 1])
        assert all(same(part[k], full[k][:T + 1]) for k in O.KEYS), T
    T = 600
    o2, h2, l2, c2, v2 = (x.copy() for x in (o, h, l, c, v))
    c2[T + 1:] *= 1.5
    h2[T + 1:] = np.maximum(h2[T + 1:] * 1.5, c2[T + 1:])
    l2[T + 1:] = np.minimum(l2[T + 1:] * 0.5, c2[T + 1:])
    v2[T + 1:] = 0.0                                                # a different future, even one without volume
    other = O.vst(o2, h2, l2, c2, v2)
    assert all(same(other[k][:T + 1], full[k][:T + 1]) for k in O.KEYS)


# ───────────────────────────── 5. the real bars (to 2026-11-13) ─────────────────────────────

END = "2026-11-13"                      # exclusive: load3's own default before both freezes, written out
TFS = ("1H", "4H", "1D")
REAL_SERIES = {"XAUUSDm": TFS, "BTCUSDm": TFS,
               **{s: ("4H",) for s in ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")}}      # PREREG 5.6, 6.11
YEARLY = {"1H": (60, 300), "4H": (15, 80), "1D": (2, 20)}         # flips a year on dv: a broad sanity band
# the share of dv bars whose 3rd and 4th distances tie: 56-58 % on gold and BTC (the docstring), 53-58 % on the
# claim markets' 4H (measured on dv at the reconciliation of record)
TIE_SHARE = {"XAUUSDm": (0.55, 0.59), "BTCUSDm": (0.55, 0.59),
             **{s: (0.52, 0.59) for s in ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")}}


def check(ok, what) -> None:
    """One check on the real bars, reported as pass or fail only (PREREG 3.4; 11, item 9): ``what`` names the series
    and the check, and holds no value, bar, date or count before 2021-01-01. (A bare ``assert`` on an expression with
    arrays in it would let pytest print them, from the data start, when it fails.)"""
    if not bool(ok):
        pytest.fail(f"real bars, failed: {what}", pytrace=False)


def holds(fn, *args, **kw) -> bool:
    """Whether a helper that asserts (``check_invariants``) passes on the real bars. Its AssertionError, whose text
    would show the arrays it compared, is dropped here, so that ``check`` alone reports a failure."""
    try:
        fn(*args, **kw)
    except AssertionError:
        return False
    return True


def oracle(what, *args, **kw):
    """The oracle on the real bars; an exception is reported by its type only (its message could name a bar)."""
    err = None
    try:
        return O.vst(*args, **kw)
    except Exception as e:  # noqa: BLE001 - reported by its type, below, outside the handler
        err = type(e).__name__
    pytest.fail(f"real bars, failed: {what}: the oracle raised {err}", pytrace=False)


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """Per market, its bars from its data start to 2026-11-13 00:00 UTC (exclusive), through study 4's shim:
    ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)`` (gold and BTC 1H / 4H / 1D, the
    claim markets 4H), with the volumes ``Context3`` serves: every market's tick volume (``source="tick"``), and
    BTC's Binance volume from the klines ``load3`` set (the default source; PREREG 2.3). Only the arrays the tests
    read are kept; one market's M1 bars are in memory at a time."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache.clear()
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
                ctx = T3.Context3(mk)
                rows = {}
                for tf in REAL_SERIES[symbol]:
                    b = ctx.bars(tf)
                    vols = {"tick": np.array(ctx.volume(tf, source="tick"), dtype=np.float64)}
                    if symbol == "BTCUSDm":                              # the default source: load3's klines
                        vols = {"binance": np.array(ctx.volume(tf), dtype=np.float64), **vols}
                    rows[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), o=np.array(b.o, np.float64),
                                  h=np.array(b.h, np.float64), l=np.array(b.l, np.float64),
                                  c=np.array(b.c, np.float64), complete=b.complete.copy(), vols=vols)
                last_m1, end_s = int(mk.t[-1]), int(mk.end_s)
                del ctx, mk
            cache[symbol] = NS(bars=rows, last_m1=last_m1, end_s=end_s)
        return cache[symbol]
    return get


# What the readings change on the real bars (the oracle's docstring, "What the readings change on our bars"), as far
# as dv goes. These change no value at all:
UNCHANGED = (("flip_band", "prev"), ("lab_before", "na"), ("lab_strict", False), ("circle_bar0", True),
             ("ema_seed", "sma"), ("loops", "up"))
# these change something, and nothing on any bar from the first dv bar on (they act in the warm-up, which nothing
# here counts or names):
WARMUP_ONLY = (("nz_fallback", "raw"), ("dir_atr", "current"), ("wma_na", "skip"), ("wma_na", "fill"),
               ("na_dist", "last"))
NN3_ONLY = (("sort", "selection"),)                                 # nb3 at most
NO_EVENT = (("centre", "single"), ("wma_weights", "plain"))       # last bits: no direction, label, state or signal


def zero_runs(vol, n=10):
    """(first, last) bar of every run of at least n bars without volume."""
    runs, t, z = [], 0, np.asarray(vol) == 0.0
    while t < z.size:
        if z[t]:
            s = t
            while t < z.size and z[t]:
                t += 1
            if t - s >= n:
                runs.append((s, t - 1))
        else:
            t += 1
    return runs


@pytest.mark.parametrize("symbol", list(REAL_SERIES))
def test_real_bars(symbol, real):
    got = real(symbol)
    z = T3.s_of(END)
    d0 = T3.s_of("2021-01-01")
    T = T3.s_of("2021-06-15 12:00")                                  # a cut inside dv
    check(got.end_s == z and got.last_m1 + 60 <= z, (symbol, "nothing at or after 2026-11-13 00:00 UTC is loaded"))
    for tf, b in got.bars.items():
        check(int(b.tc[-1]) <= z and bool(b.complete.all()), (symbol, tf, "complete bars to the cut"))
        dv = (b.t >= d0) & (b.tc <= z)            # this file's dv: the bars that open on or after 2021-01-01 and
        k0 = int(np.flatnonzero(dv)[0])           # close by 2026-11-13 (the oracle's docstring); k0 its first bar
        for source, vol in b.vols.items():
            what = (symbol, tf, source)
            # PREREG 6.7's assertion: the ten-bar windows without volume are exactly those of the runs of ten or more
            # bars without volume, and none closes after 2021-01-01 (which series have runs, and when, is DATA.md's)
            zb = O.zero_volume_bars(vol, 10)
            check(zb == [t for s0, s1 in zero_runs(vol) for t in range(s0 + 9, s1 + 1)],
                  (*what, "the zero-volume windows are those of the runs"))
            check(all(int(b.tc[t]) <= d0 for t in zb), (*what, "no zero-volume window closes after 2021-01-01"))
            r = oracle(what, b.o, b.h, b.l, b.c, vol)
            # every value exists where it should: vw is na exactly on those windows, the line never; the vote and the
            # line's average from their first bars of the warm-up table (bars 11 and 108)
            check(np.array_equal(np.flatnonzero(np.isnan(r["vw"][9:])) + 9, np.array(zb, np.int64))
                  and not np.isnan(r["st"][9:]).any(), (*what, "vw na exactly on those windows, st never"))
            check(valid_from(r["knn"]) == 11 and valid_from(r["st_wma"]) == 108,
                  (*what, "the vote from bar 11 and sT from bar 108, as the warm-up table says"))
            # the helpers and the independent formulation, bit for bit
            check(same(r["atr"], I.atr(b.h, b.l, b.c, 10)) and same(r["price"], I.wma(b.c, 20))
                  and same(r["wcv"], I.wma(b.c * vol, 10)) and same(r["wv"], I.wma(vol, 10)),
                  (*what, "study 1's helpers, bit for bit"))
            with np.errstate(invalid="ignore", divide="ignore"):
                vw = r["wcv"] / r["wv"]
            check(same(r["vw"], vw), (*what, "the centre is wcv / wv"))
            lo, hi, st, d = ref_bands(vw, r["atr"], b.c)
            check(same(r["lo"], lo) and same(r["hi"], hi) and same(r["st"], st) and same(r["dir"], d),
                  (*what, "the reference band loop"))
            p, s, lab = labels_np(b.c, st)
            check(same(r["st_wma"], s) and same(r["lab"], lab), (*what, "the labels"))
            knn, order, ok, dist = np_vote(st, lab)
            check(ok[18:].all() and same(r["knn"][18:], knn[18:])
                  and all(np.array_equal(r[key][18:], order[18:, pos]) for pos, key in enumerate(("nb1", "nb2", "nb3")))
                  and np.array_equal(r["tie"][18:], dist[18:, 2] == dist[18:, 3]),
                  (*what, "the vote with numpy's stable argsort, from bar 18"))
            lo_t, hi_t = TIE_SHARE[symbol]
            check(lo_t < r["tie"][dv].mean() < hi_t, (*what, "the share of tied dv bars lies within its band"))
            check(holds(check_invariants, r), (*what, "the contract's invariants"))
            # the equivalent form (from bar 18): the state is the agreement of the three nearest labels
            ys = np.take_along_axis(sliding_window_view(lab.astype(np.int64), 10)[:, ::-1], order[9:, :3], axis=1)
            want_s = np.where(ys.min(axis=1) == 1, 1, np.where(ys.max(axis=1) == 0, -1, 0))
            check(np.array_equal(r["state"][18:], want_s[9:]), (*what, "the equivalent form of the vote"))
            check(np.all(r["lab"][r["tri_up"]] == 1) and np.all(r["lab"][r["tri_dn"]] == 0), (*what, "VS-G's gate"))
            # no close exactly on a band, and no mixed vote within 1e-12 of 0 or 1 (exact equality is robust)
            check(not np.any((b.c == r["lo"]) | (b.c == r["hi"])), (*what, "no close on a band"))
            mixed = (r["knn"] > 0) & (r["knn"] < 1)
            check(np.all(r["knn"][mixed] > 1e-12) and np.all(1 - r["knn"][mixed] > 1e-12),
                  (*what, "no mixed vote within 1e-12 of 0 or 1"))
            years = (int(b.tc[dv][-1]) - d0) / (365.25 * 86400)
            lo_y, hi_y = YEARLY[tf]
            check(lo_y <= sum(1 for t, _, _ in O.flips(r) if dv[t]) / years <= hi_y,
                  (*what, "the dv flips a year lie within the broad band"))
            # a cut at one T (inside dv)
            i = int(np.searchsorted(b.tc, T, side="right")) - 1
            part = oracle(what, b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1], vol[:i + 1])
            check(all(same(part[k], r[k][:i + 1]) for k in O.KEYS),
                  (*what, "a cut inside dv changes nothing before it"))
            # the docstring's claims about the readings, as far as dv goes
            for key, val in UNCHANGED:
                check(same_all(oracle(what, b.o, b.h, b.l, b.c, vol, **{key: val}), r), (*what, key, val, "no change"))
            for key, val in WARMUP_ONLY:
                alt = oracle(what, b.o, b.h, b.l, b.c, vol, **{key: val})
                check(diff_keys(alt, r) and all(same(alt[k][k0:], r[k][k0:]) for k in O.KEYS),
                      (*what, key, val, "a change, and none from the first dv bar on"))
            for key, val in NN3_ONLY:
                check(diff_keys(oracle(what, b.o, b.h, b.l, b.c, vol, **{key: val}), r) in ([], ["nb3"]),
                      (*what, key, val, "nb3 at most"))
            for key, val in NO_EVENT:
                alt = oracle(what, b.o, b.h, b.l, b.c, vol, **{key: val})
                check(all(same(alt[k], r[k]) for k in ("dir", "lab", "state", "start_up", "start_dn", "tri_up",
                                                       "tri_dn")),
                      (*what, key, val, "no direction, label, state or signal"))
