"""
Port B (the oracle) of KivancOzbilgic's Profit Maximizer, ``tests/tradeiq3_oracle_pmax.py`` (TradeIQ study 4; the
specification is ``backtest_results/tradeiq_supertrend/survey/spec_pmax.md``).

0. The contract: the signature and its defaults, ``KEYS`` and the dtypes, the refusals, the inputs left alone, ``v``
   never read, the sources of L8, ``READINGS`` against the keywords.
1. Pine's built-ins equal study 1's verified helpers bit for bit: ``atr`` is ``tradeiq_ind.atr`` and ``atr2`` is
   ``tradeiq_ind.sma`` of ``tr(false)`` (periods 1, 2, 3, 10, 50); SMA, EMA (both seeds), WMA, TMA and ZLEMA are
   ``tradeiq_ind``'s; VAR and WWMA equal a numpy formulation on ``tradeiq_ind.math_sum``; TSF equals a numpy
   least-squares fit. The crosses are ``tradeiq_ind``'s. The call sites also work on their own.
2. One hand-computed test per trap of the spec's section 8 (15 rows), named after it. Each builds its inputs by hand
   and states the expected values with their arithmetic; where a wrong reading is easy to write, the test shows that
   the reading's keyword gives another value.
3. The spec's hand tests H1-H5 (section 9); H2 and H3 sit with traps 6 and 8.
4. Further cases: an independent one-step formulation of every key (study 1's helpers and one plain loop), bit for bit,
   over inputs and average types; the segment closed form of the bands; the mirror symmetry; ties and strictness; a
   grid of inputs; the sharpness of every reading; the I1 assertion itself.
5. Truncation invariance: the outputs up to bar T are unchanged when the bars after T are removed or changed.
6. Real bars (skipped when the tick store is absent), through study 4's shim (PREREG 3.3, 5.6):
   - gold and BTC 1H / 4H / 1D and the 4H bars of the claim markets EURUSDm, GBPUSDm, USDJPYm and USTECm (PREREG
     6.11), each from its data start, from ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and
     ``Context3(mk).bars(tf)``, and nothing at or after 2026-11-13 00:00 UTC;
   - it runs (I1 is asserted inside), and every value the contract defines exists where it should;
   - the helpers and the one-step formulation agree bit for bit, a cut at one T (inside ``dv``) changes nothing before
     it, and the volumes ``Context3`` serves (the tick volume; for BTC also the Binance volume of the klines ``load3``
     set) change no bit;
   - the flips on PREREG 3.1's ``dv`` (2021-01-01 to 2026-11-13, the harness's decision bars) are those recorded at
     the reconciliation of record, within a broad band a year;
   - on gold and BTC, the oracle's "What the readings change on our bars" holds wherever it can be checked without a
     count, a bar or a date outside ``dv``: no tie, so readings 3 and 5 change nothing; readings 1, 4 and 6 (0)
     remove every flip; reading 7 adds only the buy on the first line bar; reading 9 moves no flip; readings 6 (-1)
     and 9 give every key bit for bit from the first ``dv`` bar on; and the flips a year from 2021 are the
     docstring's. On the claim markets, of these, the no-tie check and the readings that act by construction (4, 6 at
     0 and 7).
   Indicator values and event counts only. Section 6 loads the M1 bars of one market at a time. It reads bars before
   2021-01-01, so each of its steps reports pass or fail only, with the step's name and the error's type
   (``real_step``; PREREG 3.4, 11 item 9).

Port A (``backtesting/research/tradeiq3_ind_pmax.py``) was not read or imported (only its docstring's KEYS table was
read, to align the key names and dtypes); the two are compared in ``tests/test_tradeiq3_ind_pmax.py``. Two tests were
added at that reconciliation: the sign of a zero in ``pine_max`` / ``pine_min`` (order-free) and the refusal of finite
prices whose source, true range or ZLEMA input overflows a double.

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_pmax_b.py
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
from numpy.lib.stride_tricks import sliding_window_view

from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_pmax as O  # noqa: E402

nan = math.nan
FLOATS = ("atr2", "atr", "mavg", "long_stop", "short_stop", "long_stop_prev", "short_stop_prev", "pmax")
BANDS = ("long_stop", "short_stop", "long_stop_prev", "short_stop_prev", "pmax")
BOOLS = ("buy", "sell", "cross", "buy_price", "sell_price", "cross_price")
INTS = ("dir", "flip")
ALTERNATIVES = [(k, v) for k, vals in O.READINGS.items() for v in vals[1:]]
H1_MAVG = [100.0, 101.0, 99.5, 97.9, 99.0, 101.5]          # the spec's hand test H1 (ATR 1.0, multiplier 3)
ALPHA = 2 / 11                                              # ema(.., 10)


# ───────────────────────────── helpers ─────────────────────────────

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
        h = np.maximum(h, l + grid)                      # every bar keeps a range, so the ATR stays above 0
    return o, h, l, c


def from_tr(tr, mid=100.0):
    """Flat bars around ``mid`` whose true ranges are ``tr`` exactly (each bar contains the previous close)."""
    tr = np.asarray(tr, np.float64)
    c = np.full(tr.size, mid)
    return c.copy(), mid + tr / 2, mid - tr / 2, c


def flat_then(n_flat, bars, mid=100.0, w=0.5):
    """``n_flat`` bars of high mid + w, low mid - w, open = close = mid, then the given (o, h, l, c) tuples."""
    o = [mid] * n_flat + [b[0] for b in bars]
    h = [mid + w] * n_flat + [b[1] for b in bars]
    l = [mid - w] * n_flat + [b[2] for b in bars]
    c = [mid] * n_flat + [b[3] for b in bars]
    return tuple(np.asarray(x, np.float64) for x in (o, h, l, c))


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


def changed(r, q, keys=O.KEYS):
    return [k for k in keys if not same(r[k], q[k])]


def first_value(x) -> int:
    ok = np.flatnonzero(~np.isnan(x))
    return int(ok[0]) if ok.size else len(x)


def events(r):
    return {(t, s) for t, s, _ in O.flips(r)}


def tr_false(h, l, c):
    """v4's variable ``tr`` (``tr(false)``): study 1's ``tr(true)`` with bar 0 set to na."""
    tr = I.true_range(h, l, c)
    if tr.size:
        tr[0] = nan
    return tr


def var_ref(s, n, int_div=False, start="zero"):
    """VAR (L21-L28) from numpy and study 1's ``math_sum``, the recursion in a plain loop."""
    s = np.asarray(s, np.float64)
    s1 = I.hist(s, 1)
    with np.errstate(invalid="ignore"):
        up = np.where(s > s1, s - s1, 0.0)
        dn = np.where(s < s1, s1 - s, 0.0)
    v_ud, v_dd = I.math_sum(up, 9), I.math_sum(dn, 9)
    with np.errstate(invalid="ignore", divide="ignore"):
        cmo = (v_ud - v_dd) / (v_ud + v_dd)
    cmo = np.where(np.isnan(cmo), 0.0, cmo)
    valpha = 2 // (n + 1) if int_div else 2 / (n + 1)
    out = np.empty(s.size)
    for t in range(s.size):
        a = valpha * abs(cmo[t])
        prev = (0.0 if start == "zero" else s[t]) if t == 0 else out[t - 1]
        out[t] = a * s[t] + (1 - a) * prev
    return out


def wwma_ref(s, n, int_div=False, start="zero"):
    s = np.asarray(s, np.float64)
    w = 1 // n if int_div else 1 / n
    out = np.empty(s.size)
    for t in range(s.size):
        prev = (0.0 if start == "zero" else s[t]) if t == 0 else out[t - 1]
        out[t] = w * s[t] + (1 - w) * prev
    return out


def tsf_ref(s, n):
    """TSF (L35-L38) vectorised over the bars, the sums in the oracle's documented order (oldest first)."""
    s = np.asarray(s, np.float64)
    out = np.full(s.size, nan)
    if s.size < n:
        return out
    win = sliding_window_view(s, n)                      # win[k, j] = s[k + j]: j = 0 the oldest, n - 1 this bar
    sx, sy, sxy, sxx = 0.0, np.zeros(win.shape[0]), np.zeros(win.shape[0]), 0.0
    for j in range(n):
        y = win[:, j]
        sx = sx + j
        sy = sy + y
        sxy = sxy + j * y
        sxx = sxx + j * j
    slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    icpt = (sy - slope * sx) / n
    lrc, lrc1 = icpt + slope * (n - 1 - 0), icpt + slope * (n - 1 - 1)
    out[n - 1:] = lrc + (lrc - lrc1)
    return out


