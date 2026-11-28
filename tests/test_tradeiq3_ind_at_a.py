"""
Port A of AlphaTrend (``backtesting/research/tradeiq3_ind_at.py``): its own tests, on synthetic bars only.

1. One test per trap of the specification (``backtest_results/tradeiq_supertrend/survey/spec_alphatrend.md`` section
   9, traps 1-21), named after it, on hand-made bars whose values are worked out in the docstrings. Where exact values
   are needed the prices are integers or halves and ``ap`` is 4, so every true range, ATR, level and flow is exact and
   can be written down. "Steered" bars carry the volume 8**t: each bar's own flow then outweighs the rest of its MFI
   window (their weights add up to less than 1/7 of it), so from bar ap - 1 on the mode of bar t is up exactly when
   hlc3 rose on t, and the paths choose their modes bar by bar. Each test also runs the wrong reading on the same bars
   and checks that it answers differently: through the port's reading keyword, or, for the misreadings that are not
   readings of the script (a fused multiply-add, rounding to 2 decimals, the previous bar's candidate or L14's 0.0 read
   as the line's previous value, the MFI fed ``src``), through ``PineScript``, a plain-Python bar-by-bar
   transcription of the script's computing lines with its own true range, SMA, RMA, sums, MFI, RSI, crosses and one
   counter per ``ta.barssince`` call site.
2. The specification's hand tests (section 10): 1-3, 7 and 8 have their own tests (``test_hand01`` .. ``03``, ``07``,
   ``08``, with the default ``ap`` 14 where the specification names bars); 4, 5 and 6 are in traps 12, 15 and 16. The
   closed forms of the label filter and of the Confirmed alarm (steps 9-10), brute-forced on 3,000 random raw-signal
   sequences as the specification did; the warm-up (first values) for several lengths, both bar-0 true ranges, both
   ATRs and both switches; the sources; the event structure; outputs, dtypes, copies and input validation.
3. The port against the transcription, bit for bit with NaN on the same bars, on random walks with fine and coarse
   price grids (exact ties), trending / flat / frozen stretches with gaps (zero true ranges, unchanged hlc3, MFI windows
   without flow, closes on the line), volumes with zeros, integer and constant volumes, ap 1-30, coeff -1 to 2.5, both
   switches, every source and every reading alone and composed.
4. Truncation invariance: the outputs up to bar T do not change when the bars after T are removed.
5. Third opinions: study 1's verified helpers (``tradeiq_ind.sma`` / ``rma`` / ``atr`` / ``rsi`` / ``math_sum`` and
   the three crosses), bit for bit.

Line numbers L are those of the plain-text copy of the owner's script (L1-L56). No market data is loaded.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
import pytest

from backtesting.research import tradeiq3_ind_at as AT
from backtesting.research import tradeiq_ind as I

NAN = math.nan
NA = AT.NA_INT


def same(a, b) -> bool:
    """Equal values (bit for bit up to the sign of zero), NaN where the other is NaN, same shape."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def outputs_equal(x, y, upto=None) -> bool:
    """Every key of the contract equal (floats bit for bit, NaN to NaN; ints / bools / int8 exactly, same dtype), on
    bars [0, upto)."""
    for k in AT.KEYS:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if upto is not None:
            a, b = a[:upto], b[:upto]
        if k in AT.FLOAT_KEYS:
            if not same(a, b):
                return False
        elif not (a.dtype == b.dtype and np.array_equal(a, b)):
            return False
    return True


def ev(x):
    """The bars where a bool series is True."""
    return np.flatnonzero(x).tolist()


# ───────────────────────────── the transcription (the script, bar by bar) ─────────────────────────────

def _sma(xs, n):
    """``pine_sma`` at the last element of ``xs``: na with fewer than n values or an na in the window, else ``sum :=
    sum + x[i] / n`` for i = 0 (this bar) .. n - 1."""
    if len(xs) < n:
        return NAN
    s = 0.0
    for i in range(n):
        x = xs[-1 - i]
        if x != x:
            return NAN
        s = s + x / n
    return s


def _msum(xs, n):
    """``math.sum`` at the last element: na with fewer than n values or an na in the window, else ``s = s + x[i]``
    for i = 0 (this bar) .. n - 1, from 0."""
    if len(xs) < n:
        return NAN
    s = 0.0
    for i in range(n):
        x = xs[-1 - i]
        if x != x:
            return NAN
        s = s + x
    return s


class Running:
    """A running sum over n values (the readings ``sma_order`` / ``sum_order="running"``): na until the first full
    window of non-na values, which is added oldest first; then ``(s + x) - x[t - n]``."""

    def __init__(self, n):
        self.n, self.xs, self.s = n, [], None

    def push(self, x):
        self.xs.append(x)
        if self.s is None:
            last = self.xs[-self.n:]
            if len(last) < self.n or any(v != v for v in last):
                return NAN
            s = 0.0
            for v in last:
                s = s + v
            self.s = s
        else:
            self.s = (self.s + x) - self.xs[-1 - self.n]
        return self.s


def _max(a, b):
    """``math.max`` of two numbers, whatever their order: of +0.0 and -0.0 it is +0.0 (IEEE 754-2019's ``maximum``,
    the study's reading; Python's ``max`` keeps the first of two equal operands)."""
    if a == b:
        return b if math.copysign(1.0, a) < 0.0 else a
    return a if a > b else b


def _div(a, b):
    """IEEE ``a / b`` in Python floats (Python raises on a division by 0.0)."""
    if a != a or b != b:
        return NAN
    if b == 0.0:
        return NAN if a == 0.0 else math.copysign(math.inf, a) * math.copysign(1.0, b)
    return a / b


class BarsSince:
    """One ``ta.barssince`` call site (L27-L30): the bar of its latest true condition; None (na) before it."""

    def __init__(self, base, none):
        self.base, self.none, self.last = base, none, None

    def step(self, t, cond):
        if cond:
            self.last = t
        if self.last is None:
            return None if self.none == "na" else 0
        return t - self.last + self.base


def _above(x, y, ge=False):
    """A comparison of two counts, false where either is na (None)."""
    return x is not None and y is not None and ((x >= y) if ge else (x > y))


class PineScript:
    """
    The script's computing lines (L8, L12-L15, L17, L19, L23-L24, L27-L41, L45-L51) transcribed bar by bar in plain
    Python floats; ``run`` returns the contract's arrays. Keywords: the script's inputs and the port's readings (same
    names, same defaults), and four misreadings that are not readings of the script, used to show that the trap tests
    are sharp:

    * ``fused``: each candidate level rounded once, as a fused multiply-add would give it;
    * ``round2``: the candidate levels rounded to 2 decimals (``precision=2`` misread as a computation);
    * ``prev``: what L15's previous value of the line reads: ``"final"`` (Pine: the value the previous bar ended with),
      ``"candidate"`` (the previous bar's candidate level) or ``"declared"`` (L14's ``0.0``, as if the history were the
      declared value);
    * ``mfi_on_src``: the MFI fed ``src`` (its flows and their side) instead of ``hlc3``.
    """

    OPTS = dict(fused=False, round2=False, prev="final", mfi_on_src=False)

    def __init__(self, **kw):
        self.p = dict(AT.DEFAULTS)
        self.p.update(AT.READINGS)
        self.o = dict(self.OPTS)
        for k, v in kw.items():
            if k in self.o:
                self.o[k] = v
            elif k in self.p:
                self.p[k] = v
            else:
                raise TypeError(k)

    def run(self, o, h, l, c, v=None):
        o, h, l, c = ([float(x) for x in np.asarray(a, np.float64)] for a in (o, h, l, c))
        vol = None if v is None else [float(x) for x in np.asarray(v, np.float64)]
        P, S = self.p, self.o
        n, coeff = int(P["ap"]), float(P["coeff"])
        nov, strict, show = bool(P["novolumedata"]), bool(P["cross_prev_strict"]), bool(P["showsignalsk"])
        ge = P["label_filter"] == "alternate"
        alpha = 1.0 / n
        cols = {k: [] for k in AT.KEYS}
        trs, pos, neg, gains, losses, srcs, tps = [], [], [], [], [], [], []
        run_tr, run_pos, run_neg = Running(n), Running(n), Running(n)
        rma_prev = up_prev = dn_prev = NAN
        lines, cands, buys, sells, o1s, o2s, pot_b, pot_s = [], [], [], [], [], [], [], []
        k1, k2, o1c, o2c = (BarsSince(P["barssince_base"], P["barssince_none"]) for _ in range(4))
        for t in range(len(c)):
            H, L, C = h[t], l[t], c[t]
            # hlc3 (trap 7) and src (L9)
            tp = ((H + L) + C) / 3 if P["tp_order"] == "ltr" else (H + (L + C)) / 3
            s = {"open": o[t], "high": H, "low": L, "close": C, "hl2": (H + L) / 2, "hlc3": tp,
                 "ohlc4": (o[t] + H + L + C) / 4, "hlcc4": (H + L + C + C) / 4}[P["src"]]
            tps.append(tp)
            srcs.append(s)
            # L8: the variable ta.tr = ta.tr(false), na on bar 0 (trap 2)
            if t == 0:
                tr = (H - L) if P["tr0"] == "hl" else NAN
            else:
                tr = _max(_max(H - L, abs(H - c[t - 1])), abs(L - c[t - 1]))
            trs.append(tr)
            # L8: the ATR, the AP-bar SMA of the true range (pine_sma, or a running sum), or Wilder's pine_rma (trap 1)
            if P["atr_ma"] == "rma":
                atr = _sma(trs, n) if rma_prev != rma_prev else alpha * tr + (1 - alpha) * rma_prev
                rma_prev = atr
            elif P["sma_order"] == "pine":
                atr = _sma(trs, n)
            else:
                atr = run_tr.push(tr) / n
            # L12-L13: upT, the low minus the ATR times coeff, and downT, the high plus it
            if S["fused"]:
                if atr == atr:
                    ut = float(Fraction(L) - Fraction(atr) * Fraction(coeff))
                    dt = float(Fraction(H) + Fraction(atr) * Fraction(coeff))
                else:
                    ut = dt = NAN
            else:
                ut, dt = L - atr * coeff, H + atr * coeff
            if S["round2"]:
                ut, dt = (round(x, 2) if x == x else x for x in (ut, dt))
            # L15, the switch: the RSI of src (novolumedata) or the MFI of hlc3, over AP bars, >= 50
            upper = lower = mf = rs = NAN
            if nov:
                ch = s - srcs[t - 1] if t > 0 else NAN
                g = max(ch, 0.0) if ch == ch else NAN
                d = max(-ch, 0.0) if ch == ch else NAN
                gains.append(g)
                losses.append(d)
                ua = _sma(gains, n) if up_prev != up_prev else alpha * g + (1 - alpha) * up_prev
                da = _sma(losses, n) if dn_prev != dn_prev else alpha * d + (1 - alpha) * dn_prev
                up_prev, dn_prev = ua, da
                if ua != ua or da != da:
                    rs = NAN
                elif da == 0.0:
                    rs = 100.0
                elif ua == 0.0:
                    rs = 0.0
                else:
                    rs = 100.0 - (100.0 / (1.0 + ua / da))
                osc = rs
            else:
                ms = srcs if S["mfi_on_src"] else tps
                x = ms[t]
                if P["mfi_change"] == "hlc3" or S["mfi_on_src"]:
                    dd = x - ms[t - 1] if t > 0 else NAN
                else:
                    dd = C - c[t - 1] if t > 0 else NAN
                if t == 0 and dd != dd and P["mfi_bar0"] != "both":      # trap 6: bar 0 only
                    pt = nt = 0.0 if P["mfi_bar0"] == "neither" else NAN
                else:                                  # pine_mfi: a comparison with na is false
                    pt = vol[t] * (0.0 if dd <= 0.0 else x)
                    nt = vol[t] * (0.0 if dd >= 0.0 else x)
                pos.append(pt)
                neg.append(nt)
                if P["sum_order"] == "pine":
                    upper, lower = _msum(pos, n), _msum(neg, n)
                else:
                    upper, lower = run_pos.push(pt), run_neg.push(nt)
                ratio = _div(upper, lower)
                if P["mfi_div0"] == "na" and lower == 0.0:
                    ratio = NAN
                den = 1.0 + ratio
                if P["mfi_div0"] == "na" and den == 0.0:          # every x / 0 is na: the outer division too
                    den = NAN
                mf = 100.0 - _div(100.0, den)
                osc = mf
            up = (osc > 50) if P["switch_strict"] else (osc >= 50)
            # L14-L15: p = the previous line, 0 where na (nz); up mode p if upT < p else upT, down mode p if downT > p
            # else downT
            if S["prev"] == "declared":
                prev = 0.0
            elif S["prev"] == "candidate":
                prev = cands[t - 1] if t > 0 else NAN
            else:
                prev = lines[t - 1] if t > 0 else NAN
            if prev == prev:
                p = prev
            elif P["nz_prev"] == "zero":
                p = 0.0
            else:
                p = ut if up else dt
            a = (p if ut < p else ut) if up else (p if dt > p else dt)
            lines.append(a)
            cands.append(ut if up else dt)
            a1 = lines[t - 1] if t >= 1 else NAN
            a2 = lines[t - 2] if t >= 2 else NAN
            a3 = lines[t - 3] if t >= 3 else NAN
            # L17: color1, as +1 / -1
            color = 1 if a > a2 else (-1 if a < a2 else (1 if a1 > a3 else -1))
            # L23-L24: crossover / crossunder of AT and AT[2] (a comparison with na is false)
            buy = a > a2 and ((a1 < a3) if strict else (a1 <= a3))
            sell = a < a2 and ((a1 > a3) if strict else (a1 >= a3))
            buys.append(buy)
            sells.append(sell)
            # L27-L30: one counter per call site
            K1, K2 = k1.step(t, buy), k2.step(t, sell)
            O1 = o1c.step(t, buys[t - 1] if t >= 1 else False)
            O2 = o2c.step(t, sells[t - 1] if t >= 1 else False)
            # L32-L41
            pb = buy and _above(O1, K2, ge)
            ps = sell and _above(O2, K1, ge)
            if P["confirmed"] == "script":
                cb = (buys[t - 1] if t >= 1 else False) and _above(o1s[t - 1] if t >= 1 else None, K2)
                cs = (sells[t - 1] if t >= 1 else False) and _above(o2s[t - 1] if t >= 1 else None, K1)
            else:
                cb = pot_b[t - 1] if t >= 1 else False
                cs = pot_s[t - 1] if t >= 1 else False
            o1s.append(O1)
            o2s.append(O2)
            pot_b.append(pb)
            pot_s.append(ps)

            # L45-L51
            def xo(x, y, x1, y1):
                return x > y and ((x1 < y1) if strict else (x1 <= y1))

            def xu(x, y, x1, y1):
                return x < y and ((x1 > y1) if strict else (x1 >= y1))

            def xc(x, y, x1, y1):
                if x != x or y != y or x1 != x1 or y1 != y1:
                    return False
                return ((x > y) != (x1 > y1)) and (not strict or x1 != y1)

            c1, l1, h1 = (c[t - 1], l[t - 1], h[t - 1]) if t >= 1 else (NAN, NAN, NAN)
            c2, l2, h2 = (c[t - 2], l[t - 2], h[t - 2]) if t >= 2 else (NAN, NAN, NAN)
            row = {
                "tr": tr, "atr": atr, "upT": ut, "downT": dt, "tp": tp, "upper": upper, "lower": lower, "mfi": mf,
                "rsi": rs, "up_mode": up, "at": a, "at2": a2, "color": color, "raw_buy": buy, "raw_sell": sell,
                "K1": K1, "K2": K2, "O1": O1, "O2": O2, "BUY": pb and show, "SELL": ps and show,
                "potential_buy": pb, "potential_sell": ps, "confirmed_buy": cb, "confirmed_sell": cs,
                "price_cross": xc(C, a, c1, a1), "candle_over": xo(L, a, l1, a1), "candle_under": xu(H, a, h1, a1),
                "price_cross_after": xc(c1, a1, c2, a2), "candle_over_after": xo(l1, a1, l2, a2),
                "candle_under_after": xu(h1, a1, h2, a2),
            }
            for k in AT.KEYS:
                cols[k].append(row[k])
        out = {}
        for k in AT.KEYS:
            if k in AT.FLOAT_KEYS:
                out[k] = np.array(cols[k], np.float64)
            elif k in AT.INT_KEYS:
                out[k] = np.array([NA if x is None else x for x in cols[k]], np.int64)
            elif k == "color":
                out[k] = np.array(cols[k], np.int8)
            else:
                out[k] = np.array(cols[k], np.bool_)
        return out


