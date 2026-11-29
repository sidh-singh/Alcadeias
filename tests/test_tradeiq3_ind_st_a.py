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
6. ST-PINE, ``pine_supertrend`` (TradingView's ``ta.supertrend`` as its reference manual defines it; the module
   docstring's last section): hand paths worked out in the docstrings (the warm-up, a buy and a sell, a close between
   the current and the previous band, ties on both bands, coinciding bands, the start, signed zeros, the sign), each
   also run under a misreading through ``PineReference``, a plain-Python bar-by-bar transcription of the reference
   with its own ATR; the event structure; the port against the transcription and against the VST port's own
   ``ta.supertrend`` on hl2 (``tradeiq3_ind_vst``, ``centre="hl2"``, written independently from another script), bit
   for bit; the script's port under its ``ta.supertrend``-like readings, with the documented differences; short
   series, truncation, copies and input validation.

Line numbers l. are those of the plain-text copy of the owner's script. No market data is loaded.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
import pytest

from backtesting.research import external as X
from backtesting.research import tradeiq3_ind_st as ST
from backtesting.research import tradeiq3_ind_vst as VST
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


# ───────────────────────────── 6. ST-PINE: pine_supertrend (TradingView's ta.supertrend) ─────────────────────────────

def bits_same(a, b) -> bool:
    """Bit for bit: the same shape, NaN on the same bars, and elsewhere equal values with the same sign (so +0.0 and
    -0.0 differ)."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    if a.shape != b.shape:
        return False
    na, nb = np.isnan(a), np.isnan(b)
    ok = ~na
    return bool(np.array_equal(na, nb) and np.all(a[ok] == b[ok]) and np.array_equal(np.signbit(a[ok]),
                                                                                     np.signbit(b[ok])))


def pine_equal(x, y, upto=None) -> bool:
    """Every key of ``PINE_KEYS`` equal (the line bit for bit, the trend and the events exactly), on bars [0, upto)."""
    for k in ST.PINE_KEYS:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if upto is not None:
            a, b = a[:upto], b[:upto]
        if k == "line":
            if not bits_same(a, b):
                return False
        elif not (a.dtype == b.dtype and np.array_equal(a, b)):
            return False
    return True


def pine_events(out):
    """(bar, "buy" / "sell") of every event of ``pine_supertrend``'s output."""
    return [(int(t), "buy" if out["buy"][t] else "sell") for t in np.flatnonzero(out["buy"] | out["sell"])]


class PineReference:
    """
    TradingView's ``ta.supertrend(factor, atrPeriod)`` as its Pine reference manual defines it (the reference function
    of the entry), transcribed bar by bar in plain Python floats with its own true range and ``ta.atr`` (``pine_sma``
    seeding ``pine_rma``). ``run`` returns ``pine_supertrend``'s keys plus the final bands (``lo``, ``up``), the
    built-in's own ``direction`` (-1 up) and the ``atr``. The switches default to the reference; each other value is a
    misreading, used to show that a hand test is sharp:

    * ``fallback``: ``"zero"``: a previous band that is na counts as 0.0; ``"raw"``: this bar's raw band (the
      script's fallback, trap 4c);
    * ``tie``: ``"keep"``: a band is replaced only after a previous close strictly beyond it; ``"reset"``: also after
      a close on it (the script's rule, trap 4b);
    * ``flip_band``: ``"current"``: the close against this bar's bands; ``"previous"``: against the previous bar's
      (the script's way, trap 4a);
    * ``flip_strict``: ``True``; ``False``: ``>=`` / ``<=``;
    * ``start_atr``: ``"previous"``: down while the previous bar's ATR is na; ``"current"``: while this bar's is;
    * ``start_dir``: ``1`` (down, the built-in's sign); ``-1`` (up);
    * ``branch``: ``"line"``: the previous line equals the previous upper band; ``"direction"``: the previous
      direction is down;
    * ``operand``: ``"literal"``: the selected operand; ``"orderfree"``: on a tie of the raw and the previous band,
      the greater / smaller, of two zeros +0.0 / -0.0 (the script's ``max`` / ``min``);
    * ``atr_kind``: ``"rma"``; ``"sma"``: an SMA of the true range;
    * ``sign``: ``"plan"``: ``trend`` = -direction; ``"builtin"``: ``trend`` = direction (the sign misread).
    """

    OPTS = dict(fallback="zero", tie="keep", flip_band="current", flip_strict=True, start_atr="previous", start_dir=1,
                branch="line", operand="literal", atr_kind="rma", sign="plan")
    KEYS = ("trend", "line", "buy", "sell", "lo", "up", "direction", "atr")

    def __init__(self, **kw):
        self.o = dict(self.OPTS)
        for k, v in kw.items():
            if k not in self.o:
                raise TypeError(k)
            self.o[k] = v

    def run(self, o, h, l, c, factor=3.0, atr_period=10):
        h, l, c = ([float(x) for x in np.asarray(a, np.float64)] for a in (h, l, c))
        S = self.o
        n, f = int(atr_period), float(factor)
        cols = {k: [] for k in self.KEYS}
        trs = []
        rma = NAN
        lo_h = up_h = line_h = atr_h = NAN     # the previous bar's final bands, line and ATR (na before bar 0)
        dir_h = None                           # the previous bar's direction (None: na, on bar 0)
        for t in range(len(c)):
            # ta.atr(n): the true range (bar 0: high - low); pine_rma seeded with pine_sma
            tr = h[0] - l[0] if t == 0 else max(max(h[t] - l[t], abs(h[t] - c[t - 1])), abs(l[t] - c[t - 1]))
            trs.append(tr)
            alpha = 1.0 / n
            rma = _sma(trs, n) if rma != rma else alpha * tr + (1 - alpha) * rma
            atr = rma if S["atr_kind"] == "rma" else _sma(trs, n)
            # hl2 and the raw bands: the product first
            src = (h[t] + l[t]) / 2
            up_raw = src + (f * atr)
            lo_raw = src - (f * atr)
            # the previous final bands; where na, 0.0 (or, misread, this bar's raw band)
            p_lo = lo_h if lo_h == lo_h else (0.0 if S["fallback"] == "zero" else lo_raw)
            p_up = up_h if up_h == up_h else (0.0 if S["fallback"] == "zero" else up_raw)
            # the ratchet: the raw band where it moves inwards or the previous close broke the band, else the band
            c1 = c[t - 1] if t > 0 else NAN
            if S["tie"] == "keep":
                broke_lo, broke_up = c1 < p_lo, c1 > p_up
            else:
                broke_lo, broke_up = c1 <= p_lo, c1 >= p_up
            lo = lo_raw if (lo_raw > p_lo or broke_lo) else p_lo
            up = up_raw if (up_raw < p_up or broke_up) else p_up
            if S["operand"] == "orderfree":
                if not broke_lo and lo_raw == p_lo:
                    lo = _pmax(lo_raw, p_lo)
                if not broke_up and up_raw == p_up:
                    up = _pmin(up_raw, p_up)
            # the direction, in the built-in's sign (1 down, -1 up)
            gate = atr_h if S["start_atr"] == "previous" else atr
            t_lo, t_up = (lo, up) if S["flip_band"] == "current" else (p_lo, p_up)
            if gate != gate:
                d = S["start_dir"]
            else:
                upper = (line_h == p_up) if S["branch"] == "line" else (dir_h == 1)
                if upper:
                    d = -1 if ((c[t] > t_up) if S["flip_strict"] else (c[t] >= t_up)) else 1
                else:
                    d = 1 if ((c[t] < t_lo) if S["flip_strict"] else (c[t] <= t_lo)) else -1
            line = lo if d == -1 else up
            trend = -d if S["sign"] == "plan" else d
            if dir_h is None:                  # the previous direction is na on bar 0
                buy = sell = False
            else:
                prev = -dir_h if S["sign"] == "plan" else dir_h
                buy, sell = trend == 1 and prev == -1, trend == -1 and prev == 1
            for k, v in zip(self.KEYS, (trend, line, buy, sell, lo, up, d, atr)):
                cols[k].append(v)
            lo_h, up_h, line_h, atr_h, dir_h = lo, up, line, atr, d
        out = {k: np.array(cols[k], np.float64) for k in ("line", "lo", "up", "atr")}
        for k in ("trend", "direction"):
            out[k] = np.array(cols[k], np.int8)
        for k in ("buy", "sell"):
            out[k] = np.array(cols[k], np.bool_)
        return out


