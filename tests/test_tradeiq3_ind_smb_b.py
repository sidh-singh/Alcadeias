"""
Port B (the oracle) of AlgoAlpha's Smart Money Breakout Signals, ``tests/tradeiq3_oracle_smb.py`` (TradeIQ study 4;
the specification is ``backtest_results/tradeiq_supertrend/survey/spec_smb.md``).

0. The contract: the signature and its defaults, ``KEYS`` and the dtypes, the refusals, the inputs left alone, ``o``
   and ``v`` never read, short and empty series.
1. The call sites:
   - ``Pivot`` equals the house helper ``tradeiq2_ind_wyckoff.pivots`` bit for bit, for three tie rules on a 0.5 price
     grid (where ties are frequent), and "both" equals its closed form;
   - ``Extreme`` equals numpy's max / min over windows of changing length.
2. The spec's hand cases H1-H6 (section 9), each with its arithmetic.
3. One hand-computed test per trap of the spec's section 8 (15 rows), named after it.
   - Each builds its bars by hand (swing size 2) and states the expected values.
   - Where a wrong reading is easy to write, the test shows that the reading's keyword gives another value.
4. Closed forms, written independently of the bar loop:
   - the levels and breaks per swing (the first close beyond a swing's level before the next swing of its side), on
     the house pivot helper;
   - the range with numpy;
   - the script's levels, position and counters per signal (spec steps 7-9).
   They run on random walks, with swing sizes 1-25, both break types and tie grids.
5. The mirror symmetry (prices negated: the sides swap, bit for bit), the invariants, and truncation invariance: the
   outputs up to bar T are unchanged when the bars after T are removed. The look-ahead reading fails that test.
6. Real bars (opt-in, TRADEIQ3_REAL_PORTS=1 through heavy.sh, below; skipped otherwise and when the tick store is
   absent):
   - from the shim (PREREG 3.3): ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)``,
     from each market's data start to 2026-11-13 00:00 UTC, and nothing after it: gold and BTC 1H / 4H / 1D, and
     the claim markets EURUSDm, GBPUSDm, USDJPYm and USTECm 4H (PREREG 5.6, 6.11). The volume passed is the tick
     volume, and for BTC also the Binance volume of the klines ``load3`` set (``Context3.volume``, PREREG 2.3);
   - on every bar: it runs, the volume is not read, and the invariants, the closed forms, the mirror and a cut at one
     T agree;
   - on the ``dv`` decision bars (2021-01-01 to 2026-11-13): the signal counts, and on gold and BTC the facts and the
     counts of what each reading changes there.
   Indicator values and event counts only, and the counts from ``dv`` only (PREREG 3.4). The oracle's docstring,
   written before the plan's freeze, gives "What the readings change on our bars" over the whole span (PREREG 11,
   item 9); those counts are not checked here, since nothing about a bar before 2021-01-01 is recorded before both
   freezes. The script's statistics table is not computed on real bars: its counters are compared with the closed
   forms only. Every step on the real bars reports pass or fail only, with its name (``real_step``). Section 6 loads
   the M1 bars of one market at a time.

Port A (``backtesting/research/tradeiq3_ind_smb.py``) was not read or imported; the two are compared later.

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_smb_b.py
"""

from __future__ import annotations

import contextlib
import inspect
import math
import os
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.research import tradeiq2_ind_wyckoff as W
from backtesting.research import tradeiq3_market as T3

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_smb as O  # noqa: E402

nan = math.nan
ALTERNATIVES = [(k, v) for k, vals in O.READINGS.items() for v in vals[1:]]
COUNTERS = ("total", "tp1s", "tp2s", "tp3s")


# ───────────────────────────── helpers ─────────────────────────────

def bars(rows):
    """Bars from (high, low, close) rows; the open is the previous close (the first bar opens at its own close)."""
    a = np.asarray(rows, np.float64)
    h, l, c = a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy()
    return np.r_[c[0], c[:-1]], h, l, c


def run(rows, S=2, **kw):
    return O.smb(*bars(rows), swing_size=S, **kw)


def walk(n, seed, p0=1500.0, vol=2.0, grid=None):
    """A random walk with wicks (gold-like for p0 = 1500, BTC-like for p0 = 30000, vol = 100). With ``grid`` every
    price sits on that grid, so equal highs, equal lows and closes exactly on a level are frequent."""
    rng = np.random.default_rng(seed)
    c = p0 + np.cumsum(rng.normal(0.0, vol, n))
    o = np.r_[p0, c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0.0, vol, n)
    l = np.minimum(o, c) - rng.uniform(0.0, vol, n)
    if grid:
        o, h, l, c = (np.round(x / grid) * grid for x in (o, h, l, c))
        h = np.maximum(np.maximum(h, o), c)
        l = np.minimum(np.minimum(l, o), c)
    return o, h, l, c


def same(a, b) -> bool:
    """Bit-for-bit equality, NaN equal to NaN, the dtypes equal."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype != b.dtype or a.shape != b.shape:
        return False
    if a.dtype.kind == "f":
        return bool(np.array_equal(a.view(np.int64), b.view(np.int64)) or np.array_equal(a, b, equal_nan=True))
    return bool(np.array_equal(a, b))


def same_all(r, q, keys=O.KEYS) -> bool:
    return all(same(r[k], q[k]) for k in keys)


def events(r):
    return {(t, s) for t, s, *_ in O.breaks(r)}


def trigger(r):
    """The script's ``trigger`` (L79, L101, L116), not a key: 1 on a signal bar (``high_broken`` or ``low_broken``)."""
    return (r["high_broken"] | r["low_broken"]).astype(np.int8)


def xs(r):
    """The script's ``x`` (L76), not a key: max(1, length)."""
    return np.maximum(1, r["length"])


def window_range(h, l, t, x):
    """The highest high minus the lowest low of bars t - x + 1 .. t, with numpy."""
    return float(np.max(h[t - x + 1:t + 1]) - np.min(l[t - x + 1:t + 1]))


# ───────────────────────────── the closed forms (section 4) ─────────────────────────────

def closed_levels(h, l, c, S, bos="Candle Close", ties="strict"):
    """Spec section 3, steps 1-4, without a state machine. The swings come from the house helper. Per side: the level
    on bar t is the value of the latest swing confirmed at or before t, with the index confirmation bar - S. Its break
    is the first bar at or after the confirmation bar, and before the next confirmation of that side, whose close
    (high / low with 'Wicks') is strictly beyond it. The level is armed at the close of the bars before its break."""
    ph = W.pivots(h, S, True, ties)
    pl = W.pivots(l, S, False, ties)
    hs, ls = (c, c) if bos == "Candle Close" else (h, l)
    n = len(c)
    res = {"piv_hi": ph, "piv_lo": pl}
    for side, piv, src, names in ((1, ph, hs, ("prev_high", "prev_high_index", "high_active", "high_broken")),
                                  (-1, pl, ls, ("prev_low", "prev_low_index", "low_active", "low_broken"))):
        level, index = np.full(n, np.nan), np.full(n, np.nan)
        armed, broken = np.zeros(n, bool), np.zeros(n, bool)
        conf = np.flatnonzero(~np.isnan(piv))
        for j, k in enumerate(conf):
            end = int(conf[j + 1]) if j + 1 < conf.size else n
            lv = piv[k]
            level[k:end], index[k:end] = lv, k - S
            beyond = src[k:end] > lv if side == 1 else src[k:end] < lv
            if beyond.any():
                u = k + int(np.argmax(beyond))
                broken[u] = True
                armed[k:u] = True
            else:
                armed[k:end] = True
        res.update(zip(names, (level, index, armed, broken)))
    return res


def closed_position(r, h, l):
    """Spec steps 7-9 per signal (L97-L148), on the oracle's own signal bars and levels. A signal at bar t0 holds until
    the next signal bar t1 (exclusive); it is bearish when ``low_broken`` (the bearish block runs second), and a bar
    with both adds 2 to total.
    - The position ends at the first bar u in t0 .. t1 - 1 whose high / low reaches TP or SL. The exception is u = t0
      when the bar before t0 had no signal.
    - tp1s counts the bars from t0 through the end bar (or t1 - 1) that are beyond TP.
    - tp2s / tp3s count once, at the first bar from t0 on (through t1 - 1) beyond TP1 / TP2; the end of the position
      does not stop them."""
    n = len(h)
    out = {k: np.zeros(n, np.int64) for k in ("active", "active1", "active2") + COUNTERS}
    trig_r = trigger(r)
    trig = np.flatnonzero(trig_r == 1)
    total = tp1s = tp2s = tp3s = 0
    for i, t0 in enumerate(trig):
        t0 = int(t0)
        t1 = int(trig[i + 1]) if i + 1 < trig.size else n
        d = -1 if r["low_broken"][t0] else 1
        TP, TP1, TP2, SL = (float(r[k][t0]) for k in ("tp", "tp1", "tp2", "sl"))
        total += 2 if (r["low_broken"][t0] and r["high_broken"][t0]) else 1
        seg_h, seg_l = h[t0:t1], l[t0:t1]
        bey = (lambda lv: seg_h > lv) if d == 1 else (lambda lv: seg_l < lv)
        hit = (seg_h > TP) | (seg_l < SL) if d == 1 else (seg_l < TP) | (seg_h > SL)
        exempt = t0 >= 1 and trig_r[t0 - 1] == 0
        if exempt:
            hit[0] = False
        e = int(np.argmax(hit)) if hit.any() else None            # offsets inside the segment
        act = np.full(t1 - t0, d)
        if e is not None:
            act[e:] = 0
        b_tp = bey(TP)
        upto = (e + 1) if e is not None else t1 - t0
        tp1_inc = np.cumsum(np.r_[b_tp[:upto], np.zeros(t1 - t0 - upto, bool)])
        cols = {}
        for name, lv in (("active1", TP1), ("active2", TP2)):
            b = bey(lv)
            a = np.full(t1 - t0, d)
            inc = np.zeros(t1 - t0, np.int64)
            if b.any():
                u = int(np.argmax(b))
                a[u:] = 0
                inc[u:] = 1
            cols[name] = (a, inc)
        out["active"][t0:t1] = act
        out["active1"][t0:t1] = cols["active1"][0]
        out["active2"][t0:t1] = cols["active2"][0]
        out["total"][t0:t1] = total
        out["tp1s"][t0:t1] = tp1s + tp1_inc
        out["tp2s"][t0:t1] = tp2s + cols["active1"][1]
        out["tp3s"][t0:t1] = tp3s + cols["active2"][1]
        tp1s += int(tp1_inc[-1])
        tp2s += int(cols["active1"][1][-1])
        tp3s += int(cols["active2"][1][-1])
    return out


