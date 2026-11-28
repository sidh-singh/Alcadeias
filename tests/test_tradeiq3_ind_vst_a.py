"""
Port A of Volume SuperTrend AI (``backtesting/research/tradeiq3_ind_vst.py``): its own tests, on synthetic bars only.

1. One test per trap of the specification (``backtest_results/tradeiq_supertrend/survey/spec_vstai.md`` section 8,
   traps 1-19), named after it, on hand-made bars, bands, lines or labels whose values are worked out in the
   docstrings. The band logic and the vote are also tested through the port's own steps (``VST.bands``, ``VST.vote``)
   on hand-made raw bands, lines and labels, where an exact tie or an exact level is easy to write down. Each test
   also runs the wrong reading and checks that it answers differently: through the port's reading keyword, or, for
   the misreadings that are not readings of the script (hl2 for the close, one combined sum for the centre, the
   current bar left out of the vote, a label with ``>=``, a 0.5 threshold, the previous bar's vote for a triangle,
   other labels before bar 0), through ``PineScript``, a plain-Python bar-by-bar transcription of the script's
   computing lines with one object per Pine call site (``pine_wma``, ``pine_sma``, ``pine_ema``, ``pine_rma`` and
   ``pine_atr`` of TradingView's reference, written again here).
2. The spec's warm-up table and the rest of its checklist: first values for several lengths and window sizes, the
   zero-volume path, the event structure, the closed form of the vote, the contract (keys, dtypes, copies, lengths
   0-130) and input validation.
3. The port against the transcription, bit for bit with NaN on the same bars: random walks with integer, decimal and
   heartbeat volumes, fine and coarse price grids, trending / flat / frozen stretches, zero-volume windows; len 1, 2,
   3, 10; k 1, 3, n; n_ 2, 3, 10; the five centres; every reading alone and composed.
4. Truncation invariance: the outputs up to bar T do not change when the bars after T are removed.
5. Third opinions: study 1's verified ``tradeiq_ind.wma`` / ``atr`` / ``sma`` / ``ema`` / ``rma``, and the closed form
   of the vote (spec section 4, "What the AI amounts to") with ``numpy.argsort(kind="stable")``.

Line numbers l. are those of the plain-text copy of the owner's script. No market data is loaded.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from backtesting.research import tradeiq3_ind_vst as VST
from backtesting.research import tradeiq_ind as I

NAN = math.nan


def same(a, b) -> bool:
    """Equal values (bit for bit up to the sign of zero), NaN where the other is NaN, same shape."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def key_equal(k, a, b) -> bool:
    a, b = np.asarray(a), np.asarray(b)
    if k in VST.FLOAT_KEYS:
        return same(a, b)
    return a.dtype == b.dtype and np.array_equal(a, b)


def outputs_equal(x, y, upto=None) -> bool:
    """Every key of the contract equal (floats bit for bit, NaN to NaN; int8 / bool exactly), on bars [0, upto)."""
    for k in VST.KEYS:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if upto is not None:
            a, b = a[:upto], b[:upto]
        if not key_equal(k, a, b):
            return False
    return True


def differing(x, y):
    """The keys whose arrays differ."""
    return [k for k in VST.KEYS if not key_equal(k, x[k], y[k])]


def flips(out):
    """(bar, new direction) of every change of ``dir``."""
    d = out["dir"]
    return [(int(t), int(d[t])) for t in np.flatnonzero(d[1:] != d[:-1]) + 1]


# ───────────────────────────── the transcription (the script, bar by bar) ─────────────────────────────

class _Wma:
    """One ``ta.wma`` call site: the values it was called with, bar by bar, and its result: ``pine_wma``'s loop (for
    i = 0 .. n - 1: ``weight = (n - i) * n``, ``norm := norm + weight``, ``sum := sum + x[i] * weight``; ``sum / norm``)
    over the window the reading ``na`` gives: the last n bars (``"propagate"``: an na makes the loop na), the last n
    non-na values (``"skip"``), or the last n bars with each na replaced by the last non-na value before it, na on an
    na bar and before n non-na values (``"fill"``)."""

    def __init__(self, n, weights="reference", na="propagate"):
        self.n, self.plain, self.na = n, weights == "plain", na
        self.vals, self.kept, self.filled = [], [], []

    def _loop(self, newest_first):
        norm = 0.0
        total = 0.0
        for i in range(self.n):
            weight = float(self.n - i) if self.plain else float((self.n - i) * self.n)
            norm = norm + weight
            total = total + newest_first[i] * weight
        return total / norm

    def __call__(self, x):
        n = self.n
        self.vals.append(x)
        if x == x:
            self.kept.append(x)
            self.filled.append(x)
        else:
            self.filled.append(self.filled[-1] if self.filled else NAN)
        if self.na == "propagate":
            return NAN if len(self.vals) < n else self._loop(self.vals[-1:-n - 1:-1])
        if self.na == "skip":
            return NAN if len(self.kept) < n else self._loop(self.kept[-1:-n - 1:-1])
        if x != x or len(self.kept) < n:
            return NAN
        return self._loop(self.filled[-1:-n - 1:-1])


class _Sma:
    """``pine_sma``: ``sum := sum + x[i] / n`` for i = 0 (this bar) .. n - 1; na with fewer than n values."""

    def __init__(self, n):
        self.n, self.vals = n, []

    def __call__(self, x):
        self.vals.append(x)
        if len(self.vals) < self.n:
            return NAN
        s = 0.0
        for i in range(self.n):
            s = s + self.vals[-1 - i] / self.n
        return s


class _Rma:
    """``pine_rma``: ``na(sum[1]) ? ta.sma(src, n) : alpha * src + (1 - alpha) * nz(sum[1])``, alpha = 1 / n."""

    def __init__(self, n):
        self.n, self.sma, self.prev = n, _Sma(n), NAN

    def __call__(self, x):
        s = self.sma(x)
        alpha = 1.0 / self.n
        v = s if self.prev != self.prev else alpha * x + (1 - alpha) * self.prev
        self.prev = v
        return v


class _Ema:
    """``pine_ema`` (seed ``"first"``: ``na(sum[1]) ? src : alpha * src + (1 - alpha) * nz(sum[1])``, alpha =
    2 / (n + 1)); seed ``"sma"``: na until n values, then their ``pine_sma``, then the same update."""

    def __init__(self, n, seed):
        self.n, self.seed, self.sma, self.prev = n, seed, _Sma(n), NAN

    def __call__(self, x):
        s = self.sma(x)
        alpha = 2 / (self.n + 1)
        start = x if self.seed == "first" else s
        v = start if self.prev != self.prev else alpha * x + (1 - alpha) * self.prev
        self.prev = v
        return v


def _div(a, b):
    """Pine's ``a / b`` for the centre: 0 / 0 is na (Python would raise)."""
    if b == 0.0:
        assert a == 0.0 or a != a
        return NAN
    return a / b