# ───────────────────────────── bars ─────────────────────────────

def bars(rows):
    """[o, h, l, c] from rows of (high, low, close); the open is the previous close (bar 0: its own close)."""
    h, lo, c = (np.array([r[i] for r in rows], np.float64) for i in range(3))
    o = np.concatenate((c[:1], c[:-1]))
    return [o, h, lo, c]


def calm(closes, wide=None):
    """Rows (c + r, c - r, c) for the closes, r = 1 or ``wide[t]``: hlc3 is the close exactly (integer or half
    prices), and the true range of a calm bar after a step of at most 1 is 2."""
    wide = wide or {}
    return bars([(x + wide.get(t, 1.0), x - wide.get(t, 1.0), x) for t, x in enumerate(closes)])


def steer(n):
    """The volume 8**t (see the module docstring): the mode of bar t >= ap - 1 is the sign of hlc3's change on t."""
    return 8.0 ** np.arange(n)


def hand12():
    """12 bars around 100 (close 100, high / low 100 +- r / 2): hlc3 is 100 on every bar and the true range of bar
    t >= 1 is r[t]: r = 2, 4, 3, 6, 1, 5, 2, 8, 3, 4, 2, 6."""
    r = [2.0, 4.0, 3.0, 6.0, 1.0, 5.0, 2.0, 8.0, 3.0, 4.0, 2.0, 6.0]
    return bars([(100.0 + x / 2, 100.0 - x / 2, 100.0) for x in r]), r


def zl_path():
    """ap 4, steered. Closes 120, 119, .., 113 (bars 0-7, falling: down mode from bar 3), then 114, .., 121 (bars
    8-15, rising: up mode); bar 11 is 10 wide (122 / 112). True ranges 2 but bar 11's 10, so the ATR is 2 on bars 4-10
    and 15 and 10/4 + 3 * 2/4 = 4 on bars 11-14. The line: 0 on bars 4-7 (down mode from p = 0: the zero line); bar 8
    upT = 113 - 2 = 111; bar 9 112; bar 10 113; bar 11 upT = 112 - 4 = 108 < 113: 113; bar 12 upT = 117 - 4 = 113
    (a tie: the candidate, the same number); bar 13 114; bar 14 115; bar 15 120 - 2 = 118. Raw buys on bar 8 (111 >
    0, and 0 <= 0 three bars back) and bar 13 (114 > 113, and the flat 113 <= 113): two raw buys, no raw sell."""
    closes = [120.0 - t for t in range(8)] + [114.0 + t for t in range(8)]
    return calm(closes, {11: 5.0}), steer(16)


def ratchet_path():
    """ap 4, steered. Closes 100, .., 106 (bars 0-6, up mode from bar 3), bar 7 107 and 10 wide (112 / 102, still up),
    then 106, 105, .., 98 (bars 8-16, down mode). ATR 2, but 4 on bars 7-10 (bar 7's true range 10). The line: 101,
    102, 103 on bars 4-6; bar 7 upT = 102 - 4 = 98 < 103: 103; down mode from bar 8 with downT = 111, 110, 109, 106,
    105, 104 >= 103: 103; bar 14 downT = 103 (a tie): 103; bar 15 downT = 102: 102; bar 16 101. One raw sell, on bar
    15 (102 < 103 and 103 >= 103 three bars back)."""
    closes = [100.0 + t for t in range(7)] + [107.0] + [106.0 - k for k in range(9)]
    return calm(closes, {7: 5.0}), steer(17)


def fifty_path(n=12):
    """A = (101, 99, 100) and B = (103, 101, 102) alternate from A (hlc3 100 / 102; true range 3 from bar 1), volume
    102 on A bars and 100 on B bars: a B bar adds 100 * 102 = 10200 to the upper sum, an A bar 102 * 100 = 10200 to
    the lower, so every window of an even number of bars without bar 0 has upper == lower exactly: MFI = 50."""
    rows = [(101.0, 99.0, 100.0) if t % 2 == 0 else (103.0, 101.0, 102.0) for t in range(n)]
    return bars(rows), np.array([102.0 if t % 2 == 0 else 100.0 for t in range(n)])


def whipsaw_path():
    """ap 4, coeff 0 (upT = low, downT = high), steered: gaps of more than the bar range let the line reverse within
    a bar. Bars 0-6 fall (closes 110 .. 104, the zero line on bars 4-6), bar 7 rises (106 / 104): the line jumps to 104
    (raw buy 7, the first: no label); bars 8-9 up mode with lows of 104 (flat); bar 10 (103 / 99, down): 103 (raw sell
    10, the first: no label); bar 11 (106 / 103.5, up): 103.5; bar 12 (108 / 104, up): 104 (raw buy 12: BUY, v = 7,
    w = 10); bar 13 (103 / 100, down): 103 (raw sell 13: SELL, v = 10, w = 12 = v + 2); bars 14-15 up with lows 101,
    102: 103; bar 16 (108 / 104): 104 (raw buy 16: NO label, w = 13 = v + 1); bars 17-18 flat 104; bar 19 (103 / 99,
    down): 103 (raw sell 19: SELL again); bar 20 (102 / 98): 102. The Confirmed BUY fires on bar 13 (the bar of a raw
    sell and a SELL label: K1[11] = 4 > K2[13] = 0), the Confirmed SELL on bar 20 but not 14 (K2[12] = 2 = K1[14])."""
    rows = [(x + 1.0, x - 1.0, x) for x in (110.0, 109.0, 108.0, 107.0, 106.0, 105.0, 104.0, 105.0)]
    rows += [(110.0, 104.0, 107.0), (111.0, 104.0, 108.0), (103.0, 99.0, 100.0), (106.0, 103.5, 105.0),
             (108.0, 104.0, 107.0), (103.0, 100.0, 101.0), (105.0, 101.0, 103.0), (106.0, 102.0, 104.0),
             (108.0, 104.0, 106.0), (109.0, 104.0, 107.0), (110.0, 104.0, 108.0), (103.0, 99.0, 100.0),
             (102.0, 98.0, 99.0)]
    return bars(rows), steer(len(rows))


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
    """Trending, flat and gapped stretches: segments of 20-90 bars drifting -0.6, 0 or +0.6 a bar, each opened by a
    gap of +-6 to +-25 (some reverse the line within a bar); a third of the flat segments are frozen (open = high =
    low = close: true range 0 after the gap, hlc3 unchanged, MFI windows without flow, closes on the line)."""
    rng = np.random.default_rng(seed)
    o, h, lo, c = [], [], [], []
    price = 1000.0
    while len(c) < n:
        k = int(rng.integers(20, 91))
        drift = float(rng.choice([-0.6, 0.0, 0.6]))
        price += float(rng.choice([-1.0, 1.0]) * rng.uniform(6.0, 25.0))
        frozen = drift == 0.0 and rng.random() < 0.34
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


def volume(n, seed, kind="uniform"):
    """Volumes: "uniform" in [1, 100); "zeros" in [0, 50) with a fifth of the bars at 0 (hours without a Binance kline);
    "ints" tick counts 0-29; "const" 60 on every bar (BTC's tick heartbeat)."""
    rng = np.random.default_rng(seed)
    if kind == "uniform":
        return rng.uniform(1.0, 100.0, n)
    if kind == "zeros":
        v = rng.uniform(0.0, 50.0, n)
        v[rng.random(n) < 0.2] = 0.0
        return v
    if kind == "ints":
        return rng.integers(0, 30, n).astype(np.float64)
    return np.full(n, 60.0)


SERIES = {
    "walk": lambda: (random_bars(2000, 1), volume(2000, 101)),
    "walk_cent": lambda: (random_bars(2000, 2, grid=0.01), volume(2000, 102, "zeros")),
    "walk_half": lambda: (random_bars(2000, 3, grid=0.5, vol=0.7), volume(2000, 103, "const")),
    "walk_unit": lambda: (random_bars(2000, 4, grid=1.0, vol=0.6), volume(2000, 104, "ints")),
    "regimes": lambda: (regime_bars(2400, 5), volume(2400, 105, "zeros")),
    "regimes_half": lambda: (regime_bars(2400, 6, grid=0.5), volume(2400, 106, "const")),
}