def check_closed(r, h, l, c, S, bos="Candle Close", ties="strict"):
    """The oracle against the closed forms: levels, breaks, the range, the script's levels, position and counters."""
    cf = closed_levels(h, l, c, S, bos, ties)
    for k, v in cf.items():
        assert same(r[k], v.astype(O.DTYPES[k])), k
    n = len(c)
    t = np.arange(n)
    hb, lb = r["high_broken"], r["low_broken"]
    length = np.where(lb, t - np.nan_to_num(r["prev_low_index"]),
                      np.where(hb, t - np.nan_to_num(r["prev_high_index"]), 0)).astype(np.int64)
    assert same(r["length"], length)
    v = np.array([window_range(h, l, i, int(x)) for i, x in enumerate(np.maximum(1, length))])
    assert same(r["range"], v)
    assert same(r["dist"], v / 3)
    # the script's levels, set on signal bars (the bearish ones win) and held until the next one; 0.0 before the first
    tp, tp1, tp2, sl = (np.zeros(n) for _ in range(4))
    cur = (0.0, 0.0, 0.0, 0.0)
    for i in range(n):
        d = float(r["dist"][i])
        if lb[i]:
            lv = float(r["prev_low"][i])
            cur = (lv - d, lv - (d * 2) / 3, lv - (d * 1) / 3, lv + d / 1)
        elif hb[i]:
            lv = float(r["prev_high"][i])
            cur = (lv + d, lv + (d * 2) / 3, lv + (d * 1) / 3, lv - d / 1)
        tp[i], tp1[i], tp2[i], sl[i] = cur
    for k, a in (("tp", tp), ("tp1", tp1), ("tp2", tp2), ("sl", sl)):
        assert same(r[k], a), k
    pos = closed_position(r, h, l)
    for k, a in pos.items():
        assert same(r[k], a.astype(O.DTYPES[k])), k


SWAP = {"piv_hi": "piv_lo", "prev_high": "prev_low", "prev_high_index": "prev_low_index",
        "high_active": "low_active", "high_broken": "low_broken", "high_choch": "low_choch"}
SWAP.update({v: k for k, v in list(SWAP.items())})
NEGATED = ("piv_hi", "piv_lo", "prev_high", "prev_low", "tp", "tp1", "tp2", "sl",
           "prev_breakout_dir", "active", "active1", "active2")
LABELS = ("hh", "lh", "hl", "ll", "prev_swing")


def check_mirror(o, h, l, c, **kw):
    """Negated prices (high <-> -low) swap the two sides bit for bit, as long as no bar breaks both (the bearish block
    runs second and wins, so such a bar is not symmetric). The labels swap where the previous level exists and differs
    from the new swing (equal and first swings are labelled HH / HL on both sides of the mirror)."""
    r = O.smb(o, h, l, c, **kw)
    m = O.smb(-o, -l, -h, -c, **kw)
    assert not np.any(r["high_broken"] & r["low_broken"])
    for k in O.KEYS:
        if k in LABELS:
            continue
        a, b = r[k], m[SWAP.get(k, k)]
        if k in NEGATED:
            b = -b
        if a.dtype.kind == "f":
            assert np.array_equal(a, b, equal_nan=True), k          # 0.0 == -0.0 (the levels before a signal)
        else:
            assert np.array_equal(a, b), k
    for piv, prev, (x1, y1), (x2, y2) in (("piv_hi", "prev_high", ("hh", "ll"), ("lh", "hl")),
                                           ("piv_lo", "prev_low", ("hl", "lh"), ("ll", "hh"))):
        tt = np.flatnonzero(~np.isnan(r[piv]))
        tt = tt[tt >= 1]
        before = r[prev][tt - 1]
        ok = ~np.isnan(before) & (r[piv][tt] != before)
        tt = tt[ok]
        assert np.array_equal(r[x1][tt], m[y1][tt]) and np.array_equal(r[x2][tt], m[y2][tt]), piv
    return r


def check_invariants(r, h, l, c, S, bos="Candle Close"):
    hb, lb = r["high_broken"], r["low_broken"]
    ev = hb | lb
    n = len(c)
    assert same(r["total"], np.cumsum(hb.astype(np.int64) + lb.astype(np.int64)))
    assert np.all(r["length"][ev] >= S + 1) and np.all(r["length"][~ev] == 0)
    assert same(r["dist"], r["range"] / 3)
    assert same(r["range"][~ev], (h - l)[~ev])
    assert not np.any(hb[1:] & hb[:-1]) and not np.any(lb[1:] & lb[:-1])      # same-side adjacent breaks
    if bos == "Candle Close":
        assert not np.any(hb & lb)
    t = np.flatnonzero(hb)
    assert np.all(r["prev_high_index"][t] + S < t) and not np.any(r["high_active"][t])
    t = np.flatnonzero(lb)
    assert np.all(r["prev_low_index"][t] + S < t) and not np.any(r["low_active"][t])
    src_h, src_l = (c, c) if bos == "Candle Close" else (h, l)
    assert np.all(src_h[hb] > r["prev_high"][hb]) and np.all(src_l[lb] < r["prev_low"][lb])
    for k in COUNTERS:
        assert np.all(np.diff(r[k]) >= 0), k
    assert np.all(r["tp1s"] <= 2 * r["total"]) and np.all(r["tp2s"] <= r["total"]) and np.all(r["tp3s"] <= r["total"])
    for k in ("active", "active1", "active2", "prev_breakout_dir"):
        assert set(np.unique(r[k]).tolist()) <= {-1, 0, 1}, k
    bull = hb & ~lb
    assert np.all(r["tp"][bull] > r["tp1"][bull]) and np.all(r["tp1"][bull] > r["tp2"][bull])
    assert np.all(r["tp2"][bull] > r["prev_high"][bull]) and np.all(r["prev_high"][bull] > r["sl"][bull])
    assert np.all(r["tp"][lb] < r["tp1"][lb]) and np.all(r["tp1"][lb] < r["tp2"][lb])
    assert np.all(r["tp2"][lb] < r["prev_low"][lb]) and np.all(r["prev_low"][lb] < r["sl"][lb])
    # on a signal bar the position is the signal's side; it can be 0 only right after another signal bar (trap 10)
    side = np.where(lb, -1, 1)
    after_signal = np.r_[False, ev[:-1]]
    assert np.all((r["active"] == side)[ev] | ((r["active"] == 0) & after_signal)[ev])
    assert n == len(r["range"])


# ───────────────────────────── the hand paths (swing size 2) ─────────────────────────────

# spec H1: a break and its levels
H1 = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.2), (12.5, 10.1, 12.4),
      (13.5, 12, 13.2)]
# spec H2: a swallowed break (bar 8) and a strict tie (bar 7)
H2 = [(8, 7, 7.5), (9, 8, 8.5), (10, 8.5, 9), (9.5, 8, 8.2), (9.2, 7.8, 8.0), (9.8, 8.1, 9.5), (12, 9, 9.9),
      (11.5, 9.5, 10.0), (11.8, 10.2, 11.0)]
# H3: equal highs at bars 2 and 3; bar 7 closes above them
H3 = [(10, 9, 9.5), (11, 10, 10.5), (12, 11, 11.5), (12, 11, 11.5), (11, 10, 10.5), (10, 9, 9.5), (9, 8, 8.5),
      (12.6, 9, 12.5)]
# H4: swing high 20 (bar 2), then a lower swing high 15 (bar 7); bar 10 closes at 17, bar 11 at 21
H4 = [(14, 13, 13.5), (16, 15, 15.5), (20, 17, 18), (18, 15, 15.5), (16, 13, 13.5), (14, 11, 11.5), (13.5, 11.5, 13),
      (15, 13, 14), (14.5, 12, 12.5), (14, 12.2, 13.5), (17.2, 13.5, 17), (21.5, 17, 21)]