class PineScript:
    """
    The script's computing lines (l.25, 56-83, 87-96, 100-142, 146, 178-181) transcribed bar by bar in plain Python
    floats, one object per call site; ``run`` returns the contract's arrays plus ``lo_raw`` / ``hi_raw``. Keywords: the
    script's inputs and the port's readings (same names, same defaults), and misreadings that are not readings of the
    script, used to show that the trap tests are sharp:

    * ``src``: ``"close"`` (the script) or ``"hl2"`` in the centre's product (trap 2);
    * ``one_sum``: the WMA centre as one combined sum ``sum(close x volume x w) / sum(volume x w)`` (trap 2);
    * ``vote_self``: False leaves the current bar out of the vote (its window is lags 1 .. n; trap 8);
    * ``label_ge``: the label with ``>=`` (section 9);
    * ``threshold``: 0.5 reads the vote as bullish when ``knn >= 0.5`` and bearish below (trap 12);
    * ``tri_prev_vote``: the triangles read the previous bar's vote (trap 16);
    * ``label_pre``: the label of a bar before bar 0 (0, the script; 1 or NaN: trap 11).
    """

    OPTS = dict(src="close", one_sum=False, vote_self=True, label_ge=False, threshold=None, tri_prev_vote=False,
                label_pre=0)

    def __init__(self, **kw):
        self.p = dict(VST.DEFAULTS)
        self.p.update(VST.READINGS)
        self.o = dict(self.OPTS)
        for key, val in kw.items():
            if key in self.o:
                self.o[key] = val
            elif key in self.p:
                self.p[key] = val
            else:
                raise TypeError(key)

    def _swap(self, a, ia, b, ib):
        """l.118 under the readings: should (b, ib) move before (a, ia)?"""
        oldest = self.p["ties"] == "oldest"
        if a != a or b != b:
            if self.p["na_distance"] == "barrier":
                return False                                   # a comparison with na is false
            if a != a and b != b:
                return oldest and ia < ib
            return a != a                                      # na after every number
        if a > b:
            return True
        return a == b and oldest and ia < ib

    def run(self, o, h, l, c, v):
        P, S = self.p, self.o
        h, l, c, v = ([float(x) for x in np.asarray(a, np.float64)] for a in (h, l, c, v))
        L, f = int(P["length"]), float(P["factor"])
        k = int(P["k"])
        n = max(k, int(P["n_"]))                                          # l.25
        ma, wts, wna = P["ma_src"], P["wma_weights"], P["wma_na"]
        if ma == "WMA":
            num_site, den_site = _Wma(L, wts, wna), _Wma(L, wts, wna)
        elif ma == "SMA":
            num_site, den_site = _Sma(L), _Sma(L)
        elif ma == "EMA":
            num_site, den_site = _Ema(L, P["ema_seed"]), _Ema(L, P["ema_seed"])
        elif ma == "RMA":
            num_site, den_site = _Rma(L), _Rma(L)
        else:                                                             # VWMA: two ta.vwma calls, four ta.sma
            num_site = (_Sma(L), _Sma(L))
            den_site = (_Sma(L), _Sma(L))
        atr_site = _Rma(L)
        price_site = _Wma(int(P["knn_price_len"]), wts, wna)
        st_site = _Wma(int(P["knn_st_len"]), wts, wna)
        cols = {key: [] for key in VST.KEYS + ("lo_raw", "hi_raw")}
        cvs, vs = [], []
        lo_h = hi_h = st_h = atr_h = c1 = NAN                             # the previous bands, line, ATR, close
        st_hist, lab_hist, col_hist, dir_hist, knn_hist = [], [], [], [], []
        for t in range(len(c)):
            # l.56-61: the centre
            s = c[t] if S["src"] == "close" else (h[t] + l[t]) / 2
            cv = s * v[t]
            cvs.append(cv)
            vs.append(v[t])
            if ma == "VWMA":
                num = _div(num_site[0](cv * v[t]), num_site[1](v[t]))
                den = _div(den_site[0](v[t] * v[t]), den_site[1](v[t]))
            else:
                num, den = num_site(cv), den_site(v[t])
            if S["one_sum"]:
                if len(cvs) < L:
                    vw = NAN
                else:
                    a = b = 0.0
                    for i in range(L):
                        a = a + cvs[-1 - i] * float((L - i) * L)
                        b = b + vs[-1 - i] * float((L - i) * L)
                    vw = _div(a, b)
            else:
                vw = _div(num, den)
            if P["centre"] == "hl2":                                      # the reading: VS-H's hl2 centre
                vw = (h[t] + l[t]) / 2
            # l.63: the ATR over len bars, the true range of bar 0 being high - low
            tr = h[t] - l[t] if t == 0 else max(max(h[t] - l[t], abs(h[t] - c[t - 1])), abs(l[t] - c[t - 1]))
            atr = atr_site(tr)
            # l.64-67
            hi_raw = vw + f * atr
            lo_raw = vw - f * atr
            zero = P["nz_fallback"] == "zero"
            p_lo = lo_h if lo_h == lo_h else (0.0 if zero else lo_raw)
            p_hi = hi_h if hi_h == hi_h else (0.0 if zero else hi_raw)
            # l.69-70
            lo = lo_raw if (lo_raw > p_lo or c1 < p_lo) else p_lo
            hi = hi_raw if (hi_raw < p_hi or c1 > p_hi) else p_hi
            # l.72-81
            gate = atr_h if P["start_atr"] == "previous" else atr
            t_lo, t_hi = (lo, hi) if P["flip_band"] == "current" else (p_lo, p_hi)
            if gate != gate:
                direction = 1
            elif st_h == p_hi:
                direction = -1 if c[t] > t_hi else 1
            else:
                direction = 1 if c[t] < t_lo else -1
            st = lo if direction == -1 else hi                            # l.83
            # l.87-88, l.95
            price = price_site(c[t])
            s_t = st_site(st)
            lab = 1 if ((price >= s_t) if S["label_ge"] else (price > s_t)) else 0
            st_hist.append(st)
            lab_hist.append(lab)
            # l.90-96: data and labels; l.105-137: knn_weighted
            lags = range(1, n + 1) if not S["vote_self"] else range(n)
            data = [st_hist[t - i] if t - i >= 0 else NAN for i in lags]
            labels = [lab_hist[t - i] if t - i >= 0 else S["label_pre"] for i in lags]
            dist = [abs(st - x) for x in data]
            idx = list(range(n))
            for i in range(n - 1):
                for j in range(n - i - 1):
                    if self._swap(dist[j], idx[j], dist[j + 1], idx[j + 1]):
                        dist[j], dist[j + 1] = dist[j + 1], dist[j]
                        idx[j], idx[j + 1] = idx[j + 1], idx[j]
            ws = 0.0
            tw = 0.0
            for i in range(k):
                w = 1 / (dist[i] + 1e-6)
                ws = ws + w * labels[idx[i]]
                tw = tw + w
            knn = ws / tw
            # l.146: the colour; l.178-181: the signals
            if S["threshold"] is None:
                bull, bear = knn == 1, knn == 0
            else:
                bull, bear = knn >= S["threshold"], knn < S["threshold"]
            col = P["up_col"] if bull else (P["dn_col"] if bear else P["ne_col"])
            prev_col = col_hist[-1] if t > 0 else None                     # None: na (the previous colour on bar 0)
            on = P["aisignals"]
            start_up = (col == P["up_col"] and prev_col is not None
                        and (prev_col != P["up_col"] or prev_col == P["ne_col"]) and on)
            start_dn = (col == P["dn_col"] and prev_col is not None
                        and (prev_col != P["dn_col"] or prev_col == P["ne_col"]) and on)
            if S["tri_prev_vote"]:
                vb = t > 0 and knn_hist[-1] == 1
                vs_ = t > 0 and knn_hist[-1] == 0
            else:
                vb, vs_ = bull, bear
            prev_dir = dir_hist[-1] if t > 0 else None
            tri_up = direction == -1 and prev_dir == 1 and vb and on
            tri_dn = direction == 1 and prev_dir == -1 and vs_ and on
            state = 1 if bull else (-1 if bear else 0)
            tie = k < n and dist[k - 1] == dist[k]
            for key, val in (("wcv", num), ("wv", den), ("vw", vw), ("atr", atr), ("lo", lo), ("hi", hi),
                             ("dir", direction), ("st", st), ("price", price), ("st_wma", s_t), ("lab", lab),
                             ("knn", knn), ("nb1", idx[0]), ("nb2", idx[1] if n > 1 else -1),
                             ("nb3", idx[2] if n > 2 else -1), ("tie", tie), ("state", state),
                             ("start_up", start_up), ("start_dn", start_dn), ("tri_up", tri_up), ("tri_dn", tri_dn),
                             ("lo_raw", lo_raw), ("hi_raw", hi_raw)):
                cols[key].append(val)
            col_hist.append(col)
            dir_hist.append(direction)
            knn_hist.append(knn)
            lo_h, hi_h, st_h, atr_h, c1 = lo, hi, st, atr, c[t]
        out = {key: np.array(cols[key], np.float64) for key in VST.FLOAT_KEYS + ("lo_raw", "hi_raw")}
        for key in VST.INT_KEYS:
            out[key] = np.array(cols[key], np.int8)
        for key in VST.BOOL_KEYS:
            out[key] = np.array(cols[key], np.bool_)
        return out


# ───────────────────────────── bars ─────────────────────────────

def bars(closes, vol=100.0, up=0.5, down=0.5):
    """[o, h, l, c, v] from closes: high = close + up, low = close - down, open = the previous close, a constant
    volume (or the given one per bar)."""
    c = np.asarray(closes, np.float64)
    o = np.concatenate((c[:1], c[:-1]))
    v = np.full(len(c), float(vol)) if np.ndim(vol) == 0 else np.asarray(vol, np.float64)
    return [o, c + up, c - down, c, v]


def random_bars(n, seed, grid=None, start=2000.0, vol=1.0, volume="int"):
    """A random walk; volumes: ``"int"`` 1-999, ``"decimal"`` lognormal with 4 decimals, ``"heartbeat"`` about 3,600
    a bar with a coefficient of variation of 0.06 (Exness's BTC tick volume), ``"spiky"`` lognormal with a heavy
    tail."""
    rng = np.random.default_rng(seed)
    c = start + np.cumsum(vol * rng.standard_normal(n))
    h = c + np.abs(vol * rng.standard_normal(n))
    lo = c - np.abs(vol * rng.standard_normal(n))
    o = np.concatenate(([c[0]], c[:-1])) + 0.1 * vol * rng.standard_normal(n)
    if grid is not None:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
    h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    if volume == "int":
        v = rng.integers(1, 1000, n).astype(np.float64)
    elif volume == "decimal":
        v = np.round(rng.lognormal(1.0, 1.0, n), 4)
    elif volume == "heartbeat":
        v = np.round(3600.0 * (1.0 + 0.06 * rng.standard_normal(n)))
    else:
        v = np.round(np.exp(rng.normal(4.0, 1.5, n)), 2)
    return [o, h, lo, c, v]


def regime_bars(n, seed, grid=None, zero_runs=0):
    """Trending, flat and gapped stretches: segments of 30-120 bars drifting -0.6, 0 or +0.6 a bar, each opened by a
    gap of +-15; half of the flat segments are frozen (open = high = low = close: the band holds, the line repeats,
    distances tie). ``zero_runs`` windows of 10-14 zero volumes are put after bar 150 (the na path)."""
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
    v = rng.integers(1, 500, n).astype(np.float64)
    for _ in range(zero_runs):
        s = int(rng.integers(150, max(151, n - 20)))
        v[s:s + int(rng.integers(10, 15))] = 0.0
    return [o, h, lo, c, v]


def na300():
    """A steady rise (close +0.25 a bar, high / low +-0.5, volume 100), ten zero volumes on bars 291-300, a drop of 30
    on bar 299 below the held lower band, a jump of 70 on bar 300 above the held upper band, then the rise again.
    Bar 299 flips the line down (+1) onto the upper band; on bar 300 the centre is 0 / 0, the previous close is below
    the lower band, so the lower band takes the na raw band, and the close above the held upper band flips the line
    up onto that na band: the line is na on bar 300 only (spec trap 6's "an na ST at bar 300")."""
    t = np.arange(420, dtype=np.float64)
    c = 1000.0 + 0.25 * t
    c[299] = c[298] - 30.0
    c[300] = c[298] + 40.0
    c[301:] = c[300] + 0.25 * (t[301:] - 300.0)
    h, lo = c + 0.5, c - 0.5
    h[299], lo[299] = c[298], c[299] - 0.5
    h[300], lo[300] = c[300] + 0.5, c[299]
    o = np.concatenate((c[:1], c[:-1]))
    v = np.full(420, 100.0)
    v[291:301] = 0.0
    return [o, h, lo, c, v]


def hand12():
    """12 hand bars (closes and volumes; high = close + 1.5, low = close - 0.5, so hl2 = close + 0.5)."""
    c = np.array([100, 101, 102, 101, 103, 104, 102, 105, 106, 104, 107, 108], np.float64)
    v = np.array([10, 20, 30, 40, 10, 20, 50, 10, 30, 20, 40, 10], np.float64)
    return bars(c, v, up=1.5, down=0.5)


def band_inputs(lo_raw, hi_raw, close, atr=None):
    a = [np.asarray(x, np.float64) for x in (lo_raw, hi_raw, close)]
    return a + [np.ones(len(a[2])) if atr is None else np.asarray(atr, np.float64)]


# ───────────────────────────── 1. the traps (spec_vstai.md section 8) ─────────────────────────────

def test_trap01_minus_one_is_up_the_line_on_the_lower_band():
    """l.76-83: -1 is UP, drawn with the LOWER band under the price (``ta.supertrend``'s sign; the study's other
    Supertrends use +1 for up). Hand bands (``VST.bands``, raw lower 90 and upper 110 on every bar, an ATR from bar 0):
    the upper band is 0.0 on bar 0 (its previous close is na), so bar 1 tests the upper-band branch (0.0 == 0.0); the
    close 115 of bar 3 flips to -1 with the line at 90 under it; the close 85 of bar 6 flips back to +1 with the line
    at 110 above it. End to end, a steady rise ends on -1 with the line under every low, a steady fall on +1 with the
    line above every high; a triangle up is printed only on a flip to -1."""
    lo_raw, hi_raw, close, atr = band_inputs([90.0] * 8, [110.0] * 8, [100, 100, 100, 115, 100, 100, 85, 100])
    lo, hi, d, st = VST.bands(lo_raw, hi_raw, close, atr)
    assert lo.tolist() == [90.0] * 8
    assert hi.tolist() == [0.0] + [110.0] * 7
    assert d.tolist() == [1, 1, 1, -1, -1, -1, 1, 1] and d.dtype == np.int8
    assert st.tolist() == [0.0, 110.0, 110.0, 90.0, 90.0, 90.0, 110.0, 110.0]
    rise = bars(100.0 + 0.5 * np.arange(300))
    out = VST.vst(*rise)
    assert flips(out) and flips(out)[-1][1] == -1 and out["dir"][-1] == -1
    s = flips(out)[-1][0]
    assert np.all(out["st"][s:] == out["lo"][s:]) and np.all(out["st"][s:] < rise[2][s:])
    fall = bars(400.0 - 0.5 * np.arange(300))
    down = VST.vst(*fall)
    assert np.all(down["dir"] == 1) and np.all(down["st"][9:] == down["hi"][9:])
    assert np.all(down["st"][9:] > fall[1][9:])
    for b in (random_bars(3000, 1), regime_bars(3000, 2)):
        r = VST.vst(*b)
        assert np.all(r["st"][r["dir"] == -1] == r["lo"][r["dir"] == -1])
        assert np.all(r["dir"][r["tri_up"]] == -1) and np.all(r["dir"][r["tri_dn"]] == 1)


