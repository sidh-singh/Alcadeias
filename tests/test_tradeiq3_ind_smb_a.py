"""
Port A of Smart Money Breakout Signals (``backtesting/research/tradeiq3_ind_smb.py``): its own tests, on synthetic
bars only. Real bars belong to the reconciliation with port B (``tests/test_tradeiq3_ind_smb.py``).

1. The spec's hand cases H1-H6 (``backtest_results/tradeiq_supertrend/survey/spec_smb.md`` section 9) and one
   hand-made test per trap of its section 8, named after it. Values are worked out by hand in each docstring. Where
   the trap names another reading, the test also runs it (the port's own keyword) on the same bars and checks that it
   gives a different answer. Trap 13 (``alert()`` fires intrabar, live only) has nothing to compute; the truncation
   tests of section 4 show that nothing changes at a closed bar.
2. Warm-up and first values (L = 1, 2, 3, 5, 25); series of 0 .. 2L + 3 bars; Pine's na rules (the first swing, the
   ``var`` starts, NaN where Pine has na) and incomplete bars refused; exact ties in the break test, the target test
   and the stop test (a value set to the level bit for bit, then one float beyond); input validation; the contract's
   keys, dtypes and defaults; the pivots against study 2's helper; ``stats``.
3. The port against ``Transcription``, a plain-Python bar-by-bar transcription of the script's computing lines kept
   in this file (na as None, every comparison with na written out), with the module's readings as switches. Bit for
   bit on random walks (0.05 and 0.5 grids, flat stretches, outside bars), with L 1-5 and 25, both confirmation
   types, every reading and some combinations.
4. Truncation invariance under every reading except the look-ahead one, which must fail it; the properties of the
   defaults on valid bars (no bar breaks both sides under 'Candle Close', no two signals of one side on adjacent bars,
   no break on a bar that confirms a swing of its side, each level breaks at most once, spans of at least L + 1).

Line numbers L... are those of the plain-text copy of the owner's script (third-party code: cited, never copied).
Every random number comes from a numpy generator with a literal seed.
"""

from __future__ import annotations

import inspect
import math
import types

import numpy as np
import pytest

from backtesting.research import tradeiq2_ind_wyckoff as W
from backtesting.research import tradeiq3_ind_smb as SMB

NAN = math.nan
DEFAULT_READINGS = {"ties": "strict", "pivot_bar": "confirmation", "order": "update_first", "replace": "always",
                    "rearm": "next_swing", "break_cmp": "strict", "range_window": "after_swing",
                    "range_src": "high_low", "level_arith": "script", "position_end": "script", "swing_eq": "higher"}
EXPECTED_DTYPES = {
    "piv_hi": np.float64, "piv_lo": np.float64, "hh": np.bool_, "lh": np.bool_, "hl": np.bool_, "ll": np.bool_,
    "prev_swing": np.int8, "prev_high": np.float64, "prev_low": np.float64, "prev_high_index": np.float64,
    "prev_low_index": np.float64, "high_active": np.bool_, "low_active": np.bool_, "high_broken": np.bool_,
    "low_broken": np.bool_, "high_choch": np.bool_, "low_choch": np.bool_, "prev_breakout_dir": np.int8,
    "length": np.int64, "range": np.float64, "dist": np.float64, "tp": np.float64, "tp1": np.float64,
    "tp2": np.float64, "sl": np.float64, "active": np.int8, "active1": np.int8, "active2": np.int8,
    "total": np.int64, "tp1s": np.int64, "tp2s": np.int64, "tp3s": np.int64,
}


# ───────────────────────────── helpers ─────────────────────────────