# H5: a bullish break (bar 7) and a bearish one on the next bar (bar 8)
H5 = [(11, 9.5, 10), (12, 10, 11), (13, 11.5, 12), (12, 10.5, 11), (11.5, 9, 9.5), (11, 10, 10.5), (12, 10.2, 11.8),
      (13.6, 11.5, 13.5), (13.8, 8, 8.5)]
# H6: H5's first seven bars, then an outside bar through both armed levels (13 and 9) that closes inside
H6 = H5[:7] + [(14, 8.5, 10)]


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_contract_keys_dtypes_and_signature():
    groups = (O.FLOAT_KEYS, O.BOOL_KEYS, O.INT8_KEYS, O.INT64_KEYS)
    assert len(O.KEYS) == len(set(O.KEYS)) == 32
    assert sum(len(g) for g in groups) == 32 and set().union(*groups) == set(O.KEYS)
    assert O.DTYPES == {k: dt for g, dt in zip(groups, (np.float64, np.bool_, np.int8, np.int64)) for k in g}
    o, h, l, c = walk(300, 1)
    r = O.smb(o, h, l, c, swing_size=5)
    assert tuple(r) == O.KEYS
    for k in O.KEYS:
        assert r[k].shape == (300,) and r[k].dtype == O.DTYPES[k], k
    params = list(inspect.signature(O.smb).parameters.values())
    assert [p.name for p in params[:5]] == ["o", "h", "l", "c", "v"] and params[4].default is None
    assert all(p.kind is p.POSITIONAL_OR_KEYWORD for p in params[:5])
    assert all(p.kind is p.KEYWORD_ONLY for p in params[5:])
    assert {p.name: p.default for p in params[5:]} == {**O.DEFAULTS, **{k: v[0] for k, v in O.READINGS.items()}}
    assert [p.name for p in params[5:8]] == ["swing_size", "bos_conf_type", "choch"]
    assert O.DEFAULTS == {"swing_size": 25, "bos_conf_type": "Candle Close", "choch": True}     # L6-L8
    assert O.BOS_TYPES == ("Candle Close", "Wicks")                                            # L7
    assert set(O.READINGS) == {"ties", "pivot_at", "order", "replace", "rearm", "break_strict", "window",
                               "range_src", "level_ops", "stats", "end_test", "equal_label"}


def test_inputs_refused_and_left_alone():
    o, h, l, c = walk(150, 2)
    for bad in (dict(swing_size=0), dict(swing_size=-1), dict(swing_size=2.5), dict(swing_size=True),
                dict(swing_size="25"), dict(swing_size=None), dict(bos_conf_type="wicks"),
                dict(bos_conf_type="Close"), dict(bos_conf_type=None), dict(choch=1), dict(choch="true"),
                dict(choch=None)):
        with pytest.raises(ValueError):
            O.smb(o, h, l, c, **bad)
    for k, vals in O.READINGS.items():
        wrong = 1 if isinstance(vals[0], bool) else vals[0].upper() + "?"
        with pytest.raises(ValueError):
            O.smb(o, h, l, c, **{k: wrong})
        if isinstance(vals[0], bool):
            with pytest.raises(ValueError):
                O.smb(o, h, l, c, **{k: "True"})
    with pytest.raises(TypeError):
        O.smb(o, h, l, c, None, 25)                                  # the inputs are keyword-only
    with pytest.raises(TypeError):
        O.smb(o, h, l, c, length=25)
    bad_c = c.copy()
    bad_c[7] = np.nan
    for args in ((o, h, l, bad_c), (o, h, l, np.r_[c[:-1], np.inf]), (o, h, l, c[:-1]), (o[None], h, l, c),
                 (o, h[:, None], l, c)):
        with pytest.raises(ValueError):
            O.smb(*args)
    for v in (np.ones(149), np.ones((150, 1)), 3.0):
        with pytest.raises(ValueError):
            O.smb(o, h, l, c, v=v)
    copies = [x.copy() for x in (o, h, l, c)]
    r = O.smb(o, h, l, c, swing_size=3)
    assert all(np.array_equal(a, b) for a, b in zip(copies, (o, h, l, c)))     # inputs untouched
    assert same_all(r, O.smb(list(o), list(h), list(l), list(c), swing_size=3))  # lists are taken
    assert same_all(r, O.smb(o, h, l, c, swing_size=np.int64(3)))
    assert same_all(r, O.smb(o, h, l, c, swing_size=3.0))                       # an integral float
    assert same_all(r, O.smb(o, h, l, c, swing_size=3, choch=np.bool_(True)))


def test_open_and_volume_are_never_read():
    o, h, l, c = walk(500, 3)
    r = O.smb(o, h, l, c, swing_size=4)
    rng = np.random.default_rng(9)
    assert same_all(r, O.smb(rng.normal(0.0, 1e6, 500), h, l, c, swing_size=4))
    assert same_all(r, O.smb(o, h, l, c, v=rng.uniform(0.0, 1e9, 500), swing_size=4))
    for kw in (dict(bos_conf_type="Wicks"), dict(range_src="close"), dict(stats="trade")):
        assert same_all(O.smb(o, h, l, c, swing_size=4, **kw), O.smb(o * 0 + 1, h, l, c, swing_size=4, **kw))


def test_short_and_empty_series():
    e = O.smb(*(np.array([], np.float64) for _ in range(4)))
    assert all(e[k].shape == (0,) and e[k].dtype == O.DTYPES[k] for k in O.KEYS)
    st = O.stats_table(e)
    assert st["Total Signals"] == 0 and all(math.isnan(st[k]) for k in ("TP1 Win Rate", "TP2 Win Rate",
                                                                         "TP3 Win Rate"))
    o, h, l, c = walk(50, 4)                     # bars 0-49: the first swing could be confirmed on bar 50
    r = O.smb(o, h, l, c)
    for k in ("piv_hi", "piv_lo", "prev_high", "prev_low", "prev_high_index", "prev_low_index"):
        assert np.isnan(r[k]).all(), k
    for k in O.BOOL_KEYS:
        assert not r[k].any(), k
    for k in O.INT8_KEYS + O.INT64_KEYS:
        assert np.all(r[k] == 0), k
    assert same(r["range"], h - l) and same(r["dist"], (h - l) / 3)
    for k in ("tp", "tp1", "tp2", "sl"):
        assert np.all(r[k] == 0.0) and not np.signbit(r[k]).any(), k        # the var initial value 0.0, not na
    one = O.smb(o[:1], h[:1], l[:1], c[:1], swing_size=1)
    assert one["range"][0] == h[0] - l[0] and one["length"][0] == 0 and not trigger(one)[0]


# ───────────────────────────── 1. the call sites ─────────────────────────────

@pytest.mark.parametrize("S", [1, 2, 3, 5, 25])
def test_pivot_call_site_equals_house_helper(S):
    o, h, l, c = walk(4000, 10 + S, p0=100.0, vol=1.0, grid=0.5)
    found = {}
    for ties in ("strict", "left", "right"):
        r = O.smb(o, h, l, c, swing_size=S, ties=ties)
        assert same(r["piv_hi"], W.pivots(h, S, True, ties)), ties
        assert same(r["piv_lo"], W.pivots(l, S, False, ties)), ties
        found[ties] = r
    r = O.smb(o, h, l, c, swing_size=S, ties="both")
    for key, x, red in (("piv_hi", h, np.max), ("piv_lo", l, np.min)):
        exp = np.full(len(x), np.nan)
        for t in range(2 * S, len(x)):
            cand = x[t - S]
            if cand == red(x[t - 2 * S:t + 1]):           # not beaten by any neighbour: equal values pass
                exp[t] = cand
        assert same(r[key], exp), key
    # the grid makes ties, so the four rules give four different swing sets (the test is sharp)
    sets = {k: frozenset(np.flatnonzero(~np.isnan(v["piv_hi"])).tolist()) for k, v in {**found, "both": r}.items()}
    assert len(set(sets.values())) == 4
    assert sets["strict"] < sets["left"] < sets["both"] and sets["strict"] < sets["right"] < sets["both"]


def test_pivot_call_site_and_test_on_their_own():
    src = [1.0, 3.0, 2.0, 5.0, 4.0, 4.0, 6.0]
    assert O.pivot_test(src, 1, 1, 1, "high") == 3.0
    assert O.pivot_test(src, 2, 1, 1, "low") == 2.0
    assert O.pivot_test(src, 0, 1, 1, "high") is None                       # the window leaves the list
    assert O.pivot_test(src, 6, 1, 1, "high") is None
    assert O.pivot_test(src, 4, 1, 1, "low") is None                        # 4 = 4 on the newer side
    assert O.pivot_test(src, 4, 1, 1, "low", "right") == 4.0
    assert O.pivot_test(src, 5, 1, 1, "low", "left") == 4.0
    assert O.pivot_test(src, 5, 1, 1, "low", "right") is None
    site = O.Pivot(2, 2, "high")
    got = [site(x) for x in (1.0, 2.0, 9.0, 2.0, 1.0, 0.5)]
    assert got == [None, None, None, None, 9.0, None]                       # bar 2's swing, known on bar 4
    for bad in (dict(left=0, right=1, mode="high"), dict(left=1, right=1, mode="max"),
                dict(left=1, right=1, mode="high", ties="loose"), dict(left=1.5, right=1, mode="high"),
                dict(left=True, right=1, mode="high")):
        with pytest.raises(ValueError):
            O.Pivot(**bad)


