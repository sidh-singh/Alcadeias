"""
Port A of PMax, the Profit Maximizer (``backtesting/research/tradeiq3_ind_pmax.py``): its own tests, on synthetic bars
only.

1. One test per trap of the specification (``backtest_results/tradeiq_supertrend/survey/spec_pmax.md`` section 8,
   traps 1-15), named after it, on hand-made bars or hand-made averages whose values are worked out in the
   docstrings. Each also runs the wrong reading on the same values and checks that it answers differently: through
   the port's reading keyword, or, for the misreadings that are not readings of the script (rounding to 2 decimals, a
   "fixed" normalisation, the close as the price-cross source, a fused multiply-add), through ``PineScript``, a
   plain-Python bar-by-bar transcription of the script's computing lines with its own true range, pine_sma /
   pine_rma / pine_ema / pine_wma, sum and linreg; the classic Supertrend is ``external._supertrend``.
2. The specification's hand tests H1-H5 (section 9) and the rest of the checklist: exact ties of the ratchet and of
   the flip (on hand values and on dyadic bars, where every value is exact), the cross rule and its ties, VAR, WWMA,
   linreg / TSF, ZLEMA's lag and TMA's lengths by hand, the warm-up (first values) over the inputs and readings, na
   handling, the event structure, invariant I1's checker, outputs, dtypes, copies and input validation.
3. The port against the transcription, bit for bit with NaN on the same bars: random walks on fine and coarse price
   grids and with regimes and gaps, every average type at lengths 1-30, periods 1-50, multipliers 0.5-10 (and 0,
   negative), both ATR methods, the normalisation, every source, every reading alone and composed, and exact dyadic
   bars where ties happen.
4. Truncation invariance: the outputs up to bar T do not change when the bars after T are removed.
5. Third opinions: study 1's helpers (``tradeiq_ind.atr`` / ``ema``) and ``external.wilder_atr``.
6. Added at the reconciliation with port B (``tests/test_tradeiq3_ind_pmax.py``): the sign of a zero in L77's ``max``
   and L80's ``min`` (order-free: of two zeros +0.0 / -0.0, in the port and in the transcription), and the refusal of
   finite prices whose source, true range or ZLEMA input overflows a double.

Line numbers L are those of the plain-text copy of the owner's script. No market data is loaded.
"""

from __future__ import annotations

import inspect
import math
from fractions import Fraction

import numpy as np
import pytest

from backtesting.research import external as X
from backtesting.research import tradeiq3_ind_pmax as PM
from backtesting.research import tradeiq_ind as I

NAN = math.nan
EVENT_KEYS = ("buy", "sell", "cross", "buy_price", "sell_price", "cross_price")


def same(a, b) -> bool:
    """Equal values (bit for bit up to the sign of zero), NaN where the other is NaN, same shape."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def outputs_equal(x, y, upto=None, keys=PM.KEYS) -> bool:
    """Every key equal (floats bit for bit, NaN to NaN; bool / int8 exactly, dtype included), on bars [0, upto)."""
    for k in keys:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if upto is not None:
            a, b = a[:upto], b[:upto]
        if k in PM.FLOAT_KEYS:
            if not same(a, b):
                return False
        elif not (a.dtype == b.dtype and np.array_equal(a, b)):
            return False
    return True


def first(x) -> int:
    """The first bar with a value (the length when there is none)."""
    ok = np.flatnonzero(~np.isnan(np.asarray(x, np.float64)))
    return int(ok[0]) if ok.size else len(x)


# ───────────────────────────── the transcription (the script, bar by bar) ─────────────────────────────

def vmax(a, b):
    """v4's ``max``: na if either is na, else the greater operand; of two zeros +0.0, whatever the order (IEEE 754-2019
    ``maximum``; the reconciliation: this used to return the second operand on a tie, as the port did)."""
    if a != a or b != b:
        return NAN
    if a > b:
        return a
    if b > a:
        return b
    return b if math.copysign(1.0, a) < 0.0 else a


def vmin(a, b):
    """v4's ``min``: the mirror; of two zeros -0.0, whatever the order."""
    if a != a or b != b:
        return NAN
    if a < b:
        return a
    if b < a:
        return b
    return b if math.copysign(1.0, a) > 0.0 else a


def sma_at(xs, t, n):
    """pine_sma at bar t of the history ``xs``: the sum of xs[t - i] / n for i = 0 (this bar) .. n - 1 (na when the
    window is incomplete or holds an na: arithmetic with na)."""
    if t < n - 1:
        return NAN
    acc = 0.0
    for i in range(n):
        acc = acc + xs[t - i] / n
    return acc


def wma_at(xs, t, n):
    """pine_wma: weight (n - i) * n on xs[t - i], weights and products added from this bar back, one division."""
    if t < n - 1:
        return NAN
    norm = 0.0
    acc = 0.0
    for i in range(n):
        weight = (n - i) * n
        norm = norm + weight
        acc = acc + xs[t - i] * weight
    return acc / norm


def sum_at(xs, t, n):
    """v4's ``sum(x, n)``: the last n values added from this bar back; na until n values exist."""
    if t < n - 1:
        return NAN
    acc = 0.0
    for i in range(n):
        acc = acc + xs[t - i]
    return acc


def linreg_at(xs, t, n, off):
    """``linreg(x, n, off)`` at bar t: x = j for j = 0 (the oldest value of the window) .. n - 1, the sums over j
    ascending, intercept + slope * (n - 1 - off)."""
    if t < n - 1:
        return NAN
    sx = sxx = sy = sxy = 0.0
    for j in range(n):
        y = xs[t - (n - 1) + j]
        sx = sx + j
        sxx = sxx + j * j
        sy = sy + y
        sxy = sxy + j * y
    slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    intercept = (sy - slope * sx) / n
    return intercept + slope * (n - 1 - off)


def fused(m, k, a):
    """m + k * a with ONE rounding (what a fused multiply-add would give): exact rationals, then one rounding."""
    if m != m or k != k or a != a:
        return NAN
    return float(Fraction(m) + Fraction(k) * Fraction(a))


class Ema:
    """One ``ema(x, n)`` call site (pine_ema): alpha = 2 / (n + 1); while the previous value is na the value is x itself
    (``seed="first"``: the first non-na x starts it) or the pine_sma of the last n inputs (``seed="sma"``)."""

    def __init__(self, n, seed):
        self.n, self.seed, self.alpha = n, seed, 2 / (n + 1)
        self.xs, self.prev = [], NAN

    def __call__(self, x):
        self.xs.append(x)
        if self.prev != self.prev:
            v = x if self.seed == "first" else sma_at(self.xs, len(self.xs) - 1, self.n)
        else:
            v = self.alpha * x + (1 - self.alpha) * self.prev
        self.prev = v
        return v


class Rma:
    """One ``atr(n)`` call site's RMA (pine_rma): alpha = 1 / n; while the previous value is na the value is the
    pine_sma of the last n inputs, then alpha * x + (1 - alpha) * prev."""

    def __init__(self, n):
        self.n, self.alpha, self.xs, self.prev = n, 1 / n, [], NAN

    def __call__(self, x):
        self.xs.append(x)
        if self.prev != self.prev:
            v = sma_at(self.xs, len(self.xs) - 1, self.n)
        else:
            v = self.alpha * x + (1 - self.alpha) * self.prev
        self.prev = v
        return v