def test_trap02_the_centre_is_two_finished_wmas_of_close_x_volume_and_volume():
    """l.59 with len 3 on 12 hand bars: the WMA of close x volume over 3 bars divided by the WMA of the volume over 3
    bars (weights 9, 6, 3, norm 18): num = ((0 + cv[t] * 9) + cv[t-1] * 6) + cv[t-2] * 3, the same for the volume,
    each divided by 18 BEFORE the quotient. Bar 2: num = 42,660 / 18 = 2,370 and den = 420 / 18, so vw =
    101.57142857142858, while one combined sum 42,660 / 420 rounds once to 101.57142857142857: one ulp apart (also on
    bars 3 and 6). The centre is not the close's WMA (the volumes weigh), not hl2's (here hl2 = close + 0.5: about 0.5
    higher), and the combined sum misses bits on random bars."""
    o, h, lo, c, v = hand12()
    out = VST.vst(o, h, lo, c, v, length=3)
    cv = c * v
    for t in range(12):
        if t < 2:
            assert np.isnan(out["vw"][t]) and np.isnan(out["wcv"][t]) and np.isnan(out["wv"][t])
            continue
        num = (((0.0 + cv[t] * 9.0) + cv[t - 1] * 6.0) + cv[t - 2] * 3.0) / 18.0
        den = (((0.0 + v[t] * 9.0) + v[t - 1] * 6.0) + v[t - 2] * 3.0) / 18.0
        assert out["wcv"][t] == num and out["wv"][t] == den and out["vw"][t] == num / den, t
    assert out["wcv"][2] == 2370.0 and out["vw"][2] == 101.57142857142858 and 42660.0 / 420.0 == 101.57142857142857
    one = PineScript(length=3, one_sum=True).run(o, h, lo, c, v)
    assert (np.flatnonzero(one["vw"][2:] != out["vw"][2:]) + 2).tolist() == [2, 3, 6]
    assert np.all(np.abs(one["vw"][2:] - out["vw"][2:]) < 1e-12)
    plain_wma = I.wma(c, 3)
    assert np.sum(np.abs(out["vw"][2:] - plain_wma[2:]) > 0.01) >= 8            # the volumes move the centre
    hl2 = PineScript(length=3, src="hl2").run(o, h, lo, c, v)
    assert np.allclose(hl2["vw"][2:] - out["vw"][2:], 0.5, atol=1e-9)
    assert outputs_equal(out, PineScript(length=3).run(o, h, lo, c, v))
    b = random_bars(2500, 3, volume="decimal")
    port = VST.vst(*b)
    assert outputs_equal(port, PineScript().run(*b))
    alt = PineScript(one_sum=True).run(*b)
    assert np.sum(alt["vw"][9:] != port["vw"][9:]) > 100 and not same(alt["vw"], port["vw"])


def test_trap02b_the_vs_h_control_runs_the_same_pipeline_on_hl2():
    """``centre="hl2"`` (the plan's control VS-H, PREREG 6.7; port B's reading 1): the centre is (high + low) / 2 and
    every other line runs unchanged, so l.63-83 are ``ta.supertrend(3, 10)`` (the reference ``pine_supertrend``: this
    port's band step fed with hl2 -+ 3 x ATR). ``wcv`` and ``wv`` stay the script's averages; without a volume they
    are NaN and nothing else changes; another volume changes only them."""
    o, h, lo, c, v = random_bars(1500, 47, volume="spiky")
    base = VST.vst(o, h, lo, c, v)
    out = VST.vst(o, h, lo, c, v, centre="hl2")
    hl2 = (h + lo) / 2.0
    assert same(out["vw"], hl2) and same(out["wcv"], base["wcv"]) and same(out["wv"], base["wv"])
    atr = I.atr(h, lo, c, 10)
    want = VST.bands(hl2 - 3.0 * atr, hl2 + 3.0 * atr, c, atr)
    for key, w in zip(("lo", "hi", "dir", "st"), want):
        assert key_equal(key, out[key], w), key
    assert not same(out["st"], base["st"]) and flips(out) != flips(base)
    assert outputs_equal(out, PineScript(centre="hl2").run(o, h, lo, c, v))
    none = VST.vst(o, h, lo, c, centre="hl2")
    assert np.isnan(none["wcv"]).all() and np.isnan(none["wv"]).all()
    assert differing(none, out) == ["wcv", "wv"]
    other = VST.vst(o, h, lo, c, random_bars(1500, 48)[4], centre="hl2")
    assert differing(other, out) == ["wcv", "wv"]
    with pytest.raises(ValueError, match="volume is required"):
        VST.vst(o, h, lo, c)                                     # the script's own centre needs the volume


def test_trap03_the_warm_up_bands_and_line_with_len_3():
    """l.66-70, 83 with len 3 (the ATR and the centre from bar 2) on the 12 hand bars: the lower band is 0.0 on bars
    0-1 (the 0.0 fallback holds it: an na raw band is not above 0.0 and the previous close is not below 0.0); the
    upper band is 0.0 on bar 0 (the previous close is na) and NaN on bar 1 (the previous close 100 is above the 0.0
    fallback, so the na raw band is taken); the line follows the upper band (+1): 0.0, NaN, then the band. All three
    are exported as these exact values. Starting the bands at na (``nz_fallback="raw"``, trap 3's alternative) makes
    bars 0-1 NaN and changes nothing from bar 2 on."""
    b = hand12()
    out = VST.vst(*b, length=3)
    assert out["lo"][:2].tolist() == [0.0, 0.0] and out["hi"][0] == 0.0 and np.isnan(out["hi"][1])
    assert out["st"][0] == 0.0 and np.isnan(out["st"][1])
    for key in ("lo", "hi", "st", "vw", "atr"):
        assert np.isfinite(out[key][2:]).all(), key
    assert out["lo"][2] == out["vw"][2] - 3.0 * out["atr"][2] and out["hi"][2] == out["vw"][2] + 3.0 * out["atr"][2]
    assert out["dir"][:3].tolist() == [1, 1, 1]                                    # the previous ATR na through bar 2
    raw = VST.vst(*b, length=3, nz_fallback="raw")
    for key in ("lo", "hi", "st"):
        assert np.isnan(raw[key][:2]).all() and same(raw[key][2:], out[key][2:]), key
    assert differing(out, raw) == ["lo", "hi", "st"]


def test_trap04_the_nz_fallback_is_zero_not_this_bars_raw_band():
    """l.66-67: the one-argument ``nz`` of the previous lower band falls back to 0.0, not to this bar's raw band
    (Kivanc's two-argument fallback). Hand bands (raw lower 90, upper 110, both na on bars 5-7 as after a zero-volume
    window; closes 100, 100, 100, 115 (flip up), 85 (flip down: the line on the upper band), 120, 120, 120):

    * bar 5: the previous close 85 is below the lower band 90, so it takes the na raw band; the upper band holds 110;
      the close 120 above it flips up onto the na lower band: the line is NaN;
    * bar 6: the 0.0 fallback holds the lower band at 0.0 (na is not above 0.0, 120 is not below it); the previous
      line (na) is not the upper band, so the else branch keeps -1 and the line is 0.0; the upper band takes the na raw
      band (120 > 110);
    * bar 7: the previous line 0.0 EQUALS the upper band's 0.0 fallback, so the upper-band branch runs: 120 > na is
      false, +1, and the line is the na upper band (a flip down with no price move);
    * bar 8: the raw bands are back: lower 90 (above the 0.0 fallback), upper 110 (the close is above 0.0); the
      previous line is na, so the else branch: -1 at 90 (a flip up).

    With the raw fallback both bands stay NaN on bars 6-7 (so does the line) and the direction stays -1: no artefact
    flip; the upper band is 110 on bar 0 and the line too (instead of 0.0); from bar 8 the two readings agree."""
    lo_raw = [90.0] * 5 + [NAN] * 3 + [90.0] * 2
    hi_raw = [110.0] * 5 + [NAN] * 3 + [110.0] * 2
    close = [100, 100, 100, 115, 85, 120, 120, 120, 120, 120]
    lo, hi, d, st = VST.bands(*band_inputs(lo_raw, hi_raw, close))
    assert same(lo, [90, 90, 90, 90, 90, NAN, 0.0, 0.0, 90, 90])
    assert same(hi, [0.0, 110, 110, 110, 110, 110, NAN, NAN, 110, 110])
    assert d.tolist() == [1, 1, 1, -1, 1, -1, -1, 1, -1, -1]
    assert same(st, [0.0, 110, 110, 90, 110, NAN, 0.0, NAN, 90, 90])
    rl, rh, rd, rs = VST.bands(*band_inputs(lo_raw, hi_raw, close), nz_fallback="raw")
    assert same(rl, [90, 90, 90, 90, 90, NAN, NAN, NAN, 90, 90])
    assert same(rh, [110, 110, 110, 110, 110, 110, NAN, NAN, 110, 110])
    assert same(rs, [110, 110, 110, 90, 110, NAN, NAN, NAN, 90, 90])
    assert rd.tolist() == [1, 1, 1, -1, 1, -1, -1, -1, -1, -1]
    # end to end (the defaults): only the warm-up differs
    b = random_bars(2000, 4)
    out = VST.vst(*b)
    raw = VST.vst(*b, nz_fallback="raw")
    assert differing(out, raw) == ["lo", "hi", "st"]
    for key in ("lo", "hi", "st"):
        assert np.isnan(raw[key][:9]).all() and same(raw[key][9:], out[key][9:]), key
    assert outputs_equal(raw, PineScript(nz_fallback="raw").run(*b))


