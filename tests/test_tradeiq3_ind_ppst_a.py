"""
Port A of Pivot Point SuperTrend (``backtesting/research/tradeiq3_ind_ppst.py``): its own tests, on synthetic bars
only. Real bars belong to the reconciliation with port B (``tests/test_tradeiq3_ind_ppst.py``).

1. One hand-made test per trap of the spec (``backtest_results/tradeiq_supertrend/survey/spec_ppst.md`` section 8,
   traps 1-16), named after it. Values are computed by hand. Where the trap names another reading, the test also
   runs it (the port's own keyword) on the same bars and checks that it gives a different answer.
2. Warm-up and first values (p 1-5, ATR periods 1 / 2 / 10 / 50). Na handling: Pine's na rules inside the
   computation, and incomplete bars refused. Exact ties in the ratchet and in the trend tests: a close set to a band
   bit for bit, then one float above or below it. Input validation, the contract's keys, dtypes and defaults, and
   the event tables.
3. The port against ``Transcription``, a plain-Python bar-by-bar transcription of the script's computing lines kept
   in this file, with the module's readings as switches. Bit for bit on random walks (0.01 and 0.5 grids, flat
   stretches, outside bars), with p 1-5, factors 1 / 3 / 10, ATR periods 1 / 2 / 10 / 50, every reading, and series
   cut to 0-20 bars.
4. Truncation invariance: no value up to bar T changes when the bars after T are removed. That holds under every
   reading except the look-ahead one, which must fail it.

Line numbers l. are those of the plain-text copy of the owner's script (third-party code: cited, never copied).
Every random number comes from a numpy generator with a literal seed.
"""

from __future__ import annotations

import inspect
import math

import numpy as np
import pytest

from backtesting.research import tradeiq3_ind_ppst as PP
from backtesting.research import tradeiq_ind as I

NAN = math.nan
BOOL_KEYS = ("buy", "sell", "change")


def same(a, b) -> bool:
    """Equal values (bit for bit up to the sign of zero), NaN where the other is NaN, same shape."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def diff_keys(x, y, upto=None) -> list:
    """The keys of the contract on which two outputs differ on bars [0, upto) (floats bit for bit, NaN to NaN; int8
    and bool exactly; the dtypes must match). A missing or extra key counts as a difference."""
    if tuple(x) != PP.KEYS or tuple(y) != PP.KEYS:
        return ["<keys>"]
    bad = []
    for k in PP.KEYS:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if a.dtype != b.dtype:
            bad.append(k)
            continue
        if upto is not None:
            a, b = a[:upto], b[:upto]
        if not (same(a, b) if k in PP.FLOAT_KEYS else np.array_equal(a, b)):
            bad.append(k)
    return bad


def bars(h, l, c=None):
    """[o, h, l, c] from highs and lows: the closes default to the midpoints, the open is the previous close."""
    h, l = np.asarray(h, np.float64), np.asarray(l, np.float64)
    c = (h + l) / 2.0 if c is None else np.asarray(c, np.float64)
    o = np.concatenate((c[:1], c[:-1]))
    return [o, h, l, c]


def random_bars(n, seed, grid=None, start=100.0, vol=1.0, flat=0, outside=0):
    """A random walk: close +- |N(0, vol)| for the high and the low, the open near the previous close. ``flat``
    stretches copy one bar over 3-8 bars (equal highs and lows), ``outside`` bars take the extremes of their 7-bar
    neighbourhood and more (a pivot high and low at once). ``grid`` rounds every price to that step (ties)."""
    rng = np.random.default_rng(seed)
    c = start + np.cumsum(vol * rng.standard_normal(n))
    h = c + np.abs(vol * rng.standard_normal(n))
    lo = c - np.abs(vol * rng.standard_normal(n))
    o = np.concatenate(([c[0]], c[:-1])) + 0.1 * vol * rng.standard_normal(n)
    for _ in range(flat):
        i, k = int(rng.integers(0, max(1, n - 10))), int(rng.integers(3, 9))
        for x in (o, h, lo, c):
            x[i:i + k] = x[i]
    for _ in range(outside):
        i = int(rng.integers(3, max(4, n - 3)))
        h[i] = h[max(0, i - 3):i + 4].max() + abs(vol * rng.standard_normal())
        lo[i] = lo[max(0, i - 3):i + 4].min() - abs(vol * rng.standard_normal())
    if grid is not None:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
        h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    return [o, h, lo, c]


def spike_bars():
    """Trap 8's crossed bands (run with factor 1 and ATR 50): 120 quiet bars near 100 (high / low = close +- 0.5), a
    spike low to 88 on bar 60 (a pivot low confirmed on bar 62), and a close of 98.2 on bar 63."""
    t = np.arange(120)
    c = 100.0 + 0.3 * np.sin(1.3 * t)
    h, lo = c + 0.5, c - 0.5
    lo[60] = 88.0
    c[63] = 98.2
    lo[63] = min(lo[63], 97.95)
    return bars(h, lo, c)


def sine_bars():
    """Trap 7's low prices: 60 closes 1 + 0.2 sin(0.9 t), high / low = close +- 0.5, so Up < 0 (about -1.8)."""
    c = 1 + 0.2 * np.sin(np.arange(60) * 0.9)
    return bars(c + 0.5, c - 0.5, c)


# ───────────────────────────── the transcription (the script, bar by bar) ─────────────────────────────

def _true(x) -> bool:
    """Pine v4: a float used as a condition is true when it is neither na nor 0."""
    return x == x and x != 0.0


def _pmax(a, b):
    """v4 ``max``: na if either is na."""
    return NAN if (a != a or b != b) else (a if a > b else b)


def _pmin(a, b):
    return NAN if (a != a or b != b) else (a if a < b else b)