class PineScript:
    """
    The script's computing lines (L8-L14, L19-L84, L87-L99), transcribed bar by bar in plain Python floats from the
    source, with its own true range, pine_sma, pine_rma, pine_ema, pine_wma, sum and linreg (one object per Pine call
    site that keeps state); ``run`` returns the contract's arrays. Every reading of the port is a switch here too (the
    defaults: the script as written), plus four misreadings that are not readings of the script:

    * ``round2``: the average and the final bands rounded to 2 decimals (trap 13);
    * ``normalize_percent``: the normalised offset "fixed" into a fraction of the average, MAvg * ((M * atr) / close)
      (trap 9);
    * ``price_close``: the price crosses read the close instead of src (trap 6);
    * ``fused``: each raw band rounded once (a fused multiply-add) instead of twice (the product, then the sum).
    """

    MISREADINGS = dict(round2=False, normalize_percent=False, price_close=False, fused=False)

    def __init__(self, **kw):
        self.p = {**PM.DEFAULTS, **PM.READINGS}
        self.x = dict(self.MISREADINGS)
        for k, v in kw.items():
            if k in self.p:
                self.p[k] = v
            elif k in self.x:
                self.x[k] = v
            else:
                raise TypeError(k)

    def run(self, o, h, l, c):
        P, W = self.p, self.x
        o, h, l, c = ([float(v) for v in np.asarray(a, np.float64)] for a in (o, h, l, c))
        n_bars = len(c)
        per, M, L, mav = int(P["periods"]), float(P["multiplier"]), int(P["length"]), P["mav"]

        def div(a, b):                                   # Pine v4's a / b of input integers (trap 10)
            return float(a // b) if P["int_division"] else a / b

        valpha, wwalpha, half = div(2, L + 1), div(1, L), div(L, 2)           # L21, L29, L32
        lag = int(math.floor(half if half == math.floor(half + 0.5) else div(L - 1, 2)))   # L32: Pine's round
        inner, outer = int(math.ceil(half)), int(math.floor(half)) + 1       # L54
        zero = P["var_wwma_start"] == "zero"
        ieee = P["cross_na"] == "ieee"
        pick = {"open": lambda op, hi, lo, cl: op, "high": lambda op, hi, lo, cl: hi,
                "low": lambda op, hi, lo, cl: lo, "close": lambda op, hi, lo, cl: cl,
                "hl2": lambda op, hi, lo, cl: (hi + lo) / 2, "hlc3": lambda op, hi, lo, cl: (hi + lo + cl) / 3,
                "ohlc4": lambda op, hi, lo, cl: (op + hi + lo + cl) / 4}[P["src"]]

        out = {k: np.full(n_bars, NAN) for k in PM.FLOAT_KEYS}
        ev = {k: np.zeros(n_bars, bool) for k in EVENT_KEYS}
        dirs, flips = np.zeros(n_bars, np.int8), np.zeros(n_bars, np.int8)
        rma, ema, zl = Rma(per), Ema(L, P["ema_seed"]), Ema(L, P["ema_seed"])
        srcs, tr_sma, tma_in, ups, downs = [], [], [], [], []
        var_p = wwma_p = NAN
        l_hist = s_hist = NAN                        # the previous longStop and shortStop (or the previous raw bands)
        d_prev = P["dir0"]                           # L82 on bar 0: the declared start (no previous dir)
        m1 = pm1 = ps1 = c1 = NAN                    # MAvg[1], PMax[1], the price-cross source[1], close[1]
        for t in range(n_bars):
            op, hi, lo, cl = o[t], h[t], l[t], c[t]
            s = pick(op, hi, lo, cl)                                                 # L8
            srcs.append(s)
            # the true ranges: tr(true) (bar 0: high - low) and v4's variable tr = tr(false) (bar 0: na)
            tr_true = hi - lo if t == 0 else vmax(vmax(hi - lo, abs(hi - c[t - 1])), abs(lo - c[t - 1]))
            tr_false = NAN if t == 0 else tr_true
            tr_sma.append(tr_false if P["sma_tr0"] == "na" else tr_true)
            atr2 = sma_at(tr_sma, t, per)                                            # L19
            atr = rma(tr_true if P["atr_tr0"] == "hl" else tr_false) if P["change_atr"] else atr2   # L20

            if mav == "SMA":                                                         # L39-L74
                m = sma_at(srcs, t, L)
            elif mav == "EMA":
                m = ema(s)
            elif mav == "WMA":
                m = wma_at(srcs, t, L)
            elif mav == "TMA":
                tma_in.append(sma_at(srcs, t, inner))
                m = sma_at(tma_in, t, outer)
            elif mav == "VAR":
                s1 = srcs[t - 1] if t else NAN
                ups.append(s - s1 if s > s1 else 0.0)                                # L22
                downs.append(s1 - s if s < s1 else 0.0)                              # L23
                vu, vd = sum_at(ups, t, 9), sum_at(downs, t, 9)                      # L24-L25
                tot = vu + vd
                cmo = (vu - vd) / tot if (tot == tot and tot != 0.0) else NAN       # L26 (0 / 0 is na)
                cmo = 0.0 if cmo != cmo else cmo
                k = valpha * abs(cmo)
                prev = var_p if var_p == var_p else (0.0 if zero else s)
                ks = k * s
                m = (0.0 if ks != ks else ks) + (1 - k) * prev                       # L28
                var_p = m
            elif mav == "WWMA":
                prev = wwma_p if wwma_p == wwma_p else (0.0 if zero else s)
                m = wwalpha * s + (1 - wwalpha) * prev                               # L31
                wwma_p = m
            elif mav == "ZLEMA":
                m = zl(s + (s - srcs[t - lag]) if t >= lag else NAN)                # L33-L34
            else:
                lrc, lrc1 = linreg_at(srcs, t, L, 0), linreg_at(srcs, t, L, 1)       # L35-L36
                m = linreg_at(srcs, t, L, 0) + (lrc - lrc1)                          # L37-L38
            if W["round2"] and m == m:
                m = round(m, 2)

            prod = M * atr                                                           # L75, L78
            if P["normalize"]:
                off = m * (prod / cl) if W["normalize_percent"] else prod / cl
            else:
                off = prod
            if W["fused"] and not P["normalize"]:
                lr, sr = fused(m, -M, atr), fused(m, M, atr)
            else:
                lr, sr = m - off, m + off
            lp = l_hist if l_hist == l_hist else lr                                  # L76
            sp = s_hist if s_hist == s_hist else sr                                  # L79
            ref = {"mavg": m, "mavg_prev": m1, "close_prev": c1}[P["ratchet_test"]]
            if P["ratchet_strict"]:
                hold_long, hold_short = ref > lp, ref < sp
            else:
                hold_long, hold_short = ref >= lp, ref <= sp
            ls = vmax(lr, lp) if hold_long else lr                                   # L77
            ss = vmin(sr, sp) if hold_short else sr                                  # L80
            if W["round2"]:
                ls = round(ls, 2) if ls == ls else ls
                ss = round(ss, 2) if ss == ss else ss
            up_level, dn_level = (sp, lp) if P["flip_band"] == "previous" else (ss, ls)
            if P["flip_strict"]:
                go_up, go_dn = m > up_level, m < dn_level
            else:
                go_up, go_dn = m >= up_level, m <= dn_level
            d = d_prev                                                               # L81-L82
            if d == -1 and go_up:                                                    # L83
                d = 1
            elif d == 1 and go_dn:
                d = -1
            pm = ls if d == 1 else ss                                                # L84

            ps = cl if W["price_close"] else s
            if ieee:
                buy, sell = m > pm and not (m1 > pm1), m < pm and not (m1 < pm1)
                buy_p, sell_p = ps > pm and not (ps1 > pm1), ps < pm and not (ps1 < pm1)
            else:
                buy, sell = m > pm and m1 <= pm1, m < pm and m1 >= pm1               # L93, L95
                buy_p, sell_p = ps > pm and ps1 <= pm1, ps < pm and ps1 >= pm1       # L97, L99
            for k, v in (("atr2", atr2), ("atr", atr), ("mavg", m), ("long_stop", ls), ("short_stop", ss),
                         ("long_stop_prev", lp), ("short_stop_prev", sp), ("pmax", pm)):
                out[k][t] = v
            for k, v in (("buy", buy), ("sell", sell), ("cross", buy or sell), ("buy_price", buy_p),
                         ("sell_price", sell_p), ("cross_price", buy_p or sell_p)):
                ev[k][t] = v
            dirs[t] = d
            if t and dirs[t - 1] == -1 and d == 1:
                flips[t] = 1
            elif t and dirs[t - 1] == 1 and d == -1:
                flips[t] = -1
            l_hist, s_hist = (ls, ss) if P["prev_band"] == "final" else (lr, sr)
            d_prev, m1, pm1, ps1, c1 = d, m, pm, ps, cl
        out.update(ev)
        out["dir"], out["flip"] = dirs, flips
        return {k: out[k] for k in PM.KEYS}


# ───────────────────────────── bars ─────────────────────────────

def mid_bars(closes, half=0.5):
    """Bars whose close is their midpoint: open = close, high / low = close +- half (so hl2 = close)."""
    c = np.asarray(closes, np.float64)
    return [c.copy(), c + half, c - half, c.copy()]


def mirror(b, level):
    """The bars reflected about level / 2 (exact on a dyadic grid): open, close -> level - open, level - close; high,
    low -> level - low, level - high."""
    o, h, l, c = b
    return [level - o, level - l, level - h, level - c]


def random_bars(n, seed, grid=None, start=2000.0, vol=1.0):
    """A random walk with random wicks; ``grid`` rounds every price to a multiple of it (0.5: exact dyadic values)."""
    rng = np.random.default_rng(seed)
    c = start + np.cumsum(vol * rng.standard_normal(n))
    h = c + np.abs(vol * rng.standard_normal(n))
    lo = c - np.abs(vol * rng.standard_normal(n))
    o = np.concatenate(([c[0]], c[:-1])) + 0.1 * vol * rng.standard_normal(n)
    if grid is not None:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
    return [o, np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c)), c]


def regime_bars(n, seed):
    """Trending, flat and volatile stretches (drift and volatility change every 50-300 bars) and a few gaps of 30."""
    rng = np.random.default_rng(seed)
    c = np.empty(n)
    x, i = 2000.0, 0
    while i < n:
        k = int(rng.integers(50, 300))
        drift = float(rng.choice([-1.0, -0.3, 0.0, 0.3, 1.0]))
        vol = float(rng.choice([0.2, 1.0, 3.0]))
        if i and rng.random() < 0.3:
            x += float(rng.choice([-30.0, 30.0]))
        for j in range(i, min(n, i + k)):
            x += drift + vol * rng.standard_normal()
            c[j] = x
        i += k
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(c + np.abs(rng.standard_normal(n)), o)
    lo = np.minimum(c - np.abs(rng.standard_normal(n)), o)
    return [o, h, lo, c]


def tr_ramp_bars(n=30):
    """Close 100 on every bar, high / low 100 +- (i + 1) / 2: the true range of bar i is i + 1 (bar 0: high - low)."""
    i = np.arange(n, dtype=float)
    c = np.full(n, 100.0)
    return [c.copy(), 100.0 + (i + 1) / 2, 100.0 - (i + 1) / 2, c]


H1_MAVG = [100.0, 101.0, 99.5, 97.9, 99.0, 101.5]
EXACT = dict(mav="SMA", length=2, periods=1, multiplier=1.0)   # on a 0.5 grid every value is exact (dyadic)


def h1(**kw):
    """The specification's H1: the band function fed MAvg directly, ATR 1.0 on every bar, multiplier 3."""
    return PM.bands(np.array(H1_MAVG), np.ones(6), 3.0, **kw)


# ───────────────────────────── 1. the traps (spec_pmax.md section 8) ─────────────────────────────

def test_trap01_the_previous_band_is_the_final_one_after_its_ratchet():
    """L76 / L79: longStopPrev is the previous bar's FINAL band (after its ratchet), falling back to this bar's raw
    band only where that is na. H1 bar 3: longStopPrev = 98.0, the band held by bar 2's ratchet (bar 2's raw band is
    96.5), so the average 97.9 is below it: a Sell. The misreading (the previous RAW band, 96.5) sees no Sell, and on
    a random walk it never flips (a flip would need the average to fall by 3 ATR in one bar)."""
    out = h1()
    raw_long = [m - 3.0 for m in H1_MAVG]
    assert raw_long[2] == 96.5 and out["long_stop"][2] == 98.0 and out["long_stop_prev"][3] == 98.0
    assert out["long_stop_prev"].tolist() == [raw_long[0]] + out["long_stop"][:-1].tolist()
    assert out["short_stop_prev"].tolist() == [H1_MAVG[0] + 3.0] + out["short_stop"][:-1].tolist()
    assert out["sell"][3] and out["dir"][3] == -1
    bad = h1(prev_band="raw")
    assert bad["long_stop_prev"][3] == 96.5 and not bad["sell"][3] and bad["dir"].tolist() == [1] * 6
    # the pipeline: after the first band bar the previous band is the previous final band
    b = random_bars(4000, 11)
    good = PM.pmax(*b)
    assert same(good["long_stop_prev"][10:], good["long_stop"][9:-1])
    assert same(good["short_stop_prev"][10:], good["short_stop"][9:-1])
    assert good["long_stop_prev"][9] == good["mavg"][9] - 3.0 * good["atr"][9]        # the nz fallback: raw
    assert good["short_stop_prev"][9] == good["mavg"][9] + 3.0 * good["atr"][9]
    alt = PM.pmax(*b, prev_band="raw")
    assert same(alt["long_stop_prev"][10:], (good["mavg"] - 3.0 * good["atr"])[9:-1])
    assert (good["flip"] != 0).sum() > 20 and (alt["flip"] != 0).sum() == 0
    assert outputs_equal(PineScript(prev_band="raw").run(*b), alt)


def test_trap02_the_ratchet_tests_the_current_average():
    """L77 / L80 test the CURRENT average against the previous band (the classic Supertrend tests the previous close).
    H1: on bar 2 the average 99.5 is above the previous band 98.0, so the band holds at 98.0 although its raw value is
    96.5; on bar 3 the average 97.9 is not, so the band resets to its raw value 94.9. The misreadings: with the
    previous average (99.5 on bar 3) the band holds at 98.0 on bar 3; with the previous close (97.5 on bar 1, below
    the band 98.0) it resets on bar 2 to 96.5, holds that on bar 3, and the Sell is lost."""
    out = h1()
    assert out["long_stop"].tolist()[:4] == [97.0, 98.0, 98.0, 97.9 - 3.0] and 97.9 - 3.0 == 94.9
    mp = h1(ratchet_test="mavg_prev")
    assert mp["long_stop"].tolist()[:4] == [97.0, 98.0, 98.0, 98.0] and mp["sell"][3]
    close = np.array([100.0, 97.5, 99.5, 99.0, 99.0, 101.5])
    cp = PM.bands(np.array(H1_MAVG), np.ones(6), 3.0, close=close, ratchet_test="close_prev")
    assert cp["long_stop"].tolist()[:4] == [97.0, 98.0, 96.5, 96.5] and not cp["sell"].any()
    assert outputs_equal(PM.bands(np.array(H1_MAVG), np.ones(6), 3.0, close=close), out, keys=PM.BAND_KEYS)
    # the pipeline: the final bands are the ratchet of the current average on every bar
    b = random_bars(4000, 12)
    o = PM.pmax(*b)
    m, a = o["mavg"], o["atr"]
    raw_l, raw_s = m - 3.0 * a, m + 3.0 * a
    with np.errstate(invalid="ignore"):
        assert same(o["long_stop"], np.where(m > o["long_stop_prev"], np.maximum(raw_l, o["long_stop_prev"]), raw_l))
        assert same(o["short_stop"], np.where(m < o["short_stop_prev"], np.minimum(raw_s, o["short_stop_prev"]),
                                              raw_s))
        held = (o["long_stop"] > raw_l).sum()
    assert held > 500                                              # the ratchet holds the band on many bars
    for kw in ({"ratchet_test": "mavg_prev"}, {"ratchet_test": "close_prev"}):
        alt = PM.pmax(*b, **kw)
        assert (alt["long_stop"][9:] != o["long_stop"][9:]).sum() > 200, kw
        assert outputs_equal(PineScript(**kw).run(*b), alt), kw
    assert (PM.pmax(*b, ratchet_test="close_prev")["flip"] != 0).sum() == 0      # reset before the average gets there