def same(a, b) -> bool:
    """Equal values (bit for bit up to the sign of zero), NaN where the other is NaN, same shape."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def diff_keys(x, y, upto=None, start=0) -> list:
    """The keys of the contract on which two outputs differ on bars [start, upto) (floats bit for bit, NaN to NaN;
    int and bool exactly; the dtypes must match). A missing or extra key counts as a difference."""
    if tuple(x) != SMB.KEYS or tuple(y) != SMB.KEYS:
        return ["<keys>"]
    bad = []
    for k in SMB.KEYS:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if a.dtype != b.dtype:
            bad.append(k)
            continue
        a, b = a[start:upto], b[start:upto]
        if not (same(a, b) if a.dtype == np.float64 else np.array_equal(a, b)):
            bad.append(k)
    return bad


def bars(rows):
    """[o, h, l, c] from (high, low, close) rows; the open is the previous close (the first bar: its own)."""
    h, l, c = (np.array(col, np.float64) for col in zip(*rows))
    return [np.concatenate((c[:1], c[:-1])), h, l, c]


def mirror(b):
    """The bars upside down: high -> -low, low -> -high, open / close -> -open / -close (bullish <-> bearish)."""
    o, h, l, c = b
    return [-o, -l, -h, -c]


def run(rows_or_bars, **kw):
    b = bars(rows_or_bars) if isinstance(rows_or_bars, list) and isinstance(rows_or_bars[0], tuple) else rows_or_bars
    kw.setdefault("swing_size", 2)
    return SMB.smb(*b, **kw)


def bulls(out):
    return np.flatnonzero(out["high_broken"]).tolist()


def bears(out):
    return np.flatnonzero(out["low_broken"]).tolist()


def random_bars(n, seed, grid=None, start=1000.0, vol=1.0, flat=0, outside=0):
    """A random walk with valid bars (low <= open, close <= high). ``flat`` stretches copy one bar over 3-8 bars
    (equal highs, lows and closes), ``outside`` bars take the extremes of their 7-bar neighbourhood and more. ``grid``
    rounds every price to that step (ties), keeping the bars valid."""
    rng = np.random.default_rng(seed)
    c = start + np.cumsum(vol * rng.standard_normal(n))
    o = np.concatenate(([c[0]], c[:-1])) + 0.2 * vol * rng.standard_normal(n)
    h = np.maximum(o, c) + 0.6 * np.abs(vol * rng.standard_normal(n))
    lo = np.minimum(o, c) - 0.6 * np.abs(vol * rng.standard_normal(n))
    for _ in range(flat):
        i, k = int(rng.integers(0, max(1, n - 10))), int(rng.integers(3, 9))
        o[i:i + k], h[i:i + k], lo[i:i + k], c[i:i + k] = o[i], h[i], lo[i], c[i]
    for _ in range(outside):
        i = int(rng.integers(4, max(5, n - 4)))
        h[i] = h[i - 3:i + 4].max() + abs(vol * rng.standard_normal())
        lo[i] = lo[i - 3:i + 4].min() - abs(vol * rng.standard_normal())
    if grid is not None:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
        h = np.maximum(h, np.maximum(o, c))
        lo = np.minimum(lo, np.minimum(o, c))
    return [o, h, lo, c]


# ───────────────────────────── the transcription (the script, bar by bar) ─────────────────────────────

class Transcription:
    """
    The script's computing lines (L13-55 of ``MS``, L58, L60-61, L67-68, L73-78, L92-106, L112-121, L127-148),
    transcribed bar by bar in plain Python floats with None for na, so that every comparison with na is written out
    as false. ``run(o, h, l, c)`` returns the contract's dict. The readings are the module's keywords with the same
    values, each implemented here directly in the bar loop; the defaults are the script.
    """

    def __init__(self, swing_size=25, bos_conf_type="Candle Close", choch=True, **readings):
        unknown = set(readings) - set(DEFAULT_READINGS)
        if unknown:
            raise TypeError(f"unknown readings {sorted(unknown)}")
        self.L = int(swing_size)
        self.wicks = bos_conf_type == "Wicks"
        self.choch = bool(choch)
        self.r = dict(DEFAULT_READINGS, **readings)

    def _pivot(self, x, t, high):
        """``ta.pivothigh`` / ``ta.pivotlow`` (L13-14) of bar t: the candidate t - L against every other bar of
        t - 2L .. t, by a scan; None (na) before bar 2L or when it does not beat a neighbour."""
        L = self.L
        if t < 2 * L:
            return None
        c = t - L
        v = x[c]
        for j in range(c - L, c + L + 1):
            if j == c:
                continue
            eq = self.r["ties"] in (("left", "both") if j < c else ("right", "both"))
            if high:
                ok = v >= x[j] if eq else v > x[j]
            else:
                ok = v <= x[j] if eq else v < x[j]
            if not ok:
                return None
        return v

    def _beyond(self, x, level, high):
        """The break comparison of L50 / L53 (strict, or >= / <= under break_cmp='inclusive'); false with na."""
        if level is None:
            return False
        if self.r["break_cmp"] == "inclusive":
            return x >= level if high else x <= level
        return x > level if high else x < level

    def _swings(self, S, t, piv_hi, piv_lo, off):
        """L26-45: the labels against the level, then the update (under the replace reading)."""
        lower = self.r["swing_eq"] == "lower"
        rep = self.r["replace"]
        hh = lh = hl = ll = False
        if piv_hi is not None:
            if S.prevHigh is not None and (piv_hi > S.prevHigh if lower else piv_hi >= S.prevHigh):
                hh = True
                S.prevSwing = 2
            else:
                lh = True
                S.prevSwing = 1
            if rep == "always" or not S.highActive or (rep == "extreme" and piv_hi >= S.prevHigh):
                S.prevHigh = piv_hi
                S.highActive = True
                S.prevHighIndex = t - off
        if piv_lo is not None:
            if S.prevLow is not None and (piv_lo > S.prevLow if lower else piv_lo >= S.prevLow):
                hl = True
                S.prevSwing = -1
            else:
                ll = True
                S.prevSwing = -2
            if rep == "always" or not S.lowActive or (rep == "extreme" and piv_lo <= S.prevLow):
                S.prevLow = piv_lo
                S.lowActive = True
                S.prevLowIndex = t - off
        return hh, lh, hl, ll

    def _tests(self, S, hsrc, lsrc):
        """L46-55: the break tests; also returns the (level, index) each break broke."""
        hb = lb = False
        bh = bl = (None, None)
        if self._beyond(hsrc, S.prevHigh, True) and S.highActive:
            hb = True
            S.highActive = False
            bh = (S.prevHigh, S.prevHighIndex)
        if self._beyond(lsrc, S.prevLow, False) and S.lowActive:
            lb = True
            S.lowActive = False
            bl = (S.prevLow, S.prevLowIndex)
        return hb, lb, bh, bl

    def run(self, o, h, l, c):
        h, l, c = ([float(v) for v in np.asarray(x, np.float64)] for x in (h, l, c))
        n, L, r = len(c), self.L, self.r
        ph = [self._pivot(h, t, True) for t in range(n)]
        pl = [self._pivot(l, t, False) for t in range(n)]
        off = L                                            # prevHighIndex: bar index minus swingSize (L35, L45)
        if r["pivot_bar"] == "candidate":
            ph = [ph[t + L] if t + L < n else None for t in range(n)]
            pl = [pl[t + L] if t + L < n else None for t in range(n)]
            off = 0
        hsrc = h if self.wicks else c                      # L48-49
        lsrc = l if self.wicks else c
        rh, rl = (h, l) if r["range_src"] == "high_low" else (c, c)
        S = types.SimpleNamespace(prevHigh=None, prevLow=None, prevHighIndex=None, prevLowIndex=None,
                                  highActive=False, lowActive=False, prevSwing=0)
        prevBreakoutDir = 0
        active = active1 = active2 = 0
        TP = TP1 = TP2 = SL = 0.0
        total = tp1s = tp2s = tp3s = 0
        trigger_prev = None                                # the previous bar's trigger: na on bar 0
        rec = {k: [] for k in SMB.KEYS}
        for t in range(n):
            if r["order"] == "update_first":
                hh, lh, hl, ll = self._swings(S, t, ph[t], pl[t], off)
                hb, lb, bh, bl = self._tests(S, hsrc[t], lsrc[t])
            else:
                hb, lb, bh, bl = self._tests(S, hsrc[t], lsrc[t])
                hh, lh, hl, ll = self._swings(S, t, ph[t], pl[t], off)
            if r["rearm"] == "pullback":
                if not S.highActive and S.prevHigh is not None and not self._beyond(hsrc[t], S.prevHigh, True):
                    S.highActive = True
                if not S.lowActive and S.prevLow is not None and not self._beyond(lsrc[t], S.prevLow, False):
                    S.lowActive = True
            # what the main body reads from MS's tuple (L56, L58): the state at the end of MS, under either order
            # (under test_first a swing confirmed on the break bar has replaced the level it broke, ``bh`` / ``bl``)
            hi_lvl, hi_idx, lo_lvl, lo_idx = S.prevHigh, S.prevHighIndex, S.prevLow, S.prevLowIndex
            # L60-74
            length = 0
            hch = lch = False
            if hb:
                hch = prevBreakoutDir == -1 and self.choch
                prevBreakoutDir = 1
                length = t - hi_idx
            if lb:
                lch = prevBreakoutDir == 1 and self.choch
                prevBreakoutDir = -1
                length = t - lo_idx
            # L76-78
            x = max(1, length)
            if r["range_window"] == "with_swing" and length > 0:
                x = length + 1
            win = range(t - x + 1, t + 1)
            v = max(rh[j] for j in win) - min(rl[j] for j in win)
            dist = v / 3
            # L79-125
            trigger = 0
            if hb:
                active = active1 = active2 = 1
                trigger = 1
                total += 1
                TP = hi_lvl + dist
                if r["level_arith"] == "script":
                    TP1 = hi_lvl + dist * 2 / 3
                    TP2 = hi_lvl + dist * 1 / 3
                else:
                    TP1 = hi_lvl + dist * (2 / 3)
                    TP2 = hi_lvl + dist * (1 / 3)
                SL = hi_lvl - dist / 1
            if lb:
                active = active1 = active2 = -1
                trigger = 1
                total += 1
                TP = lo_lvl - dist
                if r["level_arith"] == "script":
                    TP1 = lo_lvl - dist * 2 / 3
                    TP2 = lo_lvl - dist * 1 / 3
                else:
                    TP1 = lo_lvl - dist * (2 / 3)
                    TP2 = lo_lvl - dist * (1 / 3)
                SL = lo_lvl + dist / 1
            # L127-143
            hi, lo = h[t], l[t]
            if active == 1 and hi > TP:
                tp1s += 1
            if active1 == 1 and hi > TP1:
                tp2s += 1
                active1 = 0
            if active2 == 1 and hi > TP2:
                tp3s += 1
                active2 = 0
            if active == -1 and lo < TP:
                tp1s += 1
            if active1 == -1 and lo < TP1:
                tp2s += 1
                active1 = 0
            if active2 == -1 and lo < TP2:
                tp3s += 1
                active2 = 0
            # L147-148
            if r["position_end"] == "skip_signal_bar":
                spare = trigger != 0
            else:
                spare = trigger != 0 and (trigger_prev is not None and trigger_prev == 0)
            if ((active == 1 and hi > TP) or (active == 1 and lo < SL) or (active == -1 and lo < TP)
                    or (active == -1 and hi > SL)) and not spare:
                active = 0
            trigger_prev = trigger
            for k, val in (("piv_hi", NAN if ph[t] is None else ph[t]), ("piv_lo", NAN if pl[t] is None else pl[t]),
                           ("hh", hh), ("lh", lh), ("hl", hl), ("ll", ll), ("prev_swing", S.prevSwing),
                           ("prev_high", NAN if S.prevHigh is None else S.prevHigh),
                           ("prev_low", NAN if S.prevLow is None else S.prevLow),
                           ("prev_high_index", NAN if S.prevHighIndex is None else float(S.prevHighIndex)),
                           ("prev_low_index", NAN if S.prevLowIndex is None else float(S.prevLowIndex)),
                           ("high_active", S.highActive), ("low_active", S.lowActive), ("high_broken", hb),
                           ("low_broken", lb), ("high_choch", hch), ("low_choch", lch),
                           ("prev_breakout_dir", prevBreakoutDir), ("length", length), ("range", v),
                           ("dist", dist), ("tp", TP), ("tp1", TP1), ("tp2", TP2), ("sl", SL), ("active", active),
                           ("active1", active1), ("active2", active2), ("total", total), ("tp1s", tp1s),
                           ("tp2s", tp2s), ("tp3s", tp3s)):
                rec[k].append(val)
        return {k: np.array(rec[k], dtype=EXPECTED_DTYPES[k]) for k in SMB.KEYS}


# ───────────────────────────── the hand cases (L = 2; rows of high, low, close) ─────────────────────────────

H1 = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.2), (12.5, 10.1, 12.4),
      (13.5, 12, 13.2)]
H2 = [(8, 7, 7.5), (9, 8, 8.5), (10, 8.5, 9), (9.5, 8, 8.2), (9.2, 7.8, 8.0), (9.8, 8.1, 9.5), (12, 9, 9.9),
      (11.5, 9.5, 10.0), (11.8, 10.2, 11.0)]
# H4: a lower swing high (13, bar 6) replaces the armed 15 (bar 2) / a higher one (15, bar 6) replaces the armed 13
H4A = [(10, 9, 9.5), (11, 10, 10.5), (15, 11, 12), (12, 10.5, 11), (11.5, 10, 10.5), (12, 10.2, 11.5), (13, 11, 12.5),
       (12.5, 11.2, 12), (12.2, 11.1, 11.8), (14.2, 12, 14)]
H4B = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.5), (12.5, 10.6, 12), (15, 11, 12.8),
       (14, 11.5, 12.5), (13.8, 11.6, 12.9), (14.5, 12, 14)]
# H5: swing high 15 (bar 2) and swing low 9 (bar 4) armed; a bullish break at 7, a bearish one at 8
H5 = [(12, 11, 11.5), (13, 11.5, 12.5), (15, 12, 13), (14, 11, 12), (13, 9, 10), (13.5, 10, 13), (14.5, 11, 14),
      (16, 13.5, 15.5), (16.5, 8, 8.5)]
# H6: the same two levels, then an outside bar through both
H6 = H5[:7] + [(16, 8, 12)]


def test_h1_a_break_and_its_levels():
    """Spec H1. Swing high 13 (bar 2) confirmed on bar 4: level 13, armed, index 2, labelled LH (no level before:
    na >= is false). Bar 5 closes 12.4 (no break). Bar 6 first confirms the swing low 10 (bar 4), labelled LL, then
    closes 13.2 > 13: the bullish signal. length = 6 - 2 = 4, the window is bars 3-6: highest 13.5, lowest 10, range
    3.5, dist 3.5 / 3. The levels are the spec's digits. Bar 6's own high 13.5 passes tp2 (13.389): tp3s = 1 on the
    signal bar (trap 9); the position stays (trap 10)."""
    out = run(H1)
    nan4 = [NAN] * 4
    assert same(out["piv_hi"], nan4 + [13.0, NAN, NAN]) and same(out["piv_lo"], [NAN] * 6 + [10.0])
    assert same(out["prev_high"], nan4 + [13.0] * 3) and same(out["prev_high_index"], nan4 + [2.0] * 3)
    assert same(out["prev_low"], [NAN] * 6 + [10.0]) and same(out["prev_low_index"], [NAN] * 6 + [4.0])
    assert out["high_active"].tolist() == [False] * 4 + [True, True, False]
    assert out["low_active"].tolist() == [False] * 6 + [True]
    assert bulls(out) == [6] and bears(out) == []
    assert out["lh"].tolist() == [False] * 4 + [True, False, False] and not out["hh"].any()
    assert out["ll"].tolist() == [False] * 6 + [True] and not out["hl"].any()
    assert out["prev_swing"].tolist() == [0, 0, 0, 0, 1, 1, -2]
    assert out["length"].tolist() == [0] * 6 + [4]
    h, l = bars(H1)[1:3]
    assert same(out["range"][:6], h[:6] - l[:6]) and out["range"][6] == 3.5
    assert same(out["dist"], out["range"] / 3) and out["dist"][6] == 3.5 / 3
    assert out["tp"][6] == 14.166666666666666 and out["tp1"][6] == 13.777777777777779
    assert out["tp2"][6] == 13.38888888888889 and out["sl"][6] == 11.833333333333334
    assert np.all(out["tp"][:6] == 0.0) and np.all(out["sl"][:6] == 0.0)
    assert out["active"].tolist() == [0] * 6 + [1] and out["active1"][6] == 1 and out["active2"][6] == 0
    assert out["total"][6] == 1 and out["tp1s"][6] == 0 and out["tp2s"][6] == 0 and out["tp3s"][6] == 1
    assert out["prev_breakout_dir"].tolist() == [0] * 6 + [1] and not out["high_choch"].any()
    assert SMB.stats(out) == {"Total Signals": 1, "TP1 Win Rate": 100.0, "TP2 Win Rate": 0.0, "TP3 Win Rate": 0.0}


def test_h2_trap03_trap06_a_swallowed_break_and_a_strict_tie():
    """Spec H2 (traps 3 and 6). Level 10 (bar 2) from bar 4. Bar 6 wicks to 12 but closes 9.9 (no break under
    'Candle Close'); it confirms the swing low 7.8 (bar 4). Bar 7 closes exactly 10.0: no break (strict). Bar 8 first
    confirms the swing high 12 (bar 6), so 11.0 is tested against 12: no signal at all. Testing first (L46-55 moved
    above L26, nothing else changed) signals on bar 8, since 11.0 > 10; then the new swing 12 replaces the level and
    re-arms it, and the main body reads what MS returns (L56, L58): length 8 - 6 = 2 (L68), window bars 7-8 (11.8 -
    9.5), levels from 12 (L103-106). The reconciled reading (``porting/smb.md``; this port's draft took the span and
    levels from the broken level 10). The inclusive break signals on bar 7, 'Wicks' on bar 6."""
    b = bars(H2)
    out = run(b)
    assert bulls(out) == [] and bears(out) == []
    assert same(out["prev_high"], [NAN] * 4 + [10.0] * 4 + [12.0])
    assert same(out["prev_high_index"], [NAN] * 4 + [2.0] * 4 + [6.0])
    assert out["high_active"][4:].all() and same(out["piv_lo"], [NAN] * 6 + [7.8, NAN, NAN])
    assert b[3][7] == out["prev_high"][7] == 10.0
    tf = run(b, order="test_first")
    assert bulls(tf) == [8] and tf["length"][8] == 2
    v = 11.8 - 9.5
    assert tf["range"][8] == v and tf["dist"][8] == v / 3
    d = v / 3
    assert (tf["tp"][8], tf["tp1"][8], tf["tp2"][8], tf["sl"][8]) == (12 + d, 12 + d * 2 / 3, 12 + d * 1 / 3,
                                                                      12 - d / 1)
    assert tf["prev_high"][8] == 12.0 and tf["prev_high_index"][8] == 6.0 and tf["high_active"][8]
    assert diff_keys(tf, out, upto=8) == []                           # the readings differ from bar 8 only
    inc = run(b, break_cmp="inclusive")
    assert bulls(inc) == [7] and inc["length"][7] == 5
    wk = run(b, bos_conf_type="Wicks")
    assert bulls(wk) == [6] and wk["length"][6] == 4


def test_h3_trap01_pivot_ties_by_hand():
    """Spec H3 (trap 1). Highs 1, 2, 5, 5, 2, 1, ...: bars 2 and 3 tie. Strict: neither is a swing. 'right' (an equal
    newer value allowed): bar 2, confirmed on bar 4. 'left': bar 3, confirmed on bar 5. 'both': both; the second
    equals the level, so it is HH, and the level's index moves from 2 to 3. The mirror holds for lows."""
    rows = [(x, x - 0.5, x - 0.25) for x in (1, 2, 5, 5, 2, 1, 0.5, 0.4, 0.3)]
    want = {"strict": [], "right": [4], "left": [5], "both": [4, 5]}
    for ties, conf in want.items():
        out = run(rows, ties=ties)
        assert np.flatnonzero(~np.isnan(out["piv_hi"])).tolist() == conf, ties
        assert np.all(out["piv_hi"][conf] == 5.0)
        mo = run(mirror(bars(rows)), ties=ties)
        assert np.flatnonzero(~np.isnan(mo["piv_lo"])).tolist() == conf and np.all(mo["piv_lo"][conf] == -5.0)
        assert np.isnan(out["piv_lo"]).all() and np.isnan(mo["piv_hi"]).all()
    both = run(rows, ties="both")
    assert both["lh"][4] and both["hh"][5] and same(both["prev_high_index"][3:], [NAN, 2.0] + [3.0] * 4)
    assert same(run(rows, ties="right")["prev_high_index"][4:], [2.0] * 5)
    assert same(run(rows, ties="left")["prev_high_index"][5:], [3.0] * 4)