HAND = {
    "zl": (zl_path, dict(ap=4)),
    "ratchet": (ratchet_path, dict(ap=4)),
    "fifty": (fifty_path, dict(ap=4)),
    "whipsaw": (whipsaw_path, dict(ap=4, coeff=0.0)),
}


def nz(x):
    return np.where(np.isnan(x), 0.0, x)


# ───────────────────────────── 1. the traps (spec_alphatrend.md section 9) ─────────────────────────────

def test_trap01_the_atr_is_an_sma_of_the_true_range_not_wilders():
    """L8: the ATR is the simple AP-bar mean of ``ta.tr``. On hand12 with ap 4: ATR(4) = TR(4)/4 + TR(3)/4 + TR(2)/4 +
    TR(1)/4 = 1/4 + 6/4 + 3/4 + 4/4 = 3.5, ATR(5) = 3.75, ATR(6) = 3.5, ATR(7) = 4.0 (every quarter exact). Wilder's
    average of the same true ranges (``atr_ma="rma"``) has the same seed on bar 4 and then ``0.25 * TR + 0.75 *
    prev``: 3.875, 3.40625, 4.5546875; with ``tr0="hl"`` it is ``ta.atr(4)`` exactly (study 1's helper). On a steered
    rise with varied ranges (up mode: the line follows upT) the two ATRs give other levels and another line."""
    b, r = hand12()
    out = AT.at(*b, np.ones(12), ap=4)
    want = [NAN] * 4 + [((r[t] / 4 + r[t - 1] / 4) + r[t - 2] / 4) + r[t - 3] / 4 for t in range(4, 12)]
    assert same(out["atr"], want) and out["atr"][4:8].tolist() == [3.5, 3.75, 3.5, 4.0]
    assert same(out["upT"], b[2] - out["atr"]) and out["upT"][4] == 96.0 and out["downT"][4] == 104.0
    w = AT.at(*b, np.ones(12), ap=4, atr_ma="rma")
    assert w["atr"][4:8].tolist() == [3.5, 3.875, 3.40625, 4.5546875] and np.isnan(w["atr"][:4]).all()
    wa = AT.at(*b, np.ones(12), ap=4, atr_ma="rma", tr0="hl")
    assert same(wa["atr"], I.atr(b[1], b[2], b[3], 4)) and wa["atr"][3] == 3.75 and wa["atr"][4] == 3.0625
    assert outputs_equal(w, PineScript(ap=4, atr_ma="rma").run(*b, np.ones(12)))
    closes = [100.0 + t for t in range(40)]
    rb = calm(closes, {t: [1.0, 3.0, 1.0, 2.0, 4.0, 1.5][t % 6] for t in range(40)})
    s = AT.at(*rb, steer(40), ap=4)
    rr = AT.at(*rb, steer(40), ap=4, atr_ma="rma")
    assert s["up_mode"][3:].all() and rr["up_mode"][3:].all()
    assert np.all(s["at"][5:] >= s["upT"][5:]) and not same(s["at"], rr["at"]) and not same(s["upT"], rr["upT"])
    for kw in ({}, {"atr_ma": "rma"}):
        assert outputs_equal(AT.at(*rb, steer(40), ap=4, **kw), PineScript(ap=4, **kw).run(*rb, steer(40)))


def test_trap02_the_true_range_of_bar_0_is_na():
    """L8 reads the VARIABLE ``ta.tr`` = ``ta.tr(false)``: na on bar 0, so the ATR (ap 4) starts on bar 4 (true
    ranges of bars 1-4). The reading ``tr0="hl"`` (high - low on bar 0, the house ``true_range``) adds ATR(3) =
    6/4 + 3/4 + 4/4 + 2/4 = 3.75 and leaves the ATR unchanged from bar 4. It moves the line's start: on hand12 bar
    3's MFI is exactly 50 (bar 0's flow 1 * 100 in both sums, nothing else: hlc3 is 100 on every bar), up mode, so the
    line starts at upT(3) = 97 - 3.75 = 93.25 and keeps it through the down mode that follows (no flow: MFI na), where
    the script's line sits on the zero line for good. With ap 14 on random bars: the first ATR on bar 14 against 13."""
    b, r = hand12()
    out = AT.at(*b, np.ones(12), ap=4)
    assert np.isnan(out["tr"][0]) and out["tr"][1:].tolist() == r[1:]
    assert np.isnan(out["atr"][:4]).all() and np.isfinite(out["atr"][4:]).all()
    hl = AT.at(*b, np.ones(12), ap=4, tr0="hl")
    assert hl["tr"][0] == 2.0 and same(hl["tr"][1:], out["tr"][1:])
    assert np.isnan(hl["atr"][:3]).all() and hl["atr"][3] == 3.75 and same(hl["atr"][4:], out["atr"][4:])
    assert out["mfi"][3] == 50.0 and out["up_mode"][3] and not out["up_mode"][4:].any()
    assert np.isnan(out["mfi"][4:]).all()
    assert hl["at"][3] == 93.25 and np.all(hl["at"][4:] == 93.25)
    assert np.isnan(out["at"][3]) and np.all(out["at"][4:] == 0.0)
    for kw in ({}, {"tr0": "hl"}):
        assert outputs_equal(AT.at(*b, np.ones(12), ap=4, **kw), PineScript(ap=4, **kw).run(*b, np.ones(12)))
    rb, v = SERIES["walk"]()
    d, e = AT.at(*rb, v), AT.at(*rb, v, tr0="hl")
    assert np.isnan(d["atr"][:14]).all() and np.isfinite(d["atr"][14:]).all()
    assert np.isnan(e["atr"][:13]).all() and np.isfinite(e["atr"][13:]).all() and same(e["atr"][14:], d["atr"][14:])
    assert np.isnan(d["at"][13]) and not np.isnan(e["at"][13])


def test_trap03_the_sma_is_added_in_pine_smas_order():
    """L8's ``pine_sma``: each true range divided by 14, then added from this bar back (study 1's ``sma``). A running
    sum (``sma_order="running"``: the first window added oldest first, then ``(s + x[t]) - x[t-14]``, divided by 14)
    differs in the last bits on many bars, never by more than a few units in the last place."""
    b, v = SERIES["walk_cent"]()
    out = AT.at(*b, v)
    tr = out["tr"]
    want = np.full(len(tr), NAN)
    for t in range(14, len(tr)):
        s = 0.0
        for i in range(14):
            s = s + tr[t - i] / 14
        want[t] = s
    assert same(out["atr"], want) and same(out["atr"], I.sma(tr, 14))
    run = AT.at(*b, v, sma_order="running")
    rs = Running(14)
    assert same(run["atr"], [rs.push(x) / 14 for x in tr])
    k = np.isfinite(out["atr"])
    diff = run["atr"][k] != out["atr"][k]
    assert diff.sum() > 100 and np.max(np.abs(run["atr"][k] / out["atr"][k] - 1.0)) < 1e-14
    assert outputs_equal(run, PineScript(sma_order="running").run(*b, v))


def test_trap04_the_switch_is_at_least_50_not_above():
    """L15: the switch is an MFI of hlc3 at or above 50. On fifty_path (ap 4) every window from bar 4 on holds two
    rises and two falls: upper = lower = 20400 and MFI = 100 - 100 / 2 = 50 exactly, up mode (bar 3, with bar 0's
    flow in both sums: upper 30600, lower 20400, MFI 60). The line: upT = 99 - 3 = 96 on bar 4, 101 - 3 = 98 from
    bar 5. With ``switch_strict=True`` (``> 50``) every bar from 4 is down mode and the line sits on the zero line.
    (The specification's hand test 8, with the default ap 14, is ``test_hand08``.)"""
    b, v = fifty_path(12)
    out = AT.at(*b, v, ap=4)
    assert out["upper"][3] == 30600.0 and out["lower"][3] == 20400.0 and out["mfi"][3] == 60.0
    assert np.all(out["upper"][4:] == 20400.0) and np.all(out["lower"][4:] == 20400.0)
    assert np.all(out["mfi"][4:] == 50.0) and out["up_mode"][3:].all()
    assert np.all(out["atr"][4:] == 3.0) and out["at"][4] == 96.0 and np.all(out["at"][5:] == 98.0)
    st = AT.at(*b, v, ap=4, switch_strict=True)
    assert st["up_mode"][3] and not st["up_mode"][4:].any() and np.all(st["at"][4:] == 0.0)
    for kw in ({}, {"switch_strict": True}):
        assert outputs_equal(AT.at(*b, v, ap=4, **kw), PineScript(ap=4, **kw).run(*b, v))


def test_trap05_the_mfi_sorts_flows_by_the_change_of_hlc3():
    """``pine_mfi`` with ``src = hlc3``: the side of a flow is the sign of hlc3's change, a zero change adds to neither
    sum, and the flow is ``volume * hlc3``. Steered, ap 4: bars 0-3 calm closes 100-103; bar 4 (104 / 92, close 104)
    has hlc3 300 / 3 = 100 < 103 although its close rose. Its flow 4096 * 100 = 409600 goes to the lower sum (upper:
    8 * 101 + 64 * 102 + 512 * 103 = 60072): MFI 12.8, down mode, the line on the zero line. With
    ``mfi_change="close"`` it goes to the upper sum (lower 0: MFI 100), up mode, and the line starts at upT = 92 - (12 +
    3 * 2) / 4 = 87.5. Bar 5 (101 / 99, close 100) has hlc3 100, unchanged: its 32768 adds to neither sum."""
    b = bars([(x + 1.0, x - 1.0, x) for x in (100.0, 101.0, 102.0, 103.0)] + [(104.0, 92.0, 104.0),
                                                                              (101.0, 99.0, 100.0)])
    out = AT.at(*b, steer(6), ap=4)
    assert out["tp"][4] == 100.0 and out["tp"][5] == 100.0 and out["atr"][4] == 4.5
    assert out["upper"][4] == 60072.0 and out["lower"][4] == 409600.0 and out["mfi"][4] < 50 and not out["up_mode"][4]
    assert out["upper"][5] == 64 * 102.0 + 512 * 103.0 and out["lower"][5] == 409600.0      # bar 5 adds nothing
    assert out["at"][4] == 0.0
    alt = AT.at(*b, steer(6), ap=4, mfi_change="close")
    assert alt["upper"][4] == 60072.0 + 409600.0 and alt["lower"][4] == 0.0 and alt["mfi"][4] == 100.0
    assert alt["up_mode"][4] and alt["at"][4] == 87.5
    for kw in ({}, {"mfi_change": "close"}):
        assert outputs_equal(AT.at(*b, steer(6), ap=4, **kw), PineScript(ap=4, **kw).run(*b, steer(6)))


def test_trap06_bar_0_puts_its_flow_in_both_mfi_sums():
    """``pine_mfi`` on bar 0: the change is na, both comparisons are false, so both sums get ``volume * hlc3``. Eight
    bars (101 / 99, close 100), volume 1: hlc3 100 everywhere, so on bar 3 (ap 4) upper = lower = 100 (bar 0 only):
    MFI 50; from bar 4 both sums are 0 (no change): MFI na. ``mfi_bar0="neither"`` gives 0 / 0 on bar 3 too (na),
    ``"na"`` makes the sums start on bar 4. The script's line never reads bar 3 (the ATR starts on bar 4): all three
    give the zero line. With ``tr0="hl"`` the ATR exists on bar 3 (2.0) and bar 3's mode decides: up (MFI 50), the
    line 99 - 2 = 97 for good, against the zero line under both alternatives."""
    b = bars([(101.0, 99.0, 100.0)] * 8)
    v = np.ones(8)
    out = AT.at(*b, v, ap=4)
    assert out["upper"][3] == 100.0 and out["lower"][3] == 100.0 and out["mfi"][3] == 50.0 and out["up_mode"][3]
    assert np.all(out["upper"][4:] == 0.0) and np.all(out["lower"][4:] == 0.0) and np.isnan(out["mfi"][4:]).all()
    ne = AT.at(*b, v, ap=4, mfi_bar0="neither")
    assert ne["upper"][3] == 0.0 and ne["lower"][3] == 0.0 and np.isnan(ne["mfi"][3]) and not ne["up_mode"].any()
    na = AT.at(*b, v, ap=4, mfi_bar0="na")
    assert np.isnan(na["upper"][:4]).all() and np.all(na["upper"][4:] == 0.0) and not na["up_mode"].any()
    for x in (out, ne, na):
        assert np.all(x["at"][4:] == 0.0)
    hl = AT.at(*b, v, ap=4, tr0="hl")
    assert hl["atr"][3] == 2.0 and hl["at"][3] == 97.0 and np.all(hl["at"][4:] == 97.0)
    for bar0 in ("neither", "na"):
        assert np.all(AT.at(*b, v, ap=4, tr0="hl", mfi_bar0=bar0)["at"][3:] == 0.0)
    for kw in ({}, {"tr0": "hl"}, {"mfi_bar0": "neither", "tr0": "hl"}, {"mfi_bar0": "na", "tr0": "hl"}):
        assert outputs_equal(AT.at(*b, v, ap=4, **kw), PineScript(ap=4, **kw).run(*b, v))