def test_trap03_the_flip_tests_the_previous_bands_strictly():
    """L83: the average against longStopPrev / shortStopPrev, strictly. H1 bar 3: 97.9 < 98.0 = longStopPrev (Sell),
    although this bar's own long band 94.9 is below the average; bar 5: 101.5 > 100.9 = shortStopPrev (Buy), although
    this bar's raw short band is 104.5. Against this bar's bands (the misreading) neither flip happens: with M * atr > 0
    the average is never below its own final long band nor above its own final short band, so that reading never
    flips at all."""
    out = h1()
    assert out["dir"].tolist() == [1, 1, 1, -1, -1, 1] and out["flip"].tolist() == [0, 0, 0, -1, 0, 1]
    assert out["long_stop"][3] < H1_MAVG[3] < out["long_stop_prev"][3]
    assert out["short_stop_prev"][5] == 97.9 + 3.0 < H1_MAVG[5] < H1_MAVG[5] + 3.0 == out["short_stop"][5]
    cur = h1(flip_band="current")
    assert cur["dir"].tolist() == [1] * 6 and not cur["cross"].any()
    # the pipeline: the direction changes exactly where the average crosses the previous bands
    b = random_bars(4000, 13)
    o = PM.pmax(*b)
    d, m = o["dir"].astype(int), o["mavg"]
    prev_d = np.concatenate(([1], d[:-1]))
    with np.errstate(invalid="ignore"):
        want = np.where((prev_d == -1) & (m > o["short_stop_prev"]), 1,
                        np.where((prev_d == 1) & (m < o["long_stop_prev"]), -1, prev_d))
    assert np.array_equal(d, want) and (o["flip"] != 0).sum() > 20
    alt = PM.pmax(*b, flip_band="current")
    assert (alt["flip"] != 0).sum() == 0 and outputs_equal(PineScript(flip_band="current").run(*b), alt)


def test_trap04_the_direction_starts_at_plus_one_and_the_first_pmax_bar_has_no_label():
    """L81-L82: dir is declared 1 and, its previous value being na on bar 0, keeps that 1 there; through the warm-up
    every test compares with na, so dir stays 1; on the first PMax bar (9) the previous bands are the raw ones and
    nothing can flip, and the cross needs PMax of bar 8, which is na: no label (H5). The misreadings: a start at -1
    (another first flip in the warm-up, the same outputs once both directions agree), a start at 0 (no test can fire:
    never a flip, PMax the short band, above the average), and the cross's na rule written as "not above before" (a
    label on bar 9)."""
    b = random_bars(3000, 14)
    out = PM.pmax(*b)
    assert np.all(out["dir"][:10] == 1) and np.isnan(out["pmax"][:9]).all() and not np.isnan(out["pmax"][9])
    for k in EVENT_KEYS:
        assert not out[k][:10].any(), k
    assert np.all(out["flip"][:10] == 0)
    neg = PM.pmax(*b, dir0=-1)
    assert np.all(neg["dir"][:10] == -1) and neg["pmax"][9] == out["short_stop"][9]
    j = 9 + int(np.argmax(neg["dir"][9:] == out["dir"][9:]))        # the first bar where both directions agree
    assert j > 9 and np.array_equal(neg["dir"][j:], out["dir"][j:]) and same(neg["pmax"][j:], out["pmax"][j:])
    assert outputs_equal({k: v[j + 1:] for k, v in neg.items()}, {k: v[j + 1:] for k, v in out.items()})
    assert not outputs_equal(neg, out)
    zero = PM.pmax(*b, dir0=0)
    assert np.all(zero["dir"] == 0) and np.all(zero["flip"] == 0) and same(zero["pmax"], zero["short_stop"])
    assert np.all(zero["pmax"][9:] > zero["mavg"][9:]) and not (zero["buy"] | zero["sell"]).any()
    ieee = PM.pmax(*b, cross_na="ieee")
    hl2 = (b[1] + b[2]) / 2
    assert ieee["buy"][9] and ieee["cross"][9] and not out["buy"][9]
    assert ieee["buy_price"][9] == (hl2[9] > ieee["pmax"][9]) and ieee["sell_price"][9] == (hl2[9] < ieee["pmax"][9])
    assert outputs_equal({k: v[10:] for k, v in ieee.items()}, {k: v[10:] for k, v in out.items()})
    for kw in ({"dir0": -1}, {"dir0": 0}, {"cross_na": "ieee"}):
        assert outputs_equal(PineScript(**kw).run(*b), PM.pmax(*b, **kw)), kw


@pytest.mark.parametrize("mav", PM.MA_TYPES)
def test_trap05_the_labels_are_the_flips_invariant_i1(mav):
    """Invariant I1 on every bar of random walks, for every average type: with M * atr > 0, dir = +1 implies
    PMax < MAvg and dir = -1 implies PMax > MAvg strictly, so a Buy is exactly a flip up and a Sell a flip down
    (``i1_violations`` finds nothing). A zero multiplier breaks it: PMax is then the average itself, the direction
    still flips, the labels never fire."""
    for seed, grid in ((1, None), (2, None), (3, 0.5)):
        b = random_bars(4000, 100 + seed, grid=grid)
        out = PM.pmax(*b, mav=mav)
        assert not PM.i1_violations(out).any()
        f = out["flip"]
        assert np.array_equal(out["buy"], f == 1) and np.array_equal(out["sell"], f == -1)
        ok = ~np.isnan(out["pmax"])
        up, dn = ok & (out["dir"] == 1), ok & (out["dir"] == -1)
        assert np.all(out["pmax"][up] < out["mavg"][up]) and np.all(out["pmax"][dn] > out["mavg"][dn])
        assert (f != 0).sum() > 10
    zero = PM.pmax(*b, mav=mav, multiplier=0.0)
    assert (zero["flip"] != 0).sum() > 0 and not (zero["buy"] | zero["sell"]).any()
    assert same(zero["pmax"][9:], zero["mavg"][9:]) and PM.i1_violations(zero).any()


def test_trap06_the_source_is_hl2_for_the_average_and_the_price_crosses():
    """L8: src = hl2 feeds the average (H2, ``test_h2``) AND the price-cross signals (L97, L99). On wide random bars
    the crosses of hl2 and PMax are not those of the close and PMax (the transcription's ``price_close``), and the
    close as the source (``src="close"``) changes the average and so everything."""
    b = random_bars(4000, 16, vol=2.0)
    out = PM.pmax(*b)
    hl2, pm = (b[1] + b[2]) / 2, out["pmax"]
    over, under = I.crossover(hl2[9:], pm[9:]), I.crossunder(hl2[9:], pm[9:])
    assert np.array_equal(out["buy_price"][9:], over) and np.array_equal(out["sell_price"][9:], under)
    with_close = PineScript(price_close=True).run(*b)
    assert outputs_equal(with_close, out, keys=[k for k in PM.KEYS if k not in EVENT_KEYS[3:]])
    assert (with_close["buy_price"] != out["buy_price"]).sum() > 20
    assert np.array_equal(with_close["buy_price"][9:], I.crossover(b[3][9:], pm[9:]))
    assert not same(PM.pmax(*b, src="close")["mavg"], out["mavg"])


def test_trap07_the_ema_starts_at_its_first_value_and_the_sma_start_fades():
    """``ema`` as pine_ema: bar 0's value is hl2 of bar 0. The SMA start (TradingView's runtime, the reading
    ``ema_seed="sma"``) is na on bars 0-8 and the SMA of hl2 on bar 9; the gap between the two shrinks by
    (1 - alpha) = 9/11 per bar, below 1e-8 of its start after 92 bars. It moves the first bands, and on this walk no
    direction. The ZLEMA's EMA takes the same reading (first value at bar 5, or 5 + 9 = 14)."""
    b = random_bars(400, 21)
    f, s = PM.pmax(*b), PM.pmax(*b, ema_seed="sma")
    hl2 = (b[1] + b[2]) / 2
    assert f["mavg"][0] == hl2[0] and np.isnan(s["mavg"][:9]).all() and s["mavg"][9] == I.sma(hl2, 10)[9]
    g = f["mavg"] - s["mavg"]
    assert abs(g[9]) > 0.05
    assert np.allclose(g[10:40] / g[9:39], 9 / 11, rtol=1e-7, atol=0)
    assert abs(g[9 + 92]) < 1e-8 * abs(g[9]) < abs(g[9 + 91])
    assert not same(f["pmax"][9:20], s["pmax"][9:20]) and np.array_equal(f["dir"], s["dir"])
    zf, zs = PM.pmax(*b, mav="ZLEMA"), PM.pmax(*b, mav="ZLEMA", ema_seed="sma")
    assert first(zf["mavg"]) == 5 and first(zs["mavg"]) == 14
    for kw in ({"ema_seed": "sma"}, {"ema_seed": "sma", "mav": "ZLEMA"}):
        assert outputs_equal(PineScript(**kw).run(*b), PM.pmax(*b, **kw)), kw


def test_trap08_atr_is_wilders_rma_of_tr_true_and_atr2_the_sma_of_tr_false():
    """L19-L20: ``atr(10)`` averages tr(true), whose bar 0 is high - low (first ATR at bar 9, ``test_h3``); ``atr2``
    averages v4's variable ``tr`` = tr(false), na on bar 0 (first value at bar 10). The misreadings swap them: the
    RMA fed tr(false) starts at bar 10 with the mean of TR[1..10] = 6.5; atr2 fed tr(true) has a value at bar 9 (the
    RMA's seed, 5.5) and the same values from bar 10. With change_atr=False the ATR in use is atr2: PMax from bar 10."""
    b = tr_ramp_bars()
    out = PM.pmax(*b)
    assert np.isnan(out["atr2"][:10]).all() and abs(out["atr2"][10] - 6.5) < 1e-14
    na = PM.pmax(*b, atr_tr0="na")
    assert np.isnan(na["atr"][:10]).all() and na["atr"][10] == out["atr2"][10] and first(na["pmax"]) == 10
    hl = PM.pmax(*b, sma_tr0="hl")
    assert hl["atr2"][9] == out["atr"][9] and same(hl["atr2"][10:], out["atr2"][10:])
    sma = PM.pmax(*b, change_atr=False)
    assert same(sma["atr"], out["atr2"]) and first(sma["pmax"]) == 10 and first(out["pmax"]) == 9
    assert first(PM.pmax(*b, change_atr=False, sma_tr0="hl")["pmax"]) == 9
    for kw in ({"atr_tr0": "na"}, {"sma_tr0": "hl"}, {"change_atr": False}, {"change_atr": False, "sma_tr0": "hl"}):
        assert outputs_equal(PineScript(**kw).run(*b), PM.pmax(*b, **kw)), kw