P41 = dict(atr_period=4, factor=1.0)    # the dyadic hand settings: with CALM bars the ATR is exactly 2
ST41 = dict(periods=4, multiplier=1.0)  # the same for the script's port
ST_COMBO = dict(nz_fallback="zero", ratchet_strict=False, flip_band="current", trend0=-1)   # ta.supertrend's, roughly


def pine_buy_sell_bars():
    """P = 4, f = 1. Bars 0-9 calm: ATR 2 from bar 3, raw bands 98 / 102; the start state is down, the line the upper
    band 102. Bar 10 (104 / 102, close 103.5): TR 4, ATR 0.25 x 4 + 0.75 x 2 = 2.5, hl2 103: the raw upper band 105.5
    is not below 102 and the previous close 100 is not above it, so the band stays 102, and the close is above it: BUY;
    the lower band rises to its raw 100.5, the line. Bar 11 (calm): TR 4.5, ATR 3; the raw lower band 97 does not rise
    and the previous close 103.5 is not below 100.5, so it stays 100.5, and the close 100 is below it: SELL; the upper
    band takes its raw 103 (the previous close 103.5 was above 102), the line. Bars 12-13 (calm): ATR 2.75, 2.5625;
    the upper band falls to 102.75, 102.5625."""
    return bars([CALM] * 10 + [(104.0, 102.0, 103.5)] + [CALM] * 3)


def pine_between_bars():
    """P = 4, f = 1. Bars 0-9 calm (down, upper band 102). Bar 10 (102 / 94, close 101.75): TR 8, ATR 3.5, hl2 98: the
    raw upper band 101.5 is below 102, so the band falls to 101.5, and the close 101.75 lies between it and the
    previous bar's 102: BUY here (the current band), none for the script (the previous band). The lower band stays 98
    (the raw 94.5 does not rise above it), the line. Bars 11-12 (calm) close at 100, above 98: still up."""
    return bars([CALM] * 10 + [(102.0, 94.0, 101.75)] + [CALM] * 2)


def pine_upper_tie_bars():
    """P = 4, f = 1. Bars 0-9 calm (down, upper band 102). Bar 10 (102 / 98, close 102): ATR 2.5; the raw 102.5 does not
    fall below 102, so the band stays 102, and the close lies EXACTLY on it: no flip (strict). Bar 11 (calm): ATR
    2.625, raw 102.625; the previous close 102 is not ABOVE the band 102, so the band is kept at 102 (the script
    resets it to 102.625). Bar 12 (102.5 / 100.5, close 102.25): ATR 2.59375, raw 104.09375: the band stays 102 and
    the close is above it: BUY; the line is the lower band, risen to its raw 98.90625."""
    return bars([CALM] * 10 + [(102.0, 98.0, 102.0), CALM, (102.5, 100.5, 102.25)])