def test_trap07_hlc3_is_added_left_to_right():
    """``hlc3`` = ``(high + low + close) / 3`` added left to right: for (100.3, 100.1, 100.2) that is
    ``(200.39999999999998 + 100.2) / 3`` = 100.19999999999999, while ``(high + (low + close)) / 3`` (``tp_order="rtl"``)
    is 100.2. The reading moves the last bits of hlc3, of the flows and of the MFI on many random bars, and of
    ``src="hlc3"`` in the RSI switch."""
    b = bars([(101.0, 99.0, 100.0), (100.3, 100.1, 100.2)] * 10)
    v = np.ones(20)
    out = AT.at(*b, v, ap=4)
    rtl = AT.at(*b, v, ap=4, tp_order="rtl")
    assert out["tp"][1] == ((100.3 + 100.1) + 100.2) / 3 == 100.19999999999999 and rtl["tp"][1] == 100.2
    rb, rv = SERIES["walk_cent"]()
    o, h, lo, c = rb
    a, z = AT.at(*rb, rv), AT.at(*rb, rv, tp_order="rtl")
    assert same(a["tp"], ((h + lo) + c) / 3.0) and same(z["tp"], (h + (lo + c)) / 3.0)
    assert (a["tp"] != z["tp"]).sum() > 100 and not same(a["upper"], z["upper"])
    r1 = AT.at(*rb, novolumedata=True, src="hlc3")
    r2 = AT.at(*rb, novolumedata=True, src="hlc3", tp_order="rtl")
    assert same(r1["rsi"], I.rsi(a["tp"], 14)) and same(r2["rsi"], I.rsi(z["tp"], 14))
    assert outputs_equal(z, PineScript(tp_order="rtl").run(*rb, rv))


def test_trap08_the_mfi_sums_are_added_from_this_bar_back():
    """``math.sum`` inside ``pine_mfi``: ``s = 0; s = s + x[i]`` for i = 0 (this bar) .. 13 (study 1's ``math_sum``).
    A running sum (``sum_order="running"``) differs in the last bits on most bars of a random walk with fractional
    volumes, never by more than about 1e-13 relative here."""
    b, v = SERIES["walk"]()
    out = AT.at(*b, v)
    tp = out["tp"]
    d = tp - I.hist(tp, 1)
    with np.errstate(invalid="ignore"):
        pos = v * np.where(d <= 0.0, 0.0, tp)
        neg = v * np.where(d >= 0.0, 0.0, tp)
    for t in (13, 14, 500, 1999):
        assert out["upper"][t] == _msum(list(pos[:t + 1]), 14) and out["lower"][t] == _msum(list(neg[:t + 1]), 14)
    assert same(out["upper"], I.math_sum(pos, 14)) and same(out["lower"], I.math_sum(neg, 14))
    run = AT.at(*b, v, sum_order="running")
    k = np.isfinite(out["upper"])
    assert (run["upper"][k] != out["upper"][k]).sum() > 500
    assert np.max(np.abs(run["upper"][k] / out["upper"][k] - 1.0)) < 1e-12
    assert outputs_equal(run, PineScript(sum_order="running").run(*b, v))


def test_trap09_mfi_division_by_zero_is_ieee():
    """IEEE: lower = 0 < upper gives ``upper / lower`` = +inf and MFI = 100 (up mode); 0 / 0 is na (down mode). Calm
    closes rising 100, 101, .. with volume 1 (ap 4): bar 3's window still holds bar 0's flow in the lower sum (MFI
    80.2), from bar 4 no hlc3 falls: MFI 100, up mode, the line starts at upT(4) = 103 - 2 = 101. With
    ``mfi_div0="na"`` those bars are na, down mode: the zero line for good. With zero volume both readings give 0 / 0.
    (The specification's hand test 7, with the default ap 14, is ``test_hand07``.)"""
    b = calm([100.0 + t for t in range(12)])
    out = AT.at(*b, np.ones(12), ap=4)
    assert out["upper"][3] == 406.0 and out["lower"][3] == 100.0 and 80.0 < out["mfi"][3] < 80.5
    assert np.all(out["lower"][4:] == 0.0) and np.all(out["mfi"][4:] == 100.0) and out["up_mode"][3:].all()
    assert out["at"][4] == 101.0 and np.all(np.diff(out["at"][4:]) == 1.0)
    na = AT.at(*b, np.ones(12), ap=4, mfi_div0="na")
    assert np.isnan(na["mfi"][4:]).all() and not na["up_mode"][4:].any() and np.all(na["at"][4:] == 0.0)
    for div0 in ("ieee", "na"):
        z = AT.at(*b, np.zeros(12), ap=4, mfi_div0=div0)
        assert np.isnan(z["mfi"]).all() and not z["up_mode"].any() and np.all(z["at"][4:] == 0.0)
    for kw in ({}, {"mfi_div0": "na"}):
        assert outputs_equal(AT.at(*b, np.ones(12), ap=4, **kw), PineScript(ap=4, **kw).run(*b, np.ones(12)))


def test_trap10_nz_makes_a_zero_line_at_the_start():
    """L15: ``nz`` makes the previous line 0 before the first value. On zl_path the start is in down mode: the line is
    0 on bars 4-7 (downT = high + 2 > 0), jumps to upT = 111 on the first up-mode bar, and the jump is a raw buy (bar
    8). With ``nz_prev="level"`` (the line starts at its first candidate) it starts at downT(4) = 117 + 2 = 119, falls
    to 116 on bar 7, keeps 116 through the up mode (upT 111-115 < 116) and makes its only raw buy on bar 15 (118). A
    start in up mode is the same under both readings (ratchet_path)."""
    b, v = zl_path()
    out = AT.at(*b, v, ap=4)
    assert out["at"][4:].tolist() == [0.0, 0.0, 0.0, 0.0, 111.0, 112.0, 113.0, 113.0, 113.0, 114.0, 115.0, 118.0]
    assert ev(out["raw_buy"]) == [8, 13] and ev(out["raw_sell"]) == []
    lv = AT.at(*b, v, ap=4, nz_prev="level")
    assert lv["at"][4:].tolist() == [119.0, 118.0, 117.0, 116.0, 116.0, 116.0, 116.0, 116.0, 116.0, 116.0, 116.0, 118.0]
    assert lv["at"][4] == lv["downT"][4] and ev(lv["raw_buy"]) == [15] and ev(lv["raw_sell"]) == []
    rb, rv = ratchet_path()
    assert outputs_equal(AT.at(*rb, rv, ap=4), AT.at(*rb, rv, ap=4, nz_prev="level"))
    for kw in ({}, {"nz_prev": "level"}):
        assert outputs_equal(AT.at(*b, v, ap=4, **kw), PineScript(ap=4, **kw).run(*b, v))


def test_trap11_the_ternaries_nest_to_the_right():
    """L15's ternaries nest to the right: the switch picks the up choice (p if upT < p, else upT) or the down choice (p
    if downT > p, else downT), with p the previous line or 0 where it is na (``nz``): in up mode the line is max(upT,
    p), in down mode min(downT, p), bit for bit, on every bar of random walks and gapped regimes (the up branch never
    reads downT, the down branch never upT)."""
    for name in ("walk", "walk_half", "regimes", "regimes_half"):
        b, v = SERIES[name]()
        for kw in ({}, {"coeff": 0.0}, {"novolumedata": True}):
            out = AT.at(*b, v, **kw)
            p = nz(I.hist(out["at"], 1))
            up = out["up_mode"]
            ut, dt = out["upT"], out["downT"]
            with np.errstate(invalid="ignore"):
                want = np.where(up, np.where(ut < p, p, ut), np.where(dt > p, p, dt))
            assert same(out["at"], want), (name, kw)
            k = ~np.isnan(out["at"])
            assert np.all(out["at"][k & up] >= ut[k & up]) and np.all(out["at"][k & ~up] <= dt[k & ~up])
            assert (k & up).sum() > 100 and (k & ~up).sum() > 100


def test_trap12_crosses_count_a_tie_on_the_previous_bar_as_the_other_side():
    """L23-L24: the raw buy is the line crossing over its value two bars back (``ta.crossover``), ``AT > AT[2] and
    AT[1] <= AT[3]``. The specification's hand test 4: on zl_path the line is flat 113 on bars 10-12 and rises on bar
    13: a second raw buy (113 <= 113) with no raw sell in between, not labelled (``O1`` = 4 > ``K2`` = na is false);
    the first raw buy, bar 8, also needs a tie (0 <= 0). With ``cross_prev_strict=True`` (``AT[1] < AT[3]``) neither
    is a raw buy. L45 (the close crossing the line, ``ta.cross``): with coeff 0 (upT = low) a close on its low, 104,
    puts the line on the close on bar 5 (a cross: the close was above the line on bar 4); the next close above the
    line crosses again on bar 6 (``104 > 104`` is false on bar 5), which the strict reading drops; the "After Bar
    Close" copy reports bars 5 and 6 one bar later."""
    b, v = zl_path()
    out = AT.at(*b, v, ap=4)
    assert out["at"][10] == out["at"][11] == out["at"][12] == 113.0 and out["at"][13] == 114.0
    assert ev(out["raw_buy"]) == [8, 13] and not out["raw_sell"].any() and not out["BUY"].any()
    assert out["O1"][13] == 4 and out["K2"][13] == NA and out["K1"][13] == 0
    st = AT.at(*b, v, ap=4, cross_prev_strict=True)
    assert not st["raw_buy"].any() and not st["raw_sell"].any()
    rows = [(x + 1.0, x - 1.0, x) for x in (100.0, 101.0, 102.0, 103.0, 104.0)]
    rows += [(106.0, 104.0, 104.0), (107.0, 105.0, 106.0), (108.0, 106.0, 107.0)]
    tb = bars(rows)
    x = AT.at(*tb, steer(8), ap=4, coeff=0.0)
    assert x["at"][4:].tolist() == [103.0, 104.0, 105.0, 106.0] and x["at"][5] == tb[3][5]
    assert ev(x["price_cross"]) == [5, 6] and ev(x["price_cross_after"]) == [6, 7]
    xs = AT.at(*tb, steer(8), ap=4, coeff=0.0, cross_prev_strict=True)
    assert ev(xs["price_cross"]) == [5] and ev(xs["price_cross_after"]) == [6]
    for kw in ({}, {"cross_prev_strict": True}):
        assert outputs_equal(AT.at(*b, v, ap=4, **kw), PineScript(ap=4, **kw).run(*b, v))
        assert outputs_equal(AT.at(*tb, steer(8), ap=4, coeff=0.0, **kw),
                             PineScript(ap=4, coeff=0.0, **kw).run(*tb, steer(8)))