def test_extreme_call_site():
    rng = np.random.default_rng(5)
    x = rng.normal(0.0, 1.0, 600)
    lengths = rng.integers(1, 80, 600)
    hi, lo = O.Extreme("max"), O.Extreme("min")
    for t in range(600):
        n = int(lengths[t])
        a, b = hi(float(x[t]), n), lo(float(x[t]), n)
        if n > t + 1:
            assert a is None and b is None
        else:
            assert a == float(np.max(x[t - n + 1:t + 1])) and b == float(np.min(x[t - n + 1:t + 1]))
    for bad in ("mean", "high"):
        with pytest.raises(ValueError):
            O.Extreme(bad)
    with pytest.raises(ValueError):
        O.Extreme("max")(1.0, 0)


def test_pine_value_helpers():
    assert O.is_na(None) and O.is_na(nan) and not O.is_na(0.0) and not O.is_na(0)
    assert O.nz(None, 7) == 7 and O.nz(nan, 7) == 7 and O.nz(3, 7) == 3
    for f in (O.gt, O.ge, O.lt, O.le):
        assert not f(None, 1.0) and not f(1.0, None) and not f(nan, 1.0) and not f(1.0, nan)
    assert O.gt(2, 1) and O.ge(1, 1) and O.lt(1, 2) and O.le(1, 1) and not O.gt(1, 1) and not O.lt(1, 1)


# ───────────────────────────── 2. the spec's hand cases ─────────────────────────────

def test_H1_a_break_and_its_levels():
    r = run(H1)
    assert O.breaks(r) == [(6, 1, 13.0, 2, 4, "BOS")]
    assert r["piv_hi"][4] == 13.0 and np.isnan(r["piv_hi"]).sum() == 6                  # bar 2's swing, on bar 4
    assert r["piv_lo"][6] == 10.0 and r["prev_low_index"][6] == 4.0                      # bar 4's swing low, on bar 6
    assert r["lh"][4] and not r["hh"][4] and r["ll"][6] and not r["hl"][6]               # first swings: LH, LL
    assert r["prev_swing"].tolist() == [0, 0, 0, 0, 1, 1, -2]
    assert r["high_active"].tolist() == [False] * 4 + [True, True, False]                # 12.4 < 13 on bar 5
    assert r["low_active"][6] and not r["low_broken"].any()
    # the range: x = 6 - 2 = 4, the window is bars 3-6 (the swing bar 2 is left out): 13.5 - 10
    assert r["length"][6] == 4 and xs(r)[6] == 4 and r["range"][6] == 3.5
    assert r["dist"][6] == 3.5 / 3
    assert r["tp"][6] == 14.166666666666666 and r["tp1"][6] == 13.777777777777779
    assert r["tp2"][6] == 13.38888888888889 and r["sl"][6] == 11.833333333333334
    d = 3.5 / 3
    assert (r["tp"][6], r["tp1"][6], r["tp2"][6], r["sl"][6]) == (13 + d, 13 + d * 2 / 3, 13 + d * 1 / 3, 13 - d / 1)
    # the counters: the signal bar's own high 13.5 is above TP2 (trap 9); the position survives its bar (trap 10)
    assert r["tp3s"][6] == 1 and r["tp2s"][6] == 0 and r["tp1s"][6] == 0 and r["total"][6] == 1
    assert (r["active"][6], r["active1"][6], r["active2"][6]) == (1, 1, 0)
    assert r["prev_breakout_dir"][6] == 1 and not r["high_choch"].any()
    # off the break bar, x = 1 and v is the bar's own range
    assert r["range"][:6].tolist() == [h - lo for h, lo, _ in H1[:6]]


def test_H2_a_swallowed_break_and_a_strict_tie():
    r = run(H2)
    assert O.breaks(r) == []
    assert r["piv_hi"][4] == 10.0 and r["piv_lo"][6] == 7.8 and r["piv_hi"][8] == 12.0
    assert r["prev_high"].tolist()[4:] == [10.0, 10.0, 10.0, 10.0, 12.0]
    assert r["high_active"][4:].all()                       # bar 6's wick (12) and bar 7's equal close leave it armed
    # testing first would signal on bar 8 (11.0 > 10, before the new level 12 is installed)
    t = run(H2, order="test")
    assert events(t) == {(8, 1)}
    # a non-strict test would break on bar 7 (10.0 >= 10)
    s = run(H2, break_strict=False)
    assert events(s) == {(7, 1)} and s["prev_high"][7] == 10.0 and s["length"][7] == 7 - 2


def test_H3_pivot_ties():
    got = {ties: run(H3, ties=ties) for ties in O.READINGS["ties"]}
    assert np.isnan(got["strict"]["piv_hi"]).all() and O.breaks(got["strict"]) == []    # equal highs: no swing
    assert np.flatnonzero(~np.isnan(got["right"]["piv_hi"])).tolist() == [4]            # bar 2, equal on its right
    assert np.flatnonzero(~np.isnan(got["left"]["piv_hi"])).tolist() == [5]             # bar 3, equal on its left
    assert np.flatnonzero(~np.isnan(got["both"]["piv_hi"])).tolist() == [4, 5]
    assert O.breaks(got["right"]) == [(7, 1, 12.0, 2, 5, "BOS")]
    assert O.breaks(got["left"]) == [(7, 1, 12.0, 3, 4, "BOS")]
    assert O.breaks(got["both"]) == [(7, 1, 12.0, 3, 4, "BOS")]                         # the newer one replaced it
    for ties, r in got.items():
        assert np.isnan(r["piv_lo"]).all(), ties


def test_H4_replacement():
    r = run(H4)
    assert r["piv_hi"][4] == 20.0 and r["piv_hi"][9] == 15.0 and r["piv_lo"][7] == 11.0
    assert r["lh"][9] and not r["hh"][9]                                   # 15 < 20: LH, and it replaces the level
    assert r["prev_high"][8] == 20.0 and r["prev_high"][9] == 15.0 and r["prev_high_index"][9] == 7.0
    assert r["high_active"][8] and r["high_active"][9]                     # 20 was never broken, 15 re-arms
    assert O.breaks(r) == [(10, 1, 15.0, 7, 3, "BOS")]                      # 17 breaks the new level only
    assert not r["high_active"][11] and not r["high_broken"][11]            # 21 > 20: nothing, the side is disarmed
    for rep in ("extreme", "first"):
        q = run(H4, replace=rep)
        assert q["prev_high"][9] == 20.0 and q["prev_high_index"][9] == 2.0, rep
        assert q["lh"][9], rep                                              # the label is computed all the same
        assert O.breaks(q) == [(11, 1, 20.0, 2, 9, "BOS")], rep


def test_H5_consecutive_signal_bars():
    r = run(H5)
    assert O.breaks(r) == [(7, 1, 13.0, 2, 5, "BOS"), (8, -1, 9.0, 4, 4, "CHoCH")]
    assert trigger(r).tolist()[6:] == [0, 1, 1]
    # bar 7 (after a bar without a signal): x = 5, bars 3-7, v = 13.6 - 9 = 4.6
    d7 = 4.6 / 3
    assert r["range"][7] == 13.6 - 9 and r["dist"][7] == (13.6 - 9) / 3
    assert abs(r["tp"][7] - (13 + d7)) < 1e-12 and r["sl"][7] == 13 - r["dist"][7] / 1
    assert r["active"][7] == 1                                     # neither TP (14.53) nor SL (11.47) is touched
    # bar 8 (right after a signal bar): x = 4, bars 5-8, v = 13.8 - 8 = 5.8; SL = 9 + 1.933 = 10.933
    assert r["range"][8] == 13.8 - 8 and r["sl"][8] == 9 + r["dist"][8] / 1 and r["tp"][8] == 9 - r["dist"][8]
    assert not r["high_active"][8] and not r["low_active"][8]
    assert H5[8][0] > r["sl"][8]                                   # the bar's high 13.8 is above the bearish SL
    assert r["active"][8] == 0                                     # trap 10: the end is tested on this signal bar
    assert run(H5, end_test="always_skip")["active"][8] == -1      # the alternative skips it
    # the trackers and counters: TP2 hit on both signal bars (13.6 > 13.511; 8 < 8.356), TP1 on neither
    assert r["tp3s"].tolist()[6:] == [0, 1, 2] and r["tp2s"][8] == 0 and r["tp1s"][8] == 0
    assert (r["active1"][8], r["active2"][8]) == (-1, 0)
    assert r["total"][8] == 2 and r["prev_breakout_dir"][8] == -1