class Transcription:
    """
    The script's computing lines in plain Python floats, one bar at a time, in the script's order: l.15-16 (the
    pivots), l.23-30 (the centre), l.33-34 (the ATR and the bands), l.37-43 (the ratchet, the trend and the line),
    l.52-53 and l.70 (the signals), l.58-61 (support and resistance). The switches are the module's keywords, with
    the same names and values (the default is the script as written).
    """

    def __init__(self, **kw):
        self.p = dict(PP.DEFAULTS)
        self.r = {k: v[0] for k, v in PP.READINGS.items()}
        for k, v in kw.items():
            if k in self.p:
                self.p[k] = v
            elif k in self.r:
                assert v in PP.READINGS[k], (k, v)
                self.r[k] = v
            else:
                raise TypeError(k)

    def pivot(self, x, t, high):
        """``pivothigh`` / ``pivotlow`` of the series x read on bar t: the candidate is bar t - p."""
        p, ties = int(self.p["prd"]), self.r["ties"]
        ci = t - p
        if ci < 0 or (ci - p < 0 and self.r["start_window"] == "full"):
            return NAN
        v = x[ci]
        for j in range(max(0, ci - p), t + 1):
            if j == ci:
                continue
            eq = ties == "both" or (ties == "left" and j < ci) or (ties == "right" and j > ci)
            if high:
                ok = v >= x[j] if eq else v > x[j]
            else:
                ok = v <= x[j] if eq else v < x[j]
            if not ok:
                return NAN
        return v

    def update(self, centre, v):
        if centre != centre:
            return v
        f = self.r["centre_formula"]
        if f == "script":
            return (centre * 2 + v) / 3
        if f == "step":
            return centre + (v - centre) / 3
        return 2.0 / 3.0 * centre + v / 3

    def run(self, o, h, l, c):
        H, L, C = ([float(v) for v in np.asarray(x, np.float64)] for x in (h, l, c))
        N = len(C)
        p, F, nd = int(self.p["prd"]), float(self.p["factor"]), int(self.p["pd"])
        R = self.r
        out = {k: [] for k in PP.KEYS}
        centre = NAN                                     # the centre, a var: na until the first pivot (l.23)
        trs = []
        atr = NAN
        for t in range(N):
            # l.15-16
            if R["pivot_bar"] == "confirmation":
                ph, pl = self.pivot(H, t, True), self.pivot(L, t, False)
            else:                                        # look-ahead: the pivot on its own bar
                ph = self.pivot(H, t + p, True) if t + p < N else NAN
                pl = self.pivot(L, t + p, False) if t + p < N else NAN
            # l.24-30
            prev_centre = centre
            if R["lastpp"] == "both":
                if _true(ph):
                    centre = self.update(centre, ph)
                if _true(pl):
                    centre = self.update(centre, pl)
            else:
                first, second = (ph, pl) if R["lastpp"] == "ph" else (pl, ph)
                lastpp = first if _true(first) else (second if _true(second) else NAN)
                if _true(lastpp):
                    centre = self.update(centre, lastpp)
            # l.33-34: ATR(nd) = RMA of the true range (high - low on bar 0), seeded with the SMA of the first nd
            tr = H[0] - L[0] if t == 0 else max(max(H[t] - L[t], abs(H[t] - C[t - 1])), abs(L[t] - C[t - 1]))
            trs.append(tr)
            if atr != atr:
                if len(trs) >= nd:
                    s = 0.0
                    for i in range(nd):                  # newest first, each divided by the length
                        s = s + trs[-1 - i] / nd
                    atr = s
            else:
                alpha = 1.0 / nd
                atr = alpha * tr + (1.0 - alpha) * atr
            base = centre if R["bands_centre"] == "current" else prev_centre
            up = base - (F * atr)
            dn = base + (F * atr)
            # l.37-41
            c1 = C[t - 1] if t > 0 else NAN
            tu1 = out["tup"][-1] if t > 0 else NAN
            td1 = out["tdown"][-1] if t > 0 else NAN
            ru, rd = tu1, td1
            if R["ratchet"] == "nz":
                ru = 0.0 if ru != ru else ru
                rd = 0.0 if rd != rd else rd
            tup = _pmax(up, ru) if c1 > ru else up
            tdown = _pmin(dn, rd) if c1 < rd else dn
            # l.42
            bu, bd = (tup, tdown) if R["trend_bands"] == "current" else (tu1, td1)
            tr1 = out["trend"][-1] if t > 0 else 1       # the previous trend, taken as +1 on bar 0 (l.42)
            if R["trend_test"] == "script":
                trend = 1 if C[t] > bd else (-1 if C[t] < bu else tr1)
            else:
                trend = 1 if (tr1 == -1 and C[t] > bd) else (-1 if (tr1 == 1 and C[t] < bu) else tr1)
            # l.43
            if R["line_bands"] == "current":
                tsl = tup if trend == 1 else tdown
            else:
                tsl = tu1 if trend == 1 else td1
            # l.52-53, l.70
            had = t > 0
            prev_trend = out["trend"][-1] if had else None
            buy = had and trend == 1 and prev_trend == -1
            sell = had and trend == -1 and prev_trend == 1
            change = had and trend - prev_trend != 0
            # l.58-61
            support = pl if _true(pl) else (out["support"][-1] if t > 0 else NAN)
            resistance = ph if _true(ph) else (out["resistance"][-1] if t > 0 else NAN)
            for k, val in (("ph", ph), ("pl", pl), ("centre", centre), ("atr", atr), ("up", up), ("dn", dn),
                           ("tup", tup), ("tdown", tdown), ("tsl", tsl), ("support", support),
                           ("resistance", resistance), ("trend", trend), ("buy", buy), ("sell", sell),
                           ("change", change)):
                out[k].append(val)
        return {k: np.array(out[k], dtype=PP.DTYPES[k]) for k in PP.KEYS}


def run_both(b, **kw):
    return PP.ppst(*b, **kw), Transcription(**kw).run(*b)


# ───────────────────────────── 1. the traps (spec section 8) ─────────────────────────────

def test_trap01_pivot_ties_by_hand():
    """Trap 1, l.15-16. Equal highs at c - 1 and c, then at c and c + 2 (spec's hand test). Strict on both sides
    (the default): no pivot in either case. ``"left"`` lets an equal value stand on the OLDER side, ``"right"`` on the
    newer side, and ``"both"`` on either side. Lows mirror this."""
    a = [10, 11, 15, 15, 12, 11, 10, 9]           # 15 on bars 2 and 3
    b = [10, 11, 15, 12, 15, 11, 10, 9]           # 15 on bars 2 and 4
    want = {                                      # confirmation bar -> value (candidate = bar - 2)
        "a": {"strict": {}, "left": {5: 15.0}, "right": {4: 15.0}, "both": {4: 15.0, 5: 15.0}},
        "b": {"strict": {}, "left": {6: 15.0}, "right": {4: 15.0}, "both": {4: 15.0, 6: 15.0}},
    }
    for name, hs in (("a", a), ("b", b)):
        hs = np.array(hs, np.float64)
        for ties, exp in want[name].items():
            got = PP.pivots(hs, 2, True, ties)
            assert np.flatnonzero(~np.isnan(got)).tolist() == sorted(exp), (name, ties)
            assert all(got[k] == v for k, v in exp.items())
            low = PP.pivots(30.0 - hs, 2, False, ties)                   # the mirror image: the same bars
            assert same(low, np.where(np.isnan(got), NAN, 30.0 - hs[np.arange(len(hs)) - 2])), (name, ties)
            out = PP.ppst(*bars(hs, hs - 20.0), pd=2, ties=ties)        # the keyword reaches the indicator
            assert same(out["ph"], got), (name, ties)
            first = min(exp) if exp else None
            assert (np.isnan(out["centre"]).all() if first is None else
                    np.isnan(out["centre"][:first]).all() and out["centre"][first] == 15.0)
    # the default is strict
    assert same(PP.ppst(*bars(a, np.array(a) - 20.0), pd=2)["ph"], np.full(8, NAN))


def test_trap01_pivot_ties_on_grids():
    """Trap 1 on random walks. Every strict pivot is also a left, right and both pivot, and every left or right pivot
    is a both pivot. On a 0.5 grid the relaxed readings add many pivots; on a 0.01 grid they add few (the spec: 260
    -> 370 / 368 / 518 on its 0.5 grid, under 1% on 0.01)."""
    for grid, lo_gain, hi_gain in ((0.5, 1.2, 1.0), (0.01, 1.0, 1.03)):
        o, h, lo, c = random_bars(4000, 11, grid=grid)
        sets = {}
        for ties in PP.READINGS["ties"]:
            out = PP.ppst(o, h, lo, c, ties=ties)
            sets[ties] = (set(np.flatnonzero(~np.isnan(out["ph"]))), set(np.flatnonzero(~np.isnan(out["pl"]))))
        for side in (0, 1):
            s, le, ri, bo = (sets[k][side] for k in ("strict", "left", "right", "both"))
            assert s <= le and s <= ri and (le | ri) <= bo
            if grid == 0.5:
                assert len(le) > lo_gain * len(s) and len(ri) > lo_gain * len(s) and len(bo) > len(le | ri)
            else:
                assert len(bo) <= hi_gain * len(s) and len(bo) > len(s)


def test_trap02_confirmation_delay():
    """Trap 2, l.15-16. A pivot high on bar 2 (19 above 10, 11 | 13, 12) exists only on bar 4, with the value
    H(2). Cut the series at bar 3 and the pivot is unknown. ``pivot_bar="candidate"`` stores it on bar 2, which is
    look-ahead: the cut series disagrees with the full one there."""
    h = np.array([10, 11, 19, 13, 12, 11.5, 11.8, 11.6])
    lo = h - 1.0
    b = bars(h, lo)
    out = PP.ppst(*b, pd=2)
    assert np.flatnonzero(~np.isnan(out["ph"])).tolist() == [4] and out["ph"][4] == 19.0
    assert np.isnan(out["centre"][:4]).all() and out["centre"][4] == 19.0 and out["resistance"][4] == 19.0
    cut = PP.ppst(*[x[:4] for x in b], pd=2)
    assert np.isnan(cut["ph"]).all() and np.isnan(cut["centre"]).all() and not diff_keys(cut, out, 4)
    la = PP.ppst(*b, pd=2, pivot_bar="candidate")
    assert la["ph"][2] == 19.0 and la["centre"][2] == 19.0 and np.isnan(la["ph"][4])
    la_cut = PP.ppst(*[x[:4] for x in b], pd=2, pivot_bar="candidate")
    assert np.isnan(la_cut["ph"][2]) and "ph" in diff_keys(la_cut, la, 4)
    # the low pivot of the same bars (10.5 on bar 5) is likewise known on bar 7 only
    assert np.flatnonzero(~np.isnan(out["pl"])).tolist() == [7] and out["pl"][7] == 10.5
    assert np.flatnonzero(~np.isnan(la["pl"])).tolist() == [5]
    assert np.isnan(la["ph"][-2:]).all() and np.isnan(la["pl"][-2:]).all()   # the last p bars: not yet known


