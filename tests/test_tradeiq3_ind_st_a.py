"""
Port A of the Supertrend (``backtesting/research/tradeiq3_ind_st.py``): its own tests, on synthetic bars only.

1. One test per trap of the specification (``backtest_results/tradeiq_supertrend/survey/spec_st.md`` section 8,
   traps 1-13), named after it, on hand-made bars whose values are worked out in the docstrings. Where an exact tie or
   an exact level is needed the bars are dyadic (prices on a 0.5 grid, ``periods`` 4, ``multiplier`` 1), so every ATR
   and band is exact and can be written down. Each test also runs the wrong reading on the same bars and checks that
   it answers differently: through the port's reading keyword, or, for the misreadings that are not readings of the
   script (an EMA ATR, a fused multiply-add, rounding to 2 decimals, ratcheting only the active band), through
   ``PineScript``, a plain-Python bar-by-bar transcription of the script's computing lines with its own true range,
   SMA and RMA (TradingView's reference ``pine_sma`` / ``pine_rma``).
2. The rest of the specification's hand tests and checklist: the ATRs on 12 hand bars (``periods`` 3) against the
   reference formulas written out; the warm-up (first values) for periods 1, 2, 3, 10, 50, both ATR methods and both
   bar-0 true ranges; the sources; the event structure; outputs, dtypes, copies and input validation.
3. The port against the transcription, bit for bit with NaN on the same bars, on random walks with fine and coarse
   price grids (a 0.5 grid makes exact ties), trending / flat / gapped stretches, periods 1-50, multipliers 0.5-10
   (and 0, negative), both ATR methods, every source and every reading alone and composed.
4. Truncation invariance: the outputs up to bar T do not change when the bars after T are removed (cuts in the
   warm-up, at flips, at the end; every series of 0-30 bars).
5. Third opinions: study 1's verified helpers (``tradeiq_ind.atr`` / ``sma``) and ``external._supertrend`` (the
   classic Supertrend FINAL10, the ladder and the silver studies used), on flip bars, with its documented differences.

Line numbers l. are those of the plain-text copy of the owner's script. No market data is loaded.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
import pytest

from backtesting.research import external as X
from backtesting.research import tradeiq3_ind_st as ST
from backtesting.research import tradeiq_ind as I

NAN = math.nan


def same(a, b) -> bool:
    """Equal values (bit for bit up to the sign of zero), NaN where the other is NaN, same shape."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def outputs_equal(x, y, upto=None) -> bool:
    """Every key of the contract equal (floats bit for bit, NaN to NaN; bool / int8 exactly), on bars [0, upto)."""
    for k in ST.KEYS:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if upto is not None:
            a, b = a[:upto], b[:upto]
        if k in ST.FLOAT_KEYS:
            if not same(a, b):
                return False
        elif not (a.dtype == b.dtype and np.array_equal(a, b)):
            return False
    return True


def events(out):
    """(bar, "buy" / "sell") of every flip."""
    return [(int(t), "buy" if out["buy"][t] else "sell") for t in np.flatnonzero(out["change"])]


# ───────────────────────────── the transcription (the script, bar by bar) ─────────────────────────────

def _pmax(a, b):
    """v4's ``max``: na if either is na, else the greater operand; of two zeros +0.0, whatever the order (the port's
    rule since the reconciliation, trap 12b)."""
    if a != a or b != b:
        return NAN
    if a != b:
        return max(a, b)
    return b if math.copysign(1.0, a) < 0.0 else a


def _pmin(a, b):
    """v4's ``min``: the mirror; of two zeros -0.0, whatever the order."""
    if a != a or b != b:
        return NAN
    if a != b:
        return min(a, b)
    return b if math.copysign(1.0, a) > 0.0 else a


def _sma(xs, n):
    """``pine_sma`` at the last element of ``xs``: na with fewer than n values or an na in the window, else
    ``sum := sum + x[i] / n`` for i = 0 (this bar) .. n - 1."""
    if len(xs) < n:
        return NAN
    s = 0.0
    for i in range(n):
        x = xs[-1 - i]
        if x != x:
            return NAN
        s = s + x / n
    return s


def _fused(s, m, a):
    """``s + m * a`` rounded once, as a fused multiply-add gives it (exact rational arithmetic, then one rounding)."""
    if s != s or a != a:
        return NAN
    return float(Fraction(s) + Fraction(m) * Fraction(a))


class PineScript:
    """
    The script's computing lines (l.5, l.10-20, l.22, l.26, l.36) transcribed bar by bar in plain Python floats,
    with its own true range, ``pine_sma`` and ``pine_rma``; ``run`` returns the contract's arrays plus the raw bands
    (``raw_up``, ``raw_dn``). Keywords: the script's inputs and the port's readings (same names, same defaults), and
    four misreadings that are not readings of the script, used to show that the trap tests are sharp:

    * ``atr_kind``: ``"rma"`` (the script's ``atr()``), ``"ema"`` (an EMA of ``tr(true)``, alpha 2 / (P + 1), seeded
      with the first value) or ``"sma_true"`` (an SMA of ``tr(true)``), in place of ``atr()``;
    * ``fused``: each raw band rounded once, as a fused multiply-add would;
    * ``round2``: the raw bands rounded to 2 decimals (``precision=2`` misread as a computation);
    * ``active_only``: only the band of the previous bar's trend ratchets; the other is its raw value.
    """

    OPTS = dict(atr_kind="rma", fused=False, round2=False, active_only=False)

    def __init__(self, **kw):
        self.p = dict(ST.DEFAULTS)
        self.p.update(ST.READINGS)
        self.o = dict(self.OPTS)
        for k, v in kw.items():
            if k in self.o:
                self.o[k] = v
            elif k in self.p:
                self.p[k] = v
            else:
                raise TypeError(k)

    def run(self, o, h, l, c):
        o, h, l, c = ([float(x) for x in np.asarray(a, np.float64)] for a in (o, h, l, c))
        P, S = self.p, self.o
        n, M = int(P["periods"]), float(P["multiplier"])
        cols = {k: [] for k in ST.KEYS + ("raw_up", "raw_dn")}
        trs_true, trs_var = [], []
        rma = ema = NAN                    # the previous bar's RMA and EMA
        up_h = dn_h = NAN                  # the history of up and dn: their values on the previous bar
        trend_h = None                     # the previous bar's trend; None = na (bar 0)
        for t in range(len(c)):
            # l.5: the source
            src = {"open": o[t], "high": h[t], "low": l[t], "close": c[t], "hl2": (h[t] + l[t]) / 2,
                   "hlc3": (h[t] + l[t] + c[t]) / 3, "ohlc4": (o[t] + h[t] + l[t] + c[t]) / 4}[P["src"]]
            # the true range: tr(true) is high - low on bar 0; v4's variable tr (= tr(false)) is na there
            if t == 0:
                tr_t = h[0] - l[0]
                tr_v = NAN if P["sma_tr0"] == "na" else tr_t
            else:
                tr_t = max(max(h[t] - l[t], abs(h[t] - c[t - 1])), abs(l[t] - c[t - 1]))
                tr_v = tr_t
            trs_true.append(tr_t)
            trs_var.append(tr_v)
            # l.10: atr2, the SMA over n bars of v4's variable tr
            atr2 = _sma(trs_var, n)
            # l.11: the built-in ATR of n bars = pine_rma of tr(true): the SMA of the first n values while the previous
            # value is na, else alpha * x + (1 - alpha) * previous
            alpha = 1.0 / n
            rma = _sma(trs_true, n) if rma != rma else alpha * tr_t + (1 - alpha) * rma
            a2 = 2.0 / (n + 1)
            ema = tr_t if ema != ema else a2 * tr_t + (1 - a2) * ema
            if not P["change_atr"]:
                atr = atr2
            elif S["atr_kind"] == "rma":
                atr = rma
            elif S["atr_kind"] == "ema":
                atr = ema
            else:
                atr = _sma(trs_true, n)
            # l.12, l.15: the raw bands, the source minus and plus the product M * atr
            if S["fused"]:
                ru, rd = _fused(src, -M, atr), _fused(src, M, atr)
            else:
                ru, rd = src - (M * atr), src + (M * atr)
            if S["round2"]:
                ru, rd = (round(x, 2) if x == x else x for x in (ru, rd))
            # l.13, l.16: up1 / dn1 = the previous bar's band, or where that is na this bar's raw band
            raw_fallback = P["nz_fallback"] == "raw"
            up1 = up_h if up_h == up_h else (ru if raw_fallback else 0.0)
            dn1 = dn_h if dn_h == dn_h else (rd if raw_fallback else 0.0)
            # l.14, l.17: up = max(raw, up1) if the previous close > up1, else raw; dn = min(raw, dn1) if that close
            # < dn1, else raw
            c1 = c[t - 1] if t > 0 else NAN
            if P["ratchet_strict"]:
                keep_u, keep_d = c1 > up1, c1 < dn1
            else:
                keep_u, keep_d = c1 >= up1, c1 <= dn1
            if S["active_only"]:
                side = trend_h if trend_h is not None else P["trend0"]
                keep_u, keep_d = keep_u and side == 1, keep_d and side == -1
            up = _pmax(ru, up1) if keep_u else ru
            dn = _pmin(rd, dn1) if keep_d else rd
            # l.18-19: the start value (1 as written) on bar 0, else the previous bar's trend
            trend = trend_h if trend_h is not None else P["trend0"]
            # l.20: -1 turns to +1 on a close above dn1, else +1 turns to -1 on a close below up1, else no change
            lu, ld = (up1, dn1) if P["flip_band"] == "previous" else (up, dn)
            if P["flip_strict"]:
                to_up, to_dn = c[t] > ld, c[t] < lu
            else:
                to_up, to_dn = c[t] >= ld, c[t] <= lu
            trend = 1 if (trend == -1 and to_up) else (-1 if (trend == 1 and to_dn) else trend)
            # l.22, l.26, l.36: the previous trend is na on bar 0, and every comparison with na is false
            if trend_h is None:
                buy = sell = False
                change = bool(P["change_bar0"])
            else:
                buy = trend == 1 and trend_h == -1
                sell = trend == -1 and trend_h == 1
                change = trend != trend_h
            for k, v in (("atr2", atr2), ("atr", atr), ("up", up), ("dn", dn), ("up1", up1), ("dn1", dn1),
                         ("trend", trend), ("line", up if trend == 1 else dn), ("buy", buy), ("sell", sell),
                         ("change", change), ("raw_up", ru), ("raw_dn", rd)):
                cols[k].append(v)
            # the bar's history: its final values (Pine), or its raw bands (the misreading of trap 5)
            up_h, dn_h = (up, dn) if P["prev_band"] == "final" else (ru, rd)
            trend_h = trend
        out = {k: np.array(cols[k], np.float64) for k in ST.FLOAT_KEYS + ("raw_up", "raw_dn")}
        out["trend"] = np.array(cols["trend"], np.int8)
        for k in ("buy", "sell", "change"):
            out[k] = np.array(cols[k], np.bool_)
        return out