def test_trap09_normalize_divides_the_product_by_the_close():
    """L75 / L78 with Normalize: the offset is (M * atr) / close, the product first: a few thousandths of a price unit
    for prices near 2000, so the bands sit almost on the average (and it flips far more often). It is the script's
    literal arithmetic, not a percentage of price: the "fixed" reading MAvg * ((M * atr) / close) (the
    transcription's ``normalize_percent``) puts the bands about 3 ATR away again."""
    b = random_bars(3000, 9)
    out = PM.pmax(*b, normalize=True)
    m, a, c = out["mavg"], out["atr"], b[3]
    assert out["long_stop"][9] == m[9] - 3.0 * a[9] / c[9] == out["long_stop_prev"][9]
    assert out["short_stop"][9] == m[9] + 3.0 * a[9] / c[9] == out["short_stop_prev"][9]
    raw_l = m - (3.0 * a) / c
    with np.errstate(invalid="ignore"):
        assert same(out["long_stop"], np.where(m > out["long_stop_prev"], np.maximum(raw_l, out["long_stop_prev"]),
                                               raw_l))
    gap = np.abs(out["pmax"][9:] - m[9:])
    assert gap.max() < 0.01 and np.all(gap > 0) and not PM.i1_violations(out).any()
    assert (out["flip"] != 0).sum() > 2 * (PM.pmax(*b)["flip"] != 0).sum()
    pct = PineScript(normalize=True, normalize_percent=True).run(*b)
    assert np.nanmedian(np.abs(pct["pmax"][9:] - pct["mavg"][9:])) > 1.0
    assert outputs_equal(PineScript(normalize=True).run(*b), out)


def test_trap10_input_integers_divide_as_floats():
    """L21, L29, L32, L54: an input integer divides as a float: VAR's 2 / 11 and WWMA's 1 / 10 are fractions (integer
    division would make both 0 and the averages 0.0 on every bar); the TMA of the odd length 11 is SMA(SMA(src, 6),
    6) (integer division: SMA(SMA(src, 5), 6)), of the even length 10 SMA(SMA(src, 5), 6) under both; ZLEMA's lag is
    floor(L / 2) under both. Length 1 divides 2 / 2 and 1 / 1, which nothing truncates."""
    b = random_bars(1500, 10)
    s = (b[1] + b[2]) / 2
    for mav in ("VAR", "WWMA"):
        good, bad = PM.get_ma(s, mav, 10), PM.get_ma(s, mav, 10, int_division=True)
        assert np.all(bad == 0.0) and np.all(good[9:] > 0.0), mav
        assert same(PM.get_ma(s, mav, 1, int_division=True), PM.get_ma(s, mav, 1)), mav
    tma11, tma11i = PM.get_ma(s, "TMA", 11), PM.get_ma(s, "TMA", 11, int_division=True)
    assert same(tma11, I.sma(I.sma(s, 6), 6)) and first(tma11) == 10
    assert same(tma11i, I.sma(I.sma(s, 5), 6)) and first(tma11i) == 9 and not same(tma11, tma11i)
    assert same(PM.get_ma(s, "TMA", 10, int_division=True), PM.get_ma(s, "TMA", 10))
    assert same(PM.get_ma(s, "TMA", 10), I.sma(I.sma(s, 5), 6))
    for length in (1, 2, 3, 10, 11, 20, 21):
        assert same(PM.get_ma(s, "ZLEMA", length, int_division=True), PM.get_ma(s, "ZLEMA", length)), length
    assert np.all(PM.pmax(*b, mav="VAR", int_division=True)["mavg"] == 0.0)
    for kw in (dict(mav="VAR", int_division=True), dict(mav="TMA", length=11, int_division=True)):
        assert outputs_equal(PineScript(**kw).run(*b), PM.pmax(*b, **kw)), kw


def test_trap11_var_and_wwma_start_from_zero():
    """L28 / L31: the previous VAR and WWMA, na on bar 0, are read as 0 there: WWMA[0] = 0.1 * src[0] (a tenth of the
    price) and VAR is 0.0 on bars 0-7 (the CMO is nz'd to 0 while its 9-bar sums are na), so both climb from 0 over
    many bars. The misreading (start from price): VAR is src[0] on bars 0-7, WWMA[0] = 0.1 * src[0] + 0.9 * src[0]."""
    b = random_bars(1500, 11)
    s = (b[1] + b[2]) / 2
    w, v = PM.get_ma(s, "WWMA", 10), PM.get_ma(s, "VAR", 10)
    assert w[0] == 0.1 * s[0] + (1 - 0.1) * 0.0 and w[1] == 0.1 * s[1] + (1 - 0.1) * w[0]
    assert np.all(v[:8] == 0.0) and v[8] > 0.0
    assert w[15] < 0.85 * s[15] and v[20] < 0.8 * s[20]                  # still far below the price
    wp, vp = PM.get_ma(s, "WWMA", 10, var_wwma_start="price"), PM.get_ma(s, "VAR", 10, var_wwma_start="price")
    assert wp[0] == 0.1 * s[0] + (1 - 0.1) * s[0] and np.all(vp[:8] == s[0])
    assert abs(wp[20] / s[20] - 1.0) < 0.01 and abs(vp[20] / s[20] - 1.0) < 0.01
    for kw in (dict(mav="VAR", var_wwma_start="price"), dict(mav="WWMA", var_wwma_start="price")):
        assert outputs_equal(PineScript(**kw).run(*b), PM.pmax(*b, **kw)), kw


@pytest.mark.parametrize("mav", PM.MA_TYPES)
def test_trap12_every_average_type_equals_its_formula(mav):
    """getMA's eight branches (L39-L72), each against a formula written independently here with numpy / Python in
    another arithmetic form (to 1e-12 relative, 1e-10 for TSF's least squares), with the same first value."""
    b = random_bars(800, 12)
    s = (b[1] + b[2]) / 2
    n = len(s)
    win = np.lib.stride_tricks.sliding_window_view
    got = PM.pmax(*b, mav=mav)["mavg"]
    want = np.full(n, NAN)
    if mav == "SMA":
        want[9:] = win(s, 10).mean(axis=1)
    elif mav == "EMA":
        e = want[0] = s[0]
        for t in range(1, n):
            e = e + (2 / 11) * (s[t] - e)
            want[t] = e
    elif mav == "WMA":
        wts = np.arange(1.0, 11.0)                           # the oldest value of the window weighs 1, this bar 10
        want[9:] = win(s, 10) @ wts / wts.sum()
    elif mav == "TMA":
        want[9:] = win(win(s, 5).mean(axis=1), 6).mean(axis=1)
    elif mav == "VAR":
        diff = np.concatenate(([0.0], np.diff(s)))
        e = 0.0
        for t in range(n):
            if t >= 8:
                d9 = diff[t - 8:t + 1]
                up, dn = d9[d9 > 0].sum(), -d9[d9 < 0].sum()
                cmo = (up - dn) / (up + dn) if up + dn > 0 else 0.0
            else:
                cmo = 0.0
            e = e + (2 / 11) * abs(cmo) * (s[t] - e)
            want[t] = e
    elif mav == "WWMA":
        e = 0.0
        for t in range(n):
            e = e + 0.1 * (s[t] - e)
            want[t] = e
    elif mav == "ZLEMA":
        z = 2.0 * s[5:] - s[:-5]
        e = want[5] = z[0]
        for t in range(1, len(z)):
            e = e + (2 / 11) * (z[t] - e)
            want[5 + t] = e
    else:
        xs = np.arange(10.0)
        for t in range(9, n):
            slope, icpt = np.polyfit(xs, s[t - 9:t + 1], 1)
            want[t] = icpt + slope * 10.0                   # the line one bar ahead of this bar (x = 9)
    assert first(got) == first(want)
    tol = 1e-10 if mav == "TSF" else 1e-12
    assert np.allclose(got, want, rtol=tol, atol=1e-9, equal_nan=True), np.nanmax(np.abs(got - want))
    others = [PM.pmax(*b, mav=x)["mavg"] for x in PM.MA_TYPES if x != mav]
    assert all(not same(got, x) for x in others)            # each branch is its own average


def test_trap13_no_rounding_to_precision_2():
    """The declared precision of 2 (L7) formats the status line only: the average and PMax carry every digit (on
    prices near 20 almost every value has more than 2 decimals), and rounding them to 2 decimals (the
    transcription's ``round2``) moves signals."""
    b = random_bars(3000, 13, start=20.0, vol=0.05)
    out = PM.pmax(*b)
    assert np.mean(np.round(out["pmax"][9:], 2) != out["pmax"][9:]) > 0.99
    assert np.mean(np.round(out["mavg"], 2) != out["mavg"]) > 0.99
    rounded = PineScript(round2=True).run(*b)
    assert not np.array_equal(rounded["flip"], out["flip"]) and not np.array_equal(rounded["buy"], out["buy"])
    assert outputs_equal(PineScript().run(*b), out)


def test_trap14_not_a_supertrend_and_plus_one_means_up():
    """PMax's ratchet tests the average, and its flip the average against the previous bands (traps 2-3), so no
    Supertrend helper can be reused: ``external._supertrend`` (the classic Supertrend: bands on hl2, a close-based
    ratchet and flip), fed the same ATR, flips on other bars and about twice as often. +1 means up (not
    ``ta.supertrend``'s -1): on a rising ramp dir is +1 on every bar and PMax lies under the average; on a falling ramp
    it turns to -1 once (bar 16), and PMax lies above the average from there on."""
    t = np.arange(300.0)
    up = PM.pmax(*mid_bars(100.0 + 0.5 * t))
    assert np.all(up["dir"] == 1) and np.all(up["pmax"][9:] < up["mavg"][9:]) and np.all(up["flip"] == 0)
    dn = PM.pmax(*mid_bars(300.0 - 0.5 * t))
    assert np.flatnonzero(dn["flip"]).tolist() == [16] and dn["flip"][16] == -1 and np.all(dn["dir"][16:] == -1)
    assert np.all(dn["pmax"][16:] > dn["mavg"][16:])
    rb = mid_bars(100.0 + 0.5 * t)
    assert np.all(X._supertrend(rb[1], rb[2], rb[3], up["atr"], 3.0)[9:] == 1)       # +1 up there too
    b = random_bars(5000, 4)
    out = PM.pmax(*b)
    st = X._supertrend(b[1], b[2], b[3], out["atr"], 3.0)
    st_flips = set((np.flatnonzero(np.diff(st[9:]) != 0) + 10).tolist())
    pm_flips = set(np.flatnonzero(out["flip"]).tolist())
    assert len(pm_flips) > 20 and len(st_flips) > 1.5 * len(pm_flips) and len(st_flips & pm_flips) < len(pm_flips)


def test_trap15_the_chart_timeframe_only():
    """The empty resolution (L7): the script runs on the chart's own bars; the port has no timeframe input (such a
    keyword is refused), nor any of the display inputs (L15-L18), which compute nothing."""
    b = random_bars(200, 15)
    params = inspect.signature(PM.pmax).parameters
    for kw in ({"resolution": "1D"}, {"timeframe": "1D"}, {"showsupport": False}, {"highlighting": False}):
        assert next(iter(kw)) not in params
        with pytest.raises(TypeError):
            PM.pmax(*b, **kw)


def test_the_arithmetic_order_two_roundings_no_fma():
    """Every raw band is the product M * atr (one rounding), then the sum with the average (a second rounding), in
    the script's order; a fused multiply-add (one rounding, the transcription's ``fused``) changes the last bit of
    some bands (most often where the offset is not small against the price: prices near 20 with ATR near 2 here),
    and the port follows the two-rounding order."""
    b = random_bars(3000, 17, start=20.0, vol=2.0)
    out = PM.pmax(*b)
    assert same(out["long_stop_prev"][9], out["mavg"][9] - (3.0 * out["atr"][9]))
    fma = PineScript(fused=True).run(*b)
    differ = (fma["long_stop"][9:] != out["long_stop"][9:]).sum()
    assert differ > 20 and np.nanmax(np.abs(fma["long_stop"] - out["long_stop"])) < 1e-9
    assert outputs_equal(PineScript().run(*b), out)