def test_H5_same_side_breaks_on_adjacent_bars():
    """Under the script's order two breaks of one side can never fall on adjacent bars. A side re-arms only on a bar
    that confirms a swing, which that bar cannot break (its high is below the swing). And a swing confirmed on the
    breaking bar itself would have been the level of that bar's test. So the spec's "two bullish breaks on adjacent
    bars" (H5) needs the test-first reading. H5 above uses the pair that is possible: bullish, then bearish."""
    for seed in range(6):
        for S in (1, 2, 3):
            for bos in O.BOS_TYPES:
                o, h, l, c = walk(3000, 100 + seed, grid=0.5 if seed % 2 else None)
                r = O.smb(o, h, l, c, swing_size=S, bos_conf_type=bos)
                assert not np.any(r["high_broken"][1:] & r["high_broken"][:-1]), (seed, S, bos)
                assert not np.any(r["low_broken"][1:] & r["low_broken"][:-1]), (seed, S, bos)
    # the test-first reading makes it possible. The level A = 13 (bar 2) breaks on bar 7 (close 13.4), the bar that
    # confirms the swing B = 14 (bar 5, a wick above A that closed below it), and B breaks on bar 8 (close 14.2).
    # The script installs B first on bar 7, so A's break is swallowed there (trap 3) and only bar 8 signals.
    rows = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.2), (14, 11, 12.5),
            (13.2, 12, 12.8), (13.6, 12.5, 13.4), (14.5, 13.5, 14.2)]
    r = run(rows)
    assert r["piv_hi"][4] == 13.0 and r["piv_hi"][7] == 14.0
    assert O.breaks(r) == [(8, 1, 14.0, 5, 3, "BOS")]
    t = run(rows, order="test")
    assert events(t) == {(7, 1), (8, 1)} and trigger(t).tolist()[6:] == [0, 1, 1]


def test_H6_wicks_both_breaks_and_the_bearish_state_wins():
    assert events(run(H6)) == set()                                  # 'Candle Close': the close 10 is inside
    r = run(H6, bos_conf_type="Wicks")
    assert O.breaks(r) == [(7, 1, 13.0, 2, 5, "BOS"), (7, -1, 9.0, 4, 3, "CHoCH")]
    assert r["prev_breakout_dir"][7] == -1 and r["length"][7] == 3 and xs(r)[7] == 3      # the bearish block's
    assert r["range"][7] == 14 - 8.5                                       # bars 5-7
    d = (14 - 8.5) / 3
    assert (r["tp"][7], r["tp1"][7], r["tp2"][7], r["sl"][7]) == (9 - d, 9 - d * 2 / 3, 9 - d * 1 / 3, 9 + d / 1)
    assert (r["active"][7], r["active1"][7], r["active2"][7]) == (-1, -1, -1)
    assert r["total"][7] == 2 and trigger(r)[7] == 1
    assert not r["high_active"][7] and not r["low_active"][7]
    assert not r["high_choch"][7] and r["low_choch"][7]               # the bullish block ran first: 1, then CHoCH
    assert r["active"][7] == -1 and H6[7][0] > r["sl"][7]              # SL touched, but the first signal bar is exempt


# ───────────────────────────── 3. the traps (spec section 8) ─────────────────────────────

def test_trap01_pivot_ties():
    """Strict on both sides by default; the alternatives are those of H3 and of the house helper (section 1)."""
    test_H3_pivot_ties()
    o, h, l, c = walk(3000, 21, p0=100.0, vol=1.0, grid=0.5)
    base = events(O.smb(o, h, l, c, swing_size=3))
    for ties in ("left", "right", "both"):
        assert events(O.smb(o, h, l, c, swing_size=3, ties=ties)) != base, ties      # sharp on a tie grid


def test_trap02_the_confirmation_delay():
    r = run(H1)
    assert np.isnan(r["prev_high"][:4]).all() and r["prev_high"][4] == 13.0 and r["prev_high_index"][4] == 2.0
    q = run(H1, pivot_at="pivot")                                    # the look-ahead: installed on bar 2 itself
    assert np.isnan(q["prev_high"][:2]).all() and q["prev_high"][2] == 13.0 and q["prev_high_index"][2] == 2.0
    assert q["piv_hi"][2] == 13.0 and np.isnan(q["piv_hi"][4])
    # it reads bars 3-4 on bar 2: cut after bar 2 and the swing is gone
    cut = O.smb(*(x[:3] for x in bars(H1)), swing_size=2, pivot_at="pivot")
    assert np.isnan(cut["prev_high"][2]) and not same(cut["prev_high"], q["prev_high"][:3])
    cut = O.smb(*(x[:3] for x in bars(H1)), swing_size=2)
    assert same_all(cut, {k: v[:3] for k, v in r.items()})


def test_trap03_update_before_test():
    """H2's bar 8: the new swing (12) is installed before the test, so 11.0 > 10 is lost."""
    r = run(H2)
    assert not r["high_broken"][8] and r["prev_high"][8] == 12.0 and r["high_active"][8]
    t = run(H2, order="test")
    assert t["high_broken"][8] and t["high_active"][8]               # broken, then re-armed by the new swing
    assert t["prev_high"][8] == 12.0 and t["length"][8] == 2         # the main body reads MS's (new) values


def test_trap04_replacement():
    test_H4_replacement()


def test_trap04_extreme_on_an_equal_swing():
    """The reconciled tie rule of "extreme" (``porting/smb.md``): only a swing that would make the armed level less
    extreme is refused, so an EQUAL swing replaces it, as the script does (L33-L35); this file's draft kept the older
    level. Level 13 (bar 2) armed; an equal swing 13 (bar 6), labelled HH (L27's >=), is confirmed on bar 8; bar 9
    closes 14 and breaks it. Under "extreme" the level is bar 6's (span 3, as in the script); keeping the unbroken
    level ("first") keeps bar 2's (span 7). The mirror: an equal swing low, labelled HL (L37), replaces the armed low."""
    rows = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.5), (12, 10.2, 11.5),
            (13, 11, 12.5), (12.5, 11.2, 12), (12.2, 11.1, 11.8), (14.2, 12, 14)]
    r, q, f = run(rows), run(rows, replace="extreme"), run(rows, replace="first")
    assert r["piv_hi"][8] == 13.0 and r["prev_high"][7] == 13.0 and r["high_active"][7] and r["hh"][8]
    assert same_all(q, r)
    assert O.breaks(q) == [(9, 1, 13.0, 6, 3, "BOS")] and q["range"][9] == 14.2 - 11.1
    assert O.breaks(f) == [(9, 1, 13.0, 2, 7, "BOS")] and f["range"][9] == 14.2 - 10.0
    o, h, l, c = bars(rows)
    m = {rep: O.smb(-o, -l, -h, -c, swing_size=2, replace=rep) for rep in ("always", "extreme", "first")}
    assert same_all(m["extreme"], m["always"]) and m["extreme"]["hl"][8]
    assert O.breaks(m["extreme"]) == [(9, -1, -13.0, 6, 3, "BOS")] and O.breaks(m["first"])[0][3:5] == (2, 7)


def test_trap05_one_break_per_level():
    rows = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.2), (13.6, 11, 13.5),
            (13.2, 12, 12.5), (13.9, 12.4, 13.8)]
    r = run(rows)
    assert O.breaks(r) == [(5, 1, 13.0, 2, 3, "BOS")]
    assert not r["high_active"][5:].any()                            # 12.5 back below, 13.8 above again: nothing
    q = run(rows, rearm=True)
    assert O.breaks(q) == [(5, 1, 13.0, 2, 3, "BOS"), (7, 1, 13.0, 2, 5, "BOS")]
    assert q["high_active"].tolist()[5:] == [False, True, False]     # re-armed at bar 6's close (12.5 <= 13)


def test_trap06_strict_break():
    r = run(H2)
    assert H2[7][2] == r["prev_high"][7] and not r["high_broken"][7]                 # a close equal to the level
    assert events(run(H2, break_strict=False)) == {(7, 1)}
    # the mirror for lows: negate H2, the equal close is now on the low level
    o, h, l, c = bars(H2)
    m = O.smb(-o, -l, -h, -c, swing_size=2)
    assert not m["low_broken"].any() and m["prev_low"][7] == -10.0 and c[7] == 10.0
    assert events(O.smb(-o, -l, -h, -c, swing_size=2, break_strict=False)) == {(7, -1)}


def test_trap07_the_range_window():
    rows = [(10, 9, 9.5), (11, 10, 10.5), (13, 8, 12), (12, 10.5, 11), (11.5, 10, 10.2), (12.5, 10.1, 12.4),
            (13.5, 12, 13.2)]                                      # H1 with a long lower wick on the swing bar 2
    r = run(rows)
    assert O.breaks(r) == [(6, 1, 13.0, 2, 4, "BOS")] and r["piv_lo"][4] == 8.0
    assert xs(r)[6] == 4 and r["range"][6] == 13.5 - 10              # bars 3-6: the wick at 8 is left out
    w = run(rows, window="with_swing")
    assert w["length"][6] == 4 and w["range"][6] == 13.5 - 8         # x = length + 1 = 5: bars 2-6
    assert w["sl"][6] == 13 - (13.5 - 8) / 3 and r["sl"][6] == 13 - (13.5 - 10) / 3
    k = run(rows, range_src="close")
    assert xs(k)[6] == 4 and k["range"][6] == 13.2 - 10.2            # the closes of bars 3-6
    assert events(w) == events(k) == events(r)
    assert same(w["range"][:6], r["range"][:6])                       # off the break bar x = 1 under both
    assert same(k["range"][:6], np.zeros(6))                          # one close: highest - lowest = 0