def test_trap01_pivot_ties_on_grids_and_the_alternatives_move_signals():
    """On a coarse grid equal highs and lows inside a 2L + 1 window are common. Each tie reading adds pivots to the
    strict set (strict is a subset of every other), and on these bars each of them also moves some signal."""
    b = random_bars(6000, 11, grid=0.5, vol=0.6, flat=40)
    strict = run(b, swing_size=3)
    for ties in ("left", "right", "both"):
        alt = run(b, swing_size=3, ties=ties)
        for k in ("piv_hi", "piv_lo"):
            s, a = ~np.isnan(strict[k]), ~np.isnan(alt[k])
            assert np.all(a[s]) and a.sum() > s.sum(), (ties, k)
        moved = (strict["high_broken"] != alt["high_broken"]) | (strict["low_broken"] != alt["low_broken"])
        assert moved.any(), ties
    l_, r_, b_ = (run(b, swing_size=3, ties=t) for t in ("left", "right", "both"))
    for k in ("piv_hi", "piv_lo"):
        assert np.all(~np.isnan(b_[k])[~np.isnan(l_[k]) | ~np.isnan(r_[k])])     # both = at least left or right


def test_h4_trap04_a_newer_swing_replaces_the_armed_level():
    """Spec H4 (trap 4). (a) Level 15 (bar 2) armed; a LOWER swing high 13 (bar 6) is confirmed on bar 8 and replaces
    it (labelled LH). Bar 9 closes 14, between the two: it breaks 13 (length 9 - 6 = 3). Keeping the highest
    ("extreme") or the unbroken one ("when_broken") keeps 15 and nothing breaks. (b) Level 13 (bar 2) armed; a HIGHER
    swing 15 (bar 6) replaces it (HH). Bar 9 closes 14: no break; "extreme" also takes 15, "when_broken" keeps 13 and
    breaks it (length 9 - 2 = 7)."""
    a = run(H4A)
    assert bulls(a) == [9] and a["prev_high"][8] == 13.0 and a["prev_high_index"][9] == 6.0 and a["length"][9] == 3
    assert a["lh"][8] and a["lh"][4] and not a["hh"].any()
    h, l = bars(H4A)[1:3]
    assert a["range"][9] == h[7:10].max() - l[7:10].min() and a["tp"][9] == 13 + a["dist"][9]
    for rep in ("extreme", "when_broken"):
        alt = run(H4A, replace=rep)
        assert bulls(alt) == [] and np.all(alt["prev_high"][4:] == 15.0) and np.all(alt["prev_high_index"][4:] == 2)
        assert alt["lh"][8]                                       # the label is computed against the kept level
    b = run(H4B)
    assert bulls(b) == [] and b["prev_high"][9] == 15.0 and b["hh"][8]
    assert bulls(run(H4B, replace="extreme")) == [] and run(H4B, replace="extreme")["prev_high"][9] == 15.0
    wb = run(H4B, replace="when_broken")
    assert bulls(wb) == [9] and wb["prev_high"][9] == 13.0 and wb["length"][9] == 7 and wb["hh"][8]