def test_trap05a_the_flip_tests_this_bars_final_bands():
    """l.79, l.81 compare the close with THIS bar's final bands (after l.69-70), not the previous bar's. Hand bands
    (an ATR from bar 1, so the direction tests from bar 2): raw lower 80; raw upper 110 on bars 0-3, then 104; closes
    100 (bars 0-3), 106, 100: on bar 4 the upper band drops to 104 (104 < 110) and the close 106 lies between 104 and
    the previous band 110: the script flips up there (106 > 104), the previous-band reading does not (106 < 110) and
    never flips. (With an ATR on bar 0 the previous-band reading would flip on bar 1 already, against the upper band's
    0.0 fallback.) End to end (len 2, factor 0.1): a fall from 120 to 110.5, bar 20 at 110 with a volume of 1,000,000,
    bar 21 at 100, bar 22 at 104: on bar 22 the heavy bar leaves the 2-bar window, the centre drops from 110.0 to
    102.67, the upper band from 110.1 to 103.18, and the close 104 between the two flips up on bar 22; reading the
    previous band, one bar later (on bar 23, 104 > 103.18)."""
    atr = [NAN, 1.0, 1.0, 1.0, 1.0, 1.0]
    inputs = band_inputs([80.0] * 6, [110.0] * 4 + [104.0] * 2, [100, 100, 100, 100, 106, 100], atr)
    lo, hi, d, st = VST.bands(*inputs)
    assert hi.tolist() == [0.0, 110.0, 110.0, 110.0, 104.0, 104.0]
    assert d.tolist() == [1, 1, 1, 1, -1, -1] and st[4] == 80.0
    _, phi, pd, _ = VST.bands(*inputs, flip_band="previous")
    assert pd.tolist() == [1] * 6 and same(phi, hi)
    early = band_inputs([80.0] * 6, [110.0] * 4 + [104.0] * 2, [100, 100, 100, 100, 106, 100])
    assert VST.bands(*early, flip_band="previous")[2].tolist() == [1, -1, -1, -1, -1, -1]
    c = np.array([120.0 - 0.5 * i for i in range(20)] + [110.0, 100.0, 104.0, 104.0, 104.0])
    v = np.ones(len(c))
    v[20] = 1e6
    b = bars(c, v)
    kw = dict(length=2, factor=0.1)
    out = VST.vst(*b, **kw)
    prev = VST.vst(*b, flip_band="previous", **kw)
    assert out["hi"][21] > c[22] > out["hi"][22] and out["hi"][22] == out["vw"][22] + 0.1 * out["atr"][22]
    assert flips(out) == [(22, -1)] and flips(prev) == [(23, -1)]
    for fb in ("current", "previous"):
        assert outputs_equal(VST.vst(*b, flip_band=fb, **kw), PineScript(flip_band=fb, **kw).run(*b))


def test_trap05b_the_direction_waits_for_the_previous_bars_atr():
    """l.76 tests the PREVIOUS bar's ATR for na: with len 10 the direction is +1 on bars 0-9 and the first possible
    flip is on bar 10 (with len 3, bars 0-2 and bar 3). Testing this bar's ATR instead (``start_atr="current"``), bar
    9 (bar 2) already tests the bands: its previous line is NaN, not the 0.0 fallback of the upper band, so the else
    branch gives -1 unless the close is below the lower band: a flip on bar 9 (bar 2). The direction and the line
    agree again from the first later bar where either reading flips."""
    for b in (random_bars(600, 5), regime_bars(600, 6), random_bars(600, 7, volume="heartbeat")):
        out = VST.vst(*b)
        assert np.all(out["dir"][:10] == 1)
        cur = VST.vst(*b, start_atr="current")
        assert np.all(cur["dir"][:9] == 1) and cur["dir"][9] == -1 and flips(cur)[0] == (9, -1)
        first = min(t for t, _ in flips(out) + flips(cur) if t >= 10)
        assert np.any(cur["dir"][9:first] != out["dir"][9:first])
        assert np.array_equal(cur["dir"][first:], out["dir"][first:]) and same(cur["st"][first:], out["st"][first:])
        assert outputs_equal(cur, PineScript(start_atr="current").run(*b))
    h12 = hand12()
    assert VST.vst(*h12, length=3)["dir"][:5].tolist() == [1, 1, 1, 1, 1]
    assert VST.vst(*h12, length=3, start_atr="current")["dir"][:5].tolist() == [1, 1, -1, -1, -1]


def test_trap05c_the_branch_is_the_exact_equality_of_the_stored_values():
    """l.78's equality of ``prevSuperTrend`` and ``prevUpperBand`` compares VALUES, not the direction: when the line
    was the lower band but the two bands were equal, the next bar takes the upper-band branch. Hand bands: raw 90 /
    110, closes 100, 100, 100, 115 (flip up, line 90); bar 4 has raw bands 95 / 95 (lower 95 > 90; upper 95 < 110):
    both bands 95, the line (lower) 95; bar 5 has 90 / 110 again: the lower band holds 95, the upper resets to 110
    (100 > 95), and since the previous line 95 equals the previous upper band 95, bar 5 asks whether the close is
    above ``upperBand``: 100 is not, so the direction turns +1 (a flip down with the close above the lower band).
    Reading the previous direction instead (the else branch) would keep -1."""
    lo_raw = [90.0] * 4 + [95.0, 90.0]
    hi_raw = [110.0] * 4 + [95.0, 110.0]
    lo, hi, d, st = VST.bands(*band_inputs(lo_raw, hi_raw, [100, 100, 100, 115, 100, 100]))
    assert lo.tolist() == [90.0, 90.0, 90.0, 90.0, 95.0, 95.0]
    assert hi.tolist() == [0.0, 110.0, 110.0, 110.0, 95.0, 110.0]
    assert d.tolist() == [1, 1, 1, -1, -1, 1] and st.tolist() == [0.0, 110.0, 110.0, 90.0, 95.0, 110.0]
    assert 100.0 > lo[5]                                       # the direction's else branch would have kept -1


def test_trap06_the_lines_wma_over_0_then_na_and_an_na_line_at_bar_300():
    """l.88 with the reference arithmetic (``wma_na="propagate"``): ``sT`` is na while any of its 100 values is na. The
    line is 0.0 on bar 0, NaN on bars 1-8, so ``sT`` starts at bar 108. Read as "na values ignored" (``"skip"``: the
    last 100 non-na values; ``"fill"``: the last 100 bars with each na replaced by the last value before it), S(107)
    is the weighted mean of ST(0) = 0.0 (weight 1 x 100) and bars 9-107 (weights 2 .. 100 x 100), the same bits under
    both, biased low by about 0.02 % (100 / 505,000 of the line); from bar 108 all three agree. On ``na300`` (the line
    na on bar 300 only): the reference blanks ``sT`` on bars 300-399, so every label there is 0 and no buy triangle can
    print; ``"skip"`` carries S(299) over bar 300 and has a value on every bar after; ``"fill"`` is NaN on bar 300
    only."""
    b = random_bars(1500, 8)
    out = VST.vst(*b)
    st = out["st"]
    assert np.isnan(out["st_wma"][:108]).all() and np.isfinite(out["st_wma"][108:]).all()
    norm = 0.0
    acc = 0.0
    for i in range(100):
        w = float((100 - i) * 100)
        norm = norm + w
        acc = acc + (st[107 - i] if i < 99 else st[0]) * w
    want = acc / norm
    assert st[0] == 0.0 and np.isnan(st[1:9]).all()
    for r in ("skip", "fill"):
        alt = VST.vst(*b, wma_na=r)
        assert alt["st_wma"][107] == want and np.isnan(alt["st_wma"][:107]).all(), r
        assert same(alt["st_wma"][108:], out["st_wma"][108:]), r
        assert outputs_equal(alt, PineScript(wma_na=r).run(*b)), r
    p = na300()
    ref = VST.vst(*p)
    assert np.isnan(ref["st"][300]) and np.isfinite(np.delete(ref["st"][9:], 300 - 9)).all()
    assert np.isnan(ref["st_wma"][300:400]).all() and np.isfinite(ref["st_wma"][400:]).all()
    assert np.isfinite(ref["st_wma"][108:300]).all() and not ref["lab"][300:400].any()
    assert ref["lab"][280:300].all() and not ref["tri_up"][300:400].any()
    skip = VST.vst(*p, wma_na="skip")
    fill = VST.vst(*p, wma_na="fill")
    assert skip["st_wma"][300] == skip["st_wma"][299] and np.isfinite(skip["st_wma"][108:]).all()
    assert np.isnan(fill["st_wma"][300]) and np.isfinite(np.delete(fill["st_wma"][108:], 300 - 108)).all()
    assert not same(skip["st_wma"][301:400], fill["st_wma"][301:400])            # they differ after an inner na
    assert same(skip["st_wma"][400:], ref["st_wma"][400:]) and same(fill["st_wma"][400:], ref["st_wma"][400:])
    for r in ("propagate", "skip", "fill"):
        assert outputs_equal(VST.vst(*p, wma_na=r), PineScript(wma_na=r).run(*p)), r


def test_trap07_the_wma_arithmetic_is_the_reference_loop():
    """l.57-61, 87-88: ``pine_wma``'s weights ``(n - i) * n``, newest first, ``sum`` then one division. On closes of a
    0.01 grid the port's ``price`` equals that loop written out and study 1's ``tradeiq_ind.wma`` bit for bit; the
    weights ``(n - i)`` (the same average in exact arithmetic) give other last bits on most bars, and so does a
    cumulative-sum WMA; with ``wma_weights="plain"`` the port follows the transcription with those weights."""
    b = random_bars(3000, 9, grid=0.01)
    c = b[3]
    out = VST.vst(*b)
    loop = np.full(len(c), NAN)
    for t in range(19, len(c)):
        norm = total = 0.0
        for i in range(20):
            w = float((20 - i) * 20)
            norm = norm + w
            total = total + c[t - i] * w
        loop[t] = total / norm
    assert same(out["price"], loop) and same(out["price"], I.wma(c, 20))
    plain = VST.wma(c, 20, weights="plain")
    share = np.mean(plain[19:] != out["price"][19:])
    assert 0.3 < share and np.allclose(plain[19:], out["price"][19:], rtol=1e-14, atol=0)
    # sum_i (20 - i) * x[t - i] = 20 * C1(t) - (C2(t - 1) - C2(t - 21)), C1 / C2 the single / double running sums
    c1 = np.concatenate(([0.0], np.cumsum(c)))                     # c1[j + 1] = C1(j)
    c2 = np.concatenate(([0.0, 0.0], np.cumsum(np.cumsum(c))))     # c2[j + 2] = C2(j)
    t = np.arange(19, len(c))
    cum = np.full(len(c), NAN)
    cum[19:] = (20.0 * c1[t + 1] - (c2[t + 1] - c2[t - 19])) / 210.0
    assert np.allclose(cum[19:], loop[19:], rtol=1e-8) and np.sum(cum[19:] != loop[19:]) > 100
    assert outputs_equal(VST.vst(*b, wma_weights="plain"), PineScript(wma_weights="plain").run(*b))


def test_trap08_the_vote_includes_the_current_bar():
    """l.93-94, 141-142: the window's first data point is the current line value, and the query is the line itself:
    the current bar is in its own window at distance 0, with the weight 1 / (0 + 1e-6) = 1,000,000.0 exactly, and
    nothing sorts before it, so it always votes (``nb1`` is 0 wherever the line is a number). Leaving it out (a "true"
    prediction from lags 1-10) gives other states on many bars."""
    assert 1 / (0.0 + 1e-6) == 1e6
    b = random_bars(2500, 10)
    out = VST.vst(*b)
    ok = ~np.isnan(out["st"])
    assert np.all(out["nb1"][ok] == 0)
    assert np.all((out["state"] != 1) | (out["lab"] == 1)) and np.all((out["state"] != -1) | (out["lab"] == 0))
    alt = PineScript(vote_self=False).run(*b)
    assert np.sum(alt["state"] != out["state"]) > 50