# ───────────────────────────── bars ─────────────────────────────

CALM = (101.0, 99.0, 100.0)        # (high, low, close): with periods 4 the true range and the ATR are exactly 2


def bars(rows):
    """[o, h, l, c] from rows of (high, low, close); the open is the previous close (bar 0: its own close)."""
    h, lo, c = (np.array([r[i] for r in rows], np.float64) for i in range(3))
    o = np.concatenate((c[:1], c[:-1]))
    return [o, h, lo, c]


def mirror(b):
    """The price mirror 200 - x (high and low swap places): exact on these dyadic bars; ups become downs. The
    script's start is not symmetric (+1 on bar 0, trap 8), so a mirrored path is run with ``trend0=-1``."""
    o, h, lo, c = b
    return [200.0 - o, 200.0 - lo, 200.0 - h, 200.0 - c]


def hand12():
    """12 bars around 100 (close 100, high / low 100 +- r / 2), so the true range of bar t is r[t] (bar 0 included):
    r = 2, 4, 3, 6, 1, 5, 2, 8, 3, 4, 2, 6."""
    r = [2.0, 4.0, 3.0, 6.0, 1.0, 5.0, 2.0, 8.0, 3.0, 4.0, 2.0, 6.0]
    return bars([(100.0 + x / 2, 100.0 - x / 2, 100.0) for x in r]), r


def random_bars(n, seed, grid=None, start=2000.0, vol=1.0):
    rng = np.random.default_rng(seed)
    c = start + np.cumsum(vol * rng.standard_normal(n))
    h = c + np.abs(vol * rng.standard_normal(n))
    lo = c - np.abs(vol * rng.standard_normal(n))
    o = np.concatenate(([c[0]], c[:-1])) + 0.1 * vol * rng.standard_normal(n)
    if grid is not None:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
        h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    return [o, h, lo, c]


def regime_bars(n, seed, grid=None):
    """Trending, flat and gapped stretches: segments of 30-120 bars drifting -0.6, 0 or +0.6 a bar, each opened by a
    gap of +-15; half of the flat segments are frozen (open = high = low = close: true range 0 after the gap)."""
    rng = np.random.default_rng(seed)
    o, h, lo, c = [], [], [], []
    price = 1000.0
    while len(c) < n:
        k = int(rng.integers(30, 121))
        drift = float(rng.choice([-0.6, 0.0, 0.6]))
        price += float(rng.choice([-15.0, 15.0]))
        frozen = drift == 0.0 and rng.random() < 0.5
        for _ in range(k):
            if frozen:
                op = hi = lw = cl = price
            else:
                op = price + 0.3 * rng.standard_normal()
                cl = price + drift + rng.standard_normal()
                hi = max(op, cl) + abs(rng.standard_normal())
                lw = min(op, cl) - abs(rng.standard_normal())
                price = cl
            o.append(op)
            h.append(hi)
            lo.append(lw)
            c.append(cl)
    o, h, lo, c = (np.array(x[:n]) for x in (o, h, lo, c))
    if grid is not None:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
        h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    return [o, h, lo, c]


# ───────────────────────────── 1. the traps (spec_st.md section 8) ─────────────────────────────

def test_trap01_sma_option_averages_tr_false_and_atr_uses_tr_true():
    """l.10-11: ``atr2``, l.10's SMA over P bars, averages v4's VARIABLE ``tr`` = ``tr(false)``, na on bar 0, so with
    P = 3 it starts at bar 3 (window bars 1-3), while ``atr(3)`` uses ``tr(true)`` (bar 0: high - low) and starts at
    bar 2. The reading ``sma_tr0="hl"`` (bar 0's range inside the SMA) adds exactly one value, atr2 at bar 2, equal to
    the RMA's seed (the same ``pine_sma``); from bar 3 on the windows no longer hold bar 0 and both readings agree. It
    moves the bands' start only with ``change_atr=False`` (bar 3 -> bar 2)."""
    b, r = hand12()
    out = ST.st(*b, periods=3)
    assert np.isnan(out["atr2"][:3]).all() and not np.isnan(out["atr2"][3:]).any()
    assert np.isnan(out["atr"][:2]).all() and not np.isnan(out["atr"][2:]).any()
    assert out["atr2"][3] == (6.0 / 3 + 3.0 / 3) + 4.0 / 3                 # TR(3), TR(2), TR(1): newest first
    for t in range(3, 12):
        assert out["atr2"][t] == (r[t] / 3 + r[t - 1] / 3) + r[t - 2] / 3, t
    hl = ST.st(*b, periods=3, sma_tr0="hl")
    assert np.isnan(hl["atr2"][:2]).all() and hl["atr2"][2] == out["atr"][2] == (3.0 / 3 + 4.0 / 3) + 2.0 / 3
    assert same(hl["atr2"][3:], out["atr2"][3:])
    for k in ST.KEYS:                                   # with atr() in use nothing else changes
        if k != "atr2":
            assert same(hl[k], out[k]) if k in ST.FLOAT_KEYS else np.array_equal(hl[k], out[k]), k
    # with the SMA in use the bands start one bar earlier
    s_na = ST.st(*b, periods=3, change_atr=False)
    s_hl = ST.st(*b, periods=3, change_atr=False, sma_tr0="hl")
    for k in ("atr", "up", "dn", "line", "up1", "dn1"):
        assert np.isnan(s_na[k][:3]).all() and not np.isnan(s_na[k][3:]).any(), k
        assert np.isnan(s_hl[k][:2]).all() and not np.isnan(s_hl[k][2:]).any(), k
    assert same(s_na["atr"], s_na["atr2"]) and same(s_hl["atr"], s_hl["atr2"])
    assert outputs_equal(s_hl, PineScript(periods=3, change_atr=False, sma_tr0="hl").run(*b))