def test_trap04_extreme_takes_an_equal_swing():
    """Trap 4, a tie (the reconciled rule, ``porting/smb.md``). Level 13 (bar 2) armed; an EQUAL swing 13 (bar 6) is
    confirmed on bar 8 and labelled HH (L27: >=); bar 9 closes 14. "extreme" refuses only a swing that would lower the
    armed level, so the equal one replaces it as in the script (L33-35): index 6, length 9 - 6 = 3, window bars 7-9.
    Keeping the unbroken level ("when_broken", and port B's draft of "extreme") keeps index 2: length 7, window 3-9.
    The mirror holds for lows (an equal swing low, labelled HL by L37, replaces the armed low)."""
    rows = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.5), (12, 10.2, 11.5),
            (13, 11, 12.5), (12.5, 11.2, 12), (12.2, 11.1, 11.8), (14.2, 12, 14)]
    script = run(rows)
    ext = run(rows, replace="extreme")
    assert diff_keys(ext, script) == []
    assert ext["piv_hi"][8] == ext["prev_high"][7] == 13.0 and ext["hh"][8] and ext["high_active"][7]
    assert ext["prev_high_index"][8] == 6.0 and bulls(ext) == [9] and ext["length"][9] == 3
    assert ext["range"][9] == 14.2 - 11.1
    keep = run(rows, replace="when_broken")
    assert keep["prev_high_index"][9] == 2.0 and bulls(keep) == [9] and keep["length"][9] == 7
    assert keep["range"][9] == 14.2 - 10.0
    m = mirror(bars(rows))
    mext, mkeep = run(m, replace="extreme"), run(m, replace="when_broken")
    assert diff_keys(mext, run(m)) == [] and mext["hl"][8] and mext["prev_low_index"][8] == 6.0
    assert bears(mext) == [9] and mext["length"][9] == 3 and mkeep["length"][9] == 7


def test_h5_trap10_adjacent_signal_bars():
    """Spec H5 (trap 10). With valid bars two BULLISH breaks cannot sit on adjacent bars under the defaults (the
    second would need a level confirmed on its own bar, test_defaults_on_valid_bars); adjacent signals are of
    opposite sides. Bull at 7 (level 15, length 5, window 3-7: 16 - 9 = 7) and bear at 8 (level 9, length 4, window
    5-8: 16.5 - 8 = 8.5). Bar 8's high 16.5 is above the bear stop 9 + 8.5 / 3 = 11.833, and bar 7 was a signal bar,
    so the end test applies: active = 0 on bar 8. Skipping every signal bar keeps -1. Bar 7 kept its long (16 < tp
    17.333, 13.5 > sl 12.667)."""
    out = run(H5)
    assert bulls(out) == [7] and bears(out) == [8]
    assert out["length"][7:].tolist() == [5, 4] and out["range"][7:].tolist() == [7.0, 8.5]
    d = 8.5 / 3
    assert (out["tp"][8], out["tp1"][8], out["tp2"][8], out["sl"][8]) == (9 - d, 9 - d * 2 / 3, 9 - d * 1 / 3, 9 + d)
    assert out["active"].tolist()[6:] == [0, 1, 0] and out["active1"][8] == -1 and out["active2"][8] == 0
    assert out["total"][8] == 2 and out["tp3s"].tolist()[6:] == [0, 1, 2] and out["tp1s"][8] == 0
    skip = run(H5, position_end="skip_signal_bar")
    assert skip["active"].tolist()[6:] == [0, 1, -1]
    assert diff_keys(skip, out) == ["active"]
    # adjacent bullish signals exist under test_first. Level 12 (bar 2); bar 8 closes 12.5 above it while confirming
    # the swing 13 (bar 6), which bar 9 (close 13.3) breaks. The script swallows bar 8's break (update first). Under
    # test_first bar 8's span and levels are those of the swing MS returns, 13 (bar 6): length 8 - 6 = 2. Bar 9
    # passes its own far target (16 > 13 + 4.6 / 3) and follows a signal bar, so the end test applies there.
    rows = [(10, 9, 9.5), (11, 10, 10.5), (12, 11, 11.5), (11.5, 10.5, 11), (11.2, 10.4, 10.8), (11.8, 10.6, 11.6),
            (13, 11, 11.8), (12.6, 11.4, 11.9), (12.8, 11.9, 12.5), (16, 12.6, 13.3)]
    tf = run(rows, order="test_first")
    assert bulls(tf) == [8, 9] and bulls(run(rows)) == [9] and bears(tf) == []
    assert tf["prev_high"][7] == 12.0 and tf["prev_high"][8] == 13.0 and tf["length"][8:].tolist() == [2, 3]
    assert tf["tp"][8] == 13.0 + tf["dist"][8] and tf["range"][8] == 12.8 - 11.4        # window bars 7-8
    assert tf["tp"][9] < 16 and tf["active"].tolist()[8:] == [1, 0] and run(rows)["active"][9] == 1
    assert run(rows, order="test_first", position_end="skip_signal_bar")["active"][9] == 1


def test_h6_trap11_wicks_outside_bar_breaks_both_sides():
    """Spec H6 (trap 11). Levels 15 (bar 2) and 9 (bar 4) armed; bar 7 (16, 8, 12) is an outside bar. Under 'Wicks'
    both sides break; the bearish block runs second, so length = 7 - 4 = 3, prev_breakout_dir = -1, its label reads
    CHoCH (the bullish block just set +1; the bullish label reads BOS), total = 2, active = -1 and the levels are the
    bearish ones from the bar's single dist: window 5-7, 16 - 8 = 8. Bar 7's low 8 passes tp2 = 9 - 8/9: tp3s = 1.
    Under 'Candle Close' the close 12 breaks nothing."""
    out = run(H6, bos_conf_type="Wicks")
    assert bulls(out) == [7] and bears(out) == [7]
    assert out["length"][7] == 3 and out["range"][7] == 8.0 and out["prev_breakout_dir"][7] == -1
    assert not out["high_choch"][7] and out["low_choch"][7]
    d = 8.0 / 3
    assert (out["tp"][7], out["tp1"][7], out["tp2"][7], out["sl"][7]) == (9 - d, 9 - d * 2 / 3, 9 - d * 1 / 3, 9 + d)
    assert out["total"][7] == 2 and out["active"][7] == -1 and out["active1"][7] == -1 and out["active2"][7] == 0
    assert out["tp3s"][7] == 1 and out["tp1s"][7] == 0 and out["tp2s"][7] == 0
    assert not out["high_active"][7] and not out["low_active"][7]
    off = run(H6, bos_conf_type="Wicks", choch=False)
    assert not off["low_choch"].any() and diff_keys(off, out) == ["low_choch"]
    cc = run(H6)
    assert bulls(cc) == [] and bears(cc) == [] and cc["total"][7] == 0