def tie_window(labels_at):
    """A 10-bar line whose current value (bar 9) is 100: lag 1 at 100.5 (distance 0.5), lags 2 and 5 at 101 and 99
    (distance 1.0 each: the 3rd and 4th places tie), the others 103-108 (distances 3-8). ``labels_at`` gives the
    labels of lags (0, 1, 2, 5); the others are 0."""
    st = np.array([108.0, 107.0, 106.0, 105.0, 99.0, 104.0, 103.0, 101.0, 100.5, 100.0])
    lab = np.zeros(10, np.int8)
    for lag, y in zip((0, 1, 2, 5), labels_at):
        lab[9 - lag] = y
    return st, lab


def test_trap09_equal_distances_go_to_the_more_recent_bar():
    """l.116-125: the bubble sort swaps on a strict ``>`` only, so it is stable: on ``tie_window`` the sorted lags are
    0, 1, 2, 5, 6, 4, ...: lag 2 (more recent) takes the 3rd place, lag 5 the 4th, and the voters are lags 0, 1, 2.
    With labels (1, 1, 1, 0) the vote is exactly 1 (bullish); ties oldest-first make lag 5 vote: (1, 1, 0), neutral.
    With labels (1, 1, 0, 1) it is the other way round. ``tie`` flags the 3rd / 4th tie. On random walks the 3rd and
    4th distances tie on most bars and the tie order moves the state on some; ``numpy.argsort(kind="stable")`` on the
    distances gives the literal order on every window without na (from bar 18)."""
    st, lab = tie_window((1, 1, 1, 0))
    t = 9
    for kw, nb, knn in (({}, (0, 1, 2), 1.0), ({"ties": "oldest"}, (0, 1, 5), None)):
        r = VST.vote(st, lab, 10, 3, **kw)
        assert (r["nb1"][t], r["nb2"][t], r["nb3"][t]) == nb and r["tie"][t], kw
        if knn is None:
            assert 0.0 < r["knn"][t] < 1.0
        else:
            assert r["knn"][t] == knn
    st2, lab2 = tie_window((1, 1, 0, 1))
    assert 0.0 < VST.vote(st2, lab2, 10, 3)["knn"][t] < 1.0
    assert VST.vote(st2, lab2, 10, 3, ties="oldest")["knn"][t] == 1.0
    moved = 0
    for b in (random_bars(3000, 11), random_bars(3000, 12, volume="spiky"), regime_bars(3000, 13)):
        out = VST.vst(*b)
        assert out["tie"][18:].mean() > 0.15                  # about 0.69 on the walks, 0.19 on the regime path
        old = VST.vst(*b, ties="oldest")
        moved += int(np.sum(old["state"] != out["state"]))
        assert outputs_equal(old, PineScript(ties="oldest").run(*b))
        s = out["st"]
        for tt in range(18, len(s)):
            d = np.abs(s[tt] - s[tt - np.arange(10)])
            order = np.argsort(d, kind="stable")[:3]
            assert (out["nb1"][tt], out["nb2"][tt], out["nb3"][tt]) == tuple(order), tt
    assert moved > 30


def test_trap10_an_na_distance_is_a_barrier_nothing_passes():
    """l.118: a comparison with na is false, so an na distance never moves and nothing crosses it. At the defaults
    with k = 2 on bar 9: lags 1-8 (bars 8-1) are NaN and lag 9 holds bar 0's 0.0; behind the barrier it cannot reach
    the 2nd place, so the vote is NaN on bar 9 and starts on bar 10 (with na sorted last, NumPy's way, bar 0 votes on
    bar 9: knn 0.0, a circle one bar earlier). At k = 3 both readings give NaN on bars 0-10; ``nb2`` / ``nb3`` differ on
    bar 9 only. A hand window with an na at lag 2 and k = 3: the barrier keeps it in the 3rd place (knn NaN); sorted
    last, lag 3 votes. On ``na300`` the na line of bar 300 sits in the windows of bars 301-309: NaN votes on bars
    301-302 under the barrier, values with na sorted last."""
    b = random_bars(800, 14)
    k2 = VST.vst(*b, k=2)
    k2l = VST.vst(*b, k=2, na_distance="last")
    assert np.isnan(k2["knn"][:10]).all() and k2["knn"][10] == 0.0
    assert np.isnan(k2l["knn"][:9]).all() and k2l["knn"][9] == 0.0
    assert np.flatnonzero(k2["start_dn"])[0] == 10 and np.flatnonzero(k2l["start_dn"])[0] == 9
    assert (k2["nb1"][9], k2["nb2"][9]) == (0, 1) and (k2l["nb1"][9], k2l["nb2"][9]) == (0, 9)
    k3 = VST.vst(*b)
    k3l = VST.vst(*b, na_distance="last")
    assert differing(k3, k3l) == ["nb2", "nb3"]
    assert np.flatnonzero(k3["nb2"] != k3l["nb2"]).tolist() == [9]
    st = np.array([100.0, 101.0, 102.0, 103.0, 104.0, 105.0, 106.0, 100.6, NAN, 100.2, 100.0])
    lab = np.ones(11, np.int8)
    r = VST.vote(st, lab, 10, 3)
    rl = VST.vote(st, lab, 10, 3, na_distance="last")
    assert np.isnan(r["knn"][10]) and (r["nb1"][10], r["nb2"][10], r["nb3"][10]) == (0, 1, 2)
    assert rl["knn"][10] == 1.0 and (rl["nb1"][10], rl["nb2"][10], rl["nb3"][10]) == (0, 1, 3)
    p = na300()
    ref = VST.vst(*p)
    last = VST.vst(*p, na_distance="last")
    assert np.isnan(ref["knn"][300:303]).all() and np.isfinite(ref["knn"][303:]).all()
    assert np.isnan(last["knn"][300]) and np.isfinite(last["knn"][301:]).all()
    for kw in ({"k": 2}, {"na_distance": "last"}, {"k": 2, "na_distance": "last"}):
        assert outputs_equal(VST.vst(*p, **kw), PineScript(**kw).run(*p)), kw


@pytest.mark.parametrize("kw", [{}, {"k": 1}, {"k": 2}, {"k": 10}, {"k": 1, "n_": 2}, {"n_": 3},
                                {"na_distance": "last"}, {"k": 1, "length": 1}, {"length": 2, "k": 2}])
def test_trap11_the_labels_before_bar_0_can_never_matter(kw):
    """l.95: a bar before bar 0 has the label 0 (there the strict comparison of ``price`` with ``sT`` is false with
    na). Its line value is na, so is its distance (the absolute difference with na), and an na distance among the k
    voters makes the vote na whatever the label: labels 1 or NaN there give the same outputs on every bar, under every
    input."""
    b = random_bars(400, 15)
    base = VST.vst(*b, **kw)
    assert outputs_equal(base, PineScript(**kw).run(*b))
    for pre in (1, NAN):
        assert outputs_equal(base, PineScript(label_pre=pre, **kw).run(*b)), pre


def test_trap12_the_colour_needs_the_vote_to_be_exactly_1_or_0():
    """l.146: ``upCol`` where ``label_`` is exactly 1, else ``dnCol`` where it is exactly 0, else ``neCol``. Hand
    windows (distances 0, 0.1, 0.3, so weights 1,000,000, about 10 and about 3.3): labels (1, 1, 1) give ws and tw
    from the same additions in the same order, so knn is exactly 1.0; (0, 0, 0) gives 0.0; (1, 1, 0) gives 0.9999967
    (the current bar outweighs the others): neutral, where a 0.5 threshold would say bullish. End to end, the 0.5
    threshold is a different indicator (other states)."""
    st = np.array([100.3, 100.1, 100.0])
    for labels, knn in (((1, 1, 1), 1.0), ((0, 0, 0), 0.0)):
        r = VST.vote(st, np.array(labels, np.int8), 3, 3)
        assert r["knn"][2] == knn
    r = VST.vote(st, np.array((0, 1, 1), np.int8), 3, 3)                         # lags 0, 1 bullish, lag 2 bearish
    w0, w1, w2 = 1 / (0.0 + 1e-6), 1 / (abs(100.0 - 100.1) + 1e-6), 1 / (abs(100.0 - 100.3) + 1e-6)
    assert r["knn"][2] == (w0 + w1) / ((w0 + w1) + w2) and 0.99999 < r["knn"][2] < 1.0
    b = random_bars(2500, 16)
    out = VST.vst(*b)
    mixed = (out["knn"] > 0.0) & (out["knn"] < 1.0)
    assert mixed.any() and np.all(out["state"][mixed] == 0)
    assert np.array_equal(out["state"] == 1, out["knn"] == 1.0) and np.array_equal(out["state"] == -1, out["knn"] == 0)
    alt = PineScript(threshold=0.5).run(*b)
    assert np.sum(alt["state"] != out["state"]) > 20


def test_the_label_is_a_strict_comparison_of_the_two_averages():
    """l.95's label (1 where ``price`` is above ``sT``, else 0) is strict (spec section 9's "lab with >=" misreading).
    A flat price of 100 with a volume of 10 and factor 0 makes every product and sum an exact integer: the centre is
    exactly 100, the ATR 0, both bands and the line 100 from bar 9, ``price`` 100 from bar 19 and ``sT`` 100 from
    bar 108. The two averages are equal, so every label is 0 and the state -1 from bar 11 on; with ``>=`` the labels
    are 1 from bar 108 and the state turns +1 on bar 110 (three labels of 1), with a bullish circle there."""
    b = bars(np.full(300, 100.0), 10.0, up=0.0, down=0.0)
    out = VST.vst(*b, factor=0.0)
    assert np.all(out["vw"][9:] == 100.0) and np.all(out["atr"][9:] == 0.0) and np.all(out["st"][9:] == 100.0)
    assert np.all(out["price"][19:] == 100.0) and np.all(out["st_wma"][108:] == 100.0)
    assert not out["lab"].any() and np.all(out["state"][11:] == -1) and np.all(out["knn"][11:] == 0.0)
    ge = PineScript(factor=0.0, label_ge=True).run(*b)
    assert np.all(ge["lab"][108:] == 1) and not ge["lab"][:108].any()
    assert np.all(ge["state"][110:] == 1) and np.all(ge["state"][11:110] <= 0)
    assert np.flatnonzero(ge["start_up"]).tolist() == [110]
    assert outputs_equal(out, PineScript(factor=0.0).run(*b))