def pine_lower_tie_bars():
    """P = 4, f = 1. The BUY of ``pine_buy_sell_bars`` at bar 10 (lower band 100.5, upper 102). Bar 11 (102.5 / 100.5,
    close 100.5): ATR 2.625, the raw lower band 98.875 does not rise, the previous close 103.5 is above 100.5: the band
    stays 100.5 and the close lies EXACTLY on it: no flip. Bar 12 (101.5 / 99.5, close 100.5): ATR 2.46875, raw
    98.03125; the previous close 100.5 is not BELOW the band, so it is kept at 100.5 (the script resets it), and the
    close is on it again: no flip. Bar 13 (101.5 / 99.5, close 100.25): ATR 2.3515625, the band kept at 100.5, the
    close below it: SELL; the line is the upper band, 102.8515625."""
    return bars([CALM] * 10 + [(104.0, 102.0, 103.5), (102.5, 100.5, 100.5), (101.5, 99.5, 100.5),
                               (101.5, 99.5, 100.25)])


def pine_frozen_bars():
    """P = 1, f = 0.25 (the ATR is the bar's true range). Bar 0 (101 / 99, close 100): ATR 2, raw bands 99.5 / 100.5;
    the upper band keeps the 0.0 fallback (no previous close), the line 0.0, down. Bar 1 (103 / 101, close 103): TR 3,
    raw bands 101.25 / 102.75, the previous ATR exists, the previous line 0.0 equals the previous upper band 0.0, and
    the close is above 102.75: BUY, line 101.25. Bars 2-4 frozen at 103 (no range, no gap): ATR 0, both raw bands 103.
    Bar 2: both bands become 103, the previous line (101.25) is not the previous upper band (102.75): the lower-band
    test, 103 is not below 103: up, line 103. Bar 3: the bands are kept at 103 and COINCIDE, so the previous line 103
    equals the previous upper band 103: the upper-band test, 103 is not above 103: SELL with no price move. Bar 4:
    down."""
    return bars([(101.0, 99.0, 100.0), (103.0, 101.0, 103.0)] + [(103.0, 103.0, 103.0)] * 3)


def pine_paths():
    """The hand paths with their settings, and two random walks."""
    return [(pine_buy_sell_bars(), P41), (pine_between_bars(), P41), (pine_upper_tie_bars(), P41),
            (pine_lower_tie_bars(), P41), (pine_frozen_bars(), dict(atr_period=1, factor=0.25)),
            (bars([CALM] * 8), P41), (hand12()[0], dict(atr_period=3, factor=3.0)),
            (random_bars(400, 61), {}), (random_bars(400, 62, grid=0.5, vol=0.7), dict(atr_period=1, factor=0.5))]


def test_pine_hand_warm_up_values():
    """P = 4, f = 1 on calm bars (high 101, low 99, close 100: TR = ATR = 2 from bar 3). Bar 0: the raw bands are na
    and the previous bands na, so both bands keep the 0.0 fallback (a comparison with na is false, and there is no
    previous close): the line, the upper band (the start is down), is +0.0. Bars 1-2: the previous close 100 is above
    the 0.0 fallback, so the upper band takes its na raw value: the line is NaN. Bar 3 (F): the upper band is its raw
    102; still down (the previous bar's ATR is na). Then 102 for good, down, no event. With P = 1 or 2 the line is
    0.0 on bar 0 too, then 102. The script's own fallback (this bar's raw band) would leave bar 0 NaN."""
    b = bars([CALM] * 8)
    out = ST.pine_supertrend(*b, **P41)
    assert out["line"][0] == 0.0 and not np.signbit(out["line"][0])
    assert np.isnan(out["line"][1:3]).all() and out["line"][3:].tolist() == [102.0] * 5
    assert out["trend"].tolist() == [-1] * 8 and pine_events(out) == []
    for p in (1, 2):
        o = ST.pine_supertrend(*b, atr_period=p, factor=1.0)
        assert o["line"][0] == 0.0 and o["line"][1:].tolist() == [102.0] * 7 and o["trend"].tolist() == [-1] * 8, p
    assert np.isnan(PineReference(fallback="raw").run(*b, **P41)["line"][0])
    ref = PineReference().run(*b, **P41)
    assert pine_equal(out, ref) and ref["lo"][:3].tolist() == [0.0] * 3 and ref["lo"][3] == 98.0
    assert ref["up"][0] == 0.0 and np.isnan(ref["up"][1:3]).all()
    for n in (1, 2, 3, 4):                                 # the warm-up values do not depend on the bars that follow
        assert pine_equal(ST.pine_supertrend(*[x[:n] for x in b], **P41), out, n)


def test_pine_hand_bands_on_the_12_hand_bars():
    """``hand12``: close and hl2 100 on every bar, true range r[t], P = 3, f = 3. The ATR is ``pine_rma``'s (the SMA
    seed (3/3 + 4/3) + 2/3 at bar 2, then alpha 1/3), as in trap 2. The close 100 never rises above the upper band
    100 + 3 ATR, so the trend is down throughout, and the band only falls: from bar 2 (F) the line is the running
    minimum of the raw upper band, 0.0 on bar 0 and NaN on bar 1. An SMA ATR (a misreading) gives another line."""
    b, r = hand12()
    out = ST.pine_supertrend(*b, atr_period=3, factor=3.0)
    atr = [NAN, NAN, (3.0 / 3 + 4.0 / 3) + 2.0 / 3]
    for x in r[3:]:
        atr.append((1.0 / 3) * x + (1 - 1.0 / 3) * atr[-1])
    raw_up = 100.0 + (3.0 * np.array(atr))
    assert out["line"][0] == 0.0 and np.isnan(out["line"][1])
    assert bits_same(out["line"][2:], np.minimum.accumulate(raw_up[2:]))
    assert out["trend"].tolist() == [-1] * 12 and pine_events(out) == []
    assert bits_same(PineReference().run(*b, atr_period=3, factor=3.0)["atr"], atr)
    assert not bits_same(PineReference(atr_kind="sma").run(*b, atr_period=3, factor=3.0)["line"], out["line"])