def test_trap08_level_arithmetic():
    rows = H1[:6] + [(14.65, 12, 13.2)]                               # v = 14.65 - 10 = 4.65, dist = 1.55
    r = run(rows)
    q = run(rows, level_ops="factor")
    d = r["dist"][6]
    assert r["range"][6] == 14.65 - 10 and d == (14.65 - 10) / 3
    assert r["tp2"][6] == 13 + (d * 1) / 3 == 13.516666666666667
    assert q["tp2"][6] == 13 + d * (1 / 3) == 13.516666666666666     # one bit lower
    assert r["tp1"][6] == q["tp1"][6] == 13 + (d * 2) / 3 and r["sl"][6] == q["sl"][6] == 13 - d
    assert r["tp"][6] == q["tp"][6] == 13 + d
    assert same_all(r, q, [k for k in O.KEYS if k != "tp2"])


def test_trap09_the_stats():
    # (a) H1: the signal bar's own high counts for TP2 (tp3s)
    assert run(H1)["tp3s"][6] == 1 and run(H1, stats="trade")["tp3s"][6] == 0
    # (b) tp1s counts twice: the signal bar's high (16) and the next bar's (15.5) are both above TP = 15
    rows = H1[:6] + [(16, 12, 13.2), (15.5, 14, 15)]
    r = run(rows)
    assert (r["tp"][6], r["tp1"][6], r["tp2"][6], r["sl"][6]) == (15.0, 13 + 4 / 3, 13 + 2 / 3, 11.0)
    assert r["tp1s"].tolist()[6:] == [1, 2] and r["tp2s"][7] == 1 and r["tp3s"][7] == 1
    assert r["active"].tolist()[6:] == [1, 0]                        # kept on the signal bar, ended on bar 7
    q = run(rows, stats="trade")
    assert q["tp1s"].tolist()[6:] == [0, 1] and q["tp2s"].tolist()[6:] == [0, 1] and q["tp3s"].tolist()[6:] == [0, 1]
    assert same(q["active"], r["active"])
    # (c) active1 survives the stop: stopped on bar 7 (11.5 < SL 11.83), TP1 (13.78) reached on bar 8 all the same
    rows = H1 + [(12.5, 11.5, 12), (13.9, 12.5, 13.5)]
    r = run(rows)
    assert r["active"].tolist()[6:] == [1, 0, 0] and r["active1"].tolist()[6:] == [1, 1, 0]
    assert r["tp2s"].tolist()[6:] == [0, 0, 1] and r["tp3s"][8] == 1 and r["tp1s"][8] == 0
    q = run(rows, stats="trade")
    assert q["active1"].tolist()[6:] == [1, 0, 0] and q["active2"].tolist()[6:] == [1, 0, 0]
    assert q["tp2s"][8] == 0 and q["tp3s"][8] == 0 and q["tp1s"][8] == 0
    # the table's shifted names (L191-L193, L236-L281)
    st = O.stats_table(r)
    assert st == {"Total Signals": 1.0, "TP1 Win Rate": 100.0, "TP2 Win Rate": 100.0, "TP3 Win Rate": 0.0}


def test_trap10_the_position_end():
    rows = H1[:6] + [(13.5, 11.7, 13.2), (12.4, 11.6, 12)]           # the signal bar's low 11.7 < SL 11.83
    r = run(rows)
    assert trigger(r)[6] == 1 and rows[6][1] < r["sl"][6]
    assert r["active"].tolist()[6:] == [1, 0]                        # exempt on its bar, ended on the next
    assert same(run(rows, end_test="always_skip")["active"], r["active"])
    test_H5_consecutive_signal_bars()                                # a signal bar after a signal bar: not exempt


def test_trap11_both_breaks_on_one_bar():
    test_H6_wicks_both_breaks_and_the_bearish_state_wins()


def test_trap12_choch_labels():
    r = run(H5)
    assert [e[5] for e in O.breaks(r)] == ["BOS", "CHoCH"]            # the first break is BOS (prevBreakoutDir 0)
    off = run(H5, choch=False)
    assert not off["high_choch"].any() and not off["low_choch"].any()
    assert same_all(off, r, [k for k in O.KEYS if k not in ("high_choch", "low_choch")])
    rows = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.2), (13.6, 11, 13.5),
            (13.2, 12, 12.5), (13.9, 12.4, 13.8)]
    assert [e[5] for e in O.breaks(run(rows, rearm=True))] == ["BOS", "BOS"]      # the same side again: BOS


def test_trap13_signals_are_final_at_the_close():
    """``alert()`` fires intrabar on TradingView; on closed bars a signal is decided by the close alone. H2's bar 6
    (a wick through the level, the close below it) is no signal, and no later bar changes an earlier signal."""
    r = run(H2)
    assert H2[6][0] > r["prev_high"][6] and not r["high_broken"][6]
    o, h, l, c = walk(2000, 31)
    full = O.smb(o, h, l, c, swing_size=3)
    for t in np.flatnonzero(trigger(full))[:10]:
        part = O.smb(o[:t + 1], h[:t + 1], l[:t + 1], c[:t + 1], swing_size=3)
        assert trigger(part)[t] == 1 and same(part["high_broken"], full["high_broken"][:t + 1])


def test_trap14_labels_are_unused():
    rows = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.2), (11, 9.5, 10),
            (12, 10.05, 11.5), (13, 11, 12.5), (12, 10.6, 11), (11.8, 10.4, 11.2)]   # equal swing highs (13)
    r = run(rows)
    assert r["piv_hi"][9] == 13.0 == r["prev_high"][8]
    assert r["hh"][9] and not r["lh"][9] and r["prev_swing"][9] == 2         # equal counts as HH (L27)
    q = run(rows, equal_label="lower")
    assert q["lh"][9] and not q["hh"][9] and q["prev_swing"][9] == 1
    assert same_all(q, r, [k for k in O.KEYS if k not in LABELS])           # the labels feed nothing
    o, h, l, c = bars(rows)                                                 # the mirror: equal swing lows
    m = O.smb(-o, -l, -h, -c, swing_size=2)
    assert m["hl"][9] and not m["ll"][9] and m["prev_swing"][9] == -1        # equal counts as HL (L37)
    assert O.smb(-o, -l, -h, -c, swing_size=2, equal_label="lower")["ll"][9]
    assert r["lh"][4] and r["ll"][7]                                         # the first swings: LH and LL


def test_trap15_the_data_start():
    """Cutting the first K bars changes a side only until the cut series confirms its first swing of that side. From
    there on the level, its index, the armed flag and the breaks of that side are the same."""
    o, h, l, c = walk(3000, 41)
    S = 5
    full = O.smb(o, h, l, c, swing_size=S)
    early_differs = 0
    for K in range(1, 400, 7):
        part = O.smb(o[K:], h[K:], l[K:], c[K:], swing_size=S)
        assert np.isnan(part["piv_hi"][:2 * S]).all() and np.isnan(part["piv_lo"][:2 * S]).all()
        for piv in ("piv_hi", "piv_lo"):
            assert same(part[piv][2 * S:], full[piv][K + 2 * S:]), (K, piv)            # swings are local
        for piv, keys in (("piv_hi", ("prev_high", "high_active", "high_broken")),
                          ("piv_lo", ("prev_low", "low_active", "low_broken"))):
            first = int(np.flatnonzero(~np.isnan(part[piv]))[0])
            for k in keys:
                assert same(part[k][first:], full[k][K + first:]), (K, k)
            idx = "prev_high_index" if piv == "piv_hi" else "prev_low_index"
            assert same(part[idx][first:] + K, full[idx][K + first:]), (K, idx)
        early_differs += not same(part["prev_high"], full["prev_high"][K:])
    assert early_differs > 40                       # before that, the levels depend on where the data start


# ───────────────────────────── 4. the closed forms ─────────────────────────────

@pytest.mark.parametrize("S, bos, grid, seed", [(1, "Candle Close", None, 51), (2, "Candle Close", 0.5, 52),
                                                (2, "Wicks", None, 53), (3, "Wicks", 0.5, 54),
                                                (5, "Candle Close", None, 55), (25, "Candle Close", None, 56),
                                                (25, "Wicks", None, 57)])
def test_closed_forms_on_random_walks(S, bos, grid, seed):
    o, h, l, c = walk(5000 if S < 25 else 12000, seed, p0=100.0 if grid else 1500.0, vol=1.0 if grid else 2.0,
                      grid=grid)
    r = O.smb(o, h, l, c, swing_size=S, bos_conf_type=bos)
    assert trigger(r).sum() > 20
    check_closed(r, h, l, c, S, bos)
    check_invariants(r, h, l, c, S, bos)
    for ties in ("left", "right"):
        check_closed(O.smb(o, h, l, c, swing_size=S, bos_conf_type=bos, ties=ties), h, l, c, S, bos, ties)


def test_closed_position_with_signals_on_adjacent_bars():
    for rows, kw in ((H5, {}), (H6, dict(bos_conf_type="Wicks"))):
        r = run(rows, **kw)
        o, h, l, c = bars(rows)
        check_closed(r, h, l, c, 2, kw.get("bos_conf_type", "Candle Close"))