def test_trap02_the_confirmation_delay():
    """Trap 2. H1's swing of bar 2 is stored on bar 4 (piv_hi NaN on bar 2), prev_high is NaN before bar 4 and its
    index is 4 - 2 = 2. The look-ahead reading stores it on bar 2. On H2 with bar 7 closing 10.5, the script breaks
    the level 10 on bar 7 (the swing 12 of bar 6 is not yet known); "candidate" already has 12 from bar 6 and signals
    nothing. Removing the bars after bar 6 changes the look-ahead reading's bar 6, never the script's."""
    out = run(H1)
    assert np.isnan(out["piv_hi"][:4]).all() and out["piv_hi"][4] == 13.0 and np.isnan(out["prev_high"][:4]).all()
    cand = run(H1, pivot_bar="candidate")
    assert same(cand["piv_hi"], [NAN, NAN, 13.0] + [NAN] * 4) and cand["prev_high_index"][2] == 2.0
    assert np.isnan(cand["piv_hi"][-2:]).all() and np.isnan(cand["piv_lo"][-2:]).all()
    rows = H2[:7] + [(11.5, 9.5, 10.5)] + H2[8:]
    assert bulls(run(rows)) == [7] and run(rows)["length"][7] == 5
    c2 = run(rows, pivot_bar="candidate")
    assert bulls(c2) == [] and c2["prev_high"][6] == 12.0 and c2["prev_high_index"][6] == 6.0
    b = bars(rows)
    cut = [x[:7] for x in b]
    assert diff_keys(run(cut), run(b), upto=7) == []
    assert "piv_hi" in diff_keys(run(cut, pivot_bar="candidate"), c2, upto=7)


def test_trap05_one_break_per_level_and_the_pullback_reading():
    """Trap 5. H1 then bar 7 (13.2, 12.5, 12.8) closes back below 13 and bar 8 (13.6, 12.6, 13.4) above it again; no
    new swing high in between. The script signals once (the level is disarmed until the next swing); re-arming on a
    pull-back re-arms at bar 7's close and breaks again on bar 8 (same level, length 8 - 2 = 6)."""
    rows = H1 + [(13.2, 12.5, 12.8), (13.6, 12.6, 13.4)]
    out = run(rows)
    assert bulls(out) == [6] and not out["high_active"][6:].any() and np.isnan(out["piv_hi"][5:]).all()
    pb = run(rows, rearm="pullback")
    assert bulls(pb) == [6, 8] and pb["high_active"].tolist()[6:] == [False, True, False]
    assert pb["length"][8] == 6 and pb["prev_high"][8] == 13.0 and pb["total"][8] == 2


def test_trap06_the_break_is_strict_bit_for_bit():
    """Trap 6. H1 with bar 6 closing exactly at the level 13.0: no break; one float above: the break. 'inclusive'
    breaks at the level. The mirror (a bearish break) behaves the same; under 'Wicks' the source is the high / low."""
    for close, want in ((13.0, []), (math.nextafter(13.0, math.inf), [6])):
        rows = H1[:6] + [(13.5, 12, close)]
        assert bulls(run(rows)) == want and bears(run(mirror(bars(rows)))) == want
        assert bulls(run(rows, break_cmp="inclusive")) == [6]
        assert bears(run(mirror(bars(rows)), break_cmp="inclusive")) == [6]
    for high, want in ((13.0, []), (math.nextafter(13.0, math.inf), [6])):
        rows = H1[:6] + [(high, 12, 12.9)]
        assert bulls(run(rows, bos_conf_type="Wicks")) == want and bulls(run(rows)) == []
        assert bulls(run(rows, bos_conf_type="Wicks", break_cmp="inclusive")) == [6]


def test_trap07_the_range_window_leaves_out_the_swing_bar():
    """Trap 7. H1 with the swing bar 2 reaching down to 8 (it is then also the swing low, confirmed on bar 4, and bar
    4's low 10 no longer is one). The break on bar 6 has length 4: the window is bars 3-6, highest 13.5, lowest 10,
    range 3.5, without the swing bar's 8. With the swing bar: 13.5 - 8 = 5.5. With closes: 13.2 - 10.2. On other bars
    the range is high - low (closes: 0). The bearish mirror leaves out its swing bar's high the same way."""
    rows = H1[:2] + [(13, 8, 12)] + H1[3:]
    b = bars(rows)
    out = run(b)
    assert bulls(out) == [6] and out["length"][6] == 4 and out["piv_lo"][4] == 8.0 and np.isnan(out["piv_lo"][6])
    assert out["range"][6] == 3.5 and same(out["range"][:6], b[1][:6] - b[2][:6])
    ws = run(b, range_window="with_swing")
    assert ws["range"][6] == 5.5 and same(ws["range"][:6], out["range"][:6]) and ws["tp"][6] == 13 + 5.5 / 3
    cl = run(b, range_src="close")
    assert cl["range"][6] == 13.2 - 10.2 and np.all(cl["range"][:6] == 0.0)
    assert run(b, range_window="with_swing", range_src="close")["range"][6] == 13.2 - 10.2
    mo, mws = run(mirror(b)), run(mirror(b), range_window="with_swing")
    assert bears(mo) == [6] and mo["range"][6] == 3.5 and mws["range"][6] == 5.5 and mo["tp"][6] == -13 - 3.5 / 3


def test_trap08_level_arithmetic_in_the_scripts_order():
    """Trap 8. Level 10 (bar 2), bar 5 closes 20 with a high of 27.75: window bars 3-5, range 27.75 - 9 = 18.75,
    dist 6.25. (dist * 2) / 3 and (dist * 1) / 3 give tp1 = 14.166666666666668 and tp2 = 12.083333333333334;
    dist * (2/3) and dist * (1/3) give 14.166666666666666 and 12.083333333333332. tp = 16.25 and sl = 3.75 either
    way. The bearish mirror gives the negatives."""
    rows = [(8, 7, 7.5), (9, 8, 8.5), (10, 9.2, 9.5), (9.8, 9, 9.4), (9.6, 9.1, 9.3), (27.75, 9.3, 20)]
    out, fr = run(rows), run(rows, level_arith="fractions")
    assert bulls(out) == [5] and out["range"][5] == 18.75 and out["dist"][5] == 6.25
    assert (out["tp"][5], out["tp1"][5], out["tp2"][5], out["sl"][5]) == (16.25, 14.166666666666668,
                                                                          12.083333333333334, 3.75)
    assert (fr["tp"][5], fr["tp1"][5], fr["tp2"][5], fr["sl"][5]) == (16.25, 14.166666666666666,
                                                                      12.083333333333332, 3.75)
    assert sorted(diff_keys(fr, out)) == ["tp1", "tp2"]
    mo, mf = run(mirror(bars(rows))), run(mirror(bars(rows)), level_arith="fractions")
    assert (mo["tp1"][5], mo["tp2"][5], mf["tp1"][5], mf["tp2"][5]) == (-14.166666666666668, -12.083333333333334,
                                                                        -14.166666666666666, -12.083333333333332)


def test_trap09_the_stats_count_the_signal_bar_twice_and_survive_the_stop():
    """Trap 9. (a) H1: tp3s = 1 on the signal bar itself (above). (b) H1 with bar 6's high 15: range 15 - 10 = 5, tp =
    13 + 5/3 = 14.667; bar 6 passes all three targets (tp1s = tp2s = tp3s = 1) but the position survives its signal
    bar; bar 7 (15, 13.5, 14.5) passes tp again: tp1s = 2 for one signal and the position ends. The table shows a TP3
    "win rate" of 200 %. (c) H1, then bar 7 (12.5, 11.5, 12) goes below the stop 11.833 (active = 0) and bar 8 (14,
    12.5, 13.5) passes tp1 = 13.778: tp2s still counts, because active1 survives the stop."""
    b2 = run(H1[:6] + [(15, 12, 13.2), (15, 13.5, 14.5)])
    assert bulls(b2) == [6] and b2["range"][6] == 5.0 and b2["tp"][6] == 13 + 5.0 / 3
    assert b2["tp1s"].tolist()[6:] == [1, 2] and b2["tp2s"][7] == 1 and b2["tp3s"][7] == 1
    assert b2["active"].tolist()[6:] == [1, 0] and b2["active1"][6] == 0 and b2["active2"][6] == 0
    assert SMB.stats(b2) == {"Total Signals": 1, "TP1 Win Rate": 100.0, "TP2 Win Rate": 100.0, "TP3 Win Rate": 200.0}
    b3 = run(H1 + [(12.5, 11.5, 12), (14, 12.5, 13.5)])
    assert bulls(b3) == [6] and b3["active"].tolist()[6:] == [1, 0, 0] and b3["active1"].tolist()[6:] == [1, 1, 0]
    assert b3["tp2s"].tolist()[6:] == [0, 0, 1] and b3["tp1s"][8] == 0 and b3["tp3s"][8] == 1
    assert 12.5 < b3["tp1"][8] < 14 and 11.5 < b3["sl"][7] < 12.5


def test_trap10_the_position_survives_its_own_signal_bar():
    """Trap 10. H1 with bar 6's low 11.5 below the stop 11.833 (the window's lowest low is still bar 4's 10): the end
    condition holds on the signal bar, whose previous bar had no signal, so the position is kept under both readings.
    The adjacent case (bar 8 of H5) is in test_h5."""
    rows = H1[:6] + [(13.5, 11.5, 13.2)]
    out = run(rows)
    assert bulls(out) == [6] and out["sl"][6] == 11.833333333333334 and out["active"][6] == 1
    assert run(rows, position_end="skip_signal_bar")["active"][6] == 1