def test_trap02_atr_is_wilder_rma_seeded_with_the_sma():
    """l.11: ``atr(3)`` on the 12 hand bars = ``pine_rma``: na on bars 0-1; at bar 2 the ``pine_sma`` of TR(2), TR(1),
    TR(0) = (3/3 + 4/3) + 2/3 = 2.9999999999999996 (the reference order; ``np.mean``, the seed of
    ``external.wilder``, gives 3.0); then ``alpha * TR + (1 - alpha) * prev``, alpha = 1.0 / 3. The bands are
    ``hl2 -+ 3 * atr``. An SMA (``change_atr=False``) or an EMA of the true range gives other values on every bar
    from bar 3, hence other bands."""
    b, r = hand12()
    out = ST.st(*b, periods=3)
    want = [NAN, NAN, (3.0 / 3 + 4.0 / 3) + 2.0 / 3]
    alpha = 1.0 / 3
    for x in r[3:]:
        want.append(alpha * x + (1 - alpha) * want[-1])
    assert same(out["atr"], want) and want[2] == 2.9999999999999996 and float(np.mean(r[:3])) == 3.0
    assert X.wilder(np.array(r), 3)[2] == 3.0 != out["atr"][2]
    raw_up = 100.0 - (3.0 * np.array(want))
    raw_dn = 100.0 + (3.0 * np.array(want))
    # close 100 and hl2 100 on every bar: up ratchets while 100 > up1, i.e. up = max(raw, up1); dn = min(raw, dn1)
    assert same(out["up"][2:], np.maximum.accumulate(raw_up[2:]))
    assert same(out["dn"][2:], np.minimum.accumulate(raw_dn[2:]))
    sma = ST.st(*b, periods=3, change_atr=False)
    ema = PineScript(periods=3, atr_kind="ema").run(*b)
    for alt_atr in (sma["atr"], ema["atr"]):
        assert np.all(alt_atr[3:] != out["atr"][3:])
        assert np.all(100.0 - (3.0 * alt_atr[3:]) != raw_up[3:])           # other raw bands on every bar
    assert ema["atr"][1] == 0.5 * 4.0 + 0.5 * 2.0                         # the EMA exists from bar 0
    assert not same(sma["up"], out["up"]) and not same(ema["up"], out["up"])
    assert outputs_equal(out, PineScript(periods=3).run(*b))


def test_trap03_plus_one_means_up_the_line_under_price():
    """l.20-21: +1 is the up trend, drawn with the LOWER band under the price (``ta.supertrend`` and the Volume
    SuperTrend AI use -1 for up). A steady rise (close +0.5 a bar, high / low = close +- 0.5) keeps +1 from bar 0
    with no event and the line under every low; a steady fall gives one Sell, after which the trend is -1 and the
    line (the upper band) is above every high."""
    t = np.arange(80, dtype=np.float64)
    c = 100.0 + 0.5 * t
    rise = [np.concatenate((c[:1], c[:-1])), c + 0.5, c - 0.5, c]
    out = ST.st(*rise)
    assert np.all(out["trend"] == 1) and not out["change"].any()
    assert np.all(out["line"][9:] == out["up"][9:]) and np.all(out["line"][9:] < rise[2][9:])
    fall = mirror(rise)
    f = ST.st(*fall)
    ev = events(f)
    assert len(ev) == 1 and ev[0][1] == "sell"
    s = ev[0][0]
    assert np.all(f["trend"][:s] == 1) and np.all(f["trend"][s:] == -1)
    assert np.all(f["line"][s:] == f["dn"][s:]) and np.all(f["line"][s:] > fall[1][s:])


def test_trap04a_the_flip_tests_the_previous_bars_band_not_the_current_one():
    """l.20 compares the close with ``up1`` = the PREVIOUS bar's final band; ``ta.supertrend`` compares it with this
    bar's band after the ratchet. P = 4, M = 1, bars 0-9 calm (high 101, low 99, close 100): TR = ATR = 2, up = 98,
    dn = 102. Bar 10 is 10 wide (high 110, low 100, close 100): TR = 10, ATR = 10/4 + 0.75 * 2 = 4, up = max(105 - 4,
    98) = 101, dn = min(109, 102) = 102. Its close, 100, lies between up1 = 98 and up = 101: the script holds +1, the
    current-band reading sells at bar 10. On bar 11 (calm) the script's up1 is 101 > close 100: it sells there, one
    bar later; up resets to 100 - 3.5 = 96.5 (the close of bar 10 was not above 101). The mirror gives Buys."""
    b = bars([CALM] * 10 + [(110.0, 100.0, 100.0)] + [CALM] * 3)
    out = ST.st(*b, periods=4, multiplier=1.0)
    assert np.all(out["atr"][3:10] == 2.0) and out["atr"][10] == 4.0 and out["atr"][11] == 3.5
    assert out["up1"][10] == 98.0 and out["up"][10] == 101.0 and out["dn"][10] == 102.0
    assert out["up1"][11] == 101.0 and out["up"][11] == 96.5
    assert events(out) == [(11, "sell")]
    cur = ST.st(*b, periods=4, multiplier=1.0, flip_band="current")
    assert events(cur) == [(10, "sell")]
    assert same(cur["up"], out["up"]) and same(cur["dn"], out["dn"])        # the bands do not depend on the trend
    m = ST.st(*mirror(b), periods=4, multiplier=1.0, trend0=-1)
    mc = ST.st(*mirror(b), periods=4, multiplier=1.0, trend0=-1, flip_band="current")
    assert events(m) == [(11, "buy")] and events(mc) == [(10, "buy")]
    assert same(m["dn"], 200.0 - out["up"]) and np.array_equal(m["trend"], -out["trend"])
    for kw in ({}, {"flip_band": "current"}):
        assert outputs_equal(ST.st(*b, periods=4, multiplier=1.0, **kw), PineScript(periods=4, multiplier=1.0,
                                                                                    **kw).run(*b))


def tie_bars():
    """P = 4, M = 1; bars 0-9 calm (up 98, dn 102, ATR 2), then
    bar 10 (101 / 97, close 98): TR 4, ATR 2.5, up = max(99 - 2.5, 98) = 98, dn = min(101.5, 102) = 101.5; the close
         is EXACTLY on up1 = 98: no flip (strict ``<``);
    bar 11 (99 / 97, close 98): ATR 2.375; close[1] = 98 is not ABOVE up1 = 98, so up RESETS to 98 - 2.375 = 95.625;
         dn = min(100.375, 101.5) = 100.375;
    bar 12 (98 / 96, close 97): ATR 2.28125, up = max(94.71875, 95.625) = 95.625, no flip (97 > 95.625);
    bar 13 (same): ATR 2.2109375, up = 95.625, dn = 99.2109375."""
    return bars([CALM] * 10 + [(101.0, 97.0, 98.0), (99.0, 97.0, 98.0), (98.0, 96.0, 97.0), (98.0, 96.0, 97.0)])