def test_trap13_only_the_chosen_oscillator_runs():
    """L15: ``novolumedata`` is constant, so only one of the two oscillator calls (the RSI of ``src``, the MFI of hlc3,
    both over AP bars) runs. With the default the RSI key is na on every bar and the volume is required; with
    ``novolumedata=True`` the MFI keys are na, the volume is not read (``v=None`` or any volume give the same) and the
    switch is the 14-bar RSI of the close at or above 50 (study 1's ``rsi``). Computing both would be harmless: each
    branch's switch equals its oscillator computed alone. ``src`` is read by the RSI branch only; hlc3 is computed
    under both."""
    b, v = SERIES["walk"]()
    out = AT.at(*b, v)
    assert np.isnan(out["rsi"]).all() and np.isfinite(out["mfi"][13:]).all()
    u, lo, mf = AT.mfi(out["tp"], v, 14)
    assert same(u, out["upper"]) and same(lo, out["lower"]) and same(mf, out["mfi"])
    with np.errstate(invalid="ignore"):
        assert np.array_equal(out["up_mode"], mf >= 50.0)
    with pytest.raises(ValueError):
        AT.at(*b)
    r = AT.at(*b, novolumedata=True)
    assert np.isnan(r["upper"]).all() and np.isnan(r["lower"]).all() and np.isnan(r["mfi"]).all()
    rsi = I.rsi(b[3], 14)
    assert same(r["rsi"], rsi) and np.isnan(r["rsi"][:14]).all() and np.isfinite(r["rsi"][14:]).all()
    with np.errstate(invalid="ignore"):
        assert np.array_equal(r["up_mode"], rsi >= 50.0)
    assert same(r["tp"], out["tp"]) and same(r["atr"], out["atr"])
    assert outputs_equal(AT.at(*b, v, novolumedata=True), r)
    assert outputs_equal(AT.at(*b, np.full(len(v), np.nan), novolumedata=True), r)
    assert outputs_equal(AT.at(*b, v, src="open"), out)                  # the MFI branch does not read src
    assert not outputs_equal(AT.at(*b, novolumedata=True, src="open"), r)
    assert not np.array_equal(out["up_mode"], r["up_mode"])


def test_trap14_barssince_is_0_on_the_event_and_na_before_it():
    """L27-L30: ``ta.barssince`` is 0 on the event bar, na before the first event; on bar 0 the previous bar's raw buy
    is na, not an event, so ``O1 = K1[t-1]``. Raw buys on bars 3, 6 and 10, a raw sell on 8: K1 = na, na, na, 0, 1,
    2, 0, 1, 2, 3, 0, 1, 2; the only BUY is on bar 10 (v = 6, w = 8). Counting from 1 (``barssince_base=1``) adds 1 to
    all four counters and changes no label or alarm. Counting 0 before the first event (``barssince_none="zero"``)
    labels the repeated raw buy of bar 6, before any raw sell (O1 = 2 > K2 = 0)."""
    n = 13
    buy, sell = np.zeros(n, bool), np.zeros(n, bool)
    buy[[3, 6, 10]] = True
    sell[8] = True
    lab = AT.labels(buy, sell)
    assert lab["K1"].tolist() == [NA, NA, NA, 0, 1, 2, 0, 1, 2, 3, 0, 1, 2]
    assert lab["K2"].tolist() == [NA] * 8 + [0, 1, 2, 3, 4]
    assert lab["O1"].tolist() == [NA] + lab["K1"][:-1].tolist() and lab["O2"].tolist() == [NA] + lab["K2"][:-1].tolist()
    assert ev(lab["BUY"]) == [10] and ev(lab["SELL"]) == [] and ev(lab["confirmed_buy"]) == []
    one = AT.labels(buy, sell, barssince_base=1)
    for k in AT.INT_KEYS:
        assert np.array_equal(one[k], np.where(lab[k] == NA, NA, lab[k] + 1)), k
    for k in ("BUY", "SELL", "potential_buy", "potential_sell", "confirmed_buy", "confirmed_sell"):
        assert np.array_equal(one[k], lab[k]), k
    zero = AT.labels(buy, sell, barssince_none="zero")
    assert zero["K1"].tolist()[:3] == [0, 0, 0] and zero["K2"].tolist()[:8] == [0] * 8
    assert ev(zero["BUY"]) == [6, 10]
    assert np.array_equal(AT.barssince(buy), lab["K1"]) and AT.barssince(np.zeros(5, bool)).tolist() == [NA] * 5
    b, v = zl_path()
    assert ev(AT.at(*b, v, ap=4, barssince_none="zero")["BUY"]) == [13]      # zl's second raw buy
    for kw in ({"barssince_base": 1}, {"barssince_none": "zero"}):
        assert outputs_equal(AT.at(*b, v, ap=4, **kw), PineScript(ap=4, **kw).run(*b, v))


def test_trap15_the_label_filter_needs_w_at_least_v_plus_2():
    """L32 / L34: BUY = a raw buy with ``O1 > K2``, i.e. w >= v + 2 (v the latest raw buy before t, w the latest raw
    sell up to t). The specification's hand test 5 and example: raw B 80, S 90, B 100, S 101, B 110, S 120 give BUY
    100, SELL 101, no BUY at 110 (w = 101 = v + 1) and SELL 120 again. "The last raw signal was the other side"
    (``label_filter="alternate"``, ``O1 >= K2``: w >= v + 1) labels 110 too. End to end on whipsaw_path: raw B 7, S 10,
    B 12, S 13, B 16, S 19 give BUY 12, SELL 13, SELL 19 (bar 16 is the w = v + 1 case)."""
    n = 130
    buy, sell = np.zeros(n, bool), np.zeros(n, bool)
    buy[[80, 100, 110]] = True
    sell[[90, 101, 120]] = True
    lab = AT.labels(buy, sell)
    assert ev(lab["BUY"]) == [100] and ev(lab["SELL"]) == [101, 120]
    assert lab["O1"][110] == 9 and lab["K2"][110] == 9                 # 9 > 9 is false
    alt = AT.labels(buy, sell, label_filter="alternate")
    assert ev(alt["BUY"]) == [100, 110] and ev(alt["SELL"]) == [101, 120]
    assert np.array_equal(alt["confirmed_buy"], lab["confirmed_buy"])  # the alarms keep L40's '>'
    b, v = whipsaw_path()
    out = AT.at(*b, v, ap=4, coeff=0.0)
    assert out["at"][4:].tolist() == [0.0, 0.0, 0.0, 104.0, 104.0, 104.0, 103.0, 103.5, 104.0, 103.0, 103.0, 103.0,
                                      104.0, 104.0, 104.0, 103.0, 102.0]
    assert ev(out["raw_buy"]) == [7, 12, 16] and ev(out["raw_sell"]) == [10, 13, 19]
    assert ev(out["BUY"]) == [12] and ev(out["SELL"]) == [13, 19]
    wa = AT.at(*b, v, ap=4, coeff=0.0, label_filter="alternate")
    assert ev(wa["BUY"]) == [12, 16] and ev(wa["SELL"]) == [13, 19]
    for kw in ({}, {"label_filter": "alternate"}):
        assert outputs_equal(AT.at(*b, v, ap=4, coeff=0.0, **kw), PineScript(ap=4, coeff=0.0, **kw).run(*b, v))


def test_trap16_the_confirmed_alarm_is_not_the_label_one_bar_later():
    """L40: a raw buy on the previous bar with that bar's O1 above this bar's K2 = a raw buy on t-1 and ``K1[t-2] >
    K2[t]``: w >= v + 3. The specification's hand test 6: raw S 40, B 50, S 52, B 60: BUY 60 (w = 52 = v + 2) but no
    Confirmed BUY on 61 (K1[59] = 9 = K2[61]); the label shifted by a bar (``confirmed="label_lag"``) fires.
    Conversely raw S 40, B 50, B 60, S 61: no BUY on 60 (w = 40), but the raw sell of bar 61 fires the Confirmed BUY
    there (K1[59] = 9 > K2[61] = 0), which the lagged label does not. End to end on whipsaw_path: the Confirmed BUY on
    bar 13 (with a raw sell and a SELL label on that bar), the Confirmed SELL on bar 20 but not on 14 after the SELL of
    bar 13 (w = v + 2)."""
    n = 70
    buy, sell = np.zeros(n, bool), np.zeros(n, bool)
    sell[[40, 52]] = True
    buy[[50, 60]] = True
    lab = AT.labels(buy, sell)
    assert ev(lab["BUY"]) == [60] and lab["K1"][59] == 9 and lab["K2"][61] == 9 and not lab["confirmed_buy"].any()
    assert ev(AT.labels(buy, sell, confirmed="label_lag")["confirmed_buy"]) == [61]
    buy2, sell2 = np.zeros(n, bool), np.zeros(n, bool)
    sell2[[40, 61]] = True
    buy2[[50, 60]] = True
    lab2 = AT.labels(buy2, sell2)
    assert not lab2["BUY"].any() and ev(lab2["confirmed_buy"]) == [61] and ev(lab2["SELL"]) == [61]
    assert not AT.labels(buy2, sell2, confirmed="label_lag")["confirmed_buy"].any()
    b, v = whipsaw_path()
    out = AT.at(*b, v, ap=4, coeff=0.0)
    assert ev(out["confirmed_buy"]) == [13] and ev(out["confirmed_sell"]) == [20]
    assert out["raw_sell"][13] and out["SELL"][13] and out["K2"][12] == 2 and out["K1"][14] == 2
    lag = AT.at(*b, v, ap=4, coeff=0.0, confirmed="label_lag")
    assert ev(lag["confirmed_buy"]) == [13] and ev(lag["confirmed_sell"]) == [14, 20]
    for kw in ({}, {"confirmed": "label_lag"}):
        assert outputs_equal(AT.at(*b, v, ap=4, coeff=0.0, **kw), PineScript(ap=4, coeff=0.0, **kw).run(*b, v))


def test_trap17_labels_can_repeat_a_side():
    """The labels need not alternate: whipsaw_path's stream is BUY 12, SELL 13, SELL 19, and the alternating reading
    is not the script's. On random walks without gaps a raw signal never follows one of the other side by one bar (the
    line would have to reverse within a bar), so there the labels alternate and both readings agree."""
    b, v = whipsaw_path()
    out = AT.at(*b, v, ap=4, coeff=0.0)
    stream = sorted([(t, "B") for t in ev(out["BUY"])] + [(t, "S") for t in ev(out["SELL"])])
    assert [s for _, s in stream] == ["B", "S", "S"]
    for seed in (1, 2):
        rb = random_bars(3000, seed)
        rv = volume(3000, seed + 10)
        o = AT.at(*rb, rv)
        st = sorted([(t, 1) for t in ev(o["BUY"])] + [(t, -1) for t in ev(o["SELL"])])
        sides = [s for _, s in st]
        assert len(sides) > 30 and all(sides[i] != sides[i - 1] for i in range(1, len(sides)))
        assert not (o["raw_buy"][:-1] & o["raw_sell"][1:]).any() and not (o["raw_sell"][:-1] & o["raw_buy"][1:]).any()
        assert outputs_equal(AT.at(*rb, rv, label_filter="alternate"), o)


def test_trap18_precision_2_is_display_only():
    """L5's ``precision=2`` formats the status line and rounds nothing: the levels and the line keep every digit
    (most values are not on a 0.01 grid), and rounding the levels to 2 decimals (the transcription's ``round2``)
    changes the line."""
    b, v = SERIES["walk"]()
    out = AT.at(*b, v)
    k = np.isfinite(out["at"]) & (out["at"] != 0.0)
    cents = out["at"][k] * 100.0
    assert np.mean(np.abs(cents - np.round(cents)) > 1e-6) > 0.9
    assert not same(PineScript(round2=True).run(*b, v)["at"], out["at"])
    assert outputs_equal(PineScript().run(*b, v), out)


def test_trap19_two_starts_merge_where_the_line_ratchets_past_both():
    """Section 6: the line has path memory. A run from bar 60 (B) against the run from bar 0 (A): the ATR and the MFI
    are equal from B's bar 14 on (exact windows); the lines become equal for good on the first bar where both take the
    candidate of their common mode (an up-mode bar whose upT is at or above both previous levels, or a down-mode bar
    whose downT is at or below both), and differ on the bar before; the raw signals agree from three bars later and
    the labels once both runs share their latest raw buy and raw sell."""
    for seed in (1, 2, 3, 4):
        rb = random_bars(3000, seed)
        rv = volume(3000, seed + 10)
        k = 60
        A = AT.at(*rb, rv)
        B = AT.at(*[x[k:] for x in rb], rv[k:])
        assert same(A["atr"][k + 14:], B["atr"][14:]) and same(A["mfi"][k + 14:], B["mfi"][14:])
        assert np.array_equal(A["up_mode"][k + 14:], B["up_mode"][14:])
        a, b2 = A["at"][k:], B["at"]
        bad = np.flatnonzero(~((a == b2) | (np.isnan(a) & np.isnan(b2))))
        m = int(bad[-1]) + 1
        assert 14 < m < 500, (seed, m)
        pa, pb = a[m - 1], nz(np.array([b2[m - 1]]))[0]
        assert pa != pb
        if B["up_mode"][m]:
            assert a[m] == b2[m] == B["upT"][m] and B["upT"][m] >= max(pa, pb)
        else:
            assert a[m] == b2[m] == B["downT"][m] and B["downT"][m] <= min(pa, pb)
        for key in ("raw_buy", "raw_sell"):
            assert np.array_equal(A[key][k + m + 3:], B[key][m + 3:]), (seed, key)
        first_b = m + 3 + int(np.argmax(B["raw_buy"][m + 3:]))
        first_s = m + 3 + int(np.argmax(B["raw_sell"][m + 3:]))
        j = max(first_b, first_s) + 1
        for key in ("BUY", "SELL", "confirmed_buy", "confirmed_sell"):
            assert np.array_equal(A[key][k + j + 1:], B[key][j + 1:]), (seed, key)