def test_trap13_the_colours_are_inputs_read_by_the_circles():
    """l.146, 178-179: the circles compare colours. At the defaults (lime, red, blue: three different colours) a
    bullish circle is the state turning +1 and l.178's second alternative (the previous colour equal to ``neCol``) is
    redundant. With the neutral colour equal to the bullish one (both "lime"), the colour equals ``upCol`` on neutral
    bars too and l.178's bracket (the previous colour differs from ``upCol`` or equals ``neCol``) is always true: a
    "bullish start" on every bullish or neutral bar. With equal bullish and bearish colours the bullish circle fires
    on bearish bars too. The port follows the transcription (which compares the colour strings themselves) in each
    case."""
    b = random_bars(2500, 17)
    out = VST.vst(*b)
    s = out["state"]
    assert np.array_equal(out["start_up"][1:], (s[1:] == 1) & (s[:-1] != 1))
    assert np.array_equal(out["start_dn"][1:], (s[1:] == -1) & (s[:-1] != -1))
    assert out["start_up"].sum() > 5 and out["start_dn"].sum() > 5
    same_ne = VST.vst(*b, ne_col="lime")
    assert np.array_equal(same_ne["start_up"][1:], s[1:] >= 0) and not same_ne["start_up"][0]
    assert np.array_equal(same_ne["start_dn"], out["start_dn"])                  # a lime bar is never red
    same_dn = VST.vst(*b, dn_col="lime")
    assert np.any(same_dn["start_up"] & (s == -1))
    for kw in ({}, {"ne_col": "lime"}, {"dn_col": "lime"}, {"up_col": "red", "dn_col": "red", "ne_col": "red"},
               {"up_col": "#00E676"}, {"aisignals": False}):
        assert outputs_equal(VST.vst(*b, **kw), PineScript(**kw).run(*b)), kw
        assert same(VST.vst(*b, **kw)["knn"], out["knn"])                         # colours move no vote


def test_trap14_the_window_is_the_larger_of_k_and_n_and_n_1_is_refused():
    """l.25: n = max(k, n_). k = 12 with n_ = 10 runs a 12-bar window (the same outputs as n_ = 12); k = n_ = 1 gives
    n = 1, for which the script's outer sort loop (l.116, from 0 to n1 - 2) counts down 0, -1 in Pine and reads past
    a one-element array: a runtime error on TradingView, refused here."""
    b = random_bars(600, 18)
    assert outputs_equal(VST.vst(*b, k=12, n_=10), VST.vst(*b, k=12, n_=12))
    assert not outputs_equal(VST.vst(*b, n_=5), VST.vst(*b))
    assert outputs_equal(VST.vst(*b, k=12, n_=10), PineScript(k=12, n_=10).run(*b))
    with pytest.raises(ValueError, match="runtime error"):
        VST.vst(*b, k=1, n_=1)
    VST.vst(*b, k=1, n_=2)
    VST.vst(*b, k=2, n_=1)


def test_trap15_the_vote_arithmetic_in_sorted_order():
    """l.127-137: for the k sorted positions in order, a weight w = 1 / (d + 1e-6) for the distance d, the weighted
    sum gaining w x label and the total weight gaining w, then one division. Rebuilt from the exported lags
    (``nb1``-``nb3``) on every bar from 11, the vote is the port's bit for bit."""
    for b in (random_bars(2500, 19), regime_bars(2500, 20)):
        out = VST.vst(*b)
        st, lab = out["st"], out["lab"]
        for t in range(11, len(st)):
            ws = tw = 0.0
            for key in ("nb1", "nb2", "nb3"):
                lag = int(out[key][t])
                w = 1 / (abs(st[t] - st[t - lag]) + 1e-6)
                ws = ws + w * int(lab[t - lag])
                tw = tw + w
            assert out["knn"][t] == ws / tw, t


def test_trap16_a_triangle_reads_the_flip_bars_own_vote():
    """l.180-181: ``TrendUp`` needs the flip to -1 AND a vote ``label_`` of exactly 1 on the same bar. On random walks
    the triangles are exactly the flips whose own vote is exactly 1 (0 for a sell). ``random_bars(3000, 3)``: the flip
    up of bar 496 has a vote of 0.9999997 (labels 1, 1, 0: neutral) and bar 497 is fully bullish: no triangle.
    ``random_bars(3000, 9)``: bar 223 votes 2/3 exactly (the line held its value, so three distances of 0 and three
    weights of 1,000,000; labels 1, 1, 0), and the flip of bar 224 votes exactly 1: a triangle there, which reading the
    previous bar's vote loses."""
    for b in (random_bars(3000, 3), random_bars(3000, 9), random_bars(4000, 22, volume="spiky"), regime_bars(4000, 23)):
        out = VST.vst(*b)
        d, s = out["dir"], out["state"]
        up = np.zeros(len(d), bool)
        dn = np.zeros(len(d), bool)
        up[1:] = (d[1:] == -1) & (d[:-1] == 1)
        dn[1:] = (d[1:] == 1) & (d[:-1] == -1)
        assert np.array_equal(out["tri_up"], up & (s == 1)) and np.array_equal(out["tri_dn"], dn & (s == -1))
    b3 = random_bars(3000, 3)
    o3 = VST.vst(*b3)
    assert o3["dir"][495:497].tolist() == [1, -1] and o3["state"][496:498].tolist() == [0, 1]
    assert 0.99999 < o3["knn"][496] < 1.0 and not o3["tri_up"][495:498].any()
    b9 = random_bars(3000, 9)
    o9 = VST.vst(*b9)
    assert o9["dir"][223:225].tolist() == [1, -1] and o9["knn"][223] == 2e6 / 3e6 and o9["knn"][224] == 1.0
    assert o9["lab"][221:225].tolist() == [0, 1, 1, 1] and o9["st"][221] == o9["st"][222] == o9["st"][223]
    assert o9["tri_up"][224]
    alt = PineScript(tri_prev_vote=True).run(*b9)
    assert not alt["tri_up"][224] and outputs_equal(o9, PineScript().run(*b9))


def test_trap17_the_cloud_and_the_open_are_not_read():
    """l.152-174 (the cloud) is display only: the open feeds only its reference EMA (l.154), so any open gives the
    same outputs."""
    b = random_bars(800, 24)
    out = VST.vst(*b)
    assert outputs_equal(VST.vst(b[0] * 0.0 + 7.0, *b[1:]), out)
    assert outputs_equal(VST.vst(b[0][::-1].copy(), *b[1:]), out)


def test_trap18_nothing_is_printed_on_bar_0():
    """l.178-181 read the previous bar's ``col`` and ``direction``, na on bar 0, and in v6 a comparison with na is
    false: no circle and no triangle on bar 0 even when the state is set there. With k = 1 (n_ = 2) the line's 0.0
    votes alone on bar 0: knn = lab(0) = 0, state -1, yet no bearish circle; with len 1 as well, the state stays -1 on
    bar 1 and the first circle never prints."""
    b = random_bars(300, 25)
    out = VST.vst(*b, k=1, n_=2)
    assert out["knn"][0] == 0.0 and out["state"][0] == -1 and not out["start_dn"][0]
    one = VST.vst(*b, k=1, n_=2, length=1)
    assert one["state"][:2].tolist() == [-1, -1] and not one["start_dn"][:2].any()
    for bb in (random_bars(500, 26), regime_bars(500, 27)):
        for kw in ({}, {"k": 1, "n_": 2}, {"k": 1, "n_": 2, "length": 1}):
            o = VST.vst(*bb, **kw)
            assert not (o["start_up"][0] or o["start_dn"][0] or o["tri_up"][0] or o["tri_dn"][0])
            assert outputs_equal(o, PineScript(**kw).run(*bb))


def test_trap19_the_volume_is_load_bearing():
    """l.56-61: the volume weighs the centre. Doubling every volume (exact in binary) doubles the two averages and
    changes no other bit; tripling may change last bits only; another volume pattern on the same prices moves the
    centre and the flips. A heartbeat volume (Exness's BTC ticks) makes the centre nearly the close's WMA10. The volume
    is required."""
    o, h, lo, c, v = random_bars(3000, 28, volume="spiky")
    out = VST.vst(o, h, lo, c, v)
    dbl = VST.vst(o, h, lo, c, 2.0 * v)
    assert differing(dbl, out) == ["wcv", "wv"]
    assert same(dbl["wcv"], 2.0 * out["wcv"]) and same(dbl["wv"], 2.0 * out["wv"])
    tri = VST.vst(o, h, lo, c, 3.0 * v)
    assert np.allclose(tri["vw"][9:], out["vw"][9:], rtol=1e-13, atol=0)
    other = VST.vst(o, h, lo, c, random_bars(3000, 29, volume="int")[4])
    assert np.mean(np.abs(other["vw"][9:] - out["vw"][9:]) > 0.01) > 0.9 and flips(other) != flips(out)
    beat = VST.vst(*random_bars(3000, 30, volume="heartbeat"))
    w10 = I.wma(random_bars(3000, 30)[3], 10)
    assert np.max(np.abs(beat["vw"][9:] - w10[9:])) < 0.5 and not same(beat["vw"], w10)
    with pytest.raises(ValueError, match="volume is required"):
        VST.vst(o, h, lo, c)


# ───────────────────────────── 2. the warm-up, the zero-volume path, the structure, the contract ─────────────────────

def test_the_warm_up_table_of_the_spec_at_the_defaults():
    """spec section 4, "First bar with a value (defaults)": vw, atr and the raw bands from bar 9; lo 0.0 on bars 0-8;
    hi and the line 0.0 on bar 0 and NaN on bars 1-8; dir +1 on bars 0-9; price from 19; sT from 108; the label 0 on
    bars 0-107; knn NaN on bars 0-10; the state 0 on bars 0-10 and -1 from 11 until a label can be 1, so a bearish
    circle on bar 11 (an artefact); a sell triangle needs bar 11 or later, a buy triangle bar 110 or later."""
    for b in (random_bars(1500, 31), random_bars(1500, 32, volume="decimal"), regime_bars(1500, 33)):
        out = VST.vst(*b)
        for key in ("wcv", "wv", "vw", "atr"):
            assert np.isnan(out[key][:9]).all() and np.isfinite(out[key][9:]).all(), key
        assert np.all(out["lo"][:9] == 0.0) and np.isfinite(out["lo"]).all()
        for key in ("hi", "st"):
            assert out[key][0] == 0.0 and np.isnan(out[key][1:9]).all() and np.isfinite(out[key][9:]).all(), key
        assert np.all(out["dir"][:10] == 1)
        assert np.isnan(out["price"][:19]).all() and np.isfinite(out["price"][19:]).all()
        assert np.isnan(out["st_wma"][:108]).all() and np.isfinite(out["st_wma"][108:]).all()
        assert np.all(out["lab"][:108] == 0)
        assert np.isnan(out["knn"][:11]).all() and np.isfinite(out["knn"][11:]).all()
        assert np.all(out["state"][:11] == 0)
        first_up = np.flatnonzero(out["state"] == 1)
        assert first_up.size and first_up[0] >= 110 and np.all(out["state"][11:first_up[0]] <= 0)
        assert np.all(out["state"][11:108] == -1)
        assert np.flatnonzero(out["start_dn"])[0] == 11 and not out["start_dn"][:11].any()
        assert not out["tri_up"][:110].any() and not out["tri_dn"][:11].any()
        assert not np.any(out["dir"][1:10] != out["dir"][:9])                    # first possible flip on bar 10