def test_trap03_outside_bar_feeds_only_its_high():
    """Trap 3, l.24 and l.60-61. A pivot high of 20 on bar 2 (confirmed on bar 4) starts the centre. Bar 6 is an
    outside bar, high 30 and low 1, the extremes of its 5-bar window, so bar 8 has both pivots. The high wins (l.24):
    centre = (20 * 2 + 30) / 3. ``"pl"``: (20 * 2 + 1) / 3. ``"both"``: the high, then the low. Both pivots update
    support and resistance whatever the reading."""
    h = [10, 11, 20, 12, 11, 12, 30, 13, 12, 13]
    lo = [9, 10, 15, 11, 10, 11, 1, 12, 11, 12]
    b = bars(h, lo)
    out = PP.ppst(*b, pd=2)
    assert np.flatnonzero(~np.isnan(out["ph"])).tolist() == [4, 8] and out["ph"][8] == 30.0
    assert np.flatnonzero(~np.isnan(out["pl"])).tolist() == [8] and out["pl"][8] == 1.0
    c_ph = (20.0 * 2 + 30.0) / 3
    c_pl = (20.0 * 2 + 1.0) / 3
    c_both = (c_ph * 2 + 1.0) / 3
    want = {"ph": c_ph, "pl": c_pl, "both": c_both}
    for lastpp, c8 in want.items():
        r = PP.ppst(*b, pd=2, lastpp=lastpp)
        assert same(r["centre"], [NAN] * 4 + [20.0] * 4 + [c8] * 2), lastpp
        assert same(r["support"], [NAN] * 8 + [1.0] * 2) and same(r["resistance"], [NAN] * 4 + [20.0] * 4 + [30.0] * 2)
        assert not diff_keys(r, Transcription(pd=2, lastpp=lastpp).run(*b))
    assert len({c_ph, c_pl, c_both}) == 3
    assert out["up"][8] == c_ph - 3.0 * out["atr"][8] and out["dn"][8] == c_ph + 3.0 * out["atr"][8]


def test_trap04_numbers_as_conditions():
    """Trap 4, l.24-25 and l.60-61. In Pine v4 a float condition is true when it is neither na nor 0. A pivot high of
    exactly 0.0 exists (``ph`` holds 0.0), but it does not enter the centre or the resistance. With a true pivot low
    on the same bar, that low enters instead. A pivot low of 0.0 does not move the support. Negative pivots are true."""
    assert PP.truthy([NAN, 0.0, -0.0, 1.0, -2.0, 1e-300]).tolist() == [False, False, False, True, True, True]
    # a pivot high of 0 on bar 2 (confirmed on 4), a pivot low of -4 on bar 4 (on 6), a pivot high of -1 on 6 (on 8)
    h = [-3, -2, 0, -2, -3, -2.5, -1, -2, -2.2, -2.4]
    lo = [-4, -3, -1, -3, -4, -3.5, -2, -3, -3.2, -3.4]
    out = PP.ppst(*bars(h, lo), pd=2)
    assert out["ph"][4] == 0.0 and np.flatnonzero(~np.isnan(out["ph"])).tolist() == [4, 8]
    assert np.flatnonzero(~np.isnan(out["pl"])).tolist() == [6] and out["pl"][6] == -4.0
    assert same(out["centre"], [NAN] * 6 + [-4.0, -4.0, (-4.0 * 2 + -1.0) / 3, (-4.0 * 2 + -1.0) / 3])
    assert same(out["resistance"], [NAN] * 8 + [-1.0, -1.0]) and same(out["support"], [NAN] * 6 + [-4.0] * 4)
    assert np.isnan(out["up"][:6]).all() and np.isfinite(out["up"][6:]).all()
    # a pivot high of 0 and a pivot low of -10 on the same bar: the low is the bar's pivot
    two = PP.ppst(*bars([-3, -2, 0, -2, -3], [-5, -4, -10, -4, -5]), pd=2)
    assert two["ph"][4] == 0.0 and two["pl"][4] == -10.0
    assert two["centre"][4] == -10.0 and two["support"][4] == -10.0 and np.isnan(two["resistance"]).all()
    # a pivot low of exactly 0: no support and no centre
    zero = PP.ppst(*bars([4, 3, 1, 3, 4], [3, 2, 0, 2, 3]), pd=2)
    assert zero["pl"][4] == 0.0 and np.isnan(zero["support"]).all() and np.isnan(zero["centre"]).all()
    for b in (bars(h, lo), bars([-3, -2, 0, -2, -3], [-5, -4, -10, -4, -5]), bars([4, 3, 1, 3, 4], [3, 2, 0, 2, 3])):
        assert not diff_keys(PP.ppst(*b, pd=2), Transcription(pd=2).run(*b))


def test_trap05_centre_arithmetic():
    """Trap 5, l.23-30. Three pivot highs, 1.1, 2.9 and 2.2, on bars 2, 6 and 10 (confirmed on 4, 8 and 12; the
    flat lows make no strict pivot). The centre is 1.1, then (1.1 * 2 + 2.9) / 3 = 1.7, then (1.7 * 2 + 2.2) / 3 =
    1.8666666666666665: the doubling, one addition, one division. ``"step"`` (c + (P - c) / 3) and ``"weights"``
    ((2/3) c + P / 3) are the same in real arithmetic but end on 1.7000000000000002 and 1.866666666666667 /
    1.8666666666666667."""
    h = [1, 1, 1.1, 1, 1, 1, 2.9, 1, 1, 1, 2.2, 1, 1]
    lo = [0.5] * 13
    b = bars(h, lo)
    c2 = (1.1 * 2 + 2.9) / 3
    c3 = (c2 * 2 + 2.2) / 3
    assert c2 == 1.7 and c3 == 1.8666666666666665
    want = {"script": (1.7, 1.8666666666666665), "step": (1.7000000000000002, 1.866666666666667),
            "weights": (1.7000000000000002, 1.8666666666666667)}
    for f, (w2, w3) in want.items():
        out = PP.ppst(*b, pd=2, centre_formula=f)
        assert np.flatnonzero(~np.isnan(out["ph"])).tolist() == [4, 8, 12] and np.isnan(out["pl"]).all()
        assert same(out["centre"], [NAN] * 4 + [1.1] * 4 + [w2] * 4 + [w3]), f
        assert not diff_keys(out, Transcription(pd=2, centre_formula=f).run(*b)), f
    # the numba fold equals plain Python floats on many pivots, for every formula (no fused multiply-add)
    rng = np.random.default_rng(5)
    v = rng.uniform(1000.0, 3000.0, 20000)
    for f in PP.READINGS["centre_formula"]:
        got = PP._centre_kernel(v, np.full(len(v), NAN), 0, PP._FORMULA[f])
        t = Transcription(centre_formula=f)
        ref, cen = [], NAN
        for x in v.tolist():
            cen = t.update(cen, x)
            ref.append(cen)
        assert same(got, ref), f
    assert not same(PP._centre_kernel(v, np.full(len(v), NAN), 0, 0), PP._centre_kernel(v, np.full(len(v), NAN), 0, 1))