def test_trap20_volume_scale_zero_bars_and_the_required_volume():
    """The MFI reads the volume (section 7): doubling every volume doubles both sums exactly and changes nothing else
    (bit for bit); a bar with volume 0 adds nothing to either sum (an hour without a Binance kline); the volume is
    required by the MFI switch, and NaN, infinite or negative volumes are refused."""
    b, v = SERIES["walk"]()
    out = AT.at(*b, v)
    two = AT.at(*b, 2.0 * v)
    assert same(two["upper"], 2.0 * out["upper"]) and same(two["lower"], 2.0 * out["lower"])
    assert outputs_equal({k: (out[k] if k in ("upper", "lower") else two[k]) for k in AT.KEYS}, out)
    v0 = v.copy()
    v0[100:130] = 0.0
    z = AT.at(*b, v0)
    tp = z["tp"]
    d = tp - I.hist(tp, 1)
    for t in (110, 125, 129, 135):
        up = dn = 0.0
        for i in range(14):
            j = t - i
            if 100 <= j < 130:
                continue                                                # the zero-volume bars add nothing
            up = up + (v0[j] * tp[j] if d[j] > 0 else 0.0)
            dn = dn + (v0[j] * tp[j] if d[j] < 0 else 0.0)
        assert z["upper"][t] == up and z["lower"][t] == dn, t
    with pytest.raises(ValueError):
        AT.at(*b)
    for bad in (np.nan, np.inf, -1.0):
        vb = v.copy()
        vb[50] = bad
        with pytest.raises(ValueError):
            AT.at(*b, vb)


def test_trap21_no_ta_atr_no_direction_sign_no_security():
    """The script calls no ``ta.atr``: its ATR is not Wilder's (it has no value on bar 13 and other values later);
    there is no direction series with a sign convention (the line and its mode only) and no other timeframe."""
    b, v = SERIES["walk"]()
    out = AT.at(*b, v)
    w = I.atr(b[1], b[2], b[3], 14)
    assert np.isnan(out["atr"][13]) and not np.isnan(w[13]) and np.all(out["atr"][15:] != w[15:])
    assert not any(k in AT.KEYS for k in ("trend", "direction", "dir"))


def test_misreadings_that_are_not_readings_are_caught():
    """The transcription's misreadings: a fused multiply-add changes the levels only where the product is inexact
    (coeff 0.1; never with the default coeff 1.0, where the product ATR x 1.0 is exact); the line's previous value
    read as the previous candidate or as L14's ``0.0`` changes the line on the hand paths (the ratchet's held level is
    lost); the MFI fed ``src`` (the close) instead of hlc3 changes the mode on random bars."""
    b, v = SERIES["walk"]()
    assert outputs_equal(PineScript(fused=True).run(*b, v), AT.at(*b, v))
    f = PineScript(fused=True, coeff=0.1).run(*b, v)
    port = AT.at(*b, v, coeff=0.1)
    assert (f["upT"] != port["upT"]).sum() > 10 and outputs_equal(PineScript(coeff=0.1).run(*b, v), port)
    rb, rv = ratchet_path()
    r = AT.at(*rb, rv, ap=4)
    for prev in ("candidate", "declared"):
        alt = PineScript(ap=4, prev=prev).run(*rb, rv)
        assert not same(alt["at"], r["at"]), prev
    assert PineScript(ap=4, prev="declared").run(*rb, rv)["at"][8] == 0.0 and r["at"][8] == 103.0
    ms = PineScript(mfi_on_src=True).run(*b, v)
    assert not np.array_equal(ms["up_mode"], AT.at(*b, v)["up_mode"])


# ───────────────────────────── 2. the specification's hand tests and the contract ─────────────────────────────

def test_hand01_tr_na_on_bar_0_and_the_atr_from_bar_14():
    """Hand test 1 (ap 14): the true range is na on bar 0; the ATR first exists on bar 14, the ``pine_sma`` of the
    true ranges of bars 1-14; the levels and the line start there too."""
    b, v = SERIES["walk_half"]()
    out = AT.at(*b, v)
    o, h, lo, c = b
    assert np.isnan(out["tr"][0]) and np.isfinite(out["tr"][1:]).all()
    assert out["tr"][1] == max(max(h[1] - lo[1], abs(h[1] - c[0])), abs(lo[1] - c[0]))
    assert np.isnan(out["atr"][:14]).all() and np.isfinite(out["atr"][14:]).all()
    assert out["atr"][14] == _sma(list(out["tr"][1:15]), 14)
    for k in ("upT", "downT", "at"):
        assert np.isnan(out[k][:14]).all() and np.isfinite(out[k][14:]).all(), k


def test_hand02_the_zero_line_until_the_first_up_mode_bar():
    """Hand test 2 (ap 14), steered: closes fall from 150 by 1 on bars 1-20 and rise by 1 from bar 21. MFI(14) on
    bar 14 is below 50 (down mode: the line is 0, as on every bar until 20); bar 21 is the first up-mode bar: the line
    jumps to upT(21). The jump is a raw buy (bar 21 >= 17), not labelled (no earlier raw buy: O1 is na)."""
    closes = [150.0 - t for t in range(21)] + [131.0 + k for k in range(20)]
    b = calm(closes)
    out = AT.at(*b, steer(41))
    assert out["mfi"][14] < 50 and not out["up_mode"][:21].any() and out["up_mode"][21:].all()
    assert np.isnan(out["at"][:14]).all() and np.all(out["at"][14:21] == 0.0)
    assert out["at"][21] == out["upT"][21] > 100.0
    assert ev(out["raw_buy"] | out["raw_sell"])[0] == 21 and out["raw_buy"][21] and not out["BUY"][21]
    assert out["K1"][21] == 0 and out["O1"][21] == NA
    assert outputs_equal(out, PineScript().run(*b, steer(41)))


def test_hand03_the_ratchet():
    """Hand test 3 (ratchet_path, ap 4): in up mode a lower upT (bar 7: 98 < 103) leaves the line unchanged; after the
    change to down mode (bar 8) the line keeps its level while high + ATR >= it (bars 8-14, a tie on 14) and follows
    downT below it (bars 15-16). The line never falls in up mode and never rises in down mode."""
    b, v = ratchet_path()
    out = AT.at(*b, v, ap=4)
    assert out["up_mode"][3:8].all() and not out["up_mode"][8:].any()
    assert out["at"][4:].tolist() == [101.0, 102.0, 103.0, 103.0, 103.0, 103.0, 103.0, 103.0, 103.0, 103.0, 103.0,
                                      102.0, 101.0]
    assert out["upT"][7] == 98.0 and out["atr"][7:11].tolist() == [4.0] * 4 and out["atr"][11] == 2.0
    assert out["downT"][8:17].tolist() == [111.0, 110.0, 109.0, 106.0, 105.0, 104.0, 103.0, 102.0, 101.0]
    assert ev(out["raw_sell"]) == [15] and not out["raw_buy"].any() and not out["SELL"].any()
    assert outputs_equal(out, PineScript(ap=4).run(*b, v))


def test_hand07_mfi_100_without_a_falling_hlc3_and_na_without_volume():
    """Hand test 7 (ap 14): calm closes rising from 100 with volume 1: from bar 14 the window has no falling hlc3
    (lower = 0): MFI 100, up mode, the line at upT. With zero volume on every bar the MFI is na and the bar is in down
    mode: the zero line."""
    b = calm([100.0 + t for t in range(30)])
    out = AT.at(*b, np.ones(30))
    assert np.all(out["lower"][14:] == 0.0) and np.all(out["mfi"][14:] == 100.0) and out["up_mode"][14:].all()
    assert out["mfi"][13] < 100.0 and out["at"][14] == out["upT"][14]
    z = AT.at(*b, np.zeros(30))
    assert np.isnan(z["mfi"]).all() and not z["up_mode"].any() and np.all(z["at"][14:] == 0.0)


def test_hand08_mfi_exactly_50_is_up_mode():
    """Hand test 8 (ap 14): fifty_path's windows of 14 bars from bar 14 on hold 7 rises and 7 falls of 10200 each:
    upper = lower = 71400, MFI = 50 exactly: up mode, the line at upT(14) = 99 - ATR. ``>`` would give the zero
    line."""
    b, v = fifty_path(30)
    out = AT.at(*b, v)
    assert np.all(out["upper"][14:] == 71400.0) and np.all(out["lower"][14:] == 71400.0)
    assert np.all(out["mfi"][14:] == 50.0) and out["up_mode"][13:].all()
    assert out["at"][14] == out["upT"][14] == 99.0 - out["atr"][14]
    st = AT.at(*b, v, switch_strict=True)
    assert not st["up_mode"][14:].any() and np.all(st["at"][14:] == 0.0)


def closed_forms(buy, sell, gap=2):
    """Steps 9-10 in closed form: BUY at a raw buy t when the latest raw buy before t (v) and the latest raw sell up
    to t (w) exist and w >= v + gap (gap 2 the script, 1 the alternate reading); SELL mirrors it; the Confirmed BUY at
    t when there is a raw buy on t-1 and v (the latest raw buy before t-1) and w (the latest raw sell up to t) exist
    with w >= v + 3; the Confirmed SELL mirrors it. Also the specification's two-case form of the Confirmed BUY."""
    n = len(buy)

    def latest(x):
        out, last = [], -1
        for t in range(n):
            if x[t]:
                last = t
            out.append(last)
        return out

    lb, ls = latest(buy), latest(sell)
    B, S, CB, CS, CB2 = (np.zeros(n, bool) for _ in range(5))
    for t in range(n):
        if buy[t]:
            v = lb[t - 1] if t >= 1 else -1
            B[t] = v >= 0 and ls[t] >= v + gap
        if sell[t]:
            v = ls[t - 1] if t >= 1 else -1
            S[t] = v >= 0 and lb[t] >= v + gap
        if t >= 1 and buy[t - 1]:
            v = lb[t - 2] if t >= 2 else -1
            CB[t] = v >= 0 and ls[t] >= v + 3
            CB2[t] = v >= 0 and ((sell[t] and v < t - 2) or (not sell[t] and ls[t] >= 0 and ls[t] >= v + 3))
        if t >= 1 and sell[t - 1]:
            v = ls[t - 2] if t >= 2 else -1
            CS[t] = v >= 0 and lb[t] >= v + 3
    return B, S, CB, CS, CB2


def test_label_and_confirmed_closed_forms_on_random_raw_signals():
    """3,000 random raw-signal sequences (never both on one bar; densities 2-60 %): the labels are the closed form
    w >= v + 2 (``label_filter="alternate"``: w >= v + 1) and the Confirmed alarms the closed form w >= v + 3, in the
    specification's two-case form as well; 0 mismatches."""
    rng = np.random.default_rng(2026)
    for i in range(3000):
        n = int(rng.integers(5, 160))
        p = float(rng.uniform(0.02, 0.6))
        u = rng.random(n)
        buy, sell = u < p / 2, (u >= p / 2) & (u < p)
        lab = AT.labels(buy, sell)
        B, S, CB, CS, CB2 = closed_forms(buy, sell)
        assert np.array_equal(lab["BUY"], B) and np.array_equal(lab["SELL"], S), i
        assert np.array_equal(lab["confirmed_buy"], CB) and np.array_equal(lab["confirmed_sell"], CS), i
        assert np.array_equal(CB, CB2), i
        alt = AT.labels(buy, sell, label_filter="alternate")
        A1, A2, _, _, _ = closed_forms(buy, sell, gap=1)
        assert np.array_equal(alt["BUY"], A1) and np.array_equal(alt["SELL"], A2), i


