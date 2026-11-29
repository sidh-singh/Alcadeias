"""
Port A of the RMI Trend Sniper (``backtesting/research/tradeiq3_ind_rmi.py``): its own tests, on synthetic bars only.

1. One test per trap of the specification (``backtest_results/tradeiq_supertrend/survey/spec_rmi.md`` section 9,
   traps 1-16), named after it, on hand-made bars whose values are worked out in the docstrings. Where an exact tie is
   needed the bars are dyadic (``length`` 2, so Wilder's alpha is 0.5; prices on a 0.5 grid with high / low = close
   +- 0.5, so hlc3 is the close exactly), and the averages and the money flows can be written down. Each test also
   runs the wrong reading on the same bars and checks that it answers differently: through the port's reading
   keyword, or, for the misreadings that are not readings of the script (a v6-style lazy ``and``, a start in a state,
   a zero hlc3 change counted as a rise, bar 0's money flow na, the sums added forward, ``>= 0`` for the EMA's
   direction), through ``PineScript``, a plain-Python bar-by-bar transcription of the script's computing lines with
   its own RMA, EMA, ATR, sums and IEEE division, written from the source and TradingView's reference code.
2. The specification's hand tests (section 10, 1-7) not covered there; the event logic on exact values
   (``RMI.events``); the warm-up (first values) for several lengths and every reading that moves it; outputs,
   dtypes, copies and input validation.
3. The port against the transcription, bit for bit with NaN on the same bars, on random walks with fine and coarse
   price grids (a 0.5 grid makes unchanged closes and hlc3), zero volumes, trending / flat / gapped stretches, other
   inputs and every reading alone and composed.
4. Truncation invariance: the outputs up to bar T do not change when the bars after T are removed.
5. Third opinions: study 1's verified helpers (``tradeiq_ind.rsi`` / ``ema`` / ``atr`` / ``math_sum``) bit for bit,
   ``external.wilder_rsi`` (another update order), and the MFI and the range-weighted average in exact rational
   arithmetic.
6. The RSI-only line of PREREG 6.3's RMI-R rows (``osc="rsi"``, PREREG 5.6's "RMI's RSI-only reading"; not a trap of
   the spec): hand cases (``length`` 2) where the RSI and the script's mean disagree, one per side and line; exact
   ties of the RSI at 66.0 and 30.0; the line is ``rsi`` and nothing outside the line, the events, the state and the
   plotted line changes, alone and composed with the other readings; no event reads the volume; the warm-up (the line
   starts with the RSI); short series, truncation, inputs left alone and fresh outputs; validation. The readings above
   (sections 2 and 3) carry the reading too: the warm-up table, the transcription and its composed cases, and the
   check that it changes something.

Line numbers L are those of the plain-text copy of the owner's script. No market data is loaded.
"""

from __future__ import annotations

import inspect
import math
from fractions import Fraction

import numpy as np
import pytest

from backtesting.research import external as X
from backtesting.research import tradeiq3_ind_rmi as RMI
from backtesting.research import tradeiq_ind as I

NAN = math.nan