def test_trap04b_a_previous_close_exactly_on_the_band_resets_it():
    """l.14 holds the band only on a previous close strictly above ``up1``, so after a close exactly on the band the
    band resets to its raw value (``ta.supertrend`` keeps it: its band holds unless the new raw band is higher or
    the previous close is below the previous band). On ``tie_bars`` the script's up is 95.625 on bar 11
    and no flip follows; with ``ratchet_strict=False`` up stays 98 and the close 97 of bar 12 sells. The mirror is the
    same for the upper band."""
    b = tie_bars()
    out = ST.st(*b, periods=4, multiplier=1.0)
    assert out["atr"][10] == 2.5 and out["atr"][11] == 2.375 and out["atr"][12] == 2.28125
    assert out["up"][10] == 98.0 and out["up"][11] == 95.625 and out["up"][12] == 95.625 and out["up"][13] == 95.625
    assert out["dn"][10] == 101.5 and out["dn"][11] == 100.375 and out["dn"][13] == 99.2109375
    assert events(out) == []
    alt = ST.st(*b, periods=4, multiplier=1.0, ratchet_strict=False)
    assert alt["up"][11] == 98.0 and alt["up"][12] == 98.0 and events(alt) == [(12, "sell")]
    assert alt["up"][13] == 97.0 - 2.2109375                              # reset after the close below 98
    mo = ST.st(*mirror(b), periods=4, multiplier=1.0, trend0=-1)
    ma = ST.st(*mirror(b), periods=4, multiplier=1.0, trend0=-1, ratchet_strict=False)
    assert mo["dn"][11] == 200.0 - 95.625 and ma["dn"][11] == 102.0 and events(mo) == [] and events(ma) == [(12, "buy")]
    for kw in ({}, {"ratchet_strict": False}):
        assert outputs_equal(ST.st(*b, periods=4, multiplier=1.0, **kw), PineScript(periods=4, multiplier=1.0,
                                                                                    **kw).run(*b))


def test_trap05_the_previous_band_is_the_final_one_after_its_ratchet():
    """l.13 reads the previous bar's FINAL band (after the ``:=`` of l.14), not its raw band. P = 4, M = 1,
    TR = ATR = 2 throughout: calm to bar 5 (up 98), a rise of 1 a bar to close 104 at bar 9 (up 99, 100, 101, 102),
    then closes 103.5, 102.25, 101.5, 100.5: the raw lower band falls to 101, 100.5, 99.25, 98.5 while the band is
    held at 102 on bars 10-12 (two bars and more where the ratchet held). The close 101.5 of bar 12 is below up1 =
    102: Sell. Reading the previous RAW band, up1 of bar 12 is 100.5 and nothing flips."""
    rise = [(m + 1, m - 1, m) for m in (101.0, 102.0, 103.0, 104.0)]
    b = bars([CALM] * 6 + rise + [(104.0, 102.0, 103.5), (103.5, 101.5, 102.25), (102.25, 100.25, 101.5),
                                  (101.5, 99.5, 100.5)])
    out = ST.st(*b, periods=4, multiplier=1.0)
    assert np.all(out["atr"][3:] == 2.0)
    assert out["up"][6:13].tolist() == [99.0, 100.0, 101.0, 102.0, 102.0, 102.0, 102.0] and out["up"][13] == 98.5
    assert events(out) == [(12, "sell")] and out["up1"][12] == 102.0 and b[3][12] == 101.5
    raw = ST.st(*b, periods=4, multiplier=1.0, prev_band="raw")
    assert raw["up1"][12] == 100.5 and raw["up1"][13] == 99.25 and events(raw) == []
    assert events(ST.st(*mirror(b), periods=4, multiplier=1.0, trend0=-1)) == [(12, "buy")]
    for kw in ({}, {"prev_band": "raw"}):
        assert outputs_equal(ST.st(*b, periods=4, multiplier=1.0, **kw), PineScript(periods=4, multiplier=1.0,
                                                                                    **kw).run(*b))


def test_trap06_the_nz_fallback_is_this_bars_raw_band_not_zero():
    """l.13 / l.16: where the previous band is na, ``up1`` / ``dn1`` fall back to this bar's raw band. The script's
    defaults; bars 0-8 calm (100.5 / 99.5, close 100: TR 1), bar 9 21 wide (110.5 / 89.5) closing on its low: ATR(9) =
    21/10 + 9 x 1/10 = 3.000000000000001, so the bar spans 7 ATR. up1 of bar 9 = its own raw band 100 - 3 ATR = 91.0
    and the close 89.5 is below it: Sell on bar 9, the first bar with an ATR. With the fallback 0 (``ta.supertrend``'s
    ``nz``) up1 and dn1 are 0.0 on bars 0-9, the test of bar 9 is 89.5 < 0, and the Sell comes on bar 10 (close 89.5 <
    up(9) = 91). ``external._supertrend`` applies no test on its first bar either (its documented difference 3)."""
    b = bars([(100.5, 99.5, 100.0)] * 9 + [(110.5, 89.5, 89.5), (90.5, 88.5, 89.5), (90.5, 88.5, 89.5)])
    out = ST.st(*b)
    atr9 = 21.0 / 10
    for _ in range(9):
        atr9 = atr9 + 1.0 / 10
    assert out["atr"][9] == atr9 == 3.000000000000001 and 21.0 / atr9 > 6.99
    assert out["up1"][9] == out["up"][9] == 100.0 - (3.0 * atr9) == 91.0 and out["dn1"][9] == 109.0
    assert events(out) == [(9, "sell")] and out["trend"][9] == -1
    zero = ST.st(*b, nz_fallback="zero")
    assert np.all(zero["up1"][:10] == 0.0) and np.all(zero["dn1"][:10] == 0.0)
    assert np.isnan(zero["up"][:9]).all() and zero["up"][9] == 91.0 and zero["up1"][10] == 91.0
    assert events(zero) == [(10, "sell")]
    ext = X._supertrend(b[1], b[2], b[3], out["atr"], 3.0)
    assert ext[9] == 1 and ext[10] == -1 and np.all(ext[:9] == 0)
    # the zero fallback lifts a negative first raw band to 0 (after a close above 0); the script keeps it
    tiny = bars([(2.0, 0.01, 1.0)] * 12)
    assert ST.st(*tiny)["up"][9] < 0.0 and ST.st(*tiny, nz_fallback="zero")["up"][9] == 0.0
    for kw in ({}, {"nz_fallback": "zero"}):
        assert outputs_equal(ST.st(*b, **kw), PineScript(**kw).run(*b))
        assert outputs_equal(ST.st(*tiny, **kw), PineScript(**kw).run(*tiny))


def test_trap07_strict_tests_equality_resets_the_band_and_does_not_flip():
    """l.14, l.17, l.20 are strict. On ``tie_bars``: bar 10's close equals up1 (98) exactly: no flip, Sell with
    ``flip_strict=False``; bar 11's previous close equals up1 exactly: the band resets (95.625), it keeps 98 with
    ``ratchet_strict=False`` (trap 4b); with both non-strict the Sell comes on bar 10. The mirror gives the same for
    the upper band and Buys."""
    b = tie_bars()
    kw = dict(periods=4, multiplier=1.0)
    out = ST.st(*b, **kw)
    assert b[3][10] == out["up1"][10] == 98.0 and b[3][10] == out["up1"][11]
    assert events(out) == []
    assert events(ST.st(*b, flip_strict=False, **kw)) == [(10, "sell")]
    assert events(ST.st(*b, ratchet_strict=False, **kw)) == [(12, "sell")]
    both = ST.st(*b, flip_strict=False, ratchet_strict=False, **kw)
    assert events(both) == [(10, "sell")] and both["up"][11] == 98.0
    m = mirror(b)
    assert events(ST.st(*m, trend0=-1, **kw)) == []
    assert events(ST.st(*m, trend0=-1, flip_strict=False, **kw)) == [(10, "buy")]
    for alt in ({}, {"flip_strict": False}, {"ratchet_strict": False}, {"flip_strict": False, "ratchet_strict": False}):
        assert outputs_equal(ST.st(*b, **kw, **alt), PineScript(**kw, **alt).run(*b))