@pytest.mark.parametrize("ap", [1, 2, 3, 4, 14, 30])
@pytest.mark.parametrize("tr0", ["na", "hl"])
@pytest.mark.parametrize("atr_ma", ["sma", "rma"])
@pytest.mark.parametrize("novolumedata", [False, True])
def test_warm_up_first_values(ap, tr0, atr_ma, novolumedata):
    """The first bar with a value, NaN before and none after (random bars, positive volumes): the ATR at F = ap (ap - 1
    with ``tr0="hl"``, either average), the levels and the line at F, ``at2`` at F + 2; the MFI sums at ap - 1 (MFI
    branch), the RSI at ap (RSI branch), the other branch na throughout; no raw signal before F + 3, no cross before
    F + 1, no "after" cross before F + 2, no label or alarm before F + 6, no counter before the first raw signal."""
    b = random_bars(220, 11)
    v = volume(220, 12)
    out = AT.at(*b, v, ap=ap, tr0=tr0, atr_ma=atr_ma, novolumedata=novolumedata)
    F = ap if tr0 == "na" else ap - 1
    first = {"tr": 1 if tr0 == "na" else 0, "atr": F, "upT": F, "downT": F, "at": F, "at2": F + 2, "tp": 0}
    if novolumedata:
        first["rsi"] = ap
        assert np.isnan(out["upper"]).all() and np.isnan(out["lower"]).all() and np.isnan(out["mfi"]).all()
    else:
        first.update(upper=ap - 1, lower=ap - 1, mfi=ap - 1)
        assert np.isnan(out["rsi"]).all()
    for k, f in first.items():
        assert np.isnan(out[k][:f]).all() and np.isfinite(out[k][f:]).all(), (k, f)
    osc_first = ap if novolumedata else ap - 1
    assert not out["up_mode"][:osc_first].any()
    for k, f in (("raw_buy", F + 3), ("raw_sell", F + 3), ("price_cross", F + 1), ("candle_over", F + 1),
                 ("candle_under", F + 1), ("price_cross_after", F + 2), ("candle_over_after", F + 2),
                 ("candle_under_after", F + 2), ("BUY", F + 6), ("SELL", F + 6), ("confirmed_buy", F + 6),
                 ("confirmed_sell", F + 6)):
        assert not out[k][:f].any(), k
    first_raw = min(ev(out["raw_buy"] | out["raw_sell"]) or [220])
    for k in AT.INT_KEYS:
        assert np.all(out[k][:first_raw] == NA), k
    assert set(np.unique(out["color"])) <= {-1, 1} and np.all(out["color"][:F + 2] == -1)


def test_sources():
    """L9's ``src`` (the RSI branch only) as Pine v5's built-ins: close by default; hl2, hlc3 (left to right), ohlc4,
    hlcc4 and the four prices. The open is read only by "open" and "ohlc4" in the RSI branch (moved by a wave, not a
    constant: the RSI reads changes only)."""
    o, h, lo, c = random_bars(400, 12)
    assert same(AT.source(o, h, lo, c), c)
    assert same(AT.source(o, h, lo, c, "hl2"), (h + lo) / 2.0)
    assert same(AT.source(o, h, lo, c, "hlc3"), ((h + lo) + c) / 3.0)
    assert same(AT.source(o, h, lo, c, "hlc3", "rtl"), (h + (lo + c)) / 3.0)
    assert same(AT.source(o, h, lo, c, "ohlc4"), (o + h + lo + c) / 4.0)
    assert same(AT.source(o, h, lo, c, "hlcc4"), (h + lo + c + c) / 4.0)
    for name, x in (("open", o), ("high", h), ("low", lo), ("close", c)):
        assert same(AT.source(o, h, lo, c, name), x)
    for bad in ("HL2", "hl3", None, 4):
        with pytest.raises(ValueError):
            AT.source(o, h, lo, c, bad)
    base = AT.at(o, h, lo, c, novolumedata=True)
    for src in AT.SOURCES:
        out = AT.at(o, h, lo, c, novolumedata=True, src=src)
        assert same(out["rsi"], I.rsi(AT.source(o, h, lo, c, src), 14)), src
        assert same(out["atr"], base["atr"]) and same(out["tp"], base["tp"]), src
        moved = AT.at(o + 5.0 * np.sin(np.arange(len(o))), h, lo, c, novolumedata=True, src=src)
        assert outputs_equal(moved, out) == (src not in ("open", "ohlc4")), src


def test_event_structure():
    """On random walks and gapped regimes: never a raw buy and a raw sell on one bar; labels only on raw signals;
    Potential = label with ``showsignalsk``; K1 is 0 exactly on raw buys and O1 = K1 one bar later; a Confirmed alarm
    only after a raw signal of its side; the line never falls in up mode and never rises in down mode; it is never
    below upT in up mode, never above downT in down mode; the colour is +-1; ``at2`` is the line two bars back; the
    "after" alerts are the alerts one bar later; ``showsignalsk=False`` blanks the labels only."""
    for name in ("walk", "walk_unit", "regimes", "regimes_half"):
        b, v = SERIES[name]()
        out = AT.at(*b, v)
        rb, rs = out["raw_buy"], out["raw_sell"]
        assert not (rb & rs).any() and rb.sum() > 10 and rs.sum() > 10
        assert not (out["BUY"] & ~rb).any() and not (out["SELL"] & ~rs).any() and out["BUY"].sum() > 3
        assert np.array_equal(out["BUY"], out["potential_buy"]) and np.array_equal(out["SELL"], out["potential_sell"])
        assert np.array_equal(out["K1"] == 0, rb) and np.array_equal(out["K2"] == 0, rs)
        assert out["O1"][0] == NA and np.array_equal(out["O1"][1:], out["K1"][:-1])
        assert out["O2"][0] == NA and np.array_equal(out["O2"][1:], out["K2"][:-1])
        assert not out["confirmed_buy"][0] and not (out["confirmed_buy"][1:] & ~rb[:-1]).any()
        assert not out["confirmed_sell"][0] and not (out["confirmed_sell"][1:] & ~rs[:-1]).any()
        a, up = out["at"], out["up_mode"]
        step = a[15:] - a[14:-1]
        assert np.all(step[up[15:]] >= 0.0) and np.all(step[~up[15:]] <= 0.0)
        assert np.all(a[14:][up[14:]] >= out["upT"][14:][up[14:]])
        assert np.all(a[14:][~up[14:]] <= out["downT"][14:][~up[14:]])
        assert set(np.unique(out["color"])) == {-1, 1} and same(out["at2"], I.hist(a, 2))
        for k in ("price_cross", "candle_over", "candle_under"):
            assert not out[k + "_after"][0] and np.array_equal(out[k + "_after"][1:], out[k][:-1]), k
        hidden = AT.at(*b, v, showsignalsk=False)
        assert not hidden["BUY"].any() and not hidden["SELL"].any()
        assert outputs_equal({k: (out[k] if k in ("BUY", "SELL") else hidden[k]) for k in AT.KEYS}, out)


def test_output_keys_dtypes_copies_and_lengths():
    b, v = SERIES["walk"]()
    copies = [x.copy() for x in b] + [v.copy()]
    out = AT.at(*b, v)
    n = len(v)
    assert tuple(out) == AT.KEYS and len(AT.KEYS) == 31 and len(set(AT.KEYS)) == 31
    assert set(AT.FLOAT_KEYS) | set(AT.INT_KEYS) | set(AT.BOOL_KEYS) | {"color"} == set(AT.KEYS)
    for k, x in out.items():
        assert isinstance(x, np.ndarray) and x.shape == (n,), k
        want = (np.float64 if k in AT.FLOAT_KEYS else np.int64 if k in AT.INT_KEYS else
                np.int8 if k == "color" else np.bool_)
        assert x.dtype == want, k
    assert all(np.array_equal(a, x) for a, x in zip(b + [v], copies))       # the inputs are left alone
    assert outputs_equal(AT.at(*[list(x) for x in b], list(v)), out)       # lists are fine
    assert outputs_equal(AT.at(b[0] * 0.0 + 7.0, *b[1:], v), out)          # the MFI branch never reads the open
    keys = list(AT.KEYS)
    for i, k in enumerate(keys):                                           # no two keys share memory
        for j in keys[i + 1:]:
            assert not np.shares_memory(out[k], out[j]), (k, j)
    out["at"][:] = 0.0                                                     # nothing is shared between calls
    assert not np.all(AT.at(*b, v)["at"][14:] == 0.0)
    full = AT.at(*b, v)
    for m in range(0, 31):
        tiny = AT.at(*[x[:m] for x in b], v[:m])
        assert all(x.shape == (m,) for x in tiny.values()) and outputs_equal(tiny, full, m), m
    empty = AT.at([], [], [], [], [])
    assert all(x.shape == (0,) for x in empty.values()) and empty["K1"].dtype == np.int64


def test_input_validation():
    b, v = SERIES["walk"]()
    n = len(v)
    with pytest.raises(ValueError):
        AT.at(b[0], b[1], b[2], b[3][:-1], v)
    for i in range(4):
        for bad_value in (np.nan, np.inf):
            bad = [x.copy() for x in b]
            bad[i][50] = bad_value
            with pytest.raises(ValueError):
                AT.at(*bad, v)
    with pytest.raises(ValueError):
        AT.at(*[np.vstack([x, x]) for x in b], v)
    for bad_v in (np.ones(n + 1), np.ones((n, 2)), None):
        with pytest.raises(ValueError):
            AT.at(*b, bad_v)
    with pytest.raises(ValueError):
        AT.at(*b, np.ones(n + 1), novolumedata=True)                     # not read, but checked for its length
    refused = {
        "coeff": (math.inf, -math.inf, math.nan, True, "1", None),
        "ap": (0, -3, 2.5, True, np.bool_(True), "14", None, math.inf, math.nan),
        "src": ("Close", "hl3", 5, None),
        "showsignalsk": (1, "yes", None),
        "novolumedata": (0, "no", None),
        "atr_ma": ("ema", None, True),
        "tr0": ("zero", None, 0),
        "sma_order": ("numpy", None),
        "switch_strict": (1, None, "True"),
        "mfi_change": ("open", None),
        "mfi_bar0": ("zero", None),
        "tp_order": ("lrt", None),
        "sum_order": ("cumsum", None),
        "mfi_div0": ("inf", None),
        "nz_prev": ("first", None, 0),
        "cross_prev_strict": (0, None),
        "barssince_base": (2, -1, True, 1.0, "0", None),
        "barssince_none": ("nan", None, 0),
        "label_filter": ("alt", None),
        "confirmed": ("lag", None),
    }
    for k, values in refused.items():
        for x in values:
            with pytest.raises(ValueError):
                AT.at(*b, v, **{k: x})
    with pytest.raises(TypeError):
        AT.at(*b, v, timeframe="")                                        # no other input is ported
    base = AT.at(*b, v)
    for kw in ({"ap": 14.0}, {"ap": np.int64(14)}, {"coeff": 1}, {"coeff": np.float32(1.0)},
               {"showsignalsk": np.bool_(True)}, {"novolumedata": np.bool_(False)}, {"barssince_base": np.int64(0)},
               {"switch_strict": np.bool_(False)}):
        assert outputs_equal(AT.at(*b, v, **kw), base), kw
    AT.at(*b, v, coeff=0.0)                                               # the input has no bounds
    AT.at(*b, v, coeff=-2.0)