def average(s, mav, n, ema_seed="first"):
    """The average of L39-L74 from study 1's helpers and the references above."""
    if mav == "SMA":
        return I.sma(s, n)
    if mav == "EMA":
        return I.ema(s, n, ema_seed)
    if mav == "WMA":
        return I.wma(s, n)
    if mav == "TMA":
        return I.sma(I.sma(s, math.ceil(n / 2)), math.floor(n / 2) + 1)
    if mav == "VAR":
        return var_ref(s, n)
    if mav == "WWMA":
        return wwma_ref(s, n)
    if mav == "ZLEMA":
        return I.ema(s + (s - I.hist(s, n // 2)), n, ema_seed)
    return tsf_ref(s, n)


def reference(o, h, l, c, periods=10, multiplier=3.0, mav="EMA", length=10, change_atr=True, normalize=False,
              ema_seed="first"):
    """An independent formulation of every key: study 1's helpers for the ATR and the average, the spec's section 3
    steps 3-8 as one plain loop over numpy arrays, study 1's crosses for the events."""
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    n = c.size
    s = (h + l) / 2
    out = {k: np.full(n, nan) for k in FLOATS}
    out["atr2"] = I.sma(tr_false(h, l, c), periods)
    out["atr"] = I.atr(h, l, c, periods) if change_atr else out["atr2"].copy()
    out["mavg"] = m = average(s, mav, length, ema_seed)
    a = out["atr"]
    d = np.ones(n, np.int8)
    ls = ss = nan
    di = 1
    for t in range(n):
        off = multiplier * a[t] / c[t] if normalize else multiplier * a[t]
        lraw, sraw = m[t] - off, m[t] + off
        lp = lraw if math.isnan(ls) else ls
        sp = sraw if math.isnan(ss) else ss
        ls = max(lraw, lp) if m[t] > lp else lraw
        ss = min(sraw, sp) if m[t] < sp else sraw
        if di == -1 and m[t] > sp:
            di = 1
        elif di == 1 and m[t] < lp:
            di = -1
        out["long_stop_prev"][t], out["short_stop_prev"][t] = lp, sp
        out["long_stop"][t], out["short_stop"][t] = ls, ss
        d[t] = di
        out["pmax"][t] = ls if di == 1 else ss
    out["dir"] = d
    p = out["pmax"]
    if np.all(np.isnan(p)):
        z = np.zeros(n, bool)
        out["buy"], out["sell"], out["buy_price"], out["sell_price"] = z, z.copy(), z.copy(), z.copy()
    else:
        out["buy"], out["sell"] = I.crossover(m, p), I.crossunder(m, p)
        out["buy_price"], out["sell_price"] = I.crossover(s, p), I.crossunder(s, p)
    out["cross"] = out["buy"] | out["sell"]
    out["cross_price"] = out["buy_price"] | out["sell_price"]
    out["flip"] = np.r_[0, (d[1:].astype(np.int64) - d[:-1]) // 2].astype(np.int8) if n else np.zeros(0, np.int8)
    return {k: out[k] for k in O.KEYS}


def check_values(r, o, h, l, c, periods=10, multiplier=3.0):
    """The contract's NaN map and the script's relations, for the default average (the EMA, from bar 0)."""
    n = len(c)
    assert tuple(r) == O.KEYS and all(len(v) == n for v in r.values())
    t = np.arange(n)
    p = periods
    fb = p - 1                                                  # the first bar with bands
    assert np.all(np.isnan(r["atr2"][t < p])) and np.all(np.isfinite(r["atr2"][t >= p]))
    assert np.all(np.isnan(r["atr"][t < fb])) and np.all(r["atr"][t >= fb] > 0)
    assert np.all(np.isfinite(r["mavg"]))
    for k in BANDS:
        assert np.all(np.isnan(r[k][t < fb])) and np.all(np.isfinite(r[k][t >= fb])), k
    d, m, a = r["dir"], r["mavg"], r["atr"]
    assert set(np.unique(d).tolist()) <= {-1, 1} and np.all(d[:fb + 1] == 1)
    assert same(r["pmax"], np.where(d == 1, r["long_stop"], r["short_stop"]))
    lraw, sraw = m - multiplier * a, m + multiplier * a
    lp, sp = r["long_stop_prev"], r["short_stop_prev"]
    if n > fb:                                                  # L76 / L79: the raw band on the first band bar
        assert lp[fb] == lraw[fb] and sp[fb] == sraw[fb]
        assert same(lp[fb + 1:], r["long_stop"][fb:-1]) and same(sp[fb + 1:], r["short_stop"][fb:-1])
    with np.errstate(invalid="ignore"):                         # L77 / L80: the ratchet
        assert same(r["long_stop"], np.where(m > lp, np.maximum(lraw, lp), lraw))
        assert same(r["short_stop"], np.where(m < sp, np.minimum(sraw, sp), sraw))
        d1 = np.r_[1, d[:-1]]                                   # L81-L83: the direction
        want = np.where((d1 == -1) & (m > sp), 1, np.where((d1 == 1) & (m < lp), -1, d1)).astype(np.int8)
    assert same(d, want)
    on = t >= fb                                                # invariant I1
    assert np.all(r["pmax"][on & (d == 1)] < m[on & (d == 1)])
    assert np.all(r["pmax"][on & (d == -1)] > m[on & (d == -1)])
    assert same(r["flip"], np.r_[0, (d[1:].astype(np.int64) - d[:-1]) // 2].astype(np.int8))
    assert same(r["buy"], r["flip"] == 1) and same(r["sell"], r["flip"] == -1)
    if n > fb:
        assert same(r["buy"], I.crossover(m, r["pmax"])) and same(r["sell"], I.crossunder(m, r["pmax"]))
        s = (h + l) / 2
        assert same(r["buy_price"], I.crossover(s, r["pmax"])) and same(r["sell_price"], I.crossunder(s, r["pmax"]))
    assert same(r["cross"], r["buy"] | r["sell"]) and same(r["cross_price"], r["buy_price"] | r["sell_price"])
    assert not np.any(r["cross"][:fb + 1]) and not np.any(r["cross_price"][:fb + 1])
    sides = r["flip"][r["flip"] != 0]
    if sides.size:                                              # the labels alternate; the first is a sell
        assert sides[0] == -1 and np.all(sides[1:] != sides[:-1])


def segment_closed_form(r, multiplier=3.0):
    """long_stop(t) = the max of the raw lower bands since the last reset (a bar where MAvg <= long_stop_prev, or the
    first band bar), short_stop(t) the min of the raw upper bands since its last reset (MAvg >= short_stop_prev)."""
    m, a = r["mavg"], r["atr"]
    lraw, sraw = m - multiplier * a, m + multiplier * a
    fb = first_value(r["pmax"])
    want_l, want_s = np.full(len(m), nan), np.full(len(m), nan)
    rl = rs = fb
    for t in range(fb, len(m)):
        if t == fb or not m[t] > r["long_stop_prev"][t]:
            rl = t
        if t == fb or not m[t] < r["short_stop_prev"][t]:
            rs = t
        want_l[t] = np.max(lraw[rl:t + 1])
        want_s[t] = np.min(sraw[rs:t + 1])
    return want_l, want_s


# ───────────────────────────── 0. the contract ─────────────────────────────

INPUTS = dict(src="hl2", periods=10, multiplier=3.0, mav="EMA", length=10, change_atr=True, normalize=False)


def test_contract_keys_dtypes_and_signature():
    sig = inspect.signature(O.pmax)
    params = list(sig.parameters)
    assert params[:5] == ["o", "h", "l", "c", "v"] and sig.parameters["v"].default is None
    assert params[5:12] == list(INPUTS)
    assert params[12:] == list(O.READINGS)                      # every reading is a keyword, in READINGS' order
    for k in params[5:]:
        assert sig.parameters[k].kind is inspect.Parameter.KEYWORD_ONLY, k
    for k, v in INPUTS.items():
        assert sig.parameters[k].default == v and type(sig.parameters[k].default) is type(v), k
    for k, vals in O.READINGS.items():                          # the default is the script's reading, listed first
        d = sig.parameters[k].default
        assert d == vals[0] and type(d) is type(vals[0]), k
    assert O.KEYS == ("atr2", "atr", "mavg", "long_stop", "short_stop", "long_stop_prev", "short_stop_prev", "dir",
                      "pmax", "buy", "sell", "cross", "buy_price", "sell_price", "cross_price", "flip")
    r = O.pmax(*walk(300, 1))
    assert tuple(r) == O.KEYS
    for k in FLOATS:
        assert r[k].dtype == np.float64 and r[k].shape == (300,), k
    for k in INTS:
        assert r[k].dtype == np.int8 and r[k].shape == (300,), k
    for k in BOOLS:
        assert r[k].dtype == np.bool_ and r[k].shape == (300,), k
    assert set(O.BAND_KEYS) == (set(O.KEYS) - {"atr2"}) | {"long_raw", "short_raw"}


def test_inputs_refused_and_left_alone():
    o, h, l, c = walk(120, 3)
    keep = [x.copy() for x in (o, h, l, c)]
    O.pmax(o, h, l, c)
    O.pmax(o, h, l, c, mav="VAR", normalize=True, precision=2)
    assert all(same(a, b) for a, b in zip(keep, (o, h, l, c)))
    bad = c.copy()
    bad[50] = nan
    refused = [
        ((o, h, l, bad), {}), ((o, h, l, c[:-1]), {}), ((o, h, l, np.c_[c, c]), {}),
        ((o, h, l, c), dict(v=np.ones(5))),
        ((o, h, l, c), dict(periods=0)), ((o, h, l, c), dict(periods=1.5)), ((o, h, l, c), dict(periods=True)),
        ((o, h, l, c), dict(periods="10")), ((o, h, l, c), dict(length=0)), ((o, h, l, c), dict(length=2.5)),
        ((o, h, l, c), dict(multiplier=nan)), ((o, h, l, c), dict(multiplier=math.inf)),
        ((o, h, l, c), dict(multiplier="3")), ((o, h, l, c), dict(multiplier=True)),
        ((o, h, l, c), dict(mav="HMA")), ((o, h, l, c), dict(mav="ema")), ((o, h, l, c), dict(src="HL2")),
        ((o, h, l, c), dict(src="hl3")), ((o, h, l, c), dict(change_atr=1)), ((o, h, l, c), dict(normalize="no")),
        ((o, h, l, c), dict(prev_band="Final")), ((o, h, l, c), dict(ratchet_ref="close")),
        ((o, h, l, c), dict(ratchet_strict=1)), ((o, h, l, c), dict(flip_band="previous")),
        ((o, h, l, c), dict(dir_start=True)), ((o, h, l, c), dict(dir_start=2)), ((o, h, l, c), dict(cross_na=0)),
        ((o, h, l, c), dict(price_src="hl2")), ((o, h, l, c), dict(ema_seed="SMA")), ((o, h, l, c), dict(atr_tr=True)),
        ((o, h, l, c), dict(sma_tr="na")), ((o, h, l, c), dict(int_div=1)), ((o, h, l, c), dict(ma_start=0)),
        ((o, h, l, c), dict(precision=-1)), ((o, h, l, c), dict(precision=2.0)), ((o, h, l, c), dict(precision=True)),
        ((o, h, l, c), dict(dir_up=True)), ((o, h, l, c), dict(dir_up=0)),
        ((o, h, l, c), dict(mav="TSF", length=1)), ((o, h, l, c), dict(mav="TMA", length=1, int_div=True)),
    ]
    for args, kw in refused:
        with pytest.raises(ValueError):
            O.pmax(*args, **kw)
    zero = c.copy()
    zero[7] = 0.0
    O.pmax(o, np.maximum(h, 0.0), np.minimum(l, 0.0), zero)              # a zero close is fine without normalize
    with pytest.raises(ValueError):
        O.pmax(o, np.maximum(h, 0.0), np.minimum(l, 0.0), zero, normalize=True)
    with pytest.raises(TypeError):
        O.pmax(o, h, l, c, None, "hl2")                                  # the inputs are keywords only
    with pytest.raises(TypeError):
        O.pmax(o, h, l, c, showsupport=True)                             # display inputs are not accepted
    assert all(len(v) == 0 for v in O.pmax([], [], [], []).values())
    one = O.pmax([1.0], [2.0], [0.5], [1.5])
    assert one["mavg"][0] == 1.25 and np.isnan(one["atr"][0]) and one["dir"][0] == 1 and not one["cross"][0]
    with pytest.raises(ValueError):
        O.bands([1.0, 2.0], [1.0])
    with pytest.raises(ValueError):
        O.bands(H1_MAVG, [1.0] * 6, ema_seed="sma")                      # not a band reading
    with pytest.raises(ValueError):
        O.bands(H1_MAVG, [1.0] * 6, normalize=True)                      # normalize needs the closes


def test_volume_is_never_read():
    o, h, l, c = walk(400, 4)
    r = O.pmax(o, h, l, c)
    rng = np.random.default_rng(0)
    for v in (rng.uniform(0, 1e6, 400), np.zeros(400), np.full(400, nan)):
        assert same_all(O.pmax(o, h, l, c, v=v), r)


def test_sources():
    """L8: with mav "SMA" and length 1 the average is the source itself, bit for bit."""
    o, h, l, c = walk(200, 5)
    want = {"hl2": (h + l) / 2, "open": o, "high": h, "low": l, "close": c, "hlc3": (h + l + c) / 3,
            "ohlc4": (o + h + l + c) / 4}
    assert set(want) == set(O.SOURCES)
    for name, x in want.items():
        assert same(O.pmax(o, h, l, c, src=name, mav="SMA", length=1)["mavg"], x), name
    assert same(O.pmax(o, h, l, c)["mavg"], I.ema((h + l) / 2, 10))      # the default source is hl2


# ───────────────────────────── 1. the built-ins against study 1's helpers ─────────────────────────────

@pytest.mark.parametrize("periods", [1, 2, 3, 10, 50])
def test_atr_and_atr2_equal_study1_helpers(periods):
    o, h, l, c = walk(400, 6)
    r = O.pmax(o, h, l, c, periods=periods)
    assert same(r["atr"], I.atr(h, l, c, periods))
    assert same(r["atr2"], I.sma(tr_false(h, l, c), periods))
    assert first_value(r["atr"]) == periods - 1 and first_value(r["atr2"]) == periods
    r2 = O.pmax(o, h, l, c, periods=periods, change_atr=False)
    assert same(r2["atr"], r["atr2"]) and same(r2["atr2"], r["atr2"])


@pytest.mark.parametrize("length", [1, 2, 3, 9, 10, 20])
def test_averages_equal_study1_helpers(length):
    o, h, l, c = walk(500, 7)
    s = (h + l) / 2
    for mav in O.MA_TYPES:
        if mav == "TSF" and length < 2:
            continue
        for seed in ("first", "sma"):
            got = O.pmax(o, h, l, c, mav=mav, length=length, ema_seed=seed)["mavg"]
            assert same(got, average(s, mav, length, seed)), (mav, seed)
    assert first_value(O.pmax(o, h, l, c, length=length, ema_seed="sma")["mavg"]) == length - 1
    if length >= 2:                                             # TSF: the line through the window, one bar ahead
        got = O.pmax(o, h, l, c, mav="TSF", length=length)["mavg"]
        want = np.full(500, nan)
        x = np.arange(length, dtype=np.float64)
        for t in range(length - 1, 500):
            slope, icpt = np.polyfit(x, s[t - length + 1:t + 1], 1)
            want[t] = icpt + slope * length
        assert np.allclose(got, want, rtol=0, atol=1e-9 * 1500, equal_nan=True)
        assert first_value(got) == length - 1


def test_crosses_equal_study1_helpers():
    o, h, l, c = walk(3000, 8)
    r = O.pmax(o, h, l, c)
    s = (h + l) / 2
    assert same(r["buy"], I.crossover(r["mavg"], r["pmax"])) and same(r["sell"], I.crossunder(r["mavg"], r["pmax"]))
    assert same(r["buy_price"], I.crossover(s, r["pmax"])) and same(r["sell_price"], I.crossunder(s, r["pmax"]))
    assert same(r["cross"], I.cross(r["mavg"], r["pmax"])) and same(r["cross_price"], I.cross(s, r["pmax"]))
    assert r["cross"].sum() >= 10 and r["cross_price"].sum() > r["cross"].sum()


def test_call_sites_on_their_own():
    site = O.Sma(3)
    got = [site(x) for x in (1.0, 2.0, 3.0, 4.0)]
    assert math.isnan(got[0]) and math.isnan(got[1])
    assert got[2] == 0.0 + 3.0 / 3 + 2.0 / 3 + 1.0 / 3 and got[3] == 0.0 + 4.0 / 3 + 3.0 / 3 + 2.0 / 3
    site = O.Wma(3)
    got = [site(x) for x in (1.0, 2.0, 3.0)]
    assert got[2] == (0.0 + 3.0 * 9 + 2.0 * 6 + 1.0 * 3) / 18                 # weights 9, 6, 3 newest first
    site = O.Ema(3)                                                          # alpha = 0.5, exact
    assert [site(x) for x in (10.0, 20.0, 40.0)] == [10.0, 15.0, 27.5]
    site = O.Ema(3, "sma")
    got = [site(x) for x in (10.0, 20.0, 30.0, 40.0)]
    assert math.isnan(got[0]) and math.isnan(got[1])
    assert got[2] == 0.0 + 30.0 / 3 + 20.0 / 3 + 10.0 / 3 and got[3] == 0.5 * 40.0 + 0.5 * got[2]
    site = O.Ema(3)
    assert [math.isnan(site(x)) for x in (nan, nan)] == [True, True] and site(7.0) == 7.0      # leading na
    site = O.Rma(2)
    got = [site(x) for x in (4.0, 6.0, 8.0)]
    assert math.isnan(got[0]) and got[1] == 5.0 and got[2] == 6.5
    site = O.Atr(2)
    a0 = site(110.0, 90.0, nan, nan)
    assert math.isnan(a0) and site.tr == 20.0                                 # bar 0: high - low
    assert site(112.0, 109.0, 110.0, 100.0) == 16.0 and site.tr == 12.0       # max(3, |112 - 100|, |109 - 100|)
    var = O.Atr(2, tr="var")
    assert math.isnan(var(110.0, 90.0, nan, nan)) and math.isnan(var.tr)      # v4's variable tr: na on bar 0
    site = O.Sum(3)
    got = [site(x) for x in (1.0, 2.0, 3.0, 4.0)]
    assert math.isnan(got[1]) and got[2:] == [6.0, 9.0]
    lr0, lr1 = O.Linreg(3, 0), O.Linreg(3, 1)
    for y in (1.0, 2.0):
        lr0(y)
        lr1(y)
    v0, v1 = lr0(4.0), lr1(4.0)                                              # slope 1.5, intercept 2.5 / 3
    assert v0 == pytest.approx(2.5 / 3 + 3.0, abs=1e-12) and v1 == pytest.approx(2.5 / 3 + 1.5, abs=1e-12)
    with pytest.raises(ValueError):
        O.Linreg(1, 0)
    assert (O.MovingAverage("TMA", 10).inner.n, O.MovingAverage("TMA", 10).outer.n) == (5, 6)
    assert (O.MovingAverage("TMA", 9).inner.n, O.MovingAverage("TMA", 9).outer.n) == (5, 5)
    assert (O.MovingAverage("TMA", 9, int_div=True).inner.n, O.MovingAverage("TMA", 9, int_div=True).outer.n) == (4, 5)
    for n, lag in ((10, 5), (9, 4), (2, 1), (1, 0)):
        assert O.MovingAverage("ZLEMA", n).lag == lag and O.MovingAverage("ZLEMA", n, int_div=True).lag == lag
    assert O.pine_round(4.5) == 5 and O.pine_round(5.0) == 5 and O.pine_round(0.5) == 1    # ties round up
    assert math.isnan(O.pine_max(1.0, nan)) and math.isnan(O.pine_min(nan, 1.0)) and O.nz(nan, 3.0) == 3.0


# ───────────────────────────── 2. the traps (spec section 8) ─────────────────────────────

def test_trap01_previous_band_is_the_final_band():
    """The previous longStop is the previous bar's FINAL band. H1, bar 3: the final band of bar 2 is 98.0 (its ratchet
    held), its raw band 96.5; 97.9 < 98.0 flips the direction, 97.9 > 96.5 would not."""
    r = O.bands(H1_MAVG, [1.0] * 6)
    assert r["long_raw"][2] == 96.5 and r["long_stop"][2] == 98.0
    assert r["long_stop_prev"][3] == 98.0 and r["sell"][3] and r["dir"][3] == -1
    alt = O.bands(H1_MAVG, [1.0] * 6, prev_band="raw")
    assert alt["long_stop_prev"][3] == 96.5 and not alt["sell"][3] and alt["dir"][3] == 1
    assert alt["long_stop"][3] == 96.5                                          # 97.9 > 96.5: max(94.9, 96.5)
    # under the raw reading a flip needs the average to move more than 3 ATR in one bar (hl2 16.5 ATR away from it):
    # on a walk only a few of its big gaps do that (on our bars none does)
    o, h, l, c = walk(3000, 9)
    base, raw = O.pmax(o, h, l, c), O.pmax(o, h, l, c, prev_band="raw")
    assert len(O.flips(base)) > 10 and len(O.flips(raw)) < len(O.flips(base)) / 5
    m, a = raw["mavg"], raw["atr"]
    for t, side, _ in O.flips(raw):
        assert (m[t] < m[t - 1] - 3.0 * a[t - 1]) if side == -1 else (m[t] > m[t - 1] + 3.0 * a[t - 1]), t
    assert same(raw["long_stop_prev"][10:], m[9:-1] - 3.0 * a[9:-1])


def test_trap02_ratchet_tests_the_current_average():
    """L77 tests the CURRENT average against the previous band. H1, bar 3: MAvg 97.9 is below the band 98.0, so the
    band resets to 94.9, although the previous average (99.5) and a previous close of 99.0 were above it."""
    close = [100.0, 101.0, 99.0, 97.0, 99.5, 101.0]
    r = O.bands(H1_MAVG, [1.0] * 6, close=close)
    assert r["long_stop"][3] == 97.9 - 3.0 and r["long_stop_prev"][4] == 97.9 - 3.0
    for ref in ("mavg1", "close1"):
        alt = O.bands(H1_MAVG, [1.0] * 6, close=close, ratchet_ref=ref)
        assert alt["long_stop"][3] == 98.0 and alt["long_stop_prev"][4] == 98.0, ref    # the band holds
        assert alt["sell"][3] and alt["pmax"][3] == r["pmax"][3], ref                    # (the line is the short band)
    # the classic test on a walk: the band resets whenever a close falls below it, so the average rarely crosses it
    o, h, l, c = walk(3000, 10)
    assert len(O.flips(O.pmax(o, h, l, c, ratchet_ref="close1"))) < len(O.flips(O.pmax(o, h, l, c))) / 3


def test_trap03_flip_tests_the_previous_bands():
    """L83 reads the previous bar's bands. H1, bar 3: 97.9 < long_stop_prev 98.0 sells although this bar's band is
    94.9; bar 5: 101.5 > short_stop_prev 100.9 buys although this bar's band is 104.5. Against this bar's ratcheted
    bands the direction can never move (the long band is below the average whatever the ratchet did)."""
    r = O.bands(H1_MAVG, [1.0] * 6)
    assert r["long_stop"][3] == 97.9 - 3.0 < 97.9 < r["long_stop_prev"][3] and r["sell"][3]
    assert r["short_stop"][5] == 101.5 + 3.0 > 101.5 > r["short_stop_prev"][5] and r["buy"][5]
    alt = O.bands(H1_MAVG, [1.0] * 6, flip_band="current")
    assert np.all(alt["dir"] == 1) and not alt["cross"].any()
    o, h, l, c = walk(3000, 11)
    alt = O.pmax(o, h, l, c, flip_band="current")
    assert np.all(alt["dir"] == 1) and same(alt["pmax"], alt["long_stop"]) and not alt["cross"].any()


def test_trap04_direction_starts_up():
    """L81-L82: 1 on bar 0 and through the warm-up; bar 9 (the first line) has dir 1 and no label. A start at 0 (or
    na) never moves and plots the short band on every bar; a start at -1 changes the warm-up only."""
    o, h, l, c = walk(2000, 12)
    r = O.pmax(o, h, l, c)
    assert np.all(r["dir"][:10] == 1) and first_value(r["pmax"]) == 9 and not r["cross"][9]
    assert O.flips(r)[0][1] == -1                                              # the first flip is a sell
    zero = O.pmax(o, h, l, c, dir_start=0)
    assert np.all(zero["dir"] == 0) and np.all(zero["flip"] == 0) and not zero["cross"].any()
    assert same(zero["pmax"], zero["short_stop"]) and same(zero["short_stop"], r["short_stop"])
    down = O.pmax(o, h, l, c, dir_start=-1)
    assert np.all(down["dir"][:10] == -1) and O.flips(down)[0][1] == 1         # starting down, the first flip is up
    # the bands do not depend on the direction, so the two runs merge for good at the first bar where the directions
    # agree (the start-down run's first buy, or the script's first sell), and every key agrees from the bar after
    t0 = int(np.flatnonzero(down["dir"] == r["dir"])[0])
    assert down["buy"][t0] or r["sell"][t0]
    assert same_all({k: v[t0 + 1:] for k, v in down.items()}, {k: v[t0 + 1:] for k, v in r.items()})
    for k in ("atr2", "atr", "mavg", "long_stop", "short_stop", "long_stop_prev", "short_stop_prev"):
        assert same(down[k], r[k]), k


def test_trap05_labels_are_the_flips():
    """Invariant I1: the labels are the direction flips on every bar, there is none on the first line bar, and they
    alternate. ``cross_na=True`` (the previous bar's half passes on na) adds a label on bar 9 and changes nothing
    else."""
    for seed, p0, vol in ((13, 1500.0, 2.0), (14, 30000.0, 100.0)):
        o, h, l, c = walk(5000, seed, p0, vol)
        r = O.pmax(o, h, l, c)
        check_values(r, o, h, l, c)
        alt = O.pmax(o, h, l, c, cross_na=True)
        assert alt["buy"][9] and alt["cross"][9] and not alt["sell"][9]       # dir 1 at bar 9: MAvg above PMax
        s = (h + l) / 2
        assert alt["buy_price"][9] == (s[9] > r["pmax"][9]) and alt["sell_price"][9] == (s[9] < r["pmax"][9])
        for k in O.KEYS:
            assert same(alt[k][10:], r[k][10:]) and same(alt[k][:9], r[k][:9]), k


def test_trap06_source_is_hl2():
    """H2: the average and the price crosses read hl2. A bar from 100 to 120 that closes at 101 (hl2 110) moves the
    EMA by alpha * (110 - 100), not by alpha * (101 - 100)."""
    o, h, l, c = flat_then(30, [(100.0, 120.0, 100.0, 101.0)])
    r = O.pmax(o, h, l, c)
    m29 = r["mavg"][29]
    assert m29 == 100.0 and r["mavg"][30] == ALPHA * 110.0 + (1 - ALPHA) * m29
    assert r["mavg"][30] != ALPHA * 101.0 + (1 - ALPHA) * m29
    assert r["mavg"][30] - m29 == pytest.approx(ALPHA * 10.0, rel=1e-12)
    close = O.pmax(o, h, l, c, src="close")
    assert close["mavg"][30] == ALPHA * 101.0 + (1 - ALPHA) * close["mavg"][29]
    # the price crosses compare hl2 with the line; the close (reading 8) gives other events
    o, h, l, c = walk(3000, 15)
    r = O.pmax(o, h, l, c)
    assert same(r["buy_price"], I.crossover((h + l) / 2, r["pmax"]))
    alt = O.pmax(o, h, l, c, price_src="close")
    assert same(alt["buy_price"], I.crossover(c, r["pmax"])) and same(alt["sell_price"], I.crossunder(c, r["pmax"]))
    assert changed(r, alt) == ["buy_price", "sell_price", "cross_price"]


def test_trap07_ema_seed_is_the_first_value():
    """``pine_ema``: the first value starts it (bar 0 = hl2 of bar 0). The SMA seed (na until bar 9, then the mean of
    hl2 0..9) differs by a gap that shrinks by (1 - alpha) = 9/11 a bar: below 1e-8 of its bar-9 size after 92 bars."""
    o, h, l, c = walk(400, 16)
    s = (h + l) / 2
    r = O.pmax(o, h, l, c)
    assert r["mavg"][0] == s[0] and r["mavg"][1] == ALPHA * s[1] + (1 - ALPHA) * s[0]
    alt = O.pmax(o, h, l, c, ema_seed="sma")
    assert np.all(np.isnan(alt["mavg"][:9])) and alt["mavg"][9] == I.sma(s, 10)[9]
    assert alt["mavg"][10] == ALPHA * s[10] + (1 - ALPHA) * alt["mavg"][9]
    gap = np.abs(alt["mavg"] - r["mavg"])
    assert gap[9] > 0
    ratio = gap[10:40] / gap[9:39]
    assert np.allclose(ratio, 9 / 11, rtol=1e-6)
    assert gap[9 + 92] <= 1e-8 * gap[9] < gap[9 + 90]
    assert (9 / 11) ** 92 < 1e-8 < (9 / 11) ** 91
    # the bands follow the average; both seeds share their first line bar (the ATR's, bar 9)
    assert first_value(alt["pmax"]) == first_value(r["pmax"]) == 9


def test_trap08_atr_is_wilder_of_tr_true():
    """H3: TR(0) = high - low; ATR(9) = the mean of TR(0..9) (reference order); ATR(10) = 0.1 TR(10) + 0.9 ATR(9).
    Bar 0 spans 90-110 (TR 20), every later bar 95-105 around a close of 100 (TR 10), so the sums are exact."""
    o, h, l, c = from_tr([20.0] + [10.0] * 29)
    r = O.pmax(o, h, l, c)
    a = r["atr"]
    assert np.all(np.isnan(a[:9])) and a[9] == 11.0                       # (20 + 9 x 10) / 10
    assert a[10] == (1 / 10) * 10.0 + (1 - 1 / 10) * 11.0 and a[10] == pytest.approx(10.9, abs=1e-12)
    # atr2 (L19) averages the variable tr, na on bar 0: first value at bar 10, the mean of TR(1..10) = 10
    assert np.all(np.isnan(r["atr2"][:10])) and np.all(r["atr2"][10:] == 10.0)
    sma = O.pmax(o, h, l, c, change_atr=False)
    assert same(sma["atr"], r["atr2"]) and first_value(sma["pmax"]) == 10
    # reading 10: the RMA of the variable tr starts at bar 10 with the mean of TR(1..10)
    var = O.pmax(o, h, l, c, atr_tr="var")
    assert np.all(np.isnan(var["atr"][:10])) and np.all(var["atr"][10:] == 10.0)
    # reading 11: atr2 of tr(true) starts at bar 9 with bar 0's range in it
    tru = O.pmax(o, h, l, c, sma_tr="true")
    assert tru["atr2"][9] == 11.0 and same(tru["atr"], r["atr"])            # no effect with change_atr true
    # a gap: after a close of 100 a bar 109-112 has TR max(3, |112 - 100|, |109 - 100|) = 12
    o2, h2, l2, c2 = flat_then(12, [(110.0, 112.0, 109.0, 111.0)], w=5.0)
    r2 = O.pmax(o2, h2, l2, c2)
    assert r2["atr"][12] == (1 / 10) * 12.0 + (1 - 1 / 10) * r2["atr"][11]


def test_trap09_normalize_is_literal():
    """With Normalize the offset is (3 x ATR) / close: here 3 x 1 / 50 = 0.06 below an average of 100, not 6."""
    close = [50.0] * 6
    r = O.bands(H1_MAVG, [1.0] * 6, close=close, normalize=True)
    assert r["long_raw"][0] == 100.0 - 3.0 * 1.0 / 50.0 and r["short_raw"][0] == 100.0 + 3.0 * 1.0 / 50.0
    assert r["long_raw"][0] == pytest.approx(99.94, abs=1e-12)
    fix = O.bands(H1_MAVG, [1.0] * 6, close=close, normalize=True, normalize_fix=True)
    assert fix["long_raw"][0] == 100.0 - 3.0 * 1.0 / 50.0 * 100.0 and fix["long_raw"][0] == pytest.approx(94.0)
    # on a walk the literal line hugs the average and flips far more often; the "fixed" one behaves like the default
    o, h, l, c = walk(3000, 17)
    base, nrm = O.pmax(o, h, l, c), O.pmax(o, h, l, c, normalize=True)
    assert np.nanmax(np.abs(nrm["mavg"] - nrm["pmax"])) < 0.05                # (3 x ATR) / close at most
    assert np.nanmedian(np.abs(base["mavg"] - base["pmax"])) > 1.0
    assert len(O.flips(nrm)) > 5 * len(O.flips(base))
    fixed = O.pmax(o, h, l, c, normalize=True, normalize_fix=True)
    assert abs(len(O.flips(fixed)) - len(O.flips(base))) <= max(3, len(O.flips(base)) // 5)
    assert same_all(O.pmax(o, h, l, c, normalize_fix=True), base)          # no effect without normalize


def test_trap10_division_of_input_integers():
    """v4 divides an input integer as a float: VAR's alpha 2 / 11, WWMA's 1 / 10, TMA's 5 and 6 (length 10) or 5 and
    5 (length 9). Integer division would make VAR and WWMA 0 and the odd TMA 4 and 5."""
    assert O.MovingAverage("VAR", 10).valpha == 2 / 11 and O.MovingAverage("VAR", 10, int_div=True).valpha == 0
    assert O.MovingAverage("WWMA", 10).wwalpha == 0.1 and O.MovingAverage("WWMA", 10, int_div=True).wwalpha == 0
    o, h, l, c = walk(800, 18)
    s = (h + l) / 2
    for mav in ("VAR", "WWMA"):
        alt = O.pmax(o, h, l, c, mav=mav, int_div=True)
        assert np.all(alt["mavg"] == 0.0) and not alt["cross"].any(), mav
        assert not np.all(O.pmax(o, h, l, c, mav=mav)["mavg"] == 0.0), mav
    tma9 = O.pmax(o, h, l, c, mav="TMA", length=9)
    alt9 = O.pmax(o, h, l, c, mav="TMA", length=9, int_div=True)
    assert same(tma9["mavg"], I.sma(I.sma(s, 5), 5)) and same(alt9["mavg"], I.sma(I.sma(s, 4), 5))
    assert first_value(tma9["mavg"]) == 8 and first_value(alt9["mavg"]) == 7
    for mav, n in (("TMA", 10), ("ZLEMA", 10), ("ZLEMA", 9), ("EMA", 10), ("SMA", 9)):
        assert same_all(O.pmax(o, h, l, c, mav=mav, length=n, int_div=True), O.pmax(o, h, l, c, mav=mav, length=n))


def test_trap11_var_and_wwma_start_from_zero():
    """The previous VAR and WWMA, na on bar 0, are read as 0 there: WWMA(0) = 0.1 hl2(0); VAR is 0 until its 9-bar
    sums exist (bars 0-7: the CMO is nz(na) = 0). Starting from price is reading 14's "price"."""
    o, h, l, c = walk(600, 19)
    s = (h + l) / 2
    ww = O.pmax(o, h, l, c, mav="WWMA")["mavg"]
    assert ww[0] == (1 / 10) * s[0] + (1 - 1 / 10) * 0.0 and ww[1] == 0.1 * s[1] + 0.9 * ww[0]
    var = O.pmax(o, h, l, c, mav="VAR")["mavg"]
    assert np.all(var[:8] == 0.0) and var[8] != 0.0
    for mav in ("VAR", "WWMA"):
        price = O.pmax(o, h, l, c, mav=mav, ma_start="price")["mavg"]
        assert same(price, var_ref(s, 10, start="price") if mav == "VAR" else wwma_ref(s, 10, start="price"))
        assert abs(price[0] - s[0]) <= 1e-12 * s[0]                          # starts at the price
        zero = O.pmax(o, h, l, c, mav=mav)["mavg"]
        assert abs(zero[20] - price[20]) > 1.0                               # the start still matters 20 bars on
    for mav in ("EMA", "SMA", "TMA", "ZLEMA"):
        assert same_all(O.pmax(o, h, l, c, mav=mav, ma_start="price"), O.pmax(o, h, l, c, mav=mav)), mav


def test_trap12_conditional_builtins_keep_consistent_memory():
    """``mav`` is constant, so the chosen getMA block runs on every bar: each average equals a fresh call site fed on
    every bar, and the choice changes neither ATR."""
    o, h, l, c = walk(500, 20)
    s = (h + l) / 2
    base = O.pmax(o, h, l, c)
    for mav in O.MA_TYPES:
        r = O.pmax(o, h, l, c, mav=mav)
        site = O.MovingAverage(mav, 10)
        assert same(r["mavg"], np.array([site(float(x)) for x in s])), mav
        assert same(r["atr"], base["atr"]) and same(r["atr2"], base["atr2"]), mav


def test_trap13_precision_is_display_only():
    """The declared precision of 2 only formats the status line: the values keep every bit. Reading 15 rounds them."""
    o, h, l, c = walk(2000, 21)
    r = O.pmax(o, h, l, c)
    assert np.mean(r["mavg"] != np.round(r["mavg"], 2)) > 0.99
    alt = O.pmax(o, h, l, c, precision=2)
    assert same(alt["mavg"], np.array([round(float(x), 2) for x in r["mavg"]]))
    fb = first_value(alt["pmax"])
    assert all(round(x, 2) == x for x in alt["pmax"][fb:].tolist())
    assert same(alt["atr"], r["atr"]) and not same(alt["pmax"], r["pmax"])


def test_trap14_plus_one_is_up():
    """+1 is up: the line under the average. ``ta.supertrend`` would say -1; reading 16 negates dir and flip only."""
    o, h, l, c = walk(3000, 22)
    r = O.pmax(o, h, l, c)
    up, dn = r["dir"] == 1, r["dir"] == -1
    fb = first_value(r["pmax"])
    assert np.all(r["pmax"][fb:][up[fb:]] < r["mavg"][fb:][up[fb:]]) and np.all(r["pmax"][dn] > r["mavg"][dn])
    assert same(r["pmax"][up], r["long_stop"][up]) and same(r["pmax"][dn], r["short_stop"][dn])
    alt = O.pmax(o, h, l, c, dir_up=-1)
    assert same(alt["dir"], (-r["dir"]).astype(np.int8)) and same(alt["flip"], (-r["flip"]).astype(np.int8))
    assert changed(r, alt) == ["dir", "flip"]


def test_trap15_no_other_timeframe():
    """The empty resolution (L7): the bars given are the timeframe. Nothing reads a later bar: changing every bar after
    T changes no value up to T."""
    o, h, l, c = walk(800, 23)
    r = O.pmax(o, h, l, c)
    T = 500
    o2, h2, l2, c2 = (x.copy() for x in (o, h, l, c))
    c2[T + 1:] *= 1.3
    h2[T + 1:] = np.maximum(h2[T + 1:] * 1.3, c2[T + 1:])
    l2[T + 1:] = np.minimum(l2[T + 1:] * 0.7, c2[T + 1:])
    other = O.pmax(o2, h2, l2, c2)
    assert all(same(other[k][:T + 1], r[k][:T + 1]) for k in O.KEYS)
    assert "resolution" not in inspect.signature(O.pmax).parameters


# ───────────────────────────── 3. the hand tests H1, H4, H5 (H2: trap 6, H3: trap 8) ─────────────────────────────

def test_h1_bands_and_direction_table():
    """The spec's table, row by row (multiplier 3, ATR 1.0 on every bar, Normalize false, dir starting at 1)."""
    r = O.bands(H1_MAVG, [1.0] * 6)
    m3, m5 = 97.9, 101.5
    want = {
        "mavg": [100.0, 101.0, 99.5, m3, 99.0, m5],
        "long_raw": [97.0, 98.0, 96.5, m3 - 3.0, 96.0, m5 - 3.0],
        "long_stop_prev": [97.0, 97.0, 98.0, 98.0, m3 - 3.0, 96.0],
        "long_stop": [97.0, 98.0, 98.0, m3 - 3.0, 96.0, m5 - 3.0],
        "short_raw": [103.0, 104.0, 102.5, m3 + 3.0, 102.0, m5 + 3.0],
        "short_stop_prev": [103.0, 103.0, 103.0, 102.5, m3 + 3.0, m3 + 3.0],
        "short_stop": [103.0, 103.0, 102.5, m3 + 3.0, m3 + 3.0, m5 + 3.0],
        "pmax": [97.0, 98.0, 98.0, m3 + 3.0, m3 + 3.0, m5 - 3.0],
    }
    for k, v in want.items():
        assert r[k].tolist() == v, k
    assert m3 - 3.0 == 94.9 and m3 + 3.0 == 100.9 and m5 - 3.0 == 98.5           # the decimals float64 prints
    assert r["dir"].tolist() == [1, 1, 1, -1, -1, 1]
    assert r["sell"].tolist() == [False, False, False, True, False, False]
    assert r["buy"].tolist() == [False, False, False, False, False, True]
    assert r["flip"].tolist() == [0, 0, 0, -1, 0, 1] and r["cross"].tolist() == [False] * 3 + [True, False, True]
    assert not r["cross_price"].any()                                            # no src given: na, no price cross


def test_h4_invariant_on_long_walks():
    """Labels equal flips on every bar of long random walks, none on the first line bar; they alternate."""
    for seed, p0, vol, grid in ((24, 1500.0, 2.0, None), (25, 30000.0, 100.0, None), (26, 1500.0, 2.0, 0.01)):
        o, h, l, c = walk(20000, seed, p0, vol, grid)
        r = O.pmax(o, h, l, c)
        check_values(r, o, h, l, c)
        assert len(O.flips(r)) > 100


def test_h5_first_line_bar():
    """The first bar with a line is bar 9 at the defaults (the ATR's first bar; the EMA exists from bar 0) and dir is
    1 there; in general the later of the ATR's and the average's first bars."""
    o, h, l, c = walk(300, 27)
    r = O.pmax(o, h, l, c)
    assert first_value(r["pmax"]) == 9 and r["dir"][9] == 1 and not r["cross"][9] and not r["cross_price"][9]
    for kw, fb in ((dict(periods=1), 0), (dict(periods=14), 13), (dict(mav="SMA", length=20), 19),
                   (dict(mav="VAR"), 9), (dict(mav="ZLEMA", length=30), 15), (dict(change_atr=False), 10),
                   (dict(ema_seed="sma", length=30), 29), (dict(mav="TMA", length=9, int_div=True, periods=2), 7)):
        q = O.pmax(o, h, l, c, **kw)
        assert first_value(q["pmax"]) == fb, kw
        for k in BANDS:
            assert first_value(q[k]) == fb, (kw, k)
        assert not q["cross"][:fb + 1].any(), kw


# ───────────────────────────── 4. further cases ─────────────────────────────

@pytest.mark.parametrize("mav", O.MA_TYPES)
def test_one_step_formulation_bit_for_bit(mav):
    for seed, p0, vol in ((28, 1500.0, 2.0), (29, 30000.0, 100.0)):
        o, h, l, c = walk(1500, seed, p0, vol)
        for kw in (dict(), dict(length=2), dict(length=9), dict(periods=1, multiplier=0.5), dict(periods=14),
                   dict(multiplier=10.0), dict(change_atr=False), dict(normalize=True)):
            kw = dict(kw, mav=mav)
            assert same_all(O.pmax(o, h, l, c, **kw), reference(o, h, l, c, **kw)), kw
        if mav in ("EMA", "ZLEMA"):
            kw = dict(mav=mav, ema_seed="sma")
            assert same_all(O.pmax(o, h, l, c, **kw), reference(o, h, l, c, **kw))


def test_segment_closed_form_of_the_bands():
    for seed, p0, vol in ((30, 1500.0, 2.0), (31, 30000.0, 100.0)):
        o, h, l, c = walk(3000, seed, p0, vol)
        r = O.pmax(o, h, l, c)
        want_l, want_s = segment_closed_form(r)
        assert same(r["long_stop"], want_l) and same(r["short_stop"], want_s)


@pytest.mark.parametrize("mav", O.MA_TYPES)
def test_mirror_symmetry(mav):
    """Negated bars (high and low swapped) with the direction started down give the exact mirror: the average and the
    line negated, the long and the short bands exchanged and negated, buys and sells exchanged, dir and flip negated."""
    o, h, l, c = walk(1500, 32)
    r = O.pmax(o, h, l, c, mav=mav)
    q = O.pmax(-o, -l, -h, -c, mav=mav, dir_start=-1)

    def neg(a, b):
        return bool(np.array_equal(a, -b, equal_nan=True))

    assert same(q["atr"], r["atr"]) and same(q["atr2"], r["atr2"])
    assert neg(q["mavg"], r["mavg"]) and neg(q["pmax"], r["pmax"])
    for a, b in (("long_stop", "short_stop"), ("long_stop_prev", "short_stop_prev")):
        assert neg(q[a], r[b]) and neg(q[b], r[a]), a
    assert same(q["dir"], (-r["dir"]).astype(np.int8)) and same(q["flip"], (-r["flip"]).astype(np.int8))
    for a, b in (("buy", "sell"), ("buy_price", "sell_price")):
        assert same(q[a], r[b]) and same(q[b], r[a]), a
    assert same(q["cross"], r["cross"]) and same(q["cross_price"], r["cross_price"])


def test_ties_and_strictness():
    """An average exactly on the previous band (H1-like inputs, ATR 1): MAvg 100, 101, then 98 = long_stop_prev.
    Strict (the script): the band resets to 95 and nothing flips. ``flip_strict=False`` sells; ``ratchet_strict=False``
    keeps the band at 98, on the average itself (I1 is then not asserted). The short side mirrors it."""
    m = [100.0, 101.0, 98.0, 94.5]
    r = O.bands(m, [1.0] * 4)
    assert r["long_stop_prev"][2] == 98.0 == m[2]
    assert r["long_stop"][2] == 95.0 and r["dir"][2] == 1 and not r["sell"][2]
    assert r["long_stop_prev"][3] == 95.0 and r["sell"][3]                    # 94.5 < 95: the next bar sells
    fs = O.bands(m, [1.0] * 4, flip_strict=False)
    assert fs["dir"][2] == -1 and fs["sell"][2] and not fs["sell"][3]
    rs = O.bands(m, [1.0] * 4, ratchet_strict=False)
    assert rs["long_stop"][2] == 98.0 == rs["pmax"][2] == m[2] and rs["dir"][2] == 1
    mm = [100.0, 99.0, 102.0, 105.5]                                          # the mirror, starting down
    r = O.bands(mm, [1.0] * 4, dir_start=-1)
    assert r["short_stop_prev"][2] == 102.0 == mm[2] and r["short_stop"][2] == 105.0 and r["dir"][2] == -1
    assert r["short_stop_prev"][3] == 105.0 and r["buy"][3]                   # 105.5 > 105: the next bar buys
    fs = O.bands(mm, [1.0] * 4, dir_start=-1, flip_strict=False)
    assert fs["dir"][2] == 1 and fs["buy"][2]
    rs = O.bands(mm, [1.0] * 4, dir_start=-1, ratchet_strict=False)
    assert rs["short_stop"][2] == 102.0 == rs["pmax"][2]
    # crosses: a previous bar exactly on the line counts (a[1] <= b[1]); this bar exactly on it does not
    site = O.Bands()
    assert site._over(2.0, 1.0, 1.0, 1.0) and not site._over(1.0, 1.0, 0.0, 2.0)
    assert site._under(0.0, 1.0, 1.0, 1.0) and not site._under(1.0, 1.0, 2.0, 0.0)


def test_signed_zeros_max_and_min_are_order_free():
    """Added at the reconciliation with port A. v4's ``max`` / ``min`` of two equal operands can still differ in
    their bits: +0.0 and -0.0. "The greatest of" does not depend on the order, so ``pine_max`` gives +0.0 and
    ``pine_min`` -0.0 either way (IEEE 754-2019 ``maximum`` / ``minimum``; JavaScript's and Java's ``Math.max`` /
    ``Math.min``). This file used to return the first operand on a tie, port A the second. Prices of exactly zero.

    L80, the short band: source ``open``, ``normalize`` on; opens -0.0 over highs / lows / closes of -1 (ATR 0): the
    offset is (1 * 0.0) / -1 = -0.0 and the raw short band -0.0 + -0.0 = -0.0. Bar 3 (open -2, high 1, low -1, close
    1): ATR 2, offset 2 / 1 = 2, the raw band -2 + 2 = +0.0, and MAvg -2 < shortStopPrev = -0.0, so the band is
    min(+0.0, -0.0) = -0.0 (this file gave +0.0). L77, the long band: bars at -0.0, then at 4: MAvg 4, ATR 4, the raw
    band 4 - 4 = +0.0 against longStopPrev -0.0: max(+0.0, -0.0) = +0.0."""
    z = -0.0
    sign = lambda x: math.copysign(1.0, x)                                # noqa: E731
    assert [sign(O.pine_max(0.0, z)), sign(O.pine_max(z, 0.0)), sign(O.pine_min(0.0, z)), sign(O.pine_min(z, 0.0))] \
        == [1.0, 1.0, -1.0, -1.0]
    assert O.pine_max(2.0, 1.0) == 2.0 and O.pine_min(2.0, 1.0) == 1.0 and math.isnan(O.pine_max(nan, 0.0))
    o = np.array([z, z, z, -2.0, -2.0])
    h, lo, c = np.array([-1.0, -1, -1, 1, 1]), np.full(5, -1.0), np.array([-1.0, -1, -1, 1, 1])
    r = O.pmax(o, h, lo, c, src="open", periods=1, length=1, multiplier=1.0, normalize=True)
    assert r["short_stop"].tolist() == [0.0] * 5 and np.signbit(r["short_stop"]).all()
    assert np.signbit(r["short_stop_prev"]).all() and r["flip"].tolist() == [0, 0, 0, -1, 0]
    assert np.signbit(r["pmax"]).tolist() == [False, False, False, True, True]
    p = np.array([z, z, z, z, 4.0, 4.0])
    r = O.pmax(p, p, p, p, periods=1, length=1, multiplier=1.0)
    assert np.signbit(r["long_stop"]).tolist() == [True, True, True, True, False, False]
    assert r["long_stop"].tolist() == [0.0, 0.0, 0.0, 0.0, 0.0, 4.0]


def test_overflowing_prices_are_refused():
    """Added at the reconciliation with port A: finite prices whose source, true range or ZLEMA input overflows a
    double are refused (ValueError), as port A does. Before, this file carried on: an infinite true range at periods
    1 makes the RMA na (0 * inf), and ``Rma`` then re-seeded from its ``sma`` call site, the reference code's na
    branch, where port A's helpers carry the NaN; ZLEMA's ``ema`` the same. Overflows that feed no Wilder or
    exponential average (M * atr, the bands) are still computed."""
    big = 1.5e308
    one = np.ones(6)
    with pytest.raises(ValueError, match="src"):
        O.pmax(one, big * one, big * one, big * one)
    O.pmax(one, big * one, big * one, big * one, src="close")
    c = np.array([1.0, -big, big, -big, 1.0, 2.0])
    with pytest.raises(ValueError, match="true range"):
        O.pmax(c, c, c, c, src="close", periods=1)
    s = np.array([1.0, -0.7e308, 0.7e308, 1.0, 2.0, 3.0])
    with pytest.raises(ValueError, match="ZLEMA"):
        O.pmax(s, s, s, s, mav="ZLEMA", length=3, src="close", periods=2)
    o = np.full(30, 1e307)
    r = O.pmax(o, 1.5 * o, 0.5 * o, o, multiplier=1e10)
    assert all(x == -math.inf for x in r["long_stop"][9:]) and all(x == math.inf for x in r["short_stop"][9:])


@pytest.mark.parametrize("periods", [1, 2, 3, 10, 50])
@pytest.mark.parametrize("multiplier", [0.5, 3.0, 10.0])
def test_synthetic_grid(periods, multiplier):
    """Every input combination runs with I1 asserted inside; the defaults' relations hold; a short series and a 0.5
    grid change nothing of the structure."""
    o, h, l, c = walk(1200, 33 + periods, grid=0.5)
    r = O.pmax(o, h, l, c, periods=periods, multiplier=multiplier)
    check_values(r, o, h, l, c, periods=periods, multiplier=multiplier)
    for mav in O.MA_TYPES:
        for change_atr in (True, False):
            q = O.pmax(o, h, l, c, periods=periods, multiplier=multiplier, mav=mav, change_atr=change_atr)
            assert same(q["buy"], q["flip"] == 1) and same(q["sell"], q["flip"] == -1), (mav, change_atr)
    for n in range(0, 31, 3):
        part = O.pmax(o[:n], h[:n], l[:n], c[:n], periods=periods, multiplier=multiplier)
        assert all(same(part[k], r[k][:n]) for k in O.KEYS), n


def test_flat_bars_and_zero_multiplier():
    """Where M x ATR is 0 (flat bars, or multiplier 0) the bands sit on the average and I1's separation does not
    hold; the loop then asserts nothing and the outputs are still the script's."""
    n = 40
    k = np.full(n, 100.0)
    r = O.pmax(k, k, k, k)
    assert np.all(r["atr"][9:] == 0.0) and same(r["long_stop"][9:], r["mavg"][9:]) and not r["cross"].any()
    o, h, l, c = walk(800, 34)
    z = O.pmax(o, h, l, c, multiplier=0.0)
    assert same_all(z, reference(o, h, l, c, multiplier=0.0))
    neg = O.pmax(o, h, l, c, multiplier=-3.0)                                  # inverted bands: no I1, still the script
    assert same_all(neg, reference(o, h, l, c, multiplier=-3.0))


def test_invariant_assertion_fires():
    """The I1 check itself: a corrupted history (a previous line above the average while the direction was up) makes
    a crossover that is not a flip, and the loop raises; with a reading the invariant does not rest on, it does not."""
    for ref, raises in (("mavg", True), ("close1", False)):
        site = O.Bands(ratchet_ref=ref)
        for mv in (100.0, 101.0, 102.0):
            site(mv, 1.0, mv, mv)
        site.pmax_1 = site.mavg_1 + 1.0
        if raises:
            with pytest.raises(AssertionError):
                site(103.0, 1.0, 103.0, 103.0)
        else:
            site(103.0, 1.0, 103.0, 103.0)


@pytest.mark.parametrize("name, value", ALTERNATIVES)
def test_every_reading_is_sharp(name, value):
    """Each alternative changes at least one key on inputs where the script's reading matters, and the default keyword
    is the script."""
    o, h, l, c = walk(1500, 35)
    if name in ("ratchet_strict", "flip_strict"):
        m = [100.0, 101.0, 98.0, 94.5]
        assert changed(O.bands(m, [1.0] * 4), O.bands(m, [1.0] * 4, **{name: value}), O.BAND_KEYS)
        return
    base = dict(change_atr=False) if name == "sma_tr" else dict(normalize=True) if name == "normalize_fix" else \
        dict(mav="VAR") if name in ("int_div", "ma_start") else dict()
    r = O.pmax(o, h, l, c, **base)
    alt = O.pmax(o, h, l, c, **base, **{name: value})
    assert changed(r, alt), (name, value)
    assert same_all(O.pmax(o, h, l, c, **base, **{name: O.READINGS[name][0]}), r)
    expect = {"dir_up": ["dir", "flip"], "price_src": ["buy_price", "sell_price", "cross_price"],
              "cross_na": ["buy", "cross", "buy_price", "cross_price"]}
    if name in expect:
        assert changed(r, alt) == expect[name] or set(changed(r, alt)) <= set(expect[name]), name


# ───────────────────────────── 5. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("seed, p0, vol", [(36, 1500.0, 2.0), (37, 30000.0, 100.0)])
def test_truncation_invariance(seed, p0, vol):
    o, h, l, c = walk(700, seed, p0, vol)
    for kw in (dict(), dict(mav="VAR"), dict(mav="TSF"), dict(change_atr=False, normalize=True)):
        full = O.pmax(o, h, l, c, **kw)
        ft = [t for t, _, _ in O.flips(full)]
        cuts = sorted({0, 1, 8, 9, 10, 11, 100, 350, 699} | set(ft[:3]) | {f - 1 for f in ft[:3]})
        for T in cuts:
            part = O.pmax(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], **kw)
            for k in O.KEYS:
                assert same(part[k], full[k][:T + 1]), (kw, T, k)


# ───────────────────────────── 6. the real bars (to 2026-11-13) ─────────────────────────────

END = "2026-11-13"                                              # exclusive: nothing at or after it is loaded
DV = ("2021-01-01", "2026-11-13")                               # PREREG 3.1's `dv`
DV_YEARS = (np.datetime64(DV[1]) - np.datetime64(DV[0])) / np.timedelta64(1, "D") / 365.25
TFS = ("1H", "4H", "1D")
REAL_SERIES = {"XAUUSDm": TFS, "BTCUSDm": TFS,                  # PREREG 5.6; the claim markets' 4H bars (6.11)
               **{s: ("4H",) for s in ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")}}
P = 10                                                          # the ATR period: the line's first bar is P - 1
YEARLY = {"1H": (40, 150), "4H": (10, 40), "1D": (1, 8)}        # flips a year on `dv`: a broad sanity band
# The flips (buys plus sells) on `dv`'s decision bars (the bars closing after 2021-01-01 00:00 whose fill comes
# before 2026-11-13 00:00), recorded at the reconciliation of record on load3's bars, both ports equal (the
# reconciliation's _DV_COUNTS holds them per year and side). Counts from `dv` only.
DV_FLIPS = {("XAUUSDm", "1H"): 403, ("XAUUSDm", "4H"): 119, ("XAUUSDm", "1D"): 14,
            ("BTCUSDm", "1H"): 561, ("BTCUSDm", "4H"): 143, ("BTCUSDm", "1D"): 25,
            ("EURUSDm", "4H"): 115, ("GBPUSDm", "4H"): 101, ("USDJPYm", "4H"): 111, ("USTECm", "4H"): 137}
# The docstring's flips a year from 2021-01-01 on gold and BTC: DV_FLIPS over `dv`'s 5.86 years, to one decimal
DOC_RATES = {("XAUUSDm", "1H"): 68.7, ("XAUUSDm", "4H"): 20.3, ("XAUUSDm", "1D"): 2.4,
             ("BTCUSDm", "1H"): 95.7, ("BTCUSDm", "4H"): 24.4, ("BTCUSDm", "1D"): 4.3}


def real_step(what, fn, *args, **kw):
    """One step of the real-bar test, which reads bars before 2021-01-01: its result, or a failure that names the step
    and the error's type only (PREREG 3.4, 11 item 9). Neither an assertion's message nor pytest's introspection of it
    is printed, since either could name a bar or a value of the whole span; the failure is raised after the handler
    has ended, so the error is not chained to it."""
    try:
        return fn(*args, **kw)
    except Exception as e:                       # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
        kind = type(e).__name__
    pytest.fail(f"real bars, {what}: failed ({kind})", pytrace=False)


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """Per market, its bars from its data start to 2026-11-13 00:00 UTC (exclusive), through study 4's shim:
    ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)`` (gold and BTC 1H / 4H / 1D, the
    claim markets 4H), with the volumes ``Context3`` serves (``vols``: the tick volume, and for BTC the Binance volume
    of the klines ``load3`` set, PREREG 2.3) and the ``dv`` mask. Only the arrays the tests read are kept; the M1 bars
    are released at once (one market in memory at a time)."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    from backtesting.data import store
    from backtesting.research import tradeiq3_market as T3
    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache.clear()
            with pytest.MonkeyPatch.context() as mp:
                mp.delenv("ALCADEIAS_STORE_DIR", raising=False)      # the repository's own store, as the shim's tests
                start = T3.DATA_START[symbol]
                months = set(store.available_months(symbol))
                if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                    pytest.skip(f"the tick store of {symbol} is not on this machine")
                try:
                    mk = T3.load3(symbol, end=END)
                except FileNotFoundError:
                    pytest.skip(f"the store or the Binance klines of {symbol} are not complete on this machine")
                ctx = T3.Context3(mk)
                cut, dv0 = T3.s_of(END), T3.s_of(DV[0])
                iz = int(np.searchsorted(mk.t, cut, side="left"))     # the first M1 bar at or after the cut
                rows = {}
                for tf in REAL_SERIES[symbol]:
                    b = ctx.bars(tf)
                    vols = {"tick": np.asarray(ctx.volume(tf, source="tick"), np.float64).copy()}
                    if symbol == "BTCUSDm":                            # the default source: load3's klines
                        vols["binance"] = np.asarray(ctx.volume(tf), np.float64).copy()
                    rows[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), o=b.o.copy(), h=b.h.copy(), l=b.l.copy(),
                                  c=b.c.copy(), vols=vols, complete=b.complete.copy(), dv=(b.tc > dv0) & (b.ex < iz))
                got = NS(bars=rows, cut=cut, end_s=int(mk.end_s), m1_end=int(mk.t[-1]) + 60,
                         klines=mk.klines is not None, s_of=T3.s_of)
                del ctx, mk
            cache[symbol] = got
        return cache[symbol]
    return get


def _real_load(got, symbol):
    """Nothing at or after 2026-11-13 00:00 UTC is in memory; BTC's klines, and only BTC's, were set by load3."""
    assert got.end_s == got.cut and got.m1_end <= got.cut
    assert got.klines == (symbol == "BTCUSDm")


def _real_complete(b, got, symbol):
    """Complete bars to the cut; `dv` inside the series, after its start; the volume sources, finite."""
    assert int(b.tc[-1]) <= got.cut and bool(b.complete.all())
    assert b.dv.any() and not b.dv[0]
    assert set(b.vols) == ({"tick", "binance"} if symbol == "BTCUSDm" else {"tick"})
    for v in b.vols.values():
        assert v.shape == b.c.shape and np.isfinite(v).all()


def _real_volume_not_read(b, r):
    for v in b.vols.values():
        assert same_all(O.pmax(b.o, b.h, b.l, b.c, v=v), r)


def _real_formulations(b, r):
    """The one-step formulation (study 1's helpers and one plain loop) and the segment closed form of the bands."""
    assert same_all(r, reference(b.o, b.h, b.l, b.c))
    want_l, want_s = segment_closed_form(r)
    assert same(r["long_stop"], want_l) and same(r["short_stop"], want_s)


def _real_dv_flips(b, r, symbol, tf):
    """The flips on `dv`: those recorded, within the broad band a year; on gold and BTC the docstring's rate."""
    n = int((r["flip"] != 0)[b.dv].sum())
    lo, hi = YEARLY[tf]
    assert n == DV_FLIPS[(symbol, tf)] and lo <= n / DV_YEARS <= hi
    if (symbol, tf) in DOC_RATES:
        assert round(n / DV_YEARS, 1) == DOC_RATES[(symbol, tf)]


def _real_cut(b, r, T):
    """A cut after the last bar closing at or before T (inside `dv`) changes nothing before it."""
    i = int(np.searchsorted(b.tc, T, side="right")) - 1
    assert b.dv[i]
    part = O.pmax(b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1])
    assert all(same(part[k], r[k][:i + 1]) for k in O.KEYS)


def _real_no_ties(b, r):
    """No average exactly on a level it is tested against after the first line bar (L77, L80, L83), and hl2 never
    exactly on the line: readings 3 and 5 change nothing, and the crosses are study 1's ``cross``."""
    fb = first_value(r["pmax"])
    m = r["mavg"][fb + 1:]
    assert not np.any((m == r["long_stop_prev"][fb + 1:]) | (m == r["short_stop_prev"][fb + 1:]))
    s = (b.h + b.l) / 2
    assert not np.any(s == r["pmax"])
    assert same(r["cross"], I.cross(r["mavg"], r["pmax"])) and same(r["cross_price"], I.cross(s, r["pmax"]))
    for kw in (dict(ratchet_strict=False), dict(flip_strict=False)):
        assert same_all(O.pmax(b.o, b.h, b.l, b.c, **kw), r)


def _real_by_construction(b, r):
    """Readings 4 ("current") and 6 (0) remove every flip, by construction. Reading 7 ("na passes") adds exactly one
    event, a buy on the first line bar (P - 1, the bar whose previous line is na), and removes none."""
    for kw in (dict(flip_band="current"), dict(dir_start=0)):
        assert O.flips(O.pmax(b.o, b.h, b.l, b.c, **kw)) == []
    fb = first_value(r["pmax"])
    na = O.pmax(b.o, b.h, b.l, b.c, cross_na=True)
    assert fb == P - 1 and events(na) - events(r) == {(fb, 1)} and events(r) <= events(na)


def _real_raw_band(b):
    """Reading 1 ("raw") removes every flip: the average never moves 3 ATR in one bar here (gold and BTC)."""
    assert O.flips(O.pmax(b.o, b.h, b.l, b.c, prev_band="raw")) == []


def _real_by_dv(b, r):
    """Reading 9 (the SMA seed) moves no flip; it and reading 6's start down (-1) give every key bit for bit on every
    bar from the first `dv` bar on (gold and BTC; the docstring's warm-up bars are not re-checked, PREREG 3.4)."""
    sma = O.pmax(b.o, b.h, b.l, b.c, ema_seed="sma")
    down = O.pmax(b.o, b.h, b.l, b.c, dir_start=-1)
    assert events(sma) == events(r)
    i0 = int(np.flatnonzero(b.dv)[0])
    for q in (sma, down):
        assert all(same(q[k][i0:], r[k][i0:]) for k in O.KEYS)


@pytest.mark.parametrize("symbol", list(REAL_SERIES))
def test_real_bars(symbol, real):
    got = real(symbol)
    T = got.s_of("2021-06-15 12:00")                                     # a cut inside `dv`
    real_step((symbol, "nothing at or after 2026-11-13; BTC's klines from load3"), _real_load, got, symbol)
    for tf, b in got.bars.items():
        real_step((symbol, tf, "complete bars, dv and the volume sources"), _real_complete, b, got, symbol)
        r = real_step((symbol, tf, "port B runs, I1 asserted inside"), O.pmax, b.o, b.h, b.l, b.c)
        real_step((symbol, tf, "the volumes as v change no bit"), _real_volume_not_read, b, r)
        real_step((symbol, tf, "the contract's values and relations"), check_values, r, b.o, b.h, b.l, b.c)
        real_step((symbol, tf, "the one-step formulation, the segment closed form"), _real_formulations, b, r)
        real_step((symbol, tf, "the flips on dv"), _real_dv_flips, b, r, symbol, tf)
        real_step((symbol, tf, "a cut at one T"), _real_cut, b, r, T)
        real_step((symbol, tf, "no tie; readings 3 and 5"), _real_no_ties, b, r)
        real_step((symbol, tf, "readings 4, 6 (0) and 7, by construction"), _real_by_construction, b, r)
        if symbol in ("XAUUSDm", "BTCUSDm"):                             # the docstring's claims about our bars
            real_step((symbol, tf, "reading 1"), _real_raw_band, b)
            real_step((symbol, tf, "readings 9 and 6 (-1) on dv"), _real_by_dv, b, r)