def _flip_bars_with_a_new_pivot(out):
    """Flip bars on which a pivot enters the centre."""
    n = len(out["trend"])
    cen = out["centre"]
    moved = np.zeros(n, bool)
    moved[1:] = ~np.isnan(cen[1:]) & ~np.isnan(cen[:-1]) & (cen[1:] != cen[:-1])
    return np.flatnonzero(out["change"] & moved & ~np.isnan(np.roll(out["tup"], 1)))


def test_trap06_order_within_a_bar():
    """Trap 6, l.23-43. On a bar where a pivot is confirmed and the trend flips, the order is centre, then bands, then
    trend. The bands and the line of that bar already hold the new pivot, but the flip was decided against the
    previous bar's bands, so the pivot cannot move it. Removing the pivot (a higher high, or a lower low, on the
    confirmation bar) leaves the trend unchanged up to that bar. ``bands_centre="previous"`` builds the bands from
    the previous bar's centre."""
    b = random_bars(12000, 21)
    o, h, lo, c = b
    out = PP.ppst(*b)
    alt = PP.ppst(*b, bands_centre="previous")
    found = _flip_bars_with_a_new_pivot(out)
    assert len(found) >= 20 and out["buy"][found].any() and out["sell"][found].any()
    for t in found[:20]:
        assert out["up"][t] == out["centre"][t] - (3.0 * out["atr"][t])
        assert out["dn"][t] == out["centre"][t] + (3.0 * out["atr"][t])
        if out["buy"][t]:
            assert c[t] > out["tdown"][t - 1] and out["tsl"][t] == out["tup"][t]
        else:
            assert out["sell"][t] and not c[t] > out["tdown"][t - 1] and c[t] < out["tup"][t - 1]
            assert out["tsl"][t] == out["tdown"][t]
        assert alt["up"][t] == out["centre"][t - 1] - (3.0 * out["atr"][t]) != out["up"][t]
        # remove the pivot confirmed on bar t: the trend up to bar t does not move, the bands of bar t do
        h2, lo2 = h.copy(), lo.copy()
        if PP.truthy(out["ph"][t]):
            h2[t] = h[t - 2] + 1.0
        if PP.truthy(out["pl"][t]):
            lo2[t] = lo[t - 2] - 1.0
        r = PP.ppst(o, h2, lo2, c)
        assert np.array_equal(r["trend"][:t + 1], out["trend"][:t + 1]) and r["centre"][t] != out["centre"][t]
    assert diff_keys(out, alt) and not diff_keys(alt, Transcription(bands_centre="previous").run(*b))


def test_trap07_no_fallback_in_the_ratchet():
    """Trap 7, l.40-41. While TUp[t-1] is na the test C[t-1] > TUp[t-1] is false, so on the first bar with bands TUp =
    Up and TDown = Dn. ``ratchet="nz"`` (0 for na) changes no number while Up > 0 at positive prices. With closes near
    1 and an ATR of 1, Up is about -1.8 on the first band bar, and nz gives max(Up, 0) = 0 there and after."""
    b = random_bars(3000, 3)
    out = PP.ppst(*b)
    f = int(np.argmax(~np.isnan(out["up"])))
    assert f == max(9, int(np.argmax(~np.isnan(out["centre"])))) and f >= 9
    assert out["tup"][f] == out["up"][f] and out["tdown"][f] == out["dn"][f]
    assert b[3][f - 1] > out["up"][f]                     # the close was above: still no ratchet on bar f
    assert not diff_keys(out, PP.ppst(*b, ratchet="nz"))
    low = sine_bars()
    s, z = PP.ppst(*low), PP.ppst(*low, ratchet="nz")
    f = int(np.argmax(~np.isnan(s["up"])))
    assert f == 9 and s["up"][f] < 0 and s["tup"][f] == s["up"][f] and z["tup"][f] == 0.0
    assert np.all(z["tup"][f:] == 0.0) and np.all(s["tup"][f:] < 0) and same(s["tdown"], z["tdown"])
    assert not diff_keys(z, Transcription(ratchet="nz").run(*low))


def _close_set(b, t, value):
    o, h, lo, c = (x.copy() for x in b)
    c[t] = value
    return [o, h, lo, c]


def test_trap08_trend_test_is_strict_and_reads_the_previous_bands():
    """Trap 8, l.42. A close exactly equal to TDown[t-1] does not flip a down trend up, and one float above it does.
    A close exactly equal to TUp[t-1] does not flip an up trend down, and one float below it does. Only the close of
    bar t is changed, and bar t - 1's bands do not read it (the ATR of bar t reads C[t-1], the pivots no close)."""
    b = random_bars(1500, 8)
    out = PP.ppst(*b)
    n = len(b[3])
    tu, td, tr = out["tup"], out["tdown"], out["trend"]
    ok = np.zeros(n, bool)
    ok[1:] = np.isfinite(tu[:-1]) & (tu[:-1] < td[:-1])
    downs = [t for t in np.flatnonzero(ok) if tr[t - 1] == -1 and tr[t] == -1][:10]
    ups = [t for t in np.flatnonzero(ok) if tr[t - 1] == 1 and tr[t] == 1][:10]
    assert len(downs) == 10 and len(ups) == 10
    for t in downs:
        at = PP.ppst(*_close_set(b, t, td[t - 1]))
        assert at["tdown"][t - 1] == td[t - 1] and at["trend"][t] == -1 and not at["buy"][t]
        above = PP.ppst(*_close_set(b, t, np.nextafter(td[t - 1], np.inf)))
        assert above["trend"][t] == 1 and above["buy"][t] and above["change"][t]
    for t in ups:
        at = PP.ppst(*_close_set(b, t, tu[t - 1]))
        assert at["tup"][t - 1] == tu[t - 1] and at["trend"][t] == 1 and not at["sell"][t]
        below = PP.ppst(*_close_set(b, t, np.nextafter(tu[t - 1], -np.inf)))
        assert below["trend"][t] == -1 and below["sell"][t]


def test_trap08_current_bands_differ_only_between_the_two_bands():
    """Trap 8: reading this bar's bands (``trend_bands="current"``) moves the trend only where the close lies
    between the previous bar's band and this bar's on one side. The bands never read the trend, so they are the same
    under both readings. With the defaults that is rare: when this was written, 124 trend bars differed in 500,000
    random-walk bars (five walks of 100,000). With factor 1 and ATR 1 it is frequent."""
    for kw, n, seed, least in ((dict(factor=1, pd=1), 3000, 80, 20), (dict(), 26000, 0, 1)):
        b = random_bars(n, seed, start=1000.0)
        a, cur = PP.ppst(*b, **kw), PP.ppst(*b, **kw, trend_bands="current")
        assert diff_keys(a, cur) and set(diff_keys(a, cur)) <= {"trend", "tsl", "buy", "sell", "change"}
        c, tu, td = b[3], a["tup"], a["tdown"]
        tr_a, tr_c = a["trend"], cur["trend"]
        split = [t for t in range(1, n) if tr_a[t - 1] == tr_c[t - 1] and tr_a[t] != tr_c[t]]
        assert len(split) >= least, kw
        for t in split:
            between_d = min(td[t - 1], td[t]) <= c[t] <= max(td[t - 1], td[t])
            between_u = min(tu[t - 1], tu[t]) <= c[t] <= max(tu[t - 1], tu[t])
            assert between_d or between_u, (kw, t)
        if kw:
            assert not diff_keys(cur, Transcription(**kw, trend_bands="current").run(*b))
        else:
            assert len(split) < 0.05 * a["change"].sum()                  # rare against the flips at the defaults