# ───────────────────────────── 5. mirror, invariants, truncation ─────────────────────────────

@pytest.mark.parametrize("S, bos, grid", [(2, "Candle Close", None), (3, "Candle Close", 0.5), (25, "Candle Close",
                                                                                               None)])
def test_mirror_symmetry(S, bos, grid):
    o, h, l, c = walk(6000, 61 + S, p0=100.0 if grid else 1500.0, vol=1.0 if grid else 2.0, grid=grid)
    for kw in ({}, dict(rearm=True), dict(stats="trade"), dict(window="with_swing"), dict(range_src="close")):
        check_mirror(o, h, l, c, swing_size=S, bos_conf_type=bos, **kw)


def test_mirror_symmetry_wicks_without_double_breaks():
    for seed in range(70, 90):
        o, h, l, c = walk(1500, seed)
        r = O.smb(o, h, l, c, swing_size=3, bos_conf_type="Wicks")
        if not np.any(r["high_broken"] & r["low_broken"]):
            check_mirror(o, h, l, c, swing_size=3, bos_conf_type="Wicks")
            return
    pytest.fail("no Wicks walk without a bar that breaks both sides")


def test_readings_defaults_are_the_script():
    o, h, l, c = walk(3000, 81)
    r = O.smb(o, h, l, c, swing_size=4)
    assert same_all(r, O.smb(o, h, l, c, swing_size=4, **{k: v[0] for k, v in O.READINGS.items()}))
    assert same_all(r, O.smb(o, h, l, c, swing_size=4, bos_conf_type="Candle Close", choch=True))


def test_every_reading_is_sharp():
    """Each alternative changes some key on some bars, so a port that misread it would be caught."""
    o, h, l, c = walk(6000, 82, p0=100.0, vol=1.0, grid=0.5)
    r = O.smb(o, h, l, c, swing_size=3)
    for k, v in ALTERNATIVES:
        if k == "end_test":                                      # needs two signal bars in a row: H5
            assert not same(run(H5, end_test=v)["active"], run(H5)["active"])
            continue
        if k == "level_ops":                                     # a last-bit difference: trap 8's bars
            rows = H1[:6] + [(14.65, 12, 13.2)]
            assert not same_all(run(rows, level_ops=v), run(rows))
            continue
        assert not same_all(O.smb(o, h, l, c, swing_size=3, **{k: v}), r), (k, v)
    assert not same_all(O.smb(o, h, l, c, swing_size=3, bos_conf_type="Wicks"), r)
    assert not same_all(O.smb(o, h, l, c, swing_size=3, choch=False), r)


@pytest.mark.parametrize("seed, p0, vol, S", [(91, 1500.0, 2.0, 3), (92, 30000.0, 100.0, 25)])
def test_truncation_invariance(seed, p0, vol, S):
    o, h, l, c = walk(3000, seed, p0, vol)
    full = O.smb(o, h, l, c, swing_size=S)
    ev = np.flatnonzero(trigger(full))
    sw = np.flatnonzero(~np.isnan(full["piv_hi"]))
    cuts = sorted({0, 1, 2 * S - 1, 2 * S, 2 * S + 1, 1500, 2999} | set(ev[:4].tolist()) |
                  {t - 1 for t in ev[:4]} | set(sw[:3].tolist()) | {t - 1 for t in sw[:3]})
    for T in cuts:
        part = O.smb(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], swing_size=S)
        for k in O.KEYS:
            assert same(part[k], full[k][:T + 1]), (T, k)
    o2, h2, l2, c2 = (x.copy() for x in (o, h, l, c))             # a different future changes nothing before it
    T = 1600
    c2[T + 1:] *= 1.5
    h2[T + 1:] = np.maximum(h2[T + 1:] * 1.5, c2[T + 1:])
    l2[T + 1:] = np.minimum(l2[T + 1:] * 0.5, c2[T + 1:])
    other = O.smb(o2, h2, l2, c2, swing_size=S)
    assert all(same(other[k][:T + 1], full[k][:T + 1]) for k in O.KEYS)
    for kw in [{}, dict(bos_conf_type="Wicks")] + [{k: v} for k, v in ALTERNATIVES if k != "pivot_at"]:
        a = O.smb(o, h, l, c, swing_size=S, **kw)
        b = O.smb(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], swing_size=S, **kw)
        assert same_all(b, {k: v[:T + 1] for k, v in a.items()}), kw


def test_the_look_ahead_reading_fails_truncation():
    o, h, l, c = walk(3000, 93)
    S = 5
    full = O.smb(o, h, l, c, swing_size=S, pivot_at="pivot")
    sw = np.flatnonzero(~np.isnan(full["piv_hi"]))
    T = int(sw[3])                                                  # cut on a swing bar: its right side is gone
    part = O.smb(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], swing_size=S, pivot_at="pivot")
    assert np.isnan(part["piv_hi"][T]) and not same(part["prev_high"], full["prev_high"][:T + 1])
    assert np.isnan(part["piv_hi"][-S:]).all()                     # the last S bars can hold no swing


def test_breaks_and_stats_table_helpers():
    r = run(H5)
    rows = O.breaks(r)
    assert rows == [(7, 1, 13.0, 2, 5, "BOS"), (8, -1, 9.0, 4, 4, "CHoCH")]
    assert all(isinstance(x, int) for row in rows for x in (row[0], row[1], row[3], row[4]))
    st = O.stats_table(r)
    assert st["Total Signals"] == 2.0 and st["TP1 Win Rate"] == (2 / 2) * 100.0
    assert st["TP2 Win Rate"] == 0.0 and st["TP3 Win Rate"] == 0.0
    assert O.breaks(run(H2)) == [] and math.isnan(O.stats_table(run(H2))["TP1 Win Rate"])


# ───────────────────────────── 6. the real bars (to 2026-11-13) ─────────────────────────────