def test_pine_hand_a_buy_then_a_sell():
    """``pine_buy_sell_bars`` (the docstring there works it out): BUY on bar 10, SELL on bar 11, with the exact line."""
    b = pine_buy_sell_bars()
    out = ST.pine_supertrend(*b, **P41)
    assert pine_events(out) == [(10, "buy"), (11, "sell")]
    assert out["trend"].tolist() == [-1] * 10 + [1] + [-1] * 3
    assert out["line"][3:].tolist() == [102.0] * 7 + [100.5, 103.0, 102.75, 102.5625]
    ref = PineReference().run(*b, **P41)
    assert pine_equal(out, ref) and ref["atr"][10:].tolist() == [2.5, 3.0, 2.75, 2.5625]
    assert ref["lo"][10:12].tolist() == [100.5, 100.5] and ref["up"][10:12].tolist() == [102.0, 103.0]


def test_pine_hand_the_flip_tests_the_current_band():
    """Trap 4a, ``pine_between_bars``: the close of bar 10 (101.75) lies between this bar's upper band (101.5, after
    the ratchet) and the previous bar's (102). The built-in tests the current band: BUY on bar 10. Testing the
    previous band (the script's way, a misreading here) gives no event, and so does the script's port started down;
    the script's port with its current-band reading buys on bar 10 too."""
    b = pine_between_bars()
    out = ST.pine_supertrend(*b, **P41)
    ref = PineReference().run(*b, **P41)
    assert pine_events(out) == [(10, "buy")] and out["trend"][10:].tolist() == [1, 1, 1]
    assert ref["up"][9:11].tolist() == [102.0, 101.5] and out["line"][10:].tolist() == [98.0, 98.0, 98.0]
    assert pine_equal(out, ref)
    assert pine_events(PineReference(flip_band="previous").run(*b, **P41)) == []
    assert events(ST.st(*b, **ST41, trend0=-1)) == []
    assert events(ST.st(*b, **ST41, trend0=-1, flip_band="current")) == [(10, "buy")]


def test_pine_hand_ties_on_the_upper_band():
    """Traps 4b and 7 on the upper band, ``pine_upper_tie_bars``: the close of bar 10 lies exactly on the band, no
    flip; the band is KEPT after that close (the reset needs a previous close strictly above it), and the close of
    bar 12 above the kept band buys. Misread, a non-strict flip buys on bar 10, and a reset at the tie (the script's
    rule) moves the band to 102.625 and removes the buy. The script's port, started down, has no buy; with its ``>=``
    ratchet it buys on bar 12."""
    b = pine_upper_tie_bars()
    out = ST.pine_supertrend(*b, **P41)
    ref = PineReference().run(*b, **P41)
    assert b[3][10] == ref["up"][10] == 102.0 and ref["up"][11] == ref["up"][12] == 102.0
    assert ref["atr"][10:].tolist() == [2.5, 2.625, 2.59375]
    assert pine_events(out) == [(12, "buy")] and out["line"][12] == 98.90625 and pine_equal(out, ref)
    assert pine_events(PineReference(flip_strict=False).run(*b, **P41)) == [(10, "buy")]
    reset = PineReference(tie="reset").run(*b, **P41)
    assert reset["up"][11] == 102.625 and pine_events(reset) == []
    assert events(ST.st(*b, **ST41, trend0=-1)) == []
    assert events(ST.st(*b, **ST41, trend0=-1, ratchet_strict=False)) == [(12, "buy")]


def test_pine_hand_ties_on_the_lower_band():
    """The mirror on the lower band, ``pine_lower_tie_bars``: after the BUY of bar 10 the closes of bars 11 and 12 lie
    exactly on the lower band 100.5 (no flip), the band is kept after them, and the close 100.25 of bar 13 sells.
    Misread, a non-strict flip sells on bar 11, and a reset at the tie moves the band to 98.03125 on bar 12 and
    removes the sell. The script's port, started down, buys on bar 10 and never sells; with its ``>=`` ratchet it
    sells on bar 13."""
    b = pine_lower_tie_bars()
    out = ST.pine_supertrend(*b, **P41)
    ref = PineReference().run(*b, **P41)
    assert b[3][11] == b[3][12] == 100.5 and ref["lo"][10:].tolist() == [100.5] * 4
    assert ref["atr"][11:].tolist() == [2.625, 2.46875, 2.3515625]
    assert pine_events(out) == [(10, "buy"), (13, "sell")] and out["line"][13] == 102.8515625
    assert out["line"][10:13].tolist() == [100.5] * 3 and pine_equal(out, ref)
    assert pine_events(PineReference(flip_strict=False).run(*b, **P41)) == [(10, "buy"), (11, "sell")]
    reset = PineReference(tie="reset").run(*b, **P41)
    assert reset["lo"][12] == 98.03125 and pine_events(reset) == [(10, "buy")]
    assert events(ST.st(*b, **ST41, trend0=-1)) == [(10, "buy")]
    assert events(ST.st(*b, **ST41, trend0=-1, ratchet_strict=False)) == [(10, "buy"), (13, "sell")]