@pytest.mark.parametrize("length", [1, 2, 3, 10, 30])
@pytest.mark.parametrize("k,n_", [(1, 2), (2, 10), (3, 10), (3, 3), (10, 10)])
def test_warm_up_first_values_in_general(length, k, n_):
    """With L = len, F = L - 1 and n = max(k, n_): the centre, the ATR, the bands and the line from F; lo 0.0 before
    F; hi and the line 0.0 on bar 0 and NaN on bars 1..F-1 (for L = 1: 0.0 on bar 0, valid from bar 1); dir +1 on
    bars 0..F; sT from F + 99 (L = 1: from 99); knn from F + k - 1 when F >= 2 (and on bar 0 itself when k = 1), from
    k - 1 when F <= 1."""
    b = random_bars(400, 34)
    out = VST.vst(*b, length=length, k=k, n_=n_)
    F = length - 1
    for key in ("vw", "atr"):
        assert np.isnan(out[key][:F]).all() and np.isfinite(out[key][F:]).all(), key
    assert np.all(out["lo"][:F] == 0.0) and np.isfinite(out["lo"][F:]).all()
    assert out["hi"][0] == 0.0 and out["st"][0] == 0.0
    if F >= 1:
        assert np.isnan(out["hi"][1:F]).all() and np.isfinite(out["hi"][F:]).all()
        assert np.isnan(out["st"][1:F]).all() and np.isfinite(out["st"][F:]).all()
    else:
        assert np.isfinite(out["hi"]).all() and np.isfinite(out["st"]).all()
    assert np.all(out["dir"][:F + 1] == 1)
    s0 = F + 99 if F >= 2 else 99
    assert np.isnan(out["st_wma"][:s0]).all() and np.isfinite(out["st_wma"][s0:]).all()
    if F >= 2:
        first = F + k - 1
        nan_bars = set(range(1, first)) if k == 1 else set(range(first))
    else:
        first = k - 1
        nan_bars = set(range(first))
    assert set(np.flatnonzero(np.isnan(out["knn"])).tolist()) == nan_bars
    assert outputs_equal(out, PineScript(length=length, k=k, n_=n_).run(*b))


def test_the_zero_volume_path():
    """spec section 4, step 2: ten zero volumes in a row make the centre 0 / 0 = na on the last bar of the window (and
    on every later zero bar), the raw bands with it; inside a calm stretch both bands hold their previous values (the
    line stays valid: the spec's 12-bar run) and the ratchet goes on once a volume is back. ``zero_volume_bars`` lists
    exactly the bars where the WMA, SMA or VWMA centre is na; the EMA and RMA centres never return to 0 / 0 once a
    volume was positive. On ``na300`` the lower band takes the na raw band on bar 300 (the previous close is below
    it), the line with it, and on bar 301 the band restarts from its raw value (the 0.0 fallback)."""
    c = 1000.0 + 0.1 * np.sin(np.arange(200) / 3.0)
    v = np.full(200, 50.0)
    v[100:112] = 0.0
    b = bars(c, v)
    out = VST.vst(*b)
    nab = np.flatnonzero(np.isnan(out["vw"][9:])) + 9
    assert nab.tolist() == list(range(109, 112)) == VST.zero_volume_bars(v).tolist()
    assert np.all(out["lo"][109:112] == out["lo"][108]) and np.all(out["hi"][109:112] == out["hi"][108])
    assert np.isfinite(out["st"][9:]).all() and np.isfinite(out["lo"]).all() and np.isfinite(out["hi"][9:]).all()
    for ma in ("SMA", "VWMA"):
        o2 = VST.vst(*b, ma_src=ma)
        assert (np.flatnonzero(np.isnan(o2["vw"][9:])) + 9).tolist() == nab.tolist(), ma
    assert np.isfinite(VST.vst(*b, ma_src="EMA")["vw"]).all()                    # the EMA never forgets a volume
    assert np.isfinite(VST.vst(*b, ma_src="RMA")["vw"][9:]).all()                # nor does the RMA
    p = na300()
    assert VST.zero_volume_bars(p[4]).tolist() == [300]
    ref = VST.vst(*p)
    assert np.isnan(ref["lo"][300]) and ref["hi"][300] == ref["hi"][299] and ref["dir"][299:301].tolist() == [1, -1]
    assert ref["lo"][301] == ref["vw"][301] - 3.0 * ref["atr"][301]                # restarted from its raw value
    assert VST.zero_volume_bars(np.ones(20)).size == 0 and VST.zero_volume_bars(np.zeros(5)).size == 0
    assert VST.zero_volume_bars(np.zeros(12)).tolist() == [9, 10, 11]
    assert VST.zero_volume_bars(np.zeros(3), length=1).tolist() == [0, 1, 2]
    for rb in (regime_bars(2000, 35, zero_runs=4), regime_bars(2000, 36, grid=0.5, zero_runs=6)):
        o3 = VST.vst(*rb)
        assert set(VST.zero_volume_bars(rb[4]).tolist()) == set((np.flatnonzero(np.isnan(o3["vw"][9:])) + 9).tolist())
        assert outputs_equal(o3, PineScript().run(*rb))


def test_event_structure():
    """The direction is +1 / -1 on every bar and the line is the band of its side; the state is -1 / 0 / +1 exactly as
    the vote is 0 / mixed or na / 1; the circles are the state's turns (distinct colours); the triangles are flips whose
    own vote agrees; ``aisignals=False`` switches the four signals off and nothing else."""
    for b in (random_bars(4000, 37), random_bars(4000, 38, grid=0.5, vol=0.7), regime_bars(4000, 39)):
        out = VST.vst(*b)
        d = out["dir"]
        assert set(np.unique(d)) <= {-1, 1} and set(np.unique(out["state"])) <= {-1, 0, 1}
        assert set(np.unique(out["lab"])) <= {0, 1}
        assert same(out["st"], np.where(d == -1, out["lo"], out["hi"]))
        assert len(flips(out)) > 20 and (out["tri_up"].sum() + out["tri_dn"].sum()) > 0
        assert not (out["tri_up"] & out["tri_dn"]).any() and not (out["start_up"] & out["start_dn"]).any()
        off = VST.vst(*b, aisignals=False)
        assert not any(off[k].any() for k in ("start_up", "start_dn", "tri_up", "tri_dn"))
        assert differing(off, out) == [k for k in ("start_up", "start_dn", "tri_up", "tri_dn") if out[k].any()]


def test_the_closed_form_of_the_vote():
    """spec section 4, "What the AI amounts to": from bar 18 (no na left in the window) the state is +1 exactly when
    the labels of the bar and of the two lags in 1..9 whose line values are nearest (ties to the smaller lag) are all
    1, -1 when all three are 0, 0 otherwise; ``knn`` lies strictly between 0 and 1 on the mixed bars."""
    for b in (random_bars(3000, 40), random_bars(3000, 41, volume="spiky"), regime_bars(3000, 42, grid=0.5)):
        out = VST.vst(*b)
        st, lab = out["st"], out["lab"]
        for t in range(18, len(st)):
            lags = 1 + np.argsort(np.abs(st[t] - st[t - np.arange(1, 10)]), kind="stable")[:2]
            ys = {int(lab[t]), int(lab[t - lags[0]]), int(lab[t - lags[1]])}
            want = 1 if ys == {1} else (-1 if ys == {0} else 0)
            assert out["state"][t] == want, t
            if want == 0:
                assert 0.0 < out["knn"][t] < 1.0, t


def test_output_keys_dtypes_copies_and_lengths():
    b = random_bars(300, 43)
    copies = [x.copy() for x in b]
    out = VST.vst(*b)
    assert tuple(out) == VST.KEYS and len(VST.KEYS) == 21
    assert set(VST.FLOAT_KEYS) | set(VST.INT_KEYS) | set(VST.BOOL_KEYS) == set(VST.KEYS)
    assert len(VST.FLOAT_KEYS) + len(VST.INT_KEYS) + len(VST.BOOL_KEYS) == len(VST.KEYS)
    for key, val in out.items():
        assert isinstance(val, np.ndarray) and val.shape == (300,), key
        assert val.dtype == VST.DTYPES[key], key
    assert all(np.array_equal(a, x) for a, x in zip(b, copies))                   # the inputs are left alone
    assert outputs_equal(VST.vst(*[list(x) for x in b]), out)                     # lists are fine
    assert outputs_equal(VST.vst(*b[:4], b[4].astype(np.int64)), out)             # integer volumes too
    out["st"][:] = 0.0                                                            # nothing is shared between calls
    assert not np.all(VST.vst(*b)["st"][9:] == 0.0)
    full = VST.vst(*b)
    for n in range(0, 131):
        part = VST.vst(*[x[:n] for x in b])
        assert all(val.shape == (n,) for val in part.values()) and outputs_equal(part, full, n), n
    empty = VST.vst([], [], [], [], [])
    assert all(empty[k].dtype == VST.DTYPES[k] and empty[k].shape == (0,) for k in VST.KEYS)


def test_input_validation():
    b = random_bars(200, 44)
    n = len(b[3])
    with pytest.raises(ValueError):
        VST.vst(b[0], b[1], b[2], b[3][:-1], b[4])
    for i in range(4):
        for bad_value in (np.nan, np.inf):
            bad = [x.copy() for x in b]
            bad[i][50] = bad_value
            with pytest.raises(ValueError):
                VST.vst(*bad)
    for bad_v in (np.ones(n + 1), np.ones((n, 2)), np.r_[np.ones(n - 1), np.nan], np.r_[np.ones(n - 1), np.inf],
                  np.r_[np.ones(n - 1), -1.0]):
        with pytest.raises(ValueError):
            VST.vst(*b[:4], bad_v)
    with pytest.raises(ValueError):
        VST.vst(*[np.vstack([x, x]) for x in b])
    refused = {
        "k": (0, 101, 2.5, True, "3", None, math.nan),
        "n_": (0, 101, 9.5, False, None),
        "knn_price_len": (1, 501, 20.5, None),
        "knn_st_len": (1, 501, None, math.inf),
        "length": (0, -1, 1.5, True, None),
        "factor": (math.inf, math.nan, True, "3", None),
        "aisignals": (1, "true", None),
        "ma_src": ("wma", "HMA", None, 3),
        "up_col": (None, 1, ("lime",)),
        "dn_col": (None,),
        "ne_col": (0,),
        "centre": ("HL2", "single", "close", None),
        "nz_fallback": ("raw_band", None),
        "flip_band": ("prev", None),
        "start_atr": ("atr", None),
        "wma_na": ("ignore", None),
        "wma_weights": ("linear", None),
        "ties": ("stable", None),
        "na_distance": ("numpy", None),
        "ema_seed": ("seed", None),
    }
    for key, values in refused.items():
        for val in values:
            with pytest.raises(ValueError):
                VST.vst(*b, **{key: val})
    with pytest.raises(TypeError):
        VST.vst(*b, showCloud=False)                                              # display-only inputs are not ported
    base = VST.vst(*b)
    for kw in ({"k": 3.0}, {"k": np.int64(3)}, {"n_": np.int32(10)}, {"length": 10.0}, {"factor": 3},
               {"factor": np.float32(3.0)}, {"aisignals": np.bool_(True)}, {"knn_st_len": 100.0}):
        assert outputs_equal(VST.vst(*b, **kw), base), kw
    for kw in ({"k": 100, "n_": 100}, {"knn_price_len": 2, "knn_st_len": 2}, {"knn_price_len": 500},
               {"factor": 0.0}, {"factor": -2.0}, {"length": 1}):
        VST.vst(*b, **kw)                                                          # inside the script's bounds