def test_trap08_crossed_bands_by_hand():
    """Trap 8 on the ratchet and trend loop itself. TUp holds 95 while the closes stay above it, and Dn drops to 92,
    so the bands cross. A close of 93.5 then passes both tests. The up test comes first, so the script stays +1. The
    trend-conditioned test (Kivanc's) flips a +1 trend down there. From a -1 trend both flip up."""
    up = np.array([90.0, 95.0, 80.0, 80.0])
    dn = np.array([110.0, 105.0, 92.0, 92.0])
    c = np.array([100.0, 100.0, 100.0, 93.5])
    tup, tdn, tr = PP._band_kernel(c, up, dn, False, False, False)
    assert tup.tolist() == [90.0, 95.0, 95.0, 95.0] and tdn.tolist() == [110.0, 105.0, 92.0, 92.0]
    assert tr.tolist() == [1, 1, 1, 1] and tr.dtype == np.int8
    assert PP._band_kernel(c, up, dn, False, False, True)[2].tolist() == [1, 1, 1, -1]
    # from a -1 trend: the close of bar 1 (89) is below TUp[0] = 90; the close of bar 2 (100) is back above TUp[1] =
    # 95, so the ratchet holds TUp at 96 on bar 3 while TDown falls to 92 (crossed). The close of bar 4 (93.5) lies
    # between them: both readings flip up
    up2 = np.array([90.0, 95.0, 96.0, 80.0, 80.0])
    dn2 = np.array([110.0, 105.0, 104.0, 92.0, 92.0])
    c2 = np.array([100.0, 89.0, 100.0, 100.0, 93.5])
    for cond in (False, True):
        tup2, tdn2, tr2 = PP._band_kernel(c2, up2, dn2, False, False, cond)
        assert tup2.tolist() == [90.0, 95.0, 96.0, 96.0, 96.0] and tdn2.tolist() == [110.0, 105.0, 104.0, 92.0, 92.0]
        assert tup2[3] > tdn2[3] and tdn2[3] < c2[4] < tup2[3]
        assert tr2.tolist() == [1, -1, -1, -1, 1], cond
    # the na start: no ratchet and no flip while the bands are na (6 > this bar's TDown 5 on bar 2, but the test reads
    # TDown[1], which is na); then the ratchet (C[2] = 6 > TUp[2] = 1: max(2, 1)) and a close of 0 below TUp[2]
    upn, dnn = np.array([NAN, NAN, 1.0, 2.0]), np.array([NAN, NAN, 5.0, 4.0])
    tup3, tdn3, tr3 = PP._band_kernel(np.array([3.0, 0.5, 6.0, 0.0]), upn, dnn, False, False, False)
    assert same(tup3, [NAN, NAN, 1.0, 2.0]) and same(tdn3, [NAN, NAN, 5.0, 4.0]) and tr3.tolist() == [1, 1, 1, -1]
    # trend_bands="current" on closes 3, 0.5, 0.5, 4.5: bar 2 reads its own TUp (1) and sells on 0.5, and bar 3 reads
    # its own TDown (4) and buys on 4.5. The script reads the previous bar's bands: na on bar 2, then TUp 1 / TDown 5
    # on bar 3, which 4.5 crosses neither way, so it stays +1 throughout
    cc = np.array([3.0, 0.5, 0.5, 4.5])
    cur = PP._band_kernel(cc, upn, dnn, False, True, False)
    prev = PP._band_kernel(cc, upn, dnn, False, False, False)
    assert same(cur[0], prev[0]) and same(cur[1], prev[1]) and same(cur[1], [NAN, NAN, 5.0, 4.0])
    assert cur[2].tolist() == [1, 1, -1, 1] and prev[2].tolist() == [1, 1, 1, 1]


def test_trap08_crossed_bands_on_bars():
    """Trap 8 end to end. Factor 1, ATR 50, a quiet series near 100, and a spike low to 88 on bar 60 (a pivot low
    confirmed on bar 62). The centre falls to about 96.1 while TUp holds at about 99.14, so TDown (about 97.32) drops
    below it. The close of bar 63 (98.2) lies between the bands. The script keeps the +1 trend, and the conditioned
    test sells on bar 63. The two readings agree on every bar before."""
    b = spike_bars()
    c = b[3]
    s = PP.ppst(*b, factor=1, pd=50)
    k = PP.ppst(*b, factor=1, pd=50, trend_test="conditioned")
    assert s["pl"][62] == 88.0 and s["tup"][62] > s["tdown"][62]
    assert np.flatnonzero(s["tup"] > s["tdown"]).tolist()[0] == 62
    assert s["tdown"][62] < c[63] < s["tup"][62]
    assert s["trend"][63] == 1 and not s["sell"][63]
    assert k["trend"][63] == -1 and k["sell"][63] and np.flatnonzero(k["trend"] != s["trend"]).tolist()[0] == 63
    assert not diff_keys(s, k, 63)
    for kw in (dict(factor=1, pd=50), dict(factor=1, pd=50, trend_test="conditioned")):
        assert not diff_keys(PP.ppst(*b, **kw), Transcription(**kw).run(*b))


def test_trap08_conditioned_equals_script_without_crossed_bands():
    """Trap 8: the trend-conditioned test differs from the script only after crossed bands. With no bar where
    TUp[t-1] > TDown[t-1], the two give the same outputs on every key. As the spec found, random walks do not cross
    the bands, not even with factor 1, ATR 50 and many outside bars. The spike bars of ``test_trap08_crossed_bands_on_
    bars`` do, and there the first difference comes on the bar after the first crossed bar."""
    for seed, kw, outside in ((1, {}, 0), (2, {}, 0), (3, {}, 0), (4, {}, 0), (9, dict(factor=1, pd=50), 300)):
        b = random_bars(3000, seed, outside=outside)
        s, k = PP.ppst(*b, **kw), PP.ppst(*b, **kw, trend_test="conditioned")
        assert not np.any(s["tup"] > s["tdown"]) and not diff_keys(s, k)
    s = PP.ppst(*spike_bars(), factor=1, pd=50)
    k = PP.ppst(*spike_bars(), factor=1, pd=50, trend_test="conditioned")
    first_cross = int(np.flatnonzero(s["tup"] > s["tdown"])[0])
    assert int(np.flatnonzero(s["trend"] != k["trend"])[0]) == first_cross + 1


def test_trap09_the_trend_starts_at_plus_one():
    """Trap 9, l.42. With no previous trend the fallback is +1. Bar 0 is +1, and so is every bar up to the first band
    bar, even on a falling series: the first flip can come one bar after the bands first exist."""
    for seed, pd, prd in ((4, 10, 2), (5, 1, 1), (6, 50, 3)):
        o, h, lo, c = random_bars(800, seed)
        drop = np.linspace(0.0, -60.0, 800)
        b = [o + drop, h + drop, lo + drop, c + drop]
        out = PP.ppst(*b, pd=pd, prd=prd)
        f = int(np.argmax(~np.isnan(out["up"])))
        assert f == max(pd - 1, int(np.argmax(~np.isnan(out["centre"]))))
        assert np.all(out["trend"][:f + 1] == 1) and not out["change"][:f + 1].any()
        first = int(np.argmax(out["change"]))
        assert out["change"].any() and first > f and out["sell"][first]
    one = PP.ppst([1.0], [2.0], [0.5], [1.0])
    assert one["trend"].tolist() == [1] and one["trend"].dtype == np.int8


def test_trap10_the_line_reads_this_bars_bands():
    """Trap 10, l.43. The line is TUp in a +1 trend and TDown otherwise, both of THIS bar, so it moves on the bar where
    its band moves (a pivot confirmed there, the ATR). ``line_bands="previous"`` (the previous bar's bands) lags one
    bar: it differs from the line on every bar where the band of the trend's side moved, and on no other key."""
    b = random_bars(2000, 12)
    out = PP.ppst(*b)
    assert same(out["tsl"], np.where(out["trend"] == 1, out["tup"], out["tdown"]))
    lag = PP.ppst(*b, line_bands="previous")
    tu1, td1 = I.hist(out["tup"], 1), I.hist(out["tdown"], 1)
    assert same(lag["tsl"], np.where(out["trend"] == 1, tu1, td1))
    assert diff_keys(out, lag) == ["tsl"]
    moved_up = (out["trend"] == 1) & np.isfinite(tu1) & (out["tup"] != tu1)
    moved_dn = (out["trend"] == -1) & np.isfinite(td1) & (out["tdown"] != td1)
    assert moved_up.sum() > 100 and moved_dn.sum() > 100
    assert np.all(out["tsl"][moved_up | moved_dn] != lag["tsl"][moved_up | moved_dn])
    assert not diff_keys(lag, Transcription(line_bands="previous").run(*b))