END = "2026-11-13"
DV = ("2021-01-01", END)                     # PREREG 3.1: the window the counts below come from (3.4)
TFS = ("1H", "4H", "1D")
REAL_SERIES = {"XAUUSDm": TFS, "BTCUSDm": TFS,
               **{s: ("4H",) for s in ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")}}     # PREREG 5.6, 6.11
# The oracle's counts on the dv decision bars (PREREG 3.1 and 4.1: the bars that close after 2021-01-01 00:00 UTC and
# fill before 2026-11-13 00:00), on load3's bars (29 Nov 2026). Per series: the dv bars and the bullish and bearish
# signals among them; on gold and BTC also the dv signals the look-ahead reading removes (it adds none there), the dv
# signals under replace="extreme", replace="first", rearm=True and 'Wicks', and the dv signals whose range the window
# "with_swing" changes. Counts from dv only (PREREG 3.4): the docstring of the oracle, written before the plan's
# freeze, gives counts over the whole span, and they are not checked here (PREREG 11, item 9).
DV_EXPECTED = {
    ("XAUUSDm", "1H"): dict(bars=34626, bull=206, bear=178, lost=42, extreme=39, first=39, rearm=769, wicks=435,
                            with_swing=6),
    ("XAUUSDm", "4H"): dict(bars=9368, bull=60, bear=43, lost=15, extreme=18, first=18, rearm=184, wicks=112,
                            with_swing=0),
    ("XAUUSDm", "1D"): dict(bars=1512, bull=10, bear=8, lost=1, extreme=5, first=6, rearm=41, wicks=19, with_swing=0),
    ("BTCUSDm", "1H"): dict(bars=51235, bull=293, bear=277, lost=71, extreme=24, first=25, rearm=1164, wicks=672,
                            with_swing=12),
    ("BTCUSDm", "4H"): dict(bars=12815, bull=85, bear=71, lost=17, extreme=14, first=14, rearm=319, wicks=178,
                            with_swing=5),
    ("BTCUSDm", "1D"): dict(bars=2136, bull=15, bear=10, lost=4, extreme=9, first=9, rearm=41, wicks=28, with_swing=1),
    ("EURUSDm", "4H"): dict(bars=9419, bull=54, bear=54),
    ("GBPUSDm", "4H"): dict(bars=9434, bull=53, bear=52),
    ("USDJPYm", "4H"): dict(bars=9431, bull=68, bear=40),
    ("USTECm", "4H"): dict(bars=9191, bull=57, bear=41),
}
DV_SWALLOWED = {("BTCUSDm", "1H"): "2024-03-28 14:00"}      # the one dv break the script swallows (reading 3)
DV_FACTOR_TP1 = {("BTCUSDm", "4H"): 2}                       # dv signals whose tp1 level_ops="factor" changes
DV_MARGIN = 2.8e-6                                           # the closest dv close to an armed level, of the price


@contextlib.contextmanager
def real_step(symbol, tf, step):
    """A step of the real-bar test, which reads bars before 2021-01-01: it reports pass or fail only, with the step's
    name and the error's type (PREREG 3.4; 11, item 9). Neither an assertion's message nor pytest's introspection of
    it, which could name a bar or a value of the whole span, is printed, and the error is not chained to the report.
    Skips pass through."""
    failed = None
    try:
        yield
    except Exception as e:                       # noqa: BLE001 - pass or fail only (PREREG 3.4; 11, item 9)
        failed = type(e).__name__
    if failed is not None:
        raise pytest.fail.Exception(f"real bars, {symbol} {tf}: {step} failed ({failed})", pytrace=False) from None


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """One market's bars of ``REAL_SERIES[symbol]`` from the shim (PREREG 3.3): ``tradeiq3_market.load3(symbol)``, from
    the market's data start to 2026-11-13 00:00 UTC (exclusive), and ``Context3(mk).bars(tf)``, with the tick volume
    and, for BTC, the Binance volume of the klines load3 set (``Context3.volume``, PREREG 2.3), and the dv decision
    mask. Only the arrays the tests read are kept; one market's M1 bars are in memory at a time. Skips when the store
    (or BTC's kline files) is not on this machine."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache.clear()
            mk = None
            with pytest.MonkeyPatch.context() as mp:
                mp.delenv("ALCADEIAS_STORE_DIR", raising=False)  # the repository's own store, as the shim's tests do
                with real_step(symbol, "", "load3"):
                    try:
                        mk = T3.load3(symbol, end=END)                    # written out (3.3)
                    except FileNotFoundError:                   # no store (or no kline files) on this machine
                        mk = None
            if mk is None:
                pytest.skip(f"the tick store (or the Binance kline files) of {symbol} is not on this machine")
            rows = {}
            with real_step(symbol, " / ".join(REAL_SERIES[symbol]), "building the bars"):
                ctx = T3.Context3(mk)
                iz = int(np.searchsorted(mk.t, T3.s_of(END), side="left"))
                for tf in REAL_SERIES[symbol]:
                    b = ctx.bars(tf)
                    binance = np.asarray(ctx.volume(tf), np.float64).copy() if symbol == "BTCUSDm" else None
                    rows[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), o=b.o.copy(), h=b.h.copy(), l=b.l.copy(), c=b.c.copy(),
                                  vol=b.vol.copy(), binance=binance, complete=b.complete.copy(),
                                  dv=(b.tc > T3.s_of(DV[0])) & (b.ex < iz))
                data = NS(bars=rows, end_s=int(mk.end_s), m1_end=int(mk.t[-1]) + 60, klines=mk.klines is not None)
                del ctx, mk
            cache[symbol] = data
        return cache[symbol]
    return get


def bar_at(b, when):
    i = np.flatnonzero(b.t == T3.s_of(when))
    assert i.size == 1, when
    return int(i[0])


def events_dv(r, dv) -> set:
    """The signals (bar, side) on the bars of ``dv``."""
    return {(t, s) for t, s in events(r) if dv[t]}


def same_on(r, q, mask, keys=O.KEYS) -> bool:
    """``same_all`` on the bars of ``mask`` only."""
    return all(same(r[k][mask], q[k][mask]) for k in keys)


@pytest.mark.parametrize("symbol", list(REAL_SERIES))
def test_real_bars(symbol, real):
    data = real(symbol)
    z = T3.s_of(END)
    T = T3.s_of("2021-06-15 12:00")
    for tf, b in data.bars.items():
        key = (symbol, tf)
        exp = DV_EXPECTED[key]
        o, h, l, c, dv = b.o, b.h, b.l, b.c, b.dv
        with real_step(symbol, tf, "nothing at or after 2026-11-13, complete bars, BTC's klines from load3"):
            assert data.end_s == z and data.m1_end <= z and int(b.tc[-1]) <= z and bool(b.complete.all())
            assert data.klines == (symbol == "BTCUSDm") and (b.binance is not None) == (symbol == "BTCUSDm")
            assert bool(dv.any()) and not dv[b.tc >= z].any()
        # the whole span: pass or fail only
        with real_step(symbol, tf, "the contract, and no volume read"):
            r = O.smb(o, h, l, c, v=b.vol)
            assert tuple(r) == O.KEYS and all(r[k].dtype == O.DTYPES[k] and r[k].shape == c.shape for k in O.KEYS)
            assert same_all(r, O.smb(o, h, l, c))
            if b.binance is not None:                              # BTC's Binance volume: load3's klines
                assert len(b.binance) == len(c) and not np.array_equal(b.binance, b.vol)
                assert same_all(r, O.smb(o, h, l, c, v=b.binance))
        with real_step(symbol, tf, "the invariants"):
            check_invariants(r, h, l, c, 25)
        with real_step(symbol, tf, "the closed forms"):
            check_closed(r, h, l, c, 25)
        with real_step(symbol, tf, "the mirror"):
            check_mirror(o, h, l, c)
        with real_step(symbol, tf, "a cut at one T (inside dv)"):
            i = int(np.searchsorted(b.tc, T, side="right")) - 1
            part = O.smb(o[:i + 1], h[:i + 1], l[:i + 1], c[:i + 1])
            assert all(same(part[k], r[k][:i + 1]) for k in O.KEYS)
        # dv: counts
        hb, lb = r["high_broken"], r["low_broken"]
        with real_step(symbol, tf, "the dv counts"):
            assert int(dv.sum()) == exp["bars"]
            assert (int((hb & dv).sum()), int((lb & dv).sum())) == (exp["bull"], exp["bear"])
        if symbol not in ("XAUUSDm", "BTCUSDm"):
            continue                                               # the claim rows read the defaults only (6.11)
        A = events_dv(r, dv)
        trig = trigger(r).astype(bool)
        ev = np.flatnonzero(trig & dv)
        with real_step(symbol, tf, "the facts on dv: no double break, no signal after a signal, no tie at the test, "
                                   "no equal swing"):
            assert not np.any(hb & lb & dv) and not np.any(trig[1:] & trig[:-1] & dv[1:])
            armed_h, armed_l = r["high_active"] | hb, r["low_active"] | lb
            with np.errstate(invalid="ignore"):
                assert not np.any(((armed_h & (c == r["prev_high"])) | (armed_l & (c == r["prev_low"]))) & dv)
                margin = min(np.min((np.abs(c - r["prev_high"]) / c)[armed_h & dv]),
                             np.min((np.abs(c - r["prev_low"]) / c)[armed_l & dv]))
            assert margin > DV_MARGIN
            for piv, prev in (("piv_hi", "prev_high"), ("piv_lo", "prev_low")):
                tt = np.flatnonzero(~np.isnan(r[piv]) & dv)
                assert not np.any(r[piv][tt] == r[prev][tt - 1]), piv
            assert np.all(r["length"][ev] >= 26)
        with real_step(symbol, tf, "reading 1: the tie readings change nothing on dv"):
            for ties in ("left", "right", "both"):
                assert same_on(O.smb(o, h, l, c, ties=ties), r, dv), ties
        with real_step(symbol, tf, "reading 2: the look-ahead removes dv signals and adds none"):
            B = events_dv(O.smb(o, h, l, c, pivot_at="pivot"), dv)
            assert B <= A and len(A - B) == exp["lost"]
        with real_step(symbol, tf, "reading 3: the swallowed dv break"):
            B = events_dv(O.smb(o, h, l, c, order="test"), dv)
            if key in DV_SWALLOWED:
                assert B - A == {(bar_at(b, DV_SWALLOWED[key]), 1)} and A <= B
            else:
                assert B == A
        with real_step(symbol, tf, "readings 4 and 5: the dv signals"):
            for rep in ("extreme", "first"):
                assert len(events_dv(O.smb(o, h, l, c, replace=rep), dv)) == exp[rep], rep
            B = events_dv(O.smb(o, h, l, c, rearm=True), dv)
            assert A <= B and len(B) == exp["rearm"]
        with real_step(symbol, tf, "readings 6, 11 and 12 change nothing on dv"):
            for kw in (dict(break_strict=False), dict(end_test="always_skip"), dict(equal_label="lower")):
                assert same_on(O.smb(o, h, l, c, **kw), r, dv), kw
        with real_step(symbol, tf, "readings 7 and 8: the same dv signals, other ranges and levels"):
            q = O.smb(o, h, l, c, window="with_swing")
            assert events_dv(q, dv) == A and int(np.sum(q["range"][ev] != r["range"][ev])) == exp["with_swing"]
            q = O.smb(o, h, l, c, range_src="close")
            assert events_dv(q, dv) == A and bool(np.all(q["range"][ev] != r["range"][ev]))
        with real_step(symbol, tf, "reading 9: the last bit of tp1 on dv"):
            q = O.smb(o, h, l, c, level_ops="factor")
            assert same_on(q, r, dv, [k for k in O.KEYS if k not in ("tp1", "tp2")])
            assert int(np.sum(q["tp1"][ev] != r["tp1"][ev])) == DV_FACTOR_TP1.get(key, 0)
            assert int(np.sum(q["tp2"][ev] != r["tp2"][ev])) == 0
        with real_step(symbol, tf, "reading 10 changes only the trackers and the counters"):
            q = O.smb(o, h, l, c, stats="trade")                    # the counters compared, never counted
            assert same_all(q, r, [k for k in O.KEYS if k not in ("active1", "active2", "tp1s", "tp2s", "tp3s")])
        with real_step(symbol, tf, "the input 'Wicks'"):
            q = O.smb(o, h, l, c, bos_conf_type="Wicks")
            assert len(events_dv(q, dv)) == exp["wicks"] and not np.any(q["high_broken"] & q["low_broken"] & dv)
            check_closed(q, h, l, c, 25, "Wicks")