def test_pine_hand_coinciding_bands_turn_the_direction_down():
    """``pine_frozen_bars`` (P = 1, f = 0.25): the bands coincide at 103 on a frozen bar, so the previous line equals
    the previous upper band and the next frozen bar takes the upper-band test: BUY on bar 1, SELL on bar 3 with no
    price move. Branching on the previous direction (a misreading), or the script's port under its
    ``ta.supertrend``-like readings, stays up."""
    b = pine_frozen_bars()
    kw = dict(atr_period=1, factor=0.25)
    out = ST.pine_supertrend(*b, **kw)
    ref = PineReference().run(*b, **kw)
    assert ref["atr"].tolist() == [2.0, 3.0, 0.0, 0.0, 0.0]
    assert ref["lo"][1:].tolist() == [101.25, 103.0, 103.0, 103.0] and ref["up"][1:].tolist() == [102.75] + [103.0] * 3
    assert pine_events(out) == [(1, "buy"), (3, "sell")] and out["trend"].tolist() == [-1, 1, 1, -1, -1]
    assert out["line"].tolist() == [0.0, 101.25, 103.0, 103.0, 103.0] and pine_equal(out, ref)
    assert pine_events(PineReference(branch="direction").run(*b, **kw)) == [(1, "buy")]
    assert events(ST.st(*b, periods=1, multiplier=0.25, **ST_COMBO)) == [(1, "buy")]


def test_pine_hand_the_start_state():
    """The direction is down while the PREVIOUS bar's ATR is na (bars 0..F), so the first event can come on bar
    F + 1 at the earliest, and it is a buy. P = 4 (F = 3), f = 1: on calm bars nothing ever flips; a jump on bar 4
    (104 / 102, close 103.5, above the kept upper band 102) buys there, the first possible bar. Misread with this
    bar's ATR as the gate, calm bars buy on bar 3, the first bar with an ATR (the lower-band test, since the previous
    line, NaN, is not the 0.0 fallback). Started up (a misreading), the trend is +1 on bars 0..F. With f = 0.25 a
    close above bar 3's own raw upper band (103.625) is ignored, and on bar 4 the band has reset above the close
    (the previous close was above it): no event; the gate misread buys on bar 3."""
    calm = bars([CALM] * 8)
    assert pine_events(ST.pine_supertrend(*calm, **P41)) == []
    assert pine_events(PineReference(start_atr="current").run(*calm, **P41)) == [(3, "buy")]
    up0 = PineReference(start_dir=-1).run(*calm, **P41)
    assert up0["trend"][:4].tolist() == [1] * 4 and pine_events(up0) == []
    jump = bars([CALM] * 4 + [(104.0, 102.0, 103.5)] + [CALM])
    out = ST.pine_supertrend(*jump, **P41)
    assert pine_events(out) == [(4, "buy"), (5, "sell")] and out["line"][4] == 100.5
    early = bars([CALM] * 3 + [(104.0, 102.0, 104.0), (104.5, 103.5, 104.0)])
    kw = dict(atr_period=4, factor=0.25)
    e = ST.pine_supertrend(*early, **kw)
    assert e["line"][3:].tolist() == [103.625, 104.53125] and early[3][3] > e["line"][3] and pine_events(e) == []
    assert pine_events(PineReference(start_atr="current").run(*early, **kw)) == [(3, "buy")]
    for b in (random_bars(600, 63), regime_bars(600, 64), random_bars(600, 65, grid=0.5, vol=0.7)):
        for p in (1, 4, 10):
            o = ST.pine_supertrend(*b, atr_period=p)
            ev = pine_events(o)
            assert np.all(o["trend"][:p] == -1) and ev and ev[0][0] >= p and ev[0][1] == "buy", p


def test_pine_hand_signed_zeros_keep_the_previous_band():
    """The ratchet returns the band it selects, bit for bit: a raw band EQUAL to the previous band keeps the previous
    one, whatever its sign. P = 1, f = 0 (the bands are hl2). Bar 0 (-0.5 / -1.5, close -1): the upper band is its raw
    -1 (below the 0.0 fallback), the line, down. Bar 1 (all -0.0): the previous close -1 is below the lower band's
    0.0 fallback, so it takes its raw -0.0; the close -0.0 is above the upper band, kept at -1: BUY, line -0.0. Bar 2
    (all +0.0): the raw lower band +0.0 equals the previous -0.0 and does not rise above it, and the previous close
    is not below it, so the band stays -0.0; the close +0.0 is not below it: up, line -0.0. Returning the greater of
    the two zeros (the script's ``max``) would give +0.0."""
    z = -0.0
    b = [np.array([-1.0, z, 0.0]), np.array([-0.5, z, 0.0]), np.array([-1.5, z, 0.0]), np.array([-1.0, z, 0.0])]
    kw = dict(atr_period=1, factor=0.0)
    out = ST.pine_supertrend(*b, **kw)
    assert out["line"].tolist() == [-1.0, 0.0, 0.0] and np.signbit(out["line"]).tolist() == [True, True, True]
    assert out["trend"].tolist() == [-1, 1, 1] and pine_events(out) == [(1, "buy")]
    assert pine_equal(out, PineReference().run(*b, **kw))
    free = PineReference(operand="orderfree").run(*b, **kw)
    assert free["line"][2] == 0.0 and not np.signbit(free["line"][2]) and not pine_equal(free, out)