def test_trap11_factor_as_written_and_fractional():
    """Trap 11, l.7. The script writes the factor as the integer 3 (step 0.1): 3 * A is 3.0 * A exactly. A fractional
    factor is accepted, and the input's minval of 1 is enforced."""
    b = random_bars(1500, 13)
    a, f = PP.ppst(*b, factor=3), PP.ppst(*b, factor=3.0)
    assert not diff_keys(a, f) and not diff_keys(a, PP.ppst(*b))
    assert same(a["up"], a["centre"] - 3.0 * a["atr"]) and same(a["dn"], a["centre"] + 3.0 * a["atr"])
    frac = PP.ppst(*b, factor=2.5)
    assert same(frac["up"], frac["centre"] - 2.5 * frac["atr"]) and diff_keys(frac, a)
    assert not diff_keys(frac, Transcription(factor=2.5).run(*b))
    PP.ppst(*b, factor=1)
    for bad in (0.99, 0.0, -3.0, NAN, math.inf, True, "3", None):
        with pytest.raises(ValueError):
            PP.ppst(*b, factor=bad)


def test_trap12_one_atr_equal_to_study_1():
    """Trap 12, l.33-34. The ATR is one value per bar, study 1's ``tradeiq_ind.atr`` bit for bit, with its seed (the
    SMA of the first n true ranges, the first true range being high - low) and its update. Up and Dn use the same
    product F * A."""
    for seed, pd in ((14, 10), (15, 1), (16, 2), (17, 50)):
        b = random_bars(1200, seed)
        out = PP.ppst(*b, pd=pd)
        ref = I.atr(b[1], b[2], b[3], pd)
        assert same(out["atr"], ref) and np.isnan(out["atr"][:pd - 1]).all() and np.isfinite(out["atr"][pd - 1:]).all()
        m = 3.0 * ref
        assert same(out["up"], out["centre"] - m) and same(out["dn"], out["centre"] + m)
    # the seed by hand: highs 3, 4, 5, lows 1, 2, 3, closes 2, 3, 4 give true ranges 2, 2, 2 and ATR(2) na, 2, 2
    tiny = PP.ppst([2.0, 3.0, 4.0], [3.0, 4.0, 5.0], [1.0, 2.0, 3.0], [2.0, 3.0, 4.0], pd=2)
    assert same(tiny["atr"], [NAN, 2.0, 2.0])


def test_trap13_support_and_resistance_are_not_shifted():
    """Trap 13, l.58-65. The S/R circles are drawn p bars back, for display only. The values sit on the confirmation
    bar and are held. Read at the pivot bar (``pivot_bar="candidate"``) they appear p bars earlier: look-ahead."""
    b = bars([10, 11, 20, 12, 11, 12, 30, 13, 12, 13], [9, 10, 15, 11, 10, 11, 1, 12, 11, 12])
    out = PP.ppst(*b, pd=2)
    assert same(out["resistance"], [NAN] * 4 + [20.0] * 4 + [30.0] * 2)
    assert same(out["support"], [NAN] * 8 + [1.0] * 2)
    la = PP.ppst(*b, pd=2, pivot_bar="candidate")
    assert same(la["resistance"], [NAN] * 2 + [20.0] * 4 + [30.0] * 4)
    assert same(la["support"], [NAN] * 6 + [1.0] * 4)


def test_trap14_the_line_has_a_value_on_flip_bars():
    """Trap 14, l.46. The line's colour is none on a flip bar, which leaves a gap in the plot. That is display only:
    the port's line has a value on every flip bar."""
    out = PP.ppst(*random_bars(3000, 18))
    fl = np.flatnonzero(out["change"])
    assert len(fl) > 20 and np.isfinite(out["tsl"][fl]).all()
    assert np.all(out["tsl"][out["buy"]] == out["tup"][out["buy"]])
    assert np.all(out["tsl"][out["sell"]] == out["tdown"][out["sell"]])


def test_trap15_no_change_on_bar_0():
    """Trap 15, l.70. The change of the trend is na on bar 0, hence false, although the trend there is +1. After that,
    a change is a Buy or a Sell, never both."""
    for seed in (19, 20):
        out = PP.ppst(*random_bars(1500, seed))
        assert not out["change"][0] and not out["buy"][0] and not out["sell"][0]
        assert np.array_equal(out["change"], out["buy"] | out["sell"]) and not (out["buy"] & out["sell"]).any()
        fl = np.flatnonzero(out["change"])
        assert np.all(np.diff(out["trend"].astype(int))[fl - 1] != 0)
        assert np.all(out["trend"][fl][1:] != out["trend"][fl][:-1])           # flips alternate
    assert PP.ppst([], [], [], [])["change"].dtype == np.bool_


def test_trap16_no_pivot_before_bar_2p():
    """Trap 16, l.15-16. The window needs 2p + 1 bars, so with p = 2 there is no pivot on bars 0-3. On highs 20, 15,
    10, 9, 8 and lows 5, 1, 6, 7, 7.5, a window cut at bar 0 (``start_window="short"``) would find a pivot high of
    bar 0 on bar 2, and a pivot low of bar 1 on bar 3."""
    b = bars([20, 15, 10, 9, 8], [5, 1, 6, 7, 7.5])
    full = PP.ppst(*b, pd=2)
    assert np.isnan(full["ph"]).all() and np.isnan(full["pl"]).all() and np.isnan(full["centre"]).all()
    short = PP.ppst(*b, pd=2, start_window="short")
    assert same(short["ph"], [NAN, NAN, 20.0, NAN, NAN]) and same(short["pl"], [NAN, NAN, NAN, 1.0, NAN])
    assert same(short["centre"], [NAN, NAN, 20.0, (20.0 * 2 + 1.0) / 3, (20.0 * 2 + 1.0) / 3])
    assert not diff_keys(short, Transcription(pd=2, start_window="short").run(*b))
    # the pivots of the full window from bar 2p on are the same under both readings
    rb = random_bars(500, 22)
    for p in (1, 2, 5):
        f, s = PP.ppst(*rb, prd=p), PP.ppst(*rb, prd=p, start_window="short")
        assert same(f["ph"][2 * p:], s["ph"][2 * p:]) and np.isnan(f["ph"][:2 * p]).all()
        assert np.isnan(s["ph"][:p]).all() and np.isnan(s["pl"][:p]).all()


# ───────────────────────────── 2. warm-up, na, ties, inputs ─────────────────────────────

@pytest.mark.parametrize("prd, pd", [(1, 1), (2, 10), (3, 2), (5, 50), (2, 1), (4, 10)])
def test_warm_up_and_first_values(prd, pd):
    """The contract's first values: the pivots from bar 2p, the ATR from bar pd - 1, the centre from the first pivot
    bar f, the bands and the line from max(pd - 1, f), support and resistance from their first pivots. The trend is
    +1 and no signal fires up to the first band bar."""
    out = PP.ppst(*random_bars(600, 100 + prd * 7 + pd), prd=prd, pd=pd)
    for k in ("ph", "pl"):
        assert np.isnan(out[k][:2 * prd]).all() and (~np.isnan(out[k])).any()
    atr = out["atr"]
    assert np.isnan(atr[:pd - 1]).all() and np.isfinite(atr[pd - 1:]).all()
    piv = ~np.isnan(out["ph"]) | ~np.isnan(out["pl"])
    f = int(np.argmax(piv))
    assert f >= 2 * prd and np.isnan(out["centre"][:f]).all() and np.isfinite(out["centre"][f:]).all()
    g = max(pd - 1, f)
    for k in ("up", "dn", "tup", "tdown", "tsl"):
        assert np.isnan(out[k][:g]).all() and np.isfinite(out[k][g:]).all(), k
    for k, src in (("support", "pl"), ("resistance", "ph")):
        s = int(np.argmax(~np.isnan(out[src])))
        assert np.isnan(out[k][:s]).all() and np.isfinite(out[k][s:]).all(), k
    assert np.all(out["trend"][:g + 1] == 1)
    for k in BOOL_KEYS:
        assert not out[k][:g + 1].any(), k