def test_trap12_choch_is_label_text_only():
    """Trap 12. H5: the first break (bar 7) reads BOS (prev_breakout_dir starts at 0), the bearish one after it
    (bar 8) CHoCH. A bullish break after a bullish break reads BOS (trap 5's pull-back case). ``choch=False`` turns
    every label to BOS and changes nothing else. On random walks the flags follow the definition."""
    out = run(H5)
    assert out["high_choch"].tolist() == [False] * 9 and out["low_choch"].tolist() == [False] * 8 + [True]
    assert out["prev_breakout_dir"].tolist()[6:] == [0, 1, -1]
    pb = run(H1 + [(13.2, 12.5, 12.8), (13.6, 12.6, 13.4)], rearm="pullback")
    assert bulls(pb) == [6, 8] and not pb["high_choch"].any()
    assert sorted(diff_keys(run(H5, choch=False), out)) == ["low_choch"]
    for seed in (121, 122):
        for conf in SMB.BOS_CONF_TYPES:
            o = run(random_bars(3000, seed, outside=30), swing_size=3, bos_conf_type=conf)
            d_prev = np.concatenate(([0], o["prev_breakout_dir"][:-1]))
            hb, lb = o["high_broken"], o["low_broken"]
            assert np.array_equal(o["high_choch"], hb & (d_prev == -1))
            assert np.array_equal(o["low_choch"], lb & np.where(hb, True, d_prev == 1))
            assert o["high_choch"].any() and o["low_choch"].any()
            off = run(random_bars(3000, seed, outside=30), swing_size=3, bos_conf_type=conf, choch=False)
            assert not (off["high_choch"].any() or off["low_choch"].any())
            assert sorted(diff_keys(off, o)) == ["high_choch", "low_choch"]


def test_trap14_an_equal_swing_counts_as_higher():
    """Trap 14. Two swing highs of exactly 13 (bars 2 and 6, confirmed on 4 and 8): the second is HH (>=, L27) and
    prev_swing goes 1 (LH), -2 (the first swing low, LL), 2 (HH). Under the dashboard's convention it is LH (1). The
    mirror gives an equal swing LOW: HL (-1) vs LL (-2). The reading moves the labels only."""
    rows = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.5), (12, 10.2, 11.5),
            (13, 11, 12.5), (12.5, 11.2, 12), (12.2, 11.1, 11.8)]
    out, low = run(rows), run(rows, swing_eq="lower")
    assert np.flatnonzero(~np.isnan(out["piv_hi"])).tolist() == [4, 8] and np.all(out["piv_hi"][[4, 8]] == 13.0)
    assert out["lh"][4] and out["hh"][8] and out["ll"][6] and out["prev_swing"].tolist()[3:] == [0, 1, 1, -2, -2, 2]
    assert low["lh"][8] and not low["hh"].any() and low["prev_swing"][8] == 1
    assert sorted(diff_keys(low, out)) == ["hh", "lh", "prev_swing"]
    mo, ml = run(mirror(bars(rows))), run(mirror(bars(rows)), swing_eq="lower")
    assert mo["hl"][8] and mo["prev_swing"][8] == -1 and ml["ll"][8] and ml["prev_swing"][8] == -2
    b = random_bars(5000, 141, grid=0.5, vol=0.6, flat=30)
    x, y = run(b, swing_size=2), run(b, swing_size=2, swing_eq="lower")
    assert sorted(diff_keys(x, y)) == ["hh", "hl", "lh", "ll", "prev_swing"]


@pytest.mark.parametrize("seed, k", [(151, 37), (152, 200), (153, 1)])
def test_trap15_a_later_start_resynchronises(seed, k):
    """Trap 15. The bars given decide the first swings. Starting k bars later: the pivots are the same wherever the
    shorter series holds the whole window (from bar k + 2L); each side's level, index, arming and breaks are the same
    from that side's first swing there on; the direction of the last break from the first break after both sides
    agree; the position and the levels from the next signal on; the counters then differ by a constant."""
    L = 3
    b = random_bars(2500, seed, grid=0.05)
    full = SMB.smb(*b, swing_size=L)
    cut = SMB.smb(*[x[k:] for x in b], swing_size=L)
    t0 = k + 2 * L
    for key in ("piv_hi", "piv_lo"):
        assert same(cut[key][t0 - k:], full[key][t0:]) and np.isnan(cut[key][:2 * L]).all()
    sync = {}
    for side, piv, keys, idx in ((1, "piv_hi", ("prev_high", "high_active", "high_broken"), "prev_high_index"),
                                 (-1, "piv_lo", ("prev_low", "low_active", "low_broken"), "prev_low_index")):
        s = t0 + int(np.flatnonzero(~np.isnan(full[piv][t0:]))[0])
        sync[side] = s
        for key in keys:
            assert same(cut[key][s - k:], full[key][s:]), key
        assert same(cut[idx][s - k:] + k, full[idx][s:])
    s = max(sync.values())
    for key in ("length", "range", "dist"):
        assert same(cut[key][s - k:], full[key][s:]), key
    sig = full["high_broken"] | full["low_broken"]
    b0 = s + int(np.flatnonzero(sig[s:])[0])
    assert np.array_equal(cut["prev_breakout_dir"][b0 - k:], full["prev_breakout_dir"][b0:])
    for key in ("high_choch", "low_choch"):
        assert np.array_equal(cut[key][b0 + 1 - k:], full[key][b0 + 1:]), key
    b1 = s + 1 + int(np.flatnonzero(sig[s + 1:])[0])
    for key in ("tp", "tp1", "tp2", "sl", "active", "active1", "active2"):
        assert same(cut[key][b1 - k:], full[key][b1:]), key
    for key in ("total", "tp1s", "tp2s", "tp3s"):
        d = full[key][b1:] - cut[key][b1 - k:]
        assert np.all(d == d[0]), key


# ───────────────────────────── 2. warm-up, na, ties, validation, contract ─────────────────────────────

@pytest.mark.parametrize("L", [1, 2, 3, 5, 25])
def test_warm_up_and_first_values(L):
    b = random_bars(4000 if L == 25 else 1500, 200 + L, grid=0.01)
    out = SMB.smb(*b, swing_size=L)
    h, l, c = b[1], b[2], b[3]
    n = len(c)
    for k in ("piv_hi", "piv_lo"):
        assert np.isnan(out[k][:2 * L]).all() and (~np.isnan(out[k][2 * L:])).any(), k
    for k in ("hh", "lh", "hl", "ll"):
        assert not out[k][:2 * L].any(), k
    sig = out["high_broken"] | out["low_broken"]
    assert not sig[:2 * L + 1].any() and sig.any()
    first = int(np.flatnonzero(sig)[0])
    for piv, lvl, idx, act in (("piv_hi", "prev_high", "prev_high_index", "high_active"),
                               ("piv_lo", "prev_low", "prev_low_index", "low_active")):
        f = int(np.flatnonzero(~np.isnan(out[piv]))[0])
        assert np.isnan(out[lvl][:f]).all() and np.isnan(out[idx][:f]).all() and not out[act][:f].any()
        assert not np.isnan(out[lvl][f:]).any() and not np.isnan(out[idx][f:]).any()
        at = np.flatnonzero(~np.isnan(out[piv]))
        assert same(out[lvl][at], out[piv][at]) and np.all(out[idx][at] == at - L) and out[act][at].all()
    for k in ("tp", "tp1", "tp2", "sl"):
        assert np.all(out[k][:first] == 0.0) and not np.isnan(out[k]).any(), k
    for k in ("active", "active1", "active2", "total", "tp1s", "tp2s", "tp3s", "prev_breakout_dir"):
        assert np.all(out[k][:first] == 0), k
    brk = np.flatnonzero(sig)
    assert np.all(out["length"][~sig] == 0) and np.all(out["length"][brk] >= L + 1)
    only_bull = np.flatnonzero(out["high_broken"] & ~out["low_broken"])
    assert np.all(out["length"][only_bull] == only_bull - out["prev_high_index"][only_bull])
    assert same(out["range"][~sig], h[~sig] - l[~sig]) and same(out["dist"], out["range"] / 3)
    for t in brk[:50]:
        x = int(out["length"][t])
        assert out["range"][t] == h[t - x + 1:t + 1].max() - l[t - x + 1:t + 1].min()
    assert n == len(out["range"])


def test_short_series_from_0_to_2l_plus_3_bars():
    b = random_bars(60, 7)
    full = SMB.smb(*b, swing_size=2)
    for n in range(0, 8):
        part = SMB.smb(*[x[:n] for x in b], swing_size=2)
        assert tuple(part) == SMB.KEYS and all(len(v) == n for v in part.values())
        assert diff_keys(part, full, upto=n) == [] if n else True
    empty = SMB.smb([], [], [], [])
    assert all(v.shape == (0,) and v.dtype == EXPECTED_DTYPES[k] for k, v in empty.items())