# ───────────────────────────── 2. the hand tests (section 9) and the checklist ─────────────────────────────

def test_h1_bands_and_direction_table():
    """spec_pmax.md H1: the band function fed MAvg directly, multiplier 3, ATR 1.0 on every bar, dir starting at 1.
    Every column of the table, to the last bit (decimals as float64 computes them: 94.9 = 97.9 - 3.0)."""
    out = h1()
    m = H1_MAVG
    assert [x - 3.0 for x in m] == [97.0, 98.0, 96.5, 94.9, 96.0, 98.5]             # longRaw
    assert [x + 3.0 for x in m] == [103.0, 104.0, 102.5, 100.9, 102.0, 104.5]       # shortRaw
    want = {
        "long_stop_prev": [97.0, 97.0, 98.0, 98.0, m[3] - 3.0, 96.0],
        "long_stop": [97.0, 98.0, 98.0, m[3] - 3.0, 96.0, 98.5],
        "short_stop_prev": [103.0, 103.0, 103.0, 102.5, m[3] + 3.0, m[3] + 3.0],
        "short_stop": [103.0, 103.0, 102.5, m[3] + 3.0, m[3] + 3.0, 104.5],
        "pmax": [97.0, 98.0, 98.0, m[3] + 3.0, m[3] + 3.0, 98.5],
    }
    for k, v in want.items():
        assert out[k].tolist() == v, k
    assert out["dir"].tolist() == [1, 1, 1, -1, -1, 1] and out["dir"].dtype == np.int8
    assert out["sell"].tolist() == [False, False, False, True, False, False]
    assert out["buy"].tolist() == [False, False, False, False, False, True]
    assert out["cross"].tolist() == [False, False, False, True, False, True]
    assert out["flip"].tolist() == [0, 0, 0, -1, 0, 1]
    assert not PM.i1_violations(out, mavg=np.array(m), atr=np.ones(6)).any()


def test_h2_hl2_moves_the_ema_by_alpha_times_the_gap():
    """H2: flat bars at 100, then a bar with high 110, low 100 and close 109.9: the EMA moves by
    alpha * (hl2 - EMA[t-1]) = (2/11) * (105 - 100), computed alpha * 105 + (1 - alpha) * EMA[t-1]; with the close as
    the source it would move by (2/11) * 9.9."""
    c = np.full(40, 100.0)
    o, h, lo = c.copy(), c + 0.5, c - 0.5
    h[30], lo[30], c[30] = 110.0, 100.0, 109.9
    m = PM.pmax(o, h, lo, c)["mavg"]
    alpha = 2 / 11
    assert m[29] == 100.0 and m[30] == alpha * 105.0 + (1 - alpha) * m[29]
    assert abs((m[30] - m[29]) - alpha * (105.0 - 100.0)) < 1e-12
    mc = PM.pmax(o, h, lo, c, src="close")["mavg"]
    assert mc[30] == alpha * 109.9 + (1 - alpha) * mc[29] and mc[30] - m[30] > 0.8


def test_h3_the_atr_start():
    """H3: TR[0] = high - low; ATR[9] = the mean of TR[0..9] in the reference order (TR[9] / 10 + TR[8] / 10 + ...
    + TR[0] / 10); ATR[10] = 0.1 * TR[10] + 0.9 * ATR[9]. On bars whose true range is i + 1: 5.5 and 6.05."""
    b = tr_ramp_bars()
    out = PM.pmax(*b)
    tr = I.true_range(b[1], b[2], b[3])
    assert tr.tolist() == list(np.arange(1.0, 31.0)) and tr[0] == b[1][0] - b[2][0]
    acc = 0.0
    for i in range(10):
        acc = acc + tr[9 - i] / 10
    assert np.isnan(out["atr"][:9]).all() and out["atr"][9] == acc and abs(acc - 5.5) < 1e-14
    assert out["atr"][10] == 0.1 * tr[10] + (1 - 0.1) * acc and abs(out["atr"][10] - 6.05) < 1e-14
    acc2 = 0.0
    for i in range(10):
        acc2 = acc2 + tr[10 - i] / 10
    assert out["atr2"][10] == acc2 and abs(acc2 - 6.5) < 1e-14


def test_h4_invariant_i1_on_a_long_random_walk():
    """H4: invariant I1 on 30,000 bars: labels equal flips on every bar; no label on the first PMax bar."""
    out = PM.pmax(*random_bars(30000, 101))
    assert not PM.i1_violations(out).any() and (out["flip"] != 0).sum() > 200
    assert np.array_equal(out["buy"], out["flip"] == 1) and np.array_equal(out["sell"], out["flip"] == -1)
    assert not (out["buy"][9] or out["sell"][9] or out["cross"][9])


def test_h5_the_first_pmax_bar_is_9_and_dir_is_plus_one_there():
    """H5: PMax first exists on bar 9 (the ATR's first value; the EMA exists from bar 0), dir is +1 there and PMax is
    the long band, which is the raw band MAvg - 3 * ATR (the nz fallback, then max(raw, raw))."""
    for seed in range(5):
        out = PM.pmax(*random_bars(60, 110 + seed))
        assert first(out["pmax"]) == 9 and out["dir"][9] == 1 and out["pmax"][9] == out["long_stop"][9]
        assert out["long_stop"][9] == out["mavg"][9] - 3.0 * out["atr"][9]


def test_ties_of_the_ratchet_and_of_the_flip_on_hand_values():
    """An average exactly on the previous band: m = 100, 101, 98 with ATR 1 and M 3; bar 2's average equals
    longStopPrev = 98.0. Strict (as written): the band resets to its raw value 95.0 and dir stays +1. ratchet_strict=
    False: the band keeps 98.0, equal to the average (PMax = MAvg: no label, I1 broken). flip_strict=False: dir turns
    to -1 (a Sell, PMax the short band 101). The mirror (the average reflected, dir starting at -1) for the short band
    and the flip up."""
    m, a = np.array([100.0, 101.0, 98.0]), np.ones(3)
    lit = PM.bands(m, a, 3.0)
    assert lit["long_stop_prev"][2] == 98.0 == m[2]
    assert lit["long_stop"].tolist() == [97.0, 98.0, 95.0] and lit["short_stop"].tolist() == [103.0, 103.0, 101.0]
    assert lit["dir"].tolist() == [1, 1, 1] and not lit["cross"].any()
    keep = PM.bands(m, a, 3.0, ratchet_strict=False)
    assert keep["long_stop"][2] == 98.0 == keep["pmax"][2] and keep["dir"][2] == 1 and not keep["cross"].any()
    assert PM.i1_violations(keep, mavg=m, atr=a).tolist() == [False, False, True]
    flip = PM.bands(m, a, 3.0, flip_strict=False)
    assert flip["dir"].tolist() == [1, 1, -1] and flip["sell"].tolist() == [False, False, True]
    assert flip["long_stop"][2] == 95.0 and flip["pmax"][2] == 101.0
    both = PM.bands(m, a, 3.0, ratchet_strict=False, flip_strict=False)
    assert both["dir"][2] == -1 and both["long_stop"][2] == 98.0
    mm = 200.0 - m
    mir = PM.bands(mm, a, 3.0, dir0=-1)
    assert mir["short_stop_prev"][2] == 102.0 == mm[2] and mir["short_stop"][2] == 105.0
    assert mir["dir"].tolist() == [-1, -1, -1]
    assert PM.bands(mm, a, 3.0, dir0=-1, ratchet_strict=False)["short_stop"][2] == 102.0
    fl = PM.bands(mm, a, 3.0, dir0=-1, flip_strict=False)
    assert fl["dir"].tolist() == [-1, -1, 1] and fl["buy"].tolist() == [False, False, True]


def test_ties_in_the_full_pipeline_on_dyadic_bars():
    """Every value exact: closes on a 0.5 grid at their bars' midpoints (high / low = close +- 0.5: the true range is
    1.0), mav="SMA" with length 1 (MAvg = hl2 = close), periods 1 (the ATR is the true range), multiplier 1. Closes
    100, 100.5, 101, 100.5, 100: on bar 2 the average 101 equals shortStopPrev (101), on bar 4 the average 100 equals
    longStopPrev (100). Strict: both bands reset (102, 99) and dir stays +1. flip_strict=False sells on bar 4;
    ratchet_strict=False keeps the long band at 100 = MAvg (I1 broken on bar 4); the mirror flips up on the tie."""
    b = mid_bars([100.0, 100.5, 101.0, 100.5, 100.0])
    kw = dict(mav="SMA", length=1, periods=1, multiplier=1.0)
    out = PM.pmax(*b, **kw)
    assert out["atr"].tolist() == [1.0] * 5 and out["mavg"].tolist() == b[3].tolist()
    assert out["long_stop"].tolist() == [99.0, 99.5, 100.0, 100.0, 99.0]
    assert out["long_stop_prev"].tolist() == [99.0, 99.0, 99.5, 100.0, 100.0]
    assert out["short_stop"].tolist() == [101.0, 101.0, 102.0, 101.5, 101.0]
    assert out["short_stop_prev"].tolist() == [101.0, 101.0, 101.0, 102.0, 101.5]
    assert out["dir"].tolist() == [1] * 5 and not out["cross"].any() and not PM.i1_violations(out).any()
    sell = PM.pmax(*b, flip_strict=False, **kw)
    assert sell["dir"].tolist() == [1, 1, 1, 1, -1] and sell["sell"].tolist() == [False] * 4 + [True]
    assert sell["pmax"][4] == 101.0
    keep = PM.pmax(*b, ratchet_strict=False, **kw)
    assert keep["long_stop"].tolist() == [99.0, 99.5, 100.0, 100.0, 100.0] and keep["short_stop"][2] == 101.0
    assert keep["pmax"][4] == keep["mavg"][4] == 100.0 and not keep["cross"].any()
    assert PM.i1_violations(keep).tolist() == [False] * 4 + [True]
    up = PM.pmax(*mirror(b, 200.0), dir0=-1, flip_strict=False, **kw)
    assert up["dir"].tolist() == [-1, -1, -1, -1, 1] and up["buy"].tolist() == [False] * 4 + [True]
    for extra in ({}, {"flip_strict": False}, {"ratchet_strict": False}):
        assert outputs_equal(PineScript(**kw, **extra).run(*b), PM.pmax(*b, **kw, **extra)), extra


def test_the_cross_rule_and_its_ties():
    """crossover(a, b): a > b now and a <= b on the previous bar (a tie on the previous bar counts); crossunder the
    mirror; never on bar 0 nor where one of the four values is na (Pine). The "ieee" misreading tests "not above" /
    "not below" on the previous bar, which is true where that value is na (bar 0 included)."""
    a, b = np.array([1.0, 2.0, 2.0, 3.0, 2.0, 1.0]), np.full(6, 2.0)
    over, under = PM._crosses(a, b, False)
    assert over.tolist() == [False, False, False, True, False, False]
    assert under.tolist() == [False, False, False, False, False, True]
    o_ieee, u_ieee = PM._crosses(a, b, True)                     # no na: the same from bar 1; on bar 0 the bar
    assert o_ieee[1:].tolist() == over[1:].tolist() and u_ieee[1:].tolist() == under[1:].tolist()   # before is na
    assert not o_ieee[0] and u_ieee[0]                           # 1 < 2 and "not below" the na before: a cross
    a2, b2 = np.array([NAN, 3.0, 1.0, NAN, 3.0]), np.full(5, 2.0)
    o2, u2 = PM._crosses(a2, b2, False)
    assert o2.tolist() == [False] * 5 and u2.tolist() == [False, False, True, False, False]
    o3, u3 = PM._crosses(a2, b2, True)
    assert o3.tolist() == [False, True, False, False, True] and u3.tolist() == [False, False, True, False, False]
    assert PM._crosses(np.array([3.0, 3.0]), np.array([2.0, 2.0]), True)[0].tolist() == [True, False]
    assert PM._crosses(np.array([3.0, 3.0]), np.array([2.0, 2.0]), False)[0].tolist() == [False, False]
    assert [len(x) for x in PM._crosses(np.zeros(0), np.zeros(0), False)] == [0, 0]
    for x, y in ((a, b), (a2, b2)):                               # study 1's verified helpers agree (no inner na)
        if not np.isnan(x).any():
            assert np.array_equal(PM._crosses(x, y, False)[0], I.crossover(x, y))
            assert np.array_equal(PM._crosses(x, y, False)[1], I.crossunder(x, y))