def test_pine_hand_the_sign_plus_one_is_up():
    """+1 is up, the line under the price (the built-in's own direction is -1 there; trap 3). A steady rise (close
    +0.5 a bar, high / low = close +- 0.5, P = 10, f = 3) starts down, the upper band kept at bar 9's 104.5 + 3 x ATR
    while the closes climb to it (bar 15 closes exactly on it: no flip), and turns up once, on bar 16: after that BUY
    the trend is +1 and the line (the lower band) is below every low; before it the line is at or above every close.
    A steady fall stays down: trend -1 on every bar, no event, and from bar F the line (the upper band) is above every
    high. Keeping the built-in's sign (a misreading) inverts the trend."""
    t = np.arange(80, dtype=np.float64)
    c = 100.0 + 0.5 * t
    rise = [np.concatenate((c[:1], c[:-1])), c + 0.5, c - 0.5, c]
    r = ST.pine_supertrend(*rise)
    ev = pine_events(r)
    assert ev == [(16, "buy")]
    k = ev[0][0]
    assert np.all(r["trend"][:k] == -1) and np.all(r["trend"][k:] == 1) and np.all(r["line"][k:] < rise[2][k:])
    assert np.all(r["line"][9:k] >= rise[3][9:k]) and r["line"][15] == rise[3][15] < rise[3][16]
    fall = mirror(rise)
    f = ST.pine_supertrend(*fall)
    assert np.all(f["trend"] == -1) and pine_events(f) == [] and np.all(f["line"][9:] > fall[1][9:])
    assert np.array_equal(PineReference(sign="builtin").run(*rise)["trend"], -r["trend"])


def test_pine_event_structure():
    """On random walks, coarse grids, trending / flat / gapped stretches: buy and sell never on one bar, alternating
    from a buy; the trend changes exactly at them, is -1 on bars 0..F and in {-1, +1}; the line is a number from bar
    F. Where the bands never coincide (f > 0 here), a bar that holds an up trend closes at or above the line (the
    lower band) and a bar that holds a down trend from bar F + 1 closes at or below it (the upper band)."""
    for b in (random_bars(5000, 66), random_bars(5000, 67, grid=0.5, vol=0.7), regime_bars(5000, 68)):
        for p, f in ((10, 3.0), (3, 1.0), (14, 2.5)):
            out = ST.pine_supertrend(*b, atr_period=p, factor=f)
            c, tr, buy, sell = b[3], out["trend"], out["buy"], out["sell"]
            ch = np.zeros(len(c), bool)
            ch[1:] = tr[1:] != tr[:-1]
            assert np.array_equal(ch, buy | sell) and not (buy & sell).any() and ch.sum() > 30
            idx = np.flatnonzero(ch)
            assert buy[idx[0]] and np.all(buy[idx][1:] != buy[idx][:-1])
            assert set(np.unique(tr)) <= {-1, 1} and np.all(tr[:p] == -1)
            assert np.isfinite(out["line"][p - 1:]).all()
            hold_up = ~ch & (tr == 1)
            hold_dn = ~ch & (tr == -1)
            hold_dn[:p] = False
            assert np.all(c[hold_up] >= out["line"][hold_up]) and np.all(c[hold_dn] <= out["line"][hold_dn])
            assert hold_up.any() and hold_dn.any()


def zero_bars(n, seed):
    """A walk around 0 on a 0.5 grid: prices cross zero, with zeros of both signs (``np.round`` gives -0.0)."""
    return random_bars(n, seed, grid=0.5, start=0.0, vol=0.7)


PINE_SERIES = dict(SERIES, zero=lambda: zero_bars(2000, 69), zero2=lambda: zero_bars(1500, 70))


@pytest.mark.parametrize("name", sorted(PINE_SERIES))
def test_pine_equals_the_transcription_with_the_defaults(name):
    b = PINE_SERIES[name]()
    out = ST.pine_supertrend(*b)
    ref = PineReference().run(*b)
    assert pine_equal(out, ref) and bits_same(ref["atr"], I.atr(b[1], b[2], b[3], 10))
    assert (out["buy"] | out["sell"]).sum() > 10


@pytest.mark.parametrize("atr_period", [1, 2, 3, 10, 50])
@pytest.mark.parametrize("factor", [0.0, 0.5, 3.0, 10.0, -1.5])
def test_pine_equals_the_transcription_over_the_input_grid(atr_period, factor):
    """Every ``atr_period`` and ``factor`` (0 makes both raw bands hl2, so the final bands coincide often; a negative
    factor swaps the bands' sides), on a walk, a coarse grid, frozen stretches and prices through zero."""
    for b in (random_bars(1500, 71), random_bars(1200, 72, grid=0.5, vol=0.7), regime_bars(1500, 73),
              zero_bars(1200, 74)):
        kw = dict(atr_period=atr_period, factor=factor)
        assert pine_equal(ST.pine_supertrend(*b, **kw), PineReference().run(*b, **kw)), kw


def test_pine_every_misreading_of_the_transcription_moves_something():
    """Each switch of ``PineReference`` is live on the hand paths or the walks: a port that misread it could not pass
    the bit-for-bit comparisons above."""
    alternatives = dict(fallback="raw", tie="reset", flip_band="previous", flip_strict=False, start_atr="current",
                        start_dir=-1, branch="direction", operand="orderfree", atr_kind="sma", sign="builtin")
    z = -0.0
    zeros = [np.array([-1.0, z, 0.0]), np.array([-0.5, z, 0.0]), np.array([-1.5, z, 0.0]), np.array([-1.0, z, 0.0])]
    paths = pine_paths() + [(zeros, dict(atr_period=1, factor=0.0))]
    for k, v in alternatives.items():
        moved = [not pine_equal(PineReference(**{k: v}).run(*b, **kw), ST.pine_supertrend(*b, **kw))
                 for b, kw in paths]
        assert any(moved), k