def test_trap08_the_trend_starts_at_plus_one_on_bar_0():
    """l.18-19: the trend is set to 1, then to the previous bar's trend where there is one: +1 on bar 0 (also with
    fewer bars than the ATR needs). Starting at -1 changes only the warm-up's first flip: on a steady rise the script
    has no event, the -1 start has a Buy (its first close above dn1); on a steady fall the script Sells once, the -1
    start has no event. After its first flip the -1 start equals the script on every bar."""
    t = np.arange(80, dtype=np.float64)
    c = 100.0 + 0.5 * t
    rise = [np.concatenate((c[:1], c[:-1])), c + 0.5, c - 0.5, c]
    fall = mirror(rise)
    for b in (rise, fall, random_bars(5, 1)):
        assert ST.st(*b)["trend"][0] == 1
    assert ST.st(*random_bars(5, 1))["trend"].tolist() == [1] * 5 and ST.st(*random_bars(1, 1))["trend"].tolist() == [1]
    r0, r1 = ST.st(*rise), ST.st(*rise, trend0=-1)
    assert events(r0) == [] and len(events(r1)) == 1 and events(r1)[0][1] == "buy"
    k = events(r1)[0][0]
    assert np.all(r1["trend"][:k] == -1) and k >= 9
    assert np.array_equal(r1["trend"][k:], r0["trend"][k:])
    for key in ("atr2", "atr", "up", "dn", "up1", "dn1"):                # the bands never read the trend
        assert same(r1[key], r0[key]), key
    f0, f1 = ST.st(*fall), ST.st(*fall, trend0=-1)
    assert len(events(f0)) == 1 and events(f1) == [] and np.all(f1["trend"] == -1)
    s = events(f0)[0][0]
    assert np.array_equal(f1["trend"][s:], f0["trend"][s:])
    for b in (rise, fall):
        assert outputs_equal(ST.st(*b, trend0=-1), PineScript(trend0=-1).run(*b))


def test_trap09_both_bands_run_on_every_bar_and_nothing_resets_at_a_flip():
    """l.12-17 run on every bar, whatever the trend. P = 4, M = 1: calm to bar 5 (up 98, dn 102), bars 6-7 at 101
    (102 / 100): the raw upper band is 103 but dn stays 102 (the closes 100, 101 stay below it) while up rises to 99.
    Bar 8 is 8 wide (104 / 96, close 96.5): ATR = 8/4 + 0.75 * 2 = 3.5, the close is below up1 = 99: Sell, and the
    line there is dn = min(100 + 3.5, 102) = 102, the upper band ratcheted DURING the up trend (raw 103.5). The 3 bars
    after: dn 100.125, 98.84375, 97.6328125; up (now inactive) resets to 93.875 on bar 9 (close 96.5 < 99) and holds
    at 93.875 on bars 10-11 above the raw 93.15625, 92.3671875. Ratcheting only the active band gives line 103.5 on
    the Sell bar and up 93.15625 on bar 10."""
    b = bars([CALM] * 6 + [(102.0, 100.0, 101.0)] * 2 + [(104.0, 96.0, 96.5), (98.0, 96.0, 97.0),
                                                         (97.0, 95.0, 96.0), (96.0, 94.0, 95.0)])
    kw = dict(periods=4, multiplier=1.0)
    out = ST.st(*b, **kw)
    assert events(out) == [(8, "sell")] and out["atr"][8] == 3.5
    assert out["dn"][3:9].tolist() == [102.0] * 6 and out["line"][8] == out["dn"][8] == 102.0
    assert out["dn"][9:12].tolist() == [100.125, 98.84375, 97.6328125]
    assert out["up"][6:9].tolist() == [99.0, 99.0, 99.0] and out["up"][9:12].tolist() == [93.875] * 3
    assert np.array_equal(out["line"][8:], out["dn"][8:])
    act = PineScript(active_only=True, **kw).run(*b)
    assert events(act) == [(8, "sell")] and act["line"][8] == 103.5 and act["up"][10] == 93.15625
    assert outputs_equal(out, PineScript(**kw).run(*b))
    # on random bars the band recursion never reads the trend: up = max(raw, up1) if the previous close > up1, else
    # raw, everywhere
    o, h, lo, c = random_bars(3000, 7)
    r = ST.st(o, h, lo, c)
    raw_up = (h + lo) / 2.0 - (3.0 * r["atr"])
    raw_dn = (h + lo) / 2.0 + (3.0 * r["atr"])
    c1 = np.concatenate(([NAN], c[:-1]))
    with np.errstate(invalid="ignore"):
        want_up = np.where(c1 > r["up1"], np.maximum(raw_up, r["up1"]), raw_up)
        want_dn = np.where(c1 < r["dn1"], np.minimum(raw_dn, r["dn1"]), raw_dn)
    assert same(r["up"], want_up) and same(r["dn"], want_dn)
    assert same(r["up1"][10:], r["up"][9:-1]) and same(r["dn1"][10:], r["dn"][9:-1])
    up_side = r["trend"] == 1
    assert up_side.any() and (~up_side).any()                           # both trends present, the identity holds


def test_trap10_the_arithmetic_order_two_roundings_no_fma():
    """l.12 / l.15: the source minus the product of the multiplier and the ATR: the product rounded, then the
    difference rounded. On 5,000 random bars the raw bands equal that order bit for bit (on every bar where the band
    was reset, up IS the raw band); a fused multiply-add (one rounding) gives another last bit on a few bars, which the
    bit-for-bit comparison sees."""
    o, h, lo, c = random_bars(5000, 1)
    out = ST.st(o, h, lo, c)
    ref = PineScript().run(o, h, lo, c)
    fused = PineScript(fused=True).run(o, h, lo, c)
    raw_up = (h + lo) / 2.0 - (3.0 * out["atr"])
    raw_dn = (h + lo) / 2.0 + (3.0 * out["atr"])
    assert same(ref["raw_up"], raw_up) and same(ref["raw_dn"], raw_dn)
    reset = out["up"] == raw_up
    assert reset.sum() > 500
    assert outputs_equal(out, ref)
    diff = (fused["raw_up"] != ref["raw_up"]) | (fused["raw_dn"] != ref["raw_dn"])
    assert 1 <= np.sum(diff[9:]) < 100
    assert not (same(fused["up"], out["up"]) and same(fused["dn"], out["dn"]))


def test_trap11_precision_2_is_display_only():
    """l.2's ``precision=2`` formats the status line; nothing is rounded. On bars on a 0.01 grid the bands are not on
    that grid (they carry the ATR's digits), the port equals the unrounded transcription, and rounding the bands to
    2 decimals changes them on almost every bar."""
    b = random_bars(3000, 2, grid=0.01)
    out = ST.st(*b)
    ok = ~np.isnan(out["up"])
    assert np.mean(np.round(out["up"][ok], 2) != out["up"][ok]) > 0.95
    assert outputs_equal(out, PineScript().run(*b))
    rounded = PineScript(round2=True).run(*b)
    assert np.mean(rounded["up"][ok] != out["up"][ok]) > 0.9