def same(a, b) -> bool:
    """Equal values (bit for bit up to the sign of zero), NaN where the other is NaN, same shape."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def outputs_equal(x, y, upto=None, keys=None) -> bool:
    """Every key of the contract equal (floats bit for bit, NaN to NaN; bools exactly), on bars [0, upto)."""
    for k in keys or RMI.KEYS:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if upto is not None:
            a, b = a[:upto], b[:upto]
        if k in RMI.FLOAT_KEYS:
            if not same(a, b):
                return False
        elif not (a.dtype == b.dtype and np.array_equal(a, b)):
            return False
    return True


def diff_keys(x, y):
    return [k for k in RMI.KEYS if not outputs_equal(x, y, keys=(k,))]


def first_valid(a) -> int:
    ok = np.flatnonzero(~np.isnan(np.asarray(a, np.float64)))
    return int(ok[0]) if ok.size else len(a)


def signals(out):
    """(bar, "BUY" / "SELL") of every signal, in order."""
    return [(int(t), "BUY" if out["BUY"][t] else "SELL") for t in np.flatnonzero(out["BUY"] | out["SELL"])]


# ───────────────────────────── the transcription (the script, bar by bar) ─────────────────────────────

def _pmax(a, b):
    """``math.max``: na if either is na; of two zeros +0.0 (IEEE 754-2019 ``maximum``, numpy's ``maximum``)."""
    if a != a or b != b:
        return NAN
    if a == b:
        return a if math.copysign(1.0, a) > 0.0 else b
    return a if a > b else b


def _pmin(a, b):
    """``math.min``: na if either is na; of two zeros -0.0 (IEEE 754-2019 ``minimum``, numpy's ``minimum``)."""
    if a != a or b != b:
        return NAN
    if a == b:
        return a if math.copysign(1.0, a) < 0.0 else b
    return a if a < b else b


def _div(a, b, na_on_zero=False):
    """IEEE division in Python floats (Python raises on x / 0): x / +-0 is +-inf, 0 / 0 and na are na; with
    ``na_on_zero`` every division by zero is na."""
    if a != a or b != b:
        return NAN
    if b == 0.0:
        if na_on_zero or a == 0.0:
            return NAN
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
    return a / b


def _sma(xs, n):
    """``pine_sma`` at the last element: ``sum := sum + x[i] / n`` for i = 0 (this bar) .. n - 1; na with fewer than n
    values (and through the arithmetic when one is na)."""
    if len(xs) < n:
        return NAN
    s = 0.0
    for i in range(n):
        s = s + xs[-1 - i] / n
    return s


def _msum(xs, n, order="back"):
    """``math.sum`` at the last element: na with fewer than n values; added from this bar back (``"back"``, the
    contract) or from the oldest bar of the window (``"forward"``, a misreading)."""
    if len(xs) < n:
        return NAN
    s = 0.0
    for i in (range(n) if order == "back" else range(n - 1, -1, -1)):
        s = s + xs[-1 - i]
    return s


class Rma:
    """One ``ta.rma`` call site (``pine_rma``): ``sum := na(sum[1]) ? ta.sma(src, length) : alpha * src + (1 - alpha)
    * nz(sum[1])``; ``seed="first"`` replaces the ``ta.sma`` by the source itself."""

    def __init__(self, n, seed="sma"):
        self.n, self.seed, self.xs, self.prev = n, seed, [], NAN

    def __call__(self, x):
        self.xs.append(x)
        alpha = 1.0 / self.n
        if self.prev != self.prev:
            r = _sma(self.xs, self.n) if self.seed == "sma" else x
        else:
            r = alpha * x + (1 - alpha) * self.prev
        self.prev = r
        return r


class Ema:
    """One ``ta.ema`` call site: alpha = 2 / (length + 1); seeded with the first source value (``"first"``,
    ``pine_ema``) or the ``pine_sma`` of the first ``length`` values (``"sma"``). It updates only when called."""

    def __init__(self, n, seed="first"):
        self.n, self.seed, self.xs, self.prev = n, seed, [], NAN

    def __call__(self, x):
        self.xs.append(x)
        alpha = 2.0 / (self.n + 1)
        if self.prev != self.prev:
            r = x if self.seed == "first" else _sma(self.xs, self.n)
        else:
            r = alpha * x + (1 - alpha) * self.prev
        self.prev = r
        return r


class Change:
    """One ``ta.change`` call site: the value minus the value of the call's previous execution (na at the first)."""

    def __init__(self):
        self.prev = NAN

    def __call__(self, x):
        r = x - self.prev
        self.prev = x
        return r


class PineScript:
    """
    The script's computing lines (L8-L9, L19, L21-L25, L31-L46, L51-L62, L66, L70, L81-L82, L90-L93, L100-L101)
    transcribed bar by bar in plain Python floats, with one object per Pine call site; ``run`` returns the contract's
    arrays. Keywords: the script's inputs and the port's readings (same names, same defaults; ``osc`` puts the RSI in
    place of L25's mean), and misreadings that are not readings of the script, used to show that the trap tests are
    sharp:

    * ``lazy_and``: Pine v6's lazy ``and`` (trap 9): the EMA and change calls of L34 (L37) run only on the bars where
      the conditions before them hold (Python's own ``and`` is lazy); ``e`` / ``de`` stay the every-bar EMA;
    * ``state0``: ``"none"`` (L8-L9: both false), ``"positive"`` or ``"negative"`` before bar 0 (trap 13); the state
      before bar 0 is also the previous state (positive / negative one bar back) on bar 0;
    * ``zero_change``: ``"neither"`` (``pine_mfi``) or ``"positive"``: a zero hlc3 change counted as a rise (trap 5);
    * ``mfi_bar0``: ``"both"`` (``pine_mfi``: both terms count on bar 0) or ``"na"`` (trap 5);
    * ``sum_order``: ``"back"`` (the contract) or ``"forward"`` for every ``math.sum`` (traps 5, 10);
    * ``loss_form``: ``"neg_min"`` (L22: the negated min(dc, 0)) or ``"max_neg"`` (max(-dc, 0), trap 2);
    * ``avg_form``: ``"avg"`` (``(rsi + mf) / 2``) or ``"halves"`` (``rsi / 2 + mf / 2``);
    * ``band_form``: ``"div_mul"`` (L52: halved, then times 8) or ``"times4"`` (times 4);
    * ``de_strict``: ``True`` (``de > 0`` / ``de < 0``, L34 / L37) or ``False`` (``>= 0`` / ``<= 0``).
    """

    OPTS = dict(lazy_and=False, state0="none", zero_change="neither", mfi_bar0="both", sum_order="back",
                loss_form="neg_min", avg_form="avg", band_form="div_mul", de_strict=True)

    def __init__(self, **kw):
        self.p = dict(RMI.DEFAULTS)
        self.p.update(RMI.READINGS)
        self.o = dict(self.OPTS)
        for k, val in kw.items():
            if k in self.o:
                self.o[k] = val
            elif k in self.p:
                self.p[k] = val
            else:
                raise TypeError(k)

    def run(self, o, h, l, c, v):
        h, l, c, v = ([float(x) for x in np.asarray(a, np.float64)] for a in (h, l, c, v))
        P, S = self.p, self.o
        L, M = int(P["length"]), int(P["momentum"])
        pm, nm = float(P["pmom"]), float(P["nmom"])
        na0 = P["mfi_div0"] == "na"
        order = S["sum_order"]
        rising = (lambda d: d > 0) if S["de_strict"] else (lambda d: d >= 0)
        falling = (lambda d: d < 0) if S["de_strict"] else (lambda d: d <= 0)
        r_up, r_down, r_atr = Rma(L, P["rma_seed"]), Rma(L, P["rma_seed"]), Rma(RMI.ATR_LEN, "sma")
        e_all, d_all = Ema(5, P["ema_seed"]), Change()          # the every-bar EMA (reported as e / de)
        e_buy, d_buy = Ema(5, P["ema_seed"]), Change()          # the call site of L34
        e_sell, d_sell = Ema(5, P["ema_seed"]), Change()        # the call site of L37
        pos_terms, neg_terms, ranges, weights, cw, ms, cts = ([] for _ in range(7))
        positive = S["state0"] == "positive"                    # L8: the state positive (a var), false at the start
        negative = S["state0"] == "negative"                    # L9
        prev_rm = prev_tp = NAN
        cols = {k: [] for k in RMI.KEYS}
        for t in range(len(c)):
            prev_pos, prev_neg = positive, negative
            br = h[t] - l[t]                                    # L19
            # L21-L23
            dc = c[t] - c[t - M] if t >= M else NAN
            gain = _pmax(dc, 0.0)
            loss = -_pmin(dc, 0.0) if S["loss_form"] == "neg_min" else _pmax(-dc, 0.0)
            up, down = r_up(gain), r_down(loss)
            if P["rsi_formula"] == "script":
                rsi = 100.0 if down == 0 else (0.0 if up == 0 else 100 - _div(100, 1 + _div(up, down, na0), na0))
            else:                                               # pine_rsi: x / 0 follows the division reading
                rsi = 100 - _div(100, 1 + _div(up, down, na0), na0)
            # L24: the MFI of hlc3 over Length bars, as pine_mfi
            tp = (h[t] + l[t] + c[t]) / 3
            dtp = tp - prev_tp
            if t == 0 and S["mfi_bar0"] == "na":
                pt = nt = NAN
            else:
                if S["zero_change"] == "neither":
                    pt = v[t] * (0.0 if dtp <= 0.0 else tp)
                else:
                    pt = v[t] * (0.0 if dtp < 0.0 else tp)
                nt = v[t] * (0.0 if dtp >= 0.0 else tp)
            pos_terms.append(pt)
            neg_terms.append(nt)
            upper, lower = _msum(pos_terms, L, order), _msum(neg_terms, L, order)
            mf = 100.0 - _div(100.0, 1.0 + _div(upper, lower, na0), na0)
            # L25; osc="rsi" (PREREG 6.3's RMI-R): the RSI in place of the mean, which only L31-L36 read
            if P["osc"] == "rsi":
                rm = rsi
            else:
                rm = (rsi + mf) / 2 if S["avg_form"] == "avg" else rsi / 2 + mf / 2
            e = e_all(c[t])
            de = d_all(e)
            # L31-L34
            prev_ok = (prev_rm < pm) if P["buy_prev_strict"] else (prev_rm <= pm)
            cond = prev_ok and rm > pm and rm > nm
            if S["lazy_and"]:
                p_mom = cond and rising(d_buy(e_buy(c[t])))
            else:
                db = d_buy(e_buy(c[t]))
                p_mom = cond and rising(db)
            # L36-L37
            cond = rm < nm
            if P["sell_test"] == "cross":
                cond = prev_rm >= nm and cond
            if S["lazy_and"]:
                n_mom = cond and falling(d_sell(e_sell(c[t])))
            else:
                ds = d_sell(e_sell(c[t]))
                n_mom = cond and falling(ds)
            # L40-L46
            if p_mom:
                positive, negative = True, False
            if n_mom:
                positive, negative = False, True
            buy = positive and not prev_pos                     # L92, L100
            sell = negative and not prev_neg                    # L90, L101
            # L51-L55: the band
            if t == 0:
                tr = h[t] - l[t]
            else:
                tr = max(max(h[t] - l[t], abs(h[t] - c[t - 1])), abs(l[t] - c[t - 1]))
            atr = r_atr(tr)
            a_term = atr * 0.3
            c_term = c[t] * (0.3 / 100)
            cts.append(c_term)
            if P["band_delay"] == "close":                      # the [20] read on the close term: inside the min
                m = _pmin(a_term, cts[t - 20] if t >= 20 else NAN)
            else:
                m = _pmin(a_term, c_term)
            ms.append(m)
            if P["band_delay"] == "min":
                core = ms[t - 20] if t >= 20 else NAN
            else:
                core = m
            band = core / 2 * 8 if S["band_form"] == "div_mul" else 4 * core
            # L58-L62, L66: the range-weighted average of BarRange over 20 bars
            ranges.append(br)
            s_sum = _msum(ranges, 20, order)
            w = _div(br, s_sum, na0) if P["range_ma"] == "script" else br    # L59 ("simple": the range itself)
            weights.append(w)
            cw.append(c[t] * w)
            num, tw = _msum(cw, 20, order), _msum(weights, 20, order)
            rw = _div(num, tw, na0)
            # L70, L81-L82
            line = rw - band if positive else (rw + band if negative else NAN)
            for k, val in (("dc", dc), ("up", up), ("down", down), ("rsi", rsi), ("tp", tp), ("upper", upper),
                           ("lower", lower), ("mf", mf), ("rsi_mfi", rm), ("e", e), ("de", de), ("p_mom", p_mom),
                           ("n_mom", n_mom), ("positive", positive), ("negative", negative), ("BUY", buy),
                           ("SELL", sell), ("ATR30", atr), ("m", m), ("Band", band), ("S", s_sum), ("weight", w),
                           ("num", num), ("tw", tw), ("rwma", rw), ("RWMA", line), ("max", line + band),
                           ("min", line - band)):
                cols[k].append(val)
            prev_rm, prev_tp = rm, tp
        return {k: np.array(cols[k], dtype=bool if k in RMI.BOOL_KEYS else np.float64) for k in RMI.KEYS}


# ───────────────────────────── bars ─────────────────────────────

def bars(c, half=0.5, v=None):
    """[o, h, l, c, v]: high / low = close +- half (for a 0.5-grid close and half 0.5, hlc3 is the close exactly),
    open = the previous close, volume 100 unless given."""
    c = np.asarray(c, np.float64)
    o = np.concatenate((c[:1], c[:-1]))
    vol = np.full(len(c), 100.0) if v is None else np.asarray(v, np.float64)
    return [o, c + half, c - half, c, vol]


def random_bars(n, seed, grid=None, start=2000.0, vol=1.0, zero_vol=0.0):
    """A random walk: closes, highs and lows around it, opens near the previous close, integer tick volumes 1-999
    (``zero_vol``: that share of bars with volume 0). ``grid`` rounds the prices (ties: unchanged closes and hlc3)."""
    rng = np.random.default_rng(seed)
    c = start + np.cumsum(vol * rng.standard_normal(n))
    h = c + np.abs(vol * rng.standard_normal(n))
    lo = c - np.abs(vol * rng.standard_normal(n))
    o = np.concatenate(([c[0]], c[:-1])) + 0.1 * vol * rng.standard_normal(n)
    v = rng.integers(1, 1000, n).astype(np.float64)
    if zero_vol:
        v[rng.random(n) < zero_vol] = 0.0
    if grid is not None:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
        h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    return [o, h, lo, c, v]


def regime_bars(n, seed, grid=None):
    """Up trends, down trends, quiet flats (tiny moves) and choppy stretches of 10-120 bars, with 1 % gaps, volumes
    that change by regime and 3 % zero-volume bars: many events of both sides, long runs below 30 and above 66."""
    rng = np.random.default_rng(seed)
    c = np.empty(n)
    vbase = np.empty(n)
    x, t = 1500.0, 0
    while t < n:
        kind = int(rng.integers(0, 4))
        k = int(rng.integers(10, 120))
        drift = (0.0, 1.0, -1.0, 0.0)[kind] * rng.uniform(0.3, 2.5)
        sd = 0.03 if kind == 3 else rng.uniform(0.3, 2.0)
        vb = rng.uniform(20, 2000)
        for _ in range(min(k, n - t)):
            x += drift + sd * rng.standard_normal()
            if rng.random() < 0.01:
                x += rng.normal(0.0, 15.0)
            c[t], vbase[t] = x, vb
            t += 1
    h = c + np.abs(rng.standard_normal(n)) * 0.7 + 0.01
    lo = c - np.abs(rng.standard_normal(n)) * 0.7 - 0.01
    o = np.concatenate(([c[0]], c[:-1])) + 0.05 * rng.standard_normal(n)
    v = np.floor(vbase * rng.uniform(0.2, 1.8, n))
    v[rng.random(n) < 0.03] = 0.0
    if grid is not None:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
        h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    return [o, h, lo, c, v]


def flat_close_bars(K=1000.0, n1=60, n2=400, period=40, amp=0.75):
    """Hand test 6: a zigzag of +2 / -3 for ``n1`` bars ending 2 below K, then the close K for ``n2`` bars while high
    and low (K +- 1, shifted together by ``amp * sin(2 pi t / period)``) move hlc3 up and down. The EMA converges to K
    and then stays at K exactly, so ``de`` is exactly 0; the RSI stays at about 45 (Wilder's averages of no change
    decay together); the MFI swings between 0 and 100, so ``rsi_mfi`` crosses above 66 and drops below 30."""
    cs = [0.0]
    for t in range(1, n1):
        cs.append(cs[-1] + (2.0 if t % 2 else -3.0))
    shift = K - 2.0 - cs[-1]
    c = np.array([x + shift for x in cs] + [K] * n2)
    s = np.zeros(len(c))
    s[n1:] = amp * np.sin(2 * math.pi * np.arange(n2) / period)
    o = np.concatenate((c[:1], c[:-1]))
    return [o, c + 1.0 + s, c - 1.0 + s, c, np.full(len(c), 100.0)], n1


SERIES = {
    "walk": lambda: random_bars(3000, 1),
    "walk_half": lambda: random_bars(3000, 2, grid=0.5, vol=0.5),
    "walk_cent": lambda: random_bars(3000, 3, grid=0.01),
    "walk_zero_vol": lambda: random_bars(3000, 4, zero_vol=0.2),
    "regimes": lambda: regime_bars(4000, 5),
    "regimes_half": lambda: regime_bars(4000, 6, grid=0.5),
}

# the keys the RSI line (``osc="rsi"``) may change: the line L31-L36 read, the events and the state (L31-L46, L90-L93,
# L100-L101), and the plotted line that follows the state (L70, L81-L82)
OSC_KEYS = ("rsi_mfi", "p_mom", "n_mom", "positive", "negative", "BUY", "SELL", "RWMA", "max", "min")


# ───────────────────────────── 1. the traps (spec_rmi.md section 9) ─────────────────────────────

def test_trap01_the_rsi_of_one_bar_changes_not_the_classic_rmi():
    """L21-L23 read the close's 1-bar change (``ta.change``): the line is study 1's ``ta.rsi(close, 14)`` bit for bit,
    not a Relative Momentum Index. Hand case (length 2): closes 10, 12, 11, 15, 10, 16, 12. With 1-bar changes (2, -1,
    4, -5, 6, -4) the averages start at bar 2: up = 0/2 + 2/2 = 1, down = 1/2 + 0/2 = 0.5, rsi = 100 - 100/3 =
    66.67. The reading ``momentum=3`` (the classic RMI's 3-bar changes: 5, -2, 5, -3 from bar 3) starts at bar 4: up =
    0/2 + 5/2 = 2.5, down = 2/2 + 0/2 = 1, rsi = 100 - 100/3.5 = 71.43; bar 5: up = 0.5 * 5 + 0.5 * 2.5 = 3.75, down =
    0.5, rsi = 100 - 100/8.5; bar 6: up = 1.875, down = 0.5 * 3 + 0.5 * 0.5 = 1.75."""
    c = [10.0, 12.0, 11.0, 15.0, 10.0, 16.0, 12.0]
    one = RMI.rmi(*bars(c), length=2)
    assert same(one["dc"], [NAN, 2, -1, 4, -5, 6, -4])
    assert np.isnan(one["rsi"][:2]).all() and one["up"][2] == 1.0 and one["down"][2] == 0.5
    assert one["rsi"][2] == 100 - 100 / 3 and same(one["rsi"], I.rsi(c, 2))
    rmi3 = RMI.rmi(*bars(c), length=2, momentum=3)
    assert same(rmi3["dc"], [NAN, NAN, NAN, 5, -2, 5, -3])
    assert np.isnan(rmi3["rsi"][:4]).all()
    assert (rmi3["up"][4], rmi3["down"][4]) == (2.5, 1.0) and rmi3["rsi"][4] == 100 - 100 / 3.5
    assert (rmi3["up"][5], rmi3["down"][5]) == (3.75, 0.5) and rmi3["rsi"][5] == 100 - 100 / 8.5
    assert (rmi3["up"][6], rmi3["down"][6]) == (1.875, 1.75) and rmi3["rsi"][6] == 100 - 100 / (1 + 1.875 / 1.75)
    assert not same(rmi3["rsi"], one["rsi"])
    assert same(rmi3["mf"], one["mf"])                                   # the MFI does not depend on the momentum
    # the default is ta.rsi(close, 14) on any bars; the classic reading moves the events
    b = random_bars(3000, 11)
    out = RMI.rmi(*b)
    assert same(out["rsi"], I.rsi(b[3], 14))
    assert signals(RMI.rmi(*b, momentum=5)) != signals(out)
    assert outputs_equal(RMI.rmi(*b, momentum=5), PineScript(momentum=5).run(*b))


def test_trap02_minus_min_gives_minus_zero_and_changes_nothing():
    """L22's loss, the negated min(dc, 0), is -0.0 on a rising (or unchanged) bar, where max(-dc, 0) gives +0.0. The
    averages come out +0.0 (0.0 + -0.0 is +0.0), down = 0 holds either way (rsi 100 on a rise), and on bars with
    many ties every output is equal (``==``) under both forms."""
    dc = np.array([NAN, 1.0, 0.0, -2.0])
    loss = -np.minimum(dc, 0.0)
    assert np.signbit(loss[1]) and np.signbit(loss[2]) and loss[1] == 0.0 and loss[3] == 2.0
    c = 100.0 + np.arange(40.0)
    out = RMI.rmi(*bars(c))
    assert np.all(out["down"][14:] == 0.0) and not np.signbit(out["down"][14:]).any()
    assert np.all(out["rsi"][14:] == 100.0)
    for b in (random_bars(1500, 3, grid=0.5, vol=0.5), bars(c)):
        assert outputs_equal(RMI.rmi(*b), PineScript(loss_form="max_neg").run(*b))
        assert same(RMI.rmi(*b)["down"], I.rma(np.maximum(-(b[3] - I.hist(b[3], 1)), 0.0), 14))


def test_trap03_the_rma_seed_is_the_sma_of_changes_1_to_14():
    """``pine_rma``: na until 14 changes exist, then their ``pine_sma`` (bar 14: gain[14]/14 + gain[13]/14 + ... +
    gain[1]/14, from this bar back), then ``(1/14) * x + (1 - 1/14) * previous``. Hand case: the close rises by t on
    bar t (t = 1..14), then falls by 1 a bar: up[14] = 14/14 + 13/14 + ... + 1/14 = 7.5 (to 1e-14), down[14] = 0, so
    rsi[14] = 100; bar 15: up = (13/14) up[14], down = 1/14. The reading ``rma_seed="first"`` starts both averages at
    bar 1 with the first change (up[1] = 1, down[1] = 0) and gives other values; its effect fades as (13/14)^k."""
    c = [100.0]
    for t in range(1, 15):
        c.append(c[-1] + t)
    for _ in range(20):
        c.append(c[-1] - 1.0)
    out = RMI.rmi(*bars(c))
    want = 0.0
    for i in range(14, 0, -1):
        want = want + float(i) / 14
    a = 1.0 / 14
    assert np.isnan(out["up"][:14]).all() and np.isnan(out["down"][:14]).all()
    assert out["up"][14] == want and abs(want - 7.5) < 1e-14 and out["down"][14] == 0.0 and out["rsi"][14] == 100.0
    assert out["up"][15] == a * 0.0 + (1 - a) * want and out["down"][15] == a * 1.0 + (1 - a) * 0.0
    first = RMI.rmi(*bars(c), rma_seed="first")
    assert np.isnan(first["up"][0]) and first["up"][1] == 1.0 and first["down"][1] == 0.0
    assert first["up"][2] == a * 2.0 + (1 - a) * 1.0 and first["up"][14] != out["up"][14]
    assert first_valid(first["rsi"]) == 1 and first_valid(first["rsi_mfi"]) == 13
    assert outputs_equal(first, PineScript(rma_seed="first").run(*bars(c)))
    # the seed only matters in the warm-up: on a random walk the two agree to 1e-12 relative after 600 bars, and so
    # do the events
    b = random_bars(4000, 5)
    g, f = RMI.rmi(*b), RMI.rmi(*b, rma_seed="first")
    rel = np.abs(f["up"] - g["up"]) / g["up"]
    assert rel[14] > 1e-3 and np.all(rel[600:] < 1e-12)
    assert np.array_equal(g["BUY"][600:], f["BUY"][600:]) and np.array_equal(g["SELL"][600:], f["SELL"][600:])
    assert not same(g["rsi"][:600], f["rsi"][:600])


def test_trap04_the_rsi_guard_tests_down_first():
    """L23: up = down = 0 (unchanged closes from the start) gives 100, because down = 0 is tested first; the
    reference ``pine_rsi`` (``rsi_formula="pine_rsi"``) gives 0 / 0 = NaN there. Where only down is 0 (a rise) both
    give 100, where only up is 0 (a fall) both give 0. After any nonzero change Wilder's averages decay but do not
    return to 0, so the readings differ only on a flat start (or with ``length=1``)."""
    flat = bars([100.0] * 30)
    s, p = RMI.rmi(*flat), RMI.rmi(*flat, rsi_formula="pine_rsi")
    assert np.all(s["up"][14:] == 0.0) and np.all(s["down"][14:] == 0.0)
    assert np.all(s["rsi"][14:] == 100.0) and np.isnan(p["rsi"]).all()
    rise, fall = bars(100.0 + np.arange(30.0)), bars(200.0 - np.arange(30.0))
    for kw in ({}, {"rsi_formula": "pine_rsi"}):
        assert np.all(RMI.rmi(*rise, **kw)["rsi"][14:] == 100.0) and np.all(RMI.rmi(*fall, **kw)["rsi"][14:] == 0.0)
    # a flat start (bars 0-39), then a walk: the readings differ exactly where up = down = 0 (bars 14-39)
    walk = random_bars(400, 7)
    c = np.concatenate((np.full(40, walk[3][0]), walk[3][1:]))
    b = bars(c)
    s, p = RMI.rmi(*b), RMI.rmi(*b, rsi_formula="pine_rsi")
    both0 = (s["up"] == 0.0) & (s["down"] == 0.0)
    assert np.flatnonzero(both0).tolist() == list(range(14, 40))
    assert np.isnan(p["rsi"][both0]).all() and np.all(s["rsi"][both0] == 100.0)
    assert same(s["rsi"][~both0], p["rsi"][~both0])
    assert outputs_equal(p, PineScript(rsi_formula="pine_rsi").run(*b))


def test_trap05_the_mfi_is_pine_mfi():
    """The MFI(3) of hlc3 by hand (high / low = close +- 0.5, so hlc3 = the close): closes 10, 11, 11, 9, 12, 12, 13,
    volumes 1..7. hlc3 changes: na, +1, 0, -2, +3, 0, +1. Positive terms (volume x hlc3 where the change is > 0, and on
    bar 0, where it is na): 10, 22, 0, 0, 60, 0, 91; negative terms (change < 0, and bar 0): 10, 0, 0, 36, 0, 0, 0; a
    zero change (bars 2, 5) adds to neither. upper (3 bars, from this bar back): -, -, 32, 22, 60, 60, 151; lower: -,
    -, 10, 36, 36, 36, 0. Bar 6 has lower = 0 < upper: +inf and mf = 100 in IEEE, NaN with ``mfi_div0="na"``. Three
    bars of zero volume give upper = lower = 0: NaN under both. The misreadings answer differently: a zero change
    counted as a rise; bar 0's terms na (mf first at bar 3)."""
    c = [10.0, 11.0, 11.0, 9.0, 12.0, 12.0, 13.0]
    v = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
    b = bars(c, v=v)
    out = RMI.rmi(*b, length=3)
    assert same(out["tp"], c)
    assert same(out["upper"], [NAN, NAN, 32, 22, 60, 60, 151]) and same(out["lower"], [NAN, NAN, 10, 36, 36, 36, 0])
    want = [NAN, NAN] + [100.0 - (100.0 / (1.0 + u / d)) for u, d in ((32, 10), (22, 36), (60, 36), (60, 36))]
    assert same(out["mf"][:6], want) and out["mf"][6] == 100.0
    upper, lower, mf = RMI.mfi(c, v, 3)
    assert same(upper, out["upper"]) and same(lower, out["lower"]) and same(mf, out["mf"])
    na = RMI.rmi(*b, length=3, mfi_div0="na")
    assert np.isnan(na["mf"][6]) and same(na["mf"][:6], out["mf"][:6]) and np.isnan(na["rsi_mfi"][6])
    assert outputs_equal(na, PineScript(length=3, mfi_div0="na").run(*b))
    zero = RMI.mfi(c, [1.0, 2.0, 0.0, 0.0, 0.0, 6.0, 7.0], 3)
    assert zero[0][4] == 0.0 and zero[1][4] == 0.0 and np.isnan(zero[2][4])
    assert np.isnan(RMI.mfi(c, [1.0, 2.0, 0.0, 0.0, 0.0, 6.0, 7.0], 3, div0="na")[2][4])
    assert outputs_equal(out, PineScript(length=3).run(*b))
    zc = PineScript(length=3, zero_change="positive").run(*b)
    assert same(zc["upper"], [NAN, NAN, 65, 55, 93, 132, 223]) and not same(zc["mf"], out["mf"])
    b0 = PineScript(length=3, mfi_bar0="na").run(*b)
    assert first_valid(b0["mf"]) == 3 and same(b0["mf"][3:], out["mf"][3:])
    # both terms on bar 0 reach only mf[length - 1], where rsi is still na: no other output moves
    rb = random_bars(800, 8)
    assert diff_keys(RMI.rmi(*rb), PineScript(mfi_bar0="na").run(*rb)) == ["upper", "lower", "mf"]
    assert np.isnan(RMI.rmi(*rb)["rsi"][13])
    # the sums add from this bar back. On hlc3 1, 2, 4, 8 (rising) with volumes 1, 2^-54, 2^-55, 2^-3 the positive
    # terms are 1, 2^-53, 2^-53, 1. Bar 2 (terms 1, 2^-53, 2^-53, oldest first): ((0 + 2^-53) + 2^-53) + 1 = 1 + 2^-52.
    # Bar 3 (2^-53, 2^-53, 1): ((0 + 1) + 2^-53) + 2^-53 = 1, each 2^-53 being half an ulp of 1 (ties to even); the
    # forward order gives 1 + 2^-52 there
    src, vol = [1.0, 2.0, 4.0, 8.0], [1.0, 2.0 ** -54, 2.0 ** -55, 2.0 ** -3]
    u = RMI.mfi(src, vol, 3)[0]
    assert u[3] == 1.0 and u[2] == 1.0 + 2.0 ** -52
    hb = [np.array(src), np.array(src), np.array(src), np.array(src), np.array(vol)]
    assert PineScript(length=3).run(*hb)["upper"][3] == 1.0
    assert PineScript(length=3, sum_order="forward").run(*hb)["upper"][3] == 1.0 + 2.0 ** -52


def test_trap05b_the_division_reading_holds_for_every_division():
    """``mfi_div0="na"`` is Pine turning x / 0 into na, a rule of the platform, so it holds wherever the script (or a
    reading of it) divides by zero, not in the MFI alone (the reconciliation with port B settled this). On rising
    closes (high / low = close +- 0.5, volume 100) down = 0 < up from bar 14: the script's guard (L23) gives 100 under
    both rules, while ``rsi_formula="pine_rsi"`` divides by zero there: +inf and 100 in IEEE, na under the na rule.
    L59 and L62 divide by zero only when the dividend is 0 too on real bars (a 0 range sum holds a 0 range); with a
    range of -1 next to one of +1 (outside any real bar) the range sum is 0 under a range of 1: +inf in IEEE, na
    under the na rule."""
    c = 1000.0 + np.arange(40.0)
    b = bars(c)
    for kw in ({}, {"mfi_div0": "na"}):
        assert np.all(RMI.rmi(*b, **kw)["rsi"][14:] == 100.0)
    ref = RMI.rmi(*b, rsi_formula="pine_rsi")
    na = RMI.rmi(*b, rsi_formula="pine_rsi", mfi_div0="na")
    assert np.all(ref["down"][14:] == 0.0) and np.all(ref["up"][14:] > 0.0)
    assert np.all(ref["rsi"][14:] == 100.0) and np.isnan(na["rsi"][14:]).all()
    assert outputs_equal(na, PineScript(rsi_formula="pine_rsi", mfi_div0="na").run(*b))
    r = np.zeros(25)
    r[19], r[20] = -1.0, 1.0                                  # S[20] = 0 with BarRange[20] = 1
    cc = np.full(25, 100.0)
    ieee = RMI.range_weighted_ma(r, cc)
    nadiv = RMI.range_weighted_ma(r, cc, div0="na")
    assert ieee[0][20] == 0.0 and ieee[1][20] == math.inf and np.isnan(nadiv[1][20])
    assert same(ieee[1][:20], nadiv[1][:20]) and same(ieee[1][21:], nadiv[1][21:])


def test_trap06_the_buy_cross_is_strict_on_both_bars():
    """Hand test 1 on bars (length 2, so alpha = 0.5 and every value is exact): closes 100, 124, 123, 131, high / low
    = close +- 0.5 (hlc3 = close), volumes 1000, 1107, 1984, 2000. Bar 2: up = 0/2 + 24/2 = 12, down = 1/2 + (-0.0)/2 =
    0.5, up / down = 24, rsi = 100 - 100/25 = 96; upper = 0 + 1107 x 124 = 137268, lower = 1984 x 123 + 0 = 244032,
    upper / lower = 0.5625 = 9/16, mf = 100 - 100/1.5625 = 36; rsi_mfi = (96 + 36) / 2 = 66.0 exactly. Bar 3: rsi_mfi
    = 74.67 > 66 > 30 and the EMA rises (de = 6). The previous value is not below 66 (66 < 66 is false): no BUY. The
    reading ``buy_prev_strict=False`` (``<=``, i.e. ``ta.crossover``) buys there."""
    c = [100.0, 124.0, 123.0, 131.0, 131.5, 132.0]
    b = bars(c, v=[1000.0, 1107.0, 1984.0, 2000.0, 2000.0, 2000.0])
    out = RMI.rmi(*b, length=2)
    assert (out["up"][2], out["down"][2], out["rsi"][2]) == (12.0, 0.5, 96.0)
    assert (out["upper"][2], out["lower"][2], out["mf"][2], out["rsi_mfi"][2]) == (137268.0, 244032.0, 36.0, 66.0)
    assert out["rsi_mfi"][3] > 66 and out["de"][3] > 0 and out["rsi_mfi"][3] > 30
    assert not out["p_mom"].any() and not (out["BUY"] | out["SELL"]).any()
    cross = RMI.rmi(*b, length=2, buy_prev_strict=False)
    assert np.flatnonzero(cross["p_mom"]).tolist() == [3] and signals(cross) == [(3, "BUY")]
    assert outputs_equal(cross, PineScript(length=2, buy_prev_strict=False).run(*b))
    assert outputs_equal(out, PineScript(length=2).run(*b))
    # the current bar's test is strict under both readings: rsi_mfi = 66 exactly on the bar itself is no BUY
    ev = RMI.events([NAN, 60.0, 66.0, 70.0], [NAN, 1.0, 1.0, 1.0], buy_prev_strict=False)
    assert ev["p_mom"].tolist() == [False, False, False, True]


def test_trap07_the_sell_is_a_level_test():
    """L36 tests a level, rsi_mfi below 30: hand case (closes falling by 1 from 200, volume 100): from bar 14 every
    change is a loss (rsi = 0, up = 0) and every hlc3 falls (upper = 0, mf = 0), so rsi_mfi = 0 and the EMA falls on
    every bar: ``n_mom`` holds on every bar from 14, and the one SELL is on bar 14 (hand test 2). Under the reading
    ``sell_test="cross"`` (``ta.crossunder(rsi_mfi, 30)``) there is no SELL at all: rsi_mfi never was at or above 30
    (it is na before bar 14). On exact values a crossing bar whose EMA rises is no SELL, so the crossing reading sells
    later, at the next crossing."""
    c = 200.0 - np.arange(80.0)
    out = RMI.rmi(*bars(c))
    assert np.all(out["rsi"][14:] == 0.0) and np.all(out["upper"][14:] == 0.0) and np.all(out["mf"][14:] == 0.0)
    assert np.all(out["rsi_mfi"][14:] == 0.0) and np.all(out["de"][1:] < 0)
    assert np.flatnonzero(out["n_mom"]).tolist() == list(range(14, 80))
    assert signals(out) == [(14, "SELL")] and np.all(out["negative"][14:]) and not out["positive"].any()
    cross = RMI.rmi(*bars(c), sell_test="cross")
    assert signals(cross) == [] and not cross["negative"].any()
    assert outputs_equal(cross, PineScript(sell_test="cross").run(*bars(c)))
    # hand test 2 on exact values: n_mom on 5 bars in a row, one SELL on the first
    x = [NAN, 50.0, 50.0, 25.0, 24.0, 23.0, 22.0, 21.0, 40.0]
    ev = RMI.events(x, [NAN] + [-1.0] * 8)
    assert ev["n_mom"].tolist() == [False] * 3 + [True] * 5 + [False]
    assert ev["SELL"].tolist() == [False] * 3 + [True] + [False] * 5 and ev["negative"][3:].all()
    # a crossing bar with a rising EMA: the level sells on the next bar below 30, the crossing at the next crossing
    x = [NAN, 50.0, 28.0, 27.0, 26.0, 40.0, 29.0]
    de = [NAN, -1.0, 1.0, -1.0, -1.0, -1.0, -1.0]
    assert RMI.events(x, de)["SELL"].tolist() == [False, False, False, True, False, False, False]
    assert RMI.events(x, de, sell_test="cross")["SELL"].tolist() == [False] * 6 + [True]


def test_trap08_the_ema_is_seeded_with_the_first_close():
    """The 5-bar ``ta.ema``, alpha = 2/6: e[0] = close[0], e[t] = alpha close[t] + (1 - alpha) e[t-1]; de from bar 1.
    The reading ``ema_seed="sma"``: na on bars 0-3, e[4] = the ``pine_sma`` of closes 0-4 (from bar 4 back), de from
    bar 5. The gap between the two shrinks by 2/3 a bar (to rounding) and falls below the last bit within about 100
    bars; the events agree after the warm-up."""
    c = [10.0, 13.0, 7.0, 16.0, 4.0, 22.0, 9.0, 9.0, 30.0]
    out = RMI.rmi(*bars(c))
    a = 2.0 / 6.0
    want = [10.0]
    for x in c[1:]:
        want.append(a * x + (1 - a) * want[-1])
    assert same(out["e"], want) and np.isnan(out["de"][0]) and out["de"][1] == want[1] - want[0]
    sma = RMI.rmi(*bars(c), ema_seed="sma")
    seed = 0.0
    for i in range(4, -1, -1):
        seed = seed + c[i] / 5
    assert np.isnan(sma["e"][:4]).all() and sma["e"][4] == seed and sma["e"][5] == a * c[5] + (1 - a) * seed
    assert first_valid(sma["de"]) == 5 and same(sma["e"], I.ema(c, 5, seed="sma"))
    b = random_bars(3000, 9)
    f, s = RMI.rmi(*b), RMI.rmi(*b, ema_seed="sma")
    gap = s["e"] - f["e"]
    assert np.allclose(gap[5:30] / gap[4:29], 2.0 / 3.0, rtol=1e-6, atol=0)
    assert np.all(np.abs(gap[150:]) <= 4 * np.spacing(np.abs(f["e"][150:])))
    assert np.array_equal(f["BUY"][150:], s["BUY"][150:]) and np.array_equal(f["SELL"][150:], s["SELL"][150:])
    assert outputs_equal(s, PineScript(ema_seed="sma").run(*b))


def test_trap09_every_operand_of_and_is_evaluated_on_every_bar():
    """Pine v5 evaluates both operands of every ``and``, so the 5-bar ``ta.ema`` calls of L34 and L37 run on
    every bar: ``e`` is the plain EMA of every close (study 1's ``ema`` bit for bit) and ``de`` its change, also on
    the bars where the RSI / MFI conditions fail. Under a v6-style lazy ``and`` (the transcription's ``lazy_and``)
    each call runs only where the conditions before it hold: its EMA skips bars, its first execution has no change
    (na), and the events move."""
    b = random_bars(4000, 6)
    out = RMI.rmi(*b)
    assert same(out["e"], I.ema(b[3], 5)) and same(out["de"], out["e"] - I.hist(out["e"], 1))
    assert outputs_equal(out, PineScript().run(*b))
    lazy = PineScript(lazy_and=True).run(*b)
    assert same(lazy["e"], out["e"]) and same(lazy["rsi_mfi"], out["rsi_mfi"])
    assert not np.array_equal(lazy["p_mom"], out["p_mom"]) and not np.array_equal(lazy["n_mom"], out["n_mom"])
    assert signals(lazy) != signals(out)
    # the first bar where L31-L33 hold: the lazy call's first execution has ta.change = na, so no p_mom there
    x, x1 = out["rsi_mfi"], I.hist(out["rsi_mfi"], 1)
    with np.errstate(invalid="ignore"):
        cond = (x1 < 66) & (x > 66) & (x > 30)
    t0 = int(np.flatnonzero(cond)[0])
    assert not lazy["p_mom"][t0] and out["p_mom"][t0] == (out["de"][t0] > 0)


def test_trap10_the_range_ma_weighs_each_bar_by_its_own_window():
    """Hand test 5: closes 100 + t, ranges 1 on bars 0-29 and 3 from bar 30 (high / low = close +- range / 2). The
    20-bar range sum S[j] is 20 to bar 29, 2j - 38 on bars 30-48 and 60 from 49; each bar's weight is its range over
    ITS OWN S. At bar 49 (window 30-49, every range 3) the simple mean sum(close x range) / sum(range) is 139.5, the
    script's average 137.76 (the early bars of the window have smaller sums, so larger weights); exact rational
    arithmetic agrees with the port to 1e-12. With ranges that strictly alternate 1, 3 every 20-bar window holds ten
    of each, S is 40 everywhere and the two means agree to rounding: the reading matters only where S varies."""
    n = 70
    cc = 100.0 + np.arange(n)
    r = np.where(np.arange(n) < 30, 1.0, 3.0)
    b = [cc.copy(), cc + r / 2, cc - r / 2, cc, np.full(n, 100.0)]
    out = RMI.rmi(*b)
    assert same(b[1] - b[2], r)
    assert np.all(out["S"][19:30] == 20.0) and same(out["S"][30:49], 2 * np.arange(30, 49) - 38.0)
    assert np.all(out["S"][49:] == 60.0) and first_valid(out["rwma"]) == 38

    def exact(t, simple=False):
        if simple:
            return sum(Fraction(cc[j]) * Fraction(r[j]) for j in range(t - 19, t + 1)) / sum(
                Fraction(r[j]) for j in range(t - 19, t + 1))
        w = {j: Fraction(r[j]) / sum(Fraction(r[i]) for i in range(j - 19, j + 1)) for j in range(t - 19, t + 1)}
        return sum(Fraction(cc[j]) * w[j] for j in w) / sum(w.values())

    for t in (38, 45, 49, 55, 69):
        assert abs(out["rwma"][t] - float(exact(t))) < 1e-12 * out["rwma"][t]
    assert float(exact(49, True)) == 139.5 and abs(out["rwma"][49] - 137.76139384809218) < 1e-9
    simple = RMI.rmi(*b, range_ma="simple")
    assert first_valid(simple["rwma"]) == 19 and simple["rwma"][49] == 139.5
    assert np.max(np.abs(simple["rwma"][38:] - out["rwma"][38:])) > 1.5
    # the simple reading takes L59's weight as the range itself, and L60-L62 run as written: weight is the range (from
    # bar 0), num its close-weighted sum, tw its sum (= S bit for bit), rwma = num / tw
    assert same(simple["S"], out["S"]) and same(simple["weight"], r) and same(simple["tw"], out["S"])
    assert same(simple["num"], I.math_sum(cc * r, 20)) and same(simple["rwma"], simple["num"] / simple["tw"])
    assert outputs_equal(simple, PineScript(range_ma="simple").run(*b))
    alt = np.where(np.arange(n) % 2 == 0, 1.0, 3.0)
    ab = [cc.copy(), cc + alt / 2, cc - alt / 2, cc, np.full(n, 100.0)]
    o2, s2 = RMI.rmi(*ab), RMI.rmi(*ab, range_ma="simple")
    assert np.all(o2["S"][19:] == 40.0) and np.max(np.abs(o2["rwma"][38:] - s2["rwma"][38:])) < 1e-9


def band_bars():
    """Closes 1000 + 0.05 t (0.003 x close about 3), true range 4 on bars 0-149 (0.3 ATR about 1.2: the ATR term is
    the smaller), 40 on bars 150-299 (0.3 ATR rises past 3 within 6 bars: the close term), 4 again from 300 (the ATR
    term from about bar 353)."""
    n = 450
    t = np.arange(n)
    c = 1000.0 + 0.05 * t
    half = np.where((t >= 150) & (t < 300), 20.0, 2.0)
    return [np.concatenate((c[:1], c[:-1])), c + half, c - half, c, np.full(n, 100.0)]


def test_trap11_the_band_delay_binds_to_the_min():
    """Hand test 4: L52 takes the smaller of ATR30 x 0.3 and close x 0.3 / 100, 20 bars back, halved and times 8: the
    history operator applies to the ``math.min`` result, so Band[t] = m[t-20] / 2 * 8 = 4 m[t-20] exactly, first at
    bar 49 (ATR30 from 29, then 20 bars). ATR30 is ``ta.atr(30)`` (``pine_atr``, study 1's ``atr``). The readings
    answer differently where the terms or their delays differ: ``"close"`` (only the close term delayed) right after
    the true range jumps (bar 160: 4 min(0.3 ATR[160], 0.003 c[140]), the close term, against the delayed ATR term
    4 x 0.3 ATR[140]), ``"none"`` on every bar where m moved in 20 bars."""
    b = band_bars()
    c = b[3]
    out = RMI.rmi(*b)
    assert RMI.CLOSE_FRAC == 0.003
    assert same(out["ATR30"], I.atr(b[1], b[2], c, 30)) and first_valid(out["ATR30"]) == 29
    assert same(out["m"], np.minimum(out["ATR30"] * 0.3, c * 0.003))
    assert same(out["Band"], I.hist(out["m"], 20) / 2 * 8) and same(out["Band"], 4 * I.hist(out["m"], 20))
    assert np.isnan(out["Band"][:49]).all() and np.isfinite(out["Band"][49:]).all()
    atr = out["ATR30"]
    assert out["m"][100] == atr[100] * 0.3 < c[100] * 0.003                   # regime A: the ATR term
    assert out["m"][250] == c[250] * 0.003 < atr[250] * 0.3                   # regime B: the close term
    clo, none = RMI.rmi(*b, band_delay="close"), RMI.rmi(*b, band_delay="none")
    assert clo["Band"][160] == min(atr[160] * 0.3, c[140] * 0.003) / 2 * 8 == c[140] * 0.003 * 4
    assert out["Band"][160] == atr[140] * 0.3 * 4 and clo["Band"][160] > out["Band"][160] * 2
    assert same(none["Band"], out["m"] / 2 * 8) and first_valid(none["Band"]) == 29 == first_valid(clo["Band"])
    # in regime A the true range is exactly 4 on every bar: ATR30's seed (thirty 4/30 added) is 3.9999999999999996
    # and Wilder's update keeps it there, so m does not move (there "none" equals "min"); from bar 150 m moves on
    # every bar and "none" differs on every bar
    assert np.all(b[1][:150] - b[2][:150] == 4.0)
    assert np.all(atr[29:150] == atr[29]) and atr[29] == 3.9999999999999996
    moved = out["m"] != I.hist(out["m"], 20)
    assert not moved[49:150].any() and moved[150:].all()
    assert np.array_equal(none["Band"][49:] != out["Band"][49:], moved[49:])
    # m is L52's math.min as each reading reads it: the close-term delay sits inside it, the other two leave it alone
    assert same(none["m"], out["m"]) and same(clo["m"], np.minimum(atr * 0.3, I.hist(c * 0.003, 20)))
    assert same(clo["Band"], clo["m"] / 2 * 8) and same(none["Band"], none["m"] / 2 * 8)
    assert clo["m"][250] == c[230] * 0.003 != out["m"][250]
    for kw in ({}, {"band_delay": "close"}, {"band_delay": "none"}):
        assert outputs_equal(RMI.rmi(*b, **kw), PineScript(**kw).run(*b))
    assert outputs_equal(out, PineScript(band_form="times4").run(*b))


def test_trap12_a_zero_range_sum_gives_na_for_20_bars():
    """25 bars with high = low = close (bars 120-144) inside a random walk: the 20-bar range sum is 0 on bars
    139-144, where the weight is 0 / 0 = NaN, and the 20-bar sums that hold one of those bars (num, tw, rwma; RWMA,
    max, min) are NaN on bars 139-163; elsewhere every value exists. The flat hlc3 also empties both money flows on
    bars 134-144 (0 / 0: mf and rsi_mfi NaN), so no event there or on the next bar."""
    o, h, l, c, v = random_bars(300, 12)
    k = c[120]
    for x in (o, h, l, c):
        x[120:145] = k
    out = RMI.rmi(o, h, l, c, v)
    zero = np.flatnonzero(out["S"] == 0.0)
    assert zero.tolist() == list(range(139, 145))
    assert np.flatnonzero(np.isnan(out["weight"][19:])).tolist() == [t - 19 for t in range(139, 145)]
    gap = set(range(139, 164))
    for key in ("num", "tw", "rwma"):
        bad = set(np.flatnonzero(np.isnan(out[key][38:])) + 38)
        assert bad == gap, key
    st = out["positive"] | out["negative"]
    assert np.isnan(out["RWMA"][sorted(gap)]).all() and np.isfinite(out["RWMA"][np.arange(164, 300)][st[164:]]).all()
    nan_mf = set(np.flatnonzero(np.isnan(out["mf"][13:])) + 13)
    assert nan_mf == set(range(134, 145)) and np.all(out["upper"][134:145] == 0) and np.all(out["lower"][134:145] == 0)
    assert not out["p_mom"][134:146].any() and not out["n_mom"][134:145].any()
    assert outputs_equal(out, PineScript().run(o, h, l, c, v))


def test_trap13_both_states_start_false_and_the_first_signal_can_be_a_sell():
    """Hand test 3: both states are ``var`` booleans that start false (L8-L9). On the falling closes of trap 7 the
    first event is an ``n_mom`` (bar 14): the first signal is a SELL; before it both states are False and the line
    RWMA is na; from bar 49 (the band's first value) it is rwma + Band. Random walks start with either side. Starting
    in a state (the transcription's ``state0``) would draw a line before the first event and, starting positive, turn
    the first p_mom into no signal."""
    c = 200.0 - np.arange(80.0)
    out = RMI.rmi(*bars(c))
    assert not (out["positive"][:14] | out["negative"][:14]).any() and np.isnan(out["RWMA"][:49]).all()
    assert signals(out)[0] == (14, "SELL") and same(out["RWMA"][49:], out["rwma"][49:] + out["Band"][49:])
    assert same(out["max"], out["RWMA"] + out["Band"]) and same(out["min"], out["RWMA"] - out["Band"])
    firsts = set()
    for seed in range(1, 13):
        b = random_bars(800, seed)
        s = signals(RMI.rmi(*b))
        firsts.add(s[0][1])
        st = PineScript(state0="positive").run(*b)
        assert not outputs_equal(st, RMI.rmi(*b))
    assert firsts == {"BUY", "SELL"}
    started = PineScript(state0="negative").run(*bars(c))
    assert started["negative"].all() and not started["SELL"].any() and np.isfinite(started["RWMA"][49:]).all()


def test_trap14_int_thresholds_are_compared_as_floats():
    """The int input pmom (66, L14) compared with the float ``rsi_mfi`` is 66.0 (L14-L15, L31-L36): an integral float
    or a numpy integer gives the same outputs; a fractional threshold is refused (the inputs are int); the thresholds
    move the events."""
    b = random_bars(2000, 14)
    out = RMI.rmi(*b)
    assert outputs_equal(RMI.rmi(*b, pmom=66.0, nmom=30.0), out)
    assert outputs_equal(RMI.rmi(*b, pmom=np.int64(66), nmom=np.int32(30)), out)
    for kw in ({"pmom": 66.5}, {"nmom": 29.9}, {"pmom": True}, {"nmom": "30"}, {"pmom": math.inf}, {"nmom": NAN}):
        with pytest.raises(ValueError):
            RMI.rmi(*b, **kw)
    assert signals(RMI.rmi(*b, pmom=60)) != signals(out) and signals(RMI.rmi(*b, nmom=35)) != signals(out)


def test_trap15_the_signals_sit_on_the_event_bar():
    """The labels and alerts (L90-L93, L100-L101) are on the bar where the state turns: BUY[t] holds where positive[t]
    does and positive[t-1] does not, with no offset, and the bars cut at t already show it (known at the close of t)."""
    b = regime_bars(3000, 15)
    out = RMI.rmi(*b)
    pos, neg = out["positive"], out["negative"]
    assert np.array_equal(out["BUY"][1:], pos[1:] & ~pos[:-1]) and np.array_equal(out["SELL"][1:], neg[1:] & ~neg[:-1])
    assert not out["BUY"][0] and not out["SELL"][0]
    assert np.all(out["p_mom"][out["BUY"]]) and np.all(out["n_mom"][out["SELL"]])
    for t, _ in signals(out)[:6]:
        cut = RMI.rmi(*[x[:t + 1] for x in b])
        assert cut["BUY"][t] == out["BUY"][t] and cut["SELL"][t] == out["SELL"][t]


def test_trap16_nothing_reads_ahead_or_another_timeframe():
    """No ``ta.supertrend``, pivots, ``request.security`` or higher timeframe: every output of bar t is a function of
    bars 0..t of the one chart given (cut at every signal of a regime series, and at bars around them)."""
    b = regime_bars(2500, 16)
    full = RMI.rmi(*b)
    cuts = sorted({t + d for t, _ in signals(full)[:10] for d in (-1, 0, 1)})
    for T in cuts:
        part = RMI.rmi(*[x[:T + 1] for x in b])
        assert outputs_equal(part, full, T + 1), T


# ───────────────────────────── 2. hand tests, events, warm-up, outputs, validation ─────────────────────────────

def test_hand06_de_exactly_zero_blocks_both_events():
    """Hand test 6: on ``flat_close_bars`` the EMA reaches the flat close and stays there, so ``de`` is exactly 0 from
    some bar on; after it ``rsi_mfi`` crosses above 66 (with the previous value below 66 and the value above 30) and
    drops below 30, yet neither ``p_mom`` nor ``n_mom`` holds (``de > 0`` / ``de < 0`` are strict). With ``>= 0`` /
    ``<= 0`` (the transcription's ``de_strict=False``) both fire there."""
    b, n1 = flat_close_bars()
    out = RMI.rmi(*b)
    nz = np.flatnonzero(out["de"][n1:] != 0.0)
    z0 = n1 + int(nz[-1]) + 1
    assert z0 < n1 + 120 and np.all(out["de"][z0:] == 0.0) and np.all(out["e"][z0:] == b[3][-1])
    x, x1 = out["rsi_mfi"], I.hist(out["rsi_mfi"], 1)
    with np.errstate(invalid="ignore"):
        up_cross = np.flatnonzero((x1[z0:] < 66) & (x[z0:] > 66) & (x[z0:] > 30)) + z0
        below = np.flatnonzero(x[z0:] < 30) + z0
    assert len(up_cross) >= 5 and len(below) >= 50
    assert not out["p_mom"][z0:].any() and not out["n_mom"][z0:].any()
    loose = PineScript(de_strict=False).run(*b)
    assert loose["p_mom"][up_cross].all() and loose["n_mom"][below].all()
    assert outputs_equal(out, PineScript().run(*b))
    ev = RMI.events([NAN, 60.0, 70.0, 20.0], [NAN, 0.0, 0.0, 0.0])
    assert not ev["p_mom"].any() and not ev["n_mom"].any()


def test_events_on_exact_values():
    """``RMI.events`` alone. Hand test 1: rsi_mfi 66.0 then 70 with a rising EMA is no BUY; 65.9 then 70 is. The
    state ignores a p_mom while positive and an n_mom while negative; BUY and SELL alternate; the conditions are
    exclusive; na anywhere makes a condition false."""
    up = [NAN, 1.0, 1.0]
    assert not RMI.events([NAN, 66.0, 70.0], up)["BUY"].any()
    assert RMI.events([NAN, 65.9, 70.0], up)["BUY"].tolist() == [False, False, True]
    assert not RMI.events([NAN, 65.9, 70.0], [NAN, 1.0, -1.0])["BUY"].any()           # the EMA falls
    assert not RMI.events([NAN, NAN, 70.0], up)["BUY"].any()                         # the previous rsi_mfi na
    assert not RMI.events([NAN, 65.9, 70.0], [NAN, 1.0, NAN])["BUY"].any()           # de na
    assert not RMI.events([NAN, 40.0, 25.0], [NAN, -1.0, NAN])["SELL"].any()          # below 30, de na
    x = [NAN, 50, 70, 60, 70, 20, 50, 25, 70, 60, 70]
    de = [NAN, 1, 1, 1, 1, -1, -1, -1, 1, 1, 1]
    ev = RMI.events(np.array(x, float), np.array(de, float))
    assert np.flatnonzero(ev["p_mom"]).tolist() == [2, 4, 8, 10] and np.flatnonzero(ev["n_mom"]).tolist() == [5, 7]
    assert np.flatnonzero(ev["BUY"]).tolist() == [2, 8] and np.flatnonzero(ev["SELL"]).tolist() == [5]
    assert ev["positive"].tolist() == [False, False, True, True, True, False, False, False, True, True, True]
    assert not (ev["positive"] & ev["negative"]).any()
    # pmom below nmom: still exclusive (p_mom needs rsi_mfi above nmom, n_mom below it)
    ev = RMI.events([NAN, 10, 40, 20, 35], [NAN, 1, 1, -1, 1], pmom=15, nmom=30)
    assert ev["p_mom"].tolist() == [False, False, True, False, False]
    assert ev["n_mom"].tolist() == [False, False, False, True, False]
    with pytest.raises(ValueError):
        RMI.events([1.0, 2.0], [1.0])
    with pytest.raises(ValueError):
        RMI.events([1.0], [1.0], sell_test="crossing")
    assert all(len(a) == 0 for a in RMI.events([], []).values())


def expected_first(length=14, momentum=1, rma_seed="sma", ema_seed="first", band_delay="min", range_ma="script",
                   osc="rsi_mfi"):
    rsi0 = momentum + length - 1 if rma_seed == "sma" else momentum
    mf0 = length - 1
    de0 = 1 if ema_seed == "first" else 5
    own = range_ma == "script"                          # "simple": the weight is the range from bar 0, its sums from 19
    return {
        "dc": momentum, "up": rsi0, "down": rsi0, "rsi": rsi0, "tp": 0, "upper": mf0, "lower": mf0, "mf": mf0,
        "rsi_mfi": rsi0 if osc == "rsi" else max(rsi0, mf0),        # the RSI line starts with the RSI
        "e": de0 - 1, "de": de0, "ATR30": 29, "m": 29,
        "Band": 49 if band_delay == "min" else 29, "S": 19, "weight": 19 if own else 0, "num": 38 if own else 19,
        "tw": 38 if own else 19, "rwma": 38 if own else 19,
    }


@pytest.mark.parametrize("kw", [{}, {"length": 1}, {"length": 2}, {"length": 30}, {"momentum": 4},
                                {"length": 5, "momentum": 3, "rma_seed": "first"}, {"rma_seed": "first"},
                                {"ema_seed": "sma"}, {"length": 1, "ema_seed": "sma"}, {"band_delay": "close"},
                                {"band_delay": "none"}, {"range_ma": "simple"}, {"osc": "rsi"},
                                {"osc": "rsi", "rma_seed": "first"}, {"osc": "rsi", "length": 1},
                                {"osc": "rsi", "length": 5, "momentum": 3, "rma_seed": "first"}],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_warm_up_first_values(kw):
    """Hand test 7 (defaults): rsi first on bar 14, mf on 13, rsi_mfi on 14, rwma on 38 and Band on 49; in general
    the formulas of the module docstring. Every float key is NaN before its first value and finite after it (bars
    without degenerate stretches); no event before both rsi_mfi and de exist (p_mom one bar later); RWMA / max / min
    are NaN until the first event and finite from it on once the band and rwma exist. With ``osc="rsi"`` the line
    starts with the RSI (bar 1 instead of 13 with ``rma_seed="first"``; bar 3 instead of 4 with length 5 and
    momentum 3)."""
    b = random_bars(1500, 17)
    out = RMI.rmi(*b, **kw)
    want = expected_first(**kw)
    for k, f0 in want.items():
        assert first_valid(out[k]) == f0, k
        assert np.isfinite(out[k][f0:]).all(), k
    x0, d0 = want["rsi_mfi"], want["de"]
    assert not out["n_mom"][:max(x0, d0)].any() and not out["p_mom"][:max(x0 + 1, d0)].any()
    sig = signals(out)
    assert sig, "no event"
    t0 = sig[0][0]
    for k in ("RWMA", "max", "min"):
        assert np.isnan(out[k][:t0]).all(), k
        start = max(t0, want["Band"], want["rwma"])
        assert np.isfinite(out[k][start:]).all(), k
    if not kw:
        assert (first_valid(out["rsi"]), first_valid(out["mf"]), first_valid(out["rsi_mfi"]),
                first_valid(out["rwma"]), first_valid(out["Band"])) == (14, 13, 14, 38, 49)


def test_output_keys_dtypes_copies_and_lengths():
    b = random_bars(300, 18)
    copies = [x.copy() for x in b]
    out = RMI.rmi(*b)
    assert tuple(out) == RMI.KEYS and len(RMI.KEYS) == 28
    assert set(RMI.KEYS) == set(RMI.FLOAT_KEYS) | set(RMI.BOOL_KEYS) and not set(RMI.FLOAT_KEYS) & set(RMI.BOOL_KEYS)
    for k, val in out.items():
        assert isinstance(val, np.ndarray) and val.shape == (300,), k
        assert val.dtype == (np.bool_ if k in RMI.BOOL_KEYS else np.float64), k
    assert all(np.array_equal(a, c) for a, c in zip(b, copies))              # inputs left alone
    assert outputs_equal(RMI.rmi(*[list(x) for x in b]), out)                # lists are fine
    assert outputs_equal(RMI.rmi(b[0] * 0 + 7.0, *b[1:]), out)               # the open is not read
    for n in (0, 1, 2, 13, 14, 15, 19, 29, 38, 49, 50):
        tiny = RMI.rmi(*[x[:n] for x in b])
        assert all(len(val) == n for val in tiny.values())
        assert outputs_equal(tiny, out, n)
    arrays = list(out.values())                                              # outputs are fresh, unshared arrays
    assert not any(np.shares_memory(a, x) for a in arrays for x in b)
    assert not any(np.shares_memory(arrays[i], arrays[j]) for i in range(len(arrays)) for j in range(i))


def test_input_validation():
    b = random_bars(100, 19)
    with pytest.raises(ValueError, match="volume is required"):
        RMI.rmi(*b[:4])
    with pytest.raises(ValueError):
        RMI.rmi(b[0], b[1], b[2], b[3][:-1], b[4])
    with pytest.raises(ValueError):
        RMI.rmi(*b[:4], b[4][:-1])
    for i in range(5):
        for bad in (NAN, math.inf):
            x = [y.copy() for y in b]
            x[i][50] = bad
            with pytest.raises(ValueError):
                RMI.rmi(*x)
    x = [y.copy() for y in b]
    x[4][7] = -1.0
    with pytest.raises(ValueError, match="negative volume"):
        RMI.rmi(*x)
    with pytest.raises(ValueError):
        RMI.rmi(*[np.vstack([y, y]) for y in b])
    for kw in ({"length": 0}, {"length": 2.5}, {"length": True}, {"length": "14"}, {"momentum": 0},
               {"momentum": 1.5}, {"rma_seed": "ema"}, {"rsi_formula": "rsi"}, {"mfi_div0": "zero"},
               {"buy_prev_strict": 1}, {"buy_prev_strict": "yes"}, {"sell_test": "crossunder"},
               {"ema_seed": "SMA"}, {"range_ma": "weighted"}, {"band_delay": "atr"}, {"band_delay": None}):
        with pytest.raises(ValueError):
            RMI.rmi(*b, **kw)
    assert outputs_equal(RMI.rmi(*b, length=14.0, momentum=1.0), RMI.rmi(*b))
    assert outputs_equal(RMI.rmi(*b, buy_prev_strict=np.True_), RMI.rmi(*b))
    with pytest.raises(TypeError):
        RMI.rmi(*b, filleshow=True)                                         # display inputs are not ported
    with pytest.raises(ValueError):
        RMI.mfi([1.0, 2.0], [1.0], 2)
    with pytest.raises(ValueError):
        RMI.mfi([1.0, 2.0], [1.0, 1.0], 0)
    with pytest.raises(ValueError):
        RMI.mfi([1.0, 2.0], [1.0, 1.0], 2, div0="inf")
    with pytest.raises(ValueError):
        RMI.range_weighted_ma([1.0], [1.0, 2.0])
    with pytest.raises(ValueError):
        RMI.range_weighted_ma([1.0], [1.0], form="plain")


def test_defaults_and_readings_tables():
    """The signature's defaults are the script's inputs (L13-L15) and the readings' literal values."""
    sig = inspect.signature(RMI.rmi)
    defaults = {k: p.default for k, p in sig.parameters.items() if p.default is not inspect.Parameter.empty}
    assert defaults.pop("v") is None
    assert defaults == {**RMI.DEFAULTS, **RMI.READINGS}
    assert list(sig.parameters)[:5] == ["o", "h", "l", "c", "v"]
    assert all(sig.parameters[k].kind is inspect.Parameter.KEYWORD_ONLY for k in defaults)   # the contract: **inputs
    b = random_bars(60, 29)
    with pytest.raises(TypeError):
        RMI.rmi(*b, 14)
    for k, opts in RMI.CHOICES.items():
        assert RMI.READINGS[k] == opts[0]
    assert (RMI.EMA_LEN, RMI.ATR_LEN, RMI.ATR_FACTOR, RMI.BAND_DELAY, RMI.RANGE_LEN) == (5, 30, 0.3, 20, 20)


@pytest.mark.parametrize("opt", [{"avg_form": "halves"}, {"band_form": "times4"}, {"loss_form": "max_neg"}],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_forms_that_are_the_same_double(opt):
    """Not readings: the mean of rsi and mf (L25) as ``(rsi + mf) / 2`` or ``rsi / 2 + mf / 2`` (halving is exact), the
    band halved then times 8 or times 4 (powers of two), the loss as -min(dc, 0) or max(-dc, 0) (only the sign of a
    zero differs): every output is the same double under both forms, on every series."""
    for name in ("walk_half", "regimes"):
        b = SERIES[name]()
        assert outputs_equal(RMI.rmi(*b), PineScript(**opt).run(*b)), name


def test_mfi_on_a_source_with_leading_na():
    """``RMI.mfi`` for another script's source (AlphaTrend reads ``ta.mfi`` too): a leading na source gives na terms
    (arithmetic with na), the first bar after it counts on both sides (its change is na), and the first value is
    ``length - 1`` bars after the source's first value."""
    src = np.array([NAN, NAN, 10.0, 11.0, 12.0, 11.0, 13.0])
    vol = np.array([5.0, 5.0, 1.0, 1.0, 1.0, 2.0, 1.0])
    upper, lower, mf = RMI.mfi(src, vol, 3)
    assert first_valid(upper) == 4 and first_valid(lower) == 4 and first_valid(mf) == 4
    assert upper[4] == 12.0 + 11.0 + 10.0 and lower[4] == 10.0                     # bar 2 on both sides
    assert upper[5] == 0.0 + 12.0 + 11.0 and lower[5] == 22.0
    assert upper[6] == 13.0 + 0.0 + 12.0 and lower[6] == 22.0 and mf[6] == 100.0 - (100.0 / (1.0 + 25.0 / 22.0))


def test_zero_volume_adds_to_neither_sum():
    """An hour without a Binance kline (volume 0) adds nothing: upper / lower equal the sums without that bar; a
    window of zero volumes is 0 / 0 (NaN). The share of rising and falling hlc3 is what tick volume of a constant
    count would give."""
    b = random_bars(600, 20, zero_vol=0.3)
    out = RMI.rmi(*b)
    tp = out["tp"]
    d = tp - I.hist(tp, 1)
    with np.errstate(invalid="ignore"):
        pos = np.where(d > 0, b[4] * tp, 0.0)
        neg = np.where(d < 0, b[4] * tp, 0.0)
    pos[0] = neg[0] = b[4][0] * tp[0]
    assert same(out["upper"], I.math_sum(pos, 14)) and same(out["lower"], I.math_sum(neg, 14))
    v = b[4].copy()
    v[200:214] = 0.0
    z = RMI.rmi(*b[:4], v)
    assert z["upper"][213] == 0.0 and z["lower"][213] == 0.0 and np.isnan(z["mf"][213]) and np.isnan(z["rsi_mfi"][213])
    const = RMI.rmi(*b[:4], np.full(600, 7.0))
    with np.errstate(invalid="ignore"):
        up_share = I.math_sum(np.where(d > 0, tp, 0.0), 14)
        dn_share = I.math_sum(np.where(d < 0, tp, 0.0), 14)
    want = 100.0 - 100.0 / (1.0 + up_share / dn_share)
    assert np.allclose(const["mf"][14:], want[14:], rtol=1e-12, atol=1e-10)


# ───────────────────────────── 3. the port against the transcription ─────────────────────────────

@pytest.mark.parametrize("name", sorted(SERIES))
def test_port_equals_the_transcription_with_the_defaults(name):
    """Every output, bit for bit, on random walks (fine, 0.5 and 0.01 grids, zero volumes) and regime series."""
    b = SERIES[name]()
    port, ref = RMI.rmi(*b), PineScript().run(*b)
    assert outputs_equal(port, ref), diff_keys(port, ref)
    assert len(signals(port)) > 10


READING_CASES = [
    {"momentum": 3}, {"rma_seed": "first"}, {"rsi_formula": "pine_rsi"}, {"mfi_div0": "na"},
    {"buy_prev_strict": False}, {"sell_test": "cross"}, {"ema_seed": "sma"}, {"range_ma": "simple"},
    {"band_delay": "close"}, {"band_delay": "none"},
    {"momentum": 2, "rma_seed": "first", "rsi_formula": "pine_rsi", "mfi_div0": "na", "buy_prev_strict": False,
     "sell_test": "cross", "ema_seed": "sma", "range_ma": "simple", "band_delay": "close"},
    {"osc": "rsi"},
    {"osc": "rsi", "momentum": 2, "rma_seed": "first", "rsi_formula": "pine_rsi", "mfi_div0": "na",
     "buy_prev_strict": False, "sell_test": "cross", "ema_seed": "sma", "range_ma": "simple", "band_delay": "close"},
]


@pytest.mark.parametrize("kw", READING_CASES, ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_port_equals_the_transcription_under_every_reading(kw):
    for b in (regime_bars(2500, 21), random_bars(2500, 22, grid=0.5, vol=0.5)):
        port, ref = RMI.rmi(*b, **kw), PineScript(**kw).run(*b)
        assert outputs_equal(port, ref), (kw, diff_keys(port, ref))


@pytest.mark.parametrize("kw", [{"length": 1}, {"length": 2}, {"length": 5}, {"length": 30},
                                {"pmom": 55, "nmom": 45}, {"pmom": 80, "nmom": 20}, {"pmom": 20, "nmom": 40},
                                {"pmom": -5, "nmom": 101}, {"length": 3, "pmom": 50, "nmom": 50}],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_port_equals_the_transcription_with_other_inputs(kw):
    b = regime_bars(2500, 23)
    port, ref = RMI.rmi(*b, **kw), PineScript(**kw).run(*b)
    assert outputs_equal(port, ref), (kw, diff_keys(port, ref))


def test_every_reading_changes_something_somewhere():
    """No keyword is dead: each reading moves the keys of its step on the regime series, or, where it needs a
    degenerate stretch or an exact tie, on the bars of its trap test. The display readings move only display keys
    (the simple mean its own weight and sums too, the close-term delay ``m`` too, where the delayed close term is the
    smaller); the warm-up readings move the warm-up only; the RSI line (``osc="rsi"``) moves the line, the events,
    the state and the plotted line that follows the state, and nothing else."""
    b = regime_bars(4000, 24)
    base = RMI.rmi(*b)
    display = {"Band", "rwma", "RWMA", "max", "min"}
    cf = np.concatenate((np.full(30, 100.0), 100.0 + np.arange(1.0, 31.0)))          # a flat start, then a rise;
    sw = 0.5 * np.sin(np.arange(60.0))                                              # hlc3 moves, so the MFI exists
    flat = [np.concatenate((cf[:1], cf[:-1])), cf + 1.0 + sw, cf - 1.0 + sw, cf, np.full(60, 100.0)]
    tie = bars([100.0, 124.0, 123.0, 131.0, 131.5, 132.0], v=[1000.0, 1107.0, 1984.0, 2000.0, 2000.0, 2000.0])
    # the crossing SELL moves n_mom on the regime series but no SELL there (its first bar below 30 with a falling
    # EMA is the crossing bar each time); on trap 7's falling closes it removes the only SELL
    falling = bars(200.0 - np.arange(80.0))
    cases = [  # (keywords, bars, the keys that must move, the keys allowed to move (None: any), signals move)
        ({"momentum": 3}, b, {"dc", "up", "down", "rsi", "rsi_mfi"}, None, True),
        ({"rma_seed": "first"}, b, {"up", "down", "rsi", "rsi_mfi"}, None, False),
        ({"rsi_formula": "pine_rsi"}, flat, {"rsi", "rsi_mfi"}, None, False),
        ({"mfi_div0": "na"}, b, {"mf", "rsi_mfi"}, None, False),
        ({"length": 2, "buy_prev_strict": False}, tie, {"p_mom", "positive", "BUY"}, None, True),
        ({"sell_test": "cross"}, b, {"n_mom"}, None, False),
        ({"sell_test": "cross"}, falling, {"n_mom", "negative", "SELL", "RWMA", "max", "min"}, None, True),
        ({"ema_seed": "sma"}, b, {"e", "de"}, None, False),
        ({"range_ma": "simple"}, b, {"weight", "num", "tw", "rwma", "RWMA", "max", "min"},
         display | {"weight", "num", "tw"}, False),
        ({"band_delay": "close"}, b, {"Band", "RWMA", "max", "min"}, display | {"m"}, False),
        ({"band_delay": "none"}, b, {"Band", "RWMA", "max", "min"}, display, False),
        ({"osc": "rsi"}, b, set(OSC_KEYS), set(OSC_KEYS), True),
    ]
    for kw, bb, must, allowed, moves_signals in cases:
        ref = RMI.rmi(*bb, **({"length": 2} if "buy_prev_strict" in kw else {}))
        alt = RMI.rmi(*bb, **kw)
        changed = set(diff_keys(ref, alt))
        assert must <= changed, (kw, changed)
        assert allowed is None or changed <= allowed, (kw, changed)
        if moves_signals:
            assert signals(alt) != signals(ref), kw
    for kw in ({"rma_seed": "first"}, {"ema_seed": "sma"}):          # the warm-up readings: same signals after it
        alt = RMI.rmi(*b, **kw)
        assert np.array_equal(alt["BUY"][600:], base["BUY"][600:]) and np.array_equal(alt["SELL"][600:],
                                                                                        base["SELL"][600:]), kw
    # mfi_div0 needs 14 bars without a falling hlc3: the regime series has such windows
    z = base["lower"] == 0.0
    assert z.any() and (base["upper"][z] > 0.0).all() and np.all(base["mf"][z] == 100.0)
    assert np.isnan(RMI.rmi(*b, mfi_div0="na")["mf"][z]).all()


# ───────────────────────────── 4. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("name", ["walk", "walk_half", "regimes"])
def test_outputs_to_t_do_not_change_when_the_bars_after_t_are_removed(name):
    b = SERIES[name]()
    full = RMI.rmi(*b)
    sig = [t for t, _ in signals(full)]
    cuts = [0, 1, 13, 14, 15, 19, 29, 38, 49, 50, 777, len(b[3]) - 1, sig[0], sig[0] + 1, sig[5], sig[-1]]
    for T in cuts:
        part = RMI.rmi(*[x[:T + 1] for x in b])
        assert outputs_equal(part, full, T + 1), T
    for kw in ({"ema_seed": "sma"}, {"rma_seed": "first"}, {"band_delay": "none"}):
        full_kw = RMI.rmi(*b, **kw)
        part = RMI.rmi(*[x[:sig[3] + 1] for x in b], **kw)
        assert outputs_equal(part, full_kw, sig[3] + 1), kw


def test_every_short_series():
    b = regime_bars(70, 25)
    full = RMI.rmi(*b)
    for n in range(0, 71):
        assert outputs_equal(RMI.rmi(*[x[:n] for x in b]), full, n), n


# ───────────────────────────── 5. third opinions ─────────────────────────────

@pytest.mark.parametrize("length", [2, 14, 30])
def test_study_1_helpers_bit_for_bit(length):
    """rsi = ``tradeiq_ind.rsi`` (the house ta.rsi, its losses as ``max(-dc, 0)``); e = ``ema``; ATR30 = ``atr``;
    the money-flow sums and S = ``math_sum`` (which refuses an interior na, so only where none is possible)."""
    b = random_bars(3000, 26, grid=0.5)
    out = RMI.rmi(*b, length=length)
    c = b[3]
    assert same(out["rsi"], I.rsi(c, length)) and same(out["e"], I.ema(c, 5))
    assert same(out["ATR30"], I.atr(b[1], b[2], c, 30)) and same(out["S"], I.math_sum(b[1] - b[2], 20))
    d = out["tp"] - I.hist(out["tp"], 1)
    with np.errstate(invalid="ignore"):
        pos = b[4] * np.where(d <= 0.0, 0.0, out["tp"])
        neg = b[4] * np.where(d >= 0.0, 0.0, out["tp"])
    assert same(out["upper"], I.math_sum(pos, length)) and same(out["lower"], I.math_sum(neg, length))
    assert same(RMI._sum(pos, length), I.math_sum(pos, length))


def test_external_wilder_rsi_agrees_to_rounding():
    """``external.wilder_rsi`` updates as (v (n - 1) + x) / n and gives 50 when both averages are 0: on a random walk
    it agrees with the port's rsi to 1e-9 (another order of the same arithmetic)."""
    b = random_bars(5000, 27)
    out = RMI.rmi(*b)
    w = X.wilder_rsi(b[3], 14)
    assert first_valid(w) == 14 and np.allclose(out["rsi"][14:], w[14:], rtol=0, atol=1e-9)


def test_the_mfi_and_the_range_average_in_exact_arithmetic():
    """``upper`` / ``lower`` / ``mf`` and ``rwma`` against exact rational arithmetic of the same definitions (the
    floats as given): equal to 1e-12 relative on sampled bars."""
    b = random_bars(400, 28)
    out = RMI.rmi(*b)
    h, l, c, v = (np.asarray(x) for x in b[1:])
    tp = [(Fraction(h[t]) + Fraction(l[t]) + Fraction(c[t])) / 3 for t in range(len(c))]
    ftp = out["tp"]
    for t in (13, 14, 50, 151, 399):
        up = dn = Fraction(0)
        for j in range(t - 13, t + 1):
            dj = NAN if j == 0 else ftp[j] - ftp[j - 1]
            term = Fraction(v[j]) * Fraction(ftp[j])
            if not dj <= 0:
                up += term
            if not dj >= 0:
                dn += term
        assert abs(out["upper"][t] - float(up)) <= 1e-12 * float(up)
        assert abs(out["lower"][t] - float(dn)) <= 1e-12 * float(dn)
        assert abs(out["mf"][t] - (100.0 if dn == 0 else float(100 - 100 / (1 + up / dn)))) < 1e-10
        assert abs(ftp[t] - float(tp[t])) <= 1e-15 * float(tp[t])
    rng = (np.asarray(b[1]) - np.asarray(b[2])).tolist()
    for t in (38, 120, 399):
        S = {j: sum(Fraction(rng[i]) for i in range(j - 19, j + 1)) for j in range(t - 19, t + 1)}
        w = {j: Fraction(rng[j]) / S[j] for j in S}
        want = sum(Fraction(c[j]) * w[j] for j in w) / sum(w.values())
        assert abs(out["rwma"][t] - float(want)) < 1e-12 * float(want)


# ───────────────────────────── 6. the RSI-only line (osc="rsi", PREREG 6.3's RMI-R) ─────────────────────────────

def hand_bars(c, v=None, wide=None):
    """Hand bars for ``length`` 2: ``bars`` (high / low = close +- 0.5, so hlc3 is the close; volume 100 unless
    given), except the bars of ``wide``, {bar: (high, low)}, whose hlc3 their high and low move away from the close."""
    o, h, l, c, vol = bars(c, v=v)
    for t, (hi, lo) in (wide or {}).items():
        h[t], l[t] = hi, lo
    return [o, h, l, c, vol]


def test_osc_rsi_hand_the_buy_reads_the_rsi():
    """Two hand cases (length 2: Wilder's alpha 1/2, the RSI's first value on bar 2) where only one line crosses 66.

    A. Closes 100, 98, 99, 103 (changes -2, +1, +4), hlc3 = close, volumes 100, 1, 1000, 100. The RSI: bar 2 up =
    1/2 + 0/2 = 0.5, down = 0/2 + 2/2 = 1, rsi = 100 - 100/1.5 = 33.33; bar 3 up = 4/2 + 0.5/2 = 2.25, down = 0/2 +
    1/2 = 0.5, rsi = 100 - 100/5.5 = 81.82: from below 66 to above it, above 30, and the EMA rises (de = +1.26), so
    the RSI line BUYs on bar 3. The MFI of bar 2 (bars 1-2): upper = 1000 x 99, lower = 1 x 98, mf = 100 - 100/(1 +
    99000/98) = 99.90, so the script's mean is 66.62 on bar 2, already above 66: no BUY on the script's line.
    B. Closes 100, 98, 99, 100 (changes -2, +1, +1), volume 100. The RSI: 33.33 on bar 2; up = 1/2 + 0.5/2 = 0.75,
    down = 0/2 + 1/2 = 0.5, rsi = 100 - 100/2.5 = 60.0 exactly on bar 3: below 66, no BUY on the RSI line. The MFI:
    bar 2 upper = 9900, lower = 9800, mf = 50.25, the mean 41.79; bar 3 lower = 0 < upper (both hlc3 rose), mf = 100
    and the mean (60 + 100) / 2 = 80.0 exactly: the script's line BUYs on bar 3 (the EMA rises, de = +0.26)."""
    a = hand_bars([100.0, 98.0, 99.0, 103.0], v=[100.0, 1.0, 1000.0, 100.0])
    mean, line = RMI.rmi(*a, length=2), RMI.rmi(*a, length=2, osc="rsi")
    assert same(line["up"], [NAN, NAN, 0.5, 2.25]) and same(line["down"], [NAN, NAN, 1.0, 0.5])
    assert same(line["rsi_mfi"], [NAN, NAN, 100 - 100 / 1.5, 100 - 100 / 5.5]) and same(line["rsi_mfi"], line["rsi"])
    assert (mean["upper"][2], mean["lower"][2]) == (99000.0, 98.0) and mean["mf"][2] == 100 - 100 / (1 + 99000 / 98)
    assert mean["rsi_mfi"][2] == (line["rsi"][2] + mean["mf"][2]) / 2 and 66.6 < mean["rsi_mfi"][2] < 66.7
    assert line["de"][3] > 0 and same(line["mf"], mean["mf"]) and same(line["rsi"], mean["rsi"])
    assert signals(line) == [(3, "BUY")] and signals(mean) == []
    b = hand_bars([100.0, 98.0, 99.0, 100.0])
    mean, line = RMI.rmi(*b, length=2), RMI.rmi(*b, length=2, osc="rsi")
    assert (line["up"][3], line["down"][3], line["rsi"][3]) == (0.75, 0.5, 60.0) and same(line["rsi_mfi"], line["rsi"])
    assert (mean["upper"][2], mean["lower"][2], mean["lower"][3], mean["mf"][3]) == (9900.0, 9800.0, 0.0, 100.0)
    assert mean["rsi_mfi"][3] == 80.0 and mean["rsi_mfi"][2] < 66 and mean["de"][3] > 0
    assert signals(mean) == [(3, "BUY")] and signals(line) == []


def test_osc_rsi_hand_the_sell_reads_the_rsi():
    """Two hand cases (length 2) where only one line is below 30 while the EMA falls.

    A. Closes 100, 102, 101, 97 (changes +2, -1, -4); bar 2's high and low are 105.5 and 100.5, so its hlc3 is
    307 / 3 = 102.33, above bar 1's 102 although its close fell; volumes 100, 100, 1000, 1. The RSI: bar 2 up = 0/2 +
    2/2 = 1, down = 1/2 + 0/2 = 0.5, rsi = 100 - 100/3 = 66.67; bar 3 up = 0/2 + 1/2 = 0.5, down = 4/2 + 0.5/2 =
    2.25, rsi = 100 - 100/(1 + 0.5/2.25) = 18.18, below 30 while the EMA falls (de = -1.26): the RSI line SELLs on bar
    3. The MFI of bar 3 (bars 2-3): upper = 1000 x 102.33, lower = 1 x 97, mf = 99.91, so the mean is 59.04: no SELL
    on the script's line.
    B. Closes 100, 98, 99 (changes -2, +1); bar 2's high and low are 99.5 and 95.5, so its hlc3 is 294 / 3 = 98.0,
    bar 1's exactly (a zero change adds to neither flow); volume 100. The RSI on bar 2 is 33.33, not below 30. The
    MFI of bar 2: upper = 0, lower = 9800, mf = 100 - 100/1 = 0.0, the mean 16.67: with the EMA falling (de = -0.11)
    the script's line SELLs on bar 2; the RSI line does not."""
    a = hand_bars([100.0, 102.0, 101.0, 97.0], v=[100.0, 100.0, 1000.0, 1.0], wide={2: (105.5, 100.5)})
    mean, line = RMI.rmi(*a, length=2), RMI.rmi(*a, length=2, osc="rsi")
    assert line["tp"][2] == 307.0 / 3 and line["tp"][1] == 102.0
    assert same(line["up"], [NAN, NAN, 1.0, 0.5]) and same(line["down"], [NAN, NAN, 0.5, 2.25])
    assert same(line["rsi_mfi"], [NAN, NAN, 100 - 100 / 3.0, 100 - 100 / (1 + 0.5 / 2.25)])
    assert same(line["rsi_mfi"], line["rsi"]) and line["rsi"][3] < 30 and line["de"][3] < 0
    assert (mean["upper"][3], mean["lower"][3]) == (1000.0 * (307.0 / 3), 97.0) and 59.0 < mean["rsi_mfi"][3] < 59.1
    assert signals(line) == [(3, "SELL")] and signals(mean) == []
    b = hand_bars([100.0, 98.0, 99.0], wide={2: (99.5, 95.5)})
    mean, line = RMI.rmi(*b, length=2), RMI.rmi(*b, length=2, osc="rsi")
    assert line["tp"][2] == 98.0 and line["rsi"][2] == 100 - 100 / 1.5 and same(line["rsi_mfi"], line["rsi"])
    assert (mean["upper"][2], mean["lower"][2], mean["mf"][2]) == (0.0, 9800.0, 0.0)
    assert mean["rsi_mfi"][2] == (100 - 100 / 1.5) / 2 < 30 and mean["de"][2] < 0
    assert signals(mean) == [(2, "SELL")] and signals(line) == []


def test_osc_rsi_ties_at_the_levels_are_strict():
    """The RSI exactly on a level (length 2, hlc3 = close; up / down = 33/17 gives 66.0 and 3/7 gives 30.0 exactly in
    L23's arithmetic). Closes 200, 166, 168, 200, 210 (changes -34, +2, +32, +10): up = 1, 16.5, 13.25 and down = 17,
    8.5, 4.25 on bars 2-4, so the RSI is 5.56, exactly 66.0, then 75.71. The RSI line SELLs on bar 2 (the EMA falls);
    it does not BUY on bar 3 (66 > 66 is false) nor on bar 4 (the previous value: 66 < 66 is false); with
    ``buy_prev_strict=False`` it BUYs on bar 4 and still not on bar 3. The script's mean crosses 66 on bar 3 (27.93 to
    83.0) and BUYs there. Closes 100, 103, 96, 95 (changes +3, -7, -1): up = 1.5, 0.75 and down = 3.5, 2.25 on bars
    2-3, so the RSI is exactly 30.0 on bar 2, where the EMA falls: no SELL (30 < 30 is false); exactly 25.0 on bar 3:
    the SELL, under the level test and under ``sell_test="cross"`` (the previous value, 30.0, is at or above 30)."""
    b = bars([200.0, 166.0, 168.0, 200.0, 210.0])
    line = RMI.rmi(*b, length=2, osc="rsi")
    assert same(line["up"], [NAN, NAN, 1.0, 16.5, 13.25]) and same(line["down"], [NAN, NAN, 17.0, 8.5, 4.25])
    assert line["rsi_mfi"][3] == 66.0 and line["rsi_mfi"][4] > 66 and line["de"][3] > 0 and line["de"][4] > 0
    assert line["rsi_mfi"][2] < 30 and line["de"][2] < 0
    assert signals(line) == [(2, "SELL")] and not line["p_mom"].any()
    le = RMI.rmi(*b, length=2, osc="rsi", buy_prev_strict=False)
    assert signals(le) == [(2, "SELL"), (4, "BUY")] and np.flatnonzero(le["p_mom"]).tolist() == [4]
    mean = RMI.rmi(*b, length=2)
    assert mean["rsi_mfi"][3] == 83.0 and signals(mean) == [(2, "SELL"), (3, "BUY")]
    s = bars([100.0, 103.0, 96.0, 95.0])
    line = RMI.rmi(*s, length=2, osc="rsi")
    assert same(line["up"], [NAN, NAN, 1.5, 0.75]) and same(line["down"], [NAN, NAN, 3.5, 2.25])
    assert (line["rsi_mfi"][2], line["rsi_mfi"][3]) == (30.0, 25.0) and line["de"][2] < 0 and line["de"][3] < 0
    assert np.flatnonzero(line["n_mom"]).tolist() == [3] and signals(line) == [(3, "SELL")]
    cross = RMI.rmi(*s, length=2, osc="rsi", sell_test="cross")
    assert np.flatnonzero(cross["n_mom"]).tolist() == [3] and signals(cross) == [(3, "SELL")]


@pytest.mark.parametrize("name", sorted(SERIES))
def test_osc_rsi_is_the_rsi_in_place_of_the_mean_and_nothing_else(name):
    """``osc="rsi"`` puts the RSI where L31-L36 read L25's mean, and changes nothing else: the key ``rsi_mfi`` is
    ``rsi`` bit for bit; every key outside ``OSC_KEYS`` is the script's (the MFI's three included); the events are
    ``RMI.events`` of the RSI and ``de`` with the same levels and tests; the plotted line follows the new state (L70,
    L81-L82). Alone and composed with the other readings and inputs. The reading is not dead: it moves signals on
    every series."""
    b = SERIES[name]()
    for kw in ({}, {"sell_test": "cross"}, {"buy_prev_strict": False, "ema_seed": "sma"},
               {"momentum": 3, "rma_seed": "first"}, {"rsi_formula": "pine_rsi", "mfi_div0": "na"},
               {"range_ma": "simple", "band_delay": "close"}, {"length": 9, "pmom": 60, "nmom": 40}):
        mean, line = RMI.rmi(*b, **kw), RMI.rmi(*b, osc="rsi", **kw)
        assert same(line["rsi_mfi"], line["rsi"]), kw
        assert outputs_equal(line, mean, keys=tuple(k for k in RMI.KEYS if k not in OSC_KEYS)), kw
        ev = RMI.events(line["rsi"], line["de"], kw.get("pmom", 66), kw.get("nmom", 30),
                        kw.get("buy_prev_strict", True), kw.get("sell_test", "level"))
        assert all(np.array_equal(line[k], ev[k]) for k in ev), kw
        pos, neg, band = line["positive"], line["negative"], line["Band"]
        assert same(line["RWMA"], np.where(pos, line["rwma"] - band, np.where(neg, line["rwma"] + band, NAN))), kw
        assert same(line["max"], line["RWMA"] + band) and same(line["min"], line["RWMA"] - band), kw
    assert signals(RMI.rmi(*b, osc="rsi")) != signals(RMI.rmi(*b))


def test_osc_rsi_composed_with_momentum_is_the_classic_rmi():
    """With ``momentum`` = M > 1 the RSI line is the classic Relative Momentum Index (no row uses it). Trap 1's hand
    case (length 2, momentum 3): closes 10, 12, 11, 15, 10, 16, 12, the 3-bar changes 5, -2, 5, -3 from bar 3, the
    line 100 - 100/3.5 = 71.43 on bar 4, 100 - 100/8.5 = 88.24 on bar 5 and 100 - 100/(1 + 1.875/1.75) = 51.72 on
    bar 6; the MFI is the script's (it does not depend on the momentum)."""
    b = bars([10.0, 12.0, 11.0, 15.0, 10.0, 16.0, 12.0])
    line = RMI.rmi(*b, length=2, momentum=3, osc="rsi")
    want = [NAN] * 4 + [100 - 100 / 3.5, 100 - 100 / 8.5, 100 - 100 / (1 + 1.875 / 1.75)]
    assert same(line["rsi_mfi"], want) and same(line["rsi"], want)
    assert same(line["mf"], RMI.rmi(*b, length=2)["mf"]) and signals(line) == []


def test_osc_rsi_reads_no_volume():
    """With ``osc="rsi"`` no event reads the volume: L24's MFI is still computed and read by nothing. On one walk every
    key but the MFI's three is the same with its volumes, a constant volume, volume 0 on every bar and volume 0 on a
    third of the bars, while the script's line and its events move with the volume. With volume 0 on every bar both
    money flows are 0 from bar 13 (0 / 0: the MFI and the mean are NaN), so the script's line has no event at all,
    and the RSI line has the same events as with volume (as on BTC's hours without a kline, PREREG 3.5 Part 3).
    ``mfi_div0="na"`` changes no RSI-line value either (where no hlc3 fell in the window the MFI is NaN instead of
    100, and nothing reads it): the na rule reaches the RSI only through L23's division, under
    ``rsi_formula="pine_rsi"`` (on rising closes down = 0 < up: the line is 100 in IEEE and NaN under the na rule)."""
    o, h, l, c, v = random_bars(3000, 31)
    n = len(c)
    vols = {"walk": v, "const": np.full(n, 7.0), "zero": np.zeros(n), "third": np.where(np.arange(n) % 3 == 0, 0.0, v)}
    not_l24 = tuple(k for k in RMI.KEYS if k not in ("upper", "lower", "mf"))
    ref = RMI.rmi(o, h, l, c, v, osc="rsi")
    means = {}
    for name, vol in vols.items():
        out = RMI.rmi(o, h, l, c, vol, osc="rsi")
        means[name] = RMI.rmi(o, h, l, c, vol)
        assert outputs_equal(out, ref, keys=not_l24), name
        assert outputs_equal(out, means[name], keys=("upper", "lower", "mf")), name      # L24 is the script's
    assert len({tuple(signals(m)) for m in means.values()}) == 4 and len(signals(ref)) > 10
    zero = means["zero"]
    assert np.all(zero["upper"][13:] == 0.0) and np.all(zero["lower"][13:] == 0.0)
    assert np.isnan(zero["mf"]).all() and np.isnan(zero["rsi_mfi"]).all() and signals(zero) == []
    # the na division: the regime series has windows with lower = 0 < upper
    b = regime_bars(4000, 24)
    ieee, na = RMI.rmi(*b, osc="rsi"), RMI.rmi(*b, osc="rsi", mfi_div0="na")
    z = ieee["lower"] == 0.0
    assert z.any() and np.all(ieee["mf"][z] == 100.0) and np.isnan(na["mf"][z]).all()
    assert diff_keys(ieee, na) == ["mf"]
    assert {"mf", "rsi_mfi"} <= set(diff_keys(RMI.rmi(*b), RMI.rmi(*b, mfi_div0="na")))   # the script's mean moves
    rise = bars(1000.0 + np.arange(40.0))
    p_ieee = RMI.rmi(*rise, osc="rsi", rsi_formula="pine_rsi")
    p_na = RMI.rmi(*rise, osc="rsi", rsi_formula="pine_rsi", mfi_div0="na")
    assert np.all(p_ieee["rsi_mfi"][14:] == 100.0) and np.isnan(p_na["rsi_mfi"]).all()


def test_osc_rsi_warm_up_the_line_starts_with_the_rsi():
    """The line exists from the RSI's first value. On closes falling by 1 from 200 (trap 7's bars), with the SMA seed,
    both lines start on bar 14, where both are 0 (no gain: rsi 0; no rising hlc3 in bars 1-14: mf 0) and the EMA
    falls: both SELL on bar 14. With ``rma_seed="first"`` the RSI exists from bar 1 (up = 0, down = 1: rsi 0): the RSI
    line SELLs on bar 1, the first bar where any event can be (``de`` is na on bar 0), while the mean waits for the
    MFI's first value (bar 13: bar 0's money flow counts on both sides, so mf[13] = 100 - 100 / (1 + 20000 / 270900)
    is above 0, but the mean is below 30) and SELLs on bar 13."""
    b = bars(200.0 - np.arange(40.0))
    mean, line = RMI.rmi(*b), RMI.rmi(*b, osc="rsi")
    assert first_valid(line["rsi_mfi"]) == first_valid(mean["rsi_mfi"]) == 14
    assert line["rsi_mfi"][14] == mean["rsi_mfi"][14] == 0.0
    assert signals(line) == signals(mean) == [(14, "SELL")]
    mean, line = RMI.rmi(*b, rma_seed="first"), RMI.rmi(*b, rma_seed="first", osc="rsi")
    assert first_valid(line["rsi_mfi"]) == 1 and line["rsi_mfi"][1] == 0.0
    assert (line["up"][1], line["down"][1]) == (0.0, 1.0) and line["de"][1] < 0
    assert first_valid(mean["rsi_mfi"]) == 13 and mean["mf"][13] == 100 - 100 / (1 + 20000 / 270900)
    assert signals(line) == [(1, "SELL")] and signals(mean) == [(13, "SELL")]


@pytest.mark.parametrize("kw", [{"osc": "rsi"}, {"osc": "rsi", "rma_seed": "first"}],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_osc_rsi_every_short_series(kw):
    """Every length from 0 to 70 bars gives the full series' outputs cut there, around the RSI's first value (bar 14;
    bar 1 with the first-value seed) and the first events included."""
    b = regime_bars(70, 25)
    full = RMI.rmi(*b, **kw)
    assert signals(full)
    for n in range(0, 71):
        assert outputs_equal(RMI.rmi(*[x[:n] for x in b], **kw), full, n), n


@pytest.mark.parametrize("name", ["walk", "walk_half", "regimes"])
def test_osc_rsi_truncation_invariance(name):
    """The outputs up to bar T do not change when the bars after T are removed, with the RSI line alone and composed
    with the warm-up readings or with the other tests of traps 6 and 7: at the warm-up bars, at signals and around
    them, and at the last bar."""
    b = SERIES[name]()
    for kw in ({"osc": "rsi"}, {"osc": "rsi", "rma_seed": "first", "ema_seed": "sma"},
               {"osc": "rsi", "sell_test": "cross", "buy_prev_strict": False}):
        full = RMI.rmi(*b, **kw)
        sig = [t for t, _ in signals(full)]
        cuts = sorted({0, 1, 2, 13, 14, 15, 49, 50, 777, len(b[3]) - 1, sig[0], sig[0] + 1, sig[len(sig) // 2],
                       sig[-1]})
        for T in cuts:
            assert outputs_equal(RMI.rmi(*[x[:T + 1] for x in b], **kw), full, T + 1), (kw, T)


def test_osc_rsi_leaves_the_inputs_alone_and_returns_fresh_arrays():
    """The contract's outputs under ``osc="rsi"``: the keys in order, their dtypes and lengths; the inputs unchanged; no
    output shares memory with an input or with another output (``rsi_mfi`` is a copy of ``rsi``, not the same array:
    a write into one leaves the other alone); lists are fine; the open is not read."""
    b = random_bars(300, 32)
    copies = [x.copy() for x in b]
    out = RMI.rmi(*b, osc="rsi")
    assert tuple(out) == RMI.KEYS and all(np.array_equal(a, x) for a, x in zip(b, copies))
    for k, val in out.items():
        assert isinstance(val, np.ndarray) and val.shape == (300,), k
        assert val.dtype == (np.bool_ if k in RMI.BOOL_KEYS else np.float64), k
    arrays = list(out.values())
    assert not any(np.shares_memory(a, x) for a in arrays for x in b)
    assert not any(np.shares_memory(arrays[i], arrays[j]) for i in range(len(arrays)) for j in range(i))
    assert same(out["rsi_mfi"], out["rsi"])
    rsi = out["rsi"].copy()
    out["rsi_mfi"][100] = -1.0
    assert same(out["rsi"], rsi)
    assert outputs_equal(RMI.rmi(*[list(x) for x in b], osc="rsi"), RMI.rmi(*b, osc="rsi"))
    assert outputs_equal(RMI.rmi(b[0] * 0 + 7.0, *b[1:], osc="rsi"), RMI.rmi(*b, osc="rsi"))


def test_osc_validation():
    """``osc`` is one of ``CHOICES["osc"]`` (the default "rsi_mfi" first), keyword-only; anything else is refused; the
    volume is required under both lines (L24 still computes the MFI)."""
    b = random_bars(100, 33)
    assert RMI.READINGS["osc"] == "rsi_mfi" and RMI.CHOICES["osc"] == ("rsi_mfi", "rsi")
    assert inspect.signature(RMI.rmi).parameters["osc"].kind is inspect.Parameter.KEYWORD_ONLY
    for bad in ("mfi", "RSI", "rsi ", "", "rsi_mfi_avg", None, True, 1, ("rsi",)):
        with pytest.raises(ValueError):
            RMI.rmi(*b, osc=bad)
    with pytest.raises(ValueError, match="volume is required"):
        RMI.rmi(*b[:4], osc="rsi")
    assert outputs_equal(RMI.rmi(*b, osc="rsi_mfi"), RMI.rmi(*b))
    assert not outputs_equal(RMI.rmi(*b, osc="rsi"), RMI.rmi(*b), keys=("rsi_mfi",))