@pytest.mark.parametrize("atr_period,factor", [(10, 3.0), (1, 0.25), (4, 1.0), (14, 0.0), (50, 10.0), (2, -1.0)])
def test_pine_equals_the_vst_ports_ta_supertrend(atr_period, factor):
    """A third opinion: the VST port (``tradeiq3_ind_vst``, written independently from another script that restates
    the same reference around a volume-weighted centre) with ``centre="hl2"`` is ``ta.supertrend`` on hl2 (the plan's
    VS-H). Its direction is -1 up: ``trend`` = -dir, the line is its ``st`` bit for bit (warm-up values and signed
    zeros included), and the events are its direction changes; its band helper ``bands`` agrees too."""
    for b in (random_bars(3000, 75), random_bars(2000, 76, grid=0.5, vol=0.7), regime_bars(3000, 77),
              zero_bars(1500, 78)) + tuple(p for p, _ in pine_paths()[:5]):
        o, h, lo, c = b
        out = ST.pine_supertrend(*b, atr_period=atr_period, factor=factor)
        v = VST.vst(o, h, lo, c, None, centre="hl2", length=atr_period, factor=factor)
        d = np.asarray(v["dir"], np.int64)
        assert np.array_equal(out["trend"].astype(np.int64), -d) and bits_same(out["line"], v["st"])
        flip_up = np.zeros(len(c), bool)
        flip_dn = np.zeros(len(c), bool)
        flip_up[1:] = (d[1:] == -1) & (d[:-1] == 1)
        flip_dn[1:] = (d[1:] == 1) & (d[:-1] == -1)
        assert np.array_equal(out["buy"], flip_up) and np.array_equal(out["sell"], flip_dn)
        atr = I.atr(h, lo, c, atr_period)
        src = (h + lo) / 2.0
        blo, bup, bdir, bst = VST.bands(src - factor * atr, src + factor * atr, c, atr)
        ref = PineReference().run(*b, atr_period=atr_period, factor=factor)
        assert bits_same(blo, ref["lo"]) and bits_same(bup, ref["up"]) and bits_same(bst, out["line"])


def test_pine_against_the_scripts_port_with_its_ta_supertrend_readings():
    """Spec trap 4: the script's port with ``nz_fallback="zero", ratchet_strict=False, flip_band="current",
    trend0=-1`` has the same bands from bar F on (F >= 1), and the same trend and events on every bar, unless (d) it
    flips on bar F (a close above that bar's raw upper band) or (e) the two bands coincide on the bar before; its line
    differs on bar 0 only (NaN against 0.0). On walks neither happens with f > 0: everything agrees. On frozen
    stretches (``regime_bars``) a fast ATR (P = 2, 4) decays below half a unit in the last place of the price, both
    bands round to it and coincide, and the two may part there, but never before: the first bar where they differ
    follows a bar with coinciding bands. A 7-ATR bar on F closing on its high shows (d); f = 0 shows (e) on a walk.
    With the script's own readings the first event is a sell (it starts up), here a buy."""
    parted = 0
    for name, b in (("walk", random_bars(4000, 79)), ("cent", random_bars(3000, 80, grid=0.01)),
                    ("regimes", regime_bars(3000, 81))):
        for p, f in ((10, 3.0), (4, 1.0), (14, 2.0), (2, 0.5)):
            F = p - 1
            pin = ST.pine_supertrend(*b, atr_period=p, factor=f)
            kiv = ST.st(*b, periods=p, multiplier=f, **ST_COMBO)
            ref = PineReference().run(*b, atr_period=p, factor=f)
            assert bits_same(ref["lo"][F:], kiv["up"][F:]) and bits_same(ref["up"][F:], kiv["dn"][F:]), (name, p, f)
            assert kiv["trend"][F] == -1, (name, p, f)                     # (d) does not act
            coincide = np.flatnonzero(ref["lo"][F:] == ref["up"][F:]) + F
            diff = np.flatnonzero(pin["trend"] != kiv["trend"])
            stop = int(diff[0]) if diff.size else len(b[3])
            if name != "regimes":
                assert coincide.size == 0 and diff.size == 0, (name, p, f)
            if diff.size:
                parted += 1
                assert ref["lo"][stop - 1] == ref["up"][stop - 1], (name, p, f)
            for k in ("buy", "sell"):
                assert np.array_equal(pin[k][:stop], kiv[k][:stop]), (name, p, f, k)
            assert bits_same(pin["line"][1:stop], kiv["line"][1:stop]), (name, p, f)
            assert pin["line"][0] == 0.0 and np.isnan(kiv["line"][0])
            assert pine_events(pin)[0][1] == "buy" and events(ST.st(*b, periods=p, multiplier=f))[0][1] == "sell"
    assert parted >= 1                                                     # the frozen stretches do part them
    # (d): bars 0-8 calm (TR 1), bar 9 21 wide closing on its high, above its own raw upper band 100 + 3 ATR
    wide = bars([(100.5, 99.5, 100.0)] * 9 + [(110.5, 89.5, 110.5), (110.5, 109.5, 110.0), (110.5, 109.5, 110.0)])
    pin = ST.pine_supertrend(*wide)
    kiv = ST.st(*wide, **ST_COMBO)
    assert kiv["trend"][9] == 1 and events(kiv)[0] == (9, "buy")
    assert pin["trend"][9] == -1 and wide[3][9] > pin["line"][9] and pine_events(pin) == []
    # (e): f = 0 on a walk whose bars 2 and 9 close on their lows, at or below hl2, so that the script's combination
    # cannot flip on bar F (its raw upper band is hl2 there) and (d) stays out of the way
    b = random_bars(3000, 82)
    b[3][[2, 9]] = b[2][[2, 9]]
    for p in (3, 10):
        F = p - 1
        pin = ST.pine_supertrend(*b, atr_period=p, factor=0.0)
        kiv = ST.st(*b, periods=p, multiplier=0.0, **ST_COMBO)
        ref = PineReference().run(*b, atr_period=p, factor=0.0)
        assert kiv["trend"][F] == -1 and np.array_equal(pin["trend"][:F + 1], kiv["trend"][:F + 1])
        diff = np.flatnonzero(pin["trend"] != kiv["trend"])
        assert diff.size and ref["lo"][diff[0] - 1] == ref["up"][diff[0] - 1], p