def test_trap12_max_and_min_return_one_of_their_operands_exactly():
    """l.14 / l.17: ``max`` / ``min`` return an operand bit for bit: on every bar the lower band is exactly its raw
    value or ``up1``, the upper band its raw value or ``dn1``, and the line exactly ``up`` or ``dn``."""
    for b in (random_bars(4000, 3), random_bars(4000, 4, grid=0.5, vol=0.7), regime_bars(3000, 5)):
        out = ST.st(*b)
        o, h, lo, c = b
        raw_up = (h + lo) / 2.0 - (3.0 * out["atr"])
        raw_dn = (h + lo) / 2.0 + (3.0 * out["atr"])
        k = ~np.isnan(out["up"])
        assert np.all((out["up"][k] == raw_up[k]) | (out["up"][k] == out["up1"][k]))
        assert np.all((out["dn"][k] == raw_dn[k]) | (out["dn"][k] == out["dn1"][k]))
        assert same(out["line"], np.where(out["trend"] == 1, out["up"], out["dn"]))
        assert ((out["up"][k] == out["up1"][k]) & (out["up"][k] != raw_up[k])).any()     # the ratchet held


def test_trap12b_max_and_min_of_two_zeros_do_not_depend_on_the_order():
    """Added at the reconciliation with port B. Equal operands can still differ in their bits: +0.0 and -0.0. l.14's
    ``max`` and l.17's ``min`` are "the greatest / least of" their arguments, which does not depend on the order: of
    two zeros ``max`` gives +0.0 and ``min`` -0.0 either way (IEEE 754-2019 ``maximum`` / ``minimum``; JavaScript's
    and Java's ``Math.max`` / ``Math.min``). This port used to return the second operand on a tie (``max(+0.0, -0.0)``
    was -0.0). Prices of exactly zero only. P = 1 and M = 0 with the source ``low`` keep the low's sign in the raw
    lower band (lows -0.0, +0.0, -0.0, -0.0 under closes of 1): up = -0.0, then max(+0.0, -0.0) = +0.0, then
    max(-0.0, +0.0) = +0.0. M = -0.0 with ``high`` does the same for the upper band (highs +0.0, -0.0, +0.0, +0.0 over
    closes of -1): dn = +0.0, then min(-0.0, +0.0) = -0.0, then min(+0.0, -0.0) = -0.0."""
    z = -0.0
    signs = [math.copysign(1.0, x) for x in (ST._max(0.0, z), ST._max(z, 0.0), ST._min(0.0, z), ST._min(z, 0.0))]
    assert signs == [1.0, 1.0, -1.0, -1.0]
    assert ST._max(1.0, 2.0) == ST._max(2.0, 1.0) == 2.0 and ST._min(1.0, 2.0) == ST._min(2.0, 1.0) == 1.0
    assert math.isnan(ST._max(NAN, 1.0)) and math.isnan(ST._max(1.0, NAN)) and math.isnan(ST._min(NAN, 1.0))
    one = np.ones(4)
    b = [one, one, np.array([z, 0.0, z, z]), one]
    out = ST.st(*b, periods=1, multiplier=0.0, src="low")
    assert out["up"].tolist() == [0.0] * 4 and np.signbit(out["up"]).tolist() == [True, False, False, False]
    assert np.signbit(out["up1"]).tolist() == [True, True, False, False] and not out["change"].any()
    ref = PineScript(periods=1, multiplier=0.0, src="low").run(*b)
    assert np.array_equal(np.signbit(ref["up"]), np.signbit(out["up"]))
    b = [-one, np.array([0.0, z, 0.0, 0.0]), -one, -one]
    out = ST.st(*b, periods=1, multiplier=-0.0, src="high")
    assert out["dn"].tolist() == [0.0] * 4 and np.signbit(out["dn"]).tolist() == [False, True, True, True]
    assert np.signbit(out["dn1"]).tolist() == [False, False, True, True]
    ref = PineScript(periods=1, multiplier=-0.0, src="high").run(*b)
    assert np.array_equal(np.signbit(ref["dn"]), np.signbit(out["dn"]))


def test_trap13_no_event_on_bar_0():
    """l.22, l.26, l.36 test the previous bar's trend, na on bar 0: Buy, Sell and change are false there, even when
    the trend leaves +1 on bar 0 itself. P = 1 (the ATR exists on bar 0: TR(0) = 2), M = 0.1: bar 0 (101 / 99) closes
    at 99, below its own raw band 100 - 0.2 = 99.8, so trend(0) = -1, yet no Sell is printed. Reading l.36's test
    against that na as true (``change_bar0=True``) makes ``change`` true on bar 0 only; Buy and Sell stay false."""
    b = bars([(101.0, 99.0, 99.0), (101.0, 99.0, 100.0)])
    out = ST.st(*b, periods=1, multiplier=0.1)
    assert out["atr"][0] == 2.0 and out["up1"][0] == out["up"][0] == 100.0 - (0.1 * 2.0)
    assert out["trend"].tolist() == [-1, -1]
    assert not (out["buy"].any() or out["sell"].any() or out["change"].any())
    alt = ST.st(*b, periods=1, multiplier=0.1, change_bar0=True)
    assert alt["change"].tolist() == [True, False] and not (alt["buy"].any() or alt["sell"].any())
    for bb in (random_bars(500, 6), regime_bars(500, 7)):
        o = ST.st(*bb)
        assert not (o["buy"][0] or o["sell"][0] or o["change"][0])
        assert ST.st(*bb, change_bar0=True)["change"][0]
    for kw in ({}, {"change_bar0": True}):
        assert outputs_equal(ST.st(*b, periods=1, multiplier=0.1, **kw),
                             PineScript(periods=1, multiplier=0.1, **kw).run(*b))


# ───────────────────────────── 2. the other hand tests and the contract ─────────────────────────────

@pytest.mark.parametrize("periods", [1, 2, 3, 10, 50])
@pytest.mark.parametrize("change_atr", [True, False])
@pytest.mark.parametrize("sma_tr0", ["na", "hl"])
def test_warm_up_first_values(periods, change_atr, sma_tr0):
    """The first bar with a value, NaN before and none after: the RMA at P - 1, atr2 at P (P - 1 with "hl"), the ATR
    in use, the bands, the line and up1 / dn1 at F (the ATR in use); the trend is +1 on every bar before F (no test
    can pass against na) and no event comes before F."""
    b = random_bars(160, 11)
    out = ST.st(*b, periods=periods, change_atr=change_atr, sma_tr0=sma_tr0)
    f2 = periods if sma_tr0 == "na" else periods - 1
    F = periods - 1 if change_atr else f2
    first = {"atr2": f2, "atr": F, "up": F, "dn": F, "line": F, "up1": F, "dn1": F}
    for k, f in first.items():
        assert np.isnan(out[k][:f]).all() and np.isfinite(out[k][f:]).all(), (k, f)
    assert np.all(out["trend"][:F] == 1) and not out["change"][:F].any()
    assert set(np.unique(out["trend"])) <= {-1, 1}
    zero = ST.st(*b, periods=periods, change_atr=change_atr, sma_tr0=sma_tr0, nz_fallback="zero")
    assert np.all(zero["up1"][:F + 1] == 0.0) and np.all(zero["dn1"][:F + 1] == 0.0)
    assert same(zero["up1"][F + 1:], zero["up"][F:-1])


def test_sources():
    """l.5's source: hl2 = (high + low) / 2 by default; hlc3, ohlc4 and the four prices as Pine's built-ins. The open
    is read only by "open" and "ohlc4"."""
    o, h, lo, c = random_bars(400, 12)
    assert same(ST.source(o, h, lo, c), (h + lo) / 2.0)
    assert same(ST.source(o, h, lo, c, "hlc3"), (h + lo + c) / 3.0)
    assert same(ST.source(o, h, lo, c, "ohlc4"), (o + h + lo + c) / 4.0)
    for name, x in (("open", o), ("high", h), ("low", lo), ("close", c)):
        assert same(ST.source(o, h, lo, c, name), x)
    with pytest.raises(ValueError):
        ST.source(o, h, lo, c, "hlcc4")
    base = ST.st(o, h, lo, c)
    for src in ST.SOURCES:
        out = ST.st(o, h, lo, c, src=src)
        s = ST.source(o, h, lo, c, src)
        k = ~np.isnan(out["atr"])
        reset = out["up"] == s - (3.0 * out["atr"])
        assert reset[k].any() and same(out["atr"], base["atr"]), src       # the source moves the bands, not the ATR
        moved = ST.st(o + 5.0, h, lo, c, src=src)
        assert outputs_equal(moved, out) == (src not in ("open", "ohlc4")), src