def test_price_cross_ties_on_a_coarse_grid():
    """Exact ties of hl2 and PMax (every value exact: a 0.5 grid, SMA(2), ATR(1) = the true range, multiplier 1): no
    cross on the tie bar itself (neither above nor below), and on the next bar a cross fires exactly when hl2 leaves
    the line, because the tie counts as "at or below" (and "at or above") for the previous bar."""
    b = random_bars(6000, 98, grid=0.5)
    out = PM.pmax(*b, **EXACT)
    s, pm = (b[1] + b[2]) / 2, out["pmax"]
    tie = np.flatnonzero(s == pm)
    tie = tie[tie < len(s) - 1]
    assert len(tie) > 50
    assert not (out["buy_price"][tie] | out["sell_price"][tie]).any()
    nxt = tie + 1
    assert np.array_equal(out["buy_price"][nxt], s[nxt] > pm[nxt])
    assert np.array_equal(out["sell_price"][nxt], s[nxt] < pm[nxt])
    assert out["buy_price"][nxt].any() and out["sell_price"][nxt].any()


def test_signed_zeros_in_the_ratchet():
    """Added at the reconciliation with port B. Two equal operands can still differ in their bits: +0.0 and -0.0.
    L77's ``max`` and L80's ``min`` are order-free: of two zeros ``max`` gives +0.0 and ``min`` -0.0 either way (IEEE
    754-2019 ``maximum`` / ``minimum``; JavaScript's and Java's ``Math.max`` / ``Math.min``). This port used to return
    the second operand on a tie (longStopPrev / shortStopPrev), port B the first. Prices of exactly zero only.

    The long band: bars at -0.0, then two bars at 4 (open = high = low = close), periods 1, length 1, multiplier 1.
    On the flat bars MAvg = -0.0 and ATR = 0, so the raw long band is -0.0 - 0.0 = -0.0. On bar 4 MAvg = 4, ATR = the
    true range = 4, the raw band 4 - 1 * 4 = +0.0 and longStopPrev = -0.0 < MAvg: max(+0.0, -0.0) = +0.0 (the port
    gave -0.0). The short band: source ``open``, ``normalize`` on, opens -0.0 over highs / lows / closes of -1 (ATR 0),
    so the offset is (1 * 0.0) / -1 = -0.0 and the raw short band -0.0 + -0.0 = -0.0; bar 3 has open -2, high 1, low
    -1, close 1: ATR 2, offset 2 / 1 = 2, the raw short band -2 + 2 = +0.0 and shortStopPrev = -0.0 > MAvg:
    min(+0.0, -0.0) = -0.0 (as the port gave). Both bars' values are checked by their sign bits."""
    z = -0.0
    assert [math.copysign(1.0, x) for x in (vmax(0.0, z), vmax(z, 0.0), vmin(0.0, z), vmin(z, 0.0))] == [1, 1, -1, -1]
    p = np.array([z, z, z, z, 4.0, 4.0])
    out = PM.pmax(p, p, p, p, periods=1, length=1, multiplier=1.0)
    assert out["long_stop"].tolist() == [0.0, 0.0, 0.0, 0.0, 0.0, 4.0]
    assert np.signbit(out["long_stop"]).tolist() == [True, True, True, True, False, False]
    assert np.signbit(out["long_stop_prev"]).tolist() == [True, True, True, True, True, False]
    assert out["dir"].tolist() == [1] * 6 and not out["flip"].any()
    assert outputs_equal(out, PineScript(periods=1, length=1, multiplier=1.0).run(p, p, p, p))
    assert np.array_equal(np.signbit(out["pmax"]), np.signbit(PineScript(periods=1, length=1, multiplier=1.0).run(
        p, p, p, p)["pmax"]))
    o = np.array([z, z, z, -2.0, -2.0])
    h, lo, c = np.array([-1.0, -1, -1, 1, 1]), np.full(5, -1.0), np.array([-1.0, -1, -1, 1, 1])
    kw = dict(src="open", periods=1, length=1, multiplier=1.0, normalize=True)
    out = PM.pmax(o, h, lo, c, **kw)
    assert out["short_stop"].tolist() == [0.0] * 5 and np.signbit(out["short_stop"]).all()
    assert out["dir"].tolist() == [1, 1, 1, -1, -1] and out["flip"].tolist() == [0, 0, 0, -1, 0]
    ref = PineScript(**kw).run(o, h, lo, c)
    for k in PM.FLOAT_KEYS:
        assert np.array_equal(np.signbit(out[k]), np.signbit(ref[k])) and same(out[k], ref[k]), k


def test_overflowing_prices_are_refused():
    """Added at the reconciliation with port B: finite prices whose source, true range or ZLEMA input overflows a
    double (magnitudes beyond about 9e307) are refused, by both ports. Before, this port refused only the source; with
    an infinite true range at periods 1 (0 * inf) or an infinite ZLEMA input (inf - inf) study 1's helpers carried the
    NaN for ever, while port B re-seeded the average as the reference code's na branch does. Pine's handling of an
    infinity is not ported. Prices up to 1e307 in magnitude run, and overflows elsewhere (M * atr) are computed."""
    big = 1.5e308
    one = np.ones(6)
    with pytest.raises(ValueError, match="src"):
        PM.pmax(one, big * one, big * one, big * one)                            # hl2: (h + l) overflows
    PM.pmax(one, big * one, big * one, big * one, src="close")                    # the close itself is finite
    c = np.array([1.0, -big, big, -big, 1.0, 2.0])
    with pytest.raises(ValueError, match="true range"):
        PM.pmax(c, c, c, c, src="close", periods=1)                              # |close - close[1]| overflows
    with pytest.raises(ValueError, match="ZLEMA"):
        PM.get_ma(np.array([1.0, -1.7e308, 1.7e308, 1.0]), "ZLEMA", 3)            # 2 src(t) - src(t-1) overflows
    s = np.array([1.0, -0.7e308, 0.7e308, 1.0, 2.0, 3.0])                         # hl2 = close, no overflow
    with pytest.raises(ValueError, match="ZLEMA"):
        PM.pmax(s, s, s, s, mav="ZLEMA", length=3, src="close", periods=2)
    o = c = np.full(30, 1e307)
    with np.errstate(over="ignore"):
        out = PM.pmax(o, 1.5 * o, 0.5 * o, c, multiplier=1e10)                     # ATR 1e307: M * atr = inf
    assert np.isneginf(out["long_stop"][9:]).all() and np.isposinf(out["short_stop"][9:]).all()
    assert not out["flip"].any() and outputs_equal(out, PineScript(multiplier=1e10).run(o, 1.5 * o, 0.5 * o, c))


def test_var_by_hand():
    """VAR (L21-L28) on 10, 11, 12, 11, 12, 13, 12, 13, 14, 15: 0.0 on bars 0-7 (the 9-bar sums are na, the CMO nz'd to
    0); bar 8: ups 6 and downs 2 over bars 0-8 (bar 0's change is 0), CMO 0.5, k = (2/11) * 0.5 = 1/11, VAR = 14/11;
    bar 9: ups 7 and downs 2 over bars 1-9, CMO 5/9, k = 10/99, VAR = k * 15 + (1 - k) * 14/11. The sums run over a
    fixed 9 bars whatever the length; a constant source has CMO 0 / 0 -> 0, so VAR stays 0.0."""
    x = np.array([10.0, 11, 12, 11, 12, 13, 12, 13, 14, 15])
    v = PM.get_ma(x, "VAR", 10)
    assert np.all(v[:8] == 0.0)
    k8 = (2 / 11) * 0.5
    assert v[8] == k8 * 14.0 + (1 - k8) * 0.0 and abs(v[8] - 14 / 11) < 1e-14
    k9 = (2 / 11) * abs((7.0 - 2.0) / (7.0 + 2.0))
    assert v[9] == k9 * 15.0 + (1 - k9) * v[8]
    assert abs(v[9] - float(Fraction(10, 99) * 15 + Fraction(89, 99) * Fraction(14, 11))) < 1e-13
    v3 = PM.get_ma(x, "VAR", 3)
    k3 = (2 / 4) * 0.5
    assert np.all(v3[:8] == 0.0) and v3[8] == k3 * 14.0 + (1 - k3) * 0.0
    assert np.all(PM.get_ma(np.full(50, 7.0), "VAR", 10) == 0.0)


def test_wwma_by_hand():
    """WWMA (L29-L31) on 10, 20, 30, 40: 0.1 * x + 0.9 * previous, from 0: 1.0, 2.9, 5.61, 9.049."""
    x = np.array([10.0, 20.0, 30.0, 40.0])
    w = PM.get_ma(x, "WWMA", 10)
    want, prev = [], 0.0
    for v in x:
        prev = 0.1 * v + (1 - 0.1) * prev
        want.append(prev)
    assert w.tolist() == want and np.allclose(w, [1.0, 2.9, 5.61, 9.049], rtol=0, atol=1e-12)
    assert np.allclose(PM.get_ma(x, "WWMA", 4), [2.5, 6.875, 12.65625, 19.4921875], rtol=0, atol=1e-12)


def test_linreg_and_tsf_by_hand():
    """linreg on 1, 2, 4 over 3 values: slope 1.5, intercept 5/6, so linreg(.., 0) = 5/6 + 3 at x = 2, linreg(.., 1) =
    5/6 + 1.5, and TSF = lrc + (lrc - lrc1) = 5/6 + 4.5 (the line one bar ahead). On a ramp the line is the ramp; on
    random values it equals numpy's least squares and, to the bit, the transcription's order of the sums; an na in
    the window gives na."""
    x = np.array([1.0, 2.0, 4.0])
    assert abs(PM.linreg(x, 3, 0)[2] - (5 / 6 + 3.0)) < 1e-14 and abs(PM.linreg(x, 3, 1)[2] - (5 / 6 + 1.5)) < 1e-14
    tsf = PM.get_ma(x, "TSF", 3)
    assert np.isnan(tsf[:2]).all() and abs(tsf[2] - (5 / 6 + 4.5)) < 1e-14
    r = random_bars(300, 99)[3]
    for n in (2, 3, 10, 25):
        for off in (0, 1, 3):
            assert same(PM.linreg(r, n, off), [linreg_at(list(r), t, n, off) for t in range(len(r))]), (n, off)
    ramp = 5.0 + 2.0 * np.arange(100.0)
    assert np.allclose(PM.linreg(ramp, 10, 0)[9:], ramp[9:], rtol=0, atol=1e-11)
    assert np.allclose(PM.linreg(ramp, 10, 1)[9:], ramp[8:-1], rtol=0, atol=1e-11)
    assert np.allclose(PM.get_ma(ramp, "TSF", 10)[9:], ramp[9:] + 2.0, rtol=0, atol=1e-11)
    lr = PM.linreg(r, 10, 0)
    for t in (9, 50, 299):
        slope, icpt = np.polyfit(np.arange(10.0), r[t - 9:t + 1], 1)
        assert abs(lr[t] - (icpt + slope * 9.0)) < 1e-9 * abs(lr[t])
    rr = r.copy()
    rr[100] = NAN
    lrn = PM.linreg(rr, 10, 0)
    assert np.isnan(lrn[100:110]).all() and not np.isnan(lrn[99]) and not np.isnan(lrn[110])
    assert len(PM.linreg(r[:5], 10)) == 5 and np.isnan(PM.linreg(r[:5], 10)).all()