def test_helpers_validation():
    """The public helpers refuse what ``at`` refuses: non-bool or 2-D raw signals, series of different lengths,
    unknown readings, a length below 1."""
    buy = np.zeros(10, bool)
    for bad in (np.zeros(10), np.zeros((2, 5), bool), [0, 1]):
        with pytest.raises(ValueError):
            AT.barssince(bad)
    with pytest.raises(ValueError):
        AT.labels(buy, np.zeros(9, bool))
    with pytest.raises(ValueError):
        AT.labels(buy, buy, label_filter="x")
    with pytest.raises(ValueError):
        AT.labels(buy, buy, showsignalsk=1)
    with pytest.raises(ValueError):
        AT.barssince(buy, base=2)
    with pytest.raises(ValueError):
        AT.alpha_line(buy, np.zeros(10), np.zeros(9))
    with pytest.raises(ValueError):
        AT.alpha_line(buy, np.zeros(10), np.zeros(10), nz_prev="x")
    tp = np.linspace(100.0, 110.0, 10)
    for kw in ({"length": 0}, {"bar0": "x"}, {"sum_order": "x"}, {"div0": "x"}, {"change": np.zeros(9)}):
        with pytest.raises(ValueError):
            AT.mfi(tp, np.ones(10), **kw)
    with pytest.raises(ValueError):
        AT.mfi(tp, np.ones(9))
    with pytest.raises(ValueError):
        AT.true_range(tp, tp, tp, tr0="x")
    up = np.array([True, False, True])
    assert same(AT.alpha_line(up, [1.0, 2.0, 3.0], [5.0, 4.0, 6.0]), [1.0, 1.0, 3.0])
    assert same(AT.alpha_line(up, [NAN, 2.0, 3.0], [NAN, 4.0, 6.0]), [NAN, 0.0, 3.0])
    assert same(AT.alpha_line(up, [NAN, 2.0, 3.0], [NAN, 4.0, 6.0], "level"), [NAN, 4.0, 4.0])


def test_defaults_and_readings_tables():
    assert AT.DEFAULTS == {"coeff": 1.0, "ap": 14, "src": "close", "showsignalsk": True, "novolumedata": False}
    assert AT.READINGS == {"atr_ma": "sma", "tr0": "na", "sma_order": "pine", "switch_strict": False,
                           "mfi_change": "hlc3", "mfi_bar0": "both", "tp_order": "ltr", "sum_order": "pine",
                           "mfi_div0": "ieee", "nz_prev": "zero", "cross_prev_strict": False, "barssince_base": 0,
                           "barssince_none": "na", "label_filter": "script", "confirmed": "script"}
    for k, opts in AT.CHOICES.items():
        assert AT.READINGS[k] == opts[0], k
    b, v = SERIES["walk"]()
    assert outputs_equal(AT.at(*b, v, **AT.DEFAULTS, **AT.READINGS), AT.at(*b, v))


# ───────────────────────────── 3. the port against the transcription ─────────────────────────────

@pytest.mark.parametrize("name", sorted(SERIES))
def test_port_equals_the_transcription_with_the_defaults(name):
    b, v = SERIES[name]()
    port = AT.at(*b, v)
    assert outputs_equal(port, PineScript().run(*b, v))
    assert port["raw_buy"].sum() > 10 and port["BUY"].sum() > 2


@pytest.mark.parametrize("name", sorted(HAND))
def test_port_equals_the_transcription_on_the_hand_paths(name):
    make, kw = HAND[name]
    b, v = make()
    for extra in ({}, {"novolumedata": True}, {"tr0": "hl"}, {"cross_prev_strict": True}):
        assert outputs_equal(AT.at(*b, v, **kw, **extra), PineScript(**kw, **extra).run(*b, v)), extra


@pytest.mark.parametrize("ap", [1, 2, 4, 14, 30])
@pytest.mark.parametrize("coeff", [0.0, 0.5, 1.0, 2.5, -1.0])
@pytest.mark.parametrize("novolumedata", [False, True])
def test_port_equals_the_transcription_over_the_input_grid(ap, coeff, novolumedata):
    for b, v in ((random_bars(1000, 21), volume(1000, 22, "ints")),
                 (regime_bars(1000, 23, grid=0.5), volume(1000, 24, "zeros"))):
        kw = dict(ap=ap, coeff=coeff, novolumedata=novolumedata)
        assert outputs_equal(AT.at(*b, v, **kw), PineScript(**kw).run(*b, v)), kw


READING_CASES = [
    dict(atr_ma="rma"), dict(atr_ma="rma", tr0="hl"), dict(tr0="hl"), dict(sma_order="running"),
    dict(switch_strict=True), dict(mfi_change="close"), dict(mfi_bar0="neither"), dict(mfi_bar0="na"),
    dict(mfi_bar0="neither", tr0="hl"), dict(tp_order="rtl"), dict(sum_order="running"), dict(mfi_div0="na"),
    dict(nz_prev="level"), dict(cross_prev_strict=True), dict(barssince_base=1), dict(barssince_none="zero"),
    dict(label_filter="alternate"), dict(confirmed="label_lag"), dict(showsignalsk=False),
    dict(atr_ma="rma", tr0="hl", nz_prev="level", cross_prev_strict=True),
    dict(sma_order="running", sum_order="running", tp_order="rtl", mfi_div0="na", switch_strict=True),
    dict(barssince_base=1, barssince_none="zero", label_filter="alternate", confirmed="label_lag"),
    dict(novolumedata=True, src="hlc3", tp_order="rtl", tr0="hl", nz_prev="level"),
    dict(mfi_change="close", mfi_bar0="na", ap=1, coeff=0.0),
    dict(sma_order="running", atr_ma="sma", tr0="hl", ap=3, coeff=0.5, mfi_bar0="neither"),
]


@pytest.mark.parametrize("kw", READING_CASES, ids=lambda d: ",".join(f"{k}={x}" for k, x in d.items()))
def test_port_equals_the_transcription_under_every_reading(kw):
    for b, v in (SERIES["walk"](), SERIES["walk_half"](), SERIES["regimes"](), whipsaw_path(), zl_path()):
        assert outputs_equal(AT.at(*b, v, **kw), PineScript(**kw).run(*b, v)), kw


@pytest.mark.parametrize("src", AT.SOURCES)
def test_port_equals_the_transcription_for_every_source(src):
    for b, v in (SERIES["walk"](), SERIES["regimes_half"]()):
        for nov in (True, False):
            assert outputs_equal(AT.at(*b, v, src=src, novolumedata=nov),
                                 PineScript(src=src, novolumedata=nov).run(*b, v)), (src, nov)


def test_ties_occur_on_the_coarse_grid_and_every_strictness_reading_moves_something():
    """On a 0.5 grid with coeff 0 the line sits on lows and highs, so flat stretches of the line (``at[t-1] ==
    at[t-3]``) and closes exactly on the line occur often; the strict cross reading changes raw signals and price
    crosses there. An MFI of exactly 50 is rare on random bars (2 of 3,000 here, with a constant volume; fifty_path
    makes it systematic): ``switch_strict`` changes the mode on exactly those bars."""
    b = random_bars(3000, 31, grid=0.5, vol=0.7)
    v = volume(3000, 32, "const")
    kw = dict(ap=4, coeff=0.0)
    out = AT.at(*b, v, **kw)
    a = out["at"]
    assert np.sum(a[1:-2] == a[3:]) > 100                                  # at[t-1] == at[t-3] (t = 3 ..)
    assert np.sum(b[3] == a) > 20                                          # closes on the line
    st = AT.at(*b, v, cross_prev_strict=True, **kw)
    assert not np.array_equal(st["raw_buy"], out["raw_buy"]) and not np.array_equal(st["price_cross"],
                                                                                   out["price_cross"])
    fifty = out["mfi"] == 50.0
    assert fifty.sum() >= 1
    assert np.array_equal(AT.at(*b, v, switch_strict=True, **kw)["up_mode"] != out["up_mode"], fifty)
    for alt in ({"cross_prev_strict": True}, {"switch_strict": True}):
        assert outputs_equal(AT.at(*b, v, **kw, **alt), PineScript(**kw, **alt).run(*b, v)), alt


def test_every_reading_changes_something_somewhere():
    """Each keyword is live: on the hand paths of section 1 or on random bars its alternative changes at least one
    output (the specification's sharpness list among them: Wilder's ATR, TR[0] = high - low, ``>`` at 50, nz
    replaced by the first level, the w >= v + 1 filter, Confirmed as the label one bar later)."""
    paths = [(SERIES["walk"](), {}), (SERIES["walk_half"](), {}), (zl_path(), dict(ap=4)),
             (fifty_path(), dict(ap=4)), (whipsaw_path(), dict(ap=4, coeff=0.0)),
             ((calm([100.0 + t for t in range(12)]), np.ones(12)), dict(ap=4)),
             ((bars([(101.0, 99.0, 100.0)] * 8), np.ones(8)), dict(ap=4, tr0="hl"))]
    alternatives = dict(atr_ma="rma", tr0="hl", sma_order="running", switch_strict=True, mfi_change="close",
                        mfi_bar0="neither", tp_order="rtl", sum_order="running", mfi_div0="na", nz_prev="level",
                        cross_prev_strict=True, barssince_base=1, barssince_none="zero", label_filter="alternate",
                        confirmed="label_lag")
    assert set(alternatives) == set(AT.READINGS)
    for k, x in alternatives.items():
        moved = any(not outputs_equal(AT.at(*b, v, **base), AT.at(*b, v, **{**base, k: x})) for (b, v), base in paths)
        assert moved, k
    assert any(not outputs_equal(AT.at(*b, v, **base), AT.at(*b, v, **{**base, "mfi_bar0": "na"}))
               for (b, v), base in paths)


# ───────────────────────────── 4. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("name", ["walk", "walk_half", "regimes"])
def test_outputs_to_t_do_not_change_when_the_bars_after_t_are_removed(name):
    b, v = SERIES[name]()
    for kw in ({}, {"novolumedata": True}, {"tr0": "hl", "nz_prev": "level", "confirmed": "label_lag"},
               {"sma_order": "running", "sum_order": "running", "ap": 5}):
        full = AT.at(*b, v, **kw)
        sig = ev(full["raw_buy"] | full["raw_sell"])
        lab = ev(full["BUY"] | full["SELL"])
        cuts = [0, 1, 2, 12, 13, 14, 15, 16, 17, 30, 500, sig[0], sig[0] + 1, lab[0], lab[0] + 1, sig[-1],
                len(v) - 1]
        for T in cuts:
            part = AT.at(*[x[:T + 1] for x in b], v[:T + 1], **kw)
            assert outputs_equal(part, full, T + 1), (kw, T)


# ───────────────────────────── 5. third opinions ─────────────────────────────

def test_the_house_helpers_bit_for_bit():
    """Study 1's verified helpers give the same floats: ``atr`` = ``tradeiq_ind.sma`` of the true range with bar 0 na
    (``tradeiq_ind.atr`` = the readings ``atr_ma="rma", tr0="hl"``), the RSI branch = ``tradeiq_ind.rsi``, the MFI sums
    = ``tradeiq_ind.math_sum``, the raw signals and the alerts = ``tradeiq_ind.crossover`` / ``crossunder`` /
    ``cross``; the transcription agrees with all of them."""
    for name in ("walk", "regimes_half"):
        b, v = SERIES[name]()
        o, h, lo, c = b
        for ap in (1, 3, 14, 30):
            out = AT.at(*b, v, ap=ap)
            tr = I.true_range(h, lo, c)
            tr[0] = NAN
            assert same(out["tr"], tr) and same(out["atr"], I.sma(tr, ap)), ap
            assert same(AT.at(*b, v, ap=ap, atr_ma="rma", tr0="hl")["atr"], I.atr(h, lo, c, ap)), ap
            assert same(AT.at(*b, v, ap=ap, atr_ma="rma")["atr"], I.rma(tr, ap)), ap
            assert same(AT.at(*b, ap=ap, novolumedata=True)["rsi"], I.rsi(c, ap)), ap
            tp = out["tp"]
            d = tp - I.hist(tp, 1)
            with np.errstate(invalid="ignore"):
                assert same(out["upper"], I.math_sum(v * np.where(d <= 0.0, 0.0, tp), ap)), ap
                assert same(out["lower"], I.math_sum(v * np.where(d >= 0.0, 0.0, tp), ap)), ap
            a = out["at"]
            a1 = I.hist(a, 1)
            assert np.array_equal(out["raw_buy"], I.crossover(a, I.hist(a, 2)))
            assert np.array_equal(out["raw_sell"], I.crossunder(a, I.hist(a, 2)))
            assert np.array_equal(out["price_cross"], I.cross(c, a))
            assert np.array_equal(out["candle_over"], I.crossover(lo, a))
            assert np.array_equal(out["candle_under"], I.crossunder(h, a))
            assert np.array_equal(out["price_cross_after"], I.cross(I.hist(c, 1), a1))
            assert np.array_equal(out["candle_over_after"], I.crossover(I.hist(lo, 1), a1))
            assert np.array_equal(out["candle_under_after"], I.crossunder(I.hist(h, 1), a1))