def test_event_structure():
    """``change`` = buy or sell; never both; after the first event the sides alternate; the trend is constant between
    events and changes exactly at them; the line is ``up`` in an up trend and ``dn`` in a down trend (the Buy label
    at ``up``, the Sell label at ``dn``); a Buy needs the close above dn1, a Sell the close below up1, and a bar
    without an event holds its side: an up trend's close is not below up1, a down trend's not above dn1."""
    for b in (random_bars(5000, 13), random_bars(5000, 14, grid=0.5, vol=0.7), regime_bars(5000, 15)):
        out = ST.st(*b)
        c = b[3]
        tr, buy, sell, ch = out["trend"], out["buy"], out["sell"], out["change"]
        assert np.array_equal(ch, buy | sell) and not (buy & sell).any() and ch.sum() > 30
        idx = np.flatnonzero(ch)
        assert np.all(buy[idx][1:] != buy[idx][:-1])
        assert np.array_equal(ch[1:], tr[1:] != tr[:-1])
        assert np.all(out["line"][buy] == out["up"][buy]) and np.all(out["line"][sell] == out["dn"][sell])
        assert np.all(c[buy] > out["dn1"][buy]) and np.all(c[sell] < out["up1"][sell])
        hold_up = ~ch & (tr == 1) & ~np.isnan(out["up1"])
        hold_dn = ~ch & (tr == -1) & ~np.isnan(out["dn1"])
        assert np.all(c[hold_up] >= out["up1"][hold_up]) and np.all(c[hold_dn] <= out["dn1"][hold_dn])
        assert hold_up.any() and hold_dn.any()


def test_output_keys_dtypes_copies_and_lengths():
    b = random_bars(300, 16)
    copies = [x.copy() for x in b]
    out = ST.st(*b)
    assert tuple(out) == ST.KEYS and len(ST.KEYS) == 11 and set(ST.FLOAT_KEYS) < set(ST.KEYS)
    for k, v in out.items():
        assert isinstance(v, np.ndarray) and v.shape == (300,), k
        want = {"trend": np.int8, "buy": np.bool_, "sell": np.bool_, "change": np.bool_}.get(k, np.float64)
        assert v.dtype == want, k
    assert all(np.array_equal(a, x) for a, x in zip(b, copies))           # the inputs are left alone
    assert outputs_equal(ST.st(*[list(x) for x in b]), out)               # lists are fine
    assert outputs_equal(ST.st(*b, v=np.full(300, np.nan)), out)          # v is not read
    assert outputs_equal(ST.st(b[0] * 0.0 + 7.0, *b[1:]), out)            # nor is the open with hl2
    out["up"][:] = 0.0                                                    # nothing is shared between calls
    assert not np.all(ST.st(*b)["up"][9:] == 0.0)
    a2 = ST.st(*b, change_atr=False)
    a2["atr"][:] = 1.0
    assert np.isnan(a2["atr2"][:10]).all()                                # atr is a copy of atr2, not a view
    for n in range(0, 31):
        tiny = ST.st(*[x[:n] for x in b])
        assert all(v.shape == (n,) for v in tiny.values()) and outputs_equal(tiny, ST.st(*b), n), n
    assert ST.st([], [], [], [])["trend"].dtype == np.int8


def test_input_validation():
    b = random_bars(200, 17)
    n = len(b[3])
    with pytest.raises(ValueError):
        ST.st(b[0], b[1], b[2], b[3][:-1])
    for i in range(4):
        for bad_value in (np.nan, np.inf):
            bad = [x.copy() for x in b]
            bad[i][50] = bad_value
            with pytest.raises(ValueError):
                ST.st(*bad)
    with pytest.raises(ValueError):
        ST.st(*[np.vstack([x, x]) for x in b])
    with pytest.raises(ValueError):
        ST.st(*b, v=np.ones(n + 1))
    with pytest.raises(ValueError):
        ST.st(*b, v=np.ones((n, 2)))
    refused = {
        "periods": (0, -3, 2.5, True, np.bool_(True), "10", None, math.inf, math.nan),
        "multiplier": (math.inf, -math.inf, math.nan, True, "3", None),
        "change_atr": (1, 0, "true", None),
        "src": ("HL2", "hlcc4", 5, None),
        "sma_tr0": ("zero", None, True),
        "nz_fallback": ("na", 0, None),
        "prev_band": ("previous", None),
        "flip_band": ("final", None),
        "trend0": (0, 2, True, 1.0, "1", None),
        "ratchet_strict": (1, "yes", None),
        "flip_strict": (0, None),
        "change_bar0": (1, None),
    }
    for k, values in refused.items():
        for v in values:
            with pytest.raises(ValueError):
                ST.st(*b, **{k: v})
    with pytest.raises(TypeError):
        ST.st(*b, showsignals=False)                                      # display-only inputs are not ported
    base = ST.st(*b)
    for kw in ({"periods": 10.0}, {"periods": np.int64(10)}, {"multiplier": 3}, {"multiplier": np.float32(3.0)},
               {"change_atr": np.bool_(True)}, {"trend0": np.int64(1)}):
        assert outputs_equal(ST.st(*b, **kw), base), kw
    assert outputs_equal(ST.st(*b, trend0=np.int8(-1)), ST.st(*b, trend0=-1))
    ST.st(*b, multiplier=0.0)                                             # the input has no bounds
    ST.st(*b, multiplier=-2.0)


def test_defaults_and_readings_tables():
    assert ST.DEFAULTS == {"periods": 10, "src": "hl2", "multiplier": 3.0, "change_atr": True}
    assert ST.READINGS == {"sma_tr0": "na", "nz_fallback": "raw", "prev_band": "final", "ratchet_strict": True,
                           "flip_band": "previous", "flip_strict": True, "trend0": 1, "change_bar0": False}
    b = random_bars(600, 18)
    assert outputs_equal(ST.st(*b, **ST.DEFAULTS, **ST.READINGS), ST.st(*b))


# ───────────────────────────── 3. the port against the transcription ─────────────────────────────

SERIES = {
    "walk": lambda: random_bars(2500, 1),
    "walk_cent": lambda: random_bars(2500, 2, grid=0.01),
    "walk_half": lambda: random_bars(2500, 3, grid=0.5, vol=0.7),
    "walk_unit": lambda: random_bars(2500, 4, grid=1.0, vol=0.6),
    "regimes": lambda: regime_bars(3000, 5),
    "regimes_half": lambda: regime_bars(3000, 6, grid=0.5),
}


@pytest.mark.parametrize("name", sorted(SERIES))
def test_port_equals_the_transcription_with_the_defaults(name):
    b = SERIES[name]()
    port = ST.st(*b)
    assert outputs_equal(port, PineScript().run(*b))
    assert port["change"].sum() > 10


@pytest.mark.parametrize("periods", [1, 2, 3, 10, 50])
@pytest.mark.parametrize("multiplier", [0.5, 3.0, 10.0])
@pytest.mark.parametrize("change_atr", [True, False])
def test_port_equals_the_transcription_over_the_input_grid(periods, multiplier, change_atr):
    for b in (random_bars(1500, 21), random_bars(1200, 22, grid=0.5, vol=0.7)):
        kw = dict(periods=periods, multiplier=multiplier, change_atr=change_atr)
        assert outputs_equal(ST.st(*b, **kw), PineScript(**kw).run(*b)), kw