def test_na_rules():
    """The first swing of each side is LH / LL (prev_high is na and na >= x is false); prev_high and its index are
    NaN until the first swing high, the levels are 0.0 (the var's start, not NaN) until the first signal, a break
    test against an na level is false. Incomplete bars are refused."""
    out = run(H1)
    assert out["lh"][4] and not out["hh"][4] and out["ll"][6] and not out["hl"][6]
    assert np.isnan(out["prev_high"][:4]).all() and np.isnan(out["prev_low"][:6]).all()
    assert np.all(out["tp"][:6] == 0.0) and not np.isnan(out["tp"]).any()
    # closes far above everything before the first swing break nothing (the level is na)
    rows = [(100, 9, 99), (101, 10, 100), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.2)]
    early = run(rows)
    assert not (early["high_broken"] | early["low_broken"]).any()
    b = bars(H1)
    for i in range(4):
        for bad in (np.nan, np.inf, -np.inf):
            bb = [x.copy() for x in b]
            bb[i][3] = bad
            with pytest.raises(ValueError):
                SMB.smb(*bb, swing_size=2)
    vv = np.full(len(b[3]), np.nan)                                  # the volume is not read: its values are free
    assert diff_keys(SMB.smb(*b, v=vv, swing_size=2), out) == []


def test_exact_ties_in_the_target_and_stop_tests():
    """L127-148 are strict: H1, then a bar whose high equals tp bit for bit counts nothing and keeps the position;
    one float above, tp1s counts and the position ends. A low equal to sl keeps it; one float below ends it. A high
    equal to tp1 does not count tp2s (tp1 > the earlier highs)."""
    base = run(H1)
    tp, tp1, sl = float(base["tp"][6]), float(base["tp1"][6]), float(base["sl"][6])
    at = run(H1 + [(tp, 12.5, 13.0)])
    assert at["tp1s"][7] == 0 and at["active"][7] == 1 and at["tp2s"][7] == 1
    above = run(H1 + [(math.nextafter(tp, math.inf), 12.5, 13.0)])
    assert above["tp1s"][7] == 1 and above["active"][7] == 0
    assert run(H1 + [(13.0, sl, 12.5)])["active"][7] == 1
    assert run(H1 + [(13.0, math.nextafter(sl, -math.inf), 12.5)])["active"][7] == 0
    assert run(H1 + [(tp1, 12.5, 13.0)])["tp2s"][7] == 0
    assert run(H1 + [(math.nextafter(tp1, math.inf), 12.5, 13.0)])["tp2s"][7] == 1


def test_input_validation():
    b = bars(H1)
    for bad in (0, -1, 2.5, True, "25", None, np.nan, np.inf):
        with pytest.raises(ValueError):
            SMB.smb(*b, swing_size=bad)
    assert diff_keys(SMB.smb(*b, swing_size=2.0), SMB.smb(*b, swing_size=np.int64(2))) == []
    for bad in ("wicks", "Close", "candle close", 1, None):
        with pytest.raises(ValueError):
            SMB.smb(*b, swing_size=2, bos_conf_type=bad)
    for bad in (1, 0, "yes", None):
        with pytest.raises(ValueError):
            SMB.smb(*b, swing_size=2, choch=bad)
    assert diff_keys(SMB.smb(*b, swing_size=2, choch=np.bool_(True)), SMB.smb(*b, swing_size=2)) == []
    for name, values in SMB.READINGS.items():
        for bad in ("nope", None, 1, values[0].upper()):
            with pytest.raises(ValueError):
                SMB.smb(*b, swing_size=2, **{name: bad})
    with pytest.raises(TypeError):
        SMB.smb(*b, swing_size=2, colour="green")
    with pytest.raises(TypeError):
        SMB.smb(b[0], b[1], b[2], b[3], None, 2)                    # inputs and readings are keyword-only
    with pytest.raises(ValueError):
        SMB.smb(b[0], b[1], b[2], b[3][:-1])
    with pytest.raises(ValueError):
        SMB.smb(*[np.vstack([x, x]) for x in b])
    with pytest.raises(ValueError):
        SMB.smb(*b, v=np.ones(3))
    for bad in (0, 1.5, True):
        with pytest.raises(ValueError):
            SMB.pivots(b[1], bad)
    with pytest.raises(ValueError):
        SMB.pivots(b[1], 2, ties="loose")
    with pytest.raises(ValueError):
        SMB.pivots(np.array([1.0, np.nan, 2.0]), 1)


def test_inputs_are_not_modified_and_lists_are_accepted():
    b = random_bars(400, 3)
    copies = [x.copy() for x in b]
    out = SMB.smb(*b, swing_size=3)
    assert all(np.array_equal(x, y) for x, y in zip(b, copies))
    assert diff_keys(SMB.smb(*[list(x) for x in b], swing_size=3), out) == []


def test_contract_keys_dtypes_defaults_and_readings():
    b = random_bars(500, 5)
    out = SMB.smb(*b)
    assert tuple(out) == SMB.KEYS and len(SMB.KEYS) == 32 and len(set(SMB.KEYS)) == 32
    assert set(SMB.FLOAT_KEYS) | set(SMB.BOOL_KEYS) | set(SMB.INT8_KEYS) | set(SMB.INT64_KEYS) == set(SMB.KEYS)
    assert len(SMB.FLOAT_KEYS) + len(SMB.BOOL_KEYS) + len(SMB.INT8_KEYS) + len(SMB.INT64_KEYS) == 32
    assert SMB.DTYPES == EXPECTED_DTYPES
    for k, v in out.items():
        assert isinstance(v, np.ndarray) and v.shape == (500,) and v.dtype == EXPECTED_DTYPES[k], k
    sig = inspect.signature(SMB.smb)
    assert list(sig.parameters)[:5] == ["o", "h", "l", "c", "v"] and sig.parameters["v"].default is None
    for k, v in SMB.DEFAULTS.items():
        assert sig.parameters[k].default == v and sig.parameters[k].kind == inspect.Parameter.KEYWORD_ONLY, k
    assert SMB.DEFAULTS == {"swing_size": 25, "bos_conf_type": "Candle Close", "choch": True}
    assert set(SMB.READINGS) == set(DEFAULT_READINGS)
    for k, values in SMB.READINGS.items():
        assert values[0] == DEFAULT_READINGS[k] == sig.parameters[k].default, k
        assert sig.parameters[k].kind == inspect.Parameter.KEYWORD_ONLY and len(set(values)) == len(values) >= 2
    assert SMB.LOOKAHEAD_READINGS == {"pivot_bar": "candidate"}
    assert SMB.BOS_CONF_TYPES == ("Candle Close", "Wicks")
    # the open and the volume are not read
    assert diff_keys(SMB.smb(b[0] * 0 + 7.0, *b[1:]), out) == []
    assert diff_keys(SMB.smb(*b, v=np.arange(500.0)), out) == []
    # an explicit default changes nothing
    assert diff_keys(SMB.smb(*b, **SMB.DEFAULTS, **DEFAULT_READINGS), out) == []


def test_pivots_against_study_2s_helper():
    """``pivots`` equals ``tradeiq2_ind_wyckoff.pivots`` (strict / left / right) bit for bit on grids with ties, and
    'both' is the candidate being the maximum (minimum) of its 2L + 1 window."""
    from numpy.lib.stride_tricks import sliding_window_view
    for seed, grid, L in ((1, 0.5, 2), (2, 0.25, 3), (3, 1.0, 5), (4, 0.01, 25)):
        b = random_bars(5000, seed, grid=grid, vol=0.7, flat=30)
        for high, x in ((True, b[1]), (False, b[2])):
            for ties in ("strict", "left", "right"):
                assert same(SMB.pivots(x, L, high, ties), W.pivots(x, L, high, ties)), (seed, high, ties)
            win = sliding_window_view(x, 2 * L + 1)
            cen = win[:, L]
            ok = cen == (win.max(axis=1) if high else win.min(axis=1))
            want = np.full(len(x), NAN)
            want[2 * L:] = np.where(ok, cen, NAN)
            assert same(SMB.pivots(x, L, high, "both"), want)
    assert np.isnan(SMB.pivots(np.arange(4.0), 2)).all() and len(SMB.pivots([], 1)) == 0


def test_stats():
    assert SMB.stats(run(H1))["TP1 Win Rate"] == 100.0
    none = SMB.stats(run(H1[:5]))
    assert none == {"Total Signals": 0, "TP1 Win Rate": None, "TP2 Win Rate": None, "TP3 Win Rate": None}
    assert SMB.stats(SMB.smb([], [], [], [])) == none
    out = SMB.smb(*random_bars(3000, 9), swing_size=3)
    tot = int(out["total"][-1])
    assert tot > 20
    st = SMB.stats(out)
    assert st == {"Total Signals": tot, "TP1 Win Rate": (int(out["tp3s"][-1]) / tot) * 100.0,
                  "TP2 Win Rate": (int(out["tp2s"][-1]) / tot) * 100.0,
                  "TP3 Win Rate": (int(out["tp1s"][-1]) / tot) * 100.0}
    assert 0 <= int(out["tp1s"][-1]) <= 2 * tot and int(out["tp2s"][-1]) <= tot and int(out["tp3s"][-1]) <= tot