def test_short_series_from_0_to_20_bars():
    """Series of 0-20 bars: the right shapes and dtypes and no error, equal to the transcription bit for bit."""
    b = random_bars(20, 23, grid=0.5)
    for n in range(21):
        part = [x[:n] for x in b]
        for kw in (dict(), dict(prd=1, pd=1), dict(prd=5, pd=2), dict(prd=1, pd=1, start_window="short"),
                   dict(prd=2, pd=1, pivot_bar="candidate", lastpp="both")):
            out = PP.ppst(*part, **kw)
            assert tuple(out) == PP.KEYS
            for k, v in out.items():
                assert v.shape == (n,) and v.dtype == np.dtype(PP.DTYPES[k]), (n, k)
            assert not diff_keys(out, Transcription(**kw).run(*part)), (n, kw)


def test_incomplete_bars_are_refused_volume_is_not_read():
    b = random_bars(50, 24)
    for i, name in enumerate(("o", "h", "l", "c")):
        for bad in (NAN, math.inf, -math.inf):
            x = [y.copy() for y in b]
            x[i][17] = bad
            with pytest.raises(ValueError, match=rf"{name}: na or an infinite value at bar 17"):
                PP.ppst(*x)
    base = PP.ppst(*b)
    vol = np.full(50, NAN)
    assert not diff_keys(base, PP.ppst(*b, vol)) and not diff_keys(base, PP.ppst(*b, v=np.arange(50.0)))
    with pytest.raises(ValueError, match="v: 49 values against 50 bars"):
        PP.ppst(*b, v=np.ones(49))
    # the open is not read either
    o2 = b[0] + 1000.0
    assert not diff_keys(base, PP.ppst(o2, *b[1:]))


def test_na_rules_inside_the_computation():
    """Pine's na rules where they act: no bands while the centre or the ATR is na, so no ratchet and no flip and an na
    line; max / min with na give na. That also holds under the ``nz`` ratchet: on a bar where Up is still na but
    TUp[t-1] is na and the previous close is positive, nz gives max(na, 0) = na, not 0."""
    b = random_bars(300, 25)
    out = PP.ppst(*b, pd=50)
    g = int(np.argmax(~np.isnan(out["up"])))
    assert g == 49 and np.isnan(out["tsl"][:g]).all() and np.all(out["trend"][:g + 1] == 1)
    z = PP.ppst(*b, pd=50, ratchet="nz")
    assert same(np.isnan(z["tup"]), np.isnan(out["up"])) and same(np.isnan(z["tdown"]), np.isnan(out["dn"]))
    up = np.array([NAN, NAN, -2.0, -1.0])
    tup, _, _ = PP._band_kernel(np.ones(4), up, np.full(4, 5.0), True, False, False)
    assert same(tup, [NAN, NAN, 0.0, 0.0])
    tup, _, _ = PP._band_kernel(np.ones(4), up, np.full(4, 5.0), False, False, False)
    assert same(tup, [NAN, NAN, -2.0, -1.0])
    assert PP._pmax(NAN, 0.0) != PP._pmax(NAN, 0.0) and PP._pmin(1.0, NAN) != PP._pmin(1.0, NAN)
    assert PP._pmax(1.0, 2.0) == 2.0 and PP._pmin(1.0, 2.0) == 1.0


def test_ratchet_ties_are_strict():
    """l.40-41: a previous close exactly equal to TUp[t-1] does not ratchet TUp (TUp = Up), and one float above it
    does. The same holds for TDown. Only the previous close is changed, so the bands of bar t - 1 do not move (its
    ATR reads C[t-2], its centre no close). Kept: the bars where, after the change, Up[t] is still below TUp[t-1]
    (Dn[t] above TDown[t-1]), so that the ratchet would change the value."""
    b = random_bars(2000, 26)
    out = PP.ppst(*b)
    tu, td = out["tup"], out["tdown"]
    c = b[3]
    n = len(c)
    act_u = [t for t in range(3, n) if np.isfinite(tu[t - 2]) and c[t - 2] > tu[t - 2] and c[t - 1] > tu[t - 1]
             and out["up"][t] < tu[t - 1]]
    act_d = [t for t in range(3, n) if np.isfinite(td[t - 2]) and c[t - 2] < td[t - 2] and c[t - 1] < td[t - 1]
             and out["dn"][t] > td[t - 1]]
    done_u = done_d = 0
    for t in act_u:
        at = PP.ppst(*_close_set(b, t - 1, tu[t - 1]))
        assert at["tup"][t - 1] == tu[t - 1]
        if not at["up"][t] < tu[t - 1]:
            continue
        assert at["tup"][t] == at["up"][t]
        above = PP.ppst(*_close_set(b, t - 1, np.nextafter(tu[t - 1], np.inf)))
        assert above["tup"][t] == tu[t - 1] > above["up"][t]
        done_u += 1
        if done_u == 6:
            break
    for t in act_d:
        at = PP.ppst(*_close_set(b, t - 1, td[t - 1]))
        assert at["tdown"][t - 1] == td[t - 1]
        if not at["dn"][t] > td[t - 1]:
            continue
        assert at["tdown"][t] == at["dn"][t]
        below = PP.ppst(*_close_set(b, t - 1, np.nextafter(td[t - 1], -np.inf)))
        assert below["tdown"][t] == td[t - 1] < below["dn"][t]
        done_d += 1
        if done_d == 6:
            break
    assert done_u == 6 and done_d == 6


def test_input_validation():
    b = random_bars(40, 27)
    ok = PP.ppst(*b)
    with pytest.raises(ValueError, match="equal length"):
        PP.ppst(b[0][:-1], *b[1:])
    with pytest.raises(ValueError, match="1-D"):
        PP.ppst(np.vstack([b[0], b[0]]), *b[1:])
    for bad in (0, 51, 2.5, -1, True, NAN, "2", None):
        with pytest.raises(ValueError, match="prd"):
            PP.ppst(*b, prd=bad)
    for bad in (0, 1.5, -10, False, math.inf, None):
        with pytest.raises(ValueError, match="pd"):
            PP.ppst(*b, pd=bad)
    assert not diff_keys(ok, PP.ppst(*b, prd=2.0, pd=10.0, factor=np.float64(3)))
    PP.ppst(*b, prd=50)
    PP.ppst(*b, prd=1, pd=1, factor=1)
    for name, values in PP.READINGS.items():
        for v in values:
            PP.ppst(*b, **{name: v})
        for bad in ("STRICT", "", None, 1, True, values[0] + " "):
            with pytest.raises(ValueError, match=name):
                PP.ppst(*b, **{name: bad})
    with pytest.raises(TypeError):
        PP.ppst(*b, period=2)
    with pytest.raises(TypeError):
        PP.ppst(*b, None, 2)                         # the inputs are keyword-only
    with pytest.raises(ValueError):
        PP.pivots(np.array([1.0, NAN, 2.0]), 1)
    with pytest.raises(ValueError):
        PP.pivots(np.arange(5.0), 0)
    with pytest.raises(ValueError):
        PP.pivots(np.arange(5.0), 1, ties="loose")


def test_inputs_are_not_modified_and_lists_are_accepted():
    b = random_bars(300, 28)
    keep = [x.copy() for x in b]
    out = PP.ppst(*b)
    assert all(np.array_equal(x, y) for x, y in zip(b, keep))
    assert not diff_keys(out, PP.ppst(*[x.tolist() for x in b]))
    out["trend"][:] = 0                               # the outputs are fresh arrays
    assert np.array_equal(b[3], keep[3]) and PP.ppst(*b)["trend"][0] == 1