def test_zlema_lag_and_tma_lengths_for_every_length():
    """ZLEMA's lag (L32) is floor(L / 2) under both division readings (Pine's round, ties up: L = 1 gives 0.5 ->
    1, not equal, so (1 - 1) / 2 = 0); TMA's lengths (L54) are ceil(L / 2) and floor(L / 2) + 1, under integer
    division L // 2 and L // 2 + 1 (0 for L = 1: refused). The ZLEMA is the EMA of src(t) + (src(t) - src(t - lag))
    from bar lag."""
    for length in range(1, 41):
        assert PM._zx_lag(length, False) == length // 2 == PM._zx_lag(length, True), length
        assert PM._tma_lengths(length, False) == (math.ceil(length / 2), length // 2 + 1), length
        if length >= 2:
            assert PM._tma_lengths(length, True) == (length // 2, length // 2 + 1), length
    with pytest.raises(ValueError):
        PM._tma_lengths(1, True)
    s = random_bars(300, 100)[3]
    for length in (1, 2, 3, 10, 11):
        lag = length // 2
        data = np.full(len(s), NAN)
        data[lag:] = s[lag:] + (s[lag:] - s[:len(s) - lag])
        z = PM.get_ma(s, "ZLEMA", length)
        assert same(z, I.ema(data, length)) and first(z) == lag, length


def expected_ma_first(mav, length, ema_seed="first"):
    if mav == "EMA":
        return 0 if ema_seed == "first" else length - 1
    if mav in ("VAR", "WWMA"):
        return 0
    if mav == "ZLEMA":
        return length // 2 + (0 if ema_seed == "first" else length - 1)
    return length - 1                                       # SMA, WMA, TMA, TSF


@pytest.mark.parametrize("mav", PM.MA_TYPES)
@pytest.mark.parametrize("length", [1, 2, 10, 11, 30])
@pytest.mark.parametrize("ema_seed", ["first", "sma"])
def test_warm_up_first_values_of_the_average_and_the_bands(mav, length, ema_seed):
    """The average's first value per type, the bands and PMax from F = the later of it and the ATR's (bar 9); dir +1
    up to F; no flip and no event before F + 1; no NaN after a first value."""
    if mav == "TSF" and length == 1:
        pytest.skip("TSF needs a length of 2 (tested in test_input_validation)")
    b = random_bars(150, 70)
    out = PM.pmax(*b, mav=mav, length=length, ema_seed=ema_seed)
    f_ma = expected_ma_first(mav, length, ema_seed)
    f = max(f_ma, 9)
    assert first(out["mavg"]) == f_ma and not np.isnan(out["mavg"][f_ma:]).any()
    for k in ("long_stop", "short_stop", "long_stop_prev", "short_stop_prev", "pmax"):
        assert first(out[k]) == f and not np.isnan(out[k][f:]).any(), k
    assert np.all(out["dir"][:f + 1] == 1) and np.all(out["flip"][:f + 1] == 0)
    for k in EVENT_KEYS:
        assert not out[k][:f + 1].any(), k


@pytest.mark.parametrize("periods", [1, 2, 3, 10, 50])
@pytest.mark.parametrize("change_atr", [True, False])
@pytest.mark.parametrize("tr0", ["literal", "other"])
def test_warm_up_first_values_of_the_atrs(periods, change_atr, tr0):
    """atr2 from bar P (P - 1 when its bar-0 true range is high - low), the RMA from P - 1 (P when fed v4's tr), the
    ATR in use per ``change_atr``; the bands from it (the EMA exists from bar 0)."""
    atr_tr0, sma_tr0 = ("hl", "na") if tr0 == "literal" else ("na", "hl")
    b = random_bars(200, 71)
    out = PM.pmax(*b, periods=periods, change_atr=change_atr, atr_tr0=atr_tr0, sma_tr0=sma_tr0)
    assert first(out["atr2"]) == (periods if sma_tr0 == "na" else periods - 1)
    if change_atr:
        f = periods - 1 if atr_tr0 == "hl" else periods
    else:
        f = first(out["atr2"])
    assert first(out["atr"]) == f and not np.isnan(out["atr"][f:]).any()
    assert first(out["pmax"]) == f and np.all(out["dir"][:f + 1] == 1)
    for k in EVENT_KEYS:
        assert not out[k][:f + 1].any(), k


def test_na_handling_in_the_bands():
    """Pine's na rules in steps 5-8, fed directly: an average with 5 leading na and an ATR with 3 give bands from bar 5
    (dir +1 and no event before); an na average in the middle (bar 12) makes that bar's raw bands na, the ratchet
    test false (the bands na), the direction unchanged and PMax na; on bar 13 the previous final band is na, so the
    nz fallback restarts both bands from their raw values; no cross on bars 12 and 13 (one of the four values is
    na)."""
    rng = np.random.default_rng(80)
    m = 100.0 + np.cumsum(rng.standard_normal(30))
    a = np.abs(rng.standard_normal(30)) + 0.5
    m[:5] = NAN
    a[:3] = NAN
    m[12] = NAN
    out = PM.bands(m, a, 3.0)
    raw_l, raw_s = m - 3.0 * a, m + 3.0 * a
    assert first(out["pmax"]) == 5 and not np.isnan(out["pmax"][5:12]).any() and np.isnan(out["pmax"][12])
    assert np.all(out["dir"][:6] == 1) and not out["cross"][:6].any()
    assert np.isnan(out["long_stop"][12]) and np.isnan(out["short_stop"][12]) and out["dir"][12] == out["dir"][11]
    assert out["long_stop_prev"][12] == out["long_stop"][11] and out["short_stop_prev"][12] == out["short_stop"][11]
    assert out["long_stop_prev"][13] == raw_l[13] == out["long_stop"][13]
    assert out["short_stop_prev"][13] == raw_s[13] == out["short_stop"][13]
    assert not (out["cross"][12] or out["cross"][13]) and out["flip"][12] == 0
    assert not np.isnan(out["pmax"][13:]).any()


def test_event_structure():
    """Always in the market: dir is +1 or -1 on every bar, PMax is the band of its side, dir changes exactly at the
    flips, the flips alternate and so do the labels; buy and sell never share a bar; cross = buy or sell and
    cross_price = buy_price or sell_price; hl2 crosses PMax at least as often as its EMA does."""
    for b in (random_bars(5000, 90), regime_bars(5000, 91), random_bars(5000, 92, grid=0.5)):
        out = PM.pmax(*b)
        assert set(np.unique(out["dir"]).tolist()) <= {-1, 1}
        assert same(out["pmax"], np.where(out["dir"] == 1, out["long_stop"], out["short_stop"]))
        d = out["dir"].astype(int)
        assert np.array_equal(np.flatnonzero(np.diff(d)) + 1, np.flatnonzero(out["flip"]))
        f = out["flip"][out["flip"] != 0]
        assert len(f) > 20 and np.all(f[1:] != f[:-1])
        lab = np.where(out["buy"], 1, np.where(out["sell"], -1, 0))
        lab = lab[lab != 0]
        assert np.all(lab[1:] != lab[:-1])
        assert not (out["buy"] & out["sell"]).any() and not (out["buy_price"] & out["sell_price"]).any()
        assert np.array_equal(out["cross"], out["buy"] | out["sell"])
        assert np.array_equal(out["cross_price"], out["buy_price"] | out["sell_price"])
        assert out["cross_price"].sum() >= out["cross"].sum()


def test_i1_violations_on_flat_bars_and_with_a_zero_multiplier():
    """Flat bars (every price 100): the ATR is 0 from bar 9, the bands sit on the average, nothing flips or crosses,
    and I1 does not apply (no violation). A zero multiplier on a random walk: flips without labels, reported."""
    x = np.full(60, 100.0)
    out = PM.pmax(x, x, x, x)
    assert np.all(out["atr"][9:] == 0.0) and same(out["pmax"][9:], out["mavg"][9:])
    assert not PM.i1_violations(out).any() and not out["cross"].any() and np.all(out["flip"] == 0)
    z = PM.pmax(*random_bars(2000, 81), multiplier=0.0)
    bad = PM.i1_violations(z)
    assert bad[np.flatnonzero(z["flip"])].all() and bad[9:].all()


def test_output_keys_dtypes_copies_and_lengths():
    b = random_bars(300, 93)
    copies = [x.copy() for x in b]
    out = PM.pmax(*b)
    assert tuple(out) == PM.KEYS and len(PM.KEYS) == 16 and set(PM.FLOAT_KEYS) < set(PM.KEYS)
    assert set(PM.BAND_KEYS) < set(PM.KEYS)
    for k, v in out.items():
        assert isinstance(v, np.ndarray) and v.shape == (300,), k
        want = np.float64 if k in PM.FLOAT_KEYS else (np.int8 if k in ("dir", "flip") else np.bool_)
        assert v.dtype == want, k
    assert all(np.array_equal(x, y) for x, y in zip(b, copies))                # inputs left alone
    assert outputs_equal(PM.pmax(*[list(x) for x in b]), out)                  # lists are fine
    assert outputs_equal(PM.pmax(b[0] * 0 + 7.0, *b[1:]), out)                 # hl2 does not read the open
    assert not outputs_equal(PM.pmax(b[0] * 0 + 7.0, *b[1:], src="ohlc4"), PM.pmax(*b, src="ohlc4"))
    assert outputs_equal(PM.pmax(*b, v=np.arange(300.0)), out) and outputs_equal(PM.pmax(*b, v=[0] * 300), out)
    bb = PM.bands(out["mavg"], out["atr"])
    assert tuple(bb) == PM.BAND_KEYS and outputs_equal(bb, out, keys=PM.BAND_KEYS)
    for n in (0, 1, 2, 9, 10, 11):
        tiny = PM.pmax(*[x[:n] for x in b])
        assert tuple(tiny) == PM.KEYS and all(len(v) == n for v in tiny.values())
        assert outputs_equal(tiny, out, n)
    for mav in PM.MA_TYPES:
        assert all(len(v) == 0 for v in PM.pmax(*[x[:0] for x in b], mav=mav).values())


def test_input_validation():
    b = random_bars(100, 94)
    with pytest.raises(ValueError):
        PM.pmax(b[0], b[1], b[2], b[3][:-1])
    with pytest.raises(ValueError):
        PM.pmax(*[np.vstack([x, x]) for x in b])
    for k in range(4):
        for bad in (np.nan, np.inf):
            bb = [x.copy() for x in b]
            bb[k][50] = bad
            with pytest.raises(ValueError):
                PM.pmax(*bb)
    with pytest.raises(ValueError):
        PM.pmax(*b, v=np.ones(99))
    for kw in ({"src": "hlcc4"}, {"src": "HL2"}, {"src": 2}, {"mav": "ema"}, {"mav": "HMA"}, {"periods": 0},
               {"periods": 2.5}, {"periods": True}, {"periods": "10"}, {"periods": np.nan}, {"length": 0},
               {"length": -1}, {"length": 1.5}, {"multiplier": np.inf}, {"multiplier": np.nan},
               {"multiplier": True}, {"multiplier": "3"}, {"change_atr": 1}, {"normalize": "no"},
               {"prev_band": "previous"}, {"ratchet_test": "close"}, {"ratchet_strict": 0}, {"flip_band": "prev"},
               {"flip_strict": None}, {"dir0": True}, {"dir0": 2}, {"dir0": "1"}, {"dir0": 1.0},
               {"cross_na": "nz"}, {"ema_seed": "SMA"}, {"atr_tr0": "zero"}, {"sma_tr0": None},
               {"int_division": "yes"}, {"var_wwma_start": "src"}, {"mav": "TSF", "length": 1},
               {"mav": "TMA", "length": 1, "int_division": True}):
        with pytest.raises(ValueError):
            PM.pmax(*b, **kw)
    assert outputs_equal(PM.pmax(*b, periods=10.0, length=np.int64(10), multiplier=3, dir0=np.int8(1)), PM.pmax(*b))
    bb = [x.copy() for x in b]
    bb[3][40] = 0.0
    with pytest.raises(ValueError):
        PM.pmax(*bb, normalize=True)
    PM.pmax(*bb)                                                               # a zero close is fine otherwise
    with pytest.raises(ValueError):
        PM.linreg(b[3], 1)
    with pytest.raises(ValueError):
        PM.linreg(b[3], 5, -1)
    with pytest.raises(ValueError):
        PM.get_ma(np.array([1.0, NAN, 2.0]), "SMA", 2)
    with pytest.raises(ValueError):
        PM.bands(np.ones(5), np.ones(4))
    with pytest.raises(ValueError):
        PM.bands(np.ones(5), np.ones(5), normalize=True)
    with pytest.raises(ValueError):
        PM.bands(np.ones(5), np.ones(5), ratchet_test="close_prev")
    with pytest.raises(ValueError):
        PM.bands(np.ones(5), np.ones(5), close=np.ones(4))
    with pytest.raises(ValueError):
        PM.source(*b, src="median")
    with pytest.raises(TypeError):
        PM.pmax(*b, show_signals=True)


def test_defaults_and_readings_tables():
    """The signature's defaults are ``DEFAULTS`` (the script's inputs) and ``READINGS`` (the script as written), and
    nothing else; each reading's literal choice is the first of its ``CHOICES``; ``bands`` shares the band readings."""
    params = inspect.signature(PM.pmax).parameters
    assert list(params)[:5] == ["o", "h", "l", "c", "v"] and params["v"].default is None
    assert set(params) == {"o", "h", "l", "c", "v"} | set(PM.DEFAULTS) | set(PM.READINGS)
    for k, v in {**PM.DEFAULTS, **PM.READINGS}.items():
        assert params[k].default == v and type(params[k].default) is type(v), k
    for k in PM.READINGS:
        if k in PM.CHOICES:
            assert PM.CHOICES[k][0] == PM.READINGS[k], k
    assert PM.DEFAULTS["src"] in PM.CHOICES["src"] and PM.DEFAULTS["mav"] in PM.CHOICES["mav"]
    bp = inspect.signature(PM.bands).parameters
    for k in ("prev_band", "ratchet_test", "ratchet_strict", "flip_band", "flip_strict", "dir0", "cross_na"):
        assert bp[k].default == PM.READINGS[k], k
    assert PM.MA_TYPES == ("SMA", "EMA", "WMA", "TMA", "VAR", "WWMA", "ZLEMA", "TSF") and PM.VAR_SUM_LEN == 9


def test_every_reading_changes_something_somewhere():
    """Each non-default choice of each reading moves some output (on a random walk, or on the exact dyadic pipeline
    where ties happen), so none is a silent no-op."""
    walk, grid = random_bars(3000, 95), random_bars(3000, 96, grid=0.5)
    cases = [(walk, {}, {"prev_band": "raw"}), (walk, {}, {"ratchet_test": "mavg_prev"}),
             (walk, {}, {"ratchet_test": "close_prev"}), (walk, {}, {"flip_band": "current"}),
             (walk, {}, {"dir0": -1}), (walk, {}, {"dir0": 0}), (walk, {}, {"cross_na": "ieee"}),
             (walk, {}, {"ema_seed": "sma"}), (walk, {}, {"atr_tr0": "na"}), (walk, {}, {"sma_tr0": "hl"}),
             (walk, {"mav": "VAR"}, {"int_division": True}), (walk, {"mav": "WWMA"}, {"var_wwma_start": "price"}),
             (grid, EXACT, {"ratchet_strict": False}), (grid, EXACT, {"flip_strict": False})]
    for bars, base, kw in cases:
        assert not outputs_equal(PM.pmax(*bars, **base, **kw), PM.pmax(*bars, **base)), kw


# ───────────────────────────── 3. the port against the transcription ─────────────────────────────

SERIES = {
    "walk": lambda: random_bars(2500, 1),
    "walk_half": lambda: random_bars(2500, 2, grid=0.5),
    "walk_coarse": lambda: random_bars(2500, 3, grid=1.0, vol=0.7),
    "regimes": lambda: regime_bars(2500, 4),
    "small_price": lambda: random_bars(2500, 5, start=1.2, vol=0.002),
}


@pytest.mark.parametrize("name", sorted(SERIES))
def test_port_equals_the_transcription_with_the_defaults(name):
    b = SERIES[name]()
    port = PM.pmax(*b)
    assert outputs_equal(port, PineScript().run(*b)) and (port["flip"] != 0).sum() > 5


@pytest.mark.parametrize("mav", PM.MA_TYPES)
@pytest.mark.parametrize("length", [1, 2, 3, 10, 11, 30])
def test_port_equals_the_transcription_for_every_average_type(mav, length):
    if mav == "TSF" and length == 1:
        pytest.skip("TSF needs a length of 2")
    b = random_bars(1500, 30 + length)
    assert outputs_equal(PM.pmax(*b, mav=mav, length=length), PineScript(mav=mav, length=length).run(*b))


@pytest.mark.parametrize("periods", [1, 2, 10, 50])
@pytest.mark.parametrize("multiplier", [0.5, 3.0, 10.0])
@pytest.mark.parametrize("change_atr", [True, False])
@pytest.mark.parametrize("normalize", [False, True])
def test_port_equals_the_transcription_over_the_input_grid(periods, multiplier, change_atr, normalize):
    kw = dict(periods=periods, multiplier=multiplier, change_atr=change_atr, normalize=normalize)
    b = random_bars(1500, 20 + periods)
    assert outputs_equal(PM.pmax(*b, **kw), PineScript(**kw).run(*b))


READING_CASES = [
    dict(prev_band="raw"), dict(ratchet_test="mavg_prev"), dict(ratchet_test="close_prev"),
    dict(ratchet_strict=False), dict(flip_band="current"), dict(flip_strict=False), dict(dir0=-1), dict(dir0=0),
    dict(cross_na="ieee"), dict(ema_seed="sma"), dict(atr_tr0="na"), dict(sma_tr0="hl"),
    dict(sma_tr0="hl", change_atr=False), dict(int_division=True, mav="VAR"), dict(int_division=True, mav="WWMA"),
    dict(int_division=True, mav="TMA", length=11), dict(var_wwma_start="price", mav="VAR"),
    dict(var_wwma_start="price", mav="WWMA"), dict(ema_seed="sma", mav="ZLEMA", length=7),
    dict(ratchet_strict=False, flip_strict=False, cross_na="ieee", dir0=-1),
    dict(prev_band="raw", ratchet_test="mavg_prev", flip_band="current", atr_tr0="na", ema_seed="sma"),
    dict(mav="TMA", length=7, int_division=True, normalize=True, ratchet_test="close_prev", sma_tr0="hl",
         change_atr=False),
    dict(mav="VAR", length=5, var_wwma_start="price", flip_strict=False, multiplier=1.5, periods=7),
]


@pytest.mark.parametrize("kw", READING_CASES, ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
@pytest.mark.parametrize("grid", [None, 0.5])
def test_port_equals_the_transcription_under_every_reading(kw, grid):
    b = random_bars(1500, 40, grid=grid)
    assert outputs_equal(PM.pmax(*b, **kw), PineScript(**kw).run(*b))


@pytest.mark.parametrize("kw", [{}, {"ratchet_strict": False}, {"flip_strict": False},
                                {"ratchet_strict": False, "flip_strict": False}, {"cross_na": "ieee"},
                                {"mav": "WMA"}, {"mav": "TMA", "length": 4}])
def test_port_equals_the_transcription_on_exact_dyadic_bars(kw):
    """Every value exact (a 0.5 grid, periods 1, multiplier 1; the SMA / WMA / TMA of short lengths): exact ties of the
    ratchet, of the flip and of the crosses happen, and the port still equals the transcription."""
    b = random_bars(3000, 97, grid=0.5)
    args = {**EXACT, **kw}
    port = PM.pmax(*b, **args)
    assert outputs_equal(port, PineScript(**args).run(*b))
    if args["mav"] == "SMA":
        s = (b[1] + b[2]) / 2
        assert (s == port["pmax"]).sum() > 10 and (port["mavg"] == port["long_stop_prev"]).sum() > 10


@pytest.mark.parametrize("src", PM.SOURCES)
def test_port_equals_the_transcription_for_every_source(src):
    b = random_bars(1500, 60)
    assert outputs_equal(PM.pmax(*b, src=src), PineScript(src=src).run(*b))
    assert same(PM.source(*b, src=src), {"open": b[0], "high": b[1], "low": b[2], "close": b[3],
                                         "hl2": (b[1] + b[2]) / 2, "hlc3": (b[1] + b[2] + b[3]) / 3,
                                         "ohlc4": (b[0] + b[1] + b[2] + b[3]) / 4}[src])


@pytest.mark.parametrize("multiplier", [0.0, -2.0, 0.1])
def test_port_equals_the_transcription_with_zero_and_negative_multipliers(multiplier):
    b = random_bars(1500, 61)
    assert outputs_equal(PM.pmax(*b, multiplier=multiplier), PineScript(multiplier=multiplier).run(*b))


# ───────────────────────────── 4. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("kw", [{}, {"mav": "VAR"}, {"mav": "TSF"}, {"mav": "ZLEMA", "ema_seed": "sma"},
                                {"change_atr": False, "normalize": True}])
def test_outputs_to_t_do_not_change_when_the_bars_after_t_are_removed(kw):
    b = random_bars(2000, 50)
    full = PM.pmax(*b, **kw)
    flips = np.flatnonzero(full["flip"])
    cuts = [0, 1, 8, 9, 10, 11, 100, 777, 1999, int(flips[3]), int(flips[3]) + 1, int(flips[-1])]
    for t in cuts:
        assert outputs_equal(PM.pmax(*[x[:t + 1] for x in b], **kw), full, t + 1), t


def test_every_short_series_is_a_prefix():
    b = random_bars(40, 51)
    for kw in ({}, {"mav": "TMA"}, {"periods": 1, "mav": "SMA", "length": 1}):
        full = PM.pmax(*b, **kw)
        for n in range(0, 31):
            assert outputs_equal(PM.pmax(*[x[:n] for x in b], **kw), full, n), (kw, n)


# ───────────────────────────── 5. third opinions ─────────────────────────────

def test_the_atr_and_the_ema_equal_study_1s_helpers_and_external_wilder_atr():
    """The ATR and the default average are study 1's verified ``tradeiq_ind.atr`` / ``ema`` of hl2, bit for bit;
    ``external.wilder_atr`` (another update order) agrees to 1e-12 relative from the same first bar."""
    b = random_bars(5000, 62)
    out = PM.pmax(*b)
    assert same(out["atr"], I.atr(b[1], b[2], b[3], 10)) and same(out["mavg"], I.ema((b[1] + b[2]) / 2, 10))
    wa = X.wilder_atr(b[1], b[2], b[3], 10)
    assert first(wa) == 9 and np.nanmax(np.abs(wa[9:] - out["atr"][9:]) / out["atr"][9:]) < 1e-12