# ───────────────────────────── 3. the port against the transcription ─────────────────────────────

SERIES = [dict(seed=31), dict(seed=32, grid=0.05, flat=10, outside=10), dict(seed=33, grid=0.5, vol=0.6, flat=20,
                                                                             outside=20)]


@pytest.mark.parametrize("L", [1, 2, 3, 5])
@pytest.mark.parametrize("conf", ["Candle Close", "Wicks"])
@pytest.mark.parametrize("spec", SERIES, ids=lambda d: str(d["seed"]))
def test_port_equals_the_transcription_on_random_bars(L, conf, spec):
    b = random_bars(1500, **spec)
    port = SMB.smb(*b, swing_size=L, bos_conf_type=conf)
    ref = Transcription(swing_size=L, bos_conf_type=conf).run(*b)
    assert diff_keys(port, ref) == []
    assert port["total"][-1] > 5


@pytest.mark.parametrize("conf", ["Candle Close", "Wicks"])
def test_port_equals_the_transcription_with_the_default_horizon(conf):
    b = random_bars(6000, 34, grid=0.01, flat=20, outside=20)
    port = SMB.smb(*b, bos_conf_type=conf)
    assert diff_keys(port, Transcription(bos_conf_type=conf).run(*b)) == [] and port["total"][-1] > 20


READING_CASES = [{k: v} for k, values in SMB.READINGS.items() for v in values[1:]]
COMBOS = [dict(order="test_first", replace="extreme", rearm="pullback"),
          dict(ties="both", break_cmp="inclusive", range_window="with_swing", range_src="close"),
          dict(replace="when_broken", rearm="pullback", position_end="skip_signal_bar", swing_eq="lower"),
          dict(pivot_bar="candidate", order="test_first", level_arith="fractions", ties="left")]


@pytest.mark.parametrize("kw", READING_CASES + COMBOS, ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()))
def test_port_equals_the_transcription_under_every_reading(kw):
    for spec in SERIES[1:]:
        b = random_bars(1200, **spec)
        for L, conf in ((2, "Candle Close"), (3, "Wicks"), (1, "Candle Close")):
            port = SMB.smb(*b, swing_size=L, bos_conf_type=conf, **kw)
            ref = Transcription(swing_size=L, bos_conf_type=conf, **kw).run(*b)
            assert diff_keys(port, ref) == [], (spec["seed"], L, conf)


@pytest.mark.parametrize("rows", [H1, H2, H4A, H4B, H5, H6], ids=["H1", "H2", "H4A", "H4B", "H5", "H6"])
def test_port_equals_the_transcription_on_the_hand_cases(rows):
    b = bars(rows)
    for kw in [{}] + READING_CASES:
        for conf in SMB.BOS_CONF_TYPES:
            port = SMB.smb(*b, swing_size=2, bos_conf_type=conf, **kw)
            assert diff_keys(port, Transcription(swing_size=2, bos_conf_type=conf, **kw).run(*b)) == [], kw


def test_each_reading_answers_differently_on_random_walks():
    """Every alternative reading changes some key on some of these random walks (the readings are sharp), and it
    changes only the keys it should (swing_eq the labels; level_arith tp1 / tp2; choch the CHoCH flags)."""
    pool = [(random_bars(3000, s, grid=g, vol=0.6, flat=30, outside=30), L, conf)
            for s, g in ((161, 0.5), (162, 0.05)) for L in (1, 2) for conf in SMB.BOS_CONF_TYPES]
    # level_arith's one-ulp difference survives the addition to the level about once in a thousand levels when the
    # level is ~100 times the range (the walks above); a walk around 0 makes the level comparable to the range
    pool.append((random_bars(3000, 163, start=0.0), 2, "Candle Close"))
    base = [SMB.smb(*b, swing_size=L, bos_conf_type=conf) for b, L, conf in pool]
    # level_arith moves tp1 / tp2 by one ulp, which can also move a target count where a high sits on that ulp
    allowed = {"swing_eq": {"hh", "lh", "hl", "ll", "prev_swing"},
               "level_arith": {"tp1", "tp2", "tp2s", "tp3s", "active1", "active2"}}
    for kw in READING_CASES:
        changed = set()
        for (b, L, conf), ref in zip(pool, base):
            changed |= set(diff_keys(SMB.smb(*b, swing_size=L, bos_conf_type=conf, **kw), ref))
        assert changed, kw
        name = next(iter(kw))
        if name in allowed:
            assert changed <= allowed[name], (kw, changed)


# ───────────────────────────── 4. truncation and the properties of the defaults ─────────────────────────────

@pytest.mark.parametrize("kw", [{}] + [c for c in READING_CASES if "pivot_bar" not in c] + COMBOS[:3],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_outputs_to_t_do_not_change_when_the_bars_after_t_are_removed(kw):
    b = random_bars(2500, 171, grid=0.05, flat=10, outside=10)
    for L, conf in ((2, "Candle Close"), (3, "Wicks")):
        full = SMB.smb(*b, swing_size=L, bos_conf_type=conf, **kw)
        sig = np.flatnonzero(full["high_broken"] | full["low_broken"])
        cuts = [0, 1, 2 * L - 1, 2 * L, 2 * L + 1, 500, 1777, 2499, int(sig[3]), int(sig[3]) + 1, int(sig[-1])]
        for T in cuts:
            part = SMB.smb(*[x[:T + 1] for x in b], swing_size=L, bos_conf_type=conf, **kw)
            assert diff_keys(part, full, upto=T + 1) == [], (L, conf, T)


def test_the_look_ahead_reading_fails_truncation():
    b = random_bars(1500, 172, grid=0.05)
    full = SMB.smb(*b, swing_size=3, pivot_bar="candidate")
    bad = 0
    for T in range(100, 1500, 50):
        part = SMB.smb(*[x[:T + 1] for x in b], swing_size=3, pivot_bar="candidate")
        bad += bool(diff_keys(part, full, upto=T + 1))
    assert bad > 0


@pytest.mark.parametrize("seed, grid", [(181, None), (182, 0.05), (183, 0.5)])
def test_defaults_on_valid_bars(seed, grid):
    """What the spec derives for the script as written, on valid bars: under 'Candle Close' no bar breaks both sides;
    no two signals of one side on adjacent bars (the spec's H5 says two bullish breaks on adjacent bars are possible
    after a fresh swing: not under the defaults, see test_h5); no bar breaks a side on which it confirms a swing; a
    level breaks at most once between two swings of its side; spans of at least L + 1 bars; the break is a close
    beyond the level; for a bullish signal tp > tp1 > tp2 > level > sl, and the mirror."""
    b = random_bars(6000, seed, grid=grid, vol=0.8, flat=20, outside=40)
    c = b[3]
    for L in (1, 2, 3, 25):
        for conf in SMB.BOS_CONF_TYPES:
            out = SMB.smb(*b, swing_size=L, bos_conf_type=conf)
            hb, lb = out["high_broken"], out["low_broken"]
            if conf == "Candle Close":
                assert not (hb & lb).any()
            for x, piv in ((hb, "piv_hi"), (lb, "piv_lo")):
                assert not (x[1:] & x[:-1]).any()
                assert not (x & ~np.isnan(out[piv])).any()
                swings = np.flatnonzero(~np.isnan(out[piv]))
                seg = np.searchsorted(swings, np.flatnonzero(x), side="right")
                assert len(seg) == len(np.unique(seg)) and np.all(seg >= 1)
            sig = hb | lb
            assert np.all(out["length"][sig] >= L + 1)
            only_b, only_s = hb & ~lb, lb & ~hb
            if conf == "Candle Close":
                assert np.all(c[hb] > out["prev_high"][hb]) and np.all(c[lb] < out["prev_low"][lb])
            assert np.all(out["tp"][only_b] > out["tp1"][only_b]) and np.all(out["tp1"][only_b] > out["tp2"][only_b])
            assert np.all(out["tp2"][only_b] > out["prev_high"][only_b])
            assert np.all(out["prev_high"][only_b] > out["sl"][only_b])
            assert np.all(out["tp"][only_s] < out["tp1"][only_s]) and np.all(out["tp1"][only_s] < out["tp2"][only_s])
            assert np.all(out["tp2"][only_s] < out["prev_low"][only_s])
            assert np.all(out["prev_low"][only_s] < out["sl"][only_s])
            assert set(np.unique(out["active"])) <= {-1, 0, 1}
            assert np.all(out["total"][-1] == hb.sum() + lb.sum())
            assert out["tp1s"][-1] <= 2 * out["total"][-1]
            assert hb.sum() > 3 and lb.sum() > 3