READING_CASES = [
    dict(sma_tr0="hl"), dict(sma_tr0="hl", change_atr=False), dict(nz_fallback="zero"),
    dict(nz_fallback="zero", change_atr=False), dict(prev_band="raw"), dict(ratchet_strict=False),
    dict(flip_band="current"), dict(flip_strict=False), dict(trend0=-1), dict(change_bar0=True),
    dict(nz_fallback="zero", ratchet_strict=False, flip_band="current"),
    dict(prev_band="raw", flip_strict=False, trend0=-1, change_bar0=True),
    dict(nz_fallback="zero", trend0=-1, sma_tr0="hl", change_atr=False),
    dict(ratchet_strict=False, flip_strict=False, flip_band="current", periods=1, multiplier=0.5),
]


@pytest.mark.parametrize("kw", READING_CASES, ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_port_equals_the_transcription_under_every_reading(kw):
    for b in (SERIES["walk"](), SERIES["walk_half"](), SERIES["regimes_half"](), tie_bars()):
        assert outputs_equal(ST.st(*b, **kw), PineScript(**kw).run(*b)), kw


@pytest.mark.parametrize("src", ST.SOURCES)
def test_port_equals_the_transcription_for_every_source(src):
    for b in (SERIES["walk"](), SERIES["regimes_half"]()):
        assert outputs_equal(ST.st(*b, src=src), PineScript(src=src).run(*b)), src


@pytest.mark.parametrize("multiplier", [0.0, -2.0, 0.1])
def test_port_equals_the_transcription_with_zero_and_negative_multipliers(multiplier):
    """The input has no bounds: 0 makes both bands the source itself (hl2, on a 0.25 grid here: exact ties on most
    bars), a negative multiplier swaps the bands' sides."""
    for b in (SERIES["walk_half"](), SERIES["regimes_half"]()):
        for p in (1, 4, 10):
            assert outputs_equal(ST.st(*b, periods=p, multiplier=multiplier),
                                 PineScript(periods=p, multiplier=multiplier).run(*b)), (multiplier, p)


def test_ties_occur_on_the_coarse_grid_and_every_strictness_reading_moves_something():
    """With ``periods`` 1 (the ATR is the true range) and a 0.5 grid the bands sit on a 0.25 grid, so closes land
    exactly on them: ratchet ties (close[1] == up1) and flip ties (close == up1 or dn1) occur, and each strictness
    reading changes bands or flips there."""
    b = random_bars(3000, 31, grid=0.5, vol=0.7)
    kw = dict(periods=1, multiplier=0.5)
    out = ST.st(*b, **kw)
    c = b[3]
    c1 = np.concatenate(([NAN], c[:-1]))
    assert np.sum(c1 == out["up1"]) + np.sum(c1 == out["dn1"]) > 20
    assert np.sum(c == out["up1"]) + np.sum(c == out["dn1"]) > 20
    for alt in ({"ratchet_strict": False}, {"flip_strict": False}):
        other = ST.st(*b, **kw, **alt)
        assert not outputs_equal(other, out), alt
        assert outputs_equal(other, PineScript(**kw, **alt).run(*b)), alt
    assert not np.array_equal(ST.st(*b, flip_strict=False, **kw)["change"], out["change"])


def test_every_reading_changes_something_somewhere():
    """Each keyword is live: on the hand paths of section 1 or on random bars its alternative changes at least one
    output (``sma_tr0`` only atr2's first value unless the SMA is in use)."""
    paths = [SERIES["walk"](), SERIES["walk_half"](), tie_bars(), hand12()[0],
             bars([(100.5, 99.5, 100.0)] * 9 + [(110.5, 89.5, 89.5), (90.5, 88.5, 89.5), (90.5, 88.5, 89.5)]),
             bars([(101.0, 99.0, 99.0), (101.0, 99.0, 100.0)])]
    alternatives = dict(sma_tr0="hl", nz_fallback="zero", prev_band="raw", ratchet_strict=False, flip_band="current",
                        flip_strict=False, trend0=-1, change_bar0=True)
    for k, v in alternatives.items():
        moved = False
        for b in paths:
            for base in (dict(), dict(periods=4, multiplier=1.0), dict(periods=1, multiplier=0.1)):
                if not outputs_equal(ST.st(*b, **base), ST.st(*b, **base, **{k: v})):
                    moved = True
        assert moved, k


# ───────────────────────────── 4. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("name", ["walk", "walk_half", "regimes"])
def test_outputs_to_t_do_not_change_when_the_bars_after_t_are_removed(name):
    b = SERIES[name]()
    for kw in ({}, {"periods": 3, "change_atr": False}, {"nz_fallback": "zero", "flip_band": "current"}):
        full = ST.st(*b, **kw)
        flips = np.flatnonzero(full["change"])
        cuts = [0, 1, 2, 8, 9, 10, 11, 30, 500, int(flips[0]), int(flips[0]) + 1, int(flips[-1]), len(b[3]) - 1]
        for T in cuts:
            part = ST.st(*[x[:T + 1] for x in b], **kw)
            assert outputs_equal(part, full, T + 1), (kw, T)


# ───────────────────────────── 5. third opinions ─────────────────────────────

def test_the_atrs_equal_study_1s_verified_helpers_bit_for_bit():
    """``atr`` is ``tradeiq_ind.atr`` and ``atr2`` is ``tradeiq_ind.sma`` of the true range with bar 0 na, bit for
    bit; the transcription's own ``pine_rma`` / ``pine_sma`` give the same floats (spec_st.md section 3)."""
    for b in (random_bars(3000, 41), regime_bars(3000, 42, grid=0.5)):
        o, h, lo, c = b
        for p in (1, 3, 10, 14, 50):
            out = ST.st(*b, periods=p)
            ref = PineScript(periods=p).run(*b)
            tr0 = I.true_range(h, lo, c)
            tr0[0] = NAN
            assert same(out["atr"], I.atr(h, lo, c, p)) and same(out["atr2"], I.sma(tr0, p)), p
            assert same(ref["atr"], out["atr"]) and same(ref["atr2"], out["atr2"]), p


@pytest.mark.parametrize("seed,periods,mult", [(1, 10, 3.0), (2, 10, 3.0), (3, 5, 2.0), (4, 20, 1.5), (5, 1, 0.5)])
def test_external_supertrend_fed_the_same_atr_gives_the_same_trend(seed, periods, mult):
    """``external._supertrend`` (the same band and flip logic) fed this port's ATR: the same trend on every bar from
    the first bar with an ATR, F, unless the script flips on F itself (its documented differences: 0 before F where
    the script holds +1; no ratchet and no flip test on F)."""
    o, h, lo, c = random_bars(4000, seed)
    out = ST.st(o, h, lo, c, periods=periods, multiplier=mult)
    F = periods - 1
    ext = X._supertrend(h, lo, c, out["atr"], mult)
    assert np.all(ext[:F] == 0) and np.all(out["trend"][:F] == 1) and out["trend"][F] == 1     # no flip on F
    assert np.array_equal(ext[F:], out["trend"][F:].astype(np.int64))
    assert out["change"].sum() > 20


def test_external_wilder_atr_differs_in_the_last_bits_and_moves_no_flip():
    """With its own ATR (``external.wilder_atr``: an ``np.mean`` seed, ``(v * (n - 1) + x) / n`` updates) the ATR
    differs from the reference arithmetic in the last bits only, and on random walks no flip moves: use it on flip
    bars, not on bits (spec_st.md section 9)."""
    for seed in (1, 2, 3):
        o, h, lo, c = random_bars(5000, seed)
        out = ST.st(o, h, lo, c)
        wa = X.wilder_atr(h, lo, c, 10)
        assert np.isnan(wa[:9]).all() and np.nanmax(np.abs(out["atr"][9:] - wa[9:]) / wa[9:]) < 1e-12
        assert not same(out["atr"], wa)
        ext = X._supertrend(h, lo, c, wa, 3.0)
        assert np.array_equal(ext[9:], out["trend"][9:].astype(np.int64))