def test_defaults_readings_and_helpers():
    assert VST.DEFAULTS == {"k": 3, "n_": 10, "knn_price_len": 20, "knn_st_len": 100, "aisignals": True, "length": 10,
                            "factor": 3.0, "ma_src": "WMA", "up_col": "lime", "dn_col": "red", "ne_col": "blue"}
    assert VST.READINGS == {"centre": "ratio", "nz_fallback": "zero", "flip_band": "current",
                            "start_atr": "previous", "wma_na": "propagate", "wma_weights": "reference",
                            "ties": "recent", "na_distance": "barrier", "ema_seed": "first"}
    for key, val in VST.READINGS.items():
        assert VST.CHOICES[key][0] == val, key
    b = random_bars(600, 45)
    assert outputs_equal(VST.vst(*b, **VST.DEFAULTS, **VST.READINGS), VST.vst(*b))
    assert VST.EPS == 1e-6 and VST.MA_SOURCES == ("SMA", "EMA", "WMA", "RMA", "VWMA")
    x = np.array([1.0, 2.0, NAN, 4.0, 5.0, 6.0])                    # wma(x, 2): weights 4 (this bar) and 2, norm 6
    assert same(VST.wma(x, 2), [NAN, 10.0 / 6, NAN, NAN, 28.0 / 6, 34.0 / 6])
    assert same(VST.wma(x, 2, na="skip"), [NAN, 10.0 / 6, 10.0 / 6, (4.0 * 4 + 2.0 * 2) / 6, 28.0 / 6, 34.0 / 6])
    assert same(VST.wma(x, 2, na="fill"), [NAN, 10.0 / 6, NAN, (4.0 * 4 + 2.0 * 2) / 6, 28.0 / 6, 34.0 / 6])
    lead = np.array([NAN, NAN, 1.0, 2.0, 3.0])
    for r in ("propagate", "skip", "fill"):
        assert same(VST.wma(lead, 2, na=r), [NAN, NAN, NAN, 10.0 / 6, 16.0 / 6]), r
    for bad in ({"length": 0}, {"length": 2.0}, {"weights": "x"}, {"na": "x"}):
        with pytest.raises(ValueError):
            VST.wma(x, **{"length": 2, **bad})
    o, h, lo, c, v = random_bars(500, 46, volume="decimal")
    assert same(VST.vwma(c, v, 10), I.sma(c * v, 10) / I.sma(v, 10))
    with pytest.raises(ValueError):
        VST.vwma(c, v[:-1], 10)
    with pytest.raises(ValueError):
        VST.centre(c, v, 10, "HMA")
    with pytest.raises(ValueError):
        VST.vote(np.ones(5), np.ones(5, np.int8), 1, 1)
    with pytest.raises(ValueError):
        VST.vote(np.ones(5), np.ones(5, np.int8), 3, 4)
    with pytest.raises(ValueError):
        VST.zero_volume_bars(np.ones(5), 0)


# ───────────────────────────── 3. the port against the transcription ─────────────────────────────

SERIES = {
    "walk": lambda: random_bars(1500, 1),
    "walk_cent": lambda: random_bars(1500, 2, grid=0.01, volume="decimal"),
    "walk_half": lambda: random_bars(1500, 3, grid=0.5, vol=0.7),
    "walk_beat": lambda: random_bars(1500, 4, volume="heartbeat"),
    "walk_spiky": lambda: random_bars(1500, 5, volume="spiky"),
    "regimes": lambda: regime_bars(1500, 6),
    "regimes_half": lambda: regime_bars(1500, 7, grid=0.5),
    "regimes_zero": lambda: regime_bars(1500, 8, zero_runs=4),
    "na300": na300,
}


@pytest.mark.parametrize("name", sorted(SERIES))
def test_port_equals_the_transcription_with_the_defaults(name):
    b = SERIES[name]()
    port = VST.vst(*b)
    assert outputs_equal(port, PineScript().run(*b))
    assert len(flips(port)) >= 3


@pytest.mark.parametrize("length", [1, 2, 3, 10])
@pytest.mark.parametrize("k,n_", [(1, 2), (1, 10), (3, 3), (3, 10), (10, 10), (2, 1)])
def test_port_equals_the_transcription_over_the_input_grid(length, k, n_):
    for b in (random_bars(700, 51), regime_bars(700, 52, grid=0.5, zero_runs=2)):
        kw = dict(length=length, k=k, n_=n_)
        assert outputs_equal(VST.vst(*b, **kw), PineScript(**kw).run(*b)), kw


@pytest.mark.parametrize("kw", [dict(factor=0.5), dict(factor=10.0), dict(factor=0.0), dict(factor=-1.0),
                                dict(knn_price_len=2, knn_st_len=2), dict(knn_price_len=50, knn_st_len=30),
                                dict(knn_price_len=500, knn_st_len=500), dict(k=7, n_=20)],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_port_equals_the_transcription_with_other_inputs(kw):
    for b in (random_bars(1200, 53), regime_bars(1200, 54, grid=0.5)):
        assert outputs_equal(VST.vst(*b, **kw), PineScript(**kw).run(*b)), kw


@pytest.mark.parametrize("ma_src", VST.MA_SOURCES)
@pytest.mark.parametrize("ema_seed", ["first", "sma"])
def test_port_equals_the_transcription_for_every_centre(ma_src, ema_seed):
    for b in (random_bars(1200, 55, volume="decimal"), regime_bars(1200, 56, zero_runs=3)):
        for length in (1, 3, 10):
            kw = dict(ma_src=ma_src, ema_seed=ema_seed, length=length)
            assert outputs_equal(VST.vst(*b, **kw), PineScript(**kw).run(*b)), kw
    b = random_bars(1200, 57)
    assert not same(VST.vst(*b, ma_src=ma_src)["vw"], VST.vst(*b, ma_src="SMA" if ma_src != "SMA" else "WMA")["vw"])


READING_CASES = [
    dict(centre="hl2"), dict(centre="hl2", ma_src="SMA", length=3),
    dict(nz_fallback="raw"), dict(flip_band="previous"), dict(start_atr="current"), dict(wma_na="skip"),
    dict(wma_na="fill"), dict(wma_weights="plain"), dict(ties="oldest"), dict(na_distance="last"),
    dict(nz_fallback="raw", flip_band="previous", start_atr="current"),
    dict(wma_na="skip", ties="oldest", na_distance="last"),
    dict(wma_na="fill", wma_weights="plain", nz_fallback="raw", k=2),
    dict(ties="oldest", na_distance="last", k=1, n_=4, length=2),
    dict(flip_band="previous", length=2, factor=0.1, ma_src="VWMA"),
]


@pytest.mark.parametrize("kw", READING_CASES, ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_port_equals_the_transcription_under_every_reading(kw):
    for name in ("walk", "walk_half", "regimes_half", "regimes_zero", "na300"):
        b = SERIES[name]()
        assert outputs_equal(VST.vst(*b, **kw), PineScript(**kw).run(*b)), (kw, name)


def test_every_reading_changes_something_somewhere():
    """Each keyword is live: on the hand paths of section 1 or on random bars its alternative changes at least one
    output of ``vst``."""
    c = np.array([120.0 - 0.5 * i for i in range(20)] + [110.0, 100.0, 104.0, 104.0, 104.0])
    v = np.ones(len(c))
    v[20] = 1e6
    paths = [(random_bars(1500, 61), {}), (na300(), {}), (bars(c, v), dict(length=2, factor=0.1)),
             (random_bars(800, 62), dict(ma_src="EMA"))]
    alternatives = dict(centre="hl2", nz_fallback="raw", flip_band="previous", start_atr="current", wma_na="skip",
                        ties="oldest", na_distance="last", wma_weights="plain", ema_seed="sma")
    alternatives2 = dict(wma_na="fill")
    for key, val in list(alternatives.items()) + list(alternatives2.items()):
        moved = False
        for b, base in paths:
            if not outputs_equal(VST.vst(*b, **base), VST.vst(*b, **base, **{key: val})):
                moved = True
        assert moved, key


# ───────────────────────────── 4. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("name", ["walk", "regimes_zero", "na300"])
def test_outputs_to_t_do_not_change_when_the_bars_after_t_are_removed(name):
    b = SERIES[name]()
    for kw in ({}, {"length": 3, "k": 1, "n_": 2}, {"wma_na": "fill", "na_distance": "last", "ties": "oldest"},
               {"ma_src": "EMA"}):
        full = VST.vst(*b, **kw)
        fl = [t for t, _ in flips(full)]
        tri = np.flatnonzero(full["tri_up"] | full["tri_dn"]).tolist()
        cuts = [0, 1, 2, 9, 10, 11, 107, 108, 117, 300, 301, len(b[3]) - 1] + fl[:2] + tri[:2]
        for T in sorted(set(t for t in cuts if t < len(b[3]))):
            part = VST.vst(*[x[:T + 1] for x in b], **kw)
            assert outputs_equal(part, full, T + 1), (kw, T)


# ───────────────────────────── 5. third opinions ─────────────────────────────

def test_the_averages_equal_study_1s_verified_helpers_bit_for_bit():
    """The WMA centre's two averages and ``price`` are ``tradeiq_ind.wma``; ``atr`` is ``tradeiq_ind.atr``; the SMA,
    EMA and RMA centres use ``tradeiq_ind.sma`` / ``ema`` / ``rma``; ``VST.wma`` equals ``tradeiq_ind.wma`` on series
    without na (or with na only before the first value) under every ``na`` reading. The transcription's own
    ``pine_*`` objects give the same floats."""
    for b in (random_bars(2000, 71, volume="decimal"), regime_bars(2000, 72, grid=0.5)):
        o, h, lo, c, v = b
        for L in (1, 3, 10, 14):
            out = VST.vst(*b, length=L)
            assert same(out["atr"], I.atr(h, lo, c, L)) and same(out["wcv"], I.wma(c * v, L)), L
            assert same(out["wv"], I.wma(v, L)) and same(out["vw"], I.wma(c * v, L) / I.wma(v, L)), L
            assert same(out["price"], I.wma(c, 20)), L
            for na in ("propagate", "skip", "fill"):
                assert same(VST.wma(c, L, na=na), I.wma(c, L)) and same(VST.wma(np.r_[NAN, NAN, c], L, na=na),
                                                                        I.wma(np.r_[NAN, NAN, c], L)), (L, na)
            ref = PineScript(length=L).run(*b)
            assert same(ref["atr"], out["atr"]) and same(ref["vw"], out["vw"]), L
        for ma, num in (("SMA", I.sma(c * v, 10)), ("EMA", I.ema(c * v, 10)), ("RMA", I.rma(c * v, 10))):
            assert same(VST.vst(*b, ma_src=ma)["wcv"], num), ma
        assert same(VST.vst(*b, ma_src="EMA", ema_seed="sma")["wv"], I.ema(v, 10, seed="sma"))