def test_contract_keys_dtypes_defaults_and_readings():
    out = PP.ppst(*random_bars(100, 29))
    assert tuple(out) == PP.KEYS and len(PP.KEYS) == 15 and set(PP.FLOAT_KEYS) | {"trend", "buy", "sell",
                                                                                   "change"} == set(PP.KEYS)
    for k, v in out.items():
        assert v.dtype == np.dtype(PP.DTYPES[k]) and v.shape == (100,), k
    sig = inspect.signature(PP.ppst).parameters
    assert [k for k in sig][:5] == ["o", "h", "l", "c", "v"] and sig["v"].default is None
    for k, v in PP.DEFAULTS.items():
        assert sig[k].default == v and sig[k].kind is inspect.Parameter.KEYWORD_ONLY, k
    for k, values in PP.READINGS.items():
        assert sig[k].default == values[0] and sig[k].kind is inspect.Parameter.KEYWORD_ONLY, k
    assert set(sig) == {"o", "h", "l", "c", "v"} | set(PP.DEFAULTS) | set(PP.READINGS)
    assert PP.DEFAULTS == {"prd": 2, "factor": 3.0, "pd": 10}
    assert PP.LOOKAHEAD_READINGS == {"pivot_bar": "candidate"}


def test_event_tables():
    b = bars([10, 11, 20, 12, 11, 12, 30, 13, 12, 13], [9, 10, 15, 11, 10, 11, 1, 12, 11, 12])
    out = PP.ppst(*b, pd=2)
    ev = PP.pivot_events(out, 2)
    assert ev["side"].tolist() == [1, 1, -1] and ev["bar"].tolist() == [2, 6, 6]
    assert ev["confirm_bar"].tolist() == [4, 8, 8] and ev["value"].tolist() == [20.0, 30.0, 1.0]
    la = PP.pivot_events(PP.ppst(*b, pd=2, pivot_bar="candidate"), 2, "candidate")
    assert all(np.array_equal(la[k], ev[k]) for k in ev)
    rb = random_bars(2000, 30)
    r = PP.ppst(*rb)
    fe = PP.flip_events(r)
    assert np.array_equal(fe["bar"], np.flatnonzero(r["change"])) and fe["side"].dtype == np.int8
    assert np.array_equal(fe["side"], r["trend"][fe["bar"]]) and same(fe["tsl"], r["tsl"][fe["bar"]])
    pe = PP.pivot_events(r, 2)
    assert len(pe["side"]) == int((~np.isnan(r["ph"])).sum() + (~np.isnan(r["pl"])).sum())
    assert np.all(np.diff(pe["confirm_bar"]) >= 0) and np.all(pe["confirm_bar"] - pe["bar"] == 2)
    assert same(pe["value"][pe["side"] == 1], rb[1][pe["bar"][pe["side"] == 1]])
    assert same(pe["value"][pe["side"] == -1], rb[2][pe["bar"][pe["side"] == -1]])


# ───────────────────────────── 3. the port against the transcription ─────────────────────────────

@pytest.mark.parametrize("seed, grid, flat, outside", [(31, None, 0, 0), (32, 0.01, 4, 4), (33, 0.5, 6, 6),
                                                       (34, 0.5, 0, 0), (35, 0.01, 0, 10), (36, None, 10, 0)])
def test_port_equals_the_transcription_on_random_bars(seed, grid, flat, outside):
    b = random_bars(700, seed, grid=grid, flat=flat, outside=outside)
    port, ref = run_both(b)
    assert not diff_keys(port, ref)
    assert port["change"].sum() > 5 and (~np.isnan(port["ph"])).sum() > 50


@pytest.mark.parametrize("prd", [1, 2, 3, 4, 5])
@pytest.mark.parametrize("factor, pd", [(1, 1), (3, 2), (10, 10), (3, 50), (1.7, 10)])
def test_port_equals_the_transcription_with_other_inputs(prd, factor, pd):
    b = random_bars(500, 40 + prd, grid=0.5 if prd % 2 else None, outside=5)
    port, ref = run_both(b, prd=prd, factor=factor, pd=pd)
    assert not diff_keys(port, ref)


READING_CASES = [{k: v} for k, vals in PP.READINGS.items() for v in vals[1:]] + [
    dict(ties="both", lastpp="both", centre_formula="weights"),
    dict(ties="left", start_window="short", bands_centre="previous", line_bands="previous"),
    dict(trend_bands="current", trend_test="conditioned", ratchet="nz"),
    dict(pivot_bar="candidate", ties="right", lastpp="pl", centre_formula="step"),
]


@pytest.mark.parametrize("kw", READING_CASES, ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_port_equals_the_transcription_under_every_reading(kw):
    for seed, grid in ((50, 0.5), (51, None)):
        b = random_bars(600, seed, grid=grid, flat=3, outside=5)
        port, ref = run_both(b, **kw)
        assert not diff_keys(port, ref), (seed, kw)
        b2 = random_bars(400, seed + 10, start=1.0, vol=0.3)          # prices near 0: Up < 0, nz matters
        port, ref = run_both(b2, prd=1, factor=1, pd=2, **kw)
        assert not diff_keys(port, ref), (seed, kw, "low prices")


def test_each_reading_answers_differently_somewhere():
    """Every alternative reading changes some output on these bars (each named by the trap test that shows it), so
    none of the keywords is inert: a 0.5-grid walk with flat stretches and outside bars (traps 1-3, 5, 6, 8, 10, 16),
    the low prices of trap 7, the crossed bands of trap 8, factor 1 with ATR 1 (trap 8's current bands) and the
    first bars of trap 16."""
    cases = ((random_bars(1500, 60, grid=0.5, flat=5, outside=20), {}), (sine_bars(), {}),
             (spike_bars(), dict(factor=1, pd=50)), (random_bars(1500, 62), dict(factor=1, pd=1)),
             (bars([20, 15, 10, 9, 8], [5, 1, 6, 7, 7.5]), dict(pd=2)))
    for name, vals in PP.READINGS.items():
        for v in vals[1:]:
            moved = [bool(diff_keys(PP.ppst(*b, **kw), PP.ppst(*b, **kw, **{name: v}))) for b, kw in cases]
            assert any(moved), (name, v)
            if name not in ("ratchet", "trend_test", "trend_bands", "start_window"):
                assert moved[0], (name, v)
    assert not diff_keys(PP.ppst(*cases[0][0]), PP.ppst(*cases[0][0], ratchet="nz"))         # positive Up: inert
    assert not diff_keys(PP.ppst(*cases[0][0]), PP.ppst(*cases[0][0], trend_test="conditioned"))  # no crossing


# ───────────────────────────── 4. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("kw", [{}] + [c for c in READING_CASES if "pivot_bar" not in c],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_outputs_to_t_do_not_change_when_the_bars_after_t_are_removed(kw):
    b = random_bars(1500, 70, grid=0.5, outside=10)
    full = PP.ppst(*b, **kw)
    fl = np.flatnonzero(full["change"])
    cuts = [0, 1, 3, 4, 5, 9, 10, 11, 100, 777, 1499, int(fl[3]), int(fl[3]) + 1, int(fl[-1]) - 1]
    for t in cuts:
        part = PP.ppst(*[x[:t + 1] for x in b], **kw)
        assert not diff_keys(part, full, t + 1), (t, kw)


def test_the_look_ahead_reading_fails_truncation():
    """``pivot_bar="candidate"`` reads p bars past t: cut the series just after a pivot bar and that pivot vanishes."""
    b = random_bars(1500, 70, grid=0.5, outside=10)
    full = PP.ppst(*b, pivot_bar="candidate")
    bar = int(np.flatnonzero(~np.isnan(full["ph"]))[10])
    part = PP.ppst(*[x[:bar + 1] for x in b], pivot_bar="candidate")
    assert np.isnan(part["ph"][bar]) and "ph" in diff_keys(part, full, bar + 1)
    assert PP.LOOKAHEAD_READINGS == {"pivot_bar": "candidate"}