@pytest.mark.parametrize("name", ["walk", "walk_half", "regimes", "zero"])
def test_pine_truncation_invariance(name):
    """The outputs up to bar T do not change when the bars after T are removed: cuts in the warm-up, at F and F + 1,
    at the first and last events, and at the end."""
    b = PINE_SERIES[name]()
    for kw in ({}, dict(atr_period=1, factor=0.25), P41, dict(atr_period=10, factor=0.0)):
        full = ST.pine_supertrend(*b, **kw)
        p = kw.get("atr_period", 10)
        ev = np.flatnonzero(full["buy"] | full["sell"])
        cuts = [0, 1, 2, p - 1, p, p + 1, 30, 500, int(ev[0]), int(ev[0]) + 1, int(ev[-1]), len(b[3]) - 1]
        for T in cuts:
            part = ST.pine_supertrend(*[x[:T + 1] for x in b], **kw)
            assert pine_equal(part, full, T + 1), (kw, T)


def test_pine_short_series():
    """Every series of 0-30 bars, under four input sets: the right shapes and dtypes, and the prefix of the full run.
    One bar: down, line 0.0, no event. No bar: four empty arrays."""
    walk = random_bars(300, 83)
    for b in (walk, pine_buy_sell_bars()):
        for kw in ({}, P41, dict(atr_period=1, factor=0.5), dict(atr_period=2, factor=3.0)):
            full = ST.pine_supertrend(*b, **kw)
            for n in range(0, min(31, len(b[3]) + 1)):
                tiny = ST.pine_supertrend(*[x[:n] for x in b], **kw)
                assert all(tiny[k].shape == (n,) for k in ST.PINE_KEYS) and pine_equal(tiny, full, n), (kw, n)
    one = ST.pine_supertrend(*[x[:1] for x in walk])
    assert one["trend"].tolist() == [-1] and one["line"].tolist() == [0.0] and not (one["buy"][0] or one["sell"][0])
    empty = ST.pine_supertrend([], [], [], [])
    assert tuple(empty) == ST.PINE_KEYS and all(v.shape == (0,) for v in empty.values())
    assert [empty[k].dtype for k in ST.PINE_KEYS] == [np.int8, np.float64, np.bool_, np.bool_]


def test_pine_keys_dtypes_inputs_unmodified_and_fresh_outputs():
    b = random_bars(300, 84)
    copies = [x.copy() for x in b]
    out = ST.pine_supertrend(*b)
    assert tuple(out) == ST.PINE_KEYS == ("trend", "line", "buy", "sell")
    for k, v in out.items():
        assert isinstance(v, np.ndarray) and v.shape == (300,), k
    assert [out[k].dtype for k in ST.PINE_KEYS] == [np.int8, np.float64, np.bool_, np.bool_]
    assert all(np.array_equal(a, x) for a, x in zip(b, copies))           # the inputs are left alone
    ro = [x.copy() for x in b]
    for x in ro:
        x.flags.writeable = False
    assert pine_equal(ST.pine_supertrend(*ro), out)                        # read-only arrays are fine
    assert pine_equal(ST.pine_supertrend(*[list(x) for x in b]), out)      # and lists
    assert pine_equal(ST.pine_supertrend(b[0] * 0.0 - 5.0, *b[1:]), out)    # the open is not read
    out["line"][:] = 1.0                                                   # nothing is shared between calls
    out["trend"][:] = 1
    again = ST.pine_supertrend(*b)
    assert np.isnan(again["line"][1]) and again["trend"][0] == -1


def test_pine_input_validation():
    b = random_bars(200, 85)
    with pytest.raises(ValueError):
        ST.pine_supertrend(b[0], b[1], b[2], b[3][:-1])
    for i in range(4):
        for bad_value in (np.nan, np.inf, -np.inf):
            bad = [x.copy() for x in b]
            bad[i][50] = bad_value
            with pytest.raises(ValueError):
                ST.pine_supertrend(*bad)
    with pytest.raises(ValueError):
        ST.pine_supertrend(*[np.vstack([x, x]) for x in b])
    refused = {
        "atr_period": (0, -3, 2.5, True, np.bool_(True), "10", None, math.inf, math.nan),
        "factor": (math.inf, -math.inf, math.nan, True, np.bool_(False), "3", None),
    }
    for k, values in refused.items():
        for v in values:
            with pytest.raises(ValueError):
                ST.pine_supertrend(*b, **{k: v})
    with pytest.raises(TypeError):
        ST.pine_supertrend(*b, 3.0)                                        # the inputs are keywords only
    for kw in ({"v": np.ones(200)}, {"src": "close"}, {"multiplier": 3.0}, {"periods": 10}):
        with pytest.raises(TypeError):
            ST.pine_supertrend(*b, **kw)
    base = ST.pine_supertrend(*b)
    for kw in ({"atr_period": 10.0}, {"atr_period": np.int64(10)}, {"factor": 3}, {"factor": np.float32(3.0)},
               ST.PINE_DEFAULTS):
        assert pine_equal(ST.pine_supertrend(*b, **kw), base), kw
    assert ST.PINE_DEFAULTS == {"factor": 3.0, "atr_period": 10}
    ST.pine_supertrend(*b, factor=0.0)                                     # the reference sets no bound
    ST.pine_supertrend(*b, factor=-2.0)
